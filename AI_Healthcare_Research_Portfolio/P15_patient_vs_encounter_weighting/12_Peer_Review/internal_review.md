# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Methods | The theory is known and Coley 2021 already found no gain | Major | Agreed and cited. The addition is the patient-level outcome at a fixed budget and the comparison with flagging policy |
| 2 | Data scientist | The one-flag gain rests on an undocumented order | Major | **Not resolved.** Shuffling removes the gain; stated in abstract, Results and Discussion |
| 3 | Statistician | Intervals ignore refitting | Major | Post hoc refitting gives −0.7 to 0.5 points, still inside the margin |
| 4 | Statistician | The margin is arbitrary | Moderate | Set before results, with its meaning in patients; author must agree |
| 5 | Clinician | One flag for ever is unrealistic | Major | Agreed; no dates, so no time-limited rule could be tested. Limits of two and three flags shown |
| 6 | Clinician | Frequent attenders are those who need help most | Major | The loss in this group is reported as a cost, and no policy is recommended |
| 7 | Statistician | 1/n uses later encounters | Moderate | Only in training weights, never in scoring; its effect on calibration is reported |
| 8 | Data scientist | The random-intercept model ignores a patient's earlier outcomes | Moderate | True. Updating the patient effect from earlier encounters would need trustworthy dates. Prior-year counts carry part of this |
| 9 | Methods | S2 was tuned until weighting helped | Moderate | Disclosed in protocol and Methods; it is a control showing that a benefit can be detected |
| 10 | Statistician | "Readmitted patients count once" did beat the reference | Moderate | Reported; exploratory, lowers AUROC and calibration, and adds nothing under one flag |
| 11 | Editor | Many comparisons | Moderate | One primary contrast; the rest labelled secondary, exploratory or post hoc |
| 12 | Ethics | No analysis by race or sex | Moderate | **Not done.** Outside the protocol; should be considered before any use |

**Recommendation:** a sound but modest paper. Repeating the policy analysis in dated records (for example MIMIC-IV, which needs credentialed access) would strengthen it most.
