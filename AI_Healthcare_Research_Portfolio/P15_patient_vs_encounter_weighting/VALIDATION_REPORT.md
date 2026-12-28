# Validation report
**Who checked.** The same AI system that did the study, with a separately written program. This is not verification by a second person, nor by a separate agent.

| Check | Result |
|---|---|
| Cohort rebuilt from the raw file with plain loops | 84,545 encounters, 59,492 patients, 7,515 readmitted patients: same |
| Patients found, recomputed from saved scores (2 models, 2 weights, 2 policies, 10 repeats) | Largest difference 0.000000 |
| Models refitted with a separate design matrix and solver, repeat 1 | Encounter 20.1%, equal 20.1% (study: 20.5%, 20.3%) |
| Same, repeat 2 | 20.1%, 20.1% (study: 20.5%, 20.2%) |
| Same, one-flag policy, repeat 1, encounter weights | 22.8% (study 23.2%) |
| Hand-made cases for policies and weights | All pass |
| Null: random scores | 12.5% found; theory 12.4% |
| Upper limit: near-perfect scores | 89.3% (repeated flags), 99.2% (one flag) |
| Broken on purpose: total number of encounters, which includes the future, used as the score | 14.0% and 24.7%: under one flag it beats every honest model, which shows why it must never be a predictor |
| Random-intercept model on simulated data, true standard deviation 1 | 0.95 |
| Identities shuffled, full refit | Equal minus encounter −0.05 points (−0.18 to 0.09) |

**Why the refit differs by up to 0.4 points.** The separate program grouped rare categories differently. The contrast between weights stayed near zero and the one-flag gain was of similar size.

**Shared pieces.** The check used the study's saved scores (for rescoring), its random seeds for the split, and its exclusion rule.

**Not checked independently:** bootstrap intervals (only tested against the plain counting code), gradient boosting fits, AUROC and calibration, post hoc analyses, figures. In simulation S1 the fitted patient standard deviation was 0.91 against a true 0.8; some bias is expected when the number of encounters depends on risk.
