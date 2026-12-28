"""Separate check. Nothing is imported from 04_Code except in the known-answer tests of lib.py at the end.
Reads the raw files again, computes the quantile by interpolation, the standard error by stratified jackknife, and grows its own trees.
Usage: verify.py RAWDIR"""
import sys, os, json, numpy as np, pandas as pd
raw = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__)); res = f"{here}/../05_Results"; V = {}; rng = np.random.default_rng(99)
def rd(f): return pd.read_sas(f"{raw}/{f}.XPT").set_index("SEQN")
def people(c):
    d = rd("DEMO_" + c); d = d[(d.RIDAGEYR >= 20) & (d.RIDSTATR == 2)]; j = lambda f, v: rd(f"{f}_{c}").reindex(d.index)[v]
    smq = j("SMQ", ["SMQ020", "SMQ040"]); o = pd.DataFrame(index=d.index)
    o["sex"] = d.RIAGENDR; o["race"] = d.RIDRETH1; o["age"] = d.RIDAGEYR.clip(upper=80); o["edu"] = d.DMDEDUC2.replace({7: np.nan, 9: np.nan}); o["bmi"] = j("BMX", "BMXBMI")
    s = pd.Series(np.nan, index=d.index); s[smq.SMQ020 == 2] = 0; s[(smq.SMQ020 != 2) & (smq.SMQ040 <= 2)] = 1; s[(smq.SMQ020 != 2) & (smq.SMQ040 == 3)] = 0; o["smoke"] = s
    o["dm"] = j("DIQ", "DIQ010").map({1: 1, 2: 0, 3: 0}); o["sbp"] = np.round(j("BPX", ["BPXSY1", "BPXSY2", "BPXSY3"]).mean(axis=1)); o["chol"] = j("TCHOL", "LBXTC"); o["h"] = j("GHB", "LBXGH")
    o["w"], o["st"], o["psu"] = d.WTMEC2YR, d.SDMVSTRA, d.SDMVPSU; return o[(o.w > 0)].dropna()
def q90(h, age, w, q=.9):
    G = [(age >= a) & (age < b) for a, b in ((0, 40), (40, 60), (60, 200))]; v = np.zeros(len(h))
    for g, s in zip(G, (.3966, .3718, .2316)): v[g] = s * w[g] / w[g].sum()
    u = np.unique(h); edge = np.r_[u - .05, u[-1] + .05]; F = np.r_[0, np.cumsum([v[h == x].sum() for x in u])]      # linear interpolation of the cumulative curve
    k = np.searchsorted(F, q * F[-1]); return u[k - 1] - .05 + .1 * (q * F[-1] - F[k - 1]) / (F[k] - F[k - 1])
A, B = people("H"), people("J"); Q = lambda d, w=None: q90(d.h.values, d.age.values, d.w.values if w is None else w)
real = Q(B) - Q(A); saved = pd.read_csv(f"{res}/real_primary.csv.gz"); s0 = saved[saved.what == "real"].p90.iloc[0]; se0 = saved[saved.what == "design"].p90.std()
V["n"] = [len(A), len(B)]; V["real_contrast"] = dict(check=real, saved=s0, ok=bool(abs(real - s0) < 1e-6))
def jack(d):
    v = 0; full = Q(d)
    for s, g in d.groupby("st"):
        P = g.psu.unique(); n = len(P)
        for p in P: w = d.w.values.copy(); w[(d.st == s) & (d.psu == p)] = 0; w[(d.st == s) & (d.psu != p)] *= n / (n - 1); k = w > 0; v += (n - 1) / n * (Q(d[k], w[k]) - full) ** 2
    return v
se = np.sqrt(jack(A) + jack(B)); V["design_se"] = dict(jackknife=se, bootstrap=se0, ratio=se / se0, ok=bool(.7 < se / se0 < 1.4))

# ---- own regression tree (exact search, summed variance over outcome columns, minimum leaf 5)
def tree(X, Y, leaf=5):
    out = []
    def grow(i):
        n = len(i); y = Y[i]
        if n >= 2 * leaf and np.ptp(y, axis=0).max() > 0:
            best = (1e-9, None)
            for j in rng.permutation(X.shape[1]):
                x = X[i, j]; o = np.argsort(x, kind="stable"); xs = x[o]
                if xs[0] == xs[-1]: continue
                c = np.cumsum(y[o], 0); m = np.arange(1, n); T = c[-1]; g = ((c[:-1] ** 2).sum(1) / m + ((T - c[:-1]) ** 2).sum(1) / (n - m)) - (T ** 2).sum() / n
                g[xs[1:] == xs[:-1]] = -1; g[:leaf - 1] = -1; g[n - leaf:] = -1; k = g.argmax()
                if g[k] > best[0]: best = (g[k], (j, (xs[k] + xs[k + 1]) / 2))
            if best[1]: j, c = best[1]; l = X[i, j] <= c; return (j, c, grow(i[l]), grow(i[~l]))
        out.append(i); return len(out) - 1
    root = grow(np.arange(len(X))); return root, out
def drop(t, X):
    L = np.zeros(len(X), int)
    def go(t, i):
        if not isinstance(t, tuple): L[i] = t
        else: l = X[i, t[0]] <= t[1]; go(t[2], i[l]); go(t[3], i[~l])
    go(t, np.arange(len(X))); return L
VARS = ["sex", "race", "age", "edu", "bmi", "smoke", "dm", "sbp", "chol", "h"]
def design(D, cols): return np.column_stack([np.column_stack([D[c] == k for k in (1, 2, 3, 4)]).astype(float) if c == "race" else D[c].astype(float) for c in cols])
def make(D, n, cond):
    """D: dict of training columns. cond: cycle column 'per' first, n is then the wanted cycle values."""
    if cond: S = {"per": n}; cols = ["per"] + VARS; m = len(n)
    else: m = n; S = {"sex": rng.choice(D["sex"], m)}; cols = VARS
    for i in range(1, len(cols)):
        c = cols[i]; X = design(D, cols[:i]); y = D[c].astype(float); Y = (y[:, None] == np.unique(y)).astype(float) if c in ("race", "edu", "smoke", "dm") else (y - y.mean())[:, None]
        t, lv = tree(X, Y); L = drop(t, design(S, cols[:i])); S[c] = np.empty(m)
        for k in np.unique(L): r = L == k; S[c][r] = rng.choice(y[lv[k]], r.sum())
    return S
def synth_contrast(d, cond, mult=3):
    P = [d[d.per == k] for k in (0, 1)]; T = [p.sample(len(p), replace=True, weights=p.w, random_state=int(rng.integers(2**31))) for p in P]
    if cond:
        D = pd.concat(T); n = np.repeat([0., 1.], [mult * len(p) for p in P]); S = make({c: D[c].values for c in VARS + ["per"]}, n, True); E = [(S["h"][n == k], S["age"][n == k]) for k in (0, 1)]
    else:
        E = []
        for p in T: S = make({c: p[c].values for c in VARS}, mult * len(p), False); E.append((S["h"], S["age"]))
    v = [q90(h, a, np.ones(len(h))) for h, a in E]; return v[1] - v[0]
def rc(d): return Q(d[d.per == 1]) - Q(d[d.per == 0])
A["per"], B["per"] = 0., 1.; both = pd.concat([A, B]); both["w"] /= both.groupby("per").w.transform("mean")
NR = 40; R = {c: [synth_contrast(both, c, 1) - real for _ in range(NR)] for c in (False, True)}
for c, nm in ((False, "sep"), (True, "cond")):
    x = saved[saved.what == f"cart_res_{nm}"].p90.values - s0; V[f"real_distortion_{nm}"] = dict(check_mean=float(np.mean(R[c])), check_sd=float(np.std(R[c], ddof=1)), saved_mean=float(x.mean()), saved_sd=float(x.std()), ok=bool(abs(np.mean(R[c]) - x.mean()) < 3 * x.std() * np.sqrt(1 / NR + 1 / len(x))))
# known trend, own relabelling and own injection
m, u = np.array([q90(both.h.values, both.age.values, both.w.values, q) for q in (.5, .9)]); K = 100; inc = []
for b in range(K):
    lab = {}
    for (c, s), g in both.groupby(["per", "st"]):
        p = list(rng.permutation(g.psu.unique())); h = len(p) // 2 + (rng.integers(2) if len(p) % 2 else 0); lab |= {(c, s, x): float(i < h) for i, x in enumerate(p)}
    e = both.copy(); e["per"] = [lab[z] for z in zip(both.per, both.st, both.psu)]; e["w"] /= e.groupby("per").w.transform("mean")
    f = e.copy(); up = .2 * np.clip((e.h - m) / (u - m), 0, 2) * e.per; f["h"] = np.round(e.h + np.floor(up * 10 + rng.random(len(e))) / 10, 1)
    inc.append([rc(f) - rc(e)] + [synth_contrast(f, c) - synth_contrast(e, c) for c in (False, True)])
inc = np.array(inc); bs = np.array([(lambda z: z[1:] / z[0])(inc[rng.integers(K, size=K)].mean(0)) for _ in range(2000)])
for i, nm in enumerate(("sep", "cond")):
    x = pd.read_csv(f"{res}/known_cart_res_{nm}.csv.gz"); z = x.groupby(["what", "delta"]).p90.mean(); t = (z["large", .2] - z["large", 0]) / (z["real", .2] - z["real", 0]); lo, hi = np.percentile(bs[:, i], [2.5, 97.5])
    V[f"transmission_{nm}"] = dict(check=float(inc.mean(0)[i + 1] / inc.mean(0)[0]), check_interval=[lo, hi], saved=float(t), ok=bool(lo <= t <= hi))

# ---- known-answer and deliberately broken cases for lib.py
sys.path.insert(0, f"{here}/../04_Code"); import lib
x = np.repeat(np.arange(40, 60) / 10, 50); V["quantile_uniform"] = dict(check=float(lib.quant(x, np.ones(1000), .9)[0]), truth=5.75, ok=bool(abs(lib.quant(x, np.ones(1000), .9)[0] - 5.75) < 1e-9))
d = lib.pair("H", "J", raw); r = np.random.default_rng(5); base = lib.tail_shift(d, 1.); V["population_change_at_0.2"] = float(lib.truth(d, base, .2)[2])
class Resample:                       # perfect generator: must transmit everything
    def fit(s, d, cols, rng, sw=None): s.d = d[cols]; return s
    def sample(s, n, rng, t=None):
        if t is None: return {c: v.values for c, v in s.d.iloc[rng.integers(len(s.d), size=n)].items()}
        i = np.concatenate([rng.choice(np.where(s.d.t == k)[0], int((t == k).sum())) for k in (0, 1)]); return {c: v.values for c, v in s.d.iloc[i].items()}
class Blind(lib.Cart):                # broken generator: cycle labels scrambled before training; must transmit nothing
    def fit(s, d, cols, rng, sw=None): return super().fit(d.assign(t=rng.permutation(d.t.values)), cols, rng, sw)
for nm, g, want in (("perfect_generator", Resample, 1.), ("cycle_blind_generator", Blind, 0.)):
    I = []
    for b in range(25):
        e = lib.relabel(d, r); y = [lib.inject(e, base, D, r) for D in (0, .4)]; I.append([lib.contrast(y[1])[2] - lib.contrast(y[0])[2], np.subtract(*[lib.contrast(lib.synth(k, k.w, g, False, "res", r, mult=5))[2] for k in y[::-1]])])
    I = np.array(I); z = [(lambda q: q[1] / q[0])(I[r.integers(25, size=25)].mean(0)) for _ in range(1000)]; V[nm] = dict(transmission=float(I[:, 1].mean() / I[:, 0].mean()), interval=list(np.percentile(z, [2.5, 97.5])), expected=want, ok=bool(abs(I[:, 1].mean() / I[:, 0].mean() - want) < max(.1, 4 * np.std(z))))
V["all_ok"] = all(v["ok"] for v in V.values() if isinstance(v, dict))
json.dump(V, open(f"{res}/validation.json", "w"), indent=1, default=float); print(json.dumps(V, indent=1, default=float))
