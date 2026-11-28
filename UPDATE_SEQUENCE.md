# UPDATE_SEQUENCE.md: update-handling routine for parameter updates

The routine was added at the user's request at 5:23 PM PT on 26 Nov 2026 and went live at 5:24 PM PT (`data/update_sequence_status.txt`). The code is in `code/update_sequence.py` and the log is in `data/update_sequence_log.jsonl`, one JSON record per update.

## Mapping (user's step name → operation)
| # | Step | Operation | Check recorded |
|---|---|---|---|
| 1 | **quick fix** | Applies the proposed change (a new parameter dict, or a function of the old one) to a **staged copy**. The live file is untouched. | Staged SHA-256 and the list of changed keys |
| 2 | **UPDATE ALL** | Propagates the staged change to every dependent file, also staged. Example: `params_calibrated.json` mirrors `params_multidb_main.json`. | Hash of each staged dependent |
| 3 | **undo** | Discards the staged copies. Verifies the live target and dependents still match the pre-update snapshot byte for byte. | `restore_exact` (SHA-256 equality) |
| 4 | **Timestamp** | Logs the change with a PT timestamp, before and after hashes, and the changed keys. | `timestamp_pt` |
| 5 | **do it again** | Re-applies the same change from the restored snapshot. Verifies the result is byte-identical to the first application, including dependents. This is a determinism/idempotence check. | `identical` |
| 6 | **syntax → autocorrect** | Validates schema, types and ranges, and auto-corrects only clearly invalid formatting: numeric strings become numbers, and probabilities outside [0,1] are clamped. Every correction is logged. Non-finite values and negative positive-only parameters are rejected, not "fixed". Valid values are never touched. | `corrections`, `errors` |

The verified result is committed atomically (temp file, then rename) only if three conditions hold: undo was exact, do-it-again was identical, and there were no errors. Otherwise nothing is written and the record shows `verified: false`.

**Probability keys** are listed in `PROB_KEYS`, and every `organ_permissiveness.*` entry is treated as a probability. **Positive-only keys:** shed_rate, exit_p, frailty_k, capacity, hardcap_mult, months, rest_load.

## Where it is wired
- **`code/calibrate_v3.py`**: the final `params_<scenario>.json` write goes through `apply_update`. This applies to every calibration process started after go-live.
- **`params_calibrated.json`**: the final write went through the routine at go-live. It was verified, made 0 corrections, and the output is byte-identical.
- **The running calibration process** started before the module existed, so it **could not be hot-patched**.
  - Its remaining outputs (`params_profile_shed0.5.json`, `params_profile_shed2.0.json`) are passed through the routine as they appear, by the watcher `code/update_watch.py`.
  - Iterate-level updates inside that already-running loop are **not** covered.
- **Retroactive verification pass**: `python3 code/update_sequence.py` ran on all finished `data/calibration/params_*.json`.
- **Self-test**: `data/update_sequence_selftest.jsonl` shows a clamp of 1.3 → 1.0, a numeric-string fix, and the rejection of a NaN with no write.

## Result
- **The routine changed no parameter values.**
- All 14 finished calibration files: verified, 0 corrections, 0 errors.
- `params_calibrated.json`: verified, 0 corrections, 0 errors.
- Canonical re-serialization is byte-identical to the original files.

The routine only validates and logs. It is not part of the model dynamics.
