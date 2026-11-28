# ITERATION_LOG: Phase 2 (parameter calibration and sensitivity analysis)

All times in this log are America/Los_Angeles (Pacific Time). File mtimes and `date` on the box are UTC (PT = UTC−8). Model file `oro_cascade.py` is byte-identical to the original
(`/workspace/oroboro-prevention-sim/oro_cascade.py`, SHA-256 5cef3c42…4bcb). Only parameter values change.

## 0. Setup
- Copied the original harness/run_all/analyze/audit/params.json from `/workspace/oroboro-prevention-sim/`.
- An earlier attempt (archived in `prior_attempt_archive/`) had edited `oro_cascade.py` to read a per-type `shed_rate`.
  That edit was **reverted** so that the mechanism code is unchanged. Per-type values are now handled outside the model:
  `pcfg.py` builds one parameter dict per tumor type by merging `P["cancers"][type]["overrides"]` onto a copy of P.
- `harness.py` / `audit.py` patched only to pass the per-type view (`V[cancer]`) instead of the global P, to read
  `params_calibrated.json` (or `$ORO_PARAMS`), and to prefix output files with `$ORO_TAG` for sensitivity runs.
- `analyze.py`: chart 1 y-axis changed from 0.9–1.0 to 0–1 and its title made neutral (the cleared share is now ~0.5, not ~0.95).

## 1. Initial evaluation (2,000 runs/type, starting guesses)
- Starting guesses: circ_clear_p 0.24, arrest_p 1.0 (Meng), shed 0.08/month, exit_p 0.03, preferred perm 0.95.
- Result: circulation loss ≈ 0.60 (target 0.179). Buffered cells stay in circulation and are re-exposed to clearance every month,
  so per-month clearance must be far smaller than the per-pass loss. Ever-dormant ≈ 0.21–0.23 (target 0.361); breast DTC 0.70 (target 0.306).

## 2. main_MSK calibration (10 damped rounds × 6,000 runs/type, final 20,000 runs/type; 340 s)
- Converged: circ_clear_p 0.0121, shed_rate 0.0212/month (≈2.55 cells per 120-month run, was ≈240), seed_threshold → 0 (lower bound).
- Residual misfit: pooled ever-dormant fraction plateaus at ≈0.285 even at seed_threshold = 0 (structural ceiling under the
  salience gate: a share of arrested cells is recycled by the gate before they can seed; the gate is kept unchanged).
- Lung exit_p rises to 2.16 (the wake hazard is capped at 1/month inside the model) and incidence reaches 0.157 vs target 0.1646 (inside range 0.135–0.196).
- Lung organ_permissiveness.bone sits at the cap 0.931.

## 3. Experiments on main_MSK (data/)
00 baseline 6 s, 01 single 222 s, 02 fine 188 s, 03 timing 230 s, 04 pairs 442 s, 05 triples 490 s, 06 quads 663 s, then audit (isolation 100 seeds/type). Wall clock about 5:41–6:18 PM PT, 24 Nov 2026. 484 conditions, 1,210,000 runs, 19,360 recon checks, 0 inconsistencies. MAIN_DONE in `data/run_main.log`.

## 4. alt_RII calibration v1: oscillation (superseded)
- Prostate lung share oscillated (TVD 0.10 → 0.07 → 0.18 → … → 0.285 at final). Cause: the target lung share (0.046) needs perm close to the
  0.42 colonization threshold where the share responds steeply; a damping exponent of 0.35 overshoots.
- Archived: `data/calibration/superseded/*_v1_oscillating.json`.
- v2: per-scenario option perm_exp 0.2, adaptive halving of a type's step when its TVD increases, 16 rounds. main_MSK unaffected (defaults unchanged, already converged; TVD ≤ 0.019).


## 5. alt_RII v2 finished (1,420 s; about 6:27 PM PT, 24 Nov 2026)
- 16 adaptive rounds + final 20,000 runs/type. Prostate TVD 0.0184 (v1 was 0.285). All organ TVDs ≤ 0.0184; incidence and breast DTC on target; ever-dormant still ~0.276.
- Preferred organs under Riihimäki weights: Lung and Melanoma switch to brain; Prostate bone, ER+ Breast bone, Colorectal liver.
- Parameters: `data/calibration/params_alt_RII.json`. Fit table: `fit_quality_alt_RII.csv`.
- Lever-sweep experiments were not rerun under this scenario (not bounded).

## 6. sens_shed2 finished (2,172 s; about 6:28 PM PT)
- Shed fixed at 2.0. Incidence still matched (`exit_p` ~0.002–0.006). circ_clear_p hits the 0.01 floor; circulation loss 0.291 vs 0.179; ever-dormant 0.090 vs 0.361; breast P(DTC) ≈ 1.0 vs 0.306. Overt-per-shed falls to ~2–7×10⁻⁴, near the Luzzi check.
- Remaining planned calibrations (`sens_dormclr_lo/hi`, `sens_dtc_m12`, `sens_inc_lo/hi`) were not started. The chain had just opened `sens_dormclr_lo` and was stopped to stay inside the ~15-minute remaining-work bound. A 2,000-run prefix check on the main parameters was done instead for month-12 DTC: p_dtc = 0.0525 (vs 0.306 at month 120).
- `run_sens.sh` (baseline / single / timing under each alternate parameter file) was stopped before it could launch; those experiment reruns were not bounded (~1+ hour).

## 7. Analysis and writeups (about 6:22–6:35 PM PT)
- `python3 analyze.py` wrote combined CSVs, threshold/combo/timing/synergy results, and `charts/01`–`06`. Chart 1 y-limit had already been widened to 0–1.
- Fit-quality CSVs regenerated for main_MSK, alt_RII v2, and sens_shed2 (`data/calibration/fit_quality_*.csv`).
- `params_provenance.csv` (40 rows) already matched `params_calibrated.json` (main_MSK) and was left as-is; the alt_RII row already points at `data/calibration/params_alt_RII.json` (now the v2 file).
- Wrote `CALIBRATION.md`, `RESULTS_SUMMARY.md`, `README_PLAIN.md`, and this log continuation.

## 8. Deliverable checklist
- [x] params_provenance.csv
- [x] params_calibrated.json (copy of main_MSK)
- [x] CALIBRATION.md
- [x] data/ raw + summaries for main 00–06, plus combined and results_* ; calibration params/logs/fit tables
- [x] charts/ 01–06
- [x] ITERATION_LOG.md
- [x] README_PLAIN.md
- [x] RESULTS_SUMMARY.md
- [partial] sensitivity experiment reruns and dormclr / dtc_m12 / inc_lo / inc_hi calibrations — not run (unbounded)
