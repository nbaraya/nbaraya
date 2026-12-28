"""Download PhysioNet/CinC 2019 training sets A and B from the official S3 mirror and check each file against its S3 ETag (MD5).
Usage: python 00_download.py WORKDIR"""
import sys, os, re, json, hashlib, urllib.request, urllib.parse, html
from concurrent.futures import ThreadPoolExecutor
B = "https://physionet-open.s3.amazonaws.com"; W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
def get(u):
    for k in range(6):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except Exception as e: err = e
    raise RuntimeError(f"{u}: {err}")
def listing(prefix):
    t, out = None, []
    while True:
        u = f"{B}/?list-type=2&prefix={prefix}" + (f"&continuation-token={urllib.parse.quote(t, safe='')}" if t else "")
        x = get(u).decode()
        out += [(k, html.unescape(e).strip('"'), int(s)) for k, e, s in re.findall(r"<Key>(.*?)</Key>.*?<ETag>(.*?)</ETag>.*?<Size>(\d+)</Size>", x)]
        m = re.search(r"<NextContinuationToken>(.*?)</NextContinuationToken>", x)
        if not m: return out
        t = html.unescape(m[1])
def one(r):
    k, md5, _ = r; f = f"{W}/raw/{k.split('/')[-2]}/{k.split('/')[-1]}"
    if os.path.exists(f) and hashlib.md5(open(f, "rb").read()).hexdigest() == md5: return "ok"
    b = get(f"{B}/{k}")
    if hashlib.md5(b).hexdigest() != md5: return k
    open(f, "wb").write(b); return "ok"
res = {}
for s in "AB":
    d = f"training_set{s}"; os.makedirs(f"{W}/raw/{d}", exist_ok=True)
    L = [r for r in listing(f"challenge-2019/1.0.0/training/{d}/") if r[0].endswith(".psv")]
    with ThreadPoolExecutor(12) as ex: R = list(ex.map(one, L))
    man = hashlib.sha256("\n".join(f"{m}  {k.split('/')[-1]}" for k, m, _ in sorted(L)).encode()).hexdigest()
    res[s] = dict(files=len(L), md5_ok=R.count("ok"), failed=[r for r in R if r != "ok"], bytes=sum(r[2] for r in L), manifest_sha256=man); print(s, res[s], flush=True)
json.dump(res, open(f"{HERE}/../05_Results/download.json", "w"), indent=1)
