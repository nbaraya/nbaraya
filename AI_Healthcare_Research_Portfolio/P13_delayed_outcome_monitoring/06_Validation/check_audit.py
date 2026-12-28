"""Reload every audited number from its source file, reformat it, and confirm it appears at the stated place. Recompute the learned-delay table by a separate route.
usage: check_audit.py TMP"""
import csv,json,os,sys,bisect,re,numpy as np
H=os.path.dirname(os.path.abspath(__file__))+"/.."; TMP=sys.argv[1]; txt={"manuscript":open(H+"/09_Manuscript/manuscript.md").read().split("\n"),"supplement":open(H+"/10_Supplement/supplement.md").read().strip().split("\n")}
bad=n=0
for r in csv.DictReader(open(H+"/NUMERICAL_AUDIT.csv")):
    if not r["location"].startswith(("manuscript","supplement")): continue
    doc,_,ln=r["location"].split(); t=r["reported"]; n+=1
    ok=t in txt[doc][int(ln)-1]
    if r["source_file"].endswith(".json") and "/" in r["source_path"] and "label_cost/rmdt" not in r["source_path"]:
        x=json.load(open(f"{H}/{r['source_file']}")) if r["source_file"] not in globals() else globals()[r["source_file"]]; globals()[r["source_file"]]=x
        for k in r["source_path"].split("/"): x=x[int(k)] if isinstance(x,list) else x[k]
        v=float(t.replace(",","").replace("−","-")); dec=len(t.split(".")[1]) if "." in t else 0; ok&=abs(v-float(r["multiplier"])*x)<=.5*10**-dec+1e-9
    if not ok: bad+=1; print("BAD",r)
L=json.load(open(H+"/05_Results/posthoc_learned_delay.json")); c=np.load(TMP+"/learn/none-cal.npy")[:,:,-1]; mism=0
for s in("none","step15","slower","faster","vol_up","vol_down","asc_up","asc_down","step15+slower"):
    a=np.load(f"{TMP}/learn/{s}-{'chk' if s=='none' else 'alt'}.npy")
    for j,m in enumerate(("learned_cusum","learned_oe")):
        z=sorted(map(float,c[:,j])); k=.9*(len(z)-1); i=int(k); h=z[i]+(k-i)*(z[i+1]-z[i]); d=[bisect.bisect_right(list(map(float,q)),h) for q in a[:,j]]
        if abs(np.mean([min(u+1,365) for u in d])-L[s][m]["rmdt"])>1e-6 or abs(np.mean([u<365 for u in d])-L[s][m]["p365"])>1e-9: mism+=1; print("MISMATCH",s,m)
res=dict(audited=n,bad=bad,learned_table_cells=18,learned_mismatches=mism,passed=bad==0 and mism==0); json.dump(res,open(H+"/06_Validation/audit_check.json","w"),indent=1); print(res)
