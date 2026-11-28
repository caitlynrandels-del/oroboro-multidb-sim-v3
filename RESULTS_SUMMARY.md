# RESULTS_SUMMARY.md: v3 multi-database + sponge run (26 Nov 2026, PT)

> **Status: FINAL (draft 2, 5:35 PM PT).**
> - The calibration chain finished at about 5:27 PM PT (CHAIN_DONE) and every sweep is done.
> - Total: 1,364,500 simulation runs across 8 sweeps, plus 14 calibration scenarios.
> - Draft 1 was written at 5:25 PM PT as a safeguard against interruptions.

**Framing.** This is a speculative architecture testbed: an agent-based model of disseminated tumor cells, written with the user's Oroboro framework mechanics. It is **not** a clinical model, and nothing here supports any treatment claim. Public data are used only as calibration and validation targets.

**Statistics.**
- 95% CIs are Wilson intervals for proportions.
- Differences between conditions use paired (same-seed) bootstraps with basic intervals, 1,000 resamples.

## 1. Sources used
Full detail is in SOURCES.md and data_reference_table.csv (344 rows).

**Integrated**
- **MSK-MET** (PMID 35120664; Zenodo 5801902; CC BY 4.0 record, ODbL files). Used for organ involvement shares, multi-organ fraction, first-site shares and co-occurrence.
- **MetMap 500** (PMID 33299191). Data came from the open-access PMC8439149 supplement. The DepMap figshare file returned 403 and was not bypassed. Used for xenograft penetrance and potential.
- **metsDB** (PMID 39436035). Aggregate sample counts only, because the site gives no explicit licence.
- **TCGA** through the cBioPortal public API (M stage, new tumor events).
- **SEER** stage distribution, from public summary tables.
- Prior verified literature targets:
  - Braun DTC prevalence 30.6%;
  - Luzzi attrition 17.9% and ever-dormant 36.1%;
  - incidence anchors.

**Skipped**
- **MetaTropismDB**: the portal returned HTTP 500 or timed out at 3:30 and 3:34 PM PT.
- **GEO**: no series gave a usable calibration target without heavy reprocessing.
- **SEER\*Stat case-level data**: requires a data use agreement.
- **Direct GDC download**: not needed, because cBioPortal covered it.
- No login wall or licence restriction was worked around.

## 2. Calibration (CALIBRATION.md; data/analysis/calibration_fit_table.csv; charts/01)

The main fit is `multidb_main`, sponge OFF, 20,000 runs per type. Its composite loss (mean z²) is **5.02**; the first iterate was 18.9.

| Target | Model | Public target |
|---|---|---|
| Circulation loss | 0.190 | 0.179 (Luzzi) |
| Ever-dormant | **0.378** | **0.361** (Luzzi) |
| Breast DTC+ at 10 y | 0.233 | 0.306 (Braun) |
| Multi-organ (≥2 of 4 organs) | 0.481 | 0.608 (MSK-MET) |
| Organ TVD vs MSK-MET | 0.014–0.061 | — |

The model lists organ TVD per type as Prostate 0.061, Breast 0.044, Lung 0.036, Melanoma 0.014 and Colorectal 0.021.

**What moved**

| Parameter | Prior calibrated | v3 | Reason |
|---|---|---|---|
| frailty_k | none | **0.168** | New per-patient Gamma shedding heterogeneity. Forced by the MSK-MET multi-organ target. |
| shed_rate (mean) | 0.0212 | 0.0339 | Rose with frailty; refit to Braun DTC prevalence. |
| circ_clear_p | 0.0121 | 0.0110 | Refit to Luzzi attrition. |
| valuation threshold | 0.65 (hand) | 0.648 (fitted) | Essentially unchanged. |
| exit_p per type | refit | refit | Incidence anchors. |
| organ permissiveness | refit | refit | Matched to MSK-MET involvement. |

**The ever-dormant under-fit is fixed, and the fix is not the sponge.** The prior run under-fit the target (28.5% vs 36.1%); v3 reaches 37.8%. The sponge is OFF in the main fit. The fix comes from per-patient heterogeneity (frailty), which the MSK-MET multi-organ data made necessary.

**MSK-MET makes the heterogeneity identifiable.** Without frailty (`multidb_nofrailty`), the multi-organ fraction falls to 0.130 against a target of 0.608, and the loss rises to **29.5**, about 6× worse.

**Shedding profile, with k fixed** (`identifiability_shed_profile.csv`):

| shed_rate | Loss |
|---|---|
| 0.01 | 11.4 |
| 0.0339 (fitted) | 5.0 |
| 0.1 | 9.4 |
| 0.5 | 24.0 |
| 2.0 | 34.1 |

This is a clear interior optimum. Without the multi-organ term the loss would be 6.3 / 1.1 / 4.1 / 8.9 / 20.3, so the optimum lies in the same place, but the multi-organ term sharpens it.

**MetMap does not help identifiability as a colonization prior.** In `metmap_split`, colonization permissiveness was set from MetMap penetrance and arrival was fitted to MSK. The loss was **36.4**, with organ TVD 0.58 for prostate and 0.49 for lung. MetMap's xenograft rank order disagrees with MSK-MET patient involvement:
- the top organ is lung in all 5 MetMap lineages;
- MSK-MET ranks bone or liver first for prostate, breast and colorectal;
- Spearman correlations range from −1.0 to 0.5 (`metmap_vs_msk_agreement.csv`).

MetMap is therefore kept as a validation contrast, not as a target.

**Sponge-ON calibrations**

| Scenario | Loss | Notes |
|---|---|---|
| `sponge_default` (assumed defaults, rest refit) | 4.64 | Statistically indistinguishable from OFF on these targets. |
| `sponge_fit` (circ_gate fitted, checkpoint frozen) | 5.47 | circ_gate moved **down**, from 0.10 to 0.076. |
| `sponge_filter` (kill 0.05/month) | 6.88 | Worse. |

So the public targets neither require nor reject the sponge.

**Other robustness fits:**
- First-site organ target: loss 6.35.
- Sensitivity fits: dormant clearance ×0.3 → 4.80, ×3 → 5.43; incidence low → 8.76, high → 4.85; DTC read at month 12 → 16.2. All keep the ever-dormant fraction at 0.32–0.38.

## 3. Sponge ON vs OFF (sweep 00, 2,000 seeds × 5 types; baseline_by_pset.csv, baseline_paired_differences.csv; charts/05)

| All types | OFF | ON (default bio sponge) | Paired ON−OFF (95% CI) |
|---|---|---|---|
| P(any overt lesion) | 0.171 (0.164–0.179) | 0.135 (0.128–0.142) | **−0.037 (−0.041 to −0.033)** |
| P(any dormant cell) | 0.217 (0.209–0.226) | 0.235 | +0.018 (+0.013 to +0.022) |
| P(reservoir: dormant or sponge-held) | 0.217 | 0.324 (0.315–0.333) | **+0.107 (+0.101 to +0.113)** |
| P(eliminated) | 0.738 (0.729–0.746) | 0.668 (0.659–0.677) | −0.069 (−0.075 to −0.065) |
| Ever-dormant fraction | 0.385 | 0.399 | — |
| Preferred-organ share | 0.378 (0.366–0.390) | 0.360 (0.345–0.375) | — |
| Median month of first overt lesion | 51 | 62 | — |

The direction is the same in all 5 types; each per-type CI excludes 0. By the paired difference, the sponge:
- lowers colonization by 0.026 (prostate) to 0.048 (breast);
- adds a persistent reservoir of +0.079 to +0.136;
- delays the first overt lesion by about 11 months.

Each OFF row has 2,000 runs per type (Wilson CIs in file); the paired difference uses the same seeds.

| P(overt) by type | OFF | ON |
|---|---|---|
| Prostate | 0.054 | 0.029 |
| ER+ Breast | 0.156 | 0.108 |
| Lung | 0.234 | 0.206 |
| Melanoma | 0.188 | 0.148 |
| Colorectal | 0.224 | 0.182 |

The type ranking is unchanged in every pset: Lung > Colorectal > Melanoma > ER+ Breast > Prostate.

The **refit** sponge psets behave differently from simply bolting the sponge on:
- SDEF: P(overt) 0.162, P(elim) 0.679.
- FIT: 0.138 and 0.756.
- FILTER: 0.142 and 0.774; it is the only variant that shrinks the reservoir (−0.006).

## 4. Sponge mechanics: fill, saturation, levers (charts/04, 06, 07)

**Fill gradient (calibrated load).**
- Circulation-reservoir peak fill is 0.08–0.10 of capacity; organ reservoirs stay at or below 0.011.
- No run hits HardCap. The maximum capacity stretch is about 1.11×.
- At 16× shedding, the peak is 0.34–0.36, 1–2.3% of runs hit HardCap, and the stretch is about 1.35×.
- Files: data/sponge/fill_gradient_*.csv and fill_gradient_summary.json.

**Saturation sweep 07** (shedding ×1 to ×64 × capacity 2–448 × deform; 150 seeds/type; saturation_table.csv):
- At low capacity the sponge saturates easily. At capacity 2 and 64× shedding, 66% of runs hit the circulation HardCap and peak fill reaches 21.8× nominal capacity.
- **P(overt), P(reservoir) and P(elim) do not change across capacity** within CIs at any shedding level. For example, at 16× shedding P(overt) is 0.360 (0.326–0.395) at capacity 2 and 0.361 (0.328–0.396) at 448.
- Only the number of held cells scales with capacity: 1.6 → 16.0 cells at 16× shedding.
- **No outcome tipping point at saturation.**

**Single levers (sweep 01, 500 seeds/type; dose_response_single_levers.csv)**

| Lever | Range | Effect |
|---|---|---|
| dorm_gate | 0 → 1 | P(overt) 0.163 → 0.042; median first-overt month 52 → 88 |
| permeability (release rate) | 0.002 → 1 | P(overt) 0.100 → 0.157; reservoir 0.361 → 0.258 |
| kill | 0 → 0.5 | P(elim) 0.671 → 0.775 |
| circ_gate | 0 → 0.9 | reservoir 0.238 → 0.400; P(elim) 0.740 → 0.598 |
| capacity, deform | full range | no effect at calibrated load |

## 5. Dose-response, pairs, timing (sweeps 01, 04, 03)

**Checkpoint profile** (sweep 09, vt 0.30–0.70; vt_profile.csv; charts/11):
- The ever-dormant fraction is a smooth, steep sigmoid: 0.987 at vt 0.30, 0.373 at 0.65 and 0.223 at 0.70. Calibration attempt 1's "jump" was this steepness, not a discontinuity.
- P(overt) moves only from 0.26 to 0.13 over the same span.

**Pairs** (sweep 04, 300 seeds/type; pair_interactions.csv):
- Most large additive interactions are floor (saturation) effects with Bliss excess ≈ 0.
- **No sign reversals between sponge OFF and ON** (interaction_sign_reversals.csv is empty).
- **Sponge × checkpoint:** see Novel finding N4.

**Onset timing** (sweep 03, starts at months 1–108, 300 seeds/type): see Novel finding N3. The colonization barrier is timing-insensitive in both states (0.733 → 0.729 OFF).

## 6. Novel / unexpected findings
Files: data/analysis/novelty_checks.csv and novelty_paired.csv. Each finding below is backed by the CI shown. Nothing was tuned to produce it.

**N1. A sponge-imposed "elimination ceiling" for dormancy and establishment levers.** With the sponge OFF, the strongest settings eliminate almost every case. With the sponge ON, they plateau near 0.72–0.76.

| Lever | P(elim) OFF | P(elim) ON |
|---|---|---|
| dorm_clear ×100 | 0.974 (0.967–0.979) | 0.732 (0.714–0.749) |
| checkpoint vt 0.948 | 1.000 (0.998–1.000) | 0.761 (0.744–0.778) |
| dorm_maintenance 1 | 0.750 | 0.675 |

Under vt 0.948 with the sponge ON:
- P(overt) is 0.000.
- In 23.8% (22.2–25.6%) of runs, the only survivors are cells held in the **circulation** reservoir: mean 0.64 held circulating cells and 0.00 held dormant cells.

Only levers that act on what enters or leaves the sponge break the ceiling: shedding ×0.02 gives 0.972 ON, and kill 0.5 gives 0.775. Interpretation: the dormancy/establishment levers lose their elimination effect here, but colonization is still blocked. The size of the ceiling depends on the assumed kill = 0 (a pure buffer).

**N2. Non-monotonic ever-dormant fraction vs sponge circulation gate.** The ever-dormant fraction rises from 0.384 at gate 0 to a peak of 0.397 at gate 0.1, then falls to 0.348 at gate 0.9 (raw_01_single_lever.csv.gz). Paired differences:
- gate 0.1 − gate 0 = **+0.012 (+0.007 to +0.019)**;
- gate 0.1 − gate 0.9 = **+0.049 (+0.041 to +0.057)**.

At low gate the sponge returns held cells that later go dormant. At high gate it holds them away from organs. This is also why `sponge_fit` could not raise the ever-dormant fraction by opening the gate.

**N3. The sponge flattens the onset dependence of dormancy/establishment levers, but not of shedding reduction.** Paired drop in P(elim) between start month 1 and start month 108:

| Intervention | OFF | ON | OFF − ON |
|---|---|---|---|
| dorm_clear ×20 | 0.077 (0.062–0.090) | 0.019 (0.011–0.027) | 0.057 (0.044–0.070) |
| checkpoint +0.1 | 0.093 | 0.021 | 0.071 (0.056–0.087) |
| organ permissiveness ×0.4 | 0.063 | 0.020 | 0.043 (0.029–0.056) |
| shedding ×0.25 | 0.129 | 0.133 | −0.003 (−0.020 to 0.013), no change |

The flattening follows from N1: early and late starts both run into the same reservoir-imposed ceiling.

**N4. Sponge × checkpoint synergy.** With the sponge ON (300 seeds/type):

| Condition | P(elim) |
|---|---|
| Closing the circulation gate alone (circ_gate 0) | 0.729 |
| Raising the checkpoint alone (vt 0.848) | 0.725 |
| Both together | **0.986** |

The additive interaction is +0.189 (z = 9.2) and the Bliss excess is +0.061. The checkpoint is effective only when the circulation reservoir is closed. Combining kill 0.1 with the checkpoint gives 0.889 (Bliss −0.037).

**N5. Sponge saturation is a non-event for outcomes** (Section 4). HardCap is hit in up to 66% of runs, yet no outcome changes beyond CIs. I expected a tipping point and found none.

**N6. The MetMap colonization prior conflicts with MSK-MET organotropism** (Section 2; loss 36.4 vs 5.0). This is a data-level contrast: xenograft penetrance ranks lung first in every lineage.

**N7. Layer interactions (sweep 08):** see Section 7. The materials layer interacts with the sponge and worsens the fit.

**What was NOT found:**
- no CI-confirmed non-monotonic dose-response among the standard levers (nonmonotonic_flags.csv);
- no sign reversals in pair interactions;
- no tumor-type ranking change with the sponge (all psets, and the same as the prior calibrated run);
- no organ-preference shift beyond CI: preferred share 0.378 OFF vs 0.360 ON, with overlapping CIs; per-type TVD vs MSK rises only for prostate (0.072 → 0.108).

## 7. Domain layers tested and which matter
Sweep 08: 16 configurations × sponge OFF/ON, 500 seeds/type, same seeds (layer_ablation_flags.csv; charts/10; LAYERS.md). Flags mark results outside the baseline 95% CI; TVD uses the paired-difference CI.

| Layer | Alone, sponge OFF | Alone, sponge ON | Verdict |
|---|---|---|---|
| heat (observer) | identical | identical | **neutral by construction (verified)** |
| materials (sponge only) | identical | P(overt) 0.136 → 0.120; cleared 0.323 → 0.297; loss 11.0 → 14.5 | relevant only with the sponge |
| physics (sponge only) | identical | P(overt) −0.007 (paired CI only) | ~neutral |
| immune (exhaustion) | cleared 0.376 → 0.458; P(dorm) 0.218 → 0.194; loss 7.3 → 9.6 | cleared 0.391; P(dorm) 0.222 | **relevant** |
| niche | P(dorm), cleared, pref share (paired); loss 5.5 (better, n.s.) | P(dorm), cleared, pref share 0.331 | modest |
| ECM stiffness | TVD 0.041 → 0.079 | TVD 0.068 → 0.123 | **relevant: worsens organotropism** |
| reseed (metastasis-from-metastasis) | multi-organ 0.442 → 0.540; ever-dormant 0.378 → 0.480; cleared 0.321; pref share 0.339 | multi-organ 0.464; loss 9.0 (better) | **relevant: moves multi-organ toward MSK-MET** |

**Emergent interactions:**
- With all layers on, loss is +0.09 with the sponge OFF (n.s.) but **+7.16 with the sponge ON** (18.15 vs 10.99).
- Leave-one-out ON shows that removing **materials** brings loss back to 10.33. Materials accounts for most of the sponge × layers penalty.
- With the sponge ON, removing reseed gives the worst loss (20.08). Reseed partly offsets that penalty.

## 8. Old vs new, and the testbed pattern (old_vs_new_baseline.csv, type_ranking.csv, testbed_pattern_check.csv; charts/09)

| Model | P(overt) | P(dorm) | P(elim) | Cleared | Pref share |
|---|---|---|---|---|---|
| Hand-set (prevention-sim) | 0.217 | 1.000 | 0.000 | 0.945 | 0.947 |
| Prior calibrated | 0.195 | 0.272 | 0.600 | 0.524 | 0.370 |
| v3 OFF | 0.171 | 0.217 | 0.738 | 0.377 | 0.378 |
| v3 ON | 0.135 | 0.235 | 0.668 | 0.329 | 0.360 |

The old outputs were read from their folders, not re-run.

**Testbed pattern, evaluated from v3's own outputs:**

| Component | Holds? | Detail |
|---|---|---|
| Residual dormancy | yes | all 5 types, OFF and ON |
| Rare colonization | yes | P(overt) ≤ 0.235 |
| Preferred organ is the modal site | yes | 5/5 |
| High clearance | **no** | 0.31–0.41 vs 0.94 hand-set, now set by the Luzzi attrition target |

The hand-set run's ranking (Prostate first) does not survive. The data-calibrated ranking (Lung > Colorectal > Melanoma > Breast > Prostate; Spearman 0.6 vs SEER distant-stage and TCGA new tumor events) is identical to the prior calibrated run's.

## 9. Integrity
- Whole-vs-4-part reconciliation: 0 failures out of 3,540 (pairs), 2,175 (single), 1,350 (timing), 480 (ablation), 510 (profile) and 75 (baseline).
- Sweeps 05 (2,880 checks) and 07 (540) also had 0 reconciliation failures. Census, Levy, consensus and sponge conservation were OK in every sweep.
- Background processors and bookkeeping observers on vs off: 0 mismatches.
- Bookkeeping sponge: conservation and Levy matched in 100% of checked runs (bookkeeping_isolation_summary.csv).
- Sponge-off v3 matches the v2 model: 300/300 identical.


## 9b. Update-handling routine (added 5:23 PM PT; UPDATE_SEQUENCE.md)
On request, I added `code/update_sequence.py`. It runs six steps on every parameter-file update:
1. quick fix: staged apply;
2. UPDATE ALL: propagate to dependents;
3. undo: hash-verified exact restore;
4. Timestamp: PT log;
5. do it again: byte-identical re-apply;
6. syntax → autocorrect: validate, and correct only clearly invalid formatting.

**Where it applies**
- It is wired into calibrate_v3.py's parameter write and was used for the final `params_calibrated.json` write. Live since 5:24:17 PM PT.
- The calibration process that was already running could not be hot-patched. Its last outputs went through the routine afterwards: shed 0.5 by a post-write pass, shed 2.0 by the watcher.
- It was also run retroactively on all 16 calibration files and on params_calibrated.json.

**Result: it changed no values** (0 corrections, 0 errors, all verified). The log is in `data/update_sequence_log.jsonl`.

## 10. Caveats
- Every sponge and layer parameter is an assumption. No public dataset measures them.
- "Eliminated" counts sponge-held cells as survivors. N1 depends on that definition and on kill = 0.
- Multi-organ (0.48 vs 0.61) and breast DTC (0.23 vs 0.31) remain under-fit and trade off against each other.
- Sweep seed counts were reduced under CPU contention: 300 seeds/type for timing and pairs, 150 for saturation. Their CIs are wider.
- The pair-interaction z-scores use an independent-SE approximation even though seeds are shared, which is conservative.
- Incidence anchors for breast and colorectal are derived assumptions, and melanoma has none.
- This is mechanistic toy modeling, not clinical evidence.

## 11. Sensitivity across alternative fits
Sweep 05 covered 8 alternative calibrated parameter sets × 24 lever conditions, with 300 seeds/type and the sponge OFF (sensitivity_table.csv).

**Baseline varies across fits:**
- P(overt) ranges from 0.113 (metmap_split) to 0.249 (nofrailty).
- P(elim) ranges from 0.47 (DTC read at month 12) to 0.76.

**Qualitative lever conclusions are robust in all 8 sets.** Each of these drives P(overt) to 0.000 (upper CI ≤ 0.003):
- colonization barrier 0.7;
- dormancy maintenance 1.0;
- organ permissiveness ×0.1;
- no shedding.

Barrier and maintenance also leave P(elim) unchanged. They block lesions without clearing cells, consistent with the testbed's "residual dormancy".

**Not robust in magnitude:** dormant-clearance levers depend on the assumed baseline dormant clearance. At ×100, P(overt) ranges from 0.001 (dorm_clear_p 0.03) to 0.081 (0.003). This parameter has no verified source.
