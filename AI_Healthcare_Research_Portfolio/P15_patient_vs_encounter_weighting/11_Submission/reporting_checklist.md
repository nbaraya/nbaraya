# Reporting checklist
Follows the topics of TRIPOD+AI as far as they apply to a comparison of training and flagging methods. The official form was not consulted item by item; **complete it before submission**.

| Topic | Where | State |
|---|---|---|
| Data source, setting, eligibility | Methods, Data; Table 1 | Done |
| Outcome definition | Methods, Data | Done, as recorded in the dataset |
| Predictors and missing values | Methods; `common.py` | Done; missing categories kept as a level |
| Sample size | Table 1 | All available records; no calculation |
| Patient-level split | Methods, Analysis | Done |
| External validation | | **Not done** |
| Model specification | Methods; code | Done; coefficients not reported because no model is proposed for use |
| Performance with uncertainty | Results; Supplement | Done; AUROC and calibration without intervals |
| Subgroups and fairness | | **Not done** for race and sex |
| Limitations and intended use | Discussion | Done |
| Protocol, data and code | Statements | Link: author |
