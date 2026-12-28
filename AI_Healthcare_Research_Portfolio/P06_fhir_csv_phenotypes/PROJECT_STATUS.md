# Status: RETIRED at Gate 1 (2026-12-28)
Stopped before a protocol. No definitive analysis was run, no manuscript exists, and nothing was committed.

**Why.** The main question has been answered on real records (Patterson 2026). In Synthea, every difference found came from three known or plainly visible exporter behaviours: rounding in CSV, nursing-facility stays labelled inpatient in FHIR, and no drug end date in FHIR. See `NOVELTY_ASSESSMENT.md`.

**Primary outcome in the feasibility run.** No patient was classified differently by the naive readings, for either screen, at either date. Very few patients were eligible, so this does not show that the formats are equivalent.

**Ideas offered to P07 (optional; P07 has not been changed).**
1. Agreement between two implementations can hide a shared error. Here both naive readings missed 17 of 26 metformin users, because both used current status for a past date.
2. Current status used for a past date is a realistic fault class for medicines. P07 already includes diagnosis-status faults.

**What would justify reopening.** Real records held in both formats. MIMIC-IV has an openly accessible demonstration set in FHIR, to be compared with the matching tables. It is small and was converted by one team, so the same weakness may apply. Its suitability was not tested.

| Check | State |
|---|---|
| Event-level counts behind each cause | Reproduced by separately written code (`06_Validation/independent_check.py`) |
| Eligibility function | 16 of 16 known-answer cases passed |
| Compound screen totals | Not independently recomputed |
| Seeded faults | Not run |
| Verification by a person | None; all work was done by an AI agent |

**To reproduce.** Build Synthea as in P07 `04_Code/00_synthea.sh`, then `04_Code/00_generate.sh JAR DIR`, `04_Code/feasibility.py DIR 05_Results/feasibility.json`, `06_Validation/independent_check.py DIR 05_Results/independent.json` and `06_Validation/known_answers.py 05_Results/known.json`. About 5 minutes to generate and 2 GB of disk. Generated records were deleted.
