# P15. Equal patient weighting, repeat flags and the unit of evaluation in readmission prediction
Tests whether weighting patients equally in training finds more distinct readmitted patients than ordinary encounter weighting when the number of flags is fixed, and compares that with limiting repeat flags.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Reuse:** `04_Code/common.py` (weights, random-intercept model, flagging policies)
- **Trace a number:** `NUMERICAL_AUDIT.csv`
