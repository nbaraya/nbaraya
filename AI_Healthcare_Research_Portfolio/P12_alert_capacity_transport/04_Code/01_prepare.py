"""Parse the psv files, split patients, recover sepsis onset, and build past-only hourly features. Usage: python 01_prepare.py WORKDIR
Row index t counts from 0 within a record. If SepsisLabel first equals 1 at row k>0, onset row = k+6. If k=0 the onset is only known to be
at or before row 6; those records are flagged onset_unknown."""
import sys, os, glob, json, hashlib
import numpy as np, pandas as pd
W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../05_Results"
VIT = ["HR", "O2Sat", "Temp", "SBP", "MAP", "DBP", "Resp"]
LAB = ["BaseExcess", "HCO3", "FiO2", "pH", "PaCO2", "SaO2", "AST", "BUN", "Alkalinephos", "Calcium", "Chloride", "Creatinine", "Bilirubin_direct",
       "Glucose", "Lactate", "Magnesium", "Phosphate", "Potassium", "Bilirubin_total", "TroponinI", "Hct", "Hgb", "PTT", "WBC", "Fibrinogen", "Platelets"]
SPLIT_SEED = 20191228; FRACTION = (0.5, 0.2, 0.3)   # train, validation, test

def split_of(pids, seed=SPLIT_SEED):
    """Random patient split, 0 train, 1 validation, 2 test."""
    o = np.random.default_rng(seed).permutation(len(pids)); s = np.empty(len(pids), int); a = int(FRACTION[0]*len(o)); b = a+int(FRACTION[1]*len(o))
    s[o[:a]] = 0; s[o[a:b]] = 1; s[o[b:]] = 2; return s

def features(d, start, t):
    """d: raw columns, rows ordered by patient then hour. start: first row index of each row's patient. t: hour index. Uses rows <= current only."""
    n = len(t); idx = np.arange(n); F = {}
    def ffill(x):
        ok = ~np.isnan(x); last = np.maximum.accumulate(np.where(ok, idx, -1)); good = last >= start
        return np.where(good, x[np.maximum(last, 0)], np.nan), np.where(good, idx-last, np.nan)
    def lag(x, k): y = np.full(n, np.nan, np.float32); y[k:] = x[:max(n-k, 0)] if k else x; y[t < k] = np.nan; return y
    cur = {}
    for c in VIT+LAB:
        cur[c], since = ffill(d[c].to_numpy(np.float32)); F[c] = cur[c]; F[c+"_since"] = since
    for c in VIT:
        M = np.stack([lag(d[c].to_numpy(np.float32), k) for k in range(6)]); ok = ~np.isnan(M); m = ok.sum(0)
        F[c+"_mean6"] = np.where(m > 0, np.where(ok, M, 0).sum(0)/np.maximum(m, 1), np.nan)
        lo = np.where(ok, M, np.inf).min(0); hi = np.where(ok, M, -np.inf).max(0)
        F[c+"_min6"] = np.where(m > 0, lo, np.nan); F[c+"_max6"] = np.where(m > 0, hi, np.nan)
        F[c+"_d6"] = cur[c]-lag(cur[c], 6)
    labs = np.zeros(n)
    for c in LAB: labs += ~np.isnan(d[c].to_numpy())
    cs = np.cumsum(labs); before = np.where(start > 0, cs[np.maximum(start-1, 0)], 0)
    F["labs_total_n"] = cs-before
    b24 = idx-24; F["labs_24h_n"] = cs-np.where(b24 >= start, cs[np.maximum(b24, 0)], before)
    F["shock"] = cur["HR"]/cur["SBP"]; F["pulse_p"] = cur["SBP"]-cur["DBP"]; F["bun_cr"] = cur["BUN"]/cur["Creatinine"]
    F["Age"] = d.Age.to_numpy(); F["Gender"] = d.Gender.to_numpy(); F["HospAdmTime"] = d.HospAdmTime.to_numpy(); F["ICULOS"] = d.ICULOS.to_numpy()
    return pd.DataFrame({k: np.asarray(v, np.float32) for k, v in F.items()}).replace([np.inf, -np.inf], np.nan)

if __name__ == "__main__":
    info = {}
    for s in "AB":
        files = sorted(glob.glob(f"{W}/raw/training_set{s}/*.psv")); parts = [pd.read_csv(f, sep="|") for f in files]
        L = np.array([len(p) for p in parts]); d = pd.concat(parts, ignore_index=True)
        pid = np.repeat(np.arange(len(files)), L); first = np.r_[0, np.cumsum(L)[:-1]]; start = np.repeat(first, L); t = np.arange(len(d))-start
        y = d.SepsisLabel.to_numpy(int); k = np.array([np.argmax(p.SepsisLabel.to_numpy()) if p.SepsisLabel.any() else -1 for p in parts])
        P = pd.DataFrame(dict(pid=np.arange(len(files)), name=[os.path.basename(f)[:-4] for f in files], first=first, hours=L, label_row=k,
              onset=np.where(k > 0, k+6, -1), septic=(k >= 0), onset_unknown=(k == 0), age=[p.Age.iloc[0] for p in parts],
              iculos0=[p.ICULOS.iloc[0] for p in parts], consecutive=[bool((np.diff(p.ICULOS) == 1).all()) for p in parts],
              label_monotone=[bool((np.diff(p.SepsisLabel) >= 0).all()) for p in parts], split=split_of(files)))
        X = features(d, start, t); X["pid"] = pid.astype(np.int32); X["t"] = t.astype(np.int32); X["y"] = y.astype(np.int8)
        X.to_parquet(f"{W}/{s}.parquet"); P.to_parquet(f"{W}/{s}_pat.parquet")
        info[s] = dict(patients=len(P), rows=len(d), septic=int(P.septic.sum()), onset_unknown=int(P.onset_unknown.sum()), prevalence=float(P.septic.mean()),
            hours_median=float(P.hours.median()), patient_days=float(L.sum()/24), age_median=float(P.age.median()), iculos0_is_1=float((P.iculos0 == 1).mean()),
            nonconsecutive=int((~P.consecutive).sum()), label_not_monotone=int((~P.label_monotone).sum()),
            onset_after_record_end=int(((P.onset >= P.hours) & (P.onset > 0)).sum()), max_hours=int(L.max()),
            rows_after_onset_max=int((P.hours-1-P.onset)[P.onset > 0].max()), rows_after_onset_median=float((P.hours-1-P.onset)[P.onset > 0].median()),
            onset_median=float(P.onset[P.onset > 0].median()), split={n: dict(patients=int((P.split == i).sum()), septic=int(P.septic[P.split == i].sum()),
            onset_known=int((P.onset[P.split == i] > 0).sum()), hours=int(P.hours[P.split == i].sum())) for i, n in enumerate(["train", "val", "test"])},
            features=X.shape[1]-3, missing={c: float(d[c].isna().mean()) for c in VIT+LAB}, male=float(np.mean([p.Gender.iloc[0] for p in parts])))
        print(s, json.dumps({a: b for a, b in info[s].items() if a != "missing"}), flush=True)
    json.dump(info, open(f"{OUT}/cohort.json", "w"), indent=1)
