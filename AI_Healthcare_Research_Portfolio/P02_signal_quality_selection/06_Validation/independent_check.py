"""Separately written check. Starts from the extracted signals, imports nothing from 04_Code except where a test says so.
Usage: independent_check.py WORK"""
import sys, os, json, math, random, itertools, numpy as np
from scipy import signal
W=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); RES=json.load(open(f"{H}/../05_Results/results.json"))
fs=64; L=512
def band(x,a,b):
    # frequency-domain filter with the squared second-order Butterworth band-pass gain, in place of forward-backward filtering
    x=np.concatenate([x[0]-(x[1:2049][::-1]-x[0]),x,x[-1]-(x[-2049:-1][::-1]-x[-1])]); n=len(x); f=np.fft.rfftfreq(n,1/fs)
    w=np.tan(np.pi*np.minimum(f,fs/2-1e-6)/fs); wa,wb=math.tan(math.pi*a/fs),math.tan(math.pi*b/fs); g=np.zeros(len(f)); g[1:]=1/(1+((w[1:]**2-wa*wb)/(w[1:]*(wb-wa)))**4)
    return np.fft.irfft(np.fft.rfft(x)*g,n)[2048:-2048]
freq=np.arange(40,190.0001,60*fs/8192/1)     # nearest grid to the study's
freq=np.array([k*60*fs/8192 for k in range(8193) if 40<=k*60*fs/8192<=190]); ker=np.exp(-2j*np.pi*np.outer(np.arange(L)/fs,freq/60))*np.hanning(L)[:,None]
def rate(p,ax):
    dp=np.abs((p-p.mean())@ker)**2; da=sum(np.abs((v-v.mean())@ker)**2 for v in ax); m=math.sqrt(sum(np.mean((v-v.mean())**2) for v in ax))
    return freq[np.argmax(dp/dp.max()-min(1,m/.1)*da/da.max())]
def smooth(q,w):
    w=int(w*fs)|1; h=w//2; e=np.concatenate([q[:h][::-1],q,q[-h:][::-1]]); c=np.concatenate([[0],np.cumsum(e)]); return (c[w:]-c[:-w])/w
def quality(x):
    q=np.where(x>0,x,0)**2; on=smooth(q,.111)>smooth(q,.667)+.02*q.mean(); pk=[]; i=0
    while i<L:
        if on[i]:
            j=i
            while j<L and on[j]: j+=1
            if j-i>=7:
                b=i+int(np.argmax(x[i:j]))
                if pk and b-pk[-1]<19.2:
                    if x[b]>x[pk[-1]]: pk[-1]=b
                else: pk.append(b)
            i=j
        else: i+=1
    if len(pk)<3: return -3
    iv=[(b-a)/fs for a,b in zip(pk,pk[1:])]; r=60*len(iv)/sum(iv); good=40<=r<=180 and max(iv)<=3 and max(iv)/min(iv)<2.2
    w=int(np.median([b-a for a,b in zip(pk,pk[1:])])); s=[x[c-w//2:c-w//2+w] for c in pk if c-w//2>=0 and c-w//2+w<=L]
    if len(s)<2: return -3
    t=np.mean(s,0); c=np.mean([np.dot(u-u.mean(),t-t.mean())/math.sqrt(((u-u.mean())**2).sum()*((t-t.mean())**2).sum()) for u in s]); return c if good else c-2
def records():
    for k in range(1,16):
        d=np.load(f"{W}/dalia/S{k}.npz"); a=np.stack([signal.resample_poly(d["acc"][:,j],2,1) for j in range(3)]); rp=d["rp"]/700
        yield "dalia",f"D{k}",-d["ppg"].astype(float),a,rp
    import wfdb, warnings; warnings.filterwarnings("ignore")
    for r in open(f"{W}/wrist/RECORDS").read().split():
        s=wfdb.rdrecord(f"{W}/wrist/{r}").p_signal; s=s[:np.isfinite(s[:,1]).sum()]; dn=lambda v:signal.resample_poly(v-v.mean(),1,4)
        yield "wrist","W"+r[1],-dn(s[:,1]),np.stack([dn(s[:,j])/9.81 for j in(8,9,10)]),wfdb.rdann(f"{W}/wrist/{r}","atr").sample/256
def hr(rp,t0):
    v=[60/(b-a) for a,b in zip(rp,rp[1:]) if a>=t0 and b<=t0+8 and b-a>.2]; return sum(v)/len(v) if len(v)>=3 else None
D={}
for ds,p,x,a,rp in records():
    f1=band(x,.4,4); f2=band(x,.5,8); fa=[band(v,.4,4) for v in a]; q=D.setdefault(ds,{}).setdefault(p,[])
    rp=np.asarray(rp); 
    for t in range(0,len(x)//fs-7,8):
        s=slice(t*fs,t*fs+L); i,j=np.searchsorted(rp,[t,t+8.0001]); h=hr(rp[i:j],t)
        if h: q.append((h,rate(f1[s],[v[s] for v in fa]),quality(f2[s])))
out={}
random.seed(7); nr=np.random.default_rng(7)
for ds,P in D.items():
    pr=[]; S=[]; M=[]
    for p,q in P.items():
        q=np.array(q); k=round(len(q)/2); top=sorted(range(len(q)),key=lambda i:(-q[i,2],random.random()))[:k]; mu=q[:,0].mean()
        s=q[top,0].mean()-mu; T=q[top,1].mean()-mu; rnd=np.mean([abs(q[nr.choice(len(q),k,False),1].mean()-mu) for _ in range(1000)]); pr.append(abs(T)-rnd); S.append(s); M.append(T-s)
    n=len(pr); sg=lambda v: np.mean([abs(sum(a*b for a,b in zip(v,z)))>=abs(sum(v))-1e-9 for z in itertools.product((1,-1),repeat=n)])
    a=RES[ds]["primary"]
    out[ds]=dict(windows=sum(map(len,P.values())),primary=float(np.mean(pr)),primary_p=float(sg(pr)),S=float(np.mean(S)),S_p=float(sg(S)),M=float(np.mean(M)),study=dict(windows=RES[ds]["windows"],primary=a["primary"]["mean"],primary_p=a["primary"]["p"],S=a["S"]["mean"],S_p=a["S"]["p"],M=a["M"]["mean"]))
    print(ds,out[ds])
json.dump(out,open(f"{H}/../05_Results/independent.json","w"),indent=1)
