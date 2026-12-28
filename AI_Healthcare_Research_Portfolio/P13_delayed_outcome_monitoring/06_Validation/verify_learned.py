"""Slow, separately written version of the learned-delay CUSUM and O:E on two small streams, plus estimator checks. usage: TMP"""
import sys,os,json,math,importlib.util,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); TMP=sys.argv[1]; sys.path.insert(0,f"{H}/../04_Code"); import simlib as S
sp=importlib.util.spec_from_file_location("L",f"{H}/../04_Code/02d_posthoc_learned_delay.py"); L=importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
exec(open(f"{H}/verify.py").read().split("def slow(")[0].split("from collections")[1].join(["from collections",""]))      # LP, cdf_delay only
res={}; pool=np.load(f"{TMP}/pool_diabetes_0.npz"); kw=dict(OR=1.5,lag2=15.0)
fast=S.simulate(pool,2,6,99,hook=L.hook,**kw); cell,day,y,p,D,ns=S.simulate(pool,2,6,99,return_patients=True,**kw)
true={v:[cdf_delay("event_first",v,a) for a in range(121)] for v in(0,1)}
def est(rec,t,v):
    if t<120: return true[v]
    F=[1.]*121
    for a in range(119,-1,-1):
        b=a+1; el=[r for r in rec if r[1]==v and t-59<=r[0]+b<=t and r[3]<=b]; F[a]=F[b]*(1-(sum(r[3]==b for r in el)/len(el) if el else 0))
    return F
mx=0
for s in range(2):
    rec=[(int(d),int(a),float(b),int(c)) for ce,d,a,b,c in zip(cell,day,y,p,D) if ce//515==s]; prev=0;cs=0;run=[-1,-1]
    for t in range(515):
        Fe,Fn=est(rec,t,1),est(rec,t,0); tot=0;O=0;E=0
        for d,yy,pp,DD in rec:
            if d>t: continue
            o=1.5*pp/(1-pp); q=o/(1+o); age=t-d; a=min(age,120)
            if DD<=age: tot+=math.log(q/pp) if yy else math.log((1-q)/(1-pp))
            else: s1,s0=1-.9*Fe[a],1-.95*Fn[a]; tot+=math.log((q*s1+(1-q)*s0)/(pp*s1+(1-pp)*s0))
            if age<60: O+=yy*(DD<=age); E+=pp*.9*Fe[age]
        cs=max(0,cs+tot-prev); prev=tot
        if t>=150:
            run=[max(run[0],cs),max(run[1],O/E if E>0 else 0)]; mx=max(mx,abs(run[0]-fast[s,0,t-150]),abs(run[1]-fast[s,1,t-150]))
res["learned_reimplementation"]=dict(passed=bool(mx<2e-3),max_abs_diff=float(mx))
# estimator recovers the truth from truncated data where a naive empirical distribution of recent cohorts does not
rng=np.random.default_rng(3); n=400; s_=np.repeat(np.arange(515),n); d_=np.minimum(120,rng.integers(1,31,len(s_))+np.rint(rng.gamma(25/16,16/5,len(s_)))).astype(int)
N=np.bincount(s_*121+d_,minlength=515*121).reshape(1,515,121).astype(np.float32); F=L.learn(N)[0,300]; t_=np.cumsum(S.delay_pmfs("event_first",5.)[0]); k=(s_>240)&(s_<=300)&(s_+d_<=300); nv=np.array([(d_[k]<=a).mean() for a in range(121)])
res["truncation_corrected"]=dict(passed=bool(abs(F-t_).max()<.02 and abs(nv-t_).max()>.05),max_error=float(abs(F-t_).max()),naive_max_error=float(abs(nv-t_).max()))
N2=N.copy()
for s in range(302): N2[0,s,max(0,301-s):]=0          # erase everything arriving after day 300
res["uses_only_past_labels"]=dict(passed=bool(np.allclose(L.learn(N2)[0,300],F)))
json.dump(res,open(f"{H}/verification_learned.json","w"),indent=1); print(json.dumps(res,indent=1))
