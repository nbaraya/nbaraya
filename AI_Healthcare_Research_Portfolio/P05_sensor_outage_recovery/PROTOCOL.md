# P05 analysis protocol, v1.0 (2026-12-28T02:41Z)
Internal protocol, not publicly preregistered.

## Seen before writing
Literature. Counts of participants, readings, gaps and glucose summaries for all participants (`05_Results/data_summary.json`). **Forecast errors have been computed only among training participants** (models fitted on 58 of them, evaluated on the other 70), to write the code and choose the primary model. In that development run (30-minute horizon, 60-minute outage) the integrated excess error was 0.21 mg/dL·h for interpolation, 0.82 for forward fill and 1.32 for waiting, and 25 natural gaps were examined. The direction of the main result is therefore expected. No forecast or error has been computed for any test participant.

## Question
After a glucose sensor reconnects, how long do short-term forecasts stay worse than they would have been without the outage, and which way of handling the gap loses least once a missing forecast is also counted as a loss?

## Data
Hall 2018 (S1 Data, CC BY, 57 people, Dexcom G4), Colás 2019 (S1 File, CC BY, 208 people, about 2 days), BIG IDEAs 1.1.2 (PhysioNet, ODC-By, 16, Dexcom G6), D1NAMO diabetes subset (Zenodo 5651217, CC BY-SA, 9 with type 1 diabetes). Not used: Weinstock/JAEB (needs acceptance of terms with name and email); CGMacros (glucose was interpolated to one minute before release, so real gaps are hidden and interpolation would be favoured).
Hall and Colás participants: SHA-256 of "P05"+identifier, mod 100, below 50 = training (128); others = test (137). BIG IDEAs and D1NAMO are test only. Expected test participants: up to 162.

## Episodes
Runs of readings 4 to 6 minutes apart; nothing is filled. An episode needs 24 readings before, n readings that are hidden (n = 3, 6, 12, 24; 15, 30, 60, 120 minutes), then 36 readings. Every third possible start is used (15-minute spacing). Forecasts are issued at the 24 readings after reconnection (0 to 115 minutes). Hidden readings are blanked before any strategy is applied. Backfilled readings are assumed not to arrive.
*Rapid change:* absolute change over the last 15 minutes before the outage of at least 1 mg/dL/min. Uses only pre-outage readings.

## Forecasts
Direct forecast of the change from the current reading, from the last 12 readings (60-minute window). **Primary model: histogram gradient boosting** (200 trees, rate 0.06, 31 leaves), chosen because it had the lower error with complete data in development. Secondary: ridge regression. Forecasts limited to 40 to 400 mg/dL.

## Strategies
1. *Complete* (reference): the hidden readings are given back.
2. *Forward fill:* last reading before the outage.
3. *Online Gaussian process:* gap filled from pre-outage readings only and not revised.
4. *Interpolation:* straight line from the last reading before to the first after the outage. Causal, because both are in the past when a forecast is issued.
5. *Revised Gaussian process:* gap re-estimated at each forecast from all readings so far, both sides. Covariance fitted to training participants.
6. *Indicators:* one model trained on half intact, half outage windows with missing entries marked, time since reconnection and outage length. (Boosting: entries left missing. Ridge: forward fill plus flags.)
7. *Retrained:* interpolation, with the model refitted on half intact, half outage windows.
8. *Submodels* (ridge only): a separate model for each number of readings since reconnection.
9. *Wait:* no forecast until 12 new readings exist (first forecast at 55 minutes).
Also shown: *last value*, the current reading used as the forecast.
Training outages have lengths of 2 to 30 readings, not only the tested ones.

## Scoring when there is no forecast (fixed now, because it decides the answer)
When a strategy gives no forecast, the person still sees the current glucose reading. The missing forecast is therefore scored as if the current reading were the forecast. Unavailability costs exactly what the forecast would have added.
Two other views are always reported: (a) *issued only*: error only when a forecast is given, in which waiting has zero excess by construction, with the share of times without a forecast; (b) the *break-even charge*: the cost per missing forecast, in mg/dL of absolute error, at which waiting equals another strategy, so that readers can apply their own.

## Primary outcome (one)
**Excess absolute error integrated over the first two hours after reconnection:** the sum over 24 forecast times of (absolute error of the strategy minus absolute error of the complete-data reference) x 5 minutes, in mg/dL·h. Episodes are averaged within participant, then participants equally. **Primary setting: 60-minute outage, 30-minute horizon, all eligible starts, boosting, test participants.** Primary contrast: interpolation minus waiting. All strategies are reported.
95% intervals: 4,000 bootstrap resamples of participants within data set.

## Secondary
- *Recovery time:* first time from which the participant-averaged excess stays at or below 10% of the reference's mean error to the end of two hours; also 5% and 20%. With a finite window all fixed-model strategies return to zero by 55 minutes by construction; this is stated.
- Horizon 60 minutes; outages 15, 30, 120; ridge; windows of 30 and 120 minutes (ridge, 60-minute outage); each data set; root-mean-square error; share of resamples in which each strategy ranks first; share of participants for whom a strategy beats waiting.
- Rapid minus steady starts, paired within participants who have both.
- *Natural gaps* in test participants: 12.5 to 185 minutes between readings, 2 h unbroken before, 3 h after. The outage has no truth, so there is no complete reference; strategies are compared with waiting and with the participants' usual error. Expected to be few; descriptive.
No hypothesis tests; no correction for multiplicity.

## Checks
Separately written program for the primary setting; known answers (constant and straight-line glucose), a leak test (altering hidden or later readings must not change any forecast), a broken version that is allowed to see the hidden readings.

## Limits stated in advance
Mostly people without diabetes; no insulin or meal inputs; the sensor is assumed accurate on reconnection in controlled outages; removed readings come from intact stretches; error in mg/dL is not harm; participants in training data come from two of the four data sets.

## Frozen files (SHA-256)
- `02_prepare.py`: ab0b932f8f547139960fd53d5d9e827cc93ae2a710e3afc20b399949ed1f651b
- `outage.py`: 39e2a907c94474eb8abe1250c77cae4a1197ac681b172d6e1957820ccdd50715
- `03_run.py`: 5bbe11fd0ce9f5d67da6e8c3979b0ee4bd9c72ed9fd7799c8749b82e97291930
- `04_analyse.py`: 056321b03c2bd451f3ccc1cc9b8991988df7639201c4cca64403752b900be5c8
- `05_natural.py`: dc77bb045f3583e5baac9d5fba8d1c23d19af8d15575f53d8b188140b62a1967

---
# Addendum 1 (2026-12-28, after the test results were seen)
The primary outcome, setting, scoring rule, strategies and frozen code were **not** changed. `02_Protocol/PROTOCOL_v1.0.md` is the locked version.

**Deviation: no version-control record of timing.** The lock time (2026-12-28T02:41:52Z) and hash were recorded only by the project's own file, `05_Results/protocol_lock.json`. The protocol was **not** in git before the results existed. Version control therefore does not show that the protocol came first, and no outside party can confirm the order. `RESEARCH_INTEGRITY.md` item 2 asks for a commit before the definitive run; that was not met.

**Post hoc analyses** (`06_posthoc.py`): the first and second forecast after reconnection compared with the current reading; holding back the first 0 to 11 forecasts before interpolating; the primary contrast with data sets weighted equally.

**Corrections to the test program, not to the study code.** On the first run, 3 of 38 constructed tests failed. Two expected forward fill to be worse than complete data at the first reading on a straight line, which need not hold; one counted 84 readings in an episode instead of 72. The study code was right and was not touched. A test meant to show that a cheating strategy is caught could never fail; it was replaced by one that can.

**Not done:** Kalman filter (a Gaussian process was used as the past-only method); boosting with pattern submodels; windows other than 60 minutes for boosting; effect on hypoglycemia alarms.
