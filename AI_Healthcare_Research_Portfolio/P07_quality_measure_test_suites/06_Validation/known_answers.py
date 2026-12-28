"""Hand-worked known-answer cases. Expected values were reasoned from SPECIFICATION.md.

CASES: list of (measure, name, patient, expected, reasoning).
"""
from datetime import date

NE, EX, NM, OK = "NOT_ELIGIBLE", "EXCLUDED", "NOT_MET", "MET"


def D(m, d, y=2025):
    return date(y, m, d).toordinal()


def P(birth, death=None, enc=(), cond=(), obs=(), med=(), proc=()):
    return dict(birth=birth, death=death, enc=list(enc), cond=list(cond),
                obs=list(obs), med=list(med), proc=list(proc))


def op(m, d, y=2025):
    return (D(m, d, y), D(m, d, y), "outpatient")


def ip(a, b):
    return (a, b, "inpatient")


HOSP = (D(8, 1), D(8, 20), "hospice")
B60, B50 = D(6, 15, 1965), D(6, 15, 1975)
CASES = []


def case(m, name, exp, why, **kw):
    kw.setdefault("birth", B60)
    CASES.append((m, name, P(**kw), exp, why))


# ---------------- M1
V2 = [op(2, 1), op(5, 1)]
DM = ("DM", D(1, 1, 2015), None)
case("M1", "no_test", OK, "no HbA1c in MY counts as poor control", enc=V2, cond=[DM])
case("M1", "old_test_only", OK, "test on 31 Dec 2024 is outside MY", enc=V2, cond=[DM], obs=[("HBA1C", D(12, 31, 2024), 6.0)])
case("M1", "exactly_9", NM, "9.0 is not above 9.0", enc=V2, cond=[DM], obs=[("HBA1C", D(3, 1), 9.0)])
case("M1", "latest_wins_unordered", NM, "latest (Nov) is 7.0", enc=V2, cond=[DM], obs=[("HBA1C", D(11, 1), 7.0), ("HBA1C", D(3, 1), 11.0)])
case("M1", "same_day_highest", OK, "highest on last day is 9.4", enc=V2, cond=[DM], obs=[("HBA1C", D(11, 1), 9.4), ("HBA1C", D(11, 1), 8.0)])
case("M1", "two_visits_one_day", NE, "one distinct outpatient day", enc=[op(2, 1), op(2, 1)], cond=[DM])
case("M1", "hospice", EX, "hospice starts in MY", enc=V2 + [HOSP], cond=[DM])
case("M1", "hospice_but_one_visit", NE, "eligibility decided first", enc=[op(2, 1), HOSP], cond=[DM])
case("M1", "hospice_began_2024", OK, "hospice must start in MY", enc=V2 + [(D(12, 20, 2024), D(2, 1), "hospice")], cond=[DM])
case("M1", "dm_ended_jan1", OK, "active on 1 Jan 2025, end day included", enc=V2, cond=[("DM", D(1, 1, 2015), D(1, 1))])
case("M1", "dm_ended_2024", NE, "not active in MY", enc=V2, cond=[("DM", D(1, 1, 2015), D(12, 31, 2024))])
case("M1", "turns_18_dec31", OK, "18 on 31 Dec 2025", birth=D(12, 31, 2007), enc=V2, cond=[DM])
case("M1", "turns_76_dec31", NE, "76 on 31 Dec 2025", birth=D(12, 31, 1949), enc=V2, cond=[DM])

# ---------------- M2
V1 = [op(4, 1)]
HTN = ("HTN", D(1, 1, 2020), None)


def bp(day, s, d):
    return [("SBP", day, s), ("DBP", day, d)]


case("M2", "controlled", OK, "138/88", enc=V1, cond=[HTN], obs=bp(D(4, 1), 138, 88))
case("M2", "sbp_140", NM, "140 is not below 140", enc=V1, cond=[HTN], obs=bp(D(4, 1), 140, 80))
case("M2", "lowest_components", OK, "lowest SBP 130 and DBP 85 come from different readings", enc=V1, cond=[HTN], obs=bp(D(4, 1), 130, 95) + bp(D(4, 1), 150, 85))
case("M2", "no_bp", NM, "no qualifying day", enc=V1, cond=[HTN])
case("M2", "latest_incomplete", OK, "Sep has SBP only; Apr qualifies", enc=V1, cond=[HTN], obs=bp(D(4, 1), 120, 70) + [("SBP", D(9, 1), 170)])
case("M2", "discharge_day_ignored", OK, "10 Sep is a discharge day; fall back to Apr", enc=V1 + [ip(D(9, 5), D(9, 10))], cond=[HTN], obs=bp(D(4, 1), 120, 70) + bp(D(9, 10), 180, 100))
case("M2", "day_after_discharge", NM, "11 Sep qualifies and is high", enc=V1 + [ip(D(9, 5), D(9, 10))], cond=[HTN], obs=bp(D(4, 1), 120, 70) + bp(D(9, 11), 180, 100))
case("M2", "htn_jul1", NE, "started after 30 Jun", enc=V1, cond=[("HTN", D(7, 1), None)], obs=bp(D(4, 1), 120, 70))
case("M2", "htn_jun30", OK, "30 Jun is allowed", enc=V1, cond=[("HTN", D(6, 30), None)], obs=bp(D(4, 1), 120, 70))
case("M2", "htn_split_records", NE, "early record ended 2024, active record began Aug", enc=V1, cond=[("HTN", D(1, 1, 2020), D(6, 1, 2024)), ("HTN", D(8, 1), None)], obs=bp(D(4, 1), 120, 70))
case("M2", "preg", EX, "PREG active on 1 Jan", birth=D(3, 3, 1990), enc=V1, cond=[HTN, ("PREG", D(4, 10, 2024), D(1, 1))], obs=bp(D(4, 1), 120, 70))

# ---------------- M3
ASC = ("ASCVD", D(1, 1, 2010), D(1, 1, 2011))
ST = ("STATIN", D(3, 1), D(5, 1))
case("M3", "resolved_ascvd", OK, "ended ASCVD still counts; statin active", cond=[ASC], med=[ST])
case("M3", "no_statin", NM, "none active", cond=[ASC], med=[("STATIN", D(1, 1, 2020), D(12, 31, 2024))])
case("M3", "ongoing_statin", OK, "missing end is ongoing", cond=[ASC], med=[("STATIN", D(1, 1, 2020), None)])
case("M3", "dm_39", NE, "39 with DM only", birth=D(1, 1, 1986), cond=[DM], med=[ST])
case("M3", "dm_76", NE, "76 with DM only", birth=D(5, 5, 1949), cond=[DM], med=[ST])
case("M3", "ascvd_80", OK, "no upper age for ASCVD", birth=D(5, 5, 1945), cond=[ASC], med=[ST])
case("M3", "ascvd_20", NE, "20 on 31 Dec 2025", birth=D(1, 1, 2005), cond=[ASC], med=[ST])
case("M3", "ascvd_2026", NE, "starts after MY", cond=[("ASCVD", D(1, 1, 2026), None)], med=[ST])
case("M3", "esrd", EX, "ESRD active, before numerator", cond=[ASC, ("ESRD", D(12, 31), None)], med=[ST])
case("M3", "dm_resolved_2024", NE, "DM not active in MY", cond=[("DM", D(1, 1, 2010), D(12, 31, 2024))], med=[ST])

# ---------------- M4
case("M4", "colonoscopy_2016", OK, "1 Jan 2016 is inside", enc=V1, proc=[("COLONOSCOPY", D(1, 1, 2016))])
case("M4", "colonoscopy_2015", NM, "31 Dec 2015 is outside", enc=V1, proc=[("COLONOSCOPY", D(12, 31, 2015))])
case("M4", "fit_2024", NM, "FIT must be in MY", enc=V1, proc=[("FIT", D(12, 31, 2024))])
case("M4", "fit_dec31", OK, "31 Dec included", enc=V1, proc=[("FIT", D(12, 31))])
case("M4", "resolved_crc", EX, "any CRC started by 31 Dec 2025", enc=V1, cond=[("CRC", D(1, 1, 2001), D(1, 1, 2002))], proc=[("FIT", D(2, 2))])
case("M4", "crc_2026", OK, "CRC after MY does not exclude", enc=V1, cond=[("CRC", D(1, 1, 2026), None)], proc=[("FIT", D(2, 2))])
case("M4", "age_45", NE, "45 on 31 Dec", birth=D(1, 1, 1980), enc=V1, proc=[("FIT", D(2, 2))])
case("M4", "no_visit", NE, "only a 2024 visit", enc=[op(12, 31, 2024)], proc=[("FIT", D(2, 2))])
case("M4", "colonoscopy_2026", NM, "after MY", enc=V1, proc=[("COLONOSCOPY", D(1, 1, 2026))])

# ---------------- M5
case("M5", "none", (0, 0), "no stays")
case("M5", "readmit_30", (2, 1), "10 Mar to 9 Apr is 30 days; second stay is also an index", enc=[ip(D(4, 9), D(4, 12)), ip(D(3, 5), D(3, 10))])
case("M5", "readmit_31", (2, 0), "10 Mar to 10 Apr is 31 days", enc=[ip(D(3, 5), D(3, 10)), ip(D(4, 10), D(4, 12))])
case("M5", "transfer", (1, 0), "next-day start merges", enc=[ip(D(3, 5), D(3, 10)), ip(D(3, 11), D(3, 15))])
case("M5", "two_day_gap", (2, 1), "starts 2 days after discharge: separate", enc=[ip(D(3, 5), D(3, 10)), ip(D(3, 12), D(3, 15))])
case("M5", "nested_stay", (1, 0), "nested short stay; 21 Mar is 1 day after latest discharge 20 Mar", enc=[ip(D(3, 1), D(3, 20)), ip(D(3, 5), D(3, 7)), ip(D(3, 21), D(3, 25))])
case("M5", "died_on_discharge", (0, 0), "death on discharge day", death=D(3, 10), enc=[ip(D(3, 5), D(3, 10))])
case("M5", "died_next_day", (1, 0), "death after discharge", death=D(3, 11), enc=[ip(D(3, 5), D(3, 10))])
case("M5", "dec1_readmit_dec31", (1, 1), "1 Dec is index; readmitted 31 Dec; that stay ends in 2026", enc=[ip(D(11, 28), D(12, 1)), ip(D(12, 31), D(1, 3, 2026))])
case("M5", "dec2", (0, 0), "discharged after 1 Dec", enc=[ip(D(11, 28), D(12, 2))])
case("M5", "straddles_new_year", (1, 0), "admitted 2024, discharged 1 Jan 2025", enc=[ip(D(12, 20, 2024), D(1, 1))])
case("M5", "age_18_at_admission", (1, 1), "first stay admitted at 17 is not index; second is, third readmits", birth=D(3, 10, 2007), enc=[ip(D(3, 9), D(3, 12)), ip(D(3, 20), D(3, 22)), ip(D(4, 1), D(12, 20))])

# ---------------- M6
case("M6", "full", OK, "ongoing", med=[("STATIN", D(2, 1), None)])
case("M6", "exact_80", OK, "12 Mar-31 Dec = 20+30+31+30+31+31+30+31+30+31 = 295 days; 236 covered = 0.80", med=[("STATIN", D(3, 12), D(3, 12) + 235)])
case("M6", "just_under_80", NM, "235/295", med=[("STATIN", D(3, 12), D(3, 12) + 234)])
case("M6", "period_91", OK, "2 Oct-31 Dec = 30+30+31 = 91 days", med=[("STATIN", D(10, 2), None)])
case("M6", "period_90", NE, "3 Oct-31 Dec = 90 days", med=[("STATIN", D(10, 3), None)])
case("M6", "overlap_once", NM, "two identical 200-day supplies cover 200 of 365", med=[("STATIN", D(1, 1), D(1, 1) + 199), ("STATIN", D(1, 1), D(1, 1) + 199)])
case("M6", "prior_record_contributes", OK, "2024 record covers all; period starts at June fill", med=[("STATIN", D(6, 1, 2024), None), ("STATIN", D(6, 1), D(6, 10))])
case("M6", "prevalent_only", NE, "no record starts in MY", med=[("STATIN", D(6, 1, 2024), None)])
case("M6", "death_shortens", OK, "died 30 Jun: 1 Jan-30 Jun = 181 days, all covered", death=D(6, 30), med=[("STATIN", D(1, 1), D(6, 30))])
case("M6", "death_too_early", NE, "1 Jan-31 Mar = 90 days", death=D(3, 31), med=[("STATIN", D(1, 1), None)])
case("M6", "esrd", EX, "ESRD active", cond=[("ESRD", D(1, 1, 2020), D(1, 5))], med=[("STATIN", D(2, 1), None)])
case("M6", "preg_not_an_exclusion", OK, "M6 excludes only hospice and ESRD", birth=D(3, 3, 1990), cond=[("PREG", D(2, 1), D(10, 1))], med=[("STATIN", D(2, 1), None)])


if __name__ == "__main__":
    import collections
    from independent_measures import MEASURES
    bad = [(m, n, e, MEASURES[m](p)) for m, n, p, e, _ in CASES if MEASURES[m](p) != e]
    print(collections.Counter(c[0] for c in CASES), "failures:", bad)
    raise SystemExit(bool(bad))
