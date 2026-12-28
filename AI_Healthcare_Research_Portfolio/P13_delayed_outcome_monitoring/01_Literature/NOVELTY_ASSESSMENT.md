# Novelty assessment (2026-12-28)
**Decision: PROCEED, MODIFIED.** Two parts of the original question are already answered:
1. *Does using partial follow-up detect faster than waiting?* Yes. Steiner & Jones (2010) compared, at matched in-control run length, charts that update continuously with one that waits 30 days (medians 56-62 v 77 days) and noted that the cost of waiting depends on volume. Biswas & Kalbfleisch (2008) and Gandy et al. (2010) supply the charts.
2. *Do immature labels look like drift?* Yes. Yin et al. (arXiv 2611.34991, 2026) for pending-as-negative labels in loans, patents and court cases.

**What was not found** (searches: arXiv, Crossref, PubMed, OpenAlex, web; terms on label/verification delay, delayed feedback, reporting delay, CUSUM, calibration drift, clinical AI monitoring):
- What the speed is bought with. Earlier comparisons calibrate and test under one stable reporting process. We ask what happens to charts, matched on false alarms, when hospital *operations* change (volume, label turnaround, ascertainment) and the model has not deteriorated, and when such a change coincides with real deterioration.
- Outcome-dependent delay *and* outcome-dependent missing labels for risk-model calibration charts.
- A decomposition of detection time into evidence time (what an undelayed oracle needs) and label cost, across volume.

The detection-time contrast (primary outcome fixed by the investigator) is therefore an **extension/confirmation** in clinical AI models with incomplete labels; the operational-change experiment is the new contribution. The manuscript must say so. A negative search is not proof of absence; clinical-AI monitoring preprints are appearing monthly.
