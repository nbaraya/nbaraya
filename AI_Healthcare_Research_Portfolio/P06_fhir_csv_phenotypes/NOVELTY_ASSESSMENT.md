# P06 novelty assessment (2026-12-28)
**Decision: do not proceed as a separate paper.**

## What is already known
| Work | What it leaves for P06 |
|---|---|
| Patterson 2026, JAMIA. Real FHIR and OMOP records for the same 29,512 All of Us participants. The type 2 diabetes phenotype found 3,208 in OMOP, 1,979 in FHIR and 1,179 in both. | Answers the main question on real data. It does not divide the disagreement by cause, and its FHIR phenotype was newly written, so data and definition differences are mixed. |
| Brandt 2020. One heart failure phenotype run on OMOP and FHIR versions of the same dataset gave identical cohorts. | Shows that agreement is attainable when both hold the same information. |
| Hripcsak 2018. Mapping diagnosis codes to another vocabulary changed some phenotype cohorts. | Covers the vocabulary component. |
| Anantharaman 2026. Differential testing of FHIR and DICOM software. | The method is not new to FHIR. It targets message handling, not eligibility. |
| `bhaskarcmu/fhir-agent` pull request 74 (October 2026, not peer reviewed). Compares CSV and FHIR from one Synthea run, person by person (20 adults), and requires an explanation for every difference. | Very close to the proposed design. Already reports missing drug stop dates and merged encounter classes. |
| Synthea issues 1697 (open) and 1703 (closed). | CSV rounding to one decimal, and a code-system column that changed with the export settings, are already reported. |

## Feasibility run
568 synthetic patients (500 living), Synthea commit 42693e9, both formats from the same run. Rules were fixed first (`04_Code/FEASIBILITY_RULES.md`), after reading the exporter source. Results: `05_Results/feasibility.json`.

| Finding | Patients classified differently | Cause |
|---|---|---|
| Both eligibility screens, naive reading, both index dates | 0 of 568 (exact 95% upper limit 0.65%) | Only 0 or 1 patient met the diabetes screen and 4 or 9 the hypertension screen, so this is weak evidence |
| HbA1c at least 7.0% | 3 at each date | CSV rounds 6.97, 6.98 and 6.99 to 7.0 |
| Recent inpatient stay | 1 (2026), 3 (2025) | FHIR export gives nursing-facility stays the inpatient class |
| Metformin active one year before the export, harmonised reading | 17 (26 users in CSV, 9 in FHIR) | FHIR export writes no drug end date |
| Diabetes screen one year before the export, harmonised reading | 2 (2 eligible in CSV, 0 in FHIR) | Same |
| Server in New York, not UTC | No change | 15,766 of 91,801 encounters (17%) fell on another calendar date if the time zone was ignored, but no patient's result changed |

Each difference traces to specific lines in Synthea's exporters. A larger run would give more precise percentages for the same three causes, and those percentages would depend on Synthea's disease modules.

## Is there a general contribution?
- **A reusable method that finds and attributes faults.** Attribution works by switching corrections on and off. It can name only causes already on the list, so scoring it on faults seeded from that list would be close to circular. This is a judgement; seeding was not run. P07 already tests fault detection with a sounder design.
- **Choices every FHIR user makes** (current status versus status on a past date, time zones, encounter class). These matter, but the advice follows from the standard, and Synthea cannot show how often they matter in hospital data.
- **Agreement is not correctness.** At the earlier date the naive readings agreed perfectly on metformin (9 users each) and both were wrong: the CSV dates show 26. This is the most useful observation, but a known limit of differential testing and not enough for a paper.

## Search limits
Web search, PubMed, Crossref and Synthea's issue tracker, 2026-12-28. Abstracts were read for Patterson and the Brandt papers; Patterson's full text and the web pages above were read through an automated summary. Hripcsak and Anantharaman were seen only as records and search summaries. No search of theses or conference posters.
