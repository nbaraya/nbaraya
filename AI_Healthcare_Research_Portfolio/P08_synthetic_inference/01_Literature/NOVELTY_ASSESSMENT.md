# Novelty assessment (2026-12-28)

## Already established, and not claimed
- Treating synthetic records as real gives intervals that are too narrow and false positives (Raab 2018; Decruyenaere 2024; earlier work reviewed by Raghunathan 2021 and Drechsler 2024).
- Multiplying the naive SE by sqrt(1 + m/n) fixes this for a single file if the generator is correct (Raab 2018), and is insufficient when it is biased (Decruyenaere 2024, at m = n).
- "Amplification" up to 10x of health data with combining rules (El Emam 2024).
- Widening an interval by real-synthetic gaps learned on other tasks (Tan and Zrnic 2026); effective sample size of simulated respondents (Huang 2025).

## Gap found by the search
Six web searches, backward reading of the five named papers, El Emam 2024 and Raab 2018. We did not find a study that (1) splits undercoverage into a part the ratio correction repairs and a part it cannot, up to 1,000x, using generators whose implied estimate is known exactly; or (2) tests whether one number, computed by the custodian from the same fixed real sample over a panel of routine contrasts, corrects analyses outside that panel. Absence from this search is not proof of absence.

## Proposed distinct contribution
(d2) A "fidelity label": the custodian's mean squared standardised gap between generator-implied and real estimates over a panel. The analyst uses SE x sqrt(1 + r(1 + d2)); with d2 = 0 this is Raab's correction. It is tested on contrasts outside the panel. It is a direct relative of Tan and Zrnic's idea, moved to a single health dataset, where tasks are not independent and the sampling error of n real people must also be counted. No formal guarantee is offered.

## Decision: PROCEED, MODIFIED
Drop "enlarging synthetic data creates false certainty" as a finding; use it as the setting. Lead with what each remedy can and cannot repair, and the label test. Overall novelty: modest, applied/methodological. Retire if the label neither improves unanticipated contrasts nor predicts failure *and* the decomposition adds nothing to Decruyenaere 2024.
