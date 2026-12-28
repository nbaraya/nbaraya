"""Post hoc analyses, chosen after the results were seen (logged in PROTOCOL.md). Usage: 04_posthoc.py WORK"""
import sys, os, json, numpy as np, pandas as pd, importlib
A=importlib.import_module("03_analyse"); W=sys.argv[1]; out={}
for ds in("dalia","wrist"):
    D=pd.read_pickle(f"{W}/{ds}.pkl"); D=D[D.main].reset_index(drop=True); R=out[ds]={}
    for e in A.EST:
        t=A.run(D,"template",e,.5); a=t["T"].abs(); r=R[e]={}
        r["discarded_minus_retained_ecg"]=A.summ(-t.S*t.n/(t.n-t.kept))            # reference heart rate of discarded minus retained windows
        r["measurement_change"]=A.summ(t.M-t.T_all)                                # signed measurement error, filtered minus unfiltered
        for w in("activity","accel"): r[f"weighted_{w}_vs_unfiltered"]=A.summ(t["T_"+w].abs()-t.T_all.abs())
        l=np.array([(a-t.rT).drop(i).mean() for i in t.index]); r["primary_leave_one_out"]=[l.min(),l.max()]
        l=np.array([t.S.drop(i).mean() for i in t.index]); r["S_leave_one_out"]=[l.min(),l.max()]
        r["mae_better"]=int((t.mae<t.mae_all).sum()); r["mean_worse"]=int((a>t.T_all.abs()).sum()); r["corr_ecg_mean_absT"]=float(np.corrcoef(t.ecg_mean,a)[0,1])
    # within the person: does the reference heart rate predict rejection once movement is held fixed?
    v=[]
    for p,g in D.groupby("person"):
        q=g.acc_rms.rank(pct=True); k=(g.sqi_template.rank(method="first")>len(g)/2); b=np.minimum(9,(q*10).astype(int)); d=[]; w=[]
        for _,h in g.assign(k=k).groupby(b):
            if 0<h.k.sum()<len(h): d.append(h.ecg[~h.k].mean()-h.ecg[h.k].mean()); w.append(len(h))
        v.append(np.average(d,weights=w))
    R["discarded_minus_retained_same_movement"]=A.summ(v)
json.dump(out,open(f"{A.O}/posthoc.json","w"),indent=1,default=float)
for ds in out:
    for k,v in out[ds].items(): print(ds,k,{a:(round(b["mean"],2),[round(x,2) for x in b["ci"]],b["neg"],b["pos"]) if isinstance(b,dict) else b for a,b in v.items()} if "mean" not in v else (v["mean"],v["ci"],v["neg"]))
