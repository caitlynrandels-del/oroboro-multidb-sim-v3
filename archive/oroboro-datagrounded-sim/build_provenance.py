"""Writes params_provenance.csv: old (hand-set params.json) vs new (params_calibrated.json) with source rows."""
import json, csv
O = json.load(open("params.json")); N = json.load(open("params_calibrated.json"))
REF = "data_reference_table.csv"
MSK = "https://www.cbioportal.org/api/studies/msk_met_2021"
ROWS_MSK = {"Prostate": {"bone": 16, "lung": 17, "liver": 18, "lymph": 20},
            "ER+ Breast": {"bone": 26, "lung": 27, "liver": 28, "brain": 29},
            "Lung": {"lung": 37, "bone": 36, "liver": 38, "brain": 39},
            "Melanoma": {"lung": 47, "skin": 54, "liver": 48, "brain": 49},
            "Colorectal": {"liver": 58, "lung": 57, "bone": 56, "peritoneum": 62}}
INC = {"Prostate": ("verified", 117, "https://pmc.ncbi.nlm.nih.gov/articles/PMC11229680/",
                    "fit so model P(>=1 overt lesion by month 120)=0.044 (Stensland 2024 10-y cum. incidence of metastases 4.4%)"),
       "ER+ Breast": ("derived", 118, "https://pubmed.ncbi.nlm.nih.gov/29117498",
                      "fit so P(overt by month 120)=0.15; target derived (assumption) from Pan 2017 steady annual distant-recurrence rate (13-41% over yrs 5-20), range 0.087-0.27"),
       "Lung": ("derived", 119, "https://pubmed.ncbi.nlm.nih.gov/37356517/",
                "fit so P(overt by month 60)=0.1646 = Potter 2023 5-y recurrence 20.1% x 81.9% distant-involving share; range 0.135-0.196"),
       "Colorectal": ("assumption", "120;121", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10654928/",
                      "fit so P(overt by month 60)=0.116; ASSUMPTION anchored to Nors 2024 stage II colon 5-y recurrence CIF (range 0.068-0.288 = stage I colon..stage III rectal); recurrence not all distant"),
       "Melanoma": ("assumption", "", "", "no verified incidence target: set to geometric mean of the four fitted exit_p values; range = min..max of fitted values")}
rows = []
def add(p, t, old, new, row, url, tr, status):
    rows.append(dict(parameter=p, tumor_type=t, old_value=old, new_value=new, source_row=row, source_url=url, transformation=tr, status=status))
add("shed_rate", "all", O["shed_rate"], round(N["shed_rate"], 6), 137, "https://pubmed.ncbi.nlm.nih.gov/16120859/",
    "fit so ER+ Breast P(>=1 dormant/disseminated cell alive at month 120)=0.306 (Braun 2005 pooled bone-marrow DTC prevalence 30.6%, all breast subtypes); same value applied to all types (assumption)", "derived")
add("circ_clear_p", "all", O["circ_clear_p"], round(N["circ_clear_p"], 6), 133, "https://pmc.ncbi.nlm.nih.gov/articles/PMC1853000/",
    "fit so fraction of shed cells cleared while circulating = 0.179 (Luzzi 1998: 82.1% extravasated => 17.9% lost before arrest); experimental mouse model", "derived")
add("arrest_p", "all", O["arrest_p"], N["arrest_p"], 125, "https://pubmed.ncbi.nlm.nih.gov/15623589/",
    "Meng 2004 CTC half-life 1-2.4 h << 1-month model step, so every circulating cell reaches an arrest decision within its first month: arrest_p=1.0", "derived")
add("seed_threshold", "all", O["seed_threshold"], N["seed_threshold"], 136, "https://pmc.ncbi.nlm.nih.gov/articles/PMC1853000/",
    "fit toward pooled ever-dormant fraction 0.361 (Luzzi 1998 solitary cells day 3: 36.1%); hit lower bound 0.0, model ceiling ~0.285 (residual misfit; see CALIBRATION.md)", "derived (bound-limited)")
add("dorm_clear_p", "all", O["dorm_clear_p"], N["dorm_clear_p"], "", "", "no verified source; kept at hand-set 0.01; sensitivity range 0.003-0.03 (scenarios sens_dormclr_lo/hi)", "assumption")
add("exit_p (global default)", "all", O["exit_p"], N["exit_p"], "", "", "unused in calibrated runs (each type has an override below)", "n/a")
for c, (st, row, url, tr) in INC.items():
    add("exit_p", c, O["exit_p"], round(N["cancers"][c]["overrides"]["exit_p"], 6), row, url, tr, st)
for c, perms in N["cancers"].items():
    for o, v in perms["organ_permissiveness"].items():
        old = O["cancers"][c]["organ_permissiveness"][o]
        pref = max(perms["organ_permissiveness"], key=perms["organ_permissiveness"].get) == o and abs(v - 0.95) < 1e-9
        if pref:
            tr = "preferred organ (argmax of MSK-MET target share) fixed at 0.95 (assumption, for identifiability)"; st = "assumption"
        else:
            tr = (f"fit by damped ratio updates so the share of overt lesions in {o} matches MSK-MET involvement proportion normalized over the model's 4 organs; cap 0.931")
            st = "derived" + (" (at cap)" if v >= 0.95 / 1.02 - 1e-6 else "")
        src = ROWS_MSK[c][o]; note = ""
        if c == "Prostate" and o == "lymph": note = " (MSK 'distant lymph node')"
        if c == "Colorectal" and o == "peritoneum": note = " (MSK 'intra-abdominal/peritoneum')"
        add(f"organ_permissiveness.{o}", c, old, round(v, 4), src, MSK, tr + note, st)
for k, v in [("col_threshold_pref", 0.3), ("col_threshold_other", 0.42), ("col_accept", 0.65), ("salience.valuation_threshold", 0.65),
             ("homeostasis.rest_load", 40), ("homeostasis.rest_bump", 0.2), ("dormancy.*", "unchanged"), ("levy_weights", "unchanged (+1/+7/+2/+14/+4)")]:
    add(k, "all", v, v, "", "", "structural/gate parameter kept from hand-set model (no verified source; outside calibration scope)", "assumption (unchanged)")
add("alt organ weights (scenario alt_RII)", "all", "", "see data/calibration/params_alt_RII.json", "65-112", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6246954/",
    "Riihimaki 2018 extranodal involvement %, normalized over model organs; prostate lymph filled from MSK 0.4268 (source is extranodal only)", "scenario")
with open("params_provenance.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), "rows")
