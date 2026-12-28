"""Apply the frozen rules to one set. Usage: 03_extract.py WORKDIR development|evaluation OUTDIR -> trials.csv, analyses.csv"""
import sys, json, gzip, csv, math, hashlib, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rules as R
W,SET,O=sys.argv[1:4]; os.makedirs(O,exist_ok=True); Z=R.Z
def started(s,g):
    """Participants who started the first period, matched to the two result groups by title; None when not matchable."""
    f=s["resultsSection"].get("participantFlowModule",{}); G=f.get("groups",[])
    if len(G)!=2 or not f.get("periods"): return None
    m=next((m for m in f["periods"][0].get("milestones",[]) if m.get("type")=="STARTED"),None)
    if not m: return None
    v={a["groupId"]:R.num(a.get("numSubjects")) for a in m.get("achievements",[])}
    q=lambda x,y:R.sim(x,dict(label=y.get("title"),description=y.get("description") or ""))
    a,b=q(g[0],G[0])+q(g[1],G[1]),q(g[0],G[1])+q(g[1],G[0])
    if abs(a-b)<.1: return None
    G=G if a>b else G[::-1]; r=[v.get(x["id"]) for x in G]
    return [int(x[0]) for x in r] if all(r) else None
def ci_methods(m,a,n1,c,n0):
    p1,p0=a/n1,c/n0; out={}
    if m=="RD":
        d=p1-p0; se=math.sqrt(p1*(1-p1)/n1+p0*(1-p0)/n0); cc=(1/n1+1/n0)/2
        out["Wald"]=(d-Z*se,d+Z*se); out["Wald, continuity-corrected"]=(d-Z*se-cc,d+Z*se+cc); e=R.effects(a,n1,c,n0)["RD"]; out["Newcombe"]=e[1:]
        q1,q0=(a+1)/(n1+2),(c+1)/(n0+2); s=math.sqrt(q1*(1-q1)/(n1+2)+q0*(1-q0)/(n0+2)); out["Agresti-Caffo"]=(q1-q0-Z*s,q1-q0+Z*s)
        def score(D):
            N=n1+n0; L3=N; L2,L1,L0=(n1+2*n0)*D-N-(a+c),(n0*D-N-2*c)*D+a+c,c*D*(1-D)      # restricted MLE, Miettinen-Nurminen
            q=L2**3/(3*L3)**3-L1*L2/(6*L3**2)+L0/(2*L3); p=math.copysign(math.sqrt(max(L2**2/(3*L3)**2-L1/(3*L3),0)),q)
            if p==0: r0=-L2/(3*L3)
            else: r0=2*p*math.cos((math.pi+math.acos(max(-1,min(1,q/p**3))))/3)-L2/(3*L3)
            r0=min(max(r0,0),1); r1=min(max(r0+D,0),1); v=(r1*(1-r1)/n1+r0*(1-r0)/n0)*N/(N-1); return (d-D)/math.sqrt(v) if v>0 else math.copysign(1e9,d-D) if d!=D else 0
        def root(t):
            lo,hi=(-1+1e-9,d) if t>0 else (d,1-1e-9)
            for _ in range(80):
                mid=(lo+hi)/2
                if score(mid)>t: lo=mid
                else: hi=mid
            return (lo+hi)/2
        out["Miettinen-Nurminen"]=(root(Z),root(-Z))
    elif min(a,n1-a,c,n0-c)>0:
        out["log Wald"]=R.effects(a,n1,c,n0)[m][1:]
    return out
T=[];A=[]
for l in gzip.open(f"{W}/{SET}.jsonl.gz","rt"):
    s=json.loads(l); p=s["protocolSection"]; i=p["identificationModule"]; e,o=R.eligibility(s)
    r=dict(nct=i["nctId"],eligibility=e,cluster=hashlib.sha256(i.get("organization",{}).get("fullName","").encode()).hexdigest()[:10],
      sponsor_class=p.get("sponsorCollaboratorsModule",{}).get("leadSponsor",{}).get("class",""),phase="/".join(p["designModule"].get("phases",[])) or "NA",
      posted=p["statusModule"].get("resultsFirstPostDateStruct",{}).get("date","")[:4],n_primary=sum(x["type"]=="PRIMARY" for x in s["resultsSection"].get("outcomeMeasuresModule",{}).get("outcomeMeasures",[])))
    if e!="eligible": T.append(r); continue
    t=R.reconstruct(s); r.update(param=o["paramType"],unit=R.unit_kind(o),table=int(t["ok"]),full=int(t["full"]),reason=t["reason"],detail=t["detail"],flags="; ".join(t["flags"]),comp=t["comp"],comp_why=t["comp_why"],valence=R.valence(o))
    an=o.get("analyses",[]); r["n_analyses"]=len(an)
    if t["ok"]:
        E,n=t["events"],t["n"]; r.update(x0=E[0][1],n0=n[0],x1=E[1][1],n1=n[1],width=max((b-a)/m for (a,_,b),m in zip(E,n)))
        f=started(s,t["groups"]); 
        if f: r.update(start0=f[0],start1=f[1])
    if t["full"]:
        c=t["comp"]; q=1-c; ef=R.effects(E[q][1],n[q],E[c][1],n[c])
        for m in("RD","RR","OR"):
            if ef[m]: r[m],r[m+"_lo"],r[m+"_hi"]=ef[m]
        r["corrected"]=int(ef["corrected"])
    T.append(r)
    for k,a in enumerate(an):
        b=dict(nct=r["nct"],idx=k,full=r["full"],method=a.get("statisticalMethod"),param=a.get("paramType"),value=a.get("paramValue"),lo=a.get("ciLowerLimit"),hi=a.get("ciUpperLimit"),level=a.get("ciPctValue"),
          sides=a.get("ciNumSides"),p=a.get("pValue"),ni=a.get("nonInferiorityType"),measure=R.measure(a),tier=R.tier(a),two_groups=int(len(a.get("groupIds",[]))==2))
        b["has_value"]=int(R.num(a.get("paramValue")) is not None)
        if t["full"] and b["measure"] and b["has_value"] and set(a.get("groupIds",[]))==set(t["group_ids"]):
            v=R.compare(t,a,b["measure"]); b.update(cls=v["cls"],scale=v["scale"],null=int(v["null"]),actual=v.get("actual",""))
            y=ef[b["measure"]]; b["recon"]=y[0]*(v["scale"] or 1) if y else ""
            L,H=R.num(b["lo"]),R.num(b["hi"])
            if v["cls"] in("match","reversed") and L and H and (R.num(b["level"]) or (0,))[0]==95 and b["sides"]!="ONE_SIDED":
                i1,i0=(q,c) if v["cls"]=="match" else (c,q); S=v["scale"]
                M=ci_methods(b["measure"],E[i1][1],n[i1],E[i0][1],n[i0]); ok=[k for k,(u,w) in M.items() if R.hit((u,u),L[0],L[1],S) and R.hit((w,w),H[0],H[1],S)]
                b.update(ci_checked=1,ci_match="; ".join(ok))
        A.append(b)
for nm,X in(("trials",T),("analyses",A)):
    K=[]; [K.append(k) for x in X for k in x if k not in K]
    with open(f"{O}/{nm}.csv","w",newline="") as f: w=csv.DictWriter(f,K); w.writeheader(); w.writerows(X)
print(SET,len(T),"trials",len(A),"analyses")
