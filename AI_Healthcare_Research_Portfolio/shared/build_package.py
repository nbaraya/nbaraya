"""Build a project's supporting files. Usage: build_package.py PROJECT_DIR
Reads PROJECT/package.src.md: sections start with '=== relative/path'. {{file:path|fmt}} tokens are filled from 05_Results
exactly as in the manuscript. Adds generic files, tables as CSV, a blinded manuscript, a title page, and a ZIP in archives/."""
import sys, re, os, json, csv, subprocess, zipfile, hashlib
here=os.path.dirname(os.path.abspath(__file__)); p=os.path.abspath(sys.argv[1]); name=os.path.basename(p)
D={}
def load(f):
    if f not in D:
        q=f"{p}/05_Results/{f}"; D[f]=json.load(open(q+".json")) if os.path.exists(q+".json") else list(csv.DictReader(open(q+".csv")))
    return D[f]
def fmt(v,k):
    if isinstance(v,list): return " to ".join(fmt(x,k) for x in v)
    v=float(v); n=int(k[1:] or 0)
    return {"p":f"{100*v:.{n}f}","f":f"{v:.{n}f}","i":f"{round(v):,}","d":f"{100*v:+.{n}f}","s":f"{v:+.{n}f}"}[k[0]].replace("-","−")
def tok(m):
    f,rest=m[1].split(":",1); path,k=rest.rsplit("|",1); v=load(f)
    for a in path.split("/"):
        if isinstance(v,list) and "=" in a: q=dict(x.split("=") for x in a.split("&")); v=[r for r in v if all(str(r[c])==z for c,z in q.items())]; assert len(v)==1,(a,len(v)); v=v[0]
        elif isinstance(v,list): v=v[int(a)]
        else: v=v[a]
    return fmt(v,k)
def put(path,t):
    os.makedirs(os.path.dirname(f"{p}/{path}") or p,exist_ok=True); open(f"{p}/{path}","w").write(t.strip()+"\n")
def docx(path): subprocess.run(["pandoc",os.path.basename(path),"-o",os.path.basename(path)[:-3]+".docx","--resource-path",".:.."],cwd=os.path.dirname(f"{p}/{path}"),check=True)
src=re.sub(r"\{\{(\w+:[^}]+)\}\}",tok,open(f"{p}/package.src.md").read()); parts=re.split(r"^=== (\S+)\n",src,flags=re.M)[1:]
S=dict(zip(parts[::2],parts[1::2])); assert "{{" not in src
for k,v in S.items(): put(k,v)
man=open(f"{p}/09_Manuscript/manuscript.md").read(); title=(re.search(r'title: "(.*?)"',man) or re.search(r'^# (.*)',man,flags=re.M))[1]
put("AI_USE_LOG.md",f"""# AI use log
Project: {title}

| Stage | Done by the AI system (Claude, Anthropic; including separate agents it started) | Done by the author |
|---|---|---|
| Question | Refined the author's brief after the literature screen | Supplied the original brief |
| Literature | Searched, screened and checked reference records against Crossref/arXiv | [AUTHOR TO COMPLETE] |
| Protocol, code, analysis | Wrote and executed | [AUTHOR TO COMPLETE] |
| Verification | A separate AI agent or independent script (see VALIDATION_REPORT.md) | [AUTHOR TO COMPLETE] |
| Manuscript and figures | Drafted | [AUTHOR TO COMPLETE] |

Date of AI work: 2026-12-28. Only public, openly licensed or simulated data were processed. No second human has checked this work.
The AI-use statement in the manuscript is a draft. Check it against the target journal's policy on the day of submission.""")
put("11_Submission/title_page.md",f"""# {title}

Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

Degree(s): [AUTHOR TO COMPLETE]
ORCID: [AUTHOR TO COMPLETE]
Corresponding author email and postal address: [AUTHOR TO COMPLETE]

Funding: [AUTHOR TO CONFIRM]
Competing interests: [AUTHOR TO CONFIRM]
Ethics determination: [AUTHOR TO CONFIRM]
Author contributions: [AUTHOR TO CONFIRM]"""); docx("11_Submission/title_page.md")
b=re.sub(r"^\*\*(Author|Corresponding author).*?\n\n","",man,flags=re.M|re.S)
b=re.sub(r"^\*\*Naman Baraya\*\*\n.*?\n\n","",b,flags=re.M|re.S)
b=re.sub(r"\*\*Corresponding author.*?\n\n","",b); assert "Baraya" not in b and "Washington University" not in b
put("11_Submission/manuscript_blinded.md",b.replace("../07_Figures","../07_Figures")); docx("11_Submission/manuscript_blinded.md")
if "11_Submission/cover_letter.md" in S: docx("11_Submission/cover_letter.md")
if "10_Supplement/supplement.md" in S: docx("10_Supplement/supplement.md")
# tables as CSV
os.makedirs(f"{p}/08_Tables",exist_ok=True); n=0
for m in re.finditer(r"\*\*Table (\d+)\.(.*?)\n\n((?:\|[^\n]*\n)+)",man,flags=re.S):
    rows=[[re.sub(r"\\","",c).strip() for c in l.strip().strip("|").split("|")] if not l.startswith("| |") else [""]+[c.strip() for c in l.strip()[3:].strip("|").split("|")] for l in m[3].strip().split("\n")]
    csv.writer(open(f"{p}/08_Tables/table{m[1]}.csv","w")).writerows([rows[0]]+rows[2:]); n+=1
words=lambda a,b_: len(man.split(a)[1].split(b_)[0].split())
put("11_Submission/submission_checklist.md",f"""# Submission checklist: NOT YET SUBMISSION-READY
Automatic facts: abstract {words('## Abstract','## Introduction')} words; body {words('## Introduction','## Data a')} words including tables and legends; {n} tables; {man.count('![')} figures.

- [ ] AUTHOR_REVIEW_CHECKLIST.md completed
- [ ] Every [AUTHOR ...] placeholder in the manuscript, title page and cover letter resolved
- [ ] Journal's current guide read (limits, reference style, AI policy, fees); see PUBLICATION_STRATEGY.md for what could not be verified
- [ ] Traditional (non-open-access) route selected, if avoiding a fee
- [ ] Institutional determination on human-subjects review recorded
- [ ] Code repository public and linked
- [ ] Official reporting checklist form completed from 11_Submission/reporting_checklist.md
- [ ] Figures uploaded as separate PDF or TIFF files""")
z=f"{here}/../archives/{name}.zip"; os.makedirs(os.path.dirname(z),exist_ok=True)
with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as Z:
    for r,d,f in os.walk(p):
        d[:]=[x for x in d if x not in("__pycache__","raw","work")]
        for x in sorted(f):
            if not x.endswith((".pkl",".pyc",".jsonl.xz")): q=os.path.join(r,x); Z.write(q,os.path.relpath(q,os.path.dirname(p)))
    for x in ("build_manuscript.py","build_package.py","refs.py","requirements.lock"): Z.write(f"{here}/{x}",f"shared/{x}")
req=["README.md","PROJECT_STATUS.md","NOVELTY_ASSESSMENT.md","PROTOCOL.md","DATA_PROVENANCE.md","STATISTICAL_ANALYSIS_PLAN.md","REPRODUCIBILITY_GUIDE.md","VALIDATION_REPORT.md","NUMERICAL_AUDIT.csv","AUTHOR_REVIEW_CHECKLIST.md","AI_USE_LOG.md","AUTHOR_BRIEF.md","requirements.txt","run_all.sh","11_Submission/cover_letter.md","11_Submission/reporting_checklist.md","09_Manuscript/manuscript.docx","12_Peer_Review/internal_review.md","10_Supplement/supplement.md","01_Literature/comparison_table.csv"]
print(name,"tables",n,"zip MB",round(os.path.getsize(z)/1e6,2),"MISSING:",[x for x in req if not os.path.exists(f"{p}/{x}")])
