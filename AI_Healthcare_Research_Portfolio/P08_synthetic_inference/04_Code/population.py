"""Build the fixed-truth superpopulation from NHANES 2017-2018 public files.

Usage: population.py <dir for XPT files> <output npz>   (downloads files that are missing)
The superpopulation is the survey-weighted joint distribution of nine categorised variables among
examined adults >=20 with complete data, crossed with an independent fair-coin 'arm' (exact null).
"""
import sys, os, hashlib, json, urllib.request
import numpy as np, pandas as pd
BASE = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/"
FILES = ["DEMO_J", "GHB_J", "BMX_J", "BPX_J", "SMQ_J", "ALB_CR_J"]
NAMES = ["female", "age4", "race4", "edu3", "bmi3", "smoker", "arm", "htn", "dm", "macro"]
DIMS = (2, 4, 4, 3, 3, 2, 2, 2, 2, 2)

def load(folder):
    os.makedirs(folder, exist_ok=True)
    prov = []
    d = None
    for f in FILES:
        p = os.path.join(folder, f + ".XPT")
        if not os.path.exists(p):
            urllib.request.urlretrieve(BASE + f + ".XPT", p)
        prov.append(dict(file=f + ".XPT", url=BASE + f + ".XPT", bytes=os.path.getsize(p),
                         sha256=hashlib.sha256(open(p, "rb").read()).hexdigest()))
        t = pd.read_sas(p, format="xport", encoding="ISO-8859-1")
        d = t if d is None else d.merge(t, on="SEQN", how="left", suffixes=("", "_" + f))
    return d, prov

def person_level(d):
    d = d[(d.RIDAGEYR >= 20) & (d.RIDSTATR == 2)].copy()
    n_exam = len(d)
    d["sbp"] = d[["BPXSY1", "BPXSY2", "BPXSY3"]].mean(axis=1)
    d["dbp"] = d[["BPXDI1", "BPXDI2", "BPXDI3"]].mean(axis=1)
    ok = (d[["LBXGH", "BMXBMI", "sbp", "dbp", "URDACT"]].notna().all(axis=1)
          & d.DMDEDUC2.isin([1, 2, 3, 4, 5]) & d.SMQ020.isin([1, 2]))
    d = d[ok & (d.WTMEC2YR > 0)]
    out = pd.DataFrame({
        "female": (d.RIAGENDR == 2).astype(int),
        "age4": np.digitize(d.RIDAGEYR, [35, 50, 65]),
        "race4": d.RIDRETH3.map({3: 0, 4: 1, 1: 2, 2: 2, 6: 3, 7: 3}).astype(int),
        "edu3": np.digitize(d.DMDEDUC2, [3, 4]),           # <high school / high school / any college
        "bmi3": np.digitize(d.BMXBMI, [25, 30]),
        "smoker": d.SMQ040.isin([1, 2]).astype(int),
        "htn": ((d.sbp >= 140) | (d.dbp >= 90)).astype(int),  # measured BP, no medication criterion
        "dm": (d.LBXGH >= 6.5).astype(int),
        "macro": (d.URDACT >= 300).astype(int),
        "w": d.WTMEC2YR, "age": d.RIDAGEYR, "bmi": d.BMXBMI, "sbp": d.sbp, "a1c": d.LBXGH})
    return out.reset_index(drop=True), n_exam

if __name__ == "__main__":
    d, prov = load(sys.argv[1])
    x, n_exam = person_level(d)
    cols = [c for c in NAMES if c != "arm"]
    dims9 = [DIMS[NAMES.index(c)] for c in cols]
    idx = np.ravel_multi_index([x[c].values for c in cols], dims9)
    p9 = np.bincount(idx, weights=x.w, minlength=int(np.prod(dims9))); p9 /= p9.sum()
    p = np.expand_dims(p9.reshape(dims9), 6) * np.array([.5, .5]).reshape((1,) * 6 + (2,) + (1,) * 3)
    assert p.shape == DIMS and abs(p.sum() - 1) < 1e-12
    np.savez(sys.argv[2], pmf=p.ravel(), persons=x.values, columns=np.array(x.columns, dtype=str))
    json.dump(dict(examined_adults=n_exam, complete=len(x), occupied_cells=int((p9 > 0).sum()), cells=int(p.size),
                   weighted_prevalence={c: float(np.average(x[c], weights=x.w)) for c in ["female", "smoker", "htn", "dm", "macro"]},
                   obese=float(np.average(x.bmi3 == 2, weights=x.w)), files=prov), open(sys.argv[3], "w"), indent=1)
