"""Draw 60 evaluation trials, stratified by study result (seed 60). Writes a blank form and a separate key. Usage: WORKDIR RESULTS VALIDATION_DIR"""
import sys, os, json, gzip, random, csv, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import rules as R
W,O,V=sys.argv[1:4]
if os.path.exists(f"{V}/blinded_form.csv"): sys.exit(print("blinded_form.csv exists; left untouched so that a filled form is never overwritten"))
T=pd.read_csv(f"{O}/trials.csv",keep_default_na=False,na_values=[""],low_memory=False); C=pd.read_csv(f"{O}/comparison.csv").set_index("nct"); E=T[T.eligibility=="eligible"].copy()
def st(r):
    if r.nct in C.index: k=C.cls[r.nct]; return "posted estimate agrees" if k=="match" else "posted estimate reversed" if "reversed" in k else "posted estimate differs"
    return "reconstructed, nothing to compare" if r.full==1 else "not reconstructed: "+r.reason
E["stratum"]=[st(r) for r in E.itertuples()]; Q={"posted estimate agrees":10,"posted estimate reversed":8,"posted estimate differs":10,"reconstructed, nothing to compare":12,"not reconstructed: ambiguous reporting":6,"not reconstructed: arm role unclear":5,"not reconstructed: denominator":4,"not reconstructed: missing information":2,"not reconstructed: time-to-event estimate":2,"not reconstructed: model-based estimate":1}
S=pd.concat([E[E.stratum==k].sample(n,random_state=60) for k,n in Q.items()]); S=S.sample(frac=1,random_state=61).reset_index(drop=True); assert len(S)==60; M={}
for l in gzip.open(f"{W}/evaluation.jsonl.gz","rt"):
    i=l[l.find('"nctId": "')+10:][:11]
    if i in set(S.nct): M[i]=json.loads(l)
H=["item","trial","record","first_primary_outcome","binary_outcome_yes_no","treatment_arm","comparator_arm","events_treatment","n_treatment","events_comparator","n_comparator","can_2x2_be_built_yes_no","if_no_reason","event_is_good_bad_unclear","sponsor_estimate_type","sponsor_estimate_value","sponsor_estimate_direction","sponsor_estimate_crude_yes_no_unclear","agrees_with_2x2_yes_no_na","minutes","comments"]
with open(f"{V}/blinded_form.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(H)
    for k,r in S.iterrows(): w.writerow([k+1,r.nct,f"https://clinicaltrials.gov/study/{r.nct}?tab=results",R.primary(M[r.nct])["title"]]+[""]*(len(H)-4))
K=S[["nct","stratum","table","full","reason","detail","comp","comp_why","x0","n0","x1","n1","RD","RR","OR","valence"]].copy(); K.insert(0,"item",range(1,61)); K["posted_value"]=K.nct.map(C.value); K["posted_type"]=K.nct.map(C.measure); K["comparison_class"]=K.nct.map(C.cls); K.to_csv(f"{V}/KEY_do_not_open_until_form_is_complete.csv",index=False); print(S.stratum.value_counts())
