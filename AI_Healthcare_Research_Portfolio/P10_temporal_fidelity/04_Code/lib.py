"""Data, design-based estimation and generators for P10."""
import numpy as np, pandas as pd
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
RAW = None
STD = np.array([.3966, .3718, .2316])      # 2000 US standard population, adults 20-39, 40-59, 60+ (NCHS)
CAT = ["female", "race", "edu", "smoker", "dxdm"]
ORDER = ["female", "race", "age", "edu", "bmi", "smoker", "dxdm", "sbp", "chol", "a1c"]
CONT = [c for c in ORDER if c not in CAT]

def cycle(c, raw):
    """Adults >=20 with an examination; `ok` marks complete records. Design variables are kept for everyone."""
    d = None
    for f in ("DEMO", "GHB", "BMX", "BPX", "TCHOL", "DIQ", "SMQ"):
        t = pd.read_sas(f"{raw}/{f}_{c}.XPT", format="xport"); d = t if d is None else d.merge(t, on="SEQN", how="left", suffixes=("", "_" + f))
    d = d[(d.RIDSTATR == 2) & (d.RIDAGEYR >= 20)].reset_index(drop=True)
    sbp = d[["BPXSY1", "BPXSY2", "BPXSY3"]].mean(axis=1)
    o = pd.DataFrame(dict(female=(d.RIAGENDR == 2) * 1., race=d.RIDRETH1, age=np.minimum(d.RIDAGEYR, 80), edu=d.DMDEDUC2.where(d.DMDEDUC2 <= 5),
        bmi=d.BMXBMI, smoker=np.where(d.SMQ020 == 2, 0., np.where(d.SMQ040.isin([1, 2]), 1., np.where(d.SMQ040 == 3, 0., np.nan))),
        dxdm=np.where(d.DIQ010 == 1, 1., np.where(d.DIQ010.isin([2, 3]), 0., np.nan)), sbp=sbp.round(), chol=d.LBXTC, a1c=d.LBXGH.round(1),
        w=d.WTMEC2YR, strat=d.SDMVSTRA, psu=d.SDMVPSU))
    o["ok"] = o[ORDER].notna().all(axis=1) & (o.w > 0); o["cyc"] = c
    return o

def pair(c1, c2, raw):
    d = pd.concat([cycle(c1, raw), cycle(c2, raw)]); d["t"] = (d.cyc == c2) * 1.
    d = d[d.ok].reset_index(drop=True); d["w"] = d.w / d.groupby("t").w.transform("mean")
    return d

def agegrp(a): return np.digitize(a, [40, 60])
def stdw(age, w):
    g = agegrp(age); s = np.bincount(g, w, 3); return w * (STD / s)[g]
def quant(x, w, q):
    """Quantile of values recorded to 0.1, each spread evenly over its rounding interval (grouped-data quantile)."""
    k = np.rint(np.asarray(x) * 10).astype(int); lo = k.min(); p = np.bincount(k - lo, w); p = p / p.sum(); F = np.cumsum(p)
    q = np.atleast_1d(q); i = np.searchsorted(F, q - 1e-12); b = F[i] - p[i]
    return (i + lo - .5 + (q - b) / p[i]) / 10
QS = [.5, .75, .9, .95]
STATS = ["p50", "p75", "p90", "p95", "mean", "prev65"]
def stats(a1c, age, w):
    v = stdw(np.asarray(age), np.asarray(w, float)); a = np.asarray(a1c)
    return np.r_[quant(a, v, QS), (a * v).sum() / v.sum(), 100 * (a >= 6.45) @ v / v.sum()]
def contrast(d, w=None):
    """Later minus earlier cycle, age-standardised, for every statistic in STATS."""
    w = d["w"].values if w is None else w; a, g, t = d["a1c"].values, d["age"].values, d["t"].values == 1
    return stats(a[t], g[t], w[t]) - stats(a[~t], g[~t], w[~t])

def raowu(d, rng, B):
    """Rao-Wu rescaled bootstrap weights (n_h - 1 PSUs drawn with replacement in each stratum)."""
    h = pd.factorize(d.t.astype(int).astype(str) + "_" + d.strat.astype(int).astype(str))[0]; key = pd.factorize(pd.Series(h).astype(str) + "_" + d.psu.astype(int).astype(str))[0]
    hs = np.zeros(key.max() + 1, int); hs[key] = h; f = np.ones((B, len(hs)))
    for s in range(h.max() + 1):
        j = np.where(hs == s)[0]; n = len(j); assert n > 1
        f[:, j] = rng.multinomial(n - 1, np.ones(n) / n, B) * n / (n - 1)
    return d.w.values * f[:, key]

# ---------------------------------------------------------------- generators: fit(frame, columns) -> sample(n, rng, given)
class Cart:
    """Sequential trees: each variable given all earlier ones; draws are observed values from the leaf (minimum leaf 5)."""
    def __init__(s, order=None, leaf=5, force=(), blind=()): s.order, s.leaf, s.force, s.blind = order, leaf, force, blind
    def X(s, d, cols):
        o = []
        for c in cols:
            v = d[c]
            if c == "race": o += [(v == k) * 1. for k in (1, 2, 3, 4)]
            else: o.append(v)
        return np.column_stack(o)
    def fit(s, d, cols, rng, sw=None):
        s.cols = ([c for c in cols if c == "t"] + [c for c in (s.order or ORDER)] + [c for c in cols if c == "w"]); s.m = []
        D = {c: d[c].values for c in s.cols}; s.first = D[s.cols[0]]; s.p0 = None if sw is None else sw / sw.sum()
        for i, c in enumerate(s.cols[1:], 1):
            X = s.X(D, s.cols[:i]); y = D[c]
            if c in s.blind: X[:, 0] = 0          # this variable only: cycle withheld
            if c in s.force:           # this variable only: one tree per cycle (cycle is column 0)
                s.m.append([Cart(leaf=s.leaf).leaves(X[X[:, 0] == k], y[X[:, 0] == k], c, rng, None if sw is None else sw[X[:, 0] == k]) for k in (0, 1)]); continue
            s.m.append(s.leaves(X, y, c, rng, sw))
        return s
    def leaves(s, X, y, c, rng, sw):
            T = DecisionTreeClassifier if c in CAT else DecisionTreeRegressor
            m = T(min_samples_leaf=s.leaf, random_state=int(rng.integers(2**31))).fit(X, y, sample_weight=sw); L = m.apply(X); o = np.argsort(L, kind="stable")
            st = np.searchsorted(L[o], np.arange(m.tree_.node_count + 1)); cw = None if sw is None else np.r_[0, np.cumsum(sw[o])]
            return m, y[o], st, cw
    def sample(s, n, rng, t=None):
        S = {}
        if s.cols[0] == "t": S["t"] = np.asarray(t, float); n = len(t)
        else: S[s.cols[0]] = rng.choice(s.first, n, p=s.p0)
        for i, c in enumerate(s.cols[1:], 1):
            X = s.X(S, s.cols[:i])
            if c in s.blind: X[:, 0] = 0
            if isinstance(s.m[i - 1], list):
                S[c] = np.empty(n)
                for k in (0, 1): r = X[:, 0] == k; S[c][r] = s.draw(s.m[i - 1][k], X[r], rng)
            else: S[c] = s.draw(s.m[i - 1], X, rng)
        return S
    def draw(s, M, X, rng):
            m, y, st, cw = M; L = m.apply(X); u = rng.random(len(X))
            j = st[L] + (u * (st[L + 1] - st[L])).astype(int) if cw is None else np.searchsorted(cw, cw[st[L]] + u * (cw[st[L + 1]] - cw[st[L]]), side="right") - 1
            return y[np.minimum(j, len(y) - 1)]

class Copula:
    """Gaussian copula with empirical margins; categories enter by integer code. Cycle, when used, is one more column and is conditioned on."""
    def fit(s, d, cols, rng, sw=None):
        from scipy.stats import norm
        s.c = [c for c in cols if c != "t"]; s.has = "t" in cols; n = len(d); Z = []
        for c in s.c:
            r = np.empty(n); r[np.lexsort((rng.random(n), d[c].values))] = np.arange(1, n + 1); Z.append(norm.ppf((r - .5) / n))      # ties broken at random
        s.sorted = [np.sort(d[c].values) for c in s.c]; Z = np.column_stack(Z); s.mu = np.zeros((2, len(s.c)))
        if s.has:      # latent mean differs linearly by cycle; margins are shared, as in an ordinary copula with cycle as a column
            t = d["t"].values; s.mu = np.array([Z[t == k].mean(0) for k in (0, 1)]); Z = Z - s.mu[t.astype(int)]
        s.C = np.linalg.cholesky(np.cov(Z.T) + 1e-9 * np.eye(Z.shape[1])); return s
    def sample(s, n, rng, t=None):
        from scipy.stats import norm
        if s.has: n = len(t)
        Z = rng.standard_normal((n, len(s.c))) @ s.C.T
        if s.has: Z = Z + s.mu[np.asarray(t).astype(int)]
        U = norm.cdf(Z); S = {c: s.sorted[i][np.minimum((U[:, i] * len(s.sorted[i])).astype(int), len(s.sorted[i]) - 1)] for i, c in enumerate(s.c)}
        if s.has: S["t"] = np.asarray(t, float)
        return S

class Ctgan:
    """CTGAN or TVAE from the public `ctgan` package, default settings except epochs."""
    def __init__(s, kind, epochs=100): s.kind, s.ep = kind, epochs
    def fit(s, d, cols, rng, sw=None):
        import torch, ctgan, warnings; warnings.filterwarnings("ignore"); torch.set_num_threads(1); sd = int(rng.integers(2**31)); torch.manual_seed(sd); np.random.seed(sd % 2**32)
        kw = dict(epochs=s.ep, enable_gpu=False) if "enable_gpu" in ctgan.TVAE.__init__.__code__.co_varnames else dict(epochs=s.ep, cuda=False)
        s.m = getattr(ctgan, s.kind)(**kw); s.has = "t" in cols; s.cols = list(cols); D = pd.DataFrame({c: d[c].values for c in cols}); dc = [c for c in cols if c in CAT + ["t"]]
        for c in dc: D[c] = D[c].astype(int).astype(str)
        s.m.fit(D, dc); return s
    def sample(s, n, rng, t=None):
        if not s.has: o = s.m.sample(n)
        else:          # rejection to the requested numbers per cycle
            need = [int((np.asarray(t) == k).sum()) for k in (0, 1)]; got = [[], []]; tries = 0
            while any(sum(map(len, g)) < m for g, m in zip(got, need)):
                x = s.m.sample(sum(need)); tries += 1; assert tries < 60
                for k in (0, 1): got[k].append(x[x.t == str(k)])
            o = pd.concat([pd.concat(got[k])[:need[k]] for k in (0, 1)])
        S = {c: o[c].astype(float).values for c in s.cols}; S["a1c"] = np.clip(np.round(S["a1c"], 1), 2, 20); return S

class Arf:
    """Adversarial random forest (Watson et al. 2023), own vectorised version: a forest separates real from synthetic records, new synthetic
    records are drawn independently within the leaves that hold real records, and this repeats until out-of-bag accuracy is at most 0.5
    or 5 rounds. Within a leaf, observed values are drawn (the published method fits truncated normals to continuous variables)."""
    def __init__(s, trees=20, leaf=5, rounds=5): s.k, s.leaf, s.r = trees, leaf, rounds
    def fit(s, d, cols, rng, sw=None):
        from sklearn.ensemble import RandomForestClassifier
        s.cols = list(cols); s.R = d[s.cols].values.astype(float); n, p = s.R.shape; f = Cart().X; X = lambda A: f({c: A[:, j] for j, c in enumerate(s.cols)}, s.cols)
        F = np.column_stack([s.R[rng.permutation(n), j] for j in range(p)]); XR = X(s.R); y = np.r_[np.ones(n), np.zeros(n)]; s.rounds = 0
        for _ in range(s.r):
            m = RandomForestClassifier(s.k, min_samples_leaf=s.leaf, oob_score=True, random_state=int(rng.integers(2**31)))
            import warnings
            with warnings.catch_warnings(): warnings.simplefilter("ignore"); m.fit(np.r_[XR, X(F)], y)
            L = m.apply(XR); s.idx = []
            for k in range(s.k): o = np.argsort(L[:, k], kind="stable"); q = L[o, k]; s.idx.append((o, np.searchsorted(q, L[:, k]), np.searchsorted(q, L[:, k], side="right")))
            s.rounds += 1; F = s.draw(n, rng)
            if m.oob_score_ <= .5: break
        return s
    def draw(s, n, rng):
        out = np.empty((n, len(s.cols))); tr = rng.integers(s.k, size=n)
        for k in range(s.k):
            r = np.where(tr == k)[0]; o, lo, hi = s.idx[k]; i = rng.integers(len(s.R), size=len(r))
            for j in range(len(s.cols)): out[r, j] = s.R[o[lo[i] + (rng.random(len(r)) * (hi[i] - lo[i])).astype(int)], j]
        return out
    def sample(s, n, rng, t=None):
        if t is None: return dict(zip(s.cols, s.draw(n, rng).T))
        j = s.cols.index("t"); got = []                 # selection to the requested numbers per cycle
        for k in (0, 1):
            m, g = int((np.asarray(t) == k).sum()), []
            while sum(map(len, g)) < m: x = s.draw(2 * m, rng); g.append(x[x[:, j] == k])
            got.append(np.concatenate(g)[:m])
        return dict(zip(s.cols, np.concatenate(got).T))

GEN = dict(cart=Cart, copula=Copula, tvae=lambda: Ctgan("TVAE"), ctgan=lambda: Ctgan("CTGAN"), arf=Arf)

def synth(d, w, gen, sep, wt, rng, mult=1, keep=False):
    """One synthesis. sep: one generator per cycle, else a single generator given cycle. wt: 'ign' ignore weights; 'res' train on a sample
    drawn in proportion to the weights; 'col' synthesise the weight as a column and use it in the analysis; 'fit' weighted trees (CART only)."""
    base = ORDER + (["w"] if wt == "col" else []); t = d["t"].values; w = np.asarray(w, float); parts = []
    if wt == "res": idx = np.concatenate([rng.choice(np.where(t == k)[0], (t == k).sum(), p=w[t == k] / w[t == k].sum()) for k in (0, 1)])
    else: idx = np.where(w > 0)[0] if wt in ("fit", "col") else np.arange(len(d))
    D = d.iloc[idx]; sw = w[idx] if wt == "fit" else None
    if wt == "col": D = D.assign(w=w[idx])
    n = [int((t == k).sum()) * mult for k in (0, 1)]
    G = (lambda: Cart()) if gen == "cart" else GEN[gen] if isinstance(gen, str) else gen
    if sep:
        for k in (0, 1):
            m = (D.t == k).values; S = G().fit(D[m], base, rng, None if sw is None else sw[m]).sample(n[k], rng); S["t"] = np.full(n[k], float(k)); parts.append(S)
        S = {c: np.concatenate([p[c] for p in parts]) for c in parts[0]}
    else: S = G().fit(D, ["t"] + base, rng, sw).sample(None, rng, np.repeat([0., 1.], n))
    S["w"] = np.maximum(S["w"], 1e-9) if wt == "col" else np.ones(sum(n)); return pd.DataFrame(S)

# ---------------------------------------------------------------- known-trend experiment
def relabel(d, rng):
    """Null trend: in every stratum of both cycles the PSUs are split at random between two artificial periods."""
    k = d.t.astype(int).astype(str) + "_" + d.strat.astype(int).astype(str); lab = np.zeros(len(d))
    for i, (s, g) in enumerate(d.groupby(k)):
        u = rng.permutation(g.psu.unique()); h = len(u) // 2 + (len(u) % 2) * int(rng.integers(2)); lab[g.index[g.psu.isin(u[:h])]] = 1.
    o = d.assign(t=lab); o["w"] = o.w / o.groupby("t").w.transform("mean"); return o
def tail_shift(d, delta, mask=None):
    """Raise HbA1c in the upper half: 0 at the pooled weighted median, delta at the pooled 90th percentile, at most 2 x delta."""
    v = stdw(d.age.values, d.w.values); m, q = quant(d.a1c, v, [.5, .9]); return delta * np.clip((d.a1c.values - m) / (q - m), 0, 2)
def inject(d, base, delta, rng):
    """Add the trend to period 1; rounding to 0.1 is randomised so that small shifts survive. `base` holds the shift per unit delta."""
    a = d.a1c.values + (d.t.values == 1) * delta * base; f = np.floor(a * 10 + 1e-9); a = (f + (rng.random(len(a)) < a * 10 - f - 1e-9)) / 10; return d.assign(a1c=np.round(a, 1))
def truth(d, base, delta):
    """Contrast in the pooled file taken as the population, with exact fractional rounding."""
    v = stdw(d.age.values, d.w.values); a = d.a1c.values + delta * base; f = np.floor(a * 10 + 1e-9); r = np.clip(a * 10 - f, 0, 1)
    return stats(np.r_[f, f + 1] / 10, np.r_[d.age, d.age], np.r_[v * (1 - r), v * r]) - stats(d.a1c, d.age, d.w)
