"""Record generators and learners. A table is X (float; NaN allowed only before `prep`), y, ncat (0 numeric, k categorical with codes)."""
import numpy as np, lightgbm as lgb
from scipy.stats import norm, rankdata
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
SEEDMAX = 2**31 - 1
# ---------- preparation, learned on the n real training rows only
def prep_fit(X, ncat):
    med = np.nanmedian(X, 0); med = np.where(np.isfinite(med), med, 0.); F = np.where(np.isnan(X), med, X)
    lo, hi = np.quantile(F, .005, 0), np.quantile(F, .995, 0); return med, np.where(ncat > 0, -np.inf, lo), np.where(ncat > 0, np.inf, hi)
def prep(X, P): return np.clip(np.where(np.isnan(X), P[0], X), P[1], P[2]).astype(np.float64)
def design(X, ncat):
    return np.column_stack([X[:, j:j+1] if k == 0 else (X[:, j:j+1] == np.arange(1, k)).astype(float) for j, k in enumerate(ncat)])
# ---------- generators
class Cart:
    """Sequential trees (synthpop-like): each column is drawn from the leaf of a tree on all earlier columns.
    y_first: the outcome is the first column, so classes can be requested; otherwise the outcome is the last column."""
    def __init__(s, X, y, ncat, rng, y_first=True, leaf=5):
        s.X, s.y, s.ncat, s.yf, s.rng, s.T = X, y, ncat, y_first, rng, []; D = y[:, None].astype(float) if y_first else np.empty((len(y), 0))
        for j in list(range(X.shape[1])) + ([] if y_first else ["y"]):
            t = y.astype(float) if j == "y" else X[:, j]; cat = j == "y" or ncat[j] > 0
            if D.shape[1] == 0 or np.all(t == t[0]): s.T.append((None, t, None))
            else:
                m = (DecisionTreeClassifier if cat else DecisionTreeRegressor)(min_samples_leaf=leaf, random_state=int(rng.integers(SEEDMAX))).fit(D, t); L = m.apply(D); o = np.argsort(L, kind="stable"); s.T.append((m, t[o], np.searchsorted(L[o], np.arange(m.tree_.node_count + 1))))
            if j != "y": D = np.column_stack([D, design(X[:, j:j+1], ncat[j:j+1])])
    def sample(s, m, y=None):
        r = s.rng; Z = np.empty((m, s.X.shape[1])); 
        if s.yf: y = s.y[r.integers(len(s.y), size=m)] if y is None else y; D = y[:, None].astype(float)
        else: D = np.empty((m, 0))
        for j, (t, v, st) in enumerate(s.T):
            if t is None: z = v[r.integers(len(v), size=m)]
            else: L = t.apply(D); a, b = st[L], st[L + 1]; z = v[a + (r.random(m) * (b - a)).astype(int)]
            if j == Z.shape[1]: y = z
            else: Z[:, j] = z; D = np.column_stack([D, design(Z[:, j:j+1], s.ncat[j:j+1])])
        return Z, y.astype(int)
class Copula:
    """Gaussian copula with empirical margins; categories (and the outcome) occupy intervals of the latent uniform."""
    def __init__(s, X, y, ncat, rng):
        A = np.column_stack([X, y]); s.k = np.append(ncat, 2); s.rng = rng; n = len(A); U = np.empty_like(A); s.m = []
        for j in range(A.shape[1]):
            if s.k[j] == 0: U[:, j] = (rankdata(A[:, j]) - .5) / n; s.m.append(np.sort(A[:, j]))
            else: c = np.concatenate([[0], np.cumsum(np.bincount(A[:, j].astype(int), minlength=s.k[j])) / n]); i = A[:, j].astype(int); U[:, j] = c[i] + rng.random(n) * (c[i + 1] - c[i]); s.m.append(c)
        Q = norm.ppf(np.clip(U, 1e-6, 1 - 1e-6)); sd = Q.std(0); Q = Q - Q.mean(0); R = (Q.T @ Q) / n / np.outer(np.where(sd > 0, sd, 1), np.where(sd > 0, sd, 1)); np.fill_diagonal(R, 1)
        w, V = np.linalg.eigh(R); s.L = V * np.sqrt(np.clip(w, 1e-6, None))
    def sample(s, m):
        G = s.rng.standard_normal((m, len(s.k))) @ s.L.T; U = norm.cdf(G / np.sqrt((s.L**2).sum(1))); O = np.empty_like(U)
        for j, q in enumerate(s.m):
            O[:, j] = np.interp(U[:, j], (np.arange(len(q)) + .5) / len(q), q) if s.k[j] == 0 else np.minimum(np.searchsorted(q, U[:, j], side="right") - 1, s.k[j] - 1)
        return O[:, :-1], O[:, -1].astype(int)
def smote(X, y, ncat, rng, k=5, mode=True):
    """New minority rows up to equal classes: numeric columns interpolated toward one of k neighbours. Categories: majority among the k neighbours
    (mode=True, as in SMOTE-NC) or copied from one of the two parents at random (mode=False), which keeps their frequencies."""
    a = X[y == 1]; m = int((y == 0).sum() - (y == 1).sum())
    if m <= 0 or len(a) < 2: return X[:0], y[:0]
    D = design(X, ncat); sd = D.std(0); E = design(a, ncat) / np.where(sd > 0, sd, 1); d = ((E[:, None] - E[None])**2).sum(2) if len(E) < 400 else -2 * E @ E.T + (E**2).sum(1)[:, None] + (E**2).sum(1)[None]
    np.fill_diagonal(d, np.inf); k = min(k, len(a) - 1); N = np.argsort(d, 1)[:, :k]; i = rng.integers(len(a), size=m); g = rng.random(m)[:, None]; h = a[N[i, rng.integers(k, size=m)]]; Z = a[i] + g * (h - a[i])
    for j in np.where(ncat > 0)[0]:
        if not mode: Z[:, j] = np.where(rng.random(m) < .5, a[i, j], h[:, j]); continue
        B = np.stack([(a[N, j] == c).sum(1) for c in range(ncat[j])], 1); Z[:, j] = B.argmax(1)[i]
    return Z, np.ones(m, int)
# ---------- learners. Every fit returns logits. Penalties act on standardised columns and on the MEAN weighted loss.
LAM = np.logspace(1, -5, 13); TREES = np.array([5, 10, 20, 40, 80, 150]); GBG = [dict(num_leaves=3, min_child_samples=10), dict(num_leaves=8, min_child_samples=20)]
def ridge(D, y, w, lams, tests):
    w = w / w.sum(); mu = w @ D; sd = np.sqrt(w @ (D - mu)**2); sd = np.where(sd > 1e-9, sd, np.inf); Z = np.column_stack([np.ones(len(D)), (D - mu) / sd]); Ts = [np.column_stack([np.ones(len(T)), (T - mu) / sd]) for T in tests]
    p = np.clip(w @ y, .5 / len(y), 1 - .5 / len(y)); b = np.zeros(Z.shape[1]); b[0] = np.log(p / (1 - p)); out = [np.empty((len(T), len(lams))) for T in tests]
    for q, l in enumerate(lams):
        P = np.full(len(b), l); P[0] = 0; e = Z @ b; f = w @ (np.logaddexp(0, e) - y * e) + .5 * P @ b**2
        for it in range(50):
            m = 1 / (1 + np.exp(-e)); g = Z.T @ (w * (m - y)) + P * b; v = w * m * (1 - m); H = (Z * v[:, None]).T @ Z; H[np.diag_indices(len(b))] += P + 1e-10; s = np.linalg.solve(H, g); dec = g @ s
            if dec < 1e-9: break
            a = 1.
            while a > 1e-4:
                b1 = b - a * s; e1 = Z @ b1; f1 = w @ (np.logaddexp(0, e1) - y * e1) + .5 * P @ b1**2
                if f1 <= f - 1e-4 * a * dec: break
                a /= 2
            else: break
            b, e, f = b1, e1, f1
        for o, T in zip(out, Ts): o[:, q] = T @ b
    return out
def gb(D, y, w, cfg, trees, tests, seed, default=False):
    c = dict(objective="binary", verbose=-1, num_threads=1, seed=seed, deterministic=True, force_row_wise=True, max_bin=63)
    c.update({} if default else dict(learning_rate=.1, feature_fraction=.5, lambda_l2=5., **cfg)); m = lgb.train(c, lgb.Dataset(D, y, weight=w, free_raw_data=True), num_boost_round=int(max(trees)))
    return [np.column_stack([m.predict(T, raw_score=True, num_iteration=int(t)) for t in trees]) for T in tests]
def recal(L, y):
    """Best single shift of the logits (columns separately): returns shift and mean log loss after it."""
    a = np.zeros(L.shape[1])
    for _ in range(30):
        p = 1 / (1 + np.exp(-np.clip(L + a, -30, 30))); d = (y.mean() - p.mean(0)) / np.maximum((p * (1 - p)).mean(0), 1e-6); a += np.clip(d, -2, 2)
        if np.abs(d).max() < 1e-7: break
    E = L + a; return a, (np.logaddexp(0, E) - y[:, None] * E).mean(0)
