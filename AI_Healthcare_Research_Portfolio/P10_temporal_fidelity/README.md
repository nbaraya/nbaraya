# P10. Do synthetic health surveys keep changes over time?
Synthesizes two NHANES cycles and asks whether the change between them survives: first with the real change, then with trends of known size.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`, and the addenda at the end of `PROTOCOL.md`
- **Rerun:** `JOBS=4 sh run_all.sh`
- **Reuse:** `04_Code/lib.py` (survey contrast, bootstrap, generators, known-trend experiment)
- **Trace a number:** `NUMERICAL_AUDIT.csv`. All cells and statistics: `05_Results/real.csv`, `05_Results/known.csv`
