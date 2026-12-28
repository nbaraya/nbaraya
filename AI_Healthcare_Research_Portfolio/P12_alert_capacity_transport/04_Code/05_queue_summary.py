"""Summarise queue replicates. Usage: 05_queue_summary.py WORKDIR"""
import sys, os, json
import numpy as np, pandas as pd
W = sys.argv[1]; R = f"{os.path.dirname(os.path.abspath(__file__))}/../05_Results"; D = pd.concat([pd.read_parquet(f"{W}/queue_{d}.parquet") for d in ("AB", "BA") if os.path.exists(f"{W}/queue_{d}.parquet")])
D["per100"] = 100*D.timely/D.slots; D["share"] = D.eligible_timely/D.eligible; D["used_share"] = D.used/D.slots; D["mean_wait"] = D.wait/D.used.clip(lower=1); D["repeat"] = 1-D.distinct/D.used.clip(lower=1); D["queue"] = D.qlen/1440
K = ["direction", "capacity", "scenario", "order"]; q = lambda x, a: float(np.quantile(x, a)); rows = []
ref = {k: g.sort_values("rep").per100.to_numpy() for k, g in D.groupby(K)}
for k, g in D.groupby(K):
    g = g.sort_values("rep"); x = g.per100.to_numpy(); h = x-ref[(*k[:3], "highest")]; r = x-ref[(*k[:3], "random")]; s1 = x-ref[(k[0], k[1], "S1", k[3])]
    rows.append(dict(zip(K, k))|dict(reps=len(g), per100=x.mean(), lo=q(x, .025), hi=q(x, .975), mc_se=x.std(ddof=1)/np.sqrt(len(x)), vs_highest=h.mean(), vh_lo=q(h, .025), vh_hi=q(h, .975), vs_random=r.mean(), vr_lo=q(r, .025), vr_hi=q(r, .975), vs_S1=s1.mean(), vs1_lo=q(s1, .025), vs1_hi=q(s1, .975),
        share=g.share.mean(), used_share=g.used_share.mean(), mean_wait=g.mean_wait.mean(), repeat=g["repeat"].mean(), queue=g.queue.mean(), eligible=g.eligible.mean()))
pd.DataFrame(rows).to_csv(f"{R}/queue.csv", index=False)
json.dump({d: json.load(open(f"{W}/queue_tau_{d}.json")) for d in ("AB", "BA") if os.path.exists(f"{W}/queue_tau_{d}.json")}, open(f"{R}/queue_thresholds.json", "w"), indent=1)
