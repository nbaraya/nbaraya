"""Fetch bibliographic records by DOI/arXiv id and write references.json + Vancouver text. Usage: refs.py LIST.tsv OUTDIR
LIST.tsv lines: key<TAB>doi or arXiv:id<TAB>title fragment that must match<TAB>read level"""
import sys, json, re, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
def get(u):
    for _ in range(4):
        try: return urllib.request.urlopen(u, timeout=30).read().decode()
        except Exception as e: err = e
    raise SystemExit(f"{u}: {err}")
def one(l):
    k, d, frag, read = l.rstrip("\n").split("\t")
    if d.startswith("arXiv:"):
        x = get("https://export.arxiv.org/api/query?id_list="+d[6:]); e = x.split("<entry>")[1]
        t = re.sub(r"\s+"," ",re.search(r"<title>(.*?)</title>",e,re.S)[1]); a = [f"{n.split()[-1]} {''.join(p[0] for p in n.split()[:-1])}" for n in re.findall(r"<name>(.*?)</name>",e)]
        r = dict(authors=a,title=t,journal="arXiv",year=int(re.search(r"<published>(\d{4})",e)[1]),volume="",pages=d,doi_or_arxiv=d)
    else:
        w = json.loads(get("https://api.crossref.org/works/"+urllib.parse.quote(d)))["message"]
        a = [f"{x['family']} {''.join(p[0] for p in re.split('[ -]',x.get('given','')) if p).replace('.','')}" for x in w.get("author",[]) if x.get("family","").strip()]
        c = (w.get("container-title") or [""])[0]
        r = dict(authors=a,title=re.sub(r"<[^>]+>|\s+"," ",w["title"][0]).strip(),journal=c,year=w["issued"]["date-parts"][0][0],volume=w.get("volume",""),pages=w.get("page") or w.get("article-number") or "",doi_or_arxiv=d)
    assert frag.lower() in r["title"].lower(), (k, frag, r["title"])
    return dict(key=k, **r, verified=True, read=read)
def text(i, r):
    a = ", ".join(r["authors"][:6]) + (", et al" if len(r["authors"])>6 else "")
    v = f";{r['volume']}" if r["volume"] else ""; p = f":{r['pages']}" if r["pages"] and r["journal"]!="arXiv" else ""
    if r["doi_or_arxiv"].startswith("http"): return f"{i}. {a}. {r['title']}. {r['journal']}. {r['doi_or_arxiv']}"
    link = f"https://doi.org/{r['doi_or_arxiv']}" if not r["doi_or_arxiv"].startswith("arXiv") else r["doi_or_arxiv"]
    return f"{i}. {a}. {r['title'].rstrip('.')}{'' if r['title'].endswith('?') else '.'} {r['journal']}. {r['year']}{v}{p}. {link}"
if __name__ == "__main__":
    L = [l for l in open(sys.argv[1]) if l.strip()]
    with ThreadPoolExecutor(5) as ex: R = list(ex.map(one, L))
    json.dump(R, open(f"{sys.argv[2]}/references.json","w"), indent=1, ensure_ascii=False)
    open(f"{sys.argv[2]}/references.txt","w").write("\n".join(text(i+1,r) for i,r in enumerate(R))+"\n"); print(len(R), "verified")
