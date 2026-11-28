import itertools, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
LEV = ["shed_mult","circ_clear_mult","dorm_clear_mult","dorm_maintenance","organ_perm_scale","pref_perm_scale","valuation_threshold","colonization_barrier"]
NICE = {"shed_mult":"shedding rate","circ_clear_mult":"circulating clearance","dorm_clear_mult":"dormant-cell clearance",
        "dorm_maintenance":"dormancy maintenance","organ_perm_scale":"global organ permissiveness","pref_perm_scale":"preferred-organ permissiveness",
        "valuation_threshold":"establishment checkpoint","colonization_barrier":"outgrowth barrier"}
S = pd.read_csv("data/COMBINED_all_condition_summaries_with_targets.csv")
P4 = S[(S.experiment=="04_pairs") & (S.n_levers==2)]
mat = pd.DataFrame(np.nan, index=LEV, columns=LEV)
for a,b in itertools.combinations(LEV,2):
    sub = P4[P4.levers_active.isin([f"{a}+{b}", f"{b}+{a}"])]
    if sub.empty: continue
    mat.loc[a,b] = sub.p_eliminated.max(); mat.loc[b,a] = sub.p_eliminated.max()
cb = json.load(open("data/results_combo_counts_by_size.json"))
fig, ax = plt.subplots(1,2, figsize=(16,6.4))
im = ax[0].imshow(mat.values.astype(float), vmin=0, vmax=1, cmap="viridis")
ax[0].set_xticks(range(8)); ax[0].set_yticks(range(8))
ax[0].set_xticklabels([NICE[l] for l in LEV], rotation=55, ha="right"); ax[0].set_yticklabels([NICE[l] for l in LEV])
for i in range(8):
    for j in range(8):
        v = mat.values[i,j]
        if not np.isnan(v): ax[0].text(j,i,f"{v:.2f}",ha="center",va="center",color="w",fontsize=7)
ax[0].set_title("A. Two-parameter perturbations: best full-elimination fraction\n(maximum over the four moderate/strong setting pairs; 2,500 simulated runs per cell)", fontsize=9)
fig.colorbar(im, ax=ax[0], fraction=0.045)
sizes = sorted(int(k) for k in cb)
best = [cb[str(n)]["best_p_eliminated"] for n in sizes]
bestng = [cb[str(n)]["best_nogate_p_eliminated"] if cb[str(n)]["best_nogate_p_eliminated"] is not None else np.nan for n in sizes]
strong = {2:True,3:True,4:False,5:False,6:False,7:True,8:True}
x = np.arange(len(sizes)); w=0.38
b1 = ax[1].bar(x-w/2, best, w, color="#4c9f70", label="any parameter set")
b2 = ax[1].bar(x+w/2, bestng, w, color="#2c5f8a", label="sets excluding the establishment checkpoint")
ax[1].set_xticks(x); ax[1].set_xticklabels([f"{n}\n({"mod.+strong" if strong[n] else "mod. only"})" for n in sizes], fontsize=8)
ax[1].set_xlabel("number of model parameters perturbed simultaneously\n(setting strengths tested at each size shown in parentheses)")
ax[1].set_ylabel("best full-elimination fraction attained"); ax[1].set_ylim(0,1.08); ax[1].legend(fontsize=8, loc="lower right")
ax[1].set_title("B. Best outcome by number of parameters perturbed\n(sets of 4-6 were run only at moderate strength, so counts are not directly comparable)", fontsize=9)
for bars, vals in ((b1,best),(b2,bestng)):
    for r,v in zip(bars,vals):
        if not np.isnan(v): ax[1].text(r.get_x()+r.get_width()/2, v+0.02, f"{v:.2f}", ha="center", fontsize=7)
ax[1].grid(alpha=0.3, axis="y")
fig.tight_layout(); fig.savefig("paper/figures/fig05_combinations_clean.png", dpi=150); print("ok")
