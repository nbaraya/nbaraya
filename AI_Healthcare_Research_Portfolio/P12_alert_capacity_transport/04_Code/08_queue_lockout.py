"""Post hoc: the shared queue with a 12 h instead of a 4 h pause after each review (main capacity, 100 replicates, same arrivals). Usage: 08_queue_lockout.py WORKDIR"""
import sys, os, json, importlib
from common import *
pol = importlib.import_module("03_policies"); Q = importlib.import_module("04_queue"); W = sys.argv[1]; R = f"{os.path.dirname(os.path.abspath(__file__))}/../05_Results"; rows = []
for d in ("AB", "BA"):
    s, h = d; D = pol.data(h, f"{s}_lgb"); G = Q.rise6(D.S); tau = json.load(open(f"{W}/queue_tau_{d}.json"))
    for r in range(100):
        arr, who = Q.arrivals(np.random.default_rng([2026, r]), D)
        for L in (4, 12):
            Q.LOCK = L
            for sc in ("S1", "S2", "S3"):
                for o in ("highest", "wait", "hybrid", "random"): x = Q.simulate(D, G, arr, who, -np.inf if tau[sc] is None else tau[sc], o, 1.0, np.random.default_rng([99, r])); rows.append(dict(direction=f"{s}to{h}", scenario=sc, order=o, lockout=L, rep=r, per100=100*x["timely"]/x["slots"], repeat=1-x["distinct"]/x["used"], used=x["used"]/x["slots"]))
    print(d, flush=True)
D = pd.DataFrame(rows); out = []
for k, g in D.groupby(["direction", "scenario", "order"]):
    a, b = (g[g.lockout == L].sort_values("rep").per100.to_numpy() for L in (4, 12)); z = b-a; e = g[g.lockout == 12]
    out.append(dict(zip(("direction", "scenario", "order"), k))|dict(lock4=a.mean(), lock12=b.mean(), lo=np.quantile(b, .025), hi=np.quantile(b, .975), diff=z.mean(), diff_lo=np.quantile(z, .025), diff_hi=np.quantile(z, .975), repeat12=e["repeat"].mean(), used12=e.used.mean()))
pd.DataFrame(out).to_csv(f"{R}/queue_lockout.csv", index=False); print(pd.DataFrame(out).round(2).to_string())
