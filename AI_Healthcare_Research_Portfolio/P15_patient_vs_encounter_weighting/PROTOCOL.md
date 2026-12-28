# P15 analysis protocol, v1.0 (2026-12-28 03:18 UTC)
Internal protocol. Not publicly preregistered. Its SHA-256 is in `05_Results/protocol_lock.json`. It is committed to git before any model is scored on an evaluation patient.

## Seen before writing
- **Literature.** Coley 2021 (Biometrical Journal): within-cluster resampling in training gave no useful gain for visit-level suicide risk prediction. Zhao 2020 (BMC Med Res Methodol): diabetes readmission, first versus all discharges, GEE and cluster-weighted GEE, scored per discharge; the cluster-weighted model had the lowest C statistic. Van Walraven 2013: a one-admission-per-patient model lost accuracy on all admissions. None reported distinct patients found under a fixed flagging budget or varied the flagging policy. The training part of this study is therefore largely a replication; the budget, patient-level yield and flagging policy are the possible addition.
- **Whole dataset, descriptive only.** Encounter and patient counts, encounters per patient, missingness, discharge codes, and the readmission label by position in encounter-ID order. A readmission within 30 days followed 26.9% of encounters that were not the patient's last by ID, 6.3% of last encounters in patients with several, and 4.0% of single encounters. So the number of encounters is partly *produced* by the outcome.
- **Encounter-ID order.** Within patients, age group falls in 18 consecutive pairs and rises in 1,567; mean prior-year inpatient count rises with position; the label "no readmission" is given to 1.6% of non-last encounters. The order is therefore consistent with time in nearly all patients, but this is not documented by the data owners and 13 encounters ending in death are not last by ID.
- **Feasibility on a 15% development sample of patients** (10,498 patients after exclusions), two halves, never evaluated later. AUROC was about 0.64 (logistic) and 0.61 to 0.63 (boosting). At a 10% budget with repeated flags allowed, patients found were 0.205 and 0.204 (encounter weights) and 0.199 and 0.186 (equal weights); with one flag at the first crossing 0.229 and 0.216, and 0.240 and 0.207. Equal weights lowered the mean predicted risk from 0.11 to 0.085. The fitted random-intercept SD was near zero. Boosting settings were chosen here (15 leaves, 100 trees).
- **Simulation.** Ten trial runs were used to build scenarios S2 and S3. The first version of S2 did not favour equal weighting and was redesigned until a case was found where it helps (it helps only with one flag per patient). That search is itself reported.

## Question
At a fixed flagging budget, does weighting patients equally in training find more distinct patients than conventional encounter weighting? Is any effect larger or smaller than that of the flagging policy and of the unit of evaluation?

## Data
UCI Diabetes 130-US hospitals 1999 to 2008 (CC BY 4.0). Outcome: `readmitted` = "<30". Positive encounter: an encounter with this outcome.
- **Exclusion.** Encounters ending in death or hospice discharge (codes 11, 13, 14, 19, 20, 21): the dead cannot be readmitted, and flagging for readmission prevention does not fit hospice care. Sensitivity analysis: keep them.
- Development sample (15% of patients) is removed. The remaining patients are evaluated by 5-fold cross-validation split by patient, repeated 10 times with new random splits.
- **Predictors.** Demographics, admission and discharge type, stay, counts of tests and drugs, three diagnosis groups, diabetes drugs and tests, and prior-year inpatient, emergency and outpatient counts. The total number of encounters and the position are never predictors. Weight and payer code are omitted for missingness.

## Training arms
1. **encounter**: every encounter weight 1 (reference). 2. **equal**: 1/n, n = the patient's encounters in the training folds. 3. **cap2**: min(1, 2/n). 4. **one_random**: one encounter per patient at random. 5. **random_intercept**: logistic model with normal patient intercept (20-point Gauss-Hermite); new patients get the average over the intercept distribution. 6. **first**: first encounter by ID. 7. **positive_once** (exploratory): each positive encounter weighted by 1/(patient's positive encounters), negatives 1. 8. **resample20**: average of 20 one_random models (logistic only).
Learners: ridge logistic regression (main) and LightGBM (second; arms 1 to 4, 6, 7).
Weights 1/n use the complete record of training patients, including later encounters. That is legitimate for training but it means positives are down-weighted, because a readmission usually creates a further encounter. We expect equal weights to under-predict risk per encounter.

## Flagging policies (same number of flags: 10% of test encounters in each fold)
- **all** (primary): the highest-scoring encounters; a patient can be flagged repeatedly.
- **first**: at most one flag per patient, at the first encounter in ID order whose score reaches the threshold; the threshold is lowered until the budget is spent. Could be used in practice.
- **best**: at most one flag, at the patient's highest-scoring encounter. Needs hindsight; shown for reference only.
Thresholds are set on the test fold so that all arms spend exactly the same.

## Primary outcome and contrast
Proportion of distinct patients with at least one positive encounter who are flagged on a positive encounter. Contrast: **equal minus encounter**, logistic regression with all predictors, policy *all*, 10% budget, average over the 10 repeats.
95% interval: percentile bootstrap of patients (1,000 draws), thresholds recomputed in each draw, models fixed. The spread over repeats is given beside it because the bootstrap omits refitting variation.
**Margin.** A difference inside plus or minus 1 percentage point is called unimportant (about one more patient found per 100 who are readmitted). If the whole interval lies inside, we state equivalence within the margin; if it crosses a limit, we state that the result is not conclusive.

## Key secondary contrasts
(a) policy *first* minus *all*, encounter weights; (b) equal minus encounter under policy *first*. Same interval; no multiplicity correction; labelled secondary.

## Other secondary outcomes
Other arms, boosting, budgets 5% and 20%; without prior-year counts; encounter-level sensitivity and predictive value; patient-averaged sensitivity; distinct patients flagged; share of flags that repeat a patient and share going to patients with 3 or more encounters; AUROC and calibration (observed/expected, slope) weighted per encounter and per patient; all by number of encounters (1, 2, 3 to 4, 5 or more). The number of encounters is used for description only.

## Sensitivity and controls
Keep death/hospice encounters. Order of encounters within patients shuffled (tests how far policy *first* rests on ID order). **Negative control:** patient identities shuffled over encounters, keeping the numbers of encounters per patient, with everything refitted; equal minus encounter should be about zero. **Simulation:** S0 no relation (expect zero), S1 informative cluster size with one shared risk model (expect about zero in ranking, but lower predicted risk), S2 and S3 different risk models in frequent attenders; 100 runs.

## Rule for the type of report
A full manuscript is written only if the controls behave and the flagging-policy or evaluation-unit results add something Coley 2021 and Zhao 2020 do not contain. If the only finding is that weights do not matter, a short report recommends folding this into another paper.

## Limits known now
Old US data; inclusion rules of the dataset hide encounters without a diabetes diagnosis or outside 1 to 14 days; no dates, so timing cannot be verified; no hospital identifier; no test of whether flagging helps patients.

## Addendum v1.1 (2026-12-28, after results were seen)
The locked text is `02_Protocol/PROTOCOL_v1.0.md`; the hash in `protocol_lock.json` refers to it. It was committed and pushed (commit b093a1d) before any evaluation patient was scored. Primary outcome, contrast, margin, budget and exclusions are unchanged.

**Details not stated in v1.0.** Main and negative-control analyses used 10 repeats; the analyses without prior-year counts and with death/hospice encounters used 5. Boosting used 100 trees, chosen in the development sample. The bootstrap was coded for all draws at once for speed; two draws per fold set are checked against the plain code at run time.

**Post hoc analyses**
1. Bootstrap that also refits the models (60 refits), because the planned interval leaves out refitting variation.
2. How often first and repeat flags are followed by readmission, to explain the policy result.
3. Limits of 2 and 3 flags per patient.
4. Ranking by prior-year admissions alone, without a model.
5. What the prior-year counts add under each flagging policy.
6. Make-up of the simulated populations in S2 and S3.

**Rule for the type of report.** The controls behaved as expected and the flagging-policy and evaluation-unit results are not in Coley 2021 or Zhao 2020, so a manuscript was written. Its novelty is modest.
