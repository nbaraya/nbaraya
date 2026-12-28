"""Real-patient equivalent: invert the real-data learning curve."""
import numpy as np
def nodes(n, v):
    """Monotone (non-decreasing) least-squares curve; each pooled block becomes one node at its mean log n."""
    B = []
    for x, a in zip(np.log(np.asarray(n, float)), v):
        B.append([a, 1, x])
        while len(B) > 1 and B[-2][0] >= B[-1][0]: a1, w1, x1 = B.pop(); a0, w0, x0 = B.pop(); w = w0 + w1; B.append([(a0 * w0 + a1 * w1) / w, w, (x0 * w0 + x1 * w1) / w])
    return np.array([b[2] for b in B]), np.array([b[0] for b in B]), len(v) - len(B)
def nstar(n, v, a):
    """Sample size at which the curve reaches a. Below the first or above the last node: (bound, -1 or +1)."""
    x, y, _ = nodes(n, v)
    if a < y[0]: return float(np.exp(x[0])), -1
    if a > y[-1]: return float(np.exp(x[-1])), 1
    return float(np.exp(np.interp(a, y, x))), 0
