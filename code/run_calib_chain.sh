#!/bin/bash
cd "$(dirname "$0")"
python3 calibrate_v3.py multidb_main sponge_default sponge_fit sponge_filter multidb_nofrailty multidb_firstsite metmap_split \
  sens_dormclr_lo sens_dormclr_hi sens_dtc_m12 sens_inc_lo sens_inc_hi profile_shed0.01 profile_shed0.1 profile_shed0.5 profile_shed2.0
echo CHAIN_DONE
