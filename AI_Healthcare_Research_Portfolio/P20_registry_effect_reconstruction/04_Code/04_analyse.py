"""Prespecified analyses. Usage: 04_analyse.py INDIR OUTDIR (reads trials.csv, analyses.csv; writes results.json and tables)"""
import sys, json, math, numpy as np, pandas as pd
from scipy.stats import norm
I,O=sys.argv[1:3]; T=pd.read_csv(f"{I}/trials.csv",dtype={"posted":str,"phase":str},keep_default_na=False,na_values=[""]); A=pd.read_csv(f"{I}/analyses.csv",low_memory=False); z=norm.ppf(.975); rng=np.random.default_rng(20)
def prop(k,n):
    k,n=int(k),int(n)
    if n==0: return dict(k=0,n=0,est=float("nan"),ci=[float("nan")]*2)
    p=k/n; d=1+z*z/n; m=(p+z*z/2/n)/d; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return dict(k=k,n=n,est=p,ci=[max(0,m-h),min(1,m+h)])
def med(x): x=np.asarray(x,float); return dict(n=len(x),median=float(np.median(x)),iqr=[float(np.quantile(x,.25)),float(np.quantile(x,.75))],p90=float(np.quantile(x,.9))) if len(x) else dict(n=0)
R={"flow":{"two_arm":len(T),**{k:int(v) for k,v in T.eligibility.value_counts().items()}}}
E=T[T.eligibility=="eligible"].copy(); F=E[E.full==1].copy(); n=len(E)
R["primary"]=prop(E.full.sum(),n)
g=E.groupby("cluster").full.agg(["sum","count"]).to_numpy(float); b=[]
for _ in range(2000): s=g[rng.integers(0,len(g),len(g))].sum(0); b.append(s[0]/s[1])
R["primary"].update(cluster_ci=[float(x) for x in np.quantile(b,[.025,.975])],organisations=len(g))
R["table_available"]=prop(E.table.sum(),n)
q=E.table==1; R["role_given_table"]=prop(E[q].full.sum(),q.sum())
R["reasons"]={k:prop(v,n) for k,v in E[E.full==0].reason.value_counts().items()}
E[E.full==0].groupby(["reason","detail"]).size().rename("n").reset_index().sort_values("n",ascending=False).assign(pct=lambda d:d.n/n).to_csv(f"{O}/failures.csv",index=False)
R["comp_source"]={k:prop(v,len(F)) for k,v in F.comp_why.value_counts().items()}
R["all_three_no_correction"]=prop(((F.corrected==0)&F.OR.notna()).sum(),len(F)); R["double_zero"]=prop(F.OR.isna().sum(),len(F)); R["corrected"]=prop((F.corrected==1).sum(),len(F))
fl=F["flags"].fillna(""); R["from_percent"]=prop(fl.str.contains("converted").sum(),len(F)); R["not_unique"]=prop(fl.str.contains("not unique").sum(),len(F)); R["max_width_pp"]=med(100*F.width[fl.str.contains("not unique")])
R["title_unit_conflict"]=prop(fl.str.contains("title suggests").sum(),len(F))
pc=E[E.unit.isin(["percent","proportion"])]; R["percent_unattainable"]=prop((pc.detail.astype(str).str.contains("not attainable|model or imputation")).sum(),len(pc))
sub=[]
def add(nm,s):
    for k,d in E.groupby(s): sub.append(dict(factor=nm,level=str(k),**{a:v for a,v in prop(d.full.sum(),len(d)).items() if a!="ci"},lo=prop(d.full.sum(),len(d))["ci"][0],hi=prop(d.full.sum(),len(d))["ci"][1],table=d.table.mean()))
add("Parameter type",E.param); add("Lead sponsor class",E.sponsor_class); add("Phase",E.phase.replace({"PHASE1/PHASE2":"PHASE2","PHASE2/PHASE3":"PHASE3","EARLY_PHASE1":"PHASE1"}))
add("Results first posted",pd.cut(E.posted.astype(float),[2000,2012,2016,2020,2030],labels=["to 2012","2013-2016","2017-2020","2021 on"]).astype(str)); add("Primary outcomes",E.n_primary.clip(upper=2).map({1:"one",2:"two or more"}))
pd.DataFrame(sub).to_csv(f"{O}/subgroups.csv",index=False)
# ---- what the sponsor posted (trials with a reconstructed effect)
X=A[A.full==1].copy(); X["m"]=X.measure.notna()&(X.has_value==1)&X.cls.notna()
def status(d):
    if d.m.any():
        t=set(d[d.m].tier); return "crude or unstated" if t&{"crude","unstated"} else "model, adjustment not stated" if "model" in t else "adjusted or stratified only"
    return "estimate of another kind" if (d.has_value==1).any() else "no estimate, test result only"
st=pd.Series({k:status(d) for k,d in X.groupby("nct")}); F["posted_status"]=F.nct.map(st).fillna("no analysis posted"); R["posted_status"]={k:prop(v,len(F)) for k,v in F.posted_status.value_counts().items()}
def first(tiers):
    d=X[X.m&X.tier.isin(tiers)].copy(); d["o"]=d.tier.map({t:i for i,t in enumerate(tiers)}); return d.sort_values(["nct","o","idx"]).drop_duplicates("nct")
C=first(["crude","unstated"]); C=C.merge(F[["nct","comp","RD","RR","OR","RD_lo","RD_hi","OR_lo","OR_hi","n0","n1","valence"]],on="nct",suffixes=("","_t"))
rv=lambda d:d.cls.astype(str).str.contains("reversed")
def agree(d): return dict(n=len(d),same_direction=prop((d.cls=="match").sum(),len(d)),either_direction=prop(d.cls.isin(["match","reversed"]).sum(),len(d)),classes={k:prop(v,len(d)) for k,v in d.cls.value_counts().items()})
R["agreement"]={"main":agree(C),**{t:agree(first([t])) for t in("crude","unstated","model","adjusted")},**{f"main_{m}":agree(C[C.measure==m]) for m in("RD","RR","OR")}}
R["same_table_any_estimator"]=prop(C.cls.isin(["match","reversed","alternative estimator","alternative estimator, reversed","other outcome","other outcome, reversed","wrong measure label"]).sum(),len(C))
# reversals: of estimates whose value is identified and is not null-symmetric
d=C[C.cls.isin(["match","reversed","alternative estimator","alternative estimator, reversed"])&(C.null!=1)]; r=rv(d); R["reversal"]=prop(r.sum(),len(d))
allt=first(["crude","unstated","model","adjusted"]); d2=allt[allt.cls.isin(["match","reversed"])&(allt.null!=1)]; R["reversal_all_tiers"]=prop((d2.cls=="reversed").sum(),len(d2))
w=d[r]; R["reversal_size"]=dict(RD_pp=med(200*w.RD.abs()),OR_fold=med(np.exp(2*np.log(w.OR.dropna()).abs())),significant=prop(((w.RD_lo>0)|(w.RD_hi<0)).sum(),len(w)))
# size of disagreement among the rest
g_=C[C.cls.astype(str).str.startswith(("close","discrepant"))&C.recon.notna()].copy(); rec=pd.to_numeric(g_.recon); 
rd=g_.measure=="RD"; sc=np.where(g_.scale==1,100,1); R["discrepancy"]=dict(RD_pp=med((np.minimum((g_.value.astype(float)-rec).abs(),(g_.value.astype(float)+rec).abs())*sc)[rd]))
v=g_.value.astype(float)[~rd]; k=v>0; l=np.log(v[k]/rec[~rd][k]).abs(); l2=np.log(v[k]*rec[~rd][k]).abs(); R["discrepancy"]["ratio_fold"]=med(np.exp(np.minimum(l,l2)))
ci=C[C.ci_checked==1]; R["ci"]=dict(any=prop(ci.ci_match.notna().sum(),len(ci)),methods={m:prop(ci.ci_match.fillna("").str.split("; ").map(lambda s:m in s).sum(),(ci.measure==("RD" if m!="log Wald" else "x")).sum() if m!="log Wald" else (ci.measure!="RD").sum()) for m in("Wald","Wald, continuity-corrected","Newcombe","Agresti-Caffo","Miettinen-Nurminen","log Wald")},RD=prop(ci[ci.measure=="RD"].ci_match.notna().sum(),(ci.measure=="RD").sum()),ratio=prop(ci[ci.measure!="RD"].ci_match.notna().sum(),(ci.measure!="RD").sum()))
R["non_inferiority"]=prop(C.ni.astype(str).str.contains("NON_INF|EQUIV").sum(),len(C)); 
# ---- automatic extraction: first listed group taken as treatment
rev=F.comp==0; sig=(F.RD_lo>0)|(F.RD_hi<0); nz=F.RD!=0
R["naive_order"]=dict(wrong=prop(rev.sum(),len(F)),wrong_sign=prop((rev&nz).sum(),len(F)),wrong_significant=prop((rev&sig).sum(),len(F)),sig=prop(sig.sum(),len(F)),RD_pp=med(200*F.RD[rev].abs()),OR_fold=med(np.exp(2*np.log(F.OR[rev&F.OR.notna()]).abs())))
# ---- denominators: analysed versus started
S=F[F.start0.notna()].copy(); lost=S.start0+S.start1-S.n0-S.n1; diff=(S.start0!=S.n0)|(S.start1!=S.n1); more=(S.n0>S.start0)|(S.n1>S.start1)
R["denominator"]=dict(comparable=prop(len(S),len(F)),differ=prop(diff.sum(),len(S)),more_analysed_than_started=prop(more.sum(),len(S)))
U=S[diff&~more]; q1=np.where(U.comp==0,U.x1/U.start1,U.x0/U.start0); q0=np.where(U.comp==0,U.x0/U.start0,U.x1/U.start1); D=q1-q0
import importlib,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rules as Q
def sg(x): return (x[1]>0)-(x[2]<0)
s1=[sg(Q.effects(*( (int(u.x1),int(u.start1),int(u.x0),int(u.start0)) if u.comp==0 else (int(u.x0),int(u.start0),int(u.x1),int(u.start1))))["RD"]) for u in U.itertuples()]; s0=((U.RD_lo>0).astype(int)-(U.RD_hi<0).astype(int)).to_numpy()
R["denominator"].update(excluded_share=med(100*lost[diff&~more]/(S.start0+S.start1)[diff&~more]),change_pp=med(100*np.abs(D-U.RD)),over1pp=prop((100*np.abs(D-U.RD)>1).sum(),len(U)),over5pp=prop((100*np.abs(D-U.RD)>5).sum(),len(U)),sign_change=prop((D*U.RD<0).sum(),len(U)),significance_change=prop((np.array(s1)!=s0).sum(),len(U)))
R["valence"]={k:prop(v,len(F)) for k,v in F.valence.value_counts().items()}
C.to_csv(f"{O}/comparison.csv",index=False); json.dump(R,open(f"{O}/results.json","w"),indent=1); print(json.dumps({k:R[k] for k in("flow","primary","table_available","posted_status")},indent=0)[:1800])
