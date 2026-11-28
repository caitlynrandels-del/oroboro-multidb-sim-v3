#!/usr/bin/env python3
"""Phase-2 calibration of the unchanged oro_cascade model to the verified reference table (parameters only).
Usage: python3 calibrate.py <scenario>   scenarios defined in SCEN below.
Calibration seeds: cancer_seed*1000 + 100000 + k  (disjoint from experiment seeds cancer_seed*1000 + k, k<500)."""
import sys, json, copy, math, time, os
import numpy as np
from multiprocessing import Pool
import oro_cascade as C
CAN = ["Prostate", "ER+ Breast", "Lung", "Melanoma", "Colorectal"]
SEEDS = {"Prostate": 17, "ER+ Breast": 42, "Lung": 99, "Melanoma": 123, "Colorectal": 77}
ORGANS = {"Prostate": ["bone", "lung", "liver", "lymph"], "ER+ Breast": ["bone", "lung", "liver", "brain"],
          "Lung": ["lung", "bone", "liver", "brain"], "Melanoma": ["lung", "skin", "liver", "brain"],
          "Colorectal": ["liver", "lung", "bone", "peritoneum"]}
# ---- organ involvement (verified reference table; see params_provenance.csv) ----
INVOLVE = {
 "MSK": {  # MSK-MET msk_met_2021, proportion of metastatic samples with site (subtype cohorts)
  "Prostate": {"bone": 0.6464, "lung": 0.1402, "liver": 0.1544, "lymph": 0.4268},
  "ER+ Breast": {"bone": 0.6672, "lung": 0.3041, "liver": 0.5169, "brain": 0.1972},
  "Lung": {"lung": 0.4969, "bone": 0.4751, "liver": 0.2231, "brain": 0.3410},
  "Melanoma": {"lung": 0.5126, "skin": 0.3170, "liver": 0.3142, "brain": 0.3198},
  "Colorectal": {"liver": 0.6695, "lung": 0.4704, "bone": 0.1654, "peritoneum": 0.4071}},
 "RII": {  # Riihimaki 2018 Cancer Med Tables 2/3 (counts), combined sex where both; prostate lymph = MSK fill (extranodal-only source)
  "Prostate": {"bone": 25627/28936, "lung": 1983/28936, "liver": 2751/28936, "lymph": 0.4268},
  "ER+ Breast": {"bone": 14026/25594, "lung": 7703/25594, "liver": 9133/25594, "brain": 4583/25594},
  "Lung": {"lung": 2880/25227, "bone": 8547/25227, "liver": 5842/25227, "brain": 10422/25227},
  "Melanoma": {"lung": 1991/4923, "skin": 958/4923, "liver": 1393/4923, "brain": 2317/4923},
  "Colorectal": {"liver": 21696/31391, "lung": 9744/31391, "bone": 2628/31391, "peritoneum": 4496/31391}},
}
# incidence targets: (horizon_month, target, lo, hi, status)
INC = {"Prostate": (120, 0.044, 0.035, 0.055, "verified: Stensland 2024 10-y cum. incidence of metastases after RP"),
       "ER+ Breast": (120, 0.15, 0.087, 0.27, "derived assumption: Pan 2017 steady 5-20y rates extrapolated to 10y"),
       "Lung": (60, 0.1646, 0.135, 0.196, "derived: Potter 2023 5-y recurrence 20.1% x 81.9% distant-involving"),
       "Melanoma": None,
       "Colorectal": (60, 0.116, 0.068, 0.288, "assumption anchored to Nors 2024 5-y recurrence CIF (stage II colon; range stage I colon..III rectal)")}
T_DTC = 0.306          # Braun 2005, applied to ER+ Breast: P(>=1 dormant cell) at month 120 (mapping assumption)
T_CIRC_LOSS = 1 - 0.821  # Luzzi 1998: 82.1% of injected cells extravasated -> 17.9% lost before arrest
T_EVER_DORM = 0.361      # Luzzi 1998: 36.1% of injected cells remain as solitary cells at day 13
PREF_LEVEL = 0.95        # assumption: preferred-organ permissiveness anchored near cap; other organs fitted relative to it

SCEN = {  # name: (organ source, fixed overrides, options)
 "main_MSK": ("MSK", {}, {}),
 "alt_RII": ("RII", {}, {"perm_exp": 0.2, "adaptive": True, "rounds": 16}),   # v2: damped + adaptive (v1 with 0.35 oscillated for Prostate lung share)
 "sens_shed2": ("MSK", {"shed_rate": 2.0}, {"fit_shed": False}),                 # drop Braun constraint, old shedding
 "sens_dormclr_lo": ("MSK", {"dorm_clear_p": 0.003}, {}),
 "sens_dormclr_hi": ("MSK", {"dorm_clear_p": 0.03}, {}),
 "sens_dtc_m12": ("MSK", {}, {"dtc_month": 12}),                                # Braun mapped to month 12 instead of 120
 "sens_inc_lo": ("MSK", {}, {"inc_bound": "lo"}),                               # incidence targets at low end of ranges
 "sens_inc_hi": ("MSK", {}, {"inc_bound": "hi"}),
}

def one(args):
    name, P, seed, dtc_month = args
    r = C.run(name, seed, P, record=True)
    ev = r["_events"]; organs = ORGANS[name]
    rec_arrest = sum(1 for m, k, i, o in ev if k == "recycle" and o < 0)
    cols = [(m, organs[o]) for m, k, i, o in ev if k == "colonize"]
    out = dict(shed=r["shed"], clr_circ=r["clr_circ"], lost=r["lost_failed_seeding"], circ=r["circ_alive"], rec_arrest=rec_arrest,
               dorm=r["dorm_alive"], overt=r["overt"], ov60=sum(1 for m, _ in cols if m <= 60) > 0, ov120=r["overt"] > 0, cols=[o for _, o in cols])
    if dtc_month != 120:
        Q = dict(P); Q["months"] = dtc_month        # counter-based RNG: a shorter horizon is an exact prefix of the full run
        out["dorm_dtc"] = C.run(name, seed, Q)["dorm_alive"]
    else:
        out["dorm_dtc"] = r["dorm_alive"]
    return name, out

def views(G):
    out = {}
    for n in CAN:
        q = copy.deepcopy(G); c = G["cancers"][n]
        for k, v in c.get("overrides", {}).items(): q[k] = v
        out[n] = q
    return out

def evaluate(G, n, pool, dtc_month=120):
    V = views(G); tasks = [(c, V[c], SEEDS[c] * 1000 + 100000 + k, dtc_month) for c in CAN for k in range(n)]
    res = {c: [] for c in CAN}
    for c, o in pool.imap_unordered(one, tasks, chunksize=200): res[c].append(o)
    agg = {}
    for c in CAN:
        R = res[c]; shed = sum(x["shed"] for x in R)
        cols = [o for x in R for o in x["cols"]]; tot = len(cols)
        agg[c] = dict(runs=len(R), shed_mean=shed / len(R), circ_loss=sum(x["clr_circ"] for x in R) / max(1, shed),
                      ever_dorm=(shed - sum(x["clr_circ"] + x["lost"] + x["circ"] + x["rec_arrest"] for x in R)) / max(1, shed),
                      p_dtc=np.mean([x["dorm_dtc"] > 0 for x in R]), p_dorm120=np.mean([x["dorm"] > 0 for x in R]),
                      p_ov60=np.mean([x["ov60"] for x in R]), p_ov120=np.mean([x["ov120"] for x in R]),
                      lesions=tot, share={o: (cols.count(o) / tot if tot else float("nan")) for o in ORGANS[c]},
                      overt_per_shed=sum(x["overt"] for x in R) / max(1, shed))
    return agg

def target_share(src, c):
    v = INVOLVE[src][c]; s = sum(v.values()); return {o: v[o] / s for o in ORGANS[c]}

def build_initial(src, fixed):
    G = C.load_params()   # original hand-set parameters (structure + gate/homeostasis/dormancy constants unchanged)
    G["_note"] = "Phase-2 data-calibrated parameters. Model structure unchanged; see params_provenance.csv and CALIBRATION.md."
    G["circ_clear_p"] = 0.24; G["arrest_p"] = 1.0; G["shed_rate"] = 0.08
    for k, v in fixed.items(): G[k] = v
    for c in CAN:
        ts = target_share(src, c); pref = max(ts, key=ts.get)
        perm = {o: (PREF_LEVEL if o == pref else min(PREF_LEVEL / 1.02, 0.6 + 0.3 * ts[o] / ts[pref])) for o in ORGANS[c]}
        G["cancers"][c]["organ_permissiveness"] = perm
        G["cancers"][c]["overrides"] = {"exit_p": 0.03}
    return G

def calibrate(scen, rounds=10, n_iter=6000, n_final=20000):
    src, fixed, opt = SCEN[scen]; dtc_month = opt.get("dtc_month", 120); fit_shed = opt.get("fit_shed", True)
    rounds = opt.get("rounds", rounds); pexp = {c: opt.get("perm_exp", 0.35) for c in CAN}; prev_tvd = {}
    bound = opt.get("inc_bound"); G = build_initial(src, fixed); log = []
    with Pool(8) as pool:
        for it in range(rounds + 1):
            final = it == rounds
            A = evaluate(G, n_final if final else n_iter, pool, dtc_month)
            pooled_shed = sum(A[c]["shed_mean"] for c in CAN)
            circ_loss = sum(A[c]["circ_loss"] * A[c]["shed_mean"] for c in CAN) / pooled_shed
            ever = sum(A[c]["ever_dorm"] * A[c]["shed_mean"] for c in CAN) / pooled_shed
            line = dict(iter=it, circ_clear_p=G["circ_clear_p"], seed_threshold=G["seed_threshold"], shed_rate=G["shed_rate"],
                        circ_loss=round(circ_loss, 4), ever_dorm=round(ever, 4), p_dtc_breast=round(A["ER+ Breast"]["p_dtc"], 4))
            for c in CAN:
                line[f"exit_p[{c}]"] = G["cancers"][c]["overrides"]["exit_p"]
                line[f"inc[{c}]"] = round(A[c]["p_ov60"] if (INC[c] and INC[c][0] == 60) else A[c]["p_ov120"], 4)
                ts = target_share(src, c); line[f"tvd[{c}]"] = round(0.5 * sum(abs(A[c]["share"][o] - ts[o]) for o in ts if not math.isnan(A[c]["share"][o])), 4)
            line["perms"] = {c: {o: round(v, 4) for o, v in G["cancers"][c]["organ_permissiveness"].items()} for c in CAN}
            if opt.get("adaptive"):   # halve a type's perm step when its organ-share distance got worse (oscillation guard)
                for c in CAN:
                    if c in prev_tvd and line[f"tvd[{c}]"] > prev_tvd[c]: pexp[c] = max(0.03, pexp[c] / 2)
                    prev_tvd[c] = line[f"tvd[{c}]"]
                line["perm_exp"] = dict(pexp)
            log.append(line); print(json.dumps(line), flush=True)
            if final: break
            # --- updates (damped fixed-point) ---
            G["circ_clear_p"] = float(np.clip(G["circ_clear_p"] * (T_CIRC_LOSS / max(1e-4, circ_loss)) ** 0.8, 0.01, 0.99))
            G["seed_threshold"] = float(np.clip(G["seed_threshold"] + 0.5 * (ever - T_EVER_DORM), 0.0, 0.9))
            if fit_shed:
                pd_ = min(0.999, max(1e-3, A["ER+ Breast"]["p_dtc"]))
                G["shed_rate"] = float(np.clip(G["shed_rate"] * (math.log(1 - T_DTC) / math.log(1 - pd_)) ** 0.8, 1e-3, 10))
            for c in CAN:
                ts = target_share(src, c); pref = max(ts, key=ts.get); perm = G["cancers"][c]["organ_permissiveness"]
                tot = A[c]["lesions"]
                for o in ORGANS[c]:
                    if o == pref: continue
                    m = (A[c]["share"][o] * tot + 0.5) / (tot + 2); perm[o] = float(np.clip(perm[o] * (ts[o] / m) ** pexp[c], 0.05, PREF_LEVEL / 1.02))
                if INC[c]:
                    h, t, lo, hi, _ = INC[c]; t = {"lo": lo, "hi": hi}.get(bound, t)
                    m = min(0.999, max(1e-3, A[c]["p_ov60"] if h == 60 else A[c]["p_ov120"]))
                    G["cancers"][c]["overrides"]["exit_p"] = float(np.clip(G["cancers"][c]["overrides"]["exit_p"] * (math.log(1 - t) / math.log(1 - m)) ** 0.9, 1e-4, 5.0))
            others = [G["cancers"][c]["overrides"]["exit_p"] for c in CAN if INC[c]]
            G["cancers"]["Melanoma"]["overrides"]["exit_p"] = float(np.exp(np.mean(np.log(others))))   # assumption: geometric mean of fitted types
    G["_calibration"] = dict(scenario=scen, organ_source=src, fixed=fixed, options=opt, final_eval_runs_per_type=n_final,
                             fit={c: dict(A[c]) for c in CAN}, pooled=dict(circ_loss=circ_loss, ever_dorm=ever),
                             targets=dict(T_DTC=T_DTC, dtc_month=dtc_month, T_CIRC_LOSS=T_CIRC_LOSS, T_EVER_DORM=T_EVER_DORM,
                                          incidence={c: INC[c] for c in CAN}, inc_bound=bound,
                                          organ_share={c: target_share(src, c) for c in CAN}))
    os.makedirs("data/calibration", exist_ok=True)
    json.dump(G, open(f"data/calibration/params_{scen}.json", "w"), indent=1, default=float)
    json.dump(log, open(f"data/calibration/log_{scen}.json", "w"), indent=1, default=float)
    return G

if __name__ == "__main__":
    for s in sys.argv[1:]:
        t = time.time(); print("=== scenario", s, flush=True); calibrate(s); print(f"=== done {s} {time.time()-t:.0f}s", flush=True)
