# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Diabetologist | Few participants have type 1 diabetes | Major | **Unresolved.** Stated in the abstract, limitations and conclusion. D1NAMO alone: −1.47 (−2.12 to −0.80), n=8 |
| 2 | Statistician | The scoring rule for silence decides the result | Major | Agreed and made explicit. Rule fixed in the protocol; ranking without it and break-even charge reported |
| 3 | Clinician | About 0.5 mg/dL is not clinically important | Major | Agreed; stated in results, discussion and abstract. The point is availability, not accuracy |
| 4 | Editor | Was the protocol really first? | Major | **Cannot be shown independently.** Not in git before the results; stated in Methods, limitations and checklist |
| 5 | Methods | With a 60-minute window, error must recover by 55 minutes | Moderate | Stated in Methods. Windows of 30 and 120 minutes tested in ridge; interpolation recovered in 5 minutes in both |
| 6 | Methods | Waiting for a full window is a straw man | Moderate | Holding back 0 to 11 forecasts was tested *post hoc*: holding back one changed little, more was worse |
| 7 | Data scientist | One data set dominates | Moderate | Equal weighting: −0.97 (−1.15 to −0.78); smallest in Hall, −0.28 |
| 8 | Engineer | Many systems fill in missed readings later | Moderate | Stated in Methods; the study concerns readings that are truly lost |
| 9 | Sceptic | Simulated gaps are cleaner than real ones | Major | 105 real gaps examined; same direction, wide interval, higher errors. Stated |
| 10 | Data scientist | Larger models could differ | Moderate | Not tested; stated |
| 11 | Sceptic | Developers saw training results first | Moderate | Stated in Methods and protocol |

**Recommendation:** suitable for author review as a short methods paper. Replication in a type 1 diabetes data set would strengthen it more than any further analysis here.
