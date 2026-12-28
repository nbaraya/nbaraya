"""Figures from saved results. Usage: 09_figures.py"""
import os, json, numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
H = os.path.dirname(os.path.abspath(__file__)); R = H+"/../05_Results/"; O = H+"/../07_Figures/"; r = json.load(open(R+"transfer.json")); os.makedirs(O, exist_ok=True)
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none", "pdf.fonttype": 42}); OR, BL, GR = "#c2410c", "#0072B2", "#6b7280"
def save(f, n):
    for e in ("pdf", "svg", "png", "tiff"): f.savefig(f"{O}{n}.{e}", dpi=300, bbox_inches="tight", **({"pil_kwargs": {"compression": "tiff_lzw"}} if e == "tiff" else {}))
D = {"AtoB": "Hospital A to B", "BtoA": "Hospital B to A"}
# Figure 1
f, ax = plt.subplots(2, 2, figsize=(7.2, 4.0), sharey=True, sharex="col"); L = ["At home (source hospital)", "Moved, unchanged", "Moved, threshold re-tuned", "Moved, both re-tuned", "Local model, local policy"]
for i, d in enumerate(D):
    E = [r[d]["home"]]+[r[d]["arms"][a] for a in ("unchanged", "threshold", "both")]+[r[d]["local_model"]]; C = [GR, OR, BL, BL, GR]
    for j, k in enumerate(("workload", "adjusted")):
        a = ax[i, j]; m = 100 if j else 1
        for y, (e, c) in enumerate(zip(E, C)):
            v = m*e[k]; ci = [m*q for q in e[k+"_ci"]]; a.plot(ci, [y, y], color=c, lw=2, solid_capstyle="round"); a.scatter(v, y, color=c, s=34, zorder=3, edgecolor="w", lw=.8); a.annotate(f"{v:.0f}{'%' if j else ''}", (ci[1], y), xytext=(5, 0), textcoords="offset points", va="center")
            if j and e["workload"] > 22: a.scatter(100*e["raw"], y, facecolor="w", edgecolor=c, s=30, zorder=3); a.annotate(f"{100*e['raw']:.0f}% if all alerts reviewed", (100*e["raw"], y), xytext=(6, 0), textcoords="offset points", va="center")
        if not j: a.axvline(20, color="#111", lw=.9, ls=(0, (4, 3))); a.text(-.62, 1.06, D[d], transform=a.transAxes, fontweight="bold")
        a.grid(axis="x", color="#eee", lw=.6); a.set_axisbelow(True); a.set_yticks(range(5)); a.set_yticklabels(L); a.set_xlim(0, 100 if j else 70)
ax[0, 0].text(20.8, -.62, "budget", va="center"); ax[0, 0].set_ylim(4.5, -.9); ax[1, 0].set_xlabel("Alerts per 100 patient-days"); ax[1, 1].set_xlabel("Budget-adjusted timely detection, %"); f.tight_layout(); save(f, "figure1")
# Figure 2
N = pd.read_csv(R+"local_n.csv"); f, ax = plt.subplots(2, 2, figsize=(7.2, 4.2), sharex=True)
for j, d in enumerate(D):
    g = N[(N.direction == d) & (N.arm == "threshold")]; x = g.n
    for a, (k, lo, hi, m) in zip(ax[:, j], (("workload", "w_lo", "w_hi", 1), ("adjusted", "adj_lo", "adj_hi", 100))):
        a.fill_between(x, m*g[lo], m*g[hi], color=BL, alpha=.18, lw=0); a.plot(x, m*g[k], color=BL, lw=2, marker="o", ms=4); a.axhline(m*r[d]["arms"]["unchanged"][k], color=OR, lw=2)
        a.set_xscale("log"); a.set_xticks([50, 100, 250, 500, 1000, 2000]); a.set_xticklabels(["50", "100", "250", "500", "1,000", "2,000"]); a.minorticks_off(); a.grid(axis="y", color="#eee", lw=.6); a.set_axisbelow(True)
    ax[0, j].axhline(20, color="#111", lw=.9, ls=(0, (4, 3))); ax[0, j].set_title(D[d], loc="left", fontweight="bold", fontsize=8); ax[0, j].set_ylim(0, 65); ax[1, j].set_ylim(0, 50); ax[1, j].set_xlabel("Local patients used to set the threshold")
ax[0, 0].set_ylabel("Alerts per 100 patient-days"); ax[1, 0].set_ylabel("Budget-adjusted\ntimely detection, %")
f.legend([Line2D([], [], color=BL, marker="o", ms=4, lw=2), Line2D([], [], color=OR, lw=2), Line2D([], [], color="#111", lw=.9, ls=(0, (4, 3)))], ["Threshold re-tuned (mean, 95% range of 200 samples)", "Moved, unchanged", "Budget"], ncol=3, frameon=False, loc="lower center", bbox_to_anchor=(.5, -.05)); f.tight_layout(); save(f, "figure2")
# Figure 3
Q = pd.read_csv(R+"queue.csv"); Q = Q[Q.capacity == 1]; o = ["oracle", "highest", "hybrid", "rise", "wait", "never", "random"]; NM = ["Oracle (upper reference)", "Highest score", "Hybrid", "Greatest rise", "Longest wait", "Never reviewed first", "Random (lower reference)"]
S = {"S1": "Source threshold", "S2": "Local threshold", "S3": "No threshold"}; f, ax = plt.subplots(2, 3, figsize=(7.2, 4.2), sharey=True, sharex=True)
for i, d in enumerate(D):
    for j, s in enumerate(S):
        a = ax[i, j]; g = Q[(Q.direction == d) & (Q.scenario == s)].set_index("order").loc[o]
        for y, (k, x) in enumerate(g.iterrows()): c = GR if k in ("oracle", "random") else BL; a.plot([x.lo, x.hi], [y, y], color=c, lw=2, solid_capstyle="round"); a.scatter(x.per100, y, color=c, s=28, zorder=3, edgecolor="w", lw=.8); a.annotate(f"{x.per100:.1f}", (x.hi, y), xytext=(4, 0), textcoords="offset points", va="center")
        a.set_yticks(range(7)); a.set_yticklabels(NM); a.grid(axis="x", color="#eee", lw=.6); a.set_axisbelow(True); a.set_xlim(0, 32); a.set_title(f"{D[d]}\n{S[s]}; {g.loc['random', 'queue']:.0f} waiting", loc="left", fontsize=8)
ax[0, 0].invert_yaxis(); ax[1, 1].set_xlabel("Sepsis patients reviewed in time per 100 review slots (simulated queue)"); f.tight_layout(); save(f, "figure3")
