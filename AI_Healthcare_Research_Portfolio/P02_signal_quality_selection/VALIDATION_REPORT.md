# Validation report
**Who checked.** The same AI system wrote the study code and the check. Neither a second AI agent nor a second person was involved.

**Known-answer, null and broken cases:** 23 of 23 pass (`05_Results/known.json`). They include synthetic pulses with a known rate, motion stronger than the pulse, a four-window example worked by hand, random indices (selection error and primary contrast near zero), an index that rejects high heart rates (selection strongly negative), and a misaligned reference (error rises).

**Main results recomputed from the extracted signals**, with separately written filtering, spectra, beat detection, template index, reference rates and tests

| | Study | Check |
|---|---|---|
| Daily activity: windows | 16,181 | 16,181 |
| Daily activity: primary outcome | −0.80 | −0.80 |
| Daily activity: P | 0.423 | 0.423 |
| Daily activity: selection error | −5.85 | −5.87 |
| Daily activity: measurement error | −4.45 | −4.45 |
| Exercise: primary outcome | +3.53 | +3.61 |
| Exercise: selection error | −2.31 | −2.34 |
| Exercise: measurement error | +17.29 | +17.36 |

Small differences are expected: the check filters in the frequency domain and computes the reference from R peaks.

**External plausibility.** Mean error per window in the daily-activity data was 15.7 bpm; the dataset's authors report 15.56 bpm for a comparable method (SpaMa) with overlapping windows.

**Shared pieces.** Extracted signals, polarity, the algorithm's definition and its constants.

**Not checked independently:** other estimators and indices, remedies, activity retention, peak and time above 100 bpm, sensitivity and post hoc analyses, confidence intervals, figures.
