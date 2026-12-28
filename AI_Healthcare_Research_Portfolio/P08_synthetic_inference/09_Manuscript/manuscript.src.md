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

**Results.** Untreated coverage fell from {{derived:primary/cart/1000/naive/1/est|p1}}% at one record per person to {{derived:primary/cart/1000/naive/1000/est|p1}}% (95% CI {{derived:primary/cart/1000/naive/1000/ci|p1}}) at 1,000. Ratio-corrected coverage at 1,000 was {{derived:primary/cart/1000/ratio/1000/est|p1}}% ({{derived:primary/cart/1000/ratio/1000/ci|p1}}). With a generator that often dropped the association, it was {{derived:primary/chowliu/1000/ratio/1000/est|p1}}%, and the bootstrap reached {{derived:primary/chowliu/1000/boot/1000/est|p1}}%. The label raised average coverage for that generator but could mislead: with logistic regression trained on 5,000 people it always indicated safety, yet subgroup coverage averaged {{derived:family/logit/5000/label/subgroup/mean|p1}}%, and {{derived:family/logit/5000/label/subgroup/below90|i}} of {{derived:family/logit/5000/label/subgroup/contrasts|i}} subgroup comparisons fell below 90%.

**Conclusion.** Synthetic volume added no information. Correcting for the real sample size was enough when the generator preserved the association studied. No remedy dependably repaired associations it lost, and a single quality score did not certify analyses it had not tested.

## Introduction

Suppose a hospital holds records on 1,000 patients and cannot share them. It trains a program, called a generator, to imitate them and releases synthetic patients instead. The program can produce 1,000 synthetic patients or a million. A researcher who receives a million rows and runs an ordinary analysis will obtain a very narrow confidence interval. Yet everything in the file was learned from 1,000 people.

Synthetic data are now proposed for many uses in health care, including research, teaching and software testing [@gonzales2023]. That analysing them as if they were real gives intervals that are too narrow has been known for a long time [@raghunathan2021; @drechsler2024]. Raab and colleagues derived a simple correction: multiply the usual standard error by the square root of one plus the ratio of synthetic to real records [@raab2018]. Decruyenaere and colleagues showed that this is not enough when the generator is biased, in files as large as the real sample, and proposed ways to remove the bias when the generator is trained [@decruyenaere2024; @decruyenaere2024b]. Others have studied modelling many synthetic datasets [@vanbreugel2023], enlarging health datasets by combining several synthetic copies [@elemam2024], limits on the useful size of synthetic data [@shen2023; @huang2026], and widening intervals by the errors seen on other tasks [@tan2026; @huang2025].

These results leave a practical question. A person holding a synthetic file knows, at best, how many real people were behind it. How much of the false certainty can be repaired with that number alone? If some cannot, would it help if the data custodian, who still holds the real records, released one more number describing how far the generator strays?

We addressed both questions in a simulation in which the true answer was known. We separated the loss of coverage into a part caused by the wrong standard error, which a correction can repair, and a part caused by generator bias, which it cannot. We then tested a one-number label on analyses that the custodian had not checked. That enlarged synthetic data create false certainty is the starting point here, not a finding.

## Methods

The protocol was written, and saved under version control, before any generator other than a theoretical control was evaluated. It was not publicly preregistered. We followed published advice on the design of simulation studies [@morris2019].

### Population with a known truth

We used public files of the National Health and Nutrition Examination Survey (NHANES) 2017-2018. Adults aged 20 years or older who had been examined and had complete data (n = 4,671) were described by nine categorized variables: sex, age, race and ethnicity, education, body mass index class, current smoking, measured blood pressure of at least 140/90 mm Hg, glycated hemoglobin of at least 6.5% (called diabetes here) and urine albumin-creatinine ratio of at least 300 mg/g (macroalbuminuria). Their survey-weighted joint distribution was taken as the whole truth. We added a coin-flip variable unrelated to everything else, so that some comparisons had a true difference of exactly zero. Each "real" sample was a random draw from this population. The survey's clustered design was not imitated, so the results describe this constructed population and not the United States.

### Generators

Four generators were fitted to each real sample:

- **Sequential trees (primary).** Each variable is predicted from the earlier ones by a classification tree, the approach of the widely used synthpop software [@nowok2016; @drechsler2011].
- **Sequential logistic regression**, with main effects only, so it cannot learn that an association differs between groups.
- **Chow-Liu tree** [@chow1968], which keeps only the strongest links between pairs of variables.
- **Adversarial random forest** [@watson2023], a machine-learning generator recently evaluated in epidemiology [@kapar2026].

A fifth, which simply resampled the real records, served as a control because the ratio correction should be exactly right for it. Because all variables were categorical, we could calculate the exact distribution that each fitted generator implied. Synthetic files of any size were drawn exactly from it, and generator bias could be measured without sampling noise.

### Comparisons and remedies

All analyses were differences in prevalence between two groups with ordinary (Wald) 95% confidence intervals. The **primary comparison** was diabetes in people with obesity minus people without; its true value was {{results:primary/truth|p1}} percentage points. A **panel** of 22 two-variable comparisons represented what a custodian might routinely check. A **subgroup family** of 24 comparisons within age, sex, ethnic or education groups represented analyses the custodian did not anticipate. We also studied a rare outcome (macroalbuminuria by diabetes) and a comparison with no true difference (hypertension by coin flip).

We compared these intervals:

1. **Untreated:** synthetic records analysed as real people.
2. **Ratio-corrected:** standard error multiplied by √(1 + r), where r is the number of synthetic records per real person [@raab2018].
3. **Label-corrected (proposed):** standard error multiplied by √(1 + r(1 + d²)). The custodian calculates d² by comparing, for each panel comparison, the generator's value with the real estimate, dividing the gap by the real standard error, squaring, and averaging. If the generator reproduces the panel exactly, d² is 0 and the ratio correction results. When the comparison analysed was itself in the panel, its own gap was left out.
4. **Conservative label:** adds a margin based on the 95th percentile of the panel gaps, related to the interval of Tan and Zrnic [@tan2026].
5. **Combining rules:** ten synthetic copies, each from a refitted generator, combined by Raghunathan's rule [@reiter2005; @raghunathan2021; @drechsler2018], and by a simpler large-sample rule [@raab2018].
6. **Pipeline bootstrap** [@efron1979]: the custodian resamples the real records 100 times, refits the generator each time and uses the spread of the results.
7. **References:** the real sample alone, and the same number of new, independent real people.

The label is a heuristic without a theoretical guarantee. We set in advance that d² of 0.25 or less would be read as "safe", which corresponds to an expected coverage of about 92% for the ratio correction.

### Outcomes and simulation size

The primary outcome was coverage: the proportion of 95% intervals that contained the true value. It was measured at 1, 5, 10, 100 and 1,000 synthetic records per real person, with sequential trees trained on 1,000 people. A method "restored" coverage at 1,000 if the whole confidence interval for its coverage lay above 92.5%, and "failed" if the whole interval lay below. We predicted that the ratio correction would improve on untreated analysis but would still fail.

Samples of 500 and 5,000 real people were also studied. The primary condition was repeated 2,500 times, so that the simulation's standard error could not exceed one percentage point, and the others 1,000 times. For each we calculated effective sample size, meaning the number of real people that would give an estimate as accurate as the synthetic one. To separate the causes of undercoverage, we repeated the analysis with the true standard deviation of the synthetic estimate; any undercoverage remaining is due to bias. As a sensitivity analysis, sequential trees were applied to the original numeric values before categorization.

Because of a computing limit, combining rules and the bootstrap were run in 200 and 100 repetitions for the adversarial forest, instead of the planned 500 and 250. Three analyses, marked post hoc, were added after the main results were seen.

## Results

### Primary outcome

Untreated coverage fell from {{derived:primary/cart/1000/naive/1/est|p1}}% with one synthetic record per real person to {{derived:primary/cart/1000/naive/1000/est|p1}}% (95% CI {{derived:primary/cart/1000/naive/1000/ci|p1}}) with 1,000 (Table 1, Figure 1). The untreated interval was then {{derived:naive_width_fraction|p1}}% as wide as the interval from the real sample.

The ratio correction kept coverage between {{derived:primary/cart/1000/ratio/10/est|p1}}% and {{derived:primary/cart/1000/ratio/1/est|p1}}% at every ratio. At 1,000 it was {{derived:primary/cart/1000/ratio/1000/est|p1}}% ({{derived:primary/cart/1000/ratio/1000/ci|p1}}) and met our definition of restored coverage. Our prediction that it would fail was wrong. Nearly all of the loss, {{derived:decomp/cart/1000/1000/variance_shortfall|p1}} of 90 percentage points, came from the standard error; bias contributed {{derived:decomp/cart/1000/1000/bias_shortfall|p1}}. The label, combining rules and bootstrap also restored coverage, so for this generator and comparison they had little to add.

**Table 1. Coverage (%) of nominal 95% confidence intervals for the primary comparison; sequential trees, 1,000 real people.** Values in parentheses are 95% confidence intervals for the coverage. The bootstrap used 1,000 repetitions, all others 2,500. The real-sample result does not depend on the ratio.

| Synthetic records per real person | 1 | 10 | 100 | 1,000 |
|---|---|---|---|---|
| Untreated | {{derived:primary/cart/1000/naive/1/est|p1}} ({{derived:primary/cart/1000/naive/1/ci|p1}}) | {{derived:primary/cart/1000/naive/10/est|p1}} ({{derived:primary/cart/1000/naive/10/ci|p1}}) | {{derived:primary/cart/1000/naive/100/est|p1}} ({{derived:primary/cart/1000/naive/100/ci|p1}}) | {{derived:primary/cart/1000/naive/1000/est|p1}} ({{derived:primary/cart/1000/naive/1000/ci|p1}}) |
| Ratio-corrected | {{derived:primary/cart/1000/ratio/1/est|p1}} ({{derived:primary/cart/1000/ratio/1/ci|p1}}) | {{derived:primary/cart/1000/ratio/10/est|p1}} ({{derived:primary/cart/1000/ratio/10/ci|p1}}) | {{derived:primary/cart/1000/ratio/100/est|p1}} ({{derived:primary/cart/1000/ratio/100/ci|p1}}) | {{derived:primary/cart/1000/ratio/1000/est|p1}} ({{derived:primary/cart/1000/ratio/1000/ci|p1}}) |
| Label-corrected | {{derived:primary/cart/1000/label/1/est|p1}} ({{derived:primary/cart/1000/label/1/ci|p1}}) | {{derived:primary/cart/1000/label/10/est|p1}} ({{derived:primary/cart/1000/label/10/ci|p1}}) | {{derived:primary/cart/1000/label/100/est|p1}} ({{derived:primary/cart/1000/label/100/ci|p1}}) | {{derived:primary/cart/1000/label/1000/est|p1}} ({{derived:primary/cart/1000/label/1000/ci|p1}}) |
| Combining rule, Raghunathan | {{derived:primary/cart/1000/mi_Tf/1/est|p1}} ({{derived:primary/cart/1000/mi_Tf/1/ci|p1}}) | {{derived:primary/cart/1000/mi_Tf/10/est|p1}} ({{derived:primary/cart/1000/mi_Tf/10/ci|p1}}) | {{derived:primary/cart/1000/mi_Tf/100/est|p1}} ({{derived:primary/cart/1000/mi_Tf/100/ci|p1}}) | {{derived:primary/cart/1000/mi_Tf/1000/est|p1}} ({{derived:primary/cart/1000/mi_Tf/1000/ci|p1}}) |
| Pipeline bootstrap | {{derived:primary/cart/1000/boot/1/est|p1}} ({{derived:primary/cart/1000/boot/1/ci|p1}}) | {{derived:primary/cart/1000/boot/10/est|p1}} ({{derived:primary/cart/1000/boot/10/ci|p1}}) | {{derived:primary/cart/1000/boot/100/est|p1}} ({{derived:primary/cart/1000/boot/100/ci|p1}}) | {{derived:primary/cart/1000/boot/1000/est|p1}} ({{derived:primary/cart/1000/boot/1000/ci|p1}}) |
| Independent real people | {{derived:primary/cart/1000/independent/1/est|p1}} ({{derived:primary/cart/1000/independent/1/ci|p1}}) | {{derived:primary/cart/1000/independent/10/est|p1}} ({{derived:primary/cart/1000/independent/10/ci|p1}}) | {{derived:primary/cart/1000/independent/100/est|p1}} ({{derived:primary/cart/1000/independent/100/ci|p1}}) | {{derived:primary/cart/1000/independent/1000/est|p1}} ({{derived:primary/cart/1000/independent/1000/ci|p1}}) |
| Real sample only | {{derived:primary/cart/1000/real/1000/est|p1}} ({{derived:primary/cart/1000/real/1000/ci|p1}}) | same | same | same |

![**Figure 1. Coverage for the primary comparison by synthetic-to-real ratio and generator, 1,000 real people.** The dotted line marks 95%. Bars are 95% confidence intervals for the coverage; they are wide for the adversarial forest's bootstrap, which had 100 repetitions.](../07_Figures/figure1.png)

### When the generator loses the association

Results for logistic regression and the adversarial forest were similar (Table 2). The Chow-Liu tree was different. It reproduced on average only a fraction of the true difference (bias {{derived:primary/chowliu/1000/naive/1000/bias|d1}} percentage points against a truth of {{results:primary/truth|p1}}), because in {{posthoc:selection/chowliu_1000/share_near_zero|p0}}% of samples the link between obesity and diabetes was nearly absent (post hoc). Ratio-corrected coverage at 1,000 was {{derived:primary/chowliu/1000/ratio/1000/est|p1}}% ({{derived:primary/chowliu/1000/ratio/1000/ci|p1}}). The label reached {{derived:primary/chowliu/1000/label/1000/est|p1}}%, the bootstrap {{derived:primary/chowliu/1000/boot/1000/est|p1}}% and Raghunathan's rule {{derived:primary/chowliu/1000/mi_Tf/1000/est|p1}}%. The conservative label reached {{derived:primary/chowliu/1000/union/1000/est|p1}}% with 1,000 real people but only {{derived:primary/chowliu/5000/union/1000/est|p1}}% with 5,000. Its subgroup coverage was high for every generator except logistic regression trained on 5,000 people, where the mean was {{derived:family/logit/5000/union/subgroup/mean|p1}}% and the lowest value {{derived:family/logit/5000/union/subgroup/min|p1}}% (Supplement S1).

**Table 2. Coverage (%) with 1,000 synthetic records per real person, 1,000 real people.** Subgroup values are means over 24 comparisons. Adversarial-forest results for the combining rule and bootstrap rest on 200 and 100 repetitions.

| Generator | Comparison | Untreated | Ratio | Label | Combining rule, Raghunathan | Bootstrap |
|---|---|---|---|---|---|---|
| Sequential trees | Primary | {{derived:primary/cart/1000/naive/1000/est|p1}} | {{derived:primary/cart/1000/ratio/1000/est|p1}} | {{derived:primary/cart/1000/label/1000/est|p1}} | {{derived:primary/cart/1000/mi_Tf/1000/est|p1}} | {{derived:primary/cart/1000/boot/1000/est|p1}} |
| | Subgroups | {{derived:family/cart/1000/naive/subgroup/mean|p1}} | {{derived:family/cart/1000/ratio/subgroup/mean|p1}} | {{derived:family/cart/1000/label/subgroup/mean|p1}} | {{derived:family/cart/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/cart/1000/boot/subgroup/mean|p1}} |
| Logistic regression | Primary | {{derived:primary/logit/1000/naive/1000/est|p1}} | {{derived:primary/logit/1000/ratio/1000/est|p1}} | {{derived:primary/logit/1000/label/1000/est|p1}} | {{derived:primary/logit/1000/mi_Tf/1000/est|p1}} | {{derived:primary/logit/1000/boot/1000/est|p1}} |
| | Subgroups | {{derived:family/logit/1000/naive/subgroup/mean|p1}} | {{derived:family/logit/1000/ratio/subgroup/mean|p1}} | {{derived:family/logit/1000/label/subgroup/mean|p1}} | {{derived:family/logit/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/logit/1000/boot/subgroup/mean|p1}} |
| Chow-Liu tree | Primary | {{derived:primary/chowliu/1000/naive/1000/est|p1}} | {{derived:primary/chowliu/1000/ratio/1000/est|p1}} | {{derived:primary/chowliu/1000/label/1000/est|p1}} | {{derived:primary/chowliu/1000/mi_Tf/1000/est|p1}} | {{derived:primary/chowliu/1000/boot/1000/est|p1}} |
| | Subgroups | {{derived:family/chowliu/1000/naive/subgroup/mean|p1}} | {{derived:family/chowliu/1000/ratio/subgroup/mean|p1}} | {{derived:family/chowliu/1000/label/subgroup/mean|p1}} | {{derived:family/chowliu/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/chowliu/1000/boot/subgroup/mean|p1}} |
| Adversarial forest | Primary | {{derived:primary/arf/1000/naive/1000/est|p1}} | {{derived:primary/arf/1000/ratio/1000/est|p1}} | {{derived:primary/arf/1000/label/1000/est|p1}} | {{derived:primary/arf/1000/mi_Tf/1000/est|p1}} | {{derived:primary/arf/1000/boot/1000/est|p1}} |
| | Subgroups | {{derived:family/arf/1000/naive/subgroup/mean|p1}} | {{derived:family/arf/1000/ratio/subgroup/mean|p1}} | {{derived:family/arf/1000/label/subgroup/mean|p1}} | {{derived:family/arf/1000/mi_Tf/subgroup/mean|p1}} | {{derived:family/arf/1000/boot/subgroup/mean|p1}} |

For subgroup comparisons, the more laborious remedies could do worse than the simple one. Under logistic regression, mean subgroup coverage was {{derived:family/logit/1000/ratio/subgroup/mean|p1}}% with the ratio correction but {{derived:family/logit/1000/boot/subgroup/mean|p1}}% with the bootstrap; under the Chow-Liu tree it was {{derived:family/chowliu/1000/ratio/subgroup/mean|p1}}% and {{derived:family/chowliu/1000/boot/subgroup/mean|p1}}%. A generator that smooths subgroup differences away gives stable but biased answers. The bootstrap measures that stability faithfully and returns a narrow interval in the wrong place. The ratio correction assumes the variability of a real sample of the same size, which is wider.

Effective sample size shows the same limit (Figure 3a). At 1,000 synthetic records per person, sequential trees carried the information of about {{derived:neff/primary/cart/1000/1000/n_eff|i}} of the 1,000 real people. For the Chow-Liu tree the figure was {{derived:neff/primary/chowliu/500/1000/n_eff|i}}, {{derived:neff/primary/chowliu/1000/1000/n_eff|i}} and {{derived:neff/primary/chowliu/5000/1000/n_eff|i}} with 500, 1,000 and 5,000 real people. Collecting ten times as many real patients barely helped, because the error was bias.

### Does one number from the custodian help?

Where the generator's faults were visible in the panel, the label helped on average (Table 3, Figure 2). For the Chow-Liu tree trained on 5,000 people, mean subgroup coverage rose from {{derived:family/chowliu/5000/ratio/subgroup/mean|p1}}% to {{derived:family/chowliu/5000/label/subgroup/mean|p1}}%. The average hid failures: {{derived:family/chowliu/5000/label/subgroup/below90|i}} of 24 comparisons remained below 90%, the lowest at {{derived:family/chowliu/5000/label/subgroup/min|p1}}%.

Where the faults lay outside the panel, the label gave false reassurance. Logistic regression trained on 5,000 people reproduced the two-variable panel closely (d² {{derived:diag/logit/5000/subgroup/d2|f2}}) and was rated safe in every repetition. Mean subgroup coverage was {{derived:family/logit/5000/ratio/subgroup/mean|p1}}% with the ratio correction and {{derived:family/logit/5000/label/subgroup/mean|p1}}% with the label. Hypertension by obesity in adults under 50 was covered in {{derived:htn50/logit/5000/label/est|p1}}% of repetitions: the generator had applied one overall association to age groups in which it differed. With 500 real people the same bias was hidden by wide intervals. More real data made the intervals narrower and the fault harmful.

**Table 3. The label and subgroup coverage with 1,000 synthetic records per real person.** "Rated safe" is the share of repetitions with d² of 0.25 or less. The last two columns count comparisons, of 24, with coverage below 90%.

| Generator | Real people | Mean d² | Rated safe, % | Mean coverage, ratio, % | Mean coverage, label, % | Below 90%, ratio | Below 90%, label |
|---|---|---|---|---|---|---|---|
| Sequential trees | 500 | {{derived:diag/cart/500/subgroup/d2|f2}} | {{derived:diag/cart/500/subgroup/safe|p0}} | {{derived:family/cart/500/ratio/subgroup/mean|p1}} | {{derived:family/cart/500/label/subgroup/mean|p1}} | {{derived:family/cart/500/ratio/subgroup/below90|i}} | {{derived:family/cart/500/label/subgroup/below90|i}} |
| | 1,000 | {{derived:diag/cart/1000/subgroup/d2|f2}} | {{derived:diag/cart/1000/subgroup/safe|p0}} | {{derived:family/cart/1000/ratio/subgroup/mean|p1}} | {{derived:family/cart/1000/label/subgroup/mean|p1}} | {{derived:family/cart/1000/ratio/subgroup/below90|i}} | {{derived:family/cart/1000/label/subgroup/below90|i}} |
| | 5,000 | {{derived:diag/cart/5000/subgroup/d2|f2}} | {{derived:diag/cart/5000/subgroup/safe|p0}} | {{derived:family/cart/5000/ratio/subgroup/mean|p1}} | {{derived:family/cart/5000/label/subgroup/mean|p1}} | {{derived:family/cart/5000/ratio/subgroup/below90|i}} | {{derived:family/cart/5000/label/subgroup/below90|i}} |
| Logistic regression | 500 | {{derived:diag/logit/500/subgroup/d2|f2}} | {{derived:diag/logit/500/subgroup/safe|p0}} | {{derived:family/logit/500/ratio/subgroup/mean|p1}} | {{derived:family/logit/500/label/subgroup/mean|p1}} | {{derived:family/logit/500/ratio/subgroup/below90|i}} | {{derived:family/logit/500/label/subgroup/below90|i}} |
| | 1,000 | {{derived:diag/logit/1000/subgroup/d2|f2}} | {{derived:diag/logit/1000/subgroup/safe|p0}} | {{derived:family/logit/1000/ratio/subgroup/mean|p1}} | {{derived:family/logit/1000/label/subgroup/mean|p1}} | {{derived:family/logit/1000/ratio/subgroup/below90|i}} | {{derived:family/logit/1000/label/subgroup/below90|i}} |
| | 5,000 | {{derived:diag/logit/5000/subgroup/d2|f2}} | {{derived:diag/logit/5000/subgroup/safe|p0}} | {{derived:family/logit/5000/ratio/subgroup/mean|p1}} | {{derived:family/logit/5000/label/subgroup/mean|p1}} | {{derived:family/logit/5000/ratio/subgroup/below90|i}} | {{derived:family/logit/5000/label/subgroup/below90|i}} |
| Chow-Liu tree | 500 | {{derived:diag/chowliu/500/subgroup/d2|f2}} | {{derived:diag/chowliu/500/subgroup/safe|p0}} | {{derived:family/chowliu/500/ratio/subgroup/mean|p1}} | {{derived:family/chowliu/500/label/subgroup/mean|p1}} | {{derived:family/chowliu/500/ratio/subgroup/below90|i}} | {{derived:family/chowliu/500/label/subgroup/below90|i}} |
| | 1,000 | {{derived:diag/chowliu/1000/subgroup/d2|f2}} | {{derived:diag/chowliu/1000/subgroup/safe|p0}} | {{derived:family/chowliu/1000/ratio/subgroup/mean|p1}} | {{derived:family/chowliu/1000/label/subgroup/mean|p1}} | {{derived:family/chowliu/1000/ratio/subgroup/below90|i}} | {{derived:family/chowliu/1000/label/subgroup/below90|i}} |
| | 5,000 | {{derived:diag/chowliu/5000/subgroup/d2|f2}} | {{derived:diag/chowliu/5000/subgroup/safe|p0}} | {{derived:family/chowliu/5000/ratio/subgroup/mean|p1}} | {{derived:family/chowliu/5000/label/subgroup/mean|p1}} | {{derived:family/chowliu/5000/ratio/subgroup/below90|i}} | {{derived:family/chowliu/5000/label/subgroup/below90|i}} |
| Adversarial forest | 500 | {{derived:diag/arf/500/subgroup/d2|f2}} | {{derived:diag/arf/500/subgroup/safe|p0}} | {{derived:family/arf/500/ratio/subgroup/mean|p1}} | {{derived:family/arf/500/label/subgroup/mean|p1}} | {{derived:family/arf/500/ratio/subgroup/below90|i}} | {{derived:family/arf/500/label/subgroup/below90|i}} |
| | 1,000 | {{derived:diag/arf/1000/subgroup/d2|f2}} | {{derived:diag/arf/1000/subgroup/safe|p0}} | {{derived:family/arf/1000/ratio/subgroup/mean|p1}} | {{derived:family/arf/1000/label/subgroup/mean|p1}} | {{derived:family/arf/1000/ratio/subgroup/below90|i}} | {{derived:family/arf/1000/label/subgroup/below90|i}} |
| | 5,000 | {{derived:diag/arf/5000/subgroup/d2|f2}} | {{derived:diag/arf/5000/subgroup/safe|p0}} | {{derived:family/arf/5000/ratio/subgroup/mean|p1}} | {{derived:family/arf/5000/label/subgroup/mean|p1}} | {{derived:family/arf/5000/ratio/subgroup/below90|i}} | {{derived:family/arf/5000/label/subgroup/below90|i}} |

![**Figure 2. Coverage of each of the 24 subgroup comparisons with 1,000 synthetic records per real person.** Each point is one comparison; black bars are means. The dotted line marks 95%.](../07_Figures/figure2.png)

Across {{derived:diag_summary/conditions|i}} combinations of generator, sample size and family of comparisons, coverage predicted from the label differed from observed coverage by {{derived:diag_summary/mae|p1}} percentage points on average and by up to {{derived:diag_summary/max|p1}} (Figure 3b). All {{derived:diag_summary/unsafe|i}} combinations with a mean d² above 0.25 had mean coverage below 92.5%, as did one of the {{derived:diag_summary/safe|i}} rated safe. These combinations come from only four generators and are not independent.

![**Figure 3. Effective sample size and prediction of coverage.** (a) Number of real people that would give the same accuracy as 1,000-fold synthetic data; the dotted line marks no loss. (b) Mean coverage of ratio-corrected intervals predicted from the label and observed. Filled symbols are the panel, open symbols the subgroups. In both panels color and symbol identify the generator.](../07_Figures/figure3.png)

In post hoc analyses we asked what would have caught the failure. A label calculated from the subgroup comparisons themselves was large for logistic regression at 5,000 (d² {{posthoc:subgroup_label/logit_5000/d2|f2}}) and raised mean coverage to {{posthoc:subgroup_label/logit_5000/mean|p1}}%, although one comparison still had {{posthoc:subgroup_label/logit_5000/min|p1}}%. We also let the custodian check each requested comparison and approve it if the generator's value lay within half a standard error of the real estimate. Coverage was {{posthoc:contrast_check/logit_5000/coverage_passed|p1}}% for approved and {{posthoc:contrast_check/logit_5000/coverage_failed|p1}}% for rejected comparisons, and {{posthoc:contrast_check/chowliu_5000/coverage_passed|p1}}% and {{posthoc:contrast_check/chowliu_5000/coverage_failed|p1}}% for the Chow-Liu tree.

### False positives, rare outcome and numeric data

With no true difference, untreated analysis of sequential-tree data declared a significant difference in {{derived:null/cart/naive/1/reject|p1}}% of repetitions at one record per person and {{derived:null/cart/naive/1000/reject|p1}}% at 1,000. The ratio correction gave {{derived:null/cart/ratio/1000/reject|p1}}%. For macroalbuminuria by diabetes, the real sample itself gave {{derived:rare/cart/real/1000/est|p1}}% coverage, since ordinary intervals perform poorly for rare outcomes [@brown2001]. Ratio-corrected coverage at 1,000 was {{derived:rare/cart/ratio/1000/est|p1}}% with sequential trees, {{derived:rare/arf/ratio/1000/est|p1}}% with the adversarial forest and {{derived:rare/chowliu/ratio/1000/est|p1}}% with the Chow-Liu tree.

When sequential trees were trained on numeric values, ratio-corrected coverage of the primary comparison at 100 records per person was {{derived:numeric/primary/ratio_100/est|p1}}% ({{derived:numeric/primary/ratio_100/ci|p1}}). One of {{derived:numeric/contrasts|i}} comparisons, high systolic pressure in Black participants against all others, fell to {{derived:numeric/min|p1}}%. The primary generator is therefore not safe for every question either.

## Discussion

Enlarging a synthetic dataset increased apparent precision without adding information. When the generator preserved the association being studied, knowing the number of real people was enough to repair the interval, even at 1,000 synthetic records per person. We had expected this simple correction to fail with sequential trees, and it did not. When the generator weakened or dropped the association, no method that widens the interval by the variability of the process was dependable, including a bootstrap of the entire pipeline.

The correction is not new. Raab and colleagues derived it [@raab2018], and Decruyenaere and colleagues showed that bias defeats it [@decruyenaere2024]. This study adds three things: a separation of the repairable and unrepairable parts up to very large ratios, with generator error known exactly; evidence that refitting the pipeline can give less protection than the simple correction when the generator oversmooths; and a test, with a partly negative result, of whether one released number can stand for the generator's quality. Methods that remove bias while the generator is trained [@decruyenaere2024b], or that model the generator or privacy mechanism explicitly [@keret2025; @raisa2023; @raisa2025], address the cause rather than the interval. We did not test them.

For readers of studies based on synthetic data, the first question is how many real people the generator was trained on. An analysis that reports only the number of synthetic records should not be taken as evidence of precision. The second is whether the association in question was compared with the real data. For custodians, stating the real sample size is free and, in our simulations, repaired most of the damage under three of four generators. A general quality score should name the comparisons it was based on, and users should not extend it to others. Answering requests to check a specific result, as proposed for "verification servers" [@reiter2009], is better matched to the problem than a single score. Each answer discloses something about the real data, so such a service needs privacy safeguards that we did not evaluate. Releasing d² has the same cost.

The result for logistic regression deserves attention because the generator looked excellent. It matched every simple two-variable comparison, and it was more harmful with 5,000 real people than with 500. Larger real samples reduce random error and leave structural error in place, so a check made at a small sample size does not carry over to a larger one.

### Limitations

The population was built from one survey, with nine categorized variables plus the coin flip. Real records have many more variables, repeated measurements and missing data, and generators may lose more there. We tested no deep neural or differentially private generator. Generators were used without tuning, and the failures of the Chow-Liu tree and main-effects regression follow from their known structure; they show what can happen, not how often. Only differences in prevalence were studied. NHANES clustering was not simulated, and valid inference for complex surveys requires more [@mathur2023]. The panel, the subgroup family and the threshold for d² were our choices, and a panel with subgroups would have behaved differently, as the post hoc analysis suggests. Some small subgroups were poorly covered even by the real sample of 500 (as low as {{derived:family/cart/500/real/subgroup/min|p1}}%), so not all undercoverage there is due to synthesis. Ratio-corrected intervals from sequential trees also undercovered in small subgroups when only one synthetic record per person was released (as low as {{derived:flexible_ratio/min|p1}}% with 500 real people). Results for the adversarial forest with the bootstrap and combining rules are imprecise. All code, including the check by separate programs, was written by the same AI system; no second person has verified it.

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

{{REFERENCES}}
