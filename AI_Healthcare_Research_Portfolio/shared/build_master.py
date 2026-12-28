"""Write the master files from shared/status.json, shared/screen_decisions.json and shared/journals.csv."""
import json, csv, os, datetime as d
H=os.path.dirname(os.path.abspath(__file__)); R=H+"/.."; S=json.load(open(H+"/screen_decisions.json")); T=json.load(open(H+"/status.json")); J={r["journal"]:r for r in csv.DictReader(open(H+"/journals.csv"))}
B=json.load(open(H+"/brief_titles.json")); now=d.datetime.now(d.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
COL=["Project number","Working title","Research question","Novelty assessment","Scientific potential","Feasibility","Data access","Literature status","Protocol status","Analysis status","Validation status","Manuscript status","Journal target","Mandatory publication fees","Outstanding limitations","Human review requirements","Next action","Overall status","Folder"]
rows=[]
for s in sorted(S,key=lambda x:x["no"]):
    n=str(s["no"]); t=T["projects"].get(n,{}); 
    rows.append([f"P{int(n):02d}",s["title"],B[n],f"{s['decision']}: {s['reason']}",s["potential"],s["feasibility"],s["data"],t.get("literature","Title and abstract screen"),t.get("protocol","None"),t.get("analysis","None"),t.get("validation","None"),t.get("manuscript","None"),t.get("journal","Not chosen"),t.get("fees","Not assessed"),t.get("limits",""),t.get("human","None yet"),t.get("next",""),t["status"],t.get("folder","")])
csv.writer(open(R+"/MASTER_RESEARCH_TRACKER.csv","w")).writerows([COL]+rows)
w=lambda f,x: open(f"{R}/{f}","w").write(x.strip()+"\n")
C={}
for r in rows: C[r[17]]=C.get(r[17],0)+1
w("MASTER_PROGRESS.md",f"""# Master progress
Updated {now}. Regenerate with `python shared/build_master.py` after editing `shared/status.json`.

**Summary:** """+"; ".join(f"{v} {k}" for k,v in sorted(C.items(),key=lambda x:-x[1]))+""". No manuscript is submission-ready. Every drafted paper needs the author's own verification first.

| Project | Title | Status | Main result or reason | Next action |
|---|---|---|---|---|
"""+"\n".join(f"| {r[0]} | {r[1]} | {r[17]} | {T['projects'][str(int(r[0][1:]))].get('result','')} | {r[16]} |" for r in rows)+"\n\n## Log\n"+"\n".join(f"- {x}" for x in T["log"]))
w("PUBLICATION_STRATEGY.md","""# Publication strategy
**Confirm everything on the journal's own site before submitting.** Several publishers block automated reading, so only some rules below come from official pages. Journals missing from the Directory of Open Access Journals (DOAJ) are not fully open access, so a route without a mandatory fee is likely but not confirmed.

## Targets
| Paper | Ambitious | Realistic | Fallback |
|---|---|---|---|
"""+"\n".join(f"| P{int(n):02d} {next(s['title'] for s in S if s['no']==int(n))} | "+" | ".join(t["targets"])+" |" for n,t in sorted(T["projects"].items(),key=lambda x:int(x[0])) if "targets" in t)+"""

## Journals
| Journal | Model | Open-access charge | What we know of the rules | Confirmed? |
|---|---|---|---|---|
"""+"\n".join(f"| [{r['journal']}]({r['source']}) | {r['model']} | {r['open_access_charge']} | {r['limits_and_rules']} | {r['confirmed']} |" for r in J.values())+"""

## Advice
- Choose the subscription route at hybrid journals to avoid a charge.
- Do not send all papers at once. P01 and P14 use the same public ECG data; say so to editors.
- A run of solo-author, AI-assisted papers will attract scrutiny. Submit the one you can defend best first, and add co-authors where someone's expertise changes the work.
- Post protocols and code publicly (for example OSF and GitHub) before submission.""")
w("AUTHOR_ACTIONS_REQUIRED.md",T["author_actions"]); w("BLOCKERS.md",T["blockers"]); w("DATASET_INVENTORY.md",T["datasets"]); w("RESUME_INSTRUCTIONS.md",T["resume"]); print(C)
