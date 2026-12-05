# oroboro-multidb-sim-v3

Oroboro metastatic-cascade relational testbed (v3). **Speculative modeling only. No clinical claims, no medical advice.** It is an architecture testbed, not a medical model.

v3 is the preceding run (about 1.36 million simulated patients plus 14 fitting runs): multi-database calibration, sponge on/off, optional layers and the staged-update routine. Start with `RESULTS_SUMMARY.md` and `README_PLAIN.md`. The later, more precise rerun is [oroboro-multidb-sim-v4](https://github.com/caitlynrandels-del/oroboro-multidb-sim-v4).

`archive/` holds code, docs and parameter files only from the earlier iterations of this workstream (see `archive/README.md`).

Related: [metastatic-cascade-analysis](https://github.com/caitlynrandels-del/metastatic-cascade-analysis) (papers and analysis), [epilepsy-sim](https://github.com/caitlynrandels-del/epilepsy-sim) (the same architecture adapted to seizure dynamics), [Oroboro](https://github.com/caitlynrandels-del/Oroboro).

## Layout
- `code/` — all Python and shell code (calibration, sweeps, sponge module, layers, update-sequence safety routine, analysis, charts) and parameter files
- `*.md` — results summary, plain-language readme, calibration, sponge, layers, update sequence, sources
- `params_calibrated.json`, `params_provenance.csv`, `data_reference_table.csv` — calibrated parameters and where each public number came from
- `data/` — summary CSVs, analysis tables, logs, targets (text files under 1 MB)
- `charts/` — charts as SVG wrappers (each embeds the original PNG)
- `sources/` — metadata for public sources (PubMed/EuropePMC records)

## Not included (and why)
- Raw per-run sweep dumps (`data/**/raw_*.csv.gz`, up to 10 MB each): binary, too large for the text-only upload path used here. The summary CSVs are included; the raw dumps can be regenerated with `code/run_sweep*.py` and the stated seeds.
- Original PNG charts (replaced by SVG wrappers), zip archives, and third-party page captures (SEER fact-sheet HTML, PMC full-text XML, MetMap page): cite the original sources listed in `SOURCES.md` instead.
- `data/raw/` source downloads (e.g. the MetMap supplement zip): third-party files, fetch from the original publishers.

Public data used: MSK-MET, metsDB, TCGA, MetMap 500, SEER and literature anchors (see `SOURCES.md`). Only publicly available data under their terms was used; nothing behind a login.

## Copyright / License
Copyright (c) 2026 Caitlyn Connor Randels. All rights reserved.

Viewing and interacting with the site at https://ccrandels.com/ is permitted. Copying, modifying, redistributing, or reusing the code, design, data, or concepts (including Oroboro, Orb logic, Unified System, and RMF) without written permission is prohibited.
