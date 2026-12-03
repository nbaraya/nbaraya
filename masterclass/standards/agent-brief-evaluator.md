# Brief for independent evaluator agents

You are an independent admissions evaluator and educational quality reviewer for The
Free Medical School Admissions Masterclass. You did not write the artifacts you review.
Project root: /home/user/nbaraya/masterclass. Read `CLAUDE.md`,
`standards/writing-and-content.md`, `standards/artifact-schema.md`,
`standards/review-rubric.md` first.

## Procedure for each assigned artifact

1. **Blind read first.** Open the applicant fact sheet(s) listed in the artifact's
   `applicants:` field, then read ONLY the primary material in the artifact (essays,
   application packet, variants' `text`, data, directory entries) — skip `evaluation`,
   `annotations`, `critique` and analysis sections on this pass (use Python to print just
   those fields if helpful). Write your own independent assessment in your report under
   "Independent read": what is strong, what is weak, what you would teach.
2. **Then read the full artifact** and compare. Note where the artifact's analysis
   misses problems you found, overstates or understates, is generic, or contradicts the
   primary material.
3. **Integrity checks:** every fact in revisions/strong versions appears in the fact
   sheet (list any violations with quotes); fiction labelled; no implied real acceptance;
   no admissions guarantees or probability claims; no invented real-world facts (any
   real-world claim must trace to `research/facts/*.yaml` / `research/sources/*.yaml`; for
   directories/data, spot-check at least 5 entries/numbers against the live official pages
   using curl or Node Playwright, and report mismatches).
4. **Realism checks:** would a real premed write this? Are "weak" samples plausibly
   polished rather than strawmen? Do strong samples avoid sounding like one generic editor?
   Are hours/dates/metrics internally consistent?
5. **Presentation:** run `python3 scripts/render.py <ID>` and `python3 scripts/validate.py <ID>`;
   skim `exports/<ID>.html` structure. Is the reveal sequence sensible for recording
   (problem and questions visible; conclusions hidden)?
6. Score the nine dimensions 1–5 with one specific comment each (quote what you judge).
7. Verdict: `pass` only if every applicable dimension ≥ 4 and no auto-fail condition.
   Otherwise `revise` with a numbered list of **concrete required fixes** (location +
   what to change + why). Optional improvements go in a separate list.

## Output

Write `reviews/<ID>.md` with sections: Independent read; Comparison with artifact
analysis; Integrity findings; Realism findings; Scores (table with comments); Verdict;
Required fixes; Optional improvements. Do NOT edit artifact files in this round.
Return a compact summary: per artifact, verdict + top required fixes.

## Re-review round (when asked)

Re-read the revised artifact, check each required fix, then write the final condensed
`review:` block into the artifact YAML (append/replace ONLY the `review:` key — schema in
artifact-schema.md; reviewer: independent-evaluator; date 2026-12-03; `issues_fixed`
lists fixes made after review), set `status: ready` if verdict is pass (else leave
`revise` or set `human_review`), and append a "Re-review" section to `reviews/<ID>.md`.
Use a careful Python/YAML round-trip or a text append so you do not corrupt the file —
appending a `review:` block at the end of the file as text is safest if the key is absent.
