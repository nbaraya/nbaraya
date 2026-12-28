# Reporting checklist
No clinical reporting guideline (TRIPOD+AI, STROBE, RECORD) fits a study of software faults with no patients, and applying one would mislead. This list covers what readers of a software-testing experiment need.

| Item | Where | State |
|---|---|---|
| Software under test specified | Methods; SPECIFICATION.md | Done |
| Correct answers independently established | Methods; Validation report | Done, by AI agents |
| Fault types and how they were generated | Methods; `mutate.py`, `heldout_faults.py` | Done |
| Equivalent and non-loading faults reported | Results | Done |
| Test-set construction and size | Methods | Done |
| Blinding of fault authors | Methods | Done |
| Matched budget and larger budgets | Results; Figure 1 | Done |
| Uncertainty and what it refers to | Methods | Done |
| Seeds and versions | Data provenance | Done |
| Materials available | Statements | Link: author |
