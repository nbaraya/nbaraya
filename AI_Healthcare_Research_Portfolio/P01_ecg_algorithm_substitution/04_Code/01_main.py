"""P01 definitive analysis: fit on folds 1-8, thresholds on fold 9, evaluate once on fold 10."""
import json, sys, time, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd, lightgbm as lgb
from joblib import Parallel, delayed   # threads share the feature matrices; only folds 9-10 are scored
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
from common import *
NJ = 3; t0 = time.time()
def make(kind, seed=0):
    if kind == "lgbm":
        return lgb.LGBMClassifier(n_estimators=400, learning_rate=.03, num_leaves=15, min_child_samples=50, subsample=.8,
                                  subsample_freq=1, colsample_bytree=.5, random_state=seed, n_jobs=1, verbose=-1, deterministic=True, force_row_wise=True)
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(C=1.0, max_iter=3000))
logit = lambda p: np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6)))
def thr(p, y, mode="spec90"):
    return np.quantile(p[y==0], .90) if mode == "spec90" else np.quantile(p[y==1], .10)
db, Y, X = load()
f = db.strat_fold.values; TR, CA, TE = f<=8, f==9, f==10; pid = db.patient_id.values; KEEP = CA | TE; NAT = {(n,k): x[c].values for n, x in X.items() for k, c in (('F2',FEAT2),('F3',FEAT3)) if set(c) <= set(x.columns)}
def fitp(kind, cols, src, c, evals, boot=None, extra=None, seed=0):
    """Fit one model; return probabilities for each (name, algorithm matrix) in evals."""
    idx = np.where(TR)[0]
    if boot is not None:
        u = np.unique(pid[idx]); rng = np.random.default_rng(1000+boot); w = np.bincount(rng.integers(0,len(u),len(u)), minlength=len(u))
        idx = np.repeat(idx, w[np.searchsorted(u, pid[idx])])
    A, y = X[src][cols].values[idx], Y[c].values[idx]
    if extra: A, y = np.vstack([A, X[extra][cols].values[idx]]), np.r_[y, y]
    m = make(kind, seed).fit(A, y)
    out = {}
    for k, M in evals.items():
        q = np.full(len(KEEP), np.nan); q[KEEP] = m.predict_proba(M()[KEEP] if callable(M) else M[KEEP])[:,1]; out[k] = q
    return out
def qmap(src, tgt, cols):      # unpaired: target value -> source quantile, learnt on fold 9
    out = X[tgt][cols].copy()
    for j in cols:
        a, b = np.sort(X[tgt][j].values[CA]), np.sort(X[src][j].values[CA]); a, b = a[~np.isnan(a)], b[~np.isnan(b)]
        q = np.linspace(0,1,201); qa, qb = np.quantile(a,q), np.quantile(b,q)
        ua, first = np.unique(qa, return_index=True); vb = np.array([qb[qa==v].mean() for v in ua])
        v = out[j].values; out[j] = np.where(np.isnan(v), np.nan, np.interp(v, ua, vb))
    return out.values
def lmap(src, tgt, cols):      # paired linear regression, learnt on fold 9
    out = X[tgt][cols].copy()
    for j in cols:
        a, b = X[tgt][j].values, X[src][j].values; ok = CA & ~np.isnan(a) & ~np.isnan(b)
        if np.std(a[ok]) > 0: s, i = np.polyfit(a[ok], b[ok], 1); out[j] = a*s+i
    return out.values
def calib(p, y):
    m = LogisticRegression(C=1e6, max_iter=2000).fit(logit(p)[:,None], y); slope = float(m.coef_[0,0])
    import statsmodels.api as sm
    cit = sm.GLM(y, np.ones((len(y),1)), family=sm.families.Binomial(), offset=logit(p)).fit().params[0]
    return slope, float(cit)
pairs2 = [("12sl","unig"),("unig","12sl")]
jobs, keys = [], []
for kind in ("lgbm","logit"):
    for s,t in pairs2:
        ev = {"native": NAT[s,'F2'], "sub": NAT[t,'F2'], "qmap": qmap(s,t,FEAT2), "lmap": lmap(s,t,FEAT2)}
        for g, cols in GROUPS.items():
            def hyb(s=s, t=t, cols=cols): H = X[s][FEAT2].copy(); H[cols] = X[t][cols].values; return H.values
            ev["grp:"+g] = hyb
        for c in CLASSES:
            jobs.append(delayed(fitp)(kind, FEAT2, s, c, ev)); keys.append(("base",kind,s,t,c))
            jobs.append(delayed(fitp)(kind, FEAT2, s, c, {"native":NAT[s,'F2'],"sub":NAT[t,'F2']}, extra=t)); keys.append(("both",kind,s,t,c))
    for s in ("12sl","unig","ecgdeli"):
        for c in CLASSES:
            jobs.append(delayed(fitp)(kind, FEAT3, s, c, {t: NAT[t,'F3'] for t in X})); keys.append(("three",kind,s,None,c))
for s,t in pairs2:
    for c in CLASSES:
        for b in range(20):
            jobs.append(delayed(fitp)("lgbm", FEAT2, s, c, {"native": NAT[s,'F2']}, boot=b)); keys.append(("refit","lgbm",s,b,c))
P = dict(zip(keys, Parallel(n_jobs=NJ, prefer='threads')(jobs))); print("fits", len(jobs), round(time.time()-t0), "s", flush=True)
import pickle; pickle.dump({"P":P,"index":db.index.values}, open(f"{sys.argv[1]}/p01_preds.pkl","wb"))
