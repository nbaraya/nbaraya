# Supplement

## S1. Primary design, all statistics and pairs of cycles
Trees trained on a weighted draw; 500 files per design. Points for percentiles and mean; percentage points for the share with HbA1c of 6.5% or more. Relative error is root-mean-square distortion divided by the design standard error.

| Pair | Statistic | Real change (SE) | Unweighted real change | Separate: mean distortion; relative error | Conditioned: mean distortion; relative error |
|---|---|---|---|---|---|
| 2013-14 to 2017-18 | 50th percentile | +0.059 (0.015) | +0.069 | +0.000; 0.87 | −0.008; 1.03 |
|  | 75th | +0.065 (0.019) | +0.081 | −0.001; 1.11 | −0.003; 1.08 |
|  | 90th | +0.120 (0.068) | +0.239 | +0.006; 1.27 | +0.001; 1.22 |
|  | 95th | +0.170 (0.143) | +0.338 | −0.031; 1.33 | −0.043; 1.34 |
|  | Mean | +0.063 (0.024) | +0.093 | +0.000; 1.13 | −0.001; 1.11 |
|  | HbA1c >=6.5% | +1.112 (0.689) | +2.245 | +0.019; 1.16 | −0.018; 1.14 |
| 2013-14 to 2015-16 | 50th percentile | +0.062 (0.017) | +0.074 | −0.000; 0.77 | −0.015; 1.20 |
|  | 75th | +0.047 (0.019) | +0.060 | +0.002; 1.05 | −0.007; 1.05 |
|  | 90th | +0.047 (0.092) | +0.255 | +0.012; 0.88 | +0.011; 0.81 |
|  | 95th | +0.152 (0.207) | +0.506 | −0.006; 0.98 | −0.089; 1.02 |
|  | Mean | +0.054 (0.035) | +0.109 | +0.003; 0.80 | −0.010; 0.78 |
|  | HbA1c >=6.5% | +0.443 (0.919) | +1.911 | +0.077; 0.84 | +0.001; 0.75 |
| 2015-16 to 2017-18 | 50th percentile | −0.003 (0.019) | −0.005 | +0.000; 0.78 | +0.008; 0.86 |
|  | 75th | +0.018 (0.023) | +0.021 | −0.002; 0.97 | +0.002; 0.87 |
|  | 90th | +0.073 (0.095) | −0.016 | −0.002; 0.95 | −0.006; 0.94 |
|  | 95th | +0.018 (0.192) | −0.168 | −0.033; 0.96 | +0.041; 0.94 |
|  | Mean | +0.009 (0.035) | −0.016 | −0.003; 0.82 | +0.011; 0.82 |
|  | HbA1c >=6.5% | +0.669 (0.951) | +0.334 | −0.065; 0.91 | −0.010; 0.89 |
| 2005-06 to 2007-08 | 50th percentile | +0.122 (0.019) | +0.129 | +0.000; 0.83 | −0.011; 0.99 |
|  | 75th | +0.121 (0.024) | +0.138 | +0.000; 0.78 | −0.019; 1.13 |
|  | 90th | +0.172 (0.065) | +0.255 | −0.000; 0.90 | −0.041; 1.09 |
|  | 95th | +0.270 (0.151) | +0.199 | −0.006; 1.09 | −0.057; 1.19 |
|  | Mean | +0.133 (0.034) | +0.155 | −0.000; 0.78 | −0.014; 0.90 |
|  | HbA1c >=6.5% | +1.418 (0.796) | +2.138 | +0.005; 0.99 | −0.263; 1.02 |

## S2. Error against the known population change
Root-mean-square error in points for the 90th percentile; one synthetic file of the original size.

| Data | No trend | 0.1 | 0.2 | 0.4 |
|---|---|---|---|---|
| Real sample | 0.067 | 0.067 | 0.068 | 0.069 |
| Trees, weighted draw (primary), separate | 0.121 | 0.108 | 0.100 | 0.122 |
| Trees, weighted draw (primary), conditioned | 0.099 | 0.117 | 0.131 | 0.158 |
| Trees, weighted fit, separate | 0.092 | 0.086 | 0.088 | 0.104 |
| Trees, weighted fit, conditioned | 0.084 | 0.093 | 0.107 | 0.141 |
| Trees, weight synthesized, separate | 0.110 | 0.107 | 0.120 | 0.137 |
| Trees, weight synthesized, conditioned | 0.095 | 0.089 | 0.123 | 0.136 |
| Trees, weights ignored, separate | 0.085 | 0.091 | 0.112 | 0.161 |
| Trees, weights ignored, conditioned | 0.084 | 0.104 | 0.114 | 0.117 |
| Trees, minimum leaf 20, separate | 0.113 | 0.100 | 0.097 | 0.111 |
| Trees, minimum leaf 20, conditioned | 0.088 | 0.118 | 0.145 | 0.180 |
| Trees, minimum leaf 50, separate | 0.119 | 0.110 | 0.114 | 0.119 |
| Trees, minimum leaf 50, conditioned | 0.092 | 0.107 | 0.174 | 0.209 |
| Trees, HbA1c first, separate | 0.098 | 0.114 | 0.121 | 0.137 |
| Trees, HbA1c first, conditioned | 0.095 | 0.118 | 0.125 | 0.114 |
| Trees, HbA1c split by cycle, conditioned | 0.120 | 0.111 | 0.117 | 0.120 |
| Adversarial forest, separate | 0.111 | 0.121 | 0.106 | 0.120 |
| Adversarial forest, conditioned | 0.119 | 0.107 | 0.113 | 0.123 |
| Gaussian copula, separate | 0.093 | 0.105 | 0.109 | 0.103 |
| Gaussian copula, conditioned | 0.079 | 0.106 | 0.158 | 0.258 |

## S3. Transmission of a 0.2-point trend at the 90th percentile, all variants and statistics
Share (95% interval). The trend also moves the other statistics; the median does not move.

| Generator | 75th | 90th | 95th | Mean | HbA1c >=6.5% |
|---|---|---|---|---|---|
| Trees, weighted draw (primary), separate | 0.99 (0.93 to 1.06) | 1.03 (0.93 to 1.13) | 1.02 (0.91 to 1.14) | 1.00 (0.90 to 1.10) | 1.02 (0.92 to 1.11) |
| Trees, weighted draw (primary), conditioned | 0.64 (0.58 to 0.70) | 0.71 (0.62 to 0.80) | 0.74 (0.64 to 0.84) | 0.76 (0.67 to 0.84) | 0.66 (0.57 to 0.75) |
| Trees, weighted fit, separate | 1.02 (0.99 to 1.05) | 1.03 (0.99 to 1.07) | 1.03 (0.98 to 1.08) | 1.04 (0.99 to 1.08) | 1.05 (1.01 to 1.08) |
| Trees, weighted fit, conditioned | 0.53 (0.50 to 0.56) | 0.63 (0.59 to 0.68) | 0.69 (0.62 to 0.75) | 0.65 (0.61 to 0.70) | 0.59 (0.55 to 0.63) |
| Trees, weight synthesized, separate | 0.99 (0.95 to 1.02) | 0.97 (0.92 to 1.03) | 1.00 (0.93 to 1.07) | 1.01 (0.95 to 1.08) | 1.00 (0.95 to 1.06) |
| Trees, weight synthesized, conditioned | 0.53 (0.48 to 0.58) | 0.60 (0.54 to 0.67) | 0.73 (0.64 to 0.82) | 0.71 (0.64 to 0.78) | 0.58 (0.52 to 0.65) |
| Trees, weights ignored, separate | 1.20 (1.17 to 1.24) | 1.29 (1.24 to 1.34) | 1.02 (0.96 to 1.08) | 1.22 (1.18 to 1.27) | 1.26 (1.22 to 1.30) |
| Trees, weights ignored, conditioned | 0.64 (0.60 to 0.68) | 0.80 (0.74 to 0.87) | 0.71 (0.62 to 0.80) | 0.82 (0.75 to 0.88) | 0.75 (0.70 to 0.81) |
| Trees, minimum leaf 20, separate | 0.99 (0.93 to 1.04) | 0.94 (0.85 to 1.02) | 0.98 (0.87 to 1.10) | 0.98 (0.89 to 1.08) | 0.97 (0.88 to 1.06) |
| Trees, minimum leaf 20, conditioned | 0.41 (0.36 to 0.47) | 0.52 (0.44 to 0.60) | 0.63 (0.53 to 0.74) | 0.58 (0.49 to 0.67) | 0.49 (0.41 to 0.56) |
| Trees, minimum leaf 50, separate | 0.96 (0.91 to 1.02) | 1.04 (0.95 to 1.14) | 0.95 (0.84 to 1.06) | 0.99 (0.91 to 1.09) | 1.04 (0.95 to 1.12) |
| Trees, minimum leaf 50, conditioned | 0.34 (0.29 to 0.39) | 0.42 (0.34 to 0.51) | 0.50 (0.39 to 0.61) | 0.49 (0.40 to 0.59) | 0.39 (0.31 to 0.47) |
| Trees, HbA1c first, separate | 1.02 (0.96 to 1.08) | 0.96 (0.87 to 1.05) | 1.01 (0.90 to 1.12) | 1.04 (0.95 to 1.13) | 0.98 (0.89 to 1.07) |
| Trees, HbA1c first, conditioned | 1.02 (0.96 to 1.07) | 1.06 (0.97 to 1.15) | 0.98 (0.86 to 1.09) | 1.05 (0.96 to 1.15) | 1.06 (0.98 to 1.15) |
| Trees, HbA1c split by cycle, conditioned | 1.03 (0.97 to 1.09) | 1.01 (0.91 to 1.11) | 1.01 (0.89 to 1.12) | 1.08 (0.98 to 1.18) | 1.00 (0.91 to 1.09) |
| Adversarial forest, separate | 1.00 (0.94 to 1.06) | 0.95 (0.86 to 1.03) | 0.89 (0.80 to 0.99) | 0.94 (0.84 to 1.03) | 0.92 (0.84 to 1.01) |
| Adversarial forest, conditioned | 0.85 (0.80 to 0.91) | 0.90 (0.81 to 0.98) | 0.84 (0.74 to 0.94) | 0.87 (0.78 to 0.96) | 0.88 (0.80 to 0.96) |
| Gaussian copula, separate | 1.02 (0.97 to 1.08) | 1.03 (0.95 to 1.11) | 0.95 (0.86 to 1.03) | 0.97 (0.90 to 1.05) | 1.02 (0.94 to 1.10) |
| Gaussian copula, conditioned | 0.36 (0.32 to 0.40) | 0.41 (0.35 to 0.48) | 0.37 (0.31 to 0.43) | 0.58 (0.51 to 0.66) | 0.38 (0.32 to 0.44) |

## S4. Fidelity measures
50 files with a 0.2-point trend, against an independent weighted draw of the real records. KS = Kolmogorov-Smirnov distance.

| Generator | Mean KS | Largest KS | KS HbA1c | KS HbA1c within cycle | Mean correlation difference | AUC real v synthetic | Mean synthetic change |
|---|---|---|---|---|---|---|---|
| Ideal: weighted random draw | 0.008 | 0.016 | 0.011 | 0.018 | 0.012 | 0.500 | 0.195 |
| Trees, weighted draw (primary), separate | 0.010 | 0.019 | 0.014 | 0.022 | 0.014 | 0.588 | 0.179 |
| Trees, weighted draw (primary), conditioned | 0.011 | 0.021 | 0.014 | 0.026 | 0.015 | 0.586 | 0.118 |
| Adversarial forest, separate | 0.010 | 0.020 | 0.013 | 0.022 | 0.017 | 0.570 | 0.171 |
| Adversarial forest, conditioned | 0.011 | 0.020 | 0.013 | 0.023 | 0.016 | 0.566 | 0.163 |
| Gaussian copula, separate | 0.010 | 0.019 | 0.014 | 0.023 | 0.039 | 0.758 | 0.204 |
| Gaussian copula, conditioned | 0.010 | 0.019 | 0.013 | 0.028 | 0.039 | 0.757 | 0.096 |

## S5. Whole-process bootstrap
200 bootstrap replicates of the survey, generators refitted each time, synthetic files five times the original size. The slope of the synthetic on the real change was 1.03 (0.82 to 1.24) for separate and 0.72 (0.56 to 0.89) for conditioned trees. So conditioned trees also shrink chance variation between samples. Mean distortion was +0.005 (95% of replicates −0.178 to +0.188) and +0.000 (−0.160 to +0.185).

## S6. Share of the real change carried without telling the HbA1c model the cycle (post hoc)

| Statistic | 2013-14 to 2017-18: change carried (real) | Share | 2005-06 to 2007-08: change carried (real) | Share |
|---|---|---|---|---|
| 50th percentile | +0.040 (+0.059) | 68% | +0.049 (+0.122) | 40% |
| 75th | +0.053 (+0.065) | 81% | +0.045 (+0.121) | 37% |
| 90th | +0.111 (+0.120) | 93% | +0.064 (+0.172) | 38% |
| 95th | +0.136 (+0.170) | 80% | +0.135 (+0.270) | 50% |
| Mean | +0.053 (+0.063) | 84% | +0.055 (+0.133) | 42% |
| HbA1c >=6.5% | +1.054 (+1.112) | 95% | +0.647 (+1.418) | 46% |

## S7. Weighted and unweighted samples

| Weighted % (unweighted %) | 2005-06 | 2007-08 | 2013-14 | 2015-16 | 2017-18 |
|---|---|---|---|---|---|
| Mexican American | 8.0 (20.5) | 8.4 (17.6) | 9.1 (13.4) | 9.0 (17.8) | 8.9 (13.7) |
| Other Hispanic | 3.4 (3.1) | 4.9 (11.2) | 5.6 (8.9) | 6.3 (13.3) | 6.7 (9.2) |
| Non-Hispanic White | 73.1 (51.2) | 70.5 (48.2) | 66.5 (43.7) | 64.8 (33.5) | 63.4 (35.4) |
| Non-Hispanic Black | 10.5 (21.4) | 10.3 (19.0) | 10.9 (19.8) | 10.7 (20.3) | 10.6 (22.5) |
| Other, including Asian | 5.0 (3.9) | 5.9 (4.0) | 7.9 (14.2) | 9.2 (15.1) | 10.4 (19.1) |
| 90th percentile of HbA1c, % | 6.02 (6.17) | 6.19 (6.43) | 6.24 (6.42) | 6.29 (6.68) | 6.36 (6.66) |
| Diagnosed diabetes, weighted | 7.6 | 8.4 | 10.0 | 11.0 | 11.5 |
| Mean body mass index, weighted | 28.5 | 28.5 | 29.1 | 29.4 | 29.9 |
