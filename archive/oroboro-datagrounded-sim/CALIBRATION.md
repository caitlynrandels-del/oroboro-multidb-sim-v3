# CALIBRATION.md

Parameter calibration of the existing stochastic cascade model against the Phase-1 public reference table. The model file `oro_cascade.py` is unchanged (SHA-256 `5cef3c42…4bcb`, identical to `/workspace/oroboro-prevention-sim/oro_cascade.py`). Only parameter values change. Outputs are model behavior; this document is not a clinical or treatment recommendation.

All times below are America/Los_Angeles (Pacific Time).

## 1. Mapping of verified values to parameters

Each run is treated as one hypothetical non-metastatic primary, with month 0 ≈ diagnosis. P(any overt lesion by month T) is mapped to a cumulative incidence target. Shedding continues over the whole 120-month horizon (structural assumption; the model has no post-treatment shutoff).

| Parameter | Mapping | Source (reference-table row) | Status |
|---|---|---|---|
| `shed_rate` (shared) | Fit so ER+ Breast P(≥1 dormant cell alive at month 120) = 0.306; same value applied to all five types | Braun 2005, row 137 (bone-marrow DTC prevalence 30.6%, all breast subtypes, not ER+-specific) | derived + assumption (shared rate; month-120 readout) |
| `circ_clear_p` (shared) | Fit so the fraction of shed cells cleared while circulating = 0.179 | Luzzi 1998, row 133 (82.1% extravasated ⇒ 17.9% lost before arrest; experimental mouse model) | derived |
| `arrest_p` (shared) | Set to 1.0 | Meng 2004, row 125 (CTC half-life 1–2.4 h ≪ one model month) | derived |
| `seed_threshold` (shared) | Fit toward pooled ever-dormant fraction 0.361 | Luzzi 1998, row 136 (36.1% solitary cells at day 13) | derived, bound-limited (see residual misfit) |
| `dorm_clear_p` (shared) | Left at the hand-set 0.01; planned range 0.003–0.03 | no verified source | assumption (sensitivity scenarios not completed) |
| `exit_p` (per type) | Fit so P(overt by the stated horizon) matches the incidence target | see table below | mixed (verified / derived / assumption) |
| Preferred-organ permissiveness | Fixed at 0.95 (identifiability) | assumption | assumption |
| Non-preferred permissiveness | Fit so the share of overt lesions matches involvement proportions normalized over the model's four organs; cap 0.95/1.02 ≈ 0.931 | main: MSK-MET (Nguyen 2021 / cBioPortal), rows 16–62; alternative: Riihimäki 2018, rows 65–112 | derived |
| Gate, colonization thresholds, homeostasis, dormancy kinetics, Levy weights | Unchanged from the hand-set model | no verified source; outside calibration scope | assumption (unchanged) |

Incidence targets used in the fit:

| Type | Horizon | Target | Range | Basis |
|---|---|---|---|---|
| Prostate | month 120 | 0.044 | 0.035–0.055 | verified: Stensland 2024 10-year cumulative incidence of metastases after radical prostatectomy (row 117) |
| ER+ Breast | month 120 | 0.15 | 0.087–0.27 | derived assumption: Pan 2017 (EBCTCG) steady distant-recurrence rates, years 5–20, extrapolated to 10 years (row 118) |
| Lung | month 60 | 0.1646 | 0.135–0.196 | derived: Potter 2023 5-year recurrence 20.1% × 81.9% distant-involving share (row 119) |
| Colorectal | month 60 | 0.116 | 0.068–0.288 | assumption anchored to Nors 2024 stage II colon 5-year recurrence CIF; range = stage I colon … stage III rectal; recurrence is not all distant (rows 120–121) |
| Melanoma | — | none | — | `exit_p` set to the geometric mean of the four fitted values (assumption) |

Organ-target construction: MSK-MET site-involvement proportions among metastatic samples, renormalized over the four model compartments (so they sum to 1). Preferred organ = argmax of that share. For the Riihimäki alternative, extranodal percentages are used; prostate lymph is filled from MSK 0.4268 because that source is extranodal only.

A one-line check, not a fitted target: overt lesions per shed cell vs Luzzi's 0.018% (1.8×10⁻⁴) macroscopic tumors per injected cell (row 135). The quantities are not 1:1 comparable (mouse, 13 days, experimental injection).

## 2. Algorithm

`calibrate.py` runs 10 damped fixed-point rounds (6,000 runs/type) plus a final evaluation (20,000 runs/type) on 8 cores. Per-type parameter views are built by `pcfg.py` (overrides merged onto a copy of P); the model code is not edited.

Updates, all clipped:

- `circ_clear_p ← circ_clear_p × (0.179 / circ_loss)^0.8`, clip [0.01, 0.99]
- `seed_threshold ← seed_threshold + 0.5 × (ever_dorm − 0.361)`, clip [0, 0.9]
- `shed_rate ← shed_rate × (log(1−0.306)/log(1−p_dtc))^0.8` (breast; skipped in `sens_shed2`)
- non-preferred `perm[o] ← perm[o] × (target_share / smoothed_model_share)^0.35`, clip [0.05, 0.931]
- `exit_p ← exit_p × (log(1−target)/log(1−model))^0.9`, clip [1e−4, 5]; melanoma = geometric mean

The wake hazard inside the model is already capped at 1 per month, so `exit_p > 1` only saturates the monthly probability.

For `alt_RII` v2 only (after v1 oscillated): starting exponent 0.2, 16 rounds, and the exponent for a type is halved when that type's organ-share total variation distance (TVD) increases.

## 3. Main scenario (`main_MSK`) — fitted values

Written to `params_calibrated.json` and `data/calibration/params_main_MSK.json`. Final evaluation: 20,000 runs/type. Runtime 340 s (about 5:40 PM PT, 24 Nov 2026).

| Parameter | Hand-set (`params.json`) | Calibrated | Notes |
|---|---|---|---|
| `shed_rate` | 2.0 / month | 0.02121 / month | ≈2.54 cells shed per 120-month run (was ≈240) |
| `circ_clear_p` | 0.6 | 0.01213 | much smaller than a single-pass 0.179 because buffered cells are re-exposed each month |
| `arrest_p` | 0.5 | 1.0 | Meng half-life |
| `seed_threshold` | 0.15 | 0.0 | hit the lower bound |
| `dorm_clear_p` | 0.01 | 0.01 | unchanged |
| `exit_p` Prostate | 0.005 | 0.02714 | |
| `exit_p` ER+ Breast | 0.005 | 0.1426 | |
| `exit_p` Lung | 0.005 | 2.164 | hazard saturates at 1/month |
| `exit_p` Colorectal | 0.005 | 0.9854 | |
| `exit_p` Melanoma | 0.005 | 0.3014 | geometric mean (assumption) |

Organ permissiveness (preferred fixed at 0.95):

- Prostate: bone 0.95, lung 0.712, liver 0.685, lymph 0.886
- ER+ Breast: bone 0.95, lung 0.781, liver 0.914, brain 0.700
- Lung: lung 0.95, bone 0.931 (at cap), liver 0.755, brain 0.860
- Melanoma: lung 0.95, skin 0.855, liver 0.831, brain 0.870
- Colorectal: liver 0.95, lung 0.899, bone 0.680, peritoneum 0.866

The full old/new/source/transformation list is in `params_provenance.csv`.

## 4. Fit quality (`main_MSK`, 20,000 runs/type; Wilson 95% CIs on proportions)

Full table: `data/calibration/fit_quality_main_MSK.csv`.

**Hit well**

| Target | Target value | Model | 95% CI | Error |
|---|---|---|---|---|
| Circulation-loss fraction (pooled) | 0.179 | 0.1805 | — (cell-level) | +0.0015 |
| P(≥1 dormant, month 120), ER+ Breast | 0.306 | 0.3043 | 0.2979–0.3107 | −0.0017 |
| P(overt by 120), Prostate | 0.044 (0.035–0.055) | 0.0457 | 0.0428–0.0486 | +0.0017, inside range |
| P(overt by 120), ER+ Breast | 0.15 (0.087–0.27) | 0.1455 | 0.1407–0.1505 | −0.0045, inside range |
| P(overt by 60), Lung | 0.1646 (0.135–0.196) | 0.1572 | 0.1522–0.1623 | −0.0074, inside range |
| P(overt by 60), Colorectal | 0.116 (0.068–0.288) | 0.1115 | 0.1073–0.1160 | −0.0045, inside range |

Lung incidence is slightly under the point target because `exit_p` is already in the saturated-hazard regime; it remains inside the stated range.

**Organ-share TVD** (0 = exact match): Prostate 0.0188, ER+ Breast 0.0097, Lung 0.0186, Melanoma 0.0177, Colorectal 0.0064. Most organ shares fall inside their Wilson interval around the target. Two modest residuals: Lung bone 0.2907 (CI 0.2811–0.3005) vs target 0.3093 (permissiveness already at the cap 0.931); Melanoma liver 0.1970 (CI 0.1861–0.2083) vs 0.2147.

**Residual misfits (structural)**

1. **Ever-dormant fraction** plateaus at 0.285 vs Luzzi 0.361, even at `seed_threshold = 0`. A share of arrested cells is recycled by the unchanged salience gate before they can seed. This is reported as a ceiling of the current mechanism, not as a data error.
2. **Overt-per-shed check vs Luzzi 1.8×10⁻⁴**: model values are 0.019 (Prostate) to 0.166 (Lung) — two to three orders of magnitude higher. With only ≈2.5 cells shed per run, a high per-cell colonization probability is required to match human cumulative incidence. The Luzzi figure is a 13-day mouse injection assay and was not a fitted target. The `sens_shed2` scenario (shed fixed at 2.0, ≈240 cells/run) brings overt-per-shed down to ~2–7×10⁻⁴, much closer to Luzzi, at the cost of missing the Braun DTC and Luzzi attrition targets (see §6).
3. **Homeostasis load bump is inactive.** `rest_load` is 40; in the 2,500-run baseline the maximum circulating census is 4 (mean 0.656). The 0.2 threshold bump never triggers. This is a finding of the low-shedding regime, not a bug.
4. **Month-12 vs month-120 DTC readout.** A 2,000-run prefix check on the calibrated parameters gives ER+ Breast P(≥1 dormant at month 12) = 0.0525, far below Braun 0.306. Mapping Braun's at-diagnosis prevalence to month 120 rather than month 12 is a large assumption; the planned `sens_dtc_m12` calibration was not completed.

## 5. Alternative organ weights (`alt_RII` v2)

Riihimäki 2018 extranodal involvement, renormalized. v1 (damping 0.35, 10 rounds) oscillated for Prostate lung (final TVD 0.285) because the tiny target lung share (0.046) sits near the colonization threshold 0.42, where the share responds steeply. v1 is archived in `data/calibration/superseded/`. v2 (damping 0.2, adaptive halving, 16 rounds, 1,420 s, finished 6:27 PM PT) converged:

- Same shedding / clearance regime as main (`shed_rate` 0.0215, `circ_clear_p` 0.0125, `seed_threshold` 0).
- Incidence all inside range (Prostate 0.0452, ER+ Breast 0.1459, Lung 0.1588, Colorectal 0.1145). Breast DTC 0.3061. Ever-dormant still short (0.276). Organ TVD all ≤ 0.0184 (Prostate 0.0184, ER+ Breast 0.0085, Lung 0.0111, Melanoma 0.0160, Colorectal 0.0053).
- **Preferred-organ change:** Lung and Melanoma become **brain-preferred** (Riihimäki nervous-system involvement is the largest extranodal share: lung ~41%, melanoma ~47%). Prostate remains bone-preferred; ER+ Breast bone; Colorectal liver. This is organ redirection of the model's preferred compartment, not a statement about clinical practice.
- Fitted `exit_p`: Prostate 0.0297, ER+ Breast 0.1422, Lung 2.756, Colorectal 1.465, Melanoma 0.3615.

No lever-sweep experiments were rerun under `alt_RII` (that set was not bounded). Findings above are from the 20,000-run/type calibration evaluation only. See `data/calibration/params_alt_RII.json` and `fit_quality_alt_RII.csv`.

## 6. Sensitivity calibrations

| Scenario | Status | What it shows |
|---|---|---|
| `sens_shed2` (shed fixed at 2.0; no Braun shed fit) | finished (2,172 s; 20,000 runs/type) | Incidence can still be matched by lowering `exit_p` to ~0.002–0.006. Circulation loss bottoms at 0.291 (target 0.179) because `circ_clear_p` hits its 0.01 floor; ever-dormant only 0.090 (target 0.361); breast P(DTC) ≈ 1.0 (target 0.306). Overt-per-shed falls to ~2–7×10⁻⁴, near the Luzzi check. Organ TVD is worse (Melanoma 0.078). Preferred organs stay as in MSK (no brain switch). |
| `sens_dormclr_lo` / `sens_dormclr_hi` (`dorm_clear_p` 0.003 / 0.03) | **not run** | stopped after `sens_shed2` (remaining work exceeded the ~15 min bound) |
| `sens_dtc_m12` (Braun mapped to month 12) | **not run** | a 2,000-run check on main parameters gives month-12 p_dtc = 0.0525; a refit would raise `shed_rate` substantially |
| `sens_inc_lo` / `sens_inc_hi` | **not run** | main point estimates already sit inside every published/derived incidence range |
| Lever-sweep reruns (baseline / single / timing) under alternate parameters | **not run** | `run_sens.sh` was stopped so it would not launch a multi-hour set |

## 7. Assumptions and gaps (summary)

- Shared `shed_rate` across types; Braun applied to ER+ Breast and to a month-120 (not at-diagnosis) readout.
- Continuous shedding for 120 months with no treatment shutoff (structural).
- Organ shares = involvement among already-metastatic samples, renormalized to four model organs (selection into a metastatic-clinic cohort; co-occurrence is collapsed to a single preferred organ).
- Preferred permissiveness fixed at 0.95.
- Luzzi and Meng are experimental (mouse / CTC kinetics), used only for attrition shape and the arrest-within-a-month decision.
- Colorectal and melanoma incidence mappings are assumptions; ER+ Breast and lung targets are derived, not directly measured 10-year / 5-year distant-only figures for the exact subtypes.
- `dorm_clear_p`, gate thresholds, colonization barriers, homeostasis constants, and dormancy kinetics are unfitted.
- Identifiability: incidence × shedding is only weakly separated (main vs `sens_shed2`); per-cell colonization efficiency and cell number trade off.
- Ever-dormant 0.361 is unreachable under the unchanged gate.
- No completed sensitivity of conclusions to `dorm_clear_p` or to the month-12 DTC mapping.

Row-level sources: `params_provenance.csv`, `data_reference_table.csv`, `SOURCES.md`.
