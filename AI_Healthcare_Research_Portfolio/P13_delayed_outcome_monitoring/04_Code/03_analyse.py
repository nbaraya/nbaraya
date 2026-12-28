"""usage: 03_analyse.py TMP  -> 05_Results/results.json, 08_Tables/*.csv"""
import sys,os,json,glob,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import simlib as S
TMP=sys.argv[1]; B=1000; NM=len(S.MON); ix={m:i for i,m in enumerate(S.MON)}
files=[os.path.basename(f)[:-4] for f in glob.glob(f"{TMP}/sim/*.npy") if ".tmp" not in f]
load=lambda n: np.load(f"{TMP}/sim/{n}.npy")
def det(x,h): return np.minimum((x<=h[None,:,None]).sum(2)+1,S.HOR), x[:,:,-1]>h        # detection day, alarmed within 365 d
ci=lambda v: [float(np.quantile(v,.025)),float(np.quantile(v,.975))]
R=dict(settings=dict(burn_in=S.TAU,horizon=S.HOR,window=S.W,fap=.10,bootstrap=B,M={p:S.maturity_M(p) for p in("event_first","same_delay","event_late")}),
       models={s:json.load(open(f"{TMP}/models_{s}.json")) for s in range(6)},main={},limits={},check={},fap_sensitivity={})
configs=sorted({n.rsplit("-",2)[0] for n in files}); rows=[]
for c in configs:
    nul=load(c+"-none-cal"); mx=nul[:,:,-1]; h=np.quantile(mx,.9,axis=0); R["limits"][c.replace("-","|")]=dict(zip(S.MON,map(float,h)))
    rng=np.random.default_rng(13); hb=np.stack([np.quantile(mx[rng.integers(0,len(mx),len(mx))],.9,axis=0) for _ in range(B)])
    mis=c=="diabetes-0-30-event_first"; use=[i for i in range(NM) if mis or i not in(4,5)]
    alts=[n for n in files if n.startswith(c+"-") and n.split("-")[-1] in("alt","chk")]
    for n in sorted(alts):
        sc=n[len(c)+1:].rsplit("-",1)[0]; x=load(n); d,a=det(x,h); N=len(x); r90=d<=90
        r90=r90&(a)            # an alarm must have occurred
        rb=np.empty((B,NM)); r9=np.empty((B,NM)); rp=np.empty((B,NM)); dd=np.empty((B,))
        for b in range(B):
            j=rng.integers(0,N,N); w=np.bincount(j,minlength=N)
            for m in use:
                cnt=(x[:,m]<=hb[b,m]).sum(1); rb[b,m]=w@np.minimum(cnt+1,365)/N; r9[b,m]=w@(cnt<90)/N; rp[b,m]=w@(cnt<365)/N
        key="|".join([*c.split("-"),sc]); e={}
        for m in use:
            o=0 if m<6 else 6
            e[S.MON[m]]=dict(rmdt=float(d[:,m].mean()),rmdt_ci=ci(rb[:,m]),median=float(np.median(d[:,m])),p90=float(r90[:,m].mean()),p90_ci=ci(r9[:,m]),
              p365=float(a[:,m].mean()),p365_ci=ci(rp[:,m]),label_cost=float(d[:,m].mean()-d[:,o].mean()),label_cost_ci=ci(rb[:,m]-rb[:,o]),mcse=float(d[:,m].std(ddof=1)/N**.5))
            rows.append(dict(config=c,scenario=sc,monitor=S.MON[m],n=N,**{k:v for k,v in e[S.MON[m]].items() if not isinstance(v,list)},
              rmdt_lo=e[S.MON[m]]["rmdt_ci"][0],rmdt_hi=e[S.MON[m]]["rmdt_ci"][1],p365_lo=e[S.MON[m]]["p365_ci"][0],p365_hi=e[S.MON[m]]["p365_ci"][1]))
        P=lambda u,v:dict(estimate=float((d[:,ix[u]]-d[:,ix[v]]).mean()),ci=ci(rb[:,ix[u]]-rb[:,ix[v]]),sd=float((d[:,ix[u]]-d[:,ix[v]]).std(ddof=1)))
        e["contrasts"]={"maturity-adjusted_cusum":P("maturity_cusum","adjusted_cusum"),"complete-adjusted_cusum":P("complete_cusum","adjusted_cusum"),
          "maturity-adjusted_oe":P("maturity_oe","adjusted_oe"),"complete-adjusted_oe":P("complete_oe","adjusted_oe")}
        e["n"]=N; (R["check"] if sc=="none" else R["main"])[key]=e
        if mis:   # misspecified charts judged against the correctly specified chart's limit
            for m in("adj_nolag_cusum","adj_fullasc_cusum"): e[m]["p365_limit_from_correct_chart"]=float((x[:,ix[m],-1]>h[ix["adjusted_cusum"]]).mean())
            if sc in("step15",):
                for q in(.05,.2):
                    hq=np.quantile(mx,1-q,axis=0); dq,_=det(x,hq); R["fap_sensitivity"][str(q)]={**{m:float(dq[:,ix[m]].mean()) for m in S.MON},"maturity-adjusted_cusum":float((dq[:,2]-dq[:,3]).mean())}
        print(key,flush=True)
k="diabetes|0|30|event_first|step15"; R["primary"]=dict(**R["main"][k]["contrasts"]["maturity-adjusted_cusum"],n=R["main"][k]["n"])
sp=[R["main"][f"diabetes|{s}|30|event_first|step15"]["contrasts"]["maturity-adjusted_cusum"]["estimate"] for s in range(6) if f"diabetes|{s}|30|event_first|step15" in R["main"]]
si=[R["main"][f"icu|{s}|10|event_first|step15"]["contrasts"]["maturity-adjusted_cusum"]["estimate"] for s in range(6) if f"icu|{s}|10|event_first|step15" in R["main"]]
R["splits"]=dict(diabetes=sp,icu=si)
json.dump(R,open(f"{H}/../05_Results/results.json","w"),indent=1); pd.DataFrame(rows).round(5).to_csv(f"{H}/../05_Results/all_scenarios.csv",index=False)
