"""Analyses added after the test results were seen. Usage: 06_posthoc.py WORK/test RESULTS"""
import sys,json,pickle,numpy as np
I,O=sys.argv[1:3]; q=pickle.load(open(f"{I}/part_12_gb_12_6.pkl","rb")); r=[x for x in q["rows"] if x[1]=="all"]; ar=q["arms"]; pid=[x[0] for x in r]; ds=np.array([p.split("_")[0] for p in pid]); A=np.array([x[3] for x in r],float)
g=np.random.default_rng(9); W=np.zeros((4000,len(pid)))
for d in np.unique(ds): i=np.where(ds==d)[0]; W[:,i]=g.multinomial(len(i),np.full(len(i),1/len(i)),size=4000)
W/=W.sum(1,keepdims=True); e=lambda v,w=W:dict(est=float(v.mean()),ci=[float(x) for x in np.percentile(w@v,[2.5,97.5])]); ix=ar.index; f=5/60; R={}
R["first_forecast_interp_minus_last_value"]=e(A[:,ix("interp"),0]-A[:,ix("last_value"),0]); R["second_forecast_interp_minus_last_value"]=e(A[:,ix("interp"),1]-A[:,ix("last_value"),1])
R["first_forecast_gp_minus_last_value"]=e(A[:,ix("gp_revised"),0]-A[:,ix("last_value"),0])
R["share_of_interp_excess_at_first_reading"]=float((A[:,ix("interp"),0]-A[:,0,0]).mean()/(A[:,ix("interp")]-A[:,0]).sum(1).mean())
w=[]                                                          # hold back the first m forecasts, then interpolate
for m in range(12): v=A[:,ix("interp")].copy(); v[:,:m]=A[:,ix("last_value"),:m]; w.append(dict(held_back=m,minutes=5*m,**e((v-A[:,0]).sum(1)*f)))
R["hold_back"]=w; d0=(A[:,ix("last_value"),0]-A[:,ix("interp"),0])*f; R["hold_back_one_minus_none"]=e(d0)
c=((A[:,ix("interp"),:11]-A[:,ix("last_value"),:11]).sum(1))*f; m=np.array([c[ds==d].mean() for d in np.unique(ds)]); b=np.stack([(W[:,ds==d]@c[ds==d])/W[:,ds==d].sum(1) for d in np.unique(ds)],1).mean(1)
R["primary_contrast_datasets_equal"]=dict(est=float(m.mean()),ci=[float(x) for x in np.percentile(b,[2.5,97.5])])
R["break_even_minus_last_value"]=e(A[:,ix("interp"),:11].mean(1)-A[:,ix("last_value"),:11].mean(1))
u=A[:,ix("last_value")].mean(1)
R["usual_last_value_error_all_test"]=e(u)
json.dump(R,open(f"{O}/posthoc.json","w"),indent=1); print(json.dumps(R,indent=0)[:3500])
