#!/usr/bin/env python3
"""Run lever conditions over many seeds (all 5 cancers), write raw per-run CSV + per-condition summary."""
import sys, os, json, time, math
import numpy as np, pandas as pd
from multiprocessing import Pool
import oro_cascade as C
import pcfg
P = pcfg.load(); V = pcfg.views(P); CANCERS = list(P["cancers"]); NSEED = int(os.environ.get("ORO_NSEED", 500)); NVERIFY = 8
TAG = os.environ.get("ORO_TAG", "")   # scenario prefix for output files; '' = main calibrated run
LEVERS = list(C.NEUTRAL)

def _task(args):
    ci, lever, cancer, k0, k1, verify_upto = args
    rows = []; ver = dict(n=0, bad=0)
    cs = P["cancers"][cancer]["seed"]
    for k in range(k0, k1):
        seed = cs * 1000 + k
        a = C.run(cancer, seed, V[cancer], lever, sig=(k < verify_upto))
        r = {x: y for x, y in a.items() if not x.startswith("_")}
        r["cond_idx"] = ci; r["k"] = k
        if k < verify_upto:
            b = C.run(cancer, seed, V[cancer], lever, mode="decomposed", sig=True)
            d = C.reconcile_whole_vs_parts(a, b); ver["n"] += 1; ver["bad"] += (not d["consistent"])
        rows.append(r)
    return ci, rows, ver

def wilson(x, n, z=1.96):
    if n == 0: return (float("nan"), float("nan"))
    p = x / n; den = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / den, (c + h) / den)

def summarize(df):
    n = len(df)
    s = dict(runs=n, shed_mean=df.shed.mean(), cleared_frac=(df.cleared.sum() / max(1, df.shed.sum())),
             dorm_alive_mean=df.dorm_alive.mean(), dorm_high_mean=df.dorm_high.mean(),
             p_dorm_any=(df.dorm_alive > 0).mean(), circ_alive_mean=df.circ_alive.mean(),
             overt_mean=df.overt.mean(), p_overt_any=(df.overt > 0).mean(),
             overt_pref_share=(df.overt_preferred.sum() / df.overt.sum()) if df.overt.sum() else float("nan"),
             p_eliminated=((df.overt == 0) & (df.dorm_alive == 0)).mean(),
             p_no_live_dissem=((df.overt == 0) & (df.dorm_alive == 0) & (df.circ_alive == 0)).mean(),
             levy_mean=df.levy.mean(), lost_failed_seeding_mean=df.lost_failed_seeding.mean(),
             exit_attempts_mean=df.ev_exit.mean(), census_ok=bool(df.census_ok.all()), levy_ok=bool(df.levy_ok.all()),
             consensus_ok=bool(df.consensus_ok.all()))
    lo, hi = wilson(int((df.overt > 0).sum()), n); s["p_overt_any_lo"] = lo; s["p_overt_any_hi"] = hi
    lo, hi = wilson(int((df.dorm_alive > 0).sum()), n); s["p_dorm_any_lo"] = lo; s["p_dorm_any_hi"] = hi
    return s

def run_experiment(name, conds, nseed=NSEED, pool=None):
    """conds: list of (label, lever dict). Returns (raw_df, summary_df)."""
    t0 = time.time(); tasks = []
    for ci, (label, lever) in enumerate(conds):
        for cancer in CANCERS:
            for k0 in range(0, nseed, 50):
                tasks.append((ci, lever, cancer, k0, min(nseed, k0 + 50), NVERIFY))
    out = pool.map(_task, tasks, chunksize=4)
    rows = []; ver = {}
    for ci, r, v in out:
        rows += r; d = ver.setdefault(ci, dict(n=0, bad=0)); d["n"] += v["n"]; d["bad"] += v["bad"]
    raw = pd.DataFrame(rows)
    raw["experiment"] = name
    raw["condition"] = raw.cond_idx.map(lambda i: conds[i][0])
    for lv in LEVERS:
        raw[lv] = raw.cond_idx.map(lambda i, lv=lv: (conds[i][1].get(lv, C.NEUTRAL[lv]) if conds[i][1].get(lv, C.NEUTRAL[lv]) is not None else P["salience"]["valuation_threshold"]))
    srows = []
    for ci, (label, lever) in enumerate(conds):
        sub = raw[raw.cond_idx == ci]
        s = dict(experiment=name, condition=label, **{lv: sub[lv].iloc[0] for lv in LEVERS}); s.update(summarize(sub))
        s["recon_runs_checked"] = ver[ci]["n"]; s["recon_inconsistent"] = ver[ci]["bad"]
        for cn in CANCERS:
            c = sub[sub.cancer == cn]
            s[f"overt_mean[{cn}]"] = c.overt.mean(); s[f"dorm_mean[{cn}]"] = c.dorm_alive.mean()
            s[f"p_overt[{cn}]"] = (c.overt > 0).mean(); s[f"p_elim[{cn}]"] = ((c.overt == 0) & (c.dorm_alive == 0)).mean()
        srows.append(s)
    summ = pd.DataFrame(srows)
    raw = raw.drop(columns=["cond_idx"])
    raw.to_csv(f"data/raw_{TAG}{name}.csv", index=False); summ.to_csv(f"data/summary_{TAG}{name}.csv", index=False)
    print(f"[{TAG}{name}] {len(conds)} conditions, {len(raw)} runs, {time.time()-t0:.0f}s", flush=True)
    return raw, summ
