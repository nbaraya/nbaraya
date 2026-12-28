# Do uncertain medical AI systems keep referring the same patients? Patient-level concentration of referral in repeated electrocardiograms

**Naman Baraya**
Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA
Correspondence: [AUTHOR TO CONFIRM]

**Alternative titles:** (1) Referred again: patient-level concentration of uncertainty-based abstention in repeated ECGs. (2) Who gets referred every time? Auditing selective prediction by patient.

**Keywords:** selective prediction; uncertainty; abstention; electrocardiography; machine learning; algorithmic audit

## Abstract

**Background.** Medical AI can refer its least certain cases to a clinician. Such policies are judged recording by recording. Whether the same patients are referred each time they are tested has received little study.

**Methods.** In the public PTB-XL archive (21,799 electrocardiograms; 18,869 patients, 2,111 with at least two), a gradient-boosting model classified recordings as normal or not in patients it had not been trained on. The least certain 20% were referred. The primary outcome was the proportion of repeat patients with every recording referred, minus the proportion expected if the same number of recordings were referred at random. We then allowed for diagnosis, age and other recorded variables, and tested three patient-aware policies.

**Results.** Every recording was referred in 7.3% of repeat patients against 3.2% expected by chance, an excess of 4.2 percentage points (95% CI 3.2 to 5.2). Recorded characteristics explained 10% of the excess (20% in a post hoc calculation). None of the 171 patients with four or more recordings was referred every time. The model would have misclassified 37.5% of recordings from patients always referred and 2.5% from patients never referred. Limiting patients to one referral abolished concentration but raised unreferred errors in repeat patients from 3.0% to 4.7%. Giving the model the clinician's earlier label changed neither.

**Conclusions.** Uncertainty-based referral fell on the same patients more than twice as often as chance, and recorded case mix explained little of this. Spreading referrals out left more errors unreferred in this simulation. Evaluations should report referral per patient as well as per recording.

## Introduction

Medical AI systems are sometimes uncertain, and one way to use them more safely is to let them say so. Under selective prediction, also called abstention or deferral, the model handles the cases it is confident about and passes the rest to a clinician [1, 2]. In retinal screening, referring the most uncertain images improved accuracy on those that remained [3]. Similar methods have been studied for the electrocardiogram (ECG) [4, 5].

These policies are usually assessed one recording at a time: what fraction is referred, and how accurate is the model on the rest? Patients, however, are often tested more than once. If a model refers 20% of ECGs, those referrals could be scattered, so that most patients are occasionally referred. They could instead fall repeatedly on a small group for whom the automated service almost never works. The per-recording figures would be identical in the two situations. The experience of patients, and the work passed to clinicians, would not.

Referral is not free. In a study of 259 clinicians, telling them that the AI had abstained improved on inaccurate AI advice, but it also led to more missed diagnoses and undertreatment [6]. A patient referred every time also receives none of the speed or consistency that justified the system.

Unequal abstention has been studied mainly between groups. Selective classification can widen accuracy gaps between subgroups [7], and larger conformal prediction sets can lead to unequal human decisions [8]. A separate literature asks whether the same *individual* fails everywhere. Bommasani and colleagues compared how often one person is failed by every decision-maker with the rate expected by chance [9], and applied similar reasoning to deployed classifiers [10] and to job applicants screened repeatedly by one vendor [11]. In medicine, the closest study we found reported the share of children with diabetes who had more than 10% of their weeks abstained, by subgroup, but gave no comparison with chance in the text we examined [12].

Some clustering is to be expected, because a patient's recordings resemble one another. The useful questions come next. How large is the concentration relative to chance? Is it explained by what is recorded about the patient, such as a complicated diagnosis? Does it last over time? Are these the patients the model gets wrong? And can a simple rule that knows the patient's history reduce it without causing harm? We addressed these questions using repeated ECGs from a public archive.

## Methods

### Data

PTB-XL (version 1.0.3) contains 21,799 ten-second, 12-lead ECGs from 18,869 patients, recorded between 1989 and 1996 [13]. Dates were shifted by a random amount for each patient, but intervals between a patient's recordings were preserved [13]. We used every ECG. Of the patients, 2,111 had at least two recordings (5,041 ECGs), and 1,590 of these had exactly two. Measurements came from the Marquette 12SL algorithm as distributed in PTB-XL+ (version 1.0.1; 782 features) [14].

The task was to identify ECGs that were not normal. An ECG was normal if its only diagnostic category was "normal". It was not normal if any of the four abnormal categories was present (myocardial infarction, ST/T change, conduction disturbance or hypertrophy) or if no diagnostic category had been assigned (411 ECGs).

### Model and uncertainty

The primary model was gradient boosting (LightGBM) with fixed settings and no tuning. PTB-XL supplies ten folds that never split a patient. We trained on nine and predicted the tenth, in rotation, so every patient was scored once by a model that had not seen them [15]. A probability of 0.5 or more was classed as not normal.

The primary uncertainty score was the margin: the closer the probability to 0.5, the more uncertain the model. We compared it with three alternatives. *Ensemble disagreement* was the standard deviation of the probabilities given by ten models, each trained on a different resample of patients. The *conformal* score refers an ECG when, at a given confidence level, neither "normal" nor "not normal" can be excluded [16]; it was calibrated separately for each class. *Multi-label set size* used five models, one per diagnostic category, and counted the categories left unresolved at 90% coverage. We also repeated the margin analysis with logistic regression.

### Primary outcome

We referred the 20% of all ECGs with the greatest uncertainty (4,360 ECGs). Among patients with at least two ECGs, we calculated the proportion with every ECG referred. We then subtracted the proportion expected had the same number of ECGs been drawn at random. The expected value was calculated exactly for each patient's own number of recordings and averaged, because always being referred is far less likely with five recordings than with two. We set 3 percentage points as the smallest excess of interest.

### Does case mix explain the excess?

Referral might recur because the same patients have difficult diagnoses. We therefore repeated the comparison with referrals allocated at random *within* groups of similar ECGs, adding in turn: number of recordings per patient; true label; exact combination of diagnostic categories; and age band. Each ECG's group referral rate was estimated from other patients and stabilised towards the broader group. Finally, a cross-validated logistic model predicted referral from all recorded variables together: every diagnostic, form and rhythm code, age, sex, site, device, signal-quality flags, pacemaker, human validation and number of recordings. Whatever remains is persistence that the recorded data do not explain. It is not proof of a cause specific to the patient.

### Time, errors and workload

Using each patient's first two ECGs, we compared the chance that the second was referred according to whether the first had been, by interval between them. We compared the model's error rate in patients whose ECGs were never, sometimes or always referred. To test whether persistence reflected the quirks of one fitted model, we scored each of a patient's ECGs with a different member of the ensemble. We also counted distinct patients per 100 referrals, and estimated workload if reviewing a patient again cost 25%, 50% or 100% of a first review. Those costs are assumptions, not measurements.

### Patient-aware policies

Four policies were compared, each referring 20% of all ECGs, with a patient's recordings processed in time order:

- **Standard:** refer by margin.
- **Earlier model output:** update the current probability using the model's probability for the patient's previous ECG.
- **Earlier clinician label:** update the probability using the clinician's label from the patient's most recent referred ECG.
- **One referral per patient:** never refer a patient who has already been referred, and give the places to others.

Updating rules were fitted on patients in the other nine folds. We assumed that the reviewing clinician always gave the reference label, which is optimistic. The safety outcome was unreferred error: ECGs the model misclassified and did not refer, as a proportion of all ECGs.

### Statistics and verification

The patient was the unit of analysis. Confidence intervals (CIs) are 95% percentile intervals from 2,000 bootstrap resamples of patients. The referral threshold and group rates were recalculated in each resample, except that policy thresholds and the logistic model were held fixed. Models were not refitted, so intervals omit training variability. There was one primary comparison; all others are descriptive.

The protocol was committed to version control before any model was fitted to real labels. It was not publicly registered. Additions made after seeing results are identified as post hoc. A second program, written separately by the same AI system and sharing no analysis code, recomputed the main results by different routes and was tested on inputs with known answers and on deliberately corrupted inputs.

## Results

### Model performance

The model discriminated normal from other ECGs well (area under the curve 0.961) and misclassified 10.6% of them. Error was 35.1% among referred ECGs and 4.5% among the rest, so referral worked as intended when judged per recording: the referred fifth contained 65.9% of all errors.

### Referral fell repeatedly on the same patients

Of 2,111 repeat patients, 155 (7.3%, 95% CI 6.3 to 8.4) had every ECG referred. Random referral would have produced 3.2%, or about 67 patients. The excess was 4.2 percentage points (3.2 to 5.2), a ratio of 2.33 (2.00 to 2.65). Among patients with exactly two ECGs, 140 had both referred against 64 expected, and 307 had one referred against 509 expected (Figure 1a).

This pattern came from patients with two or three recordings. None of the 171 patients with four or more was referred every time, although chance alone would have predicted fewer than one.

Results were similar for the margin, ensemble and conformal scores and for logistic regression (Table 1), and at referral rates from 5% to 40% (Figure 2a). The excess was smaller for multi-label set size, at 2.2 points (1.4 to 3.2).

**Table 1. Repeat patients with every ECG referred when 20% of ECGs are referred, by uncertainty score.** Values are estimates (95% CI). The final column allows for number of recordings, diagnostic combination and age.

| Score | Observed % | Expected % | Excess, pp | Ratio | Excess after case mix, pp |
| --- | --- | --- | --- | --- | --- |
| Margin (primary) | 7.3 (6.3 to 8.4) | 3.2 (3.1 to 3.2) | 4.2 (3.2 to 5.2) | 2.33 (2.00 to 2.65) | 4.3 (3.5 to 5.0) |
| Ensemble disagreement | 6.7 (5.7 to 7.7) | 3.2 (3.1 to 3.2) | 3.6 (2.6 to 4.6) | 2.13 (1.81 to 2.45) | 3.9 (3.1 to 4.6) |
| Conformal | 7.2 (6.2 to 8.3) | 3.2 (3.1 to 3.2) | 4.0 (3.0 to 5.1) | 2.27 (1.96 to 2.63) | 4.2 (3.4 to 5.0) |
| Margin, logistic regression | 7.4 (6.3 to 8.3) | 3.2 (3.1 to 3.2) | 4.2 (3.2 to 5.2) | 2.34 (2.01 to 2.64) | 4.3 (3.4 to 4.9) |
| Multi-label set size | 5.3 (4.5 to 6.3) | 3.2 (3.1 to 3.2) | 2.2 (1.4 to 3.2) | 1.68 (1.43 to 2.01) | 1.5 (0.7 to 2.2) |

### Recorded case mix explained little

Repeat patients were referred less often than single-recording patients (16.5% v 21.0% of ECGs), even though more of their ECGs were abnormal. Allowing for number of recordings therefore *lowered* the expected proportion to 2.6% and widened the excess to 4.7 points (4.0 to 5.5; Figure 1b). Adding the true label, diagnostic combination and age reduced it only to 4.3 points (3.5 to 5.0).

With all recorded variables included, 3.8 points (2.8 to 4.8) remained. In a post hoc calculation starting from the excess after allowing for number of recordings, recorded variables explained 20% of it (12 to 31). Relative to the primary excess, the share specified in the protocol was 10% (6 to 15). Case mix mattered more for multi-label set size, where diagnosis and age left 1.5 of 2.2 points.

### Persistence lasted, and did not depend on one fitted model

If a patient's first ECG was referred, the second was referred 46.6% of the time, against 10.6% if it was not. The gap was present at every interval, including more than a year (43.5% v 18.2%), although only 46 patients in that group had a referred first ECG (Figure 2b). There was no steady decline with time. Removing ECGs taken within 24 hours of an earlier one left the excess at 4.1 points (3.0 to 5.3).

Persistence was stronger when the diagnostic categories were unchanged between the two ECGs (54.5% v 7.7%), but was also present when they changed (39.4% v 14.0%). Scoring each of a patient's ECGs with a different ensemble member gave almost the same proportion always referred (7.1%) as using one member throughout (7.0%).

The excess was larger in men than in women (4.9 v 3.2 points) and in patients under 65 than in older patients (5.5 v 2.8). We did not plan tests of these differences. Restricting to ECGs recorded as validated by a human gave a smaller and less certain excess of 3.2 points (1.9 to 4.6). Dropping ECGs without a diagnostic category made no difference: 4.2 points (3.1 to 5.3).

### The patients always referred were often those the model got wrong

The model would have misclassified 37.5% (32.2 to 43.1) of ECGs from always-referred patients, 20.0% (17.6 to 22.6) from those sometimes referred and 2.5% (1.9 to 3.1) from those never referred (Figure 3a). Such a gradient is expected if uncertainty tracks error. A stricter comparison looks only at referred ECGs. There, error was 37.5% in always-referred patients and 31.0% in those sometimes referred, a difference of 6.5 points whose interval included zero (-0.3 to 13.4).

Concentration was not wholly warranted. In 63 of the 155 always-referred patients (41%), the model would have been right on every ECG. Errors clustered too: 2.3% of repeat patients were misclassified every time, against 0.9% expected by chance. Twenty-five of those 49 patients were always referred.

### Reviewer workload changed little

Per 100 referred ECGs, clinicians would see 94.4 distinct patients, against 96.4 under random referral. Most patients in this archive had only one ECG. If a repeat review cost half a first review, total work would be 97.2% of the full cost, against 98.2% under random referral.

### Patient-aware policies did not improve the trade-off

Giving the model the clinician's earlier label changed 545 predictions and 64 referrals, but the gains and losses cancelled out. The proportion always referred and the unreferred error rate in repeat patients were both the same as under standard referral (differences 0.0 points, -0.6 to 0.6, and 0.00 points, -0.16 to 0.17; Table 2). Using the model's own earlier output did not help either.

Allowing one referral per patient removed concentration by design. It raised unreferred error among repeat patients from 3.0% to 4.7%, an increase of 1.75 points (1.34 to 2.18; Figure 3b). Across all ECGs the increase was 0.14 points (0.02 to 0.26).

**Table 2. Four policies, each referring 20% of all ECGs.** Values are estimates (95% CI).

| Policy | Every ECG referred, % | Unreferred error in repeat patients, % | Unreferred error in all ECGs, % | ECGs of repeat patients referred, % |
| --- | --- | --- | --- | --- |
| Standard | 7.3 (6.3 to 8.4) | 2.96 (2.46 to 3.46) | 3.62 (3.37 to 3.88) | 16.5 (15.3 to 17.8) |
| + earlier model output | 7.6 (6.5 to 8.8) | 3.00 (2.51 to 3.48) | 3.62 (3.38 to 3.88) | 16.5 (15.2 to 17.8) |
| + earlier clinician label | 7.3 (6.2 to 8.5) | 2.96 (2.47 to 3.47) | 3.61 (3.36 to 3.86) | 16.4 (15.2 to 17.7) |
| One referral per patient | 0.0 (0.0 to 0.0) | 4.70 (4.10 to 5.33) | 3.76 (3.51 to 4.02) | 12.2 (11.4 to 13.0) |

### Verification

All 33 checks by the second program passed. They included the primary estimate, its expected value from 1,000 simulated random allocations, the confidence limits from a separately coded bootstrap, the case-mix comparisons and three of the four policies. Shuffling patient identifiers removed the excess, as it should. The highest proportion of patients always referred in any random allocation was 4.3%.

## Discussion

When a model referred its least certain fifth of ECGs, the same patients were referred at every visit more than twice as often as chance would predict. In absolute terms the group was small: about 7 in 100 repeat patients, or 88 more people than expected. Diagnosis, age, sex, equipment and signal quality accounted for only a tenth of the excess, or a fifth by our post hoc calculation. The effect was seen with several uncertainty scores and two model types, and it was still present in ECGs more than a year apart.

That uncertainty is correlated within a patient is not surprising, and we do not present it as a discovery. Nor is the measure new in kind: it adapts work on people failed by every decision-maker [9, 10, 11]. What this study adds is an estimate of the size of the effect for uncertainty-based referral in repeated medical tests, evidence that recorded case mix explains little of it, and a test of whether it should be corrected.

That last result argues against the obvious remedy. If repeated referral is seen as unfair, the natural response is to share referrals out. Doing so increased the errors that went unreferred, by more than half among repeat patients. The model tended to be uncertain about patients it would get wrong, and refusing to refer them again left those errors unseen. Equal distribution of referral is therefore a poor goal in itself. Yet about four in ten always-referred patients would have been classified correctly every time. For them, repeated referral brought delay or extra work with no gain in accuracy, though that cannot be known at the time.

A clinician's earlier reading might be expected to help the model with the next ECG. It did not, even though we assumed the clinician was always right. One explanation is that the update was too simple. A label of "not normal" says little about whether today's borderline ECG has changed. Another is that the current ECG already carries most of what the earlier label adds. Direct comparison with the previous tracing, as cardiologists do, was not tested and may do better.

What makes these patients persistently difficult? We cannot say. Different ensemble members agreed about them, which suggests that the difficulty lies in the ECG, the features or the label rather than in chance variation between fitted models. Stable borderline findings are one candidate. Archive diagnoses record what a reader concluded, not how close the call was, so they could easily miss this. The ensemble members did share features, design and most of their training data, and a different kind of model might struggle with different patients.

For those evaluating or buying such systems, the practical message is modest. Reports of selective prediction should give referral per patient alongside the per-recording rate: the proportion of repeat patients always referred, the proportion expected by chance for the same number of tests, and the error rate in that group. This needs only a patient identifier and costs nothing extra. A patient referred repeatedly might also be better served by a standing arrangement, such as direct cardiologist reading, than by another automated attempt. That suggestion was not tested here.

### Limitations

The archive comes from one source, is about three decades old, and was not collected to study follow-up. Patients with repeat ECGs are a selected group, and three-quarters of them had only two. "Always referred" thus mostly means "referred twice". With no always-referred patient among the 171 with four or more recordings, we cannot say that anyone would be referred indefinitely.

The primary excess met our threshold of 3 percentage points narrowly at its lower confidence limit, and the interval in human-validated ECGs extended below it. Intervals do not reflect variation from retraining, although one fold retrained with a different seed gave nearly identical predictions.

Labels are imperfect. Some reports began as automated statements [13], and an earlier report may have influenced a later one. Label errors that recur in the same patient would look like recurring model errors. We used measured features rather than raw waveforms, and one main binary task; the smaller effect for multi-label set size shows that the size of concentration depends on how uncertainty is defined. Allowing for case mix relied on recorded codes and a prediction model of moderate accuracy (area under the curve 0.733), so better clinical data might explain more. The policy comparison assumed a perfect reviewer and no delay. We had no data on clinicians, patient experience or outcomes, so statements about burden are inferences.

## Conclusion

Referral based on model uncertainty fell repeatedly on the same patients more often than chance or recorded case mix would explain. These patients had more model errors than others, though many were classified correctly every time, and a rule that spread referrals out left more errors unreferred. Reporting referral per patient would make the pattern visible. Reducing it safely is likely to need better predictions for these patients rather than a more even distribution of referrals.

## Data and code availability

PTB-XL 1.0.3 and PTB-XL+ 1.0.1 are available from PhysioNet under a Creative Commons Attribution 4.0 licence. Analysis code, the protocol, aggregate results and the verification program are in the project repository [AUTHOR TO CONFIRM public location]. Individual predictions can be regenerated with the supplied code.

## Ethics

This study analysed public, de-identified data. [AUTHOR TO CONFIRM institutional determination.]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) carried out the literature search, protocol drafting, programming, analysis, verification, internal review and manuscript drafting under the author's direction. The verification program was written by the same AI system and is not verification by a second person. [AUTHOR TO CONFIRM personal review of the work and responsibility for its content.]

## References

1. Kompa B, Snoek J, Beam AL. Second opinion needed: communicating uncertainty in medical machine learning. npj Digital Medicine. 2021;4:4. doi:10.1038/s41746-020-00367-3
2. Hendrickx K, Perini L, Van der Plas D, Meert W, Davis J. Machine learning with a reject option: a survey. Machine Learning. 2024;113:3073-3110. doi:10.1007/s10994-024-06534-x
3. Leibig C, Allken V, Ayhan MS, Berens P, Wahl S. Leveraging uncertainty information from deep neural networks for disease detection. Scientific Reports. 2017;7:17816. doi:10.1038/s41598-017-17876-z
4. Barandas M, Famiglini L, Campagner A, Folgado D, Simão R, Cabitza F, et al. Evaluation of uncertainty quantification methods in multi-label classification: A case study with automatic diagnosis of electrocardiogram. Information Fusion. 2024;101:101978. doi:10.1016/j.inffus.2023.101978
5. Barbierato E. Beyond Accuracy: Uncertainty-Aware Selective Prediction for ECG Classification. Machine Learning and Knowledge Extraction. 2026;8:443. doi:10.3390/make8120443
6. Jabbour S, Fouhey D, Banovic N, Shepard SD, Kazerooni E, Sjoding MW, et al. Selective Prediction Reduces the Negative Effects of Automation Bias Overall but Increases False Negatives. arXiv. 2025. arXiv:2508.07617
7. Jones E, Sagawa S, Koh PW, Kumar A, Liang P. Selective Classification Can Magnify Disparities Across Groups. arXiv. 2020. arXiv:2010.14134
8. Cresswell JC, Kumar B, Sui Y, Belbahri M. Conformal Prediction Sets Can Cause Disparate Impact. arXiv. 2024. arXiv:2410.01888
9. Bommasani R, Creel KA, Kumar A, Jurafsky D, Liang P. Picking on the Same Person: Does Algorithmic Monoculture Lead to Outcome Homogenization? Advances in Neural Information Processing Systems 35. 2022:3663-3678. doi:10.52202/068431-0265
10. Toups C, Bommasani R, Creel KA, Bana SH, Jurafsky D, Liang P. Ecosystem-level Analysis of Deployed Machine Learning Reveals Homogeneous Outcomes. arXiv. 2023. arXiv:2307.05862
11. Bommasani R, Bana SH, Creel KA, Jurafsky D, Liang P. Algorithmic Monocultures in Hiring. arXiv. 2026. arXiv:2605.27371
12. Bilionis I, Berrios RC, Fernandez-Luque L, Castillo C. An empirical evaluation of the risks of AI model updates using clinical data: stability, arbitrariness, and fairness. arXiv. 2026. arXiv:2604.23954
13. Wagner P, Strodthoff N, Bousseljot RD, Kreiseler D, Lunze FI, Samek W, et al. PTB-XL, a large publicly available electrocardiography dataset. Scientific Data. 2020;7:154. doi:10.1038/s41597-020-0495-6
14. Strodthoff N, Mehari T, Nagel C, Aston PJ, Sundar A, Graff C, et al. PTB-XL+, a comprehensive electrocardiographic feature dataset. Scientific Data. 2023;10:279. doi:10.1038/s41597-023-02153-8
15. Strodthoff N, Wagner P, Schaeffter T, Samek W. Deep Learning for ECG Analysis: Benchmarks and Insights from PTB-XL. IEEE Journal of Biomedical and Health Informatics. 2021;25:1519-1528. doi:10.1109/JBHI.2020.3022989
16. Angelopoulos AN, Bates S. Conformal Prediction: A Gentle Introduction. Foundations and Trends® in Machine Learning. 2023;16:494-591. doi:10.1561/2200000101

## Figure legends

![**Figure 1. Referral compared with chance.** (a) Patients with exactly two ECGs, by number referred, compared with random referral of the same number of ECGs. (b) Proportion of repeat patients with every ECG referred, and the proportion expected under random allocation within increasingly similar groups. Rows marked "+" add to those above; the last row uses a prediction model with all recorded variables. Bars are 95% CIs.](../07_Figures/figure1_concentration.png)

![**Figure 2. Referral rate and time.** (a) Repeat patients with every ECG referred, by overall referral rate and uncertainty score. Points are offset horizontally for clarity. (b) Chance that the second ECG is referred, by whether the first was and the interval between them. Bars are 95% CIs.](../07_Figures/figure2_rates_and_time.png)

![**Figure 3. Errors and policies.** (a) Model error rate in repeat patients never, sometimes or always referred. (b) Errors left unreferred in repeat patients under four policies that each refer 20% of all ECGs. Bars are 95% CIs.](../07_Figures/figure3_errors_and_policies.png)
