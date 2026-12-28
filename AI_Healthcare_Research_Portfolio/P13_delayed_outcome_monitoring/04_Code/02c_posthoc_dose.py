"""POST HOC (protocol deviation 3). usage: 02c_posthoc_dose.py TMP -> 05_Results/posthoc_lag_dose.json"""
import sys,os,json,zlib,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import simlib as S
TMP=sys.argv[1]; pool=np.load(f"{TMP}/pool_diabetes_0.npz"); o={"captured_by_day_43_among_arriving":{},"p365":{}}
h=np.quantile(np.load(f"{TMP}/sim/diabetes-0-30-event_first-none-cal.npy")[:,:,-1],.9,axis=0)
for l in(1,5,7,10,15):
    f1,f0=S.delay_pmfs("event_first",float(l)); o["captured_by_day_43_among_arriving"][str(l)]=dict(event=float(f1[:44].sum()),nonevent=float(f0[:44].sum()),nonevent_by_75=float(f0[:76].sum()))
for l in(7,10):
    x=S.simulate(pool,2000,30,zlib.crc32(b"dose%d"%l),lag2=float(l),misspec=False)[:,:,-1]; a=(x>h).mean(0)
    o["p365"][str(l)]={m:float(v) for m,v in zip(S.MON,a) if m[:4]!="adj_"}
json.dump(o,open(f"{H}/../05_Results/posthoc_lag_dose.json","w"),indent=1); print(json.dumps(o,indent=1))
