# Plain-language brief

1. **Question.** When a glucose sensor drops out and comes back, how long are the app's predictions worse than usual, and should the app predict at once or wait?
2. **Why it matters.** Gaps are common. Waiting looks careful but leaves the person without a prediction.
3. **What was known.** Many papers rebuild missing glucose values. We found none that followed prediction error after the sensor returns or counted missing predictions as a loss.
4. **What is new.** That count, and the finding that it reverses the ranking.
5. **Data.** Four open data sets; 128 people for training, 161 others in the main analysis. Only 8 came from the type 1 diabetes data set.
6. **Analyses.** Readings were hidden, then returned. Each strategy was compared with the same model given the hidden readings.
7. **Why these.** Hiding real readings gives a true answer to compare with.
8. **Findings.** Drawing a straight line across the gap once the sensor returned cost 0.21 mg/dL·h of extra error over two hours; carrying the old value forward 0.86; waiting 1.24. With the straight line, predictions were nearly normal from the second new reading.
9. **Main limitations.** Small differences, few people with diabetes, no insulin or meal data, no clinical outcome.
10. **What could invalidate it.** A different view of what a missing prediction costs, or different behavior in type 1 diabetes. After real gaps, errors stayed somewhat above usual for two hours.
11. **Independently reproduced.** The main result, by a second program from the same AI system. Not by a person.
12. **You must verify.** The scoring rule, the closest paper, and the statement on protocol timing: it was **not** in version control before the results.
13. **Where to submit.** Suggested order: Journal of Diabetes Science and Technology; Diabetes Technology & Therapeutics; JMIR Diabetes. Scope and rules were not checked.
14. **Fees.** Not checked. Confirm on each journal's site.
15. **Expect these objections.** "The result is obvious." "These people do not have diabetes." "Half a milligram does not matter." Answers are in `12_Peer_Review/internal_review.md`.
