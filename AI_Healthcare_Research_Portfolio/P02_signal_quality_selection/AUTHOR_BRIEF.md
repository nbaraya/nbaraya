# Plain-language brief

1. **Question.** When poor-quality wrist heart-rate signals are thrown away, do the remaining data still describe the person's session?
2. **Why it matters.** Wearable studies report accuracy after discarding bad data. Averages and time above a threshold come from what is left.
3. **What was known.** Movement ruins the signal; filtering improves accuracy and reduces coverage.
4. **What is new.** The size of the shift in each person's average, separated from reading errors, using an ECG that kept recording throughout.
5. **Data.** Two open datasets: 15 people in daily activities, 8 exercising. Real people, de-identified.
6. **Analyses.** Kept the best half of 8-second windows and compared the session average with the full ECG and with random deletion.
7. **Why these.** Random deletion loses as much data without choosing which.
8. **Findings.** Error per reading halved (15.7 to 7.9 bpm). The session average was not clearly better than with random deletion (−0.8 bpm, 95% CI −2.8 to +1.2): this is the primary result and it is inconclusive. The kept windows came from calmer periods, with a true average −5.8 bpm from the session's, in the same direction in all 15 people. Weighting by movement removed most of that.
9. **Main limitations.** Very few people; simple algorithms; one dataset carries the finding; the exercise data were too noisy to say anything.
10. **What could invalidate it.** A flaw in the ECG reference during movement, or behaviour in patients that differs from these mostly young volunteers.
11. **Independently reproduced.** Main results by separate code from the same AI system. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** Suggestions, not checked against current journal rules: Physiological Measurement; JMIR mHealth and uHealth; Sensors. See PUBLICATION_STRATEGY.md if present.
14. **Fees.** Check on the day. Open-access journals charge; Physiological Measurement has offered a subscription route.
15. **Expect these objections.** "Fifteen people." "Obvious." "Your algorithm is poor." Answers are in `12_Peer_Review/internal_review.md`.
