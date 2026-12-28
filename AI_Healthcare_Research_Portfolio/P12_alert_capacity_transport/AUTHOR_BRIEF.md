# Plain-language brief

1. **Question.** If a hospital switches on a sepsis alert tuned elsewhere, will it create the agreed amount of work and still warn in time?
2. **Why it matters.** Too many alerts are ignored; too few miss patients.
3. **What was known.** Sepsis models lose accuracy in new hospitals, and alert volumes vary.
4. **What is new.** We moved the whole alert policy, not only the model, and separated which part must be reset.
5. **Data.** 40,336 public intensive care records from two US hospital systems.
6. **Analyses.** Tuned to 20 alerts per 100 patient-days in one hospital, tested in the other, both ways. Then a simulated team reviewing one patient an hour.
7. **Why these.** Staff time is limited, so detection only counts if someone can look.
8. **Findings.** The workload went from 20 to 12 one way and 59 the other. Within the budget, timely detection was 39% unchanged against 43% re-tuned (A to B), and 23% against 37% (B to A). Resetting the threshold was enough. The order of review made little difference unless the queue was flooded.
9. **Main limitations.** Two hospitals, historical data, simulated reviewers, no outcomes of care.
10. **What could invalidate it.** If "timely" were defined differently the best cooldown changes; the need to reset the threshold did not.
11. **Independently reproduced.** Alert counts and detection, and the queue, by second programs from the same AI system. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** Suggested order: JAMIA; Applied Clinical Informatics; Critical Care Explorations. Fit, limits and fees were not checked.
14. **Fees.** Not verified. Check each journal's site.
15. **Expect these objections.** "Only two hospitals." "Your metric rewards many alerts." "Cooldown equals your window." Answers are in `12_Peer_Review/internal_review.md`.
