"""Separately written check: event-level comparison with pandas and regular expressions; shares no code with feasibility.py. Usage: independent_check.py WORKDIR OUT.json"""
import json, re, sys
import pandas as pd
W, OUT = sys.argv[1:3]; res = {}
def grab(path, must, pats):
    rows = []
    for l in open(path):
        if any(m in l for m in must): rows.append([(m.group(1) if (m := re.search(p, l)) else None) for p in pats])
    return pd.DataFrame(rows)
for z in ("UTC", "New_York"):
    c, f = f"{W}/{z}/csv/", f"{W}/{z}/fhir/"; r = res[z] = {}
    pt = r'"subject":\{"reference":"[^"]*?([0-9a-f-]{36})"'
    # HbA1c crossing 7.0 because of rounding; latest result in the year to each index date
    a = grab(f+"Observation.ndjson", ['"code":"4548-4"'], [pt, r'"effectiveDateTime":"([^"]+)"', r'"valueQuantity":\{"value":([0-9.]+)', r'"effectiveDateTime":"[^"]+?([+-]\d\d:\d\d|Z)"'])
    a.columns = ["p", "t", "v", "off"]; r["fhir_time_offsets"] = a.off.value_counts().to_dict()
    a["t"] = pd.to_datetime(a.t, utc=True); a["v"] = a.v.astype(float)
    o = pd.read_csv(c+"observations.csv", usecols=["DATE", "PATIENT", "CODE", "VALUE"], dtype=str).query("CODE=='4548-4'").copy(); o["t"] = pd.to_datetime(o.DATE, utc=True); o["v"] = o.VALUE.astype(float)
    e = pd.read_csv(c+"encounters.csv", usecols=["Id", "START", "STOP", "PATIENT", "ENCOUNTERCLASS"], dtype=str)
    e["s"], e["e"] = pd.to_datetime(e.START, utc=True), pd.to_datetime(e.STOP, utc=True)
    fe = grab(f+"Encounter.ndjson", ['"Encounter"'], [r'"id":"([^"]+)"', r'"class":\{[^}]*?"code":"([A-Z]+)"', r'"period":\{"start":"([^"]+)"']); fe.columns = ["Id", "cls", "start"]
    m = e.merge(fe, on="Id"); r["class_pairs"] = {f"{k[0]}->{k[1]}": int(v) for k, v in m.groupby(["ENCOUNTERCLASS", "cls"]).size().items()}
    r["encounter_dates_differing_if_first_10_characters_used"] = [int((m.START.str[:10] != m.start.str[:10]).sum()), len(m)]
    med = pd.read_csv(c+"medications.csv", dtype=str).query("CODE=='860975'").copy(); med["s"], med["e"] = pd.to_datetime(med.START, utc=True), pd.to_datetime(med.STOP, utc=True)
    r["metformin_requests_with_any_end_field_in_fhir"] = sum(1 for l in open(f+"MedicationRequest.ndjson") if '"code":"860975"' in l and re.search(r'validityPeriod|boundsPeriod|"end"|dispenseRequest', l))
    for ix in ("2026-01-01", "2025-01-01"):
        d = pd.Timestamp(ix, tz="UTC"); win = lambda x: x[(x.t.dt.normalize() > d - pd.Timedelta(days=365)) & (x.t.dt.normalize() <= d)].sort_values("t").groupby("p").v.last()
        A, B = win(o.rename(columns={"PATIENT": "p"})), win(a)
        x = B[(A.reindex(B.index) >= 7) & (B < 7)]
        q = e[(e.s.dt.normalize() <= d) & (e.e.isna() | (e.e.dt.normalize() > d - pd.Timedelta(days=180)))]; inp = set(q[q.ENCOUNTERCLASS == "inpatient"].PATIENT)
        g = med[med.s.dt.normalize() <= d]
        r[ix] = dict(a1c_csv_ge7_fhir_lt7=len(x), a1c_fhir_values=sorted(x.tolist()), snf_only_patients=len(set(q[q.ENCOUNTERCLASS == "snf"].PATIENT) - inp),
            metformin_active_blank_stop=g[g.STOP.isna()].PATIENT.nunique(), metformin_active_by_interval=g[g.e.isna() | (g.e.dt.normalize() > d)].PATIENT.nunique())
json.dump(res, open(OUT, "w"), indent=1); print(json.dumps(res, indent=1))
