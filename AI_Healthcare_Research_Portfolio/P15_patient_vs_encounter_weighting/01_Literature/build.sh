#!/bin/sh
# Rebuild the reference list from public records; names the source of the one preprint, for which Crossref gives no journal
cd "$(dirname "$0")" && python ../../shared/refs.py list.tsv . && sed -i 's/"journal": "",/"journal": "Preprint",/' references.json && sed -i 's/Sepsis\. \. 2026/Sepsis. Preprint. 2026/' references.txt
