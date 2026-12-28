# P08 analysis protocol, v1.0 (2026-12-28)
Internal protocol, version-controlled, not publicly preregistered.

## Seen before writing
NHANES prevalences and the true value of every contrast (a property of the population, printed as a code check). A pilot with a different seed (777): timing of all generators (4 replicates each, results not printed) and 400 replicates of the *saturated* positive control only, whose behaviour is known from theory. No coverage result for any smoothing generator had been seen.

## Question
A health dataset of n real people is used to train a generator, which is then asked for 1 to 1,000 synthetic records per real person. How much of the resulting false certainty is repaired by a correction any analyst can apply knowing only n, how much is not, and can one extra number published by the data custodian close the gap for analyses the custodian did not anticipate?

The basic failure and the ratio correction are already known (Raab, Nowok and Dibben 2016/2018; Decruyenaere et al. 2024) and are not claimed as findings. See `01_Literature/novelty_at_protocol_stage.md`.

## Superpopulation (fixed truth)
Survey-weighted joint distribution of nine categorised variables in NHANES 2017-2018 examined adults aged >=20 with complete data (n = 4,671): sex, age (4), race/ethnicity (4), education (3), BMI class (3), current smoking, measured blood pressure >=140/90, HbA1c >=6.5%, urine albumin-creatinine ratio >=300 mg/g. Crossed with an independent fair-coin "arm", which gives exact null contrasts. 9,216 cells. Real samples are independent draws from it. The survey's clusters are not simulated, so inference is to this superpopulation, not to the US.

## Generators
Fitted to each real sample; each returns its exact implied joint distribution, so synthetic data of any size are exact multinomial draws and generator bias is measured without Monte Carlo noise.
- **Primary: sequential CART** (order as listed; minimum leaf 5; draws from leaf proportions), the synthpop-type default.
- Sequential main-effects logistic regression; Chow-Liu tree Bayesian network; adversarial random forest (20 trees, minimum leaf 5, up to 3 rounds).
- Positive control: saturated generator (resampling real records), for which the ratio correction is exactly right in theory.
No tuning.

## Design
n = 1,000 (primary), 500, 5,000. Synthetic-to-real ratio r = 1, 5, 10, 100, 1,000. Replicates: 2,500 for CART at n = 1,000 (Monte Carlo SE <=1.0 point at any coverage); 1,000 elsewhere (<=1.6 points; 0.7 at 95%). Bootstrap: 100 refits in the first 1,000 replicates at n = 1,000 (adversarial forest: 50 refits in 250). Multiple synthesis: 10 copies (adversarial forest: 500 replicates, n = 1,000 only). Independent unit: the simulated real sample. Seed 20261228. Real samples are shared across generators.

## Estimands
Risk differences, Wald intervals throughout (z = 1.96).
- **Primary contrast**: diabetes (HbA1c >=6.5%) prevalence, obese minus non-obese.
- Panel: 22 two-variable contrasts. Subgroup family: 24 contrasts within subgroups, standing for analyses the custodian did not anticipate. Rare outcome: macroalbuminuria by diabetes (main) and by age >=65. Null: hypertension and diabetes by arm.

## Methods compared
1. Real-sample analysis. 2. Independent real observations, r x n of them. 3. Naive. 4. **Ratio-corrected**: naive SE x sqrt(1 + r). 5. **Label-corrected** (proposed): naive SE x sqrt(1 + r(1 + d2)), where d2 is one number released by the custodian: the mean, over the panel, of [(generator-implied estimate - real estimate) / real SE]^2. For a panel contrast its own term is left out. 6. Union-bound label: half-width 1.96 x naive SE + naive SE x sqrt(r) x (1.96 + 95th percentile of |d| over the panel); a simple relative of the Tan-Zrnic interval. 7. Combining rules, 10 proper syntheses: Raghunathan T_f (Reiter's non-negative fallback, t reference) and T_p in the unequal-size form of Raab et al. 8. Whole-pipeline bootstrap (SE; and with bootstrap bias correction). 9. Oracle-variance interval (true SD of the estimate), used only for decomposition.

## Primary outcome
Empirical coverage of nominal 95% intervals for the primary contrast at the five ratios; CART, n = 1,000; naive and ratio-corrected.
**Decision rule** (each method, at r = 1,000): "restores" coverage if the whole 95% Monte Carlo interval is above 92.5%; "fails" if wholly below; otherwise "inconclusive".
Hypotheses: H1 ratio correction improves on naive at every ratio; H2 ratio correction nonetheless fails the 92.5% rule under CART. H2 may be wrong; it will be reported either way.

## Secondary
- Decomposition at each r: variance shortfall = oracle-variance coverage - naive coverage; bias shortfall = 95% - oracle-variance coverage. MSE split into synthesis noise, generator variance, squared bias.
- **Key secondary**: mean coverage over the 24 subgroup contrasts, and the share of them with coverage <90%, ratio- vs label-corrected, r = 1,000, all generators and n.
- Diagnostic: predicted mean coverage of ratio-corrected intervals implied by d2, against observed, over 4 generators x 3 n x 2 families. Fixed threshold: d2 <= 0.25 is "safe" (implied coverage >=92%).
- Effective sample size: n x MSE(real)/MSE(synthetic).
- Type I error on null contrasts, power on the primary contrast, bias, SE ratio, width, rare outcome.
- Sensitivity: CART on numeric (uncategorised) variables, n = 1,000, r = 1, 10, 100, 1,000 replicates.

## Rules
Undefined estimates (empty comparison group) count as non-coverage and are reported. Proportions: Wilson 95% intervals. Family means: replicate-level SE. One primary outcome; all else descriptive.

## Known limitations
One population, categorical variables, no deep generator, no differential privacy, no survey clustering, risk differences only. Releasing d2 discloses a function of the real data; privacy of that release is not evaluated.

## Deviations and addenda
- **2026-12-28 02:55 UTC, reduced replicates (compute limit).** The adversarial-forest run at n = 1,000 was stopped by the job time limit before anything was saved, so none of its results had been seen. It was rerun with the same seed and 1,000 replicates, but multiple synthesis in 200 (planned 500) and the pipeline bootstrap in 100 (planned 250) of them. These two comparisons for that generator are imprecise. The primary analysis is unaffected.
- **2026-12-28, post hoc analyses** (`04_Code/posthoc.py`), added after the main results were seen, to answer objections: (a) the label recalculated from the 24 subgroup contrasts themselves, own term left out; (b) a check of each requested contrast by the custodian, passing if the generator-implied value lies within half a real standard error of the real estimate; (c) how often the generator-implied primary contrast was close to zero.
- **2026-12-28, verification.** A second end-to-end script for the two main failures (`verify_failures.py`) was added after the results were seen. On its first run both coverage comparisons agreed but the overall flag read "failed", because the known population value was compared, at a tolerance of 1e-9, with a table rounded to six decimals. The tolerance was changed to 1e-6 and the script rerun.
- **Hypotheses.** H1 supported. H2 (the ratio correction fails under CART) was wrong.
