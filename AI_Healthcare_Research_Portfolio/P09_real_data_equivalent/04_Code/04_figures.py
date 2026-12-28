"""Figures 1 to 3 from saved results. Usage: 04_figures.py RESULTS FIGDIR"""
import sys, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
R, O = sys.argv[1:3]; C = pd.read_csv(R + "/curves.csv"); E = pd.read_csv(R + "/equivalence.csv"); C, A = C[C.metric == "auc"], E[E.metric == "auc"]
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none", "pdf.fonttype": 42}); OR, BL, GN, GR, INK = "#D55E00", "#0072B2", "#009E73", "#8a8a8a", "#222"
def save(f, n):
    for e in ("pdf", "svg", "png", "tiff"): f.savefig(f"{O}/{n}.{e}", dpi=300, bbox_inches="tight", **({"pil_kwargs": {"compression": "tiff_lzw"}} if e == "tiff" else {}))
DS = [("icu", "ICU death"), ("diabetes", "Diabetes readmission")]; LR = [("lr", "logistic regression"), ("gb", "gradient boosting")]; CELL = [(d, l, f"{a}, {b}") for d, a in DS for l, b in LR]
# Figure 1: learning curves and augmented models
f, ax = plt.subplots(2, 2, figsize=(6.9, 5.4)); M = [("cart5", OR, "o", "Synthetic, trees fitted to the same n"), ("cart5w", "#CC79A7", "s", "The same, weight 0.1"), ("external5", GN, "^", "Synthetic, trees fitted to other real patients"), ("fresh1", BL, "D", "n further real patients"), ("permuted5", GR, "x", "Synthetic, outcomes shuffled")]
for a, (d, l, t), s in zip(ax.flat, CELL, "abcd"):
    c = C[(C.dataset == d) & (C.learner == l)]; u = c[c.tune == "tuned"]; v = c[c.tune == "default"]; a.fill_between(u.n, u.lo, u.hi, color=INK, alpha=.12, lw=0); a.plot(u.n, u["mean"], color=INK, lw=1.6); a.plot(v.n, v["mean"], color=INK, lw=1, ls=(0, (4, 2)))
    for m, col, mk, _ in M: q = A[(A.dataset == d) & (A.learner == l) & (A.reference == "tuned") & (A.tune == "tuned") & (A.method == m)]; a.plot(q.n, q.value, mk, color=col, ms=4.5, mew=1.4 if mk == "x" else 0)
    a.set_xscale("log"); T = [200, 500, 1000, 2000, 5000] + ([14000] if d == "diabetes" else []); a.set_xticks(T); a.set_xticklabels([f"{x:,}" for x in T]); a.minorticks_off(); a.set_title(f"{s}  {t}", loc="left", fontsize=8.5); a.set_ylabel("AUROC"); a.set_xlabel("Real patients, n (log scale)")
f.legend([Line2D([], [], color=INK, lw=1.6), Line2D([], [], color=INK, lw=1, ls=(0, (4, 2)))] + [Line2D([], [], color=c, marker=m, ls="", ms=5, mew=1.4 if m == "x" else 0) for _, c, m, _ in M], ["Real only, tuned", "Real only, default settings"] + [x[3] for x in M], ncol=2, frameon=False, loc="lower center", bbox_to_anchor=(.5, -.15)); f.tight_layout(); save(f, "figure1")
# Figure 2: equivalents at n = 500, tuned
G = [("duplicate", "Real records duplicated"), ("weight", "Class weights"), ("smote", "SMOTE, majority category"), ("smotep", "SMOTE, parent category"), ("copula5", "Gaussian copula"), ("cart1", "Trees, 500 added"), ("cart5", "Trees, 2,500 added (primary)"), ("cart5w", "Trees, 2,500 added, weight 0.1"), ("cartcv", "Trees, 2,500 added, weight tuned"), ("cart5last", "Trees, outcome generated last"), ("cartbal", "Trees, events only"), ("external5", "Trees fitted to other patients"), ("fresh1", "500 further real patients"), ("permuted5", "Trees, outcomes shuffled")]
f, ax = plt.subplots(1, 4, figsize=(7.4, 4), sharey=True); sq = lambda x: x
for a, (d, l, t), s in zip(ax, CELL, "abcd"):
    a.axvline(0, color=INK, lw=.8); a.axvline(sq(500), color=BL, lw=.7, ls=":")
    for i, (m, _) in enumerate(G):
        r = A[(A.dataset == d) & (A.learner == l) & (A.reference == "tuned") & (A.tune == "tuned") & (A.method == m) & (A.n == 500)].iloc[0]; col = OR if m == "cart5" else GN if m in ("external5", "fresh1") else GR if m == "permuted5" else BL; lo, hi, x = sq(r.two_lo), sq(r.two_hi), sq(r.extra); a.plot([lo, hi], [i, i], color=col, lw=1.3)
        if r.two_lo_c < 0: a.plot(lo, i, "<", color=col, ms=4)
        if r.two_hi_c > 0: a.plot(hi, i, ">", color=col, ms=4)
        a.plot(x, i, "o", ms=3.8, color=col, mfc="w" if r.cens else col, mew=1.2)
    T = [0, 500, 1000, 1500, 2000]; a.set_xticks([sq(x) for x in T]); a.set_xticklabels([f"{x:,}".replace("-", "−") for x in T], fontsize=6.5, rotation=40); a.set_title(f"{s}  {t.split(', ')[0]},\n{t.split(', ')[1]}", loc="left", fontsize=8); a.tick_params(axis="y", length=0)
ax[0].set_yticks(range(len(G))); ax[0].set_yticklabels([x[1] for x in G]); ax[0].invert_yaxis(); f.supxlabel("Real-patient equivalent at n = 500", fontsize=8, y=.02); f.tight_layout(w_pad=.6); save(f, "figure2")
# Figure 3: what tuning does
f, ax = plt.subplots(1, 4, figsize=(7.4, 2.5)); N = [200, 500, 1000, 2000]; pos = np.arange(4)
for a, (d, l, t), s in zip(ax, CELL, "abcd"):
    q = lambda m, tn, ref: A[(A.dataset == d) & (A.learner == l) & (A.reference == ref) & (A.tune == tn) & (A.method == m)].set_index("n").loc[N]; a.axhline(0, color=INK, lw=.8)
    for k, (m, tn, ref, col, mk) in enumerate([("cart5", "default", "default", OR, "o"), ("real", "tuned", "default", BL, "s"), ("cart5", "tuned", "tuned", OR, "o")]):
        r = q(m, tn, ref); x = pos + (k - 1) * .22; a.vlines(x, 100 * r.diff_lo, 100 * r.diff_hi, color=col, lw=1.2, ls=":" if k == 2 else "-"); a.plot(x, 100 * r["diff"], mk, ms=4.5, color=col, mfc="w" if k == 2 else col)
    a.set_xticks(pos); a.set_xticklabels(["200", "500", "1,000", "2,000"], fontsize=7); a.set_title(f"{s}  {t.split(', ')[0]},\n{t.split(', ')[1]}", loc="left", fontsize=8); a.set_xlabel("Real patients, n")
ax[0].set_ylabel("Change in AUROC × 100"); f.legend([Line2D([], [], color=c, marker=m, ls="", ms=5, mfc=mf) for c, m, mf in ((OR, "o", OR), (BL, "s", BL), (OR, "o", "w"))], ["Synthetic data added, default settings", "Tuning alone, no synthetic data", "Synthetic data added, tuned"], ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(.5, -.12)); f.tight_layout(w_pad=.6); save(f, "figure3")
