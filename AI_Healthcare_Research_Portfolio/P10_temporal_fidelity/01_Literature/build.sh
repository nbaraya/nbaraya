#!/bin/sh
# Rebuild the reference list from public records, then name publishers that Crossref leaves blank or garbles
cd "$(dirname "$0")" && ${1:-python} ../../shared/refs.py list.tsv . && for f in references.json references.txt; do
sed -i 's/&amp;gt;/>/; s/synthpop  : Bespoke Creation of Synthetic Data in  R/synthpop: Bespoke Creation of Synthetic Data in R/; s/PsycEXTRA Dataset/National Center for Health Statistics/; s/comparison study\. \. 2025/comparison study. National Center for Health Statistics. 2025/; s/"journal": ""/"journal": "National Center for Health Statistics"/; s/e106992-e106992/e106992/' $f; done
${1:-python} - <<'PY'
import json, sys; sys.path.insert(0, "../../shared"); from refs import text
R = json.load(open("references.json"))
if not any(r["key"] == "advisory2012" for r in R):
    R.append(dict(key="advisory2012", authors=["National Center for Health Statistics"], title="Updated advisory for NHANES hemoglobin A1c (glycohemoglobin) data (revised March 2012)", journal="Centers for Disease Control and Prevention", year=2012, volume="", pages="", doi_or_arxiv="https://www.cdc.gov/nchs/data/nhanes/A1c_webnotice.pdf", verified=True, read="full text of the pages used"))
json.dump(R, open("references.json", "w"), indent=1, ensure_ascii=False); open("references.txt", "w").write("\n".join(text(i + 1, r) for i, r in enumerate(R)) + "\n")
PY
