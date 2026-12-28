"""Keep only what the study needs from PPG-DaLiA (wrist BVP and accelerometer, activity, ECG reference, R peaks).
The source files are Python pickles, which can run code when opened, so a restricted reader that admits only numpy arrays is used.
Usage: 01_extract.py WORK"""
import sys, zipfile, pickle, io, os, numpy as np
W=sys.argv[1]; os.makedirs(f"{W}/dalia",exist_ok=True)
OK={("numpy.core.multiarray","_reconstruct"),("numpy","ndarray"),("numpy","dtype"),("numpy.core.multiarray","scalar")}
class R(pickle.Unpickler):
    def find_class(s,m,n):
        if (m,n) in OK:
            if m=="numpy": return getattr(np,n)
            import numpy._core.multiarray as q; return getattr(q,n)
        if (m,n)==("_codecs","encode"): import _codecs; return _codecs.encode
        raise pickle.UnpicklingError(f"refused {m}.{n}")
Z=zipfile.ZipFile(zipfile.ZipFile(f"{W}/dl/dalia.zip").open("data.zip"))
for k in range(1,16):
    o=f"{W}/dalia/S{k}.npz"
    if os.path.exists(o): continue
    d=R(io.BufferedReader(Z.open(f"PPG_FieldStudy/S{k}/S{k}.pkl"),1<<22),encoding="latin1").load(); s=d["signal"]
    np.savez_compressed(o,ppg=s["wrist"]["BVP"].ravel(),acc=s["wrist"]["ACC"],hr=np.ravel(d["label"]),act=np.ravel(d["activity"]),rp=np.ravel(d["rpeaks"]),necg=len(s["chest"]["ECG"]))
    print(k,{a:np.shape(b) for a,b in np.load(o).items()},str(d["questionnaire"]),flush=True); del d,s
