"""Analyses added after the results were seen (logged in PROTOCOL.md). Usage: 06_posthoc.py WORKDIR RESULTS"""
import sys, os, json, gzip, math, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rules as R
W,O=sys.argv[1:3]; T=pd.read_csv(f"{O}/trials.csv",keep_default_na=False,na_values=[""],low_memory=False); C=pd.read_csv(f"{O}/comparison.csv"); E=T[T.eligibility=="eligible"]; F=E[E.full==1]
def prop(k,n):
    z=1.959964; k,n=int(k),int(n); p=k/n; d=1+z*z/n; m=(p+z*z/2/n)/d; h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d; return dict(k=k,n=n,est=p,ci=[max(0,m-h),min(1,m+h)])
P={}
d=C[[len(f"{abs(x):g}".replace(".","").lstrip("0"))>=2 for x in C.value]]
P["two_digits"]=dict(same=prop((d.cls=="match").sum(),len(d)))
w=C[(C.cls=="reversed")]; e=w[w.measure=="RD"]; P["reversed_rd_positive_only"]=prop(((e.value>0)&(e.RD<0)).sum(),len(e))
x=E[E.detail!="one result group"]; P["primary_two_groups_posted"]=prop(x.full.sum(),len(x))
x=E[E.n_primary==1]; P["primary_one_outcome"]=prop(x.full.sum(),len(x))
P["design_ignoring_agreement_joint"]=prop((C.cls=="match").sum(),len(E))
fl=F["flags"].fillna(""); pc=F[F.unit!="count"]; P["denominator_not_testable"]=prop(pc["flags"].fillna("").str.contains("not testable").sum(),len(pc))
# unattainable percentages: would the numbers who started fit?
bad=set(E[E.detail=="percentage not attainable with the posted denominator"].nct); st=other=n=0; imp=[]
src=open(os.path.dirname(os.path.abspath(__file__))+"/03_extract.py").read(); ns={"R":R}; exec(src[src.index("def started"):src.index("def ci_methods")],ns)
for l in gzip.open(f"{W}/evaluation.jsonl.gz","rt"):
    i=l[l.find('"nctId": "')+10:][:11]
    if i not in bad: continue
    s=json.loads(l); o=R.primary(s); G=[g for g in o["groups"] if g["title"].lower() not in("total","overall")]; n+=1
    D=(o["classes"][0].get("denoms") or o["denoms"])[0]; V={m["groupId"]:R.num(m.get("value")) for m in o["classes"][0]["categories"][0]["measurements"]}; N=[int(R.num(next(c["value"] for c in D["counts"] if c["groupId"]==g["id"]))[0]) for g in G]; v=[V[g["id"]] for g in G]
    if R.unit_kind(o)=="proportion" and max(a[0] for a in v)<=1: v=[(a[0]*100,max(a[1]-2,-2)) for a in v]
    f=ns["started"](s,G)
    if f and all(R.fits(a[0],a[1],m) for a,m in zip(v,f)): st+=1; continue
    # any slightly smaller denominator (losing up to 10%)?
    if all(any(R.fits(a[0],a[1],m) for m in range(max(1,math.ceil(.9*q)),q)) for a,q in zip(v,N)): other+=1
P["unattainable"]=dict(started_fits=prop(st,n),smaller_fits=prop(other,n))
# sizes in standard-error units for a wrong direction when the first listed group is taken as treatment
r=F[(F.comp==0)&F.OR.notna()]; se=(np.log(r.OR_hi)-np.log(r.OR_lo))/2/1.959964; q=2*np.log(r.OR).abs()/se; P["naive_error_se"]=dict(n=len(q),median=float(q.median()),over196=prop((q>1.959964).sum(),len(q)))
P["naive_by_comparator"]={k:prop((g.comp==0).sum(),len(g)) for k,g in F.groupby("sponsor_class") if len(g)>=50}
X=pd.read_csv(f"{O}/reviewed_disagreements.csv"); P["reviewed"]={k:int(v) for k,v in X.cause.value_counts().items()}; P["reviewed"]["n"]=len(X)
K=pd.read_csv(f"{O}/reviewed_comparators.csv"); V=pd.read_csv(f"{O}/reviewed_exclusions.csv"); Q=pd.read_csv(f"{O}/reviewed_reversals.csv"); P["reading"]=dict(comparator=prop(K.ai_agrees_with_comparator.sum(),len(K)),exclusions=prop(V.ai_judges_binary_per_person.sum(),len(V)),reversals_n=len(Q),reversals_rule_error=int(Q.ai_reading.str.startswith("error").sum()))
P["reversal_excluding_rule_error"]=prop(json.load(open(f"{O}/results.json"))["reversal"]["k"]-1,json.load(open(f"{O}/results.json"))["reversal"]["n"]-1)
json.dump(P,open(f"{O}/posthoc.json","w"),indent=1)
# posted estimate taken at face value as treatment versus comparator: does it lie on the other side of no effect?
P=json.load(open(f"{O}/posthoc.json")); C=C.copy(); v=C.value.astype(float); rat=C.measure!="RD"; s1=np.sign(np.where(rat,v-1,v)); s0=np.sign(C.RD); u=(s1!=0)&(s0!=0)
P["opposite_side"]=prop(((s1!=s0)&u).sum(),u.sum()); sg=(C.RD_lo>0)|(C.RD_hi<0); P["opposite_side_significant"]=prop(((s1!=s0)&u&sg).sum(),(u&sg).sum())
json.dump(P,open(f"{O}/posthoc.json","w"),indent=1); print(P["opposite_side"],P["opposite_side_significant"])
