#!/bin/bash
cd "$(dirname "$0")"
while [ ! -f ../data/calibration/params_sponge_default.json ]; do sleep 15; done
pkill -f run_calib_chain.sh; sleep 1; pkill -f "calibrate_v3.py multidb_main"; sleep 3
python3 calibrate_v3.py sponge_fit sponge_filter multidb_nofrailty multidb_firstsite metmap_split \
  sens_dormclr_lo sens_dormclr_hi sens_dtc_m12 sens_inc_lo sens_inc_hi profile_shed0.01 profile_shed0.1 profile_shed0.5 profile_shed2.0
echo CHAIN_DONE
