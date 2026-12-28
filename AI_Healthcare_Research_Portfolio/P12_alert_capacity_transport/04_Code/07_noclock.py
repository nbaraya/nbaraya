"""Post hoc: repeat the main comparison with a model that cannot see time in the ICU or how often anything was measured (no ICULOS, no hours-since, no laboratory counts). Usage: 07_noclock.py WORKDIR"""
import sys, os, json, importlib
from common import *
from sklearn.metrics import roc_auc_score
pol = importlib.import_module("03_policies"); W = sys.argv[1]; R = f"{os.path.dirname(os.path.abspath(__file__))}/../05_Results"; out = {}
X = {s: pd.read_parquet(f"{W}/{s}.parquet") for s in "AB"}; P = {s: pd.read_parquet(f"{W}/pat_{s}_0.parquet") for s in "AB"}; S = {s: pd.read_parquet(f"{W}/scores_{s}_0.parquet") for s in "AB"}
for s in "AB":
    c = [a for a in feature_cols(X[s], "notiming") if a != "ICULOS"]; m, log = fit_lgb(X[s], c, P[s].pid[P[s].split == 0].to_numpy())
    for h in "AB":
        k = np.isin(X[h].pid, S[h].pid.unique()); assert (X[h].pid[k].to_numpy() == S[h].pid.to_numpy()).all() and (X[h].t[k].to_numpy() == S[h].t.to_numpy()).all()
        S[h][f"{s}_noclock"] = m.predict(X[h].loc[k, c]).astype(np.float32); te = S[h].split == 2; out.setdefault("auroc_test", {})[f"{s}_on_{h}"] = float(roc_auc_score(X[h].y[k][te.to_numpy()], S[h][f"{s}_noclock"][te]))
for s in "AB": S[s].to_parquet(f"{W}/scores_{s}_0.parquet")
for s, h in ("AB", "BA"):
    U = pol.setup(s, h, "noclock"); _, E, i = pol.transfer(U, 20, pol.boot_idx(U[2])); out[f"{s}to{h}"] = dict(arms={n: pol.clean(e) for n, e in E.items()}, diff=pol.diff(E["unchanged"], E["both"]), source_rule=i["source_rule"]); print(s, h, json.dumps(out[f"{s}to{h}"]), flush=True)
json.dump(out, open(f"{R}/noclock.json", "w"), indent=1); print(out["auroc_test"])
