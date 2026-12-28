"""Out-of-fold predictions. Per-ECG output goes to the temp directory, not the repository."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import lightgbm as lgb, time
from sklearn.linear_model import LogisticRegression
d=load_meta()
x=pd.read_csv(f'{RAW}/ptbxlplus/12sl_features.csv',dtype=np.float32).sort_values('ecg_id')
assert (x.ecg_id.values==d.ecg_id.values).all()
X=x.drop(columns='ecg_id').values; del x
X[~np.isfinite(X)]=np.nan
f=d.strat_fold.values; y=d.y.values; pid=d.patient_id.values
def gb(seed): return lgb.LGBMClassifier(n_estimators=300,learning_rate=.05,num_leaves=15,min_child_samples=50,
    subsample=.8,subsample_freq=1,colsample_bytree=.3,n_jobs=1,random_state=seed,verbose=-1)
cols=['p_gb','p_lr']+[f'p_{c}' for c in SC]+[f'm{j}' for j in range(10)]
P={c:np.full(len(d),np.nan) for c in cols}
t0=time.time()
for k in range(1,11):
    tr=np.where(f!=k)[0]; te=np.where(f==k)[0]
    assert not set(pid[tr])&set(pid[te])
    P['p_gb'][te]=gb(1).fit(X[tr],y[tr]).predict_proba(X[te])[:,1]
    med=np.nanmedian(X[tr],axis=0); med=np.where(np.isfinite(med),med,0)
    A=np.where(np.isnan(X[tr]),med,X[tr]); mu,sd=A.mean(0),A.std(0); sd[sd==0]=1
    A=np.clip((A-mu)/sd,-5,5); B=np.clip((np.where(np.isnan(X[te]),med,X[te])-mu)/sd,-5,5)
    P['p_lr'][te]=LogisticRegression(C=.01,max_iter=500).fit(A,y[tr]).predict_proba(B)[:,1]; del A,B
    for c in SC: P[f'p_{c}'][te]=gb(1).fit(X[tr],d[c].values[tr]).predict_proba(X[te])[:,1]
    u,inv=np.unique(pid[tr],return_inverse=True)
    for j in range(10):
        w=np.bincount(np.random.default_rng(1000*k+j).integers(0,len(u),len(u)),minlength=len(u))[inv]
        r=np.repeat(tr,w)
        P[f'm{j}'][te]=gb(100+j).fit(X[r],y[r]).predict_proba(X[te])[:,1]
    print(k,round(time.time()-t0),flush=True)
o=pd.DataFrame(P); o.insert(0,'ecg_id',d.ecg_id); assert o.notna().all().all()
o.to_csv(f'{TMP}/oof.csv',index=False); print('done')
