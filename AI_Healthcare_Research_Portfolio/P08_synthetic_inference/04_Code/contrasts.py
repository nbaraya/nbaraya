"""Prespecified risk-difference contrasts, as linear masks over cells."""
import numpy as np
from generators import CELLS, D
c = dict(zip(["female", "age4", "race4", "edu3", "bmi3", "smoker", "arm", "htn", "dm", "macro"], CELLS.T))
E = dict(female=c["female"] == 1, age65=c["age4"] == 3, black=c["race4"] == 1, lowedu=c["edu3"] == 0,
         obese=c["bmi3"] == 2, smoker=c["smoker"] == 1, htn=c["htn"] == 1, dm=c["dm"] == 1, arm=c["arm"] == 1, macro=c["macro"] == 1)
G = dict(women=c["female"] == 1, men=c["female"] == 0, age_lt50=c["age4"] < 2, age_ge50=c["age4"] >= 2,
         white=c["race4"] == 0, black=c["race4"] == 1, hispanic=c["race4"] == 2, lowedu=c["edu3"] == 0)
ALL = np.ones(D, bool)
spec = []   # (name, family, outcome, exposure, subgroup)
demo = ["female", "age65", "black", "lowedu"]
for y, xs in [("obese", demo), ("smoker", demo + ["obese"]), ("htn", demo + ["obese", "smoker"]), ("dm", demo + ["obese", "smoker", "htn"])]:
    spec += [(f"{y}|{x}", "panel", y, x, None) for x in xs]
for y, x in [("dm", "obese"), ("htn", "obese"), ("htn", "dm")]:
    spec += [(f"{y}|{x}@{g}", "subgroup", y, x, g) for g in G]
spec += [("macro|dm", "rare", "macro", "dm", None), ("macro|age65", "rare", "macro", "age65", None),
         ("htn|arm", "null", "htn", "arm", None), ("dm|arm", "null", "dm", "arm", None)]
NAMES = [s[0] for s in spec]; FAMILY = np.array([s[1] for s in spec]); K = len(spec)
PRIMARY = NAMES.index("dm|obese"); PANEL = np.where(FAMILY == "panel")[0]
W = np.zeros((4, K, D))
for k, (_, _, y, x, g) in enumerate(spec):
    s = G[g] if g else ALL
    W[0, k] = s & E[x]; W[1, k] = s & E[x] & E[y]; W[2, k] = s & ~E[x]; W[3, k] = s & ~E[x] & E[y]
W = W.reshape(4 * K, D)

def rd(P):
    """P: (..., D) counts or probabilities. Returns estimate and variance x total (per-record variance)."""
    P = np.atleast_2d(P); tot = P.sum(1)
    n1, x1, n0, x0 = (P @ W.T).reshape(len(P), 4, K).transpose(1, 0, 2)
    with np.errstate(divide="ignore", invalid="ignore"):
        p1, p0 = x1 / n1, x0 / n0
        return p1 - p0, (p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0) * tot[:, None]
