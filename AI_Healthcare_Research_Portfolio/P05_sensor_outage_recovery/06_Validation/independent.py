"""Second program for the primary setting, written from the protocol without importing the study code. Usage: independent.py RAW OUT.json
Differences: reads the raw files itself, plain loops for episodes, own bootstrap."""
import sys,glob,json,gzip,io,csv,hashlib,datetime as dt,collections,numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as G
RAW,OUT=sys.argv[1:3]; people=collections.OrderedDict()
def num(x): return {"Low":40.,"High":400.}.get(x) or (float(x) if x not in("","NA") else None)
def ts(x): return dt.datetime.fromisoformat(x).timestamp()/60
for f in glob.glob(RAW+"/colas/x/S1/case*.csv"):
    r=list(csv.DictReader(open(f))); day=0; last=-1; L=[]
    for q in r:
        h,m,s=map(int,q["hora"].split(":")); c=h*60+m+s/60
        if c<last: day+=1
        last=c; v=num(q["glucemia"])
        if v is not None: L.append((day*1440+c,v))
    people["colas_"+"".join(c for c in f.split("case")[-1] if c.isdigit())]=L
for q in csv.DictReader(io.TextIOWrapper(gzip.open(RAW+"/hall/s010")),delimiter="\t"):
    v=num(q["GlucoseValue"])
    if v is not None: people.setdefault("hall_"+q["subjectId"],[]).append((ts(q["InternalTime"]),v))
for f in glob.glob(RAW+"/big/Dexcom_*.csv"):
    people["bigideas_"+f[-7:-4]]=[(ts(q[1]),num(q[7])) for q in csv.reader(open(f)) if q[2]=="EGV"]
for f in glob.glob(RAW+"/d1/*.csv"):
    people["d1namo_"+f.split("__")[1]]=[(ts(q["date"]+" "+q["time"]),float(q["glucose"])*18.018) for q in csv.DictReader(open(f)) if q["type"]=="cgm"]
def runs(L):
    L=sorted(dict(reversed(L)).items()); out=[[L[0][1]]]
    for (a,_),(b,v) in zip(L,L[1:]):
        if 4<=b-a<=6: out[-1].append(v)
        else: out.append([v])
    return [np.array(x) for x in out if len(x)>=30]
is_train=lambda p:p[:4] in("cola","hall") and int(hashlib.sha256(("P05"+p).encode()).hexdigest(),16)%100<50
f=lambda w:[w[i]-w[-1] for i in range(11)]+[w[-1]]
X=[];Y=[]
for p,L in people.items():
    if is_train(p):
        for g in runs(L):
            for e in range(11,len(g)-12): X.append(f(g[e-11:e+1])); Y.append(g[e+6]-g[e])      # last start as in the study: needs 12 later readings
print(len(X)); m=G(max_iter=200,learning_rate=.06,max_leaf_nodes=31,min_samples_leaf=100,early_stopping=False,random_state=0).fit(np.array(X),np.array(Y))
res={}; N=12
for p,L in people.items():
    if is_train(p): continue
    W={a:[] for a in("complete","forward_fill","interpolation","sees_hidden")}; T=[];C=[];pos=[]
    for g in runs(L):
        for s in range(24,len(g)-N-36+1,3):
            v=list(g); a=g[s-1]; b=g[s+N]
            ff=np.array(v); ff[s:s+N]=a; li=np.array(v)
            for j in range(N): li[s+j]=a+(b-a)*(j+1)/(N+1)
            for k in range(24):
                t=s+N+k
                for z,q in(("complete",g),("forward_fill",ff),("interpolation",li)): W[z].append(f(q[t-11:t+1]))
                T.append(g[t+6]); C.append(g[t]); pos.append(k)
    if not T: continue
    T,C,pos=map(np.array,(T,C,pos)); A={}
    for z in("complete","forward_fill","interpolation"): A[z]=np.abs(np.clip(C+m.predict(np.array(W[z])),40,400)-T)
    A["last_value"]=np.abs(C-T); A["wait"]=np.where(pos<11,A["last_value"],A["complete"]); n=len(T)/24
    res[p]={z:float((A[z]-A["complete"]).sum()/n*5/60) for z in A}|{"mae":float(A["complete"].mean()),"n":n}
ps=list(res); ds=[p.split("_")[0] for p in ps]; g=np.random.default_rng(77); o={"participants":len(ps),"episodes":sum(res[p]["n"] for p in ps),"training_rows":len(X),"reference_mae":float(np.mean([res[p]["mae"] for p in ps]))}
I=[np.concatenate([g.choice([i for i,d in enumerate(ds) if d==u],ds.count(u)) for u in sorted(set(ds))]) for _ in range(2000)]
def e(v): v=np.array(v); return dict(est=float(v.mean()),ci=[float(x) for x in np.percentile([v[i].mean() for i in I],[2.5,97.5])])
for z in("forward_fill","interpolation","last_value","wait"): o[z]=e([res[p][z] for p in ps])
o["interpolation_minus_wait"]=e([res[p]["interpolation"]-res[p]["wait"] for p in ps]); json.dump(o,open(OUT,"w"),indent=1); print(o)
