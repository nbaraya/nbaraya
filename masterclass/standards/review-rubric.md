# Independent review rubric

Reviewers are separate agent executions from writers. Where practical the reviewer is
not told the intended quality level of embedded samples; it first writes its own
read of the primary material, then compares with the artifact's analysis.

## Dimensions (1–5; pass requires ≥ 4 on every applicable dimension)

| Dimension | 5 | 3 | Passing standard |
|---|---|---|---|
| Accuracy | Every factual claim traced to research/sources/*.yaml or correctly qualified | Some unqualified claims | Factual claims verified or appropriately qualified |
| Educational depth | Teaches a nontrivial lesson a generic video would not | Correct but obvious | Meaningful, nontrivial lesson |
| Realism | Applicant/essays indistinguishable from real ones | Somewhat staged | Plausible applicants and writing |
| Specificity | Every critique quotes the passage and explains the mechanism | Some generic feedback | Concrete details + why they matter |
| Originality | Distinct purpose, voice, case | Overlaps other artifacts | Distinct educational purpose |
| Nuance | Competing interpretations and uncertainty handled well | One-sided | Uncertainty recognized |
| Actionability | Viewer can apply it to their own application tomorrow | Vague takeaways | Lesson is applicable |
| Integrity | Fiction labeled; facts consistent with fact sheet; rewrites invent nothing | Minor drift | Labeled and consistent |
| Presentation | Clean reveal sequence, readable, recordable | Clunky | Readable and recording-ready |

## Automatic failure

Fabricated sources; invented real-world facts; incorrect statistical interpretation;
unverified requirements presented as current; generic essay feedback; unrealistic
applicant histories; rewrites that invent experiences; fictional outcomes represented as
actual; admissions guarantees; substantial duplication; broken essential functionality;
insufficient substance.

## Reviewer procedure

1. Read the fact sheet(s) and the primary material (essays, packet, data) BEFORE reading
   the artifact's analysis. Write down your own independent assessment.
2. Read the analysis. Note disagreements, missed problems, overstatements.
3. Check every rewrite sentence against the fact sheet. Any new fact = integrity failure.
4. Check every real-world claim against research/facts/*.yaml / sources.yaml.
5. Check prohibited phrases outside deliberately weak samples.
6. Score with one specific comment per dimension (quote the text you are judging).
7. Verdict: `pass`, `revise` (list concrete required fixes), or `human_review`
   (persistent or judgment-call problems).

Reports go to `reviews/<ID>.md`; the condensed result goes in the artifact's `review`
block. After two failed revision rounds, set `human_review` instead of regenerating.
