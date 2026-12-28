# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Machine learning | No neural or pretrained generator | Major | **Unresolved.** Stated. Pretrained generators bring outside information, which is a different question |
| 2 | Statistician | The low-weight result was picked from many arms | Major | Planned arm, but secondary; repeated in 40 new draws and with a second generator. Same test patients, so new data are still needed |
| 3 | Clinical modeler | Two old public datasets | Major | Stated; conclusions limited to them |
| 4 | Statistician | Is the scale accurate? | Major | Tested with real patients: ratio 0.65 to 1.29; two of 16 intervals miss. Tuning on 2*n* patients does not remove the shortfall (Supplement S6). Reported in the text |
| 5 | Sceptic | The gain is just better regularization | Moderate | Estimates exceed the best single penalty for logistic regression (intervals overlap for readmission); shuffled outcomes show no gain. A model average does about as well or better in three of four cells, which the text says |
| 6 | Statistician | Draws are not independent | Moderate | Test patients resampled too; overlap in the ICU pool stated |
| 7 | Methods | AUROC hides calibration | Moderate | Log loss, slope and mean risk reported; same reading except boosted readmission models |
| 8 | Reviewer of the literature | Unfair to earlier studies | Moderate | Their selection procedure is described from their text; author must confirm |
| 9 | Sceptic | Protocol written after a pilot | Moderate | Stated in the manuscript and protocol, including an accidental timing run on test patients |

**Recommendation:** submit after the author's review; a third dataset would strengthen item 3 most.
