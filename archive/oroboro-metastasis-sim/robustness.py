#!/usr/bin/env python3
"""Baseline sketch run, seed-robustness of the paper pattern, and a +/-20% sensitivity sweep."""
import json, copy, os, statistics as st
from multiprocessing import Pool
import oroboro_testbed as T
P0 = T.load_params()
NAMES = list(P0["cancers"])

def one(args):
    j, seed, P, scale_pref = args
    name = NAMES[j]; perm = dict(P["cancers"][name]["organ_permissiveness"])
    if scale_pref != 1.0:
        pref = max(perm, key=perm.get); perm[pref] *= scale_pref
    r = T.run_cancer(name, perm, seed, P)
    r["colonized_organs_pref"] = [o == r["preferred_organ"] for o in r["colonized_organs"]]
    del r["colonized_organs"]
    return j, seed, r

def summarize(runs):
    """runs: list of (j, seed, res) -> per-run metrics + set-level pattern (set k = seeds 5k..5k+4)"""
    by_set = {}
    m = dict(n=len(runs))
    clr = [r["cleared"]/max(1, r["cleared"]+r["detached"]) for _, _, r in runs]
    m["mean_clearance_of_disseminated_events"] = st.mean(clr)
    m["frac_runs_clearance_gt_half"] = st.mean(c > 0.5 for c in clr)
    m["frac_runs_clearance_ge_90"] = st.mean(c >= 0.9 for c in clr)
    m["frac_runs_any_colonization"] = st.mean(r["overt_mets"] > 0 for _, _, r in runs)
    m["mean_overt"] = st.mean(r["overt_mets"] for _, _, r in runs)
    m["frac_runs_colonization_only_preferred"] = st.mean(r["overt_mets"] == r["preferred_mets"] for _, _, r in runs)
    tot = sum(r["overt_mets"] for _, _, r in runs); pm = sum(r["preferred_mets"] for _, _, r in runs)
    m["share_of_colonizations_in_preferred"] = pm/tot if tot else None
    m["frac_runs_dormant_ge1"] = st.mean(r["high_dormancy"] > 0 for _, _, r in runs)
    m["mean_high_dormancy"] = st.mean(r["high_dormancy"] for _, _, r in runs)
    m["frac_runs_overt_le1"] = st.mean(r["overt_mets"] <= 1 for _, _, r in runs)
    m["frac_runs_levy_coherent"] = st.mean(r["reconcile"]["coherent"] for _, _, r in runs)
    m["frac_runs_uses_nonstandard_exit_weight"] = st.mean(r["exit_attempts"] > 0 for _, _, r in runs)
    m["frac_runs_levy_equals_std4_formula"] = st.mean(r["levy"] == r["reconcile"]["std4_levy"] for _, _, r in runs)
    for j, s, r in runs: by_set.setdefault(s//5, {})[j] = r
    sets = [v for v in by_set.values() if len(v) == 5]
    def pat(v):
        return (all(r["cleared"] > r["detached"] for r in v.values()) and
                all(r["overt_mets"] == r["preferred_mets"] for r in v.values()))
    m["n_sets"] = len(sets)
    m["setfrac_clearance_and_preferred_only"] = st.mean(pat(v) for v in sets)
    m["setfrac_dormant_in_exactly_4_of_5"] = st.mean(sum(r["high_dormancy"] > 0 for r in v.values()) == 4 for v in sets)
    m["setfrac_dormant_in_ge4_of_5"] = st.mean(sum(r["high_dormancy"] > 0 for r in v.values()) >= 4 for v in sets)
    m["setfrac_full_qualitative_pattern"] = st.mean(pat(v) and sum(r["high_dormancy"] > 0 for r in v.values()) == 4 for v in sets)
    m["setfrac_full_pattern_and_some_colonization_in_3"] = st.mean(
        pat(v) and sum(r["high_dormancy"] > 0 for r in v.values()) == 4 and sum(r["overt_mets"] > 0 for r in v.values()) == 3 for v in sets)
    return m

def run_batch(P, nsets, scale_pref=1.0, pool=None):
    jobs = [(j, 5*k + j, P, scale_pref) for k in range(nsets) for j in range(5)]
    return pool.map(one, jobs, chunksize=50)

if __name__ == "__main__":
    out = {}
    # ---- sketch baseline (200 seeds)
    sk = [T.sketch_port(s, P0) for s in range(200)]
    out["sketch_baseline"] = dict(n_seeds=200, mean_detached=st.mean(x["detached"] for x in sk),
        mean_levy=st.mean(x["levy"] for x in sk), cleared_frac=0.0, dormant_frac=0.0, colonized_frac=0.0)
    with Pool(8) as pool:
        # ---- robustness on final (=original) params, 1000 seed-sets x 5 cancers
        runs = run_batch(P0, 1000, 1.0, pool)
        out["robustness_1000_sets"] = summarize(runs)
        per = {}
        for j, name in enumerate(NAMES):
            rs = [x for x in runs if x[0] == j]
            tab = P0["paper_table"][name]
            m = summarize(rs) if False else None
            per[name] = dict(
                n=len(rs),
                exact_row_match=st.mean(T.row_matches(r, tab) for _, _, r in rs),
                overt_equals_table=st.mean(r["overt_mets"] == tab["overt"] for _, _, r in rs),
                dormant_equals_table=st.mean(r["high_dormancy"] == tab["dormant"] for _, _, r in rs),
                levy_equals_table=st.mean(r["levy"] == tab["levy"] for _, _, r in rs),
                any_colonization=st.mean(r["overt_mets"] > 0 for _, _, r in rs),
                colonization_only_preferred=st.mean(r["overt_mets"] == r["preferred_mets"] for _, _, r in rs),
                share_in_preferred=(lambda a, b: a/b if b else None)(sum(r["preferred_mets"] for _, _, r in rs), sum(r["overt_mets"] for _, _, r in rs)),
                dormant_ge1=st.mean(r["high_dormancy"] > 0 for _, _, r in rs),
                clearance_gt_half=st.mean(r["cleared"] > r["detached"] for _, _, r in rs),
                mean_levy=st.mean(r["levy"] for _, _, r in rs),
                mean_overt=st.mean(r["overt_mets"] for _, _, r in rs),
                mean_dormant=st.mean(r["high_dormancy"] for _, _, r in rs))
        out["per_cancer_1000_seeds"] = per
        # ---- sensitivity (+/-20%, 400 sets each)
        knobs = [("p_dissemination_event_per_month",), ("p_clear_given_dissemination",), ("p_colonization_attempt_per_month",),
                 ("p_colonization_accept",), ("fit_threshold_preferred",), ("fit_threshold_other",),
                 ("dormancy", "exit_rate"), ("dormancy", "fail_gain"), ("PREF_PERM",), ("n_cells",)]
        sens = {}
        for k in knobs:
            for f in (0.8, 1.2):
                P = copy.deepcopy(P0); sp = 1.0
                if k == ("PREF_PERM",): sp = f
                elif len(k) == 1:
                    P[k[0]] = P[k[0]]*f if k[0] != "n_cells" else int(P[k[0]]*f)
                else: P[k[0]][k[1]] *= f
                if k == ("p_clear_given_dissemination",): P[k[0]] = min(1.0, P[k[0]])
                s = summarize(run_batch(P, 400, sp, pool))
                sens[f"{'.'.join(k)} x{f}"] = s
                print("sens", k, f, round(s["mean_clearance_of_disseminated_events"], 3), round(s["frac_runs_any_colonization"], 3),
                      round(s["frac_runs_dormant_ge1"], 3), round(s["setfrac_full_qualitative_pattern"], 3), flush=True)
        # also clearance sweep to show what 'high clearance >=90%' would need
        for pc in (0.80, 0.90, 0.95):
            P = copy.deepcopy(P0); P["p_clear_given_dissemination"] = pc
            s = summarize(run_batch(P, 400, 1.0, pool)); sens[f"p_clear={pc}"] = s
            print("clear sweep", pc, round(s["mean_clearance_of_disseminated_events"], 3), round(s["frac_runs_dormant_ge1"], 3),
                  round(s["setfrac_full_qualitative_pattern"], 3), flush=True)
        sens["_baseline_400sets"] = summarize(run_batch(P0, 400, 1.0, pool))
        out["sensitivity_400_sets_each"] = sens
    json.dump(out, open(os.path.join(T.HERE, "results_robustness.json"), "w"), indent=1)
    print(json.dumps(out["sketch_baseline"], indent=1))
    print(json.dumps(out["robustness_1000_sets"], indent=1))
    print(json.dumps(out["per_cancer_1000_seeds"], indent=1))
