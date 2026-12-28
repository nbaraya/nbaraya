# Plain-language brief

1. **Question.** When an AI says "I'm not sure" and passes an ECG to a clinician, is it always the same patients?
2. **Why it matters.** A 20% referral rate sounds fair. It is less so if a few patients never get the automated service.
3. **What was known.** Referring uncertain cases improves accuracy on the rest. Groups can be affected unequally.
4. **What is new.** Following individual patients across repeat tests, and comparing with chance.
5. **Data.** 21,799 public ECGs; 2,111 patients with at least two.
6. **Analyses.** Refer the least certain 20%. Count patients referred every time. Compare with random referral, then allow for diagnosis and other recorded factors. Test three alternative rules.
7. **Why these.** Chance alone produces some repeat referral, so a raw count would mislead.
8. **Findings.** 7.3% were referred every time against 3.2% expected. Recorded case mix explained little. These patients had more model errors (37.5% against 2.5% in never-referred patients). A cap of one referral per patient left more errors unseen.
9. **Main limitations.** "Every time" mostly means twice. None of the 171 patients with four or more ECGs was always referred. One archive.
10. **What could invalidate it.** If label errors repeat within patients, some of the error link is an artefact. If a waveform model behaves differently, the size could change.
11. **Independently reproduced.** The primary result and most secondary ones by separate code from the same AI. Not by a person.
12. **You must verify.** See AUTHOR_REVIEW_CHECKLIST.md.
13. **Where to submit.** First JAMIA or Artificial Intelligence in Medicine; then International Journal of Medical Informatics; PLOS Digital Health or JAMIA Open if fees are acceptable. See PUBLICATION_STRATEGY.md.
14. **Fees.** JAMIA is hybrid. PLOS Digital Health and JAMIA Open are fully open access and charge.
15. **Expect these objections.** "Of course uncertainty is correlated within a patient." "Twice is not repeatedly." "Your cap was bound to fail." Answers are in `12_Peer_Review/internal_review.md`.
