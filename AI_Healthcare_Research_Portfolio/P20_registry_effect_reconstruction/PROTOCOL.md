# P20 analysis protocol, v1.0 (2026-12-28T01:36Z)
Internal protocol, not publicly preregistered. Its timing rests on our own file record, because it entered version control together with the results.

## Seen before writing
Literature. The snapshot was downloaded and split by a hash of the trial number **before** any record was read. Rules were written and revised twice while reading the development set (3,644 two-arm trials, 1,265 eligible), including its results: 58.5% reconstructable, 49 of 70 posted crude estimates matched, 23.0% listed the comparator first. For the evaluation set only the number of two-arm trials (20,446) is known; no record or result has been inspected.

## Question
For completed two-arm parallel randomized trials with posted results and a binary primary outcome, how often can the crude effect be rebuilt from structured fields by fixed rules, how often does it agree with the estimate the sponsor posted, and why does it fail?

## Data
ClinicalTrials.gov API v2, data timestamp 2026-12-22T10:00:05, API 2.0.5, retrieved 2026-12-28; filter: interventional, completed, has results, randomized, parallel. Trials registered with exactly two arm groups are kept. Development: SHA-256 of "P20"+NCT number, mod 100, below 15. Evaluation: all others.

## Eligibility (function `eligibility`)
One outcome per trial: the first listed posted primary outcome. Eligible if it has data and is a count or percentage of people: COUNT_OF_PARTICIPANTS; COUNT_OF_UNITS; or NUMBER whose unit names participants, or a percentage/proportion of participants. Rates per time, scores and events are not eligible. A row with more than two categories is not binary.

## Rules (file `rules.py`, frozen)
1. *Groups.* "Total" groups are dropped. Exactly two result groups must remain.
2. *Rows.* One class with one category; or two complementary categories or rows adding to the denominator (or 100%), taking the one not labelled negatively. Several rows (time points, event types, doses) are ambiguous and fail.
3. *Denominators.* Class denominators, otherwise outcome denominators, in participants. Outcomes analysed in eyes, lesions, visits and so on fail.
4. *Counts.* Whole number, not above the denominator.
5. *Percentages.* All whole event counts whose percentage rounds to the posted value at its posted decimals. None: fail (denominator). Several: the nearest is used and the range is carried forward. Percentages described as survival-analysis estimates fail. Percentages in records that mention models or multiple imputation fail unless one count fits.
6. *Comparator.* Result groups are matched to registered arms by wording. No intervention, placebo or sham ranks as comparator over active comparator, over other, over experimental. If types do not separate the arms, a control word in only one title decides. Conflict between type and title, or no information, fails. The sponsor's analyses are never used for this.
7. *Effects.* Experimental versus comparator. Risk difference with Newcombe interval; relative risk and odds ratio with log-Wald intervals, adding 0.5 to each cell when one is zero. With no events, or all events, in both arms only the risk difference is defined.

## Primary quantity (one)
**The proportion of eligible evaluation trials with a reconstructable effect: a 2x2 table and an identified comparator.** Wilson 95% CI; also a bootstrap by registering organisation.

## Main secondary quantity: agreement
Trials with a reconstructed effect and a posted, numerical risk difference, relative risk or odds ratio for the same outcome and the same two groups, classed as crude (named crude method such as chi-squared or Fisher) or with no method stated, and with no words indicating adjustment or stratification. First such analysis per trial, named methods before unstated ones. *Exact agreement:* the posted value equals the reconstruction in the same direction within half a unit of its last posted decimal, given the count range; percentage or proportion scale accepted. Agreement with the direction reversed is counted separately. Other classes: conditional or 0.5-corrected odds ratio; relative risk of the opposite outcome; value belonging to another measure; close (within 1 percentage point or 5% in ratio); discrepant.
Regression or Mantel-Haenszel analyses with no adjustment stated, and analyses stated to be adjusted or stratified, are tabulated separately and are **not** counted as disagreement. Hazard ratios, rate ratios, vaccine efficacy and mean differences are not compared.

## Other secondary analyses
Failure categories (missing information, ambiguous reporting, arm role unclear, denominator, time-to-event estimate, model-based estimate, arithmetic); whether posted 95% limits match a standard method; reversals and their size; error if the first listed group is taken as the treatment; analysed versus started participants and the effect of using the latter; whether the outcome title shows if the event is good or bad; subgroups by data type, sponsor class, phase, posting period, number of primary outcomes. All descriptive; no hypothesis tests.

## Checks
- About 30 disagreements read in full by the AI system, labelled as AI-reviewed.
- Separately written code for the primary result and agreement, with known-answer, null and deliberately broken inputs.
- A blinded form of about 60 trials, stratified by result, with a separate key, for the author. **Pending; no human verification exists.**

## Limitations stated in advance
The posted estimate is not the truth. Eligibility is itself rule-based. "Unadjusted" can only mean that no adjustment was stated. Only the first primary outcome is used. Results apply to trials that post results. Sponsors will not be named.

## Frozen files (SHA-256)
- `rules.py`: 16b007cf9a796b38285e81e05d0823c1767a8e21adda3c0d51f8dad51a3110fe
- `03_extract.py`: dcb5eb7df17ed74748a43b38f479483fa0aeb238e9549051e508dfa4c717891b
- `04_analyse.py`: e5be2c945d5d90f601cfa9c8f8626189c15971ed74695d655ac22c4c4dcd1caa

---
# Addendum 1 (2026-12-28, after the evaluation results were seen)
The primary quantity, eligibility, rules and match rule were **not** changed. Everything below is post hoc and labelled so in the manuscript.

**Rule errors found after the freeze and left in place.** (1) In one of the 21 reversals the rules matched result groups to the wrong registered arms, because both arm labels named both drugs. (2) In one of 100 checked trials the two result groups were not the trial arms. (3) The "close" class accepts a risk difference on either the proportion or percentage scale, so one tenfold slip was classed as close. (4) Some units that do mean participants, such as "number of abstinent participants" or "cases", are not recognised, so some eligible trials were excluded.

**Post hoc analyses** (`06_posthoc.py`): primary proportion in trials with one primary outcome and in trials posting at least two result groups; agreement for estimates with two or more digits; whether the posted estimate falls on the other side of no effect; whether the unattainable percentages fit the number who started or a slightly smaller denominator; size of a direction error in standard errors; reversal rate without the known rule error; reading of 100 comparator assignments and 100 excluded outcomes.

**Reading by the AI system:** 30 disagreements (seed 30), all 21 reversals, 100 comparator assignments and 100 excluded outcomes. The reader had seen the study's result for every trial.
