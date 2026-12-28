"""figures.py results_dir fig_dir table_dir"""
import sys, json, pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R, F, T = sys.argv[1:4]
c = pd.read_csv(f"{R}/coverage_by_contrast.csv"); f = pd.read_csv(f"{R}/family_coverage.csv"); d = pd.read_csv(f"{R}/diagnostic.csv"); m = pd.read_csv(f"{R}/mse_decomposition.csv")
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .7, "legend.frameon": False})
COL = dict(real="#666666", independent="#999999", naive="#D55E00", ratio="#0072B2", label="#009E73", boot="#CC79A7", mi_Tf="#E69F00", oracle="#000000")
LAB = dict(real="Real sample only", naive="Untreated", ratio="Ratio-corrected", label="Label-corrected", boot="Pipeline bootstrap", mi_Tf="Combining rule", oracle="Oracle variance")
GL = dict(cart="Sequential trees", logit="Sequential logistic", chowliu="Chow-Liu tree", arf="Adversarial forest"); MK = dict(cart="o", logit="s", chowliu="^", arf="D"); GC = dict(cart="#0072B2", logit="#E69F00", chowliu="#D55E00", arf="#009E73")
def save(fig, n):
    for x in ("pdf", "svg"): fig.savefig(f"{F}/{n}.{x}", bbox_inches="tight")
    fig.savefig(f"{F}/{n}.png", dpi=300, bbox_inches="tight"); fig.savefig(f"{F}/{n}.tiff", dpi=300, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"}); plt.close(fig)
# Fig 1: coverage v ratio, primary contrast, 4 generators
fig, ax = plt.subplots(1, 4, figsize=(10, 3), sharey=True)
for a, g in zip(ax, GL):
    for i, k in enumerate(["real", "naive", "ratio", "label", "mi_Tf", "boot"]):
        q = c[(c.generator == g) & (c.n == 1000) & (c.method == k) & (c.contrast == "dm|obese")]
        x = q.ratio * 10**((i - 2.5) * .03)
        a.errorbar(x, 100 * q.coverage, yerr=[100 * (q.coverage - q.lo), 100 * (q.hi - q.coverage)], color=COL[k], marker="osD^vP"[i], ms=3.5, lw=1.1, ls="--" if k == "real" else "-", label=LAB[k])
    a.axhline(95, color="k", lw=.6, ls=":"); a.set_xscale("log"); a.set_xticks([1, 10, 100, 1000]); a.set_xticklabels(["1", "10", "100", "1,000"]); a.text(.5, 1.03, GL[g], transform=a.transAxes, ha="center", weight="bold"); a.set_ylim(0, 101)
ax[0].set_ylabel("Coverage of 95% intervals (%)"); fig.supxlabel("Synthetic records per real person", y=-.04, fontsize=9)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, ncol=6, loc="lower center", bbox_to_anchor=(.5, -.2), columnspacing=1.2, handlelength=1.8); save(fig, "figure1")
# Fig 2: unanticipated contrasts
fig, ax = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
for a, n in zip(ax, [500, 1000, 5000]):
    for i, g in enumerate(GL):
        for off, k in ((-.2, "ratio"), (.2, "label")):
            v = 100 * c[(c.generator == g) & (c.n == n) & (c.method == k) & (c.ratio == 1000) & (c.family == "subgroup")].coverage.values
            jit = np.linspace(-.1, .1, len(v)); a.scatter(i + off + jit, v, s=9, color=COL[k], alpha=.55, lw=0, label=LAB[k] if i == 0 else None); a.plot([i + off - .14, i + off + .14], [v.mean()] * 2, color="k", lw=1.6)
    a.axhline(95, color="k", lw=.6, ls=":"); a.set_xticks(range(4)); a.set_xticklabels(["Seq.\ntrees", "Logistic", "Chow-\nLiu", "Adv.\nforest"], fontsize=8); a.text(.5, 1.03, f"{n:,} real people", transform=a.transAxes, ha="center", weight="bold"); a.set_ylim(0, 101)
ax[0].set_ylabel("Coverage at 1,000 synthetic\nrecords per real person (%)"); h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, ncol=2, loc="lower center", bbox_to_anchor=(.5, -.1), markerscale=2); save(fig, "figure2")
# Fig 3: a effective sample size at r = 1,000; b predicted v observed coverage
fig, ax = plt.subplots(1, 2, figsize=(9, 3.7), gridspec_kw=dict(wspace=.32)); a = ax[0]; N = [500, 1000, 5000]
a.plot(N, N, color="k", lw=.7, ls=":")
for con, ls, fc in (("dm|obese", "-", None), ("htn|obese@age_lt50", "--", "w")):
    for g in GL:
        y = [m[(m.contrast == con) & (m.ratio == 1000) & (m.generator == g) & (m.n == n)].n_eff.iloc[0] for n in N]
        a.plot(N, y, color=GC[g], ls=ls, marker=MK[g], ms=5, lw=1.2, markerfacecolor=GC[g] if fc is None else "w")
a.set_xscale("log"); a.set_yscale("log"); a.set_xticks(N); a.set_xticklabels([f"{n:,}" for n in N]); a.minorticks_off(); a.set_yticks([50, 100, 500, 1000, 5000]); a.set_yticklabels(["50", "100", "500", "1,000", "5,000"])
a.set_xlabel("Real people used to train the generator"); a.set_ylabel("Effective sample size of\n1,000-fold synthetic data"); a.plot([], [], "k-", label="Diabetes by obesity"); a.plot([], [], "k--", label="Hypertension by obesity, age <50"); a.legend(loc="upper left", fontsize=8); a.text(-.2, 1.03, "a", transform=a.transAxes, weight="bold", fontsize=11)
a = ax[1]
for g in GL:
    for fm, fc in (("panel", None), ("subgroup", "w")):
        r = d[(d.generator == g) & (d.family == fm)]; a.scatter(100 * r.predicted_coverage, 100 * r.observed_coverage, marker=MK[g], s=32, edgecolor=GC[g], facecolor=GC[g] if fc is None else "w", lw=1.2, label=GL[g] if fc is None else None)
lo = 100 * min(d.predicted_coverage.min(), d.observed_coverage.min()) - 3; a.plot([lo, 100], [lo, 100], color="k", lw=.7, ls=":"); a.set_xlabel("Coverage predicted from the label (%)"); a.set_ylabel("Observed mean coverage of\nratio-corrected intervals (%)"); a.legend(loc="lower right", fontsize=8); a.text(-.17, 1.03, "b", transform=a.transAxes, weight="bold", fontsize=11); save(fig, "figure3")
# tables
pc = lambda r: f"{100*r.coverage:.1f} ({100*r.lo:.1f}-{100*r.hi:.1f})"
q = c[(c.generator == "cart") & (c.n == 1000) & (c.contrast == "dm|obese")].copy(); q["cell"] = q.apply(pc, axis=1); q.pivot(index="method", columns="ratio", values="cell").to_csv(f"{T}/full_primary_coverage.csv")
q = f[(f.ratio == 1000) & f.method.isin(["real", "ratio", "label", "union"])]; q.to_csv(f"{T}/full_family_coverage_r1000.csv", index=False)
q = c[(c.n == 1000) & c.contrast.isin(["macro|dm", "macro|age65", "htn|arm", "dm|arm"]) & c.method.isin(["real", "naive", "ratio", "label"])]; q.to_csv(f"{T}/full_rare_and_null.csv", index=False); d.to_csv(f"{T}/full_diagnostic.csv", index=False)
