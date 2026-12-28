---
title: "Rebuilding treatment effects from ClinicalTrials.gov results by fixed rules: how often it works, how often it matches the sponsor's own estimate, and where it fails"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Reconstruction of binary treatment effects from structured registry results: a cross-sectional study. (2) Which arm is the reference? Errors in automatic extraction of trial effects from ClinicalTrials.gov.

**Keywords:** ClinicalTrials.gov; meta-analysis; data extraction; randomized trials; trial registries; relative effect measures

## Abstract

**Objective.** To measure how often a treatment effect can be rebuilt from the structured results on ClinicalTrials.gov by fixed rules, how often it agrees with the sponsor's posted estimate, and why it fails.

**Methods.** We studied completed two-arm parallel randomized trials with posted results whose first primary outcome was a count or percentage of participants. Rules were written on a random development set, frozen, and applied to 6,929 separate eligible trials. The primary quantity was the proportion with a reconstructable effect: a 2×2 table and an identified comparator. Reconstructions were compared with posted estimates not described as adjusted.

**Results.** The effect was reconstructable in 3,984 trials (57.5%; 95% CI 56.3 to 58.7). The main obstacles were several result rows (14.9%) and arms that could not be told apart as treatment and comparator (12.3%). Only 350 reconstructed trials had a comparable posted estimate; 72.3% (95% CI 67.4 to 76.7) agreed within rounding. In 7.9% of trials with an identifiable value, the sponsor's estimate ran in the opposite direction. Taking the first listed group as the treatment would have reversed 22.6% of effects, with a median error of 13 percentage points.

**Conclusion.** Fixed rules recover an effect in just over half of eligible trials. Direction is the most consequential hazard and must be read from the arm definitions. No person has yet verified the reconstructions; a blinded sample of 60 trials has been prepared for this.

## Introduction

Many trials must post their results on ClinicalTrials.gov, in a format with separate fields for groups, denominators, outcome values and statistical analyses [1]. The record can be read by a program without interpreting an article. For systematic reviewers this is attractive. Extracting data by hand is slow, and published error rates reach 50% [2]. The errors matter: in one study of meta-analyses of standardized mean differences, 37% contained at least one trial whose result could not be replicated, and wrong signs were among the common causes [3]. A recent review of diagnostic meta-analyses found similar problems, including data matched to the wrong groups [4].

Several tools already make registry data easier to use. The AACT database splits each record into tables [5]. EXACT exports outcome data for a chosen trial, and in a test on three systematic reviews it reproduced 83.3% of 24 outcomes that could be reproduced from articles [6]. In that tool, the user decides which groups to compare. Language models are now being tested for extraction from articles, with results from 96% accuracy for mixed items in a small study to 57% to 71% for event counts in another [7,8]. In the largest evaluation we found, the most common error was putting a value in the wrong field [9].

Other work has compared the registry with outside sources. Primary outcome values differed from the publication in 20% of 110 early trials [10], while agreement with regulatory documents was better [11]. We found no study that asked a simpler question: is the record sufficient, by itself and without human judgement, to calculate the effect, and does the result agree with the effect the sponsor posted in the same record?

We examined this for binary outcomes in two-arm trials, the simplest case. We were particularly interested in two details that a program can easily get wrong without any warning: which arm is the reference, and which denominator applies.

## Materials and Methods

### Design and data

This is a cross-sectional study of registry records. The protocol was written and dated before the evaluation results were produced. It is an internal document and was not publicly registered. Its timing rests on our own file record, because it entered version control together with the results.

We downloaded every completed, interventional, randomized, parallel-group trial with posted results from the ClinicalTrials.gov interface (version 2) on 28 December 2026 (data of 22 December 2026; 34,535 records) and kept the 24,090 with exactly two registered arms. A hash of the trial number assigned about 15% to a development set (3,644) and the rest to the evaluation set (20,446). Rules were written and revised by reading development trials only, then frozen. Evaluation trials were not inspected until the frozen rules had been run.

### Eligibility

We used the first listed primary outcome of each trial. It was eligible if data were posted and the outcome was a count, percentage or proportion of participants with no more than two categories. Means, event rates and counts of events were excluded.

### Reconstruction rules

*Table.* Exactly two result groups were required, after removal of totals, and either one row of results or two complementary rows. Several rows, for example several time points, were treated as ambiguous because choosing one needs judgement. Denominators had to be participants. Counts had to be whole numbers no larger than the denominator. For percentages, we listed every whole number of events that rounds to the posted percentage. If none did, the trial failed; if several did, the nearest was used and the range was kept. Percentages described as survival-analysis estimates were not converted.

*Comparator.* Result groups were matched to registered arms by their wording. Arms registered as no intervention, placebo or sham ranked as comparator ahead of active comparators, followed by other and experimental arms. When types did not separate the arms, a word such as "placebo", "control" or "usual care" in one title decided. A conflict or lack of information was a failure. The sponsor's analyses were never used to choose the comparator.

*Effects.* We calculated treatment versus comparator: the risk difference with Newcombe's interval [12], and the relative risk and odds ratio with intervals on the log scale, adding 0.5 to each cell if one was zero.

### Comparison with the posted estimate

Sponsors may post analyses with each outcome. We compared our result with the first posted risk difference, relative risk or odds ratio for the same two groups if the method was a simple test, such as chi-squared or Fisher's exact test, or was not stated, and nothing in the text indicated adjustment or stratification. Agreement meant the same direction and a difference within half a unit of the last posted decimal, allowing for the range of event counts. We separately counted values that agreed after swapping the arms. Remaining differences were called close if within 1 percentage point, or 5% for ratios.

Regression and Mantel-Haenszel analyses with no stated adjustment, and analyses stated to be adjusted or stratified, are reported separately. They estimate something else, so a difference is not an error. Time-to-event estimates were not compared.

The posted estimate is not a reference standard. Agreement shows that two parts of a record are consistent, not that either is correct.

### Outcomes and analysis

The single primary quantity was the proportion of eligible evaluation trials with a reconstructable effect. We give Wilson 95% confidence intervals and, because organizations register many trials, an interval from resampling organizations. All other results are descriptive, without hypothesis tests.

Three analyses addressed likely errors in automatic extraction: treating the first listed group as the treatment; using the number of participants who started the trial instead of the number analysed; and assuming that an outcome title shows whether the event is good or bad, which we judged from a word list. We also tested whether posted confidence limits for the risk difference matched the Wald, continuity-corrected Wald, Newcombe, Agresti-Caffo or Miettinen-Nurminen [13] method, and those for ratios the usual log method.

Analyses added after the results were seen are marked *post hoc*.

### Checks

A second program, written separately by the same AI system from the protocol, recalculated tables, comparators, the primary result and agreement for the same eligible trials. The original program was also given 33 cases with known answers or deliberate faults, real estimates exchanged at random between trials, and real percentages with altered denominators.

An AI system read the full record of 30 randomly chosen trials without agreement, all 21 reversals, 100 randomly chosen comparator assignments and 100 excluded outcomes. It was not blinded. **No person has verified any reconstruction.** We have prepared a form for 60 trials, stratified by result, that does not show our answers, with a separate key. That verification is pending.

## Results

### How often an effect could be rebuilt

Of 20,446 two-arm evaluation trials, 6,929 were eligible. Most of the others (13,213) had a primary outcome that was not a count or percentage of participants, usually a mean.

The effect was reconstructable in 3,984 of 6,929 trials, or 57.5% (95% CI 56.3 to 58.7; 55.1 to 59.8 when organizations were resampled). The development set gave 58.5%. A 2×2 table was available in 69.8%, and the comparator could be identified in 82.4% of those.

Figure 1 shows the obstacles. Ambiguous reporting, meaning several result rows or more than two groups, accounted for 19.5% of eligible trials. In 12.3% there was a table but no way to tell which arm was the comparator, mostly because both arms were registered with the same type and neither title contained a control word. In many of these trials, such as comparisons of two active treatments, there may be no natural reference. Denominator problems affected 3.8%, and one trial had an impossible count.

![**Figure 1. What happened to 6,929 eligible trials.** Each trial is counted once, at the first rule it failed.](../07_Figures/figure1.png)

Results posted in the field for participant counts were reconstructable more often (65.1%) than those posted as a general number (51.9%). Of trials reporting percentages with two groups and one row, 11.3% could not be converted, usually because no whole number of participants gives the posted percentage. *Post hoc*, among the 184 trials with impossible percentages, the number who started the trial explained both arms in 4.3%, so the true denominator could not simply be looked up. When conversion succeeded, the count was unique in all but 78 of 923 trials.

### Agreement with the posted estimate

Comparable estimates were scarce. Of the 3,984 reconstructed trials, 56.4% posted no statistical analysis of the outcome and 14.0% posted a test without an estimate. Only 350 (8.8%) had a comparable one.

Of these, 253 (72.3%; 95% CI 67.4 to 76.7) agreed within rounding, and 78.0% did so if the direction was ignored (Table 1, Figures 2 and 3). Agreement was higher for risk differences than for odds ratios. Another 36 were close, and 31 (8.9%) differed by more. Among differences not explained by direction, outcome or measure, the median was 0.15 percentage points for risk differences and a factor of 1.09 for ratios, but one in ten exceeded 5.6 points or a factor of 1.7.

**Table 1. Agreement between reconstructed and posted estimates**

| Posted analysis | Trials | Agrees, same direction, % (95% CI) | Agrees, either direction, % |
|---|---|---|---|
| **Comparable (main analysis)** | 350 | 72.3 (67.4 to 76.7) | 78.0 |
| Risk difference | 215 | 78.1 (72.1 to 83.1) | 84.7 |
| Relative risk | 70 | 70.0 (58.5 to 79.5) | 71.4 |
| Odds ratio | 65 | 55.4 (43.3 to 66.8) | 63.1 |
| **By stated method** | | | |
| Simple method named | 239 | 74.1 (68.2 to 79.2) | 82.0 |
| Method not stated | 114 | 67.5 (58.5 to 75.4) | 69.3 |
| **Not comparable, for information** | | | |
| Model or Mantel-Haenszel, adjustment not stated | 238 | 37.0 (31.1 to 43.3) | 42.0 |
| Stated to be adjusted or stratified | 296 | 28.7 (23.9 to 34.1) | 30.7 |

*A trial can contribute to more than one stated-method row if it posted more than one analysis; the main analysis uses one per trial.*

![**Figure 2. Agreement by type of posted analysis.** The two lower rows are not expected to agree, because those analyses estimate a different quantity. Unlabelled segments are below 5%.](../07_Figures/figure2.png)

![**Figure 3. Reconstructed and posted estimates in the main analysis.** Solid line, equality; dotted line, equality after swapping the arms. Five of the 350 trials are not shown because the ratio was undefined or the posted ratio was not positive.](../07_Figures/figure3.png)

Posted 95% confidence limits matched one of the standard methods in 64.3% of 235 trials. For risk differences several methods were in use, most often the Wald interval (33.3%), so an interval may differ from the reconstruction even when the estimate is identical.

### Why estimates disagreed

Table 2 gives the causes assigned by the AI system after reading 30 records. In ten the record did not contain enough information to decide. Six gave signs of a model or design feature that the method field did not declare, such as randomization of clinics. One was an error of our own rules, which matched the groups to the wrong arms because both arm labels named both drugs. We left the rules unchanged.

**Table 2. Causes of 30 disagreements, AI-reviewed and not verified by a person**

| Cause | Trials |
|---|---|
| Not determinable from the record | 10 |
| Model or design not declared in the method field | 6 |
| Direction reversed | 5 |
| Posted numbers inconsistent with each other | 3 |
| Rounding before calculation | 2 |
| Different measure or opposite outcome | 2 |
| Different analysis population | 1 |
| Error in our rules | 1 |

### Direction

Where the posted value could be identified and was not null, it ran comparator versus treatment in 21 of 265 trials (7.9%; 95% CI 5.2 to 11.8). On reading, one of these proved to be the rule error described above. A few records stated the order in free text, for example "placebo minus" the drug; others gave no sign of it. These were not small effects: reading them the wrong way round would misstate the risk difference by a median of 17 percentage points and the odds ratio by a factor of 3.9.

*Post hoc*, we asked what would happen if every posted estimate were taken at face value as treatment versus comparator. In 32 of 340 trials (9.4%) it fell on the opposite side of no effect from the reconstruction.

### What automatic extraction would get wrong

The order of the groups is a poor guide (Table 3). The comparator was listed first in 22.6% of reconstructed trials. A program that takes the first group as the treatment would reverse them all, and in 8.3% of all reconstructed trials the reversed effect would be statistically significant.

**Table 3. Size of errors from two shortcuts**

| | First group taken as treatment | Participants who started used as denominator |
|---|---|---|
| Trials assessed | 3,984 | 3,810 |
| Trials affected, % (95% CI) | 22.6 (21.4 to 24.0) | 49.5 (47.9 to 51.1) |
| Median error in risk difference among those affected, points | 13.1 | 1.0 |
| 90th percentile, points | 71.2 | 8.0 |

*The denominator errors were calculated in the 1,837 affected trials in which no more were analysed than started.*

Denominators behaved differently. The number analysed differed from the number who started in 49.5% of trials, with a median of 6.8% of participants left out. Keeping the same events but dividing by those who started changed the risk difference by more than 1 point in 50.6% of these and by more than 5 points in 17.5%. Statistical significance changed in 6.3%. Neither denominator is wrong; they answer different questions, and the registry does not say what happened to those left out.

Finally, a reconstructed effect does not say who benefited. The outcome title contained a word marking the event as favourable in 35.1% of trials and unfavourable in 25.0%. In the remaining 36.2% with no recognized word and 3.7% with conflicting words, a person would have to decide.

### Checks

The second program found 57.7% of trials reconstructable and 72.0% agreement. The two programs gave the same reconstructable-or-not answer in 6,902 of 6,929 trials, and the same comparator in 3,976 of the 3,978 that both reconstructed. All 33 constructed cases passed. When estimates were exchanged at random between trials, 2.4% agreed by chance. When both denominators were wrongly reduced by 10%, the rounding check rejected 84% of percentage outcomes.

The AI reader agreed with 99 of 100 comparator assignments. In the exception, the result groups were not the trial arms. It judged that 16 of 100 excluded outcomes reported as general numbers were in fact binary outcomes in participants, so the eligibility rules missed some trials with unusual units.

## Discussion

A program following fixed rules could rebuild a treatment effect for 57.5% of two-arm trials with a binary primary outcome on ClinicalTrials.gov. The rest failed mainly because the record offered several candidate results or did not say which arm was the comparator. When the sponsor had posted a comparable estimate, about three in four agreed, and most of the remaining differences were small.

The figure is lower than the reproduction rate reported for EXACT [6], but the tasks differ. There, reviewers had already chosen the trials, outcomes and groups. Our result suggests that these choices, and not the reading of numbers, are what limits automation. A reviewer could resolve many of our failures in seconds by picking a time point or naming the reference arm. Our figure is therefore the share that needs no judgement, not the share of records that are usable.

Direction deserves the most attention. An error in a decimal place is usually small, but a reversed comparison turns benefit into harm and enters a meta-analysis without any warning. Two natural shortcuts both lead there: relying on the order of the groups, and copying the posted estimate. In language-model extraction, too, misplaced values were the leading error [9]. The remedy is cheap. Calculate the effect from the counts, take the comparator from the arm definitions, and compare the result with the posted estimate. If the two agree only after swapping the arms, a person should look.

The denominator check is also useful. A percentage that no whole number of participants can produce shows that the posted denominator, or the percentage, is not what it seems, and the rule needs no outside information. It cannot confirm that a denominator is right, however. It loses power in large trials and with coarsely rounded percentages, and it does not apply to counts.

Three changes to the registry's structured fields would remove much of the difficulty: a field naming the reference group of each analysis, a field stating whether the estimate is adjusted, and a marked primary time point when several are reported. The first two are now sometimes given in free text. Similar checks at submission might also help, since a simple checklist has been associated with better submissions at one center [14].

### Limitations

The most important limitation is that no person has verified the reconstructions. The second program was written by the same AI system from the same protocol, and it took eligibility from the first, so shared mistakes would not be detected. The same system wrote the rules and reviewed the disagreements with the results in view.

Agreement could be assessed in only 9% of reconstructed trials, and these may differ from the others. "Not adjusted" can only mean that no adjustment was stated, and the review found several undeclared models; true agreement among unadjusted analyses is probably higher. Agreement is also easier to reach when an estimate is posted with few digits: among those with at least two, it was 70.9% (*post hoc*).

Arm types are entered by sponsors, and for two active treatments the registered comparator may not be the one a reviewer would choose. Our eligibility and control-word rules missed some trials. We used only the first primary outcome, and only trials with two registered arms and posted results. Trials with several arms, continuous outcomes or crossover designs would probably be harder. We did not compare the registry with publications, and we did not run any meta-analysis, so the effect on pooled results is unknown.

## Conclusion

Fixed rules can rebuild the effect for just over half of two-arm trials with a binary primary outcome on ClinicalTrials.gov, and the result usually matches the posted estimate where one can be compared. Automated extraction should calculate effects from counts, take the comparator from the arm definitions and never from the order of the groups, and pass reversed or impossible values to a person. Human verification of our sample is still required before these rates are relied on.

## Data availability

All records are public at ClinicalTrials.gov. The derived trial-level tables, hashes of the downloaded pages and the blinded verification form accompany this manuscript. The downloaded records are not redistributed; the registry changes daily, so a new download will differ.

## Code availability

The frozen rules, analysis code, second program, protocol and saved outputs accompany this manuscript. [AUTHOR TO ADD PUBLIC REPOSITORY LINK]

## Ethics

The study used only public, aggregate trial results and no individual participant data. [AUTHOR TO CONFIRM institutional requirements]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol, rules and code, ran the analyses, read the sampled records, drafted the manuscript and conducted internal critique under the author's direction. No language model was used to extract trial data; extraction was by fixed rules. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

1. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov Results Database — Update and Key Issues. New England Journal of Medicine. 2011;364:852-860. https://doi.org/10.1056/NEJMsa1012065

2. Mathes T, Klaßen P, Pieper D. Frequency of data extraction errors and methods to increase data extraction quality: a methodological review. BMC Medical Research Methodology. 2017;17:152. https://doi.org/10.1186/s12874-017-0431-4

3. Gøtzsche PC, Hróbjartsson A, Marić K, Tendal B. Data Extraction Errors in Meta-analyses That Use Standardized Mean Differences. JAMA. 2007;298. https://doi.org/10.1001/jama.298.4.430

4. Huang Z, Tian Y, Gong P, Zhang T, Tang H. Data Extraction Errors and Diagnostic Conclusions of Meta-Analyses. JAMA Network Open. 2026;9:e2640850. https://doi.org/10.1001/jamanetworkopen.2026.40850

5. Tasneem A, Aberle L, Ananth H, Chakraborty S, Chiswell K, McCourt BJ, et al. The Database for Aggregate Analysis of ClinicalTrials.gov (AACT) and Subsequent Regrouping by Clinical Specialty. PLoS ONE. 2012;7:e33677. https://doi.org/10.1371/journal.pone.0033677

6. Pradhan R, Hoaglin DC, Cornell M, Liu W, Wang V, Yu H. Automatic extraction of quantitative data from ClinicalTrials.gov to conduct meta-analyses. Journal of Clinical Epidemiology. 2019;105:92-100. https://doi.org/10.1016/j.jclinepi.2018.08.023

7. Gartlehner G, Kahwati L, Hilscher R, Thomas I, Kugley S, Crotty K, et al. Data extraction for evidence synthesis using a large language model: A proof‐of‐concept study. Research Synthesis Methods. 2024;15:576-589. https://doi.org/10.1002/jrsm.1710

8. Yisha Z, Zou P, Li S, Zhang L, Guo L, Gu A, et al. Assessing data extraction in randomized clinical trials with large language models. BMC Medical Research Methodology. 2026;26:33. https://doi.org/10.1186/s12874-025-02729-5

9. Fan S, Chen M, Doi SA, Ye Z, Peng Z, Tian Y, et al. Evaluating data extraction error by a large language model from randomised controlled trials: a large-scale empirical study. BMJ Evidence-Based Medicine. 2026;31:324-331. https://doi.org/10.1136/bmjebm-2025-114044

10. Hartung DM, Zarin DA, Guise JM, McDonagh M, Paynter R, Helfand M. Reporting Discrepancies Between the ClinicalTrials.gov Results Database and Peer-Reviewed Publications. Annals of Internal Medicine. 2014;160:477-483. https://doi.org/10.7326/M13-0480

11. Schwartz LM, Woloshin S, Zheng E, Tse T, Zarin DA. ClinicalTrials.gov and Drugs@FDA: A Comparison of Results Reporting for New Drug Approval Trials. Annals of Internal Medicine. 2016;165:421-430. https://doi.org/10.7326/M15-2658

12. Newcombe RG. Interval estimation for the difference between independent proportions: comparison of eleven methods. Statistics in Medicine. 1998;17:873-890. https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I

13. Miettinen O, Nurminen M. Comparative analysis of two rates. Statistics in Medicine. 1985;4:213-226. https://doi.org/10.1002/sim.4780040211

14. Tetteh O, Nuamah P, Keyes A. Addressing the quality of submissions to ClinicalTrials.gov for registration and results posting: The use of a checklist. Clinical Trials. 2020;17:717-722. https://doi.org/10.1177/1740774520942746
