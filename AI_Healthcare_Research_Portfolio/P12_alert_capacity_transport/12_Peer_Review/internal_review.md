# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Methods | Two hospitals cannot show how much workload usually shifts | Major | Agreed and stated. The claim is that it can shift, both ways |
| 2 | Statistician | A to B misses the preset 5-point margin | Major | Said in Results and Discussion. Five other divisions gave −5.7 to −12.3 points; the main split is not replaced |
| 3 | Statistician | The primary outcome rewards rules that alert constantly | Major | True, disclosed. A harsher penalty and a rule search limited to the budget were added post hoc; conclusions hold |
| 4 | Clinician | A 12 h cooldown wins because the window is 12 h | Major | Shown directly: 4 h wins with a 6 h window, 24 h when any earlier alert counts. The paper does not recommend a particular cooldown |
| 5 | Clinician | "Timely" alerts are mostly repeats | Major | Reported in Results with the stricter first-alert figures |
| 6 | Clinician | Alerts may follow recognition by staff | Major | **Not resolved.** The data have no order times. Stated as a limitation |
| 7 | Data scientist | The model learns time in the unit | Moderate | Repeated without any clock or measurement features; same direction |
| 8 | Data scientist | Recalibration would fix it | Moderate | Any monotone recalibration equals a threshold change; average risk was overestimated in both directions while workload moved in opposite ones |
| 9 | Operations | Constant staffing and equal review times | Moderate | Stated; half and double capacity in the supplement |
| 10 | Informatician | Stronger models exist | Moderate | The question is about policy transfer; logistic regression gave the same direction |
| 12 | Integrity | The protocol entered git after the first results | Moderate | True; disclosed in PROTOCOL.md. Only a self-written hash and time stamp support the order |
| 11 | Editor | Jin 2026 is close | Major | Compared in NOVELTY_ASSESSMENT.md; author must read it in full |

**Recommendation:** a sound, modest paper. Items 6 and 11 matter most before submission. A third hospital would strengthen it more than any further analysis.
