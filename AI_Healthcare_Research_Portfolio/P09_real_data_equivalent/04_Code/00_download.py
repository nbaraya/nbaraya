"""Download the public files and check them. Usage: 00_download.py RAWDIR"""
import sys, os, hashlib, urllib.request, zipfile
D = sys.argv[1]; os.makedirs(D, exist_ok=True); B = "https://physionet-open.s3.amazonaws.com/challenge-2012/1.0.0/"
F = {"d.zip": ("https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip", None), **{f: (B + f, m) for f, m in {"set-a.tar.gz": "9b2e6ff6634c117b9fa9582c74570212", "set-b.tar.gz": "3b8e3a0919b6214ab386edaa4a6ed629", "set-c.tar.gz": "f8735e8f838076b48bf43d4ad18ffc17", "Outcomes-a.txt": "69f10987a4684e86c5b6aa122f3b9df2", "Outcomes-b.txt": "0f71fa7975c855d542da6d7333827a51", "Outcomes-c.txt": "87baa7a9561b2086115df9364c050626"}.items()}}
def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()
for f, (u, m) in F.items():
    if not os.path.exists(f"{D}/{f}"): urllib.request.urlretrieve(u, f"{D}/{f}")
    assert m is None or md5(f"{D}/{f}") == m, f
Z = zipfile.ZipFile(f"{D}/d.zip"); n = [x for x in Z.namelist() if x.endswith("diabetic_data.csv")][0]; open(f"{D}/diabetic_data.csv", "wb").write(Z.read(n)); assert md5(f"{D}/diabetic_data.csv") == "502f0cc004e4cf71536ec2e61596e42f"; print("ok")
