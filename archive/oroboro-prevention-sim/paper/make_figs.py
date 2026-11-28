import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 9})
CAN = ["Prostate","ER+ Breast","Lung","Melanoma","Colorectal"]
CANL = ["Prostate\n(bone)","ER+ breast\n(bone)","Lung\n(lung)","Melanoma\n(lung)","Colorectal\n(liver)"]
LEV = ["shed_mult","circ_clear_mult","dorm_clear_mult","dorm_maintenance","organ_perm_scale","pref_perm_scale","valuation_threshold","colonization_barrier"]
NICE = {"shed_mult":"Shedding rate (multiplier)","circ_clear_mult":"Circulating clearance (multiplier)","dorm_clear_mult":"Dormant-DTC clearance (multiplier)",
        "dorm_maintenance":"Dormancy maintenance (0-1)","organ_perm_scale":"Global organ permissiveness (multiplier)","pref_perm_scale":"Preferred-organ permissiveness (multiplier)",
        "valuation_threshold":"Establishment checkpoint threshold","colonization_barrier":"Outgrowth barrier (added to fitness threshold)"}
NEUT = dict(shed_mult=1.0, circ_clear_mult=1.0, dorm_clear_mult=1.0, dorm_maintenance=0.0, organ_perm_scale=1.0, pref_perm_scale=1.0, valuation_threshold=0.65, colonization_barrier=0.0)
S = pd.read_csv("data/COMBINED_all_condition_summaries_with_targets.csv")
base = S[S.condition=="baseline"].iloc[0]
single = S[(S.experiment.isin(["01_single_lever","02_fine_tipping"])) & (S.n_levers==1)].drop_duplicates("condition")
# Fig1
rb = pd.read_csv("data/raw_00_baseline.csv"); g = rb.groupby("cancer")
fig, ax = plt.subplots(1,3, figsize=(15,4.3))
ax[0].bar(CANL,[g.get_group(c).cleared.sum()/g.get_group(c).shed.sum() for c in CAN], color="#4c9f70"); ax[0].set_ylim(0.9,1); ax[0].set_title("A. Fraction of disseminated cells cleared by month 120")
ax[1].bar(CANL,[g.get_group(c).dorm_alive.mean() for c in CAN], color="#8e7cc3"); ax[1].set_title("B. Dormant DTCs remaining at month 120 (mean per run)")
x=np.arange(5); w=0.38
ax[2].bar(x-w/2,[g.get_group(c).overt_preferred.mean() for c in CAN],w,label="preferred organ",color="#c0392b")
ax[2].bar(x+w/2,[g.get_group(c).overt_other.mean() for c in CAN],w,label="other organs",color="#e0a39b")
ax[2].set_xticks(x); ax[2].set_xticklabels(CANL); ax[2].set_title("C. Overt colonizations per run, by organ"); ax[2].legend()
for a in ax: a.grid(alpha=0.3, axis="y")
fig.tight_layout(); fig.savefig("paper/figures/fig01_baseline.png", dpi=150); plt.close(fig)
# Fig2
fig, axs = plt.subplots(2,4, figsize=(17,8)); axs=axs.ravel()
for a,l in zip(axs,LEV):
    d = single[single.levers_active==l]
    xs=[NEUT[l]]+list(d[l]); y1=[base.overt_mean]+list(d.overt_mean); y2=[base.dorm_alive_mean]+list(d.dorm_alive_mean); y3=[base.p_eliminated]+list(d.p_eliminated)
    o=np.argsort(xs); xs=np.array(xs)[o]
    a.plot(xs,np.array(y1)[o]/base.overt_mean,"o-",color="#c0392b",label="overt colonizations (relative to baseline)")
    a.plot(xs,np.array(y2)[o]/base.dorm_alive_mean,"s-",color="#8e7cc3",label="dormant reservoir (relative to baseline)")
    a.plot(xs,np.array(y3)[o],"^--",color="k",label="full-elimination fraction")
    a.set_title(NICE[l], fontsize=9); a.set_ylim(-0.03,1.05); a.grid(alpha=0.3)
    if l in ("shed_mult","organ_perm_scale","pref_perm_scale"): a.invert_xaxis()
axs[0].legend(fontsize=7); fig.tight_layout(); fig.savefig("paper/figures/fig02_dose_response.png", dpi=150); plt.close(fig)
# Fig3
pc = pd.read_csv("data/results_per_cancer_single_lever.csv")
fig, axs = plt.subplots(1,3, figsize=(16,4.5))
for a,l in zip(axs,["valuation_threshold","organ_perm_scale","dorm_clear_mult"]):
    d = pc[pc.lever==l].drop_duplicates(["value","cancer"])
    for c in CAN:
        e=d[d.cancer==c].sort_values("value"); a.plot(e.value,e.p_elim,"o-",label=c)
    a.set_title(NICE[l]); a.set_ylabel("full-elimination fraction"); a.set_ylim(-0.02,1.02); a.grid(alpha=0.3)
    if l=="organ_perm_scale": a.invert_xaxis()
    if l=="dorm_clear_mult": a.set_xscale("log")
axs[0].legend(fontsize=8); fig.tight_layout(); fig.savefig("paper/figures/fig03_tumor_type_thresholds.png", dpi=150); plt.close(fig)
# Fig4
T = pd.read_csv("data/results_timing.csv").dropna(subset=["lever_set"])
LS = {"bundle_moderate":"six-parameter moderate bundle","valuation_threshold=0.80":"checkpoint threshold 0.80","dorm_clear_mult=20":"dormant-DTC clearance x20",
      "organ_perm_scale=0.4":"global permissiveness x0.4","shed_mult=0.25":"shedding x0.25","dorm_maintenance=0.8":"dormancy maintenance 0.8","circ_clear_mult=1.5":"circulating clearance x1.5"}
fig, axs = plt.subplots(1,2, figsize=(14,4.6))
for ls,lab in LS.items():
    d=T[T.lever_set==ls].sort_values("start_month"); axs[0].plot(d.start_month,d.p_eliminated,"o-",label=lab); axs[1].plot(d.start_month,d.overt_mean,"o-",label=lab)
axs[1].axhline(base.overt_mean, color="grey", ls=":", label="unperturbed")
axs[0].set_title("A. Full-elimination fraction vs onset month of perturbation"); axs[1].set_title("B. Overt colonizations per run vs onset month")
for a in axs: a.set_xlabel("onset month (horizon 120 months)"); a.grid(alpha=0.3)
axs[0].legend(fontsize=7); axs[1].legend(fontsize=7); fig.tight_layout(); fig.savefig("paper/figures/fig04_timing.png", dpi=150); plt.close(fig)
# Fig6
dr = pd.read_csv("data/results_dose_response_single_levers.csv")
fig, axs = plt.subplots(1,2, figsize=(14,4.6))
for l in ["shed_mult","organ_perm_scale","dorm_clear_mult","valuation_threshold","circ_clear_mult"]:
    e = dr[dr.lever==l].drop_duplicates("value").sort_values("value", ascending=l in ("shed_mult","organ_perm_scale")==False)
    e = e.sort_values("value", ascending=not (l in ("shed_mult","organ_perm_scale")))
    axs[0].plot(range(1,len(e)+1),e.dorm_reduction_pct,"o-",label=NICE[l]); axs[1].plot(range(1,len(e)+1),e.overt_reduction_pct,"o-",label=NICE[l])
axs[0].set_title("A. Dormant-reservoir reduction (%) along each sweep"); axs[1].set_title("B. Overt-colonization reduction (%) along each sweep")
for a in axs: a.set_xlabel("sweep step (weakest to strongest tested setting)"); a.set_ylabel("% reduction vs unperturbed"); a.grid(alpha=0.3)
axs[0].legend(fontsize=7); fig.tight_layout(); fig.savefig("paper/figures/fig06_diminishing_returns.png", dpi=150); plt.close(fig)
print("done")
