#!/usr/bin/env python3
"""Calibrate the data-grounded parameter set to published targets (speculative modeling only).

Stage A  seed_threshold      -> Luzzi 1998 ratio of persisting solitary (dormant) cells per extravasation (0.44)
Stage B  dorm_clear_p        -> Braun 2005 DTC prevalence (30.6% of patients carry residual disseminated cells)
Stage C  shed_rate (per cancer) -> published 10-year distant-metastasis probability per tumour type
Stage D  report organ-distribution fit vs MSK-MET
Iterates B/C to convergence; writes calibration_fit.csv + calibration_report.md.
"""
import json, math, sys, time
import numpy as np, pandas as pd
from multiprocessing import Pool
import oro_cascade as C

NSEED = 400
CANCERS = ["Prostate", "ER+ Breast", "Lung", "Melanoma", "Colorectal"]

def _one(a):
    name, seed, P = a
    r = C.run(name, seed, P)
    return {k: v for k, v in r.items() if not k.startswith("_")}

def evaluate(P, pool, nseed=NSEED):
    tasks = [(n, P["cancers"][n]["seed"] * 1000 + k, P) for n in CANCERS for k in range(nseed)]
    df = pd.DataFrame(pool.map(_one, tasks, chunksize=20))
    g = df.groupby("cancer")
    out = pd.DataFrame(dict(
        p_overt_any=g.apply(lambda d: (d.overt > 0).mean()),
        p_dorm_any=g.apply(lambda d: (d.dorm_alive > 0).mean()),
        dorm_mean=g.dorm_alive.mean(), overt_mean=g.overt.mean(), shed_mean=g.shed.mean(),
        cleared_frac=g.apply(lambda d: d.cleared.sum() / max(1, d.shed.sum())),
        pref_share=g.apply(lambda d: d.overt_preferred.sum() / d.overt.sum() if d.overt.sum() else float("nan")),
        dorm_per_arrest=g.apply(lambda d: (d.dorm_alive.sum() + d.overt.sum() + d.clr_dorm.sum()) /
                                 max(1, d.dorm_alive.sum() + d.overt.sum() + d.clr_dorm.sum() + d.lost_failed_seeding.sum())),
    ))
    return out, df

if __name__ == "__main__":
    t0 = time.time()
    P = json.load(open("params_data.json"))
    T = P["targets"]; log = []
    with Pool(8) as pool:
        # ---------------- Stage A: seed_threshold -> dormant-per-extravasation ratio
        best = None
        for st in [0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25]:
            P["seed_threshold"] = st
            e, _ = evaluate(P, pool, 150)
            v = float(e.dorm_per_arrest.mean()); err = abs(v - T["dorm_per_extravasation"])
            log.append(f"A seed_threshold={st}: dorm/extravasation={v:.3f} target={T['dorm_per_extravasation']:.3f}")
            print(log[-1], flush=True)
            if best is None or err < best[0]: best = (err, st, v)
        P["seed_threshold"] = best[1]
        log.append(f"A chosen seed_threshold={best[1]} (fit {best[2]:.3f} vs {T['dorm_per_extravasation']:.3f})")

        # ---------------- Stages B/C alternating
        for it in range(5):
            e, _ = evaluate(P, pool)
            # C: per-cancer shedding -> 10y overt probability
            for n in CANCERS:
                obs = float(e.loc[n, "p_overt_any"]); tgt = T["overt10"][n]
                cur = P["cancers"][n]["shed_rate"]
                if obs <= 0: new = cur * 3
                else:
                    ratio = math.log(1 - min(0.95, tgt)) / math.log(1 - min(0.95, max(1e-4, obs)))
                    new = cur * min(4.0, max(0.25, ratio))
                P["cancers"][n]["shed_rate"] = round(float(min(60.0, max(0.05, new))), 4)
            # B: dormancy clearance -> DTC prevalence (pooled across cancers, anchored on breast)
            obs_d = float(e.loc["ER+ Breast", "p_dorm_any"]); tgt_d = T["dtc_prevalence"]
            if obs_d > tgt_d: P["dorm_clear_p"] = round(min(0.3, P["dorm_clear_p"] * 1.6), 5)
            elif obs_d < tgt_d * 0.9: P["dorm_clear_p"] = round(max(1e-4, P["dorm_clear_p"] / 1.6), 5)
            log.append(f"B/C iter{it}: p_overt={dict(e.p_overt_any.round(3))} p_dormER+={obs_d:.3f} "
                       f"dorm_clear_p={P['dorm_clear_p']} shed={{n: P['cancers'][n]['shed_rate'] for n in CANCERS}}".replace("{n: P['cancers'][n]['shed_rate'] for n in CANCERS}", str({n: P['cancers'][n]['shed_rate'] for n in CANCERS})))
            print(log[-1], flush=True)
        e, df = evaluate(P, pool, 600)

    # ---------------- Stage D: fit report
    rows = []
    for n in CANCERS:
        share_t = T["organ_share"][n]; tot = sum(share_t.values())
        organs = list(P["cancers"][n]["organ_permissiveness"])
        sub = df[df.cancer == n]
        rows.append(dict(cancer=n, target_overt10=T["overt10"][n], model_overt10=round(float(e.loc[n, "p_overt_any"]), 4),
                         target_pref_share=round(share_t[organs[int(np.argmax([share_t[o] for o in organs]))]] / tot, 4),
                         model_pref_share=round(float(e.loc[n, "pref_share"]), 4),
                         model_p_dorm_any=round(float(e.loc[n, "p_dorm_any"]), 4), target_dtc=T["dtc_prevalence"],
                         model_cleared_frac=round(float(e.loc[n, "cleared_frac"]), 4),
                         shed_rate=P["cancers"][n]["shed_rate"], mean_cells_shed=round(float(e.loc[n, "shed_mean"]), 1)))
    fit = pd.DataFrame(rows)
    fit.to_csv("data/calibration_fit.csv", index=False)
    json.dump(P, open("params_calibrated.json", "w"), indent=1)
    open("data/calibration_log.txt", "w").write("\n".join(log) + f"\n\nruntime {time.time()-t0:.0f}s\n")
    print(fit.to_string(index=False)); print("seed_threshold", P["seed_threshold"], "dorm_clear_p", P["dorm_clear_p"])
