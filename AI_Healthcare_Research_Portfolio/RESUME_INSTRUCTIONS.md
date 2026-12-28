# How to resume
1. Read `MASTER_PROGRESS.md`, then `RESEARCH_INTEGRITY.md` and `shared/AGENT_BRIEF.md`.
2. Work on branch `claude/pensive-cerf-og8wny`. Do not open a pull request unless asked.
3. Raw data and working files are not in the repository. Each project's `04_Code` downloads or rebuilds them.
4. To change a paper, edit `09_Manuscript/manuscript.src.md` (P14: `manuscript_template.md`) and `package.src.md`, then run `python shared/build_manuscript.py FOLDER` and `python shared/build_package.py FOLDER`. Never edit the generated files.
5. To change status, edit `shared/make_status.py`, run it, then run `python shared/build_master.py`.
6. Commit a protocol before looking at results.
