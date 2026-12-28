"""Second generator + slow monitors, no simlib simulation code. N streams, 10 patients/day, step OR 1.5; compares with results.json.
usage: verify_end_to_end.py TMP"""
import sys,os,json,math,random,re,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); TMP=sys.argv[1]; SEED,N=int(sys.argv[2]),int(sys.argv[3])
src=open(f"{H}/verify.py").read().split("idx=[0,1,2,3")[0]; ns={"__file__":f"{H}/verify.py"}; exec(src,ns)     # reuse only the slow reimplementation
pool=np.load(f"{TMP}/pool_diabetes_0.npz"); Y,P=pool["y"].tolist(),pool["p"].tolist(); rnd=random.Random(SEED)
R=json.load(open(f"{H}/../05_Results/results.json")); lim=R["limits"]["diabetes|0|10|event_first"]; ref=R["main"]["diabetes|0|10|event_first|step15"]
def pois(l):
    k,p,L=0,1.,math.exp(-l)
    while True:
        p*=rnd.random()
        if p<=L: return k
        k+=1
def stream():
    rec=[]
    for d in range(515):
        for _ in range(pois(10)):
            i=rnd.randrange(len(P)); y,p=Y[i],P[i]
            if d>=150 and y==0:
                o=1.5*p/(1-p); t=o/(1+o)
                if rnd.random()<1-(1-t)/(1-p): y=1
            if rnd.random()<(.10 if y else .05): D=999
            else: D=min(120,(rnd.randint(1,30) if y else 30)+int(math.floor(rnd.gammavariate(25/16,16/5)+.5)))
            rec.append((d,y,p,D))
    return rec
names=["oracle_cusum","complete_cusum","maturity_cusum","adjusted_cusum"]; out=[]
for s in range(N):
    st=ns["slow"](stream(),"event_first",43)[:4]; out.append([next((t-149 for t in range(150,515) if st[m][t]>lim[n]),365) for m,n in enumerate(names)])
a=np.array(out,float); res={}
for m,n in enumerate(names): res[n]=dict(independent=a[:,m].mean(),se=a[:,m].std(ddof=1)/N**.5,results=ref[n]["rmdt"])
d=a[:,2]-a[:,3]; res["maturity-adjusted"]=dict(independent=d.mean(),se=d.std(ddof=1)/N**.5,results=ref["contrasts"]["maturity-adjusted_cusum"]["estimate"])
for v in res.values(): v["z"]=(v["independent"]-v["results"])/v["se"]; v["passed"]=bool(abs(v["z"])<3)
json.dump(res,open(f"{H}/verification_end_to_end_seed{SEED}.json","w"),indent=1); print(json.dumps(res,indent=1))
