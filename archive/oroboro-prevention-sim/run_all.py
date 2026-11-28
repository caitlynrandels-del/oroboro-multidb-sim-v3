import sys, itertools, json
from multiprocessing import Pool
import harness as H
from harness import LEVERS
if __name__ == "__main__":
    which = sys.argv[1:]
    with Pool(8) as pool:
        if "baseline" in which:
            H.run_experiment("00_baseline", [("baseline", {})], pool=pool)
        if "single" in which:
            grids = {
              "shed_mult": [0.75, 0.5, 0.35, 0.25, 0.15, 0.1, 0.05, 0.02, 0.0],
              "circ_clear_mult": [1.1, 1.2, 1.3, 1.4, 1.5, 1.65],
              "dorm_clear_mult": [2, 5, 10, 20, 30, 50],
              "dorm_maintenance": [0.2, 0.4, 0.6, 0.8, 0.9, 0.95, 1.0],
              "organ_perm_scale": [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2],
              "pref_perm_scale": [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2],
              "valuation_threshold": [0.75, 0.85, 0.95, 1.05, 1.2],
              "colonization_barrier": [0.05, 0.1, 0.15, 0.2, 0.3, 0.5],
            }
            conds = [("baseline", {})]
            for lv, vals in grids.items():
                for v in vals: conds.append((f"{lv}={v}", {lv: v}))
            H.run_experiment("01_single_lever", conds, pool=pool)

LV_MS = {  # (moderate, strong) abstract lever settings used for combination experiments
    "shed_mult": (0.5, 0.25), "circ_clear_mult": (1.3, 1.65), "dorm_clear_mult": (5, 20),
    "dorm_maintenance": (0.5, 0.9), "organ_perm_scale": (0.6, 0.4), "colonization_barrier": (0.2, 0.5),
    "valuation_threshold": (0.75, 0.85), "pref_perm_scale": (0.5, 0.3)}
def lab(d): return "+".join(f"{k}={v}" for k, v in d.items())
if __name__ == "__main__" and any(w in sys.argv for w in ("fine", "timing", "pairs", "triples", "quads")):
    import itertools
    which = sys.argv[1:]
    with Pool(8) as pool:
        if "fine" in which:
            fine = {
              "valuation_threshold": [0.65, 0.675, 0.70, 0.725, 0.75, 0.775, 0.80, 0.825, 0.85, 0.875, 0.90],
              "organ_perm_scale": [0.5, 0.45, 0.4, 0.35, 0.3, 0.25, 0.2, 0.15, 0.1],
              "dorm_clear_mult": [10, 20, 30, 40, 50, 75, 100],
              "dorm_maintenance": [0.9, 0.92, 0.94, 0.96, 0.98, 1.0],
              "colonization_barrier": [0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7],
              "shed_mult": [0.2, 0.15, 0.1, 0.075, 0.05, 0.03, 0.01]}
            conds = [("baseline", {})] + [(f"{lv}={v}", {lv: v}) for lv, vs in fine.items() for v in vs]
            H.run_experiment("02_fine_tipping", conds, pool=pool)
        if "timing" in which:
            bundle = {"shed_mult": 0.5, "circ_clear_mult": 1.3, "dorm_clear_mult": 5, "dorm_maintenance": 0.5,
                      "organ_perm_scale": 0.7, "valuation_threshold": 0.75}
            sets = {"valuation_threshold=0.80": {"valuation_threshold": 0.80}, "organ_perm_scale=0.4": {"organ_perm_scale": 0.4},
                    "dorm_clear_mult=20": {"dorm_clear_mult": 20}, "dorm_maintenance=0.8": {"dorm_maintenance": 0.8},
                    "shed_mult=0.25": {"shed_mult": 0.25}, "circ_clear_mult=1.5": {"circ_clear_mult": 1.5},
                    "bundle_moderate": bundle}
            conds = [("baseline", {})]
            for nm, lv in sets.items():
                for st in (1, 6, 12, 24, 36, 60, 84, 108):
                    d = dict(lv); d["start_month"] = st; conds.append((f"{nm}@start{st}", d))
            H.run_experiment("03_timing", conds, pool=pool)
        if "pairs" in which:
            conds = [("baseline", {})]
            for a, b in itertools.combinations(LV_MS, 2):
                for ia, ib in ((0, 0), (1, 1), (0, 1), (1, 0)):
                    conds.append((lab({a: LV_MS[a][ia], b: LV_MS[b][ib]}), {a: LV_MS[a][ia], b: LV_MS[b][ib]}))
            H.run_experiment("04_pairs", conds, pool=pool)
        if "triples" in which:
            conds = [("baseline", {})]
            for t in itertools.combinations(LV_MS, 3):
                for ix in (0, 1):
                    d = {k: LV_MS[k][ix] for k in t}; conds.append((lab(d), d))
            H.run_experiment("05_triples", conds, pool=pool)
        if "quads" in which:
            conds = [("baseline", {})]
            for t in itertools.combinations(LV_MS, 4):
                d = {k: LV_MS[k][0] for k in t}; conds.append((lab(d), d))
            for t in itertools.combinations([k for k in LV_MS if k != "valuation_threshold"], 5):
                d = {k: LV_MS[k][0] for k in t}; conds.append((lab(d), d))
            conds.append(("ALL8_moderate", {k: v[0] for k, v in LV_MS.items()}))
            conds.append(("ALL8_strong", {k: v[1] for k, v in LV_MS.items()}))
            conds.append(("ALL7_nogate_moderate", {k: v[0] for k, v in LV_MS.items() if k != "valuation_threshold"}))
            conds.append(("ALL7_nogate_strong", {k: v[1] for k, v in LV_MS.items() if k != "valuation_threshold"}))
            H.run_experiment("06_quads_and_all", conds, pool=pool)
