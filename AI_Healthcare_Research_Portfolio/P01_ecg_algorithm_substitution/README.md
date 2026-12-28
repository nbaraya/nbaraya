# P01. Same ECG, different decision
Replaces the software that measures an ECG, keeps everything else fixed, and counts how often a frozen prediction model changes its decision.

- **Read first:** `AUTHOR_BRIEF.md`, then `09_Manuscript/manuscript.docx`
- **Check:** `AUTHOR_REVIEW_CHECKLIST.md`, `VALIDATION_REPORT.md`, `12_Peer_Review/internal_review.md`
- **Rerun:** `sh run_all.sh` (see `REPRODUCIBILITY_GUIDE.md`)
- **Trace a number:** `NUMERICAL_AUDIT.csv` gives the output file and path behind each computed number in the manuscript.

To change the manuscript, edit `09_Manuscript/manuscript.src.md` and run `python ../shared/build_manuscript.py .` from this folder.
