# Review of github.com/caitlynrandels-del (all public repos)
Reviewed 24 Nov 2026. GitHub lists 27 public repos (via the public API); all 27 were cloned over HTTPS (read-only) into `repos/`. Nothing was pushed.
Speculative modeling only; no clinical claims.

## One line per repo
| Repo | One-line summary |
|---|---|
| Oroboro | Main repo: the `<!DOCTYPE Oroboro>` "world instantiation" runtime, plus `consciousness-mapping/` with the framework summary, metastasis case study, testbed paper, NaCl mesh note, and the earlier metastasis Python sims. |
| oroboro-relay | "Resilient ATC Companion": state reduction, delta reconciliation, isolation and Levy applied to the 13 Nov 2026 FAA outage; holds `oroboro-core.js` (Nexus/Transcriber/Dictator/Levy/Genesis/RelationalSim) and the 18-node `metastasis-sim` sketch. |
| oroboro-os | "Operating system for the thought process" in one HTML/JS file: Genesis, Nexus, Transcriber, Levy, memory and a blender, plus Epic Universe / Avalanche pipeline notes. |
| ORB | Oroboro MemoryOS prototype (core mind loop, memory and entity tracking, language and MIDI input, game layer, product docs). |
| sky-ari-ai | Plain-text blueprint for the Sky/Ari AI mind: Salience Engine (threshold 0.65), Garden of Thresholds recycling, homeostasis, decision engine, logistics mesh, OASIS C#/Swift bridges. `Homeostasis.txt` and `Metabolic System.txt` are empty. |
| AegisMesh | Browser prototype of a self-healing logistics mesh with salience scoring, homeostatic feedback and reroute events (a copy of the Sky logistics app). |
| State-Engine-Interface | Python "stateful particle engine" template: finite-state-machine particles, world, API; zero hardcoded domain data. |
| SimulationEngine---Template---Stateful-Particle-Engine | JS/Python stateful particle template with industry examples, a gene-expression activator/repressor field, and a write-up on FSM models of cell and DNA decisions. |
| Simulation-Platform-ORO- | Agent-based SIR/SEIR infectious-disease simulator (FastAPI backend, 3D dashboard); not a cancer model. |
| OpenSourceDATASim | Packaged React artifact: a data simulation UI (the README is a copy of the clinical-simulation platform readme). |
| Paradox-Engine-via-Oroboro | Single-file canvas "Paradox Engine": breathing cell membrane, particles, MIDI-reactive visuals. |
| Orroboro-Wildfire-Sim-3D-Spatial- | Three.js wildfire visualization modeled as a predator/prey ecology. |
| Oroboro_Auto | Single-file car-dealer service-lane visualizer pulling NHTSA/EPA data. |
| Oroboro-Widgets-KISS-Style-... | Small single-file Oroboro widget pages (index, MetaWidget). |
| oroboro-launcher | `oro` CLI that turns source files/folders (HTML, Python, Swift/VisionOS) into runnable apps. |
| Track-Generator | Bounded Catmull-Rom spline track generator for the Oroboro visualizer. |
| BROADWAY-PROJECTION-MASTER | Single-HTML "living void" stage projection (collector orb, firefly motes, show-control hooks). |
| Full-Interactive-React-App-Firefly-Edition- | Cyberpunk React mini-game: an orb captures fireflies into jars. |
| The-Live-Rig-Power-Play | React + Tailwind MIDI-visualizer web app, single build. |
| VisionRxGuesstimate | visionOS (Swift) app for rough prescription guesstimation with acuity, blur and astigmatism tests. |
| colorado-water-rights-assistant | Python/HTML research assistant over Colorado DWR/CDSS public water-rights API (not legal advice). |
| Meta-Thesis | Only a link to a Meta AI share ("Proof") and a title. |
| dnd_ar_widget | Single-file D&D "Hedwig" widget. |
| DnD_Widget_ChatGPT | Single HTML D&D widget (`indelx.html`). |
| O.W.L.S | One HTML file: node & synapse visualizer. |
| Wattson-Widget | One HTML file: "Stat-Clock HUD". |
| wii | One HTML file; README says "Neat!". |

## Oroboro mechanisms found, and where each is used in the new sim (`oro_cascade.py`)
| Mechanism | Where it lives in the repos | How the new sim uses it |
|---|---|---|
| **State reduction** | `oroboro-relay/oroboro-core.js` `getIndependentState` / `getPeerSummaries`; framework summary: "decompose into independent parts, process separately, recombine" | Each `Part` holds only its own cells plus a small Nexus "peer summary" (active-cell count, sum of epigenetic state) from the previous month. |
| **Relay chunking / isolation** | `oroboro-relay` sectors, `isolateSector()`, "Local state continues… reconcile on reconnect" | The system can run as 1 whole part or K=4 parts (cell id mod K). Isolation test: one part's link is dropped for months 20–60, then reconciled. |
| **Delta reconciliation** | relay `recombine()` (but it uses a `Math.random` delta, and the sketch's `reconcile()` is cosmetic); NaCl note "invert the lattice and restabilize" | Real reconcile: the decomposed run is compared to the whole-system run (counts, Levy, per-cell state signature) and must match exactly; plus census conservation and Levy-ledger arithmetic. |
| **Levy weighting** | `OroboroLevy` (toll/weight ledger); sketch +8/+5; paper weights clear +1, detach +7, fail +2, colonize +14; +4 spontaneous exit in `corrected_multi_cancer_sim.py` | One ledger, all five weights incl. the +4 exit. Totals are recomputed from event counts and must agree. |
| **Nexus** | register / archive / telemeter + metrics `{deltas, reconciliations, isolations}` | Registry (Genesis record), archive of monthly telemetry, metrics counters. |
| **Transcriber / Dictator** | chronicles; critical-event flag; "Dictator ingests streams" | Event chronicle of critical events (colonize, exit attempt, recycle) in audit runs (`data/audit_*`). |
| **Genesis** | origin identity, infinite foundational weight, "all histories mirror back" | Origin record per cancer; origin identity epigenetic = 0.5; audit check that every event traces back to a shed cell. |
| **Salience engine** | `CombinedAiSalience.txt`: weights novelty .30 / tension .25 / coherence .25 / resonance .20; commit ≥ 0.65, buffer ≥ 0.325, else recycle (Garden of Thresholds); weights adapt under tension | A salience gate scores each arrest and each reawakening attempt: commit proceeds, buffer defers, recycle clears the cell (+1 clear). |
| **Homeostasis / metabolic regulation** | `MetaToolsAndHomeostasis_*.cs`: threshold rises 0.65 → 0.85 under load ("pickier"); `Garden of Thresholds` | Load = active disseminated cells; above a load limit the salience threshold rises by +0.20 and the weights shift toward novelty. |
| **Mesh consensus** | NaCl note: keep only edges that agree | A colonization is kept only if the event ledger, a heat-trace layer and the final cell census agree per organ. |
| **Heat-trace** | metastasis case study | Second observational layer (organ intensity) used by consensus. |
| **Finite-state particles** | State-Engine-Interface `StateMachine`, SimulationEngine FSM write-up | Cells are FSM particles: circulating, dormant, overt, cleared, lost. |

## Things in the repos that were not used, and why
- Empty files (`Homeostasis.txt`, `Metabolic System.txt`): there is no stored definition, so the homeostasis rule comes only from `MetaToolsAndHomeostasis_*.cs` and `Automated immune/Metabolic System.txt` (Garden of Thresholds).
- The relay's random "delta" and the sketch's cosmetic `reconcile()` are not used. Reconciliation here is a real comparison.
- `Simulation-Platform-ORO-` (SIR/SEIR) is a different model type and was only noted.
- The "Documented Proof" FSM document in SimulationEngine is a literature-style essay; it is the justification for cells-as-state-machines, not data.
