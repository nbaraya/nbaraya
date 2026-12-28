"""Convert Synthea CSV shards to the study's patient records. Usage: synthea_pool.py OUT.pkl DIR [DIR...]"""
import sys, pickle, pandas as pd
from collections import defaultdict
def ords(s): return pd.to_datetime(s.str[:10]).map(lambda t: None if pd.isna(t) else t.toordinal())
def cat_cond(d):
    d = d.lower()
    if "diabetes mellitus type" in d and "due to" not in d: return "DM"
    if d.startswith("essential hypertension"): return "HTN"
    if "end-stage renal" in d: return "ESRD"
    if d.startswith("normal pregnancy"): return "PREG"
    if d.startswith(("ischemic heart disease","myocardial infarction","acute st segment elevation","acute non-st","history of myocardial","stroke","cerebrovascular","history of coronary")) : return "ASCVD"
    if ("malignant neoplasm of colon" in d) or ("carcinoma" in d and "colon" in d): return "CRC"
CLS = {"ambulatory":"outpatient","outpatient":"outpatient","wellness":"outpatient","urgentcare":"outpatient","inpatient":"inpatient","hospice":"hospice","emergency":"emergency"}
OBS = {"4548-4":"HBA1C","8480-6":"SBP","8462-4":"DBP"}
def load(dirs):
    P = {}
    for d in dirs:
        def r(n, c, keep=None):   # chunked: full files exceed 1 GB
            return pd.concat([x if keep is None else x[keep(x)] for x in pd.read_csv(f"{d}/{n}.csv", usecols=c, dtype=str, chunksize=400000)], ignore_index=True)
        t = r("patients", ["Id","BIRTHDATE","DEATHDATE"]); b, k = ords(t.BIRTHDATE), ords(t.DEATHDATE)
        for i, x, y in zip(t.Id, b, k): P[i] = dict(birth=int(x), death=None if pd.isna(y) else int(y), enc=[], cond=[], obs=[], med=[], proc=[])
        e = r("encounters", ["START","STOP","PATIENT","ENCOUNTERCLASS"]); e["k"] = e.ENCOUNTERCLASS.map(CLS).fillna("other")
        for p, a, z, k in zip(e.PATIENT, ords(e.START), ords(e.STOP), e.k): P[p]["enc"].append((int(a), int(z), k))
        c = r("conditions", ["START","STOP","PATIENT","DESCRIPTION"]); c["k"] = c.DESCRIPTION.map(cat_cond); c = c[c.k.notna()]
        for p, a, z, k in zip(c.PATIENT, ords(c.START), ords(c.STOP), c.k): P[p]["cond"].append((k, int(a), None if pd.isna(z) else int(z)))
        o = r("observations", ["DATE","PATIENT","CODE","VALUE"], lambda x: x.CODE.isin(OBS))
        for p, a, k, v in zip(o.PATIENT, ords(o.DATE), o.CODE.map(OBS), o.VALUE.astype(float)): P[p]["obs"].append((k, int(a), v))
        m = r("medications", ["START","STOP","PATIENT","DESCRIPTION"]); m = m[m.DESCRIPTION.str.contains("statin", case=False) & ~m.DESCRIPTION.str.contains("nystatin|pentostatin|cilastatin", case=False)]
        for p, a, z in zip(m.PATIENT, ords(m.START), ords(m.STOP)): P[p]["med"].append(("STATIN", int(a), None if pd.isna(z) else int(z)))
        q = r("procedures", ["START","PATIENT","DESCRIPTION"], lambda x: x.DESCRIPTION.str.contains("colonoscopy|occult blood|fecal immuno", case=False))
        for pat, k in (("^Colonoscopy","COLONOSCOPY"),("occult blood in feces|fecal immunochem","FIT")):
            w = q[q.DESCRIPTION.str.contains(pat, case=False)]
            for p, a in zip(w.PATIENT, ords(w.START)): P[p]["proc"].append((k, int(a)))
    return list(P.values())
if __name__ == "__main__":
    L = load(sys.argv[2:]); pickle.dump(L, open(sys.argv[1], "wb")); print(len(L))
