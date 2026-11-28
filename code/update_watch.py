#!/usr/bin/env python3
"""Applies the update sequence to calibration outputs written by processes that started before update_sequence.py existed
(they cannot be hot-patched). Polls data/calibration/params_*.json; each new or changed file goes through US.apply_update
(proposal = the file's own content, committed only if verified; the routine only validates/logs). Exits when the calibration chain logs CHAIN_DONE."""
import os, glob, time, hashlib, update_sequence as US
D = os.path.join(US.HERE, "..", "data"); seen = {}
for f in glob.glob(os.path.join(D, "calibration", "params_*.json")): seen[f] = hashlib.sha256(open(f, "rb").read()).hexdigest()
while True:
    for f in sorted(glob.glob(os.path.join(D, "calibration", "params_*.json"))):
        try: h = hashlib.sha256(open(f, "rb").read()).hexdigest()
        except FileNotFoundError: continue
        if seen.get(f) != h:
            time.sleep(2); r = US.apply_update(f, US.json.load(open(f)), context="watcher: output of pre-existing calibration process")
            seen[f] = hashlib.sha256(open(f, "rb").read()).hexdigest(); print(os.path.basename(f), r["verified"], r["steps"]["autocorrect"]["n_corrections"], flush=True)
    log = open(os.path.join(D, "calibration_chain.log")).read()
    if "CHAIN" in log.split("=== done profile_shed2.0")[-1] or "CHAIN_DONE" in log: break
    time.sleep(15)
print("watcher done", flush=True)
