"""Simulated shared review queue fed with real model scores (target test split). Usage: 04_queue.py WORKDIR DIRECTION(AB|BA) [replicates main] [replicates other]
Time step 1 h. At each hour: departures and arrivals, queue entry, then one review per available slot."""
import sys, os, json, importlib
from common import *
pol = importlib.import_module("03_policies"); ORDERS = ["highest", "rise", "never", "wait", "hybrid", "random", "oracle"]
CENSUS, BURN, DAYS, LOCK = 120, 14*24, 60*24, 4
def rise6(S):
    """logit now minus logit 6 h earlier, or minus the first available score."""
    q = np.arange(S.shape[1])-6; return S-S[:, np.maximum(q, 0)]
def arrivals(rng, D, census=CENSUS):
    """Resample patients, then draw Poisson arrivals. Returns arrival hours and patient rows (in the resample)."""
    b = rng.integers(0, len(D.S), len(D.S)); lam = census/D.hours[b].mean(); n = rng.poisson(lam, BURN+DAYS); a = np.repeat(np.arange(BURN+DAYS), n); return a, b[rng.integers(0, len(b), len(a))]
def slots_at(t, cap): return int(np.floor((t+1)*cap)-np.floor(t*cap))
def simulate(D, G, arr, who, tau, order, cap, rng, trace=None):
    """One replicate, one order. G: rise matrix. Returns summary counts over the measured period."""
    n = len(arr); H = D.hours[who]; on = np.where(D.elig[who], D.onset[who], -10**6); inq = np.zeros(n, bool); since = np.zeros(n, int); last = np.full(n, -10**6); nrev = np.zeros(n, int); timely = np.zeros(n, bool)
    out = dict(slots=0, used=0, timely=0, distinct=0, wait=0, qlen=0); lo = 0; ends = arr+H; act = np.zeros(0, int); nxt = 0
    for t in range(BURN+DAYS):
        act = act[ends[act] > t]
        while nxt < n and arr[nxt] == t: act = np.append(act, nxt); nxt += 1
        c = slots_at(t, cap); m = t >= BURN; out["slots"] += c*m
        if not len(act): continue
        age = t-arr[act]; s = D.S[who[act], age]; new = ~inq[act] & (s >= tau) & (t-last[act] > LOCK); inq[act[new]] = True; since[act[new]] = t
        w = inq[act]; q = act[w]; out["qlen"] += len(q)*m
        if not c or not len(q): continue
        sc = s[w]; tie = rng.random(len(q)); k = age[w]
        if order == "highest": key = (sc,)
        elif order == "rise": key = (G[who[q], k],)
        elif order == "never": key = (nrev[q] == 0, sc)
        elif order == "wait": key = (-since[q],)
        elif order == "hybrid": key = (sc+1.0*(nrev[q] == 0)+0.5*G[who[q], k]+0.05*(t-since[q]),)
        elif order == "random": key = (np.zeros(len(q)),)
        else: need = (k >= on[q]-12) & (k <= on[q]) & ~timely[q]; key = (need, np.where(need, k-on[q], 0))
        for i in np.lexsort((tie,)+key[::-1])[::-1][:c]:
            j = q[i]; hit = (k[i] >= on[j]-12) & (k[i] <= on[j]) & ~timely[j]
            if hit: timely[j] = True
            if m: out["used"] += 1; out["timely"] += int(hit); out["distinct"] += int(nrev[j] == 0); out["wait"] += t-since[j]
            inq[j] = False; last[j] = t; nrev[j] += 1
            if trace is not None: trace.append((t, int(j), bool(hit)))
    # eligible sepsis patients whose window lies in the measured period
    e = D.elig[who] & (arr+on >= BURN) & (arr+on < BURN+DAYS); out["eligible"] = int(e.sum()); out["eligible_timely"] = int((e & timely).sum()); return out
if __name__ == "__main__":
    W, d = sys.argv[1:3]; N1 = int(sys.argv[3]) if len(sys.argv) > 3 else 200; N2 = int(sys.argv[4]) if len(sys.argv) > 4 else 100; s, h = d; col = f"{s}_lgb"
    Ds, Dl, Dt = pol.data(s, col, 0, 1), pol.data(h, col, 0, 1), pol.data(h, col, 0, 2); T = grid_for(Ds, Dl); q = RULES.index("cool4")
    def budget_tau(D, B): w = [2400*alerts(D, "cool4", x)[0].sum()/D.hours.sum() for x in T]; return float(T[int(np.argmax(np.array(w) <= B))])
    TAU = dict(S1=budget_tau(Ds, 40), S2=budget_tau(Dl, 40), S3=-np.inf); G = rise6(Dt.S); rows = []
    for cap, N in ((1.0, N1), (0.5, N2), (2.0, N2)):
        for r in range(N):
            for sc, tau in TAU.items():
                arr, who = arrivals(np.random.default_rng([2026, r]), Dt)
                for o in ORDERS: rows.append(dict(direction=f"{s}to{h}", capacity=cap, scenario=sc, order=o, rep=r, **simulate(Dt, G, arr, who, tau, o, cap, np.random.default_rng([99, r]))))
            if r % 20 == 0: print(d, cap, r, flush=True)
    pd.DataFrame(rows).to_parquet(f"{W}/queue_{d}.parquet"); json.dump({k: (None if np.isinf(v) else v) for k, v in TAU.items()}, open(f"{W}/queue_tau_{d}.json", "w"))
