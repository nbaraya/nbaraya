# Statistical analysis plan, v1.0 (2026-12-28)
Committed with the protocol before any definitive result.

**Records.** Examined adults >=20 years, positive examination weight, complete on: sex, race and ethnicity (5 groups), age (top-coded at 80 in all cycles), education (5), BMI, current smoking, diagnosed diabetes, mean systolic pressure, total cholesterol, HbA1c. Weights (WTMEC2YR) are rescaled to mean 1 within cycle. Incomplete records are dropped without reweighting; the real contrast with all HbA1c values is shown beside it.

**Quantiles.** HbA1c is recorded to 0.1. Each value is spread evenly over its rounding interval and the age-standardised weighted distribution is inverted. The same function is used for real and synthetic data.

**Real sampling error.** Rao-Wu rescaled bootstrap: PSUs drawn with replacement within the published strata (n_h - 1 of n_h), 1,000 replicates. About 30 degrees of freedom, so the standard error itself is uncertain by roughly 13%.

**Generators.** (1) Sequential trees, minimum leaf 5, observed leaf values drawn; order as listed above, HbA1c last. (2) Adversarial random forest, 20 trees, up to 5 rounds, within-leaf resampling. (3) Gaussian copula with empirical margins. (4) TVAE and CTGAN (`ctgan` package, 100 epochs, otherwise default). No tuning.
**Cycle.** Separate or conditioned. When conditioned, cycle is the first column and is offered to every later model; the number of synthetic records per cycle equals the real number.
**Weights.** `res`: train on a draw of the same size in proportion to the weights, analyse unweighted (primary). `fit`: weighted trees. `ign`: weights ignored. `col`: weight synthesised as the last column and used in the analysis.

**A. Real cycles.** 500 syntheses for the two primary cells and for the ideal generator; 200 for other cells; TVAE 12 and CTGAN 8 (compute limit; described only). Report mean distortion, SD, root mean square, and each divided by the design SE. Monte Carlo intervals: bootstrap over syntheses, 2,000 draws, design SE held fixed. Statistics: 50th, 75th, 90th, 95th percentiles, mean, % with HbA1c >=6.5%. Pairs: primary; 2013-2014 to 2015-2016; 2015-2016 to 2017-2018; 2005-2006 to 2007-2008 (documented shift).

**B. Whole-process bootstrap.** 200 Rao-Wu replicates of the primary pair; both primary cells refitted; synthesis at 5 times size. Gives the slope of synthetic on real contrast over sampling variation, and an interval for mean distortion that includes sampling.

**C. Known trend.** The two primary cycles are pooled. In each stratum the PSUs are split at random between two artificial periods, so the expected trend is zero. HbA1c in the later period is raised by 0 at the pooled median, increasing linearly to d at the 90th percentile, capped at 2d; d = 0, 0.1, 0.2, 0.4. Rounding to 0.1 is randomised. 100 relabelled files; every cell sees the same files. Synthesis at 5 times size, and the first original-size part of it as a single release.
- Transmission at d: [mean synthetic contrast at d - at 0] / [mean real contrast at d - at 0]. Interval: bootstrap over the 100 files, 2,000 draws. Headline d = 0.2.
- Error against the known population change: root mean square for the real sample and for a single release, by d. Shrinkage may help when there is no trend; this is reported.
- Variants (conditioned): one tree per cycle for HbA1c only; minimum leaf 20 and 50 (also separate); HbA1c placed first (also separate).

**D. Ordinary fidelity measures.** First 50 files, d = 0.2, original size, compared with an independent weighted draw of the real file: mean and largest Kolmogorov-Smirnov distance over variables, HbA1c distance overall and within cycle, mean absolute difference in correlations, and cross-validated AUC of a forest telling real from synthetic. Compared between separate and conditioned versions of the same generator (paired differences, bootstrap intervals).

**Multiplicity.** One primary outcome (two versions). All else is descriptive.
**Seeds.** 20261228, combined with part, cell and replicate.
