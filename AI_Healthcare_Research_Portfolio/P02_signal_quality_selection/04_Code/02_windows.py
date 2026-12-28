"""Build one table of 8-second windows (2-second step) per person. Usage: 02_windows.py WORK [subset]"""
import sys, warnings, numpy as np, pandas as pd, wfdb
from scipy.signal import resample_poly
from common import *
warnings.filterwarnings("ignore",category=DeprecationWarning)
# Both sensors record reflected light, which falls at systole, so the trace is inverted to put pulses upward.
W=sys.argv[1]; sub=sys.argv[2].split(",") if len(sys.argv)>2 else None; out=[]
NAME={0:"transition",1:"sitting",2:"stairs",3:"table soccer",4:"cycling",5:"driving",6:"lunch",7:"walking",8:"working"}
for k in range(1,16):
    if sub and f"D{k}" not in sub: continue
    d=np.load(f"{W}/dalia/S{k}.npz"); acc=resample_poly(d["acc"],2,1,axis=0); T=pd.DataFrame(table(-d["ppg"],acc,d["hr"]))
    a=d["act"]; T["activity"]=[NAME[int(np.bincount(a[int(t*4):int(t*4)+32].astype(int)).argmax())] for t in T.t]
    T.insert(0,"person",f"D{k}"); T.insert(1,"record","session"); T["ecg_check"]=ecg_windows(d["rp"]/700,len(T)); out.append(T)
D=pd.concat(out) if out else None; out=[]
for r in open(f"{W}/wrist/RECORDS").read().split():
    p="W"+r[1]
    if sub and p not in sub: continue
    s=wfdb.rdrecord(f"{W}/wrist/{r}"); c={n:s.p_signal[:,i] for i,n in enumerate(s.sig_name)}; an=wfdb.rdann(f"{W}/wrist/{r}","atr").sample/256
    v=~np.isnan(c["wrist_ppg"]); m=len(v) if v.all() else np.argmin(v); assert not v[m:].any()   # wrist channels end up to 1 s before the ECG
    ppg=-resample_poly(c["wrist_ppg"][:m]-c["wrist_ppg"][:m].mean(),1,4); acc=np.stack([resample_poly((lambda z:z-z.mean())(c[f"wrist_wide_range_accelerometer_{x}"][:m]),1,4) for x in "xyz"],1)/9.81
    n=(len(ppg)-512)//128+1; T=pd.DataFrame(table(ppg,acc,ecg_windows(an,n)))
    T["activity"]=r[3:].replace("_"," "); T.insert(0,"person",p); T.insert(1,"record",r); T["ecg_check"]=T.ecg; out.append(T)
X=pd.concat(out) if out else None
for n,q in (("dalia",D),("wrist",X)):
    if q is None: continue
    q=q.reset_index(drop=True); q["main"]=q.t%WIN==0; miss=q.ecg.isna(); print(n,len(q),"windows; without reference",miss.sum(),"; people",q.person.nunique()); q[~miss].to_pickle(f"{W}/{n}{'_dev' if sub else ''}.pkl")
