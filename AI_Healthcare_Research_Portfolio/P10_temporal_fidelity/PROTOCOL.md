# P10 analysis protocol, v1.0 (2026-12-28)
Internal protocol, version-controlled, not publicly preregistered. The statistical detail is in `STATISTICAL_ANALYSIS_PLAN.md`; the code committed with it is `04_Code/lib.py` and `04_Code/run.py`.

## Seen before writing
- **Literature**: see `NOVELTY_ASSESSMENT.md`. This included published NHANES values: age-adjusted HbA1c percentiles for 1999-2010 in a CDC advisory (the 95th rose from 6.6% in 2005-2006 to 6.9% in 2007-2008), and an abstract reporting stable age-adjusted diabetes prevalence and slightly rising pre-diabetes from 2013 to 2023.
- **P08** (same portfolio) used the 2017-2018 file and printed the weighted prevalence of HbA1c >=6.5%.
- **Pilot on other cycles.** All code was developed on 2009-2010 against 2011-2012, which are **not** used in this study. There, real and synthetic contrasts were seen, and a small known-trend run (20 relabelled files, 90th percentile) gave these surviving fractions of a 0.2-point trend, separate versus conditioned: sequential trees 1.03 and 0.46; adversarial forest (5 files) 1.06 and 0.89; Gaussian copula 1.05 and 0.36. One fit each of TVAE and CTGAN gave errors much larger than the contrast. The hypotheses below are therefore informed by the pilot.
- **Definitive cycles** (2005-2008, 2013-2018): files were downloaded and hashed. No HbA1c quantile, contrast or synthesis had been calculated from them for this study.

## Question
When a synthetic version of two rounds of a health survey is released, does the change between rounds survive? Is the error added by synthesis larger than the survey's own sampling error, and does it matter whether the generator is trained on each round separately or once with round as a column, and whether the weights are used?

## Data and choice of cycles
NHANES public files, examined adults aged 20 years or older. Cycles were chosen from CDC laboratory documentation:

| Cycle | HbA1c laboratory and instrument (CDC documentation) | Use |
|---|---|---|
| 2005-2006 | Univ. of Minnesota, Tosoh 2.2 Plus | Secondary: known shift |
| 2007-2008 | Univ. of Minnesota, Tosoh G7. CDC reports an unexplained upward shift from 2005-2006 | Secondary: known shift |
| 2009-2012 | Univ. of Minnesota | Pilot only |
| **2013-2014** | Univ. of Missouri, Tosoh G8 | **Primary, earlier** |
| 2015-2016 | Same laboratory, method and equipment | Secondary |
| **2017-2018** | Same laboratory and equipment; confirmatory instrument replaced, no important effect | **Primary, later** |
| 2017-March 2020 | Contains 2017-2018, so it overlaps; CDC says the 2019-2020 part cannot be analysed alone | Excluded |
| August 2021-August 2023 | Instrument changed during the cycle; the old one read 2.3% higher on average (about 0.14 points at 6.0%). CDC judged no adjustment was needed, but this is as large as the changes studied here | Excluded |

2013-2014 against 2017-2018 is the longest interval with one laboratory and one main instrument.

## Estimand
Change (later minus earlier) in the **90th percentile of HbA1c**, age-standardised to the 2000 US population (20-39, 40-59, 60+), survey-weighted, complete records.

## Outcomes
- **Primary (set by the study's author):** distortion of that change by synthesis = synthetic minus real contrast; summarised over 500 independent syntheses of the original size as root-mean-square distortion divided by the design-based standard error of the real contrast. Sequential trees, trained on a sample drawn in proportion to the weights; two versions: one generator per cycle ("separate"), one generator with cycle as a column ("conditioned").
  **Rule:** below 1 if the whole 95% Monte Carlo interval is below 1; above 1 if wholly above; otherwise unresolved. The value for an ideal generator (a simple random draw from the weighted file) is always reported beside it.
- **Key secondary:** transmission = mean synthetic response to an imposed 0.2-point trend divided by the mean real response, in the known-trend experiment.
- Other secondary outcomes: see the analysis plan.

## Hypotheses
- H1. In the real cycles the primary ratio is below 1 in both versions.
- H2. Nevertheless, conditioned trees transmit less than 0.8 of a 0.2-point trend (whole interval), and separate trees at least 0.9 (whole interval).
- H3. Ignoring the weights moves the 2013-2014 to 2017-2018 contrast by less than one design standard error, but matters more for 2005-2006 to 2007-2008, when the oversampled groups changed.
- H4. Ordinary fidelity measures do not separate conditioned from separate synthesis (difference in classifier AUC below 0.02) although the trend differs.
All will be reported whether or not supported.

## Integrity
Results go to `05_Results` as saved files. Separate check code in `06_Validation`. Deviations and post hoc analyses are added below with dates. The primary outcome will not change.

## Limitations known in advance
Ten variables; one country; one outcome; generators at default settings; no formal privacy protection or privacy assessment; the public file is itself the "real" data; the known trend has one shape and acts through no other variable.

## Deviations and addenda
None at commit.
