"""Turn the saved replicates into the reported estimates: 05_Results/real.csv, known.csv, summary.json, diagnostics.csv."""
import os, glob, json, numpy as np, pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../05_Results"); STATS = ["p50", "p75", "p90", "p95", "mean", "prev65"]; rng = np.random.default_rng(20261228)
rd = lambda f: pd.read_csv(f"{R}/{f}.csv.gz"); ci = lambda x: np.percentile(x, [2.5, 97.5])
rows = []
for pair in ("primary", "early", "late", "assay"):
    d = rd(f"real_{pair}")
    if pair == "primary": d = pd.concat([d] + [pd.read_csv(f) for f in sorted(glob.glob(f"{R}/deep_*.csv.gz"))] + [rd("posthoc")])
    for s in STATS:
        real = d.loc[d.what == "real", s].iloc[0]; se = d.loc[d.what == "design", s].std()
        rows.append(dict(pair=pair, cell="real", stat=s, n=1, real=real, se=se, lo=real - 2.042 * se, hi=real + 2.042 * se, mean_syn=real, unweighted=d.loc[d.what == "real_unw", s].iloc[0], unweighted_shift=d.loc[d.what == "real_unw", s].iloc[0] - real))
        for c, g in d.groupby("what"):
            if c in ("real", "real_unw", "design"): continue
            x = g[s].values - real; B = x[rng.integers(len(x), size=(2000, len(x)))]; f = lambda z: np.sqrt((z ** 2).mean(-1)); q = dict(bias=x.mean(), bias_lo=ci(B.mean(1))[0], bias_hi=ci(B.mean(1))[1], sd=x.std(ddof=1), rms=f(x), ratio=f(x) / se, ratio_lo=ci(f(B))[0] / se, ratio_hi=ci(f(B))[1] / se)
            rows.append(dict(pair=pair, cell=c, stat=s, n=len(x), real=real, se=se, mean_syn=x.mean() + real, **q, bias_se=x.mean() / se, wrong_sign=float(np.mean(np.sign(g[s]) != np.sign(real)))))
pd.DataFrame(rows).to_csv(f"{R}/real.csv", index=False, float_format="%.6g"); T = json.load(open(f"{R}/truth.json"))["truth"]
k = []; keep = {}
for f in sorted(glob.glob(f"{R}/known_*.csv.gz")):
    c = os.path.basename(f)[6:-7]; d = pd.read_csv(f)
    for s in STATS:
        w = d.pivot_table(index="rep", columns=["what", "delta"], values=s); n = len(w); I = np.random.default_rng(20261228).integers(n, size=(20000, n))
        for D in (0., .1, .2, .4):
            tr = T[str(D) if D else "0"][s]; e = {q: w[q, D].values - tr for q in ("real", "release", "large")}
            o = dict(cell=c, stat=s, delta=D, n=n, truth=tr, real=w["real", D].mean(), syn=w["large", D].mean(), **{f"rmse_{q}": np.sqrt((v ** 2).mean()) for q, v in e.items()}, sd_real=w["real", D].std(), sd_syn=w["large", D].std())
            r = np.sqrt((e["release"][I] ** 2).mean(1) / (e["real"][I] ** 2).mean(1)); o |= dict(rmse_ratio=o["rmse_release"] / o["rmse_real"], rmse_ratio_lo=ci(r)[0], rmse_ratio_hi=ci(r)[1])
            if D and T["0.2"][s] > .02:
                a, b = (w["large", D] - w["large", 0.]).values, (w["real", D] - w["real", 0.]).values; t = a[I].mean(1) / b[I].mean(1); o |= dict(trans=a.mean() / b.mean(), trans_lo=ci(t)[0], trans_hi=ci(t)[1]); keep[c, s, D] = (a, b)
            k.append(o)
pd.DataFrame(k).to_csv(f"{R}/known.csv", index=False, float_format="%.6g")
S = {}; d = rd("boot"); w = {c: g.set_index("rep").p90 for c, g in d.groupby("what")}; real = [r for r in rows if r["pair"] == "primary" and r["cell"] == "real" and r["stat"] == "p90"][0]["real"]
for c in ("cart_res_sep", "cart_res_cond"):
    x, y = w["real"].values, w[c].values; I = rng.integers(len(x), size=(2000, len(x))); sl = lambda a, b: ((a - a.mean(-1, keepdims=True)) * (b - b.mean(-1, keepdims=True))).sum(-1) / ((a - a.mean(-1, keepdims=True)) ** 2).sum(-1); z = y - x
    S[f"boot_{c}"] = dict(slope=float(sl(x, y)), slope_ci=ci(sl(x[I], y[I])).tolist(), distortion=float(z.mean()), distortion_ci=ci(z).tolist(), sd_real=float(x.std()), sd_syn=float(y.std()))
def diff(a, b, s, D):
    A, B = keep[a, s, D], keep[b, s, D]; n = min(len(A[0]), len(B[0])); I = np.random.default_rng(20261228).integers(n, size=(20000, n)); f = lambda i: A[0][i].mean(-1) / A[1][i].mean(-1) - B[0][i].mean(-1) / B[1][i].mean(-1); return dict(diff=float(f(np.arange(n))), ci=ci(f(I)).tolist())
S["cond_minus_sep"] = {g: {str(D): diff(f"{g}_res_cond", f"{g}_res_sep", "p90", D) for D in (.1, .2, .4)} for g in ("cart", "arf", "copula")}
S["fix_minus_cond"] = {str(D): diff("cartout_res_cond", "cart_res_cond", "p90", D) for D in (.1, .2, .4)}
g = rd("diag"); M = ["ks_mean", "ks_max", "ks_a1c", "ks_a1c_within", "corr_mean", "corr_cycle_a1c", "auc"]; g["trend_ratio"] = g.syn / g.real; o = []
for c, x in g.groupby("what"): o.append(dict(cell=c, n=len(x), **{m: x[m].mean() for m in M}, syn=x.syn.mean(), real=x.real.mean()))
for a in ("cart", "arf", "copula"):
    x, y = (g[g.what == f"{a}_res_{z}"].set_index("rep") for z in ("cond", "sep"))
    for m in M + ["syn"]: v = (x[m] - y[m]).values; q = ci(v[rng.integers(len(v), size=(2000, len(v)))].mean(1)); S.setdefault("diag_diff", {}).setdefault(a, {})[m] = dict(diff=float(v.mean()), ci=q.tolist())
c = rd("carried"); Q = pd.DataFrame(rows); Q = Q[Q.cell == "real"].set_index(["pair", "stat"]).real
S["carried"] = {q: {s: dict(change=float(g[s].mean()), ci=ci(g[s].values[rng.integers(len(g), size=(2000, len(g)))].mean(1)).tolist(), real=float(Q[q, s]), share=float(g[s].mean() / Q[q, s])) for s in STATS} for q, g in c.groupby("what")}
K = pd.DataFrame(rows); K = K[(K.stat == "p90")]; S["unweighted_shift_se"] = {r.pair: float(r.unweighted_shift / r.se) for r in K[K.cell == "real"].itertuples()}
H = json.load(open(f"{R}/flow.json")); S["complete_vs_all"] = float((H["J"]["allA1c"]["p90"] - H["H"]["allA1c"]["p90"]))
pd.DataFrame(o).to_csv(f"{R}/diagnostics.csv", index=False, float_format="%.6g"); json.dump(S, open(f"{R}/summary.json", "w"), indent=1)
