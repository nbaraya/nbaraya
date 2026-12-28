"""Independent checks. Patient-by-patient loops written from PROTOCOL.md; shares only the raw patient records with simlib.
usage: verify.py TMP"""
import sys,os,json,math,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","04_Code")); import simlib as S
TMP=sys.argv[1]; res={}; ok=lambda n,c,**k: (res.__setitem__(n,dict(passed=bool(c),**k)),print(n,"PASS" if c else "FAIL",k))
from collections import defaultdict
from scipy import stats
def lagp(l,mean=5.,sd=4.):
    f=lambda x: stats.gamma.cdf(x,(mean/sd)**2,scale=sd*sd/mean) if x>0 else 0.
    return f(l+.5)-f(l-.5)
LP=[lagp(l) for l in range(200)]
def cdf_delay(proc,y,a):
    """P(delay<=a | label arrives), by direct summation"""
    if a>=120: return 1.
    lc=lambda x: sum(LP[:x+1]) if x>=0 else 0.
    if proc=="same_delay" or (proc=="event_first" and y==1): return sum(lc(a-t) for t in range(1,31))/30
    if y==0: return lc(a-30)
    X=[lagp(l,20.,10.) for l in range(200)]; return sum(X[j]*lc(a-30-j) for j in range(0,a-29)) if a>=30 else 0.
def slow(records,proc,M):
    """records: list of (day,y,p,D) for ONE stream -> dict monitor -> list of 515 daily statistics"""
    Fe=[cdf_delay(proc,1,a) for a in range(121)]; Fn=[cdf_delay(proc,0,a) for a in range(121)]
    sc=[]; 
    for d,y,p,D in records:
        o=p/(1-p)*1.5; q=o/(1+o); sc.append((q, math.log(q/p) if y else math.log((1-q)/(1-p))))
    totals={k:[0.]*515 for k in("o","c","m","a")}; oe={k:[0.]*515 for k in("o","c","m","a")}
    for (d,y,p,D),(q,w) in zip(records,sc):
        for t in range(d,515):
            age=t-d; aa=min(age,120)
            totals["o"][t]+=w
            if D<=age: totals["c"][t]+=w; totals["a"][t]+=w
            else:
                s1=1-.9*Fe[aa]; s0=1-.95*Fn[aa]
                totals["a"][t]+=math.log((q*s1+(1-q)*s0)/(p*s1+(1-p)*s0))
            if age>=M and D<=M: totals["m"][t]+=w
    for t in range(140,515):
        A=[r for r in records if t-59<=r[0]<=t]; B=[r for r in records if t-M-59<=r[0]<=t-M]
        n=lambda x,y: x/y if y>0 else 0
        oe["o"][t]=n(sum(r[1] for r in A),sum(r[2] for r in A))
        C=[r for r in A if r[3]<=t-r[0]]; oe["c"][t]=n(sum(r[1] for r in C),sum(r[2] for r in C))
        oe["a"][t]=n(sum(r[1] for r in C),sum(r[2]*.9*Fe[t-r[0]] for r in A))
        C=[r for r in B if r[3]<=M]; oe["m"][t]=n(sum(r[1] for r in C),sum(r[2] for r in C))
    out=[]
    for k in "ocma":
        s=0.;prev=0.;L=[]
        for t in range(515): s=max(0.,s+totals[k][t]-prev); prev=totals[k][t]; L.append(s)
        out.append(L)
    return out+[oe[k] for k in "ocma"]
idx=[0,1,2,3,6,7,8,9]
# 1. same patient records, two implementations, all three label processes, with drift
for proc in("event_first","same_delay","event_late"):
    pool=np.load(f"{TMP}/pool_diabetes_0.npz"); kw=dict(proc=proc,OR=1.5,lag2=9.0)
    cell,day,y,p,D,ns=S.simulate(pool,2,6,77,return_patients=True,**kw); fast=S.simulate(pool,2,6,77,**kw)
    M=max(next(a for a in range(121) if cdf_delay(proc,yy,a)>=.95) for yy in(0,1)); mx=0
    for s in range(2):
        rec=[(int(d),int(a),float(b),int(c)) for ce,d,a,b,c in zip(cell,day,y,p,D) if ce//515==s]
        sl=np.maximum.accumulate(np.array(slow(rec,proc,M))[:,150:],1); mx=max(mx,np.abs(sl-fast[s,idx]).max())
    ok(f"reimplementation_{proc}",mx<1e-4 and M==S.maturity_M(proc),max_abs_diff=float(mx),M=M)
# 2. simulator facts by moments
pool=np.load(f"{TMP}/pool_diabetes_0.npz")
cell,day,y,p,D,ns=S.simulate(pool,100,30,5,OR=1.5,return_patients=True); pre=day<150
q=1/(1+(1-p)/p/1.5); exp_post=(pool["y"].mean()+((1-pool["y"])*((1/(1+(1-pool["p"])/pool["p"]/1.5)-pool["p"])/(1-pool["p"]))).mean())
ok("event_rate_post_change",abs(y[~pre].mean()-exp_post)<4*(exp_post*(1-exp_post)/(~pre).sum())**.5,observed=float(y[~pre].mean()),expected=float(exp_post))
ok("never_arrive",abs((D[(y==1)]>=999).mean()-.10)<.005 and abs((D[y==0]>=999).mean()-.05)<.002)
ok("mean_delays",abs(D[(y==1)&(D<999)].mean()-20.5)<.15 and abs(D[(y==0)&(D<999)].mean()-35.)<.05,event=float(D[(y==1)&(D<999)].mean()),nonevent=float(D[(y==0)&(D<999)].mean()))
# 3. known answers
c0,d0=np.arange(515),np.arange(515); pz=np.full(515,.1); one=np.ones(515,int); zero=np.zeros(515,int); f1,f0=S.delay_pmfs("event_first",5.)
def mon(y,p,D,a1=1.,a0=1.,imm=False):
    s=(np.zeros(121),np.zeros(121)) if imm else (1-a1*np.cumsum(f1),1-a0*np.cumsum(f0)); F=np.ones(121) if imm else a1*np.cumsum(f1)
    return S.monitors(1,c0,d0,y,p,D,0 if imm else 43,[s]*3,F)[0]
r=mon(one,pz,zero,imm=True)
ok("no_delay_all_strategies_equal_oracle",np.allclose(r[1:4],r[0],atol=1e-4) and np.allclose(r[7:10],r[6]),oe=float(r[6,0]))
ok("known_OE_10",abs(r[6,-1]-10)<1e-5)
w=math.log((.1/.9*1.5)/(1+.1/.9*1.5)/.1); ok("known_cusum_all_events",abs(r[0,-1]-515*w)<1e-2,value=float(r[0,-1]),expected=515*w)
r=mon(zero,pz,zero,imm=True); ok("no_events_never_alarm",r[[0,1,2,3,6,7,8,9]].max()<=1e-9)
# 4. deliberately broken input: label times leaked to 0 while charts assume delay -> adjusted chart must differ from oracle
rng=np.random.default_rng(1); yy=(rng.random(515)<.1).astype(int); Dd=np.where(yy==1,10,35)
ok("broken_future_labels_detected",np.abs(mon(yy,pz,zero)[1]-mon(yy,pz,Dd)[1]).max()>1e-3)
bad=mon(yy,1-pz,Dd); ok("broken_inverted_predictions_change_result",np.abs(bad[0]-mon(yy,pz,Dd)[0]).max()>1e-3)
# 5. identity: assuming the same delay (and missingness) for both outcomes turns the adjusted chart into the complete-case chart
s=1-.93*np.cumsum(f1); r=S.monitors(1,c0,d0,yy,pz,Dd,43,[(s,s)]*3,.93*np.cumsum(f1))[0]
ok("same_delay_likelihood_equals_complete_case",np.allclose(r[3],r[1],atol=1e-4))
# 6. likelihood martingale: E0[exp(total LLR)]=1 for a single cohort at every age (exact enumeration)
p_=.13; o=p_/(1-p_)*1.5; q_=o/(1+o); mxe=0
for a in range(0,121,5):
    F1,F0=.9*np.cumsum(f1)[a],.95*np.cumsum(f0)[a]; e=p_*F1*(q_/p_)+(1-p_)*F0*((1-q_)/(1-p_)); P=p_*(1-F1)+(1-p_)*(1-F0); Q=q_*(1-F1)+(1-q_)*(1-F0); mxe=max(mxe,abs(e+P*Q/P-1))
ok("likelihood_ratio_mean_one",mxe<1e-12,max_dev=mxe)
# 7. results recomputed from saved streams by a different route (added once results exist)
RJ=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","05_Results","results.json")
if os.path.exists(RJ):
    R=json.load(open(RJ)); g=lambda n: np.load(f"{TMP}/sim/{n}.npy",mmap_mode="r")
    def limit(x): z=sorted(map(float,x)); k=.9*(len(z)-1); i=int(k); return z[i]+(k-i)*(z[i+1]-z[i])
    def dt(series,h):
        lo=int(np.searchsorted(series,h,side="right")); return min(lo+1,365)      # running max is sorted: binary search
    base="diabetes-0-30-event_first-"; n0=g(base+"none-cal"); al=g(base+"step15-alt"); d={}
    for m in range(10):
        h=limit(n0[:,m,-1]); d[m]=[dt(al[i,m],h) for i in range(len(al))]
        a=R["main"]["diabetes|0|30|event_first|step15"][S.MON[m]]["rmdt"]; ok(f"rmdt_{S.MON[m]}",abs(np.mean(d[m])-a)<1e-6,verify=float(np.mean(d[m])),results=a)
    pc=float(np.mean(np.array(d[2])-np.array(d[3]))); ok("primary_contrast",abs(pc-R["primary"]["estimate"])<1e-6,verify=pc,results=R["primary"]["estimate"])
    # fresh, fully independent streams through the slow implementation (small n, low volume): checks the direction and rough size
    for s in("vol_up","faster","asc_up","slower"):
        x=g(base+s+"-alt")
        for m in(1,2,3):
            f=float(np.mean([x[i,m,-1]>limit(n0[:,m,-1]) for i in range(len(x))])); a=R["main"][f"diabetes|0|30|event_first|{s}"][S.MON[m]]["p365"]; ok(f"fap_{s}_{S.MON[m]}",abs(f-a)<1e-9,verify=f,results=a)
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"verification.json"),"w"),indent=1)
print(sum(v["passed"] for v in res.values()),"/",len(res))
