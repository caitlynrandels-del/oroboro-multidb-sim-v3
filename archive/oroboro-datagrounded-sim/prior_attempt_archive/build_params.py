#!/usr/bin/env python3
"""Build data-grounded params.json from public sources (MSK-MET + open literature).
Speculative modeling only; every mapping is recorded in params_provenance.csv / SOURCES.md."""
import json, pandas as pd

MSK = pd.read_csv("sources/msk_met_cohort_site_frequencies.csv").set_index("cohort")
ORGAN_SETS = {   # model organ set kept from the original model; MSK-MET column used for each
 "Prostate":   {"bone":"BONE","lung":"LUNG","liver":"LIVER","lymph":"DIST_LN"},
 "ER+ Breast": {"bone":"BONE","lung":"LUNG","liver":"LIVER","brain":"CNS_BRAIN"},
 "Lung":       {"lung":"LUNG","bone":"BONE","liver":"LIVER","brain":"CNS_BRAIN"},
 "Melanoma":   {"lung":"LUNG","skin":"SKIN","liver":"LIVER","brain":"CNS_BRAIN"},
 "Colorectal": {"liver":"LIVER","lung":"LUNG","bone":"BONE","peritoneum":"INTRA_ABDOMINAL"},
}
SEEDS = {"Prostate":17,"ER+ Breast":42,"Lung":99,"Melanoma":123,"Colorectal":77}
# 10-year probability of overt distant metastasis (calibration targets), see SOURCES.md
TARGET_OVERT10 = {"Prostate":0.044,"ER+ Breast":0.150,"Lung":0.200,"Melanoma":0.120,"Colorectal":0.210}
TARGET_DTC = 0.306   # Braun 2005: DTC in bone marrow in 30.6% of stage I-III breast cancer patients
TARGET_DORM_PER_ARREST = 0.36 / 0.82   # Luzzi 1998: 36.1% of injected cells solitary (dormant) at d13 / 82.1% extravasated

def build():
    P = json.load(open("params.json"))
    P["_note"] = ("Data-grounded calibration. Organ permissiveness = MSK-MET (Nguyen 2022) site frequencies; "
                  "circulation survival from Luzzi 1998; per-cancer shedding and dormancy rates calibrated to "
                  "published 10-year distant-metastasis and DTC-prevalence targets. Speculative modeling only.")
    P["circ_clear_p"] = 0.20     # Luzzi 1998: ~80% of cells survive circulation and extravasate
    P["arrest_p"] = 0.98         # CTC half-life 1-2.4 h << 1 month (Meng 2004 via Micalizzi 2017)
    cancers = {}
    for name, omap in ORGAN_SETS.items():
        row = MSK.loc[name]
        perm = {o: round(float(row[col]), 4) for o, col in omap.items()}
        cancers[name] = {"seed": SEEDS[name], "organ_permissiveness": perm,
                         "shed_rate": P.get("cancers", {}).get(name, {}).get("shed_rate", 2.0),
                         "msk_met_n_metastatic": int(row["n_met"]),
                         "target_overt10": TARGET_OVERT10[name]}
    P["cancers"] = cancers
    P["targets"] = {"overt10": TARGET_OVERT10, "dtc_prevalence": TARGET_DTC,
                    "dorm_per_extravasation": round(TARGET_DORM_PER_ARREST, 4),
                    "organ_share": {n: {o: round(float(MSK.loc[n, c]), 4) for o, c in m.items()} for n, m in ORGAN_SETS.items()}}
    json.dump(P, open("params_data.json", "w"), indent=1)
    return P

if __name__ == "__main__":
    P = build(); print(json.dumps(P["cancers"], indent=1)); print(json.dumps(P["targets"]["overt10"], indent=1))
