# Plain-language brief

1. **Question.** If a hospital swaps the software that measures ECGs, does a prediction model built on those measurements still make the same decision for the same tracing?
2. **Why it matters.** Models are validated on average accuracy. A swap could leave the average unchanged and still alter results for individual patients.
3. **What was known.** ECG programs disagree slightly on intervals. Measuring predictors differently can harm a model's calibration.
4. **What is new.** We count changed decisions on identical recordings, and compare that with the changes you would get simply by refitting the model.
5. **Data.** 21,795 public ECGs from 18,868 patients (PTB-XL), measured by GE 12SL, Glasgow Uni-G and ECGDeli (PTB-XL+).
6. **Analyses.** Models for five diagnoses trained on one program and applied, frozen, to the other. Changed decisions, accuracy, calibration and five possible fixes.
7. **Why these.** The same recordings are used twice, so nothing but the software differs. The refit control shows how much change is ordinary model noise.
8. **Findings.** Accuracy barely moved (AUROC 0.927 to 0.923), yet 5.5% of decisions changed, against 3.2% from refitting. Usual fixes did not help much. Matching ECGDeli features by name alone changed half of all decisions.
9. **Main limitations.** One archive from 1989 to 1996. Diagnoses, not outcomes. The excess over refitting is modest, 2.3 points, or 2.0 under stricter definitions, which is at the smallest size we called meaningful.
10. **What could invalidate it.** If the leftover disagreement comes from mismatched definitions and not measurement, the message changes from "software matters" to "definitions matter".
11. **Independently reproduced.** Cohort, primary result, conventional criteria and the ECGDeli result, by a separate AI agent. No person has reproduced it.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md, above all the feature matching.
13. **Where to submit.** First choice JAMIA; then Computers in Biology and Medicine; then Journal of Electrocardiology. See PUBLICATION_STRATEGY.md.
14. **Fees.** JAMIA is hybrid, so the subscription route should carry no publication charge. The other two could not be confirmed.
15. **Expect these objections.** "Only 2 points." "Old ECGs." "Nobody uses this model." "Raw-waveform AI makes this moot." "PTB-XL labels are not independent of the software." Answers are in `12_Peer_Review/internal_review.md`.
