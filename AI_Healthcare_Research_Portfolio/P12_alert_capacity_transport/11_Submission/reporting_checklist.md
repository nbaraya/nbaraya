# Reporting checklist
Follows the topics of TRIPOD+AI as far as they apply to a study of alert policies. The official form was not consulted item by item; **complete it before submission**.

| Topic | Where | State |
|---|---|---|
| Data source, setting, eligibility | Methods, Data; Table 1 | Done; dates of care not in the data release |
| Outcome definition | Methods, Data | Done |
| Predictors and missing values | Methods, Models; `01_prepare.py` | Done; boosting handles missing values, logistic regression uses training medians |
| Sample size | Table 1 | All available records; no calculation |
| Patient-level split and external test | Methods | Done |
| Model specification | Methods; code | Done |
| Performance with uncertainty | Results; Supplement | Done |
| Calibration | Discussion | Average only, post hoc |
| Subgroups and fairness | | **Not done**; the release has age and sex only |
| Limitations and intended use | Discussion | Done |
| Protocol, data and code | Statements | Link: author |
