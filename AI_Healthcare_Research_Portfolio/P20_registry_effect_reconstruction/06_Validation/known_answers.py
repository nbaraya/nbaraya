"""Known-answer, null and deliberately broken inputs for rules.py. Usage: known_answers.py WORKDIR RESULTS OUT.json"""
import sys, os, json, gzip, copy, random, importlib.util, pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../04_Code"); import rules as R
W,RES,OUT=sys.argv[1:4]; src=open(H+"/../04_Code/03_extract.py").read(); ns={}; exec(src[src.index("def ci_methods"):src.index("T=[];A=[]")],{"R":R,"math":__import__("math"),"Z":R.Z},ns); ci=ns["ci_methods"]
ok=[]; 
def t(name,cond): ok.append((name,bool(cond))); print("pass" if cond else "FAIL",name)
near=lambda a,b,d=5e-5:abs(a-b)<=d
# Newcombe 1998 (Stat Med 17:873), 56/70 versus 48/80
m=ci("RD",56,70,48,80); t("Newcombe interval 0.0524 to 0.3339",near(m["Newcombe"][0],.0524) and near(m["Newcombe"][1],.3339)); t("Miettinen-Nurminen interval 0.0528 to 0.3382",near(m["Miettinen-Nurminen"][0],.0528) and near(m["Miettinen-Nurminen"][1],.3382)); t("Wald interval 0.0575 to 0.3425",near(m["Wald"][0],.0575) and near(m["Wald"][1],.3425))
e=R.effects(10,100,20,100); t("RR 0.5, OR 0.4444",near(e["RR"][0],.5) and near(e["OR"][0],.444444)); t("RR interval 0.2468 to 1.0131",near(e["RR"][1],.2468,1e-3) and near(e["RR"][2],1.0131,1e-3))
t("conditional odds ratio 3/1 v 1/3 = 6.408",near(R.hyper_mle(3,4,1,4),6.408309,1e-3))
t("no events in both arms: only RD",R.effects(0,10,0,12)["RR"] is None)
def rec(v0,v1,n0=50,n1=50,param="NUMBER",unit="percentage of participants",types=("EXPERIMENTAL","PLACEBO_COMPARATOR"),titles=("Drug A","Placebo"),labels=None,desc="",an=None):
    G=[dict(id="OG000",title=titles[0]),dict(id="OG001",title=titles[1])]
    o=dict(type="PRIMARY",title="Participants With Response",description=desc,reportingStatus="POSTED",paramType=param,unitOfMeasure=unit,groups=G,denoms=[dict(units="Participants",counts=[dict(groupId="OG000",value=str(n0)),dict(groupId="OG001",value=str(n1))])],
      classes=[dict(categories=[dict(measurements=[dict(groupId="OG000",value=v0),dict(groupId="OG001",value=v1)])])],analyses=an or [])
    return dict(protocolSection=dict(identificationModule=dict(nctId="T"),armsInterventionsModule=dict(armGroups=[dict(label=l,type=y) for l,y in zip(labels or titles,types)])),resultsSection=dict(outcomeMeasuresModule=dict(outcomeMeasures=[o])))
A=lambda p,v:dict(groupIds=["OG000","OG001"],paramType=p,paramValue=v)
x=R.reconstruct(rec("30.0","20.0")); t("30% and 20% of 50 give 15 and 10",x["full"] and x["events"]==[(15,15,15),(10,10,10)] and x["comp"]==1)
t("31.0% of 50 rejected at one decimal? 15.5 events",not R.reconstruct(rec("31.0","20.0"))["ok"])
t("integer percentage of 500 gives a range",R.reconstruct(rec("30","20",500,500))["events"][0]==(148,150,152))
x=R.reconstruct(rec("30.0","20.0"))
for p,v,c in(("Risk Difference (RD)","10.0","match"),("Risk Difference (RD)","0.10","match"),("Risk Difference (RD)","-10.0","reversed"),("Risk Ratio (RR)","1.5","match"),("Risk Ratio (RR)","0.67","reversed"),("Odds Ratio (OR)","1.71","match"),("Odds Ratio (OR)","0.58","reversed"),("Risk Ratio (RR)","1.14","other outcome, reversed"),("Odds Ratio (OR)","1.50","wrong measure label"),("Odds Ratio (OR)","1.75","close"),("Odds Ratio (OR)","3.10","discrepant")):
    a=A(p,v); got=R.compare(x,a,R.measure(a))["cls"]; t(f"{p} {v}: {c}",got==c)
t("swapped arm types move the comparator",R.reconstruct(rec("30.0","20.0",types=("PLACEBO_COMPARATOR","EXPERIMENTAL"),titles=("Drug A","Drug B")))["comp"]==0)
t("placebo registered as experimental against title: no comparator",not R.reconstruct(rec("30.0","20.0",types=("PLACEBO_COMPARATOR","EXPERIMENTAL")))["full"])
t("two experimental arms, no control word: unclear",not R.reconstruct(rec("30.0","20.0",types=("EXPERIMENTAL",)*2,titles=("Drug A","Drug B")))["full"])
t("count above denominator",R.reconstruct(rec("60","20",param="COUNT_OF_PARTICIPANTS",unit="Participants"))["reason"]=="arithmetic"); t("fractional count",R.reconstruct(rec("10.5","20",unit="participants"))["reason"]=="arithmetic")
t("Kaplan-Meier percentage",R.reconstruct(rec("30.0","20.0",desc="Kaplan-Meier estimate"))["reason"]=="time-to-event estimate"); t("NA value",R.reconstruct(rec("NA","20.0"))["reason"]=="missing information")
b=rec("30.0","20.0"); b["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"][0]["denoms"]=[]; t("no denominators",R.reconstruct(b)["reason"]=="missing information")
b=rec("30.0","20.0"); q=b["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"][0]; q["classes"]=q["classes"]*2; t("two result rows",R.reconstruct(b)["detail"]=="several result rows")
t("stratified text is not crude",R.tier(dict(statisticalMethod="Chi-squared",estimateComment="stratified by site"))=="adjusted"); t("'unadjusted' stays crude",R.tier(dict(statisticalMethod="Chi-squared",estimateComment="Unadjusted difference"))=="crude")
# ---- real records: null and broken
C=pd.read_csv(RES+"/comparison.csv"); T=pd.read_csv(RES+"/trials.csv"); want=set(C.nct)|set(T[(T.full==1)&(T.unit!="count")].nct); S={}
for l in gzip.open(W+"/evaluation.jsonl.gz","rt"):
    i=l[l.find('"nctId": "')+10:][:11]
    if i in want: S[i]=json.loads(l)
rng=random.Random(7); rows=list(C.itertuples()); hits=n=0
for m in("RD","RR","OR"):
    g=[r for r in rows if r.measure==m]
    for _ in range(20):
        p=g[:]; rng.shuffle(p)
        for a,b in zip(g,p):
            if a.nct==b.nct: continue
            an=R.primary(S[b.nct])["analyses"][b.idx]; n+=1; hits+=R.compare(R.reconstruct(S[a.nct]),an,m)["cls"]=="match"
null=hits/n; print("estimates exchanged between trials: exact agreement",null); t("null agreement below 5%",null<.05)
det={}
for f in(.98,.95,.90,.80):
    k=m=0
    for i in T[(T.full==1)&(T.unit!="count")].nct:
        s=copy.deepcopy(S[i]); o=R.primary(s); d=o["classes"][0].get("denoms") or o["denoms"]
        for z in d:
            for y in z["counts"]:
                v=R.num(y["value"]); y["value"]=str(max(1,round(v[0]*f)))
        r=R.reconstruct(s); m+=1; k+=not r["ok"]
    det[str(f)]=dict(detected=k/m,n=m)
print("percentage outcomes with both denominators wrongly multiplied; share the rules reject:",det)
json.dump(dict(cases=len(ok),passed=sum(c for _,c in ok),null_agreement=null,null_pairs=n,denominator_corruption={f"x{k}":v for k,v in det.items()},failed=[a for a,c in ok if not c]),open(OUT,"w"),indent=1); print(sum(c for _,c in ok),"of",len(ok))
