# Validation report
**Who checked.** A separate AI agent wrote `06_Validation/independent_check.py` from the protocol without using the study code. This is not verification by a second person.

| Quantity | Study | Independent | Agree? |
|---|---|---|---|
| ECGs, patients | 21,795; 18,868 | 21,795; 18,868 | Exact |
| Test ECGs, patients | 2,198; 1,904 | 2,198; 1,904 | Exact |
| Decisions changed by substitution | 5.50% | 5.62% | Within random-seed variation |
| Decisions changed by refitting | 3.15% | 3.19% | Yes |
| **Excess (95% CI)** | **2.34 (1.99 to 2.69)** | **2.43 (2.11 to 2.75)** | **Yes** |
| 12SL to ECGDeli changes | 50.0% | 50.2% | Yes |

**Known-answer checks.** Replacing a program with itself changed 0 decisions. Shuffling measurements between patients changed 39%. Feeding QRS duration in the wrong unit changed 4.1% on its own and 7.2% together with substitution. The method therefore reports zero when it should and reacts to planted errors.

**What the check found, and what was done**
1. Conventional criteria had counted a missing measurement as "not met", inflating disagreement. Fixed; the two implementations now agree.
2. P and T amplitude can describe different phases of a biphasic wave. A harmonised analysis was added: excess 2.0 points (1.7 to 2.3).
3. The protocol did not state the random seed or bagging frequency. Alternatives gave 5.5 to 5.6%.

**Rotation.** Using each of the ten folds as the test set gave an excess of 1.9 to 2.4 points.

**Not checked independently:** remedies, group substitutions, distance-from-threshold analysis, harmonised analysis, figures.
Worked examples of changed decisions: `06_Validation/worked_examples.csv`.
