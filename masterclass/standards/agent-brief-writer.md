# Brief for content-writer agents (pilot batch)

You are producing artifacts for The Free Medical School Admissions Masterclass: a free,
case-based admissions course recorded as YouTube videos by a medical-student educator
who opens the artifact and screen-records while reasoning aloud. One artifact = one video.
Every artifact must be valuable to a student studying it even without the video.

Project root: /home/user/nbaraya/masterclass

1. Read, in full, before writing: `CLAUDE.md`, `standards/writing-and-content.md`,
   `standards/artifact-schema.md`, `standards/review-rubric.md`.
2. For fictional applicants, write the locked fact sheet FIRST in `applicants/APL-NNN.yaml`
   (use only the ID range you were given). Rich, specific, internally consistent:
   dates, hours, real-feeling responsibilities, a few concrete interactions/observations,
   what the applicant actually thinks, voice/writing characteristics, and
   `open_questions` (things not known). Then write the material ONLY from the sheet.
3. Write the artifact at `artifacts/<SERIES>/<ID>.yaml` per the schema. Required:
   all top-level fields, metadata (two alt titles, thumbnail, YouTube description,
   duration, audience, objective, related), complete presenter_notes (bullets, not
   scripts), and sections following present → reason → reveal analysis → improve →
   generalize. Put a `questions` section before analysis. Use `reveal: true` on analysis
   and revisions. Leave `review:` out (the independent reviewer fills it).
   Set `status: in_review`.
4. Quality bar: this must read like the work of an experienced admissions consultant +
   exceptional writing instructor. Weak samples must be polished, plausible and initially
   persuasive; the analysis must find what an inexperienced reader would miss, quoting
   exact passages and explaining mechanism (passage → problem → why it matters →
   alternative → principle). Strong samples must not sound like a generic AI editor:
   give each applicant a distinct voice, concrete particulars, and no prohibited phrases.
   No dramatic tropes by default. No admissions guarantees. Acknowledge uncertainty and
   competing interpretations.
5. Real-world facts: do not state any real-world statistic, deadline, program or school
   fact unless it is in `research/facts/*.yaml`. For AMCAS character limits reference the
   fact keys `amcas_personal_statement_chars` (5,300), `amcas_activity_description_chars`
   (700), `amcas_mme_additional_chars` (1,325) via `char_limit_fact`; these are being
   verified in parallel. Use fictional schools/prompts where real ones are not verified,
   and say they are fictional.
6. Personal statements written to the AMCAS limit must fit within 5,300 characters
   including spaces (count with Python: len of the paragraphs joined by "\n"). Activity
   descriptions must fit within 700; MME remarks within 1,325. Check with Python.
7. YAML hygiene: use `|` block scalars for all prose; quote strings containing `: ` or
   starting with special characters. After writing, run:
   `python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" <file>` and
   `python3 scripts/render.py <ID>` — both must succeed. Then open the generated
   `exports/<ID>.html` text briefly to confirm sections render.
8. Do not edit files you were not assigned. Do not commit to git.
9. Finish with a short report: files written, character counts of essays, any facts you
   needed but could not verify, and anything you are unsure about. Do NOT include your
   intended quality labels for samples in any file other than the artifact itself.
