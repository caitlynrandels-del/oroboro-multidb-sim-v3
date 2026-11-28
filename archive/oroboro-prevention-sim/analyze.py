#!/usr/bin/env python3
"""Combine all experiments, compute targets/thresholds/minimal combos/synergy, make charts."""
import glob, json, os, itertools, re
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("charts", exist_ok=True)
CAN = ["Prostate", "ER+ Breast", "Lung", "Melanoma", "Colorectal"]
LEV = ["shed_mult", "circ_clear_mult", "dorm_clear_mult", "dorm_maintenance", "organ_perm_scale", "pref_perm_scale", "valuation_threshold", "colonization_barrier"]
NEUT = dict(shed_mult=1.0, circ_clear_mult=1.0, dorm_clear_mult=1.0, dorm_maintenance=0.0, organ_perm_scale=1.0, pref_perm_scale=1.0, valuation_threshold=0.65, colonization_barrier=0.0)
S = pd.concat([pd.read_csv(f) for f in sorted(glob.glob("data/summary_0*.csv"))], ignore_index=True)
S.to_csv("data/COMBINED_all_condition_summaries.csv", index=False)
# combined raw per-run (gzip, because ~1.3M rows)
import gzip, shutil
first = True
with gzip.open("data/COMBINED_all_runs_raw.csv.gz", "wt") as out:
    for f in sorted(glob.glob("data/raw_0*.csv")):
        for ch in pd.read_csv(f, chunksize=200000):
            ch.to_csv(out, index=False, header=first); first = False
# ---- targets
def active_levers(r): return [l for l in LEV if abs(r[l] - NEUT[l]) > 1e-12]
S["n_levers"] = S.apply(lambda r: len(active_levers(r)), axis=1)
S["levers_active"] = S.apply(lambda r: "+".join(active_levers(r)), axis=1)
S["T_overt0"] = S.p_overt_any <= 0.01            # <=1% of runs with any overt colonization
S["T_res0"] = (S.p_dorm_any <= 0.10)             # <=10% of runs with any dormant cell left (mean reservoir ~0)
S["T_both"] = S.T_overt0 & S.T_res0              # near-zero both
S["T_both_strict"] = (S.p_eliminated >= 0.99) & (S.p_overt_any <= 0.002)
S["has_gate"] = S.valuation_threshold > 0.65 + 1e-12
S.to_csv("data/COMBINED_all_condition_summaries_with_targets.csv", index=False)
uniq = S.drop_duplicates(subset=["condition"] + [], keep="first")  # baseline repeated across experiments
res = {}
# ---- single lever thresholds (from experiments 01 + 02)
single = S[(S.experiment.isin(["01_single_lever", "02_fine_tipping"])) & (S.n_levers == 1)].drop_duplicates("condition")
thr = {}
for l in LEV:
    d = single[single.levers_active == l].copy()
    if d.empty: continue
    asc = l in ("shed_mult", "organ_perm_scale", "pref_perm_scale")  # lower value = stronger
    d = d.sort_values(l, ascending=not asc)   # weakest -> strongest
    row = {}
    for t in ("T_overt0", "T_res0", "T_both", "T_both_strict"):
        ok = d[d[t]]
        row[t] = (float(ok.iloc[0][l]) if len(ok) else None)
    row["max_p_eliminated"] = float(d.p_eliminated.max())
    row["floor_overt_mean"] = float(d.overt_mean.min())
    thr[l] = row
json.dump(thr, open("data/results_single_lever_thresholds.json", "w"), indent=1)
# ---- minimal combos
combo = S[(S.n_levers >= 2)].drop_duplicates("condition")
good = combo[combo.T_both].sort_values(["n_levers", "p_overt_any"])
good_nogate = good[~good.has_gate]
good.to_csv("data/results_combos_meeting_target_both.csv", index=False)
min_by_size = {}
for n in sorted(combo.n_levers.unique()):
    g = combo[(combo.n_levers == n)]
    min_by_size[int(n)] = dict(conditions=int(len(g)), meeting_both=int(g.T_both.sum()), meeting_both_nogate=int((g.T_both & ~g.has_gate).sum()),
                               best_p_eliminated=float(g.p_eliminated.max()), best_nogate_p_eliminated=float(g[~g.has_gate].p_eliminated.max()) if (~g.has_gate).any() else None)
json.dump(min_by_size, open("data/results_combo_counts_by_size.json", "w"), indent=1)
# ---- synergy for pairs (observed vs independent expectation) on dorm_alive_mean and overt_mean
base = S[S.condition == "baseline"].iloc[0]
sing = {}
for _, r in S[(S.experiment == "01_single_lever") & (S.n_levers == 1)].iterrows():
    sing[(r.levers_active, round(r[r.levers_active], 6))] = r
syn = []
for _, r in S[(S.experiment == "04_pairs") & (S.n_levers == 2)].iterrows():
    a, b = r.levers_active.split("+")
    ra = sing.get((a, round(r[a], 6))); rb = sing.get((b, round(r[b], 6)))
    if ra is None or rb is None: continue
    for m in ("overt_mean", "dorm_alive_mean"):
        exp = base[m] * (ra[m] / base[m]) * (rb[m] / base[m]); syn.append(dict(pair=f"{a}={r[a]}+{b}={r[b]}", metric=m, observed=r[m], independent_expectation=exp,
             ratio_obs_over_exp=(r[m] / exp if exp > 0 else np.nan)))
syn = pd.DataFrame(syn); syn.to_csv("data/results_pair_synergy.csv", index=False)
# ---- diminishing returns (marginal reduction per step in each single-lever sweep)
dr = []
for l in LEV:
    d = single[single.levers_active == l].sort_values(l)
    d = d if l in ("shed_mult", "organ_perm_scale", "pref_perm_scale") else d
    base_o, base_d = base.overt_mean, base.dorm_alive_mean
    for _, r in d.iterrows():
        dr.append(dict(lever=l, value=r[l], overt_mean=r.overt_mean, dorm_mean=r.dorm_alive_mean, p_eliminated=r.p_eliminated,
                       overt_reduction_pct=100 * (1 - r.overt_mean / base_o), dorm_reduction_pct=100 * (1 - r.dorm_alive_mean / base_d)))
pd.DataFrame(dr).to_csv("data/results_dose_response_single_levers.csv", index=False)
# ---- timing
T = S[S.experiment == "03_timing"].copy()
T["lever_set"] = T.condition.str.extract(r"^(.*)@start")[0]; T["start_month"] = T.condition.str.extract(r"@start(\d+)")[0].astype(float)
T.to_csv("data/results_timing.csv", index=False)
# ---- per-cancer thresholds (fine sweeps)
pc = []
for l in LEV:
    d = single[single.levers_active == l]
    for _, r in d.iterrows():
        for c in CAN: pc.append(dict(lever=l, value=r[l], cancer=c, p_elim=r[f"p_elim[{c}]"], overt_mean=r[f"overt_mean[{c}]"], dorm_mean=r[f"dorm_mean[{c}]"], p_overt=r[f"p_overt[{c}]"]))
pd.DataFrame(pc).to_csv("data/results_per_cancer_single_lever.csv", index=False)

# ================= charts
plt.rcParams.update({"font.size": 9})
# 1. baseline per cancer from raw baseline
rb = pd.read_csv("data/raw_00_baseline.csv")
fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
g = rb.groupby("cancer")
ax[0].bar(CAN, [g.get_group(c).cleared.sum() / g.get_group(c).shed.sum() for c in CAN], color="#4c9f70"); ax[0].set_ylim(0.9, 1); ax[0].set_title("Share of shed cells cleared (baseline)")
ax[1].bar(CAN, [g.get_group(c).dorm_alive.mean() for c in CAN], color="#8e7cc3"); ax[1].set_title("Residual dormant cells at month 120 (mean)")
w = 0.38; x = np.arange(5)
ax[2].bar(x - w / 2, [g.get_group(c).overt_preferred.mean() for c in CAN], w, label="preferred organ", color="#c0392b"); ax[2].bar(x + w / 2, [g.get_group(c).overt_other.mean() for c in CAN], w, label="other organs", color="#e0a39b")
ax[2].set_xticks(x); ax[2].set_xticklabels(CAN); ax[2].set_title("Overt colonizations per run (baseline, 500 seeds each)"); ax[2].legend()
for a in ax[:2]: a.tick_params(axis="x", rotation=20)
fig.suptitle("Baseline cascade: high clearance, small dormant reservoir, rare colonization concentrated in the preferred organ (abstract model)"); fig.tight_layout(); fig.savefig("charts/01_baseline.png", dpi=120); plt.close(fig)
# 2. single-lever dose response (small multiples)
fig, axs = plt.subplots(2, 4, figsize=(17, 8)); axs = axs.ravel()
for a, l in zip(axs, LEV):
    d = single[single.levers_active == l].sort_values(l)
    d = pd.concat([pd.DataFrame([base]), d]) if False else d
    xs = list(d[l]); ys1 = list(d.overt_mean); ys2 = list(d.dorm_alive_mean); ys3 = list(d.p_eliminated)
    xs = [NEUT[l]] + xs; ys1 = [base.overt_mean] + ys1; ys2 = [base.dorm_alive_mean] + ys2; ys3 = [base.p_eliminated] + ys3
    o = np.argsort(xs); xs = np.array(xs)[o]; 
    a.plot(xs, np.array(ys1)[o] / max(base.overt_mean, 1e-9), "o-", color="#c0392b", label="overt colonizations (rel. to baseline)")
    a.plot(xs, np.array(ys2)[o] / base.dorm_alive_mean, "s-", color="#8e7cc3", label="dormant reservoir (rel.)")
    a.plot(xs, np.array(ys3)[o], "^--", color="k", label="P(no overt & no dormant)")
    a.set_title(l); a.set_ylim(-0.03, 1.05); a.grid(alpha=0.3)
    if l in ("shed_mult", "organ_perm_scale", "pref_perm_scale"): a.invert_xaxis()
axs[0].legend(fontsize=7)
fig.suptitle("Single abstract levers: dose-response over 2,500 runs per point (5 cancers x 500 seeds)"); fig.tight_layout(); fig.savefig("charts/02_single_lever_dose_response.png", dpi=120); plt.close(fig)
# 3. tipping points: P(eliminated) per cancer for the three fine sweeps
fig, axs = plt.subplots(1, 3, figsize=(16, 4.4))
for a, l in zip(axs, ["valuation_threshold", "organ_perm_scale", "dorm_clear_mult"]):
    d = pd.DataFrame(pc); d = d[d.lever == l]
    for c in CAN:
        e = d[d.cancer == c].sort_values("value"); a.plot(e.value, e.p_elim, "o-", label=c)
    a.set_title(f"P(eliminated) vs {l} (per cancer)"); a.set_ylim(-0.02, 1.02); a.grid(alpha=0.3)
    if l == "organ_perm_scale": a.invert_xaxis()
axs[0].legend(fontsize=7); fig.tight_layout(); fig.savefig("charts/03_tipping_points_per_cancer.png", dpi=120); plt.close(fig)
# 4. timing
fig, axs = plt.subplots(1, 2, figsize=(14, 4.6))
for ls, d in T.groupby("lever_set"):
    d = d.sort_values("start_month"); axs[0].plot(d.start_month, d.p_eliminated, "o-", label=ls); axs[1].plot(d.start_month, d.overt_mean, "o-", label=ls)
axs[0].set_title("P(eliminated) vs month the lever is switched on (earlier = left)"); axs[1].set_title("Overt colonizations per run vs start month")
axs[0].set_xlabel("start month (of 120)"); axs[1].set_xlabel("start month (of 120)"); axs[0].legend(fontsize=7); axs[0].grid(alpha=0.3); axs[1].grid(alpha=0.3)
fig.tight_layout(); fig.savefig("charts/04_timing.png", dpi=120); plt.close(fig)
# 5. pair heatmap (strong+strong p_eliminated) and best combos
P4 = S[(S.experiment == "04_pairs") & (S.n_levers == 2)]
mat = pd.DataFrame(np.nan, index=LEV, columns=LEV)
for _, r in P4.iterrows():
    a, b = r.levers_active.split("+")
    ma = {0: "mod", 1: "str"}
    # strong+strong only
    from_ = {l: r[l] for l in (a, b)}
for a, b in itertools.combinations(LEV, 2):
    sub = P4[P4.levers_active == f"{a}+{b}"]
    if sub.empty: continue
    mat.loc[a, b] = sub.p_eliminated.max(); mat.loc[b, a] = sub.p_eliminated.max()
fig, ax = plt.subplots(1, 2, figsize=(15, 6))
im = ax[0].imshow(mat.values.astype(float), vmin=0, vmax=1, cmap="viridis"); ax[0].set_xticks(range(8)); ax[0].set_yticks(range(8)); ax[0].set_xticklabels(LEV, rotation=60, ha="right"); ax[0].set_yticklabels(LEV)
for i in range(8):
    for j in range(8):
        if not np.isnan(mat.values[i, j]): ax[0].text(j, i, f"{mat.values[i, j]:.2f}", ha="center", va="center", color="w", fontsize=7)
ax[0].set_title("Best P(eliminated) over the moderate/strong pair settings"); fig.colorbar(im, ax=ax[0], fraction=0.04)
bs = [(n, v) for n, v in min_by_size.items()]
ax[1].bar([str(n) for n, _ in bs], [v["meeting_both"] / max(1, v["conditions"]) for _, v in bs], color="#4c9f70", label="any levers")
ax[1].bar([str(n) for n, _ in bs], [v["meeting_both_nogate"] / max(1, v["conditions"]) for _, v in bs], color="#2c5f8a", label="without salience-threshold lever", width=0.5)
ax[1].set_xlabel("number of levers combined"); ax[1].set_ylabel("share of combos reaching near-zero overt AND dormant"); ax[1].legend(); ax[1].set_title("How many levers are needed?")
fig.tight_layout(); fig.savefig("charts/05_combinations.png", dpi=120); plt.close(fig)
# 6. diminishing returns (marginal)
fig, axs = plt.subplots(1, 2, figsize=(14, 4.6))
d = pd.DataFrame(dr)
for l in ["shed_mult", "organ_perm_scale", "dorm_clear_mult", "valuation_threshold", "circ_clear_mult"]:
    e = d[d.lever == l].sort_values("value")
    if l in ("shed_mult", "organ_perm_scale"): e = e.sort_values("value", ascending=False)
    axs[0].plot(range(len(e)), e.dorm_reduction_pct, "o-", label=l); axs[1].plot(range(len(e)), e.overt_reduction_pct, "o-", label=l)
axs[0].set_title("Dormant-reservoir reduction (%) along each sweep (weak -> strong steps)"); axs[1].set_title("Overt-colonization reduction (%) along each sweep"); axs[0].legend(fontsize=7)
for a in axs: a.set_xlabel("sweep step (weak to strong)"); a.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("charts/06_diminishing_returns.png", dpi=120); plt.close(fig)
print("single thresholds:", json.dumps(thr, indent=1)); print(json.dumps(min_by_size, indent=1))
print(good[["condition", "n_levers", "p_overt_any", "p_dorm_any", "p_eliminated", "has_gate"]].head(40).to_string())
print("nogate:"); print(good_nogate[["condition", "n_levers", "p_overt_any", "p_dorm_any", "p_eliminated"]].head(40).to_string())
