"""Separately written check, plain Python loops, reading the raw psv files. Does not import the study's code.
Usage: independent_check.py WORKDIR. Compares with 05_Results/transfer.json, writes 05_Results/validation.json."""
import sys, os, csv, json, math
import numpy as np, pandas as pd
W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); RES = f"{HERE}/../05_Results"
GAP = {"hourly": 1, "cool1": 2, "cool4": 5, "cool12": 13, "cool24": 25}   # minimum spacing in hours between alerts
def labels(path):
    with open(path) as f: return [int(r["SepsisLabel"]) for r in csv.DictReader(f, delimiter="|")]
def onset_of(lab):
    """None: no sepsis. 'unknown': positive from the first hour. Otherwise the onset hour index."""
    if 1 not in lab: return None
    k = lab.index(1); return "unknown" if k == 0 else k+6
def fire(z, rule, thr):
    out = []; prev = None
    for hour, v in enumerate(z):
        if v < thr: continue
        if prev is not None:
            if rule == "rise":
                if v < z[prev]+math.log(1.5): continue
            elif hour-prev < GAP[rule]: continue
        out.append(hour); prev = hour
    return out
def summarise(pats, rule, thr, budget):
    """pats: list of (scores, onset)."""
    al = hrs = 0; m = []
    for z, o in pats:
        f = fire(z, rule, thr); al += len(f); hrs += len(z)
        if o is not None and o != "unknown": m.append(sum(1 for x in f if o-12 <= x <= o))
    w = 100*al/(hrs/24); keep = 1 if w <= budget else budget/w
    return dict(workload=w, raw=sum(x > 0 for x in m)/len(m), adjusted=sum(1-(1-keep)**x for x in m)/len(m), eligible=len(m))
if __name__ == "__main__":
    out = {"known": {}, "transfer": {}}
    # known answers
    T = {}
    T["hourly"] = fire([0, 1, 1, 0, 1], "hourly", 1) == [1, 2, 4]; T["cool1"] = fire([1]*6, "cool1", 1) == [0, 2, 4]; T["cool4"] = fire([1]*11, "cool4", 1) == [0, 5, 10]
    T["cool12"] = fire([1]*27, "cool12", 1) == [0, 13, 26]; T["rise"] = fire([1, 1.2, 1.41, 1.5, 1.9, 0, 1.9], "rise", 1) == [0, 2, 4]
    T["onset"] = onset_of([0, 0, 1, 1]) == 8 and onset_of([1, 1]) == "unknown" and onset_of([0, 0]) is None
    s = summarise([([0]*10+[5]+[0]*13, 12), ([5]*2+[0]*22, None)], "hourly", 1, 1000); T["summary"] = abs(s["workload"]-150) < 1e-9 and s["raw"] == 1
    s = summarise([([0]*10+[5]+[0]*13, 12), ([5]*2+[0]*22, None)], "hourly", 1, 75); T["thinning"] = abs(s["adjusted"]-0.5) < 1e-9
    out["known"] = T; assert all(T.values()), T
    tr = json.load(open(f"{RES}/transfer.json")); worst = 0
    for s, h in ("AB", "BA"):
        pt = pd.read_parquet(f"{W}/pat_{h}_0.parquet"); pt = pt[pt.split == 2]; sc = pd.read_parquet(f"{W}/scores_{h}_0.parquet"); sc = sc[sc.split == 2].sort_values(["pid", "t"]); col = f"{s}_lgb"
        z = {p: [math.log(max(x, 1e-7)/(1-max(x, 1e-7))) for x in g.astype(float)] for p, g in sc.groupby("pid")[col]}
        pats = []; mism = 0
        for p, name in zip(pt.pid, pt.name): lab = labels(f"{W}/raw/training_set{h}/{name}.psv"); mism += len(lab) != len(z[p]); pats.append((z[p], onset_of(lab)))
        d = f"{s}to{h}"; o = {}
        for a, e in tr[d]["arms"].items(): v = summarise(pats, e["rule"], tr[d]["taus"][a], 20); v["max_abs_diff"] = max(abs(v[x]-e[x]) for x in ("workload", "raw", "adjusted")); worst = max(worst, v["max_abs_diff"]); assert v["eligible"] == e["eligible"]; o[a] = v
        o["primary"] = o["unchanged"]["adjusted"]-o["both"]["adjusted"]; o["length_mismatches"] = mism
        # null: scores shuffled between patients' hours must lose the signal; broken: onset shifted by 48 h must change the result
        rng = np.random.default_rng(3); perm = rng.permutation(len(pats)); a = tr[d]["arms"]["both"]; thr = tr[d]["taus"]["both"]
        o["null_shuffled_onsets"] = float(np.mean([summarise([(x[0], y) for x, y in zip(pats, [pats[i][1] for i in rng.permutation(len(pats))])], a["rule"], thr, 20)["raw"] for _ in range(20)]))
        o["broken_label_as_onset"] = summarise([(x, y-6 if isinstance(y, int) else y) for x, y in pats], a["rule"], thr, 20)["raw"]
        out["transfer"][d] = o; print(d, json.dumps(o, indent=1))
    out["worst_abs_diff"] = worst; print("known answers", T, "worst difference", worst); json.dump(out, open(f"{RES}/validation.json", "w"), indent=1)
