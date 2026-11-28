#!/usr/bin/env python3
"""Lever sweeps on a parameter file (env ORO_PARAMS), all 5 types, per-run patient-level frailty applied (mdb.run_one).
Writes data/sweep/<TAG>raw_<exp>.csv.gz and <TAG>summary_<exp>.csv (Wilson 95% CIs). Experiment seeds cancer_seed*1000+k (k<NSEED),
disjoint from calibration seeds (+100000)."""
import os, json, time, math
import numpy as np, pandas as pd
import oro_cascade as C, mdb
PPATH = os.environ.get("ORO_PARAMS", os.path.join(mdb.HERE, "..", "params_calibrated.json"))
P = json.load(open(PPATH)); V = mdb.views(P); CANCERS = mdb.CAN
NSEED = int(os.environ.get("ORO_NSEED", 500)); NVERIFY = int(os.environ.get("ORO_NVERIFY", 4)); TAG = os.environ.get("ORO_TAG", "")
OUTD = os.path.join(mdb.HERE, "..", "data", "sweep"); os.makedirs(OUTD, exist_ok=True)
LEVERS = list(C.NEUTRAL); KEEP = ["cancer", "seed", "shed", "cleared", "lost_failed_seeding", "circ_alive", "dorm_alive", "dorm_high", "overt", "overt_preferred",
                                  "levy", "ev_exit", "clr_circ", "clr_dorm", "clr_recycle", "census_ok", "levy_ok", "consensus_ok", "overt_org", "first_overt_month", "first_overt_organ", "frailty"]
def _task(args):
    ci, lever, cancer, k0, k1 = args
    rows = []; ver = dict(n=0, bad=0); cs = P["cancers"][cancer]["seed"]
    for k in range(k0, k1):
        seed = cs * 1000 + k
        a = mdb.run_one(cancer, seed, V[cancer], lever, sig=(k < NVERIFY))
        if k < NVERIFY:
            b = mdb.run_one(cancer, seed, V[cancer], lever, mode="decomposed", sig=True)
            d = C.reconcile_whole_vs_parts(a, b); ver["n"] += 1; ver["bad"] += (not d["consistent"])
        r = {x: a[x] for x in KEEP}; r["cond_idx"] = ci; r["k"] = k; rows.append(r)
    return ci, rows, ver
def summarize(df):
    n = len(df); s = dict(runs=n, shed_mean=df.shed.mean(), cleared_frac=df.cleared.sum() / max(1, df.shed.sum()), dorm_alive_mean=df.dorm_alive.mean(),
        p_dorm_any=(df.dorm_alive > 0).mean(), circ_alive_mean=df.circ_alive.mean(), overt_mean=df.overt.mean(), p_overt_any=(df.overt > 0).mean(),
        overt_pref_share=(df.overt_preferred.sum() / df.overt.sum()) if df.overt.sum() else float("nan"),
        p_eliminated=((df.overt == 0) & (df.dorm_alive == 0)).mean(), p_no_live_dissem=((df.overt == 0) & (df.dorm_alive == 0) & (df.circ_alive == 0)).mean(),
        levy_mean=df.levy.mean(), census_ok=bool(df.census_ok.all()), levy_ok=bool(df.levy_ok.all()), consensus_ok=bool(df.consensus_ok.all()))
    for key, ser in (("overt_any", df.overt > 0), ("dorm_any", df.dorm_alive > 0), ("eliminated", (df.overt == 0) & (df.dorm_alive == 0))):
        lo, hi = mdb.wilson(int(ser.sum()), n); s[f"p_{key}_lo"] = lo; s[f"p_{key}_hi"] = hi
    return s
def run_experiment(name, conds, pool, nseed=NSEED):
    t0 = time.time(); tasks = [(ci, lev, c, k0, min(nseed, k0 + 25)) for ci, (lab, lev) in enumerate(conds) for c in CANCERS for k0 in range(0, nseed, 25)]
    rows = []; ver = {}
    for ci, r, v in pool.imap_unordered(_task, tasks, chunksize=2):
        rows += r; d = ver.setdefault(ci, dict(n=0, bad=0)); d["n"] += v["n"]; d["bad"] += v["bad"]
    raw = pd.DataFrame(rows); raw["experiment"] = name; raw["condition"] = raw.cond_idx.map(lambda i: conds[i][0])
    for lv in LEVERS:
        raw[lv] = raw.cond_idx.map(lambda i, lv=lv: conds[i][1].get(lv, C.NEUTRAL[lv]) if conds[i][1].get(lv, C.NEUTRAL[lv]) is not None else P["salience"]["valuation_threshold"])
    srows = []
    for ci, (lab, lev) in enumerate(conds):
        sub = raw[raw.cond_idx == ci]
        s = dict(experiment=name, condition=lab, **{lv: sub[lv].iloc[0] for lv in LEVERS}); s.update(summarize(sub))
        s["recon_runs_checked"] = ver[ci]["n"]; s["recon_inconsistent"] = ver[ci]["bad"]
        for cn in CANCERS:
            c = sub[sub.cancer == cn]; nn = len(c)
            for key, ser in (("overt", c.overt > 0), ("elim", (c.overt == 0) & (c.dorm_alive == 0)), ("dorm", c.dorm_alive > 0)):
                x = int(ser.sum()); lo, hi = mdb.wilson(x, nn); s[f"p_{key}[{cn}]"] = x / nn; s[f"p_{key}_lo[{cn}]"] = lo; s[f"p_{key}_hi[{cn}]"] = hi
            s[f"pref_share[{cn}]"] = c.overt_preferred.sum() / c.overt.sum() if c.overt.sum() else float("nan")
        srows.append(s)
    summ = pd.DataFrame(srows); raw = raw.drop(columns=["cond_idx"])
    raw.to_csv(os.path.join(OUTD, f"{TAG}raw_{name}.csv.gz"), index=False, compression="gzip"); summ.to_csv(os.path.join(OUTD, f"{TAG}summary_{name}.csv"), index=False)
    print(f"[{TAG}{name}] {len(conds)} conditions, {len(raw)} runs, {time.time()-t0:.0f}s, recon_bad={sum(v['bad'] for v in ver.values())}", flush=True)
    return summ
