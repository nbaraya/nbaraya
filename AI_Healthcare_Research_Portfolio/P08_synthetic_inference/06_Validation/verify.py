"""Independent verification, written without importing any project module except where a deliberately broken input is fed to the
analysis functions. Record-level data, a hand-written CART and loop-based statistics replace the exact-pmf / matrix route.
verify.py xpt_dir runs_dir results.json out.json reps"""
import sys, json, math, csv, os
import numpy as np, pandas as pd
xpt, runs, resf, outf, reps = sys.argv[1:5] + [int(sys.argv[5])]
RES = json.load(open(resf)); out = {}; checks = []
def check(name, ok, **kw): checks.append(dict(check=name, passed=bool(ok), **kw)); print("PASS" if ok else "FAIL", name, kw, flush=True)

# ---- 1. truth recomputed from person records with survey weights
rd = lambda f: pd.read_sas(f"{xpt}/{f}.XPT", format="xport", encoding="ISO-8859-1").set_index("SEQN")
D = rd("DEMO_J").join([rd(f) for f in ("GHB_J", "BMX_J", "BPX_J", "SMQ_J")], how="left").join(rd("ALB_CR_J"), how="left")
D = D[(D.RIDAGEYR >= 20)]
D["sys"] = D.filter(regex="^BPXSY[123]$").mean(axis=1); D["dia"] = D.filter(regex="^BPXDI[123]$").mean(axis=1)
D = D[D.DMDEDUC2.between(1, 5) & D.SMQ020.isin([1, 2]) & (D.WTMEC2YR > 0)].dropna(subset=["LBXGH", "BMXBMI", "sys", "dia", "URDACT"])
rec = pd.DataFrame(dict(female=(D.RIAGENDR == 2) * 1, age=np.select([D.RIDAGEYR < 35, D.RIDAGEYR < 50, D.RIDAGEYR < 65], [0, 1, 2], 3),
    race=D.RIDRETH3.replace({3: 0, 4: 1, 1: 2, 2: 2, 6: 3, 7: 3}).astype(int), edu=np.select([D.DMDEDUC2 < 3, D.DMDEDUC2 == 3], [0, 1], 2),
    bmi=np.select([D.BMXBMI < 25, D.BMXBMI < 30], [0, 1], 2), smoke=(D.SMQ040.isin([1, 2])) * 1, arm=0,
    htn=((D["sys"] >= 140) | (D.dia >= 90)) * 1, dm=(D.LBXGH >= 6.5) * 1, macro=(D.URDACT >= 300) * 1)); w = (D.WTMEC2YR / D.WTMEC2YR.sum()).values
def wrd(y, x): return np.average(y[x], weights=w[x]) - np.average(y[~x], weights=w[~x])
truth = wrd((rec.dm == 1).values, (rec.bmi == 2).values)
check("population truth, primary contrast", abs(truth - RES["primary"]["truth"]) < 1e-10, recomputed=truth, reported=RES["primary"]["truth"], persons=len(rec))
tr = wrd((rec.macro == 1).values, (rec.dm == 1).values); z0 = dict(np.load(f"{runs}/cart_1000.npz"))
A = rec.values

# ---- 2. independent end-to-end replication: hand-written CART on records, materialised synthetic people
def grow(X, y, K, leaf=5):
    """Gini CART. Returns nested tuple tree; leaves hold class probabilities."""
    c = np.bincount(y, minlength=K); n = len(y)
    if n < 2 * leaf or (c > 0).sum() == 1: return c / n
    best = (1e-9, None); g0 = n - (c**2).sum() / n
    for j in range(X.shape[1]):
        for s in range(X[:, j].max()):
            L = X[:, j] <= s; nl = L.sum()
            if nl < leaf or n - nl < leaf: continue
            cl = np.bincount(y[L], minlength=K); cr = c - cl
            gain = g0 - (nl - (cl**2).sum() / nl) - ((n - nl) - (cr**2).sum() / (n - nl))
            if gain > best[0]: best = (gain, (j, s))
    if best[1] is None: return c / n
    j, s = best[1]; L = X[:, j] <= s
    return (j, s, grow(X[L], y[L], K, leaf), grow(X[~L], y[~L], K, leaf))
def sample(tree, S, idx, out, rng):
    if isinstance(tree, tuple):
        L = S[idx, tree[0]] <= tree[1]; sample(tree[2], S, idx[L], out, rng); sample(tree[3], S, idx[~L], out, rng)
    elif len(idx): out[idx] = np.searchsorted(np.cumsum(tree)[:-1], rng.random(len(idx)), side="right")
LV = [2, 4, 4, 3, 3, 2, 2, 2, 2, 2]
def wald(S):
    a = S[S[:, 4] == 2, 8]; b = S[S[:, 4] != 2, 8]; p, q = a.mean(), b.mean()
    return p - q, p * (1 - p) / len(a) + q * (1 - q) / len(b)
rng = np.random.default_rng(987654321); n = 1000; hits = {k: 0 for k in ("naive_1", "ratio_1", "naive_100", "ratio_100", "real")}; ests = []
for _ in range(reps):
    X = A[rng.choice(len(A), n, p=w)].copy(); X[:, 6] = rng.integers(2, size=n)
    e, v = wald(X); hits["real"] += abs(e - truth) <= 1.96 * math.sqrt(v)
    S = np.empty((100 * n, 10), int); S[:, 0] = X[rng.integers(n, size=len(S)), 0]
    for j in range(1, 10):
        sample(grow(X[:, :j], X[:, j], LV[j]), S, np.arange(len(S)), S[:, j], rng)
    for r in (1, 100):
        e, v = wald(S[: r * n]); hits[f"naive_{r}"] += abs(e - truth) <= 1.96 * math.sqrt(v); hits[f"ratio_{r}"] += abs(e - truth) <= 1.96 * math.sqrt(v * (1 + r))
    ests.append(e)
for k, h in hits.items():
    m, r = (k.split("_") + ["1"])[:2]; rep = RES["primary"]["methods"][m][r]; p = h / reps; se = math.sqrt(p * (1 - p) / reps + rep["coverage"] * (1 - rep["coverage"]) / rep["replicates"])
    check(f"end-to-end replication {k}", abs(p - rep["coverage"]) < 3 * se, independent=p, reported=rep["coverage"], z=round((p - rep["coverage"]) / se, 2), reps=reps)
rep = RES["primary"]["methods"]["ratio"]["100"]; b = np.mean(ests) - truth; sb = np.std(ests) / math.sqrt(reps)
check("end-to-end replication bias, r=100", abs(b - rep["bias"]) < 3 * math.hypot(sb, rep["sd"] / math.sqrt(rep["replicates"])), independent=b, reported=rep["bias"])

# ---- 3. saved replicate summaries re-scored with plain loops
names = [r["contrast"] for r in csv.DictReader(open(os.path.dirname(resf) + "/coverage_by_contrast.csv"))][:50]
kp = names.index("dm|obese"); panel = [i for i, r in enumerate(names) if "@" not in r and not r.startswith("macro") and not r.endswith("|arm")]
assert len(panel) == 22
worst = 0
for g in ("cart", "logit", "chowliu", "arf"):
    z = dict(np.load(f"{runs}/{g}_1000.npz")); th = z["truth"]; R = [1, 5, 10, 100, 1000]; tab = {}
    for rr in range(len(z["syn_e"])):
        gp = [((z["gen_e"][rr, k] - z["real_e"][rr, k])**2 / (z["real_v"][rr, k] / 1000)) if z["real_v"][rr, k] > 0 else None for k in panel] if rr < 1000 else None
        if rr >= 1000 and g != "cart": break
        if gp is None: gp = [((z["gen_e"][rr, k] - z["real_e"][rr, k])**2 / (z["real_v"][rr, k] / 1000)) for k in panel]
        use = [x for x, k in zip(gp, panel) if k != kp and x is not None and math.isfinite(x)]; d2 = sum(use) / len(use)
        for i, r in enumerate(R):
            err = abs(z["syn_e"][rr, i, kp] - th[kp]); V = z["syn_v"][rr, i, kp]
            for m, var in (("naive", V / (r * 1000)), ("ratio", V / (r * 1000) + V / 1000), ("label", V / (r * 1000) + V * (1 + d2) / 1000)):
                tab.setdefault((m, r), []).append(err <= 1.96 * math.sqrt(var))
    for (m, r), x in tab.items():
        src = RES["primary"]["methods"][m][str(r)]["coverage"] if g == "cart" else RES["all_generators_primary_contrast_r1000"][g]["1000"][m]["coverage"] if r == 1000 else None
        if src is not None: worst = max(worst, abs(sum(x) / len(x) - src))
check("loop re-scoring of primary-contrast coverage, 4 generators", worst < 1e-9, max_abs_difference=worst)

# ---- 4. known answers
Phi = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))
s = RES["all_generators_primary_contrast_r1000"]["saturated"]
for n_ in ("500", "1000", "5000"):
    k = s[n_]; exp = 2 * Phi(1.96 / math.sqrt(1001)) - 1
    check(f"saturated generator n={n_}: naive coverage equals theory at r=1000", abs(k["naive"]["coverage"] - exp) < 3 * math.sqrt(exp * (1 - exp) / 1000), theory=exp, observed=k["naive"]["coverage"])
    check(f"saturated generator n={n_}: ratio correction nominal", abs(k["ratio"]["coverage"] - .95) < 3 * math.sqrt(.95 * .05 / 1000) + .005, observed=k["ratio"]["coverage"])
z = dict(np.load(f"{runs}/saturated_1000.npz")); check("saturated generator reproduces the real estimate exactly (label = 0)", np.nanmax(abs(z["gen_e"] - z["real_e"])) < 1e-6)
z = dict(np.load(f"{runs}/cart_1000.npz")); e = z["syn_e"][:, 4, kp] - th[kp]
lhs = (e**2).mean(); rhs = z["gen_e"][:, kp].var() + (z["gen_e"][:, kp].mean() - th[kp])**2 + (z["syn_v"][:, 4, kp] / 1e6).mean()
check("MSE = generator variance + bias^2 + synthesis noise (CART, r=1000)", abs(lhs / rhs - 1) < .02, ratio=lhs / rhs)

# ---- 5. deliberately broken inputs must be detected
b = th[kp] * .5; ge = z["real_e"][:, kp] * .5; V = z["real_v"][:, kp]; cov = (abs(ge - th[kp]) <= 1.96 * np.sqrt(V / 1000)).mean()
check("broken: generator halves every association -> ratio correction must fail", cov < .7, coverage=cov)
gz = (.5 * z["real_e"][:, panel] - z["real_e"][:, panel])**2 / (z["real_v"][:, panel] / 1000); check("broken: same generator -> label must exceed 0.25", np.nanmean(gz) > .25, d2=float(np.nanmean(gz)))
sz = dict(np.load(f"{runs}/saturated_1000.npz")); e = abs(sz["syn_e"][:, 3, kp] - th[kp]); v = sz["syn_v"][:, 3, kp] / 1e5
c4 = (e <= 1.96 * np.sqrt(v * (1 + 100 / 4))).mean(); check("broken: analyst told n is 4x too large -> undercoverage", c4 < .75, coverage=c4)
c0 = (abs(sz["syn_e"][:, 3, kp] - 0) <= 1.96 * np.sqrt(v * 101)).mean(); check("broken: wrong truth (0) -> coverage collapses", c0 < .3, coverage=c0)
json.dump(dict(all_passed=all(c["passed"] for c in checks), passed=sum(c["passed"] for c in checks), total=len(checks), checks=checks), open(outf, "w"), indent=1, default=float)
