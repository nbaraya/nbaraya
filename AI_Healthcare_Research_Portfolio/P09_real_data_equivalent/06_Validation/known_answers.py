"""Known-answer, null and broken-input checks of the study's own functions. Usage: known_answers.py RUNS RESULTS"""
import os, sys, json
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../04_Code")); import numpy as np; from gen import *; from equiv import *
from sklearn.metrics import roc_auc_score
C = []; ok = lambda n, c, d="": (C.append(dict(check=n, passed=bool(c), detail=str(d))), print("PASS" if c else "FAIL", n, d))
N = [150, 200, 300, 500, 700, 1000, 1400, 2000, 2800, 4000, 5000]; f = lambda n: .85 - 1.5 * np.asarray(n, float) ** -.5; v = f(N)
for t in (260, 500, 1500, 3500): s = nstar(N, v, f(t))[0]; ok(f"curve with known form inverted at {t}", abs(s / t - 1) < .02, round(s, 1))
ok("value above the curve gives an upper-side bound", nstar(N, v, .9) == (np.exp(np.log(5000)), 1)); ok("value below the curve gives a lower-side bound", nstar(N, v, .5)[1] == -1)
u = v.copy(); u[[3, 4]] = u[[4, 3]]; a, b, k = nodes(N, u); ok("non-monotone curve is pooled once and stays increasing", k == 1 and (np.diff(b) > 0).all(), k)
ok("flat curve yields only bounds", nstar(N, np.full(11, .7), .71)[1] == 1 and nstar(N, np.full(11, .7), .69)[1] == -1)
r = np.random.default_rng(1); n = 4000; X = np.column_stack([r.normal(size=n), r.normal(size=n), r.integers(0, 4, n)]).astype(float); X[:, 1] += .8 * X[:, 0]; nc = np.array([0, 0, 4]); y = (r.random(n) < 1 / (1 + np.exp(1.5 - 1.2 * X[:, 0] - .8 * (X[:, 2] == 2)))).astype(int)
Xt = np.column_stack([r.normal(size=n), r.normal(size=n), r.integers(0, 4, n)]).astype(float); Xt[:, 1] += .8 * Xt[:, 0]; yt = (r.random(n) < 1 / (1 + np.exp(1.5 - 1.2 * Xt[:, 0] - .8 * (Xt[:, 2] == 2)))).astype(int)
fit = lambda A, b: roc_auc_score(yt, ridge(design(A, nc), b, np.ones(len(b)), [1e-3], [design(Xt, nc)])[0][:, 0]); base = fit(X, y)
for nm, G in (("trees, outcome first", Cart(X, y, nc, r)), ("trees, outcome last", Cart(X, y, nc, r, y_first=False)), ("copula", Copula(X, y, nc, r))):
    Z, w = G.sample(20000); ok(f"{nm}: outcome rate kept", abs(w.mean() - y.mean()) < .02, round(w.mean() - y.mean(), 4)); ok(f"{nm}: correlation kept", abs(np.corrcoef(Z[:, 0], Z[:, 1])[0, 1] - np.corrcoef(X[:, 0], X[:, 1])[0, 1]) < .05, round(np.corrcoef(Z[:, 0], Z[:, 1])[0, 1], 3)); ok(f"{nm}: model trained on synthetic data alone is close to the real one", abs(fit(Z, w) - base) < .02, round(fit(Z, w) - base, 4))
    q = [fit(Z, r.permutation(w)) for _ in range(100)]; ok(f"{nm}: null, shuffled outcomes give AUROC 0.5 on average (100 shuffles)", abs(np.mean(q) - .5) < 3 * np.std(q) / 10 + .005, f"{np.mean(q):.3f}, SD {np.std(q):.3f}")
Z, w = smote(X, y, nc, r); ok("SMOTE equalises classes", len(w) == (y == 0).sum() - (y == 1).sum()); ok("SMOTE categories are valid codes", set(np.unique(Z[:, 2])) <= {0, 1, 2, 3}); ok("SMOTE with one event returns nothing", len(smote(X[:50], np.eye(1, 50)[0].astype(int), nc, r)[1]) == 0)
D = design(X[:400], nc); w1 = np.ones(400); i = np.repeat(np.arange(400), 6); a = ridge(D, y[:400], w1, LAM, [D])[0]; b = ridge(D[i], y[:400][i], np.ones(2400), LAM, [D])[0]; ok("copying every record six times changes nothing for ridge at a fixed penalty per record", abs(a - b).max() < 1e-4, float(abs(a - b).max()))
L = r.normal(size=(5000, 1)) * 2 - 1; yy = (r.random(5000) < 1 / (1 + np.exp(-L[:, 0]))).astype(int); ok("intercept shift recovered", abs(recal(L + 1.7, yy)[0][0] + 1.7) < .15, round(recal(L + 1.7, yy)[0][0], 3))
P = prep_fit(np.array([[1., np.nan], [3., np.nan]]), np.array([0, 0])); ok("column with no values at all does not produce NaN", np.isfinite(prep(np.array([[np.nan, np.nan]]), P)).all())
ok("single-class training data does not crash", np.isfinite(ridge(D, np.zeros(400), w1, LAM[:3], [D])[0]).all())
json.dump(dict(cases=len(C), passed=sum(c["passed"] for c in C), checks=C), open(sys.argv[2] + "/known.json", "w"), indent=1); print(sum(c["passed"] for c in C), "of", len(C))
