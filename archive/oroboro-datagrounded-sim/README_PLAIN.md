# Plain-language summary (speculative modeling only)

**What this is.** A computer “toy world” that follows cells that leave a primary tumor, move through the bloodstream, and may settle in organs, over a 10-year (120-month) horizon. It uses the same Oroboro model as an earlier run, but this time the dials were set by fitting public numbers (registries, published studies, and an open metastasis-site dataset) instead of being chosen by hand. It is **not** medicine, not a prediction about any person, and not a treatment. The “levers” below are just dials in the model. Every result is a description of how this model behaves.

**What happens in the model, after that fit.**
1. A primary tumor sheds cells slowly — about 2 or 3 cells over 10 years in a typical run (the earlier hand-set version shed about 240). This low number is what you get if you ask the model to match a published figure: about 31% of breast-cancer patients in a pooled study had a detectable dormant cell in bone marrow.
2. About half of those shed cells are cleared in the bloodstream (about 52%). In the earlier version almost all of them were (about 94.5%). The difference comes from fitting a laboratory attrition figure together with the model’s “hold and retry” checkpoint, which leaves cells in circulation for many months.
3. Each tumor type still has a preferred organ (prostate and ER+ breast → bone, lung and melanoma → lung, colorectal → liver, under the main data source). But other organs are now almost as “welcoming,” so when a visible lesion appears it is in the preferred organ only about 37% of the time (it was about 95% before).
4. At the end of 10 years, about 27% of runs still have at least one sleeping (dormant) cell (it was 100% before). The average number left asleep is about 0.33 (it was about 10).
5. About 19.5% of runs have at least one visible (overt) lesion — similar to the earlier 22%, because visible-lesion rates were matched to published follow-up numbers. Those rates now differ a lot by type: about 5% of prostate runs, 14% of ER+ breast, 24% of colorectal, 21% of melanoma, and 34% of lung runs. About 60% of runs end with no visible lesion and no sleeping cell (“eliminated” in the model’s bookkeeping). Circulating cells still present at month 120 are not counted in that 60%; if you also require the bloodstream to be empty, the figure is about 34%.

**How it uses the Oroboro pieces** (unchanged from the earlier run).
- *State reduction*: every cell is its own small independent piece with its own random numbers. The system can be run whole or split into 4 groups that only share a short monthly summary. Both agree (checked 19,360 times; 0 mismatches).
- *Levy weights*: every event adds weight (cleared +1, shed +7, failed attempt +2, wake-up attempt +4, successful colonization +14). Totals are rechecked against the event counts.
- *Salience and homeostasis*: before a cell settles or wakes, a checkpoint scores it. High score: allowed. Middle: held back. Low: recycled (removed). When many cells are active the checkpoint is supposed to get stricter — but in this fitted version there are never enough cells for that stricter setting to turn on (the most circulating cells seen in a baseline run was 4; the trigger is 40).
- *Nexus, Dictator/Transcriber, Genesis*: a registry and monthly log, a written chronicle of key events, and an origin record that every cell traces back to.
- *Mesh consensus*: a colonization only counts if three records agree.
- *Isolation and reconcile*: when one group is cut off for 41 months, results drifted in 7% of test runs (it was about 80% in the high-shedding version, because many more events could diverge). Once the group reconnects and is replayed, all 500 test runs match again.

**The dials that were turned** (every setting: 500 random seeds × 5 tumor types). Same eight abstract levers and the same “when does the dial switch on” test as before.

**What the model did, in plain terms.**
- *The checkpoint dial is still the sharpest single control.* Raising its strictness from 0.65 to 0.80 brings both visible lesions and leftover sleeping cells under the “near zero” cutoff used in the analysis (no visible lesion in 99.3% of runs, no sleeping cell in 97.5%, 96.8% fully clear). At 0.85 those figures are 99.9%, 99.3%, and 99.2%.
- *Cutting shedding still works, and it takes a milder cut than before* (down to 10% of the already-low fitted rate for the same cutoff; down to 1% for the stricter cutoff).
- *Making all organs less welcoming* can drive visible lesions to zero, but even at 10% welcome about 9% of runs still have a sleeping cell, and circulating cells keep “fully clear” from going above about 91%.
- *Cleaning up sleeping cells* now easily shrinks the sleeping reservoir (a 10× boost is enough for the reservoir cutoff) but **no longer** gets visible lesions under 1%, even at 100×, because cells waiting in the bloodstream are not touched by that dial.
- *Bloodstream clearance, preferred-organ-only welcome, the dormancy hold, and the growth barrier* still cannot, on their own, clear both visible lesions and sleeping cells. The hold and the barrier can stop visible lesions while leaving sleeping cells behind (at a complete hold, visible lesions go to zero and sleeping cells rise to 37% of runs).
- *Combinations are easier than in the hand-set version,* mainly because many runs are already clear at baseline. Two dials often suffice, including some pairs that do not use the checkpoint. Moderate four-to-six-dial bundles, which did not reach the cutoff before, often do now. That earlier “you need the checkpoint or three strong dials” picture is sensitive to how the parameters were set.
- *Timing still matters.* A moderate bundle of six dials “cleared” 99.6% of runs if switched on from month 1, 90.9% from month 60, and 69.8% from month 108 (baseline with no bundle: 60%). Earlier is better; cells that have already settled are not undone by a late switch.
- *Which type looks “hardest” flipped.* In the hand-set run, prostate had the most visible lesions. After matching published follow-up rates, prostate has the fewest (about 5%) and lung has the most (about 34%). Prostate still has the most leftover sleeping cells on average.

**What was fitted, and what was assumed.** Public figures were used for organ-site mix (MSK-MET, with a Swedish registry as an alternative), for some follow-up incidence numbers, and for a few laboratory attrition facts. Several important choices are still assumptions: the same shedding rate for every tumor type; reading a “at diagnosis” dormant-cell study at year 10 rather than year 1 (a quick check at month 12 gives only about 5% of breast runs with a sleeping cell, not 31%); no stop to shedding after treatment; colorectal and melanoma incidence mappings; and the checkpoint and growth-barrier settings themselves. A second organ-site source (Riihimäki) would make lung and melanoma prefer brain rather than lung in the model. Holding shedding at the old high rate can still match visible-lesion rates, but then almost every run keeps a sleeping cell and the laboratory attrition targets are missed. Those caveats are written out in `CALIBRATION.md`.

**Things to keep in mind.**
- This is a model, not evidence about biology or about what any intervention would do in people. The levers are abstract settings, not therapies, drugs, or medical advice.
- “Eliminated” means no visible lesion and no sleeping cell at month 120. Cells still in the bloodstream that month are not counted in that definition (about 0.66 on average at baseline).
- Several conclusions changed when the parameters were fitted. Anything that shifted — type ranking, how concentrated lesions are in one organ, whether cleanup of sleeping cells can finish the job, whether moderate multi-dial bundles suffice — should be treated as calibration-sensitive.
- Levy totals here (about 25) are much smaller than in the hand-set run (about 1,900) simply because far fewer cells are shed.

**Files** (all in `/workspace/oroboro-datagrounded-sim/`)
- This file, `CALIBRATION.md` (how the fit was done and how good it is), `RESULTS_SUMMARY.md` (numbers and the comparison with the hand-set run), `ITERATION_LOG.md` (step-by-step log), `params_provenance.csv` (every parameter: old value, new value, source).
- Code: `oro_cascade.py` (unchanged model), `pcfg.py` (per-type parameter views), `params_calibrated.json`, `harness.py`, `run_all.py`, `audit.py`, `analyze.py`, `calibrate.py`.
- Phase-1 sources: `data_reference_table.csv`, `SOURCES.md`, `sources/`.
- Data and charts: see the file list at the end of `RESULTS_SUMMARY.md`.
