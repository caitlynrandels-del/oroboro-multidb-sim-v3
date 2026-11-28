# Oroboro metastasis architecture testbed – iteration log
Speculative modeling only. No clinical claims. Nothing was pushed to GitHub (repos cloned read-only over public HTTPS into `src_relay/`, `src_oroboro/`).

## What already existed (found in `caitlynrandels-del/Oroboro`, `consciousness-mapping/`)
- `Oroboro_Metastasis_Architecture_Testbed.md` – the paper (target table, standardized Levy weights).
- `corrected_multi_cancer_sim.py` + `corrected_multi_cancer_output.txt` – the "corrected multi-cancer runs" code and output.
- Earlier: `metastasis_extended_sim.py`, `metastasis_data_informed_sim.py`, `Oroboro_Metastasis_Relational_Simulation_Paper.md`.
- `oroboro-relay/metastasis-sim/index.html` – the original 18-node browser sketch (random detach/attach, Levy +8/+5, cosmetic reconcile). It has no clearance, dormancy or colonization states.
- Google Drive search for the paper: no hits (the repo copy is the only one found).

## Iterations
| # | Change | Result |
|---|---|---|
| 0 | Port of the HTML sketch (`sketch_port`, 200 seeds; 60 random pulses is an invented schedule). | Mean 6.3 detached, mean Levy 365. Cleared/dormant/colonized fractions are 0 by construction: the sketch has no such states, so it cannot show the target pattern. |
| 1 | Ran the repo's `corrected_multi_cancer_sim.py` unchanged (Python 3.13). | Reproduces all 5 table rows exactly (overt, preferred mets, dormant, Levy). Seeds 17/42/99/123/77. |
| 2 | Re-implemented in `oroboro_testbed.py`, keeping the RNG call order, with params moved to `params.json` and typed events through one `Ledger.log(kind)`. | Still exact on all 5 rows (bit-identical). No parameter changes were needed. |
| 3 | ADDED `reconcile()`: recomputes Levy from the event ledger and from count × weight, and checks the cell census (remaining + cleared = 400). It uses no RNG, so results are unchanged. | Δ = 0 and census OK for all 5 runs, and in 5000/5000 random-seed runs. The original code had no reconciliation step at all. |
| 4 | Levy arithmetic check against the four standardized weights (below). | All 5 rows are consistent. No row had to be flagged as impossible. |
| 5 | Robustness: 1000 seeds per cancer (5000 runs; seed-sets = 5k..5k+4). | See below. The table is one seed realization, not the typical outcome. |
| 6 | ±20% sensitivity on 10 knobs (400 seed-sets each) and a clearance sweep. | See below. |
| 7 | Optional variant search (`variant_search.py`) for clearance ≥ 90% with a steadier pattern. | Variant `params_robust_variant.json`. It is NOT the table set, and its numbers differ from the table. |

**Final parameters for the table = the original parameters, unchanged** (`params.json`). Per-cancer seed and permissiveness:
Prostate seed 17 {bone .85, lung .25, liver .18, lymph .30}; ER+ Breast seed 42 {bone .70, lung .40, liver .35, brain .20}; Lung seed 99 {lung .60, bone .45, liver .40, brain .50}; Melanoma seed 123 {lung .55, skin .50, liver .40, brain .45}; Colorectal seed 77 {liver .75, lung .40, bone .25, peritoneum .35}.
Shared: 400 cells, 120 monthly steps, dissemination event p=0.11/step, clear p=0.72 given an event, colonization attempt p=0.055/step, accept p=0.65, fit = microenv_fit × permissiveness × (0.55+0.45·epigenetic), threshold 0.30 preferred / 0.42 other, dormancy +0.5 on detach, +0.1 on failure, −0.6 on colonization, "high dormancy" = dormancy > 0.5.

## Results vs paper table (seed-specific run)
| Cancer | Pref. | Overt | Pref. mets | Dormant | Levy | Events (clear/detach/fail/colonize) | Levy check |
|---|---|---|---|---|---|---|---|
| Prostate | bone | 1 (1) | 1 (1) | 0 (0) | 36 (36) | 8/2/0/1 | 8+14+0+14 = 36 ✓ |
| ER+ Breast | bone | 1 (1) | 1 (1) | 2 (2) | 71 (71) | 10/5/6/1 | 10+35+12+14 = 71 ✓ |
| Lung | lung | 0 (0) | 0 (0) | 2 (2) | 30 (30) | 10/2/3/0 | 10+14+6 = 30 ✓ |
| Melanoma | lung | 0 (0) | 0 (0) | 2 (2) | 39 (39) | 6/3/6/0 | 6+21+12 = 39 ✓ |
| Colorectal | liver | 1 (1) | 1 (1) | 2 (2) | 70 (70) | 14/4/7/1 | 14+28+14+14 = 70 ✓ |
(table value in parentheses). Predominant clearance holds in every row (cleared > detached). The only colonizations are in the preferred organ (bone, bone, liver). High-dormancy cells remain in 4 of 5 runs (Prostate has 0).

## Flags and caveats
1. **Extra Levy weight.** The original code also has "spontaneous exit attempt" at +4, which is not in the paper's standardized list. None occurred in the 5 table runs, so the 4-weight arithmetic holds there. In random-seed runs 22.1% contain at least one exit attempt, and there the total Levy ≠ the 4-weight formula.
2. **Prostate dormant = 0 is threshold-sensitive.** One detached cell sits at dormancy exactly 0.5, and the cutoff is "> 0.5".
3. **"High clearance" is only ~72%** of disseminated-cell events, set by p_clear=0.72. The share of runs at ≥ 90% is 8.8%. By cell population, ~98% of the 400 cells simply stay in the primary.
4. **Preferred-organ tropism is partly built in.** Permissiveness weights the organ draw and the fit. The preferred organ also gets an easier threshold (0.30 vs 0.42). So "colonization only in the preferred organ" is close to structural (98% of colonizations in the preferred organ overall).
5. **Unused variables.** `immune_evasion` and `Cell.levy_weight` are never used. Both are kept as in the original.
6. **Counts are tiny.** 2–5 detachments and 0–1 colonization per run. The table is a single-seed realization, not an estimate.
7. **Added or invented beyond the original sketch:** organs, permissiveness, clearance, dormancy, fit, thresholds, the 120-step clock, the pulse schedule in the sketch port, and the reconcile delta check. These come from the corrected code, not the HTML sketch.
8. The original `reconcile()` in the sketch is cosmetic. In the testbed the delta check is real (ledger vs counts vs running total, census conservation), but it is bookkeeping consistency only, not biological validation.

## Robustness across seeds (original params; `results_robustness.json`)
Per cancer, 1000 seeds each:
| Cancer | exact table row | overt = table | dormant = table | Levy = table | any colonization | only preferred | ≥1 dormant |
|---|---|---|---|---|---|---|---|
| Prostate | 0.5% | 32.8% | 20.2% | 1.7% | 47.7% | 100% | 79.8% |
| ER+ Breast | 0.1% | 28.5% | 32.9% | 1.0% | 36.2% | 100% | 87.4% |
| Lung | 0.5% | 73.0% | 32.1% | 2.1% | 27.0% | 98.0% | 87.3% |
| Melanoma | 0.9% | 79.2% | 30.2% | 2.0% | 20.8% | 97.7% | 89.4% |
| Colorectal | 0.4% | 32.8% | 30.8% | 1.2% | 40.6% | 100% | 85.4% |

Pooled (5000 runs): clearance of disseminated events 72.2%; colonization in 34.5% of runs; 99.1% of runs have colonization only in the preferred organ (98.0% of colonizations are in the preferred organ); ≥1 high-dormancy cell in 85.9%.
Per 5-run set (1000 sets): clearance + preferred-only for all 5, 68.5%; dormancy in ≥ 4 of 5, 85.2% (exactly 4 of 5, 39.0%); full qualitative pattern (clearance, preferred-only, dormancy in exactly 4), 26.6%. Exact numeric rows are rare (≤ 1%), so the table is a "pattern-consistent draw", not a stable output.

## Sensitivity (±20% each; 400 seed-sets; full-pattern = set-level pattern with dormancy in exactly 4 of 5)
Baseline: clearance 0.72, runs with colonization 0.34, dormancy ≥1 0.85, full pattern ≈0.27.
- p_clear ×0.8 (0.58): colonization 0.39, dormancy 0.93, full pattern 0.04. ×1.2 (0.87 clearance): colonization 0.23, dormancy 0.63, full pattern 0.27.
- Dissemination rate ×0.8 / ×1.2: dormancy 0.78 / 0.89, colonization 0.31 / 0.36.
- Colonization attempt rate, accept p, and preferred threshold: move colonization 0.27–0.41 with little change in dormancy.
- Preferred-organ permissiveness ×0.8 / ×1.2: colonization 0.25 / 0.43.
- n_cells ±20%, exit rate ±20%: negligible.
- Clearance sweep (p_clear 0.80 / 0.90 / 0.95): dormancy-bearing runs 0.76 / 0.52 / 0.30, full pattern 0.37 / 0.19 / 0.03. Higher clearance removes dormancy unless dissemination events are also increased.

## Optional robust variant (`params_robust_variant.json`, 400 sets)
p_clear 0.90, dissemination p 0.40, colonization attempt p 0.03: clearance 0.90, colonization in 23% of runs (98% preferred), dormancy in ≥ 4 of 5 in 80.5% of sets, clearance + preferred-only in 97.5% of sets, full pattern 39%. Paper-seed runs under this variant do not reproduce the table (e.g. Prostate 1/1/1/Levy 96), because the table numbers belong to the original parameters.

## The answer
Yes: the paper's table is reproduced exactly (all 25 numbers, including Levy) by the repo's original corrected code, with no tuning. Levy totals are exactly consistent with the four standardized weights under the logged event counts. The qualitative pattern is a reasonable typical outcome, but the specific numbers are one seed draw: an exact row match occurs in ≤ 1% of other seeds. The caveats above (extra +4 weight, ~72% clearance, built-in preferred-organ bias) should be stated with the table.

## Files
`oroboro_testbed.py`, `params.json`, `robustness.py`, `variant_search.py`, `make_variant_and_chart.py`, `params_robust_variant.json`, `results_*.json`, `oroboro_metastasis_summary.png`, this log. Run with `venv/bin/python oroboro_testbed.py`.
