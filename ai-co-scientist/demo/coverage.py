"""Exact coverage of nominal 95% confidence intervals for sensitivity. No random numbers: every
possible count of detected cases is enumerated and weighted by its binomial probability."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

Z = stats.norm.ppf(0.975)

def limits(n, method):
    x = np.arange(n + 1)
    p = x / n
    if method == "Wald":
        h = Z * np.sqrt(p * (1 - p) / n)
        return p - h, p + h
    if method == "Wilson":
        c = (p + Z**2 / (2 * n)) / (1 + Z**2 / n)
        h = Z / (1 + Z**2 / n) * np.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2))
        return c - h, c + h
    lo = np.where(x == 0, 0, stats.beta.ppf(0.025, x, n - x + 1))
    hi = np.where(x == n, 1, stats.beta.ppf(0.975, x + 1, n - x))
    return lo, hi

def coverage(n, s, method):
    lo, hi = limits(n, method)
    inside = (lo <= s) & (s <= hi)
    return stats.binom.pmf(np.arange(n + 1), n, s)[inside].sum()

methods = ["Wald", "Wilson", "Clopper-Pearson"]
sizes = [20, 30, 50, 100, 200, 500]
grid = np.round(np.arange(0.80, 0.9901, 0.001), 3)

print("Mean and minimum coverage (%) over true sensitivity 0.80 to 0.99,", len(grid), "values")
for n in sizes:
    row = []
    for m in methods:
        c = np.array([coverage(n, s, m) for s in grid]) * 100
        row.append(f"{m}: mean {c.mean():.1f} min {c.min():.1f}")
    print(n, "|", " | ".join(row))

for n in (30, 50, 100):
    print(f"P(every case detected | sensitivity 0.95, n={n}) = {100 * 0.95**n:.1f}%")

c95 = {n: coverage(n, 0.95, "Wald") for n in range(10, 1001)}
print("Wald coverage at sensitivity 0.95: " + ", ".join(f"n={n}: {100*c95[n]:.1f}%" for n in sizes))
last_low = max(n for n, c in c95.items() if c < 0.93)
print("Smallest n from which Wald coverage at sensitivity 0.95 stays at or above 93% (to n=1000):", last_low + 1)

colors = {"Wald": "#b5472f", "Wilson": "#1f6f78", "Clopper-Pearson": "#7a7f87"}
fig, axes = plt.subplots(1, 3, figsize=(9, 3.2), sharey=True)
for ax, n in zip(axes, (30, 50, 200)):
    for m in methods:
        ax.plot(grid, [100 * coverage(n, s, m) for s in grid], color=colors[m], lw=1.3, label=m)
    ax.axhline(95, color="black", lw=0.8, ls=":")
    ax.set_xlabel("True sensitivity")
    ax.annotate(f"n = {n}", (0.03, 0.05), xycoords="axes fraction", fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("Actual coverage (%)")
axes[0].set_ylim(20, 101)
fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.92))
import os
fig.savefig(os.path.join(os.environ.get("OUTPUT_DIR", "."), "coverage.png"), dpi=200)
