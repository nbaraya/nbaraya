"""Fetch the four open data sets (no account, no agreement, generic client). Usage: 01_download.py RAW [MANIFEST]"""
import sys,os,io,re,zipfile,hashlib,json,glob,urllib.request
R=sys.argv[1]; g=lambda u:urllib.request.urlopen(u,timeout=120).read()
class Remote(io.RawIOBase):          # read parts of a remote ZIP
    def __init__(s,u): s.u=u; s.p=0; s.n=int(urllib.request.urlopen(urllib.request.Request(u,headers={"Range":"bytes=0-0"}),timeout=60).headers["Content-Range"].split("/")[1])
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p={0:0,1:s.p,2:s.n}[w]+o; return s.p
    def readinto(s,b):
        if s.p>=s.n: return 0
        d=urllib.request.urlopen(urllib.request.Request(s.u,headers={"Range":f"bytes={s.p}-{min(s.p+len(b),s.n)-1}"}),timeout=120).read(); b[:len(d)]=d; s.p+=len(d); return len(d)
def put(p,b): os.makedirs(os.path.dirname(f"{R}/{p}"),exist_ok=True); open(f"{R}/{p}","wb").write(b)
if not os.path.exists(f"{R}/hall/s010"):
    put("hall/s010",g("https://journals.plos.org/plosbiology/article/file?type=supplementary&id=10.1371/journal.pbio.2005143.s010"))
    b=g("https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0225817.s001"); put("colas/s001",b); zipfile.ZipFile(io.BytesIO(b)).extractall(f"{R}/colas/x")
    B="https://physionet-open.s3.amazonaws.com/big-ideas-glycemic-wearable/1.1.2/"; put("big/SHA256SUMS.txt",g(B+"SHA256SUMS.txt"))
    for i in range(1,17): put(f"big/Dexcom_{i:03d}.csv",g(f"{B}{i:03d}/Dexcom_{i:03d}.csv"))
    z=zipfile.ZipFile(io.BufferedReader(Remote("https://zenodo.org/api/records/5651217/files/diabetes_subset_pictures-glucose-food-insulin.zip/content"),1<<20))
    for m in z.namelist():
        if m.endswith("glucose.csv"): put("d1/"+m.replace("/","__"),z.read(m))
if len(sys.argv)>2:
    f=["hall/s010","colas/s001"]+sorted(os.path.relpath(x,R) for x in glob.glob(f"{R}/big/Dexcom*")+glob.glob(f"{R}/d1/*.csv"))
    json.dump({x:dict(sha256=hashlib.sha256(open(f"{R}/{x}","rb").read()).hexdigest(),bytes=os.path.getsize(f"{R}/{x}")) for x in f},open(sys.argv[2],"w"),indent=1)
