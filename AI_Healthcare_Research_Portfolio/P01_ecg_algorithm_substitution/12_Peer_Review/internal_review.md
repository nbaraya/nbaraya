# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Editor | The excess over refitting is only 2.3 points | Major | True and stated in the abstract. The paper argues that accuracy metrics miss the change, not that it is large |
| 2 | ECG expert | The programs define some features differently, so this compares definitions | Major | Harmonised analysis added; the excess falls to 2.0 and the text says it no longer clearly exceeds the margin. Residual mismatch possible |
| 3 | Statistician | Intervals ignore model-development uncertainty | Moderate | Stated. The refit control and ten-fold rotation address it in part |
| 4 | Statistician | One refit benchmark is arbitrary | Moderate | Stated as a limitation. A bootstrap refit loses about a third of the unique training cases, so it overstates pure retraining noise and makes our contrast conservative |
| 5 | Clinician | The labels are visible on the ECG; no one deploys this model | Major | Stated as a test case. Extending to an outcome model needs outcome data linked to several ECG programs, which we did not find in public |
| 6 | ML researcher | Raw-waveform models avoid this | Moderate | Acknowledged. Many deployed scores still use derived measurements |
| 7 | Sceptic | Labels were partly informed by automated reports, favouring one program | Moderate | Results shown in both directions; stated as a limitation |
| 8 | Reproducibility | Protocol was not public | Minor | Stated |
| 9 | Editor | Generalisability: one archive, old recordings | Major | Stated. Cannot be fixed with these data |

**Recommendation:** suitable for submission to an informatics journal after the author's checks. Items 2 and 5 are the likeliest reasons for rejection.
