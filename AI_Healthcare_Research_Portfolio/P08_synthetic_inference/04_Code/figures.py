"""figures.py results_dir fig_dir table_dir"""
import sys, json, pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R, F, T = sys.argv[1:4]
c = pd.read_csv(f"{R}/coverage_by_contrast.csv"); f = pd.read_csv(f"{R}/family_coverage.csv"); d = pd.read_csv(f"{R}/diagnostic.csv"); m = pd.read_csv(f"{R}/mse_decomposition.csv")
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .7, "legend.frameon": False})
COL = dict(real="#666666", independent="#999999", naive="#D55E00", ratio="#0072B2", label="#009E73", boot="#CC79A7", mi_Tf="#E69F00", oracle="#000000")
LAB = dict(real="Real sample only", naive="Naive", ratio="Ratio-corrected", label="Label-corrected", boot="Pipeline bootstrap", mi_Tf="Combining rule (10 copies)", oracle="Oracle variance")
GL = dict(cart="Sequential CART", logit="Sequential logistic", chowliu="Chow-Liu tree", arf="Adversarial forest"); MK = dict(cart="o", logit="s", chowliu="^", arf="D"); GC = dict(cart="#0072B2", logit="#E69F00", chowliu="#D55E00", arf="#009E73")
def save(fig, n): fig.savefig(f"{F}/{n}.pdf", bbox_inches="tight"); fig.savefig(f"{F}/{n}.png", dpi=300, bbox_inches="tight"); plt.close(fig)
# Fig 1: coverage v ratio, primary contrast, 4 generators
fig, ax = plt.subplots(1, 4, figsize=(10, 3), sharey=True)
for a, g in zip(ax, GL):
    for i, k in enumerate(["real", "naive", "ratio", "label", "mi_Tf", "boot"]):
        q = c[(c.generator == g) & (c.n == 1000) & (c.method == k) & (c.contrast == "dm|obese")]
        x = q.ratio * 10**((i - 2.5) * .03)
        a.errorbar(x, 100 * q.coverage, yerr=[100 * (q.coverage - q.lo), 100 * (q.hi - q.coverage)], color=COL[k], marker="osD^vP"[i], ms=3.5, lw=1.1, ls="--" if k == "real" else "-", label=LAB[k])
    a.axhline(95, color="k", lw=.6, ls=":"); a.set_xscale("log"); a.set_xticks([1, 10, 100, 1000]); a.set_xticklabels(["1", "10", "100", "1,000"]); a.text(.5, 1.03, GL[g], transform=a.transAxes, ha="center", weight="bold"); a.set_ylim(0, 101)
ax[0].set_ylabel("Coverage of 95% intervals (%)"); fig.supxlabel("Synthetic records per real person", y=-.04, fontsize=9)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, ncol=6, loc="lower center", bbox_to_anchor=(.5, -.2), columnspacing=1.2, handlelength=1.8); save(fig, "figure1_coverage_by_ratio")
# Fig 2: unanticipated contrasts
fig, ax = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
for a, n in zip(ax, [500, 1000, 5000]):
    for i, g in enumerate(GL):
        for off, k in ((-.2, "ratio"), (.2, "label")):
            v = 100 * c[(c.generator == g) & (c.n == n) & (c.method == k) & (c.ratio == 1000) & (c.family == "subgroup")].coverage.values
            jit = np.linspace(-.1, .1, len(v)); a.scatter(i + off + jit, v, s=9, color=COL[k], alpha=.55, lw=0, label=LAB[k] if i == 0 else None); a.plot([i + off - .14, i + off + .14], [v.mean()] * 2, color="k", lw=1.6)
    a.axhline(95, color="k", lw=.6, ls=":"); a.set_xticks(range(4)); a.set_xticklabels(["CART", "Logistic", "Chow-Liu", "Adversarial\nforest"]); a.text(.5, 1.03, f"{n:,} real people", transform=a.transAxes, ha="center", weight="bold"); a.set_ylim(0, 101)
ax[0].set_ylabel("Coverage at 1,000 synthetic\nrecords per real person (%)"); h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, ncol=2, loc="lower center", bbox_to_anchor=(.5, -.1), markerscale=2); save(fig, "figure2_unanticipated_contrasts")
# Fig 3: a decomposition of error; b predicted v observed
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4), gridspec_kw=dict(width_ratios=[1.25, 1], wspace=.28)); a = ax[0]
q = m[(m.contrast == "dm|obese") & (m.ratio == 1000)]; x = 0; tk = []
for g in GL:
    for n in (500, 1000, 5000):
        r = q[(q.generator == g) & (q.n == n)].iloc[0]; s = r.mse_real; a.bar(x, r.generator_var / s, .8, color="#56B4E9", label="Variance" if x == 0 else None); a.bar(x, r.bias_sq / s, .8, bottom=r.generator_var / s, color="#D55E00", label="Squared bias" if x == 0 else None); tk.append((x, f"{n:,}")); x += 1
    a.text(x - 2, -.19, GL[g].replace(" ", "\n", 1), ha="center", va="top", transform=a.get_xaxis_transform(), fontsize=8); x += .7
a.axhline(1, color="k", lw=.7, ls=":"); a.set_xticks([t[0] for t in tk]); a.set_xticklabels([t[1] for t in tk], fontsize=7); a.set_ylabel("Mean squared error relative to\nreal-sample estimate"); a.legend(loc="upper left"); a.text(-.12, 1.03, "a", transform=a.transAxes, weight="bold", fontsize=11)
a = ax[1]
for g in GL:
    for fm, fc in (("panel", None), ("subgroup", "w")):
        r = d[(d.generator == g) & (d.family == fm)]; a.scatter(100 * r.predicted_coverage, 100 * r.observed_coverage, marker=MK[g], s=32, edgecolor=GC[g], facecolor=GC[g] if fc is None else "w", lw=1.2, label=GL[g] if fc is None else None)
lo = 100 * min(d.predicted_coverage.min(), d.observed_coverage.min()) - 3; a.plot([lo, 100], [lo, 100], color="k", lw=.7, ls=":"); a.set_xlabel("Coverage predicted from the label (%)"); a.set_ylabel("Observed mean coverage of\nratio-corrected intervals (%)"); a.legend(loc="upper left", fontsize=8); a.text(-.17, 1.03, "b", transform=a.transAxes, weight="bold", fontsize=11); save(fig, "figure3_error_and_diagnostic")
# tables
pc = lambda r: f"{100*r.coverage:.1f} ({100*r.lo:.1f}-{100*r.hi:.1f})"
q = c[(c.generator == "cart") & (c.n == 1000) & (c.contrast == "dm|obese")].copy(); q["cell"] = q.apply(pc, axis=1); q.pivot(index="method", columns="ratio", values="cell").to_csv(f"{T}/table1_primary_coverage.csv")
q = f[(f.ratio == 1000) & f.method.isin(["real", "ratio", "label", "union"])]; q.to_csv(f"{T}/table2_family_coverage_r1000.csv", index=False)
q = c[(c.n == 1000) & c.contrast.isin(["macro|dm", "macro|age65", "htn|arm", "dm|arm"]) & c.method.isin(["real", "naive", "ratio", "label"])]; q.to_csv(f"{T}/table3_rare_and_null.csv", index=False); d.to_csv(f"{T}/table4_diagnostic.csv", index=False)
