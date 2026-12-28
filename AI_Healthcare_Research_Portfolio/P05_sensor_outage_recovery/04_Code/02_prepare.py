"""Raw files -> one tidy table of 5-minute segments. Usage: 02_prepare.py RAW WORK RESULTS
A segment is a run of readings 4 to 6 minutes apart. A gap is a longer interval. Nothing is filled in.
Participants of Colas and Hall are assigned to training or test by a hash; D1NAMO and BIG IDEAs are test only."""
import sys,glob,os,re,json,hashlib,numpy as np,pandas as pd
RAW,WORK,RES=sys.argv[1:4]; P=[]
def add(ds,pid,t,g):
    d=pd.DataFrame(dict(t=np.asarray(t,float),g=pd.to_numeric(pd.Series(np.asarray(g)).replace({"Low":40,"High":400}),errors="coerce").values)).dropna().sort_values("t").drop_duplicates("t"); d["ds"]=ds; d["pid"]=f"{ds}_{pid}"; P.append(d)
for f in sorted(glob.glob(f"{RAW}/colas/x/S1/case*.csv")):           # clock time only: add a day when the clock goes back
    d=pd.read_csv(f); s=pd.to_timedelta(d.hora).dt.total_seconds().values; day=np.cumsum(np.r_[0,np.diff(s)<0]); add("colas",re.search(r"(\d+)\.csv",f)[1],(s+86400*day)/60,d.glucemia)
h=pd.read_csv(f"{RAW}/hall/s010",sep="\t",compression="gzip")
for i,d in h.groupby("subjectId"): add("hall",i,pd.to_datetime(d.InternalTime).values.astype("datetime64[s]").astype(float)/60,d.GlucoseValue)
for f in sorted(glob.glob(f"{RAW}/big/Dexcom_*.csv")):
    d=pd.read_csv(f); d=d[d["Event Type"]=="EGV"]; add("bigideas",f[-7:-4],pd.to_datetime(d.iloc[:,1]).values.astype("datetime64[s]").astype(float)/60,d["Glucose Value (mg/dL)"])
for f in sorted(glob.glob(f"{RAW}/d1/*glucose.csv")):                  # mmol/L; finger-stick rows dropped
    d=pd.read_csv(f); d=d[d.type=="cgm"]; add("d1namo",re.search(r"__(\d+)__",f)[1],pd.to_datetime(d.date+" "+d.time).values.astype("datetime64[s]").astype(float)/60,d.glucose*18.018)
a=pd.concat(P,ignore_index=True); dt=a.groupby("pid").t.diff(); a["dt"]=dt
short=(dt<4); print("intervals <4 min:",int(short.sum())); a["seg"]=(dt.isna()|(dt>6)|short).cumsum()
hsh=lambda p:int(hashlib.sha256(("P05"+p).encode()).hexdigest(),16)%100
a["split"]=["train" if d in("colas","hall") and hsh(p)<50 else "test" for d,p in zip(a.ds,a.pid)]
a.to_pickle(f"{WORK}/tidy.pkl"); n=a.groupby("seg").size(); a["n"]=a.seg.map(n)
o={}
for (d,s),x in a.groupby(["ds","split"]):
    q=x.groupby("pid"); ga=x.dt[(x.dt>7.5)]
    o[f"{d}_{s}"]=dict(participants=int(x.pid.nunique()),readings=len(x),median_days=float((q.t.max()-q.t.min()).median()/1440),mean=float(x.g.mean()),sd=float(x.g.std()),below70=float((x.g<70).mean()),above180=float((x.g>180).mean()),
      gaps=int(len(ga)),gaps_10_180=int(((ga>=12)&(ga<=185)).sum()),gap_minutes_quartiles=[float(v) for v in ga.quantile([.25,.5,.75])] if len(ga) else [],participants_with_gap=int(x.pid[x.dt>7.5].nunique()),longest_run_h=float(q.n.max().median()/12))
json.dump(o,open(f"{RES}/data_summary.json","w"),indent=1); print(json.dumps(o,indent=0))
