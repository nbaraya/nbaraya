# Supplement

## S1. Sensitivity analyses
Budget-adjusted timely detection, %. The rule shown is the best in the source hospital; in all of these rows it was also the best in the receiving hospital, so re-tuning the threshold alone equals re-tuning both. Difference: unchanged minus re-tuned, percentage points (95% CI).

| Analysis | Direction | Rule | Alerts per 100 patient-days, unchanged | Unchanged | Re-tuned | Difference |
|---|---|---|---|---|---|---|
| Budget 10 | A to B | 12 h | 6.8 | 27.6 | 34.5 | −6.9 (−10.2 to −3.1) |
| Budget 10 | B to A | 12 h | 31.2 | 16.2 | 25.9 | −9.7 (−13.1 to −6.0) |
| Budget 20 (main) | A to B | 12 h | 12.0 | 38.5 | 43.3 | −4.7 (−7.5 to −1.9) |
| Budget 20 (main) | B to A | 12 h | 59.2 | 22.8 | 37.3 | −14.6 (−18.5 to −10.4) |
| Budget 40 | A to B | 12 h | 25.7 | 52.0 | 60.0 | −8.0 (−11.5 to −4.4) |
| Budget 40 | B to A | 12 h | 103.5 | 31.9 | 54.4 | −22.5 (−26.7 to −18.2) |
| Logistic regression | A to B | 12 h | 15.4 | 39.3 | 43.6 | −4.4 (−6.9 to −2.0) |
| Logistic regression | B to A | 12 h | 45.1 | 23.4 | 31.0 | −7.6 (−11.3 to −3.9) |
| No test-timing features | A to B | 12 h | 11.7 | 39.6 | 48.7 | −9.1 (−13.0 to −4.9) |
| No test-timing features | B to A | 12 h | 50.8 | 24.2 | 37.3 | −13.1 (−16.4 to −8.9) |
| 6 h before to onset | A to B | 4 h | 14.6 | 27.6 | 33.8 | −6.2 (−9.2 to −3.0) |
| 6 h before to onset | B to A | 4 h | 63.0 | 19.5 | 25.1 | −5.6 (−9.2 to −1.7) |
| 12 h before to 3 h after | A to B | 12 h | 12.0 | 42.9 | 50.5 | −7.6 (−11.0 to −4.0) |
| 12 h before to 3 h after | B to A | 12 h | 59.2 | 26.3 | 43.2 | −17.0 (−21.1 to −12.6) |
| Any time before onset | A to B | 24 h | 12.9 | 49.1 | 58.5 | −9.5 (−13.3 to −6.1) |
| Any time before onset | B to A | 24 h | 56.0 | 50.5 | 55.3 | −4.8 (−8.2 to −1.5) |
| Unknown onsets included | A to B | 12 h | 12.0 | 32.5 | 37.0 | −4.5 (−6.9 to −2.1) |
| Unknown onsets included | B to A | 12 h | 59.2 | 21.9 | 34.3 | −12.4 (−15.9 to −8.4) |

Without clock and measurement features (*post hoc*):

| Direction | Alerts, unchanged | Unchanged | Re-tuned | Difference |
|---|---|---|---|---|
| A to B | 7.6 | 16.4 | 31.6 | −15.3 (−19.6 to −11.1) |
| B to A | 70.1 | 18.6 | 26.4 | −7.8 (−11.6 to −4.1) |

## S2. Discrimination (AUROC, test patients, hourly)
| Model | A at home | A in B | B at home | B in A |
|---|---|---|---|---|
| Gradient boosting | 0.817 | 0.727 | 0.832 | 0.752 |
| Without test-timing features | 0.806 | 0.753 | 0.822 | 0.747 |
| Without clock or test-timing features | 0.773 | 0.695 | 0.804 | 0.709 |
| Logistic regression | 0.723 | 0.707 | 0.722 | 0.694 |

## S3. Workload at the unchanged threshold by cooldown (*post hoc*)
Alerts per 100 patient-days; budget 20.

| Cooldown | A to B | B to A |
|---|---|---|
| None | 95.4 | 411.0 |
| 4 h | 23.7 | 109.0 |
| 12 h | 12.0 | 59.2 |
| 24 h | 8.5 | 44.0 |
| 72 h | 5.7 | 30.8 |
| One alert per stay | 4.8 | 28.9 |

From B to A no rule kept the budget at the unchanged threshold. The rule with least workload (24 h) gave 44.0 alerts and 19.7% budget-adjusted timely detection.

## S4. Simulated queue
Sepsis patients reviewed in time per 100 slots, mean (95% range).

**A to B, 0.5 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | 6.8 (5.1 to 8.8) | 6.9 (5.1 to 8.9) | 6.9 (5.1 to 8.9) |
| Hybrid | 7.9 (5.5 to 9.8) | 7.9 (5.7 to 10.0) | 7.0 (4.6 to 9.0) |
| Greatest rise | 7.7 (5.8 to 10.2) | 6.1 (4.4 to 8.2) | 4.6 (3.3 to 6.3) |
| Longest wait | 7.7 (5.6 to 9.6) | 6.2 (4.4 to 8.6) | 4.2 (2.6 to 6.4) |
| Never reviewed first | 6.8 (4.9 to 9.1) | 4.2 (2.6 to 6.4) | 2.9 (1.2 to 4.8) |
| Random | 6.8 (5.1 to 9.0) | 5.4 (3.9 to 7.0) | 1.5 (0.6 to 2.6) |
| Oracle | 11.7 (8.8 to 15.1) | 14.2 (11.0 to 18.1) | 28.8 (24.2 to 33.3) |

**A to B, 1 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | 4.9 (3.7 to 6.3) | 5.1 (3.9 to 6.4) | 5.1 (3.9 to 6.3) |
| Hybrid | 5.3 (4.0 to 6.7) | 5.6 (4.1 to 6.9) | 5.3 (3.8 to 6.8) |
| Greatest rise | 5.5 (4.2 to 6.9) | 5.3 (4.0 to 6.6) | 3.9 (2.7 to 5.1) |
| Longest wait | 5.4 (3.9 to 6.9) | 5.6 (4.2 to 7.2) | 2.3 (1.5 to 3.3) |
| Never reviewed first | 5.1 (3.8 to 6.5) | 5.0 (3.8 to 6.2) | 2.0 (1.2 to 3.2) |
| Random | 5.2 (4.0 to 6.7) | 5.1 (3.8 to 6.3) | 1.5 (0.9 to 2.2) |
| Oracle | 5.9 (4.2 to 7.8) | 7.1 (5.3 to 9.2) | 14.6 (12.2 to 17.2) |

**A to B, 2 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | 2.8 (2.1 to 3.5) | 3.2 (2.4 to 4.0) | 3.5 (2.7 to 4.2) |
| Hybrid | 2.8 (2.1 to 3.5) | 3.3 (2.6 to 4.1) | 3.8 (3.0 to 4.7) |
| Greatest rise | 2.8 (2.1 to 3.5) | 3.3 (2.6 to 4.2) | 3.1 (2.3 to 3.8) |
| Longest wait | 2.8 (2.1 to 3.5) | 3.3 (2.5 to 4.1) | 1.6 (1.1 to 2.2) |
| Never reviewed first | 2.8 (2.1 to 3.5) | 3.3 (2.5 to 4.1) | 1.3 (0.8 to 1.8) |
| Random | 2.8 (2.1 to 3.5) | 3.3 (2.5 to 4.1) | 1.5 (1.1 to 1.9) |
| Oracle | 2.8 (2.2 to 3.5) | 3.4 (2.6 to 4.2) | 7.2 (6.1 to 8.3) |

**B to A, 0.5 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | 10.3 (8.0 to 12.6) | 10.3 (8.0 to 12.6) | 10.3 (8.0 to 12.6) |
| Hybrid | 9.8 (7.6 to 12.1) | 10.2 (7.6 to 12.4) | 9.5 (7.3 to 11.8) |
| Greatest rise | 5.7 (4.0 to 7.6) | 8.1 (6.2 to 10.4) | 5.3 (3.8 to 7.3) |
| Longest wait | 6.0 (3.8 to 8.1) | 7.9 (6.0 to 9.9) | 5.6 (3.9 to 7.5) |
| Never reviewed first | 5.4 (3.5 to 7.2) | 6.1 (4.2 to 8.3) | 5.4 (3.5 to 7.2) |
| Random | 4.3 (3.1 to 5.8) | 7.9 (5.7 to 10.1) | 2.4 (1.4 to 3.9) |
| Oracle | 38.8 (33.8 to 44.5) | 23.5 (19.8 to 28.2) | 48.4 (42.4 to 53.5) |

**B to A, 1 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | 7.5 (6.1 to 9.0) | 7.5 (6.2 to 9.1) | 7.5 (6.1 to 9.0) |
| Hybrid | 8.0 (6.4 to 9.5) | 8.1 (6.7 to 9.9) | 7.3 (5.9 to 8.8) |
| Greatest rise | 5.2 (4.0 to 6.5) | 7.7 (6.4 to 9.7) | 4.7 (3.6 to 6.1) |
| Longest wait | 4.4 (3.2 to 5.6) | 8.2 (6.7 to 9.9) | 3.5 (2.4 to 4.6) |
| Never reviewed first | 3.6 (2.6 to 4.7) | 7.5 (6.2 to 9.0) | 3.6 (2.6 to 4.7) |
| Random | 4.3 (3.1 to 5.6) | 7.6 (6.2 to 9.2) | 2.5 (1.7 to 3.4) |
| Oracle | 19.3 (16.7 to 22.2) | 11.2 (9.1 to 13.4) | 24.1 (21.1 to 26.8) |

**B to A, 2 review(s) an hour**

| Order | Source threshold | Local threshold | No threshold |
|---|---|---|---|
| Highest score | 5.5 (4.7 to 6.4) | 5.0 (4.3 to 6.0) | 5.5 (4.7 to 6.4) |
| Hybrid | 5.9 (5.0 to 7.1) | 5.2 (4.3 to 6.2) | 5.7 (4.9 to 6.9) |
| Greatest rise | 4.8 (4.1 to 5.8) | 5.2 (4.4 to 6.2) | 4.2 (3.5 to 5.2) |
| Longest wait | 5.1 (4.4 to 5.9) | 5.1 (4.2 to 6.1) | 2.7 (2.2 to 3.3) |
| Never reviewed first | 4.2 (3.3 to 5.2) | 5.1 (4.3 to 6.0) | 2.0 (1.4 to 2.6) |
| Random | 4.4 (3.8 to 5.2) | 5.1 (4.3 to 5.9) | 2.4 (1.9 to 3.0) |
| Oracle | 9.5 (8.3 to 10.9) | 5.3 (4.4 to 6.3) | 12.1 (10.6 to 13.4) |

## S5. Queue with a 12 h pause after each review (*post hoc*, one review an hour)
| Direction | Entry threshold | Order | 4 h pause | 12 h pause | Difference (95% range) |
|---|---|---|---|---|---|
| A to B | Source | Highest score | 4.8 | 5.4 | 0.6 (−0.1 to 1.5) |
| A to B | Source | Hybrid | 5.2 | 5.3 | 0.1 (−0.4 to 0.6) |
| A to B | Source | Longest wait | 5.2 | 5.3 | 0.0 (−0.4 to 0.5) |
| A to B | Source | Random | 5.1 | 5.2 | 0.1 (−0.3 to 0.7) |
| A to B | Local | Highest score | 5.0 | 6.1 | 1.1 (0.3 to 2.1) |
| A to B | Local | Hybrid | 5.4 | 5.8 | 0.4 (−0.1 to 1.2) |
| A to B | Local | Longest wait | 5.5 | 5.4 | −0.1 (−0.8 to 0.7) |
| A to B | Local | Random | 5.0 | 5.5 | 0.5 (−0.2 to 1.3) |
| A to B | None | Highest score | 5.0 | 6.5 | 1.5 (0.8 to 2.4) |
| A to B | None | Hybrid | 5.2 | 5.0 | −0.2 (−0.9 to 0.6) |
| A to B | None | Longest wait | 2.3 | 2.2 | −0.1 (−0.9 to 0.6) |
| A to B | None | Random | 1.5 | 1.5 | 0.1 (−0.7 to 0.9) |
| B to A | Source | Highest score | 7.5 | 9.5 | 2.0 (0.9 to 3.0) |
| B to A | Source | Hybrid | 8.1 | 8.1 | 0.0 (−0.7 to 0.7) |
| B to A | Source | Longest wait | 4.4 | 4.1 | −0.3 (−1.2 to 0.7) |
| B to A | Source | Random | 4.3 | 4.4 | 0.1 (−1.1 to 1.5) |
| B to A | Local | Highest score | 7.5 | 8.9 | 1.4 (0.2 to 2.4) |
| B to A | Local | Hybrid | 8.2 | 8.4 | 0.2 (−0.7 to 0.9) |
| B to A | Local | Longest wait | 8.2 | 8.1 | −0.0 (−0.9 to 0.9) |
| B to A | Local | Random | 7.6 | 8.2 | 0.6 (−0.3 to 1.5) |
| B to A | None | Highest score | 7.5 | 9.5 | 2.0 (0.9 to 3.0) |
| B to A | None | Hybrid | 7.4 | 7.2 | −0.3 (−1.0 to 0.4) |
| B to A | None | Longest wait | 3.5 | 3.0 | −0.5 (−1.5 to 0.2) |
| B to A | None | Random | 2.5 | 2.6 | 0.1 (−0.9 to 0.9) |

## S6. Data files
All starting rules: `factorial.csv`. Local sample sizes: `local_n.csv`. Other divisions of patients: `seeds.csv`. Queue: `queue.csv`.
