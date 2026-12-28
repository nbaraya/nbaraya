# P12. Moving a sepsis alert between hospitals: threshold, cooldown and review capacity
Tunes an hourly sepsis alert in one hospital, moves it to another, and measures workload and timely detection. Adds a simulated shared review queue.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh`
- **Reuse:** `04_Code/common.py` (alert rules, tuning, scoring), `04_Code/04_queue.py` (queue)
- **Trace a number:** `NUMERICAL_AUDIT.csv`
