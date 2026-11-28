#!/bin/bash
cd "$(dirname "$0")"
python3 run_sweep_v3.py single
python3 run_sweep_v3.py ablation
python3 run_sweep_v3.py vtprofile
python3 run_sweep_v3.py timing
python3 run_sweep_v3.py pairs
python3 run_sweep_v3.py saturation
echo SWEEPS_A_DONE
