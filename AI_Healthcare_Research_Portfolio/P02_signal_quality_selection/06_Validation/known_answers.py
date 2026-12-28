"""Known-answer, null and deliberately broken cases, run on the study's own functions. Usage: known_answers.py WORK"""
import sys, os, json, numpy as np, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,f"{H}/../04_Code"); W=sys.argv[1]
import importlib; A=importlib.import_module("03_analyse"); from common import *
r=np.random.default_rng(3); T=[]; ok=lambda n,v,c: (T.append(dict(test=n,value=round(float(v),3),passed=bool(c))),print(T[-1]))
# signals
t=np.arange(0,120,1/64); n=57
def pulse(b): p=(t*b/60)%1; return np.exp(-((p-.2)/.08)**2)+.35*np.exp(-((p-.5)/.12)**2)
q=table(pulse(75)+.01*r.normal(size=len(t)),.002*r.normal(size=(len(t),3)),np.full(n,75.))
for e in("sub","spec","track","beat"): ok(f"clean pulse at 75 bpm, {e} estimate",np.median(q["est_"+e]),abs(np.median(q["est_"+e])-75)<1.5)
ok("clean pulse, template score",np.median(q["sqi_template"]),np.median(q["sqi_template"])>.95)
z=table(r.normal(size=len(t)),.002*r.normal(size=(len(t),3)),np.full(n,75.)); ok("white noise, template score",np.median(z["sqi_template"]),np.median(z["sqi_template"])<.5)
a=np.zeros((len(t),3)); a[:,0]=.5*np.sin(2*np.pi*110/60*t)
m=table(.8*pulse(75)+1.0*np.sin(2*np.pi*110/60*t),a,np.full(n,75.)); ok("motion at 110 bpm stronger than pulse at 75: plain peak follows motion",np.median(m["est_spec"]),abs(np.median(m["est_spec"])-110)<2); ok("same signal: motion subtraction recovers pulse",np.median(m["est_sub"]),abs(np.median(m["est_sub"])-75)<2)
rp=np.cumsum(np.full(200,60/80)); ok("ECG window rate from beats at 80 bpm",np.nanmean(ecg_windows(rp,50)),abs(np.nanmean(ecg_windows(rp,50))-80)<1e-6)
# analysis: toy person with a hand-worked answer
def toy(x,y,s,act): return pd.DataFrame(dict(person="A",ecg=x,est_sub=y,sqi_template=s,activity=act,acc_rms=np.arange(len(x))*1.))
g=toy([60.,60,100,100],[61.,61,90,90],[4.,3,2,1],["r","r","e","e"]); o=A.person(g,"template","sub",.5,r)
ok("toy: selection error = 60-80",o["S"],abs(o["S"]+20)<1e-9); ok("toy: measurement error = +1",o["M"],abs(o["M"]-1)<1e-9); ok("toy: total = 61-80",o["T"],abs(o["T"]+19)<1e-9); ok("toy: all of it between activities",o["between"],abs(o["between"]+20)<1e-9 and abs(o["within"])<1e-9); ok("toy: exact random deletion |T| (mean over 6 pairs)",o["rT"],abs(o["rT"]-np.mean([abs(np.mean(p)-80) for p in __import__("itertools").combinations([61,61,90,90],2)]))<.5)
g2=toy([60.,60,100,100],[60.,60,100,100],[4.,1,3,2],["r","r","e","e"]); g2.loc[1,"ecg"]=60; o=A.person(g2,"template","sub",.5,r); ok("toy: balanced retention gives zero selection",o["S"],abs(o["S"])<1e-9)
# real tables with altered indices
D=pd.read_pickle(f"{W}/dalia.pkl"); D=D[D.main].reset_index(drop=True); D["sqi_x"]=0.
null=[]
for i in range(20): D["sqi_x"]=r.random(len(D)); u=A.run(D,"x","sub",.5,seed=i); null.append((u.S.mean(),(u["T"].abs()-u.rT).mean()))
null=np.array(null); ok("null index (random numbers), mean selection error over 20 draws",null[:,0].mean(),abs(null[:,0].mean())<.15); ok("null index, mean primary contrast",null[:,1].mean(),abs(null[:,1].mean())<.15)
D["sqi_x"]=-D.ecg; u=A.run(D,"x","sub",.5); ok("broken index that rejects high heart rates: selection strongly negative",u.S.mean(),u.S.mean()<-5)
D["sqi_x"]=D.sqi_template; b=A.run(D,"x","sub",.5); D["sqi_x"]=np.r_[D.sqi_template.values[7:],D.sqi_template.values[:7]]; D2=D.copy(); D2["sqi_x"]=D.groupby("person").sqi_template.transform(lambda v:r.permutation(v.values)); c=A.run(D2,"x","sub",.5); ok("index shuffled within person: selection vanishes",c.S.mean(),abs(c.S.mean())<.6); ok("identity S + M = T, largest gap",(b.S+b.M-b["T"]).abs().max(),(b.S+b.M-b["T"]).abs().max()<1e-9); ok("identity between + within = S, largest gap",(b.between+b.within-b.S).abs().max(),(b.between+b.within-b.S).abs().max()<1e-9)
E2=D.copy(); E2["ecg"]=D.groupby("person").ecg.transform(lambda v:np.r_[v.values[len(v)//2:],v.values[:len(v)//2]]); m0=(D.est_sub-D.ecg).abs().mean(); m1=(E2.est_sub-E2.ecg).abs().mean(); ok("broken alignment (reference moved by half a session): error rises",m1-m0,m1>m0+1)
ok("sign-flip p for 15 equal positive values = 2/2^15",A.summ(np.ones(15)+1e-6*np.arange(15))["p"]*2**15,abs(A.summ(np.ones(15)+1e-6*np.arange(15))["p"]*2**15-2)<1e-6)
json.dump(dict(tests=T,passed=sum(x["passed"] for x in T),total=len(T)),open(f"{H}/../05_Results/known.json","w"),indent=1); print(sum(x["passed"] for x in T),"of",len(T))
