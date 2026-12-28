# P14 internal review (AI-generated, adversarial)

**Recommendation as first drafted: major revision.**

1. **"Uncertainty clusters in patients" is obvious.** The margin has a rank correlation of 0.78 between a patient's first two ECGs, so an excess was almost guaranteed. *Changed:* the paper says this is unsurprising and disclaims the metric as new; weight moved to case mix, error and policy.
2. **The random comparator mixes two things.** Repeat patients are referred less than others (16.5% v 21.0%), so the primary excess understates within-patient clustering. *Changed:* recording-count comparator explained in the Results. The protocol's "share explained" was awkward as a result; a post hoc version was added and labelled, and both are in the abstract.
3. **"Repeatedly" is oversold.** Always referred means twice for 140 of 155 patients, and 0 of 171 with >=4 ECGs. *Changed:* stated in the abstract, Results and Limitations.
4. **Error gradient is near-circular.** Uncertain cases are wrong more often by construction. *Changed:* comparison restricted to referred ECGs added to the text (6.5 points, CI includes zero). "Largely followed model error" softened.
5. **The cap policy was bound to lose.** Moving referrals from more to less uncertain ECGs raises error if uncertainty works at all. *Partly answered:* the size is informative (+1.75 points in repeat patients, +0.14 overall) but the direction is not a surprise. A softer penalty was not tested.
6. **Policy B is a weak form of patient awareness.** One coarse label and a logistic update. *Changed:* Discussion says comparison of tracings was not tested. The null must not be read as "history does not help".
7. **"Unexplained by case mix" depends on poor covariates.** The case-mix model has AUROC 0.73 and codes do not record borderline calls. *Changed:* limitation added; no claim of a patient-specific cause.
8. **Lower confidence limit is 3.2 against a 3-point margin**, and human-validated ECGs give 3.2 (1.9 to 4.6). *Changed:* stated in Limitations.
9. **One dataset, one era, no waveform model.** Not fixable here. External replication in a longitudinal archive (for example MIMIC-IV-ECG) is the most valuable next step and would probably be requested.
10. **Label dependence.** Earlier reports may shape later ones. Stated; cannot be tested.
11. **Literature search was short.** Most papers were read as abstracts. The closest one (Bilionis 2026) should be read in full by the author before submission.

**Remaining judgement:** sound and honest, modest novelty. Realistic targets are informatics journals (JAMIA Open, BMC Medical Informatics and Decision Making, PLOS Digital Health), not top-tier general titles, unless replicated externally.
