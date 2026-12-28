# Plain-language brief

1. **Question.** If someone releases a synthetic copy of a health survey done twice, does the change between the two rounds survive?
2. **Why it matters.** Surveys are repeated to see change. Synthetic copies are judged on how much they look like the data, not on whether change is kept.
3. **What was known.** Synthetic data can match single variables and still distort relationships. A model given a group label as one column among many can shrink the difference between groups. Ignoring survey weights biases results.
4. **What is new.** We found no study that compared the error added to a survey trend with the survey's own error, or that planted a known trend and measured what came through.
5. **Data.** NHANES 2013-2014 and 2017-2018, 5,101 and 4,635 adults, ten variables.
6. **Analyses.** Hundreds of synthetic copies from several generators, trained by cycle or on both cycles at once, with and without weights. Then known trends planted in the same records.
7. **Why these.** With real cycles nobody knows the true change. A planted trend gives a right answer.
8. **Findings.**
   - One synthetic copy added error of 1.27 (separate) and 1.22 (conditioned) times the survey's own standard error. We had expected less than 1.
   - Trees trained by cycle kept a planted 0.2-point trend (1.03 of it). Trees given cycle as a column kept 0.71.
   - Training only the HbA1c model by cycle repaired this.
   - Usual fidelity scores did not show the loss.
   - Ignoring weights doubled the real change.
9. **Main limitations.** One outcome, ten variables, default settings, a planted trend that is the unfavourable case, no privacy assessment.
10. **What could invalidate it.** A generator with better settings may lose nothing. The adversarial forest lost little.
11. **Reproduced separately.** The real change, its standard error, and the main transmission results, by a second program from the same AI system. Not by a person.
12. **You must verify.** See `AUTHOR_REVIEW_CHECKLIST.md`.
13. **Where to submit.** See `PUBLICATION_STRATEGY.md`.
14. **Expect these objections.** "Known shrinkage." "Artificial trend." "Only trees." Answers are in `12_Peer_Review/internal_review.md`.
