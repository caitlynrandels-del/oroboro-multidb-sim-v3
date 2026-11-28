# ITERATION_LOG.md (v3 multi-database + sponge run, 26 Nov 2026; times PT)

1. **3:32 PM. Setup.** New folder `/workspace/oroboro-multidb-sim-v3/`. Copied code, raw public files and source notes from the stopped attempt v2. Removed two 118-byte failed DepMap figshare responses (HTTP 403 bodies). Nothing from the stopped attempts' calibration or simulation was reused.
2. **3:34 PM. Re-verification.**
   - Endpoint re-check saved to `sources/access_check/`. MetaTropismDB is still down (500 / timeout).
   - Rebuilt every target table from the raw files with `msk_met_deep.py`, `metmap_aggregate.py`, `metsdb_aggregate.py`, `tcga_seer_aggregate.py` and `build_targets.py`. All 11 target files are byte-identical to the stopped attempt's build.
   - Re-verified 23 PubMed IDs via E-utilities.
3. **3:35–3:50 PM. Model v3.**
   - `oro_cascade.py` gained the biological sponge (cell state SPONGE), read-only observer hooks, ever-dormant tracking and the optional domain layers (`layers.py`). New modules: `sponge.py` (bookkeeping sponge + biological defaults) and `background.py` (4 background processors from the user's repos).
   - Checks:
     - sponge-off output identical to the v2 model (300/300 runs, per-cell signature);
     - observers on/off identical (100/100);
     - sponge-on whole vs 4-part reconciliation consistent (30/30);
     - layers absent: identical to the pre-layer code (300/300);
     - each layer whole vs 4-part consistent (800/800 at 20× shedding);
     - the heat layer changed 0/100 runs (observer), and every other layer changed runs.
4. **3:38 PM. Calibration attempt 1 (superseded).** The `multidb_main` iteration was unstable. The checkpoint (valuation threshold) took a large step from 0.487 to 0.364 while frailty shape k fell to 0.023, and the pooled ever-dormant fraction jumped from 0.224 to 0.815 in one round. The final parameters were the last update, not the best one. Archived in `data/calibration/superseded_unstable/`. This possible checkpoint "cliff" is followed up in experiment 09 (checkpoint profile).
5. **3:45 PM. Calibration attempt 2 (used).** Changes:
   - checkpoint step capped at ±0.03 per round;
   - frailty change capped at ×0.7–1.4 per round, floor 0.05;
   - composite loss (`fitscore.py`) logged every round;
   - final 20,000-run/type evaluation done on the **best** iterate.
6. **3:50–5:20 PM. Calibration chain** (`run_calib_chain.sh`, then `run_calib_chain2.sh` after CPU contention). Scenarios were lightened for sponge_fit, sponge_filter, nofrailty, firstsite and metmap_split (8 rounds); sens and profiles use 6 rounds. The main fit's best iterate was 5, with loss 5.02. Full results are in CALIBRATION.md.
7. **Sweeps** (`run_sweeps_chain.sh`, then `run_sweeps_chain2.sh`):
   - 01 single lever: 362,500 runs.
   - 08 ablation: 80,000.
   - 09 checkpoint profile: 68,000.
   - 03 timing: 135,000 (300 seeds).
   - 04 pairs: 354,000 (300 seeds).
   - 07 saturation: 150 seeds.
   - 00 baseline: 50,000 (2,000 seeds; started 4:44 PM PT after params_sponge_filter existed).
   - 05 sensitivity: started 5:17 PM PT (300 seeds).

   All verification counters were 0.
8. **Analysis fixes.**
   - Ablation flags now use a basic bootstrap interval, plus a paired-difference CI for TVD.
   - `novelty()` was moved above `__main__`, which caused a KeyError.
   - Added `novelty_paired()`: paired onset-dependence CIs and the ceiling decomposition.
   - data_reference_table now includes the actual multi-organ calibration target rows: 5 rows, frac_ge2_among_any_model_organ, Wilson CIs.
   - params_provenance.csv is built by `code/build_provenance.py`.
9. **Interruptions** (system, at about 4:31 PM and about 5:20 PM PT). Nothing was restarted or killed. Work resumed from checkpoints.
10. **5:23–5:24 PM PT. Update-handling routine.** Added `code/update_sequence.py` and wired it into calibrate_v3's parameter write and the params_calibrated.json write. A watcher handles the outputs of the pre-existing calibration process, which could not be hot-patched. Retroactive pass: 14 files verified, 0 corrections. LIVE at 5:24:17 PM PT.
11. **5:25 PM PT. Draft 1** of RESULTS_SUMMARY, README_PLAIN, CALIBRATION and UPDATE_SEQUENCE, and zip v1, written before the remaining jobs finished (robustness against interruptions).
12. **About 5:27 PM PT. Calibration chain finished** (CHAIN_DONE). The profile_shed2.0 output went through the update routine via the watcher. profile_shed0.5 was written about 20 s before go-live, so it was passed through afterwards.
13. **5:31 PM PT. Final analysis and charts.** Ran the full `analyze_v3.py` (all steps) and `charts_v3.py` (12 charts), rebuilt params_provenance.csv, and re-ran the retroactive update-sequence pass: 16 + 1 files verified, 0 corrections. Total runs across sweeps: 1,364,500, with 0 reconciliation or observer failures.
14. **5:35 PM PT. Final docs and zip v2.**
