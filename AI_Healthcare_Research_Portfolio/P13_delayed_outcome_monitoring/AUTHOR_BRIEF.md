# Plain-language brief

1. **Question.** How long can a failing risk model go unnoticed when outcomes arrive late, and what upsets each way of coping?
2. **Why it matters.** Hospitals judge a model by its outcomes. A readmission is known the day it happens; "no readmission" takes 30 days.
3. **What was known.** Using partial follow-up beats waiting. Unfinished labels can look like drift.
4. **What is new.** We changed hospital operations, not the model, and watched which monitors gave false alarms.
5. **Data.** Real patients and predictions from two public datasets (69,973 readmission, 8,000 intensive care). All timing was simulated.
6. **Analyses.** Four ways of handling labels, two chart types, 10% yearly false alarms for each, then deterioration or an operational change.
7. **Why these.** Monitors can only be compared fairly at the same false-alarm rate.
8. **Findings.** Waiting took 68.0 days and adjusting 49.4. More patients did not shorten the wait for labels. Slower labels made the waiting chart raise a false alarm every time. A chart that learned the delay still failed (41.3%), because it learned too late. A 75-day window held up but took 99.2 days.
9. **Main limitations.** Delays were assumed. No hospital's real label dates were used.
10. **What could invalidate it.** Real delays shaped differently, gradual changes, or a better learning method.
11. **Independently reproduced.** Charts and main results by separate code from the same AI; one setting by a complete second simulation. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** First Journal of Biomedical Informatics; then JAMIA or Artificial Intelligence in Medicine; BMC Medical Informatics and Decision Making if a fee is acceptable. See PUBLICATION_STRATEGY.md.
14. **Fees.** The first three appear to offer a subscription route without a charge; for two of them this is not confirmed. BMC Medical Informatics and Decision Making is fully open access and charges.
15. **Expect these objections.** "Updating beating waiting is old news." We agree and say so. "The timing is invented." True; the mechanisms are the contribution. "Just use a longer window, or learn the delay." We tested both. Answers are in `12_Peer_Review/internal_review.md`.
