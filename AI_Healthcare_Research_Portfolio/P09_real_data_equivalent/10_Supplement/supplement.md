# Supplement

## S1. Real-patient equivalents, tuned models, AUROC (95% CI)
Values at the ends of the curve are bounds: at *n* = 200, 500, 1,000 and 2,000 the lowest possible values are −50, −350, −850 and −1,850, and mean "at least this many patients lost".

**ICU death, logistic**

| Added to *n* real patients | *n* = 200 | 500 | 1,000 | 2,000 |
|---|---|---|---|---|
| Real records duplicated | −17 (−27 to −8) | −51 (−87 to −23) | −99 (−179 to −36) | −183 (−336 to −80) |
| Class weights | −6 (−18 to 13) | −3 (−46 to 44) | −63 (−183 to 63) | −128 (−356 to 194) |
| SMOTE, majority category | −50 (−50 to −43) | −223 (−290 to −148) | −488 (−605 to −366) | −1,052 (−1,324 to −767) |
| SMOTE, parent category | −21 (−40 to −5) | −84 (−151 to −28) | −291 (−383 to −140) | −555 (−773 to −244) |
| Gaussian copula | −50 (−50 to −50) | −333 (−350 to −297) | −685 (−752 to −610) | −1,323 (−1,446 to −1,103) |
| Trees, *n* added | 37 (0 to 89) | 23 (−43 to 93) | 79 (−111 to 267) | −17 (−370 to 422) |
| Trees, 5*n* added | 59 (0 to 126) | 56 (−47 to 177) | 17 (−257 to 304) | −188 (−655 to 457) |
| Trees, 5*n*, weight 0.1 | 98 (64 to 148) | 146 (93 to 211) | 267 (134 to 451) | 418 (92 to 855) |
| Trees, 5*n*, weight tuned | 38 (−1 to 90) | 82 (22 to 140) | 164 (46 to 289) | 305 (19 to 650) |
| Trees, outcome last | −50 (−50 to −47) | −152 (−227 to −78) | −319 (−424 to −140) | −633 (−926 to −149) |
| Trees, events only | 25 (−10 to 95) | 95 (−7 to 225) | 158 (−92 to 484) | −119 (−536 to 528) |
| Trees fitted to other patients | 603 (439 to 834) | 1,075 (721 to 1,633) | 1,099 (553 to 2,021) | 447 (−241 to 1,784) |
| *n* further real patients | 257 (195 to 342) | 616 (457 to 777) | 1,157 (871 to 1,483) | 1,856 (1,103 to 2,727) |
| Trees, outcomes shuffled | −50 (−50 to −50) | −350 (−350 to −350) | −850 (−850 to −850) | −1,766 (−1,825 to −1,693) |

**ICU death, boosting**

| Added to *n* real patients | *n* = 200 | 500 | 1,000 | 2,000 |
|---|---|---|---|---|
| Real records duplicated | −26 (−50 to −6) | −36 (−76 to 7) | −38 (−125 to 72) | −119 (−315 to 76) |
| Class weights | −2 (−15 to 11) | 16 (−17 to 58) | −11 (−80 to 97) | −11 (−188 to 215) |
| SMOTE, majority category | −44 (−50 to −15) | −119 (−203 to −24) | −317 (−480 to −121) | −782 (−1,114 to −306) |
| SMOTE, parent category | −2 (−34 to 39) | −83 (−171 to 21) | −238 (−395 to −55) | −606 (−1,003 to −99) |
| Gaussian copula | −50 (−50 to −50) | −274 (−322 to −225) | −580 (−661 to −498) | −1,209 (−1,354 to −1,011) |
| Trees, *n* added | 7 (−27 to 46) | −17 (−82 to 63) | −129 (−233 to −11) | −246 (−567 to 61) |
| Trees, 5*n* added | −10 (−48 to 29) | −66 (−153 to 34) | −201 (−352 to −24) | −605 (−997 to −207) |
| Trees, 5*n*, weight 0.1 | 62 (30 to 105) | 140 (59 to 243) | 176 (11 to 381) | 210 (−63 to 536) |
| Trees, 5*n*, weight tuned | 18 (−6 to 45) | 49 (−10 to 107) | 72 (−15 to 190) | 45 (−126 to 237) |
| Trees, outcome last | −50 (−50 to −50) | −226 (−276 to −174) | −477 (−557 to −373) | −1,078 (−1,219 to −871) |
| Trees, events only | −21 (−50 to 10) | −24 (−109 to 76) | −140 (−281 to 43) | −360 (−727 to 42) |
| Trees fitted to other patients | 543 (428 to 677) | 927 (594 to 1,307) | 1,011 (569 to 1,537) | 451 (−154 to 1,173) |
| *n* further real patients | 154 (106 to 205) | 446 (346 to 611) | 883 (642 to 1,208) | 1,755 (1,343 to 2,259) |
| Trees, outcomes shuffled | −50 (−50 to −50) | −350 (−350 to −350) | −850 (−850 to −850) | −1,850 (−1,850 to −1,850) |

**Diabetes readmission, logistic**

| Added to *n* real patients | *n* = 200 | 500 | 1,000 | 2,000 |
|---|---|---|---|---|
| Real records duplicated | −24 (−50 to 0) | −61 (−116 to −13) | −138 (−197 to −92) | −228 (−366 to −108) |
| Class weights | −50 (−50 to −50) | −174 (−234 to −118) | −226 (−308 to −165) | −438 (−618 to −312) |
| SMOTE, majority category | −50 (−50 to −50) | −350 (−350 to −329) | −825 (−850 to −709) | −1,693 (−1,817 to −1,508) |
| SMOTE, parent category | −50 (−50 to −50) | −274 (−341 to −199) | −472 (−607 to −366) | −1,106 (−1,291 to −871) |
| Gaussian copula | −50 (−50 to −34) | −176 (−254 to −91) | −522 (−628 to −425) | −1,149 (−1,300 to −1,000) |
| Trees, *n* added | −26 (−50 to 28) | −82 (−174 to −13) | −109 (−203 to −18) | −290 (−535 to −82) |
| Trees, 5*n* added | −12 (−50 to 55) | 7 (−80 to 77) | −82 (−185 to 36) | −200 (−449 to 89) |
| Trees, 5*n*, weight 0.1 | 28 (7 to 74) | 67 (41 to 109) | 118 (54 to 213) | 255 (126 to 444) |
| Trees, 5*n*, weight tuned | −18 (−50 to 21) | 27 (1 to 61) | −50 (−137 to 52) | 23 (−168 to 216) |
| Trees, outcome last | −17 (−50 to 48) | −57 (−147 to 30) | −257 (−379 to −134) | −509 (−802 to −193) |
| Trees, events only | −50 (−50 to 5) | −78 (−159 to −4) | −135 (−271 to 1) | −377 (−645 to −110) |
| Trees fitted to other patients | 524 (375 to 679) | 1,218 (910 to 1,638) | 1,580 (1,091 to 2,196) | 1,844 (1,145 to 3,170) |
| *n* further real patients | 230 (130 to 333) | 359 (248 to 508) | 648 (385 to 984) | 1,412 (952 to 1,951) |
| Trees, outcomes shuffled | −50 (−50 to −50) | −350 (−350 to −319) | −763 (−850 to −660) | −1,642 (−1,744 to −1,522) |

**Diabetes readmission, boosting**

| Added to *n* real patients | *n* = 200 | 500 | 1,000 | 2,000 |
|---|---|---|---|---|
| Real records duplicated | 19 (−28 to 104) | −15 (−160 to 111) | −36 (−281 to 128) | −156 (−301 to −1) |
| Class weights | −3 (−28 to 47) | −24 (−144 to 42) | −186 (−358 to −73) | −215 (−362 to −106) |
| SMOTE, majority category | −29 (−50 to 30) | −265 (−346 to −147) | −693 (−813 to −497) | −1,536 (−1,732 to −1,368) |
| SMOTE, parent category | 60 (−9 to 172) | −98 (−244 to 49) | −426 (−602 to −264) | −1,112 (−1,347 to −871) |
| Gaussian copula | −18 (−50 to 72) | −129 (−253 to 29) | −420 (−572 to −222) | −728 (−905 to −517) |
| Trees, *n* added | 1 (−50 to 85) | 2 (−166 to 103) | 87 (−59 to 218) | 50 (−166 to 334) |
| Trees, 5*n* added | 44 (−25 to 205) | 95 (−66 to 277) | 228 (84 to 434) | 342 (−3 to 705) |
| Trees, 5*n*, weight 0.1 | 57 (−6 to 219) | 167 (70 to 333) | 274 (158 to 454) | 604 (404 to 917) |
| Trees, 5*n*, weight tuned | 25 (−21 to 161) | 190 (86 to 407) | 230 (111 to 434) | 402 (212 to 723) |
| Trees, outcome last | 6 (−50 to 112) | 4 (−151 to 137) | −171 (−369 to 45) | −213 (−434 to 8) |
| Trees, events only | 30 (−35 to 179) | 23 (−118 to 138) | 329 (155 to 583) | 187 (−77 to 549) |
| Trees fitted to other patients | 605 (375 to 895) | 1,539 (1,236 to 2,009) | 2,708 (2,154 to 3,453) | 3,779 (2,736 to 5,056) |
| *n* further real patients | 161 (45 to 347) | 417 (203 to 647) | 898 (639 to 1,263) | 1,942 (1,496 to 2,641) |
| Trees, outcomes shuffled | −50 (−50 to −50) | −341 (−350 to −268) | −712 (−826 to −556) | −1,573 (−1,745 to −1,418) |

## S2. The same on the scale of log loss after the intercept shift, *n* = 500
| | ICU death, logistic | ICU death, boosting | Diabetes readmission, logistic | Diabetes readmission, boosting |
|---|---|---|---|---|
| Real records duplicated | −49 (−85 to −24) | −48 (−94 to 6) | −20 (−85 to 26) | −38 (−158 to 159) |
| Class weights | 35 (−12 to 83) | 51 (10 to 94) | −84 (−208 to −54) | 41 (−73 to 235) |
| SMOTE, majority category | −168 (−226 to −101) | −137 (−210 to −49) | −104 (−225 to −34) | −79 (−205 to 53) |
| SMOTE, parent category | −29 (−97 to 32) | −81 (−168 to 22) | −96 (−238 to −40) | 24 (−89 to 226) |
| Gaussian copula | −317 (−344 to −283) | −282 (−321 to −241) | −56 (−172 to 25) | 50 (−91 to 273) |
| Trees, *n* added | 18 (−47 to 80) | −11 (−79 to 64) | −19 (−92 to 62) | 25 (−95 to 215) |
| Trees, 5*n* added | 70 (−24 to 164) | −28 (−112 to 70) | 39 (−50 to 126) | 192 (44 to 389) |
| Trees, 5*n*, weight 0.1 | 135 (81 to 203) | 140 (69 to 231) | 72 (26 to 146) | 179 (67 to 348) |
| Trees, 5*n*, weight tuned | 84 (34 to 144) | 37 (−9 to 90) | 27 (−13 to 83) | 98 (−5 to 258) |
| Trees, outcome last | −140 (−217 to −60) | −226 (−266 to −178) | −41 (−137 to 43) | 112 (−51 to 321) |
| Trees, events only | 103 (33 to 186) | 30 (−54 to 124) | 8 (−64 to 79) | 103 (−91 to 347) |
| Trees fitted to other patients | 1,005 (672 to 1,480) | 878 (580 to 1,210) | 834 (606 to 1,137) | 1,081 (789 to 1,469) |
| *n* further real patients | 506 (361 to 649) | 401 (309 to 529) | 268 (157 to 467) | 281 (107 to 533) |
| Trees, outcomes shuffled | −350 (−350 to −350) | −350 (−350 to −350) | −154 (−304 to −112) | −23 (−144 to 152) |

## S3. Performance of tuned gradient boosting at *n* = 500
| | AUROC | PPV at 80% sensitivity, % | Calibration slope, median | Mean predicted risk, % | After shift, % | Log loss after shift |
|---|---|---|---|---|---|---|
| **ICU death, boosting** | | | | | | |
| Real only | 0.817 | 30.3 | 0.98 | 12.8 | 14.2 | 0.333 |
| Trees, 2,500 | 0.813 | 29.6 | 0.99 | 13.7 | 14.1 | 0.334 |
| Trees, 2,500, weight 0.1 | 0.824 | 31.0 | 0.98 | 13.4 | 14.2 | 0.328 |
| Gaussian copula, 2,500 | 0.789 | 27.2 | 1.44 | 14.2 | 14.3 | 0.353 |
| Class weights | 0.818 | 30.5 | 0.98 | 30.4 | 14.4 | 0.331 |
| SMOTE, parent category | 0.811 | 29.7 | 0.95 | 29.7 | 14.2 | 0.337 |
| Trees, events only | 0.816 | 30.1 | 1.03 | 35.3 | 14.2 | 0.332 |
| Trees fitted to other patients | 0.841 | 33.4 | 1.00 | 13.8 | 14.1 | 0.315 |
| 500 further real patients | 0.834 | 32.4 | 0.99 | 13.4 | 14.2 | 0.321 |
| **Diabetes readmission, boosting** | | | | | | |
| Real only | 0.550 | 9.3 | 0.78 | 8.9 | 9.1 | 0.301 |
| Trees, 2,500 | 0.555 | 9.3 | 0.85 | 9.0 | 9.2 | 0.300 |
| Trees, 2,500, weight 0.1 | 0.559 | 9.5 | 0.81 | 8.9 | 9.1 | 0.300 |
| Gaussian copula, 2,500 | 0.544 | 9.3 | 0.70 | 9.1 | 9.2 | 0.300 |
| Class weights | 0.549 | 9.4 | 0.66 | 46.7 | 9.1 | 0.300 |
| SMOTE, parent category | 0.546 | 9.4 | 0.64 | 43.1 | 9.0 | 0.301 |
| Trees, events only | 0.551 | 9.4 | 0.94 | 47.6 | 9.1 | 0.300 |
| Trees fitted to other patients | 0.600 | 10.0 | 1.14 | 9.0 | 9.2 | 0.296 |
| 500 further real patients | 0.567 | 9.6 | 1.13 | 8.8 | 9.1 | 0.299 |

## S4. Log loss without any shift, *n* = 500
Default models were badly overfitted. Synthetic data reduced this, but less than tuning did.

| | ICU death, logistic | ICU death, boosting | Diabetes readmission, logistic | Diabetes readmission, boosting |
|---|---|---|---|---|
| Real only, default settings | 0.365 | 0.494 | 0.451 | 0.474 |
| Plus synthetic (trees, 2,500), default | 0.335 | 0.460 | 0.331 | 0.396 |
| Real only, tuned | 0.330 | 0.336 | 0.299 | 0.301 |

## S5. Equivalents from a fitted power law instead of interpolation, *n* = 500 (*post hoc*)
| | ICU death, logistic | ICU death, boosting | Diabetes readmission, logistic | Diabetes readmission, boosting |
|---|---|---|---|---|
| Full weight | 66 | −70 | 9 | 100 |
| Weight 0.1 | 182 | 133 | 88 | 175 |
| 500 further real patients | 672 | 466 | 550 | 407 |
| Largest misfit of the curve, AUROC | 0.0013 | 0.0007 | 0.0053 | 0.0068 |

The power law fits the readmission curves poorly.

## S6. 500 further real patients, tuned on all 1,000 (*post hoc*, new draws)
| | ICU death, logistic | ICU death, boosting | Diabetes readmission, logistic | Diabetes readmission, boosting |
|---|---|---|---|---|
| Equivalent (95% CI) | 623 (407 to 937) | 573 (358 to 1,020) | 351 (180 to 640) | 625 (327 to 926) |

## S7. Primary results, intervals from draws only
These treat the test patients as fixed.

| | ICU death, logistic | ICU death, boosting | Diabetes readmission, logistic | Diabetes readmission, boosting |
|---|---|---|---|---|
| Draws only, 95% interval, full weight | −2 to 107 | −113 to −11 | −76 to 63 | −36 to 264 |
