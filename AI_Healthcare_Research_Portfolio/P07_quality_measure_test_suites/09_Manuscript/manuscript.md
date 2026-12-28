---
title: "A few constructed patients find more quality-measure software faults than thousands of random synthetic patients"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Testing clinical quality-measure software with boundary patients versus random synthetic populations: a mutation study. (2) Realistic is not the same as revealing: synthetic patients as software tests.

**Keywords:** quality measures; synthetic data; software testing; mutation testing; electronic health records; Synthea

## Abstract

**Objective.** Synthetic patient populations are used to test clinical quality-measure software. We compared their ability to expose software faults with that of small sets of patients constructed from a measure's written rules.

**Materials and Methods.** We specified six research quality measures and wrote two independent implementations, which agreed. We then introduced 497 systematic single-change faults and 110 realistic faults written by a separate AI agent unaware of the test strategies. For each measure we compared 41–214 constructed patients, placed at and either side of each limit in the specification, with equal numbers of random Synthea patients and with all 12,109. A fault was detected if any patient received a wrong result.

**Results.** Constructed patients detected 97% of systematic faults and equal numbers of random patients 51% (difference 47 percentage points, 95% CI 42 to 51). For realistic faults the figures were 92% and 25%. All 12,109 random patients together detected 81% and 59%. When only the overall measure rate was compared, with a tolerance of 1 percentage point, that population revealed 50% and 26%.

**Discussion.** Random patients cluster in ordinary care and rarely fall on the dates, values and record conflicts where rules fail. Constructed patients missed faults triggered by irrelevant records, which they did not contain.

**Conclusion.** Quality-measure software should be tested with patients constructed from the measure's rules and compared patient by patient. Large random populations are a poor substitute.

## Introduction

Hospitals and practices are compared, and sometimes paid, on quality measures calculated by software. The rules look simple: the proportion of patients with diabetes whose last HbA1c was above 9%, or of adults with a recent colonoscopy. In code, each rule becomes dozens of decisions. Does a birthday on the last day of the year count? If two results fall on the same day, which is used? Is a transfer between hospitals a readmission?

These calculations are often wrong. Compared with manual review of records in one health centre, electronic reporting had sensitivities of 46% to 98% across 12 measures [1], and electronic measures undercounted performance in New York practices [2]. Documentation explains much of this, but faults in clinical logic are also common and hard to notice. In a survey of chief medical information officers, 93% of respondents had seen a decision-support malfunction, and the authors judged methods for detecting them inadequate [3].

One way to test the software is to run it on patients whose correct results are known. Real records are private and have no answer key, so synthetic patients are attractive, and generators such as Synthea can produce them in any number [4]. It is natural to assume that a larger and more realistic population makes a better test. There is reason to doubt it. A validation of Synthea against published quality rates found that it represents typical care well but does not model departures from it [5]. Faults in software tend to show themselves in exactly the cases that typical care does not produce.

Designed patients are the other option. In the United States, certification of electronic measures uses the Cypress tool, whose test patients are "developed to cover at least 95% of possible eCQM logic pathways", although the set "has not been designed to be an exhaustive test" [6]. Covering a pathway means that some patient passes through it. It does not mean that a fault there would change that patient's result, and in general software coverage is an unreliable guide to fault detection [7].

Software engineering offers a method for settling the question. In mutation testing, small faults are deliberately introduced and a test set is scored by the share it exposes [8,9]; scores on such faults correlate with detection of real ones [10]. It also offers an alternative to random cases: boundary-value testing, which places cases at the limits stated in the specification [11,12]. Mutation methods have been used to assess tests for cancer-registry rules [13,14]. We found no study that applies them to quality measures, asks whether realistic synthetic populations are good tests, or tests the coverage standard.

We therefore compared the faults exposed by small constructed patient sets and by random synthetic patients, and asked how much is lost when testers compare only the overall rate or rely on coverage of the logic.

## Materials and Methods

### Measures

We wrote specifications for six research measures modelled on common quality-measure logic: poor glycaemic control, blood pressure control, statin therapy, colorectal cancer screening, 30-day readmission and statin adherence (Table 1). Together they contain age limits, look-back periods, exclusions, repeated tests, overlapping prescriptions and merged hospital stays. They are not certified measures and should not be used for reporting.

One implementation, the reference, received the faults. A second was written from the specification alone by a separate AI agent that did not see the first. The two gave identical results for 50,000 randomly generated patients per measure, and both passed 67 hand-specified cases.

### Faults

*Systematic faults* were generated by a program that applied every possible single change of fixed types to the reference code: altering a comparison, a constant, a logical connective, an exclusion, a choice of first or last, or the removal of duplicates, among others. None was chosen by hand. *Realistic faults* were 112 plausible programming or interpretation errors, such as using age at the start of the year or ignoring a transfer. They were written by another AI agent that saw the specification and reference code but not the test strategies.

Some changes to a program make no difference to any possible patient. We therefore counted a fault as *verified* only if at least one patient from any source, including a separate pool of 20,000 randomly assembled records per measure, received a different result. Changes that prevented the program from loading were excluded.

### Test patients

*Random patients* came from Synthea (Massachusetts; 10,500 living patients and 12,109 including those who died; full histories to 1 January 2026). We drew them from the whole population or, as a stronger comparator, only from those eligible for the measure.

*Constructed patients* were generated by a program from the limits declared in each specification. Starting from two ordinary patients, one who met the measure and one who did not, it changed one factor at a time: a value just below, at and just above each limit; an event one day before, on and one day after each date; records absent, duplicated, overlapping or in conflict. It did not read the measure code or the faults. The resulting sets had 41 to 214 patients per measure, and their size was not tuned.

A *hybrid* used half of each. We also report results for the pool of randomly assembled records, whose dates and values were deliberately concentrated near limits. Because that pool was also used to verify faults, its results are favourably biased.

### Outcomes and analysis

A fault was detected if at least one test patient received a result different from the reference, or caused an error. The primary outcome was the proportion of verified systematic faults detected by constructed patients minus the proportion detected by an equal number of random patients. A difference of 10 percentage points was set in advance as meaningful. We calculated the chance that a random draw contains a revealing patient exactly from the hypergeometric distribution. Confidence intervals came from 2,000 bootstrap samples of faults within measures; they describe variation among faults of these kinds and not among all possible software.

We also mimicked the common practice of checking only the overall rate: a fault was detected if the rate in the whole Synthea population differed from the correct rate by more than a tolerance of 0, 0.1, 1 or 5 percentage points.

The protocol was written and version-controlled before any fault was evaluated, but was not publicly registered. One detail changed: the protocol specified 500 random draws, and the exact calculation replaced them. A separately written check, using the second implementation for expected results and 500 simulated draws, reproduced the main results. Two analyses were *post hoc*: inspection of missed faults, and a test of logic coverage. For the latter we recorded, for each patient, which elementary conditions in the reference code were true and which false. We then added patients in random order, keeping each one that covered something new, until every condition had been both true and false where any patient could make it so. We built 200 such sets per measure from the Synthea and randomly assembled patients combined, and scored them on the same faults. This is our own approximation of a coverage standard and not the Cypress procedure.

## Results

### Matched test sizes

The program generated 551 systematic faults; 27 did not load, 27 changed no patient's result, and 497 were verified. Constructed patients detected 97.2% of them (95% CI 95.6 to 98.4) and equal numbers of random patients 50.5% (46.8 to 54.3), a difference of 46.6 percentage points (42.4 to 50.5). Restricting random patients to those eligible raised detection to 58.2%. The hybrid detected 92.9%, less than constructed patients alone. Constructed patients did better for every measure (Figure 2).

The gap was wider for realistic faults. Of 112, 110 were verified. Constructed patients detected 91.8% (86.4 to 96.4), random patients 24.5% (18.1 to 31.1), and random eligible patients 37.3%. Two realistic faults were not exposed by any of our patients, although the agent that wrote them had confirmed that each alters some results. Counting them as missed lowers the constructed patients' score to 90.2%. Leaving out ten realistic faults that resembled systematic ones made little difference (91.0% versus 24.9%).

![**Figure 1. Faults detected by number of test patients.** (a) Systematic and (b) realistic faults. Constructed patients were sampled at random from each set up to its full size, so the curve ends at 200. Populations of eligible patients are smaller than 2,000 for four measures; the curve is flat once all are used.](../07_Figures/figure1.png)

### Larger random populations

More random patients helped, with diminishing returns (Figure 1). All 12,109 detected 80.9% of systematic and 59.1% of realistic faults. Fifty constructed patients, picked at random from the full set, detected more: 88.9% and 78.6% on average. The complete constructed sets exposed 91 systematic faults that the whole Synthea population did not; the reverse was true of 10.

The Synthea population was often uniform where the measures make distinctions. Every one of its 774 patients assessed for statin adherence was adherent, and 1.9% of patients with diabetes had poor control. Such patients cannot reveal a wrong adherence threshold, however many there are.

![**Figure 2. Detection by measure.** Random patients are drawn from the whole Synthea population.](../07_Figures/figure2.png)

### Comparing only the overall rate

Checking the measure's rate in place of each patient's result hid many faults (Figure 3). With a tolerance of 1 percentage point, the entire Synthea population revealed 49.9% of systematic and 26.4% of realistic faults. Of 65 realistic faults that gave some Synthea patient a wrong result, 36 moved the rate by 1 point or less and 8 did not move it at all. One fault wrongly admitted 1,266 patients to the adherence measure and left the rate at 100%.

![**Figure 3. Faults revealed by the whole Synthea population, by method of comparison.** Orange, any patient with a wrong result; blue, measure rate differing from the correct rate by more than the stated tolerance.](../07_Figures/figure3.png)

### Covering the logic was not enough (*post hoc*)

Complete coverage of the elementary conditions needed only 8 to 17 patients per measure on average. These sets detected 69.1% of systematic and 48.2% of realistic faults, so about half of the realistic faults survived a test that exercised every condition. Stopping at 95% coverage gave 65.4% and 42.7%. Similar numbers of constructed patients did about as well (Figure 1). The point is not that coverage selects poor patients but that reaching the target is no sign that testing is complete.

### What constructed patients missed

They missed 14 systematic and nine realistic verified faults. In six of the 14, the faulty program had stopped checking the type of a record, so that, for example, any laboratory result was treated as HbA1c. Our constructed patients carried only records relevant to the measure and could not expose this. Other misses involved combinations of conditions that the one-factor-at-a-time design did not create, such as an ineligible patient who also met an exclusion, and prescriptions carried over from the previous year.

**Table 1. Measures, test sets and faults detected.**

| Measure | Constructed patients | Systematic faults | Detected, constructed, % | Detected, random (same number), % | Detected, all random, % | Realistic faults | Detected, constructed, % | Detected, random (same number), % | Detected, all random, % |
|---|---|---|---|---|---|---|---|---|---|
| Poor glycaemic control | 96 | 73 | 97 | 47 | 77 | 19 | 95 | 12 | 53 |
| Blood pressure control | 179 | 112 | 100 | 61 | 87 | 18 | 100 | 22 | 50 |
| Statin therapy | 214 | 70 | 99 | 59 | 81 | 16 | 94 | 47 | 69 |
| Colorectal cancer screening | 92 | 74 | 99 | 60 | 80 | 17 | 94 | 38 | 65 |
| 30-day readmission | 41 | 91 | 95 | 34 | 86 | 21 | 95 | 9 | 67 |
| Statin adherence | 76 | 77 | 94 | 42 | 71 | 19 | 74 | 25 | 53 |

## Discussion

Fewer than 220 patients per measure, built from its own rules, exposed more faults than 12,109 realistic ones. The advantage was largest for the faults that most resemble human error, where equal numbers of random patients found one in four.

The reason is where the patients lie. A rule fails at its edges: the day after the year ends, a value exactly at the limit, two results on one day. Random patients reach those points only by chance, and a generator that models usual care makes some of them impossible. Adding more such patients repeats what has already been tested. This is familiar in software engineering, although random testing is sometimes competitive there when inputs spread widely across the possible range [12,15]. Our pool of randomly assembled records, spread deliberately near the limits, also did better than Synthea, which suggests that the weakness lies in realism and not in randomness.

This does not make synthetic populations useless. They test whether software copes with volume, file formats and the clutter of whole records, and that clutter is what our constructed patients lacked. Synthea was built to supply realistic records, not to break software, and its documented lack of care deviations [5] is consistent with our findings.

Three practical suggestions follow. First, build test patients from the specification, one limit at a time, and include irrelevant records as distractors. Second, compare results patient by patient; agreement of rates, even to within 1 point, can conceal large numbers of misclassified patients. Third, report the fault-detection rate of a test set. Neither "tested on 10,000 synthetic patients" nor "covers all logic pathways" says what the test could have found. The generator, fault set and scoring code are available for reuse.

### Limitations

The faults are artificial. Mutation scores correlate with real fault detection in general software [10], but we did not study faults from working hospital systems and cannot estimate how common they are. The six measures are simplified, written in one language, and use a small vocabulary; certified measures involve code sets and data mappings, where other faults arise. We did not evaluate the Cypress test patients themselves, which may detect more or fewer faults than our coverage-based sets. One AI system, under the author's direction, wrote the specification, reference code and constructed-patient generator, so an oversight could be shared among them. Realistic faults came from a separate agent of the same kind, not from practising developers. Verification depends on finding a revealing patient, so a few real faults may have been discarded as harmless. We tested one generator and one configuration; a generator that modelled deviations in care might do better.

## Conclusion

For finding faults in quality-measure software, where test patients are placed matters more than how many there are or how realistic they look. Measure developers and certifiers should use patients constructed from the rules, check every patient's result, and state what share of deliberately introduced faults their tests detect.

## Data availability

All patients are synthetic. Synthea is open source (Apache 2.0). Seeds, configuration and code to regenerate every dataset accompany this manuscript.

## Code availability

Specifications, both implementations, faults, generators, protocol and saved outputs accompany this manuscript. [AUTHOR TO ADD PUBLIC REPOSITORY LINK]

## Ethics

The study used only computer-generated records and involved no human participants. [AUTHOR TO CONFIRM institutional requirements]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the specifications, code and test generators, ran the analyses, drafted the manuscript and conducted internal critique under the author's direction. Separate AI agents wrote the second implementation and the realistic faults. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

1. Kern LM, Malhotra S, Barrón Y, Quaresimo J, Dhopeshwarkar R, Pichardo M, et al. Accuracy of Electronically Reported “Meaningful Use” Clinical Quality Measures. Annals of Internal Medicine. 2013;158:77-83. https://doi.org/10.7326/0003-4819-158-2-201301150-00001

2. Parsons A, McCullough C, Wang J, Shih S. Validity of electronic health record-derived quality measurement for performance monitoring. Journal of the American Medical Informatics Association. 2012;19:604-609. https://doi.org/10.1136/amiajnl-2011-000557

3. Wright A, Hickman TTT, McEvoy D, Aaron S, Ai A, Andersen JM, et al. Analysis of clinical decision support system malfunctions: a case series and survey. Journal of the American Medical Informatics Association. 2016;23:1068-1076. https://doi.org/10.1093/jamia/ocw005

4. Walonoski J, Kramer M, Nichols J, Quina A, Moesel C, Hall D, et al. Synthea: An approach, method, and software mechanism for generating synthetic patients and the synthetic electronic health care record. Journal of the American Medical Informatics Association. 2018;25:230-238. https://doi.org/10.1093/jamia/ocx079

5. Chen J, Chun D, Patel M, Chiang E, James J. The validity of synthetic clinical data: a validation study of a leading synthetic data generator (Synthea) using clinical quality measures. BMC Medical Informatics and Decision Making. 2019;19:44. https://doi.org/10.1186/s12911-019-0793-0

6. Office of the National Coordinator for Health Information Technology. Cypress: resources (test data and testing procedure). Web page, accessed 28 December 2026. https://cypress.healthit.gov/cypress/resources.html

7. Inozemtseva L, Holmes R. Coverage is not strongly correlated with test suite effectiveness. Proceedings of the 36th International Conference on Software Engineering. 2014:435-445. https://doi.org/10.1145/2568225.2568271

8. DeMillo R, Lipton R, Sayward F. Hints on Test Data Selection: Help for the Practicing Programmer. Computer. 1978;11:34-41. https://doi.org/10.1109/c-m.1978.218136

9. Jia Y, Harman M. An Analysis and Survey of the Development of Mutation Testing. IEEE Transactions on Software Engineering. 2011;37:649-678. https://doi.org/10.1109/tse.2010.62

10. Just R, Jalali D, Inozemtseva L, Ernst MD, Holmes R, Fraser G. Are mutants a valid substitute for real faults in software testing? Proceedings of the 22nd ACM SIGSOFT International Symposium on Foundations of Software Engineering. 2014:654-665. https://doi.org/10.1145/2635868.2635929

11. Reid S. An empirical analysis of equivalence partitioning, boundary value analysis and random testing. Proceedings Fourth International Software Metrics Symposium. 1997:64-73. https://doi.org/10.1109/metric.1997.637166

12. Weyuker E, Jeng B. Analyzing partition testing strategies. IEEE Transactions on Software Engineering. 1991;17:703-711. https://doi.org/10.1109/32.83906

13. Laaber C, Ali S, Schwitalla T, Nygård JF. Testing Medical Rules Web Services in Practice. arXiv. 2024. arXiv:2412.11731

14. Laaber C, Yue T, Ali S, Schwitalla T, Nygård JF. Automated Test Generation for Medical Rules Web Services: A Case Study at the Cancer Registry of Norway. Proceedings of the 31st ACM Joint European Software Engineering Conference and Symposium on the Foundations of Software Engineering. 2023:1937-1948. https://doi.org/10.1145/3611643.3613882

15. Arcuri A, Iqbal MZ, Briand L. Formal analysis of the effectiveness and predictability of random testing. Proceedings of the 19th international symposium on Software testing and analysis. 2010:219-230. https://doi.org/10.1145/1831708.1831736
