# Master progress
Updated 2026-12-28 22:05 UTC. Regenerate with `python shared/build_master.py` after editing `shared/status.json`.

**Summary:** 12 AWAITING AUTHOR REVIEW; 4 BLOCKED; 3 RETIRED; 1 MERGED. No manuscript is submission-ready. Every drafted paper needs the author's own verification first.

| Project | Title | Status | Main result or reason | Next action |
|---|---|---|---|---|
| P01 | ECG measurement-algorithm substitution | AWAITING AUTHOR REVIEW | Replacing ECG measurement software left accuracy almost unchanged but changed 5.5% of decisions per diagnosis, against 3.2% from refitting | Author review |
| P02 | Signal-quality filtering and selection bias | AWAITING AUTHOR REVIEW | Main comparison inconclusive (-0.8 bpm, 95% CI -2.8 to 1.2). Filtering halved error per reading but removed active periods, lowering the session average by 5.8 bpm on average (lower in all 15 people); weighting by movement removed most of that | Author review |
| P03 | Counterfactual disagreement in glucose twins | RETIRED | Largely answered by Namazi and Shakeri, arXiv 2605.00645 (May 2026) | Revive only if limited to disagreement among equally accurate models |
| P04 | Historical memory in personal glucose models | BLOCKED | The main public glucose datasets hold about 2 to 10 days per patient, so 30-, 14- and 7-day histories cannot be compared | Find an open dataset with months of data per patient |
| P05 | Recovery after sensor interruption | AWAITING AUTHOR REVIEW | After a 60-minute sensor outage, interpolating once the sensor returned made 30-minute forecasts reliable again in 5 minutes; waiting for a full window was worse once missing forecasts were counted (difference 1.03 mg/dL-hours) | Author review |
| P06 | Phenotype discordance, FHIR vs CSV | RETIRED | Already answered on real records: Patterson 2026 (10.1093/jamia/ocag095) compared FHIR and OMOP for 29,512 people. In our trial of 568 synthetic patients no eligibility result changed, and every smaller difference came from three quirks of the export program | None. Reopen only with real records held in both formats |
| P07 | Test suites for quality-measure software | AWAITING AUTHOR REVIEW | Constructed patients found 97% of systematic and 92% of realistic faults; equal numbers of random patients 51% and 25% | Author review |
| P08 | Inference from enlarged synthetic datasets | AWAITING AUTHOR REVIEW | With 1,000 synthetic records per real person, ordinary 95% intervals held the truth 5% of the time; correcting for the real sample size restored 94%, unless the generator had lost the association (22%) | Author review |
| P09 | Real-data equivalent of synthetic examples | AWAITING AUTHOR REVIEW | Adding 2,500 synthetic patients to 500 real ones did not dependably replace real patients (two results no useful gain, two inconclusive); at one tenth of the weight they were worth about 50 to 180 real patients | Author review |
| P10 | Temporal fidelity of synthetic NHANES | AWAITING AUTHOR REVIEW | One synthetic copy added error of 1.27 (separate) or 1.22 (conditioned) survey standard errors to a real HbA1c change; generators given survey round as one column kept 71% of an imposed trend, separate ones all of it | Author review |
| P11 | Transportability of alert suppression | MERGED | Combined with P12: same data, model and simulator | See P12 |
| P12 | Capacity-constrained evaluation | AWAITING AUTHOR REVIEW | A sepsis alert tuned to 20 alerts per 100 patient-days gave 12 or 59 after moving between hospitals; resetting the threshold locally restored the workload but not the lost accuracy | Author review |
| P13 | Monitoring with delayed, incomplete outcomes | AWAITING AUTHOR REVIEW | Allowing for late outcomes found deterioration in 49 days against 68 for waiting; every label-based method gave false alarms under some change in reporting, and learning the delay did not fix it | Author review |
| P14 | Patient-level concentration of AI abstention | AWAITING AUTHOR REVIEW | 7.3% of patients with repeat ECGs were referred every time, against 3.2% expected by chance; capping referrals left more errors unseen | Author review |
| P15 | Patient- vs encounter-level readmission models | AWAITING AUTHOR REVIEW | Weighting patients equally in training did not find more readmitted patients (difference -0.1 points, 95% CI -0.4 to 0.2); allowing one flag per patient found 2.6 points more, but fewer flags were right | Author review |
| P16 | First-error localisation in medical calculations | BLOCKED | Needs paid or authorised access to several language models | Author to authorise a model budget; items and scoring can then be built |
| P17 | Answer leakage in AI tutoring | RETIRED | At least three 2026 papers already measure answer leakage by AI tutors | None |
| P18 | Gaming of automated reasoning assessment | BLOCKED | Needs language models and clinical cases checked by a clinician | Author to authorise a budget and write or check cases |
| P19 | Eligibility criteria to executable queries | BLOCKED | Needs paid or authorised access to several language models | Author to authorise a model budget; could reuse P07's test machinery |
| P20 | Reconstructing trial effects from the registry | AWAITING AUTHOR REVIEW | Fixed rules rebuilt a treatment effect for 57.5% of 6,929 trials; 72% matched the sponsor's estimate where one was comparable | Author review |

## Log
- 2026-12-28 00:20 to 00:40 UTC: all 20 questions screened; protocols for P01, P07, P08, P13 and P14 committed before their results
- 2026-12-28 to 01:25 UTC: P01, P07 and P14 completed to draft
- 2026-12-28 01:32 UTC: P07 extended with a post hoc test of logic coverage
- 2026-12-28 01:35 UTC: P04 blocked for lack of long recordings
- 2026-12-28 01:50 UTC: P20 completed to draft, human check pending
- 2026-12-28 02:40 UTC: P02 completed to draft; primary result inconclusive
- 2026-12-28 02:50 UTC: P13 completed to draft; post hoc remedy did not solve the main failure
- 2026-12-28 03:00 UTC: P12 completed to draft. Lapse: the protocols of P02, P05, P12 and P20 were committed only after some results existed; their order rests on file records, and each paper must say so
- 2026-12-28 03:12 UTC: P05 completed to draft; P15 started
- 2026-12-28 03:45 UTC: P08 completed to draft
- 2026-12-28 04:10 UTC: P15 completed to draft
- 2026-12-28 04:29 UTC: usage limit reached; agents stopped, resumed 16:49 UTC
- 2026-12-28 16:52 UTC: P09 completed to draft; P01, P05, P15 reran identically from a clean copy; P01 download script and P14 thread setting fixed; P06 and P10 assessments started
- 2026-12-28 17:03 UTC: P06 retired after novelty check and trial run
- 2026-12-28 20:15 UTC: clean single-command reruns of all first 11 drafts finished; no published number changed
- 2026-12-28 20:20 UTC: P10 completed to draft
- 2026-12-28 22:05 UTC: P10 reran identically from a clean copy; all 12 drafts now rerun with one command
