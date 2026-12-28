# Plain-language brief

1. **Question.** If a program trained on 1,000 real patients produces a million synthetic ones, how can a researcher still get an honest confidence interval, and when is that impossible?
2. **Why it matters.** The interval from a million rows looks extremely precise. All of that extra precision is false.
3. **What was known.** The problem, and a simple correction: multiply the standard error by √(1 + synthetic records per real person). Also that a biased generator defeats it.
4. **What is new.** We separated the repairable from the unrepairable part up to 1,000 times, compared remedies, and tested whether one quality number from the data owner protects analyses the owner did not check. The novelty is modest.
5. **Data.** A population built from 4,671 adults in the public NHANES survey, 2017-2018, so that the truth is known.
6. **Analyses.** Repeated real samples, four generators, five ratios, seven types of interval. We counted how often each interval contained the truth.
7. **Why these.** Coverage can only be measured when the truth is known, which requires simulation.
8. **Findings.** Untreated coverage at 1,000 times was 5.0% and corrected coverage 94.1%. We had predicted that the correction would fail; it did not. With a generator that lost the association it was 21.6%, and bootstrapping did not rescue it. The quality number rated one generator safe although 10 of 24 subgroup results were badly covered.
9. **Main limitations.** One population, few categorized variables, no deep-learning generator. The failing generators have known weaknesses.
10. **What could invalidate it.** An error in how a generator was programmed, or a population so simple that the results do not carry over to real records.
11. **Independently reproduced.** The main result and two main failures, by separate programs from the same AI system. Not by a person.
12. **You must verify.** The credit given to earlier work, the correction by hand, and the references.
13. **Where to submit.** Suggested order: Statistics in Medicine (ambitious); Journal of Biomedical Informatics (realistic); International Journal of Medical Informatics (fallback). A top general journal is unlikely, because the central problem is known. BMC Medical Research Methodology also fits well but charges every author.
14. **Fees.** The three suggested journals are not in the Directory of Open Access Journals, so a route without a fee probably exists; confirm on each journal's site. BMC Medical Research Methodology lists up to USD 3,090.
15. **Expect these objections.** "This is known." "The failing generators are straw men." "Your panel was too narrow." "No deep generators." Answers are in `12_Peer_Review/internal_review.md`.
