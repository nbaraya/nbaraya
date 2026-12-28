"""Do features use the future? Cut 200 records per hospital at a random hour, rebuild features from the cut record alone, compare the last row with the full-record features.
A deliberately broken feature set (built from reversed records) must fail. Usage: leakage_check.py WORKDIR"""
import sys, os, json, importlib
import numpy as np, pandas as pd
W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE}/../04_Code"); prep = importlib.import_module("01_prepare"); rng = np.random.default_rng(5); out = {}
for s in "AB":
    X = pd.read_parquet(f"{W}/{s}.parquet"); P = pd.read_parquet(f"{W}/{s}_pat.parquet"); bad = broken = 0
    for r in P.iloc[rng.choice(len(P), 200, replace=False)].itertuples():
        d = pd.read_csv(f"{W}/raw/training_set{s}/{r.name}.psv", sep="|"); c = int(rng.integers(1, len(d)+1)); full = X.iloc[r.first+c-1].drop(["pid", "t", "y"]).to_numpy(np.float64)
        f = lambda q: prep.features(q.reset_index(drop=True), np.zeros(len(q), int), np.arange(len(q))).iloc[-1].to_numpy(np.float64)
        bad += not np.allclose(f(d.iloc[:c]), full, rtol=1e-4, atol=1e-4, equal_nan=True); broken += not np.allclose(f(d.iloc[::-1]), full, rtol=1e-4, atol=1e-4, equal_nan=True)
    out[s] = dict(records=200, differ_when_future_removed=int(bad), differ_when_deliberately_broken=int(broken)); print(s, out[s])
json.dump(out, open(f"{HERE}/../05_Results/leakage.json", "w"), indent=1)
