# Supplement

## S1. Excess error by outage length and horizon, primary model (mg/dL·h)
| Setting | Interpolation | Revised GP | Indicators | Retrained | Online GP | Forward fill | Waiting |
|---|---|---|---|---|---|---|---|
| 15 min, 30-min forecast | 0.09 | 0.06 | 0.21 | 0.19 | 0.22 | 0.29 | 1.22 |
| 30 min, 30-min forecast | 0.16 | 0.12 | 0.23 | 0.24 | 0.48 | 0.55 | 1.24 |
| 60 min, 30-min forecast | 0.21 | 0.16 | 0.24 | 0.28 | 0.84 | 0.86 | 1.24 |
| 120 min, 30-min forecast | 0.22 | 0.18 | 0.25 | 0.29 | 1.14 | 1.16 | 1.23 |
| 15 min, 60-min forecast | 0.05 | 0.03 | 0.27 | 0.23 | 0.12 | 0.17 | 0.81 |
| 30 min, 60-min forecast | 0.10 | 0.05 | 0.26 | 0.23 | 0.25 | 0.30 | 0.85 |
| 60 min, 60-min forecast | 0.16 | 0.09 | 0.32 | 0.28 | 0.43 | 0.45 | 0.84 |
| 120 min, 60-min forecast | 0.19 | 0.14 | 0.32 | 0.30 | 0.58 | 0.57 | 0.85 |

## S2. Ridge model, 30-minute forecasts
| Setting | Interpolation | Revised GP | Indicators | Retrained | Submodels | Online GP | Forward fill | Waiting |
|---|---|---|---|---|---|---|---|---|
| 15 min outage | 0.05 | 0.04 | 1.01 | 0.02 | −0.02 | 0.25 | 0.40 | 0.86 |
| 30 min outage | 0.08 | 0.07 | 1.11 | 0.05 | 0.02 | 0.83 | 0.96 | 0.89 |
| 60 min outage | 0.09 | 0.09 | 1.28 | 0.06 | 0.04 | 1.52 | 1.57 | 0.89 |
| 120 min outage | 0.09 | 0.09 | 1.46 | 0.06 | 0.04 | 2.06 | 2.16 | 0.86 |
| 60 min, 30-min window | 0.09 | 0.09 | 1.49 | 0.09 | 0.07 | 1.51 | 1.56 | 0.39 |
| 60 min, 120-min window | 0.09 | 0.08 | 1.26 | 0.09 | 0.02 | 1.59 | 1.64 | 1.93 |

## S3. Data sets, primary setting
| Data set | People | Outages | Usual error, mg/dL | Interpolation | Forward fill | Waiting | Interpolation minus waiting (95% CI) |
|---|---|---|---|---|---|---|---|
| Hall | 35 | 11,683 | 8.7 | 0.15 | 0.59 | 0.43 | −0.28 (−0.51 to −0.06) |
| Colás | 102 | 15,270 | 5.8 | 0.24 | 0.95 | 1.53 | −1.29 (−1.46 to −1.12) |
| BIG IDEAs | 16 | 11,318 | 9.4 | 0.18 | 0.68 | 1.01 | −0.83 (−1.10 to −0.57) |
| D1NAMO | 8 | 2,437 | 16.5 | 0.13 | 1.25 | 1.59 | −1.47 (−2.12 to −0.80) |

## S4. Rapid minus steady, added excess within participants (mg/dL·h, 95% CI)
| Outage, minutes | People | Interpolation | Forward fill | Waiting |
|---|---|---|---|---|
| 15 | 139 | +0.22 (+0.17 to +0.27) | +0.65 (+0.58 to +0.72) | +2.16 (+1.79 to +2.57) |
| 30 | 139 | +0.21 (+0.15 to +0.27) | +0.49 (+0.40 to +0.58) | +1.66 (+1.30 to +2.04) |
| 60 | 139 | +0.08 (+0.03 to +0.13) | +0.30 (+0.18 to +0.42) | +0.93 (+0.61 to +1.27) |
| 120 | 137 | +0.03 (−0.02 to +0.08) | +0.24 (+0.09 to +0.40) | −0.00 (−0.25 to +0.26) |

## S5. Holding back the first forecasts, then interpolating (*post hoc*)
| Minutes held back | Excess error, mg/dL·h (95% CI) |
|---|---|
| 0 | 0.21 (0.19 to 0.23) |
| 5 | 0.20 (0.18 to 0.22) |
| 10 | 0.28 (0.25 to 0.31) |
| 15 | 0.36 (0.32 to 0.40) |
| 20 | 0.46 (0.41 to 0.51) |
| 25 | 0.57 (0.51 to 0.63) |
| 30 | 0.68 (0.60 to 0.75) |
| 35 | 0.79 (0.70 to 0.87) |
| 40 | 0.90 (0.80 to 1.00) |
| 45 | 1.01 (0.90 to 1.12) |
| 50 | 1.12 (1.00 to 1.25) |
| 55 | 1.24 (1.11 to 1.38) |

## S6. Root-mean-square version of the primary outcome (mg/dL·h)
| Strategy | Excess (95% CI) |
|---|---|
| Interpolation | 0.30 (0.27 to 0.33) |
| Revised Gaussian process | 0.24 (0.22 to 0.25) |
| Missingness indicators | 0.34 (0.31 to 0.38) |
| Retrained with outages | 0.44 (0.40 to 0.48) |
| Online Gaussian process | 0.96 (0.89 to 1.02) |
| Forward fill | 1.00 (0.93 to 1.06) |
| Waiting | 2.06 (1.86 to 2.25) |

## S7. Recovery time at other limits, primary setting (minutes)
| Strategy | 5% | 10% (main) | 20% |
|---|---|---|---|
| Interpolation | 10 | 5 | 0 |
| Revised Gaussian process | 5 | 5 | 0 |
| Missingness indicators | 5 | 5 | 0 |
| Retrained with outages | 10 | 5 | 0 |
| Online Gaussian process | 25 | 20 | 10 |
| Forward fill | 25 | 20 | 10 |
| Waiting | 55 | 55 | 0 |

Every setting is in `05_Results/summary.csv`. Gaussian-process covariance (Matérn, smoothness 1.5) was fitted to training participants only.
