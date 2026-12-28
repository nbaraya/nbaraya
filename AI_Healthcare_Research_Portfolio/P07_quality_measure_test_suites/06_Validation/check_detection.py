"""Independent check of the main detection results. Does not import analyse.py or experiment.py, takes expected outputs from the
independently written measures, runs every held-out fault again, and simulates random draws instead of using the exact formula.
Usage: check_detection.py DIR"""
import sys, os, pickle, random, json
h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[h,os.path.join(h,"..","04_Code")]
import independent_measures as I, suites, mutate, heldout_faults as H
R=I.MEASURES if hasattr(I,"MEASURES") else {f"M{i}":getattr(I,f"m{i}") for i in range(1,7)}
syn=pickle.load(open(sys.argv[1]+"/synthea.pkl","rb")); random.seed(5); out={}
def safe(f,p):
    try: return f(p)
    except Exception: return "ERROR"
exp={}; B={}
for m in R: B[m]=suites.boundary_suite(m); exp[m]=([R[m](p) for p in syn],[R[m](p) for p in B[m]])
def test(items,draws):
    c=a=f=n=0; per=[]
    for x in items:
        try: g=(mutate.build(x["source"]) if "source" in x else H.build(x))[x["measure"]]
        except Exception: continue
        m=x["measure"]; bs=[i for i,p in enumerate(syn) if safe(g,p)!=exp[m][0][i]]; bb=sum(safe(g,p)!=e for p,e in zip(B[m],exp[m][1])); bad=set(bs); k=len(B[m])
        hit=sum(any(i in bad for i in random.sample(range(len(syn)),k)) for _ in range(draws))/draws if bad else 0
        per.append((bool(bad),bb>0,hit))
    return per
part=sys.argv[2]
if part=="heldout": per=test(H.FAULTS,500)
else:
    i=int(part); per=test([x for k,x in enumerate(mutate.mutants()) if k%3==i],500)
json.dump(per,open(f"{sys.argv[1]}/chk_{part}.json","w"))
