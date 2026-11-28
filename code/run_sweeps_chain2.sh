#!/bin/bash
cd "$(dirname "$0")"
while kill -0 222602 2>/dev/null; do sleep 20; done
python3 run_sweep_v3.py ablation
python3 run_sweep_v3.py vtprofile
ORO_NSEED=300 python3 run_sweep_v3.py timing
ORO_NSEED=300 python3 run_sweep_v3.py pairs
ORO_NSEED_SAT=150 python3 run_sweep_v3.py saturation
echo SWEEPS_A_DONE
