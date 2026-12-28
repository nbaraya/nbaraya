"""All analyses. Usage: 03_analyse.py WORK   -> 05_Results/{results.json,participants.csv,curves.csv,activity.csv}"""
import sys, os, json, itertools, numpy as np, pandas as pd
from scipy.stats import t as tdist
W=sys.argv[1]; O=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","05_Results"); os.makedirs(O,exist_ok=True)
SQI=["template","skew","purity","accel"]; EST=["sub","spec","track","beat"]; KEEP=[1,.9,.8,.7,.6,.5,.4,.3,.2]; B=2000; HI=100
def summ(v,nboot=10000):
    v=np.asarray(v,float); n=len(v); m=v.mean(); h=tdist.ppf(.975,n-1)*v.std(ddof=1)/n**.5
    s=np.array(list(itertools.product([1,-1],repeat=n)),np.int8); p=float((np.abs(s@v)/n>=abs(m)-1e-12).mean())
    b=np.random.default_rng(1).choice(v,(nboot,n)).mean(1)
    return dict(mean=m,ci=[m-h,m+h],boot=list(np.percentile(b,[2.5,97.5])),p=p,n=n,neg=int((v<0).sum()),pos=int((v>0).sum()),min=v.min(),max=v.max(),median=float(np.median(v)))
def order(g,q,e,rng):
    s=-np.abs(g["est_"+e]-g.ecg).values if q=="oracle" else g["sqi_"+q].values
    return np.lexsort((rng.random(len(s)),-s))           # best first
def k_of(n,r): return max(1,int(round(r*n)))
def person(g,q,e,r,rng,random=True):
    """Everything for one person, index, estimator and retained share."""
    x=g.ecg.values; y=g["est_"+e].values; n=len(x); k=k_of(n,r); i=order(g,q,e,rng)[:k]; a=g.activity.values; mu=x.mean()
    o=dict(n=n,kept=k,S=x[i].mean()-mu,M=(y[i]-x[i]).mean(),T=y[i].mean()-mu,T_all=y.mean()-mu,mae=np.abs(y[i]-x[i]).mean(),mae_all=np.abs(y-x).mean(),
      peak=x[i].max()-x.max(),hi=(x[i]>=HI).mean()-(x>=HI).mean(),hi_all=(x>=HI).mean(),ecg_mean=mu,ecg_peak=x.max())
    bet=wit=0
    for c in np.unique(a):
        w=(a==c).mean(); w2=(a[i]==c).mean(); m=x[a==c].mean(); bet+=(w2-w)*m
        if w2: wit+=w2*(x[i][a[i]==c].mean()-m)
    o.update(between=bet,within=wit)
    for name,s in (("activity",a),("accel",np.minimum(4,(g.acc_rms.rank(method="first").values-1)*5//n))):
        num=numy=den=0
        for c in np.unique(s):
            j=i[s[i]==c]
            if len(j): w=(s==c).mean(); num+=w*x[j].mean(); numy+=w*y[j].mean(); den+=w
        o["S_"+name]=num/den-mu; o["T_"+name]=numy/den-mu; o["lost_"+name]=1-den
    if random:
        R=np.argsort(rng.random((B,n)),1)[:,:k]; xs=x[R]; ys=y[R]; o.update(rT=np.abs(ys.mean(1)-mu).mean(),rS=np.abs(xs.mean(1)-mu).mean(),rmae=np.abs(ys-xs).mean(),rpeak=(xs.max(1)-x.max()).mean())
        mask=np.zeros(n); mask[i]=1; f=np.fft.rfft; sh=np.fft.irfft(f(x)*np.conj(f(mask)),n)/k-mu   # every circular shift of the retention pattern
        o.update(shift_absS=np.abs(sh).mean(),shift_p=(np.abs(sh)>=abs(o["S"])-1e-9).mean())
    return o
def run(D,q,e,r,random=True,seed=20261228):
    rng=np.random.default_rng(seed); t=pd.DataFrame([dict(person=p,**person(g,q,e,r,rng,random)) for p,g in D.groupby("person",sort=False)]); return t
def report(t):
    o=dict(primary=summ(t["T"].abs()-t.rT),vs_unfiltered=summ(t["T"].abs()-t.T_all.abs()),S=summ(t.S),absS=float(t.S.abs().mean()),M=summ(t.M),T=summ(t["T"]),T_all=summ(t.T_all),absT=float(t["T"].abs().mean()),absT_random=float(t.rT.mean()),absT_all=float(t.T_all.abs().mean()),
      absM=float(t.M.abs().mean()),absS_random=float(t.rS.mean()),absS_shift=float(t.shift_absS.mean()),absS_vs_shift=summ(t.S.abs()-t.shift_absS),shift_p_below_05=int((t.shift_p<.05).sum()),mae=summ(t.mae),mae_all=summ(t.mae_all),mae_change=summ(t.mae-t.mae_all),
      peak=summ(t.peak),peak_random=float(t.rpeak.mean()),peak_vs_random=summ(t.peak-t.rpeak),hi=summ(t.hi),hi_all=float(t.hi_all.mean()),hi_kept=float((t.hi+t.hi_all).mean()),between=summ(t.between),within=summ(t.within),ecg_mean=summ(t.ecg_mean),
      n_absS_over_3=int((t.S.abs()>3).sum()),n_better_mae_worse_mean=int(((t.mae<t.mae_all)&(t["T"].abs()>t.T_all.abs())).sum()))
    for a in("activity","accel"): o["remedy_"+a]=dict(S=summ(t["S_"+a]),T=summ(t["T_"+a]),absS=float(t["S_"+a].abs().mean()),absT=float(t["T_"+a].abs().mean()),absS_change=summ(t["S_"+a].abs()-t.S.abs()),absT_change=summ(t["T_"+a].abs()-t["T"].abs()),lost=float(t["lost_"+a].mean()),lost_max=float(t["lost_"+a].max()))
    return o
if __name__=="__main__":
    out={}; P=[]; C=[]; Y=[]
    for ds in("dalia","wrist"):
        A=pd.read_pickle(f"{W}/{ds}.pkl"); D=A[A.main].reset_index(drop=True); R=out[ds]=dict(people=D.person.nunique(),windows=len(D),windows_overlapping=len(A),hours=len(D)*8/3600)
        t=run(D,"template","sub",.5); R["primary"]=report(t); t.insert(0,"dataset",ds); P.append(t)
        R["index"]={q:report(run(D,q,"sub",.5)) for q in SQI+["oracle"]}
        R["estimator"]={e:report(run(D,"template",e,.5)) for e in EST}
        for q in SQI+["oracle"]:
            for e in EST:
                for r in KEEP:
                    u=run(D,q,e,r); C.append(dict(dataset=ds,index=q,estimator=e,keep=r,S=u.S.mean(),absS=u.S.abs().mean(),absM=u.M.abs().mean(),absT=u["T"].abs().mean(),mae=u.mae.mean(),rT=u.rT.mean(),primary=(u["T"].abs()-u.rT).mean(),peak=u.peak.mean(),rpeak=u.rpeak.mean(),S_activity=u.S_activity.mean(),S_accel=u.S_accel.mean(),absS_activity=u.S_activity.abs().mean(),absS_accel=u.S_accel.abs().mean()))
        # retention by activity
        rng=np.random.default_rng(20261228); parts=[]
        for q in SQI:
            for p,g in D.groupby("person",sort=False):
                m=np.zeros(len(g),bool); m[order(g,q,"sub",rng)[:k_of(len(g),.5)]]=1
                for c,h in g.assign(m=m,err=(g.est_sub-g.ecg).abs()).groupby("activity"): parts.append(dict(dataset=ds,index=q,person=p,activity=c,n=len(h),kept=h.m.mean(),ecg=h.ecg.mean(),acc=h.acc_rms.mean(),mae=h.err.mean(),share=len(h)/len(g),share_kept=h.m.sum()/m.sum()))
        Y+=parts; y=pd.DataFrame(parts)
        R["activity"]={q:{c.replace(" ","_"):dict(people=len(h),kept=summ(h.kept) if len(h)>1 else dict(mean=float(h.kept.mean())),ecg=float(h.ecg.mean()),acc=float(h.acc.mean()),mae=float(h.mae.mean()),none=int((h.kept==0).sum())) for c,h in y[y["index"]==q].groupby("activity")} for q in SQI}
        # one threshold for everyone
        G={}
        for name,m in (("pooled_median",D.sqi_template>=D.sqi_template.median()),("published",D.sqi_template>=.86),("pooled_accel",D.sqi_accel>=D.sqi_accel.median())):
            u=pd.DataFrame([dict(person=p,cov=m[g.index].mean(),S=g.ecg[m[g.index]].mean()-g.ecg.mean(),T=g.est_sub[m[g.index]].mean()-g.ecg.mean(),T0=g.est_sub.mean()-g.ecg.mean(),mae=(g.est_sub-g.ecg).abs()[m[g.index]].mean()) for p,g in D.groupby("person",sort=False)]); u.insert(0,"rule",name); u.insert(0,"dataset",ds)
            v=u.dropna(); G[name]=dict(coverage=summ(u["cov"]),S=summ(v.S),mae=float(v.mae.mean()),absT=float(v["T"].abs().mean()),absT_all=float(v.T0.abs().mean()),no_windows=int(len(u)-len(v)),coverage_pooled=float(m.mean()))
        R["one_threshold"]=G
        # sensitivity
        Z={"overlapping":A,"without_development":D[~D.person.isin(["D1","D2","W1"])]}
        if ds=="dalia": Z["without_transition"]=D[D.activity!="transition"]
        for f in(2,4,6): Z[f"offset_{f}s"]=A[A.t%8==f]
        for l in(-1,1):
            q=A.copy(); q["ecg"]=q.groupby(["person","record"]).ecg.shift(l); Z[f"reference_shift_{'minus' if l<0 else 'plus'}_2s"]=q[q.main&q.ecg.notna()]
        R["sensitivity"]={k:{a:b for a,b in report(run(z.reset_index(drop=True),"template","sub",.5)).items() if a in("primary","S","mae_change","absT","absT_random")} for k,z in Z.items()}
        # time alignment: lag (s) at which clean windows of the tracked estimate best match the reference
        L=[]
        for (p,r),g in A.groupby(["person","record"]):
            ok=(g.sqi_purity>g.sqi_purity.quantile(.7)).values; e=[np.nanmedian(np.abs(g.est_spec-g.ecg.shift(l))[ok]) for l in range(-15,16)]; L.append(dict(person=p,record=r,lag=int(2*(np.argmin(e)-15)),err=float(min(e)),err0=float(e[15])))
        R["alignment"]=L
        e=(D.ecg-D.ecg_check).abs(); R["label_check"]=dict(within_half_bpm=float((e<=.5).mean()),windows_over_half_bpm=int((e>.5).sum()))   # doubled R peaks give infinite values in a few windows
    json.dump(out,open(f"{O}/results.json","w"),indent=1,default=float); pd.concat(P).to_csv(f"{O}/participants.csv",index=False); pd.DataFrame(C).to_csv(f"{O}/curves.csv",index=False); pd.DataFrame(Y).to_csv(f"{O}/activity.csv",index=False)
