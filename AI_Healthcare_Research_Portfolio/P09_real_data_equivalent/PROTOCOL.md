# P09 analysis protocol, v1.0 (2026-12-28T02:57Z)
Internal protocol, not publicly preregistered.

## Seen before writing
- Literature (01_Literature). Augmentation of tabular health data and imbalance correction are well studied. Converting a gain into "effective extra samples" by inverting a learning curve exists for image classification (Geiping et al., arXiv:2210.06441). The measure is therefore not new. What we did not find is its use for clinical tabular prediction with tuned baselines, controls and bounds.
- Table sizes and event rates, including those of the test sets (05_Results/flow.json).
- **Feasibility runs, results seen.** Four draws per dataset, with 15% of the *pool* serving as test patients. Seen in them: AUROC and log loss for nearly all cells below. For tuned models, sequential-tree data gave about the same or slightly lower AUROC than real data alone; the external generator and further real patients gave higher AUROC; permuted labels gave much lower AUROC; SMOTE with majority-vote categories was poor, especially for diabetes. For default (untuned) logistic regression at small n, augmentation seemed to help. The expected answer is therefore already known in outline, and this protocol is not blind to it.
- After those runs: n = 100 was dropped from the curve (one training fold had no events), a second SMOTE version was added so that a poor categorical rule would not decide the SMOTE result, and the analysis code was tried on three pool-only draws.
- **Test patients.** The very first timing run (ICU, one draw, older settings) by mistake computed predictions for the real test patients. No performance measure was calculated from them; the file was deleted unopened. Only its running time was seen. No other result has been computed for test patients.

## Question
How many additional real labelled patients would give the same predictive performance as adding a given number of synthetic patients, when the generator has seen only the n real patients available?

## Data
1. *Diabetes*: UCI 130-US hospitals; first encounter per patient; deaths and hospice discharges removed, because these patients cannot be, or are not meaningfully, readmitted; outcome readmission within 30 days. 20,000 random patients are the test set; the other 49,973 are the pool.
2. *ICU*: PhysioNet/CinC Challenge 2012; 34 predictors from the first 48 h; outcome in-hospital death. Set c (4,000) is the test set; sets a and b (8,000) are the pool.
Test patients are never used for fitting, imputation, tuning or choice of method.

## Design
A draw is one random order of the pool. Its first n patients are the real training set. 40 draws per dataset (fewer only if computing time runs out; the number is decided without looking at results).
- Learning curve, real patients only: n = 150, 200, 300, 500, 700, 1000, 1400, 2000, 2800, 4000, 5000, and for diabetes 8000 and 14000.
- Real budgets for augmentation: n = 200, 500, 1000, 2000.
- Learners: ridge logistic regression (13 penalties) and gradient boosting (LightGBM; 2 tree shapes, 6 numbers of trees). "Tuned": chosen by 5-fold cross-validation on the real patients. "Default": logistic regression with almost no penalty, and LightGBM defaults with 100 trees.
- Tuning criterion for all methods: log loss on held-out *real* patients after one intercept shift, so that methods which change the class ratio are not penalised for that alone. Generators are refitted inside every fold; synthetic records never enter a validation fold. Imputation medians and clipping limits (no outcome used) come from all n patients.

| Name | Added to the n real patients |
|---|---|
| duplicate | 5n real records drawn again with replacement |
| weight | nothing; classes weighted equally |
| smote, smotep | SMOTE events until classes are equal; categories by majority vote, or from a random parent |
| copula5 | 5n from a Gaussian copula |
| cart1, cart5 | n or 5n from sequential classification and regression trees, outcome first |
| cart5w | cart5 with synthetic records weighted 0.1 |
| cartcv | weight 0, 0.1 or 1 for cart5, chosen by cross-validation |
| cart5last | as cart5, outcome generated last |
| cartbal | synthetic events only, until classes are equal |
| external5 (positive control) | 5n from the same tree generator fitted to other real patients: 10,000 (diabetes) or 3,000 (ICU) |
| permuted5 (negative control) | cart5 with synthetic outcomes shuffled |
| fresh1 (known answer) | n further real patients; the equivalent should be about +n |

A neural generator (TVAE) is not included because of computing limits.

## Primary outcome
**Real-patient equivalent E = n\* − n**, where n\* is the size at which the mean AUROC of the real-only, tuned learning curve equals the mean AUROC of the augmented model. Negative values mean that the synthetic data cost real patients.
Primary cells, four: n = 500, 2,500 synthetic patients from sequential trees (cart5), tuned learners; two datasets by two learners. They are reported separately, not averaged.
- *Why AUROC.* It does not change when a method shifts all risks, as class balancing does; it is the measure on which benefits are usually claimed. Log loss after the cross-validated intercept shift is the main sensitivity analysis.
- *Curve.* Mean over draws at each n, made monotone by pooling adjacent violators; each pooled block is one point at its mean log n; linear interpolation in log n. The number of pooled points is reported.
- *Never reached.* If the augmented value lies above the curve, E is reported as greater than the largest size minus n; if below, as less than the smallest size minus n. No extrapolation.

## Uncertainty
The unit is the draw. All draws share one test set and one finite pool and so are not independent of these. Main interval: 1,000 bootstrap replicates that resample draws and, crossed with them, test patients; percentile limits, bounds where censored. For AUROC the resampling of test patients uses the first-order (placement value) form. Also given: draws-only intervals and, for the four primary cells, 98.75% limits. ICU draws overlap strongly at large n because the pool has 8,000 patients; variation between draws is then understated.

## Reading of the primary result, fixed now
Lower limit above 0: worth real patients. Upper limit below 0: costs real patients. Otherwise, upper limit below 100 (20% of n): no useful gain. Otherwise inconclusive.

## Secondary
1. The same for the other n, methods and log loss.
2. The role of tuning: E of the same synthetic data for default learners against the default curve, and E of tuning alone (tuned real-only model against the default curve). Expected if synthetic data act as regularisation: gain for default learners that largely disappears once the real-only model is tuned.
3. Checks of the measure: fresh1 near +n; external5 above 0; permuted5 below 0. If fresh1 is not near +n, E is not interpreted as a number of patients.
4. Precision at 80% sensitivity, calibration slope, mean predicted risk before and after the intercept shift.
5. Selection: gain if the best of seven synthetic arms is picked per draw by test AUROC, compared with the choice by cross-validation.
No hypothesis tests. Everything not listed here will be marked post hoc.

## Verification planned
Separately written program for AUROC, curve inversion and the four primary cells from saved predictions; refit of a sample of models with scikit-learn; known-answer, null and broken-input cases; exact against first-order bootstrap.

## Code at the time of writing (SHA-256)
    692d7f2aef6da98ec4017a6c08220c97787e33d135ecca5a1f45dadbad190ebd  01_prepare.py
    73157b1f12898943b48baa1517940a84f7e2073009e909ad4f59a564de64bac1  02_run.py
    41f4408d74e357981e13163c2f0f8df772aabf62a8d335615c5cdcbb750e5c11  03_analyse.py
    2c4310b1f2a58df48cf562fabb651baf50c8d4a67fa9d357be1a834da553d7d3  equiv.py
    4fe470704448547c1d5cc3da02c2dbb4890c42afa9dbe7d7c021d6205f8bd456  gen.py

## Addendum 1 (2026-12-28T03:57Z), post hoc, written after the main results were seen
Primary outcome and its reading unchanged. Main run: 40 draws per dataset, as planned, with the locked code.
Why: the planned arm cart5w (synthetic records at weight 0.1) gained in all four cells at n = 500, which the "regularisation only" expectation did not predict. fresh1 fell short of +n in several diabetes cells. Added, in script 05_posthoc.py:
1. 40 **new** draws per dataset (numbers 100 to 139, same test patients), n = 500, to see whether cart5w repeats.
2. In the same draws, comparators without synthetic records: the average of the two tuned real-only models; and the penalty or tree setting that is best on average on the test patients (an optimistic ceiling for tuning).
3. cart5w with shuffled synthetic outcomes at weight 0.1: is the gain mere shrinkage?
4. cart5w added to the averaged model.
5. fresh1 with cross-validation over all 2n real patients: is its shortfall caused by tuning on n patients only?
6. Curve inversion with a fitted power law instead of linear interpolation.
The LOCKED protocol remains 02_Protocol/PROTOCOL_v1.0.md.
