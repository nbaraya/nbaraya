"""05_Results -> 08_Tables/*.csv"""
import os,json,pandas as pd
H=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(f"{H}/../05_Results/results.json")); P=json.load(open(f"{H}/../05_Results/posthoc_long_window.json")); M=R["main"]
f=lambda d,k,m=1,n=1: f"{m*d[k]:.{n}f} ({m*d[k+'_ci'][0]:.{n}f} to {m*d[k+'_ci'][1]:.{n}f})"
pd.DataFrame([dict(model=k,split=s,**v[k]) for s,v in R["models"].items() for k in v]).round(4).to_csv(f"{H}/../08_Tables/table1_models.csv",index=False)
r=[]
for ds,v,pr in [("diabetes",10,"event_first"),("diabetes",30,"event_first"),("diabetes",100,"event_first"),("diabetes",30,"same_delay"),("diabetes",30,"event_late"),("icu",10,"event_first"),("icu",30,"event_first")]:
    e=M[f"{ds}|0|{v}|{pr}|step15"]
    for ch in("cusum","oe"): r.append(dict(model=ds,per_day=v,labels=pr,chart=ch,**{s:f(e[f"{s}_{ch}"],"rmdt") for s in("oracle","complete","maturity","adjusted")},maturity_minus_adjusted="{:.1f} ({:.1f} to {:.1f})".format(e["contrasts"][f"maturity-adjusted_{ch}"]["estimate"],*e["contrasts"][f"maturity-adjusted_{ch}"]["ci"])))
pd.DataFrame(r).to_csv(f"{H}/../08_Tables/table2_detection_time.csv",index=False)
r=[]
for s in("none","casemix","vol_up","vol_down","faster","slower","asc_up","asc_down"):
    for ds,v,pr in(("diabetes",30,"event_first"),("diabetes",30,"same_delay"),("diabetes",30,"event_late"),("icu",10,"event_first")):
        e=(R["check"] if s=="none" else M).get(f"{ds}|0|{v}|{pr}|{s}")
        if e:
            for ch in("cusum","oe"): r.append(dict(change=s,model=ds,labels=pr,chart=ch,**{k:f(e[f"{k}_{ch}"],"p365",100) for k in("oracle","complete","maturity","adjusted")},maturity75_posthoc=f(P[s][f"maturity75_{ch}"],"p365",100) if (ds,pr)==("diabetes","event_first") and s in P else ""))
pd.DataFrame(r).to_csv(f"{H}/../08_Tables/table3_false_alarm_probability.csv",index=False)
