#!/bin/bash
# Reduced experiment set (baseline, single-lever, timing) for each alternative calibration scenario.
# Outputs land in data/sensitivity/<scenario>/ (raw_*.csv, summary_*.csv).
cd "$(dirname "$0")"
while pgrep -f "calibrate.py" >/dev/null || pgrep -f "run_main.sh" >/dev/null; do sleep 20; done
for S in alt_RII sens_shed2 sens_dormclr_lo sens_dormclr_hi sens_dtc_m12 sens_inc_lo sens_inc_hi; do
  f=data/calibration/params_$S.json; [ -f "$f" ] || { echo "missing $f"; continue; }
  mkdir -p data/sensitivity/$S
  ORO_PARAMS=$f ORO_TAG="SENS-${S}__" python3 run_all.py baseline single
  ORO_PARAMS=$f ORO_TAG="SENS-${S}__" python3 run_all.py timing
  mv data/raw_SENS-${S}__* data/summary_SENS-${S}__* data/sensitivity/$S/
done
echo SENS_DONE
