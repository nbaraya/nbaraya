"""Signal processing shared by all steps: heart-rate estimators, signal-quality indices, window table."""
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample_poly
from scipy.ndimage import uniform_filter1d
from scipy.stats import skew
FS=64; WIN=8; STEP=2; NFFT=8192
F=np.fft.rfftfreq(NFFT,1/FS); BPM=F*60
SEARCH=(BPM>=40)&(BPM<=190); BAND=(F>=.4)&(F<=4)
def bp(x,lo,hi,fs=FS,o=2): return sosfiltfilt(butter(o,[lo,hi],"band",fs=fs,output="sos"),x,axis=0)
def windows(x,n): i=np.arange(n)[:,None]*STEP*FS+np.arange(WIN*FS)[None]; return x[i]
def spectra(ppg,acc,n):
    """PPG power, summed three-axis acceleration power, and r.m.s. acceleration (g) for each window."""
    h=np.hanning(WIN*FS); pw=lambda x:np.abs(np.fft.rfft((x-x.mean(1,keepdims=True))*h,NFFT))**2
    P=pw(windows(bp(ppg,.4,4),n)); a=bp(acc,.4,4); A=sum(pw(windows(a[:,j],n)) for j in range(3))
    rms=np.sqrt(sum(windows(a[:,j],n).var(1) for j in range(3)))
    return P,A,rms
def emission(P,A,rms):
    """Motion-subtracted spectrum: PPG spectrum scaled to its maximum, minus the acceleration spectrum scaled to its maximum
    and weighted by movement (full weight from 0.1 g r.m.s.)."""
    p=P[:,SEARCH]/P[:,SEARCH].max(1,keepdims=True); a=A[:,SEARCH]/A[:,SEARCH].max(1,keepdims=True)
    return p-np.minimum(1,rms/.1)[:,None]*a
def viterbi(E,sd=3.):
    """Most likely smooth heart-rate path over 2-second steps; Gaussian penalty on change (sd bpm per step)."""
    b=np.arange(40,191.); x=BPM[SEARCH]; e=np.log(np.maximum(np.stack([np.interp(b,x,r) for r in E]),0)+.05)
    T=-(b[:,None]-b[None])**2/(2*sd**2); s=e[0]; B=np.zeros((len(E),len(b)),int)
    for t in range(1,len(E)): m=s[:,None]+T; B[t]=m.argmax(0); s=m.max(0)+e[t]
    p=[s.argmax()]
    for t in range(len(E)-1,0,-1): p.append(B[t,p[-1]])
    return b[np.array(p[::-1])]
def peaks(x):
    """Systolic peaks by two moving averages (Elgendi 2013); x is one 0.5-8 Hz window with peaks upward."""
    q=np.clip(x,0,None)**2; a=uniform_filter1d(q,int(.111*FS)|1); b=uniform_filter1d(q,int(.667*FS)|1)+.02*q.mean()
    m=np.r_[0,(a>b).astype(int),0]; d=np.diff(m); s,e=np.where(d==1)[0],np.where(d==-1)[0]; k=(e-s)>=int(.111*FS)
    r=np.array([i+x[i:j].argmax() for i,j in zip(s[k],e[k])],int)
    keep=[]
    for i in r:
        if keep and i-keep[-1]<.3*FS:
            if x[i]>x[keep[-1]]: keep[-1]=i
        else: keep.append(i)
    return np.array(keep,int)
def template_sqi(x,pk):
    """Mean correlation of each pulse with the window's average pulse (Orphanidou 2015). Windows that break the published
    plausibility rules (rate 40-180, no gap over 3 s, longest/shortest interval under 2.2) are ranked below all others (minus 2)."""
    if len(pk)<3: return -3.
    d=np.diff(pk)/FS; hr=60/d.mean(); ok=40<=hr<=180 and d.max()<=3 and d.max()/d.min()<2.2
    w=int(np.median(np.diff(pk))); S=[x[i-w//2:i-w//2+w] for i in pk if i-w//2>=0 and i-w//2+w<=len(x)]
    if len(S)<2: return -3.
    S=np.array(S); t=S.mean(0); r=np.mean([np.corrcoef(s,t)[0,1] for s in S]); r=r if np.isfinite(r) else -1.
    return r if ok else r-2
def table(ppg,acc,hr):
    """One row per 2-second step. ppg and acc at 64 Hz (acc in g), hr is the ECG reference for the same windows."""
    n=min(len(hr),(len(ppg)-WIN*FS)//(STEP*FS)+1); hr=np.asarray(hr[:n],float)
    P,A,rms=spectra(ppg,acc,n); E=emission(P,A,rms); x=BPM[SEARCH]; o=dict(t=np.arange(n)*STEP,ecg=hr)
    o["est_sub"]=x[E.argmax(1)]; o["est_spec"]=x[P[:,SEARCH].argmax(1)]; o["est_track"]=viterbi(E)
    X=windows(bp(ppg,.5,8),n); pk=[peaks(w) for w in X]
    o["est_beat"]=np.array([60*FS/np.median(np.diff(p)) if len(p)>2 else np.nan for p in pk]); bad=np.isnan(o["est_beat"]); o["est_beat"][bad]=o["est_spec"][bad]
    o["sqi_template"]=np.array([template_sqi(w,p) for w,p in zip(X,pk)]); o["sqi_skew"]=skew(X,axis=1)
    k=np.where(BAND)[0]; Q=P[:,k]; j=Q.argmax(1); near=np.abs(F[k][None]-F[k][j][:,None])<=.25
    o["sqi_purity"]=(Q*near).sum(1)/Q.sum(1); o["sqi_accel"]=-rms; o["acc_rms"]=rms
    return o
def ecg_windows(rp,n):
    """Mean instantaneous heart rate from R-peak times (s): beat intervals ending in each window."""
    d=np.diff(rp); e=rp[1:]; h=60/d; o=np.full(n,np.nan)
    for i in range(n):
        m=(e>=i*STEP)&(rp[:-1]<i*STEP+WIN)&(e<=i*STEP+WIN)&(rp[:-1]>=i*STEP)
        if m.sum()>=3: o[i]=h[m].mean()
    return o
