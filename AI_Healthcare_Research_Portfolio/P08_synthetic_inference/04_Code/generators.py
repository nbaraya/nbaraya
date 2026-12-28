"""Generators. Each fit(X, rng) returns the generator's exact implied joint probability over all cells,
so a synthetic dataset of any size is an exact multinomial draw and no large file is materialised."""
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from population import DIMS
J = len(DIMS); D = int(np.prod(DIMS))
CELLS = np.array(np.unravel_index(np.arange(D), DIMS)).T.astype(np.int16)
PREFIX = [np.array(np.unravel_index(np.arange(int(np.prod(DIMS[:j]))), DIMS[:j])).T.astype(np.float32) if j else None for j in range(J)]

def cells_to_rows(idx): return CELLS[idx]
def rows_to_cells(X): return np.ravel_multi_index(X.T, DIMS)

def saturated(X, rng):
    """Positive control: resample the real records (no smoothing)."""
    return np.bincount(rows_to_cells(X), minlength=D) / len(X)

def cart(X, rng, minleaf=5):
    """Sequential CART (synthpop-style): x1 marginal, x_j | x_1..x_{j-1} by tree, draw from leaf proportions."""
    p = np.bincount(X[:, 0], minlength=DIMS[0]) / len(X)
    Xf = X.astype(np.float32)
    for j in range(1, J):
        t = DecisionTreeClassifier(min_samples_leaf=minleaf, min_impurity_decrease=1e-8, random_state=int(rng.integers(2**31)))
        t.fit(Xf[:, :j], X[:, j], check_input=False) if False else t.fit(Xf[:, :j], X[:, j])
        c = np.zeros((len(PREFIX[j]), DIMS[j])); c[:, t.classes_] = t.predict_proba(PREFIX[j])
        p = (p[:, None] * c).ravel()
    return p

def _dummies(X, j):
    return np.column_stack([np.ones(len(X))] + [(X[:, k] == l) for k in range(j) for l in range(1, DIMS[k])]).astype(float)
DUM = [None] + [_dummies(PREFIX[j], j) for j in range(1, J)]

def _irls(Z, y, w, ridge=0.01, it=25):
    b = np.zeros(Z.shape[1]); m = np.clip(np.average(y, weights=w), 1e-6, 1 - 1e-6); b[0] = np.log(m / (1 - m))
    R = np.full(len(b), ridge); R[0] = 1e-6
    for _ in range(it):
        mu = 1 / (1 + np.exp(-np.clip(Z @ b, -30, 30))); v = w * mu * (1 - mu)
        step = np.linalg.solve((Z * v[:, None]).T @ Z + np.diag(R), Z.T @ (w * (y - mu)) - R * b)
        b += np.clip(step, -5, 5)
        if np.abs(step).max() < 1e-6: break
    return b

def logit(X, rng):
    """Sequential main-effects logistic regressions (continuation-ratio for >2 levels)."""
    p = np.bincount(X[:, 0], minlength=DIMS[0]) / len(X)
    for j in range(1, J):
        dp = int(np.prod(DIMS[:j])); pre = np.ravel_multi_index(X[:, :j].T, DIMS[:j])
        tab = np.bincount(pre * DIMS[j] + X[:, j], minlength=dp * DIMS[j]).reshape(dp, DIMS[j]).astype(float)
        c = np.zeros((dp, DIMS[j])); rest = np.ones(dp)
        for l in range(DIMS[j] - 1):
            risk = tab[:, l:].sum(1); u = risk > 0
            b = _irls(DUM[j][u], tab[u, l] / risk[u], risk[u])
            q = 1 / (1 + np.exp(-np.clip(DUM[j] @ b, -30, 30)))
            c[:, l] = rest * q; rest = rest * (1 - q)
        c[:, -1] = rest
        p = (p[:, None] * c).ravel()
    return p

OFF = np.concatenate([[0], np.cumsum(DIMS)])
def chowliu(X, rng):
    """Chow-Liu tree Bayesian network, maximum likelihood."""
    n = len(X); H = np.zeros((n, OFF[-1])); H[np.arange(n)[:, None], X + OFF[:-1]] = 1
    G = H.T @ H / n; mg = np.diag(G)
    with np.errstate(divide="ignore", invalid="ignore"):
        T = np.where(G > 0, G * np.log(G / np.outer(mg, mg)), 0)
    MI = np.add.reduceat(np.add.reduceat(T, OFF[:-1], 0), OFF[:-1], 1)
    inT = [0]; p = mg[OFF[0] + CELLS[:, 0]].copy(); left = set(range(1, J))
    while left:
        _, a, b = max((MI[a, b], -a, -b) for a in inT for b in left); a, b = -a, -b
        g = G[OFF[a]:OFF[a + 1], OFF[b]:OFF[b + 1]]; s = g.sum(1, keepdims=True)
        p *= np.where(s > 0, g / np.where(s > 0, s, 1), 1 / DIMS[b])[CELLS[:, a], CELLS[:, b]]
        inT.append(b); left.remove(b)
    return p

H1 = 5; D1 = int(np.prod(DIMS[:H1])); D2 = D // D1
C1 = np.array(np.unravel_index(np.arange(D1), DIMS[:H1])).T; C2 = np.array(np.unravel_index(np.arange(D2), DIMS[H1:])).T
def arf(X, rng, trees=20, minleaf=5, rounds=3):
    """Adversarial random forest: discriminate real from synthetic, keep leaf-wise product densities, repeat."""
    n = len(X); S = np.column_stack([rng.permutation(X[:, j]) for j in range(J)]); p = None
    for r in range(rounds):
        rf = RandomForestClassifier(trees, min_samples_leaf=minleaf, oob_score=True, n_jobs=1, random_state=int(rng.integers(2**31)))
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            rf.fit(np.vstack([X, S]).astype(np.float32), np.repeat([1, 0], n))
        if p is not None and rf.oob_score_ <= 0.5: break
        lv = rf.apply(X.astype(np.float32)); _, g = np.unique(lv + np.arange(trees) * 10**6, return_inverse=True)
        g = g.reshape(n, trees); L = g.max() + 1; cnt = np.bincount(g.ravel(), minlength=L).astype(float)
        A = np.ones((L, D1)); B = np.ones((L, D2))
        for j in range(J):
            m = np.bincount((g * DIMS[j] + X[:, [j]]).ravel(), minlength=L * DIMS[j]).reshape(L, DIMS[j]) / cnt[:, None]
            if j < H1: A *= m[:, C1[:, j]]
            else: B *= m[:, C2[:, j - H1]]
        p = ((A * (cnt / (n * trees))[:, None]).T @ B).ravel(); p /= p.sum()
        if r < rounds - 1: S = CELLS[rng.choice(D, n, p=p)]
    return p
GENERATORS = dict(saturated=saturated, cart=cart, logit=logit, chowliu=chowliu, arf=arf)
