# Brief for an agent running one study
Read first: `RESEARCH_INTEGRITY.md`; your project's row in `PRIORITY_RANKINGS.md`; `P07_quality_measure_test_suites/` as the finished model (PROTOCOL.md, package.src.md, 09_Manuscript/manuscript.src.md, 04_Code).

**Order of work**
1. Short literature check (web search, arXiv API, PubMed, Crossref). Decide: proceed, modify or retire. If the question is already answered, say so and stop early.
2. Feasibility on training data or a small part only.
3. `PROTOCOL.md`, dated, before any definitive result. State what you had already seen. Commit nothing; the lead commits.
4. Code in `04_Code`, results as JSON or CSV in `05_Results`, 2 to 3 figures (PDF, SVG, PNG 300 dpi, TIFF) in `07_Figures`. Look at every figure.
5. Separately coded check in `06_Validation`, with known-answer, null and deliberately broken cases.
6. Adversarial self-review. Add analyses where they answer a real objection; label them post hoc and log them in PROTOCOL.md.
7. `09_Manuscript/manuscript.src.md` with `{{file:path|fmt}}` tokens for every result, `[@key]` citations and the statement sections used in P07 (keep `[AUTHOR TO CONFIRM]` fields; author is Naman Baraya, Washington University School of Medicine in St. Louis). Then `package.src.md` with the same sections as P07. Build both with `python shared/build_manuscript.py DIR` and `python shared/build_package.py DIR` until nothing is missing.
8. `01_Literature/list.tsv` built with `shared/refs.py` (key, DOI or arXiv:id, title fragment, read level). Never cite a paper whose record you have not checked. State honestly what was read: full text, abstract or record only.

**Rules**
- Never invent a number, reference, approval or fact. Keep null results. Do not change the primary outcome after seeing results.
- Text for physicians: plain, exact, no hype, no stock phrases. Abstract at most 250 words, body 2,000 to 3,500.
- Verification by an AI agent is not verification by a person. Say so.
- Overall status can be no higher than AWAITING AUTHOR REVIEW.
- Web requests must not contain the author's name, email or other personal details. No paid services, no accounts, no uploads.
- Shared four-core, 15 GB machine: use at most 2 processes, read large files in chunks, run commands longer than a minute in the background. Python: `/tmp/claude-0/s/577935697293/scratchpad/venv/bin/python`. Raw and temporary files go in your own folder under `/tmp/claude-0/s/577935697293/scratchpad/`, never in the repository.
- Touch only your own project folder. Do not commit or push.

**Report back** (under 350 words): decision, primary result with interval, main secondary results including nulls, what is and is not verified, the biggest weaknesses, what the author must do.
