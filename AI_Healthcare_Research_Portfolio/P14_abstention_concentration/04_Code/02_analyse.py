"""P14 primary and secondary analyses. Writes 05_Results/results.json and CSVs."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import json
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','05_Results')
NB=int(os.environ.get('P14_NB',2000)); RATE=.20
d=load_meta().merge(pd.read_csv(f'{TMP}/oof.csv'),on='ecg_id',validate='1:1')
d=d.sort_values(['patient_id','recording_date','ecg_id']).reset_index(drop=True)
u,pix=np.unique(d.patient_id.values,return_inverse=True)      # patient index per ECG
NP=len(u); n=np.bincount(pix); nE=n[pix]
pos=d.groupby('patient_id').cumcount().values
y=d.y.values; fold=d.strat_fold.values; rep=n>=2
lg=lambda p:np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6)))
res={}
# ---------- scores
def conf_p(p,yy):
    s=np.empty(len(p))
    for k in range(1,11):
        te=fold==k; ca=~te
        c1=np.sort(p[ca&(yy==1)]); c0=np.sort(1-p[ca&(yy==0)])
        p1=(np.searchsorted(c1,p[te],'right')+1)/(len(c1)+1)
        p0=(np.searchsorted(c0,1-p[te],'right')+1)/(len(c0)+1)
        s[te]=np.minimum(p1,p0)
    return s
def setsize():
    a=np.zeros(len(d))
    for c in SC:
        p=d[f'p_{c}'].values; l=d[c].values
        for k in range(1,11):
            te=fold==k; ca=~te
            in1=p[te]>=np.quantile(p[ca&(l==1)],.1); in0=p[te]<=np.quantile(p[ca&(l==0)],.9)
            a[te]+=(in1==in0)
    return a
M=d[[f'm{j}' for j in range(10)]].values
ss=setsize(); rng=np.random.default_rng(14)
S={'margin':-np.abs(d.p_gb.values-.5),'ensemble':M.std(1),'conformal':conf_p(d.p_gb.values,y),
   'multilabel_set_size':ss+rng.random(len(d))*.999,'logistic_margin':-np.abs(d.p_lr.values-.5)}
res['multilabel_set_size_distribution']={int(k):int(v) for k,v in pd.Series(ss).value_counts().sort_index().items()}
# ---------- core
def refer(s,rate,we,order=None):
    o=np.argsort(-s,kind='stable') if order is None else order
    K=np.round(rate*we.sum()); r=np.zeros(len(s),bool); r[o]=np.cumsum(we[o])<=K
    return r
def allref(r): return np.bincount(pix,r)==n
def hyper(N,K,nn):
    e=np.ones(len(nn))
    for j in range(int(nn.max())): e=np.where(nn>j,e*max(K-j,0)/(N-j),e)
    return e
def core(r,w,sub=None):
    we=w[pix]; m=rep if sub is None else rep&sub; W=w[m].sum()
    N,K=we.sum(),(we*r).sum()
    ob=(w[m]*allref(r)[m]).sum()/W; ex=(w[m]*hyper(N,K,n[m])).sum()/W
    return ob,ex
grpn=np.minimum(nE,4); ageb=np.digitize(d.age.values,[50,65,80])
def codes(*a): return pd.factorize(pd.MultiIndex.from_arrays(a))[0] if len(a)>1 else pd.factorize(a[0])[0]
L=[codes(grpn),codes(grpn,y),codes(grpn,d.pattern.values),codes(grpn,d.pattern.values,ageb)]
LN=['S1_recording_count','S2_true_label','S3_superclass_combination','S4_age']
def smooth(r,w):
    """leave-patient-out, parent-shrunk referral rate for each ECG, for each nested stratification"""
    we=w[pix]; own_n=w*n; own_r=w*np.bincount(pix,r)
    par=((we*r).sum()-own_r[pix])/(we.sum()-own_n[pix]); out=[]
    for c in L:
        G=c.max()+1; key=pix.astype(np.int64)*G+c
        kk,inv=np.unique(key,return_inverse=True)
        on=np.bincount(inv,we)[inv]; orr=np.bincount(inv,we*r)[inv]
        par=(np.bincount(c,we*r)[c]-orr+20*par)/(np.bincount(c,we)[c]-on+20); out.append(par)
    return out
def prodp(p): return np.exp(np.bincount(pix,np.log(np.clip(p,1e-12,1))))
# rich model
def rich(r):
    codes_=sorted({k for c in d.codes for k in c})
    Z=[np.array([[k in c for k in codes_] for c in d.codes],float)]
    for v in (grpn,ageb,d.site.fillna(-1).clip(upper=4),d.device.str.strip().str.replace(r'\s+',' ',regex=True),d.n_super,d.sex): Z.append(pd.get_dummies(pd.Series(np.asarray(v))).values.astype(float))
    Z.append(d[['baseline_drift','static_noise','burst_noise','electrodes_problems','extra_beats','pacemaker']].notna().values.astype(float))
    Z.append(d[['validated_by_human']].values.astype(float)); Z=np.hstack(Z)
    q=np.empty(len(d))
    for k in range(1,11):
        q[fold==k]=LogisticRegression(C=1,max_iter=2000).fit(Z[fold!=k],r[fold!=k]).predict_proba(Z[fold==k])[:,1]
    return q
one=np.ones(NP)
r0=refer(S['margin'],RATE,one[pix]); q5=rich(r0); err=(d.p_gb.values>=.5).astype(int)!=y
res['data']=dict(ecgs=len(d),patients=NP,repeat_patients=int(rep.sum()),repeat_ecgs=int(n[rep].sum()),not_normal=int(y.sum()),
   repeat_two_ecgs=int((n==2).sum()),not_normal_repeat=float(y[rep[pix]].mean()),not_normal_single=float(y[~rep[pix]].mean()),
   median_age=float(d.age[d.age<=100].median()),female_pct=float(100*(d.groupby('patient_id').sex.first()==1).mean()))
res['model']=dict(auroc_gb=roc_auc_score(y,d.p_gb),auroc_lr=roc_auc_score(y,d.p_lr),brier_gb=brier_score_loss(y,d.p_gb),
   error=float(err.mean()),error_referred=float(err[r0].mean()),error_not_referred=float(err[~r0].mean()),
   share_errors_referred=float(err[r0].sum()/err.sum()),referred_n=int(r0.sum()),
   auroc_multilabel={c:roc_auc_score(d[c],d[f'p_{c}']) for c in SC},rich_model_auroc=roc_auc_score(r0,q5))
# ---------- everything that is bootstrapped goes into stats(w)
C=lambda a:a
gap=np.full(NP,np.nan); i0=np.where(pos==0)[0]; i0=i0[n[pix[i0]]>=2]; i1=i0+1; pp=pix[i0]   # first two ECGs
gd=(d.recording_date.values[i1]-d.recording_date.values[i0])/np.timedelta64(1,'D')
gb_=np.digitize(gd,[1,8,31,366]); GN=['<1 day','1-7 days','8-30 days','31-365 days','>365 days']
same=d.pattern.values[i0]==d.pattern.values[i1]
span=np.zeros(NP); t=d.recording_date.values.astype('datetime64[s]').astype(float)
np.maximum.at(span,pix,(t-t[np.searchsorted(pix,pix)])/86400)
nref=lambda r:np.bincount(pix,r)
sexp=np.zeros(NP); sexp[pix]=d.sex.values; agep=np.zeros(NP); agep[pix[::-1]]=d.age.values[::-1]
errn=np.bincount(pix,err)
orders={k:np.argsort(-v,kind='stable') for k,v in S.items()}
def pairs(r,w,m):
    a=r[i0][m]; b=r[i1][m]; ww=w[pp][m]
    x=(ww*(a&b)).sum()/max((ww*a).sum(),1e-9); z=(ww*(~a&b)).sum()/max((ww*~a).sum(),1e-9); return x,z,x-z
def stats(w):
    o={}; we=w[pix]
    for k,s in S.items():
        for rt in ([.05,.1,.2,.3,.4] if k!='multilabel_set_size' else [.2]):
            r=refer(s,rt,we,orders[k]); a,b=core(r,w); t=f'{k}|{rt}'
            o[t+'|obs']=a;o[t+'|exp']=b;o[t+'|excess']=a-b;o[t+'|ratio']=a/b
            if rt==RATE:
                sm=smooth(r,w); W=w[rep].sum()
                for nm,p in zip(LN,sm):
                    e=(w[rep]*prodp(p)[rep]).sum()/W; o[f'{t}|{nm}|exp']=e;o[f'{t}|{nm}|resid']=a-e;o[f'{t}|{nm}|explained']=1-(a-e)/(a-b)
            if k=='margin' and rt==RATE:
                e=(w[rep]*prodp(q5)[rep]).sum()/W;o[f'{t}|S5_all_recorded|exp']=e;o[f'{t}|S5_all_recorded|resid']=a-e;o[f'{t}|S5_all_recorded|explained']=1-(a-e)/(a-b)
                R=r
                rs1=o[f'{t}|S1_recording_count|resid']   # post hoc: share of the within-repeat-patient excess explained
                for nm in LN[1:]+['S5_all_recorded']: o[f'{t}|{nm}|explained_vs_S1']=1-o[f'{t}|{nm}|resid']/rs1
    r=R; al=allref(r); nr=nref(r)
    o['referral_rate_repeat']=(we*r)[rep[pix]].sum()/we[rep[pix]].sum(); o['referral_rate_single']=(we*r)[~rep[pix]].sum()/we[~rep[pix]].sum()
    for nm,m in {'n=2':n==2,'n=3':n==3,'n>=4':n>=4,'female':sexp==1,'male':sexp==0,'age<65':agep<65,'age>=65':agep>=65,'span>30d':span>30,'span>365d':span>365}.items():
        a,b=core(r,w,m); o[f'sub|{nm}|obs']=a;o[f'sub|{nm}|exp']=b;o[f'sub|{nm}|excess']=a-b
    for nm,m in [('all',np.ones(len(i0),bool))]+[(g,gb_==i) for i,g in enumerate(GN)]+[('same_label',same),('changed_label',~same),('>30 days, same label',same&(gd>30)),('>30 days, changed label',~same&(gd>30))]:
        o[f'pair|{nm}|p_given_ref'],o[f'pair|{nm}|p_given_not'],o[f'pair|{nm}|diff']=pairs(r,w,m)
    # warranted?
    cat=np.where(al,2,np.where(nr>0,1,0))
    for c,nm in enumerate(['never','sometimes','always']):
        m=rep&(cat==c); mE=m[pix]
        o[f'group|{nm}|share']=w[m].sum()/w[rep].sum(); o[f'group|{nm}|error']=(we*err)[mE].sum()/we[mE].sum()
        o[f'group|{nm}|patients_no_error']=(w*(errn==0))[m].sum()/w[m].sum()
    o['group|always_minus_never|error']=o['group|always|error']-o['group|never|error']
    o['group|share_of_repeat_errors_in_always']=(we*err)[(rep&(cat==2))[pix]].sum()/(we*err)[rep[pix]].sum()
    mE=(rep&(cat==1))[pix]&r; o['group|sometimes|error_on_referred']=(we*err)[mE].sum()/we[mE].sum()
    o['group|always_vs_sometimes|error_on_referred_diff']=o['group|always|error']-o['group|sometimes|error_on_referred']
    a,b=core(err,w); o['allwrong|obs']=a;o['allwrong|exp']=b;o['allwrong|excess']=a-b
    # workload
    N,K=we.sum(),(we*r).sum(); dist=(w*(nr>0)).sum()
    def lnone(nn):   # P(no ECG referred) under random referral
        return hyper(N,N-K,nn)
    de=(w*(1-lnone(n))).sum(); o['work|distinct_per100']=100*dist/K;o['work|distinct_per100_random']=100*de/K
    Kr=(we*r)[rep[pix]].sum(); dr=(w*(nr>0))[rep].sum(); drx=(w*(1-lnone(n)))[rep].sum(); Kx=K/N*we[rep[pix]].sum()
    o['work|repeat_distinct_per100']=100*dr/Kr;o['work|repeat_distinct_per100_random']=100*drx/Kx
    for c in (.25,.5,1): o[f'work|cost{c}|obs']=(dist+c*(K-dist))/K;o[f'work|cost{c}|random']=(de+c*(K-de))/K
    # mixed bootstrap members
    mm=-np.abs(M-.5); same_=np.mean([core(refer(mm[:,j],RATE,we,OM[j]),w)[0] for j in range(3)]) ; mix=core(refer(MX,RATE,we,OX),w)
    o['members|same_model_obs']=same_;o['members|different_models_obs']=mix[0];o['members|different_models_excess']=mix[0]-mix[1]
    return o
mm=-np.abs(M-.5); OM=[np.argsort(-mm[:,j],kind='stable') for j in range(3)]; MX=mm[np.arange(len(d)),pos%10]; OX=np.argsort(-MX,kind='stable')
# ---------- policies
lp=lg(d.p_gb.values); prev=np.r_[-1,np.arange(len(d)-1)]; prev[pos==0]=-1; hp=prev>=0
def fit_upd(extra):
    co=np.empty((11,3)); 
    for k in range(1,11):
        m=hp&(fold!=k); f=LogisticRegression(C=1e6,max_iter=2000).fit(np.c_[lp[m],extra[prev[m]]],y[m]); co[k]=[f.intercept_[0],*f.coef_[0]]
    return co
sg=lambda z:1/(1+np.exp(-z))
cB0=fit_upd(lp); cB=fit_upd(2.*y-1); res['policy_coefficients_mean']=dict(B0=cB0[1:].mean(0).tolist(),B=cB[1:].mean(0).tolist())
pB0=d.p_gb.values.copy(); pB0[hp]=sg(cB0[fold[hp],0]+cB0[fold[hp],1]*lp[hp]+cB0[fold[hp],2]*lp[prev[hp]])
PO=[np.where(pos==j)[0] for j in range(pos.max()+1)]
def run_policy(kind,th):
    p=(pB0 if kind=='B0' else d.p_gb.values).copy(); r=np.zeros(len(d),bool); last=np.zeros(NP) # last reviewed label (+1/-1, 0 = none)
    for ix in PO:
        q=pix[ix]
        if kind=='B':
            h=last[q]!=0; j=ix[h]; p[j]=sg(cB[fold[j],0]+cB[fold[j],1]*lp[j]+cB[fold[j],2]*last[pix[j]])
        a=np.abs(p[ix]-.5)<th
        if kind=='C': a&=last[q]==0
        r[ix]=a; last[q[a]]=2*y[ix[a]]-1
    return p,r
def solve(kind):
    K=round(RATE*len(d)); lo,hi=0,.5000001
    for _ in range(60):
        m=(lo+hi)/2
        if run_policy(kind,m)[1].sum()<=K: lo=m
        else: hi=m
    return run_policy(kind,lo)
POL={k:solve(k) for k in ['A','B0','B','C']}
def pstats(w):
    o={};we=w[pix];W=w[rep].sum();rE=rep[pix]
    for k,(p,r) in POL.items():
        e=((p>=.5).astype(int)!=y)&~r
        o[f'policy|{k}|always']=(w*allref(r))[rep].sum()/W; o[f'policy|{k}|resid_error_repeat']=(we*e)[rE].sum()/we[rE].sum()
        o[f'policy|{k}|resid_error_all']=(we*e).sum()/we.sum(); o[f'policy|{k}|referral_rate_repeat']=(we*r)[rE].sum()/we[rE].sum()
        o[f'policy|{k}|referral_rate_all']=(we*r).sum()/we.sum()
        o[f'policy|{k}|distinct_repeat']=(w*(nref(r)>0))[rep].sum()/W
        o[f'policy|{k}|model_error_repeat_unreferred']=(we*e)[rE].sum()/(we*~r)[rE].sum()
    for k in ['B0','B','C']:
        for m in ['always','resid_error_repeat','resid_error_all','referral_rate_repeat','distinct_repeat']: o[f'policy|{k}-A|{m}']=o[f'policy|{k}|{m}']-o[f'policy|A|{m}']
    return o
full=lambda w:{**stats(w),**pstats(w)}
pt=full(one)
# ---------- unbootstrapped sensitivity
def sens(keep):
    """recompute primary on a subset of ECGs"""
    dd=d[keep]; s=S['margin'][keep]; g=pd.Series(refer(s,RATE,np.ones(len(dd)))).groupby(dd.patient_id.values).agg(['sum','size'])
    N,K=len(dd),round(RATE*len(dd)); g=g[g['size']>=2]; ob=(g['sum']==g['size']).mean(); ex=hyper(N,K,g['size'].values).mean()
    v=(g['sum']==g['size']).values.astype(float)-hyper(N,K,g['size'].values); rg=np.random.default_rng(7)   # threshold fixed here
    bs=[v[rg.integers(0,len(v),len(v))].mean() for _ in range(2000)]
    return dict(ecgs=N,repeat_patients=len(g),obs=float(ob),exp=float(ex),excess=float(ob-ex),lo=float(np.quantile(bs,.025)),hi=float(np.quantile(bs,.975)))
keep24=np.ones(len(d),bool); lt=None; lpid=None
for i,(q,tt) in enumerate(zip(pix,t)):
    if q!=lpid: lpid,lt=q,tt
    elif tt-lt<86400: keep24[i]=False
    else: lt=tt
res['sensitivity']=dict(at_least_24h_apart=sens(keep24),drop_no_superclass=sens((d.pattern!='none').values),human_validated_only=sens(d.validated_by_human.astype(bool).values))
from scipy.stats import spearmanr
res['descriptive_posthoc']=dict(spearman_margin_first_two=float(spearmanr(S['margin'][i0],S['margin'][i1])[0]),
    S5_mean_pred_repeat=float(q5[rep[pix]].mean()),S5_observed_repeat=float(r0[rep[pix]].mean()),
    policy_B_predictions_changed=int((POL['A'][0]!=POL['B'][0]).sum()),policy_B_referrals_changed=int((POL['A'][1]!=POL['B'][1]).sum()),
    policy_B_patients_always_status_changed=int((allref(POL['A'][1])!=allref(POL['B'][1])).sum()),
    always_referred_no_error=int((allref(r0)&rep&(errn==0)).sum()),all_wrong_and_always_referred=int((allref(r0)&rep&(errn==n)).sum()),
    referred_ecgs_in_repeat=int(r0[rep[pix]].sum()),referred_ecgs_in_always=int(r0[(rep&allref(r0))[pix]].sum()))
if __name__=='__main__':
    rng=np.random.default_rng(2026); B=[]
    for b in range(NB): B.append(full(np.bincount(rng.integers(0,NP,NP),minlength=NP).astype(float)))
    B=pd.DataFrame(B); lo,hi=B.quantile(.025),B.quantile(.975)
    res['estimates']={k:dict(est=float(v),lo=float(lo[k]),hi=float(hi[k])) for k,v in pt.items()}
    res['counts']=dict(always_referred_repeat_patients=int((allref(r0)&rep).sum()),pairs={g:int((gb_==i).sum()) for i,g in enumerate(GN)},
        pairs_first_referred={g:int(((gb_==i)&r0[i0]).sum()) for i,g in enumerate(GN)},
        same_label_pairs=int(same.sum()),all_wrong=int((errn==n)[rep].sum()),span_gt_365=int((span[rep]>365).sum()),span_gt_30=int((span[rep]>30).sum()),
        policy_referred={k:int(v[1].sum()) for k,v in POL.items()},bootstraps=NB)
    res['by_n']=[dict(n=int(k),patients=int((n==k).sum()),all_referred=int((allref(r0)&(n==k)).sum()),expected=float(hyper(len(d),r0.sum(),np.array([k]))[0]*(n==k).sum())) for k in range(2,n.max()+1)]
    k2=n==2; c2=np.bincount(nref(r0)[k2].astype(int),minlength=3); N,K=len(d),r0.sum(); e0=(N-K)*(N-K-1)/N/(N-1);e2=K*(K-1)/N/(N-1)
    res['n2_distribution']=dict(observed=c2.tolist(),expected=[float(e0*k2.sum()),float((1-e0-e2)*k2.sum()),float(e2*k2.sum())])
    json.dump(res,open(f'{OUT}/results.json','w'),indent=1)
    pd.DataFrame(res['estimates']).T.rename_axis('quantity').to_csv(f'{OUT}/estimates.csv')
    pd.DataFrame(res['by_n']).to_csv(f'{OUT}/by_recording_count.csv',index=False)
