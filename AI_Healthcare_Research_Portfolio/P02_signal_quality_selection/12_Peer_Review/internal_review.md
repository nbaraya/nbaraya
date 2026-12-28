# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Statistician | n = 15 and 8 | Major | **Not resolved.** Participant is the unit; all shown; exact tests; wide intervals stated. Selection error was negative in 15 of 15 |
| 2 | Statistician | The primary outcome is null, yet the title is positive | Major | Abstract and results give the primary result first and say it is inconclusive. The title rests on error per window and selection error, both consistent in all 15. The author should judge |
| 3 | Engineer | The heart-rate method is poor, so the total error is an artefact | Major | Selection error does not involve the method. Four methods reported; better ones gained less from filtering |
| 4 | Engineer | A cherry-picked quality index | Moderate | Fixed beforehand; four indices and an oracle all show negative selection error |
| 5 | Sceptic | Obvious: movement raises heart rate and spoils PPG | Moderate | The direction is obvious; its size, its cancellation of the accuracy gain, and the correction were not known |
| 6 | Methods | Gaps cluster, so random deletion is too easy a comparison | Moderate | Shifted-gap comparison: 1.7 versus 5.8 bpm |
| 7 | Methods | Three participants were used for development | Moderate | Omitting S1 and S2: selection error −6.0 bpm |
| 8 | Physiologist | The protocol packs activity into 2.5 h; a real day differs | Major | **Not resolved.** Stated as a limitation |
| 9 | Editor | The second dataset does not replicate | Major | Reported as uninformative and not removed; the PPG tracked arm movement in most records |
| 10 | Methods | Weighting was tested where it was likely to work | Moderate | It failed when the filter was acceleration itself; this is reported |

**Recommendation:** suitable as a short methods paper. A larger dataset with long ECG would change it from suggestive to convincing.
