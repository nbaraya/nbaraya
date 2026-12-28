"""Collect the selection counts and the development-set results in flow.json. Usage: 09_flow.py WORKDIR OUTDIR
Needs 02_split.py and 04_analyse.py (run on the development set) to have finished."""
import sys, json
W,O=sys.argv[1:3]; s=json.load(open(f"{W}/split.json")); d=json.load(open(f"{W}/dev/results.json"))
json.dump(dict(records=s["records"],two_arm=s["two_arm"],development_two_arm=s["development"],evaluation_two_arm=s["evaluation"],
    dev_eligible=d["primary"]["n"],dev_primary=d["primary"],dev_agreement=d["agreement"]["main"]["same_direction"]),open(f"{O}/flow.json","w"),indent=1)
