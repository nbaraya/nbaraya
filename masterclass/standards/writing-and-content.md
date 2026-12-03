# Writing and content standards

These standards govern every artifact. They condense the project brief; when in doubt,
the brief (sections 2, 3, 5, 6 of the original assignment) wins.

## 1. Framework

Evaluate applicants through four complementary dimensions (an educational framework
informed by AAMC mission-aligned selection, NOT an official scoring algorithm):

1. **Academic readiness** — GPA, coursework, MCAT, trajectory, preparation.
2. **Experiences** — clinical, service, research, leadership, employment, caregiving.
3. **Personal competencies** — maturity, communication, integrity, compassion,
   reliability, curiosity, adaptability, judgment.
4. **Institutional alignment** — fit between applicant and school mission.

The AAMC Premed Competencies (17): Commitment to learning and growth; Cultural
awareness; Cultural humility; Empathy and compassion; Ethical responsibility to self and
others; Interpersonal skills; Oral communication; Reliability and dependability;
Resilience and adaptability; Service orientation; Teamwork and collaboration; Critical
thinking; Quantitative reasoning; Scientific inquiry; Written communication; Human
behavior; Living systems. Use them selectively, as evidence lenses — never as a
checklist and never as words applicants should name in essays.

## 2. Core distinctions to teach

| Weaker | Stronger |
|---|---|
| Claim ("taught me empathy") | Evidence (a specific interaction that changed behavior) |
| Description (what happened) | Reflection (what changed in understanding/behavior, and why it matters) |
| Participation ("worked in a lab") | Contribution (specific responsibility, reasoning, role) |
| Exposure (watched a doctor) | Motivation (what the work is, why it fits this person) |
| Generic insight ("every patient is unique") | Specific insight (assumption → challenge → nuanced understanding) |
| Beautiful language | Meaningful content |
| Emotional intensity | Genuine insight |
| Title (President, Founder) | Responsibility, duration, outcome, context |

## 3. Experience evaluation lenses

Individual contribution; responsibility; duration and commitment; intellectual
engagement; personal growth; service to others; professional judgment; meaningful
outcomes; context and available opportunities. Never invent universal minimum hour
requirements. Never imply that research, nonprofits or prestigious institutions are
required.

## 4. Fictional content rules

- Write the **locked fact sheet first**. Essays, activities and rewrites may only use
  facts in the sheet. If a stronger rewrite would need a new fact, list the question an
  editor would ask the applicant instead of inventing the answer.
- Label every simulated applicant, essay, patient, letter and outcome as fictional.
  Use the `callout` (kind `fiction`) at the top of the page.
- Never state or imply that a fictional essay was accepted at a real school.
- Never encourage copying fabricated experiences.
- Patients in fictional essays are composites: no names that read as real people with
  identifiable details; no PHI-like specifics (exact dates + rare diagnosis + place).
- Diverse circumstances and voices; avoid stereotypes; not every applicant has a
  dramatic story; not every essay opens on a patient; not every reflection ends with
  compassion; strong essays must not all sound like the same professional editor.
  Some applicants are thoughtful but poor writers; some strong writers with little
  insight; some accomplished but immature; some unassuming with meaningful experiences.
- **Weak examples must be plausible and often polished.** The teaching value is in
  problems an inexperienced reader would miss. Do not write cartoonishly bad samples
  except where a deliberately obvious contrast is the point.

### Phrases to avoid in our own voice and in "strong" samples

"a profound impact", "the intersection of science and compassion", "a tapestry of
experiences", "my passion for helping others", "a lifelong dream of becoming a
physician", "witnessed firsthand the transformative power of medicine", "this experience
solidified my desire", "bridging the gap", "giving a voice to the voiceless", "making a
meaningful difference". They may appear in deliberately weak samples when that is the
lesson. `scripts/validate.py` flags them.

## 5. Expert feedback format

Never "this is generic, add reflection." For every significant critique give:

1. The passage or application feature.
2. The observed problem.
3. Why it matters (to a reader evaluating readiness for medicine).
4. A more effective alternative, when appropriate.
5. The transferable principle.

Example of the expected standard: "The applicant describes delivering meals and speaking
with patients, but the paragraph ends with a claim about compassion that is not supported
by a specific observation. We cannot tell whether the applicant changed their
understanding of patients, responded differently, or developed a meaningful insight.
Before rewriting, ask whether a particular interaction challenged an assumption."

Internal evaluation dimensions (not an admissions rubric; never convert to a
probability): prompt alignment, specificity, authenticity, reflection, personal agency,
intellectual engagement, professional maturity, evidence of competencies, motivation for
medicine, institutional alignment, coherence, writing effectiveness, contextual
interpretation, actionability.

## 6. Rewriting rules

Preserve facts and voice; improve clarity before sophistication; delete generic language;
clarify observations; strengthen connections; no manufactured drama; no emotional
conclusions unsupported by the fact sheet; respect character limits; explain every
substantive change. Never swap plain words for fancier synonyms.

## 7. Outcomes and uncertainty

Never claim an essay, activity or characteristic guarantees admission or explains a
rejection. For simulated unsuccessful applicants separate: documented characteristics,
plausible weaknesses, missing information, alternative explanations, actionable
improvements.

## 8. Application-clinic diagnostic method (all case analyses)

1. Strongest evidence. 2. Potential weaknesses. 3. Important vs minor. 4. Missing
information. 5. Competing interpretations. 6. Does the application communicate the
actual strengths? 7. Institutional alignment and strategy. 8. Highest-value next steps.
9. Low-value or unnecessary changes. 10. Limitations of the analysis.
Recommendations must be applicant-specific (not "more research, more volunteering,
better essays").

## 9. Statistics

Always distinguish applicants vs applications; acceptees vs matriculants; national vs
school-specific rates; enrollment proportions vs individual probabilities; historical
observation vs prediction; association vs causation; medians vs thresholds; group vs
individual. Real analyses keep provenance, extraction method, code, processed results,
limitations. Synthetic data only for clearly labeled teaching demos.

## 10. Real-world facts

Only from `research/sources/*.yaml` + `research/facts/*.yaml` (verified, dated). Unknown =
"Unknown". Never invent openings, deadlines, compensation, acceptance rates, prompts,
missions or program names. If a real secondary prompt cannot be verified, use an
explicitly fictional prompt and fictional school.

## 11. Teaching sequence

Present the problem → invite reasoning (questions) → reveal analysis progressively →
demonstrate improvement → generalize. Adapt as needed.

## 12. Presenter notes

Hook, objective, discussion points, what to highlight, reveal sequence, caveats, 3–5 key
lessons. Bullet notes, not scripts. The educator wants to reason naturally on camera.
