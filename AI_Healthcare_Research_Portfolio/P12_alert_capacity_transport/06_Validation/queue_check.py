"""Second queue simulator, written with plain Python lists and patient objects. Shares only the arrival draws, scores and thresholds with the study.
Compares per-replicate results with the saved replicates (main capacity, 25 replicates). Also known-answer and broken cases. Usage: queue_check.py WORKDIR"""
import sys, os, json, importlib, random
import numpy as np, pandas as pd
W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); BURN, END = 336, 336+1440
class Pt:
    def __init__(s, t0, z, onset): s.t0, s.z, s.onset, s.q, s.last, s.n, s.ok = t0, z, onset, None, None, 0, False
def sim(pts, thr, order, seed, burn=BURN, end=END, window=12):
    rnd = random.Random(seed); pend = sorted(pts, key=lambda p: p.t0); here = []; hits = slots = used = 0
    for t in range(end):
        while pend and pend[0].t0 == t: here.append(pend.pop(0))
        here = [p for p in here if t < p.t0+len(p.z)]; slots += t >= burn
        for p in here:
            if p.q is None and p.z[t-p.t0] >= thr and (p.last is None or t-p.last >= 5): p.q = t
        wait = [p for p in here if p.q is not None]
        if not wait: continue
        def val(p):
            a = t-p.t0; z = p.z[a]; r = z-p.z[max(a-6, 0)]; new = p.n == 0
            return {"highest": (z,), "rise": (r,), "never": (1 if new else 0, z), "wait": (t-p.q,), "hybrid": (z+(1 if new else 0)+r/2+(t-p.q)/20,), "random": (0,),
                    "oracle": (1, a-p.onset) if p.onset and p.onset-window <= a <= p.onset and not p.ok else (0, 0)}[order]
        best = max(wait, key=lambda p: (*val(p), rnd.random())); a = t-best.t0
        if best.onset and best.onset-window <= a <= best.onset and not best.ok: best.ok = True; hits += t >= burn
        used += t >= burn; best.q = None; best.last = t; best.n += 1
    return 100*hits/slots, used
# known answers: one patient, always eligible, onset at hour 12 -> one timely review in any order; two patients, one slot, oracle serves the one in its window
known = {o: sim([Pt(0, [1.0]*20, 12)], 0, o, 1, 0, 20)[0] == 5.0 for o in ("highest", "wait", "oracle")}
known["oracle_first"] = sim([Pt(0, [0.5]*1, 0.0+1)], 0, "oracle", 1, 0, 1)[0] == 100.0 and sim([Pt(0, [9.0], None), Pt(0, [0.5], 1)], 0, "oracle", 1, 0, 1)[0] == 100.0 and sim([Pt(0, [9.0], None), Pt(0, [0.5], 1)], 0, "highest", 1, 0, 1)[0] == 0.0
assert all(known.values()), known
sys.path.insert(0, f"{HERE}/../04_Code"); pol = importlib.import_module("03_policies"); arrivals = importlib.import_module("04_queue").arrivals; out = dict(known=known, rows=[]); N = 25
for d in ("AB", "BA"):
    s, h = d; D = pol.data(h, f"{s}_lgb"); Z = [list(map(float, r[:n])) for r, n in zip(D.S, D.hours)]; tau = json.load(open(f"{W}/queue_tau_{d}.json")); ref = pd.read_parquet(f"{W}/queue_{d}.parquet"); ref = ref[ref.capacity == 1]
    for sc in ("S1", "S3"):
        for o in ("highest", "rise", "never", "wait", "hybrid", "random", "oracle"):
            a = []
            for r in range(N):
                arr, who = arrivals(np.random.default_rng([2026, r]), D); a.append(sim([Pt(int(t), Z[i], int(D.onset[i]) if D.onset[i] > 0 else None) for t, i in zip(arr, who)], -1e9 if tau[sc] is None else tau[sc], o, r)[0])
            g = ref[(ref.scenario == sc) & (ref.order == o) & (ref.rep < N)].sort_values("rep"); b = (100*g.timely/g.slots).to_numpy(); a = np.array(a)
            out["rows"].append(dict(direction=d, scenario=sc, order=o, check=float(a.mean()), study=float(b.mean()), max_abs_diff=float(abs(a-b).max()), se_diff=float((a-b).std(ddof=1)/5))); print(out["rows"][-1], flush=True)
# deliberately broken: window of 0 h (only the onset hour counts) must lower the result
D = pol.data("B", "A_lgb"); Z = [list(map(float, r[:n])) for r, n in zip(D.S, D.hours)]; arr, who = arrivals(np.random.default_rng([2026, 0]), D); mk = lambda: [Pt(int(t), Z[i], int(D.onset[i]) if D.onset[i] > 0 else None) for t, i in zip(arr, who)]
t = json.load(open(f"{W}/queue_tau_AB.json"))["S1"]; out["broken"] = dict(correct=sim(mk(), t, "highest", 0)[0], onset_hour_only=sim(mk(), t, "highest", 0, window=0)[0]); json.dump(out, open(f"{HERE}/../05_Results/queue_check.json", "w"), indent=1); print(out["broken"], known)
