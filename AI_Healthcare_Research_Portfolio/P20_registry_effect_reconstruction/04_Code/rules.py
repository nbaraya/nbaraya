"""Fixed rules: eligibility, 2x2 reconstruction, comparator, and comparison with sponsor-posted estimates.
No part of the reconstruction reads the sponsor's posted analyses."""
import re, math
from difflib import SequenceMatcher
from scipy.stats import norm
from scipy.optimize import brentq
Z=norm.ppf(.975); EPS=1e-9
low=lambda x:(x or "").lower()
def num(x):
    """'1,234' -> (1234.0, decimals shown). None when it is not a plain number."""
    t=str(x if x is not None else "").strip().replace(",","").replace("−","-").rstrip("%").strip()
    if not re.fullmatch(r"[-+]?(\d+\.?\d*|\.\d+)",t): return None
    return float(t), len(t.split(".")[1]) if "." in t else 0

# ---------- eligibility
PEOPLE=r"(part[a-z]{4,9}n[a-z]?ts?|participants?|subjects?|patients?|persons?|people|individuals?|women|men|children|infants?|neonates?|adults?|responders?|mothers?|babies|newborns?|volunteers?|smokers?|students?)"
def unit_kind(o):
    """count / percent / proportion / None from parameter type and unit of measure."""
    pt=o.get("paramType"); u=re.sub(r"\s+"," ",low(o.get("unitOfMeasure"))).strip()
    if pt=="COUNT_OF_PARTICIPANTS": return "count"
    if pt=="COUNT_OF_UNITS": return "units"
    if pt!="NUMBER": return None
    if re.search(r"year|month|\bper\b|/|\bday|week|hour|score|change|reduction|inhibition|\bmg\b|log|dose|visit|sessions?\b|\btime\b",u): return None
    pc=re.search(r"%|percent",u); pr=re.search(r"\bproportion\b|\bfraction\b|\bprobability\b",u)
    if pc or pr:
        rest=re.sub(r"%|percent(age)?s?|proportions?|fraction|probability|\(.*?\)|\b(of|the|with|treatment|clinical|success(es)?|response|responses|cures?|failures?|mortality|deaths?|remission|abstinence)\b","",u).strip()
        who=re.search(PEOPLE,u)
        if who or rest=="":
            t=low(o.get("title"))+" "+low(o.get("description"))
            if not who and not re.search(PEOPLE,t): return None
            if not who and re.search(r"\bmean\b|average|change from|reduction in|inhibition|adherence rate",low(o.get("title"))): return None
            return "percent" if pc else "proportion"
        return None
    if re.fullmatch(r"(number |count |total |no\.? |# )?(of )?(the )?((study|randomi[sz]ed|treated|enrolled|evaluable|human) )?"+PEOPLE+r"( \(?n\)?)?( (with|who|achieving|having|experiencing|that|reporting)\b.*)?",u): return "count"
    return None
def primary(s):
    for o in s.get("resultsSection",{}).get("outcomeMeasuresModule",{}).get("outcomeMeasures",[]):
        if o.get("type")=="PRIMARY": return o
def eligibility(s):
    o=primary(s)
    if o is None: return "no posted primary outcome",None
    if o.get("reportingStatus")!="POSTED" or not o.get("classes"): return "primary outcome without data",o
    k=unit_kind(o)
    if k is None: return "not a count or percentage of participants",o
    if max(len(c.get("categories",[])) for c in o["classes"])>2: return "more than two categories",o
    return "eligible",o

# ---------- comparator
STRONG=r"\bplacebo|\bsham\b|\bvehicle\b|\bno (treatment|intervention|drug|prophylaxis)\b|\buntreated\b|\bwait(ing)?[- ]?list|\busual care\b|\bstandard[- ]of[- ]care\b|\bstandard care\b|\bcontrols?( group| arm| condition)?\b|\bdelayed\b|\bcomparator\b|\bobservation\b|\btreatment as usual\b|\bstandard (treatment|therapy)\b|\bconventional\b|\broutine\b|\breference\b|\bsaline\b"
RANK={"NO_INTERVENTION":3,"PLACEBO_COMPARATOR":3,"SHAM_COMPARATOR":3,"ACTIVE_COMPARATOR":2,"EXPERIMENTAL":0}
def words(t): return set(re.findall(r"[a-z0-9]+",low(t)))-{"the","of","and","group","arm","a","to","in","with","for","mg","participants","received","will","were","be","patients","subjects"}
def jac(a,b): a,b=words(a),words(b); return len(a&b)/len(a|b) if a|b else 0
def sim(g,a):
    t1,t2=low(g.get("title")),low(a.get("label"))
    return max(jac(t1,t2),SequenceMatcher(None,t1,t2).ratio()*.9)+.6*jac(g.get("title","")+" "+g.get("description",""),a.get("label","")+" "+a.get("description","")+" "+" ".join(a.get("interventionNames",[])))
def cover(g,h,a,b):
    """Share of the title words that set group g apart from group h found in arm a, minus the share found in arm b."""
    w=words(g.get("title"))-words(h.get("title")); full=lambda x:words(" ".join([x.get("label") or "",x.get("description") or ""]+x.get("interventionNames",[])))
    return (len(w&full(a))-len(w&full(b)))/len(w) if w else 0
def keyword_side(t1,t2):
    """Which title alone carries a control word, ignoring words after 'plus/+/and' for add-on designs."""
    f=lambda t:bool(re.search(STRONG,low(t))); a,b=f(t1),f(t2)
    return 0 if a and not b else 1 if b and not a else None
def comparator(s,groups):
    """Index (0/1) of the comparator group, or None, with the reason."""
    A=s["protocolSection"]["armsInterventionsModule"]["armGroups"]; g=groups
    kw=keyword_side(g[0]["title"],g[1]["title"])
    same=sim(g[0],A[0])+sim(g[1],A[1])+.5*(cover(g[0],g[1],A[0],A[1])+cover(g[1],g[0],A[1],A[0])); swap=sim(g[0],A[1])+sim(g[1],A[0]); mapped=abs(same-swap)>=.1
    arm=(A[0],A[1]) if same>swap else (A[1],A[0]); T=[a.get("type") for a in arm]; R=[RANK.get(t) for t in T]
    if T[0]!=T[1] and "OTHER" in T:                    # OTHER is a comparator only opposite EXPERIMENTAL
        R=[1 if t=="OTHER" else r for t,r in zip(T,R)]
        if "EXPERIMENTAL" not in T: R=[None,None]
    typ=None
    if None not in R and R[0]!=R[1]: typ=0 if R[0]>R[1] else 1
    if not mapped:
        return (kw,"title keyword (arms not mapped)") if kw is not None else (None,"result groups not mapped to registered arms")
    if typ is not None:
        if kw is not None and kw!=typ: return None,"arm type and title disagree"
        return typ,"arm type"
    k2=kw if kw is not None else keyword_side(arm[0].get("label"),arm[1].get("label"))
    return (k2,"title keyword (types not distinguishing)") if k2 is not None else (None,"both arms have the same or an uninformative type")

# ---------- 2x2 table
KM=r"kaplan|cumulative incidence|actuarial|life[- ]table|product[- ]limit|time[- ]to[- ]event|event[- ]free survival|progression[- ]free survival|overall survival|disease[- ]free survival|survival rate|survival probab"
MODEL=r"least[- ]squares?|\bmodel[- ](based|adjusted|estimated)|multiple imputation|imputed (estimate|data)|estimated from"
NEG=r"^\s*(no\b|not\b|non|without|absent|absence|negative|none|fail|did not|never|unsuccess|not? |incomplete|alive\b.*without)"
def fits(v,d,n):
    """Integer event counts whose percentage of n rounds to v (d decimals); either rounding of exact halves is allowed."""
    h=.5*10**-d+1e-7; a=math.ceil((v-h)*n/100-EPS); b=math.floor((v+h)*n/100+EPS)
    a,b=max(a,0),min(b,n); return (a,b) if a<=b else None
def table(s,o):
    """Returns dict(ok, reason, detail, group order as posted: events lo/best/hi, n, flags)."""
    F=[]; k=unit_kind(o); bad=lambda r,d:dict(ok=False,reason=r,detail=d,flags=F)
    G=o.get("groups",[]); keep=[g for g in G if not re.fullmatch(r"\s*(total|overall|all|combined|all (participants|patients|subjects))( group)?\s*",low(g.get("title")))]
    if len(keep)!=len(G): F.append("total group dropped")
    if len(keep)!=2: return bad("missing information","one result group") if len(keep)<2 else bad("ambiguous reporting","more than two result groups")
    if k=="units" or (o.get("typeUnitsAnalyzed") and o.get("paramType")!="COUNT_OF_PARTICIPANTS" and not re.match(PEOPLE,low(o["typeUnitsAnalyzed"]))):
        return bad("denominator","units other than participants")
    C=o["classes"]; ids=[g["id"] for g in keep]
    pair=len(C)==2 and all(len(q["categories"])==1 for q in C) and len({bool(re.search(NEG,low(q.get("title")))) for q in C})==2
    if len(C)>1 and not pair: return bad("ambiguous reporting","several result rows")
    c=C[0]; D=c.get("denoms") or o.get("denoms") or []
    D=[d for d in D if re.match(PEOPLE,low(d["units"]))] or D
    N=[]
    for i in ids:
        v=[num(x["value"]) for d in D[:1] for x in d["counts"] if x["groupId"]==i]
        if not v or v[0] is None: return bad("missing information","no denominator")
        N.append(int(v[0][0]))
    if min(N)==0: return bad("missing information","an arm with nobody analysed")
    cats=[dict(q["categories"][0],title=q.get("title")) for q in C] if pair else c["categories"]; V=[]
    for q in cats:
        r=[]
        for i in ids:
            v=[num(m.get("value")) for m in q.get("measurements",[]) if m["groupId"]==i]; r.append(v[0] if v else None)
        V.append(r)
    if any(x is None for r in V for x in r): return bad("missing information","value absent or not a number")
    e=0
    if len(cats)==2:
        tot=[V[0][j][0]+V[1][j][0] for j in(0,1)]; full=N if k=="count" else [100,100] if k=="percent" else [1,1]
        if any(abs(tot[j]-full[j])>(.11 if k=="percent" else .011 if k=="proportion" else 0) for j in(0,1)): return bad("ambiguous reporting","several result rows" if pair else "two categories that are not complements")
        n1,n2=(bool(re.search(NEG,low(q.get("title")))) for q in cats)
        e=1 if n1 and not n2 else 0; F.append("two complementary categories")
        if n1==n2: F.append("event category taken as first")
    v=V[e]; text=" ".join(low(o.get(x)) for x in("title","description","populationDescription","unitOfMeasure"))
    if min(x[0] for x in v)<0: return bad("arithmetic","negative value")
    if k=="count":
        if any(abs(x[0]-round(x[0]))>EPS for x in v): return bad("arithmetic","count that is not a whole number")
        if any(x[0]>n for x,n in zip(v,N)): return bad("arithmetic","count larger than denominator")
        E=[(int(round(x[0])),)*3 for x in v]
        if o.get("paramType")=="NUMBER" and re.search(r"percent|%|proportion|\brate\b",low(o.get("title"))): F.append("title suggests a percentage but unit is a count")
    else:
        if re.search(KM,text): return bad("time-to-event estimate","percentage from a survival analysis")
        mod=bool(re.search(MODEL,text)); M=("model-based estimate","percentage from a model or imputation")
        if k=="proportion" and max(x[0] for x in v)<=1: v=[(x[0]*100,max(x[1]-2,-2)) for x in v]
        if max(x[0] for x in v)>100: return bad("arithmetic","percentage above 100")
        E=[]
        for x,n in zip(v,N):
            r=fits(x[0],x[1],n)
            if r is None: return bad(*M) if mod else bad("denominator","percentage not attainable with the posted denominator")
            b=min(max(round(x[0]*n/100),r[0]),r[1]); E.append((r[0],b,r[1]))
        if mod and any(a!=b for a,_,b in E): return bad(*M)
        F.append("converted from percentage")
        if any(100*10**x[1]<=n for x,n in zip(v,N)): F.append("denominator not testable")
        if any(a!=b for a,_,b in E): F.append("event count not unique")
    return dict(ok=True,reason="",detail="",events=E,n=N,group_ids=ids,groups=keep,flags=F)
def reconstruct(s):
    o=primary(s); t=table(s,o); t["comp"]=None; t["comp_why"]=""
    if t["ok"]:
        t["comp"],t["comp_why"]=comparator(s,t["groups"])
        if t["comp"] is None: t["reason"],t["detail"]="arm role unclear",t["comp_why"]
    t["full"]=t["ok"] and t["comp"] is not None; return t

# ---------- effects (a/n1 index arm, c/n0 reference arm)
def effects(a,n1,c,n0):
    p1,p0=a/n1,c/n0; wil=lambda x,n:((x+Z*Z/2-(q:=Z*math.sqrt(x*(n-x)/n+Z*Z/4)))/(n+Z*Z),(x+Z*Z/2+q)/(n+Z*Z))
    (l1,u1),(l0,u0)=wil(a,n1),wil(c,n0); d=p1-p0
    out={"RD":(d,d-math.sqrt((p1-l1)**2+(u0-p0)**2),d+math.sqrt((u1-p1)**2+(p0-l0)**2)),"RR":None,"OR":None,"corrected":False}
    if (a==0 and c==0) or (a==n1 and c==n0): return out
    z=.5 if 0 in(a,c,n1-a,n0-c) else 0; out["corrected"]=bool(z)
    a,b,c,e=a+z,n1-a+z,c+z,n0-c+z
    rr=math.log(a/(a+b)/(c/(c+e))); sr=math.sqrt(max(1/a-1/(a+b)+1/c-1/(c+e),0)); lo=math.log(a*e/b/c); so=math.sqrt(1/a+1/b+1/c+1/e)
    out["RR"]=tuple(map(math.exp,(rr,rr-Z*sr,rr+Z*sr))); out["OR"]=tuple(map(math.exp,(lo,lo-Z*so,lo+Z*so))); return out

# ---------- sponsor-posted analyses
def measure(a):
    t=re.sub(r"\s+"," ",low(a.get("paramType")))
    if not t: return None
    if re.search(r"hazard|incidence rate|event rate|rate ratio|annuali|efficacy|reduction|log|mean|median|slope|win ratio|coefficient|regression|chi|p-?value|z value|beta|number needed|hodges",t):
        return None
    if re.search(r"odds",t): return "OR"
    if re.search(r"(risk|proportion|relative|prevalence|response).{0,25}ratio|ratio of (the )?(proportion|risk|percent|response)|relative risk|^rr$",t): return "RR"
    if re.search(r"risk diff|differen.{0,60}(proportion|percent|rate|response|risk|%|remission|success|respon)|(proportion|percent\w*|rate|response|responder|risk|%|treatment|adjusted|absolute)s?\b.{0,40}differen|^(estimated )?(the )?difference$|^diff$|absolute risk",t): return "RD"
    return None
CRUDE=r"chi|fisher|miettinen|nurminen|farrington|newcombe|wald|z[- ]?test|binomial|barnard|score|two proportions|difference in proportion|exact|pearson|normal approx|agresti|proportion"
MODELM=r"logistic|regression|cochran|mantel|cmh|mixed|generali[sz]ed|gee|poisson|ancova|anova|bayes|linear|model|log rank|cox|t-test|wilcoxon|mcnemar"
ADJ=r"adjust|stratif|stratum|strata|covariat|controlling for|controlled for|weighted|imput|multivaria|mixed[- ]effect|random[- ]effect|repeated measure|propensity|bayes|cluster|common (risk|odds|difference|rate)"
UNADJ=r"unadjusted|un-adjusted|unstratified|crude|not adjusted|without adjust|no adjust"
def tier(a):
    """crude / unstated / model / adjusted, from the declared method and free text."""
    t=" ".join(low(a.get(x)) for x in("statisticalMethod","statisticalComment","estimateComment","paramType","groupDescription","testedNonInferiorityComment","nonInferiorityComment","otherAnalysisDescription"))
    t2=re.sub(UNADJ,"",t); t2=re.sub(r"adjust\w* (for|of) (multipl|continuity)\w*|(multipl|continuity)\w* adjust\w*|p-?value\w* (was|were|is)? ?(not )?adjusted for multipl\w*","",t2); m=low(a.get("statisticalMethod"))
    if re.search(ADJ,t2): return "adjusted"
    if re.search(MODELM,m): return "model"
    if re.search(CRUDE,m): return "crude"
    return "unstated" if not m else "model"
def hyper_mle(a,n1,c,n0):
    """Conditional maximum-likelihood odds ratio, as printed by some Fisher-test routines."""
    from math import lgamma
    m=a+c; lo,hi=max(0,m-n0),min(n1,m)
    if a in(lo,hi): return None
    C=lambda n,k:lgamma(n+1)-lgamma(k+1)-lgamma(n-k+1); w=[(x,C(n1,x)+C(n0,m-x)) for x in range(lo,hi+1)]
    def f(t):
        q=[y+x*t for x,y in w]; M=max(q); e=[math.exp(y-M) for y in q]; return sum(x*z for (x,_),z in zip(w,e))/sum(e)-a
    return math.exp(brentq(f,-30,30))
def reach(E,n,i,j,meas,swap=False):
    """Smallest and largest value of the effect of group i versus j over the event counts allowed by rounding."""
    out=[]
    for a in {E[i][0],E[i][1],E[i][2]}:
        for c in {E[j][0],E[j][1],E[j][2]}:
            x,y=(n[i]-a,n[j]-c) if swap else (a,c); p,q=x/n[i],y/n[j]
            if meas=="RD": out.append(p-q)
            elif meas=="RR" and q>0: out.append(p/q)
            elif meas=="OR" and q>0 and p<1 and q<1: out.append(p*(1-q)/((1-p)*q))
    return (min(out),max(out)) if out else None
def hit(r,x,d,scale=1):
    if r is None: return False
    h=.5*10**-d+1e-7; return r[0]*scale-h<=x<=r[1]*scale+h
def compare(t,a,meas):
    """Classify a posted estimate against the reconstruction. Direction is judged against the rule-based comparator."""
    v=num(a.get("paramValue"))
    if v is None: return None
    x,d=v; E,n=t["events"],t["n"]; c=t["comp"]; i=1-c; S=(100,1) if meas=="RD" else (1,)
    f=lambda i,j,sw=False:next((s for s in S if hit(reach(E,n,i,j,meas,sw),x,d,s)),None)
    r=dict(meas=meas,posted=x,dec=d,scale=None,null=f(i,c) is not None and f(c,i) is not None)
    if (s:=f(i,c)) is not None: r.update(cls="match",scale=s); return r
    if (s:=f(c,i)) is not None: r.update(cls="reversed",scale=s); return r
    if meas=="RR" and f(i,c,True) is not None: r.update(cls="other outcome",scale=1); return r
    if meas=="RR" and f(c,i,True) is not None: r.update(cls="other outcome, reversed",scale=1); return r
    b=lambda i,j:(E[i][1],n[i],E[j][1],n[j])
    if meas=="OR":
        for (p,q),nm in(((i,c),"alternative estimator"),((c,i),"alternative estimator, reversed")):
            m=hyper_mle(*b(p,q)); m2=effects(*b(p,q))["OR"]
            if (m and hit((m,m),x,d)) or (m2 and hit((m2[0],m2[0]),x,d)): r.update(cls=nm,scale=1); return r
    for k in("OR","RR","RD"):                       # the value belongs to another effect measure than the one named
        if k!=meas and d>=1 and abs(x-1)>.05:
            for p,q in((i,c),(c,i)):
                if any(hit(reach(E,n,p,q,k),x,d,s) for s in((100,1) if k=="RD" else (1,))): r.update(cls="wrong measure label",scale=1,actual=k); return r
    ef=lambda i,j:effects(*b(i,j))[meas]
    if meas=="RD":
        y=ef(i,c)[0]; 
        if abs(x-100*y)<=1 : r.update(cls="close",scale=100)
        elif abs(x+100*y)<=1: r.update(cls="close, reversed",scale=100)
        elif abs(x-y)<=.01 and abs(x)<1: r.update(cls="close",scale=1)
        elif abs(x+y)<=.01 and abs(x)<1: r.update(cls="close, reversed",scale=1)
        else: r.update(cls="discrepant",scale=100)
    else:
        y=ef(i,c); r["scale"]=1
        if y is None or x<=0: r["cls"]="discrepant"
        elif abs(math.log(x/y[0]))<=.05: r["cls"]="close"
        elif abs(math.log(x*y[0]))<=.05: r["cls"]="close, reversed"
        else: r["cls"]="discrepant"
    return r
# ---------- outcome valence
GOOD=r"respon(se|der|ded)|remission|cure|success|heal(ed|ing)|resol(ution|ved)|improve|achiev|clearance|clear skin|abstinen|surviv|recover|serocon|seroprotect|eradicat|live birth|pregnan|sustained virologic|undetectable|complet(ed|ion) |control(led)? |relief|free (of|from)|free\b|vaccinat|uptake|adheren|retention|normali[sz]"
BADW=r"adverse|death|mortal|died|failure|relapse|recurr|infection|bleed|hemorrh|haemorrh|thromb|stroke|infarct|complication|toxicit|progress(ion|ed)|nausea|vomit|pain|delirium|hypotens|hypoglyc|readmi|hospitali|injur|fracture|rejection|exacerbat|incidence of|rescue|discontinu|fever|symptomatic|mace|events?\b"
def valence(o):
    t=low(o.get("title")); g,b=bool(re.search(GOOD,t)),bool(re.search(BADW,t))
    return "favourable" if g and not b else "unfavourable" if b and not g else "conflicting words" if g else "no recognised word"
