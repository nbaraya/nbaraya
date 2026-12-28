"""One output file per random draw. Usage: 02_run.py DATASET FIRST_DRAW LAST_DRAW WORK OUTDIR   (finished draws are skipped, so it can be restarted)
A draw is one random order of the real pool. The first n patients are the real training set of size n, for the learning curve and for every augmentation method."""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
import json, time, numpy as np
from scipy.stats import rankdata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from gen import *
NAME, A, B, W, O = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
CURVE = [150, 200, 300, 500, 700, 1000, 1400, 2000, 2800, 4000, 5000] + ([8000, 14000] if NAME == "diabetes" else [])
BUDGET = [200, 500, 1000, 2000]; RATIO = 5; K = 5
EXT = dict(diabetes=(14000, 24000), icu=(5000, 8000))[NAME]                         # rows of the draw used only by the positive control generator
FRESH = dict(diabetes=24000, icu=5000)[NAME]                                        # first of n further real rows for the known-answer arm
z = np.load(f"{W}/{NAME}.npz"); X0, Y0, te, NC = z["X"], z["y"].astype(int), z["test"], z["ncat"]; Xt, yt = X0[te], Y0[te]; Xp, yp = X0[~te], Y0[~te]
if os.environ.get("PILOT"): q = np.random.default_rng(5).permutation(len(yp)); h = int(.15 * len(yp)); Xt, yt, Xp, yp = Xp[q[:h]], yp[q[:h]], Xp[q[h:]], yp[q[h:]]; EXT = tuple(min(e, len(yp)) for e in EXT)   # feasibility only: test patients taken from the pool
def auc(y, s): r = rankdata(s); k = y.sum(); return (r[y == 1].sum() - k * (k + 1) / 2) / (k * (len(y) - k))
def folds(y, rng):
    f = np.empty(len(y), int)
    for c in (0, 1): i = rng.permutation(np.where(y == c)[0]); f[i] = np.arange(len(i)) % K
    return f
def bal(y): return np.where(y == 1, len(y) / 2 / max(y.sum(), 1), len(y) / 2 / max((1 - y).sum(), 1))
def make(X, y, rng, aug, E, R):
    """Extra rows and weights for each method, from real rows X, y only (E: external generator, R: further real rows)."""
    n = len(y); d = {"real": (X[:0], y[:0], None)}
    if not aug: return d
    c = Cart(X, y, NC, rng); g = Copula(X, y, NC, rng); S5 = c.sample(RATIO * n); i = rng.integers(n, size=RATIO * n); need = max(int((y == 0).sum() - (y == 1).sum()), 0)
    d.update(duplicate=(X[i], y[i], None), weight=(X[:0], y[:0], "bal"), smote=(*smote(X, y, NC, rng), None), smotep=(*smote(X, y, NC, rng, mode=False), None), cart1=(S5[0][:n], S5[1][:n], None), cart5=(*S5, None), cart5w=(*S5, .1),
             cartbal=(*c.sample(need, np.ones(need, int)), None), copula5=(*g.sample(RATIO * n), None), cart5last=(*Cart(X, y, NC, rng, y_first=False).sample(RATIO * n), None), permuted5=(S5[0], rng.permutation(S5[1]), None), external5=(*E.sample(RATIO * n), None), fresh1=(R[0][:n], R[1][:n], None))
    return d
def wts(y, e): return bal(y) if e[2] == "bal" else np.concatenate([np.ones(len(y)), np.full(len(e[1]), 1. if e[2] is None else e[2])])
def run(draw):
    f = f"{O}/{NAME}_{draw:03d}.npz"
    if os.path.exists(f): return
    t0 = time.time(); rng = np.random.default_rng([90902, dict(diabetes=1, icu=2)[NAME], draw]); o = rng.permutation(len(yp)); rows, logits = [], []
    for n in sorted(set(CURVE + BUDGET)):
        i = o[:n]; P = prep_fit(Xp[i], NC); X, y = prep(Xp[i], P), yp[i]; T = prep(Xt, P); DT = design(T, NC); aug = n in BUDGET; E = R = None; fo = folds(y, rng)
        if aug:
            e = o[EXT[0]:EXT[1]]; E = Cart(prep(Xp[e], P), yp[e], NC, rng); e = o[FRESH:FRESH + n]; R = (prep(Xp[e], P), yp[e])
        full = make(X, y, rng, aug, E, R); parts = []
        for k in range(K): a = fo != k; parts.append((a, make(X[a], y[a], rng, aug, E, None if R is None else (R[0][:a.sum()], R[1][:a.sum()]))))
        DX = design(X, NC); memo = {}
        for m, ex in full.items():
            oof = {"lr": np.empty((n, len(LAM))), "gb": np.empty((n, len(GBG) * len(TREES)))}
            for k, (a, dd) in enumerate(parts):
                q = dd[m]; D = np.vstack([DX[a], design(q[0], NC)]); yy = np.concatenate([y[a], q[1]]); w = wts(y[a], q)
                oof["lr"][~a] = ridge(D, yy, w, LAM, [DX[~a]])[0]; oof["gb"][~a] = np.hstack([gb(D, yy, w, g, TREES, [DX[~a]], draw)[0] for g in GBG])
            D = np.vstack([DX, design(ex[0], NC)]); yy = np.concatenate([y, ex[1]]); w = wts(y, ex)
            for lr in ("lr", "gb"):
                sh, ll = recal(oof[lr], y); b = int(ll.argmin())
                if lr == "lr": L = ridge(D, yy, w, LAM[:b + 1], [DT])[0][:, -1]
                else: L = gb(D, yy, w, GBG[b // len(TREES)], TREES[b % len(TREES)][None], [DT], draw)[0][:, 0]
                u = (ridge(D, yy, w, [1e-6], [DT]) if lr == "lr" else gb(D, yy, w, {}, [100], [DT], draw, default=True))[0][:, 0]
                memo[m, lr] = (ll[b], L, sh[b], b); rows.append((n, m, lr, "tuned", b, sh[b], ll[b])); logits.append(L); rows.append((n, m, lr, "default", -1, np.nan, np.nan)); logits.append(u)
        if aug:                                                                    # synthetic weight chosen among 0, 0.1 and 1 by the same cross-validation
            for lr in ("lr", "gb"): v = min((memo[m, lr] for m in ("real", "cart5w", "cart5")), key=lambda r: r[0]); w_ = [m for m in ("real", "cart5w", "cart5") if memo[m, lr][1] is v[1]][0]; rows.append((n, "cartcv", lr, "tuned", dict(real=0, cart5w=1, cart5=2)[w_], v[2], v[0])); logits.append(v[1])
    np.savez(f + ".tmp.npz", L=np.array(logits, np.float32), n=[r[0] for r in rows], m=[r[1] for r in rows], learner=[r[2] for r in rows], tune=[r[3] for r in rows], cfg=[r[4] for r in rows], shift=[r[5] for r in rows], cv=[r[6] for r in rows], sec=time.time() - t0); os.replace(f + ".tmp.npz", f); print(NAME, draw, round(time.time() - t0), flush=True)
if __name__ == "__main__":
    for d in range(A, B): run(d)
