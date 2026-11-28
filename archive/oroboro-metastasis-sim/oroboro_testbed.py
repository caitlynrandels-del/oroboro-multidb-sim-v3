#!/usr/bin/env python3
"""
Oroboro metastasis architecture testbed (speculative modeling only; no clinical claims).

Two parts:
  1. sketch_port()  - headless, seeded port of oroboro-relay/metastasis-sim/index.html
  2. run_cancer()   - the paper's 'corrected multi-cancer' model, ported from
                      Oroboro/consciousness-mapping/corrected_multi_cancer_sim.py with the
                      RNG call order preserved bit-for-bit, so the paper's table reproduces.

Architecture made explicit (additions vs the original are marked ADDED):
  state reduction      -> every Cell is an independent part updated only from its own state
  Levy weighting       -> every event goes through Ledger.log(kind) with a weight from params
  delta reconciliation -> reconcile() (ADDED): recomputes Levy from the event ledger and from
                          counts x weights and compares with the running total; checks cell
                          census conservation. Uses no random numbers, so it cannot change results.
"""
import random, json, os, collections
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
def load_params(path=None):
    with open(path or os.path.join(HERE, "params.json")) as f:
        return json.load(f)

# ---------------------------------------------------------------- 1. sketch port
def sketch_port(seed, P=None):
    """Faithful port of the HTML sketch. Variable names kept: cells[id,x,y,attached,energy,vx,vy], levy.
    Pulse scheduling (button clicks in the browser) is ADDED: n_pulses random pulses."""
    P = (P or load_params())["sketch_port"]
    rnd = random.Random(seed)
    cells = [dict(id=f"C{i+1}", x=rnd.random()*0.8+0.1, y=rnd.random()*0.7+0.15,
                  attached=True, energy=0.4+rnd.random()*0.4, vx=0, vy=0) for i in range(P["n_cells"])]
    levy = 0
    for _ in range(P["n_pulses"]):
        if rnd.random() < P["p_detach_pulse"]:           # pulseDetach()
            cand = [c for c in cells if c["attached"]]
            if cand:
                c = cand[int(rnd.random()*len(cand))]
                c["attached"] = False
                c["vx"] = (rnd.random()-0.5)*0.004; c["vy"] = (rnd.random()-0.5)*0.004
                levy += P["levy_detach"]
        else:                                             # pulseAttach()
            free = [c for c in cells if not c["attached"]]
            if free:
                c = free[int(rnd.random()*len(free))]
                c["attached"] = True; c["vx"] = c["vy"] = 0
                levy += P["levy_attach"]
    # reconcile() in the sketch only writes a timestamp/label: no delta is computed. Nothing to port.
    return dict(detached=sum(not c["attached"] for c in cells), levy=levy,
                cleared=0, dormant=0, colonized=0)   # the sketch has no such states

# ---------------------------------------------------------------- 2. multi-cancer model
@dataclass
class Cell:
    id: str
    attached: bool = True
    dormancy: float = 0.0
    epigenetic_state: float = 0.5
    immune_evasion: float = 0.4
    microenvironment_fit: float = 0.5
    organ: str = "primary"
    levy_weight: float = 0.0     # unused in original; kept for fidelity

@dataclass
class Ledger:
    """Nexus-style telemetry + OroboroLevy accumulator."""
    W: dict
    levy: float = 0.0
    events: list = field(default_factory=list)
    def log(self, t, kind, msg):
        w = self.W[kind]
        self.levy += w
        self.events.append((t, kind, msg, w))

def reconcile(ledger, cells, n0, P):
    """ADDED delta reconciliation. Returns dict with deltas; all must be 0 for 'COHERENT'."""
    W = P["levy_weights"]
    counts = collections.Counter(k for _, k, _, _ in ledger.events)
    from_ledger = sum(w for _, _, _, w in ledger.events)
    from_counts = sum(W[k]*counts[k] for k in W if not k.startswith("_"))
    cleared = counts["clear"]
    census_ok = (len(cells) + cleared == n0)
    d_ledger = ledger.levy - from_ledger
    d_counts = ledger.levy - from_counts
    only_std = all(counts[k] == 0 for k in ("exit_attempt",))
    return dict(delta_running_vs_ledger=d_ledger, delta_running_vs_counts=d_counts,
                census_ok=census_ok, counts=dict(counts),
                std4_levy=sum(W[k]*counts[k] for k in ("clear", "detach", "fail", "colonize")),
                uses_nonstandard_weight=not only_std,
                coherent=(abs(d_ledger) < 1e-9 and abs(d_counts) < 1e-9 and census_ok))

def run_cancer(name, organ_perm, seed, P=None, verbose=False):
    P = P or load_params()
    W = P["levy_weights"]; D = P["dormancy"]
    random.seed(seed)                                  # global RNG, as in the original
    n = P["n_cells"]
    cells = [Cell(id=f"{name[:3].upper()}{i+1:03d}",
                  epigenetic_state=random.random(),
                  immune_evasion=P["cell_init"]["immune_evasion"][0] + random.random()*P["cell_init"]["immune_evasion"][1],
                  microenvironment_fit=random.random()) for i in range(n)]
    L = Ledger(W)
    overt = pref_mets = 0
    preferred = max(organ_perm, key=organ_perm.get)
    mix = P["fit_epigenetic_mix"]
    colonized_organs = []
    t = 0
    for _ in range(P["months"]):
        t += 1
        if random.random() < P["p_dissemination_event_per_month"]:          # detach/clear pulse
            cands = [c for c in cells if c.attached and c.organ == "primary"]
            if cands:
                c = random.choice(cands)
                if random.random() < P["p_clear_given_dissemination"]:
                    L.log(t, "clear", f"{c.id} cleared in circulation"); cells.remove(c)
                else:
                    c.attached = False
                    c.dormancy = min(1.0, c.dormancy + D["detach_gain"])
                    L.log(t, "detach", f"{c.id} detached -> dormant candidate")
        if random.random() < P["p_colonization_attempt_per_month"]:         # colonization attempt
            free = [c for c in cells if not c.attached]
            if free:
                c = random.choice(free)
                organ = random.choices(list(organ_perm.keys()), weights=list(organ_perm.values()))[0]
                fit = c.microenvironment_fit * organ_perm[organ] * (mix[0] + mix[1]*c.epigenetic_state)
                thr = P["fit_threshold_preferred"] if organ == preferred else P["fit_threshold_other"]
                if fit > thr and random.random() < P["p_colonization_accept"]:
                    c.attached = True; c.organ = organ
                    c.dormancy = max(0.0, c.dormancy - D["colonize_loss"])
                    overt += 1; colonized_organs.append(organ)
                    if organ == preferred: pref_mets += 1
                    L.log(t, "colonize", f"{c.id} COLONIZED {organ} (fit={fit:.2f})")
                else:
                    L.log(t, "fail", f"{c.id} failed {organ} (fit={fit:.2f})")
                    c.dormancy = min(1.0, c.dormancy + D["fail_gain"])
        for c in cells[:]:                                                   # dormancy-exit attempts
            if c.dormancy > D["exit_eligible_above"] and random.random() < D["exit_rate"]*c.epigenetic_state:
                L.log(t, "exit_attempt", f"{c.id} spontaneous exit attempt"); c.dormancy *= D["exit_dormancy_factor"]
    dormant = sum(1 for c in cells if c.dormancy > D["high_dormancy_cutoff"])
    rec = reconcile(L, cells, n, P)
    cnt = rec["counts"]
    res = dict(cancer=name, seed=seed, preferred_organ=preferred, cells_remaining=len(cells),
               overt_mets=overt, preferred_mets=pref_mets, high_dormancy=dormant, levy=L.levy,
               cleared=cnt.get("clear", 0), detached=cnt.get("detach", 0), failed=cnt.get("fail", 0),
               colonized=cnt.get("colonize", 0), exit_attempts=cnt.get("exit_attempt", 0),
               colonized_organs=colonized_organs, reconcile=rec)
    return res

def row_matches(res, tab):
    return (res["preferred_organ"] == tab["preferred"] and res["overt_mets"] == tab["overt"] and
            res["preferred_mets"] == tab["preferred_mets"] and res["high_dormancy"] == tab["dormant"]
            and res["levy"] == tab["levy"])

if __name__ == "__main__":
    P = load_params()
    out = {}
    for name, cfg in P["cancers"].items():
        r = run_cancer(name, cfg["organ_permissiveness"], cfg["seed"], P)
        t = P["paper_table"][name]
        print(f"{name:11} seed={cfg['seed']:3} pref={r['preferred_organ']:5} overt={r['overt_mets']} pref_mets={r['preferred_mets']} "
              f"dormant={r['high_dormancy']} levy={r['levy']:.0f} | events clear={r['cleared']} detach={r['detached']} "
              f"fail={r['failed']} col={r['colonized']} exit={r['exit_attempts']} | MATCH={row_matches(r, t)} "
              f"coherent={r['reconcile']['coherent']}")
        out[name] = r
    json.dump(out, open(os.path.join(HERE, "results_table_reproduction.json"), "w"), indent=1)
