# Supplement

## S1. Every participant, best 50% of windows retained (bpm)
Daily activity (D) and exercise (W). Full table: `05_Results/participants.csv`.

| Person | ECG mean | Error per window, all | Error per window, retained | Selection error | Measurement error | Total error | Absolute total error, random deletion | Selection error, acceleration weighted |
|---|---|---|---|---|---|---|---|---|
| D1 | 74.8 | 12.1 | 6.0 | −4.2 | −2.1 | −6.2 | 5.0 | +1.0 |
| D2 | 82.5 | 13.7 | 5.6 | −5.2 | −1.9 | −7.1 | 6.3 | −1.2 |
| D3 | 89.0 | 12.0 | 5.4 | −5.0 | −2.9 | −7.9 | 9.0 | +0.5 |
| D4 | 87.9 | 18.9 | 12.2 | −3.0 | −8.4 | −11.4 | 13.0 | +0.7 |
| D5 | 125.8 | 37.3 | 20.8 | −6.8 | −19.7 | −26.5 | 36.3 | −2.0 |
| D6 | 119.5 | 20.4 | 7.2 | −7.4 | −4.9 | −12.3 | 18.7 | −0.4 |
| D7 | 86.7 | 5.8 | 2.9 | −7.6 | −0.6 | −8.3 | 3.4 | −0.4 |
| D8 | 74.3 | 14.9 | 10.4 | −2.0 | −2.5 | −4.5 | 4.3 | +0.2 |
| D9 | 87.2 | 22.2 | 16.7 | −2.2 | −7.2 | −9.4 | 11.6 | +0.4 |
| D10 | 87.5 | 11.5 | 3.3 | −6.2 | −1.9 | −8.1 | 8.4 | −1.2 |
| D11 | 102.6 | 20.6 | 6.4 | −12.5 | −4.3 | −16.7 | 18.9 | −4.2 |
| D12 | 71.4 | 12.1 | 7.9 | −3.3 | −4.1 | −7.4 | 6.9 | +0.4 |
| D13 | 89.2 | 9.4 | 3.5 | −8.9 | −1.0 | −9.9 | 6.4 | +0.8 |
| D14 | 89.7 | 11.7 | 4.7 | −6.3 | −2.4 | −8.7 | 8.3 | +0.3 |
| D15 | 79.7 | 12.4 | 5.1 | −7.3 | −2.8 | −10.1 | 9.9 | −1.1 |
| W1 | 82.3 | 27.5 | 44.2 | −12.1 | +41.0 | +28.8 | 19.2 | −4.5 |
| W2 | 103.7 | 54.9 | 48.4 | −3.6 | −22.8 | −26.4 | 39.0 | −0.9 |
| W3 | 110.6 | 49.4 | 56.0 | −3.0 | +39.3 | +36.2 | 26.4 | −1.9 |
| W4 | 175.7 | 36.8 | 51.7 | +2.0 | −48.0 | −46.0 | 32.6 | +2.0 |
| W5 | 124.3 | 39.7 | 46.4 | +0.1 | −17.0 | −16.8 | 13.5 | −0.1 |
| W6 | 99.9 | 29.3 | 24.7 | +1.2 | +7.4 | +8.5 | 9.8 | +0.1 |
| W8 | 81.0 | 88.4 | 95.7 | −3.5 | +93.5 | +90.0 | 87.1 | −0.9 |
| W9 | 102.0 | 44.1 | 46.5 | +0.5 | +45.0 | +45.5 | 42.3 | +0.5 |

## S2. Quality indices, 50% retained, motion-subtracted spectral peak
| Data | Index | Error per window | Selection error (95% CI) | Absolute total error | Primary contrast (95% CI) | Absolute selection error after acceleration weighting |
|---|---|---|---|---|---|---|
| Daily activity | Template correlation (primary) | 7.9 | −5.8 (−7.4 to −4.3) | 10.3 | −0.8 (−2.8 to +1.2) | 1.0 |
| Daily activity | Skewness | 13.1 | −5.6 (−7.2 to −4.1) | 14.7 | +3.6 (+2.2 to +5.1) | 1.9 |
| Daily activity | Spectral purity | 11.0 | −5.3 (−6.5 to −4.0) | 13.9 | +2.8 (+1.3 to +4.2) | 0.8 |
| Daily activity | Low acceleration | 8.5 | −9.6 (−11.0 to −8.2) | 14.6 | +3.5 (+1.6 to +5.4) | 8.3 |
| Daily activity | Oracle | 1.7 | −3.5 (−4.8 to −2.1) | 3.9 | −7.2 (−11.4 to −3.0) | 1.5 |
| Exercise | Template correlation (primary) | 51.7 | −2.3 (−6.1 to +1.5) | 37.3 | +3.5 (−3.2 to +10.3) | 1.4 |
| Exercise | Skewness | 46.6 | −0.8 (−2.8 to +1.2) | 33.1 | −0.6 (−5.9 to +4.6) | 1.5 |
| Exercise | Spectral purity | 46.4 | +2.2 (−1.0 to +5.5) | 36.5 | +2.7 (−9.5 to +15.0) | 2.2 |
| Exercise | Low acceleration | 41.2 | +1.8 (−2.3 to +5.9) | 31.0 | −2.8 (−11.9 to +6.3) | 3.8 |
| Exercise | Oracle | 22.9 | +1.2 (−3.8 to +6.2) | 15.2 | −18.5 (−25.5 to −11.5) | 2.7 |

## S3. Heart-rate methods, 50% retained, template correlation
| Data | Method | Error per window | Selection error (95% CI) | Absolute total error | Primary contrast (95% CI) | Absolute selection error after acceleration weighting |
|---|---|---|---|---|---|---|
| Daily activity | Motion-subtracted peak (primary) | 7.9 | −5.8 (−7.4 to −4.3) | 10.3 | −0.8 (−2.8 to +1.2) | 1.0 |
| Daily activity | Plain spectral peak | 8.3 | −5.8 (−7.4 to −4.3) | 11.3 | −2.8 (−5.1 to −0.5) | 1.0 |
| Daily activity | Path tracking | 4.9 | −5.8 (−7.4 to −4.3) | 9.3 | +1.6 (−0.4 to +3.6) | 1.0 |
| Daily activity | Beat detection | 4.8 | −5.8 (−7.4 to −4.3) | 7.7 | +2.4 (+0.4 to +4.4) | 1.0 |
| Exercise | Motion-subtracted peak (primary) | 51.7 | −2.3 (−6.1 to +1.5) | 37.3 | +3.5 (−3.2 to +10.3) | 1.4 |
| Exercise | Plain spectral peak | 47.9 | −2.3 (−6.1 to +1.5) | 37.8 | +4.8 (−1.7 to +11.3) | 1.4 |
| Exercise | Path tracking | 52.2 | −2.3 (−6.1 to +1.5) | 43.1 | +3.0 (−3.8 to +9.8) | 1.4 |
| Exercise | Beat detection | 30.7 | −2.3 (−6.1 to +1.5) | 27.0 | +0.5 (−3.5 to +4.5) | 1.4 |

## S4. Retention level, template correlation, motion-subtracted spectral peak
| Data | Retained, % | Error per window | Absolute selection error | Absolute measurement error | Absolute total error | Primary contrast |
|---|---|---|---|---|---|---|
| Daily activity | 100 | 15.7 | 0.0 | 11.1 | 11.1 | −0.0 |
| Daily activity | 90 | 13.9 | 0.6 | 9.5 | 10.1 | −1.0 |
| Daily activity | 80 | 12.4 | 1.5 | 8.0 | 9.5 | −1.6 |
| Daily activity | 70 | 10.9 | 2.5 | 6.7 | 9.3 | −1.8 |
| Daily activity | 60 | 9.5 | 3.9 | 5.6 | 9.5 | −1.6 |
| Daily activity | 50 | 7.9 | 5.8 | 4.4 | 10.3 | −0.8 |
| Daily activity | 40 | 6.0 | 7.9 | 3.1 | 11.0 | −0.0 |
| Daily activity | 30 | 4.4 | 10.5 | 1.9 | 12.3 | +1.2 |
| Daily activity | 20 | 2.9 | 14.3 | 1.0 | 15.2 | +4.1 |
| Exercise | 100 | 46.2 | 0.0 | 33.7 | 33.7 | +0.0 |
| Exercise | 90 | 46.7 | 0.4 | 34.3 | 34.3 | +0.7 |
| Exercise | 80 | 47.6 | 0.8 | 35.4 | 35.2 | +1.5 |
| Exercise | 70 | 48.4 | 1.5 | 35.9 | 35.3 | +1.6 |
| Exercise | 60 | 49.5 | 2.5 | 37.0 | 35.7 | +2.0 |
| Exercise | 50 | 51.7 | 3.3 | 39.2 | 37.3 | +3.5 |
| Exercise | 40 | 53.3 | 4.0 | 41.7 | 39.1 | +5.3 |
| Exercise | 30 | 54.5 | 5.2 | 42.8 | 39.0 | +5.2 |
| Exercise | 20 | 54.5 | 6.0 | 43.7 | 39.8 | +5.9 |

## S5. Sensitivity analyses
| Data | Analysis | Primary contrast (95% CI) | Selection error (95% CI) |
|---|---|---|---|
| Daily activity | overlapping | −0.7 (−2.7 to +1.3) | −5.9 (−7.5 to −4.2) |
| Daily activity | without development | −1.1 (−3.4 to +1.2) | −6.0 (−7.8 to −4.2) |
| Daily activity | without transition | +0.0 (−2.0 to +2.1) | −6.8 (−8.8 to −4.9) |
| Daily activity | offset 2s | −0.8 (−2.8 to +1.2) | −5.8 (−7.5 to −4.2) |
| Daily activity | offset 4s | −0.5 (−2.6 to +1.5) | −5.8 (−7.5 to −4.2) |
| Daily activity | offset 6s | −0.6 (−2.5 to +1.2) | −5.9 (−7.5 to −4.2) |
| Daily activity | reference shift minus 2s | −0.8 (−2.8 to +1.2) | −5.9 (−7.4 to −4.3) |
| Daily activity | reference shift plus 2s | −0.8 (−2.8 to +1.2) | −5.8 (−7.3 to −4.3) |
| Exercise | overlapping | +3.4 (−3.5 to +10.3) | −2.8 (−6.7 to +1.1) |
| Exercise | without development | +2.7 (−4.9 to +10.4) | −0.9 (−3.1 to +1.3) |
| Exercise | offset 2s | +0.8 (−7.9 to +9.4) | −2.9 (−7.0 to +1.3) |
| Exercise | offset 4s | +4.3 (−3.8 to +12.4) | −3.2 (−6.9 to +0.5) |
| Exercise | offset 6s | +3.6 (−3.6 to +10.8) | −2.7 (−6.6 to +1.1) |
| Exercise | reference shift minus 2s | +3.8 (−3.0 to +10.7) | −2.4 (−6.2 to +1.5) |
| Exercise | reference shift plus 2s | +3.9 (−2.9 to +10.7) | −2.4 (−6.2 to +1.5) |

## S6. Retention by activity, template correlation
| Data | Activity | People | Retained, % | ECG heart rate | Acceleration, g | Error per window |
|---|---|---|---|---|---|---|
| Daily activity | cycling | 15 | 45 | 123 | 0.24 | 23.8 |
| Daily activity | driving | 15 | 59 | 84 | 0.15 | 10.9 |
| Daily activity | lunch | 14 | 58 | 83 | 0.11 | 11.1 |
| Daily activity | sitting | 15 | 86 | 61 | 0.03 | 3.1 |
| Daily activity | stairs | 15 | 23 | 118 | 0.34 | 35.2 |
| Daily activity | table soccer | 15 | 23 | 91 | 0.25 | 26.8 |
| Daily activity | transition | 15 | 37 | 94 | 0.26 | 18.8 |
| Daily activity | walking | 14 | 23 | 100 | 0.34 | 25.0 |
| Daily activity | working | 14 | 71 | 76 | 0.06 | 7.9 |
| Exercise | high resistance bike | 3 | 32 | 117 | 0.07 | 36.8 |
| Exercise | low resistance bike | 5 | 38 | 107 | 0.09 | 27.0 |
| Exercise | run | 5 | 47 | 119 | 0.49 | 54.8 |
| Exercise | walk | 6 | 69 | 85 | 0.16 | 57.7 |
