# Ambiguities in SPECIFICATION.md v1.0 and the reading taken
Written before the reference implementation was opened.

1. **Encounter with no end day.** Only conditions and medications are given an optional end. Reading: ongoing. In M5 such a stay absorbs all later stays and is never an index stay; in M2 it blocks all later days.
2. **End before start.** Undefined. Reading: the record has no active days. In M5 no special handling (such a stay is sorted and merged as given).
3. **Missing observation value.** Undefined. Reading: ignored, as if not recorded.
4. **Records after death.** No rule. Reading: used as given; death matters only in M5 and M6.
5. **Death before or during MY (M1-M4).** Not mentioned. Reading: no effect; age is still taken on 31 Dec 2025.
6. **M1 numerator direction.** `MET` means poor control (an inverse measure).
7. **M2 HTN.** The same single record must both start by 30 Jun and be active in MY ("an HTN record that ... and is ...").
8. **M2 inpatient stay.** Reading: individual inpatient encounters, not the merged stays defined in M5. A day between two adjoining stays cannot exist, so the readings give the same result. Stays starting before MY count.
9. **M2 lowest SBP and DBP.** Taken independently; they may come from different readings that day.
10. **M3 DM pathway age.** "age 40-75" is read as on 31 Dec 2025, though the date is not repeated.
11. **M5 "next merged stay".** May itself be a non-index stay, may start after death, and may end at any time.
12. **M5 "age on its admission day".** Admission day of the merged stay, i.e. the first component.
13. **M5 "alive after discharge".** Death exactly on the discharge day disqualifies; death during a stay does too.
14. **M6 death before the first MY statin start.** Period is empty (length <= 0), so `NOT_ELIGIBLE`.
15. **M6 start of period.** Records starting before MY contribute covered days but do not move the start of the period.
16. **M6 0.80 threshold.** Compared exactly (5 x covered >= 4 x days), without rounding.
17. **M6 PREG.** Not an exclusion, unlike M2 and M3.
18. **"Outpatient days"** use the start day only; an outpatient encounter that starts in 2024 and ends in 2025 does not count. Hospice likewise.
