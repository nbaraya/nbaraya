"""Draw 30 disagreements at random (seed 30) from the main comparison and print their records for reading. Usage: WORKDIR RESULTS OUT.txt"""
import sys, json, gzip, pandas as pd
W,R,O=sys.argv[1:4]; C=pd.read_csv(f"{R}/comparison.csv"); d=C[C.cls!="match"].sample(30,random_state=30).sort_values("nct"); want=dict(zip(d.nct,d.itertuples()))
with open(O,"w") as f:
    for l in gzip.open(f"{W}/evaluation.jsonl.gz","rt"):
        if l[:200].find('NCT')<0: continue
        i=l[l.find('"nctId": "')+10:][:11]
        if i not in want: continue
        s=json.loads(l); o=next(x for x in s["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"] if x["type"]=="PRIMARY"); r=want[i]; p=s["protocolSection"]
        f.write(f"\n######## {i} class={r.cls} measure={r.measure} tier={r.tier} idx={r.idx} posted={r.value} recon={r.recon} | RD={r.RD:.4f} RR={r.RR:.4f} OR={r.OR:.4f} comp={r.comp}\n")
        f.write("ARMS "+json.dumps([(a["label"],a.get("type"),a.get("description","")[:250]) for a in p["armsInterventionsModule"]["armGroups"]])+"\n")
        q={k:o.get(k) for k in("title","description","populationDescription","paramType","unitOfMeasure","timeFrame","typeUnitsAnalyzed")}; f.write(json.dumps(q)+"\nGROUPS "+json.dumps([(g["id"],g["title"],g.get("description","")[:250]) for g in o["groups"]])+"\nDENOMS "+json.dumps(o.get("denoms"))+"\nCLASSES "+json.dumps(o["classes"])+"\n")
        for a in o["analyses"]: f.write("ANALYSIS "+json.dumps(a)+"\n")
        f.write("FLOW "+json.dumps([(m.get("type"),[x.get("numSubjects") for x in m["achievements"]]) for q in s["resultsSection"].get("participantFlowModule",{}).get("periods",[])[:1] for m in q["milestones"]])+"\n")
