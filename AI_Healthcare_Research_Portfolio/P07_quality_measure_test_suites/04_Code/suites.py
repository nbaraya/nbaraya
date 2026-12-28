"""Test-patient generators. Neither generator reads the reference code or the faults.
boundary_suite: from constraints declared in the written specification.  witness_pool: random search."""
import numpy as np
from datetime import date
D = lambda y, m, d: date(y, m, d).toordinal()
A, Z = D(2025,1,1), D(2025,12,31); JUN30, DEC1, COL = D(2025,6,30), D(2025,12,1), D(2016,1,1); MID = D(2025,5,14)
def bday(age, late=0): return D(2025-age, 12, 31) + late     # reaches `age` exactly on 31 Dec 2025 (late=1: one day short)
def patient(birth, death=None, enc=(), cond=(), obs=(), med=(), proc=()):
    return dict(birth=birth, death=death, enc=list(enc), cond=list(cond), obs=list(obs), med=list(med), proc=list(proc))
AROUND = lambda d: [d-1, d, d+1]
def age_cases(lo, hi):
    return [bday(lo,1), bday(lo), bday(lo,-1), bday(hi,1), bday(hi), bday(hi+1,1), bday(hi+1), D(2025-lo,3,1)] if hi else [bday(lo,1), bday(lo), bday(lo,-1)]
def spans(s0=D(2020,3,3)):       # presence of an interval condition/medication relative to the year
    return [[], [(s0,None)], [(s0,A-1)], [(s0,A)], [(s0,A+1)], [(Z-1,None)], [(Z,None)], [(Z+1,None)], [(MID,MID)], [(s0,A-1),(Z+1,None)], [(s0,A-40),(MID,None)]]
def visit_cases():
    o = lambda *ds: [(d,d,"outpatient") for d in ds]
    return [[], o(MID), o(MID,MID), o(MID,MID+9), o(A-1,MID), o(A,MID), o(MID,Z), o(MID,Z+1), o(A-1), o(A), o(Z), o(Z+1), [(MID,MID,"emergency"),(MID+5,MID+5,"emergency")], [(A-1,A,"outpatient")]]
def hosp_cases(): return [[(d,d+3,"hospice")] for d in (A-1,A,MID,Z,Z+1)]
def lab_cases(cut, step):         # value and timing of a repeated laboratory test; cut = limit value
    lo, hi = cut-2, cut+2; L = [[(MID,cut-step)],[(MID,cut)],[(MID,cut+step)],[]]
    L += [[(d,v)] for d in (A-1,A,Z,Z+1) for v in (lo,hi)]
    L += [[(MID,a),(MID+30,b)] for a,b in ((lo,hi),(hi,lo))] + [[(MID+30,b),(MID,a)] for a,b in ((lo,hi),(hi,lo))] + [[(MID,lo),(MID,hi)],[(MID,hi),(MID,lo)]]
    return L
def boundary_suite(m):
    S = []; v2 = [(MID,MID,"outpatient"),(MID+40,MID+40,"outpatient")]; old = D(2020,3,3)
    def add(bases, key, values, extend=False):
        for b in bases:
            for v in values: S.append(patient(**{**b, key: (list(b.get(key,())) + v) if extend else v}))
    def conds(keep, cat): return [keep + [(cat,s,e) for s,e in sp] for sp in spans()]
    if m == "M1":
        B = [dict(birth=bday(50), enc=v2, cond=[("DM",old,None)], obs=[("HBA1C",MID,x)]) for x in (7.0,10.0)]
        S += [patient(**b) for b in B]; add(B,"birth",age_cases(18,75)); add(B,"cond",conds([],"DM")); add(B,"enc",visit_cases()); add(B,"enc",hosp_cases(),True)
        add(B[:1],"obs",[[("HBA1C",d,v) for d,v in L] for L in lab_cases(9.0,.1)])
    if m == "M2":
        bp = lambda d,s,t: [("SBP",d,s),("DBP",d,t)]
        B = [dict(birth=bday(50), enc=v2, cond=[("HTN",old,None)], obs=bp(MID,s,t)) for s,t in ((120.,70.),(160.,100.))]
        S += [patient(**b) for b in B]; add(B,"birth",age_cases(18,85)); add(B,"enc",visit_cases()); add(B,"enc",hosp_cases(),True)
        add(B,"cond",conds([],"HTN")+[[("HTN",d,None)] for d in AROUND(JUN30)]+[[("HTN",JUN30+30,None),("HTN",old,A-9)]])
        for c in ("ESRD","PREG"): add(B,"cond",conds([("HTN",old,None)],c))
        O = [bp(MID,s,t) for s in (139.,140.,141.) for t in (89.,90.,91.)] + [[]]
        O += [bp(d,s,t) for d in (A-1,A,Z,Z+1) for s,t in ((120.,70.),(160.,100.))]
        lo, hi = (120.,70.),(160.,100.)
        O += [bp(MID,*a)+bp(MID+30,*b) for a,b in ((lo,hi),(hi,lo))] + [bp(MID+30,*b)+bp(MID,*a) for a,b in ((lo,hi),(hi,lo))] + [bp(MID,*lo)+bp(MID,*hi), bp(MID,*hi)+bp(MID,*lo)]
        O += [[("SBP",MID,160.),("SBP",MID,120.),("DBP",MID,70.)], [("SBP",MID,120.),("DBP",MID,100.),("DBP",MID,70.)]]
        O += [bp(MID,*lo)+[("SBP",MID+30,160.)], bp(MID,*lo)+[("DBP",MID+30,100.)], bp(MID,*hi)+[("SBP",MID+30,120.)], bp(MID,*hi)+[("DBP",MID+30,70.)], [("SBP",MID,120.),("DBP",MID+1,70.)]]
        add(B[:1],"obs",O)
        for a,z in ((MID,MID),(MID-3,MID),(MID,MID+3),(MID-3,MID-1),(MID+1,MID+3),(MID-3,MID+3)):
            for k in ("inpatient","emergency"): S.append(patient(**{**B[0],"enc":v2+[(a,z,k)]}))
            S.append(patient(**{**B[0],"obs":bp(MID-60,160.,100.)+bp(MID,120.,70.),"enc":v2+[(a,z,"inpatient")]}))
    if m == "M3":
        B = [dict(birth=bday(50), cond=[(c,old,None)], med=md) for c in ("DM","ASCVD") for md in ([("STATIN",old,None)],[])]
        S += [patient(**b) for b in B]; add(B,"birth",age_cases(40,75)+age_cases(21,None)); add(B,"enc",hosp_cases())
        for c in ("DM","ASCVD"): add([dict(birth=bday(50),med=md) for md in ([("STATIN",old,None)],[])],"cond",conds([],c))
        for c in ("ESRD","PREG"): add(B,"cond",[[("DM",old,None)]+[(c,s,e) for s,e in sp] for sp in spans()])
        add(B[:1],"med",conds([],"STATIN")); add([dict(birth=b,med=[]) for b in (bday(30),bday(80),bday(50))],"cond",[[("DM",old,None),("ASCVD",old,None)]])
    if m == "M4":
        B = [dict(birth=bday(60), enc=v2, proc=pr) for pr in ([("COLONOSCOPY",D(2019,5,5))],[])]
        S += [patient(**b) for b in B]; add(B,"birth",age_cases(46,75)); add(B,"enc",visit_cases()); add(B,"enc",hosp_cases(),True); add(B,"cond",conds([],"CRC"))
        add(B[:1],"proc",[[("COLONOSCOPY",d)] for d in AROUND(COL)+AROUND(Z)]+[[("FIT",d)] for d in AROUND(A)+AROUND(Z)+[D(2019,5,5)]]+[[("FIT",MID),("COLONOSCOPY",MID)]])
    if m == "M5":
        I = lambda s,e: (s,e,"inpatient"); b0 = bday(60); s, e = MID, MID+4
        for gap in (0,1,2,3,29,30,31,60): S.append(patient(b0, enc=[I(s,e),I(e+gap,e+gap+3)]))
        S.append(patient(b0)); S.append(patient(b0, enc=[I(s,e)])); S.append(patient(b0, enc=[I(e+12,e+15),I(s,e)])); S.append(patient(b0, enc=[I(s,e),I(s+1,e-1),I(e+1,e+2),I(e+20,e+22)])); S.append(patient(b0, enc=[I(s,e+5),I(s+1,e),I(e+4,e+6),I(e+36,e+37)]))
        for d in AROUND(A)+AROUND(DEC1): S.append(patient(b0, enc=[I(d-4,d)])); S.append(patient(b0, enc=[I(d-4,d),I(d+10,d+12)]))
        for k in (-1,0,1): S.append(patient(D(2007,5,14)+k, enc=[I(s,e)])); S.append(patient(D(2007,5,14)+k, enc=[I(s,e),I(e+10,e+11)]))
        for d in (e-1,e,e+1,e+15): S.append(patient(b0, death=d, enc=[I(s,e)]))
        S.append(patient(b0, death=e+15, enc=[I(s,e),I(e+10,e+15)]))
        for k in ("outpatient","emergency"): S.append(patient(b0, enc=[I(s,e),(e+10,e+11,k)])); S.append(patient(b0, enc=[(s,e,k)]))
        S.append(patient(b0, enc=[I(s,e),I(e+10,e+12),I(e+30,e+33)]))
    if m == "M6":
        f = D(2025,3,1); n = Z-f+1; need = int(np.ceil(.8*n)); R = lambda *x: [("STATIN",a,b) for a,b in x]
        B = [dict(birth=bday(50), med=R((f,None))), dict(birth=bday(50), med=R((f,f+30)))]
        S += [patient(**b) for b in B]; add(B,"birth",age_cases(18,None)); add(B,"enc",hosp_cases()); add(B,"cond",conds([],"ESRD"))
        add(B[:1],"med",[R()]+[R((d,None)) for d in AROUND(A)+AROUND(Z)+AROUND(Z-90)]+[R((f,f+need-1+k)) for k in (-1,0,1)]
            +[R((f,f+99),(f+50,f+149)),R((f,f+99),(f,f+99),(f,f+99)),R((f,f+99),(f+150,None)),R((f+150,None),(f,f+99)),R((D(2024,6,1),f+99),(f+90,None)),R((D(2024,6,1),f+99),(f+90,f+need)),R((D(2024,6,1),None)),R((f,Z)),R((f,Z+30))])
        for d in AROUND(f+90)+[f+200, Z, Z+5]: add(B,"death",[d]); 
        S.append(patient(bday(50), death=f+200, med=R((f,f+170)))); S.append(patient(bday(50), death=f+200, med=R((f,f+150))))
    return S
def witness_pool(n, seed):
    """Random records; dates favour calendar edges and short gaps, values favour round clinical limits."""
    r = np.random.default_rng(seed); out = []
    edges = np.array([A,Z,JUN30,DEC1,COL,MID])
    def dt():
        u = r.random()
        if u < .35: return int(r.choice(edges)+r.integers(-2,3))
        return int(r.integers(A-20,Z+20)) if u < .8 else int(r.integers(D(2014,1,1),Z+30))
    def span(): s = dt(); return s, (None if r.random()<.4 else int(s+r.choice([0,1,3,30,100,int(r.integers(0,900))])))
    for _ in range(n):
        age = int(r.choice([17,18,19,20,21,22,39,40,41,45,46,47,50,60,74,75,76,84,85,86,int(r.integers(1,95))])); u = r.random()
        birth = bday(age, int(r.integers(-2,3))) if u<.4 else int(D(2025-age,1,1)+r.integers(0,365))
        enc = [(d,d,"outpatient") for d in (dt() for _ in range(r.integers(0,4)))]
        s = dt()
        for _ in range(int(r.choice([0,0,1,2,3,4]))): L=int(r.choice([0,1,2,3,7])); enc.append((s,s+L,"inpatient")); s += L+int(r.choice([-1,0,1,2,3,10,29,30,31,45]))
        if r.random()<.08: d=dt(); enc.append((d,d+2,"hospice"))
        if r.random()<.15: d=dt(); enc.append((d,d,"emergency"))
        cond=[]
        for c,q in (("DM",.6),("HTN",.6),("ASCVD",.3),("ESRD",.1),("PREG",.08),("CRC",.1)):
            while r.random()<q: cond.append((c,*span())); q*=.4
        obs=[]
        for _ in range(int(r.integers(0,4))): obs.append(("HBA1C",dt(),float(r.choice([7.,8.9,9.,9.1,9.5,11.]))))
        last=dt()
        for _ in range(int(r.integers(0,4))):
            d = last if r.random()<.4 else dt(); last=d
            if r.random()<.9: obs.append(("SBP",d,float(r.choice([120,139,140,141,160]))))
            if r.random()<.9: obs.append(("DBP",d,float(r.choice([70,89,90,91,100]))))
        med=[("STATIN",*span()) for _ in range(int(r.choice([0,1,1,2,3])))]
        proc=[(str(r.choice(["COLONOSCOPY","FIT"])),dt()) for _ in range(int(r.choice([0,0,1,2])))]
        for L in (enc,cond,obs,med,proc): r.shuffle(L)
        enc=[(int(a),int(b),str(k)) for a,b,k in enc]; cond=[(str(c),int(a),None if b is None else int(b)) for c,a,b in cond]; obs=[(str(c),int(a),float(b)) for c,a,b in obs]; med=[(str(c),int(a),None if b is None else int(b)) for c,a,b in med]; proc=[(str(c),int(a)) for c,a in proc]
        out.append(dict(birth=birth, death=None if r.random()<.8 else dt(), enc=enc, cond=cond, obs=obs, med=med, proc=proc))
    return out
if __name__ == "__main__":
    from measures import MEASURES; from collections import Counter
    for m in MEASURES:
        S = boundary_suite(m); W = witness_pool(1500, 5); print(m, len(S), Counter(map(str,map(MEASURES[m],S))).most_common(5), Counter(map(str,map(MEASURES[m],W))).most_common(5))
