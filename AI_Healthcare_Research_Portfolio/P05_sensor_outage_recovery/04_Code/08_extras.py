"""Small derived numbers used in the text. Usage: 08_extras.py WORK RESULTS"""
import sys,json,pandas as pd
W,O=sys.argv[1:3]; a=pd.read_pickle(f"{W}/tidy.pkl"); t=a[a.split=="train"]; q=t.groupby("pid").t
s=json.load(open(f"{O}/data_summary.json")); s.update(train_n=int(t.pid.nunique()),train_readings=len(t),train_days=float((q.max()-q.min()).median()/1440),train_mean=float(t.g.mean()),train_sd=float(t.g.std())); json.dump(s,open(f"{O}/data_summary.json","w"),indent=1)
r=json.load(open(f"{O}/results.json")); r["rapid_share"]=r["L12_gb_60_30_rapid"]["episodes"]/r["primary"]["episodes"]; json.dump(r,open(f"{O}/results.json","w"),indent=0)
p=json.load(open(f"{O}/posthoc.json")); p["hold_back_one_minus_none"]["abs"]=abs(p["hold_back_one_minus_none"]["est"]); json.dump(p,open(f"{O}/posthoc.json","w"),indent=1)
