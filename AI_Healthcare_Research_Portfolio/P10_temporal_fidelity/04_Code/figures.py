"""Figures 1 to 3 from 05_Results."""
import os, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = os.path.dirname(os.path.abspath(__file__)); R, F = f"{H}/../05_Results", f"{H}/../07_Figures"
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .7, "legend.frameon": False, "svg.hashsalt": "p10"})
S, C, K = "#0072B2", "#D55E00", "#444444"; LS, LC = "One generator per cycle (separate)", "One generator, cycle as a column (conditioned)"
def save(fig, n):
    for x in ("pdf", "svg"): fig.savefig(f"{F}/{n}.{x}", bbox_inches="tight")
    fig.savefig(f"{F}/{n}.png", dpi=300, bbox_inches="tight"); fig.savefig(f"{F}/{n}.tiff", dpi=300, bbox_inches="tight", pil_kwargs={"compression": "tiff_lzw"}); plt.close(fig)
q = pd.read_csv(f"{R}/real.csv"); q = q[(q.stat == "p90")]; k = pd.read_csv(f"{R}/known.csv"); k = k[k.stat == "p90"]
rep = pd.read_csv(f"{R}/real_primary.csv.gz"); p = q[q.pair == "primary"].set_index("cell")
# 1: real cycles
rows = [("ideal", "Weighted random draw (ideal generator)")] + [(g, n) for g, n in (("cart_res", "Trees, weighted draw (primary)"), ("cart_fit", "Trees, weighted fit"), ("cart_col", "Trees, weight synthesized"), ("cart_ign", "Trees, weights ignored"), ("arf_res", "Adversarial forest"), ("copula_res", "Gaussian copula"))]
fig, a = plt.subplots(figsize=(7, 4)); r0 = p.loc["real"]; a.axvspan(r0.lo, r0.hi, color="#e8e8e8", lw=0, zorder=0); a.axvline(r0.real, color=K, lw=1); a.axvline(0, color=K, lw=.6, ls=":")
for i, (c, n) in enumerate(rows):
    for c2, col, off, mk in ([(c, K, 0, "D")] if c == "ideal" else [(c + "_sep", S, -.17, "o"), (c + "_cond", C, .17, "s")]):
        x = rep.loc[rep.what == c2, "p90"]; a.plot(np.percentile(x, [2.5, 97.5]), [i + off] * 2, color=col, lw=2, solid_capstyle="round"); a.plot(x.mean(), i + off, mk, color=col, ms=6, mec="w", mew=.8)
a.set_yticks(range(len(rows)), [n for _, n in rows]); a.invert_yaxis(); a.set_xlabel("Change in the 90th percentile of HbA1c, 2013–2014 to 2017–2018 (percentage points)"); a.tick_params(axis="y", length=0)
a.plot([], [], "o-", color=S, label=LS); a.plot([], [], "s-", color=C, label=LC); a.legend(loc="upper center", bbox_to_anchor=(.3, -.14), fontsize=8); save(fig, "figure1")
# 2: known trend
fig, ax = plt.subplots(1, 3, figsize=(9, 3.2), sharex=True, sharey=True)
for a, (g, n) in zip(ax, (("cart_res", "Sequential trees"), ("arf_res", "Adversarial forest"), ("copula_res", "Gaussian copula"))):
    a.plot([0, .42], [0, .42], color=K, lw=.8, ls=":")
    for z, col, mk in (("sep", S, "o"), ("cond", C, "s")):
        d = k[k.cell == f"{g}_{z}"].sort_values("delta"); x = d.real - d.real.iloc[0]; t = d.iloc[1:]; xx = x.iloc[1:]
        a.errorbar(xx, t.trans * xx, yerr=[(t.trans - t.trans_lo) * xx, (t.trans_hi - t.trans) * xx], color=col, marker=mk, ms=6, mec="w", mew=.8, lw=1.6, capsize=2, label=LS if z == "sep" else LC)
    a.set_title(n, fontsize=9, weight="bold"); a.set_xticks([0, .1, .2, .3, .4])
ax[0].set_ylabel("Change in synthetic data\n(percentage points)"); fig.supxlabel("Imposed change in the 90th percentile of HbA1c, as seen in the real records (percentage points)", fontsize=9, y=-.03); h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, ncol=2, loc="lower center", bbox_to_anchor=(.5, -.17), fontsize=8); save(fig, "figure2")
# 3: a variants; b error against the known population change
fig, ax = plt.subplots(1, 2, figsize=(10, 3.9), gridspec_kw=dict(wspace=.28, width_ratios=[1.1, 1])); a = ax[0]; d = k[k.delta == .2].set_index("cell")
rows = [("cart_res", "Trees, weighted draw (primary)"), ("cart_fit", "Trees, weighted fit"), ("cart_col", "Trees, weight synthesized"), ("cart_ign", "Trees, weights ignored"), ("leaf20_res", "Trees, minimum leaf 20"), ("leaf50_res", "Trees, minimum leaf 50"), ("early_res", "Trees, HbA1c first"), ("cartout_res", "Trees, HbA1c split by cycle"), ("arf_res", "Adversarial forest"), ("copula_res", "Gaussian copula")]
a.axvline(1, color=K, lw=.8, ls=":")
for i, (c, n) in enumerate(rows):
    for z, col, off, mk in (("_sep", S, -.17, "o"), ("_cond", C, .17, "s")):
        if c + z in d.index: v = d.loc[c + z]; a.plot([v.trans_lo, v.trans_hi], [i + off] * 2, color=col, lw=2, solid_capstyle="round"); a.plot(v.trans, i + off, mk, color=col, ms=6, mec="w", mew=.8)
a.set_yticks(range(len(rows)), [n for _, n in rows]); a.invert_yaxis(); a.set_xlim(0, 1.4); a.set_xlabel("Share of a 0.2-point trend that survives"); a.tick_params(axis="y", length=0); a.text(-.45, 1.03, "a", transform=a.transAxes, weight="bold", fontsize=11)
a = ax[1]; x = [0, .1, .2, .4]
for c, col, mk, n in ((None, K, "D", "Real sample"), ("cart_res_sep", S, "o", "Trees, separate"), ("cart_res_cond", C, "s", "Trees, conditioned")):
    v = k[k.cell == (c or "cart_res_sep")].sort_values("delta"); y = v.rmse_real if c is None else v.rmse_release; a.plot(x, y, color=col, marker=mk, ms=6, mec="w", mew=.8, lw=1.8, label=n)
a.set_ylim(0); a.set_xticks(x); a.set_xlabel("True change (percentage points)"); a.set_ylabel("Root-mean-square error of the\nestimated change (percentage points)"); a.legend(loc="lower left", fontsize=8); a.text(-.17, 1.03, "b", transform=a.transAxes, weight="bold", fontsize=11); save(fig, "figure3")
