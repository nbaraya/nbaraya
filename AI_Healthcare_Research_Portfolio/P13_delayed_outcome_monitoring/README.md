# P13. Monitoring clinical AI when outcomes arrive late
Builds simulated patient streams from real held-out patients and compares ways of detecting a deteriorating risk model when labels are delayed or missing.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `P13_TMP=/scratch/dir sh run_all.sh`
- **Reuse:** `04_Code/simlib.py` (streams and charts); change the delay assumptions at the top of `simulate`
- **Trace a number:** `NUMERICAL_AUDIT.csv`

To change the manuscript, edit the template inside `04_Code/06_manuscript.py`, run it, then run `python ../shared/build_package.py .` from this folder. The supplement section at the end of `package.src.md` is written by the same script.
