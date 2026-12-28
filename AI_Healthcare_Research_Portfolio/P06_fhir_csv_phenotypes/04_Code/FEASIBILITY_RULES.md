# Rules fixed before any FHIR or CSV record was compared
Seen beforehand: published papers, Synthea's issue tracker, and Synthea's exporter source code. The source shows which fields the exporters write differently, so the rules were not written blind to the likely causes. No patient-level result had been seen.

**Eligibility (type 2 diabetes trial screen) at an index date:** (1) age 18 to 75; (2) type 2 diabetes active (SNOMED 44054006); (3) latest HbA1c (LOINC 4548-4) in the 365 days to the index at least 7.0%; (4) metformin active (RxNorm 860975); (5) latest eGFR (LOINC 33914-3) in that year not below 45; (6) no inpatient stay in the previous 180 days; (7) at least one outpatient visit in the year.
A second, commoner screen checks sensitivity to the choice: age 18 to 75; hypertension active (59621000); latest systolic pressure (8480-6) in the year at least 140; no inpatient stay in 180 days.

**Naive reading (documented field meaning).**
| Item | CSV | FHIR R4 |
|---|---|---|
| Active diagnosis | START on or before index, STOP blank | onset on or before index, clinicalStatus active |
| Active drug | START on or before index, STOP blank | authoredOn on or before index, status active, medicationCodeableConcept |
| Date | first ten characters | first ten characters |
| Inpatient stay | ENCOUNTERCLASS = inpatient | class = IMP |
| Outpatient visit | wellness, ambulatory, outpatient, urgentcare | class = AMB |
| Result | VALUE | valueQuantity, including components |
Patients who died before the index are ineligible in both.

**Harmonised reading.** Instants converted to UTC dates; diagnosis and drug active if started by the index and not ended by it, wherever an end date exists; medicationReference resolved; SNF recognised in FHIR by encounter type or, failing that, CSV `snf` counted as inpatient; results rounded to one decimal in both.

**Runs.** 500 living patients, one seed, both exports from each run; server time zone UTC and America/New_York; index dates 2026-01-01 (export date) and 2025-01-01 (one year before the export).

**Attribution.** Starting from the two naive readings, turn on one harmonising step at a time, and start from the harmonised pair and turn one off.

**Stop rule.** If every disagreement traces to a line in Synthea's exporters or to an already published general pitfall, and seeded faults are "attributed" only because the matching correction was already in the list, do not proceed to a definitive study.
