import json, copy
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
import oroboro_testbed as T
P0 = T.load_params()
# variant params file
V = copy.deepcopy(P0)
V["_note"] = "OPTIONAL robustness variant (NOT the paper-table set): >=90% of disseminated events cleared, more dissemination events, lower colonization attempt rate. Numbers will not equal the paper table."
V["p_clear_given_dissemination"] = 0.90; V["p_dissemination_event_per_month"] = 0.40; V["p_colonization_attempt_per_month"] = 0.03
json.dump(V, open("params_robust_variant.json", "w"), indent=1)
vres = {n: T.run_cancer(n, c["organ_permissiveness"], c["seed"], V) for n, c in V["cancers"].items()}
json.dump({n: {k: v for k, v in r.items() if k != "reconcile"} for n, r in vres.items()}, open("results_variant_paper_seeds.json", "w"), indent=1)
for n, r in vres.items(): print("variant", n, r["overt_mets"], r["preferred_mets"], r["high_dormancy"], r["levy"], r["reconcile"]["coherent"], r["exit_attempts"])

R = json.load(open("results_robustness.json")); rep = json.load(open("results_table_reproduction.json"))
names = list(P0["cancers"]); W = P0["levy_weights"]
fig, ax = plt.subplots(2, 2, figsize=(14, 9.5))
# A: levy decomposition
a = ax[0, 0]; bottom = np.zeros(5); cols = {"clear": "#4c9f70", "detach": "#e07b39", "fail": "#8e7cc3", "colonize": "#c0392b"}
for k, key in (("clear", "cleared"), ("detach", "detached"), ("fail", "failed"), ("colonize", "colonized")):
    v = np.array([rep[n][key]*W[k] for n in names]); a.bar(names, v, bottom=bottom, label=f"{k} (+{W[k]}) x count", color=cols[k]); bottom += v
for i, n in enumerate(names):
    a.text(i, bottom[i]+1, f"{int(rep[n]['levy'])} (table {P0['paper_table'][n]['levy']})", ha="center", fontsize=9)
a.set_title("A. Paper table reproduced exactly: Levy = sum(weight x event count)"); a.set_ylabel("Levy"); a.legend(fontsize=8); a.set_ylim(0, 90)
# B: overt / pref / dormant repro vs table
a = ax[0, 1]; x = np.arange(5); w = 0.13
for off, (key, lab) in enumerate((("overt_mets", "overt"), ("preferred_mets", "preferred mets"), ("high_dormancy", "dormant"))):
    a.bar(x+(off-1)*0.27, [rep[n][key] for n in names], 0.25, label=f"sim {lab}")
    a.scatter(x+(off-1)*0.27, [P0["paper_table"][n][{"overt_mets":"overt","preferred_mets":"preferred_mets","high_dormancy":"dormant"}[key]] for n in names], color="k", marker="_", s=400, zorder=5, label="paper table" if off == 0 else None)
a.set_xticks(x); a.set_xticklabels(names); a.set_title("B. Simulated counts vs paper table (black ticks) – all 15 cells match"); a.legend(fontsize=8)
# C: robustness per cancer
a = ax[1, 0]; per = R["per_cancer_1000_seeds"]
mets = [("any_colonization", "any colonization"), ("colonization_only_preferred", "colonization only in preferred organ"), ("dormant_ge1", "≥1 high-dormancy cell"), ("clearance_gt_half", "cleared > detached"), ("exact_row_match", "exact table row (seed-lottery)")]
for i, (k, lab) in enumerate(mets):
    a.bar(x+(i-2)*0.16, [per[n][k] for n in names], 0.15, label=lab)
a.set_xticks(x); a.set_xticklabels(names); a.set_ylim(0, 1.05); a.set_title("C. Robustness over 1000 other seeds per cancer (original params)"); a.legend(fontsize=7.5, loc="center right")
# D: set-level
a = ax[1, 1]; base = R["robustness_1000_sets"]
import csv
vs = [r for r in json.load(open("results_variant_search.json")) if (r["p_clear"], r["p_dissem"], r["p_col_attempt"]) == (0.9, 0.4, 0.03)][0]
b0 = [r for r in json.load(open("results_variant_search.json")) if (r["p_clear"], r["p_dissem"], r["p_col_attempt"]) == (0.72, 0.11, 0.055)][0]
labels = ["mean clearance of\ndissemination events", "5-run set: clearance +\ncolonization only preferred", "5-run set: dormant in\n≥4 of 5", "5-run set: full pattern\n(dormant in exactly 4)"]
vo = [b0["clearance"], b0["set_pref_only"], b0["set_dorm_ge4"], b0["set_full"]]; vv = [vs["clearance"], vs["set_pref_only"], vs["set_dorm_ge4"], vs["set_full"]]
xx = np.arange(4); a.bar(xx-0.2, vo, 0.38, label="paper-table params (orig.)"); a.bar(xx+0.2, vv, 0.38, label="optional robust variant")
for i in range(4): a.text(i-0.2, vo[i]+0.01, f"{vo[i]:.2f}", ha="center", fontsize=8); a.text(i+0.2, vv[i]+0.01, f"{vv[i]:.2f}", ha="center", fontsize=8)
a.set_xticks(xx); a.set_xticklabels(labels, fontsize=8); a.set_ylim(0, 1.1); a.set_title("D. Pattern robustness over 400 seed-sets (5 cancers each)"); a.legend(fontsize=8)
fig.suptitle("Oroboro metastasis architecture testbed – speculative modeling only, no clinical claims", fontsize=12)
fig.tight_layout(); fig.savefig("oroboro_metastasis_summary.png", dpi=130)
