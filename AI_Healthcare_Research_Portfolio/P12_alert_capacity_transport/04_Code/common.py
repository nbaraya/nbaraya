"""Models, alert rules, tuning and scoring shared by the analysis scripts."""
import numpy as np, pandas as pd
RULES = ["hourly", "cool1", "cool4", "cool12", "cool24", "rise"]; COOL = {"hourly": 0, "cool1": 1, "cool4": 4, "cool12": 12, "cool24": 24}
RISE = np.log(1.5)          # re-alert only if the odds are at least 1.5 times those at the previous alert
WINDOW = (-12, 0)           # timely: alert at a row from onset-12 to onset, inclusive
LGB = dict(objective="binary", learning_rate=0.05, feature_fraction=0.5, bagging_fraction=0.7, bagging_freq=1, max_bin=127, verbose=-1, num_threads=2, seed=1, deterministic=True, force_row_wise=True)
GRID = [dict(num_leaves=15, min_data_in_leaf=200), dict(num_leaves=31, min_data_in_leaf=200), dict(num_leaves=31, min_data_in_leaf=1000), dict(num_leaves=63, min_data_in_leaf=1000)]
LOGIT_COLS = ["HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp", "BaseExcess", "HCO3", "FiO2", "pH", "PaCO2", "AST", "BUN", "Alkalinephos", "Calcium", "Chloride", "Creatinine",
  "Glucose", "Lactate", "Magnesium", "Phosphate", "Potassium", "Bilirubin_total", "Hct", "Hgb", "PTT", "WBC", "Fibrinogen", "Platelets", "HR_d6", "Temp_d6", "SBP_d6", "MAP_d6", "Resp_d6", "shock", "Age", "Gender", "HospAdmTime", "ICULOS"]
def logit(p): p = np.clip(p, 1e-7, 1-1e-7); return np.log(p/(1-p))
def feature_cols(X, kind="lgb"):
    c = [a for a in X.columns if a not in ("pid", "t", "y")]
    if kind == "logit": return LOGIT_COLS
    if kind == "notiming": return [a for a in c if not a.endswith("_since") and not a.startswith("labs_")]
    return c
def fit_lgb(X, cols, pids, seed=1, grid=GRID):
    """Tune over a small grid with early stopping on 15% of the training patients; returns the best booster and its log."""
    import lightgbm as lgb
    hold = np.isin(X.pid, np.random.default_rng(seed).choice(pids, int(.15*len(pids)), replace=False)); m = np.isin(X.pid, pids)
    tr = lgb.Dataset(X.loc[m & ~hold, cols], X.y[m & ~hold], params=dict(max_bin=127, num_threads=2)); va = lgb.Dataset(X.loc[m & hold, cols], X.y[m & hold], reference=tr); best = None; log = []
    for g in grid:
        b = lgb.train({**LGB, **g, "metric": "auc"}, tr, 800, valid_sets=[va], callbacks=[lgb.early_stopping(40, verbose=False)]); a = b.best_score["valid_0"]["auc"]; log.append({**g, "auc": a, "trees": b.best_iteration})
        if best is None or a > best[1]: best = (b, a)
    return best[0], log
class Logit:
    def fit(self, X, pids):
        from sklearn.linear_model import LogisticRegression
        m = np.isin(X.pid, pids); Z = X.loc[m, LOGIT_COLS].to_numpy(np.float32)
        self.lo, self.hi = np.nanquantile(Z, .01, 0), np.nanquantile(Z, .99, 0); Z = np.clip(Z, self.lo, self.hi); self.med = np.nanmedian(Z, 0); Z = np.where(np.isnan(Z), self.med, Z)
        self.mu, self.sd = Z.mean(0), Z.std(0)+1e-6; self.m = LogisticRegression(C=1.0, max_iter=500).fit((Z-self.mu)/self.sd, X.y[m]); return self
    def predict(self, X):
        Z = np.clip(X[LOGIT_COLS].to_numpy(np.float32), self.lo, self.hi); Z = np.where(np.isnan(Z), self.med, Z); return self.m.predict_proba((Z-self.mu)/self.sd)[:, 1]
class Pats:
    """Score matrix (patients x hours, nan after the record ends) with onset rows."""
    def __init__(s, score, pid, t, P):
        s.P = P.reset_index(drop=True); n = len(s.P); pos = np.full(P.pid.max()+1, -1); pos[s.P.pid] = np.arange(n); keep = np.isin(pid, s.P.pid)
        s.hours = s.P.hours.to_numpy(); s.S = np.full((n, s.hours.max()), np.nan); s.S[pos[pid[keep]], t[keep]] = logit(score[keep]); s.onset = s.P.onset.to_numpy()
        s.septic = s.P.septic.to_numpy(); s.elig = s.onset > 0
def alerts(D, rule, tau, window=WINDOW, detail=False):
    """Run one rule at one threshold (logit scale). Returns per-patient alert count, alerts inside the window, and the first alert row (-1 none)."""
    S, n = D.S, len(D.S); cnt = np.zeros(n, int); inw = np.zeros(n, int); first = np.full(n, -1); last = np.full(n, -10**6); ref = np.full(n, -np.inf); lo, hi = D.onset+window[0], D.onset+window[1]; rec = []
    with np.errstate(invalid="ignore"):
        over = S >= tau
        for t in np.flatnonzero(over.any(0)):
            f = over[:, t] & ((t-last > COOL[rule]) if rule in COOL else (S[:, t] >= ref+RISE))
            cnt += f; inw += f & D.elig & (t >= lo) & (t <= hi); first[f & (first < 0)] = t; last[f] = t; ref[f] = S[f, t]
            if detail: rec += [(i, t) for i in np.flatnonzero(f)]
    return (cnt, inw, first, rec) if detail else (cnt, inw, first)
def table(D, taus, window=WINDOW):
    """Counts for every rule and threshold: arrays (rules, taus, patients) of alerts and in-window alerts; first alert row."""
    C = np.zeros((len(RULES), len(taus), len(D.S)), np.int16); I = C.copy(); F = C.copy()
    for r, rule in enumerate(RULES):
        for j, x in enumerate(taus): C[r, j], I[r, j], F[r, j] = alerts(D, rule, x, window)
    return C, I, F
def score(cnt, inw, hours, elig, budget):
    """Workload per 100 patient-days, raw timely detection, and budget-adjusted timely detection: if workload W exceeds budget B each alert is reviewed with probability B/W."""
    W = 2400*cnt.sum(-1)/hours.sum(-1); raw = ((inw > 0) & elig).sum(-1)/np.maximum(elig.sum(-1), 1); p = np.minimum(1, budget/np.maximum(W, 1e-9))
    adj = ((1-(1-p[..., None])**inw)*elig).sum(-1)/np.maximum(elig.sum(-1), 1); return W, raw, adj
def grid_for(*Ds, n=300):
    v = [np.nanquantile(D.S, [.5, 1]) for D in Ds]; return np.linspace(min(a[0] for a in v), max(a[1] for a in v)+1e-3, n)
