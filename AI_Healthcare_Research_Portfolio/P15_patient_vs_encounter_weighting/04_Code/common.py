"""Data preparation, training weights, models, flagging policies and scoring shared by the analysis scripts."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "1")
import numpy as np, pandas as pd
from scipy.special import expit, logsumexp
from scipy.optimize import minimize
NO_FOLLOWUP = [11, 13, 14, 19, 20, 21]      # died, or discharged to hospice
HISTORY = ["number_inpatient", "number_emergency", "number_outpatient"]   # counts in the year before the encounter
ARMS = ["encounter", "equal", "cap2", "one_random", "random_intercept", "first", "positive_once"]
STRATA = [(1, 1), (2, 2), (3, 4), (5, 99)]
def load(work): return pd.read_csv(f"{work}/raw/diabetic_data.csv", na_values="?", keep_default_na=False, low_memory=False)
def icd(v):
    """Nine diagnosis groups of Strack et al. 2014, plus missing."""
    if not isinstance(v, str): return "missing"
    if v[0] in "EV": return "other"
    x = float(v)
    if int(x) == 250: return "diabetes"
    for lo, hi, g in [(390, 459, "circ"), (785, 785, "circ"), (460, 519, "resp"), (786, 786, "resp"), (520, 579, "digest"), (787, 787, "digest"), (800, 999, "injury"), (710, 739, "musc"), (580, 629, "genito"), (788, 788, "genito"), (140, 239, "neoplasm")]:
        if lo <= int(x) <= hi: return g
    return "other"
def prepare(d, exclude=True):
    """Returns meta (pid, eid, y, n, k) and a numeric design matrix. n and k (total and order of encounters) are never put in the matrix."""
    if exclude: d = d[~d.discharge_disposition_id.isin(NO_FOLLOWUP)]
    d = d.sort_values(["patient_nbr", "encounter_id"]).reset_index(drop=True); X = {}
    for c in ["time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications", "number_diagnoses"]: X[c] = d[c].astype(float)
    for c in HISTORY: X[c] = np.log1p(d[c].astype(float)); X[c+"_any"] = (d[c] > 0).astype(float)
    a = d.age.str.extract(r"\[(\d+)")[0].astype(float)/10; X["age"] = a; X["age2"] = (a-6)**2; X["female"] = (d.gender == "Female").astype(float)
    def dummies(name, s, minimum=300):
        s = s.astype(str); vc = s.value_counts(); s = s.where(s.map(vc) >= minimum, "rare")
        for v in sorted(s.unique())[1:]: X[f"{name}={v}"] = (s == v).astype(float)
    dummies("race", d.race.fillna("missing")); dummies("admtype", d.admission_type_id); dummies("source", d.admission_source_id); dummies("disp", d.discharge_disposition_id); dummies("spec", d.medical_specialty.fillna("missing"), 700)
    for c in ["diag_1", "diag_2", "diag_3"]: dummies(c, d[c].map(icd))
    for c in ["A1Cresult", "max_glu_serum", "insulin", "metformin", "change", "diabetesMed"]: dummies(c, d[c])
    for c in ["glipizide", "glyburide", "pioglitazone", "rosiglitazone", "glimepiride", "repaglinide"]: X[c] = (d[c] != "No").astype(float)
    M = pd.DataFrame({"pid": d.patient_nbr, "eid": d.encounter_id, "y": (d.readmitted == "<30").astype(int)}); g = M.groupby("pid"); M["n"] = g.eid.transform("size"); M["k"] = g.cumcount()
    return M, pd.DataFrame(X)
def dev_split(pids, frac=.15, seed=15):
    """Patients used for feasibility and for choosing settings; never evaluated."""
    u = np.unique(pids); return np.random.default_rng(seed).choice(u, int(round(frac*len(u))), replace=False)
def folds(pids, rep, k=5):
    u = np.unique(pids); r = np.random.default_rng(1000+rep).permutation(len(u)) % k; return r[np.searchsorted(u, pids)]
def weights(arm, pid, y, seed=0):
    """Training weights, from training rows only (rows sorted by patient then encounter id). Scaled so the weights sum to the number of rows used."""
    _, inv, n = np.unique(pid, return_inverse=True, return_counts=True); n = n[inv]; first = np.r_[True, pid[1:] != pid[:-1]]
    if arm in ("encounter", "random_intercept"): w = np.ones(len(pid))
    elif arm == "equal": w = 1/n
    elif arm == "cap2": w = np.minimum(1, 2/n)
    elif arm == "first": w = first.astype(float)
    elif arm == "one_random":
        u = np.random.default_rng(seed).random(len(pid)); o = np.lexsort((u, inv)); w = np.zeros(len(pid)); w[o[np.r_[True, inv[o][1:] != inv[o][:-1]]]] = 1
    elif arm == "positive_once": m = np.bincount(inv, y)[inv]; w = np.where(y == 1, 1/np.maximum(m, 1), 1.)
    else: raise ValueError(arm)
    return w*(w > 0).sum()/w.sum()
class Logit:
    """Ridge logistic regression (C=1 on standardised predictors; effectively unpenalised at this sample size)."""
    def fit(s, X, y, w):
        from sklearn.linear_model import LogisticRegression
        k = w > 0; s.mu, s.sd = X[k].mean(0), X[k].std(0); s.sd[s.sd < 1e-9] = 1; s.m = LogisticRegression(C=1., solver="newton-cholesky", max_iter=100).fit((X[k]-s.mu)/s.sd, y[k], sample_weight=w[k]); return s
    def predict(s, X): return expit(((X-s.mu)/s.sd)@s.m.coef_[0]+s.m.intercept_[0])
class RandomIntercept:
    """Logistic regression with a normal patient intercept, by maximum (lightly penalised) marginal likelihood with Gauss-Hermite quadrature.
    A new patient's risk is the average over the fitted intercept distribution."""
    def __init__(s, q=20): x, w = np.polynomial.hermite_e.hermegauss(q); s.z, s.lw = x, np.log(w/w.sum())
    def fit(s, X, y, w=None, pid=None, start=None):
        s.mu, s.sd = X.mean(0), X.std(0); s.sd[s.sd < 1e-9] = 1; Z = np.c_[np.ones(len(X)), (X-s.mu)/s.sd]; st = np.flatnonzero(np.r_[True, pid[1:] != pid[:-1]]); idx = np.repeat(np.arange(len(st)), np.diff(np.r_[st, len(pid)])); sg = 2*y-1.
        def f(t):
            b, sig = t[:-1], np.exp(t[-1]); eta = (Z@b)[:, None]+sig*s.z; ll = -np.logaddexp(0, -sg[:, None]*eta); L = np.add.reduceat(ll, st, axis=0)+s.lw; lp = logsumexp(L, axis=1); post = np.exp(L-lp[:, None])[idx]
            r = (y[:, None]-expit(eta))*post; g = np.r_[Z.T@r.sum(1), sig*(r*s.z).sum()]; pen = b.copy(); pen[0] = 0
            return -lp.sum()+.5*pen@pen, -g+np.r_[pen, 0]
        t0 = np.r_[start if start is not None else np.zeros(Z.shape[1]), np.log(.7)]; o = minimize(f, t0, jac=True, method="L-BFGS-B", options=dict(maxiter=300, ftol=1e-9, gtol=1e-1)); s.b, s.sigma, s.opt = o.x[:-1], float(np.exp(o.x[-1])), o; return s
    def predict(s, X): eta = s.b[0]+((X-s.mu)/s.sd)@s.b[1:]; return expit(eta[:, None]+s.sigma*s.z)@np.exp(s.lw)
class Boost:
    P = dict(objective="binary", learning_rate=.05, num_leaves=15, min_data_in_leaf=200, feature_fraction=.5, bagging_fraction=.7, bagging_freq=1, lambda_l2=5., verbose=-1, num_threads=1, seed=1, deterministic=True, force_row_wise=True)
    def __init__(s, trees=100, **k): s.trees, s.k = trees, k
    def fit(s, X, y, w):
        import lightgbm as lgb
        k = w > 0; s.m = lgb.train({**s.P, **s.k}, lgb.Dataset(X[k], y[k], weight=w[k]), s.trees); return s
    def predict(s, X): return s.m.predict(X)
class Fold:
    """One scored test fold. Rows must be sorted by patient, then encounter id. mult = how often each patient is drawn (bootstrap)."""
    def __init__(f, score, pid, y, seed=0):
        f.s = np.asarray(score, float)+1e-10*np.random.default_rng(seed).random(len(pid)); f.y = np.asarray(y); f.st = np.flatnonzero(np.r_[True, pid[1:] != pid[:-1]]); f.n = np.diff(np.r_[f.st, len(pid)]); f.i = np.repeat(np.arange(len(f.n)), f.n)
        f.max = np.maximum.reduceat(f.s, f.st); f.maxpos = np.maximum.reduceat(np.where(f.y == 1, f.s, -np.inf), f.st); f.haspos = np.isfinite(f.maxpos)
        f.prev = pd.Series(f.s).groupby(f.i).cummax().groupby(f.i).shift().fillna(-np.inf).to_numpy(); f.oe = np.argsort(-f.s); f.op = np.argsort(-f.max)
    def tau(f, policy, budget, mult):
        """Threshold that spends budget x (number of encounters) flags: 'all' may flag a patient repeatedly; 'best' and 'first' at most once."""
        K = int(round(budget*(mult*f.n).sum())); o, s, m = (f.oe, f.s, mult[f.i]) if policy == "all" else (f.op, f.max, mult); c = np.cumsum(m[o]); j = min(np.searchsorted(c, K), len(o)-1); return s[o[j]]
    def flags(f, policy, budget, mult=None):
        t = f.tau(policy, budget, np.ones(len(f.n), int) if mult is None else mult); hit = f.s >= t
        return hit if policy == "all" else hit & (f.s == f.max[f.i]) if policy == "best" else hit & (f.prev < t)
    def primary(f, policy, budget, mult=None):
        """Patients with a positive encounter who were flagged on a positive encounter: (count found, count with a positive encounter)."""
        m = np.ones(len(f.n), int) if mult is None else mult; t = f.tau(policy, budget, m); den = m[f.haspos].sum()
        if policy == "all": return m[f.haspos & (f.maxpos >= t)].sum(), den
        g = (f.y == 1) & (f.s >= t) & ((f.s == f.max[f.i]) if policy == "best" else (f.prev < t)); return m[f.i[g]].sum(), den
