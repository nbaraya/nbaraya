# For the author to check before submission
- [ ] Read refs 8-10 (Biswas, Gandy, Steiner & Jones) and arXiv 2611.34991 in full; most references were read as abstracts only (see references.json).
- [ ] Agree that the assumed delays (lag 5 d, 10%/5% never recorded) are plausible for 30-day readmission.
- [ ] Rerun `06_Validation/verify.py`; trace the abstract's numbers to `05_Results/results.json`.
- [ ] Confirm data licences, ethics statement, funding, conflicts, contributions, public code location.
- [ ] Check the target journal's AI-disclosure and fee policies.

## Plain answers
1. **Question:** how long does a failing risk model go unnoticed when outcomes arrive late, and what breaks each way of coping?
2. **Known before:** partial follow-up beats waiting; immature labels look like drift.
3. **New here:** alarm limits matched under stable reporting stop being matched when volume, turnaround or capture changes; more patients do not shorten the wait for labels.
4. **Main result:** see abstract.
5. **What could invalidate it:** real delay patterns unlike the assumed ones; a delay model that adapts could be much more robust.
6. **Likely objections:** no real timestamps; adjusted chart given true delays; primary result expected.
