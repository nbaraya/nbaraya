# P13 analysis protocol, v1.0 (2026-12-28)
Internal protocol, version-controlled, not publicly preregistered.

## Seen before writing
Dataset files; fitted risk models and held-out pool summaries (seed 0: diabetes readmission n=20,992, event rate 9.2%, AUROC 0.64, O:E 1.04; ICU death n=4,000, 14.2%, AUROC 0.86, O:E 1.06; five alternative splits similar). Literature. **No stream had been simulated and no monitor computed.**

## Question
When outcome labels arrive late, differ in lateness by outcome, and sometimes never arrive, how long does deterioration of a clinical risk model go undetected, how much of that is waiting for labels, and what does a faster monitor cost in robustness?

## Data and models (real)
- UCI Diabetes 130-US hospitals: first encounter per patient, deaths/hospice discharges excluded; outcome readmission <30 days. Split 50% train / 20% calibration / 30% pool.
- PhysioNet Challenge 2012 sets a and b: in-hospital death from first 48 h. Set a train/calibration (2,800/1,200), set b pool.
- LightGBM, fixed hyperparameters, then logistic recalibration on the calibration split. Models are never refitted afterwards.

## Streams (simulated)
Neither dataset has usable calendar time; record identifiers are **not** chronological. Each stream draws held-out patients with their real prediction and real outcome, with replacement, Poisson(λ) per day. Dates, delays, missingness and deterioration are all simulated. Independent unit = stream. Days 0-149 are burn-in with charts running; the change, if any, occurs at day 150 (τ) and alarms are read on days 150-514. Detection time = days from τ to the end of the first day on which the statistic exceeds its limit (minimum 1), truncated at 365.

### Label process (assumed, not estimated from data)
Lag L ~ gamma(mean 5, SD 4) days, rounded. T ~ uniform{1..30}.
- **Event-first (primary):** event label at T+L; non-event label at 30+L. This is how a 30-day readmission outcome works.
- Same-delay: both at T+L.
- Event-late: non-event at 30+L; event at 30+L+gamma(mean 20, SD 10) (adjudication or registry linkage).
Never arrives: 10% of events, 5% of non-events. Delays over 120 days are truncated to 120.

### Deterioration
Calibration drift: real non-events are converted to events with the probability that moves true risk from p to expit(logit p + log OR).
- **Step OR 1.5 (primary scenario)**; also OR 1.25 and 2.0; gradual rise to OR 1.5 over 120 days; prevalence change (resampling events with odds ×1.5); prediction-feed failure (half of patients receive another patient's prediction).
### No deterioration (negative controls)
No change; case-mix change (sampling weight ∝ exp(0.5 logit p), outcome given prediction unchanged); volume ×1.5 and ×0.67; faster labels (mean lag 5→1); slower labels (5→15); better event ascertainment (90→100%); worse (90→75%). Lag SD scales with the mean. Changes apply to patients predicted from τ.
### Masking
Step OR 1.5 together with volume ×0.67, slower labels, or worse ascertainment.

## Monitors (4 label strategies × 2 charts; one-sided for excess events)
Charts: (i) log-likelihood-ratio CUSUM against OR 1.5; (ii) rolling 60-day O:E ratio.
- **Oracle:** true outcome of every patient on the prediction day.
- **Complete-case:** CUSUM adds a patient's score on the day the label arrives; O:E uses patients predicted in the last 60 days whose labels have arrived.
- **Fixed maturity window:** patients enter M days after prediction if labelled by then; M = smallest day by which ≥95% of eventually arriving labels have arrived for both outcomes.
- **Delay-adjusted:** CUSUM on the full observed-data likelihood. A pending patient at age a contributes log{[p'S1(a)+(1-p')S0(a)]/[pS1(a)+(1-p)S0(a)]}, where S_y is the probability of still being unlabelled, including never. O:E compares events so far with Σ p·F1(age).
Misspecified delay-adjusted CUSUMs: outcome-independent delay assumed; lag L ignored; full ascertainment assumed.

**Matching:** each monitor's limit is the 90th percentile of its maximum over the 365 monitored days in 4,000 no-change streams with the same dataset, volume and label process, i.e. 10% false-alarm probability per year. An independent 2,000 no-change streams check it.

## Primary outcome and contrast
Restricted mean detection time (RMDT, 365 d). **Primary contrast:** maturity-window CUSUM minus delay-adjusted CUSUM; diabetes model, 30 patients/day, event-first, step OR 1.5; paired on 2,000 streams. Direction expected from earlier work: positive. Smallest meaningful difference 7 days.
95% CI: 1,000 bootstrap resamples of the no-change streams (limits re-derived) and of the change streams. This covers Monte Carlo error only, not uncertainty about real hospitals.

## Key secondary
1. Decomposition: evidence time = oracle RMDT; label cost = RMDT − oracle RMDT, by volume (10, 30, 100/day).
2. False-alarm probability after each benign change, limits unchanged. "Material" inflation = ≥20% (twice nominal). Predictions: complete-case CUSUM inflated by volume ×1.5, delay-adjusted not; delay-adjusted inflated by faster labels; all label-based charts inflated by better ascertainment.
3. Masking: RMDT and detection by 90 days.
4. Misspecification: RMDT with limits re-matched, and false-alarm probability if the limit from the correctly specified chart is used.
5. Other label processes; severities; ICU model at 10/day (all scenarios) and 30/day (none, step); five alternative splits.
Sensitivity: 5% and 20% false-alarm probability; median detection time.

## Replicates
At SD ≈ 25 days for a paired difference, 2,000 streams give a Monte Carlo SE ≈ 0.6 days; for a probability of 10%, 0.7 points (0.5 with 4,000). Alternative splits: 2,000 no-change and 1,000 step streams.

## Multiplicity
One primary contrast. The rest is descriptive with Monte Carlo intervals.

## Known limitations
Resampled streams lack seasonality, clustering, repeat patients and clinician response; label process assumed; reference delay model is exactly right by construction (hence misspecification tests); two old public datasets; excess-event direction only.

## Deviations and additions
1. **2026-12-28, after part A and the ICU results were seen (post hoc).** The 43-day maturity chart raised false alarms in ~100% of streams when labels slowed. We added one exploratory analysis: the same streams with a 75-day maturity window, long enough for ≥95% of labels under the slower process. It is labelled post hoc wherever reported. No prespecified outcome, scenario or limit was changed.
2. The "outcome-independent delay assumed" misspecification was not run as a separate chart. If S1 = S0 a pending patient contributes log 1 = 0, so that chart is algebraically the complete-case CUSUM (checked numerically in 06_Validation); the complete-case rows report it (the small effect of unequal missingness aside).
3. **2026-12-28, post hoc.** Dose-response for slower labels (mean lag 7 and 10 days, 2,000 streams each, no deterioration), added during internal review to see whether the 43-day window fails only under a tripled lag. Analytic label-capture fractions were computed to explain the mechanism.
