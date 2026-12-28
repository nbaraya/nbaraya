"""Compare eligibility read from Synthea CSV and FHIR R4 exports of one run. Usage: feasibility.py WORKDIR OUT.json. Rules: FEASIBILITY_RULES.md"""
import csv, json, sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone, date
W, OUT = sys.argv[1:3]
T2D, HTN, MET, A1C, EGFR, SBP = "44054006", "59621000", "860975", "4548-4", "33914-3", "8480-6"
STEPS = ["utc_dates", "status_as_of_index", "resolve_medication_reference", "snf_as_inpatient", "round_results"]
def inst(s): return datetime.fromisoformat(s.replace("Z", "+00:00")) if "T" in s else datetime.fromisoformat(s).replace(tzinfo=timezone.utc)
def load_csv(d):
    P = defaultdict(lambda: dict(cond=[], med=[], enc=[], obs=[])); rd = lambda f: csv.DictReader(open(f"{d}/csv/{f}.csv"))
    for r in rd("patients"): P[r["Id"]].update(birth=r["BIRTHDATE"], death=r["DEATHDATE"])
    for r in rd("conditions"):
        if r["CODE"] in (T2D, HTN): P[r["PATIENT"]]["cond"].append((r["CODE"], r["START"], r["STOP"], not r["STOP"]))
    for r in rd("medications"):
        if r["CODE"] == MET: P[r["PATIENT"]]["med"].append((r["START"], r["STOP"], not r["STOP"], False))
    for r in rd("encounters"): P[r["PATIENT"]]["enc"].append((r["START"], r["STOP"], {"inpatient": "I", "snf": "S"}.get(r["ENCOUNTERCLASS"], "A" if r["ENCOUNTERCLASS"] in ("wellness", "ambulatory", "outpatient", "urgentcare") else "-")))
    for r in rd("observations"):
        if r["CODE"] in (A1C, EGFR, SBP): P[r["PATIENT"]]["obs"].append((r["CODE"], r["DATE"], float(r["VALUE"])))
    return P
def load_fhir(d):
    P = defaultdict(lambda: dict(cond=[], med=[], enc=[], obs=[])); ref = lambda r: r["subject"]["reference"].split("/")[-1].split(":")[-1]
    def rd(t):
        with open(f"{d}/fhir/{t}.ndjson") as f:
            for l in f: yield json.loads(l)
    codes = lambda c: {x.get("code") for x in c.get("coding", [])}
    for r in rd("Patient"): P[r["id"]].update(birth=r["birthDate"], death=r.get("deceasedDateTime", ""))
    for r in rd("Condition"):
        for c in codes(r["code"]) & {T2D, HTN}: P[ref(r)]["cond"].append((c, r["onsetDateTime"], r.get("abatementDateTime", ""), "active" in codes(r["clinicalStatus"])))
    drug = {r["id"]: codes(r["code"]) for r in rd("Medication")}
    for r in rd("MedicationRequest"):
        viaref = "medicationReference" in r; c = drug[r["medicationReference"]["reference"].split("/")[-1].split(":")[-1]] if viaref else codes(r["medicationCodeableConcept"])
        if MET in c: P[ref(r)]["med"].append((r["authoredOn"], "", r["status"] == "active", viaref))
    for r in rd("Encounter"): P[ref(r)]["enc"].append((r["period"]["start"], r["period"].get("end", ""), {"IMP": "I", "AMB": "A"}.get(r["class"]["code"], "-")))
    for r in rd("Observation"):
        for o in [r] + r.get("component", []):
            for c in codes(o["code"]) & {A1C, EGFR, SBP}:
                if "valueQuantity" in o: P[ref(r)]["obs"].append((c, r["effectiveDateTime"], float(o["valueQuantity"]["value"])))
    return P
def criteria(p, ix, on):
    day = (lambda s: inst(s).astimezone(timezone.utc).date()) if "utc_dates" in on else (lambda s: date.fromisoformat(s[:10]))
    def active(a, b, flag): return day(a) <= ix and ((not b and flag) or (bool(b) and day(b) > ix) if "status_as_of_index" in on else flag)
    b = date.fromisoformat(p["birth"][:10]); age = ix.year - b.year - ((ix.month, ix.day) < (b.month, b.day))
    alive = not p["death"] or day(p["death"]) > ix; yr = ix - timedelta(365)
    def last(code):
        v = [(inst(t), x) for c, t, x in p["obs"] if c == code and yr < day(t) <= ix]
        return (round(max(v)[1] + 1e-9, 1) if "round_results" in on else max(v)[1]) if v else None
    inp = {"I", "S"} if "snf_as_inpatient" in on else {"I"}
    a1c, eg, sb = last(A1C), last(EGFR), last(SBP)
    c = dict(age=alive and 18 <= age <= 75, diabetes=any(k == T2D and active(s, e, f) for k, s, e, f in p["cond"]), hypertension=any(k == HTN and active(s, e, f) for k, s, e, f in p["cond"]),
        a1c=a1c is not None and a1c >= 7, egfr=eg is None or eg >= 45, sbp=sb is not None and sb >= 140,
        metformin=any(active(s, e, f) and (not v or "resolve_medication_reference" in on) for s, e, f, v in p["med"]),
        no_inpatient=not any(k in inp and day(s) <= ix and (not e or day(e) > ix - timedelta(180)) for s, e, k in p["enc"]),
        outpatient=any(k == "A" and yr < day(s) <= ix for s, e, k in p["enc"]))
    c["SCREEN_diabetes"] = all(c[k] for k in ("age", "diabetes", "a1c", "metformin", "egfr", "no_inpatient", "outpatient"))
    c["SCREEN_hypertension"] = all(c[k] for k in ("age", "hypertension", "sbp", "no_inpatient")); return c
if __name__ == "__main__":
    R = {}
    for z in ("UTC", "New_York"):
        C, F = load_csv(f"{W}/{z}"), load_fhir(f"{W}/{z}"); assert set(C) == set(F), (len(C), len(F), len(set(C) & set(F)))
        for ix in (date(2026, 1, 1), date(2025, 1, 1)):
            def cmp(on):
                n = defaultdict(int); ids = defaultdict(set)
                for i in C:
                    a, b = criteria(C[i], ix, on), criteria(F[i], ix, on)
                    for k in a:
                        n[k + ":csv"] += a[k]; n[k + ":fhir"] += b[k]
                        if a[k] != b[k]: ids[k].add(i)
                return dict(n_positive=dict(n), disagree={k: len(v) for k, v in ids.items()})
            full = set(STEPS)
            R[f"{z}|{ix}"] = dict(patients=len(C), naive=cmp(set()), harmonised=cmp(full), only={s: cmp({s})["disagree"] for s in STEPS}, all_but={s: cmp(full - {s})["disagree"] for s in STEPS},
                metformin_requests_by_reference=sum(v for p in F.values() for *_, v in p["med"]), metformin_requests=sum(len(p["med"]) for p in F.values()))
        if z == "New_York": R["records"] = {k: [sum(len(p[k]) for p in X.values()) for X in (C, F)] for k in ("cond", "med", "enc", "obs")}
    json.dump(R, open(OUT, "w"), indent=1)
