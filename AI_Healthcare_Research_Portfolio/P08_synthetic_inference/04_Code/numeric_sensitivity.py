"""Sequential CART on numeric (uncategorised) age, BMI, systolic pressure and HbA1c; contrasts dichotomised only at analysis.
numeric_sensitivity.py pop.npz outdir n R seed. Ratios 1, 10, 100. Real donors' observed values are drawn within leaves."""
import sys, numpy as np
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
RAT = [1, 10, 100]
VARS = ["female", "race4", "edu3", "smoker", "age", "bmi", "sbp", "a1c"]
def contrasts(Y):
    f, r, e, s, a, b, p, h = Y.T
    O = dict(obese=b >= 30, dm=h >= 6.5, sys=p >= 140, smk=s == 1)
    X = dict(female=f == 1, age65=a >= 65, black=r == 1, lowedu=e == 0, obese=b >= 30)
    out = []
    for y, x in SPEC:
        g1, g0 = O[y][X[x]], O[y][~X[x]]; p1, p0 = g1.mean(), g0.mean()
        out.append((p1 - p0, p1 * (1 - p1) / len(g1) + p0 * (1 - p0) / len(g0)))
    return np.array(out)
SPEC = [("dm", "obese")] + [(y, x) for y in ("dm", "sys", "smk", "obese") for x in ("female", "age65", "black", "lowedu", "obese") if (y, x) not in (("dm", "obese"), ("obese", "obese"))]
def synth(X, m, rng, leaf=5):
    n = len(X); S = np.empty((m, X.shape[1]), np.float32); S[:, 0] = X[rng.integers(n, size=m), 0]
    for j in range(1, X.shape[1]):
        T = DecisionTreeClassifier if j < 4 else DecisionTreeRegressor
        t = T(min_samples_leaf=leaf, min_impurity_decrease=1e-8, random_state=int(rng.integers(2**31))).fit(X[:, :j], X[:, j])
        lx = t.apply(X[:, :j]); o = np.argsort(lx, kind="stable"); st = np.searchsorted(lx[o], np.arange(t.tree_.node_count)); ct = np.bincount(lx, minlength=t.tree_.node_count)
        ls = t.apply(S[:, :j]); S[:, j] = X[o[st[ls] + (rng.random(m) * ct[ls]).astype(int)], j]
    return S
if __name__ == "__main__":
    z = np.load(sys.argv[1]); cols = list(z["columns"]); P = z["persons"]; n, R, seed = map(int, sys.argv[3:6])
    A = P[:, [cols.index(v) for v in VARS]].astype(np.float32); w = P[:, cols.index("w")]; w = w / w.sum()
    big = contrasts  # truth: weighted population values
    def truth():
        f, r, e, s, a, b, p, h = A.T
        O = dict(obese=b >= 30, dm=h >= 6.5, sys=p >= 140, smk=s == 1); X = dict(female=f == 1, age65=a >= 65, black=r == 1, lowedu=e == 0, obese=b >= 30)
        return np.array([w[O[y] & X[x]].sum() / w[X[x]].sum() - w[O[y] & ~X[x]].sum() / w[~X[x]].sum() for y, x in SPEC])
    real, syn = [], []
    for rep in range(R):
        rng = np.random.default_rng([seed, n, rep, 99]); X = A[rng.choice(len(A), n, p=w)]
        real.append(contrasts(X)); S = synth(X, max(RAT) * n, rng); syn.append([contrasts(S[: q * n]) for q in RAT])
    np.savez_compressed(f"{sys.argv[2]}/numeric_{n}.npz", truth=truth(), real=np.array(real), syn=np.array(syn), ratios=RAT, names=np.array([f"{y}|{x}" for y, x in SPEC]))
    print("numeric done", flush=True)
