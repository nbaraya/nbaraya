# Internal review (written by the AI system in the role of a hostile reviewer; not human peer review)

## Major
1. **"Updating beats waiting" is a 2008-2010 result.** Steiner & Jones showed it, with the volume dependence. *Changed:* the primary contrast is called a confirmation in the introduction and discussion; novelty is claimed only for operational change, outcome-dependent missing labels and the volume decomposition.
2. **Everything temporal is made up.** True, and fatal to any claim about real days. *Changed:* stated in title ("simulation study"), abstract, methods, and first in limitations. No transfer of day counts is claimed. *Not fixed:* real timestamped label streams are needed.
3. **The maturity-window failure could be an artefact of tripling the lag.** *Changed:* post hoc dose-response. A rise of two days already gives 33.6%. It also vanishes when both outcomes have equal delay (9.0%), supporting the mechanism.
4. **The window was a straw man: choose a longer one.** *Changed:* post hoc 75-day window. It fixes slower labels, not event capture, and takes 99.2 days. This weakened our first reading ("waiting is unsafe") to "a window fitted to usual reporting is unsafe".
5. **The adjusted chart is given the truth; a real one would learn the delay.** *Tested post hoc*, with the method and a single 60-day window written down first. It cost 2.6 days in stable operation and did not fix slower labels for the CUSUM (41.3% v 39.0%), because non-event delays cannot be learned until the late labels arrive. It greatly helped the O:E chart when labels sped up (62.6% to 12.4%). It does not touch event capture, which labels alone cannot identify. *Remaining:* one estimator, one window, abrupt changes, known proportions never recorded. A rule that pauses the chart while delay is shifting was not tested.
6. **A maturity chart that counted unlabelled patients as non-events would behave differently** (slower labels would mask rather than falsely alarm). Not tested; the definition used is labelled-only. Partly disclosed (unrecorded events filed as non-events were not simulated).
7. **CUSUM tuned to the exact shift simulated.** Disclosed; OR 1.25, 2.0, gradual drift and O:E charts included.

## Moderate
8. Volume ×0.67 inflates O:E alarms even for the oracle, so it is not a delay effect. *Changed:* said explicitly.
9. ICU case-mix alarms (26.9% for the oracle) come from small pool miscalibration. *Changed:* said explicitly; "no deterioration" is not perfectly clean there.
10. One of our predictions was wrong (faster labels and the adjusted CUSUM). *Changed:* reported as such.
11. Intervals are Monte Carlo only and look impressively narrow. *Changed:* stated in methods.
12. Feed failure is invisible to all charts, so an O:E-only programme is inadequate. Added to implications.
13. The practical recommendations were not tested. *Changed:* labelled as untested.
14. Figure 1 first used different x-axis scales per panel, hiding the main message. *Changed:* common scale.

## Verdict
Sound as a methods/simulation paper; suitable for JAMIA Open, BMC Medical Informatics and Decision Making, Diagnostic and Prognostic Research or Journal of Biomedical Informatics. Not strong enough for a top general journal without real timestamped label data.
