"""Held-out corpus of realistic measure-logic faults, written by hand from measures.py.

Each fault is one contiguous replacement: `old` occurs exactly once in measures.py.
The author had not seen the mutation engine, the test-suite generators, the protocol or any result.
`build(fault)` returns the MEASURES dict of the faulty program.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = (HERE / "measures.py").read_text()
FAULTS = []


def add(measure, category, description, old, new):
    n = sum(f["measure"] == measure for f in FAULTS) + 1
    FAULTS.append(dict(id=f"{measure}-H{n:02d}", measure=measure, category=category,
                       description=description, old=old, new=new))


def build(fault, source=SOURCE):
    if source.count(fault["old"]) != 1:
        raise ValueError(f"{fault['id']}: old text occurs {source.count(fault['old'])} times")
    code = source.replace(fault["old"], fault["new"])
    ns = {"__name__": "faulty_measures"}
    exec(compile(code, f"<{fault['id']}>", "exec"), ns)
    return ns["MEASURES"]


def head(m):
    return f'def {m}(p):\n    age = age_on(p["birth"], MY_END)\n'


# =============================================================== M1
add("M1", "age_anchor", "Age taken on the first day of the measurement year",
    head("m1"), 'def m1(p):\n    age = age_on(p["birth"], MY_START)\n')
add("M1", "age_arithmetic", "Age computed as days divided by 365, ignoring leap days",
    head("m1"), 'def m1(p):\n    age = (MY_END - p["birth"]) // 365\n')
DM1 = '''    if not active_in_year(p["cond"], "DM"):
        return "NOT_ELIGIBLE"
'''
add("M1", "condition_status", "Resolved diabetes still counts: end date never checked", DM1,
    '''    if not any(c == "DM" and s <= MY_END for c, s, e in p["cond"]):
        return "NOT_ELIGIBLE"
''')
add("M1", "condition_status", "Diabetes must still be active on the last day of the year", DM1,
    '''    if not any(c == "DM" and s <= MY_END and (e is None or e >= MY_END) for c, s, e in p["cond"]):
        return "NOT_ELIGIBLE"
''')
add("M1", "open_ended_record", "Diabetes records with no end date are dropped, as by an SQL comparison with NULL", DM1,
    '''    if not any(c == "DM" and s <= MY_END and e is not None and e >= MY_START for c, s, e in p["cond"]):
        return "NOT_ELIGIBLE"
''')
V1 = '    if outpatient_days(p) < 2:\n'
add("M1", "count_records_not_days", "Counts outpatient encounter records, not distinct days", V1,
    '    if len([s for s, e, k in p["enc"] if k == "outpatient" and in_year(s)]) < 2:\n')
add("M1", "category_mixup", "Any encounter class counts as a qualifying visit", V1,
    '    if len(set(s for s, e, k in p["enc"] if in_year(s))) < 2:\n')
add("M1", "period_anchor", "Visits counted over a two-year lookback", V1,
    '    if len(set(s for s, e, k in p["enc"] if k == "outpatient" and s >= day(2024, 1, 1) and s <= MY_END)) < 2:\n')
HOSP1 = '''    if hospice(p):
        return "EXCLUDED"
    labs = '''
add("M1", "exclusion_period", "Hospice at any time in the record excludes", HOSP1,
    '''    if any(k == "hospice" for s, e, k in p["enc"]):
        return "EXCLUDED"
    labs = ''')
add("M1", "exclusion_period", "Hospice tested by overlap with the year, not by start day", HOSP1,
    '''    if any(k == "hospice" and s <= MY_END and e >= MY_START for s, e, k in p["enc"]):
        return "EXCLUDED"
    labs = ''')
add("M1", "exclusion_order", "Exclusion checked before eligibility (hospice patients outside the denominator reported as excluded)",
    head("m1") + '    if age < 18',
    'def m1(p):\n    if hospice(p):\n        return "EXCLUDED"\n    age = age_on(p["birth"], MY_END)\n    if age < 18')
LABS1 = '    labs = [(d, v) for c, d, v in p["obs"] if c == "HBA1C" and in_year(d)]\n'
add("M1", "period_anchor", "HbA1c lookback has no lower limit, so an old result stands in for a missing one", LABS1,
    '    labs = [(d, v) for c, d, v in p["obs"] if c == "HBA1C" and d <= MY_END]\n')
NOLAB = '''    if not labs:
        return "MET"
'''
add("M1", "missing_data", "Missing HbA1c treated as good control", NOLAB, '    if not labs:\n        return "NOT_MET"\n')
add("M1", "missing_data", "Patients with no HbA1c dropped from the denominator", NOLAB, '    if not labs:\n        return "NOT_ELIGIBLE"\n')
LAST1 = '    last = max(d for d, v in labs)\n'
VAL1 = '    value = max(v for d, v in labs if d == last)\n'
add("M1", "result_selection", "Uses the first HbA1c of the year", LAST1, '    last = min(d for d, v in labs)\n')
add("M1", "result_selection", "Takes the last row in file order, assuming sorted input", LAST1 + VAL1, '    last, value = labs[-1]\n')
add("M1", "result_selection", "Uses the worst HbA1c of the year instead of the latest", VAL1, '    value = max(v for d, v in labs)\n')
add("M1", "result_selection", "Same-day results averaged", VAL1,
    '    same = [v for d, v in labs if d == last]\n    value = sum(same) / len(same)\n')
add("M1", "rounding", "HbA1c stored in an integer column, truncating the decimal", '    if value > 9.0:\n', '    if int(value) > 9:\n')

# =============================================================== M2
add("M2", "age_anchor", "Age taken on the first day of the measurement year",
    head("m2"), 'def m2(p):\n    age = age_on(p["birth"], MY_START)\n')
HTN = '''    early = [r for r in p["cond"] if r[1] <= day(2025, 6, 30)]
    if not active_in_year(early, "HTN"):
        return "NOT_ELIGIBLE"
'''
add("M2", "condition_status", "June cutoff for hypertension onset not implemented", HTN,
    '''    if not active_in_year(p["cond"], "HTN"):
        return "NOT_ELIGIBLE"
''')
add("M2", "condition_status", "Onset and activity tested on different hypertension records", HTN,
    '''    early = any(c == "HTN" and s <= day(2025, 6, 30) for c, s, e in p["cond"])
    if not (early and active_in_year(p["cond"], "HTN")):
        return "NOT_ELIGIBLE"
''')
add("M2", "condition_status", "Hypertension resolved before the year still qualifies", HTN,
    '''    if not any(c == "HTN" and s <= day(2025, 6, 30) for c, s, e in p["cond"]):
        return "NOT_ELIGIBLE"
''')
add("M2", "period_anchor", "Hypertension must predate the measurement year", HTN,
    '''    early = [r for r in p["cond"] if r[1] < MY_START]
    if not active_in_year(early, "HTN"):
        return "NOT_ELIGIBLE"
''')
EXC2 = '''    if hospice(p) or active_in_year(p["cond"], "ESRD") or active_in_year(p["cond"], "PREG"):
        return "EXCLUDED"
    stays = [(s, e) for s, e, k in p["enc"] if k == "inpatient"]
'''
ST2 = '    stays = [(s, e) for s, e, k in p["enc"] if k == "inpatient"]\n'
add("M2", "swallowed_exclusion", "Pregnancy exclusion only applied to pregnancies starting in the year", EXC2,
    '''    if hospice(p) or active_in_year(p["cond"], "ESRD") or any(c == "PREG" and in_year(s) for c, s, e in p["cond"]):
        return "EXCLUDED"
''' + ST2)
add("M2", "exclusion_period", "Any past pregnancy or ESRD record excludes, even if ended before the year", EXC2,
    '''    if hospice(p) or any(c in ("ESRD", "PREG") and s <= MY_END for c, s, e in p["cond"]):
        return "EXCLUDED"
''' + ST2)
add("M2", "inpatient_filter", "Only stays admitted in the year mask readings; stays carried over from 2024 are missed", ST2,
    '    stays = [(s, e) for s, e, k in p["enc"] if k == "inpatient" and in_year(s)]\n')
add("M2", "category_mixup", "Encounter class not filtered, so readings on outpatient visit days are also masked", ST2,
    '    stays = [(s, e) for s, e, k in p["enc"]]\n')
USE = '''        return in_year(d) and not any(s <= d and d <= e for s, e in stays)
'''
add("M2", "inpatient_filter", "Inpatient readings not removed", USE, '        return in_year(d)\n')
add("M2", "inpatient_filter", "Stay treated as half-open: discharge-day readings kept", USE,
    '        return in_year(d) and not any(d in range(s, e) for s, e in stays)\n')
add("M2", "inpatient_filter", "Only the admission day is masked, not the whole stay", USE,
    '        return in_year(d) and d not in set(s for s, e in stays)\n')
add("M2", "period_anchor", "Blood pressure lookback has no lower limit", USE,
    '        return d <= MY_END and not any(s <= d and d <= e for s, e in stays)\n')
DAYS2 = '    days = set(d for d, v in sys) & set(d for d, v in dia)\n    if not days:\n        return "NOT_MET"\n'
add("M2", "missing_data", "Patients with no usable blood pressure dropped from the denominator", DAYS2,
    '    days = set(d for d, v in sys) & set(d for d, v in dia)\n    if not days:\n        return "NOT_ELIGIBLE"\n')
PICK = '''    last = max(days)
    low_sys = min(v for d, v in sys if d == last)
    low_dia = min(v for d, v in dia if d == last)
'''
add("M2", "result_selection", "Latest systolic and latest diastolic taken from different days", PICK,
    '''    last_sys = max(d for d, v in sys)
    last_dia = max(d for d, v in dia)
    low_sys = min(v for d, v in sys if d == last_sys)
    low_dia = min(v for d, v in dia if d == last_dia)
''')
add("M2", "missing_data", "Latest day with any reading used; a missing component is assumed normal", PICK,
    '''    last = max(d for d, v in sys + dia)
    low_sys = min([v for d, v in sys if d == last], default=0)
    low_dia = min([v for d, v in dia if d == last], default=0)
''')
add("M2", "result_selection", "Same-day readings averaged instead of taking the lowest", PICK,
    '''    last = max(days)
    s_vals = [v for d, v in sys if d == last]
    d_vals = [v for d, v in dia if d == last]
    low_sys = sum(s_vals) / len(s_vals)
    low_dia = sum(d_vals) / len(d_vals)
''')
add("M2", "result_selection", "Last reading in file order on the day used instead of the lowest", PICK,
    '''    last = max(days)
    low_sys = [v for d, v in sys if d == last][-1]
    low_dia = [v for d, v in dia if d == last][-1]
''')
add("M2", "result_selection", "Lowest reading of the whole year used", PICK,
    '''    low_sys = min(v for d, v in sys)
    low_dia = min(v for d, v in dia)
''')

# =============================================================== M3
add("M3", "age_anchor", "Age taken on the first day of the measurement year",
    head("m3"), 'def m3(p):\n    age = age_on(p["birth"], MY_START)\n')
ASC = '    ascvd = any(c == "ASCVD" and s <= MY_END for c, s, e in p["cond"])\n'
add("M3", "condition_status", "ASCVD must be active in the year; resolved events lost", ASC,
    '    ascvd = active_in_year(p["cond"], "ASCVD")\n')
add("M3", "period_anchor", "ASCVD must predate the measurement year", ASC,
    '    ascvd = any(c == "ASCVD" and s < MY_START for c, s, e in p["cond"])\n')
add("M3", "condition_status", "Ever-diagnosed diabetes used instead of diabetes active in the year",
    '    diabetes = active_in_year(p["cond"], "DM")\n',
    '    diabetes = any(c == "DM" and s <= MY_END for c, s, e in p["cond"])\n')
PATH = '''    if not ((ascvd and age >= 21) or (diabetes and age >= 40 and age <= 75)):
        return "NOT_ELIGIBLE"
'''
add("M3", "pathway_logic", "Diabetes age band applied to both pathways", PATH,
    '''    if not (ascvd or diabetes) or age < 40 or age > 75:
        return "NOT_ELIGIBLE"
''')
add("M3", "pathway_logic", "Diabetes branch evaluated first, so patients with both conditions lose the ASCVD pathway", PATH,
    '''    if diabetes:
        if age < 40 or age > 75:
            return "NOT_ELIGIBLE"
    elif not (ascvd and age >= 21):
        return "NOT_ELIGIBLE"
''')
add("M3", "pathway_logic", "Single adult age floor for both pathways; no upper limit for diabetes", PATH,
    '''    if age < 21 or not (ascvd or diabetes):
        return "NOT_ELIGIBLE"
''')
EXC3 = '''    if hospice(p) or active_in_year(p["cond"], "ESRD") or active_in_year(p["cond"], "PREG"):
        return "EXCLUDED"
    if active_in_year(p["med"], "STATIN"):
        return "MET"
'''
MET3 = '    if active_in_year(p["med"], "STATIN"):\n        return "MET"\n'
add("M3", "exclusion_order", "Numerator tested before exclusions, so treated patients are never excluded", EXC3,
    MET3 + '''    if hospice(p) or active_in_year(p["cond"], "ESRD") or active_in_year(p["cond"], "PREG"):
        return "EXCLUDED"
''')
add("M3", "swallowed_exclusion", "Pregnancy exclusion missing (list copied from the adherence measure)", EXC3,
    '''    if hospice(p) or active_in_year(p["cond"], "ESRD"):
        return "EXCLUDED"
''' + MET3)
add("M3", "swallowed_exclusion", "ESRD looked up in encounters instead of conditions, so it never matches", EXC3,
    '''    if hospice(p) or any(k == "ESRD" for s, e, k in p["enc"]) or active_in_year(p["cond"], "PREG"):
        return "EXCLUDED"
''' + MET3)
add("M3", "medication_status", "Only statins started in the year count; ongoing prescriptions missed", MET3,
    '    if any(c == "STATIN" and in_year(s) for c, s, e in p["med"]):\n        return "MET"\n')
add("M3", "medication_status", "Any past statin counts, even if stopped before the year", MET3,
    '    if any(c == "STATIN" and s <= MY_END for c, s, e in p["med"]):\n        return "MET"\n')
add("M3", "medication_status", "Statin must be active on 31 December", MET3,
    '    if any(c == "STATIN" and s <= MY_END and (e is None or e >= MY_END) for c, s, e in p["med"]):\n        return "MET"\n')
add("M3", "open_ended_record", "Statin records without an end date ignored", MET3,
    '    if any(c == "STATIN" and s <= MY_END and e is not None and e >= MY_START for c, s, e in p["med"]):\n        return "MET"\n')
add("M3", "period_anchor", "Prescriptions starting after the year count, since only the end date is compared", MET3,
    '    if any(c == "STATIN" and (e is None or e >= MY_START) for c, s, e in p["med"]):\n        return "MET"\n')
add("M3", "result_selection", "Only the most recently started statin record is examined", MET3,
    '''    statins = sorted((r for r in p["med"] if r[0] == "STATIN"), key=lambda r: r[1])
    if active_in_year(statins[-1:], "STATIN"):
        return "MET"
''')

# =============================================================== M4
add("M4", "age_anchor", "Age taken on the first day of the measurement year",
    head("m4"), 'def m4(p):\n    age = age_on(p["birth"], MY_START)\n')
add("M4", "outdated_specification", "Older age band 50-75 still in place", '    if age < 46 or age > 75:\n', '    if age < 50 or age > 75:\n')
VIS4 = '''    if outpatient_days(p) < 1:
        return "NOT_ELIGIBLE"
    if hospice(p) or any(c == "CRC"'''
add("M4", "category_mixup", "Any encounter class satisfies the visit requirement", VIS4,
    '''    if not any(in_year(s) for s, e, k in p["enc"]):
        return "NOT_ELIGIBLE"
    if hospice(p) or any(c == "CRC"''')
add("M4", "period_anchor", "Visit requirement checked without a year limit", VIS4,
    '''    if not any(k == "outpatient" for s, e, k in p["enc"]):
        return "NOT_ELIGIBLE"
    if hospice(p) or any(c == "CRC"''')
EXC4 = '''    if hospice(p) or any(c == "CRC" and s <= MY_END for c, s, e in p["cond"]):
        return "EXCLUDED"
'''
add("M4", "condition_status", "Colorectal cancer excludes only while active, so past cancer is missed", EXC4,
    '    if hospice(p) or active_in_year(p["cond"], "CRC"):\n        return "EXCLUDED"\n')
add("M4", "period_anchor", "Colorectal cancer diagnosed during the year not excluded", EXC4,
    '    if hospice(p) or any(c == "CRC" and s < MY_START for c, s, e in p["cond"]):\n        return "EXCLUDED"\n')
add("M4", "period_anchor", "Colorectal cancer excluded only if diagnosed during the year", EXC4,
    '    if hospice(p) or any(c == "CRC" and in_year(s) for c, s, e in p["cond"]):\n        return "EXCLUDED"\n')
add("M4", "period_anchor", "Colorectal cancer diagnosed after the year also excludes", EXC4,
    '    if hospice(p) or any(c == "CRC" for c, s, e in p["cond"]):\n        return "EXCLUDED"\n')
SCOPE = '    scope = any(c == "COLONOSCOPY" and d >= day(2016, 1, 1) and d <= MY_END for c, d in p["proc"])\n'
FIT = '    fit = any(c == "FIT" and in_year(d) for c, d in p["proc"])\n'
add("M4", "lookback_arithmetic", "Ten-year lookback computed as 3650 days, ignoring leap days", SCOPE,
    '    scope = any(c == "COLONOSCOPY" and d > MY_END - 3650 and d <= MY_END for c, d in p["proc"])\n')
add("M4", "lookback_arithmetic", "Lookback computed by subtracting ten from the year, giving eleven calendar years", SCOPE,
    '    scope = any(c == "COLONOSCOPY" and 0 <= 2025 - date.fromordinal(d).year <= 10 for c, d in p["proc"])\n')
add("M4", "period_anchor", "Colonoscopy accepted only during the measurement year", SCOPE,
    '    scope = any(c == "COLONOSCOPY" and in_year(d) for c, d in p["proc"])\n')
add("M4", "period_anchor", "Colonoscopy dated after the year (for example, scheduled) counts", SCOPE,
    '    scope = any(c == "COLONOSCOPY" and d >= day(2016, 1, 1) for c, d in p["proc"])\n')
add("M4", "category_mixup", "Ten-year window applied to FIT as well as colonoscopy", FIT,
    '    fit = any(c == "FIT" and d >= day(2016, 1, 1) and d <= MY_END for c, d in p["proc"])\n')
add("M4", "period_anchor", "FIT accepted in the current or previous year", FIT,
    '    fit = any(c == "FIT" and d >= day(2024, 1, 1) and d <= MY_END for c, d in p["proc"])\n')
add("M4", "result_selection", "Only the most recent procedure is examined", SCOPE + FIT,
    '''    latest = sorted(p["proc"], key=lambda r: r[1])[-1:]
    scope = any(c == "COLONOSCOPY" and d >= day(2016, 1, 1) and d <= MY_END for c, d in latest)
    fit = any(c == "FIT" and in_year(d) for c, d in latest)
''')
add("M4", "missing_data", "Patients with no screening procedure on file dropped from the denominator", SCOPE,
    '    if not p["proc"]:\n        return "NOT_ELIGIBLE"\n' + SCOPE)
add("M4", "exclusion_order", "Exclusions applied only to unscreened patients", EXC4 + SCOPE + FIT + '''    if scope or fit:
        return "MET"
''', SCOPE + FIT + '    if scope or fit:\n        return "MET"\n' + EXC4)

# =============================================================== M5
LOOP5 = '''    for s, e in sorted((s, e) for s, e, k in p["enc"] if k == "inpatient"):
'''
add("M5", "unsorted_input", "Stays processed in file order, assuming sorted input", LOOP5,
    '    for s, e in [(s, e) for s, e, k in p["enc"] if k == "inpatient"]:\n')
add("M5", "unsorted_input", "Stays sorted by discharge instead of admission", LOOP5,
    '    for s, e in sorted(((s, e) for s, e, k in p["enc"] if k == "inpatient"), key=lambda r: r[1]):\n')
add("M5", "period_anchor", "Stays limited to those admitted in the year before merging, losing stays begun in 2024", LOOP5,
    '    for s, e in sorted((s, e) for s, e, k in p["enc"] if k == "inpatient" and in_year(s)):\n')
add("M5", "category_mixup", "Hospice stays treated as inpatient stays", LOOP5,
    '    for s, e in sorted((s, e) for s, e, k in p["enc"] if k != "outpatient"):\n')
MERGE = '        if merged and s <= merged[-1][1] + 1:\n            merged[-1][1] = max(merged[-1][1], e)\n'
add("M5", "transfer_merge", "Transfers merged only when they start on the discharge day", MERGE,
    '        if merged and s == merged[-1][1]:\n            merged[-1][1] = max(merged[-1][1], e)\n')
add("M5", "transfer_merge", "Merged stay takes the discharge of the last component, even when it is earlier", MERGE,
    '        if merged and s <= merged[-1][1] + 1:\n            merged[-1][1] = e\n')
add("M5", "transfer_merge", "Transfers not merged; only exact duplicates removed", MERGE,
    '        if merged and [s, e] == merged[-1]:\n            continue\n')
add("M5", "transfer_merge", "Two-night gap allowed between merged stays", MERGE,
    '        if merged and s - merged[-1][1] <= 2:\n            merged[-1][1] = max(merged[-1][1], e)\n')
WIN5 = '        if e < MY_START or e > day(2025, 12, 1):\n'
add("M5", "index_anchor", "Index window applied to admission day instead of discharge day", WIN5,
    '        if s < MY_START or s > day(2025, 12, 1):\n')
add("M5", "follow_up", "Index stays accepted to year end without 30 days of follow-up", WIN5, '        if not in_year(e):\n')
AGE5 = '        if age_on(p["birth"], s) < 18:\n'
add("M5", "age_anchor", "Age taken at discharge", AGE5, '        if age_on(p["birth"], e) < 18:\n')
add("M5", "age_anchor", "Age taken at the end of the year", AGE5, '        if age_on(p["birth"], MY_END) < 18:\n')
DEATH5 = '        if p["death"] is not None and p["death"] <= e:\n            continue\n'
add("M5", "ignored_death", "In-hospital deaths kept as index stays", DEATH5, '')
add("M5", "ignored_death", "Death on the discharge day treated as discharged alive", DEATH5,
    '        if p["death"] is not None and s <= p["death"] and p["death"] < e:\n            continue\n')
add("M5", "ignored_death", "Deaths within 30 days after discharge also remove the index stay", DEATH5,
    '        if p["death"] is not None and p["death"] <= e + 30:\n            continue\n')
READ = '''        if i + 1 < len(merged) and merged[i + 1][0] <= e + 30:
            readmitted = readmitted + 1
'''
add("M5", "index_anchor", "Thirty days counted from admission instead of discharge", READ,
    '''        if i + 1 < len(merged) and merged[i + 1][0] <= s + 30:
            readmitted = readmitted + 1
''')
add("M5", "double_count", "Every later stay within 30 days counted, not just the first", READ,
    '''        for later in merged[i + 1:]:
            if later[0] <= e + 30:
                readmitted = readmitted + 1
''')
add("M5", "transfer_merge", "Readmission looked up in raw encounters, so transfers count as readmissions", READ,
    '''        if any(k == "inpatient" and s < a and a <= e + 30 for a, b, k in p["enc"]):
            readmitted = readmitted + 1
''')
add("M5", "category_mixup", "Any encounter after discharge, including clinic visits, counts as a readmission", READ,
    '''        if any(e < a and a <= e + 30 for a, b, k in p["enc"]):
            readmitted = readmitted + 1
''')
add("M5", "follow_up", "Readmission counted only if it also ends within 30 days", READ,
    '''        if i + 1 < len(merged) and merged[i + 1][1] <= e + 30:
            readmitted = readmitted + 1
''')
add("M5", "index_chain", "A readmission is not allowed to be an index stay itself", '        index = index + 1\n' + READ,
    '''        if i > 0 and s <= merged[i - 1][1] + 30:
            continue
        index = index + 1
''' + READ)

# =============================================================== M6
add("M6", "age_anchor", "Age taken on the first day of the measurement year",
    'def m6(p):\n    if age_on(p["birth"], MY_END) < 18:\n', 'def m6(p):\n    if age_on(p["birth"], MY_START) < 18:\n')
START6 = '    starts = [s for c, s, e in p["med"] if c == "STATIN" and in_year(s)]\n'
add("M6", "period_anchor", "Patients with only prescriptions from before the year admitted; period begins at 1 January for them", START6,
    '    starts = [max(s, MY_START) for c, s, e in p["med"] if c == "STATIN" and s <= MY_END and (e is None or e >= MY_START)]\n')
FIRST6 = '    first = min(starts)\n'
add("M6", "period_anchor", "Treatment period always starts on 1 January", FIRST6, '    first = MY_START\n')
add("M6", "unsorted_input", "First record in file order used as the earliest start", FIRST6, '    first = starts[0]\n')
DEATH6 = '''    if p["death"] is not None and p["death"] < end:
        end = p["death"]
'''
add("M6", "ignored_death", "Treatment period not shortened at death", DEATH6, '')
add("M6", "period_anchor", "Treatment period ends when the last supply runs out, hiding late discontinuation", DEATH6,
    DEATH6 + '''    ends = [MY_END if e is None else e for c, s, e in p["med"] if c == "STATIN" and s <= end]
    end = min(end, max(ends, default=end))
''')
add("M6", "off_by_one", "Period length is a plain date difference, so the first day is lost", '    length = end - first + 1\n', '    length = end - first\n')
LEN6 = '''    if length < 91:
        return "NOT_ELIGIBLE"
'''
EXC6 = '''    if hospice(p) or active_in_year(p["cond"], "ESRD"):
        return "EXCLUDED"
'''
add("M6", "eligibility_rule", "Minimum 91-day treatment period not implemented; only empty periods rejected", LEN6,
    '    if length <= 0:\n        return "NOT_ELIGIBLE"\n')
add("M6", "exclusion_order", "Exclusions checked before the treatment-period requirement", LEN6 + EXC6, EXC6 + LEN6)
add("M6", "category_mixup", "Pregnancy exclusion copied from the statin therapy measure", EXC6,
    '''    if hospice(p) or active_in_year(p["cond"], "ESRD") or active_in_year(p["cond"], "PREG"):
        return "EXCLUDED"
''')
add("M6", "exclusion_period", "ESRD counted only if it began during the year", EXC6,
    '''    if hospice(p) or any(c == "ESRD" and in_year(s) for c, s, e in p["cond"]):
        return "EXCLUDED"
''')
COV6 = '''    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN":
            stop = end if e is None else min(e, end)
            covered.update(range(max(s, first), stop + 1))
'''
add("M6", "double_count", "Days of supply summed, so overlapping prescriptions are counted twice", COV6,
    '''    covered = []
    for c, s, e in p["med"]:
        if c == "STATIN":
            stop = end if e is None else min(e, end)
            covered.extend(range(max(s, first), stop + 1))
''')
add("M6", "category_mixup", "Drug category not filtered when building coverage", COV6,
    '''    covered = set()
    for c, s, e in p["med"]:
        stop = end if e is None else min(e, end)
        covered.update(range(max(s, first), stop + 1))
''')
add("M6", "open_ended_record", "Prescriptions without an end date skipped when building coverage", COV6,
    '''    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN" and e is not None:
            covered.update(range(max(s, first), min(e, end) + 1))
''')
add("M6", "open_ended_record", "Prescriptions without an end date assumed to last 30 days", COV6,
    '''    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN":
            stop = min(s + 29 if e is None else e, end)
            covered.update(range(max(s, first), stop + 1))
''')
add("M6", "period_anchor", "Coverage from prescriptions started before the year ignored", COV6,
    '''    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN" and in_year(s):
            stop = end if e is None else min(e, end)
            covered.update(range(s, stop + 1))
''')
add("M6", "period_anchor", "Covered days not clipped to the end of the treatment period", COV6,
    '''    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN":
            stop = end if e is None else e
            covered.update(range(max(s, first), stop + 1))
''')
add("M6", "period_anchor", "Covered days before the first in-year start added to the numerator", COV6,
    '''    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN":
            stop = end if e is None else min(e, end)
            covered.update(range(max(s, MY_START), stop + 1))
''')
add("M6", "off_by_one", "Last day of each prescription not counted as covered", COV6,
    '''    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN":
            stop = end + 1 if e is None else min(e, end)
            covered.update(range(max(s, first), stop))
''')
add("M6", "rounding", "Proportion rounded to a whole percentage before comparison", '    if len(covered) / length >= 0.80:\n',
    '    if round(100 * len(covered) / length) >= 80:\n')


if __name__ == "__main__":
    import collections
    import sys
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(HERE.parent / "06_Validation"))
    from known_answers import CASES
    assert len({f["id"] for f in FAULTS}) == len(FAULTS)
    exposed = {}
    for f in FAULTS:
        assert SOURCE.count(f["old"]) == 1 and f["new"] != f["old"], f["id"]
        faulty = build(f)
        for m, _, p, _, _ in CASES:          # every measure runs on every patient
            for g in faulty.values():
                g(p)
        exposed[f["id"]] = any(faulty[f["measure"]](p) != x for m, _, p, x, _ in CASES if m == f["measure"])
    print(len(FAULTS), "faults, all apply once, compile and run;",
          dict(collections.Counter(f["measure"] for f in FAULTS)))
    print("not exposed by the known answers (kept):", [k for k, v in exposed.items() if not v])
