"""Reference implementation. The mutation engine edits this file's syntax tree; keep it plain."""
from datetime import date

def day(y, m, d):
    return date(y, m, d).toordinal()

MY_START = day(2025, 1, 1)
MY_END = day(2025, 12, 31)

def age_on(birth, when):
    b = date.fromordinal(birth)
    w = date.fromordinal(when)
    years = w.year - b.year
    if (w.month, w.day) < (b.month, b.day):
        years = years - 1
    return years

def in_year(d):
    return d >= MY_START and d <= MY_END

def active_in_year(records, category):
    return any(c == category and s <= MY_END and (e is None or e >= MY_START) for c, s, e in records)

def outpatient_days(p):
    return len(set(s for s, e, k in p["enc"] if k == "outpatient" and in_year(s)))

def hospice(p):
    return any(k == "hospice" and in_year(s) for s, e, k in p["enc"])

def m1(p):
    age = age_on(p["birth"], MY_END)
    if age < 18 or age > 75:
        return "NOT_ELIGIBLE"
    if not active_in_year(p["cond"], "DM"):
        return "NOT_ELIGIBLE"
    if outpatient_days(p) < 2:
        return "NOT_ELIGIBLE"
    if hospice(p):
        return "EXCLUDED"
    labs = [(d, v) for c, d, v in p["obs"] if c == "HBA1C" and in_year(d)]
    if not labs:
        return "MET"
    last = max(d for d, v in labs)
    value = max(v for d, v in labs if d == last)
    if value > 9.0:
        return "MET"
    return "NOT_MET"

def m2(p):
    age = age_on(p["birth"], MY_END)
    if age < 18 or age > 85:
        return "NOT_ELIGIBLE"
    early = [r for r in p["cond"] if r[1] <= day(2025, 6, 30)]
    if not active_in_year(early, "HTN"):
        return "NOT_ELIGIBLE"
    if outpatient_days(p) < 1:
        return "NOT_ELIGIBLE"
    if hospice(p) or active_in_year(p["cond"], "ESRD") or active_in_year(p["cond"], "PREG"):
        return "EXCLUDED"
    stays = [(s, e) for s, e, k in p["enc"] if k == "inpatient"]
    def usable(d):
        return in_year(d) and not any(s <= d and d <= e for s, e in stays)
    sys = [(d, v) for c, d, v in p["obs"] if c == "SBP" and usable(d)]
    dia = [(d, v) for c, d, v in p["obs"] if c == "DBP" and usable(d)]
    days = set(d for d, v in sys) & set(d for d, v in dia)
    if not days:
        return "NOT_MET"
    last = max(days)
    low_sys = min(v for d, v in sys if d == last)
    low_dia = min(v for d, v in dia if d == last)
    if low_sys < 140 and low_dia < 90:
        return "MET"
    return "NOT_MET"

def m3(p):
    age = age_on(p["birth"], MY_END)
    ascvd = any(c == "ASCVD" and s <= MY_END for c, s, e in p["cond"])
    diabetes = active_in_year(p["cond"], "DM")
    if not ((ascvd and age >= 21) or (diabetes and age >= 40 and age <= 75)):
        return "NOT_ELIGIBLE"
    if hospice(p) or active_in_year(p["cond"], "ESRD") or active_in_year(p["cond"], "PREG"):
        return "EXCLUDED"
    if active_in_year(p["med"], "STATIN"):
        return "MET"
    return "NOT_MET"

def m4(p):
    age = age_on(p["birth"], MY_END)
    if age < 46 or age > 75:
        return "NOT_ELIGIBLE"
    if outpatient_days(p) < 1:
        return "NOT_ELIGIBLE"
    if hospice(p) or any(c == "CRC" and s <= MY_END for c, s, e in p["cond"]):
        return "EXCLUDED"
    scope = any(c == "COLONOSCOPY" and d >= day(2016, 1, 1) and d <= MY_END for c, d in p["proc"])
    fit = any(c == "FIT" and in_year(d) for c, d in p["proc"])
    if scope or fit:
        return "MET"
    return "NOT_MET"

def m5(p):
    merged = []
    for s, e in sorted((s, e) for s, e, k in p["enc"] if k == "inpatient"):
        if merged and s <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    index = 0
    readmitted = 0
    for i, (s, e) in enumerate(merged):
        if e < MY_START or e > day(2025, 12, 1):
            continue
        if age_on(p["birth"], s) < 18:
            continue
        if p["death"] is not None and p["death"] <= e:
            continue
        index = index + 1
        if i + 1 < len(merged) and merged[i + 1][0] <= e + 30:
            readmitted = readmitted + 1
    return (index, readmitted)

def m6(p):
    if age_on(p["birth"], MY_END) < 18:
        return "NOT_ELIGIBLE"
    starts = [s for c, s, e in p["med"] if c == "STATIN" and in_year(s)]
    if not starts:
        return "NOT_ELIGIBLE"
    first = min(starts)
    end = MY_END
    if p["death"] is not None and p["death"] < end:
        end = p["death"]
    length = end - first + 1
    if length < 91:
        return "NOT_ELIGIBLE"
    if hospice(p) or active_in_year(p["cond"], "ESRD"):
        return "EXCLUDED"
    covered = set()
    for c, s, e in p["med"]:
        if c == "STATIN":
            stop = end if e is None else min(e, end)
            covered.update(range(max(s, first), stop + 1))
    if len(covered) / length >= 0.80:
        return "MET"
    return "NOT_MET"

MEASURES = {"M1": m1, "M2": m2, "M3": m3, "M4": m4, "M5": m5, "M6": m6}
