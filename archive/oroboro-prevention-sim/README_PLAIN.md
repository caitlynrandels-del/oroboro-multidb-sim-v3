# Plain-language summary (speculative modeling only)

**What this is.** A computer "toy world" that follows cancer cells that leave a primary tumor, through the bloodstream, into organs, and tracks what happens to them over 10 years (120 months). It is a model built from your Oroboro ideas. It is **not** medicine, not a prediction about any person, and not a treatment. The "levers" below are just dials in the model.

**What happens in the model.**
1. A primary tumor keeps shedding cells (about 240 over 10 years).
2. Most cells are removed in the bloodstream (about 94.5% are cleared).
3. A few reach an organ. Each cancer prefers a certain organ (prostate and breast → bone, lung and melanoma → lung, colorectal → liver), and cells settle there more easily.
4. Cells that settle go to sleep (dormant). On average about 10 stay asleep at the end.
5. Now and then a sleeping cell tries to wake up (a "spontaneous exit attempt"). Occasionally one succeeds in forming a tumor (an "overt colonization"). That is rare: about 1 in 5 runs has one, and about 95% of them are in the preferred organ.

**How it uses your Oroboro pieces.**
- *State reduction*: every cell is handled as its own small independent piece with its own random numbers. The system can be run whole or split into 4 groups that only share a short monthly summary. Both give identical results (checked 19,360 times; 0 mismatches). That is the "process separately, recombine, check it matches" idea.
- *Levy weights*: every event adds weight (cleared +1, shed +7, failed attempt +2, wake-up attempt +4, successful colonization +14). The totals are rechecked against the event counts.
- *Salience and homeostasis*: before a cell settles or wakes up, a checkpoint scores it (novelty, fit, coherence, resemblance to the origin). High score: allowed. Middle: held back. Low: recycled (removed). When many cells are active the checkpoint gets stricter (0.65 → 0.85).
- *Nexus, Dictator/Transcriber, Genesis*: a registry and monthly log, a written chronicle of key events, and an origin record that every cell traces back to.
- *Mesh consensus*: a colonization only counts if three records agree (event ledger, organ heat-trace, final census).
- *Isolation and reconcile*: when one group is cut off for 41 months, the results drift in about 80% of runs; once it reconnects and is replayed, all 500 test runs match again.

**The dials I turned (every one tested over 500 random seeds × 5 cancers).**
1. Shedding rate (how many cells leave the tumor).
2. Clearance in the bloodstream.
3. Clean-up of dormant cells.
4. Dormancy "hold" (how hard it is for a sleeping cell to wake).
5. How welcoming all organs are.
6. How welcoming the preferred organ alone is.
7. Checkpoint strictness (the salience threshold).
8. A growth barrier (how hard it is for a woken cell to form a tumor).
9. When the dial is turned (month 1 up to month 108).

**What worked, in plain terms.**
- *Stopping tumors from forming is easy; clearing out sleeping cells is hard.* The dormancy hold (0.94 or more) and the growth barrier (+0.5) bring "any tumor" under 1% of runs, but the sleeping cells are still there (~10.6).
- *Single dials that clear nearly everything* (no tumors and no sleeping cells in at least 94% of runs): cut shedding to 1% of normal; make organs only 20% as welcoming; raise the checkpoint strictness from 0.65 to about 0.875–0.90; or boost sleeping-cell clean-up about 100×. Smaller doses of these help in proportion but do not finish the job.
- *Bloodstream clearance* barely helps on its own because it is already high (it tops out at 99%/month in the model). Even at the maximum, only 2% of runs ended clean.
- *Making only the preferred organ less welcoming* just moves the rare tumors to other organs (about 1% floor).
- *Combinations*: two dials get there only if one is the strict checkpoint (checkpoint 0.85 + sleeping-cell clean-up ×20 → 98.9% of runs clean; checkpoint 0.85 + organ welcome ×0.4 → 98.9%). Without the checkpoint, you need three strong dials (clean-up ×20 + organ welcome ×0.4 + preferred organ ×0.3 → 96.9%; shedding ×0.25 + clean-up ×20 + organ welcome ×0.4 → 95.8%). Many moderate dials together (four, five, or six at moderate strength) did not do it (best 85.6%).
- *Timing*: earlier is better. A moderate bundle of six dials cleaned 87% of runs if on from month 1, 70% from month 36, 40% from month 60, and 0% from month 108. Cells that have already settled stay.
- *Tipping points and diminishing returns*: the checkpoint has a sharp transition between 0.70 and 0.85 (0.6% → 86% clean); all-organ welcome tips between ×0.45 and ×0.2; shedding and sleeping-cell clean-up improve steadily but each extra step gives less (clean-up ×5 cuts the sleeping cells by 65%, ×20 by 92%, ×50 by 97%). Prostate is hardest because its preferred organ is very welcoming.

**Things to keep in mind.**
- The checkpoint dial is strong because of how I wired the gate (from your salience rules); it is a modeling choice, not evidence about biology.
- All rates were calibrated by me to produce "high clearance, small sleeping reservoir, rare tumors in the preferred organ". They are not measured numbers. The effect sizes would change with a different calibration.
- "Eliminated" means no tumor and no sleeping cell at month 120; cells still in the bloodstream in the last months are not counted (about 2 on average at baseline).
- The levers are abstract model settings, not therapies, drugs, or medical advice.
- Levy totals here (≈1,900) are dominated by the +7 per shed cell, so they cannot be compared with the paper's table (30–71) from the earlier sim.

**Files** (all in `/workspace/oroboro-prevention-sim/`)
- `README_PLAIN.md` (this file), `ITERATION_LOG.md` (every step and numbers), `REPO_REVIEW.md` (all 27 repos and mechanisms found).
- Code: `oro_cascade.py` (the simulation), `params.json`, `harness.py`, `run_all.py`, `audit.py`, `analyze.py`.
- Raw per-run data: `data/raw_00_baseline.csv`, `raw_01_single_lever.csv`, `raw_02_fine_tipping.csv`, `raw_03_timing.csv`, `raw_04_pairs.csv`, `raw_05_triples.csv`, `raw_06_quads_and_all.csv` (1,210,000 runs total). Combined: `data/COMBINED_all_runs_raw.csv.gz`.
- Summaries: `data/summary_00 … summary_06_*.csv` (one row per condition), combined `data/COMBINED_all_condition_summaries.csv` and `data/COMBINED_all_condition_summaries_with_targets.csv`.
- Analysis outputs: `data/results_single_lever_thresholds.json`, `results_dose_response_single_levers.csv`, `results_per_cancer_single_lever.csv`, `results_timing.csv`, `results_pair_synergy.csv`, `results_combos_meeting_target_both.csv`, `results_combo_counts_by_size.json`.
- Audit: `data/audit_summary.json`, `audit_chronicle_<cancer>.txt` (Dictator chronicles), `audit_eventlog_<cancer>.csv`, `isolation_test.csv`, `isolation_test_summary.csv`; logs `data/log_*.txt`.
- Charts: `charts/01_baseline.png`, `02_single_lever_dose_response.png`, `03_tipping_points_per_cancer.png`, `04_timing.png`, `05_combinations.png`, `06_diminishing_returns.png`.
- Cloned GitHub repos: `repos/` (read-only copy, `repos.json`, `names.txt`).
