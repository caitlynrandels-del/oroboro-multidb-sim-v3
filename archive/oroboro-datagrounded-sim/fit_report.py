"""Per-target fit quality for each calibration scenario -> data/calibration/fit_quality_<scen>.csv and fit_quality_all.csv"""
import json, glob, math, os, sys
import pandas as pd
def wilson(p, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h
allrows = []
for f in sorted(glob.glob("data/calibration/params_*.json")):
    P = json.load(open(f)); C = P["_calibration"]; scen = C["scenario"]; F = C["fit"]; T = C["targets"]; n = C["final_eval_runs_per_type"]
    rows = []
    def add(target, ttype, tval, rng, model, lo, hi, basis):
        inr = (rng is not None) and (rng[0] <= model <= rng[1])
        rows.append(dict(scenario=scen, target=target, tumor_type=ttype, target_value=tval, target_range=("" if rng is None else f"{rng[0]}-{rng[1]}"),
                         model_value=round(model, 4), model_ci95=f"{lo:.4f}-{hi:.4f}" if lo == lo else "", abs_error=round(model - tval, 4) if tval is not None else "",
                         within_range=inr if rng is not None else "", basis=basis))
    # Luzzi fractions (pooled over types; per-cell denominators)
    add("fraction of shed cells cleared in circulation", "pooled", T["T_CIRC_LOSS"], None, C["pooled"]["circ_loss"], float("nan"), float("nan"), "Luzzi 1998 (17.9% not extravasated); mouse model")
    add("fraction of shed cells that ever become dormant", "pooled", T["T_EVER_DORM"], None, C["pooled"]["ever_dorm"], float("nan"), float("nan"), "Luzzi 1998 (36.1% solitary at day 3); mouse model")
    m = F["ER+ Breast"]["p_dtc"]; lo, hi = wilson(m, n)
    add(f"P(>=1 dormant cell alive at month {T['dtc_month']})", "ER+ Breast", T["T_DTC"], None, m, lo, hi, "Braun 2005 BM-DTC prevalence 30.6% (all breast subtypes)")
    for c, t in T["incidence"].items():
        if not t: continue
        h, v, a, b, basis = t; m = F[c]["p_ov60" if h == 60 else "p_ov120"]; lo, hi = wilson(m, n)
        add(f"P(>=1 overt lesion by month {h})", c, v, (a, b), m, lo, hi, basis)
    for c, ts in T["organ_share"].items():
        sh = F[c]["share"]; L = F[c]["lesions"]; tvd = 0.5 * sum(abs(sh[o] - ts[o]) for o in ts)
        for o in ts:
            lo, hi = wilson(sh[o], L); add(f"share of overt lesions in {o} (n lesions={L})", c, round(ts[o], 4), None, sh[o], lo, hi, f"{C['organ_source']} normalized involvement")
        add("organ-share total variation distance", c, 0.0, None, tvd, float("nan"), float("nan"), "0 = exact match")
    for c in F:
        add("overt lesions per shed cell (check only, not fitted)", c, 0.00018, None, F[c]["overt_per_shed"], float("nan"), float("nan"), "Luzzi 1998 0.018% macroscopic tumors/injected cell (mouse; not comparable 1:1)")
        add("mean cells shed per run (120 months)", c, None, None, F[c]["shed_mean"], float("nan"), float("nan"), "derived from fitted shed_rate")
    pd.DataFrame(rows).to_csv(f"data/calibration/fit_quality_{scen}.csv", index=False); allrows += rows
pd.DataFrame(allrows).to_csv("data/calibration/fit_quality_all.csv", index=False)
print(pd.DataFrame([r for r in allrows if r["scenario"] == "main_MSK"]).drop(columns=["scenario", "basis"]).to_string())
