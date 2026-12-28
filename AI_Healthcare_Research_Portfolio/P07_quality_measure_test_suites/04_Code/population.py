"""Describe the Synthea population under the reference measures. Usage: population.py SYNTHEA.pkl"""
import sys, pickle, json, os, collections
from measures import MEASURES
L=pickle.load(open(sys.argv[1],"rb")); r={"patients":len(L),"living":sum(p["death"] is None for p in L)}
for m,f in MEASURES.items():
    o=[f(p) for p in L]
    if m=="M5": a=sum(x[0] for x in o); b=sum(x[1] for x in o); r[m]=dict(denominator=a,numerator=b,rate=b/a)
    else: c=collections.Counter(o); a=c["MET"]+c["NOT_MET"]; r[m]=dict(denominator=a,numerator=c["MET"],rate=c["MET"]/a,excluded=c["EXCLUDED"])
json.dump(r,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","05_Results","population.json"),"w"),indent=1); print(r)
