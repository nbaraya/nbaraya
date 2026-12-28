"""POST HOC. Do small patient sets that cover the measure logic also expose faults?
Every elementary condition in the reference code is recorded as true or false for each patient ("condition coverage"). Patients are added in
random order whenever they cover something new, until coverage is complete. Usage: coverage.py DIR"""
import ast, sys, pickle, json, os, numpy as np
import mutate, suites
from measures import MEASURES
rng=np.random.default_rng(3); HIT=set()
def rec(i,v): HIT.add((i,bool(v))); return v
class Ins(ast.NodeTransformer):
    n=0
    def wrap(s,x): s.n+=1; return ast.Call(ast.Name("_rec",ast.Load()),[ast.Constant(s.n),x],[])
    def visit_BoolOp(s,x): s.generic_visit(x); x.values=[v if isinstance(v,ast.BoolOp) or (isinstance(v,ast.Call) and getattr(v.func,"id","")=="_rec") else s.wrap(v) for v in x.values]; return x
    def visit_Compare(s,x): s.generic_visit(x); return s.wrap(x)
    def visit_If(s,x):
        s.generic_visit(x)
        if not (isinstance(x.test,ast.BoolOp) or (isinstance(x.test,ast.Call) and getattr(x.test.func,"id","")=="_rec")): x.test=s.wrap(x.test)
        return x
t=ast.fix_missing_locations(Ins().visit(ast.parse(mutate.SRC))); ns={"_rec":rec}; exec(compile(t,"ins","exec"),ns); F=ns["MEASURES"]
def cover(m,pool):
    o=[]
    for p in pool: HIT.clear(); r=F[m](p); o.append(frozenset(HIT)); 
    return o
def greedy(cov,want,target):
    have=set(); s=[]
    for i in rng.permutation(len(cov)):
        if not cov[i]<=have: have|=cov[i]; s.append(i)
        if len(have&want)>=target*len(want): break
    return s,len(have&want)/len(want)
syn=pickle.load(open(sys.argv[1]+"/synthea.pkl","rb")); K={k:pickle.load(open(f"{sys.argv[1]}/{k}.pkl","rb")) for k in ("systematic","heldout")}
for m in F:
    for p in syn[:300]: assert F[m](p)==MEASURES[m](p)        # instrumentation does not change results
res={}; det={k:{a:[] for a in ("cov95","cov100","synthea_max")} for k in K}; size={a:[] for a in ("cov95","cov100","synthea_max")}; per={}
for i,m in enumerate(F):
    W=suites.witness_pool(20000,7000+i); cs,cb,cw=cover(m,syn),cover(m,suites.boundary_suite(m)),cover(m,W); want=set().union(*cs,*cb,*cw); S=set().union(*cs)
    both=cs+cw; S1=[greedy(both,want&set().union(*both),.95) for _ in range(200)]; S2=[greedy(both,want&set().union(*both),1.) for _ in range(200)]; S3=[greedy(cs,S,1.) for _ in range(200)]
    per[m]=dict(conditions=len(want),synthea=len(S&want)/len(want),boundary=len(set().union(*cb)&want)/len(want),size95=float(np.mean([len(s) for s,_ in S1])),size100=float(np.mean([len(s) for s,_ in S2])),size_synthea=float(np.mean([len(s) for s,_ in S3])))
    for k,d in K.items():
        for x,o in zip(d["meta"],d["out"]):
            if x["measure"]!=m or o is None: continue
            r=d["ref"][m]; bs=o["synthea"]!=r["synthea"]; bw=o["witness"]!=r["witness"]; bb=(o["boundary"]!=r["boundary"]).any()
            if not (bs.any() or bw.any() or bb): continue
            b=np.concatenate([bs,bw]); det[k]["cov95"].append(np.mean([b[s].any() for s,_ in S1])); det[k]["cov100"].append(np.mean([b[s].any() for s,_ in S2])); det[k]["synthea_max"].append(np.mean([bs[s].any() for s,_ in S3]))
w={m:per[m]["conditions"] for m in per}; tot=sum(w.values())
res=dict(by_measure=per,coverage=dict(synthea=sum(per[m]["synthea"]*w[m] for m in per)/tot,boundary=sum(per[m]["boundary"]*w[m] for m in per)/tot),detection={k:{a:float(np.mean(v)) for a,v in det[k].items()} for k in det},n={k:len(det[k]["cov95"]) for k in det},
  size_range={a:[min(per[m][a] for m in per),max(per[m][a] for m in per)] for a in("size95","size100","size_synthea")})
json.dump(res,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","05_Results","coverage.json"),"w"),indent=1); print(json.dumps(res,indent=0))
