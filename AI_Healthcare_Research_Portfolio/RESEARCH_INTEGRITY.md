# Research integrity and working standards (all projects)

1. Every number in a manuscript comes from a saved output in `05_Results/`, written by a script in `04_Code/`. Numbers are never typed from memory.
2. `PROTOCOL.md` is committed to git **before** the definitive evaluation is run. It is an internal analysis protocol, not a public preregistration, and must never be described as one. What was inspected beforehand (feasibility) is stated in it.
3. Deviations are appended to the protocol with a date and reason. Primary outcomes are not changed after results are seen.
4. Null and unfavourable findings are reported.
5. Every primary finding is recomputed by an independently written implementation (`06_Validation/`), with known-answer tests and deliberately broken inputs.
6. References are included only if the DOI or arXiv ID resolved to a matching title in Crossref/arXiv/PubMed during this work. "Abstract only" is recorded when full text was not read.
7. Ethics, funding, conflict, and authorship statements are left as `[AUTHOR TO CONFIRM]`. Nothing is attested on the author's behalf.
8. No project is "submission-ready" until the author has completed `AUTHOR_REVIEW_CHECKLIST.md`. The highest status an automated process can assign is AWAITING AUTHOR REVIEW.
9. Raw datasets are not committed. `DATA_PROVENANCE.md` records source, version, hash and licence, and scripts fetch the data.
10. Simulated, synthetic and real retrospective data are labelled as such in title, abstract and text.
11. AI assistance: literature search, code, analysis, drafting and internal review were performed by an AI system (Claude) under the author's direction. "Independent verification" means separately written code run by an AI agent, **not** verification by a second human. Manuscripts must say so.
