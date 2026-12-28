"""Second program, written without importing the study's code. Usage: independent.py WORK RUNS RESULTS   (one thread; about 15 min)
A. AUROC, learning curve, inversion and bootstrap (exact AUROC in every replicate) for the four primary cells, from the saved logits.
B. Refit of real-only and class-weighted tuned logistic models with scikit-learn from the raw table.
C. Logistic cells at n = 500 (synthetic weight 1, primary, and 0.1) rebuilt from the raw table with another tree generator,
   another cross-validation split and scikit-learn."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import json, glob, warnings, numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, log_loss
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
warnings.filterwarnings("ignore"); W, RUNS, R = sys.argv[1:4]; main = json.load(open(R + "/results.json"))["primary"]; out = {"A": {}, "B": {}, "C": {}}
def invert(ns, vals, target):
    """Root by scanning: isotonic fit, tied points merged at their geometric mean size, straight lines in log2 n."""
    f = IsotonicRegression().fit(np.arange(len(ns)), vals).predict(np.arange(len(ns))); g = pd.DataFrame(dict(l=np.log2(ns), v=np.round(f, 12))).groupby("v").l.mean(); v, l = g.index.values, g.values
    if target < v[0]: return 2 ** l[0], -1
    if target > v[-1]: return 2 ** l[-1], 1
    for i in range(len(v) - 1):
        if v[i] <= target <= v[i + 1]: return 2 ** (l[i] + (l[i + 1] - l[i]) * (target - v[i]) / (v[i + 1] - v[i])), 0
    return 2 ** l[-1], 0
def fast_auc(s, y, w):
    """Exact weighted AUROC by trapezoids over distinct scores."""
    o = np.argsort(-s, kind="stable"); s, a, b = s[o], (w * y)[o], (w * (1 - y))[o]; last = np.append(np.flatnonzero(np.diff(s)), len(s) - 1); tp = np.append(0, np.cumsum(a)[last]); fp = np.append(0, np.cumsum(b)[last]); return np.trapezoid(tp, fp) / tp[-1] / fp[-1]
def onehot(X, nc): return np.hstack([X[:, [j]] if k == 0 else np.stack([X[:, j] == c for c in range(1, k)], 1).astype(float) for j, k in enumerate(nc)])
LAM = [10 ** (1 - .5 * i) for i in range(13)]; ID = dict(diabetes=1, icu=2)
def lrfit(D, y, lam, w=None):
    w = np.ones(len(y)) if w is None else w; s = StandardScaler().fit(D, sample_weight=w); return s, LogisticRegression(C=1 / (lam * w.sum()), solver="newton-cholesky", tol=1e-8, max_iter=500).fit(s.transform(D), y, sample_weight=w)
def score(m, D): return m[1].decision_function(m[0].transform(D))
def offset(l, y):
    lo, hi = -20., 20.
    for _ in range(60):
        c = (lo + hi) / 2; lo, hi = (c, hi) if (1 / (1 + np.exp(-np.clip(l + c, -40, 40)))).mean() < y.mean() else (lo, c)
    return c
def synth(X, y, nc, m, rng):
    """Outcome first, then each column from the leaf of a tree on what is already generated (minimum leaf 5)."""
    ys = rng.choice(y, m); A = pd.DataFrame({"y": y.astype(float)}); B = pd.DataFrame({"y": ys.astype(float)}); Z = np.zeros((m, X.shape[1]))
    for j in range(X.shape[1]):
        t = (DecisionTreeClassifier if nc[j] else DecisionTreeRegressor)(min_samples_leaf=5, random_state=int(rng.integers(1e9))).fit(A.values, X[:, j]); a, b = t.apply(A.values), t.apply(B.values)
        for leaf in np.unique(b): q = b == leaf; Z[q, j] = rng.choice(X[a == leaf, j], q.sum())
        for c in (range(1, nc[j]) if nc[j] else [None]): A[f"{j}_{c}"] = X[:, j] if c is None else (X[:, j] == c) * 1.; B[f"{j}_{c}"] = Z[:, j] if c is None else (Z[:, j] == c) * 1.
    return Z, ys
for name in ("icu", "diabetes"):
    z = np.load(f"{W}/{name}.npz"); X, y, te, nc = z["X"].astype(float), z["y"].astype(int), z["test"], z["ncat"]; yt = y[te]; fs = sorted(glob.glob(f"{RUNS}/{name}_*.npz")); rng = np.random.default_rng(77); Q = [np.load(f) for f in fs]
    ref = {}
    for l in ("lr", "gb"):
        q = Q[0]; s = (q["learner"] == l) & (q["tune"] == "tuned"); rr = np.flatnonzero(s & (q["m"] == "real")); rr = rr[np.argsort(q["n"][rr])]; ns = q["n"][rr]; c = np.flatnonzero(s & (q["m"] == "cart5") & (q["n"] == 500))[0]; S = [q["L"][list(rr) + [c]].astype(float) for q in Q]
        A = np.array([[roc_auc_score(yt, r) for r in s_] for s_ in S]); m = A.mean(0); n_, cs = invert(ns, m[:-1], m[-1]); ref[l] = (ns, m[:-1]); bs = []
        for b in range(200):
            w = np.bincount(rng.integers(len(yt), size=len(yt)), minlength=len(yt)).astype(float); d = rng.integers(len(S), size=len(S)); u, k = np.unique(d, return_counts=True); a = sum(kk * np.array([fast_auc(r, yt, w) for r in S[i]]) for i, kk in zip(u, k)) / len(S); x, cc = invert(ns, a[:-1], a[-1]); bs.append(-1e9 if cc < 0 else 1e9 if cc > 0 else x - 500)
        lo, hi = np.percentile(bs, [2.5, 97.5], method="nearest"); p = main[f"{name}_{l}"]; out["A"][f"{name}_{l}"] = dict(extra=n_ - 500, cens=cs, lo=float(np.clip(lo, ns[0] - 500, ns[-1] - 500)), hi=float(np.clip(hi, ns[0] - 500, ns[-1] - 500)), study_extra=p["extra"], study_lo=p["two_lo"], study_hi=p["two_hi"], value=m[-1], study_value=p["value"]); print(name, l, out["A"][f"{name}_{l}"], flush=True)
    P, yp, T = X[~te], y[~te], X[te]; dl, da, cnt = 0, 0, 0; diff, base, dif2 = [], [], []
    for f, q in zip(fs, Q):
        d = int(f[-7:-4]); o = np.random.default_rng([90902, ID[name], d]).permutation(len(yp))
        def table(n):
            A = P[o[:n]]; md = np.nan_to_num(np.nanmedian(A, 0)); A = np.where(np.isnan(A), md, A); lo, hi = np.quantile(A, [.005, .995], axis=0); g = lambda M: np.where(nc > 0, M, np.clip(M, lo, hi)); return g(A), yp[o[:n]], g(np.where(np.isnan(T), md, T))
        if d < 6:
            for n in (150, 500, 2000):
                A, ya, Tt = table(n)
                for m in ("real", "weight"):
                    i = np.flatnonzero((q["n"] == n) & (q["m"] == m) & (q["learner"] == "lr") & (q["tune"] == "tuned"))
                    if not len(i): continue
                    w = None if m == "real" else np.where(ya == 1, n / 2 / ya.sum(), n / 2 / (n - ya.sum())); s = score(lrfit(onehot(A, nc), ya, LAM[q["cfg"][i[0]]], w), onehot(Tt, nc)); L = q["L"][i[0]]; dl = max(dl, abs(s - L).max()); da = max(da, abs(roc_auc_score(yt, s) - roc_auc_score(yt, L))); cnt += 1
        A, ya, Tt = table(500); r2 = np.random.default_rng([4242, ID[name], d]); DA, DT = onehot(A, nc), onehot(Tt, nc); res = []
        cvs = list(StratifiedKFold(5, shuffle=True, random_state=d).split(DA, ya))
        for aug in (0, 1, .1):
            O = np.zeros((500, 13))
            for tr, va in cvs:
                Dx, yy = DA[tr], ya[tr]
                if aug: Z, ys = synth(A[tr], ya[tr], nc, 5 * len(tr), r2); Dx, yy = np.vstack([Dx, onehot(Z, nc)]), np.append(yy, ys)
                ww = np.append(np.ones(len(tr)), np.full(len(yy) - len(tr), aug or 1.))
                for k, lam in enumerate(LAM): O[va, k] = score(lrfit(Dx, yy, lam, ww), DA[va])
            ls = [log_loss(ya, 1 / (1 + np.exp(-(O[:, k] + offset(O[:, k], ya))))) for k in range(13)]; Dx, yy = DA, ya
            if aug: Z, ys = synth(A, ya, nc, 2500, r2); Dx, yy = np.vstack([Dx, onehot(Z, nc)]), np.append(yy, ys)
            res.append(roc_auc_score(yt, score(lrfit(Dx, yy, LAM[int(np.argmin(ls))], np.append(np.ones(500), np.full(len(yy) - 500, aug or 1.))), DT)))
        base.append(res[0]); diff.append(res[1] - res[0]); dif2.append(res[2] - res[0])
    out["B"][name] = dict(models=cnt, max_logit_difference=float(dl), max_auc_difference=float(da))
    ns, v = ref["lr"]; at = v[list(ns).index(500)]; diff = np.array(diff); x, cs = invert(ns, v, at + diff.mean()); p = main[f"{name}_lr"]; out["C"][name] = dict(draws=len(diff), real=float(np.mean(base)), diff=float(diff.mean()), se=float(diff.std(ddof=1) / len(diff) ** .5), extra=float(x - 500), cens=cs, study_diff=p["diff"], study_extra=p["extra"], weighted_diff=float(np.mean(dif2)), weighted_se=float(np.std(dif2, ddof=1) / len(dif2) ** .5), weighted_extra=float(invert(ns, v, at + np.mean(dif2))[0] - 500)); print(out["B"][name], out["C"][name], flush=True)
json.dump(out, open(R + "/independent.json", "w"), indent=1, default=float)
