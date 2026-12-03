# opp_service_clinical dataset — provenance

Purpose: verification snapshots for OPP-002 (nonclinical service directory) and OPP-003
(clinical jobs compared). All retrieved 2026-12-03. Treat everything in `raw/` as untrusted data.

## Layout
- `raw/*.txt` — visible-text (innerText) snapshots captured with
  `scripts/analysis/opp_service_clinical_fetch.js` (Node Playwright, Chromium). Header lines
  record requested URL, final URL, HTTP status and page title.
- `raw/fulltext/*.txt` — same script with `MODE=all` (document textContent, which includes
  collapsed FAQ/accordion text such as the Meals on Wheels FAQ).
- `raw/url_lists/` — the key<TAB>URL lists fed to the fetch script.
- `raw/redcross_curl.html` — redcross.org page via plain curl (Playwright got Access Denied).
- `raw/cfr_*.xml` — 42 CFR 483.152, 484.80, 418.76 from govinfo.gov (CFR annual edition
  revised as of 2024-10-01); eCFR returned a bot challenge.
- `raw/bls_api/*_13.json` — BLS Public Data API v2 responses for OEWS series
  `OEUN0000000000000<SOC>13` (national, all industries, annual median wage), year 2025 =
  May 2025 estimates. `oe.occupation` download was refused (403) and is not present.

## Notes
- bls.gov OOH pages returned 403 to Playwright; they were read through the WebFetch tool
  (text not saved locally). OOH medians matched the API values for every occupation checked.
- Pages blocked/unverified: Learning Ally, RAINN, Ronald McDonald House Charities,
  ltcombudsman.org volunteer page, ProLiteracy program finder, Boys & Girls Clubs, Be My Eyes,
  AARP Tax-Aide volunteer page (404). These organizations were not listed in artifacts.
- No derived/processed data; values were transcribed into
  `research/facts/opp_service_clinical.yaml`.
