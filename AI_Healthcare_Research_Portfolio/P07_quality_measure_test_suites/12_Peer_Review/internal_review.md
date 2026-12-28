# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Software engineer | Boundary beats random: a textbook result | Major | The paper says so. The contribution is its size against the tool actually used in this field, and the rate-only result |
| 2 | Informatician | Six toy measures without value sets | Major | Stated as a limitation. Extending to certified measures in CQL is the natural next study |
| 3 | Sceptic | One AI wrote the specification, code, tests and faults | Major | A separate agent, unaware of the tests, wrote the realistic faults, and the gap was wider there. Human-written faults would be stronger evidence |
| 4 | Statistician | Faults are not a random sample | Moderate | Intervals are described as variation among faults of these kinds |
| 5 | Methods | "Verified" depends on finding a revealing patient, possibly favouring constructed patients | Moderate | Every verified fault was witnessed by another pool too; counting unwitnessed faults as missed gives 92% versus 48% |
| 6 | Synthea developer | Synthea was not built for this | Moderate | Stated in the discussion |
| 7 | Informatician | Certification tools already use designed patients | Major | **Partly resolved.** The introduction now describes Cypress, and a post hoc analysis tests its stated criterion: full condition coverage found 48% of realistic faults. The Cypress patients themselves were not tested |
| 8 | Editor | Is it clinically important? | Moderate | Framed around misclassified patients hidden by unchanged rates |

**Recommendation:** strongest of the portfolio's designs because the correct answer is known. Finish item 7 before submission.
