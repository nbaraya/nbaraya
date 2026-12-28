---
title: "Confidence intervals from enlarged synthetic health data: what a sample-size correction repairs, what it cannot, and why one quality score can mislead"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Statistical certainty from synthetic health data when the real sample is fixed: a simulation study. (2) A thousand synthetic patients per real one: coverage of confidence intervals under four generators and seven remedies.

**Keywords:** synthetic data; confidence intervals; simulation study; data sharing; health surveys; statistical inference

## Abstract

**Objective.** A generator trained on a fixed number of real people can produce unlimited synthetic records. We asked which remedies restore valid 95% confidence intervals, and when they fail.

**Methods.** We built a population with known truth from the National Health and Nutrition Examination Survey 2017-2018, drew repeated real samples, fitted four generators and released 1 to 1,000 synthetic records per real person. The primary outcome was coverage for the difference in diabetes prevalence by obesity, using sequential classification trees trained on 1,000 people. We compared untreated intervals, a known correction for the synthetic-to-real ratio, a proposed "label" (one custodian-released number summarizing generator error), combining rules and a pipeline bootstrap.

**Results.** Untreated coverage fell from 82.4% at one record per person to 5.0% (95% CI 4.2 to 5.9) at 1,000. Ratio-corrected coverage at 1,000 was 94.1% (93.1 to 94.9). With a generator that often dropped the association, it was 21.6%, and the bootstrap reached 41.6%. The label raised average coverage for that generator but could mislead: with logistic regression trained on 5,000 people it always indicated safety, yet subgroup coverage averaged 82.0%, and 10 of 24 subgroup comparisons fell below 90%.

**Conclusion.** Synthetic volume added no information. Correcting for the real sample size was enough when the generator preserved the association studied. No remedy dependably repaired associations it lost, and a single quality score did not certify analyses it had not tested.

## Introduction

Suppose a hospital holds records on 1,000 patients and cannot share them. It trains a program, called a generator, to imitate them and releases synthetic patients instead. The program can produce 1,000 synthetic patients or a million. A researcher who receives a million rows and runs an ordinary analysis will obtain a very narrow confidence interval. Yet everything in the file was learned from 1,000 people.

Synthetic data are now proposed for many uses in health care, including research, teaching and software testing [1]. That analysing them as if they were real gives intervals that are too narrow has been known for a long time [2,3]. Raab and colleagues derived a simple correction: multiply the usual standard error by the square root of one plus the ratio of synthetic to real records [4]. Decruyenaere and colleagues showed that this is not enough when the generator is biased, in files as large as the real sample, and proposed ways to remove the bias when the generator is trained [5,6]. Others have studied modelling many synthetic datasets [7], enlarging health datasets by combining several synthetic copies [8], limits on the useful size of synthetic data [9,10], and widening intervals by the errors seen on other tasks [11,12].

These results leave a practical question. A person holding a synthetic file knows, at best, how many real people were behind it. How much of the false certainty can be repaired with that number alone? If some cannot, would it help if the data custodian, who still holds the real records, released one more number describing how far the generator strays?

We addressed both questions in a simulation in which the true answer was known. We separated the loss of coverage into a part caused by the wrong standard error, which a correction can repair, and a part caused by generator bias, which it cannot. We then tested a one-number label on analyses that the custodian had not checked. That enlarged synthetic data create false certainty is the starting point here, not a finding.

## Methods

The protocol was written, and saved under version control, before any generator other than a theoretical control was evaluated. It was not publicly preregistered. We followed published advice on the design of simulation studies [13].

### Population with a known truth

We used public files of the National Health and Nutrition Examination Survey (NHANES) 2017-2018. Adults aged 20 years or older who had been examined and had complete data (n = 4,671) were described by nine categorized variables: sex, age, race and ethnicity, education, body mass index class, current smoking, measured blood pressure of at least 140/90 mm Hg, glycated hemoglobin of at least 6.5% (called diabetes here) and urine albumin-creatinine ratio of at least 300 mg/g (macroalbuminuria). Their survey-weighted joint distribution was taken as the whole truth. We added a coin-flip variable unrelated to everything else, so that some comparisons had a true difference of exactly zero. Each "real" sample was a random draw from this population. The survey's clustered design was not imitated, so the results describe this constructed population and not the United States.

### Generators

Four generators were fitted to each real sample:

- **Sequential trees (primary).** Each variable is predicted from the earlier ones by a classification tree, the approach of the widely used synthpop software [14,15].
- **Sequential logistic regression**, with main effects only, so it cannot learn that an association differs between groups.
- **Chow-Liu tree** [16], which keeps only the strongest links between pairs of variables.
- **Adversarial random forest** [17], a machine-learning generator recently evaluated in epidemiology [18].

A fifth, which simply resampled the real records, served as a control because the ratio correction should be exactly right for it. Because all variables were categorical, we could calculate the exact distribution that each fitted generator implied. Synthetic files of any size were drawn exactly from it, and generator bias could be measured without sampling noise.

### Comparisons and remedies

All analyses were differences in prevalence between two groups with ordinary (Wald) 95% confidence intervals. The **primary comparison** was diabetes in people with obesity minus people without; its true value was 8.1 percentage points. A **panel** of 22 two-variable comparisons represented what a custodian might routinely check. A **subgroup family** of 24 comparisons within age, sex, ethnic or education groups represented analyses the custodian did not anticipate. We also studied a rare outcome (macroalbuminuria by diabetes) and a comparison with no true difference (hypertension by coin flip).

We compared these intervals:

1. **Untreated:** synthetic records analysed as real people.
2. **Ratio-corrected:** standard error multiplied by √(1 + r), where r is the number of synthetic records per real person [4].
3. **Label-corrected (proposed):** standard error multiplied by √(1 + r(1 + d²)). The custodian calculates d² by comparing, for each panel comparison, the generator's value with the real estimate, dividing the gap by the real standard error, squaring, and averaging. If the generator reproduces the panel exactly, d² is 0 and the ratio correction results. When the comparison analysed was itself in the panel, its own gap was left out.
4. **Conservative label:** adds a margin based on the 95th percentile of the panel gaps, related to the interval of Tan and Zrnic [11].
5. **Combining rules:** ten synthetic copies, each from a refitted generator, combined by Raghunathan's rule [2,19,20], and by a simpler large-sample rule [4].
6. **Pipeline bootstrap** [21]: the custodian resamples the real records 100 times, refits the generator each time and uses the spread of the results.
7. **References:** the real sample alone, and the same number of new, independent real people.

The label is a heuristic without a theoretical guarantee. We set in advance that d² of 0.25 or less would be read as "safe", which corresponds to an expected coverage of about 92% for the ratio correction.

### Outcomes and simulation size

The primary outcome was coverage: the proportion of 95% intervals that contained the true value. It was measured at 1, 5, 10, 100 and 1,000 synthetic records per real person, with sequential trees trained on 1,000 people. A method "restored" coverage at 1,000 if the whole confidence interval for its coverage lay above 92.5%, and "failed" if the whole interval lay below. We predicted that the ratio correction would improve on untreated analysis but would still fail.

Samples of 500 and 5,000 real people were also studied. The primary condition was repeated 2,500 times, so that the simulation's standard error could not exceed one percentage point, and the others 1,000 times. For each we calculated effective sample size, meaning the number of real people that would give an estimate as accurate as the synthetic one. To separate the causes of undercoverage, we repeated the analysis with the true standard deviation of the synthetic estimate; any undercoverage remaining is due to bias. As a sensitivity analysis, sequential trees were applied to the original numeric values before categorization.

Because of a computing limit, combining rules and the bootstrap were run in 200 and 100 repetitions for the adversarial forest, instead of the planned 500 and 250. Three analyses, marked post hoc, were added after the main results were seen.

## Results

### Primary outcome

Untreated coverage fell from 82.4% with one synthetic record per real person to 5.0% (95% CI 4.2 to 5.9) with 1,000 (Table 1, Figure 1). The untreated interval was then 3.2% as wide as the interval from the real sample.

The ratio correction kept coverage between 93.6% and 94.8% at every ratio. At 1,000 it was 94.1% (93.1 to 94.9) and met our definition of restored coverage. Our prediction that it would fail was wrong. Nearly all of the loss, 89.9 of 90 percentage points, came from the standard error; bias contributed 0.1. The label, combining rules and bootstrap also restored coverage, so for this generator and comparison they had little to add.

**Table 1. Coverage (%) of nominal 95% confidence intervals for the primary comparison; sequential trees, 1,000 real people.** Values in parentheses are 95% confidence intervals for the coverage. The bootstrap used 1,000 repetitions, all others 2,500. The real-sample result does not depend on the ratio.

| Synthetic records per real person | 1 | 10 | 100 | 1,000 |
|---|---|---|---|---|
| Untreated | 82.4 (80.9 to 83.9) | 44.4 (42.4 to 46.3) | 15.8 (14.5 to 17.3) | 5.0 (4.2 to 5.9) |
| Ratio-corrected | 94.8 (93.9 to 95.6) | 93.6 (92.6 to 94.5) | 94.2 (93.2 to 95.0) | 94.1 (93.1 to 94.9) |
| Label-corrected | 96.0 (95.2 to 96.7) | 95.6 (94.7 to 96.3) | 96.0 (95.2 to 96.7) | 95.9 (95.1 to 96.6) |
| Combining rule, Raghunathan | 99.5 (99.2 to 99.7) | 96.0 (95.2 to 96.7) | 95.7 (94.8 to 96.4) | 95.6 (94.7 to 96.3) |
| Pipeline bootstrap | 96.5 (95.2 to 97.5) | 96.4 (95.1 to 97.4) | 96.1 (94.7 to 97.1) | 95.8 (94.4 to 96.9) |
| Independent real people | 94.7 (93.8 to 95.5) | 95.0 (94.1 to 95.8) | 95.1 (94.2 to 95.9) | 94.3 (93.3 to 95.2) |
| Real sample only | 94.8 (93.9 to 95.6) | same | same | same |

![**Figure 1. Coverage for the primary comparison by synthetic-to-real ratio and generator, 1,000 real people.** The dotted line marks 95%. Bars are 95% confidence intervals for the coverage; they are wide for the adversarial forest's bootstrap, which had 100 repetitions.](../07_Figures/figure1.png)

### When the generator loses the association

Results for logistic regression and the adversarial forest were similar (Table 2). The Chow-Liu tree was different. It reproduced on average only a fraction of the true difference (bias −5.8 percentage points against a truth of 8.1), because in 74% of samples the link between obesity and diabetes was nearly absent (post hoc). Ratio-corrected coverage at 1,000 was 21.6% (19.2 to 24.3). The label reached 35.6%, the bootstrap 41.6% and Raghunathan's rule 59.3%. The conservative label reached 91.9% with 1,000 real people but only 30.7% with 5,000. Its subgroup coverage was high for every generator except logistic regression trained on 5,000 people, where the mean was 89.1% and the lowest value 9.5% (Supplement S1).

**Table 2. Coverage (%) with 1,000 synthetic records per real person, 1,000 real people.** Subgroup values are means over 24 comparisons. Adversarial-forest results for the combining rule and bootstrap rest on 200 and 100 repetitions.

| Generator | Comparison | Untreated | Ratio | Label | Combining rule, Raghunathan | Bootstrap |
|---|---|---|---|---|---|---|
| Sequential trees | Primary | 5.0 | 94.1 | 95.9 | 95.6 | 95.8 |
| | Subgroups | 5.2 | 95.1 | 96.5 | 96.8 | 96.0 |
| Logistic regression | Primary | 4.2 | 96.1 | 96.3 | 96.1 | 95.9 |
| | Subgroups | 6.8 | 96.8 | 96.9 | 87.3 | 85.2 |
| Chow-Liu tree | Primary | 0.4 | 21.6 | 35.6 | 59.3 | 41.6 |
| | Subgroups | 1.1 | 76.0 | 97.9 | 30.3 | 24.4 |
| Adversarial forest | Primary | 4.3 | 95.2 | 95.8 | 97.5 | 93.0 |
| | Subgroups | 5.9 | 97.9 | 98.4 | 94.1 | 93.9 |

For subgroup comparisons, the more laborious remedies could do worse than the simple one. Under logistic regression, mean subgroup coverage was 96.8% with the ratio correction but 85.2% with the bootstrap; under the Chow-Liu tree it was 76.0% and 24.4%. A generator that smooths subgroup differences away gives stable but biased answers. The bootstrap measures that stability faithfully and returns a narrow interval in the wrong place. The ratio correction assumes the variability of a real sample of the same size, which is wider.

Effective sample size shows the same limit (Figure 3a). At 1,000 synthetic records per person, sequential trees carried the information of about 932 of the 1,000 real people. For the Chow-Liu tree the figure was 80, 70 and 92 with 500, 1,000 and 5,000 real people. Collecting ten times as many real patients barely helped, because the error was bias.

### Does one number from the custodian help?

Where the generator's faults were visible in the panel, the label helped on average (Table 3, Figure 2). For the Chow-Liu tree trained on 5,000 people, mean subgroup coverage rose from 50.2% to 93.7%. The average hid failures: 3 of 24 comparisons remained below 90%, the lowest at 40.8%.

Where the faults lay outside the panel, the label gave false reassurance. Logistic regression trained on 5,000 people reproduced the two-variable panel closely (d² 0.04) and was rated safe in every repetition. Mean subgroup coverage was 81.2% with the ratio correction and 82.0% with the label. Hypertension by obesity in adults under 50 was covered in 2.1% of repetitions: the generator had applied one overall association to age groups in which it differed. With 500 real people the same bias was hidden by wide intervals. More real data made the intervals narrower and the fault harmful.

**Table 3. The label and subgroup coverage with 1,000 synthetic records per real person.** "Rated safe" is the share of repetitions with d² of 0.25 or less. The last two columns count comparisons, of 24, with coverage below 90%.

| Generator | Real people | Mean d² | Rated safe, % | Mean coverage, ratio, % | Mean coverage, label, % | Below 90%, ratio | Below 90%, label |
|---|---|---|---|---|---|---|---|
| Sequential trees | 500 | 0.22 | 68 | 95.3 | 97.0 | 0 | 0 |
| | 1,000 | 0.16 | 91 | 95.1 | 96.5 | 0 | 0 |
| | 5,000 | 0.06 | 100 | 94.0 | 94.8 | 0 | 0 |
| Logistic regression | 500 | 0.02 | 100 | 97.9 | 98.0 | 0 | 0 |
| | 1,000 | 0.02 | 100 | 96.8 | 96.9 | 2 | 2 |
| | 5,000 | 0.04 | 100 | 81.2 | 82.0 | 10 | 10 |
| Chow-Liu tree | 500 | 1.77 | 0 | 88.2 | 99.4 | 5 | 0 |
| | 1,000 | 3.08 | 0 | 76.0 | 97.9 | 8 | 3 |
| | 5,000 | 14.10 | 0 | 50.2 | 93.7 | 15 | 3 |
| Adversarial forest | 500 | 0.12 | 100 | 98.6 | 99.0 | 0 | 0 |
| | 1,000 | 0.10 | 100 | 97.9 | 98.4 | 0 | 0 |
| | 5,000 | 0.05 | 100 | 95.8 | 96.3 | 0 | 0 |

![**Figure 2. Coverage of each of the 24 subgroup comparisons with 1,000 synthetic records per real person.** Each point is one comparison; black bars are means. The dotted line marks 95%.](../07_Figures/figure2.png)

Across 24 combinations of generator, sample size and family of comparisons, coverage predicted from the label differed from observed coverage by 4.4 percentage points on average and by up to 13.3 (Figure 3b). All 6 combinations with a mean d² above 0.25 had mean coverage below 92.5%, as did one of the 18 rated safe. These combinations come from only four generators and are not independent.

![**Figure 3. Effective sample size and prediction of coverage.** (a) Number of real people that would give the same accuracy as 1,000-fold synthetic data; the dotted line marks no loss. (b) Mean coverage of ratio-corrected intervals predicted from the label and observed. Filled symbols are the panel, open symbols the subgroups. In both panels color and symbol identify the generator.](../07_Figures/figure3.png)

In post hoc analyses we asked what would have caught the failure. A label calculated from the subgroup comparisons themselves was large for logistic regression at 5,000 (d² 2.27) and raised mean coverage to 97.6%, although one comparison still had 56.0%. We also let the custodian check each requested comparison and approve it if the generator's value lay within half a standard error of the real estimate. Coverage was 95.2% for approved and 76.9% for rejected comparisons, and 93.0% and 29.7% for the Chow-Liu tree.

### False positives, rare outcome and numeric data

With no true difference, untreated analysis of sequential-tree data declared a significant difference in 17.8% of repetitions at one record per person and 94.9% at 1,000. The ratio correction gave 5.9%. For macroalbuminuria by diabetes, the real sample itself gave 93.0% coverage, since ordinary intervals perform poorly for rare outcomes [22]. Ratio-corrected coverage at 1,000 was 91.4% with sequential trees, 87.4% with the adversarial forest and 74.2% with the Chow-Liu tree.

When sequential trees were trained on numeric values, ratio-corrected coverage of the primary comparison at 100 records per person was 94.4% (92.8 to 95.7). One of 19 comparisons, high systolic pressure in Black participants against all others, fell to 79.3%. The primary generator is therefore not safe for every question either.

## Discussion

Enlarging a synthetic dataset increased apparent precision without adding information. When the generator preserved the association being studied, knowing the number of real people was enough to repair the interval, even at 1,000 synthetic records per person. We had expected this simple correction to fail with sequential trees, and it did not. When the generator weakened or dropped the association, no method that widens the interval by the variability of the process was dependable, including a bootstrap of the entire pipeline.

The correction is not new. Raab and colleagues derived it [4], and Decruyenaere and colleagues showed that bias defeats it [5]. This study adds three things: a separation of the repairable and unrepairable parts up to very large ratios, with generator error known exactly; evidence that refitting the pipeline can give less protection than the simple correction when the generator oversmooths; and a test, with a partly negative result, of whether one released number can stand for the generator's quality. Methods that remove bias while the generator is trained [6], or that model the generator or privacy mechanism explicitly [23,24,25], address the cause rather than the interval. We did not test them.

For readers of studies based on synthetic data, the first question is how many real people the generator was trained on. An analysis that reports only the number of synthetic records should not be taken as evidence of precision. The second is whether the association in question was compared with the real data. For custodians, stating the real sample size is free and, in our simulations, repaired most of the damage under three of four generators. A general quality score should name the comparisons it was based on, and users should not extend it to others. Answering requests to check a specific result, as proposed for "verification servers" [26], is better matched to the problem than a single score. Each answer discloses something about the real data, so such a service needs privacy safeguards that we did not evaluate. Releasing d² has the same cost.

The result for logistic regression deserves attention because the generator looked excellent. It matched every simple two-variable comparison, and it was more harmful with 5,000 real people than with 500. Larger real samples reduce random error and leave structural error in place, so a check made at a small sample size does not carry over to a larger one.

### Limitations

The population was built from one survey, with nine categorized variables plus the coin flip. Real records have many more variables, repeated measurements and missing data, and generators may lose more there. We tested no deep neural or differentially private generator. Generators were used without tuning, and the failures of the Chow-Liu tree and main-effects regression follow from their known structure; they show what can happen, not how often. Only differences in prevalence were studied. NHANES clustering was not simulated, and valid inference for complex surveys requires more [27]. The panel, the subgroup family and the threshold for d² were our choices, and a panel with subgroups would have behaved differently, as the post hoc analysis suggests. Some small subgroups were poorly covered even by the real sample of 500 (as low as 78.2%), so not all undercoverage there is due to synthesis. Ratio-corrected intervals from sequential trees also undercovered in small subgroups when only one synthetic record per person was released (as low as 68.9% with 500 real people). Results for the adversarial forest with the bootstrap and combining rules are imprecise. All code, including the check by separate programs, was written by the same AI system; no second person has verified it.

### Conclusion

The number of real people behind a synthetic dataset, not the number of synthetic records, sets the precision it can support. Reporting that number allows a simple correction that works when the generator has kept the association of interest. Whether it has must be checked for that association; a general score is not a substitute.

## Data availability

NHANES 2017-2018 files are public (https://wwwn.cdc.gov/nchs/nhanes/). File addresses and SHA-256 hashes are in the project folder. All simulated results are included. No individual-level data are redistributed.

## Code availability

All code is in the project folder. [AUTHOR TO COMPLETE: public repository link and archived DOI]

## Ethics

The study used public, de-identified survey files and simulated data. [AUTHOR TO CONFIRM: institutional determination on whether review is required]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM: sole author]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the simulations and checks, drafted the manuscript and conducted internal critique under the author's direction. For most cited papers the system saw only the abstract or bibliographic record; it read six of the closest in part and one as the full main text. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

1. Gonzales A, Guruswamy G, Smith SR. Synthetic data in health care: A narrative review. PLOS Digital Health. 2023;2:e0000082. https://doi.org/10.1371/journal.pdig.0000082

2. Raghunathan TE. Synthetic Data. Annual Review of Statistics and Its Application. 2021;8:129-140. https://doi.org/10.1146/annurev-statistics-040720-031848

3. Drechsler J, Haensch AC. 30 Years of Synthetic Data. Statistical Science. 2024;39:221-242. https://doi.org/10.1214/24-sts927

4. Raab GM, Nowok B, Dibben C. Practical Data Synthesis for Large Samples. Journal of Privacy and Confidentiality. 2018;7:67-97. https://doi.org/10.29012/jpc.v7i3.407

5. Decruyenaere A, Dehaene H, Rabaey P, Polet C, Decruyenaere J, Vansteelandt S, et al. The Real Deal Behind the Artificial Appeal: Inferential Utility of Tabular Synthetic Data. arXiv. 2023. arXiv:2312.07837

6. Decruyenaere A, Dehaene H, Rabaey P, Polet C, Decruyenaere J, Demeester T, et al. Debiasing Synthetic Data Generated by Deep Generative Models. arXiv. 2024. arXiv:2411.04216

7. van Breugel B, Qian Z, van der Schaar M. Synthetic data, real errors: how (not) to publish and use synthetic data. arXiv. 2023. arXiv:2305.09235

8. El Emam K, Mosquera L, Fang X, El-Hussuna A. An evaluation of the replicability of analyses using synthetic health data. Scientific Reports. 2024;14:6978. https://doi.org/10.1038/s41598-024-57207-7

9. Shen X, Liu Y, Shen R. Boosting Data Analytics With Synthetic Volume Expansion. arXiv. 2023. arXiv:2310.17848

10. Huang C, Wang K. Learning a Size-Weight Frontier for Synthetic-Augmented Inference. arXiv. 2026. arXiv:2608.28576

11. Tan L, Zrnic T. Valid Inference with Synthetic Data via Task Exchangeability. arXiv. 2026. arXiv:2606.13629

12. Huang C, Wu Y, Wang K. How Many Human Survey Respondents is a Large Language Model Worth? An Uncertainty Quantification Perspective. arXiv. 2025. arXiv:2502.17773

13. Morris TP, White IR, Crowther MJ. Using simulation studies to evaluate statistical methods. Statistics in Medicine. 2019;38:2074-2102. https://doi.org/10.1002/sim.8086

14. Nowok B, Raab GM, Dibben C. synthpop: Bespoke Creation of Synthetic Data in R. Journal of Statistical Software. 2016;74. https://doi.org/10.18637/jss.v074.i11

15. Drechsler J, Reiter JP. An empirical evaluation of easily implemented, nonparametric methods for generating synthetic datasets. Computational Statistics & Data Analysis. 2011;55:3232-3243. https://doi.org/10.1016/j.csda.2011.06.006

16. Chow C, Liu C. Approximating discrete probability distributions with dependence trees. IEEE Transactions on Information Theory. 1968;14:462-467. https://doi.org/10.1109/tit.1968.1054142

17. Watson DS, Blesch K, Kapar J, Wright MN. Adversarial random forests for density estimation and generative modeling. arXiv. 2022. arXiv:2205.09435

18. Kapar J, Günther K, Vallis LA, Berger K, Binder N, Brenner H, et al. Can synthetic data reproduce real-world findings in epidemiology? A replication study using adversarial random forests. International Journal of Epidemiology. 2026;55:dyag164. https://doi.org/10.1093/ije/dyag164

19. Reiter JP. Releasing Multiply Imputed, Synthetic Public use Microdata: An Illustration and Empirical Study. Journal of the Royal Statistical Society Series A: Statistics in Society. 2004;168:185-205. https://doi.org/10.1111/j.1467-985x.2004.00343.x

20. Drechsler J. Some Clarifications Regarding Fully Synthetic Data. Lecture Notes in Computer Science. 2018:109-121. https://doi.org/10.1007/978-3-319-99771-1_8

21. Efron B. Bootstrap Methods: Another Look at the Jackknife. The Annals of Statistics. 1979;7:1-26. https://doi.org/10.1214/aos/1176344552

22. Brown LD, Cai TT, DasGupta A. Interval Estimation for a Binomial Proportion. Statistical Science. 2001;16:101-133. https://doi.org/10.1214/ss/1009213286

23. Keret N, Shojaie A. GLM Inference with AI-Generated Synthetic Data Using Misspecified Linear Regression. arXiv. 2025. arXiv:2503.21968

24. Räisä O, Jälkö J, Kaski S, Honkela A. Noise-Aware Statistical Inference with Differentially Private Synthetic Data. arXiv. 2022. arXiv:2205.14485

25. Räisä O, Jälkö J, Honkela A. On Consistent Bayesian Inference from Synthetic Data. arXiv. 2023. arXiv:2305.16795

26. Reiter JP, Oganian A, Karr AF. Verification servers: Enabling analysts to assess the quality of inferences from public use data. Computational Statistics & Data Analysis. 2009;53:1475-1482. https://doi.org/10.1016/j.csda.2008.10.006

27. Mathur S, Si Y, Reiter JP. Fully Synthetic Data for Complex Surveys. arXiv. 2023. arXiv:2309.09115
