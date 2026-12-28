# Plain-language brief

1. **Question.** If you add computer-generated patients to a small dataset, how many real patients would have helped as much?
2. **Why it matters.** Synthetic patients are promoted as a cheap answer to small samples.
3. **What was known.** Results are mixed. Balancing classes distorts risks. The idea of an exchange rate exists for images.
4. **What is new.** The exchange rate for patient records, against properly tuned models, with a test of the scale itself.
5. **Data.** 12,000 intensive care patients and 69,973 patients with diabetes; both public.
6. **Analyses.** Forty random small training sets per dataset, several ways of adding records, one large untouched test set.
7. **Why these.** Tuning is the fair comparison, because synthetic records act partly as regularization.
8. **Findings.** At full weight, 2,500 synthetic patients did not dependably replace any of the real ones. At one tenth of the weight they were worth about 50 to 180 for every 500. Tuning gained more than synthetic data in untuned logistic models.
9. **Main limitations.** Two old datasets, simple generators, the low-weight result is secondary, one AI system did all the work.
10. **What could invalidate it.** A better generator, or failure of the low-weight gain in other data.
11. **Independently reproduced.** Primary numbers and the logistic comparisons, by a second program from the same AI system. Not by a person.
12. **You must verify.** The checklist, above all the fairness of the comparison with Liu and Huet-Dastarac.
13. **Where to submit.** Suggested order: JAMIA; Journal of Biomedical Informatics; Statistics in Medicine. The fit is our judgement.
14. **Fees.** JAMIA has an optional open-access charge, so the subscription route should cost nothing (official page read 2026-12-28 through a summarising tool). The other two are probably the same type, not confirmed. BMC Medical Research Methodology (up to USD 3,090) and JAMIA Open (up to USD 3,582) charge a fee and come last. Confirm on the day.
15. **Expect these objections.** "Only trees and a copula." "You found the winner among many arms." "Why AUROC?" Answers are in `12_Peer_Review/internal_review.md`.
