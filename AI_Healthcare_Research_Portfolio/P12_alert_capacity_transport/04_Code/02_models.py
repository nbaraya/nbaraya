"""Fit models in each hospital and score validation and test patients of both. Refuses to run unless the protocol is locked. Usage: 02_models.py WORKDIR [seed index]
Seed index 0 is the main split; 1-5 repeat the pipeline with other splits."""
import sys, os, hashlib, json, time, datetime
from common import *
from sklearn.metrics import roc_auc_score
import importlib; prep = importlib.import_module("01_prepare")
W = sys.argv[1]; k = int(sys.argv[2]) if len(sys.argv) > 2 else 0; HERE = os.path.dirname(os.path.abspath(__file__)); R = f"{HERE}/../05_Results"; lock = f"{R}/protocol_lock.json"
if not os.path.exists(lock):
    json.dump(dict(sha256=hashlib.sha256(open(f"{HERE}/../PROTOCOL.md", "rb").read()).hexdigest(), locked_utc=datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")), open(lock, "w"))
    import shutil; os.makedirs(f"{HERE}/../02_Protocol", exist_ok=True); shutil.copy(f"{HERE}/../PROTOCOL.md", f"{HERE}/../02_Protocol/PROTOCOL_v1.0.md")
X = {s: pd.read_parquet(f"{W}/{s}.parquet") for s in "AB"}; P = {s: pd.read_parquet(f"{W}/{s}_pat.parquet") for s in "AB"}; info = {}
for s in "AB":
    if k: P[s]["split"] = prep.split_of(P[s].pid.to_numpy(), prep.SPLIT_SEED+k)
out = {s: pd.DataFrame(dict(pid=X[s].pid, t=X[s].t)) for s in "AB"}
for s in "AB":
    tr = P[s].pid[P[s].split == 0].to_numpy()
    for kind in (["lgb", "logit", "notiming"] if k == 0 else ["lgb"]):
        t0 = time.time()
        if kind == "logit": m = Logit().fit(X[s], tr); f = lambda Z: m.predict(Z); info[f"{s}_{kind}"] = dict(iterations=int(m.m.n_iter_[0]))
        else:
            c = feature_cols(X[s], kind); m, log = fit_lgb(X[s], c, tr); f = lambda Z: m.predict(Z[c]); info[f"{s}_{kind}"] = dict(tuning=log, features=len(c))
            if kind == "lgb" and k == 0: g = pd.Series(m.feature_importance("gain"), c); info["top_"+s] = (g/g.sum()).nlargest(12).round(4).to_dict()
        for h in "AB":
            p = f(X[h]); out[h][f"{s}_{kind}"] = p.astype(np.float32); te = np.isin(X[h].pid, P[h].pid[P[h].split == 2]); info.setdefault("auroc_test", {})[f"{s}_{kind}_on_{h}"] = float(roc_auc_score(X[h].y[te], p[te]))
        print(k, s, kind, round(time.time()-t0), flush=True)
for h in "AB": out[h].merge(P[h][["pid", "split"]], on="pid").query("split>0").to_parquet(f"{W}/scores_{h}_{k}.parquet"); P[h].to_parquet(f"{W}/pat_{h}_{k}.parquet")
json.dump(info, open(f"{R}/models{'' if k == 0 else '_seed'+str(k)}.json", "w"), indent=1)
