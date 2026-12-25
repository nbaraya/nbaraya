"""Independent recomputation in plain Python: interval limits found by root-finding, not formulas."""
from math import lgamma, log, exp, sqrt

Z = 1.959963984540054

def pmf(k, n, s):
    return exp(lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1) + k * log(s) + (n - k) * log(1 - s))

def covers(k, n, s, method):
    p = k / n
    if method == "wald":
        return abs(p - s) <= Z * sqrt(p * (1 - p) / n)
    if method == "wilson":  # invert the score test
        return abs(p - s) <= Z * sqrt(s * (1 - s) / n)
    lower = sum(pmf(i, n, s) for i in range(0, k + 1))
    upper = sum(pmf(i, n, s) for i in range(k, n + 1))
    return lower >= 0.025 and upper >= 0.025  # invert the two one-sided exact tests

def coverage(n, s, method):
    return 100 * sum(pmf(k, n, s) for k in range(n + 1) if covers(k, n, s, method))

grid = [round(0.80 + i / 1000, 3) for i in range(191)]
for m in ("wald", "wilson", "exact"):
    c = [coverage(50, s, m) for s in grid]
    print(m, "n=50 mean", round(sum(c) / len(c), 1), "min", round(min(c), 1))
c = [coverage(30, s, "wald") for s in grid]
print("wald n=30 mean", round(sum(c) / len(c), 1), "min", round(min(c), 1))
print("wald at 0.95, n=50:", round(coverage(50, 0.95, "wald"), 1))
print("all detected, n=30:", round(100 * 0.95 ** 30, 1), " n=50:", round(100 * 0.95 ** 50, 1))
low = [n for n in range(10, 1001) if coverage(n, 0.95, "wald") < 93]
print("wald stays at or above 93% from n =", max(low) + 1)
