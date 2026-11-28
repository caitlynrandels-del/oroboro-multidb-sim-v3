# RESULTS_SUMMARY.md

Data-calibrated rerun of the same experiment set as `/workspace/oroboro-prevention-sim/`, using `params_calibrated.json` (`main_MSK`). Model structure is unchanged. Numbers are model behavior over 500 seeds × 5 tumor types per condition (2,500 runs/condition) unless noted. This is not a clinical or treatment recommendation.

Comparison baseline: the earlier hand-set run in `/workspace/oroboro-prevention-sim/data/` (same 484 conditions, 1,210,000 runs, same targets T_overt0 / T_res0 / T_both / T_both_strict).

## 1. Inventory

- Conditions: 484 (461 unique labels; baseline is repeated across experiments), 1,210,000 runs.
- Experiments 00–06: baseline, single-lever, fine tipping, timing, pairs, triples, quads-and-all. Same grids and lever settings as the hand-set run.
- Reconciliation checks: 19,360 paired whole vs decomposed runs, **0 inconsistencies**. Census, Levy, and mesh-consensus flags all true in every summary row.
- Isolation test: 100 seeds × 5 types, part 1 isolated months 20–60; 5–9% of runs had a pre-reconcile census difference (34/500), **500/500 consistent after replay**. (Hand-set: 74–85% pre-reconcile drift, also 500/500 after. Drift is rarer now because events are sparse.)
- Charts: `charts/01_baseline.png` … `06_diminishing_returns.png`.
- Runtime of the main set: about 37 minutes wall-clock (roughly 5:41–6:18 PM PT, 24 Nov 2026).

## 2. Calibrated baseline (experiment 00; 2,500 runs)

| Quantity | Hand-set | Data-calibrated | 95% CI (calibrated) |
|---|---|---|---|
| Mean cells shed / run | 239.9 | 2.554 | — |
| Share of shed cells cleared | 0.945 | 0.524 | — |
| Mean dormant cells at month 120 | 10.38 | 0.330 | — |
| P(any dormant at month 120) | 1.000 | 0.272 | 0.255–0.289 |
| Mean circulating cells at month 120 | 2.21 | 0.656 | — |
| Mean overt lesions / run | 0.255 | 0.229 | — |
| P(any overt) | 0.217 | 0.195 | 0.180–0.211 |
| Share of overt lesions in the preferred organ | 0.947 | 0.370 | — |
| P(eliminated): no overt and no dormant | 0.000 | 0.600 | — |
| P(no live disseminated cell, incl. circulating) | 0.000 | 0.342 | — |
| Mean Levy weight | 1,913 | 24.6 | — |

Per-type P(any overt) / P(eliminated) / mean dormant (calibrated baseline, 500 seeds each):

| Type | P(overt) hand-set | P(overt) calibrated | P(eliminated) cal. | Mean dormant cal. | Preferred-organ share of overt |
|---|---|---|---|---|---|
| Prostate | 0.396 | 0.048 | 0.648 | 0.444 | 0.50 |
| ER+ Breast | 0.210 | 0.138 | 0.616 | 0.376 | 0.38 |
| Lung | 0.136 | 0.340 | 0.554 | 0.208 | 0.30 |
| Melanoma | 0.100 | 0.208 | 0.600 | 0.336 | 0.42 |
| Colorectal | 0.244 | 0.240 | 0.582 | 0.284 | 0.41 |

Pooled P(any overt) is similar to the hand-set run (~20%). Almost everything else about the baseline regime changes: far fewer cells, lower clearance share, a large fraction of runs already have no residual dormant cell, much less preferred-organ concentration (non-preferred permissiveness is now close to the 0.95 cap), and the type ranking reverses (see §6).

The homeostasis bump (`rest_load` 40) never triggers (max circulating census in the baseline file is 4).

## 3. Single-lever thresholds

Targets, unchanged from the hand-set analysis:

- T_overt0: P(any overt) ≤ 0.01
- T_res0: P(any dormant) ≤ 0.10
- T_both: both of the above
- T_both_strict: P(eliminated) ≥ 0.99 and P(any overt) ≤ 0.002

Mildest grid value that meets each target (blank = not met anywhere in the 01+02 grids). Arrows indicate direction of a “stronger” setting.

| Lever | T_overt0 hand-set → cal. | T_res0 | T_both | T_both_strict | Notes |
|---|---|---|---|---|---|
| `shed_mult` (↓) | 0.10 → **0.10** | 0.01 → **0.35** | 0.01 → **0.10** | 0 → **0.01** | Reservoir is much easier; T_both is milder because shedding is already low |
| `circ_clear_mult` (↑) | never → never | never | never | never | Lever range was designed for `circ_clear_p` 0.6; at 0.012 even ×1.65 is a tiny absolute change. Max P(eliminated) 0.610 (hand-set 0.023) is just the high baseline, not lever action (P(overt) only 0.195 → 0.185) |
| `dorm_clear_mult` (↑) | 50 → **never** (0.022 at ×100) | 100 → **10** | 100 → **never** | never | Reservoir is easier; overt cannot be driven to ≤1% because cells persist in circulation and can still colonize |
| `dorm_maintenance` (↑) | 0.94 → **1.0** | never | never | never | At 1.0, overt is exactly 0 but P(dormant) rises to 0.368 |
| `organ_perm_scale` (↓) | 0.45 → **0.40** | 0.20 → **0.10** | 0.20 → **0.10** | 0.15 → **never** (max P(elim) 0.911) | Slightly stronger reduction needed; cannot reach strict because circulating cells remain |
| `pref_perm_scale` (↓) | 0.40 → **never** | never | never | never | Weaker than before: non-preferred organs are now almost as permissive, so shrinking only the preferred organ barely moves totals (P(overt) 0.195 → 0.159–0.164) |
| `valuation_threshold` (↑) | 0.775 → **0.80** | 0.875 → **0.75** | 0.875 → **0.80** | 0.95 → **0.85** | Still the sharpest single lever; slightly milder than hand-set |
| `colonization_barrier` (↑) | 0.50 → **0.50** | never | never | never | Same pattern: suppresses overt, leaves/increases the dormant reservoir |

Dose-response and per-type curves: `charts/02_single_lever_dose_response.png`, `charts/03_tipping_points_per_cancer.png`, `data/results_dose_response_single_levers.csv`, `data/results_single_lever_thresholds.json`.

## 4. Combinations

Share of multi-lever conditions meeting T_both (moderate/strong grids in experiments 04–06):

| Size | Hand-set meeting T_both (no-gate) | Calibrated meeting T_both (no-gate) | Best P(eliminated) cal. |
|---|---|---|---|
| 2 | 9 / 112 (0 no-gate) | **28 / 112 (8 no-gate)** | 1.000 (no-gate 0.976) |
| 3 | 26 / 112 (6) | **54 / 112 (22)** | 1.000 (no-gate 0.997) |
| 4 | 0 / 70 (0) | **35 / 70 (9)** | 0.996 (no-gate 0.965) |
| 5 | 0 / 21 (0) | **12 / 21 (12)** | 0.969 |
| 6 | 0 / 8 (0) | **3 / 8 (0)** | 0.996 |
| 7 | 1 / 2 (1) | **2 / 2 (2)** | 0.999 |
| 8 | 2 / 2 (0) | **2 / 2 (0)** | 1.000 |

The hand-set finding that “moderate four-to-six dial combinations do not reach T_both” does **not** hold after calibration: the starting point is already closer (P(dormant) 0.27 vs 1.00), so moderate bundles often suffice. Two no-gate pairs now reach T_both (examples: `shed_mult=0.25` + `colonization_barrier=0.5`, P(elim) 0.919; `shed_mult=0.25` + `organ_perm_scale=0.4`, P(elim) 0.968). The salience-threshold lever remains the strongest partner in pairs, but it is no longer required.

ALL8_moderate: P(elim) 0.9976; ALL8_strong: 1.000; ALL7_nogate_moderate: 0.9692; ALL7_nogate_strong: 0.9988.

Pair synergy (`data/results_pair_synergy.csv`): median observed/independent-expectation ratio ≈ 0.99 (overt) and 0.96 (dormant); the lower tail includes exact zeros (pairs that drive the count to 0). No systematic large super-multiplicative effect at the median.

## 5. Timing (moderate six-lever bundle vs start month)

P(eliminated) / P(any overt) for `bundle_moderate`:

| Start month | Hand-set P(elim) | Calibrated P(elim) | Calibrated P(overt) |
|---|---|---|---|
| 1 | 0.874 | 0.996 | 0.0004 |
| 6 | 0.866 | 0.995 | 0.0016 |
| 12 | 0.844 | 0.990 | 0.0064 |
| 24 | 0.784 | 0.978 | 0.0164 |
| 36 | 0.696 | 0.959 | 0.0336 |
| 60 | 0.404 | 0.909 | 0.0740 |
| 84 | 0.092 | 0.828 | 0.116 |
| 108 | 0.000 | 0.698 | 0.169 |
| (baseline, no bundle) | 0.000 | 0.600 | 0.195 |

The qualitative timing result persists: earlier start of the same bundle yields a higher P(eliminated) and a lower P(overt). The absolute levels are higher than in the hand-set run because the calibrated baseline already has P(eliminated) = 0.60. Late start still leaves a clear residual (month 60: P(overt) 0.074 vs 0.0004 at month 1). Chart: `charts/04_timing.png`.

## 6. What persists vs what shifts

**Persist**

- The valuation (salience-threshold) lever is still a sharp, strong single control: T_both at 0.80, T_both_strict at 0.85.
- `circ_clear_mult`, `pref_perm_scale`, `colonization_barrier`, and `dorm_maintenance` still do not reach T_both alone. Barrier and dormancy-hold can suppress overt lesions while leaving or enlarging the dormant reservoir.
- Reducing shedding still reaches T_both as a single lever.
- Earlier onset of a combined setting still outperforms later onset.
- Whole-vs-decomposed reconciliation remains exact (0 inconsistencies in 19,360 checks); isolation still reconciles on replay.
- Levy weights, the +4 exit event, and the threshold gate are unchanged by construction.

**Shift**

- **Regime.** The model moves from a high-shedding, high-clearance, always-present reservoir (≈240 cells, 94.5% cleared, P(dormant)=1, P(eliminated)=0) to a sparse-shedding regime (≈2.55 cells, 52% cleared, P(dormant)=0.27, P(eliminated)=0.60). Pooled P(any overt) stays near 20% because incidence was a fitted target.
- **Hardest type.** Under a shared hand-set `exit_p`, Prostate had the highest P(overt) (0.396) and was the hardest type. After fitting `exit_p` to incidence, Prostate is the *lowest* P(overt) (0.048) and Lung is the highest (0.340 at month 120; the 5-year target was 0.165). Prostate still has the largest mean residual dormant count (0.444). This ranking is a direct consequence of the incidence targets, not of a change in mechanism.
- **Preferred-organ concentration is largely gone.** Overt lesions in the preferred organ fall from 95% to 37%, because fitted non-preferred permissiveness (0.68–0.93) sits close to the 0.95 cap. `pref_perm_scale` therefore loses the “redirect to a floor of ~1%” behavior seen in the hand-set run.
- **`dorm_clear_mult` no longer reaches T_both.** Circulating cells, which are more persistent because `circ_clear_p` is low, bypass dormant-cell clearance. Conversely, dormant-reservoir control is easier (T_res0 at ×10 rather than ×100).
- **`organ_perm_scale` cannot reach T_both_strict** (P(eliminated) caps at 0.91) for the same circulating-cell reason.
- **Combinations:** no-gate pairs can now meet T_both; moderate 4–6 lever bundles often meet T_both. The earlier “you need the gate or three strong levers, and moderate many-lever bundles fail” conclusion is calibration-sensitive.
- **Timing magnitudes** shift (month-1 bundle 99.6% vs 87%; month-60 90.9% vs 40%), but the direction is the same.
- **Homeostasis bump is inactive** in this parameter regime.
- **Under Riihimäki organ weights** (calibration only, no lever sweeps): Lung and Melanoma become brain-preferred. That organ-redirection result is source-dependent (MSK vs Riihimäki) and was not present in the hand-set MSK-like perms.

**Sensitivity of conclusions to assumption-only parameters**

- Holding shedding at the old value 2.0 (`sens_shed2`) preserves the ability to match incidence (by cutting `exit_p` ~20–400×) but misses Braun DTC, Luzzi circulation loss, and Luzzi ever-dormant, and it restores a ~240-cell reservoir with P(DTC)≈1. Several qualitative lever stories (how hard the reservoir is to clear; whether `dorm_clear` can finish the job) would likely revert toward the hand-set picture; those lever sweeps were not rerun.
- `dorm_clear_p` and the month-12 vs month-120 DTC mapping were not recalibrated; a month-12 check on the main parameters gives p_dtc = 0.0525 vs 0.306, so that assumption is consequential for `shed_rate`.
- Incidence point estimates in the main fit already lie inside every stated range, so `sens_inc_lo/hi` would mainly move `exit_p` along a curve already explored in spirit by the type-ranking shift.

## 7. Audits

Chronicles and event logs: `data/audit_chronicle_*.txt`, `data/audit_eventlog_*.csv`, `data/audit_summary.json`. Isolation: `data/isolation_test.csv`, `data/isolation_test_summary.csv`. All five audit seeds were census-, Levy-, and consensus-consistent, with closed genesis history and whole-vs-decomposed agreement.

## 8. File paths (all under `/workspace/oroboro-datagrounded-sim/`)

- Parameters and sources: `params_calibrated.json`, `params.json` (hand-set copy), `params_provenance.csv`, `data_reference_table.csv`, `SOURCES.md`, `CALIBRATION.md`
- Calibration artifacts: `data/calibration/params_*.json`, `log_*.json`, `fit_quality_*.csv`; v1 oscillating alt_RII in `data/calibration/superseded/`
- Experiment data: `data/raw_00_…06_*.csv`, `data/summary_00_…06_*.csv`, `data/COMBINED_all_condition_summaries.csv`, `data/COMBINED_all_condition_summaries_with_targets.csv`, `data/COMBINED_all_runs_raw.csv.gz`
- Analysis: `data/results_single_lever_thresholds.json`, `results_dose_response_single_levers.csv`, `results_per_cancer_single_lever.csv`, `results_timing.csv`, `results_pair_synergy.csv`, `results_combos_meeting_target_both.csv`, `results_combo_counts_by_size.json`
- Charts: `charts/01_baseline.png`–`06_diminishing_returns.png`
- This summary, `README_PLAIN.md`, `ITERATION_LOG.md`
