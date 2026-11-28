#!/usr/bin/env python3
"""Audit runs: chronicles (Dictator/Transcriber), Genesis closure, Levy-from-events, whole-vs-decomposed reconcile,
and the isolation test (a degraded part is cut off, then reconciled)."""
import json, pandas as pd
from multiprocessing import Pool
import oro_cascade as C, pcfg
P = pcfg.load(); V = pcfg.views(P)

def iso_one(args):
    name, k = args; seed = P["cancers"][name]["seed"] * 1000 + k
    whole = C.run(name, seed, V[name], sig=True)
    iso = C.run(name, seed, V[name], mode="decomposed", isolate=(1, 20, 60), sig=True)
    dpre = C.reconcile_whole_vs_parts(whole, iso)
    rec = C.run(name, seed, V[name], mode="decomposed", sig=True)          # link restored, replay = reconciliation
    dpost = C.reconcile_whole_vs_parts(whole, rec)
    return dict(cancer=name, seed=seed, **{f"pre_delta_{x}": dpre[x] for x in ("overt", "dorm_alive", "levy", "cleared")},
                pre_consistent=dpre["consistent"], post_consistent=dpost["consistent"],
                isolated_months=41, census_ok_iso=iso["census_ok"], levy_ok_iso=iso["levy_ok"])

if __name__ == "__main__":
    out = {}
    for name, c in P["cancers"].items():
        r = C.run(name, c["seed"], V[name], record=True, sig=True)
        d = C.run(name, c["seed"], V[name], mode="decomposed", sig=True)
        rec = C.reconcile_whole_vs_parts(r, d)
        open(f"data/audit_chronicle_{name.replace('+','plus').replace(' ','_')}.txt", "w").write(
            f"# Dictator/Transcriber chronicle, {name}, seed {c['seed']} (critical events: colonize, exit attempt, recycle)\n" +
            "\n".join(r["_chronicle"]) + "\n")
        out[name] = {k: v for k, v in r.items() if not k.startswith("_")}
        out[name]["levy_from_event_log"] = r["_levy_from_events"]; out[name]["genesis_history_closed"] = r["_genesis_closed"]
        out[name]["whole_vs_decomposed_consistent"] = rec["consistent"]; out[name]["event_log_length"] = len(r["_events"])
        pd.DataFrame(r["_events"], columns=["month", "kind", "cell_id", "organ_idx"]).to_csv(
            f"data/audit_eventlog_{name.replace('+','plus').replace(' ','_')}.csv", index=False)
    json.dump(out, open("data/audit_summary.json", "w"), indent=1, default=str)
    with Pool(8) as pool:
        rows = pool.map(iso_one, [(n, k) for n in P["cancers"] for k in range(100)])
    df = pd.DataFrame(rows); df.to_csv("data/isolation_test.csv", index=False)
    g = df.groupby("cancer").agg(runs=("seed", "count"), nonzero_delta_before_reconcile=("pre_consistent", lambda x: int((~x).sum())),
                                 consistent_after_reconcile=("post_consistent", "sum"))
    print(g); print(df[["pre_delta_overt", "pre_delta_dorm_alive", "pre_delta_levy"]].abs().mean())
    g.to_csv("data/isolation_test_summary.csv")
