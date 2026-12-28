"""Post hoc analyses, added after the transfer results were seen (listed in PROTOCOL.md). Usage: 06_posthoc.py WORKDIR"""
import sys, os, json, importlib
from common import *
pol = importlib.import_module("03_policies"); W = sys.argv[1]; R = f"{os.path.dirname(os.path.abspath(__file__))}/../05_Results"; tr = json.load(open(f"{R}/transfer.json")); out = {}
def work(D, rule, tau): return 2400*alerts(D, rule, tau)[0].sum()/D.hours.sum()
def boot(D, f, n=2000):
    b = np.random.default_rng(7).integers(0, len(D.S), (n, len(D.S))); return np.quantile(f(b), [.025, .975]).tolist()
for s, h in ("AB", "BA"):
    d = f"{s}to{h}"; col = f"{s}_lgb"; T = tr[d]["taus"]; A = tr[d]["arms"]; Ds, Dl, Dt, Dh = pol.data(s, col, 0, 1), pol.data(h, col, 0, 1), pol.data(h, col), pol.data(s, col); o = {}
    # 1. can any cooldown restore the budget at the unchanged threshold?
    o["workload_by_cooldown"] = {}
    for c in (0, 1, 4, 12, 24, 48, 72, 10**6):
        COOL["x"] = c; o["workload_by_cooldown"][str(c)] = float(work(Dt, "x", T["unchanged"]))
    # 2. rule re-tuned under the budget: best raw timely detection among rules within budget locally, else the rule with least workload
    v = [score(*alerts(Dl, r, T["unchanged"])[:2], Dl.hours, Dl.elig, 20) for r in RULES]; inb = [i for i, x in enumerate(v) if x[0] <= 20]; r = max(inb, key=lambda i: v[i][1]) if inb else min(range(len(v)), key=lambda i: v[i][0])
    c, i, _ = alerts(Dt, RULES[r], T["unchanged"]); w, raw, adj = score(c, i, Dt.hours, Dt.elig, 20); o["rule_within_budget"] = dict(rule=RULES[r], any_rule_within_budget=bool(inb), workload=float(w), raw=float(raw), adjusted=float(adj))
    # 3. harsher treatment of a budget violation: each patient's alerts are all reviewed or all missed with probability B/W
    o["patient_block"] = {}; X = {}
    for a, e in A.items(): c, i, _ = alerts(Dt, e["rule"], T[a]); X[a] = (c, i); w = 2400*c.sum()/Dt.hours.sum(); o["patient_block"][a] = float(min(1, 20/w)*((i > 0) & Dt.elig).sum()/Dt.elig.sum())
    def f(b):
        g = lambda a: np.minimum(1, 20/(2400*X[a][0][b].sum(1)/Dt.hours[b].sum(1)))*((X[a][1][b] > 0) & Dt.elig[b]).sum(1)/Dt.elig[b].sum(1)
        return g("unchanged")-g("both")
    o["patient_block_diff"] = dict(est=o["patient_block"]["unchanged"]-o["patient_block"]["both"], ci=boot(Dt, f))
    # 4. why the workload moves: hourly predicted versus labelled risk at home and away, and at equal workload
    for nm, D, site in (("home", Dh, s), ("away", Dt, h)):
        X_ = pd.read_parquet(f"{W}/{site}.parquet", columns=["pid", "t", "y"]); y = X_[np.isin(X_.pid, D.P.pid)].y.mean(); p = 1/(1+np.exp(-D.S[~np.isnan(D.S)])); o[f"risk_{nm}"] = dict(predicted=float(p.mean()), labelled=float(y), ratio=float(p.mean()/y), hours_over=float((D.S >= T["unchanged"]).sum()/D.hours.sum()))
    for lo, hi in ((0, 24), (24, 72), (72, 336)):
        for nm, D in (("home", Dh), ("away", Dt)):
            _, _, _, rec = alerts(D, A["unchanged"]["rule"], T["unchanged"], detail=True); t = np.array([x[1] for x in rec]); hrs = np.clip(D.hours-lo, 0, hi-lo).sum(); o.setdefault("workload_by_hour", {}).setdefault(f"{lo}-{hi}", {})[nm] = float(2400*((t >= lo) & (t < hi)).sum()/hrs)
    # 5. how much budget would the unchanged policy have needed, and what the re-tuned policy gives at that workload
    wu = A["unchanged"]["workload"]; g = np.linspace(-6, 3, 400); ws = np.array([work(Dl, A["both"]["rule"], x) for x in g]); x = g[np.argmax(ws <= wu)]; c, i, _ = alerts(Dt, A["both"]["rule"], x); w, raw, _ = score(c, i, Dt.hours, Dt.elig, 1e9); o["at_equal_workload"] = dict(workload=float(w), raw=float(raw))
    out[d] = o; print(d, json.dumps(o, indent=1), flush=True)
json.dump(out, open(f"{R}/posthoc.json", "w"), indent=1)
