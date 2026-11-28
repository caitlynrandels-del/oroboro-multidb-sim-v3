# What this run did, in plain language (v3, 26 Nov 2026)

> Final version, 5:35 PM PT. All runs finished: about 1.36 million simulated patients, plus 14 fitting runs.

**What this is.** A computer "toy world" that follows imaginary tumor cells after they leave a primary tumor. Each month a cell can travel in the blood, be destroyed, settle quietly in an organ (dormancy), wake up, or grow into a visible secondary tumor. The rules come from the user's Oroboro framework.

This is a test of an idea. It is **not** a medical model, and it says nothing about how to treat anyone.

**What was new this time**
1. **More real-world data to check against.** The main source was MSK-MET, a large public cancer-center dataset showing which organs cancers spread to. I also used MetMap 500 (mouse experiments), metsDB, TCGA and SEER. MetaTropismDB was down, GEO had nothing directly usable, and SEER's case-level data needs a signed agreement, so those three were skipped. Nothing behind a login was used.
2. **The "sponge".** An optional holding area, one in the blood and one in each organ. It soaks up some cells, holds them for a while (about 20 months on average), and lets them back out. It has a size limit that can stretch up to a hard maximum.
   There is also a pure "bookkeeping" version that only watches and never changes anything. We checked that it really changes nothing: same results every time.
3. **Optional extra "layers":** sponge material behaviour, simple physics, a heat-flow analogy, immune exhaustion, protective organ niches, tissue stiffness, and cells re-spreading from secondary tumors. Each can be switched on or off.
4. **A safety routine for parameter updates** (added at the user's request at 5:23 PM PT). Each update is staged, propagated, undone and checked, time-stamped, redone and checked to give the same result, then format-checked. It found nothing to fix and **changed no values**.

## Main results (numbers are probabilities per simulated patient; brackets = 95% confidence range)
- **Fit to real data.** With the sponge off, the model matches blood-stage loss, the share of cells that ever go dormant (37.8% vs 36.1% in the experiment), how often cancers spread, and which organs they reach. It still under-predicts how often patients have 2+ organs involved (48% vs 61%).
- **The old mismatch is fixed, but not by the sponge.** The previous version could only reach 28.5% "ever dormant" cells instead of 36.1%. What fixed it was letting patients differ in how many cells they shed, and the MSK-MET data on multiple organs is what forced that. Without patient differences the fit was about 6× worse.
- **Mouse data disagree with patient data.** MetMap mouse experiments rank the lung first for every cancer type. Patients in MSK-MET mostly show bone or liver first for prostate, breast and colon. Forcing the mouse ranking into the model made the fit about 7× worse, so MetMap was used only as a comparison.
- **Sponge on vs off** (10,000 simulated patients each):

| | Sponge off | Sponge on |
|---|---|---|
| Chance of a visible secondary tumor | 17.1% [16.4–17.9] | 13.5% [12.8–14.2] |
| Chance of a hidden reservoir (dormant or sponge-held cells) | 21.7% | 32.4% |
| First visible tumor (median) | month 51 | month 62 |

The sponge trades visible tumors for hidden leftover cells, and delays tumors by about a year. It does this in every cancer type, and the order of cancer types does not change: lung highest, prostate lowest.
- The public data could not tell whether the sponge exists. Fits with and without it were equally good.

## Novel / unexpected findings
1. **A "ceiling".** With the sponge on, even the strongest anti-dormancy or anti-settling settings could only clear about 73–76% of simulated patients, versus 97–100% with it off. For example, with the strongest checkpoint, clearance was 76.1% [74.4–77.8] with the sponge vs 100% without it.
   The leftovers are cells parked in the blood-side sponge, which those levers never touch. No visible tumors formed in those patients.
   Only reducing shedding or destroying held cells got past the ceiling. This depends on the assumption that the sponge itself destroys nothing.
2. **More sponge did not mean more dormancy.** The share of cells that ever went dormant peaked at a small sponge opening (39.7%) and fell at wide openings (34.8%). Both differences are beyond chance.
3. **Timing mattered less with the sponge.** Without it, starting an anti-dormancy setting at month 108 instead of month 1 lost 7.7 points of clearance. With it, the loss was only 1.9 points. Reducing shedding stayed equally time-sensitive either way.
4. **Two settings working together.** Closing the blood-side sponge alone gave about 73% clearance. Raising the checkpoint alone also gave about 73%. Doing both gave 98.6%, far more than either.
5. **Filling the sponge to its limit changed nothing important.** Even when the sponge overflowed in two-thirds of runs, tumor and clearance rates did not move.
6. **What was not found:** no dose-response curves that reverse direction among the standard settings, no pairs that flip from helping to hurting, no change in the cancer-type order, and no clear shift in favourite organs.

## Which extra layers mattered
- **No effect:** heat analogy (by design). Material behaviour and physics have no effect unless the sponge is on.
- **Changed outcomes:**
  - Immune exhaustion: more cells cleared.
  - Tissue stiffness: made organ patterns less like patients'.
  - Re-spreading from secondary tumors: moved the 2+ organ share toward the patient data (44% → 54%).
  - Niches: a small effect.
- **Surprising combination:** all layers together barely changed the fit with the sponge off. With the sponge on, they made it clearly worse, mostly because of the sponge-material layer.

## Robustness
I re-ran the main experiments with 8 alternative fits:
- slower or faster dormant-cell clearance;
- lower or higher incidence targets;
- a different organ target;
- no patient differences;
- the mouse-data organ ranking.

The settings that block visible tumors worked in every version. How strongly "clearing dormant cells" works depends on a number nobody has measured.

## How sure can we be?
Every sponge and layer setting is an assumption, because no study measures these things directly. Some experiments used fewer simulated patients because the computer was busy, so their ranges are wider. This is a test of a mechanism, not evidence about real patients.

**Files:** RESULTS_SUMMARY.md (details and numbers), CALIBRATION.md, SPONGE_MODULE.md, LAYERS.md, UPDATE_SEQUENCE.md, SOURCES.md, charts/ and data/.
