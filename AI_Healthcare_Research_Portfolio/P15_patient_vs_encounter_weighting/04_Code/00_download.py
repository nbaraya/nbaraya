"""Fetch the UCI archive, check its SHA-256 and unpack it. Usage: 00_download.py WORKDIR"""
import sys, os, io, hashlib, zipfile, urllib.request
W = sys.argv[1]; U = "https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip"; H = "f82ac129da2ddd2299391ff6fbae3a6a58b3edcf59ac9d7bd480c00fe453112a"
os.makedirs(f"{W}/raw", exist_ok=True)
b = urllib.request.urlopen(U, timeout=120).read(); assert hashlib.sha256(b).hexdigest() == H, "archive differs from the one used"
z = zipfile.ZipFile(io.BytesIO(b)); [open(f"{W}/raw/{os.path.basename(n)}", "wb").write(z.read(n)) for n in z.namelist() if n.endswith(".csv")]; print("ok", os.listdir(f"{W}/raw"))
