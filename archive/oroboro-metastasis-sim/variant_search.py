"""Optional exploration: can clearance >=90% of disseminated events be kept while preserving the qualitative pattern?
(This is NOT the paper-table parameter set.)"""
import copy, json, itertools
from multiprocessing import Pool
import oroboro_testbed as T, robustness as R
P0 = T.load_params(); rows = []
if __name__ == "__main__":
    with Pool(8) as pool:
        for pc, pd, pcol in itertools.product((0.72, 0.90, 0.95), (0.11, 0.25, 0.40), (0.055, 0.03)):
            P = copy.deepcopy(P0); P["p_clear_given_dissemination"] = pc; P["p_dissemination_event_per_month"] = pd
            P["p_colonization_attempt_per_month"] = pcol
            s = R.summarize(R.run_batch(P, 400, 1.0, pool))
            row = dict(p_clear=pc, p_dissem=pd, p_col_attempt=pcol,
                       clearance=round(s["mean_clearance_of_disseminated_events"], 3),
                       runs_any_col=round(s["frac_runs_any_colonization"], 3),
                       col_in_pref=s["share_of_colonizations_in_preferred"] and round(s["share_of_colonizations_in_preferred"], 3),
                       runs_dormant=round(s["frac_runs_dormant_ge1"], 3),
                       set_dorm_ge4=round(s["setfrac_dormant_in_ge4_of_5"], 3),
                       set_pref_only=round(s["setfrac_clearance_and_preferred_only"], 3),
                       set_full=round(s["setfrac_full_qualitative_pattern"], 3),
                       nonstd_exit_runs=round(s["frac_runs_uses_nonstandard_exit_weight"], 3))
            rows.append(row); print(row, flush=True)
    json.dump(rows, open("results_variant_search.json", "w"), indent=1)
