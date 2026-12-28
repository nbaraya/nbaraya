"""Post hoc checks (Addendum 1). Usage: 05_posthoc.py run DATASET FIRST LAST WORK OUTDIR   |   05_posthoc.py analyse WORK RUNS OUTDIR RESULTS"""
import os, sys, importlib.util
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "1"
import json, glob, time, numpy as np
from scipy.stats import rankdata
from scipy.optimize import curve_fit, brentq
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from gen import *; from equiv import *
n = 500
def run(name, first, last, W, O):
    sys.argv = ["x", name, "0", "0", W, O]; s = importlib.util.spec_from_file_location("m", H + "/02_run.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); NC = m.NC
    for d in range(first, last):
        f = f"{O}/{name}_{d}.npz"
        if os.path.exists(f): continue
        t0 = time.time(); rng = np.random.default_rng([90902, dict(diabetes=1, icu=2)[name], d]); o = rng.permutation(len(m.yp)); X = m.Xp[o[:n]]; P = prep_fit(X, NC); X = prep(X, P); y = m.yp[o[:n]]; T = design(prep(m.Xt, P), NC); fo = m.folds(y, rng); DX = design(X, NC); out = {}
        fr = o[m.FRESH:m.FRESH + n]; XF, yF = prep(m.Xp[fr], P), m.yp[fr]; DF = design(XF, NC); f2 = m.folds(yF, rng)
        def aug(A, b): Z, w = Cart(A, b, NC, rng).sample(5 * len(b)); return design(Z, NC), w
        sets = {k: [] for k in ("real", "cart5w", "permw")}
        for k in list(range(5)) + [None]:
            a = np.ones(n, bool) if k is None else fo != k; D, w = aug(X[a], y[a])
            for q, (E, v) in dict(real=(D[:0], w[:0]), cart5w=(D, w), permw=(D, rng.permutation(w))).items(): sets[q].append((np.vstack([DX[a], E]), np.append(y[a], v), np.append(np.ones(a.sum()), np.full(len(v), .1)), a))
        sets["fresh2n"] = [(np.vstack([DX[a], DF[b]]), np.append(y[a], yF[b]), np.ones(a.sum() + b.sum()), (a, b)) for a, b in [(fo != k, f2 != k) for k in range(5)] + [(np.ones(n, bool),) * 2]]
        for q, S in sets.items():
            two = q == "fresh2n"; Y = np.append(y, yF) if two else y; L = np.empty((len(Y), len(LAM))); G = np.empty((len(Y), len(GBG) * len(TREES)))
            for D, v, w, a in S[:5]:
                h = np.append(~a[0], ~a[1]) if two else ~a; V = (np.vstack([DX, DF]) if two else DX)[h]; L[h] = ridge(D, v, w, LAM, [V])[0]; G[h] = np.hstack([gb(D, v, w, g, TREES, [V], d)[0] for g in GBG])
            D, v, w, _ = S[5]; i, j = recal(L, Y)[1].argmin(), recal(G, Y)[1].argmin(); A = ridge(D, v, w, LAM, [T])[0]; B = np.hstack([gb(D, v, w, g, TREES, [T], d)[0] for g in GBG]); out[q + "|lr"], out[q + "|gb"] = A[:, i], B[:, j]
            if q == "real": out.update({f"path{t}|lr": A[:, t] for t in range(A.shape[1])}); out.update({f"path{t}|gb": B[:, t] for t in range(B.shape[1])})
        np.savez(f + ".tmp.npz", K=list(out), L=np.array(list(out.values()), np.float32)); os.replace(f + ".tmp.npz", f); print(name, d, round(time.time() - t0), flush=True)
def place(L, y):
    r = rankdata(L); e = y == 1; k = e.sum(); V = np.empty(len(y)); V[e] = (r[e] - rankdata(L[e])) / (len(y) - k); V[~e] = 1 - (r[~e] - rankdata(L[~e])) / k; a = V[e].mean(); return a, V - a
def analyse(W, RUNS, O, R):
    res = {}; NB = 1000; CENS = dict(lo=[], hi=[])
    for name in ("icu", "diabetes"):
        z = np.load(f"{W}/{name}.npz"); y = z["y"][z["test"]].astype(int); rng = np.random.default_rng(90905); w = rng.multinomial(len(y), np.ones(len(y)) / len(y), size=NB).T.astype(np.float32); w1 = w * y[:, None]; w0 = w - w1; Wa = w1 / w1.sum(0) + w0 / w0.sum(0)
        def load(fs, pick):
            M, B = [], []
            for f in fs: P = [place(l.astype(float), y) for l in pick(np.load(f))]; m = np.array([p[0] for p in P]); M.append(m); B.append(m[:, None] + np.array([p[1] for p in P]) @ Wa)
            return np.array(M), np.array(B)
        fo = sorted(glob.glob(f"{RUNS}/{name}_*.npz")); fn = sorted(glob.glob(f"{O}/{name}_*.npz")); q = np.load(fo[0]); C = {l: [i for i in range(len(q["n"])) if q["m"][i] == "real" and q["learner"][i] == l and q["tune"][i] == "tuned"] for l in ("lr", "gb")}; N = q["n"][C["lr"]]
        K = list(np.load(fn[0])["K"]); ix = {k: i for i, k in enumerate(K)}
        def newpick(z): L = z["L"].astype(float); return list(L) + [(L[ix["real|lr"]] + L[ix["real|gb"]]) / 2, (L[ix["cart5w|lr"]] + L[ix["cart5w|gb"]]) / 2]
        MN, BN = load(fn, newpick); ix.update(avg=len(K), avgw=len(K) + 1); d1, d2 = rng.integers(len(fo), size=(NB, len(fo))), rng.integers(len(fn), size=(NB, len(fn)))
        res[name] = dict(new_draws=len(fn)); p5 = list(N).index(n)
        for l in ("lr", "gb"):
            MC, BC = load(fo, lambda z: z["L"][C[l]]); c = MC.mean(0); cb = np.stack([BC[d1[b], :, b].mean(0) for b in range(NB)]); path = [ix[k] for k in ix if k.startswith("path") and k.endswith(l)]; best = path[int(MN[:, path].mean(0).argmax())]
            def eq(i, j=None):                                                      # gain over real-only in the new draws, placed on the original curve
                j = ix["real|" + l] if j is None else j; g = MN[:, i].mean() - MN[:, j].mean(); gb_ = np.stack([BN[d2[b], i, b].mean() - BN[d2[b], j, b].mean() for b in range(NB)]); s, cs = nstar(N, c, c[p5] + g); v = []
                for b in range(NB): x, u = nstar(N, cb[b], cb[b, p5] + gb_[b]); v.append(-1e9 if u < 0 else 1e9 if u > 0 else x - n)
                lo, hi = np.percentile(v, [2.5, 97.5], method="nearest"); return dict(diff=float(g), diff_ci=[float(x) for x in np.percentile(gb_, [2.5, 97.5])], extra=s - n, cens=cs, ci=[float(np.clip(x, N[0] - n, N[-1] - n)) for x in (lo, hi)], ci_cens=[int(abs(x) > 1e8) for x in (lo, hi)])
            res[name][l] = dict(real=float(MN[:, ix["real|" + l]].mean()), cart5w=eq(ix["cart5w|" + l]), shuffled_w=eq(ix["permw|" + l]), fresh_cv2n=eq(ix["fresh2n|" + l]), average=eq(ix["avg"]), oracle=eq(best), oracle_index=best - path[0]); res[name][l]["cart5w_minus_average"] = {k: v for k, v in eq(ix["cart5w|" + l], ix["avg"]).items() if k.startswith("diff")}
            pw = lambda x, a, b, h: a - b * x ** -h; pr = curve_fit(pw, N, c, p0=[c[-1] + .02, 1, .5], bounds=([0, 0, .05], [1, 50, 3]), maxfev=20000)[0]; res[name][l]["power"] = dict(a=float(pr[0]), b=float(pr[1]), h=float(pr[2]), max_misfit=float(abs(pw(N, *pr) - c).max()))
            for m in ("cart5", "cart5w", "fresh1"):
                i = [i for i in range(len(q["n"])) if q["m"][i] == m and q["learner"][i] == l and q["tune"][i] == "tuned" and q["n"][i] == n][0]; t = np.mean([place(np.load(f)["L"][i].astype(float), y)[0] for f in fo]) - c[p5] + pw(n, *pr); res[name][l]["power"][m] = float(brentq(lambda x: pw(x, *pr) - t, 20, 1e7) - n) if pw(20, *pr) < t < pw(1e7, *pr) else None
        i, j = ix["avgw"], ix["avg"]; g = np.stack([BN[d2[b], i, b].mean() - BN[d2[b], j, b].mean() for b in range(NB)]); res[name]["cart5w_added_to_average"] = dict(average=float(MN[:, j].mean()), diff=float((MN[:, i] - MN[:, j]).mean()), ci=[float(x) for x in np.percentile(g, [2.5, 97.5])])
    json.dump(res, open(R + "/posthoc.json", "w"), indent=1); print(json.dumps(res, indent=1))
if sys.argv[1] == "run": run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), *sys.argv[5:7])
else: analyse(*sys.argv[2:6])
