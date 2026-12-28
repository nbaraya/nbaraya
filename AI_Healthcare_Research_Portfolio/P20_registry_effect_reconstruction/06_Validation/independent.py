"""Second implementation, written from PROTOCOL.md without importing rules.py. Usage: independent.py WORKDIR RESULTS OUT.json
Exact decimal arithmetic, brute-force search of event counts, different arm matching. Eligibility labels are taken from the study;
table, comparator, reconstructability and exact agreement are recomputed from the raw pages."""
import sys, json, gzip, glob, re, csv, collections
from decimal import Decimal as D, InvalidOperation, ROUND_HALF_UP, ROUND_HALF_EVEN
from fractions import Fraction as Fr
W,RES,OUT=sys.argv[1:4]
study={r["nct"]:r for r in csv.DictReader(open(RES+"/trials.csv")) if r["eligibility"]=="eligible"}
an={}; 
for r in csv.DictReader(open(RES+"/comparison.csv")): an[r["nct"]]=r
PERSON=re.compile(r"^\s*(part\w*ts?\b|subjects?|patients?|persons?|people|individuals?|wom[ae]n|m[ae]n\b|children|infants?|neonates?|adults?|responders?|mothers?|babies|newborns?|volunteers?|smokers?|students?)",re.I)
CTRL=re.compile(r"placebo|\bsham\b|\bvehicle\b|\bno (treatment|intervention|drug|prophylaxis)\b|untreated|wait(ing)?[- ]?list|usual care|standard([- ]of[- ])?( )?care|\bcontrols?\b|delayed|\bcomparator\b|\bobservation\b|treatment as usual|standard (treatment|therapy)|conventional|routine|\breference\b|\bsaline\b",re.I)
NEGA=re.compile(r"^\s*(no|not|non\w*|without|absen\w+|negative|none|fail\w*|did not|never|unsuccess\w*|incomplete)\b",re.I)
def dec(x):
    try: return D(str(x).replace(",","").replace("%","").strip())
    except (InvalidOperation,ValueError): return None
def shown(k,n,places,scale=100):
    q=D(1).scaleb(-places); v=D(scale)*D(k)/D(n); return {v.quantize(q,ROUND_HALF_UP),v.quantize(q,ROUND_HALF_EVEN)}
def tok(t): return collections.Counter(re.findall(r"[a-z]+|\d+",(t or "").lower()))
def overlap(a,b): return sum((a&b).values())/max(1,min(sum(a.values()),sum(b.values())))
def ctrl(t): return bool(CTRL.search(t or ""))
def comp(g,arms):
    """match by word overlap of titles, then of all text"""
    ti=[tok(x["title"]) for x in g]; al=[tok(a.get("label")) for a in arms]; gt=[tok(x["title"]+" "+(x.get("description") or "")) for x in g]; at=[tok((a.get("label") or "")+" "+(a.get("description") or "")+" "+" ".join(a.get("interventionNames",[]))) for a in arms]
    def s(i,j): return 2*overlap(ti[i],al[j])+(sum((ti[i]&al[j]).values())/max(1,sum((ti[i]|al[j]).values())))+overlap(ti[i],at[j])+overlap(gt[i],at[j])
    d=s(0,0)+s(1,1)-s(0,1)-s(1,0); k=[ctrl(x["title"]) for x in g]; kw=k.index(True) if sum(k)==1 else None
    if abs(d)<.05: return kw
    o=[arms[0],arms[1]] if d>0 else [arms[1],arms[0]]; ty=[a.get("type") for a in o]
    lev={"NO_INTERVENTION":3,"PLACEBO_COMPARATOR":3,"SHAM_COMPARATOR":3,"ACTIVE_COMPARATOR":2,"OTHER":1,"EXPERIMENTAL":0}
    if ty[0]!=ty[1] and "OTHER" in ty and "EXPERIMENTAL" not in ty: L=None
    elif None in ty: L=None
    else: L=[lev[x] for x in ty]
    if L and L[0]!=L[1]:
        c=0 if L[0]>L[1] else 1; return None if kw is not None and kw!=c else c
    if kw is not None: return kw
    k=[ctrl(a.get("label")) for a in o]; return k.index(True) if sum(k)==1 else None
def tab(o):
    g=[x for x in o["groups"] if not re.fullmatch(r"(total|overall|all|combined|all (participants|patients|subjects))( group)?",x["title"].strip().lower())]
    if len(g)!=2 or o["paramType"]=="COUNT_OF_UNITS": return None
    u=o.get("typeUnitsAnalyzed")
    if u and o["paramType"]!="COUNT_OF_PARTICIPANTS" and not PERSON.match(u): return None
    rows=[(c.get("title"),c.get("denoms"),q.get("title"),q["measurements"]) for c in o["classes"] for q in c["categories"]]
    if len(rows)>2: return None
    if len(rows)==2 and len(o["classes"])==2 and bool(NEGA.match(rows[0][0] or ""))==bool(NEGA.match(rows[1][0] or "")): return None
    ds=rows[0][1] or o.get("denoms") or []; ds=[x for x in ds if PERSON.match(x["units"])] or ds
    if not ds: return None
    n={x["groupId"]:dec(x["value"]) for x in ds[0]["counts"]}; ids=[x["id"] for x in g]; N=[n.get(i) for i in ids]
    if None in N or 0 in N: return None
    N=[int(x) for x in N]; unit=(o.get("unitOfMeasure") or "").lower(); pct="%" in unit or "percent" in unit; pro=not pct and bool(re.search("proportion|fraction|probability",unit)); cnt=o["paramType"]=="COUNT_OF_PARTICIPANTS" or not(pct or pro)
    val=[]
    for r in rows:
        m={x["groupId"]:x.get("value") for x in r[3]}; v=[dec(m.get(i)) if m.get(i) is not None else None for i in ids]
        if None in v or min(v)<0: return None
        val.append(v)
    e=0
    if len(rows)==2:
        full=N if cnt else [100,100] if pct else [1,1]; tol=D(0) if cnt else D(".11") if pct else D(".011")
        if any(abs(val[0][j]+val[1][j]-full[j])>tol for j in(0,1)): return None
        t=[(r[0] if len(o["classes"])==2 else r[2]) or "" for r in rows]
        if NEGA.match(t[0]) and not NEGA.match(t[1]): e=1
    v=val[e]
    if cnt:
        if any(x!=x.to_integral_value() or x>n_ for x,n_ in zip(v,N)): return None
        return ids,g,[[int(x)] for x in v],N
    txt=" ".join(o.get(k) or "" for k in("title","description","populationDescription","unitOfMeasure")).lower()
    if re.search(r"kaplan|cumulative incidence|actuarial|life[- ]table|product[- ]limit|time[- ]to[- ]event|(event|progression|disease)[- ]free survival|overall survival|survival (rate|probab)",txt): return None
    model=re.search(r"least[- ]squares?|\bmodel[- ](based|adjusted|estimated)|multiple imputation|imputed (estimate|data)|estimated from",txt)
    sc=1 if pro and max(v)<=1 else 100; E=[]
    for x,n_ in zip(v,N):
        if x>sc: return None
        p=max(0,-x.as_tuple().exponent); K=[k for k in range(n_+1) if x.quantize(D(1).scaleb(-p)) in shown(k,n_,p,sc)]
        if not K or (model and len(K)>1): return None
        E.append(K)
    return ids,g,E,N
def agrees(E,N,c,meas,x):
    """same = treatment versus comparator; rev = the other way round; exact fractions"""
    p=max(0,-x.as_tuple().exponent); h=Fr(1,2*10**p)+Fr(1,10**7); X=Fr(x)
    def f(i,j):
        vals=[]
        for a in E[i]:
            for b in E[j]:
                p1,p0=Fr(a,N[i]),Fr(b,N[j])
                if meas=="RD": vals.append(p1-p0)
                elif meas=="RR" and p0: vals.append(p1/p0)
                elif meas=="OR" and p0 and p0!=1 and p1!=1: vals.append(p1*(1-p0)/((1-p1)*p0))
        return bool(vals) and any(min(vals)*s-h<=X<=max(vals)*s+h for s in((100,1) if meas=="RD" else (1,)))
    return "same" if f(1-c,c) else "rev" if f(c,1-c) else "no"
R=collections.Counter(); diff=[]; ag=collections.Counter()
for q in sorted(glob.glob(W+"/raw/*.gz")):
    for s in json.load(gzip.open(q))["studies"]:
        i=s["protocolSection"]["identificationModule"]["nctId"]
        if i not in study: continue
        o=next(x for x in s["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"] if x["type"]=="PRIMARY"); t=tab(o); c=comp(t[1],s["protocolSection"]["armsInterventionsModule"]["armGroups"]) if t else None
        z=study[i]; R["n"]+=1; R["table"]+=bool(t); ok=t is not None and c is not None; R["full"]+=ok
        mine=(bool(t),ok,c if ok else None); their=(z["table"]=="1",z["full"]=="1",int(float(z["comp"])) if z["full"]=="1" else None)
        R["same_table"]+=mine[0]==their[0]; R["same_full"]+=mine[1]==their[1]; both=mine[1] and their[1]; R["both"]+=both; R["same_comparator"]+=both and mine[2]==their[2]
        if both: R["same_counts"]+=all(int(float(z["x%d"%k])) in t[2][k] and int(float(z["n%d"%k]))==t[3][k] for k in(0,1))
        if mine!=their: diff.append([i,mine,their,z["detail"]])
        if i in an:
            a=o["analyses"][int(an[i]["idx"])]; u=agrees(t[2],t[3],c,an[i]["measure"],dec(a["paramValue"])) if ok else "no table"; w=an[i]["cls"]; ag["n"]+=1; ag["same"]+=u=="same"; ag["reversed"]+=u=="rev"; ag["concordant"]+=(u=="same")==(w=="match") and (u=="rev")==(w=="reversed")
json.dump(dict(R,share=R["full"]/R["n"],agreement=dict(ag,share=ag["same"]/ag["n"])),open(OUT,"w"),indent=1); json.dump(diff,open(W+"/ind_diff.json","w")); print(dict(R),dict(ag),len(diff)); [print(x) for x in diff[:40]]
