"""Metrics, learning curves, real-patient equivalents, two-way bootstrap. Usage: 03_analyse.py WORK RUNS RESULTS"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import json, glob, numpy as np, pandas as pd
from scipy.stats import rankdata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from equiv import *
W, RUNS, R = sys.argv[1:4]; NB = 1000; SYN = ["copula5", "cart1", "cart5", "cart5last", "cartbal", "smote", "smotep"]
def metrics(L, y, s):
    r = rankdata(L); k = y.sum(); n0 = len(y) - k; e = y == 1; V = np.empty(len(y)); V[e] = (r[e] - rankdata(L[e])) / n0; V[~e] = 1 - (r[~e] - rankdata(L[~e])) / k; a = V[e].mean(); V -= a
    ll = np.logaddexp(0, L) - y * L; Lc = L + (0 if np.isnan(s) else s); lc = np.logaddexp(0, Lc) - y * Lc; p = 1 / (1 + np.exp(-L)); pc = 1 / (1 + np.exp(-Lc))
    t = np.sort(L[e])[::-1][int(np.ceil(.8 * k)) - 1]; ppv = e[L >= t].mean()
    z = (L - L.mean()) / max(L.std(), 1e-9); b = np.zeros(2)
    if L.std() > 1e-6:
        for _ in range(25):
            m = 1 / (1 + np.exp(-(b[0] + b[1] * z))); v = m * (1 - m); g = np.array([(y - m).sum(), ((y - m) * z).sum()]); H = np.array([[v.sum(), (v * z).sum()], [(v * z).sum(), (v * z * z).sum()]]); d = np.linalg.solve(H, g); b += d
            if abs(d).max() < 1e-8: break
    return dict(auc=a, logloss=ll.mean(), logloss_c=lc.mean(), ppv80=ppv, slope=b[1] / L.std() if L.std() > 1e-6 else np.nan, mean_pred=p.mean(), mean_pred_c=pc.mean(), brier_c=((pc - y)**2).mean()), V.astype(np.float32), lc.astype(np.float32)
res = {}; ALL, EQ, CU = [], [], []
for name in ("icu", "diabetes"):
    z = np.load(f"{W}/{name}.npz"); y = z["y"][z["test"]].astype(int); fs = sorted(glob.glob(f"{RUNS}/{name}_*.npz")); D = len(fs); rng = np.random.default_rng(90903)
    w = rng.multinomial(len(y), np.ones(len(y)) / len(y), size=NB).T.astype(np.float32); w1 = w * y[:, None]; w0 = w - w1; Wa = w1 / w1.sum(0) + w0 / w0.sum(0); Wl = w / len(y); dr = rng.integers(D, size=(NB, D))
    key, bA, bL, T = None, [], [], []
    for d, f in enumerate(fs):
        q = np.load(f); K = list(zip(q["n"].tolist(), q["m"].tolist(), q["learner"].tolist(), q["tune"].tolist())); assert key in (None, K); key = K; V, LC = [], []
        for i, k in enumerate(K): m, v, l = metrics(q["L"][i].astype(float), y, q["shift"][i]); T.append(dict(dataset=name, draw=int(f[-7:-4]), n=k[0], method=k[1], learner=k[2], tune=k[3], cfg=int(q["cfg"][i]), cv=q["cv"][i], **m)); V.append(v); LC.append(l)
        a = np.array([t["auc"] for t in T[-len(K):]]); bA.append((a[:, None] + np.array(V) @ Wa).astype(np.float32)); bL.append(np.array(LC) @ Wl)
    T = pd.DataFrame(T); ALL.append(T); ix = {k: i for i, k in enumerate(key)}; P = dict(auc=(T.auc.values.reshape(D, -1), np.array(bA), 1), logloss_c=(T.logloss_c.values.reshape(D, -1), np.array(bL), -1))
    pick = lambda A, k: A[:, ix[k]]
    for met, (M, Bt, sg) in P.items():
        both = np.stack([Bt[dr[b], :, b].mean(0) for b in range(NB)]); drw = np.stack([M[dr[b]].mean(0) for b in range(NB)]); mean = M.mean(0)
        for lr in ("lr", "gb"):
            for ref in ("tuned", "default"):
                if met == "logloss_c" and ref == "default": continue                    # raw default models have no cross-validated shift
                N = sorted(k[0] for k in key if k[1:] == ("real", lr, ref)); c = [ix[n, "real", lr, ref] for n in N]; pooled = nodes(N, sg * mean[c])[2]
                for n, i in zip(N, c): CU.append(dict(dataset=name, metric=met, learner=lr, tune=ref, n=n, mean=mean[i], sd_draws=M[:, i].std(ddof=1), lo=np.percentile(both[:, i], 2.5), hi=np.percentile(both[:, i], 97.5), pooled_points=pooled))
                for k, i in ix.items():
                    n, m, l, tn = k
                    if l != lr or (m == "real" and tn == ref) or n not in (200, 500, 1000, 2000) or (tn == "default" and met == "logloss_c"): continue
                    s, cs = nstar(N, sg * mean[c], sg * mean[i]); bt = {}
                    for nm, S in (("two", both), ("draws", drw)): v = [nstar(N, sg * r[c], sg * r[i]) for r in S]; bt[nm] = np.array([-np.inf if u < 0 else np.inf if u > 0 else x - n for x, u in v])
                    row = dict(dataset=name, metric=met, learner=lr, reference=ref, tune=tn, n=n, method=m, value=mean[i], diff=mean[i] - mean[ix[n, "real", lr, ref]], extra=s - n, cens=cs)
                    dv = both[:, i] - both[:, ix[n, "real", lr, ref]]; row.update(diff_lo=np.percentile(dv, 2.5), diff_hi=np.percentile(dv, 97.5)); lo_b, hi_b = N[0] - n, N[-1] - n
                    for nm, a, b in (("two", 2.5, 97.5), ("two", .625, 99.375), ("draws", 2.5, 97.5)):
                        t = f"{nm}{'' if a == 2.5 else '_bonf'}"; u = np.percentile(bt[nm], [a, b], method="nearest"); row[f"{t}_lo"], row[f"{t}_hi"] = np.clip(u, lo_b, hi_b); row[f"{t}_lo_c"], row[f"{t}_hi_c"] = [int(np.sign(x)) if np.isinf(x) else 0 for x in u]
                    row["p_le0"] = float((bt["two"] <= 0).mean()); EQ.append(row)
    res.setdefault("draws", {})[name] = D
    # choosing the best synthetic arm on the test set, per draw, compared with an honest choice by cross-validation
    t = T[(T.tune == "tuned")]; res.setdefault("selection", {})[name] = {}
    for lr in ("lr", "gb"):
        for n in (200, 500, 1000, 2000):
            u = t[(t.learner == lr) & (t.n == n)].set_index(["draw", "method"]); a = u.auc.unstack(); cv = u.cv.unstack(); r = a["real"].values; best = a[SYN].max(axis=1).values; hon = a[["real"] + SYN].values[np.arange(D), cv[["real"] + SYN].values.argmin(1)]
            o = {}
            for nm, x in (("best_on_test", best - r), ("chosen_by_cv", hon - r)): bs = x[dr].mean(1); o[nm] = dict(diff=float(x.mean()), ci=[float(v) for v in np.percentile(bs, [2.5, 97.5])], positive=float((x > 0).mean()))
            res["selection"][name][f"{lr}_{n}"] = o
T = pd.concat(ALL); E = pd.DataFrame(EQ); C = pd.DataFrame(CU); T.round(6).to_csv(f"{R}/per_draw.csv.gz", index=False); E.to_csv(f"{R}/equivalence.csv", index=False); C.to_csv(f"{R}/curves.csv", index=False)
g = T.groupby(["dataset", "learner", "tune", "n", "method"]); S = g[["auc", "logloss", "logloss_c", "ppv80", "slope", "mean_pred", "mean_pred_c", "brier_c"]].mean(); S["slope_median"] = g.slope.median(); S["auc_sd"] = g.auc.std(); S.reset_index().to_csv(f"{R}/performance.csv", index=False)
def cell(**k): d = E; [d := d[d[a] == b] for a, b in k.items()]; assert len(d) == 1, k; return {a: (b.item() if hasattr(b, "item") else b) for a, b in d.iloc[0].items()}
res["primary"] = {f"{d}_{l}": cell(dataset=d, metric="auc", learner=l, reference="tuned", tune="tuned", n=500, method="cart5") for d in ("icu", "diabetes") for l in ("lr", "gb")}
def verdict(c): return "worth real patients" if c["two_lo"] > 0 else "costs real patients" if c["two_hi"] < 0 else "no useful gain (upper limit below 100)" if c["two_hi"] < 100 and not c["two_hi_c"] else "inconclusive"
for c in res["primary"].values(): c["verdict"] = verdict(c)
json.dump(res, open(f"{R}/results.json", "w"), indent=1); pd.set_option("display.width", 250); print(json.dumps(res["primary"], indent=1)[:200]); print(E[(E.n == 500) & (E.metric == "auc")][["dataset", "learner", "reference", "tune", "method", "diff", "extra", "cens", "two_lo", "two_hi", "two_lo_c", "two_hi_c"]].round(3).to_string())
