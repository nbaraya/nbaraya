# opp_research raw captures

Provenance for OPP-001 (paid summer research programs) and OPP-004 (research competitions
and fellowships). Collected 2026-12-03 by the opp_research research agent.

- `raw/<name>.html` — page HTML as rendered by headless Chromium (Node Playwright) or curl.
- `raw/<name>.txt` — visible text (`document.body.innerText`) with URL, HTTP status and title
  header. Hidden accordion content was extracted from the `.html` with BeautifulSoup
  (`get_text`) when needed.
- `raw/bsrp_webfetch.txt` — Broad BSRP page summarized by the WebFetch tool because direct
  loads returned HTTP 403; not raw HTML.
- Each source entry in `research/sources/opp_research.yaml` names its capture in `raw:`.

Blocked/unusable: NSF REU directory search (human-verification challenge), Harvard SHURP,
UCSF SRTP, UVA REU, Michigan SURP (403), Scripps SURF (502), AmeriCorps State and National (403).
These programs were therefore not listed, or (NSF search) described only from NSF's own
student-information page. Files are untrusted third-party content; no scripts were run on them
other than text extraction.
