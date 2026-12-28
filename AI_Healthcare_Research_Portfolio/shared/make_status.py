"""Edit this file, run it, then run build_master.py."""
import json, os
H=os.path.dirname(os.path.abspath(__file__)); AR="AWAITING AUTHOR REVIEW"
human="Author must complete AUTHOR_REVIEW_CHECKLIST.md; no human has verified the work"
done=dict(literature="Closest papers compared, mostly from abstracts",protocol="Complete; dated before results",analysis="Complete",validation="Complete by a separate AI agent or separate code; not by a person",manuscript="Drafted",human=human,next="Author review",status=AR)
P={
"1":dict(done,folder="P01_ecg_algorithm_substitution",result="Replacing ECG measurement software left accuracy almost unchanged but changed 5.5% of decisions per diagnosis, against 3.2% from refitting",limits="One archive (1989-1996); modest effect; feature definitions not perfectly matched",journal="JAMIA",fees="None expected on the subscription route",targets=["JAMIA","Computers in Biology and Medicine","Journal of Electrocardiology"]),
"7":dict(done,folder="P07_quality_measure_test_suites",result="Constructed patients found 97% of systematic and 92% of realistic faults; equal numbers of random patients 51% and 25%",limits="Artificial faults; simplified measures; Cypress test patients not evaluated",journal="JAMIA",fees="None expected on the subscription route",targets=["JAMIA","Applied Clinical Informatics","International Journal of Medical Informatics"]),
"14":dict(done,folder="P14_abstention_concentration",result="7.3% of patients with repeat ECGs were referred every time, against 3.2% expected by chance; capping referrals left more errors unseen",limits="Mostly two ECGs per patient; one archive",journal="JAMIA",fees="None expected on the subscription route",targets=["JAMIA","Artificial Intelligence in Medicine","International Journal of Medical Informatics"]),
"17":dict(status="RETIRED",result="At least three 2026 papers already measure answer leakage by AI tutors",next="None"),
"3":dict(status="RETIRED",result="Largely answered by Namazi and Shakeri, arXiv 2605.00645 (May 2026)",next="Revive only if limited to disagreement among equally accurate models"),
"16":dict(status="BLOCKED",result="Needs paid or authorised access to several language models",next="Author to authorise a model budget; items and scoring can then be built"),
"19":dict(status="BLOCKED",result="Needs paid or authorised access to several language models",next="Author to authorise a model budget; could reuse P07's test machinery"),
"18":dict(status="BLOCKED",result="Needs language models and clinical cases checked by a clinician",next="Author to authorise a budget and write or check cases"),
"11":dict(status="MERGED",result="Combined with P12: same data, model and simulator",next="See P12"),
"5":dict(status="MERGED",result="Combined with P04: thin alone",next="See P04"),
"6":dict(status="RETIRED",folder="P06_fhir_csv_phenotypes",result="Already answered on real records: Patterson 2026 (10.1093/jamia/ocag095) compared FHIR and OMOP for 29,512 people. In our trial of 568 synthetic patients no eligibility result changed, and every smaller difference came from three quirks of the export program",next="None. Reopen only with real records held in both formats"),
"10":dict(status="LITERATURE REVIEW",result="Low priority: crowded field; survey-weighted contrasts are the only distinct part",next="Decide whether it is worth doing"),
"4":dict(status="NOT STARTED",result="Screened; viable as one paper with P05",next="Check access and licences of glucose datasets"),
"9":dict(done,folder="P09_real_data_equivalent",result="Adding 2,500 synthetic patients to 500 real ones did not dependably replace real patients (two results no useful gain, two inconclusive); at one tenth of the weight they were worth about 50 to 180 real patients",limits="Two old public datasets; no neural generator; the low-weight gain was a secondary result",journal="Journal of Biomedical Informatics",fees="JAMIA: open-access charge is optional; others not confirmed",targets=["JAMIA","Journal of Biomedical Informatics","Statistics in Medicine"]),
"15":dict(status="NOT STARTED",result="Screened; established theory and an old, heavily used dataset",next="Protocol, or fold into another paper"),
"8":dict(done,folder="P08_synthetic_inference",result="With 1,000 synthetic records per real person, ordinary 95% intervals held the truth 5% of the time; correcting for the real sample size restored 94%, unless the generator had lost the association (22%)",limits="One population, nine categorical variables, no deep generator; the core problem was already known",journal="Journal of Biomedical Informatics",fees="Not confirmed; subscription route probable",targets=["Statistics in Medicine","Journal of Biomedical Informatics","International Journal of Medical Informatics"]),
"13":dict(done,folder="P13_delayed_outcome_monitoring",result="Allowing for late outcomes found deterioration in 49 days against 68 for waiting; every label-based method gave false alarms under some change in reporting, and learning the delay did not fix it",limits="All timing is simulated; no real label dates",journal="Journal of Biomedical Informatics",fees="Not confirmed; subscription route probable",targets=["JAMIA","Journal of Biomedical Informatics","Artificial Intelligence in Medicine"]),
"12":dict(done,protocol="Written before results by our own record; entered version control after the first results",folder="P12_alert_capacity_transport",result="A sepsis alert tuned to 20 alerts per 100 patient-days gave 12 or 59 after moving between hospitals; resetting the threshold locally restored the workload but not the lost accuracy",limits="Two hospital systems; one direction just under the preset margin; staff may already have suspected sepsis",journal="JAMIA",fees="None expected on the subscription route",targets=["JAMIA","Journal of Biomedical Informatics","International Journal of Medical Informatics"]),"2":dict(done,folder="P02_signal_quality_selection",result="Main comparison inconclusive (-0.8 bpm, 95% CI -2.8 to 1.2). Filtering halved error per reading but removed active periods, lowering the session average by 5.8 bpm on average (lower in all 15 people); weighting by movement removed most of that",limits="15 and 8 participants; simple heart-rate methods; exercise data uninformative",journal="Physiological Measurement",fees="Not confirmed; subscription route probable",targets=["Physiological Measurement","Biomedical Signal Processing and Control","International Journal of Medical Informatics"]),"20":dict(done,folder="P20_registry_effect_reconstruction",result="Fixed rules rebuilt a treatment effect for 57.5% of 6,929 trials; 72% matched the sponsor's estimate where one was comparable",limits="No human reference standard yet; only 350 trials had a comparable estimate",human="Author must complete the 60-trial blinded form before opening the key; the paper cannot be submitted without it",journal="Research Synthesis Methods",fees="Possible: now fully open access; waivers available on request",targets=["Research Synthesis Methods","Journal of Clinical Epidemiology","Clinical Trials"])}
P["4"]=dict(status="BLOCKED",result="The main public glucose datasets hold about 2 to 10 days per patient, so 30-, 14- and 7-day histories cannot be compared",next="Find an open dataset with months of data per patient")
P["5"]=dict(done,protocol="Written before results by our own record; not in version control until after results existed",folder="P05_sensor_outage_recovery",result="After a 60-minute sensor outage, interpolating once the sensor returned made 30-minute forecasts reliable again in 5 minutes; waiting for a full window was worse once missing forecasts were counted (difference 1.03 mg/dL-hours)",limits="Average difference only about 0.5 mg/dL; 8 participants with type 1 diabetes; depends on how silence is scored",journal="Biomedical Signal Processing and Control",fees="Not confirmed; subscription route probable",targets=["IEEE Journal of Biomedical and Health Informatics","Biomedical Signal Processing and Control","Physiological Measurement"])
P["15"]=dict(done,folder="P15_patient_vs_encounter_weighting",result="Weighting patients equally in training did not find more readmitted patients (difference -0.1 points, 95% CI -0.4 to 0.2); allowing one flag per patient found 2.6 points more, but fewer flags were right",limits="Modest novelty; the flagging result depends on an undocumented encounter order; old, undated data",journal="International Journal of Medical Informatics",fees="Not confirmed; subscription route probable",targets=["Journal of Biomedical Informatics","International Journal of Medical Informatics","Applied Clinical Informatics"])
AUTHOR="""# What only you can do
1. **Read and check each paper you intend to submit**, using its `AUTHOR_REVIEW_CHECKLIST.md`. Start with `AUTHOR_BRIEF.md`, which explains the paper in plain language. No person has checked any result; every "independent" check was done by AI or by separate code.
2. **P20: fill in `06_Validation/blinded_form.csv` for 60 trials before opening the key.** The paper cannot be submitted without it.
3. **P07: read the Cypress user guide** and one measure's test patients.
4. **Closest papers: read them in full.** Many were compared from abstracts only.
5. **Ask the university's research office (IRB)** whether work on public de-identified data needs a determination. Nothing here claims an approval or exemption.
6. **Fill in the statements** on ethics, funding, competing interests, contributions, ORCID and the code link. They are marked `[AUTHOR TO CONFIRM]`.
7. **Confirm journal rules and fees** on the journal's site (see `PUBLICATION_STRATEGY.md`).
8. **Decide on a language-model budget** for P16, P18 and P19. Nothing has been spent.
9. **P02: read Singh and Kaur (doi 10.1109/lsens.2026.3760465) in full.** It uses the same data; only the abstract was read.
10. **P13: judge whether the assumed reporting delays are realistic**, ideally with time-stamped outcomes from a hospital.
11. **P12: read Jin and Lee 2026 (doi 10.3390/app16062735) in full**, and judge the 12-hour window and alert budget clinically.
12. **P05: judge how a missing forecast should be scored**, because the main conclusion depends on it.
13. **P15: decide whether it stands alone.** Its novelty is modest; the flagging result could instead be folded into P12.
14. **Consider co-authors**: a cardiologist for P01 and P14, a quality-measurement expert for P07, a statistician for P08 and P13.
"""
BLOCK="""# Blockers
| Project | Blocker | What would unblock it |
|---|---|---|
| P04 | Public glucose datasets are too short: about 2, 7 and 10 days per patient in three main sets ([GlucoBench paper](https://arxiv.org/abs/2410.05780)) | An open dataset with months of data per patient |
| P16, P19 | No authorised access to several language models | A budget approved by the author |
| P18 | Same, plus cases that a clinician must write or check | Budget and clinical review |
| P20 | No human reference standard | The author completes the 60-trial form |
| All | Elsevier, Wiley and BMC author pages block automated reading | The author checks rules and fees |
| All 11 drafts | Clean single-command reruns reproduced the results, but on the same computer and by the same AI system (P12 with one sixth-decimal difference; P07 reused its Synthea records) | Rerun at least one study on your own computer |
"""
DATA="""# Dataset inventory
Raw data are not redistributed. Each project's `DATA_PROVENANCE.md` has versions, hashes and exclusions.

| Dataset | Version | Used in | Access and licence | Main caution |
|---|---|---|---|---|
| [PTB-XL](https://physionet.org/content/ptb-xl/1.0.3/) | 1.0.3 | P01, P14 | Open, CC BY 4.0 | Recorded 1989 to 1996 in one archive; file dates are shifted |
| [PTB-XL+](https://physionet.org/content/ptb-xl-plus/1.0.1/) | 1.0.1 | P01 | Open, CC BY 4.0 | Algorithms differ in which features they report |
| [Synthea](https://github.com/synthetichealth/synthea) | See P07 | P07 | Apache 2.0 | Synthetic; not evidence about real patients |
| [ClinicalTrials.gov](https://clinicaltrials.gov/data-api/api) | Data of 2026-12-22 | P20 | Public | Changes daily; sponsor-entered |
| [NHANES](https://wwwn.cdc.gov/nchs/nhanes/) | See P08 | P08 | Public | Complex survey design |
| [PhysioNet 2012](https://physionet.org/content/challenge-2012/1.0.0/) | 1.0.0 | P13 | Open | Record numbers do not give time order |
| [PhysioNet 2019](https://physionet.org/content/challenge-2019/1.0.0/) | 1.0.0 | P12 | Open | Labels are shifted six hours early |
| [PPG-DaLiA](https://archive.ics.uci.edu/dataset/495/ppg+dalia) | UCI | P02 | Open, CC BY 4.0 | 15 participants |
| [Wrist PPG During Exercise](https://physionet.org/content/wrist/1.0.0/) | 1.0.0 | P02 | Open | Very few participants |
| [Hall 2018](https://doi.org/10.1371/journal.pbio.2005143), [Colás 2019](https://doi.org/10.1371/journal.pone.0225817), [BIG IDEAs](https://physionet.org/content/big-ideas-glycemic-wearable/1.1.2/), [D1NAMO](https://doi.org/10.5281/zenodo.5651217) | See P05 | P05 | Open; CC BY, CC BY, ODC-BY, CC BY-SA 4.0 | Glucose recordings of about 2 to 8 days; few people with diabetes |
| [UCI diabetes hospitalisations](https://archive.ics.uci.edu/dataset/296/diabetes+130-us+hospitals+for+years+1999-2008) | UCI | P09, P13, P15 | Open, CC BY 4.0 | 1999 to 2008; heavily reused |
"""
RESUME="""# How to resume
1. Read `MASTER_PROGRESS.md`, then `RESEARCH_INTEGRITY.md` and `shared/AGENT_BRIEF.md`.
2. Work on branch `claude/pensive-cerf-og8wny`. Do not open a pull request unless asked.
3. Raw data and working files are not in the repository. Each project's `04_Code` downloads or rebuilds them.
4. To change a paper, edit `09_Manuscript/manuscript.src.md` (P14: `manuscript_template.md`) and `package.src.md`, then run `python shared/build_manuscript.py FOLDER` and `python shared/build_package.py FOLDER`. Never edit the generated files.
5. To change status, edit `shared/make_status.py`, run it, then run `python shared/build_master.py`.
6. Commit a protocol before looking at results.
"""
LOG=["2026-12-28 00:20 to 00:40 UTC: all 20 questions screened; protocols for P01, P07, P08, P13 and P14 committed before their results","2026-12-28 to 01:25 UTC: P01, P07 and P14 completed to draft","2026-12-28 01:32 UTC: P07 extended with a post hoc test of logic coverage","2026-12-28 01:35 UTC: P04 blocked for lack of long recordings","2026-12-28 01:50 UTC: P20 completed to draft, human check pending","2026-12-28 02:40 UTC: P02 completed to draft; primary result inconclusive","2026-12-28 02:50 UTC: P13 completed to draft; post hoc remedy did not solve the main failure","2026-12-28 03:00 UTC: P12 completed to draft. Lapse: the protocols of P02, P05, P12 and P20 were committed only after some results existed; their order rests on file records, and each paper must say so","2026-12-28 03:12 UTC: P05 completed to draft; P15 started","2026-12-28 03:45 UTC: P08 completed to draft","2026-12-28 04:10 UTC: P15 completed to draft","2026-12-28 04:29 UTC: usage limit reached; agents stopped, resumed 16:49 UTC","2026-12-28 16:52 UTC: P09 completed to draft; P01, P05, P15 reran identically from a clean copy; P01 download script and P14 thread setting fixed; P06 and P10 assessments started","2026-12-28 17:03 UTC: P06 retired after novelty check and trial run"]
for k in ("2","20"): P[k]["protocol"]="Written before results by our own record; entered version control after results existed"
exec(open(H+"/status_updates.py").read()) if os.path.exists(H+"/status_updates.py") else None
json.dump(dict(projects=P,log=LOG if "LOG" in globals() else [],author_actions=AUTHOR,blockers=BLOCK,datasets=DATA,resume=RESUME),open(H+"/status.json","w"),indent=1)
