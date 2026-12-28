"""Build the two analysis tables from the raw public files. Usage: 01_prepare.py DIABETES_CSV SET_A.tgz SET_B.tgz SET_C.tgz OUTCOMES_DIR WORK RESULTS
WORK/{diabetes,icu}.npz: X (float, NaN = missing), y, test (bool), names, ncat (0 = numeric, k = categorical with codes 0..k-1)."""
import sys, json, tarfile, numpy as np, pandas as pd
dcsv, A, B, C, OUT, W, R = sys.argv[1:8]; flow = {}
def save(name, d, y, test, cat):
    k = []
    for c in d.columns:
        if c in cat:                       # codes ordered by frequency over the whole file (no outcome used)
            s = d[c].astype(str); lv = list(s.value_counts().index); d[c] = s.map({v: i for i, v in enumerate(lv)}).astype(float); k.append(len(lv))
        else: k.append(0)
    np.savez_compressed(f"{W}/{name}.npz", X=d.values.astype(np.float32), y=y.astype(np.int8), test=test, names=np.array(d.columns, dtype=str), ncat=np.array(k))
    flow[name].update(analysed=len(d), columns=d.shape[1], design_columns=int(sum(x - 1 if x else 1 for x in k)), test=int(test.sum()), test_events=int(y[test].sum()), pool=int((~test).sum()), pool_events=int(y[~test].sum()), event_rate=float(y.mean()))
# ---- diabetes: first encounter per patient, deaths and hospice discharges removed, readmission within 30 days
d = pd.read_csv(dcsv, na_values="?", low_memory=False, keep_default_na=False); flow["diabetes"] = dict(encounters=len(d))
d = d.sort_values("encounter_id").drop_duplicates("patient_nbr"); flow["diabetes"]["patients"] = len(d)
g = d.discharge_disposition_id.isin([11, 13, 14, 19, 20, 21]); flow["diabetes"]["died_or_hospice"] = int(g.sum()); d = d[~g].reset_index(drop=True); y = (d.readmitted == "<30").values.astype(int)
def icd(s):
    s = str(s)
    if s in ("nan", ""): return "none"
    if s[0] in "EV": return "external/other"
    v = float(s)
    if int(v) == 250: return "diabetes"
    for lo, hi, n in ((390, 459, "circulatory"), (785, 785, "circulatory"), (460, 519, "respiratory"), (786, 786, "respiratory"), (520, 579, "digestive"), (787, 787, "digestive"), (800, 999, "injury"), (710, 739, "musculoskeletal"), (580, 629, "genitourinary"), (788, 788, "genitourinary"), (140, 239, "neoplasm")):
        if lo <= int(v) <= hi: return n
    return "external/other"
sp = d.medical_specialty.fillna("missing"); top = ["missing", "InternalMedicine", "Emergency/Trauma", "Family/GeneralPractice", "Cardiology"]
X = pd.DataFrame(dict(age=d.age.str.extract(r"\[(\d+)")[0].astype(float), sex=d.gender.where(d.gender == "Male", "Female/unknown"), race=d.race.where(d.race.isin(["Caucasian", "AfricanAmerican"]), "other/unknown"),
  admission=d.admission_type_id.map({1: "emergency", 2: "urgent", 3: "elective"}).fillna("other"), source=d.admission_source_id.map({7: "emergency", 1: "referral"}).fillna("other"),
  discharge=d.discharge_disposition_id.map({1: "home", 3: "nursing", 6: "home health", 2: "transfer", 5: "transfer", 22: "rehabilitation", 23: "transfer", 4: "transfer"}).fillna("other"),
  days=d.time_in_hospital, labs=d.num_lab_procedures, procedures=d.num_procedures, medications=d.num_medications, diagnoses=d.number_diagnoses,
  outpatient=np.log1p(d.number_outpatient), emergency=np.log1p(d.number_emergency), inpatient=np.log1p(d.number_inpatient),
  diag1=d.diag_1.map(icd), diag2=d.diag_2.map(icd), specialty=sp.where(sp.isin(top), "other"), a1c=d.A1Cresult.where(d.A1Cresult.isin([">7", ">8", "Norm"]), "not measured"),
  insulin=d.insulin, metformin=d.metformin.ne("No").map({True: "yes", False: "no"}), changed=d.change, any_drug=d.diabetesMed))
t = np.zeros(len(d), bool); t[np.random.default_rng(90901).permutation(len(d))[:20000]] = True
save("diabetes", X, y, t, {"sex", "race", "admission", "source", "discharge", "diag1", "diag2", "specialty", "a1c", "insulin", "metformin", "changed", "any_drug"})
# ---- ICU: PhysioNet 2012, first 48 h; sets a and b = pool, set c = test
rows = []
for s, f in (("a", A), ("b", B), ("c", C)):
    with tarfile.open(f) as T:
        for m in T:
            if not m.name.endswith(".txt"): continue
            v = {}
            for l in T.extractfile(m).read().decode().splitlines()[1:]:
                p = l.split(",")
                if len(p) == 3 and p[1] and p[2] and float(p[2]) >= 0: v.setdefault(p[1], []).append(float(p[2]))
            if "RecordID" not in v: continue
            r = dict(set=s, RecordID=int(v["RecordID"][0])); one = lambda k, f: f(v[k]) if k in v else np.nan; last = lambda z: z[-1]
            r.update(age=one("Age", last), sex=one("Gender", last), unit=one("ICUType", last), gcs_last=one("GCS", last), gcs_min=one("GCS", min), hr_last=one("HR", last), hr_max=one("HR", max), temp_last=one("Temp", last), urine=np.sum(v["Urine"]) if "Urine" in v else np.nan, ventilated=float("MechVent" in v))
            sb, mb = v.get("SysABP") or v.get("NISysABP"), v.get("MAP") or v.get("NIMAP"); r.update(sbp_last=sb[-1] if sb else np.nan, sbp_min=min(sb) if sb else np.nan, map_last=mb[-1] if mb else np.nan)
            for k in ("BUN", "Creatinine", "Glucose", "HCO3", "HCT", "K", "Mg", "Na", "Platelets", "WBC", "FiO2", "PaO2", "PaCO2", "pH", "Lactate", "Bilirubin", "Albumin"): r[k.lower()] = one(k, last)
            rows.append(r)
d = pd.DataFrame(rows); o = pd.concat([pd.read_csv(f"{OUT}/Outcomes-{s}.txt") for s in "abc"]); d = d.merge(o[["RecordID", "In-hospital_death"]], on="RecordID", validate="1:1")
flow["icu"] = dict(records=len(d), patients=len(d)); y = d["In-hospital_death"].values
d["ph"] = d.ph.where((d.ph > 6.5) & (d.ph < 8)); d["temp_last"] = d.temp_last.where((d.temp_last > 25) & (d.temp_last < 45))
for c in ("bun", "creatinine", "glucose", "wbc", "platelets", "urine", "lactate", "bilirubin"): d[c] = np.log1p(d[c])
for c in ("lactate", "bilirubin", "albumin", "pao2"): d[c + "_measured"] = np.where(d[c].notna(), "yes", "no")
d["sex"] = d.sex.map({0: "F", 1: "M"}).fillna("M"); d["ventilated"] = d.ventilated.map({0: "no", 1: "yes"})
save("icu", d.drop(columns=["set", "RecordID", "In-hospital_death"]).copy(), y, (d["set"] == "c").values, {"sex", "unit", "ventilated", "lactate_measured", "bilirubin_measured", "albumin_measured", "pao2_measured"})
json.dump(flow, open(f"{R}/flow.json", "w"), indent=1); print(json.dumps(flow, indent=1))
