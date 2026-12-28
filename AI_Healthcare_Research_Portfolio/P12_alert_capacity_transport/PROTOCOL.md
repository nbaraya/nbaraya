# P12 analysis protocol, v1.0 (2026-12-28 01:41 UTC)
Internal protocol. Not publicly preregistered. Its SHA-256 is recorded in `05_Results/protocol_lock.json` before any score is computed for a validation or test patient; the lead commits it to git.

## Seen before writing
- Literature (see NOVELTY_ASSESSMENT.md).
- Descriptive counts for all records, including the number of patients and sepsis patients in each split.
- Feasibility inside the **training** split only: within each hospital a small model was fitted on half the training patients and applied to the other half. AUROC was 0.80 (A) and 0.84 (B). At 20 alerts per 100 patient-days the 12 h cooldown had the highest timely detection (0.49 and 0.55; hourly alerts 0.14 and 0.26). Because 12 h was the longest option offered, a 24 h option was added to the menu so that re-tuning the cooldown could also lower the workload.
- No model had been moved between hospitals and no validation or test patient had been scored.

## Question
When an hourly sepsis alert (model, threshold, repeat-alert rule) tuned in one hospital is moved to another, does it keep to its review workload and still alert in time, and which part must be re-tuned? How do results change when reviewers have fixed capacity and must prioritise?

## Data
PhysioNet/CinC Challenge 2019 v1.0.0, training sets A and B (two US hospital systems), all 40,336 records. Each row is one ICU hour. The unit is the ICU record, called a patient here.
- **Onset.** SepsisLabel becomes 1 six hours before clinical onset. If the first positive row is k > 0, onset row = k + 6.
- **Positive at the first row (k = 0).** Onset is only known to be no later than row 6. These patients stay in model training and in the workload count, and are left out of the timeliness denominator. Sensitivity analysis: include them with onset set to row 6.
- Records of patients with sepsis stop at most 3 h after onset, so their later reviews are not counted. Total record length is never a feature.
- **Split.** Patient level, random, within hospital: 50% training, 20% validation, 30% test (seed 20191228). The validation split of a hospital is its "local tuning sample"; the test split is used once.

## Models
Trained on hourly rows of the source training split, target SepsisLabel, past data only (103 features: last values, hours since measurement, 6 h summaries and changes, laboratory counts, age, sex, hours from hospital to ICU admission, ICU hour). (1) LightGBM, four fixed configurations, early stopping on 15% of training patients (primary). (2) Logistic regression, 40 features. ICU unit indicators are not used.

## Alert rules
An alert is due when the score is at or above the threshold and the rule allows it: every hour; after an alert no new alert for 1, 4, 12 or 24 h; or only if the odds are at least 1.5 times those at the previous alert. One alert = one review.

## Workload budget
Fixed in advance: **20 alerts per 100 patient-days** (four per day in a full 20-bed unit). Secondary: 10 and 40. A policy breaks its budget if the realised workload exceeds it by more than 10%.

## Timely
At least one alert from 12 h before onset up to and including the onset hour; an earlier alert does not count, but a repeat alert inside the window does. Sensitivity: 6 h before to onset; 12 h before to 3 h after; any time up to onset; and the stricter reading that the *first alert of the whole stay* falls in the 12 h window.

## Primary outcome: budget-adjusted timely detection
Among test patients with a known onset, the proportion with a timely *reviewed* alert when only the budget can be reviewed. If realised workload W exceeds budget B, every alert is reviewed with probability B/W independently, so a patient with m alerts in the window counts 1 - (1 - B/W)^m. If W is at or below B, all alerts are reviewed and there is no credit for unused budget. Raw detection and workload are always reported beside it.

## Tuning
Thresholds come from a grid of 300 values. *Budget threshold* for a rule: the lowest threshold with workload at or below B in the tuning sample. *Source policy:* for each rule its budget threshold in the source validation split, then the rule with the highest timely detection there. In the new hospital, the same source model with:
1. **unchanged** threshold and rule;
2. **threshold re-tuned**, rule kept (needs no outcome labels);
3. **rule re-tuned**, threshold kept: rule with highest budget-adjusted timely detection in the local sample (ties: source rule);
4. **both re-tuned:** each rule at its local budget threshold, then the best rule (ties: source rule).

Local sample: the full target validation split (primary), and 50, 100, 250, 500, 1,000 and 2,000 patients, 200 random draws each.

## Primary comparison
Unchanged minus both re-tuned (full local sample), LightGBM, budget 20, in the target test split, separately for A to B and B to A. 95% CI from 2,000 paired bootstrap samples of test patients. The two directions are not pooled, and a general statement needs both. Meaningful difference: 5 percentage points. Intervals treat the fitted model and tuned policy as fixed; the whole pipeline is repeated with five other split seeds to show the rest of the variation.

## Secondary
Arms 2 and 3 against arm 4; workload of every arm; every rule as the source rule (does the answer depend on where one starts?); size of local sample; logistic model; budgets 10 and 40; a model without measurement-timing features; a model trained in the new hospital; AUROC; alerts per timely-detected patient. Descriptive, no correction for multiplicity.

## Capacity part (simulation; real scores, simulated unit)
- **Unit.** Patients drawn at random with replacement from the target test split arrive by a Poisson process, rate set so the mean census is 120. 14 days to fill the unit, then 60 days measured.
- **Capacity.** One review per hour at all hours (20 per 100 patient-days). Secondary: half and double.
- **Queue.** A patient joins when the score reaches the entry threshold, if not already waiting and not reviewed in the previous 4 h; stays until reviewed or the record ends. Entry thresholds are set for 40 alerts per 100 patient-days (twice capacity) with the 4 h rule: (S1, main) in the source hospital and moved unchanged; (S2) in the local validation split; (S3) no threshold, everyone is eligible.
- **Order.** Highest current score; greatest rise (logit now minus 6 h earlier or first available); never reviewed first, then highest score; longest wait; hybrid = logit + 1.0 if never reviewed + 0.5 x rise + 0.05 x hours waiting (weights fixed here, not tuned); random (lower reference); oracle that knows onset and serves patients in their window with the nearest onset first (upper reference). Ties at random.
- **Outcome.** Distinct sepsis patients with a review inside the 12 h window per 100 available slots.
- **Uncertainty.** 200 replicates (100 for secondary capacities); each first resamples test patients and then simulates arrivals; all orders share the same arrivals. Percentile intervals therefore cover both sampling of patients and chance over 60 days.

## Limits stated in advance
Two US systems, historical ICU records, one label definition based partly on clinician action; records cut shortly after onset; no clinician response observed, so nothing here measures benefit of treatment.

## Addendum v1.1 (2026-12-28, after results were seen)
The locked v1.0 text is kept in `02_Protocol/PROTOCOL_v1.0.md`; the hash in `protocol_lock.json` refers to that file. The primary outcome, comparison, budget and window are unchanged.

**Correction.** A helper in the feature code failed on records shorter than the lag when called on a single patient (found by the leakage check). It does not affect the full-data run, where the code path is never reached.

**Weakness found in the primary outcome.** Independent review of each alert gives a patient with many alerts in the window many chances, so under heavy overload the outcome favours rules that alert more often. In the B to A direction this led the "rule re-tuned" arm to choose hourly alerts at about 20 times the budget. The outcome was not changed. Analyses 2 and 3 below address it.

**Post hoc analyses**
1. Workload at the unchanged threshold for cooldowns from 0 h to one alert per stay.
2. Rule re-tuning restricted to rules that keep the budget locally (otherwise the rule with least workload).
3. Harsher budget penalty: all of a patient's alerts reviewed, or none, with probability B/W.
4. Mean predicted against labelled hourly risk, and workload by time in the ICU.
5. A model without ICU hour, hours since measurement or laboratory counts.
6. Queue with a 12 h instead of a 4 h pause after each review.

**Timing of the commit.** `RESEARCH_INTEGRITY.md` asks for the protocol to be in git before the definitive run. That did not happen here: v1.0 was hashed at 01:41 UTC on 2026-12-28, before scoring, but first entered git at 02:32 UTC (commit 6db4556), when the A to B results already existed. The order of events therefore rests on a hash and time stamp written by the analysis program itself and not on the git history.
