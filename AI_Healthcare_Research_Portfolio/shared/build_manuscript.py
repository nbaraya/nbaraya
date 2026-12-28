"""Fill {{file:path|format}} tokens from 05_Results, write NUMERICAL_AUDIT.csv, number citations, build DOCX.
Formats: p0/p1/p2 percent, f1..f4 decimals, i integer, d1/d2 difference as signed percentage points, s3 signed; a [lo,hi] list prints 'lo to hi'."""
import sys, re, json, csv, os, subprocess
here=os.path.dirname(os.path.abspath(__file__)); p=os.path.abspath(sys.argv[1]); sys.path.insert(0,here)
D={}; A=[]
def load(f):
    if f not in D:
        q=f"{p}/05_Results/{f}"; D[f]=json.load(open(q+".json")) if os.path.exists(q+".json") else list(csv.DictReader(open(q+".csv")))
    return D[f]
def fmt(v,k):
    if isinstance(v,list): return " to ".join(fmt(x,k) for x in v)
    v=float(v); n=int(k[1:] or 0); S={"p":f"{100*v:.{n}f}","f":f"{v:.{n}f}","i":f"{round(v):,}","d":f"{100*v:+.{n}f}","s":f"{v:+.{n}f}"}[k[0]]
    return S.replace("-","−")
def tok(m):
    f,rest=m[1].split(":",1); path,k=rest.rsplit("|",1); v=load(f)
    for a in path.split("/"):
        if isinstance(v,list) and "=" in a: q=dict(x.split("=") for x in a.split("&")); v=[r for r in v if all(str(r[c])==z for c,z in q.items())]; assert len(v)==1,(a,len(v)); v=v[0]
        elif isinstance(v,list): v=v[int(a)]
        else: v=v[a]
    o=fmt(v,k); ln=s.count("\n",0,m.start())+1; ctx=re.sub(r"\s+"," ",re.sub(r"\{\{.*?\}\}","#",s[max(0,m.start()-70):m.start()]))[-60:]
    A.append([f"line {ln}",ctx,o,f"05_Results/{f}",path,json.dumps(v)]); return o
s=open(f"{p}/09_Manuscript/manuscript.src.md").read(); t=re.sub(r"\{\{(\w+:[^}]+)\}\}",tok,s)
csv.writer(open(f"{p}/NUMERICAL_AUDIT.csv","w")).writerows([["location","context","reported","source_file","source_path","raw_value"]]+A)
from refs import text
R={r["key"]:r for r in json.load(open(f"{p}/01_Literature/references.json"))}; o=[]
def cit(m):
    n=[]
    for k in re.findall(r"@([\w-]+)",m[1]):
        if k not in R: raise SystemExit("unknown reference "+k)
        if k not in o: o.append(k)
        n.append(o.index(k)+1)
    return "["+",".join(map(str,sorted(n)))+"]"
t=re.sub(r"\[((?:@[\w-]+;?\s*)+)\]",cit,t).replace("{{REFERENCES}}","\n\n".join(text(i+1,R[k]) for i,k in enumerate(o)))
assert "{{" not in t, re.findall(r"\{\{.*?\}\}",t)
open(f"{p}/09_Manuscript/manuscript.md","w").write(t)
body=t.split("## Introduction")[1].split("## Data availability")[0]; ab=t.split("## Abstract")[1].split("## Introduction")[0]
print("body words",len(body.split()),"abstract",len(ab.split()),"refs",len(o),"unused",[k for k in R if k not in o],"numbers audited",len(A))
subprocess.run(["pandoc","manuscript.md","-o","manuscript.docx","--resource-path",".:.."],cwd=f"{p}/09_Manuscript",check=True)
