"""usage: 02_simulate.py TMP PART   - runs scenario streams, saves running maxima to TMP/sim (not the repo)"""
import sys,os,time,zlib,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import simlib as S
TMP,PART=sys.argv[1],sys.argv[2]; os.makedirs(f"{TMP}/sim",exist_ok=True)
SC={"none":{}, "step15":dict(OR=1.5),"step125":dict(OR=1.25),"step20":dict(OR=2.0),"gradual":dict(OR=1.5,ramp=120),
 "prevalence":dict(prev=1.5),"feed":dict(feed=.5),"casemix":dict(casemix=.5),"vol_up":dict(vol=1.5),"vol_down":dict(vol=.67),
 "faster":dict(lag2=1.0),"slower":dict(lag2=15.0),"asc_up":dict(asc2=1.0),"asc_down":dict(asc2=.75),
 "step15+vol_down":dict(OR=1.5,vol=.67),"step15+slower":dict(OR=1.5,lag2=15.0),"step15+asc_down":dict(OR=1.5,asc2=.75)}
def jobs():
    for s in SC: yield "A",("diabetes",0,30,"event_first",s)
    for pr in("same_delay","event_late"):
        for s in("none","step15","vol_up","vol_down","faster","slower","asc_up","asc_down"): yield "B",("diabetes",0,30,pr,s)
    for v in(10,100):
        for s in("none","step15"): yield "C",("diabetes",0,v,"event_first",s)
    for s in SC: yield "D",("icu",0,10,"event_first",s)
    for s in("none","step15"): yield "D",("icu",0,30,"event_first",s)
    for sd in range(1,6):
        for ds in("diabetes","icu"):
            for s in("none","step15"): yield "E",(ds,sd,30 if ds=="diabetes" else 10,"event_first",s)
def main():
    for part,(ds,sd,v,pr,s) in jobs():
        if part not in PART: continue
        for rep,n in ([("cal",4000 if sd==0 else 2000)]+([("chk",2000)] if sd==0 else []) if s=="none" else [("alt",2000 if sd==0 else 1000)]):
            name=f"{ds}-{sd}-{v}-{pr}-{s}-{rep}"; f=f"{TMP}/sim/{name}.npy"
            if os.path.exists(f): continue
            t=time.time(); pool=np.load(f"{TMP}/pool_{ds}_{sd}.npz")
            r=S.simulate(pool,n,v,zlib.crc32(name.encode()),proc=pr,misspec=(part=='A'),**SC[s]); np.save(f+".tmp.npy",r); os.rename(f+".tmp.npy",f)
            print(name,round(time.time()-t),"s",flush=True)
if __name__=="__main__": main()
