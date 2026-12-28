"""P01 shared loading, feature definitions and metrics. Data folder is $PTB_DIR (see 00_fetch.sh)."""
import os, ast, numpy as np, pandas as pd
D = os.environ.get("PTB_DIR", "../03_Data/raw")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "05_Results")
LEADS = ["I","II","III","aVR","aVL","aVF","V1","V2","V3","V4","V5","V6"]
CLASSES = ["NORM","MI","STTC","CD","HYP"]
GLOB = ["RR_Mean_Global","PR_Int_Global","P_Dur_Global","QRS_Dur_Global","QT_Int_Global"]
AX = ["P_AxisFront_Global","T_AxisFront_Global"]
amp = lambda w: [f"{w}_Amp_{l}" for l in LEADS]
RAW3 = GLOB + sum([amp(w) for w in "PQRST"], [])
RAW2 = RAW3 + amp("ST") + AX
FEAT3 = RAW3
FEAT2 = RAW3 + amp("ST") + [f"{a}_{t}" for a in AX for t in ("sin","cos")]
GROUPS = {"Global intervals": GLOB, "P amplitude": amp("P"), "QRS amplitudes": amp("Q")+amp("R")+amp("S"),
          "ST amplitude": amp("ST"), "T amplitude": amp("T"), "P and T axes": [f for f in FEAT2 if "Axis" in f]}
def load():
    db = pd.read_csv(f"{D}/ptbxl/ptbxl_database.csv", index_col="ecg_id")
    s = pd.read_csv(f"{D}/ptbxl/scp_statements.csv", index_col=0); s = s[s.diagnostic == 1]
    sup = db.scp_codes.apply(lambda t: {s.diagnostic_class[k] for k in ast.literal_eval(t) if k in s.index})
    X = {}
    for n in ("12sl","unig","ecgdeli"):
        want = set(RAW2) | {"ecg_id"}
        x = pd.read_csv(f"{D}/ptbxlplus/{n}_features.csv", usecols=lambda c: c in want).set_index("ecg_id")
        for a in AX:
            if a in x: r = np.deg2rad(x[a]); x[a+"_sin"], x[a+"_cos"] = np.sin(r), np.cos(r)
        X[n] = x.astype("float64")
    ids = db.index
    for x in X.values(): ids = ids.intersection(x.index)
    db = db.loc[ids]; sup = sup.loc[ids]
    Y = pd.DataFrame({c: sup.apply(lambda v: c in v).astype(int) for c in CLASSES})
    db["n_super"] = sup.apply(len)
    return db, Y, {n: x.loc[ids] for n, x in X.items()}
def cluster_boot(patient, B=2000, seed=1):
    """Yield row-weight vectors for a patient-cluster bootstrap."""
    u, inv = np.unique(patient, return_inverse=True); rng = np.random.default_rng(seed)
    for _ in range(B):
        yield np.bincount(rng.integers(0, len(u), len(u)), minlength=len(u))[inv].astype(float)
def ci(v): return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
