# Iteration log – Oroboro whole-system cascade + prevention-lever sweeps
Speculative modeling only. Levers are abstract model parameters, not therapies. No clinical claims.
Runs were done on the box (8 cores). A job was interrupted once during the last sweep; the sweep had already finished writing its files when I resumed, so nothing was re-run. Every sweep point uses **500 seeds × 5 cancers = 2,500 runs** (seeds = cancer-seed×1000 + k, so every cancer has its own distinct seed series and every condition reuses the same random draws).

## A. Build and calibration
| # | Step | Result |
|---|---|---|
| 1 | GitHub review: 27 public repos cloned over HTTPS (`REPO_REVIEW.md`). | Mechanisms located: state reduction, relay chunking/isolation, delta reconciliation, Levy (+4 exit from corrected sim), Nexus, Transcriber/Dictator, Genesis, Salience Engine, homeostasis threshold bump, Garden of Thresholds, mesh consensus. |
| 2 | Wrote `oro_cascade.py`: continuous shedding → circulation → clearance → arrest in an organ → dormancy → reawakening → colonization, with a salience gate and homeostasis load, per-cell counter-based random numbers, parts + peer summaries, reconciliation. | First run: 5 cancers ran in 0.1 s; census, Levy and consensus checks passed. |
| 3 | Seeding threshold 0.10 never rejected a cell (0 failed seedings). | Raised `seed_threshold` to 0.15 (about 0.5 cells per run now fail to seed). |
| 4 | Calibrate reawakening rate `exit_p` so colonization is rare: 0.02 → P(any overt)=35–82% (too common); 0.008 → 17–51%; **0.005 → 10–40%**. | Chosen `exit_p=0.005`. |
| 5 | Check partition-independence: 200 runs, whole system vs 4 parts. | 0 inconsistencies. (Later 19,360 checks across all conditions: 0 inconsistencies.) |
| 6 | Audit run with event log: the Genesis "history closes" check failed. | Bug: recycled/exit/colonize/fail events logged local array indices instead of cell ids, so the Genesis "history closes" check failed. Fixed. Now Levy-from-events = Levy ledger and Genesis closure is True for all 5 cancers. |
| 7 | Isolation test (part 1 cut off months 20–60, then reconciled): `data/isolation_test.csv`. | Before reconciliation the isolated run differs from the whole system in 74–85% of runs per cancer; after re-sync (replay) 500/500 are consistent again. |

**Baseline (calibrated, 2,500 runs)**: ≈240 cells shed per 10 years; 94.5% cleared; residual dormant ≈10.4 cells (≈4.3% of shed; at least one in 100% of runs); overt colonizations 0.255 per run, any colonization in 21.7% of runs (95% CI 20.1–23.4%), 94.7% of them in the preferred organ; ≈2.2 cells still circulating at the end; mean Levy 1,913 (dominated by detach +7 per shed cell, so not comparable with the paper's table).

## B. Lever experiments (all 500 seeds × 5 cancers per condition; `data/summary_*.csv`)
| Experiment | What | Conditions |
|---|---|---|
| 01_single_lever | each of 8 levers alone, coarse grid | 56 |
| 02_fine_tipping | finer grids near each tipping point | 48 |
| 03_timing | lever switched on at month 1,6,12,24,36,60,84,108 (6 single levers + a moderate bundle) | 57 |
| 04_pairs | all 28 lever pairs × (moderate/moderate, strong/strong, mixed ×2) | 113 |
| 05_triples | all 56 triples at moderate and at strong | 113 |
| 06_quads_and_all | all 70 four-lever sets at moderate; all 21 five-lever sets without the salience lever at moderate; 4 "all levers" sets | 96 |
Total 484 conditions, 1,210,000 runs.

Lever settings (moderate / strong): shedding ×0.5 / ×0.25; circulating clearance ×1.3 / ×1.65 (hits the 99%/month cap near ×1.65); dormant-cell cleanup ×5 / ×20; dormancy maintenance 0.5 / 0.9; all-organ permissiveness ×0.6 / ×0.4; preferred-organ permissiveness ×0.5 / ×0.3; salience-threshold 0.75 / 0.85 (baseline 0.65); colonization barrier +0.2 / +0.5 on the fit threshold.

Targets (stated before looking at combos): overt-zero = P(any overt colonization) ≤ 1% of runs; reservoir-zero = P(any dormant cell left) ≤ 10% of runs; both = near-zero overt and reservoir. "Eliminated" = a run with no overt colony and no dormant cell at month 120 (cells still circulating in the last months are not counted).

## C. Results per lever, alone (pooled over 2,500 runs)
| Lever | Setting | Dormant mean | P(any overt) | Overt mean | P(eliminated) |
|---|---|---|---|---|---|
| baseline | – | 10.38 | 21.7% | 0.255 | 0% |
| shedding ×0.5 / ×0.25 / ×0.1 / ×0.05 / ×0.01 | | 4.77 / 2.25 / 0.75 / 0.32 / 0.07 | 9.4% / 3.0% / 0.8% / 0.1% / 0% | 0.101 / 0.031 / 0.008 / 0.001 / 0 | 0.8% / 11.9% / 52% / 75% / 94% |
| circulating clearance ×1.3 / ×1.5 / ×1.65 | | 6.80 / 5.00 / 3.85 | 12.9% / 8.6% / 6.3% | 0.139 / 0.091 / 0.064 | 0.1% / 0.6% / 2.3% |
| dormant cleanup ×5 / ×20 / ×50 / ×100 | | 3.59 / 0.83 / 0.26 / 0.06 | 9.4% / 2.9% / 0.8% / 0.2% | 0.100 / 0.030 / 0.008 / 0.002 | 2.2% / 42% / 76% / 94% |
| dormancy maintenance 0.6 / 0.8 / 0.9 / 0.95 / 1.0 | | 10.5 / 10.6 / 10.6 / 10.6 / 10.6 (unchanged) | 5.7% / 2.6% / 1.4% / 0.8% / 0% | 0.060 / 0.027 / 0.014 / 0.008 / 0 | 0% |
| all-organ permissiveness ×0.8 / ×0.6 / ×0.4 / ×0.3 / ×0.2 | | 7.77 / 5.16 / 2.28 / 0.87 / 0.05 | 11.5% / 4.3% / 0.2% / 0% / 0% | 0.126 / 0.044 / 0.002 / 0 / 0 | 0% / 0.4% / 11.8% / 48.6% / 95.2% |
| preferred-organ permissiveness ×0.7 / ×0.5 / ×0.3 | | 7.96 / 7.02 / 6.24 | 7.3% / 2.4% / 0.9% | 0.077 / 0.024 / 0.010 | 0% / 0.1% / 0.4% |
| salience threshold 0.70 / 0.75 / 0.80 / 0.85 / 0.90 | | 4.38 / 1.71 / 0.53 / 0.14 / 0.02 | 7.3% / 1.1% / 0.1% / 0% / 0% | 0.076 / 0.011 / 0.001 / 0 / 0 | 0.6% / 13.6% / 54% / 86% / 98% |
| colonization barrier +0.2 / +0.3 / +0.5 / +0.6 | | 10.4–10.6 (unchanged) | 14.6% / 7.9% / 0.6% / 0% | 0.169 / 0.088 / 0.006 / 0 | 0% |
(The 0.01 shedding point, the 0.2 permissiveness point and others are in `data/summary_02_fine_tipping.csv` and `data/results_dose_response_single_levers.csv`.)

Single-lever thresholds (`data/results_single_lever_thresholds.json`), first tested value that meets each target:
- overt-zero (≤1% of runs): shedding ×0.1; dormant cleanup ×50; dormancy maintenance 0.94; all-organ permissiveness ×0.45; preferred-organ permissiveness ×0.4; salience threshold 0.775; colonization barrier +0.5. Circulating clearance never gets there (best 6.3%).
- both near-zero: shedding ×0.01; dormant cleanup ×100; all-organ permissiveness ×0.2 (Prostate ×0.15); salience threshold 0.875 (Prostate and Colorectal 0.90). Dormancy maintenance, colonization barrier, preferred-organ permissiveness and circulating clearance cannot, alone.

## D. Combinations (`data/results_combos_meeting_target_both.csv`, `data/results_combo_counts_by_size.json`)
- Two levers reaching both targets (9 of 112 pair settings), all include the salience threshold at 0.85. Best: threshold 0.85 + dormant cleanup ×20 = 98.9%; threshold 0.85 + all-organ ×0.4 = 98.9%. Best pair without the salience threshold: shedding ×0.25 + dormant cleanup ×20 = 84.5% eliminated (not enough).
- Three levers: 26 of 112 reach both. Without the salience lever, 6 do (strong settings), e.g. dormant cleanup ×20 + all-organ ×0.4 + preferred ×0.3 = 96.9%; shedding ×0.25 + dormant cleanup ×20 + all-organ ×0.4 = 95.8%. With it: threshold 0.85 + dormant cleanup ×20 + all-organ ×0.4 = 99.96%; threshold 0.85 + all-organ ×0.4 + preferred ×0.3 = 99.8%.
- Four to six levers at **moderate** settings only: none reached the target (best four-lever 85.6%, five-lever without the threshold 74.5%). Moderate settings of many levers do not substitute for a few strong ones. (Four-to-six lever sets were not run at strong settings, so the "levers needed" bar chart in `charts/05_combinations.png` is not an apples-to-apples count.)
- All levers: moderate = 94.3% (not enough); strong = 100%. All seven without the salience threshold, strong: 99.7%.
- Interaction (observed vs. independent-product expectation, `data/results_pair_synergy.csv`): most pairs are about multiplicative (median 1.0 on the dormant reservoir). Better than multiplicative: all-organ + preferred-organ permissiveness (0.2×, because the first lever removes the organs the second would shift cells toward) and salience threshold + all-organ permissiveness (0.37–0.54×). Worse than multiplicative: salience threshold + circulating clearance (1.4×, both work through the same "clear it" route).

## E. Timing (`data/results_timing.csv`, `charts/04_timing.png`)
- A moderate six-lever bundle: eliminated 87% when on from month 1, 84% from month 12, 70% from 36, 40% from 60, 9% from 84, 0% from 108.
- Salience threshold 0.80: 54% / 32% / 8% / 1% for starts at 1 / 12 / 36 / 60.
- Dormant cleanup ×20: reservoir effect barely depends on start (0.83 dormant for any start through month 84); colonizations creep up with late starts (0.030 → 0.146 overt/run at month 84).
- Dormancy maintenance 0.8: overt rises with later start (0.027 at month 1, 0.136 at month 84); reservoir never changes.
- Earlier is better for every lever that acts on cells before they settle, because cells already settled stay.

## F. Cancer differences
Prostate is hardest (largest reservoir, preferred organ permissiveness 0.85): at salience threshold 0.85 elimination is 77% vs 92% (Lung); at all-organ ×0.3 it is 10% vs 92% (Melanoma). Colorectal and ER+ breast sit in between. Per-cancer tables: `data/results_per_cancer_single_lever.csv`.

## G. Consistency checks carried by every condition
Whole-system vs 4-part decomposed runs compared on counts, Levy, and a per-cell state signature for 40 runs per condition (19,360 checks, 0 inconsistencies). Census conservation, Levy ledger arithmetic (running total = event-count × weight, incl. +4 exit) and mesh-consensus (ledger = heat-trace = census per organ) passed in every one of the 1,210,000 runs.

## Files
See README_PLAIN.md for the list.
