"""Independent implementation of SPECIFICATION.md v1.0, written from the text only.

Style: a set of days in 2025 is a Python integer used as a bitset (bit 0 = 1 Jan 2025).
"Active in MY", hospice, qualifying days and covered days are then set algebra.
M5 finds merged stays from a numpy running maximum of discharge days.
"""
from collections import defaultdict
from datetime import date

import numpy as np

Y0 = date(2025, 1, 1).toordinal()
Y1 = date(2025, 12, 31).toordinal()
N = Y1 - Y0 + 1
YEAR = (1 << N) - 1
FAR = date(9999, 12, 31).toordinal()


def span(a, b):
    """Bitset of the days a..b that fall in MY (b None = ongoing)."""
    lo = max(a - Y0, 0)
    hi = N - 1 if b is None else min(b - Y0, N - 1)
    return ((1 << (hi - lo + 1)) - 1) << lo if hi >= lo else 0


def union(masks):
    out = 0
    for m in masks:
        out |= m
    return out


def active(records, *cats):
    return union(span(a, b) for c, a, b in records if c in cats)


def starts(p, cls):
    return union(span(a, a) for a, _, c in p["enc"] if c == cls)


def age(birth, day):
    """Largest k such that the k-th birthday is on or before `day`."""
    b, d = date.fromordinal(birth), date.fromordinal(day)
    k = d.year - b.year
    leapling = (b.month, b.day) == (2, 29)
    leap = d.year % 4 == 0 and (d.year % 100 != 0 or d.year % 400 == 0)
    bday = date(d.year, 3, 1) if leapling and not leap else date(d.year, b.month, b.day)
    return k if d >= bday else k - 1


def label(eligible, excluded, met):
    """Precedence: eligibility, exclusion, numerator (met is evaluated lazily)."""
    return ("NOT_ELIGIBLE" if not eligible else "EXCLUDED" if excluded
            else "MET" if met() else "NOT_MET")


def by_day(p, cat):
    out = defaultdict(list)
    for c, d, v in p["obs"]:
        if c == cat and Y0 <= d <= Y1 and v is not None:
            out[d - Y0].append(v)
    return out


def m1(p):
    a1c = by_day(p, "HBA1C")
    return label(
        age(p["birth"], Y1) in range(18, 76)
        and active(p["cond"], "DM") and starts(p, "outpatient").bit_count() >= 2,
        starts(p, "hospice"),
        lambda: not a1c or max(a1c[max(a1c)]) > 9.0)


def m2(p):
    def controlled():
        s, d = by_day(p, "SBP"), by_day(p, "DBP")
        in_hospital = union(span(a, b) for a, b, c in p["enc"] if c == "inpatient")
        days = {x for x in s.keys() & d.keys() if not in_hospital >> x & 1}
        return bool(days) and min(s[max(days)]) < 140 and min(d[max(days)]) < 90

    early_htn = [r for r in p["cond"] if r[1] <= date(2025, 6, 30).toordinal()]
    return label(
        age(p["birth"], Y1) in range(18, 86)
        and active(early_htn, "HTN") and starts(p, "outpatient"),
        starts(p, "hospice") | active(p["cond"], "ESRD", "PREG"),
        controlled)


def m3(p):
    a = age(p["birth"], Y1)
    ascvd = any(c == "ASCVD" and s <= Y1 for c, s, _ in p["cond"])
    return label(
        (a >= 21 and ascvd) or (a in range(40, 76) and active(p["cond"], "DM")),
        starts(p, "hospice") | active(p["cond"], "ESRD", "PREG"),
        lambda: active(p["med"], "STATIN"))


def m4(p):
    window = {"COLONOSCOPY": date(2016, 1, 1).toordinal(), "FIT": Y0}
    return label(
        age(p["birth"], Y1) in range(46, 76) and starts(p, "outpatient"),
        starts(p, "hospice") or any(c == "CRC" and s <= Y1 for c, s, _ in p["cond"]),
        lambda: any(window.get(c, FAR) <= d <= Y1 for c, d in p["proc"]))


def m5(p):
    stays = sorted((a, FAR if b is None else b) for a, b, c in p["enc"] if c == "inpatient")
    if not stays:
        return (0, 0)
    start, stop = np.array(stays, dtype=np.int64).T
    reach = np.maximum.accumulate(stop)
    first = np.concatenate(([True], start[1:] > reach[:-1] + 1))
    last = np.concatenate((first[1:], [True]))
    adm, dis = start[first], reach[last]
    gap = np.append(adm[1:], 10 * FAR) - dis
    adult = np.array([age(p["birth"], int(x)) >= 18 for x in adm])
    index = (dis >= Y0) & (dis <= date(2025, 12, 1).toordinal()) & adult
    if p["death"] is not None:
        index &= p["death"] > dis
    return (int(index.sum()), int((index & (gap <= 30)).sum()))


def m6(p):
    new = active([(c, a, a) for c, a, _ in p["med"]], "STATIN")
    begin = (new & -new).bit_length() - 1            # lowest set bit; -1 if none
    end = N - 1 if p["death"] is None else min(N - 1, p["death"] - Y0)
    length = end - begin + 1 if new else 0

    def adherent():
        period = span(Y0 + begin, Y0 + end)
        # exact integer form of covered / length >= 0.80
        return 5 * (active(p["med"], "STATIN") & period).bit_count() >= 4 * length

    return label(
        age(p["birth"], Y1) >= 18 and length >= 91,
        starts(p, "hospice") | active(p["cond"], "ESRD"),
        adherent)


MEASURES = {"M1": m1, "M2": m2, "M3": m3, "M4": m4, "M5": m5, "M6": m6}
