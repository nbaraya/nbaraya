"""Download the public NHANES files. Usage: 00_download.py RAWDIR. Writes 05_Results/files.json (URL, bytes, SHA-256)."""
import sys, os, json, hashlib, urllib.request
raw = sys.argv[1]; os.makedirs(raw, exist_ok=True); out = {}
BP = {c: "BPX" for c in "DEFGHIJ"}
for c, y in dict(D=2005, E=2007, F=2009, G=2011, H=2013, I=2015, J=2017).items():
    for f in ("DEMO", "GHB", "BMX", "BPX", "TCHOL", "DIQ", "SMQ"):
        u = f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{y}/DataFiles/{f}_{c}.XPT"; p = f"{raw}/{f}_{c}.XPT"
        if not os.path.exists(p):
            for k in range(4):
                try: b = urllib.request.urlopen(u, timeout=120).read(); break
                except Exception as e: print(u, e)
            assert b[:20] == b"HEADER RECORD*******", u
            open(p, "wb").write(b)
        b = open(p, "rb").read(); out[f"{f}_{c}"] = dict(url=u, bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
json.dump(out, open(os.path.join(os.path.dirname(__file__), "../05_Results/files.json"), "w"), indent=1); print(len(out), "files")
