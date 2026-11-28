#!/usr/bin/env python3
"""Refined sweep on the multidb-calibrated model. Usage: python3 run_sweep.py baseline single fine timing pairs ; checkpoint = one file per experiment."""
import sys, os, itertools
from multiprocessing import Pool
import harness as H
GRIDS = {"shed_mult": [0.75, 0.5, 0.35, 0.25, 0.15, 0.1, 0.05, 0.02, 0.0], "circ_clear_mult": [1.5, 2, 3, 5, 10, 20, 40],
         "dorm_clear_mult": [2, 5, 10, 20, 30, 50, 100], "dorm_maintenance": [0.2, 0.4, 0.6, 0.8, 0.9, 0.95, 1.0],
         "organ_perm_scale": [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1], "pref_perm_scale": [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2],
         "valuation_threshold": None, "colonization_barrier": [0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]}
VT0 = H.P["salience"]["valuation_threshold"]
GRIDS["valuation_threshold"] = sorted(set(round(VT0 + d, 3) for d in (0.025, 0.05, 0.075, 0.1, 0.125, 0.15, 0.2, 0.25, 0.3, 0.4)))
LV_MS = {"shed_mult": (0.5, 0.25), "circ_clear_mult": (3, 10), "dorm_clear_mult": (5, 20), "dorm_maintenance": (0.5, 0.9),
         "organ_perm_scale": (0.6, 0.4), "colonization_barrier": (0.2, 0.5), "valuation_threshold": (round(VT0 + 0.1, 3), round(VT0 + 0.2, 3)), "pref_perm_scale": (0.5, 0.3)}
def lab(d): return "+".join(f"{k}={v}" for k, v in d.items())
def done(name): return os.path.exists(os.path.join(H.OUTD, f"{H.TAG}summary_{name}.csv"))
if __name__ == "__main__":
    which = sys.argv[1:]
    with Pool(8) as pool:
        if "baseline" in which and not done("00_baseline"):
            H.run_experiment("00_baseline", [("baseline", {})], pool, nseed=int(os.environ.get("ORO_NSEED_BASE", 2000)))
        if "single" in which and not done("01_single_lever"):
            conds = [("baseline", {})] + [(f"{lv}={v}", {lv: v}) for lv, vs in GRIDS.items() for v in vs]
            H.run_experiment("01_single_lever", conds, pool)
        if "timing" in which and not done("03_timing"):
            sets = {"valuation_threshold+0.1": {"valuation_threshold": round(VT0 + 0.1, 3)}, "organ_perm_scale=0.4": {"organ_perm_scale": 0.4},
                    "dorm_clear_mult=20": {"dorm_clear_mult": 20}, "shed_mult=0.25": {"shed_mult": 0.25}, "colonization_barrier=0.3": {"colonization_barrier": 0.3},
                    "bundle_moderate": {"shed_mult": 0.5, "circ_clear_mult": 3, "dorm_clear_mult": 5, "dorm_maintenance": 0.5, "organ_perm_scale": 0.7, "valuation_threshold": round(VT0 + 0.1, 3)}}
            conds = [("baseline", {})]
            for nm, lv in sets.items():
                for st in (1, 6, 12, 24, 36, 60, 84, 108):
                    d = dict(lv); d["start_month"] = st; conds.append((f"{nm}@start{st}", d))
            H.run_experiment("03_timing", conds, pool)
        if "pairs" in which and not done("04_pairs"):
            conds = [("baseline", {})]
            for a, b in itertools.combinations(LV_MS, 2):
                for ia, ib in ((0, 0), (1, 1)):
                    d = {a: LV_MS[a][ia], b: LV_MS[b][ib]}; conds.append((lab(d), d))
            conds += [(f"{lv}={v}", {lv: v}) for lv, vv in LV_MS.items() for v in vv]   # singles at the pair settings, for Bliss
            H.run_experiment("04_pairs", conds, pool)
        if "sens" in which and not done("01_single_lever"):     # reduced single-lever sweep for sensitivity parameter sets (ORO_TAG set)
            conds = [("baseline", {})] + [(f"{lv}={v}", {lv: v}) for lv, vs in GRIDS.items() for v in vs[::2]]
            H.run_experiment("01_single_lever", conds, pool)
