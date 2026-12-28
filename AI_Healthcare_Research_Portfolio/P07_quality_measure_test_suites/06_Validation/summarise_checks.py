"""Run the hand-specified cases and summarise check_detection.py. Writes 05_Results/known.json and independent_detection.json.
Usage: summarise_checks.py DIR   (DIR holds chk_heldout.json and chk_0.json to chk_2.json)"""
import sys, os, json
sys.dont_write_bytecode=True; h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[h,os.path.join(h,"..","04_Code")]
import known_answers as K, independent_measures as I, measures as ref
W=sys.argv[1]; O0=os.path.join(h,"..","05_Results"); O=sys.argv[2] if len(sys.argv)>2 else O0
bad=[(m,n) for m,n,p,e,_ in K.CASES if I.MEASURES[m](p)!=e or ref.MEASURES[m](p)!=e]; assert not bad,bad
json.dump(dict(cases=len(K.CASES)),open(f"{O}/known.json","w"))
M=json.load(open(f"{O0}/results.json"))   # denominators: faults verified in the main analysis (some are exposed only by its extra witness patients)
def f(k,parts):
    per=[x for q in parts for x in json.load(open(f"{W}/chk_{q}.json"))]; n=M[k]["verified"]; s=lambda j:sum(float(x[j]) for x in per)/n
    return dict(loaded=len(per),verified_denominator=n,C=s(1),A=s(2),Afull=s(0))
r=dict(systematic=f("systematic","012"),heldout=f("heldout",["heldout"])); json.dump(r,open(f"{O}/independent_detection.json","w"),indent=1); print(len(K.CASES),"cases pass",r)
