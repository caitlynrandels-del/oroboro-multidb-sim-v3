#!/usr/bin/env python3
"""v3 sweep harness: conditions carry a parameter-set key (OFF = calibrated sponge-off; ON = same parameters + assumed
default sponge; FIT = sponge_fit calibrated set; FILTER = sponge_filter set; or any params file). Same seeds across
parameter sets (cancer_seed*1000+k) so ON vs OFF is a paired, common-random-number comparison. Per condition the first
NVERIFY seeds per type are re-run (a) decomposed into 4 parts (delta reconciliation) and (b) with all background processors
+ bookkeeping sponge attached (must give an identical per-cell signature). Wilson 95% CIs."""
import os, json, time, copy
import numpy as np, pandas as pd
import oro_cascade as C, mdb, sponge as SPM, background as BG
HERE = mdb.HERE; CAL = os.path.join(HERE, "..", "data", "calibration")
OUTD = os.path.join(HERE, "..", "data", "sweep"); os.makedirs(OUTD, exist_ok=True)
CANCERS = mdb.CAN; NVERIFY = int(os.environ.get("ORO_NVERIFY", 3))
def _load(p):
    G = json.load(open(p)); G.pop("_calibration", None); return G
PSETS = {}
def register(name, G): PSETS[name] = mdb.views(G); return PSETS[name]
def init_psets():
    main = _load(os.path.join(HERE, "..", "params_calibrated.json")); main.pop("sponge", None); register("OFF", main)
    on = copy.deepcopy(main); on["sponge"] = dict(SPM.DEFAULT_BIO); register("ON", on)
    for nm, f in (("FIT", "params_sponge_fit.json"), ("FILTER", "params_sponge_filter.json"), ("SDEF", "params_sponge_default.json")):
        p = os.path.join(CAL, f)
        if os.path.exists(p): register(nm, _load(p))
    for s in ("sens_dormclr_lo", "sens_dormclr_hi", "sens_dtc_m12", "sens_inc_lo", "sens_inc_hi", "metmap_split", "multidb_firstsite", "multidb_nofrailty"):
        p = os.path.join(CAL, f"params_{s}.json")
        if os.path.exists(p): register(s, _load(p))
    return main
MAIN = init_psets()
LEVERS = list(C.NEUTRAL) + ["sp_circ_gate", "sp_dorm_gate", "sp_permeability", "sp_capacity", "sp_kill", "sp_deform"]
KEEP = ["cancer", "seed", "shed", "cleared", "lost_failed_seeding", "circ_alive", "dorm_alive", "overt", "overt_preferred", "levy", "ev_exit", "ev_colonize",
        "clr_circ", "clr_dorm", "clr_recycle", "clr_sponge", "clr_sponge_circ", "shed_secondary", "census_ok", "levy_ok", "consensus_ok", "sponge_ok", "overt_org", "first_overt_month",
        "first_overt_organ", "frailty", "sponge_alive", "sponge_circ_held", "sponge_dorm_held", "ever_dorm_cells", "sp_abs_levy", "sp_n_abs_circ",
        "sp_n_abs_dorm", "sp_n_rel", "sp_rel_dorm_to_overt", "sp_fill_peak", "sp_fill_m120", "sp_hardcap_months", "sp_cap_max_ratio"]
def _task(args):
    ci, lever, pset, cancer, k0, k1 = args
    V = PSETS[pset][cancer]; rows = []; ver = dict(n=0, bad=0, obs_n=0, obs_bad=0); cs = V["cancers"][cancer]["seed"]
    for k in range(k0, k1):
        seed = cs * 1000 + k; chk = k < NVERIFY
        a = mdb.run_one(cancer, seed, V, lever, sig=chk)
        if chk:
            b = mdb.run_one(cancer, seed, V, lever, mode="decomposed", sig=True)
            ver["n"] += 1; ver["bad"] += (not C.reconcile_whole_vs_parts(a, b)["consistent"])
            o = mdb.run_one(cancer, seed, V, lever, sig=True, observers=BG.all_background() + [SPM.BookkeepingSponge()])
            ver["obs_n"] += 1; ver["obs_bad"] += (o["_sig"] != a["_sig"]) or (not o["bk_conservation_ok"]) or (not o["bk_levy_matches_model"])
        r = {x: a.get(x, "") for x in KEEP}; r["cond_idx"] = ci; r["k"] = k; rows.append(r)
    return ci, rows, ver
def summarize(df):
    n = len(df); el = (df.overt == 0) & (df.dorm_alive == 0) & (df.sponge_alive == 0); res = (df.dorm_alive + df.sponge_alive) > 0
    s = dict(runs=n, shed_mean=df.shed.mean(), cleared_frac=df.cleared.sum() / max(1, df.shed.sum()), ever_dorm_frac=df.ever_dorm_cells.sum() / max(1, df.shed.sum()),
             dorm_alive_mean=df.dorm_alive.mean(), sponge_alive_mean=df.sponge_alive.mean(), p_dorm_any=(df.dorm_alive > 0).mean(), p_reservoir_any=res.mean(),
             overt_mean=df.overt.mean(), p_overt_any=(df.overt > 0).mean(), colonize_per_exit=df.ev_colonize.sum() / max(1, df.ev_exit.sum()),
             overt_pref_share=(df.overt_preferred.sum() / df.overt.sum()) if df.overt.sum() else float("nan"), p_eliminated=el.mean(),
             first_overt_month_median=float(df.first_overt_month[df.first_overt_month > 0].median()) if (df.first_overt_month > 0).any() else float("nan"),
             levy_mean=df.levy.mean(), sp_absorbed_mean=(df.sp_n_abs_circ + df.sp_n_abs_dorm).mean(), sp_released_to_overt=int(df.sp_rel_dorm_to_overt.sum()),
             census_ok=bool(df.census_ok.all()), levy_ok=bool(df.levy_ok.all()), consensus_ok=bool(df.consensus_ok.all()), sponge_ok=bool(df.sponge_ok.all()))
    for key, ser in (("overt_any", df.overt > 0), ("dorm_any", df.dorm_alive > 0), ("reservoir_any", res), ("eliminated", el)):
        lo, hi = mdb.wilson(int(ser.sum()), n); s[f"p_{key}_lo"] = lo; s[f"p_{key}_hi"] = hi
    return s
def run_experiment(name, conds, pool, nseed=500, chunk=25):
    """conds: list of (label, lever_dict, pset)."""
    f = os.path.join(OUTD, f"summary_{name}.csv")
    if os.path.exists(f): print(f"[{name}] checkpoint exists, skip", flush=True); return pd.read_csv(f)
    t0 = time.time(); tasks = [(ci, lev, ps, c, k0, min(nseed, k0 + chunk)) for ci, (lab, lev, ps) in enumerate(conds) for c in CANCERS for k0 in range(0, nseed, chunk)]
    rows = []; ver = {}
    for ci, r, v in pool.imap_unordered(_task, tasks, chunksize=1):
        rows += r; d = ver.setdefault(ci, dict(n=0, bad=0, obs_n=0, obs_bad=0))
        for kk in d: d[kk] += v[kk]
    raw = pd.DataFrame(rows); raw["experiment"] = name; raw["condition"] = raw.cond_idx.map(lambda i: conds[i][0]); raw["pset"] = raw.cond_idx.map(lambda i: conds[i][2])
    for lv in LEVERS:
        raw[lv] = raw.cond_idx.map(lambda i, lv=lv: conds[i][1].get(lv, C.NEUTRAL.get(lv)))
    srows = []
    for ci, (lab, lev, ps) in enumerate(conds):
        sub = raw[raw.cond_idx == ci]
        s = dict(experiment=name, condition=lab, pset=ps, **{lv: lev.get(lv, C.NEUTRAL.get(lv)) for lv in LEVERS}); s.update(summarize(sub))
        s.update(recon_checked=ver[ci]["n"], recon_inconsistent=ver[ci]["bad"], observer_checked=ver[ci]["obs_n"], observer_mismatch=ver[ci]["obs_bad"])
        for cn in CANCERS:
            c = sub[sub.cancer == cn]; nn = len(c)
            el = (c.overt == 0) & (c.dorm_alive == 0) & (c.sponge_alive == 0)
            for key, ser in (("overt", c.overt > 0), ("elim", el), ("dorm", c.dorm_alive > 0), ("res", (c.dorm_alive + c.sponge_alive) > 0)):
                x = int(ser.sum()); lo, hi = mdb.wilson(x, nn); s[f"p_{key}[{cn}]"] = x / nn; s[f"p_{key}_lo[{cn}]"] = lo; s[f"p_{key}_hi[{cn}]"] = hi
            s[f"pref_share[{cn}]"] = c.overt_preferred.sum() / c.overt.sum() if c.overt.sum() else float("nan")
            s[f"ever_dorm[{cn}]"] = c.ever_dorm_cells.sum() / max(1, c.shed.sum())
            oc = np.array([[int(x) for x in v.split("|")] for v in c.overt_org]).sum(axis=0) if nn else np.zeros(4)
            for j, o in enumerate(mdb.ORGANS[cn]): s[f"lesions_{o}[{cn}]"] = int(oc[j])
        srows.append(s)
    summ = pd.DataFrame(srows); raw = raw.drop(columns=["cond_idx"])
    raw.to_csv(os.path.join(OUTD, f"raw_{name}.csv.gz"), index=False, compression="gzip"); summ.to_csv(f, index=False)
    bad = sum(v["bad"] for v in ver.values()); obad = sum(v["obs_bad"] for v in ver.values())
    print(f"[{name}] {len(conds)} conditions, {len(raw)} runs, {time.time()-t0:.0f}s, recon_bad={bad}/{sum(v['n'] for v in ver.values())}, observer_mismatch={obad}/{sum(v['obs_n'] for v in ver.values())}", flush=True)
    return summ
