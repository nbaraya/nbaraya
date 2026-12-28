# Internal review
Written by the AI system in the role of critical reviewers. It does not replace peer review.

| # | Reviewer | Objection | Severity | Response |
|---|---|---|---|---|
| 1 | Statistician | Shrinkage toward no difference in a pooled model is textbook knowledge | Major | Agreed; cited and not claimed. The contribution is its size for a survey trend, its dependence on whether other variables carry the change, and its invisibility to usual checks |
| 2 | Epidemiologist | The planted trend acts on HbA1c alone, the worst case. In the real data the conditioned trees lost nothing on average | Major | Correct and now prominent. The 2005-2008 pair, where other variables explain little of the change, gives a real example of loss: −0.041 (−0.046 to −0.036) of 0.172 points |
| 3 | Statistician | The primary ratio above 1 is mostly the cost of sampling twice, not model failure | Major | Shown by a post hoc analysis with no model (1.16) and stated in Results and Discussion. The user of one file still bears the error |
| 4 | Statistician | The result depends on training from a weighted draw; weighted fitting gives about 1 | Major | Reported in Table 1 and limitations. The primary version was fixed beforehand and not changed |
| 5 | Methods | Two programming faults were found late. Are there more? | Major | **Cannot be excluded.** Both came to light because a null result was not null. Every cell now gives a mean change near zero without a trend; the main cells were recomputed with separate code; the others were not |
| 6 | Methods | The hypothesis for conditioned trees sat on its threshold and moved with the bootstrap seed | Moderate | Disclosed; more draws used; called unresolved |
| 7 | Data scientist | TVAE and CTGAN at 100 epochs are a straw man | Moderate | Described only, 12 and 8 files, no conclusion about the method, stated in limitations |
| 8 | Data scientist | The forest result (little loss) contradicts the general message | Moderate | The message is conditional ("can shrink"). Its interval does not exclude a loss of −0.19 at 0.2 points |
| 9 | Survey statistician | The standard error has about 30 degrees of freedom and is held fixed in the intervals | Moderate | Stated in limitations; jackknife agrees (0.071 against 0.068) |
| 10 | Survey statistician | Dropping incomplete records breaks the weights | Moderate | Real change with all HbA1c values is +0.122 against +0.120. The comparison is between real and synthetic versions of the same records |
| 11 | Clinician | HbA1c hardly changed; why care? | Moderate | It is a test case. A trend that matters clinically would be of the same order as the survey's error, which is the reason to ask |
| 12 | Privacy expert | Separate generators see fewer people and may copy more | Moderate | **Not tested.** Stated as a limitation. The recommendation is to split only the outcome model |
| 13 | Editor | Overlap with P08 in the same portfolio | Minor | P08 studies interval width at one time; no result is shared. Declare it in the cover letter if both are submitted |

**Recommendation:** publishable as a focused methods paper. A second outcome and a wider set of variables would strengthen it most.
