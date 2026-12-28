# Plain-language brief

1. **Question.** Are a few hand-designed test patients better than thousands of realistic synthetic ones at finding mistakes in quality-measure software?
2. **Why it matters.** Hospitals are judged on these measures. Mistakes in the code misclassify patients and can go unnoticed.
3. **What was known.** Electronic measures are often inaccurate. Testing at the limits is a standard idea in software engineering.
4. **What is new.** Nobody, as far as we found, had measured how many faults synthetic populations expose in this kind of software.
5. **Data.** 12,109 Synthea patients and 41 to 214 constructed patients per measure. No real patients.
6. **Analyses.** We planted 497 systematic and 110 realistic faults in six measures and counted how many each test set exposed.
7. **Why these.** When you plant the fault yourself, you know the right answer.
8. **Findings.** Constructed patients found 97% and 92%. The same number of random patients found 51% and 25%. All 12,109 random patients found 81% and 59%. Checking only the overall rate hid many more. Sets that exercised every condition in the code still missed half of the realistic faults.
9. **Main limitations.** The faults are artificial, the measures simplified, and one AI system designed most of the study.
10. **What could invalidate it.** If real-world faults are mainly in data mapping and code lists and not in logic, this kind of testing would miss them too.
11. **Independently reproduced.** Measure results by a second implementation; detection rates by separate code. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md, above all whether the realistic faults are realistic.
13. **Where to submit.** First JAMIA; then Applied Clinical Informatics; then International Journal of Medical Informatics or JAMIA Open. See PUBLICATION_STRATEGY.md.
14. **Fees.** JAMIA and Applied Clinical Informatics are hybrid, so the subscription route should carry no publication charge. JAMIA Open is fully open access and charges.
15. **Expect these objections.** "Obvious to software engineers." "Toy measures." "AI wrote both the tests and the faults." Answers are in `12_Peer_Review/internal_review.md`.
