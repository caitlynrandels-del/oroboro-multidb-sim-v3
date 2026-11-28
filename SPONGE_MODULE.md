# SPONGE_MODULE.md: the sponge / absorption intermediary

Speculative modeling / architecture testbed. No clinical claims.

## 1. Definition used (Caitlyn Randels, 26 Nov 2026)
- A porous structure that sits between independent reduced states and their reconciled whole.
- It absorbs local deltas, heat signatures, cognitive load or mesh noise without needing tight coupling.
- It has **capacity** (how much it holds before it saturates) and **permeability** (how readily it releases what it absorbed).
- It makes independent processing safe: parts can diverge, the sponge soaks up the divergence, and delta reconciliation squeezes out a coherent observable result.
- Mappings:
  - membrane/locking = outer skin;
  - Levy = measure of absorbed content;
  - HardCapIntegration = saturation point;
  - malleable Flubber/Play-Doh = deformable body;
  - heat-trace = visible moisture gradient.
- It does not replace Nexus or Genesis. It is the relational medium between them.

## 2. Where it sits in the model
In the model, the "independent reduced states" are the `Part` objects: each holds a subset of cells and sees only its own cells plus last month's Nexus peer summary. The "reconciled whole" is the Nexus recombination plus the whole-vs-decomposed delta reconciliation in `oro_cascade.py`. The sponge sits between the two:
- Parts write into the sponge.
- The sponge's state reaches the parts only through the **lagged, reconciled whole**: last month's total fill per compartment, the same channel the homeostasis threshold already uses. It never couples parts directly. This is how "no tight coupling" is implemented, and it is why a run split into 4 parts gives exactly the same per-cell result as the whole-system run with the sponge on. This was verified in every sweep condition (`recon_inconsistent` = 0).
- Genesis (origin identity) and Nexus (registry/telemetry) are unchanged. The sponge owns neither identity nor registry.

## 3. Layer 1: bookkeeping sponge (`code/sponge.py`, `BookkeepingSponge`)
This layer is observer-only. It reads copies of monthly summaries, uses no random numbers and never writes model state.

| Channel | What is absorbed each month (inflow) |
|---|---|
| census_delta | \|sum over parts of active cells − active cells the Nexus received\|. Non-zero only when a part's link is down (isolation). |
| levy | Levy increment this month (sum over parts). Levy is the measure of absorbed content. |
| heat | Heat-trace increments (organ intensity). |
| load | Homeostatic load above rest (active cells / rest_load − 1, floored at 0). |

Rules for each channel:
- absorbed = min(inflow, capacity − fill). Anything over is **spill**, i.e. HardCap overflow.
- release = permeability × fill, sent to the reconciliation stream.
- The capacity is deformable: it stretches toward HardCap = capacity × hardcap_mult under sustained load and relaxes back when the load drops.
- At the end of the run, reconciliation squeezes out whatever is left.

Checks:
- Conservation: inflow = released + squeezed + spill.
- The reconciled Levy stream (released + squeezed + spill) must equal the model's Levy total.

Parameters (all assumptions): capacity census 5, levy 50, heat 1, load 0.5; permeability 0.2/month; hardcap_mult 3; deform 0.5.

Result: see RESULTS_SUMMARY.md §Sponge, `data/sponge/bookkeeping_isolation_*.csv`, and the observer columns in every `data/sweep/summary_*.csv`. The layer is purely observational and leaves biological outcomes unchanged when the same seeds are run with it on and off.

## 4. Layer 2: biological buffer (`code/oro_cascade.py`, cell state `SPONGE=5`; defaults in `sponge.DEFAULT_BIO`)
This is a saturable absorbent compartment that changes cell fates. It has 5 compartments: 0 = circulation reservoir, 1–4 = one reservoir per organ.

| Feature (user term) | Implementation | Default (assumption) |
|---|---|---|
| Membrane / locking (outer skin) | Gated entry. Each month a circulating cell enters reservoir 0 with probability `circ_gate × availability`. A committed dormant-exit attempt (a dormant cell that woke and passed the establishment checkpoint) is soaked by its organ's reservoir with probability `dorm_gate × availability`, *before* it can try to colonize. | circ_gate 0.10, dorm_gate 0.50 |
| Capacity / saturation | availability = max(0, 1 − fill/capacity), computed from last month's reconciled fill. | capacity 40 Levy units per compartment |
| Levy = measure of absorbed content | Each held cell carries its Levy weight: +7 (detach) for a circulating cell, +4 (exit) for a dormant-exit attempt. Fill is measured in Levy units. | — |
| HardCapIntegration (saturation point) | Upper limit of the deformable capacity, = capacity × hardcap_mult. Months at HardCap are logged. | hardcap_mult 3 |
| Deformable body (Flubber / Play-Doh) | Capacity stretches toward HardCap in proportion to an exponential moving average of fill fraction, and relaxes back when the load falls. | deform 0.5, relax rate 0.2/month |
| Permeability | Each month each held cell is released with probability `permeability`: back to circulation (reservoir 0), or back to dormancy in its organ (organ reservoirs). | 0.05/month (mean hold about 20 months) |
| Squeeze-out | Optional clearance of held cells (`kill`). 0 = pure buffer; > 0 = filter. Counted as a clearance (+1 Levy). | 0 (the "filter" variant uses 0.05) |
| Heat-trace = moisture gradient | Monthly fill fraction per compartment is logged (`_sp_trace`). Reported as a gradient across organs, with peaks and months at HardCap. | — |
| Interaction with reconciliation | Census includes held cells. Sponge conservation is absorbed = released + squeezed-out + held, in Levy units (`sponge_ok`). Whole vs 4-part delta reconciliation includes the sponge counts. | — |

Outcome definitions with the sponge on:
- "Eliminated" requires no overt lesion, no dormant cell **and no sponge-held cell** at month 120.
- "Reservoir" = dormant or sponge-held.
- Circulation loss (calibration target) counts circulating cells cleared inside the circulation reservoir.

**Assumptions.** No public dataset measures any sponge parameter. All of them are assumptions, and they were swept:
- capacity 1–448;
- permeability 0.002–1;
- circ_gate 0–0.9;
- dorm_gate 0–1;
- kill 0–0.5;
- deform 0–1.

In calibration scenario `sponge_fit`, only the circ_gate is fitted (to the ever-dormant target), with the establishment checkpoint frozen at the sponge-off fit. That avoids two parameters fighting over one target.

## Results summary (details in RESULTS_SUMMARY.md, sections 3, 4 and 6)
- **Bookkeeping layer:** observational only. Same-seed sponge on vs off gives identical outcomes in all checked runs (0 mismatches across every sweep), and conservation plus Levy matching held in 100% of runs (`data/sponge/bookkeeping_isolation_summary.csv`).
- **Biological buffer, default, ON vs OFF (2,000 seeds × 5 types, paired differences):**
  - P(overt): −0.037 (−0.041 to −0.033);
  - P(reservoir): +0.107 (+0.101 to +0.113);
  - P(elim): −0.069 (−0.075 to −0.065);
  - median first-overt month: 51 → 62.
- **Fill gradient:** at calibrated load, circulation peak fill is 0.08–0.10 and organs stay at or below 0.011. No run hit HardCap.
- **Saturation:** with HardCap hit in up to 66% of runs (capacity 2, shedding ×64), outcomes are still unchanged within CIs. Only the held count scales with capacity.
- **Calibration:** the public targets neither require nor reject the sponge (loss 4.64 ON vs 5.02 OFF). The fitted circ_gate is 0.076.
- **Emergent behaviours:**
  - an elimination ceiling of about 0.73–0.76 for dormancy and establishment levers;
  - a non-monotonic ever-dormant fraction vs circ_gate;
  - flattened onset dependence;
  - synergy between the circulation gate and the checkpoint (0.986 vs about 0.73 each).
