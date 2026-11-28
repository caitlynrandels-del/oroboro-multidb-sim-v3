#!/bin/bash
# Main calibrated experiment set (params_calibrated.json = main_MSK), then audit.
cd "$(dirname "$0")"
set -e
python3 run_all.py baseline single
python3 run_all.py fine timing pairs triples quads
python3 audit.py
echo MAIN_DONE
