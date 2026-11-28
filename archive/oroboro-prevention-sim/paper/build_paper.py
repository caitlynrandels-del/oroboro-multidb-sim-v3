# -*- coding: utf-8 -*-
import json, numpy as np, pandas as pd
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

D = "/workspace/oroboro-prevention-sim/"
S = pd.read_csv(D+"data/COMBINED_all_condition_summaries_with_targets.csv")
base = S[S.condition=="baseline"].iloc[0]
single = S[(S.experiment.isin(["01_single_lever","02_fine_tipping"])) & (S.n_levers==1)].drop_duplicates("condition")
thr = json.load(open(D+"data/results_single_lever_thresholds.json"))
cb  = json.load(open(D+"data/results_combo_counts_by_size.json"))
combos = pd.read_csv(D+"data/results_combos_meeting_target_both.csv")
T = pd.read_csv(D+"data/results_timing.csv").dropna(subset=["lever_set"])
PC = pd.read_csv(D+"data/results_per_cancer_single_lever.csv").drop_duplicates(["lever","value","cancer"])
SY = pd.read_csv(D+"data/results_pair_synergy.csv")
PAR = json.load(open(D+"params.json"))
rb = pd.read_csv(D+"data/raw_00_baseline.csv")
CAN = ["Prostate","ER+ Breast","Lung","Melanoma","Colorectal"]

def pct(x, d=1): return f"{100*float(x):.{d}f}%"
def sv(l, v):
    d = single[(single.levers_active==l) & (np.isclose(single[l], v))]
    return d.iloc[0]

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'), "Times New Roman")
for s in doc.sections:
    s.top_margin = s.bottom_margin = Inches(0.9); s.left_margin = s.right_margin = Inches(0.9)

def add_page_numbers(doc):
    for s in doc.sections:
        p = s.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        f1 = OxmlElement('w:fldChar'); f1.set(qn('w:fldCharType'),'begin')
        it = OxmlElement('w:instrText'); it.set(qn('xml:space'),'preserve'); it.text = ' PAGE '
        f2 = OxmlElement('w:fldChar'); f2.set(qn('w:fldCharType'),'end')
        r._r.append(f1); r._r.append(it); r._r.append(f2)
        p.runs[0].font.size = Pt(9)

def H(text, level=1):
    p = doc.add_heading(text, level=level)
    for r in p.runs:
        r.font.color.rgb = RGBColor(0,0,0); r.font.name = "Times New Roman"
    return p

def P(text, italic=False, size=10.5, align=None, space_after=6):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(space_after)
    if align: p.alignment = align
    r = p.add_run(text); r.italic = italic; r.font.size = Pt(size)
    return p

def RICH(parts, size=10.5, space_after=6):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(space_after)
    for item in parts:
        if isinstance(item, str): item = (item, False, False)
        t, b, i = item
        r = p.add_run(t); r.bold = b; r.italic = i; r.font.size = Pt(size)
    return p

def bullet(text, size=10.5):
    p = doc.add_paragraph(style="List Bullet"); r = p.add_run(text); r.font.size = Pt(size)
    p.paragraph_format.space_after = Pt(3)
    return p

def table(headers, rows, caption, widths=None, size=9):
    cap = doc.add_paragraph(); cap.paragraph_format.space_after = Pt(3)
    r = cap.add_run(caption); r.bold = False; r.italic = False; r.font.size = Pt(9)
    t = doc.add_table(rows=1, cols=len(headers)); t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        run = hdr[i].paragraphs[0].add_run(h); run.bold = True; run.font.size = Pt(size)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(v)); run.font.size = Pt(size)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t

def figure(path, caption, width=6.6):
    doc.add_picture(path, width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(10)
    r = p.add_run(caption); r.font.size = Pt(9); r.italic = True

# ---------------------------------------------------------------- title
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Where metastasis is won and lost: an in-silico dissection of dissemination, dormancy and organ colonization across five tumour-type configurations")
r.bold = True; r.font.size = Pt(16)
P("Caitlyn Connor Randels", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
P("Independent Researcher", align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5, italic=True)
P("November 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5)

# ---------------------------------------------------------------- abstract
H("Abstract", 1)
RICH([("Background. ", True, False),
 ("Metastasis is a quantitatively inefficient process: most cells that leave a primary tumour are lost, a minority survive as disseminated tumour cells (DTCs) in a dormant state, and only a small fraction of those ever produce an overt lesion. Which step of this cascade exerts the dominant control over the final burden of overt metastasis, and whether suppressing overt lesions also empties the dormant reservoir, are questions that are difficult to address experimentally because the relevant events are rare, slow and distributed across organs.")])
RICH([("Methods. ", True, False),
 ("We built an agent-based, discrete-time stochastic model of the post-dissemination cascade (shedding \u2192 circulation \u2192 arrest in an organ \u2192 establishment checkpoint \u2192 dormancy \u2192 reawakening \u2192 overt colonization) over a 120-month horizon with monthly time steps, and ran Monte Carlo ensembles of 1,210,000 simulated individual histories across 484 conditions. Five tumour-type configurations with distinct organ-permissiveness profiles were represented (prostate and ER+ breast \u2192 bone; lung and melanoma \u2192 lung; colorectal \u2192 liver), each with 500 independent seeds per condition (2,500 runs per condition). Eight biological control points were perturbed as abstract model parameters, singly (dose-response and threshold sweeps), pairwise, in higher-order combinations, and with varying onset times. The primary outcomes were the residual dormant reservoir, the overt-colonization rate, the organ distribution of lesions, and ")
,("full elimination", False, True),(" (no overt lesion and no dormant DTC at month 120).")])
RICH([("Results. ", True, False),
 (f"In unperturbed simulated populations, {pct(base.cleared_frac,1)} of the ~{base.shed_mean:.0f} cells shed over 120 months were cleared, {base.dorm_alive_mean:.1f} dormant DTCs per host remained at the end of the horizon (at least one in 100% of runs), overt colonization occurred in {pct(base.p_overt_any,1)} of runs (95% CI {pct(base.p_overt_any_lo,1)}\u2013{pct(base.p_overt_any_hi,1)}), and {pct(base.overt_pref_share,1)} of lesions arose in the tumour type's preferred organ, reproducing metastatic inefficiency, a persistent dormant reservoir and organotropism without those outcomes being imposed. Perturbations that stabilized dormancy or raised the outgrowth barrier abolished overt lesions (<1% of runs) while leaving the dormant reservoir untouched (~10.6 DTCs). Only four control points eliminated both lesions and reservoir on their own: a 100-fold reduction in shedding ({pct(sv('shed_mult',0.01).p_eliminated,1)} of runs fully eliminated), a 5-fold reduction in global organ permissiveness ({pct(sv('organ_perm_scale',0.2).p_eliminated,1)}), a 100-fold increase in dormant-DTC clearance ({pct(sv('dorm_clear_mult',100).p_eliminated,1)}), and tightening of the establishment checkpoint from 0.65 to 0.875\u20130.90 ({pct(sv('valuation_threshold',0.875).p_eliminated,1)}\u2013{pct(sv('valuation_threshold',0.9).p_eliminated,1)}). The checkpoint behaved as a tipping point (0.6% of runs eliminated at 0.70 vs {pct(sv('valuation_threshold',0.85).p_eliminated,0)} at 0.85). Reducing permissiveness of the preferred organ alone did not reduce the reservoir and redirected the residual lesions to secondary organs. Two-parameter perturbations reached {pct(0.9888,1)} full elimination when one of them was the checkpoint; without it, three strong perturbations were required (95.8\u201396.9%). Efficacy decayed with onset time (87.4% at month 1, 69.6% at month 36, 40.4% at month 60, ~0% at month 108). The bone-tropic prostate configuration was consistently the most resistant (76.8% vs 91.8% for lung at the same checkpoint setting).")])
RICH([("Conclusions. ", True, False),
 ("In this system, control of the metastatic burden was concentrated at the point of establishment in a distant organ and at the permissiveness of the secondary site, rather than downstream of dormancy; measures that act only on reawakening or outgrowth produce lesion-free hosts that still carry a full dormant reservoir, and organ-selective measures redistribute rather than abolish disease. All results derive from simulated cell populations with parameters set by the author rather than from experimental or patient measurements, and the perturbations are abstract model parameters, not therapies; the findings are hypotheses about cascade structure, not clinical claims.")])
RICH([("Keywords: ", True, False),("metastatic inefficiency; disseminated tumour cells; tumour dormancy; organotropism; seed-and-soil; metastatic colonization; agent-based model; Monte Carlo simulation; dose-response; parameter sensitivity", False, False)])

# ---------------------------------------------------------------- 1 Introduction
H("1. Introduction", 1)
P("Metastasis accounts for most cancer mortality, yet as a cell-level process it is strikingly inefficient. Direct observation of labelled cells in vivo established that the losses are not uniformly distributed across the cascade: in the classic cell-accounting experiments of Luzzi and colleagues, approximately 80% of injected B16F1 melanoma cells survived the hepatic microcirculation and extravasated, but only about 1 in 40 extravasated cells initiated a micrometastasis and only about 1 in 100 micrometastases progressed to a macroscopic tumour, while roughly a third of injected cells persisted as solitary, largely non-proliferating cells [1]. Chambers, Groom and MacDonald synthesized this into the now standard view that early mechanical steps are efficient and that the rate-limiting failures occur after extravasation, in the initiation and maintenance of growth at the secondary site [2].")
P("Two consequences of that structure dominate clinical cancer biology. First, hosts can carry disseminated tumour cells (DTCs) for years in a dormant, growth-arrested state; dormancy can be sustained at the level of the single cell (G0\u2013G1 arrest), of the micrometastatic mass (angiogenic limitation), or through immune control, and the dormant compartment is largely refractory to measures that target dividing cells [3]. Second, the destination of the cells is not random. Paget's analysis of 735 necropsies of breast cancer argued that secondary growths follow the congeniality of the 'soil' rather than chance [4], and modern work frames colonization as a sequence of obstacles \u2014 infiltration, immune evasion, niche adaptation, latency, and eventual outbreak \u2014 in which the compatibility between the disseminated cell and the receiving organ determines both where and whether a lesion ever appears [5].")
P("These three features \u2014 inefficiency, a persistent dormant reservoir, and organotropism \u2014 are individually well documented, but their joint quantitative consequences are hard to interrogate experimentally. The events that matter are rare (successful colonization), slow (latency over years), spatially distributed across organs, and partly unobservable in life (the size of the dormant reservoir). A computational cohort removes those constraints: every cell can be followed from shedding to its terminal fate, the dormant reservoir can be counted exactly at any time, and individual steps of the cascade can be perturbed in isolation and in combination.")
P("We therefore constructed an agent-based stochastic model of the post-dissemination cascade and used it to ask four questions. (i) When the cascade is parameterized only to be qualitatively realistic \u2014 high attrition in the circulation, rare outgrowth, seed-and-soil organ preference \u2014 what pattern of dissemination, dormancy and colonization emerges? (ii) Which step of the cascade is the dominant control point for the final metastatic burden, and does the answer differ depending on whether the endpoint is the overt lesion or the dormant reservoir? (iii) Do organ-selective and dormancy-directed perturbations suppress disease or merely relocate and conceal it? (iv) How do tumour-type organotropism profiles and the timing of a perturbation change the answers? This is an in-silico study: the cell populations are simulated and the parameters were set by the author to reproduce qualitative features of the published cascade, not fitted to experimental or patient data.")

# ---------------------------------------------------------------- 2 Methods
H("2. Simulation design", 1)
H("2.1 Model structure and state variables", 2)
P("The model follows individual tumour cells released from a primary lesion through a discrete-time cascade with monthly steps over a 120-month (10-year) horizon. Shedding is a continuous stochastic stream: the number of cells entering the circulation each month is drawn from a Poisson distribution with mean 2.0, giving ~240 disseminating cells per simulated host over the horizon. Each cell carries three fixed intrinsic traits drawn at shedding \u2014 an epigenetic-state index (uniform on [0,1]), an immune-evasion score (uniform on [0.3,0.7]) and a fitness score (uniform on [0,1]) \u2014 and one dynamic trait, dormancy depth.")
P("A cell occupies one of five states: circulating, dormant in an organ, overt (growing lesion), cleared, or failed-to-seed. The monthly transitions are:")
bullet("Circulating attrition. Each circulating cell is cleared with probability 0.6 per month, modulated by its immune-evasion score (a fully evasive cell has half the clearance probability of a fully non-evasive one) and capped at 0.99 per month.")
bullet("Arrest. Surviving circulating cells arrest in an organ with probability 0.5 per month; the organ is chosen in proportion to that tumour type's organ-permissiveness profile (Table 2), the model's implementation of seed-and-soil tissue compatibility.")
bullet("Establishment checkpoint. An arrested cell is scored against the receiving tissue on four weighted components (divergence of its epigenetic state from the population mean; compatibility of its fitness with the current systemic state; coherence, the mean of its fitness and the organ's permissiveness; and resemblance to the primary-tumour state of origin). Scores at or above a threshold (baseline 0.65) permit establishment; scores below half the threshold cause elimination of the cell; intermediate scores leave the cell arrested without establishing. The threshold rises by 0.20 when the number of live disseminated cells exceeds 40, representing a load-dependent tightening of host-level control.")
bullet("Seeding. A cell that passes the checkpoint must also exceed a minimum seeding fitness (the product of its fitness and the organ's permissiveness, weighted by its epigenetic state, \u2265 0.15); otherwise it is lost. Cells that seed enter dormancy at depth 0.8.")
bullet("Dormant attrition and maintenance. Dormant DTCs are cleared with probability 0.01 per month (again modulated by immune evasion). Surviving cells have their dormancy depth restored toward 1 at rate 0.25 per month scaled by the dormancy-maintenance parameter.")
bullet("Reawakening and colonization. Each month a dormant cell attempts to exit dormancy with a hazard proportional to a base rate of 0.005, its epigenetic index, the inverse of its dormancy depth and the permissiveness of its host organ. An exit attempt is re-scored by the establishment checkpoint; cells that pass then form an overt lesion if their organ-weighted fitness exceeds a colonization threshold (0.30 in the preferred organ, 0.42 elsewhere) and an acceptance draw of 0.65 succeeds. Failed attempts deepen dormancy by 0.2.")
P("All random draws are generated from a counter-based scheme keyed to (seed, cell identity, month, process), so that each cell's fate is reproducible and independent of execution order, and so that every condition in a sweep re-uses the identical stream of random draws; comparisons between conditions are therefore paired at the level of individual simulated hosts. Conservation of the cell census and internal consistency of the event ledger were checked in all 1,210,000 runs.")

H("2.2 Parameters and tumour-type configurations", 2)
rows = [
 ("Horizon / time step", "120 months / 1 month", "Length of follow-up for each simulated host"),
 ("Shedding rate", "2.0 cells/month (Poisson)", "Continuous release of cells from the primary tumour (~240 per host)"),
 ("Circulating clearance", "0.60 per month (cap 0.99)", "Attrition of circulating cells, modulated by immune evasion"),
 ("Arrest probability", "0.50 per month", "Lodging of a surviving circulating cell in an organ"),
 ("Immune-evasion range", "0.30\u20130.70", "Per-cell trait halving clearance at the upper end"),
 ("Establishment checkpoint", "0.65 (+0.20 under high DTC load)", "Score threshold for establishment and for reawakening"),
 ("Seeding fitness threshold", "0.15", "Minimum organ-weighted fitness required to seed"),
 ("Initial dormancy depth", "0.80", "Depth assigned on entering dormancy"),
 ("Dormancy restoration rate", "0.25 per month", "Rate at which dormancy depth is restored"),
 ("Dormant-DTC clearance", "0.01 per month", "Attrition of dormant cells"),
 ("Reawakening base hazard", "0.005 per month", "Base rate of exit attempts from dormancy"),
 ("Colonization threshold", "0.30 preferred / 0.42 other", "Organ-weighted fitness required for outgrowth"),
 ("Colonization acceptance", "0.65", "Probability an eligible exit attempt yields a lesion"),
 ("High-load threshold", "40 live DTCs", "Load above which the checkpoint tightens"),
]
table(["Parameter","Baseline value","Role in the cascade"], rows,
      "Table 1. Baseline parameter set. Values were chosen by the author so that the ensemble reproduces qualitative features of the published cascade (high circulatory attrition, a small persistent dormant reservoir, rare organ-preferential outgrowth); they are not measurements and were not fitted to experimental or clinical data.")

rows = []
for cname, c in PAR["cancers"].items():
    pm = c["organ_permissiveness"]; pref = max(pm, key=pm.get)
    rows.append((("ER+ breast" if cname=="ER+ Breast" else cname), pref, ", ".join(f"{k} {v:.2f}" for k,v in pm.items())))
table(["Tumour-type configuration","Preferred organ","Organ permissiveness profile"], rows,
      "Table 2. Tumour-type configurations. Each configuration differs only in the set of candidate organs and their permissiveness, i.e. in the seed-and-soil compatibility profile; all other parameters are shared.")

H("2.3 Ensembles, perturbations and outcomes", 2)
P("Each condition was run with 500 independent seeds per tumour-type configuration (2,500 simulated hosts per condition). A total of 484 conditions were run, giving 1,210,000 individual simulated histories: an unperturbed baseline; 104 single-parameter conditions (a coarse grid over eight control points plus fine grids around each transition); 56 onset-timing conditions; 112 pairwise conditions (all 28 pairs at four moderate/strong setting combinations); 112 three-parameter conditions (all 56 triples at moderate and at strong settings); and 96 higher-order conditions (all 70 four-parameter and 21 five-parameter sets at moderate settings, plus four all-parameter sets).")
P("The eight perturbed control points, each an abstract model parameter rather than an intervention, were: (1) shedding rate; (2) clearance of circulating cells; (3) clearance of dormant DTCs; (4) dormancy maintenance (stabilization of the dormant state, 0 = baseline, 1 = maximal); (5) global organ permissiveness (all candidate organs scaled together); (6) preferred-organ permissiveness (the dominant organ only); (7) the establishment checkpoint threshold; and (8) an outgrowth barrier added to the colonization fitness threshold. Moderate and strong settings used in combination experiments were, respectively: shedding \u00d70.5/\u00d70.25; circulating clearance \u00d71.3/\u00d71.65; dormant-DTC clearance \u00d75/\u00d720; dormancy maintenance 0.5/0.9; global permissiveness \u00d70.6/\u00d70.4; preferred-organ permissiveness \u00d70.5/\u00d70.3; checkpoint threshold 0.75/0.85; outgrowth barrier +0.2/+0.5.")
P("Outcomes, defined before the combination experiments were run, were: the mean number of dormant DTCs per host at month 120 and the fraction of hosts retaining any; the mean number of overt colonizations per host and the fraction of hosts with any; the share of lesions in the preferred organ; and full elimination, defined as a host with no overt lesion and no dormant DTC at month 120 (cells still in circulation in the final months are not counted). Two pre-specified targets were used to classify conditions: lesion control (any overt colonization in \u22641% of hosts) and reservoir control (any residual dormant DTC in \u226410% of hosts). Binomial proportions are reported with Wilson 95% confidence intervals; with 2,500 runs per condition the half-width is at most ~2.0 percentage points. Pairwise interaction was quantified as the ratio of the observed mean outcome under the pair to the product of the two single-parameter effects relative to baseline (ratio <1 indicates a greater-than-multiplicative reduction, >1 a sub-multiplicative one). In timing experiments, the perturbation was inactive until a specified onset month and active thereafter.")

# ---------------------------------------------------------------- 3 Results
H("3. Results", 1)

H("3.1 The unperturbed cascade reproduces metastatic inefficiency, a persistent dormant reservoir and organotropism", 2)
P(f"Across 2,500 unperturbed simulated hosts, {base.shed_mean:.1f} cells per host entered the circulation over 120 months. Attrition was dominated by the circulation: {pct(base.cleared_frac,1)} of all disseminated cells were cleared, {rb.clr_circ.mean():.1f} per host while circulating and {rb.clr_dorm.mean():.1f} after seeding, with a further {rb.clr_recycle.mean():.1f} eliminated at the establishment checkpoint. Of the ~{rb.gate_commit.mean()+rb.gate_buffer.mean()+rb.gate_recycle.mean():.0f} checkpoint evaluations per host, only {rb.gate_commit.mean():.1f} passed. At the end of the horizon {base.dorm_alive_mean:.2f} dormant DTCs per host remained, representing {100*base.dorm_alive_mean/base.shed_mean:.1f}% of all cells shed; every single simulated host (100%) retained at least one dormant DTC, and {base.circ_alive_mean:.1f} cells per host were still in circulation.")
P(f"Outgrowth was rare and strongly organ-biased. Exit attempts from dormancy occurred {rb.ev_exit.mean():.2f} times per host and {pct(rb.ev_colonize.sum()/rb.ev_exit.sum(),0)} of them produced a lesion, giving {base.overt_mean:.3f} overt colonizations per host; {pct(base.p_overt_any,1)} of hosts (95% CI {pct(base.p_overt_any_lo,1)}\u2013{pct(base.p_overt_any_hi,1)}) developed any overt metastasis, and {pct(base.overt_pref_share,1)} of all lesions arose in the configuration's preferred organ. The quantitative shape of the cascade \u2014 efficient early dissemination, massive attrition, a large residual population of solitary dormant cells and a very small fraction progressing to macroscopic disease \u2014 was an emergent property of the per-step probabilities rather than an imposed outcome, and is qualitatively consistent with the cell-accounting literature [1,2].")
P("Burden differed systematically between tumour-type configurations in proportion to the permissiveness of the dominant organ (Table 3). The bone-tropic prostate configuration (preferred-organ permissiveness 0.85) carried the largest reservoir and the highest colonization rate; the melanoma configuration, whose permissiveness is spread across four moderately permissive organs, carried the lowest. In configurations with a single dominant organ (prostate, ER+ breast, colorectal) every lesion in simulated populations arose in that organ, whereas the lung and melanoma configurations, with flatter permissiveness profiles, produced 25% and 30% of lesions at secondary sites.")
rows=[]
g = rb.groupby("cancer")
for c in CAN:
    d=g.get_group(c)
    rows.append((("ER+ breast" if c=="ER+ Breast" else c), f"{d.shed.mean():.1f}", pct(d.cleared.sum()/d.shed.sum(),2), f"{d.dorm_alive.mean():.2f}",
                 f"{d.overt.mean():.3f}", pct((d.overt>0).mean(),1), pct(d.overt_preferred.sum()/max(d.overt.sum(),1),1)))
rows.append(("All configurations", f"{base.shed_mean:.1f}", pct(base.cleared_frac,2), f"{base.dorm_alive_mean:.2f}", f"{base.overt_mean:.3f}", pct(base.p_overt_any,1), pct(base.overt_pref_share,1)))
table(["Configuration","Cells shed (mean)","Cleared","Dormant DTCs at month 120","Overt lesions per host","Hosts with any lesion","Lesions in preferred organ"], rows,
      "Table 3. Baseline cascade outcomes in simulated populations (500 hosts per configuration; 2,500 total).")
figure(D+"paper/figures/fig01_baseline.png",
       "Figure 1. Baseline cascade by tumour-type configuration in simulated populations. (A) Fraction of disseminated cells cleared by month 120. (B) Mean dormant DTCs remaining per host at month 120. (C) Mean overt colonizations per host, separated into the preferred organ and all other organs.")

H("3.2 Lesion control and reservoir control are separable endpoints", 2)
dm9 = sv("dorm_maintenance",0.9); dm1 = sv("dorm_maintenance",1.0); cb5 = sv("colonization_barrier",0.5); cb6 = sv("colonization_barrier",0.6)
P(f"The clearest result of the single-parameter sweeps (Figure 2) was a dissociation between the two endpoints. Perturbations acting downstream of seeding \u2014 stabilizing dormancy, or raising the barrier to outgrowth \u2014 were highly effective against overt disease and completely ineffective against the reservoir. Maximal dormancy maintenance abolished overt colonization entirely (0 lesions in 2,500 simulated hosts) while the dormant reservoir ")
P(f"rose slightly, from {base.dorm_alive_mean:.2f} to {dm1.dorm_alive_mean:.2f} DTCs per host, because cells that would otherwise have attempted reawakening (and sometimes died in the attempt) instead persisted. An outgrowth barrier of +0.5 reduced the fraction of hosts with any lesion to {pct(cb5.p_overt_any,1)} and +0.6 to zero, again with the reservoir unchanged ({cb5.dorm_alive_mean:.2f} DTCs per host). Neither parameter produced a single fully eliminated host at any setting tested.")
P("The converse also held: there is no setting of these parameters at which reservoir control is achieved without acting earlier in the cascade. Only four of the eight control points reached both targets alone (Table 4), and all four act before or at the moment of establishment, or directly on the dormant population itself.")
rows=[]
NAMES = {"shed_mult":"Shedding rate","circ_clear_mult":"Circulating clearance","dorm_clear_mult":"Dormant-DTC clearance","dorm_maintenance":"Dormancy maintenance",
         "organ_perm_scale":"Global organ permissiveness","pref_perm_scale":"Preferred-organ permissiveness","valuation_threshold":"Establishment checkpoint","colonization_barrier":"Outgrowth barrier"}
for l in ["shed_mult","circ_clear_mult","dorm_clear_mult","dorm_maintenance","organ_perm_scale","pref_perm_scale","valuation_threshold","colonization_barrier"]:
    t0 = thr[l]["T_overt0"]; tb = thr[l]["T_both"]
    rows.append((NAMES[l], ("not reached" if t0 is None else f"{t0:g}"), ("not reached" if tb is None else f"{tb:g}"),
                 pct(thr[l]["max_p_eliminated"],1), f"{thr[l]['floor_overt_mean']:.4f}"))
table(["Control point","Setting reaching lesion control (\u22641% of hosts)","Setting reaching both targets","Best full elimination attained","Lowest overt lesions per host attained"], rows,
      "Table 4. First tested setting of each single control point meeting each pre-specified target, with the best outcome attained anywhere in that sweep. Lesion control is achievable through six of eight control points; joint lesion and reservoir control through only four.")
figure(D+"paper/figures/fig02_dose_response.png",
       "Figure 2. Single-parameter dose-response in simulated populations (2,500 hosts per point). Red: overt colonizations relative to baseline; purple: dormant reservoir relative to baseline; black dashed: fraction of hosts with full elimination. Axes for shedding and permissiveness parameters are inverted so that stronger perturbation is to the right in every panel. Note the flat purple traces for dormancy maintenance and the outgrowth barrier: lesions disappear while the reservoir does not.")

H("3.3 The establishment checkpoint behaves as the dominant control point and as a tipping point", 2)
v70, v75, v80, v85, v875, v90 = (sv("valuation_threshold",x) for x in (0.70,0.75,0.80,0.85,0.875,0.90))
P(f"Of the four control points capable of clearing both lesions and reservoir, the establishment checkpoint produced the steepest response (Figure 2, Table 5). Raising the threshold from the baseline 0.65 to 0.70 left the system essentially unchanged ({pct(v70.p_eliminated,1)} of hosts fully eliminated); by 0.85 the same perturbation eliminated the cascade in {pct(v85.p_eliminated,1)} of hosts and by 0.875\u20130.90 in {pct(v875.p_eliminated,1)}\u2013{pct(v90.p_eliminated,1)}, with no overt lesions at all beyond 0.825. A 23% tightening of a single scoring threshold therefore moved the system from essentially no effect to near-complete elimination, the sharpest transition observed anywhere in the parameter space.")
P(f"Global organ permissiveness showed a similar but shallower transition: a \u00d70.45 reduction eliminated the cascade in only {pct(sv('organ_perm_scale',0.45).p_eliminated,1)} of hosts, \u00d70.3 in {pct(sv('organ_perm_scale',0.3).p_eliminated,1)}, and \u00d70.2 in {pct(sv('organ_perm_scale',0.2).p_eliminated,1)}. Shedding and dormant-DTC clearance, in contrast, produced smooth and strongly saturating responses (Figure 6): a 5-fold increase in dormant-DTC clearance removed {100*(1-sv('dorm_clear_mult',5).dorm_alive_mean/base.dorm_alive_mean):.0f}% of the reservoir, \u00d720 removed {100*(1-sv('dorm_clear_mult',20).dorm_alive_mean/base.dorm_alive_mean):.0f}%, \u00d750 {100*(1-sv('dorm_clear_mult',50).dorm_alive_mean/base.dorm_alive_mean):.1f}% and \u00d7100 {100*(1-sv('dorm_clear_mult',100).dorm_alive_mean/base.dorm_alive_mean):.1f}%; each further increment bought progressively less, because the residual reservoir is increasingly composed of the most immune-evasive cells.")
P(f"Clearance of circulating cells was the weakest control point in the system. Because baseline attrition in the circulation is already high, even the strongest setting tested (\u00d71.65, which saturates the per-month clearance cap) left {sv('circ_clear_mult',1.65).dorm_alive_mean:.2f} dormant DTCs per host, lesions in {pct(sv('circ_clear_mult',1.65).p_overt_any,1)} of hosts and full elimination in only {pct(sv('circ_clear_mult',1.65).p_eliminated,1)}. Further pressure on an already efficient step yielded almost nothing \u2014 the computational counterpart of the observation that early cascade steps are not where metastasis is lost [1,2].")
rows=[]
for l, vals in [("valuation_threshold",[0.70,0.75,0.80,0.85,0.875,0.90]),("organ_perm_scale",[0.6,0.45,0.4,0.3,0.25,0.2]),
                ("dorm_clear_mult",[5,20,50,75,100]),("shed_mult",[0.5,0.25,0.1,0.05,0.01]),("circ_clear_mult",[1.3,1.5,1.65]),
                ("pref_perm_scale",[0.7,0.5,0.3,0.2])]:
    for v in vals:
        r = sv(l,v)
        pref = "\u2014" if np.isnan(r.overt_pref_share) else pct(r.overt_pref_share,1)
        rows.append((NAMES[l], f"{v:g}", f"{r.dorm_alive_mean:.2f}", pct(r.p_dorm_any,1), f"{r.overt_mean:.4f}", pct(r.p_overt_any,1), pref, pct(r.p_eliminated,1)))
rows.insert(0,("Unperturbed","\u2014", f"{base.dorm_alive_mean:.2f}", pct(base.p_dorm_any,1), f"{base.overt_mean:.4f}", pct(base.p_overt_any,1), pct(base.overt_pref_share,1), pct(base.p_eliminated,1)))
table(["Control point","Setting","Dormant DTCs","Hosts with any DTC","Lesions per host","Hosts with any lesion","Lesions in preferred organ","Full elimination"], rows,
      "Table 5. Selected single-parameter dose-response points in simulated populations (2,500 hosts per row). Full tables for all 104 single-parameter conditions are in the accompanying dataset.")
figure(D+"paper/figures/fig06_diminishing_returns.png",
       "Figure 3. Saturation of single-parameter effects. Percentage reduction in the dormant reservoir (A) and in overt colonizations (B) along each sweep, ordered from the weakest to the strongest tested setting. Dormant-DTC clearance and shedding show classical diminishing returns; the establishment checkpoint reaches near-complete suppression within a narrow range.")

H("3.4 Organ-selective reduction of permissiveness redirects rather than prevents colonization", 2)
pp3 = sv("pref_perm_scale",0.3); pp2 = sv("pref_perm_scale",0.2)
P(f"Reducing permissiveness of the preferred organ alone \u2014 the computational analogue of closing the single most congenial soil \u2014 suppressed overt disease but relocated it. At \u00d70.3 the fraction of hosts with any lesion fell from {pct(base.p_overt_any,1)} to {pct(pp3.p_overt_any,1)}, yet the share of lesions arising in the preferred organ fell to {pct(pp3.overt_pref_share,0)}: every remaining lesion in simulated populations had moved to a secondary organ. At \u00d70.2 the overt rate stopped falling ({pct(pp2.p_overt_any,1)}), a floor set by colonization at the redirected sites. The dormant reservoir, meanwhile, was only modestly reduced ({base.dorm_alive_mean:.2f} \u2192 {pp3.dorm_alive_mean:.2f} DTCs per host) because cells excluded from the dominant organ simply seeded elsewhere, and full elimination never exceeded {pct(thr['pref_perm_scale']['max_p_eliminated'],1)} of hosts.")
P(f"Scaling all organs together behaved completely differently, producing both lesion and reservoir control at \u00d70.2 ({pct(sv('organ_perm_scale',0.2).p_eliminated,1)} full elimination). The contrast is the clearest demonstration in this study of a seed-and-soil system with substitutable soils: what limits the burden is the total availability of permissive tissue, not the availability of the single best tissue. Consistent with this, the interaction analysis showed that combining global and preferred-organ reduction was strongly greater-than-multiplicative on the reservoir (observed/expected ratio 0.21 at \u00d70.4 + \u00d70.3), because the first perturbation removes the alternative sites into which the second would otherwise redirect cells.")

H("3.5 Tumour-type organotropism profiles set the difficulty of control", 2)
rows=[]
for c in CAN:
    r85 = PC[(PC.lever=="valuation_threshold")&(np.isclose(PC.value,0.85))&(PC.cancer==c)].iloc[0]
    r875 = PC[(PC.lever=="valuation_threshold")&(np.isclose(PC.value,0.875))&(PC.cancer==c)].iloc[0]
    r03 = PC[(PC.lever=="organ_perm_scale")&(np.isclose(PC.value,0.3))&(PC.cancer==c)].iloc[0]
    r02 = PC[(PC.lever=="organ_perm_scale")&(np.isclose(PC.value,0.2))&(PC.cancer==c)].iloc[0]
    r100 = PC[(PC.lever=="dorm_clear_mult")&(np.isclose(PC.value,100))&(PC.cancer==c)].iloc[0]
    rows.append((("ER+ breast" if c=="ER+ Breast" else c), pct(r85.p_elim,1), pct(r875.p_elim,1), pct(r03.p_elim,1), pct(r02.p_elim,1), pct(r100.p_elim,1)))
P(f"The five configurations differed only in their organ-permissiveness profiles, yet that single difference changed the strength of perturbation required by a wide margin (Table 6, Figure 4). At a checkpoint threshold of 0.85, full elimination was achieved in {pct(PC[(PC.lever=='valuation_threshold')&(np.isclose(PC.value,0.85))&(PC.cancer=='Prostate')].iloc[0].p_elim,1)} of prostate-configuration hosts but {pct(PC[(PC.lever=='valuation_threshold')&(np.isclose(PC.value,0.85))&(PC.cancer=='Lung')].iloc[0].p_elim,1)} of lung-configuration hosts; the difference was far larger for permissiveness reduction, where a \u00d70.3 scaling eliminated the cascade in {pct(PC[(PC.lever=='organ_perm_scale')&(np.isclose(PC.value,0.3))&(PC.cancer=='Prostate')].iloc[0].p_elim,1)} of prostate hosts versus {pct(PC[(PC.lever=='organ_perm_scale')&(np.isclose(PC.value,0.3))&(PC.cancer=='Melanoma')].iloc[0].p_elim,1)} of melanoma hosts. Resistance tracked the permissiveness of the dominant organ: a single highly congenial site (bone at 0.85 for prostate) both enlarges the reservoir and retains it under perturbation, so that global permissiveness must be scaled to \u00d70.15 and the checkpoint to 0.90 before the prostate configuration behaves like the others. By contrast, perturbations acting on the dormant population itself were nearly configuration-independent ({pct(min(r for r in PC[(PC.lever=='dorm_clear_mult')&(np.isclose(PC.value,100))].p_elim),1)}\u2013{pct(max(r for r in PC[(PC.lever=='dorm_clear_mult')&(np.isclose(PC.value,100))].p_elim),1)} across configurations), since they bypass tissue compatibility entirely.")
table(["Configuration","Checkpoint 0.85","Checkpoint 0.875","Global permissiveness \u00d70.3","Global permissiveness \u00d70.2","Dormant-DTC clearance \u00d7100"], rows,
      "Table 6. Full-elimination fraction by tumour-type configuration under matched single-parameter perturbations (500 simulated hosts per cell).")
figure(D+"paper/figures/fig03_tumor_type_thresholds.png",
       "Figure 4. Tumour-type dependence of control thresholds in simulated populations. Full-elimination fraction against the establishment checkpoint threshold (left), global organ permissiveness (centre, axis inverted) and dormant-DTC clearance multiplier (right, log scale), by configuration. Tissue-compatibility perturbations separate the configurations; perturbation of the dormant population does not.")

H("3.6 Combinations: one dominant control point substitutes for several weaker ones", 2)
P(f"Of 112 two-parameter conditions, {cb['2']['meeting_both']} met both targets, and every one of them included the establishment checkpoint at 0.85 (Table 7, Figure 5). The best pairs reached {pct(cb['2']['best_p_eliminated'],1)} full elimination (checkpoint 0.85 with dormant-DTC clearance \u00d720, and checkpoint 0.85 with global permissiveness \u00d70.4), whereas the best pair not involving the checkpoint reached only {pct(cb['2']['best_nogate_p_eliminated'],1)}. With three parameters, {cb['3']['meeting_both']} of 112 conditions met both targets, including {cb['3']['meeting_both_nogate']} that excluded the checkpoint: combinations of strong dormant-DTC clearance with reduced global and preferred-organ permissiveness reached {pct(0.9692,1)}, and strong shedding reduction with dormant-DTC clearance and reduced permissiveness reached {pct(0.9576,1)}. Three well-chosen perturbations of secondary control points therefore substituted for one perturbation of the dominant one, at the cost of requiring all three to be strong.")
P(f"Breadth was no substitute for depth. None of the 70 four-parameter or 21 five-parameter combinations at moderate settings met both targets (best {pct(cb['4']['best_p_eliminated'],1)} and {pct(cb['5']['best_p_eliminated'],1)} respectively), and even all eight control points perturbed moderately together reached only {pct(0.9428,1)}; all eight at strong settings reached {pct(1.0,0)} and all seven excluding the checkpoint at strong settings {pct(0.9972,1)}. Across the 196 pairwise comparisons, interactions were close to multiplicative overall (median observed/expected ratio {SY[SY.metric=='dorm_alive_mean'].ratio_obs_over_exp.median():.2f} for the reservoir and {SY[SY.metric=='overt_mean'].ratio_obs_over_exp.median():.2f} for lesions), with two informative exceptions: greater-than-multiplicative suppression when permissiveness perturbations were combined with each other (ratio 0.21) or with the checkpoint (0.37\u20130.54), and sub-multiplicative, partially redundant behaviour when the checkpoint was combined with circulating clearance (ratio 1.38\u20131.42), two routes that remove the same cells.")
rows=[]
sel = ["shed_mult=0.25+valuation_threshold=0.85","dorm_clear_mult=20+valuation_threshold=0.85","organ_perm_scale=0.4+valuation_threshold=0.85",
       "valuation_threshold=0.85+pref_perm_scale=0.3","dorm_clear_mult=20+organ_perm_scale=0.4+valuation_threshold=0.85",
       "dorm_clear_mult=20+organ_perm_scale=0.4+pref_perm_scale=0.3","shed_mult=0.25+dorm_clear_mult=20+organ_perm_scale=0.4",
       "shed_mult=0.25+circ_clear_mult=1.65+dorm_clear_mult=20","ALL7_nogate_strong","ALL8_moderate","ALL8_strong"]
PRETTY = {"shed_mult":"shedding","circ_clear_mult":"circulating clearance","dorm_clear_mult":"dormant-DTC clearance","dorm_maintenance":"dormancy maintenance",
          "organ_perm_scale":"global permissiveness","pref_perm_scale":"preferred-organ permissiveness","valuation_threshold":"checkpoint","colonization_barrier":"outgrowth barrier"}
def pretty(cond):
    if cond=="ALL7_nogate_strong": return "all seven except the checkpoint (strong)"
    if cond=="ALL8_moderate": return "all eight (moderate)"
    if cond=="ALL8_strong": return "all eight (strong)"
    out=[]
    for part in cond.split("+"):
        k,v = part.split("="); out.append(f"{PRETTY[k]} {v}")
    return " + ".join(out)
for c in sel:
    r = combos[combos.condition==c].iloc[0]
    rows.append((pretty(c), int(r.n_levers), pct(r.p_overt_any,2), pct(r.p_dorm_any,2), pct(r.p_eliminated,2)))
table(["Combination","Parameters perturbed","Hosts with any lesion","Hosts with any dormant DTC","Full elimination"], rows,
      "Table 7. Representative combinations meeting both pre-specified targets in simulated populations (2,500 hosts per row); the full list of 38 qualifying conditions is in the accompanying dataset.")
figure(D+"paper/figures/fig05_combinations.png",
       "Figure 5. Combination landscape. (A) Best full-elimination fraction for each pair of control points, taken as the maximum over the four moderate/strong setting combinations tested for that pair. (B) Best outcome attained as a function of the number of parameters perturbed simultaneously, with and without the establishment checkpoint; sets of four to six parameters were run only at moderate settings, so the sizes are not directly comparable and the dip at four to six reflects setting strength, not combination size.")

H("3.7 Efficacy decays with the timing of onset once the reservoir is seeded", 2)
tb = T[T.lever_set=="bundle_moderate"].set_index("start_month")
dc = T[T.lever_set=="dorm_clear_mult=20"].set_index("start_month")
vt = T[T.lever_set=="valuation_threshold=0.80"].set_index("start_month")
P(f"Because the dormant reservoir accumulates early and persists, the benefit of a perturbation depended strongly on when it began (Figure 6). A moderate six-parameter bundle applied from month 1 fully eliminated the cascade in {pct(tb.loc[1].p_eliminated,1)} of hosts; the same bundle starting at month 12 reached {pct(tb.loc[12].p_eliminated,1)}, at month 36 {pct(tb.loc[36].p_eliminated,1)}, at month 60 {pct(tb.loc[60].p_eliminated,1)}, at month 84 {pct(tb.loc[84].p_eliminated,1)} and at month 108 {pct(tb.loc[108].p_eliminated,2)}. Tightening the checkpoint to 0.80 showed the same pattern ({pct(vt.loc[1].p_eliminated,1)} \u2192 {pct(vt.loc[36].p_eliminated,1)} \u2192 {pct(vt.loc[60].p_eliminated,1)} for onset at months 1, 36 and 60).")
P(f"The decay is a direct consequence of where each perturbation acts. Parameters that operate before or at establishment lose their power as soon as cells have seeded: with shedding reduced from month 60 the reservoir still stood at 5.39 DTCs per host, about half the unperturbed value, showing that half of the eventual reservoir is already seeded by that point and is untouchable by upstream perturbation. Perturbation of dormant-DTC clearance was the exception, retaining essentially its full effect on the reservoir regardless of onset ({dc.loc[1].dorm_alive_mean:.2f} DTCs per host from month 1 versus {dc.loc[84].dorm_alive_mean:.2f} from month 84), although late onset allowed more lesions to form in the interim ({dc.loc[1].overt_mean:.3f} \u2192 {dc.loc[84].overt_mean:.3f} lesions per host). In other words, once the reservoir exists, only perturbations directed at the reservoir itself remain useful \u2014 and they remove cells without reversing colonizations that have already occurred.")
rows=[]
for ls,label in [("bundle_moderate","Six-parameter moderate bundle"),("valuation_threshold=0.80","Checkpoint threshold 0.80"),
                 ("organ_perm_scale=0.4","Global permissiveness \u00d70.4"),("shed_mult=0.25","Shedding \u00d70.25"),
                 ("dorm_clear_mult=20","Dormant-DTC clearance \u00d720"),("dorm_maintenance=0.8","Dormancy maintenance 0.8"),
                 ("circ_clear_mult=1.5","Circulating clearance \u00d71.5")]:
    d = T[T.lever_set==ls].set_index("start_month")
    rows.append((label,)+tuple(pct(d.loc[m].p_eliminated,1) for m in (1,12,24,36,60,84,108)))
table(["Perturbation","Month 1","Month 12","Month 24","Month 36","Month 60","Month 84","Month 108"], rows,
      "Table 8. Full-elimination fraction by onset month of the perturbation (2,500 simulated hosts per cell).")
figure(D+"paper/figures/fig04_timing.png",
       "Figure 6. Timing of onset. (A) Full-elimination fraction and (B) overt colonizations per host as a function of the month in which the perturbation is switched on, over the 120-month horizon. Perturbations acting upstream of establishment lose efficacy steeply; perturbation of dormant-DTC clearance retains its effect on the reservoir but not on lesions already formed.")

# ---------------------------------------------------------------- 4 Discussion
H("4. Discussion", 1)
P("Simulating 1.21 million individual metastatic histories produced four findings that bear on how the metastatic cascade is thought to be controlled.")
P(f"First, the two endpoints that are usually conflated \u2014 overt metastatic disease and the burden of disseminated tumour cells \u2014 came apart cleanly. Stabilizing dormancy or raising the barrier to outgrowth drove overt colonization to zero while leaving the dormant reservoir at or slightly above its unperturbed size of ~{base.dorm_alive_mean:.0f} DTCs per host. A host in that state is lesion-free and still fully loaded. This is a quantitative restatement of a long-standing concern in the dormancy field: measures that enforce quiescence address the manifestation and not the reservoir, and any subsequent loss of control returns the system to its original risk [3]. The model makes the asymmetry explicit \u2014 in this system, no amount of dormancy stabilization converts into reservoir clearance, because the parameter acts strictly downstream of seeding.")
P("Second, the dominant control point was establishment in the distant organ, not survival in transit. Increasing clearance of circulating cells, already an efficient step, produced the weakest response of any parameter tested, whereas the checkpoint governing whether an arrested cell is permitted to establish produced the steepest. This ordering matches the experimental consensus that early cascade steps are efficiently completed and that the rate-limiting failures occur after extravasation, at the initiation and maintenance of growth [1,2,5]. We would emphasize, however, that the checkpoint in this model is implemented as a step-like score threshold, and a large part of the sharpness of its tipping point (0.6% of hosts eliminated at 0.70 versus 86.3% at 0.85) is attributable to that functional form rather than to any biological claim. The robust part of the finding is the ordering of control points and the fact that establishment is where perturbation is leveraged; the abruptness of the transition is model-structure dependent.")
P(f"Third, organotropism behaved as a property of the whole landscape of available tissue rather than of the single preferred organ. Closing the dominant organ alone did not prevent colonization: it moved it, with the preferred-organ share of lesions falling to {pct(pp3.overt_pref_share,0)} while the total did not fall below ~1% of hosts, and with the reservoir barely reduced. Scaling permissiveness across all candidate organs, by contrast, achieved both lesion and reservoir control. The practical implication for interpreting seed-and-soil phenomena is that organ-selective resistance should be expected to produce organ-shifted relapse patterns in a system with substitutable soils, and that a drop in metastases at the classical site is not by itself evidence of reduced disseminated burden. The configuration comparison reinforces this: resistance to every tissue-directed perturbation scaled with the permissiveness of the dominant organ, with the bone-tropic prostate configuration requiring markedly stronger perturbation than lung- or melanoma-like profiles, while perturbation of the dormant population itself was almost configuration-independent.")
P("Fourth, timing dominated. The same perturbation applied from the first month or from month 60 differed by more than a factor of two in outcome, and by month 108 it was worthless, because the reservoir that determines the endpoint is laid down early and is invisible to anything acting upstream of it. Combination results point the same way: breadth did not substitute for depth \u2014 perturbing all eight control points moderately was inferior to perturbing two strongly when one was the checkpoint \u2014 and interactions between control points were close to multiplicative except where two parameters acted on the same cells (sub-multiplicative, partly redundant) or where one removed the escape route the other created (greater-than-multiplicative).")
P("Taken together, the simulations describe a system in which the metastatic burden is set early, at the interface between the arrested cell and the receiving tissue, and in which the dormant reservoir is the quantity that survives almost every intervention that is not aimed directly at it. These are structural hypotheses generated by a model, not measurements; their value is in specifying what to measure \u2014 for instance, whether reductions in overt lesion rates in any experimental system are accompanied by proportional reductions in DTC burden, and whether organ-selective perturbations shift the distribution of lesions rather than their number.")

# ---------------------------------------------------------------- 5 Limitations
H("5. Limitations", 1)
P("This is a computational study of simulated cell populations. Every rate and threshold in the model was set by the author to produce a qualitatively plausible cascade and none was measured, fitted to experimental data or calibrated against patient outcomes; the perturbations examined here are abstract model parameters, not therapies, and nothing in this work supports any clinical, diagnostic, prognostic or treatment claim. All numbers reported above describe the behaviour of the model, not of any biological system.")
bullet("Uncalibrated parameters. Absolute values \u2014 240 cells shed per decade, 94.5% clearance, ~10 residual DTCs, 21.7% colonization \u2014 follow from the chosen parameter set. Effect sizes, and in particular the settings at which transitions occur, would change under a different calibration; only the qualitative ordering of control points should be regarded as a candidate result.")
bullet("Threshold functional form. The establishment checkpoint is a hard score threshold with a load-dependent increment. Its unusually steep dose-response is in part an artefact of that step function; a graded or stochastic establishment rule would be expected to soften the tipping point, and possibly to reduce the dominance of this control point relative to organ permissiveness.")
bullet("Absent biology. The model contains no spatial structure, no explicit vasculature or angiogenic switch, no explicit immune cell populations (immune pressure enters only as a per-cell evasion score modulating clearance), no tumour-cell proliferation or clonal evolution after seeding, no treatment of the primary tumour, no micrometastatic mass dormancy as distinct from single-cell dormancy, and no host mortality or competing risks. Lesion size, detectability and symptom onset are not represented: an 'overt colonization' is a state transition, not a measured tumour.")
bullet("Single model structure. All conclusions derive from one model topology. Structural uncertainty was not explored; a model in which, for example, reawakening were driven by niche remodelling rather than by a per-cell hazard could reorder the control points.")
bullet("Tumour-type configurations are stylized. The five configurations differ only in organ-permissiveness profiles chosen to reproduce well-known tropisms; they carry no tumour-specific biology, so differences between them should be read as consequences of tropism profile alone.")
bullet("No external validation. The model has not been compared against DTC burden data, autopsy series, recurrence timing distributions or any other empirical dataset. Agreement with the qualitative structure described in the cited literature was a design target, not an independent test.")

# ---------------------------------------------------------------- 6 Conclusions
H("6. Conclusions", 1)
P(f"In an ensemble of 1,210,000 simulated metastatic histories across five organotropism profiles, the metastatic burden was controlled principally at the establishment of arrested cells in a distant organ and by the total amount of permissive tissue available to them, and only weakly by attrition in the circulation. Suppressing overt lesions and emptying the dormant reservoir were separable outcomes: dormancy-stabilizing and outgrowth-blocking perturbations produced lesion-free hosts that retained their entire reservoir of ~{base.dorm_alive_mean:.0f} dormant DTCs, whereas joint control required perturbation at or before establishment, or direct clearance of dormant cells with strongly diminishing returns. Reducing the permissiveness of the preferred organ alone redirected colonization to secondary organs rather than preventing it, and resistance to tissue-directed perturbation scaled with the permissiveness of the dominant organ, making the bone-tropic configuration consistently the hardest to control. Finally, efficacy was front-loaded in time: perturbations beginning after the reservoir had been seeded lost most of their effect. These results are hypotheses about the architecture of the cascade generated in a simulated system; they identify DTC burden, organ redistribution and timing as the quantities that experimental work would need to measure to test them.")

# ---------------------------------------------------------------- availability
H("Data and code availability", 1)
P("All simulation code, parameter files, per-run output and analysis scripts underlying this study are held by the author on a local workstation and are available on request. The archive comprises: the simulation implementation and its parameter file; six sweep datasets containing one record per simulated host (1,210,000 records in total, ~26 MB compressed) together with per-condition summaries for all 484 conditions; derived analysis tables for single-parameter dose-response and thresholds, per-configuration thresholds, pairwise interaction, qualifying combinations and onset timing; and the figure-generation scripts used to produce Figures 1\u20136. No human, animal or patient data of any kind were used.")
H("Competing interests and funding", 1)
P("The author declares no competing interests. The work received no funding.")

# ---------------------------------------------------------------- references
H("References", 1)
refs = [
 "Luzzi KJ, MacDonald IC, Schmidt EE, Kerkvliet N, Morris VL, Chambers AF, Groom AC. Multistep nature of metastatic inefficiency: dormancy of solitary cells after successful extravasation and limited survival of early micrometastases. Am J Pathol. 1998;153(3):865\u2013873. doi:10.1016/S0002-9440(10)65628-3",
 "Chambers AF, Groom AC, MacDonald IC. Dissemination and growth of cancer cells in metastatic sites. Nat Rev Cancer. 2002;2(8):563\u2013572. doi:10.1038/nrc865",
 "Aguirre-Ghiso JA. Models, mechanisms and clinical evidence for cancer dormancy. Nat Rev Cancer. 2007;7(11):834\u2013846. doi:10.1038/nrc2256",
 "Paget S. The distribution of secondary growths in cancer of the breast. Lancet. 1889;133(3421):571\u2013573. doi:10.1016/S0140-6736(00)49915-0",
 "Massagu\u00e9 J, Obenauf AC. Metastatic colonization by circulating tumour cells. Nature. 2016;529(7586):298\u2013306. doi:10.1038/nature17038",
]
for i, r in enumerate(refs, 1):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    run = p.add_run(f"[{i}] {r}"); run.font.size = Pt(9.5)

add_page_numbers(doc)
out = D+"paper/metastasis_insilico_paper.docx"
doc.save(out); print("saved", out)
