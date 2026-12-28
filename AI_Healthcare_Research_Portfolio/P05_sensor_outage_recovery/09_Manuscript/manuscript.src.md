---
title: "Glucose forecasts after a sensor outage: how long they stay unreliable, and whether to bridge the gap or wait"
---

**Author:** Naman Baraya, Washington University School of Medicine in St. Louis, St. Louis, Missouri, USA

**Corresponding author details, ORCID:** [AUTHOR TO COMPLETE]

**Alternative titles:** (1) Recovery of short-term glucose forecasts after simulated sensor outages: a comparison of gap-handling strategies that counts missing forecasts. (2) Bridge or wait? Glucose forecasting after a continuous glucose monitor reconnects.

**Keywords:** continuous glucose monitoring; forecasting; missing data; imputation; sensor outage; availability

## Abstract

**Objective.** To measure how long short-term glucose forecasts stay unreliable after a sensor reconnects, and which way of handling the gap loses least when missing forecasts are counted.

**Methods.** We inserted outages of 15 to 120 minutes into complete recordings from four open data sets. Models used the last 60 minutes of glucose and were trained on {{data_summary:train_n|i}} people. The primary outcome was excess absolute error of 30-minute forecasts over the two hours after a 60-minute outage, relative to complete data, in {{results:primary/participants|i}} other people. A missing forecast was scored as if the current reading were the forecast. The protocol was internal and unregistered.

**Results.** Excess error was {{results:primary/arms/interp/integrated/est|f2}} mg/dL·h with interpolation between the readings on either side of the gap, {{results:primary/arms/ffill/integrated/est|f2}} with forward fill and {{results:primary/arms/wait/integrated/est|f2}} when forecasts were withheld until a full window was available (interpolation minus waiting {{results:primary/arms/interp/minus_wait/est|s2}}, 95% CI {{results:primary/arms/interp/minus_wait/ci|s2}}). With interpolation, excess error fell below 10% of the usual error {{results:primary/arms/interp/recovery_min/est|i}} minutes after reconnection; with forward fill, {{results:primary/arms/ffill/recovery_min/est|i}} minutes. The first interpolated forecast was no better than the current reading (post hoc). In {{natural:gb_all/gaps|i}} real gaps the direction was the same but less certain. If missing forecasts were ignored, waiting would appear perfect.

**Conclusion.** For these models, bridging the gap once the sensor returned was better than waiting or carrying the old value forward. Differences in average error were small, few participants had diabetes, and clinical consequences were not studied.

## Introduction

Continuous glucose monitors report a value about every five minutes, and the readings are used to judge glucose control [@battelino]. They can also be used to forecast glucose over the next half hour or hour. The readings sometimes stop, because of a lost connection, pressure on the sensor or a temporary sensor error. Gaps of this kind are common enough to have been modeled from real recordings [@drecogna; @emami].

When the sensor returns, the forecasting model has a problem. It expects an unbroken window of past readings, and part of that window is missing. The system must either fill the hole, use a model that accepts missing entries, or say nothing until the window is full again. The last option looks safe, but it leaves the user without a forecast.

Earlier work has addressed neighboring questions. Missing readings affect summary measures of glucose control, and long gaps do so more than scattered ones [@akturk; @cichosz]. Several studies compare methods for reconstructing the missing values themselves [@onlineimp; @cair; @stationarity]. One of them found that straight-line interpolation works well when glucose is stable but distorts rapid changes [@stationarity]. Among forecasting studies, one compared imputation methods for 30-minute prediction [@jeon], another extrapolated the earlier trend across gaps [@zhu], and a recent benchmark interpolated gaps of up to two hours and split recordings at longer ones [@foundation]. Recent evaluation work has also argued that average accuracy can hide failures in the situations that matter [@taskaware]. In other fields, recurrent networks with missingness indicators and separate submodels for each pattern of missing data have been proposed [@lipton; @grud; @fletcher], and missing data have been studied in wind-farm forecasting [@wind].

In our search we did not find a study of what happens to forecast error minute by minute after a glucose sensor reconnects, nor one that charges a strategy for the forecasts it does not give. The second point matters. If error is averaged only over the forecasts issued, a system can improve its score by staying silent.

We asked how long forecasts remain worse than they would have been without the outage, and which strategy loses least when error and unavailability are both counted.

## Methods

### Data

We used four open data sets with participant-level recordings at five-minute intervals (Table 1): Hall and colleagues [@hall], Colás and colleagues [@colas], the BIG IDEAs Lab data set [@bent] from PhysioNet [@physionet], and the diabetes subset of D1NAMO [@dubosson]. The first three contain mostly people without diabetes or at risk of it. D1NAMO contains people with type 1 diabetes. We excluded one data set listed in a public benchmark [@glucobench] because its download requires acceptance of terms with a name and email address, and another because its values had been interpolated to one minute before release, which hides real gaps.

A hash of the participant identifier divided the Hall and Colás participants into training and test groups. BIG IDEAs and D1NAMO were used for testing only. No participant was in both groups.

**Table 1. Data sets**

| | Training | Test: Hall | Test: Colás | Test: BIG IDEAs | Test: D1NAMO |
|---|---|---|---|---|---|
| Participants | {{data_summary:train_n|i}} | {{data_summary:hall_test/participants|i}} | {{data_summary:colas_test/participants|i}} | {{data_summary:bigideas_test/participants|i}} | {{data_summary:d1namo_test/participants|i}} |
| Readings | {{data_summary:train_readings|i}} | {{data_summary:hall_test/readings|i}} | {{data_summary:colas_test/readings|i}} | {{data_summary:bigideas_test/readings|i}} | {{data_summary:d1namo_test/readings|i}} |
| Median days per person | {{data_summary:train_days|f1}} | {{data_summary:hall_test/median_days|f1}} | {{data_summary:colas_test/median_days|f1}} | {{data_summary:bigideas_test/median_days|f1}} | {{data_summary:d1namo_test/median_days|f1}} |
| Mean glucose (SD), mg/dL | {{data_summary:train_mean|f0}} ({{data_summary:train_sd|f0}}) | {{data_summary:hall_test/mean|f0}} ({{data_summary:hall_test/sd|f0}}) | {{data_summary:colas_test/mean|f0}} ({{data_summary:colas_test/sd|f0}}) | {{data_summary:bigideas_test/mean|f0}} ({{data_summary:bigideas_test/sd|f0}}) | {{data_summary:d1namo_test/mean|f0}} ({{data_summary:d1namo_test/sd|f0}}) |
| Participants in primary analysis | none | {{results:ds_hall/participants|i}} | {{results:ds_colas/participants|i}} | {{results:ds_bigideas/participants|i}} | {{results:ds_d1namo/participants|i}} |

*Training participants come from Hall and Colás.*

### Simulated outages

We took unbroken runs of readings and hid 3, 6, 12 or 24 consecutive readings, giving outages of 15, 30, 60 or 120 minutes. Each episode needed two hours of readings before the outage and three hours after it. Possible starting points at 15-minute spacing were all used. A forecast was due at each of the 24 readings in the two hours after reconnection. The hidden readings were erased before any strategy was applied.

We assumed that the missing readings never arrive. This is not always so. One manufacturer states that after a lost connection its app fills in up to 3 or 24 hours of readings, depending on the model ([Dexcom](https://www.dexcom.com/en-gb/blog/troubleshoot-common-dexcom-issues-and-alerts)). Our results concern outages in which the readings are truly lost.

An outage was said to begin during rapid change if glucose had moved by at least 1 mg/dL per minute over the preceding 15 minutes.

### Forecasting models

Each model predicted the change in glucose from the current reading to 30 minutes later (primary) or 60 minutes later, using the last 12 readings. The primary model was gradient boosting. A linear ridge model was secondary. We chose boosting because it was more accurate with complete data among training participants. No insulin, meal or activity data were used.

### Strategies

- **Forward fill:** the last reading before the outage fills the gap.
- **Online Gaussian process:** the gap is estimated from the readings before the outage and never revised, as an imputation program running during the outage would do.
- **Interpolation:** a straight line joins the last reading before the outage and the first one after it. This uses no future information, because both readings are in the past when the forecast is made.
- **Revised Gaussian process:** the gap is re-estimated at each forecast from all readings so far, on both sides.
- **Missingness indicators:** one model, trained on intact and interrupted windows, is told which entries are missing, the time since reconnection and the length of the outage.
- **Retraining:** interpolation, with the model retrained on a mixture of intact and interrupted windows.
- **Submodels** (ridge only): a separate model for each number of readings since reconnection [@fletcher].
- **Waiting:** no forecast until 12 new readings are available, 55 minutes after reconnection.

The reference was the original model given the hidden readings.

### Counting a missing forecast

How silence is scored decides the comparison, so we fixed the rule in advance. A person without a forecast can still see the current glucose value. We therefore scored each missing forecast as if the current reading had been the forecast. Silence then costs exactly what the forecast would have added.

We also report two other views. The first counts only the forecasts issued, together with the share of times without one. The second is the break-even charge: the cost per missing forecast, in mg/dL of error, at which waiting and interpolation would be equal. Readers who value a missing forecast differently can apply their own figure.

### Outcomes and analysis

The primary outcome was the excess absolute error integrated over two hours: at each of the 24 forecast times, the absolute error of the strategy minus that of the reference, multiplied by five minutes and added up. It is expressed in mg/dL·h; dividing by two gives the average excess in mg/dL. The primary setting was a 60-minute outage and a 30-minute horizon, and the primary contrast was interpolation minus waiting.

Recovery time was the first moment from which the average excess stayed at or below 10% of the reference error. Because the model looks back 60 minutes, every strategy that uses the original model must return to zero excess at 55 minutes. The question is how much sooner it does so.

Episodes were averaged within each person and people were then weighted equally. The 95% confidence intervals come from 4,000 bootstrap samples of participants within data sets. There were no hypothesis tests. Rapid and steady outages were compared within participants who had both.

### Real gaps

We also studied gaps of 12.5 to 185 minutes that occurred in test participants, with two unbroken hours before and three after. The true values during such gaps are unknown, so no complete-data reference exists. We compared the strategies' errors with those of waiting.

### Protocol and checks

An analysis protocol was written before forecasts were made for test participants. The time was recorded only by the project's own lock file. The protocol had not been placed under version control before the results existed, so the order cannot be confirmed independently. It was not publicly registered. Results among training participants had been seen when it was written, so the direction of the main finding was expected. Analyses added later are marked *post hoc*.

A second program, written separately by the same AI system, rebuilt the primary analysis from the raw files. The study code was also given {{known:cases|i}} constructed tests, including constant and straight-line glucose, changes to the hidden and later readings, and a strategy built to cheat.

## Results

The primary analysis included {{results:primary/participants|i}} participants and {{results:primary/episodes|i}} outages. With complete data, the average error of the 30-minute forecast was {{results:primary/reference_mae/est|f2}} mg/dL (95% CI {{results:primary/reference_mae/ci|f2}}). Using the current reading as the forecast gave {{posthoc:usual_last_value_error_all_test/est|f2}} mg/dL.

### Error and unavailability together

Table 2 and Figure 1 show the primary results. Interpolation had an excess error of {{results:primary/arms/interp/integrated/est|f2}} mg/dL·h and waiting {{results:primary/arms/wait/integrated/est|f2}}, a difference of {{results:primary/arms/interp/minus_wait/est|s2}} (95% CI {{results:primary/arms/interp/minus_wait/ci|s2}}). Interpolation did better than waiting in {{results:primary/arms/interp/participants_better_than_wait|p0}}% of participants. Spread over two hours, the difference is about 0.5 mg/dL of average error.

The revised Gaussian process had the lowest excess, but its advantage over the straight line was very small ({{results:primary/arms/gp_revised/minus_interp/est|s2}} mg/dL·h; 95% CI {{results:primary/arms/gp_revised/minus_interp/ci|s2}}). Indicators and retraining did not improve on plain interpolation. The two methods that filled the gap from earlier readings alone, forward fill and the online Gaussian process, had about four times the excess of interpolation, though still less than waiting.

**Table 2. Two hours after a 60-minute outage, 30-minute forecasts, primary model**

| Strategy | Excess error, mg/dL·h (95% CI) | Difference from waiting (95% CI) | Error of first forecast, mg/dL | Minutes to recovery | Times without a forecast, % |
|---|---|---|---|---|---|
| Interpolation | {{results:primary/arms/interp/integrated/est|f2}} ({{results:primary/arms/interp/integrated/ci|f2}}) | {{results:primary/arms/interp/minus_wait/est|s2}} ({{results:primary/arms/interp/minus_wait/ci|s2}}) | {{results:primary/arms/interp/mae_first/est|f1}} | {{results:primary/arms/interp/recovery_min/est|i}} | {{results:primary/arms/interp/share_no_forecast|p0}} |
| Revised Gaussian process | {{results:primary/arms/gp_revised/integrated/est|f2}} ({{results:primary/arms/gp_revised/integrated/ci|f2}}) | {{results:primary/arms/gp_revised/minus_wait/est|s2}} ({{results:primary/arms/gp_revised/minus_wait/ci|s2}}) | {{results:primary/arms/gp_revised/mae_first/est|f1}} | {{results:primary/arms/gp_revised/recovery_min/est|i}} | {{results:primary/arms/gp_revised/share_no_forecast|p0}} |
| Missingness indicators | {{results:primary/arms/indicators/integrated/est|f2}} ({{results:primary/arms/indicators/integrated/ci|f2}}) | {{results:primary/arms/indicators/minus_wait/est|s2}} ({{results:primary/arms/indicators/minus_wait/ci|s2}}) | {{results:primary/arms/indicators/mae_first/est|f1}} | {{results:primary/arms/indicators/recovery_min/est|i}} | {{results:primary/arms/indicators/share_no_forecast|p0}} |
| Retrained with outages | {{results:primary/arms/retrained/integrated/est|f2}} ({{results:primary/arms/retrained/integrated/ci|f2}}) | {{results:primary/arms/retrained/minus_wait/est|s2}} ({{results:primary/arms/retrained/minus_wait/ci|s2}}) | {{results:primary/arms/retrained/mae_first/est|f1}} | {{results:primary/arms/retrained/recovery_min/est|i}} | {{results:primary/arms/retrained/share_no_forecast|p0}} |
| Online Gaussian process | {{results:primary/arms/gp_online/integrated/est|f2}} ({{results:primary/arms/gp_online/integrated/ci|f2}}) | {{results:primary/arms/gp_online/minus_wait/est|s2}} ({{results:primary/arms/gp_online/minus_wait/ci|s2}}) | {{results:primary/arms/gp_online/mae_first/est|f1}} | {{results:primary/arms/gp_online/recovery_min/est|i}} | {{results:primary/arms/gp_online/share_no_forecast|p0}} |
| Forward fill | {{results:primary/arms/ffill/integrated/est|f2}} ({{results:primary/arms/ffill/integrated/ci|f2}}) | {{results:primary/arms/ffill/minus_wait/est|s2}} ({{results:primary/arms/ffill/minus_wait/ci|s2}}) | {{results:primary/arms/ffill/mae_first/est|f1}} | {{results:primary/arms/ffill/recovery_min/est|i}} | {{results:primary/arms/ffill/share_no_forecast|p0}} |
| Waiting | {{results:primary/arms/wait/integrated/est|f2}} ({{results:primary/arms/wait/integrated/ci|f2}}) | reference | none given | {{results:primary/arms/wait/recovery_min/est|i}} | {{results:primary/arms/wait/share_no_forecast|p0}} |

*The first forecast with complete data had an error of {{results:primary/arms/complete/mae_first/est|f1}} mg/dL. Waiting is scored with the current reading until its first forecast.*

![**Figure 1. Forecast error after a 60-minute outage.** A, excess absolute error of the 30-minute forecast over the complete-data reference; shading shows 95% confidence intervals. The revised Gaussian process is omitted because it nearly overlaps interpolation. Waiting is scored with the current reading until 55 minutes. B, the errors themselves.](../07_Figures/figure1.png)

### The answer depends on counting silence

Waiting gave no forecast at {{results:primary/arms/wait/share_no_forecast|p0}}% of the times one was due. Scored only on the forecasts it issued, it had no excess error at all, by construction, and would rank first. Interpolation and waiting would be equal if each missing forecast were charged {{results:primary/arms/interp/mae_before_window/est|f1}} mg/dL (95% CI {{results:primary/arms/interp/mae_before_window/ci|f1}}), which is simply the error of the interpolated forecasts during that time. Relying on the current reading costs {{results:primary/arms/last_value/mae_before_window/est|f1}}. On this measure, waiting is preferable only for someone who would rather have no forecast than one with close to its usual error.

### How long forecasts stay unreliable

With interpolation, most of the excess was in the first forecast. Its error was {{results:primary/arms/interp/mae_first/est|f1}} mg/dL, against {{results:primary/arms/complete/mae_first/est|f1}} with complete data. That one time point accounted for {{posthoc:share_of_interp_excess_at_first_reading|p0}}% of the two-hour excess (*post hoc*). By the second reading, five minutes later, the excess was within 10% of the usual error; with a stricter 5% limit recovery took {{results:primary/arms/interp/recovery_margin5|i}} minutes. Forward fill and the online Gaussian process needed {{results:primary/arms/ffill/recovery_min/est|i}} minutes. They leave a sudden jump in the window at the moment of reconnection, which the model can read as a rapid change in glucose.

*Post hoc*, we compared the first forecasts with the current reading. The first interpolated forecast was slightly worse than the reading itself ({{posthoc:first_forecast_interp_minus_last_value/est|s2}} mg/dL; 95% CI {{posthoc:first_forecast_interp_minus_last_value/ci|s2}}). The second was better ({{posthoc:second_forecast_interp_minus_last_value/est|s2}}; {{posthoc:second_forecast_interp_minus_last_value/ci|s2}}). Holding back only the first forecast lowered the total by {{posthoc:hold_back_one_minus_none/abs|f2}} mg/dL·h, and every further forecast held back increased it.

### Length and timing of the outage

The length of the outage mattered greatly for forward fill, whose excess rose from {{results:L12_gb_15_30_all/arms/ffill/integrated/est|f2}} mg/dL·h after 15 minutes to {{results:L12_gb_120_30_all/arms/ffill/integrated/est|f2}} after 120 (Figure 2). It mattered less for interpolation ({{results:L12_gb_15_30_all/arms/interp/integrated/est|f2}} to {{results:L12_gb_120_30_all/arms/interp/integrated/est|f2}}), and recovery took {{results:L12_gb_120_30_all/arms/interp/recovery_min/est|i}} minutes at every length.

![**Figure 2. Excess error by length of outage.** Primary model, 30-minute forecasts. Bars show 95% confidence intervals.](../07_Figures/figure2.png)

About {{results:rapid_share|p0}}% of 60-minute outages began during rapid change. Among the {{results:rapid_minus_steady/60/participants|i}} participants with both kinds, these outages added {{results:rapid_minus_steady/60/wait/est|f2}} mg/dL·h to the cost of waiting (95% CI {{results:rapid_minus_steady/60/wait/ci|f2}}), {{results:rapid_minus_steady/60/ffill/est|f2}} to that of forward fill ({{results:rapid_minus_steady/60/ffill/ci|f2}}) and {{results:rapid_minus_steady/60/interp/est|f2}} to that of interpolation ({{results:rapid_minus_steady/60/interp/ci|f2}}). The effect faded with time. For 15-minute outages the added cost of waiting was {{results:rapid_minus_steady/15/wait/est|f2}}; for 120-minute outages there was no clear difference ({{results:rapid_minus_steady/120/wait/ci|f2}}), perhaps because the change was often over by the time the sensor returned.

### Other settings and data sets

Interpolation lost less than waiting in every simulated setting (Figure 3). The advantage was smaller for 60-minute forecasts ({{results:L12_gb_60_60_all/arms/interp/minus_wait/est|s2}}) and grew with the length of the model's window, because a longer window means a longer wait. It was smallest in the Hall data ({{results:ds_hall/arms/interp/minus_wait/est|s2}}; 95% CI {{results:ds_hall/arms/interp/minus_wait/ci|s2}}) and larger in the Colás data ({{results:ds_colas/arms/interp/minus_wait/est|s2}}), which supply most participants. In the Hall data forward fill did no better than waiting ({{results:ds_hall/arms/ffill/minus_wait/est|s2}}; {{results:ds_hall/arms/ffill/minus_wait/ci|s2}}). With the four data sets weighted equally it was {{posthoc:primary_contrast_datasets_equal/est|s2}} ({{posthoc:primary_contrast_datasets_equal/ci|s2}}; *post hoc*).

![**Figure 3. Interpolation compared with waiting across settings.** Below the primary result, each row changes one feature. The data sets use the primary setting. Bars show 95% confidence intervals; n is the number of participants.](../07_Figures/figure3.png)

Two strategies behaved differently in the ridge model. Forward fill became worse than waiting ({{results:L12_ridge_60_30_all/arms/ffill/minus_wait/est|s2}}; 95% CI {{results:L12_ridge_60_30_all/arms/ffill/minus_wait/ci|s2}}), with a first-forecast error of {{results:L12_ridge_60_30_all/arms/ffill/mae_first/est|f1}} mg/dL. So did indicators ({{results:L12_ridge_60_30_all/arms/indicators/minus_wait/est|s2}}; {{results:L12_ridge_60_30_all/arms/indicators/minus_wait/ci|s2}}), probably because a linear model with added flags cannot change how it weighs the other readings. Separate submodels had the lowest excess in ridge ({{results:L12_ridge_60_30_all/arms/submodels/integrated/est|f2}}), just ahead of interpolation ({{results:L12_ridge_60_30_all/arms/interp/integrated/est|f2}}).

In the {{results:ds_d1namo/participants|i}} participants with type 1 diabetes, retraining did much worse than interpolation ({{results:ds_d1namo/arms/retrained/integrated/est|f2}} against {{results:ds_d1namo/arms/interp/integrated/est|f2}} mg/dL·h). None of the training data came from that study.

### Real gaps

Of {{natural:gaps_total_12.5_185|i}} real gaps of 12.5 to 185 minutes, {{natural:gb_all/gaps|i}} in {{natural:gb_all/participants|i}} people had enough unbroken data around them. The median was {{natural:gb_all/median_missing_min|i}} minutes of missing readings. Interpolation again lost less than waiting ({{natural:gb_all/arms/interp/integrated_minus_wait/est|s2}} mg/dL·h; 95% CI {{natural:gb_all/arms/interp/integrated_minus_wait/ci|s2}}), with an interval that almost reached zero. Forward fill did not differ clearly from waiting ({{natural:gb_all/arms/ffill/integrated_minus_wait/est|s2}}; {{natural:gb_all/arms/ffill/integrated_minus_wait/ci|s2}}). For the {{natural:gb_10_25min_missing/gaps|i}} shortest gaps no strategy differed clearly from waiting.

After real gaps, average errors were above usual with every strategy, though imprecisely estimated. With interpolation the error was {{natural:gb_all/arms/interp/mae_2h/est|f1}} mg/dL over the two hours (95% CI {{natural:gb_all/arms/interp/mae_2h/ci|f1}}), against {{natural:gb_all/usual_error_complete/est|f1}} ({{natural:gb_all/usual_error_complete/ci|f1}}) for the same people with intact data.

### Checks

The second program gave the same number of participants and outages, an excess of {{independent:interpolation/est|f2}} for interpolation, {{independent:forward_fill/est|f2}} for forward fill and {{independent:wait/est|f2}} for waiting, and a primary contrast of {{independent:interpolation_minus_wait/est|s2}} ({{independent:interpolation_minus_wait/ci|s2}}). All {{known:passed|i}} constructed tests passed, after three faulty expectations in the test program were corrected; the study code was not changed.

## Discussion

After a simulated outage, forecasts were close to their usual accuracy from the second new reading onward, provided the gap was bridged once the sensor returned. Carrying the old value forward kept them unreliable for about 20 minutes. Withholding forecasts until a full window had accumulated was the most costly strategy in the primary analysis when silence was counted, and the cheapest when it was not.

The likely explanation is simple. A short-term forecast depends mostly on the current value and its recent slope. One new reading gives the value. Two give the slope. What happened during the outage adds little, so a rough reconstruction is good enough as long as it does not create a false jump. Straight-line interpolation can distort the shape of rapid changes [@stationarity], but that weakness hardly affected these forecasts. This would also explain why more elaborate methods gained almost nothing.

A practical distinction follows. Filling a gap during the outage and filling it afterwards are different tasks. A program that fills in values as time passes and leaves them unrevised will hand the model a jump when the true signal returns. Replacing those values after the first new reading takes one line of code and removed about three quarters of the excess error of forward fill. Interpolation may seem unsuitable for real-time use because it needs a reading from after the gap. After reconnection, that reading exists.

The first reading deserves caution. At that moment the interpolated forecast was no better than the reading itself, so a system could reasonably show the value alone and begin forecasting five minutes later. We found no support for waiting longer after simulated outages.

These differences should be kept in proportion. The gap between the best and worst strategies averages about half a milligram per deciliter over two hours, and the forecasts themselves improved on the current reading by only about one sixth. We measured error, not alarms, treatment decisions or harm. The case against waiting is mainly that it removes nearly half of the forecasts due in two hours, although most of those withheld would have been close to their usual accuracy.

Real gaps gave a more cautious message. The ranking was similar, but errors tended to stay above the usual level for the whole two hours. Real outages may happen at more difficult times, or the sensor may be less accurate when it returns. Our data cannot separate these explanations, and the simulated outages contain neither. The recovery time of five minutes should be read as the part of the problem caused by the missing window alone.

### Limitations

Few participants had diabetes, and only {{results:ds_d1namo/participants|i}} from the type 1 diabetes data set contributed to the primary analysis. Their glucose is more variable, and insulin and meals were not available to the models. The finding needs repeating in a large type 1 diabetes data set before it guides any product.

Most test participants came from one data set, although the direction was the same in all four. The Colás recordings came from an older recorder, and its values may be smoother than those of a live display, which could make forecasts look better than in use. The scoring rule for missing forecasts is a choice; we give the break-even charge for that reason. The models were small and used glucose alone. Larger models with longer windows might depend more on what happened during the outage, although the ridge model with a two-hour window recovered just as quickly. We did not study forecasts issued during the outage.

Episodes required several hours of unbroken readings, which may favor calmer periods. The timing of the protocol rests on our own record. The second program was written by the same AI system as the first, so a shared misunderstanding would not be detected.

## Conclusion

In recordings mostly from people without diabetes, a simulated outage disturbed 30-minute glucose forecasts for about five minutes when the gap was interpolated after reconnection, and for about 20 minutes when the old value was carried forward. Waiting for a full window gained little accuracy and left the user without a forecast for almost an hour. Studies of forecasting with missing data should report how often no forecast was given and how that was scored.

## Data availability

All data are public: Hall (S1 Data of the article, CC BY), Colás (S1 File of the article, CC BY), BIG IDEAs version 1.1.2 (PhysioNet, Open Data Commons Attribution License) and D1NAMO (Zenodo record 5651217, CC BY-SA 4.0). File hashes accompany this manuscript. The recordings are not redistributed.

## Code availability

The code, second program, protocol and saved outputs accompany this manuscript. [AUTHOR TO ADD PUBLIC REPOSITORY LINK]

## Ethics

The study used only public, de-identified recordings. [AUTHOR TO CONFIRM institutional requirements]

## Funding

[AUTHOR TO CONFIRM]

## Competing interests

[AUTHOR TO CONFIRM]

## Author contributions

[AUTHOR TO CONFIRM]

## Use of artificial intelligence

An AI system (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the analyses, drafted the manuscript and conducted internal critique under the author's direction. No second person verified the work. [AUTHOR TO CONFIRM after personal review; the author takes responsibility for the content.]

## References

{{REFERENCES}}
