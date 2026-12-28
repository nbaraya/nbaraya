"""Independent vs reference implementation on 3,000 self-generated random patients per measure.

Dates are drawn near specification boundaries half the time. Also reports how many patients
each held-out fault changes (a check that faults are not equivalent to the reference).
"""
import collections
import random
import sys
import time
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "04_Code")]
import heldout_faults as hf
import independent_measures as ind
import measures as ref

D = lambda y, m, d: date(y, m, d).toordinal()
EDGES = [D(2024, 12, 31), D(2025, 1, 1), D(2025, 6, 30), D(2025, 7, 1), D(2025, 12, 1), D(2025, 12, 31),
         D(2026, 1, 1), D(2016, 1, 1), D(2025, 10, 2)]
AGES = [18, 21, 40, 46, 50, 75, 76, 85, 86]
CONDS = dict(M1=["DM"], M2=["HTN", "HTN", "ESRD", "PREG"], M3=["ASCVD", "DM", "ESRD", "PREG"],
             M4=["CRC"], M5=["DM"], M6=["ESRD", "PREG"])


def patient(r, m):
    def when(lo=2024):
        if r.random() < .3:
            return r.choice(EDGES) + r.randint(-2, 2)
        return r.randint(D(lo, 1, 1), D(2026, 3, 1))

    def end(s, longest):
        return None if r.random() < .35 else s + r.choice([0, r.randint(0, longest), r.randint(0, longest)])

    if r.random() < .35:                              # birthday close to an age limit
        birth = D(2025 - r.choice(AGES), 12, 31) + r.randint(-3, 3) + r.choice([0, 0, -365])
    elif m == "M5" and r.random() < .4:
        birth = D(2007, 1, 1) + r.randint(0, 400)
    else:
        birth = r.randint(D(1938, 1, 1), D(2006, 1, 1))
    if r.random() < .03:
        birth = D(r.choice([1948, 1960, 1984, 2004]), 2, 29)
    enc = [(s, s + r.choice([0, 0, 0, 1]), "outpatient") for s in (when() for _ in range(r.choice([0, 1, 2, 3, 4, 5, 6])))]
    if enc and r.random() < .2:
        enc.append(enc[0])
    if r.random() < .12:
        s = when(); enc.append((s, s + r.randint(0, 60), "hospice"))
    if m in ("M2", "M5"):
        s = D(2025, 1, 1) - r.randint(0, 20) if r.random() < .15 else when()
        for _ in range(r.randint(0, 6 if m == "M5" else 3)):
            e = s + r.randint(0, 20)
            enc.append((s, e, "inpatient"))
            s = max(s, r.choice([e, s]) + r.choice([0, 1, 2, 3, 29, 30, 31, r.randint(0, 60)]))
    cond = []
    for c in CONDS[m]:
        p_has = .15 if c in ("ESRD", "PREG", "CRC") else .85
        if r.random() < p_has:
            s = when(2023) if r.random() < .5 else r.randint(D(2010, 1, 1), D(2025, 1, 1))
            cond.append((c, s, end(s, 1500)))
    obs = []
    if m == "M1":
        days = [when() for _ in range(r.randint(0, 3))]
        for d in days + days[-1:] * r.randint(0, 1):
            obs.append(("HBA1C", d, r.choice([8.9, 9.0, 9.1, round(r.uniform(5, 13), 1)])))
    if m == "M2":
        stay_days = [d for s, e, k in enc if k == "inpatient" for d in (s, e, e + 1)]
        for _ in range(r.randint(0, 4)):
            d = r.choice(stay_days) if stay_days and r.random() < .4 else when()
            for _ in range(r.randint(1, 2)):
                if r.random() < .85: obs.append(("SBP", d, r.choice([139, 140, r.randint(100, 190)])))
                if r.random() < .85: obs.append(("DBP", d, r.choice([89, 90, r.randint(55, 110)])))
    med = []
    if m in ("M3", "M6"):
        s = when()
        for _ in range(r.randint(0, 4)):
            e = end(s, 330)
            med.append((r.choice(["STATIN"] * 5 + ["OTHER"]), s, e))
            s = when() if e is None or r.random() < .4 else e + r.randint(-20, 40)
        if m == "M6" and r.random() < .3:             # coverage close to 80%
            s = r.randint(D(2025, 1, 1), D(2025, 9, 30)); n = D(2025, 12, 31) - s + 1
            med = [("STATIN", s, s + round(.8 * n) - 1 + r.randint(-2, 2))]
    proc = []
    if m == "M4":
        for _ in range(r.randint(0, 2)):
            proc.append((r.choice(["COLONOSCOPY", "FIT", "OTHER"]), r.choice([when(), when(2014), D(2016, 1, 1) + r.randint(-3, 3)])))
    death = when() if r.random() < .2 else None
    for x in (enc, cond, obs, med, proc):
        r.shuffle(x)
    return dict(birth=birth, death=death, enc=enc, cond=cond, obs=obs, med=med, proc=proc)


if __name__ == "__main__":
    r = random.Random(20250707)
    pats = {m: [patient(r, m) for _ in range(3000)] for m in ref.MEASURES}
    for m, ps in pats.items():
        t = time.perf_counter()
        mine = [ind.MEASURES[m](p) for p in ps]
        ms = (time.perf_counter() - t) / 3
        theirs = [ref.MEASURES[m](p) for p in ps]
        bad = [(p, a, b) for p, a, b in zip(ps, mine, theirs) if a != b]
        print(m, "disagreements", len(bad), f"{ms:.3f} ms/patient", collections.Counter(map(str, theirs)).most_common(8))
        for x in bad[:3]:
            print("   ", x)
    extra = {m: sum(ind.MEASURES[m](p) != ref.MEASURES[m](p) for p in (patient(r, m) for _ in range(50000)))
             for m in ref.MEASURES}
    print("disagreements in 50,000 further patients per measure:", extra)
    print("patients changed by each fault:")
    for f in hf.FAULTS:
        g, h = hf.build(f)[f["measure"]], ref.MEASURES[f["measure"]]
        print(f["id"], sum(g(p) != h(p) for p in pats[f["measure"]]), end="; ")
    print()
