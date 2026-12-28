---
title: "Do synthetic health surveys keep changes over time? A known-trend experiment with NHANES"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Synthetic copies of repeated surveys can shrink population trends without failing fidelity checks. (2) One generator per survey round or one for all? Loss of between-cycle change in synthetic NHANES data.

**Keywords:** synthetic data; health surveys; trends; NHANES; glycated hemoglobin; survey weights

## Abstract

**Objective.** To test whether synthetic copies of a repeated health survey keep the change between rounds.

**Methods.** We synthesized adult records from the National Health and Nutrition Examination Survey, 2013–2014 and 2017–2018, which shared one HbA1c laboratory and main instrument. Sequential trees were trained separately by cycle or once with cycle as a column. The primary outcome was distortion of the change in the age-standardized 90th percentile of HbA1c: root-mean-square error divided by the survey's design-based standard error. We then imposed known trends on the same records and measured the share that survived.

**Results.** The real change was {{real:pair=primary&cell=real&stat=p90/real|s2}} percentage points (95% CI {{real:pair=primary&cell=real&stat=p90/lo|f2}} to {{real:pair=primary&cell=real&stat=p90/hi|f2}}). Distortion was {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_res_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio_hi|f2}}) standard errors with separate trees and {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_res_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio_hi|f2}}) with conditioned trees; an ideal generator gave {{real:pair=primary&cell=ideal&stat=p90/ratio|f2}}. Neither was biased on average. Of an imposed 0.2-point trend, separate trees kept {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) and conditioned trees {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_hi|f2}}). Giving only the HbA1c model one tree per cycle restored {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_hi|f2}}). Usual fidelity measures barely differed between designs. Ignoring the survey weights doubled the apparent change.

**Conclusions.** With the primary method, one synthetic copy added more error to a modest trend than the survey's own sampling; weighted fitting added about as much. Generators given survey round as one column among many can shrink a trend that other variables do not explain, and routine checks may miss it. Producers should model key outcomes by round, use the weights and report the between-round contrast.

## Introduction

Synthetic data are artificial records drawn from a model of real ones. They are promoted as a way to share health data with less risk to privacy, and they are judged mostly by how well they match the real data on single variables, on correlations and on the performance of prediction models [@yan2022; @drechsler2024; @comedbench2026]. Good scores on such measures can coexist with distorted relationships [@realistic2026] and poorly reproduced extreme values [@tail2026].

Health surveys are repeated largely so that change can be measured. Whether synthetic versions keep that change is a separate question from whether they resemble the survey. A change between rounds is a small difference between two large and similar populations. A generator can describe both populations well and still lose the difference.

Two choices could matter. The first is how the generator learns about time. It can be trained on each round separately, or once on all rounds with the round as one more column. The second option is convenient and uses more data for each model, but a flexible model that sees a group indicator among many predictors may give it little weight. This is known from the estimation of treatment effects, where a single model that includes treatment as an ordinary feature can shrink the effect toward zero [@kunzel2019]. The second choice is whether the survey weights are used. Surveys such as the National Health and Nutrition Examination Survey (NHANES) sample some groups more heavily, and the sampling plan changes from round to round.

Work on time in synthetic health data concerns mainly repeated measurements within patients [@longreview; @longmetrics]. We found one large evaluation over calendar time: COVID-19 epidemic curves from 1.8 million tests looked alike in original and synthetic records [@thomas2022]. Those changes were very large. One recent study of augmented panel data scored generators on how well they kept slopes before an intervention, without survey weights as far as we could see [@ctgandid]. Methods for synthesizing surveys with complex designs exist [@mathur2024; @rands2025; @informative2026], but in what we read they were evaluated at one point in time. A replication of six epidemiological studies with synthetic data was broadly successful [@kapar2026]; its abstract does not mention change between survey rounds. In our search we found no study that measured the error added by synthesis to a survey-weighted change against that change's own sampling error, or that imposed a known trend and measured how much survived.

We asked three questions. Is the error that synthesis adds to a between-cycle change larger than the survey's sampling error? What share of a known trend survives when the generator is trained separately by cycle or given cycle as a column? Would the usual fidelity checks reveal a loss?

## Methods

An internal protocol and analysis plan, with the main code, were committed to a version-controlled repository before the analysis. They were not publicly registered. All code had been developed on two other cycles (2009–2012), and the hypotheses were informed by that pilot. Deviations are listed in the protocol. Two were programming faults, found on inspection and corrected: a seed error made the first run of the known-trend experiment useless, and the copula handled tied values wrongly. The affected analyses were rerun in full.

### Data and choice of cycles

We used public NHANES files for examined adults aged 20 years or older. Cycles were chosen from laboratory documentation, not from results. The Centers for Disease Control and Prevention (CDC) documents an unexplained upward shift in HbA1c in 2007–2010. The laboratory moved between 2011–2012 and 2013–2014. The 2017–March 2020 file contains the 2017–2018 participants, and CDC states that its later part cannot be analyzed alone. During August 2021–August 2023 the instrument was replaced, and the old one read 2.3% higher on average, about 0.14 percentage points at an HbA1c of 6%. CDC judged that no adjustment was needed, but this is as large as the changes of interest here. From 2013 to 2018 one laboratory and one main instrument were used. The primary pair was therefore 2013–2014 and 2017–2018. The two shorter intervals through 2015–2016 were secondary.

A further secondary pair, 2005–2006 and 2007–2008, was included because of the documented shift [@advisory2012]. It serves as a real example of a change that patient characteristics are unlikely to explain.

Ten variables were synthesized: sex, race and ethnicity, age, education, body mass index, current smoking, diagnosed diabetes, systolic blood pressure, total cholesterol and HbA1c. We used complete records with a positive examination weight: {{flow:H/complete|i}} of {{flow:H/examined|i}} adults in 2013–2014 and {{flow:J/complete|i}} of {{flow:J/examined|i}} in 2017–2018.

### Estimand and sampling error

The estimand was the later-minus-earlier change in the 90th percentile of HbA1c, weighted and age-standardized to the 2000 US population in three age groups [@klein2001]. HbA1c is recorded to 0.1 point, so each value was spread evenly over its rounding interval before the percentile was read from the cumulative distribution. The same function was applied to real and synthetic records. The design-based standard error came from 1,000 replicates of a rescaled bootstrap that resamples primary sampling units within strata [@raowu1988].

### Generators

The primary generator was a sequence of classification and regression trees, the approach used by the synthpop package [@nowok2016]. Each variable is modeled from those before it, and synthetic values are drawn from the real values in the matching leaf (minimum five records). HbA1c came last. We also used an adversarial random forest [@watson2023], in our own implementation that draws observed values within leaves; a Gaussian copula, a simple model that describes dependence through correlations and keeps each variable's overall distribution; and two neural generators, TVAE and CTGAN [@xu2019], at 100 training epochs and otherwise default settings. Nothing was tuned.

In the **separate** design one generator was trained per cycle. In the **conditioned** design one generator was trained on both cycles, with cycle as the first column and available to every later model. Synthetic files had the same number of records per cycle as the real file.

Weights were handled in four ways. In the primary version the generator was trained on a random draw of records in proportion to their weights, a simplified form of a published approach [@mathur2024], and the synthetic file was analyzed without weights. The alternatives were weighted trees, synthesis of the weight as an additional column that was then used in the analysis, and ignoring the weights altogether.

### Real cycles: primary outcome

We generated 500 synthetic files for each primary design and 200 or fewer for the others. Distortion is the synthetic minus the real change. The primary outcome was its root mean square divided by the design-based standard error of the real change. A value above 1 means that synthesis adds more error than the survey's sampling did. Intervals reflect the finite number of synthetic files, with the standard error held fixed. For comparison we used an ideal generator with no model error: a random draw from the weighted real records.

### Known-trend experiment

The true change in the US population is unknown, so real cycles alone cannot show whether a generator loses trends. We therefore pooled the two primary cycles and, within every stratum, split the primary sampling units at random between two artificial periods. The expected change is then zero. In the later period we raised HbA1c by nothing at the median, by *d* at the 90th percentile, in proportion between and above, and by at most 2*d*, with *d* of 0, 0.1, 0.2 and 0.4 points. We did this for 100 random splits, and every generator saw the same files. **Transmission** is the mean response of the synthetic change to the imposed trend divided by the mean response of the real change; 1 means that the whole trend survives. To limit noise it was measured in synthetic files five times the original size. The error of a single file of original size was measured against the known population change. Intervals come from resampling the 100 splits. We also varied the trees: larger leaves, HbA1c placed first, and one HbA1c tree per cycle with all other models shared.

### Fidelity checks and further analyses

For 50 of these files with a 0.2-point trend we compared synthetic records with an independent weighted draw of the real ones. The measures were Kolmogorov-Smirnov distances for each variable, differences in correlations, and how well a random forest could tell real from synthetic (area under the curve, 0.5 meaning that it could not).

Two analyses were added after results had been seen. One examined what the added error consisted of. The other withheld cycle from the HbA1c model only, to see how much of the real change the other variables carried.

All results were descriptive apart from the primary outcome. The main results were recomputed with separately written code, including a different variance method and a different tree algorithm. A perfect generator and one with scrambled cycle labels were tested as known answers.

## Results

### Real cycles

The 90th percentile was {{flow:H/weighted/p90|f2}}% in 2013–2014 and {{flow:J/weighted/p90|f2}}% in 2017–2018, a change of {{real:pair=primary&cell=real&stat=p90/real|s3}} points (standard error {{real:pair=primary&cell=real&stat=p90/se|f3}}; 95% CI {{real:pair=primary&cell=real&stat=p90/lo|f3}} to {{real:pair=primary&cell=real&stat=p90/hi|f3}}).

With separate trees the distortion of this change was {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_res_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio_hi|f2}}) standard errors, and with conditioned trees {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_res_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio_hi|f2}}) (Table 1, Figure 1). Both intervals lie above 1. We had predicted values below 1. An ideal generator, whose only error is that of drawing a finite sample, gave {{real:pair=primary&cell=ideal&stat=p90/ratio|f2}} ({{real:pair=primary&cell=ideal&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=ideal&stat=p90/ratio_hi|f2}}).

The error was scatter, not a shift. Mean distortion was {{real:pair=primary&cell=cart_res_sep&stat=p90/bias|s3}} ({{real:pair=primary&cell=cart_res_sep&stat=p90/bias_lo|s3}} to {{real:pair=primary&cell=cart_res_sep&stat=p90/bias_hi|s3}}) points for separate and {{real:pair=primary&cell=cart_res_cond&stat=p90/bias|s3}} ({{real:pair=primary&cell=cart_res_cond&stat=p90/bias_lo|s3}} to {{real:pair=primary&cell=cart_res_cond&stat=p90/bias_hi|s3}}) for conditioned trees. But a user receives one file, not the average of 500. The direction of change was reversed in {{real:pair=primary&cell=cart_res_sep&stat=p90/wrong_sign|p1}}% and {{real:pair=primary&cell=cart_res_cond&stat=p90/wrong_sign|p1}}% of files, against {{real:pair=primary&cell=ideal&stat=p90/wrong_sign|p1}}% for the ideal generator. For the smaller change from 2013–2014 to 2015–2016 ({{real:pair=early&cell=real&stat=p90/real|s3}}) it was reversed in {{real:pair=early&cell=cart_res_sep&stat=p90/wrong_sign|p1}}% and {{real:pair=early&cell=cart_res_cond&stat=p90/wrong_sign|p1}}%.

**Table 1. Synthetic versions of the change in the 90th percentile of HbA1c, 2013–2014 to 2017–2018.** The real change was {{real:pair=primary&cell=real&stat=p90/real|s3}} points. Relative error is root-mean-square distortion divided by the design-based standard error; 95% intervals reflect the number of synthetic files.

| Generator and use of weights | Design | Files | Mean distortion (points) | Relative error (95% interval) |
|---|---|---|---|---|
| Ideal: weighted random draw | none | {{real:pair=primary&cell=ideal&stat=p90/n|i}} | {{real:pair=primary&cell=ideal&stat=p90/bias|s3}} | {{real:pair=primary&cell=ideal&stat=p90/ratio|f2}} ({{real:pair=primary&cell=ideal&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=ideal&stat=p90/ratio_hi|f2}}) |
| **Trees, weighted draw (primary)** | Separate | {{real:pair=primary&cell=cart_res_sep&stat=p90/n|i}} | {{real:pair=primary&cell=cart_res_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_res_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_res_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=cart_res_cond&stat=p90/n|i}} | {{real:pair=primary&cell=cart_res_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_res_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_res_cond&stat=p90/ratio_hi|f2}}) |
| Trees, weighted fit | Separate | {{real:pair=primary&cell=cart_fit_sep&stat=p90/n|i}} | {{real:pair=primary&cell=cart_fit_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_fit_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_fit_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_fit_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=cart_fit_cond&stat=p90/n|i}} | {{real:pair=primary&cell=cart_fit_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_fit_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_fit_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_fit_cond&stat=p90/ratio_hi|f2}}) |
| Trees, weight synthesized | Separate | {{real:pair=primary&cell=cart_col_sep&stat=p90/n|i}} | {{real:pair=primary&cell=cart_col_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_col_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_col_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_col_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=cart_col_cond&stat=p90/n|i}} | {{real:pair=primary&cell=cart_col_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_col_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_col_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_col_cond&stat=p90/ratio_hi|f2}}) |
| Trees, weights ignored | Separate | {{real:pair=primary&cell=cart_ign_sep&stat=p90/n|i}} | {{real:pair=primary&cell=cart_ign_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_ign_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_ign_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_ign_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=cart_ign_cond&stat=p90/n|i}} | {{real:pair=primary&cell=cart_ign_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=cart_ign_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=cart_ign_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=cart_ign_cond&stat=p90/ratio_hi|f2}}) |
| Adversarial forest | Separate | {{real:pair=primary&cell=arf_res_sep&stat=p90/n|i}} | {{real:pair=primary&cell=arf_res_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=arf_res_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=arf_res_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=arf_res_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=arf_res_cond&stat=p90/n|i}} | {{real:pair=primary&cell=arf_res_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=arf_res_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=arf_res_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=arf_res_cond&stat=p90/ratio_hi|f2}}) |
| Gaussian copula | Separate | {{real:pair=primary&cell=copula_res_sep&stat=p90/n|i}} | {{real:pair=primary&cell=copula_res_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=copula_res_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=copula_res_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=copula_res_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=copula_res_cond&stat=p90/n|i}} | {{real:pair=primary&cell=copula_res_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=copula_res_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=copula_res_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=copula_res_cond&stat=p90/ratio_hi|f2}}) |
| TVAE | Separate | {{real:pair=primary&cell=TVAE_res_sep&stat=p90/n|i}} | {{real:pair=primary&cell=TVAE_res_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=TVAE_res_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=TVAE_res_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=TVAE_res_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=TVAE_res_cond&stat=p90/n|i}} | {{real:pair=primary&cell=TVAE_res_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=TVAE_res_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=TVAE_res_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=TVAE_res_cond&stat=p90/ratio_hi|f2}}) |
| CTGAN | Separate | {{real:pair=primary&cell=CTGAN_res_sep&stat=p90/n|i}} | {{real:pair=primary&cell=CTGAN_res_sep&stat=p90/bias|s3}} | {{real:pair=primary&cell=CTGAN_res_sep&stat=p90/ratio|f2}} ({{real:pair=primary&cell=CTGAN_res_sep&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=CTGAN_res_sep&stat=p90/ratio_hi|f2}}) |
| | Conditioned | {{real:pair=primary&cell=CTGAN_res_cond&stat=p90/n|i}} | {{real:pair=primary&cell=CTGAN_res_cond&stat=p90/bias|s3}} | {{real:pair=primary&cell=CTGAN_res_cond&stat=p90/ratio|f2}} ({{real:pair=primary&cell=CTGAN_res_cond&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=CTGAN_res_cond&stat=p90/ratio_hi|f2}}) |

![**Figure 1. The change in the 90th percentile of HbA1c in synthetic files.** Symbols are means and bars hold the central 95% of synthetic files. The solid line is the real change and the gray band its 95% confidence interval. Neural generators are not shown because their errors exceed the scale (Table 1).](../07_Figures/figure1.png)

Post hoc, drawing at random twice from the real records, with no model at all, gave a relative error of {{real:pair=primary&cell=ideal2&stat=p90/ratio|f2}} ({{real:pair=primary&cell=ideal2&stat=p90/ratio_lo|f2}} to {{real:pair=primary&cell=ideal2&stat=p90/ratio_hi|f2}}). Most of the excess over the ideal generator therefore came from training on a random draw and then drawing again. Synthetic files ten times larger reduced the relative error to {{real:pair=primary&cell=cart_res_sep_x10&stat=p90/ratio|f2}} (separate) and {{real:pair=primary&cell=cart_res_cond_x10&stat=p90/ratio|f2}} (conditioned), not to zero, because each training draw stays fixed however many records are generated. Weighted fitting, which avoids that draw, reduced the scatter but left mean distortions of {{real:pair=primary&cell=cart_fit_sep&stat=p90/bias|s3}} and {{real:pair=primary&cell=cart_fit_cond&stat=p90/bias|s3}} points in this sample.

The two neural generators gave much larger errors at the settings we used: {{real:pair=primary&cell=TVAE_res_sep&stat=p90/ratio|f1}} and {{real:pair=primary&cell=TVAE_res_cond&stat=p90/ratio|f1}} standard errors for TVAE and {{real:pair=primary&cell=CTGAN_res_sep&stat=p90/ratio|f1}} and {{real:pair=primary&cell=CTGAN_res_cond&stat=p90/ratio|f1}} for CTGAN, from 12 and 8 files per design. We did not include them in the known-trend experiment.

### Survey weights

Ignoring the weights changed the answer more than any other choice of tree method. In the real records the unweighted change was {{real:pair=primary&cell=real&stat=p90/unweighted|s3}} points, twice the weighted one, a difference of {{summary:unweighted_shift_se/primary|f1}} standard errors. Synthetic files trained without weights came close to this wrong value ({{real:pair=primary&cell=cart_ign_sep&stat=p90/mean_syn|s3}} with separate trees). The share of non-Hispanic White adults fell from {{flow:H/race_unweighted/3|p0}}% to {{flow:J/race_unweighted/3|p0}}% of the records but only from {{flow:H/race/3|p0}}% to {{flow:J/race/3|p0}}% of the weighted population, so part of the unweighted change reflects who was sampled. For 2005–2008 the weights mattered less ({{summary:unweighted_shift_se/assay|f1}} standard errors), contrary to our expectation.

### Known trends

Separate trees passed on the whole of an imposed trend; conditioned trees did not (Table 2, Figure 2). For a 0.2-point trend, transmission was {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) and {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_hi|f2}}), a difference of {{summary:cond_minus_sep/cart/0.2/diff|s2}} ({{summary:cond_minus_sep/cart/0.2/ci|s2}}). We had predicted that the interval for conditioned trees would lie below 0.8; its upper limit equals that value to two decimals, so this prediction is unresolved. The loss tended to be larger for smaller trends: conditioned trees kept {{known:cell=cart_res_cond&stat=p90&delta=0.1/trans|f2}} of a 0.1-point trend and {{known:cell=cart_res_cond&stat=p90&delta=0.4/trans|f2}} of a 0.4-point one.

**Table 2. Share of an imposed trend in the 90th percentile that survived synthesis (95% interval).** 100 random splits of the survey.

| Generator | Design | 0.1 point | 0.2 point | 0.4 point |
|---|---|---|---|---|
| **Trees, weighted draw (primary)** | Separate | {{known:cell=cart_res_sep&stat=p90&delta=0.1/trans|f2}} ({{known:cell=cart_res_sep&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_sep&stat=p90&delta=0.4/trans|f2}} ({{known:cell=cart_res_sep&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=cart_res_sep&stat=p90&delta=0.4/trans_hi|f2}}) |
| | Conditioned | {{known:cell=cart_res_cond&stat=p90&delta=0.1/trans|f2}} ({{known:cell=cart_res_cond&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_res_cond&stat=p90&delta=0.4/trans|f2}} ({{known:cell=cart_res_cond&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=cart_res_cond&stat=p90&delta=0.4/trans_hi|f2}}) |
| Trees, HbA1c split by cycle | Conditioned | {{known:cell=cartout_res_cond&stat=p90&delta=0.1/trans|f2}} ({{known:cell=cartout_res_cond&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cartout_res_cond&stat=p90&delta=0.4/trans|f2}} ({{known:cell=cartout_res_cond&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p90&delta=0.4/trans_hi|f2}}) |
| Trees, weighted fit | Separate | {{known:cell=cart_fit_sep&stat=p90&delta=0.1/trans|f2}} ({{known:cell=cart_fit_sep&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=cart_fit_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_fit_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_sep&stat=p90&delta=0.4/trans|f2}} ({{known:cell=cart_fit_sep&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=cart_fit_sep&stat=p90&delta=0.4/trans_hi|f2}}) |
| | Conditioned | {{known:cell=cart_fit_cond&stat=p90&delta=0.1/trans|f2}} ({{known:cell=cart_fit_cond&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=cart_fit_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cart_fit_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=cart_fit_cond&stat=p90&delta=0.4/trans|f2}} ({{known:cell=cart_fit_cond&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=cart_fit_cond&stat=p90&delta=0.4/trans_hi|f2}}) |
| Trees, minimum leaf 50 | Separate | {{known:cell=leaf50_res_sep&stat=p90&delta=0.1/trans|f2}} ({{known:cell=leaf50_res_sep&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=leaf50_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_sep&stat=p90&delta=0.4/trans|f2}} ({{known:cell=leaf50_res_sep&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=leaf50_res_sep&stat=p90&delta=0.4/trans_hi|f2}}) |
| | Conditioned | {{known:cell=leaf50_res_cond&stat=p90&delta=0.1/trans|f2}} ({{known:cell=leaf50_res_cond&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=leaf50_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=leaf50_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=leaf50_res_cond&stat=p90&delta=0.4/trans|f2}} ({{known:cell=leaf50_res_cond&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=leaf50_res_cond&stat=p90&delta=0.4/trans_hi|f2}}) |
| Adversarial forest | Separate | {{known:cell=arf_res_sep&stat=p90&delta=0.1/trans|f2}} ({{known:cell=arf_res_sep&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=arf_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=arf_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_sep&stat=p90&delta=0.4/trans|f2}} ({{known:cell=arf_res_sep&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=arf_res_sep&stat=p90&delta=0.4/trans_hi|f2}}) |
| | Conditioned | {{known:cell=arf_res_cond&stat=p90&delta=0.1/trans|f2}} ({{known:cell=arf_res_cond&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=arf_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=arf_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=arf_res_cond&stat=p90&delta=0.4/trans|f2}} ({{known:cell=arf_res_cond&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=arf_res_cond&stat=p90&delta=0.4/trans_hi|f2}}) |
| Gaussian copula | Separate | {{known:cell=copula_res_sep&stat=p90&delta=0.1/trans|f2}} ({{known:cell=copula_res_sep&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=copula_res_sep&stat=p90&delta=0.2/trans|f2}} ({{known:cell=copula_res_sep&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_sep&stat=p90&delta=0.4/trans|f2}} ({{known:cell=copula_res_sep&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=copula_res_sep&stat=p90&delta=0.4/trans_hi|f2}}) |
| | Conditioned | {{known:cell=copula_res_cond&stat=p90&delta=0.1/trans|f2}} ({{known:cell=copula_res_cond&stat=p90&delta=0.1/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=p90&delta=0.1/trans_hi|f2}}) | {{known:cell=copula_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=copula_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=p90&delta=0.2/trans_hi|f2}}) | {{known:cell=copula_res_cond&stat=p90&delta=0.4/trans|f2}} ({{known:cell=copula_res_cond&stat=p90&delta=0.4/trans_lo|f2}} to {{known:cell=copula_res_cond&stat=p90&delta=0.4/trans_hi|f2}}) |

![**Figure 2. Imposed and synthetic trends.** The dotted line marks full transmission. Bars are 95% intervals from 100 random splits of the survey.](../07_Figures/figure2.png)

The size of the loss depended on the model. Larger leaves made it worse: with at least 50 records per leaf, {{known:cell=leaf50_res_cond&stat=p90&delta=0.2/trans|f2}} of a 0.2-point trend survived (Figure 3a). The copula, which can represent a change only as a shift of the whole distribution, kept {{known:cell=copula_res_cond&stat=p90&delta=0.2/trans|f2}}. For the same reason it exaggerated the real change at the 90th percentile (Table 1), where the whole distribution had moved. The adversarial forest lost little: the difference between its two designs was {{summary:cond_minus_sep/arf/0.2/diff|s2}} ({{summary:cond_minus_sep/arf/0.2/ci|s2}}) at 0.2 points and {{summary:cond_minus_sep/arf/0.4/diff|s2}} ({{summary:cond_minus_sep/arf/0.4/ci|s2}}) at 0.4 points. When the weights were ignored, separate trees returned more than the whole trend ({{known:cell=cart_ign_sep&stat=p90&delta=0.2/trans|f2}}), because the unweighted sample contains more people from groups with high values.

Two small changes repaired the conditioned trees. Growing one HbA1c tree per cycle, with every other model shared, restored transmission to {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=cartout_res_cond&stat=p90&delta=0.2/trans_hi|f2}}). Placing HbA1c first in the sequence, where cycle is its only predictor, gave {{known:cell=early_res_cond&stat=p90&delta=0.2/trans|f2}} ({{known:cell=early_res_cond&stat=p90&delta=0.2/trans_lo|f2}} to {{known:cell=early_res_cond&stat=p90&delta=0.2/trans_hi|f2}}).

Shrinkage could help when there is no trend to lose, and it helped a little. With no true change, the root-mean-square error of one synthetic file was {{known:cell=cart_res_cond&stat=p90&delta=0/rmse_release|f3}} points with conditioned and {{known:cell=cart_res_sep&stat=p90&delta=0/rmse_release|f3}} with separate trees, against {{known:cell=cart_res_sep&stat=p90&delta=0/rmse_real|f3}} in the real sample. With a true change of 0.4 points it was {{known:cell=cart_res_cond&stat=p90&delta=0.4/rmse_release|f3}} and {{known:cell=cart_res_sep&stat=p90&delta=0.4/rmse_release|f3}} (Figure 3b).

![**Figure 3. What changes the loss, and what it costs.** (a) Share of a 0.2-point trend that survives, by model choice, with 95% intervals. HbA1c split by cycle exists only for the conditioned design. (b) Error of the estimated change against the known population change, for the real sample and for one synthetic file of the same size.](../07_Figures/figure3.png)

### Why the real change survived and the imposed one did not

Conditioned trees showed no mean loss at the 90th percentile in the primary pair but lost part of an imposed trend. A post hoc analysis suggests why. When cycle was withheld from the HbA1c model, synthetic files still showed a change of {{summary:carried/primary/p90/change|s3}} points, {{summary:carried/primary/p90/share|p0}}% of the real one. Other recorded variables, among them diagnosed diabetes ({{flow:H/desc/dxdm|p1}}% to {{flow:J/desc/dxdm|p1}}%) and body mass index, carried it. The imposed trend acted on HbA1c alone and had no such carrier.

The 2005–2008 pair is a real case of the second kind. The other variables carried only {{summary:carried/assay/p90/share|p0}}% of its {{real:pair=assay&cell=real&stat=p90/real|s3}}-point change. Here conditioned trees lost part of it (mean distortion {{real:pair=assay&cell=cart_res_cond&stat=p90/bias|s3}} ({{real:pair=assay&cell=cart_res_cond&stat=p90/bias_lo|s3}} to {{real:pair=assay&cell=cart_res_cond&stat=p90/bias_hi|s3}})) and separate trees did not ({{real:pair=assay&cell=cart_res_sep&stat=p90/bias|s3}} ({{real:pair=assay&cell=cart_res_sep&stat=p90/bias_lo|s3}} to {{real:pair=assay&cell=cart_res_sep&stat=p90/bias_hi|s3}})).

### Would the usual checks notice?

With a 0.2-point trend, conditioned trees gave a mean change {{summary:diag_diff/cart/syn/diff|f2}} points from that of separate trees ({{summary:diag_diff/cart/syn/ci|f2}}). The forest that tried to tell real from synthetic did about equally well for both (area under the curve {{diagnostics:cell=cart_res_cond/auc|f3}} and {{diagnostics:cell=cart_res_sep/auc|f3}}). Mean Kolmogorov-Smirnov distance ({{diagnostics:cell=cart_res_cond/ks_mean|f3}} and {{diagnostics:cell=cart_res_sep/ks_mean|f3}}) and mean difference in correlations ({{diagnostics:cell=cart_res_cond/corr_mean|f3}} and {{diagnostics:cell=cart_res_sep/corr_mean|f3}}) were nearly the same. The distance for HbA1c within each cycle showed the copula's failure ({{diagnostics:cell=copula_res_cond/ks_a1c_within|f3}} against {{diagnostics:cell=copula_res_sep/ks_a1c_within|f3}}) but separated the two tree designs only weakly ({{diagnostics:cell=cart_res_cond/ks_a1c_within|f3}} against {{diagnostics:cell=cart_res_sep/ks_a1c_within|f3}}).

### Verification

Separately written code gave a real change of {{validation:real_contrast/check|s3}} points and a jackknife standard error of {{validation:design_se/jackknife|f3}}. Its own trees gave transmission of {{validation:transmission_sep/check|f2}} ({{validation:transmission_sep/check_interval|f2}}) for separate and {{validation:transmission_cond/check|f2}} ({{validation:transmission_cond/check_interval|f2}}) for conditioned designs. A perfect generator scored {{validation:perfect_generator/transmission|f2}} and one with scrambled cycle labels {{validation:cycle_blind_generator/transmission|f2}}.

## Discussion

Two separate problems affect trends in synthetic survey data. The first is noise. One synthetic copy of the original size, made by the primary method, disturbed a modest real change by more than the survey's own standard error. This was mostly the price of drawing at random twice, not a fault of the trees, and it is invisible to a user who treats the synthetic file as if it were the survey. The second is shrinkage. When survey round was one column among many, trees and the copula passed on only part of a trend that acted directly on the outcome. More records do not cure shrinkage.

The mechanism is familiar. A tree splits on the variables that best separate the outcome, and age and diagnosed diabetes predict HbA1c far better than survey round does. Where no split on round occurs, both rounds share the same synthetic values. The same behavior has been described for treatment effects estimated by a single model [@kunzel2019]. What we add is its size for a survey trend, evidence that it depends on whether other variables carry the change, and the finding that common fidelity scores do not reveal it.

That dependence matters for practice. A rise in HbA1c that comes with more diagnosed diabetes and higher body weight can pass through a conditioned generator. A change without a recorded companion, such as a laboratory shift, a new treatment or an unmeasured exposure, is the kind most likely to shrink. It may also be the kind a surveillance system most needs to see.

For those who produce synthetic versions of repeated surveys, our results support three steps. Model the main outcomes separately by round, even if everything else is shared; this cost nothing in our experiment. Use the survey weights: here, ignoring them doubled the apparent change, and the synthetic file reproduced that error. Report the between-round change for key outcomes in real and synthetic data, with the survey's standard error, because general scores may not show its loss. For users, a trend found in one synthetic file is weak evidence unless the producer has reported this comparison. Releasing several synthetic copies with suitable combining rules [@raab2018; @mathur2024] addresses noise. It does not address shrinkage.

### Limitations

We studied one country, one outcome, two survey rounds at a time and ten variables, without missing data. Real releases have hundreds of variables, and more competitors for each split could make shrinkage worse; we did not test this. The imposed trend had one shape and acted on HbA1c alone, which is the unfavorable case. The size of the loss is specific to these models and settings; the adversarial forest lost little, and other designs may lose none. Default settings were used throughout, and the poor results of the neural generators should not be read as their best performance. The adversarial forest was our own version.

The primary outcome depends on a standard error with about 30 degrees of freedom, which is itself uncertain by about 13%, and on training from a weighted random draw. Weighted fitting reduced the relative error to about 1. The public NHANES file stands for the real data. Incomplete records were dropped without adjusting the weights; with all available HbA1c values the real change was {{summary:complete_vs_all|s3}}. We did not assess privacy, and separate generators, trained on fewer people each, could in principle disclose more. Finally, 90th percentiles of HbA1c changed little in these years, and published analyses describe stable diabetes prevalence from 2013 to 2023 [@trends2026]; our real contrast is a test case, not a finding about diabetes.

### Conclusion

A synthetic survey can look right in each round and still understate the change between them. Whether it does depends on how the generator was told about time. Producers can avoid most of the loss by modeling key outcomes by round, and can show that they have done so by reporting the change itself.

## Data availability

NHANES files are public (https://wwwn.cdc.gov/nchs/nhanes/). File addresses and SHA-256 hashes are in the project folder. No individual-level data are redistributed.

## Code availability

All code and replicate-level results are in the project folder. [AUTHOR TO COMPLETE: public repository link and archived DOI]

## Ethics

The study used public, de-identified survey files. [AUTHOR TO CONFIRM: institutional determination on whether review is required]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM: sole author]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the analyses and checks, drafted the manuscript and conducted internal critique under the author's direction. For nearly all cited papers the system saw only the abstract or bibliographic record. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

{{REFERENCES}}
