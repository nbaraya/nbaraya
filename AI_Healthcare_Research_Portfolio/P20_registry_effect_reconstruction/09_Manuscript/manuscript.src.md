---
title: "Rebuilding treatment effects from ClinicalTrials.gov results by fixed rules: how often it works, how often it matches the sponsor's own estimate, and where it fails"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Reconstruction of binary treatment effects from structured registry results: a cross-sectional study. (2) Which arm is the reference? Errors in automatic extraction of trial effects from ClinicalTrials.gov.

**Keywords:** ClinicalTrials.gov; meta-analysis; data extraction; randomized trials; trial registries; relative effect measures

## Abstract

**Objective.** To measure how often a treatment effect can be rebuilt from the structured results on ClinicalTrials.gov by fixed rules, how often it agrees with the sponsor's posted estimate, and why it fails.

**Methods.** We studied completed two-arm parallel randomized trials with posted results whose first primary outcome was a count or percentage of participants. Rules were written on a random development set, frozen, and applied to {{results:primary/n|i}} separate eligible trials. The primary quantity was the proportion with a reconstructable effect: a 2×2 table and an identified comparator. Reconstructions were compared with posted estimates not described as adjusted.

**Results.** The effect was reconstructable in {{results:primary/k|i}} trials ({{results:primary/est|p1}}%; 95% CI {{results:primary/ci|p1}}). The main obstacles were several result rows ({{failures:detail=several result rows/pct|p1}}%) and arms that could not be told apart as treatment and comparator ({{results:reasons/arm role unclear/est|p1}}%). Only {{results:agreement/main/n|i}} reconstructed trials had a comparable posted estimate; {{results:agreement/main/same_direction/est|p1}}% (95% CI {{results:agreement/main/same_direction/ci|p1}}) agreed within rounding. In {{results:reversal/est|p1}}% of trials with an identifiable value, the sponsor's estimate ran in the opposite direction. Taking the first listed group as the treatment would have reversed {{results:naive_order/wrong/est|p1}}% of effects, with a median error of {{results:naive_order/RD_pp/median|f0}} percentage points.

**Conclusion.** Fixed rules recover an effect in just over half of eligible trials. Direction is the most consequential hazard and must be read from the arm definitions. No person has yet verified the reconstructions; a blinded sample of 60 trials has been prepared for this.

## Introduction

Many trials must post their results on ClinicalTrials.gov, in a format with separate fields for groups, denominators, outcome values and statistical analyses [@zarin]. The record can be read by a program without interpreting an article. For systematic reviewers this is attractive. Extracting data by hand is slow, and published error rates reach 50% [@mathes]. The errors matter: in one study of meta-analyses of standardized mean differences, 37% contained at least one trial whose result could not be replicated, and wrong signs were among the common causes [@gotzsche]. A recent review of diagnostic meta-analyses found similar problems, including data matched to the wrong groups [@huang].

Several tools already make registry data easier to use. The AACT database splits each record into tables [@tasneem]. EXACT exports outcome data for a chosen trial, and in a test on three systematic reviews it reproduced 83.3% of 24 outcomes that could be reproduced from articles [@pradhan]. In that tool, the user decides which groups to compare. Language models are now being tested for extraction from articles, with results from 96% accuracy for mixed items in a small study to 57% to 71% for event counts in another [@gartlehner; @yisha]. In the largest evaluation we found, the most common error was putting a value in the wrong field [@fan].

Other work has compared the registry with outside sources. Primary outcome values differed from the publication in 20% of 110 early trials [@hartung], while agreement with regulatory documents was better [@schwartz]. We found no study that asked a simpler question: is the record sufficient, by itself and without human judgement, to calculate the effect, and does the result agree with the effect the sponsor posted in the same record?

We examined this for binary outcomes in two-arm trials, the simplest case. We were particularly interested in two details that a program can easily get wrong without any warning: which arm is the reference, and which denominator applies.

## Materials and Methods

### Design and data

This is a cross-sectional study of registry records. The protocol was written and dated before the evaluation results were produced. It is an internal document and was not publicly registered. Its timing rests on our own file record, because it entered version control together with the results.

We downloaded every completed, interventional, randomized, parallel-group trial with posted results from the ClinicalTrials.gov interface (version 2) on 28 December 2026 (data of 22 December 2026; {{flow:records|i}} records) and kept the {{flow:two_arm|i}} with exactly two registered arms. A hash of the trial number assigned about 15% to a development set ({{flow:development_two_arm|i}}) and the rest to the evaluation set ({{flow:evaluation_two_arm|i}}). Rules were written and revised by reading development trials only, then frozen. Evaluation trials were not inspected until the frozen rules had been run.

### Eligibility

We used the first listed primary outcome of each trial. It was eligible if data were posted and the outcome was a count, percentage or proportion of participants with no more than two categories. Means, event rates and counts of events were excluded.

### Reconstruction rules

*Table.* Exactly two result groups were required, after removal of totals, and either one row of results or two complementary rows. Several rows, for example several time points, were treated as ambiguous because choosing one needs judgement. Denominators had to be participants. Counts had to be whole numbers no larger than the denominator. For percentages, we listed every whole number of events that rounds to the posted percentage. If none did, the trial failed; if several did, the nearest was used and the range was kept. Percentages described as survival-analysis estimates were not converted.

*Comparator.* Result groups were matched to registered arms by their wording. Arms registered as no intervention, placebo or sham ranked as comparator ahead of active comparators, followed by other and experimental arms. When types did not separate the arms, a word such as "placebo", "control" or "usual care" in one title decided. A conflict or lack of information was a failure. The sponsor's analyses were never used to choose the comparator.

*Effects.* We calculated treatment versus comparator: the risk difference with Newcombe's interval [@newcombe], and the relative risk and odds ratio with intervals on the log scale, adding 0.5 to each cell if one was zero.

### Comparison with the posted estimate

Sponsors may post analyses with each outcome. We compared our result with the first posted risk difference, relative risk or odds ratio for the same two groups if the method was a simple test, such as chi-squared or Fisher's exact test, or was not stated, and nothing in the text indicated adjustment or stratification. Agreement meant the same direction and a difference within half a unit of the last posted decimal, allowing for the range of event counts. We separately counted values that agreed after swapping the arms. Remaining differences were called close if within 1 percentage point, or 5% for ratios.

Regression and Mantel-Haenszel analyses with no stated adjustment, and analyses stated to be adjusted or stratified, are reported separately. They estimate something else, so a difference is not an error. Time-to-event estimates were not compared.

The posted estimate is not a reference standard. Agreement shows that two parts of a record are consistent, not that either is correct.

### Outcomes and analysis

The single primary quantity was the proportion of eligible evaluation trials with a reconstructable effect. We give Wilson 95% confidence intervals and, because organizations register many trials, an interval from resampling organizations. All other results are descriptive, without hypothesis tests.

Three analyses addressed likely errors in automatic extraction: treating the first listed group as the treatment; using the number of participants who started the trial instead of the number analysed; and assuming that an outcome title shows whether the event is good or bad, which we judged from a word list. We also tested whether posted confidence limits for the risk difference matched the Wald, continuity-corrected Wald, Newcombe, Agresti-Caffo or Miettinen-Nurminen [@mn] method, and those for ratios the usual log method.

Analyses added after the results were seen are marked *post hoc*.

### Checks

A second program, written separately by the same AI system from the protocol, recalculated tables, comparators, the primary result and agreement for the same eligible trials. The original program was also given {{known:cases|i}} cases with known answers or deliberate faults, real estimates exchanged at random between trials, and real percentages with altered denominators.

An AI system read the full record of 30 randomly chosen trials without agreement, all {{posthoc:reading/reversals_n|i}} reversals, 100 randomly chosen comparator assignments and 100 excluded outcomes. It was not blinded. **No person has verified any reconstruction.** We have prepared a form for 60 trials, stratified by result, that does not show our answers, with a separate key. That verification is pending.

## Results

### How often an effect could be rebuilt

Of {{results:flow/two_arm|i}} two-arm evaluation trials, {{results:primary/n|i}} were eligible. Most of the others ({{results:flow/not a count or percentage of participants|i}}) had a primary outcome that was not a count or percentage of participants, usually a mean.

The effect was reconstructable in {{results:primary/k|i}} of {{results:primary/n|i}} trials, or {{results:primary/est|p1}}% (95% CI {{results:primary/ci|p1}}; {{results:primary/cluster_ci|p1}} when organizations were resampled). The development set gave {{flow:dev_primary/est|p1}}%. A 2×2 table was available in {{results:table_available/est|p1}}%, and the comparator could be identified in {{results:role_given_table/est|p1}}% of those.

Figure 1 shows the obstacles. Ambiguous reporting, meaning several result rows or more than two groups, accounted for {{results:reasons/ambiguous reporting/est|p1}}% of eligible trials. In {{results:reasons/arm role unclear/est|p1}}% there was a table but no way to tell which arm was the comparator, mostly because both arms were registered with the same type and neither title contained a control word. In many of these trials, such as comparisons of two active treatments, there may be no natural reference. Denominator problems affected {{results:reasons/denominator/est|p1}}%, and one trial had an impossible count.

![**Figure 1. What happened to {{results:primary/n|i}} eligible trials.** Each trial is counted once, at the first rule it failed.](../07_Figures/figure1.png)

Results posted in the field for participant counts were reconstructable more often ({{subgroups:factor=Parameter type&level=COUNT_OF_PARTICIPANTS/est|p1}}%) than those posted as a general number ({{subgroups:factor=Parameter type&level=NUMBER/est|p1}}%). Of trials reporting percentages with two groups and one row, {{results:percent_unattainable/est|p1}}% could not be converted, usually because no whole number of participants gives the posted percentage. *Post hoc*, among the {{posthoc:unattainable/started_fits/n|i}} trials with impossible percentages, the number who started the trial explained both arms in {{posthoc:unattainable/started_fits/est|p1}}%, so the true denominator could not simply be looked up. When conversion succeeded, the count was unique in all but {{results:not_unique/k|i}} of {{results:from_percent/k|i}} trials.

### Agreement with the posted estimate

Comparable estimates were scarce. Of the {{results:primary/k|i}} reconstructed trials, {{results:posted_status/no analysis posted/est|p1}}% posted no statistical analysis of the outcome and {{results:posted_status/no estimate, test result only/est|p1}}% posted a test without an estimate. Only {{results:agreement/main/n|i}} ({{results:posted_status/crude or unstated/est|p1}}%) had a comparable one.

Of these, {{results:agreement/main/same_direction/k|i}} ({{results:agreement/main/same_direction/est|p1}}%; 95% CI {{results:agreement/main/same_direction/ci|p1}}) agreed within rounding, and {{results:agreement/main/either_direction/est|p1}}% did so if the direction was ignored (Table 1, Figures 2 and 3). Agreement was higher for risk differences than for odds ratios. Another {{results:agreement/main/classes/close/k|i}} were close, and {{results:agreement/main/classes/discrepant/k|i}} ({{results:agreement/main/classes/discrepant/est|p1}}%) differed by more. Among differences not explained by direction, outcome or measure, the median was {{results:discrepancy/RD_pp/median|f2}} percentage points for risk differences and a factor of {{results:discrepancy/ratio_fold/median|f2}} for ratios, but one in ten exceeded {{results:discrepancy/RD_pp/p90|f1}} points or a factor of {{results:discrepancy/ratio_fold/p90|f1}}.

**Table 1. Agreement between reconstructed and posted estimates**

| Posted analysis | Trials | Agrees, same direction, % (95% CI) | Agrees, either direction, % |
|---|---|---|---|
| **Comparable (main analysis)** | {{results:agreement/main/n|i}} | {{results:agreement/main/same_direction/est|p1}} ({{results:agreement/main/same_direction/ci|p1}}) | {{results:agreement/main/either_direction/est|p1}} |
| Risk difference | {{results:agreement/main_RD/n|i}} | {{results:agreement/main_RD/same_direction/est|p1}} ({{results:agreement/main_RD/same_direction/ci|p1}}) | {{results:agreement/main_RD/either_direction/est|p1}} |
| Relative risk | {{results:agreement/main_RR/n|i}} | {{results:agreement/main_RR/same_direction/est|p1}} ({{results:agreement/main_RR/same_direction/ci|p1}}) | {{results:agreement/main_RR/either_direction/est|p1}} |
| Odds ratio | {{results:agreement/main_OR/n|i}} | {{results:agreement/main_OR/same_direction/est|p1}} ({{results:agreement/main_OR/same_direction/ci|p1}}) | {{results:agreement/main_OR/either_direction/est|p1}} |
| **By stated method** | | | |
| Simple method named | {{results:agreement/crude/n|i}} | {{results:agreement/crude/same_direction/est|p1}} ({{results:agreement/crude/same_direction/ci|p1}}) | {{results:agreement/crude/either_direction/est|p1}} |
| Method not stated | {{results:agreement/unstated/n|i}} | {{results:agreement/unstated/same_direction/est|p1}} ({{results:agreement/unstated/same_direction/ci|p1}}) | {{results:agreement/unstated/either_direction/est|p1}} |
| **Not comparable, for information** | | | |
| Model or Mantel-Haenszel, adjustment not stated | {{results:agreement/model/n|i}} | {{results:agreement/model/same_direction/est|p1}} ({{results:agreement/model/same_direction/ci|p1}}) | {{results:agreement/model/either_direction/est|p1}} |
| Stated to be adjusted or stratified | {{results:agreement/adjusted/n|i}} | {{results:agreement/adjusted/same_direction/est|p1}} ({{results:agreement/adjusted/same_direction/ci|p1}}) | {{results:agreement/adjusted/either_direction/est|p1}} |

*A trial can contribute to more than one stated-method row if it posted more than one analysis; the main analysis uses one per trial.*

![**Figure 2. Agreement by type of posted analysis.** The two lower rows are not expected to agree, because those analyses estimate a different quantity. Unlabelled segments are below 5%.](../07_Figures/figure2.png)

![**Figure 3. Reconstructed and posted estimates in the main analysis.** Solid line, equality; dotted line, equality after swapping the arms. Five of the {{results:agreement/main/n|i}} trials are not shown because the ratio was undefined or the posted ratio was not positive.](../07_Figures/figure3.png)

Posted 95% confidence limits matched one of the standard methods in {{results:ci/any/est|p1}}% of {{results:ci/any/n|i}} trials. For risk differences several methods were in use, most often the Wald interval ({{results:ci/methods/Wald/est|p1}}%), so an interval may differ from the reconstruction even when the estimate is identical.

### Why estimates disagreed

Table 2 gives the causes assigned by the AI system after reading 30 records. In ten the record did not contain enough information to decide. Six gave signs of a model or design feature that the method field did not declare, such as randomization of clinics. One was an error of our own rules, which matched the groups to the wrong arms because both arm labels named both drugs. We left the rules unchanged.

**Table 2. Causes of 30 disagreements, AI-reviewed and not verified by a person**

| Cause | Trials |
|---|---|
| Not determinable from the record | {{posthoc:reviewed/not determinable from the record|i}} |
| Model or design not declared in the method field | {{posthoc:reviewed/model or design not declared in the method field|i}} |
| Direction reversed | {{posthoc:reviewed/direction reversed|i}} |
| Posted numbers inconsistent with each other | {{posthoc:reviewed/posted numbers inconsistent with each other|i}} |
| Rounding before calculation | {{posthoc:reviewed/rounding|i}} |
| Different measure or opposite outcome | {{posthoc:reviewed/different measure or outcome|i}} |
| Different analysis population | {{posthoc:reviewed/different analysis population|i}} |
| Error in our rules | {{posthoc:reviewed/error in our rules|i}} |

### Direction

Where the posted value could be identified and was not null, it ran comparator versus treatment in {{results:reversal/k|i}} of {{results:reversal/n|i}} trials ({{results:reversal/est|p1}}%; 95% CI {{results:reversal/ci|p1}}). On reading, one of these proved to be the rule error described above. A few records stated the order in free text, for example "placebo minus" the drug; others gave no sign of it. These were not small effects: reading them the wrong way round would misstate the risk difference by a median of {{results:reversal_size/RD_pp/median|f0}} percentage points and the odds ratio by a factor of {{results:reversal_size/OR_fold/median|f1}}.

*Post hoc*, we asked what would happen if every posted estimate were taken at face value as treatment versus comparator. In {{posthoc:opposite_side/k|i}} of {{posthoc:opposite_side/n|i}} trials ({{posthoc:opposite_side/est|p1}}%) it fell on the opposite side of no effect from the reconstruction.

### What automatic extraction would get wrong

The order of the groups is a poor guide (Table 3). The comparator was listed first in {{results:naive_order/wrong/est|p1}}% of reconstructed trials. A program that takes the first group as the treatment would reverse them all, and in {{results:naive_order/wrong_significant/est|p1}}% of all reconstructed trials the reversed effect would be statistically significant.

**Table 3. Size of errors from two shortcuts**

| | First group taken as treatment | Participants who started used as denominator |
|---|---|---|
| Trials assessed | {{results:naive_order/wrong/n|i}} | {{results:denominator/comparable/k|i}} |
| Trials affected, % (95% CI) | {{results:naive_order/wrong/est|p1}} ({{results:naive_order/wrong/ci|p1}}) | {{results:denominator/differ/est|p1}} ({{results:denominator/differ/ci|p1}}) |
| Median error in risk difference among those affected, points | {{results:naive_order/RD_pp/median|f1}} | {{results:denominator/change_pp/median|f1}} |
| 90th percentile, points | {{results:naive_order/RD_pp/p90|f1}} | {{results:denominator/change_pp/p90|f1}} |

*The denominator errors were calculated in the {{results:denominator/change_pp/n|i}} affected trials in which no more were analysed than started.*

Denominators behaved differently. The number analysed differed from the number who started in {{results:denominator/differ/est|p1}}% of trials, with a median of {{results:denominator/excluded_share/median|f1}}% of participants left out. Keeping the same events but dividing by those who started changed the risk difference by more than 1 point in {{results:denominator/over1pp/est|p1}}% of these and by more than 5 points in {{results:denominator/over5pp/est|p1}}%. Statistical significance changed in {{results:denominator/significance_change/est|p1}}%. Neither denominator is wrong; they answer different questions, and the registry does not say what happened to those left out.

Finally, a reconstructed effect does not say who benefited. The outcome title contained a word marking the event as favourable in {{results:valence/favourable/est|p1}}% of trials and unfavourable in {{results:valence/unfavourable/est|p1}}%. In the remaining {{results:valence/no recognised word/est|p1}}% with no recognized word and {{results:valence/conflicting words/est|p1}}% with conflicting words, a person would have to decide.

### Checks

The second program found {{independent:share|p1}}% of trials reconstructable and {{independent:agreement/share|p1}}% agreement. The two programs gave the same reconstructable-or-not answer in {{independent:same_full|i}} of {{independent:n|i}} trials, and the same comparator in {{independent:same_comparator|i}} of the {{independent:both|i}} that both reconstructed. All {{known:cases|i}} constructed cases passed. When estimates were exchanged at random between trials, {{known:null_agreement|p1}}% agreed by chance. When both denominators were wrongly reduced by 10%, the rounding check rejected {{known:denominator_corruption/x0.9/detected|p0}}% of percentage outcomes.

The AI reader agreed with {{posthoc:reading/comparator/k|i}} of 100 comparator assignments. In the exception, the result groups were not the trial arms. It judged that {{posthoc:reading/exclusions/k|i}} of 100 excluded outcomes reported as general numbers were in fact binary outcomes in participants, so the eligibility rules missed some trials with unusual units.

## Discussion

A program following fixed rules could rebuild a treatment effect for {{results:primary/est|p1}}% of two-arm trials with a binary primary outcome on ClinicalTrials.gov. The rest failed mainly because the record offered several candidate results or did not say which arm was the comparator. When the sponsor had posted a comparable estimate, about three in four agreed, and most of the remaining differences were small.

The figure is lower than the reproduction rate reported for EXACT [@pradhan], but the tasks differ. There, reviewers had already chosen the trials, outcomes and groups. Our result suggests that these choices, and not the reading of numbers, are what limits automation. A reviewer could resolve many of our failures in seconds by picking a time point or naming the reference arm. Our figure is therefore the share that needs no judgement, not the share of records that are usable.

Direction deserves the most attention. An error in a decimal place is usually small, but a reversed comparison turns benefit into harm and enters a meta-analysis without any warning. Two natural shortcuts both lead there: relying on the order of the groups, and copying the posted estimate. In language-model extraction, too, misplaced values were the leading error [@fan]. The remedy is cheap. Calculate the effect from the counts, take the comparator from the arm definitions, and compare the result with the posted estimate. If the two agree only after swapping the arms, a person should look.

The denominator check is also useful. A percentage that no whole number of participants can produce shows that the posted denominator, or the percentage, is not what it seems, and the rule needs no outside information. It cannot confirm that a denominator is right, however. It loses power in large trials and with coarsely rounded percentages, and it does not apply to counts.

Three changes to the registry's structured fields would remove much of the difficulty: a field naming the reference group of each analysis, a field stating whether the estimate is adjusted, and a marked primary time point when several are reported. The first two are now sometimes given in free text. Similar checks at submission might also help, since a simple checklist has been associated with better submissions at one center [@tetteh].

### Limitations

The most important limitation is that no person has verified the reconstructions. The second program was written by the same AI system from the same protocol, and it took eligibility from the first, so shared mistakes would not be detected. The same system wrote the rules and reviewed the disagreements with the results in view.

Agreement could be assessed in only {{results:posted_status/crude or unstated/est|p0}}% of reconstructed trials, and these may differ from the others. "Not adjusted" can only mean that no adjustment was stated, and the review found several undeclared models; true agreement among unadjusted analyses is probably higher. Agreement is also easier to reach when an estimate is posted with few digits: among those with at least two, it was {{posthoc:two_digits/same/est|p1}}% (*post hoc*).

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

{{REFERENCES}}
