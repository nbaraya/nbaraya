# Plain-language brief

1. **Question.** Readmission models learn from admissions, and some patients have many. If every patient counted the same in training, would we find more different patients who come back?
2. **Why it matters.** Follow-up teams can reach only so many people.
3. **What was known.** Similar weighting did not help in suicide prediction. Nobody we found had counted distinct patients under a fixed number of flags.
4. **What is new.** We separated three things: weights in training, rules for repeat flags, and whether results are counted per admission or per patient.
5. **Data.** 84,545 public hospital encounters of 59,492 patients with diabetes, 1999 to 2008.
6. **Analyses.** Eight ways of training, flags for 10% of discharges, with and without a limit of one flag per patient. A shuffled-identity control and simulations.
7. **Why these.** They show whether an effect is real and when weighting could help.
8. **Findings.** Equal weighting: 20.3% of readmitted patients found against 20.4%; no important difference. One flag per patient: 23.0%, but fewer flags were right and frequent attenders lost out.
9. **Main limitations.** Old data, no dates, no test of whether flags help.
10. **What could invalidate it.** If encounter numbers are not in time order, the one-flag gain is not real; it vanished when we shuffled the order. The weighting result does not depend on order.
11. **Independently reproduced.** The main results, by a second program from the same AI system. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** Suggested order: Journal of Biomedical Informatics (ambitious); International Journal of Medical Informatics (realistic); Applied Clinical Informatics (fallback). BMC Medical Research Methodology also fits but charges every author.
14. **Fees.** Applied Clinical Informatics is hybrid, so open access and its fee are optional. The two Elsevier journals are not in the Directory of Open Access Journals, so a route without a fee probably exists, but this was not confirmed.
15. **Expect these objections.** "Known theory." "Old dataset." "Order is assumed." Answers are in `12_Peer_Review/internal_review.md`.
