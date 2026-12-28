# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Statistician | The failure and the correction are known | Major | Agreed. The paper says so in the introduction and discussion and claims three narrower points |
| 2 | Statistician | A main-effects model must miss interactions; a Chow-Liu tree must drop links. The failures are built in | Major | **Partly resolved.** Stated in the limitations: they show what can happen, not how often. The point is that the quality number did not reveal it |
| 3 | Sceptic | A panel with subgroup comparisons would have caught it | Major | Tested post hoc: it did, with mean coverage 97.6%, but one comparison stayed at 56.0% |
| 4 | Machine-learning reviewer | No deep or differentially private generator | Major | **Unresolved.** Stated. Computing limits; an obvious next study |
| 5 | Applied researcher | Nine categorized variables are unlike real records | Major | **Unresolved.** A numeric sensitivity analysis found one comparison at 79.3% even for the primary generator |
| 6 | Statistician | The label has no theory | Moderate | Stated in the methods; not recommended as a general solution |
| 7 | Statistician | The bootstrap failure is known behaviour under bias | Moderate | Agreed; reported because custodians may expect it to help. A bias-corrected version did no better (supplement S2) |
| 8 | Methods | Mean coverage hides failures and offsets high with low values | Major | Changed: counts below 90% and the minimum added to the text, Table 3 and Figure 2 |
| 9 | Methods | Small-sample interval problems are confused with synthesis | Moderate | Real-sample results added to the limitations and supplement S1 |
| 10 | Editor | An earlier Figure 3 showed squared error, hard to read | Minor | Replaced by effective sample size |
| 11 | Methods | Fewer repetitions than planned for one generator | Moderate | Disclosed in the methods, table notes and protocol; intervals shown |
| 12 | Privacy | Releasing d² or answering checks leaks information | Moderate | Stated; not evaluated |

**Recommendation:** suitable for a methods or informatics journal after the author's checks. Objections 4 and 5 are the likeliest reasons for rejection.
