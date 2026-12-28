"""Independently written check of P14. Shares no code with 04_Code. Plain dictionaries, permutation and explicit resampling."""
import csv, json, re, os, random, itertools, collections, math, bisect
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); RAW=os.environ.get('P14_RAW','/tmp/claude-0/s/577935697293/scratchpad/raw/s3'); TMP=os.environ.get('P14_TMP','/tmp/claude-0/s/577935697293/scratchpad/p14')
R=json.load(open(H+'/../05_Results/results.json')); E=R['estimates']; out=[]
def chk(name,mine,theirs,tol):
    ok=abs(mine-theirs)<=tol; out.append((name,mine,theirs,tol,'PASS' if ok else 'FAIL')); print(out[-1],flush=True)
diag={r['']:r['diagnostic_class'] for r in csv.DictReader(open(RAW+'/ptbxl/scp_statements.csv')) if r['diagnostic'] in('1.0','1')}
oof={int(r['ecg_id']):r for r in csv.DictReader(open(TMP+'/oof.csv'))}
rows=[]
for r in csv.DictReader(open(RAW+'/ptbxl/ptbxl_database.csv')):
    cl=frozenset(diag[c] for c in re.findall(r"'([A-Z0-9_/]+)':",r['scp_codes']) if c in diag); i=int(r['ecg_id'])
    rows.append(dict(id=i,pt=r['patient_id'],when=r['recording_date'],cl=cl,y=0 if cl=={'NORM'} else 1,p=float(oof[i]['p_gb']),age=float(r['age']),fold=int(r['strat_fold']),q=[float(oof[i][f'm{j}']) for j in range(10)]))
N=len(rows); K=round(.2*N)
pts=collections.defaultdict(list)
for r in rows: pts[r['pt']].append(r)
for v in pts.values(): v.sort(key=lambda r:(r['when'],r['id']))
reps=[v for v in pts.values() if len(v)>1]
def topk(score,k=K): return {r['id'] for r in sorted(rows,key=score)[:k]}
def share(ref,groups=reps): return sum(all(r['id'] in ref for r in v) for v in groups)/len(groups)
ref=topk(lambda r:abs(r['p']-.5))
obs=share(ref); chk('primary observed',obs,E['margin|0.2|obs']['est'],1e-9)
rnd=random.Random(5); ids=[r['id'] for r in rows]
sim=[share(set(rnd.sample(ids,K))) for _ in range(1000)]; ex=sum(sim)/len(sim)
chk('primary expected: 1000 random allocations',ex,E['margin|0.2|exp']['est'],.001)
chk('primary excess',obs-ex,E['margin|0.2|excess']['est'],.001)
print('largest all-referred share in 1000 random allocations',max(sim))
# explicit patient bootstrap
g=random.Random(77); P=list(pts.values()); bs=[]
for _ in range(400):
    smp=g.choices(P,k=len(P)); a=sorted((abs(r['p']-.5),j) for j,v in enumerate(smp) for r in v); k=round(.2*len(a)); cut=a[k-1][0]; q=k/len(a)
    m=[v for v in smp if len(v)>1]; bs.append(sum(all(abs(r['p']-.5)<=cut for r in v)-q**len(v) for v in m)/len(m))
bs.sort(); chk('CI low (400 resamples, binomial expectation)',bs[10],E['margin|0.2|excess']['lo'],.004); chk('CI high',bs[389],E['margin|0.2|excess']['hi'],.004)
# within-stratum permutation (includes own patient, no shrinkage: approximate agreement expected)
def perm(key,B=200):
    st=collections.defaultdict(list)
    for v in pts.values():
        for r in v: st[key(r,min(len(v),4))].append(r['id'])
    t=0
    for _ in range(B):
        s=set()
        for l in st.values(): s.update(rnd.sample(l,sum(i in ref for i in l)))
        t+=share(s)
    return t/B
band=lambda a:sum(a>=c for c in(50,65,80))
chk('S1 expected by permutation',perm(lambda r,n:n),E['margin|0.2|S1_recording_count|exp']['est'],.004)
chk('S2 expected by permutation',perm(lambda r,n:(n,r['y'])),E['margin|0.2|S2_true_label|exp']['est'],.006)
chk('S3 expected by permutation',perm(lambda r,n:(n,r['cl'])),E['margin|0.2|S3_superclass_combination|exp']['est'],.012)
chk('S4 expected by permutation',perm(lambda r,n:(n,r['cl'],band(r['age']))),E['margin|0.2|S4_age|exp']['est'],.015)
# other scores
sd=lambda q:math.sqrt(sum((a-sum(q)/10)**2 for a in q)/10)
chk('ensemble observed',share(topk(lambda r:-sd(r['q']))),E['ensemble|0.2|obs']['est'],1e-9)
cal={(f,c):sorted(r['p'] if c else 1-r['p'] for r in rows if r['fold']!=f and r['y']==c) for f in range(1,11) for c in(0,1)}
def cp(r):
    a=[]
    for c in(0,1):
        l=cal[r['fold'],c]; v=r['p'] if c else 1-r['p']; a.append((1+bisect.bisect_right(l,v))/(1+len(l)))
    return min(a)
chk('conformal observed',share(topk(lambda r:-cp(r))),E['conformal|0.2|obs']['est'],.001)
# errors
wrong={r['id'] for r in rows if (r['p']>=.5)!=(r['y']==1)}
grp={0:[],1:[],2:[]}
for v in reps:
    s=sum(r['id'] in ref for r in v); grp[2 if s==len(v) else 1 if s else 0]+=v
for c,nm in enumerate(['never','sometimes','always']): chk('error '+nm,sum(r['id'] in wrong for r in grp[c])/len(grp[c]),E[f'group|{nm}|error']['est'],1e-9)
chk('all-wrong share',share(wrong),E['allwrong|obs']['est'],1e-9)
# pairs
a=[(v[0]['id'] in ref,v[1]['id'] in ref) for v in reps]; f=[y for x,y in a if x]; nf=[y for x,y in a if not x]
chk('P(2nd|1st referred)',sum(f)/len(f),E['pair|all|p_given_ref']['est'],1e-9); chk('P(2nd|1st not)',sum(nf)/len(nf),E['pair|all|p_given_not']['est'],1e-9)
# policies: B refitted with own Newton solver, per-patient loop, threshold by bisection
lo=lambda p:math.log(p/(1-p))
def newton(X,y):
    b=np.zeros(X.shape[1])
    for _ in range(30): m=1/(1+np.exp(-X@b)); b=b+np.linalg.solve(X.T@(X*(m*(1-m))[:,None]),X.T@(y-m))
    return b
co={}
for kf in range(1,11):
    pr=[(v[i-1],v[i]) for v in reps if v[0]['fold']!=kf for i in range(1,len(v))]
    co[kf]=newton(np.array([[1,lo(b['p']),2*a['y']-1] for a,b in pr]),np.array([float(b['y']) for a,b in pr]))
def run(kind,th):
    s=set();e=set()
    for v in pts.values():
        L=0
        for r in v:
            p=r['p']
            if kind=='B' and L: c=co[r['fold']]; p=1/(1+math.exp(-(c[0]+c[1]*lo(p)+c[2]*L)))
            if abs(p-.5)<th and not(kind=='C' and L): s.add(r['id']); L=2*r['y']-1
            elif (p>=.5)!=(r['y']==1): e.add(r['id'])
    return s,e
nr=sum(map(len,reps))
for kind in 'ABC':
    a_,b_=0,.5001
    for _ in range(40):
        m=(a_+b_)/2
        if len(run(kind,m)[0])<=K: a_=m
        else: b_=m
    s,e=run(kind,a_)
    chk(f'policy {kind} always',share(s),E[f'policy|{kind}|always']['est'],.0011); chk(f'policy {kind} residual error, repeats',sum(r['id'] in e for v in reps for r in v)/nr,E[f'policy|{kind}|resid_error_repeat']['est'],.0006)
# S5 refitted from scratch: dictionary features, different solver
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
db={int(r['ecg_id']):r for r in csv.DictReader(open(RAW+'/ptbxl/ptbxl_database.csv'))}
size={k:min(len(v),4) for k,v in pts.items()}
def feats(r):
    z=db[r['id']]; f={'code '+c:1 for c in re.findall(r"'([A-Z0-9_/]+)':",z['scp_codes'])}
    f|={f"n{size[r['pt']]}":1,f"a{band(r['age'])}":1,'dev '+' '.join(z['device'].split()):1,'site '+(str(min(float(z['site']),4)) if z['site'] else 'na'):1,f"k{len(r['cl'])}":1,'sex'+z['sex']:1,'hv'+z['validated_by_human']:1}
    for q in ['baseline_drift','static_noise','burst_noise','electrodes_problems','extra_beats','pacemaker']:
        if z[q]: f[q]=1
    return f
Z=DictVectorizer().fit_transform([feats(r) for r in rows]); yy=np.array([r['id'] in ref for r in rows]); ff=np.array([r['fold'] for r in rows]); ph={}
for k in range(1,11):
    m=LogisticRegression(C=1,solver='liblinear').fit(Z[ff!=k],yy[ff!=k]); w=np.where(ff==k)[0]
    for i,v in zip(w,m.predict_proba(Z[w])[:,1]): ph[rows[i]['id']]=v
chk('S5 expected, refitted',sum(math.prod(ph[r['id']] for r in v) for v in reps)/len(reps),E['margin|0.2|S5_all_recorded|exp']['est'],.002)
# time gap >365 days
import datetime
dt=lambda r:datetime.datetime.fromisoformat(r['when'])
lng=[(v[0]['id'] in ref,v[1]['id'] in ref) for v in reps if (dt(v[1])-dt(v[0])).total_seconds()>=366*86400]
a=[y for x,y in lng if x]; b=[y for x,y in lng if not x]
chk('gap >365 d: difference in P(2nd referred)',sum(a)/len(a)-sum(b)/len(b),E['pair|>365 days|diff']['est'],1e-9)
# one fold retrained through the native LightGBM interface with another seed
if os.environ.get('P14_RETRAIN'):
    import lightgbm as lgb, pandas as pd
    X=pd.read_csv(RAW+'/ptbxlplus/12sl_features.csv',dtype=np.float32).set_index('ecg_id').loc[[r['id'] for r in rows]].values
    Y=np.array([r['y'] for r in rows]); b=lgb.train(dict(objective='binary',learning_rate=.05,num_leaves=15,min_data_in_leaf=50,bagging_fraction=.8,bagging_freq=1,feature_fraction=.3,num_threads=1,seed=99,verbose=-1),lgb.Dataset(X[ff!=10],Y[ff!=10]),300)
    q=b.predict(X[ff==10]); p0=np.array([r['p'] for r in rows])[ff==10]
    chk('fold 10 retrained: correlation of probabilities with main run',float(np.corrcoef(q,p0)[0,1]),1,.01)
    chk('fold 10 retrained: error rate',float(((q>=.5)!=Y[ff==10]).mean()),float(((p0>=.5)!=Y[ff==10]).mean()),.01)
# known answers
def hyp(N,K,n): return math.comb(N-n,K-n)/math.comb(N,K)
enum=[c for c in itertools.combinations(range(6),3)]; chk('known: enumeration N=6 K=3 n=2',sum(0 in c and 1 in c for c in enum)/len(enum),hyp(6,3,2),1e-12)
r1=set(rnd.sample(ids,K)); chk('known: random score gives no excess',share(r1)-ex,0,.012)
lat={k:rnd.random() for k in pts}; chk('known: identical score within patient gives about the referral rate',share(topk(lambda r:lat[r['pt']])),.2,.03)
# deliberately broken input: must destroy the signal / be caught
sz=[len(v) for v in pts.values()]; sh=rows[:]; rnd.shuffle(sh); it=iter(sh); fake=[[next(it) for _ in range(s)] for s in sz]
chk('broken: shuffled patient IDs remove the excess',share(ref,[v for v in fake if len(v)>1])-ex,0,.012)
chk('broken: reversed score (refer most certain) changes observed share (should differ, 1=yes)',float(abs(share(topk(lambda r:-abs(r['p']-.5)))-obs)>.005),1,0)
chk('leakage: patients appearing in more than one fold',sum(len({r['fold'] for r in v})>1 for v in pts.values()),0,0)
json.dump([dict(zip(['check','independent','main','tolerance','status'],o)) for o in out],open(H+'/verification.json','w'),indent=1)
print(sum(o[-1]=='PASS' for o in out),'/',len(out),'pass')
