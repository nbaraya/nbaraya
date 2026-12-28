"""Second end-to-end check, on the two main failures: Chow-Liu tree (primary contrast, n = 1,000) and sequential logistic
regression (hypertension by obesity under age 50, n = 5,000). Separate code: scikit-learn mutual information and multinomial
logistic regression, scipy spanning tree, record-level synthetic people. Usage: xpt_dir runs_dir results_dir out.json reps"""
import sys, json, math, csv, runpy, warnings
import numpy as np
from sklearn.metrics import mutual_info_score
from sklearn.linear_model import LogisticRegression
from scipy.sparse.csgraph import minimum_spanning_tree, breadth_first_order
warnings.filterwarnings("ignore")
xpt, runs, resd, outf, reps = sys.argv[1:5] + [int(sys.argv[5])]
sys.argv = ["verify.py", xpt, runs, resd + "/results.json", "/dev/null", "0"]
src = open(__file__.replace("verify_failures", "verify")).read().split("# ---- 2.")[0]; ns = {}; exec(src, ns)   # record-level population only
A, w = ns["A"], ns["w"]; LV = [2, 4, 4, 3, 3, 2, 2, 2, 2, 2]; rng = np.random.default_rng(24681357)
def draw(P): c = P.cumsum(1); return (rng.random(len(P))[:, None] > c[:, :-1]).sum(1)
def chow(X, m):
    J = X.shape[1]; W = np.zeros((J, J))
    for a in range(J):
        for b in range(a): W[a, b] = -mutual_info_score(X[:, a], X[:, b]) - 1e-12
    T = minimum_spanning_tree(W); o, par = breadth_first_order(T, 0, directed=False); S = np.empty((m, J), int); S[:, 0] = rng.choice(X[:, 0], m)
    for j in o[1:]:
        t = np.array([np.bincount(X[X[:, par[j]] == q, j], minlength=LV[j]) for q in range(LV[par[j]])], float); S[:, j] = draw((t / np.maximum(t.sum(1, keepdims=True), 1))[S[:, par[j]]])
    return S
def hot(X, j): return np.column_stack([X[:, k] == l for k in range(j) for l in range(1, LV[k])]).astype(float)
def logi(X, m):
    S = np.empty((m, X.shape[1]), int); S[:, 0] = rng.choice(X[:, 0], m)
    for j in range(1, 9):
        f = LogisticRegression(C=100, max_iter=300).fit(hot(X, j), X[:, j]); q = f.predict_proba(hot(S, j)); S[:, j] = f.classes_[draw(q)]
    return S
def est(S, y, sub=None):
    if sub is not None: S = S[sub(S)]
    a, b = S[S[:, 4] == 2, y], S[S[:, 4] != 2, y]; p, q = a.mean(), b.mean(); return p - q, p * (1 - p) / len(a) + q * (1 - q) / len(b)
def rdw(y, sub): k = sub(A); a = k & (A[:, 4] == 2); b = k & (A[:, 4] != 2); return np.average(A[a, y], weights=w[a]) - np.average(A[b, y], weights=w[b])
rep = {(r["generator"], r["n"], r["contrast"]): r for r in csv.DictReader(open(resd + "/coverage_by_contrast.csv")) if r["method"] == "ratio" and r["ratio"] == "100"}
out = []
for name, gen, n, y, sub, key in (("Chow-Liu, primary contrast", chow, 1000, 8, lambda S: np.ones(len(S), bool), ("chowliu", "1000", "dm|obese")), ("Logistic, hypertension by obesity under 50", logi, 5000, 7, lambda S: S[:, 1] < 2, ("logit", "5000", "htn|obese@age_lt50"))):
    t = rdw(y, sub); hit = []; e0 = []; m = 100 * n if n == 1000 else 40 * n
    for _ in range(reps):
        X = A[rng.choice(len(A), n, p=w)].copy(); X[:, 6] = rng.integers(2, size=n); e, v = est(gen(X, m), y, sub); hit.append(abs(e - t) <= 1.96 * math.sqrt(v * (1 + m / n))); e0.append(e)
    r = rep[key]; p, q = np.mean(hit), float(r["coverage"]); se = math.sqrt(max(p * (1 - p), q * (1 - q), 1e-3) / reps + q * (1 - q) / 1000)
    out.append(dict(check=name, truth=t, truth_reported=float(r["truth"]), independent_coverage=p, reported_coverage=q, independent_bias=float(np.mean(e0) - t), reported_bias=float(r["bias"]), reps=reps, passed=bool(abs(p - q) < 3 * se and abs(t - float(r["truth"])) < 1e-6))); print(out[-1], flush=True)
json.dump(out, open(outf, "w"), indent=1, default=float)
