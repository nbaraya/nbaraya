// Everything the agents can read from the outside world. Papers only enter a project's library
// through these functions, so an agent cannot cite something no database returned.
import { z } from 'zod';
import { config } from './config.js';
import { now } from './store.js';

const EPMC = 'https://www.ebi.ac.uk/europepmc/webservices/rest';
const CTGOV = 'https://clinicaltrials.gov/api/v2/studies';

// Crossref throttles bursts, so its requests go out one at a time with a short gap.
let crossrefTurn = Promise.resolve();
const crossrefSlot = () => (crossrefTurn = crossrefTurn.then(() => new Promise((r) => setTimeout(r, config.crossrefGapMs))));

/** @param {string} url @param {{signal?: AbortSignal, as?: string, tries?: number}} [opts] @returns {Promise<any>} */
async function get(url, { signal, as = 'json', tries = 4 } = {}) {
  for (let i = 1; ; i++) {
    if (url.startsWith('https://api.crossref.org/')) await crossrefSlot();
    const timeout = AbortSignal.timeout(45_000);
    try {
      const res = await fetch(url, {
        signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
        headers: { 'user-agent': 'ai-co-scientist/0.1' },
      });
      if (res.status === 404) return null;
      if (!res.ok) throw Object.assign(new Error(`${new URL(url).hostname} answered ${res.status}`), { status: res.status });
      return as === 'json' ? await res.json() : await res.text();
    } catch (err) {
      if (signal?.aborted || i >= tries || (err.status && err.status < 500 && err.status !== 429)) throw err;
      await new Promise((r) => setTimeout(r, 500 * 2 ** i));
    }
  }
}

// ---------- papers ----------

const strip = (s) => (s || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
export const normDoi = (d) => (d || '').toLowerCase().replace(/^https?:\/\/(dx\.)?doi\.org\//, '').trim();

const initials = (given) => (given || '').split(/[\s.\-]+/).filter(Boolean).map((x) => x[0].toUpperCase()).join('');
const shortName = (full) => { const w = (full || '').trim().split(/\s+/); return w.length > 1 ? `${w.at(-1)} ${initials(w.slice(0, -1).join(' '))}` : w[0]; };
/** Old records are often all capitals; put those in ordinary case. */
function calm(s, sentence = false) {
  if (s.length < 3 || s !== s.toUpperCase() || !/[A-Z]{3}/.test(s)) return s;
  return sentence ? s[0] + s.slice(1).toLowerCase() : s.toLowerCase().replace(/(^|[\s'\-])\p{L}/gu, (c) => c.toUpperCase());
}

const fromEpmc = (r) => ({
  source: 'Europe PMC', doi: normDoi(r.doi), pmid: r.pmid || '', pmcid: r.pmcid || '',
  title: strip(r.title).replace(/\.$/, ''),
  authors: (r.authorList?.author || []).map((a) => a.fullName || a.collectiveName).filter(Boolean),
  year: Number(r.pubYear) || null,
  journal: r.journalInfo?.journal?.isoabbreviation || r.journalInfo?.journal?.title || r.bookOrReportDetails?.publisher || (r.source === 'PPR' ? 'Preprint' : ''),
  volume: r.journalInfo?.volume || '', issue: r.journalInfo?.issue || '', pages: r.pageInfo || '',
  abstract: strip(r.abstractText), citedBy: r.citedByCount ?? null,
  preprint: r.source === 'PPR',
  retracted: (r.pubTypeList?.pubType || []).some((t) => /retracted publication/i.test(t)),
});

const fromOpenAlex = (w) => ({
  source: 'OpenAlex', doi: normDoi(w.doi), pmid: (w.ids?.pmid || '').split('/').pop(), pmcid: '',
  title: calm(strip(w.title), true), authors: (w.authorships || []).map((a) => shortName(a.author?.display_name)).filter(Boolean),
  year: w.publication_year, journal: w.primary_location?.source?.display_name || '',
  volume: w.biblio?.volume || '', issue: w.biblio?.issue || '',
  pages: [w.biblio?.first_page, w.biblio?.last_page].filter(Boolean).join('-'),
  abstract: invertAbstract(w.abstract_inverted_index), citedBy: w.cited_by_count,
  preprint: w.type === 'preprint', retracted: Boolean(w.is_retracted),
});

function invertAbstract(index) {
  if (!index) return '';
  const words = [];
  for (const [word, at] of Object.entries(index)) for (const i of at) words[i] = word;
  return words.join(' ');
}

const fromCrossref = (m) => ({
  source: 'Crossref', doi: normDoi(m.DOI), pmid: '', pmcid: '', title: calm(strip(m.title?.[0]), true),
  authors: (m.author || []).map((a) => a.name || [calm(a.family || ''), initials(a.given)].filter(Boolean).join(' ')),
  year: m.issued?.['date-parts']?.[0]?.[0] || null, journal: m['container-title']?.[0] || '',
  volume: m.volume || '', issue: m.issue || '', pages: m.page || '', abstract: strip(m.abstract),
  citedBy: m['is-referenced-by-count'] ?? null, preprint: m.type === 'posted-content', retracted: isRetractedCrossref(m),
});
const isRetractedCrossref = (m) => (m['updated-by'] || []).some((u) => /retraction|removal|withdrawal/i.test(u.type || ''));

export function addToLibrary(project, paper) {
  const same = Object.values(project.library).find((r) =>
    (paper.doi && r.doi === paper.doi) || (paper.pmid && r.pmid === paper.pmid));
  if (same) {
    for (const k of ['abstract', 'pmid', 'pmcid', 'doi', 'journal']) if (!same[k] && paper[k]) same[k] = paper[k];
    same.retracted ||= paper.retracted;
    return same;
  }
  const ref = `R${Object.keys(project.library).length + 1}`;
  return (project.library[ref] = { ref, ...paper, addedAt: now() });
}

const clip = (s, n) => (s.length > n ? `${s.slice(0, n)} [abstract continues; use read_paper for the rest]` : s);
const brief = (r) => ({
  ref: r.ref, title: r.title, authors: r.authors.length > 3 ? `${r.authors.slice(0, 3).join(', ')} et al.` : r.authors.join(', '),
  year: r.year, journal: r.journal, cited_by: r.citedBy, open_full_text: Boolean(r.pmcid),
  ...(r.preprint ? { preprint: true } : {}), ...(r.retracted ? { RETRACTED: true } : {}),
  abstract: r.abstract ? clip(r.abstract, 1800) : '(no abstract available)',
});

export async function searchPapers({ query, database, limit, from_year }, signal) {
  if (database === 'europe_pmc') {
    const q = from_year ? `(${query}) AND PUB_YEAR:[${from_year} TO 3000]` : query;
    const d = await get(`${EPMC}/search?format=json&resultType=core&pageSize=${limit}&query=${encodeURIComponent(q)}`, { signal });
    return { total: d?.hitCount || 0, papers: (d?.resultList?.result || []).map(fromEpmc) };
  }
  const u = new URL('https://api.openalex.org/works');
  u.searchParams.set('search', query);
  u.searchParams.set('per-page', String(limit));
  if (from_year) u.searchParams.set('filter', `from_publication_date:${from_year}-01-01`);
  if (config.openAlexKey) u.searchParams.set('api_key', config.openAlexKey);
  try {
    const d = await get(u.href, { signal, tries: 2 });
    return { total: d?.meta?.count || 0, papers: (d?.results || []).map(fromOpenAlex) };
  } catch (err) {
    if (signal?.aborted) throw err;
    // OpenAlex limits anonymous use. Crossref covers the same ground, with fewer abstracts.
    const c = new URL('https://api.crossref.org/works');
    c.searchParams.set('query.bibliographic', query);
    c.searchParams.set('rows', String(limit));
    if (from_year) c.searchParams.set('filter', `from-pub-date:${from_year}`);
    const d = await get(c.href, { signal });
    return { total: d?.message?.['total-results'] || 0, papers: (d?.message?.items || []).map(fromCrossref), via: 'Crossref' };
  }
}

export async function paperByDoi(doi, signal) {
  const id = encodeURIComponent(normDoi(doi));
  try {
    const d = await get(`https://api.crossref.org/works/${id}`, { signal });
    if (d) return fromCrossref(d.message);
  } catch (err) {
    if (signal?.aborted) throw err;
  }
  // Not a Crossref DOI (DataCite, for example), or Crossref is unavailable.
  const w = await get(`https://api.openalex.org/works/doi:${id}${config.openAlexKey ? `?api_key=${config.openAlexKey}` : ''}`, { signal });
  return w ? fromOpenAlex(w) : null;
}

async function fullText(ref, signal) {
  if (!ref.pmcid) return null;
  const xml = await get(`${EPMC}/${ref.pmcid}/fullTextXML`, { signal, as: 'text' });
  if (!xml) return null;
  return xml.replace(/<ref-list[\s\S]*?<\/ref-list>/g, '').replace(/<\/(p|title|sec|td|tr)>/g, '\n').replace(/<[^>]+>/g, ' ')
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/[ \t]+/g, ' ').replace(/\n\s*\n+/g, '\n').trim();
}

// Second look at a cited paper, independent of the search that found it.
export async function verifyReference(ref, signal) {
  const found = ref.doi ? await paperByDoi(ref.doi, signal) : null;
  if (found) {
    const match = similarity(found.title, ref.title) > 0.6;
    return {
      status: match ? 'verified' : 'mismatch', retracted: ref.retracted || found.retracted,
      note: match ? `DOI resolves in ${found.source} and the title matches.` : `DOI resolves to a different title: "${found.title}".`,
    };
  }
  if (ref.pmid) {
    const d = await get(`${EPMC}/search?format=json&resultType=core&query=${encodeURIComponent(`EXT_ID:${ref.pmid} AND SRC:MED`)}`, { signal });
    const hit = d?.resultList?.result?.[0];
    if (hit) return { status: 'verified', retracted: fromEpmc(hit).retracted, note: 'Found in PubMed by its PMID.' };
  }
  return { status: 'unverified', retracted: ref.retracted, note: 'No DOI or PMID could be confirmed. Check this reference by hand.' };
}

export function similarity(a, b) {
  const words = (s) => new Set(strip(s).toLowerCase().normalize('NFKD').replace(/[^\p{L}\p{N} ]+/gu, ' ').split(/\s+/).filter((w) => w.length > 2));
  const A = words(a), B = words(b);
  if (!A.size || !B.size) return 0;
  let shared = 0;
  for (const w of A) if (B.has(w)) shared++;
  return shared / Math.min(A.size, B.size);
}

// ---------- datasets ----------

// Public research repositories. Redirects are followed only while every hop stays on this list.
const DATA_HOSTS = [
  'cdc.gov', 'cms.gov', 'data.gov', 'healthdata.gov', 'nih.gov', 'fda.gov', 'census.gov', 'clinicaltrials.gov',
  'who.int', 'worldbank.org', 'ourworldindata.org', 'europa.eu', 'ebi.ac.uk', 'physionet.org', 'zenodo.org',
  'figshare.com', 's3-eu-west-1.amazonaws.com', 'datadryad.org', 'dataverse.harvard.edu', 'dvn-cloud.s3.amazonaws.com',
  'osf.io', 'openneuro.org', 'archive.ics.uci.edu', 'raw.githubusercontent.com', 'ghoapi.azureedge.net',
];
export function allowedDataUrl(url) {
  let u;
  try { u = new URL(url); } catch { return false; }
  const host = u.hostname.toLowerCase();
  return u.protocol === 'https:' && !u.port && !u.username
    && [...DATA_HOSTS, ...config.extraDataHosts].some((h) => host === h || host.endsWith(`.${h}`));
}

export async function downloadDataset(url, signal) {
  let next = url;
  for (let hop = 0; hop < 6; hop++) {
    if (!allowedDataUrl(next)) throw new Error(`${safeHost(next)} is not on the list of approved data repositories. Ask the scientist to upload the file instead.`);
    const timeout = AbortSignal.timeout(300_000);
    const res = await fetch(next, { redirect: 'manual', signal: signal ? AbortSignal.any([signal, timeout]) : timeout, headers: { 'user-agent': 'ai-co-scientist/0.1' } });
    if (res.status >= 300 && res.status < 400) {
      next = new URL(res.headers.get('location') || '', next).href;
      continue;
    }
    if (!res.ok) throw new Error(`${safeHost(next)} answered ${res.status}.`);
    const chunks = [];
    let size = 0;
    for await (const c of res.body) {
      size += c.length;
      if (size > config.maxDatasetBytes) throw new Error('File is larger than 200 MB.');
      chunks.push(c);
    }
    const buffer = Buffer.concat(chunks);
    if (!buffer.length) throw new Error('The file was empty.');
    const looksHtml = /^\s*(<!doctype html|<html)/i.test(buffer.subarray(0, 300).toString('utf8'));
    if (looksHtml) throw new Error('That address returned a web page, not a data file. Find the direct download link.');
    return buffer;
  }
  throw new Error('Too many redirects.');
}
const safeHost = (u) => { try { return new URL(u).hostname; } catch { return 'That address'; } };

export function toCsv(rows) {
  if (!rows.length) return '';
  const cols = Object.keys(rows[0]);
  const cell = (v) => { const s = v == null ? '' : String(v); return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  return [cols.join(','), ...rows.map((r) => cols.map((c) => cell(r[c])).join(','))].join('\n');
}

async function trials({ condition, intervention, term, max }, signal) {
  const rows = [];
  let token = '', total = 0;
  do {
    const u = new URL(CTGOV);
    if (condition) u.searchParams.set('query.cond', condition);
    if (intervention) u.searchParams.set('query.intr', intervention);
    if (term) u.searchParams.set('query.term', term);
    u.searchParams.set('pageSize', String(Math.min(max - rows.length, 1000)));
    u.searchParams.set('countTotal', 'true');
    if (token) u.searchParams.set('pageToken', token);
    const d = await get(u.href, { signal });
    total ||= d?.totalCount || 0;
    for (const s of d?.studies || []) {
      const p = s.protocolSection || {}, des = p.designModule || {}, st = p.statusModule || {};
      rows.push({
        nct_id: p.identificationModule?.nctId, title: p.identificationModule?.briefTitle, status: st.overallStatus,
        why_stopped: st.whyStopped, study_type: des.studyType, phase: (des.phases || []).join('|'),
        allocation: des.designInfo?.allocation, masking: des.designInfo?.maskingInfo?.masking, primary_purpose: des.designInfo?.primaryPurpose,
        enrollment: des.enrollmentInfo?.count, enrollment_type: des.enrollmentInfo?.type,
        first_submitted: st.studyFirstSubmitDate, start_date: st.startDateStruct?.date, primary_completion_date: st.primaryCompletionDateStruct?.date,
        completion_date: st.completionDateStruct?.date, results_first_posted: st.resultsFirstPostDateStruct?.date, has_results: s.hasResults,
        sponsor: p.sponsorCollaboratorsModule?.leadSponsor?.name, sponsor_class: p.sponsorCollaboratorsModule?.leadSponsor?.class,
        conditions: (p.conditionsModule?.conditions || []).join('|'),
        interventions: (p.armsInterventionsModule?.interventions || []).map((i) => `${i.type}: ${i.name}`).join('|'),
        primary_outcomes: (p.outcomesModule?.primaryOutcomes || []).map((o) => o.measure).join('|'),
        sex: p.eligibilityModule?.sex, minimum_age: p.eligibilityModule?.minimumAge, maximum_age: p.eligibilityModule?.maximumAge,
        countries: [...new Set((p.contactsLocationsModule?.locations || []).map((l) => l.country).filter(Boolean))].join('|'),
        site_count: (p.contactsLocationsModule?.locations || []).length,
      });
    }
    token = d?.nextPageToken || '';
  } while (token && rows.length < max);
  return { rows, total };
}

async function literatureRows({ query, max }, signal) {
  const rows = [];
  let cursor = '*', total = 0;
  while (rows.length < max) {
    const d = await get(`${EPMC}/search?format=json&resultType=core&pageSize=${Math.min(max - rows.length, 500)}&cursorMark=${encodeURIComponent(cursor)}&query=${encodeURIComponent(query)}`, { signal });
    total ||= d?.hitCount || 0;
    const page = d?.resultList?.result || [];
    for (const r of page) {
      const p = fromEpmc(r);
      rows.push({
        id: r.id, source: r.source, pmid: p.pmid, doi: p.doi, title: p.title, year: p.year, journal: p.journal, n_authors: p.authors.length,
        cited_by: p.citedBy, open_access: r.isOpenAccess, retracted: p.retracted, pub_types: (r.pubTypeList?.pubType || []).join('|'),
        mesh: (r.meshHeadingList?.meshHeading || []).map((m) => m.descriptorName).join('|'),
        first_affiliation: r.affiliation || '', abstract: p.abstract,
      });
    }
    if (!page.length || !d.nextCursorMark || d.nextCursorMark === cursor) break;
    cursor = d.nextCursorMark;
  }
  return { rows, total };
}

// ---------- tools handed to agents ----------

const tool = (name, description, schema, run) => ({ name, description, schema, run });

export function literatureTools({ store, project, agent, signal }) {
  const log = (t) => store.log(project, agent, t);
  return [
    tool('search_papers',
      'Search the scholarly literature. Results join the project library and get a ref such as R12, which is the only way to cite them. '
      + 'europe_pmc covers PubMed, PMC and biomedical preprints and accepts field syntax such as TITLE:"..." or MESH:"...". openalex covers every discipline and takes plain keywords.',
      z.object({
        query: z.string().min(2), database: z.enum(['europe_pmc', 'openalex']).default('europe_pmc'),
        limit: z.number().int().min(1).max(25).default(10), from_year: z.number().int().optional(),
      }),
      async (a) => {
        const { total, papers, via } = await searchPapers(a, signal);
        const refs = papers.filter((p) => p.title).map((p) => addToLibrary(project, p));
        log(`Searched ${via || (a.database === 'openalex' ? 'OpenAlex' : 'Europe PMC')} for "${a.query}": ${total.toLocaleString('en-US')} matches, read ${refs.length}`);
        return { total_matches: total, papers: refs.map(brief) };
      }),
    tool('add_paper_by_doi', 'Add one known paper to the library by its DOI.', z.object({ doi: z.string().min(6) }),
      async ({ doi }) => {
        const p = await paperByDoi(doi, signal);
        if (!p) throw new Error(`Crossref has no record of ${doi}. Do not cite it.`);
        const r = addToLibrary(project, p);
        log(`Looked up "${r.title}"`);
        return brief(r);
      }),
    tool('read_paper', 'Read the full text of an open-access paper in the library, 40,000 characters at a time. Falls back to the abstract.',
      z.object({ ref: z.string(), offset: z.number().int().min(0).default(0) }),
      async ({ ref, offset }) => {
        const r = project.library[ref];
        if (!r) throw new Error(`${ref} is not in the library.`);
        const text = await fullText(r, signal);
        log(`Read ${text ? 'the full text' : 'the abstract'} of "${r.title}"`);
        if (!text) return { ref, note: 'Full text is not openly available. This is the abstract only.', text: r.abstract || '(none)' };
        return { ref, offset, total_characters: text.length, next_offset: offset + 40000 < text.length ? offset + 40000 : null, text: text.slice(offset, offset + 40000) };
      }),
    tool('search_trials', 'Search ClinicalTrials.gov. Returns the total count and up to 20 trials.',
      z.object({ condition: z.string().optional(), intervention: z.string().optional(), term: z.string().optional() }),
      async (a) => {
        const { rows, total } = await trials({ ...a, max: 20 }, signal);
        log(`Searched ClinicalTrials.gov: ${total.toLocaleString('en-US')} trials`);
        return { total, trials: rows.map(({ nct_id, title, status, study_type, phase, enrollment, start_date, has_results }) => ({ nct_id, title, status, study_type, phase, enrollment, start_date, has_results })) };
      }),
  ];
}

export function dataTools({ store, project, agent, signal }) {
  const saved = (f, buffer, extra) => {
    store.log(project, agent, `Saved dataset ${f.id}: ${f.name} (${Math.max(1, Math.round(f.bytes / 1024)).toLocaleString('en-US')} KB)`);
    return { file_id: f.id, name: f.name, bytes: f.bytes, ...extra, first_lines: isText(f.name) ? buffer.subarray(0, 1500).toString('utf8') : '(binary file)' };
  };
  return [
    tool('download_dataset',
      `Download one data file (CSV, XPT, XLSX, JSON, ZIP) from a public repository and save it to the project. Must be a direct file link on an approved host: ${[...DATA_HOSTS, ...config.extraDataHosts].join(', ')}.`,
      z.object({ url: z.string().url(), description: z.string().describe('What it is, who publishes it, and its version or years covered') }),
      async ({ url, description }) => {
        const buffer = await downloadDataset(url, signal);
        const name = decodeURIComponent(new URL(url).pathname.split('/').filter(Boolean).pop() || 'dataset');
        return saved(store.addFile(project, { name, buffer, origin: 'public', source: url, description }), buffer);
      }),
    tool('build_trials_dataset', 'Export ClinicalTrials.gov registrations matching a search to a CSV, one row per trial with design, dates, enrollment, sponsor and results-posting fields.',
      z.object({ condition: z.string().optional(), intervention: z.string().optional(), term: z.string().optional(), max: z.number().int().min(1).max(10000).default(5000) }),
      async (a) => {
        const { rows, total } = await trials(a, signal);
        if (!rows.length) throw new Error('No trials matched.');
        const buffer = Buffer.from(toCsv(rows));
        const query = [a.condition && `condition: ${a.condition}`, a.intervention && `intervention: ${a.intervention}`, a.term && `term: ${a.term}`].filter(Boolean).join('; ');
        return saved(store.addFile(project, { name: 'clinicaltrials.csv', buffer, origin: 'public', source: `ClinicalTrials.gov API v2 (${query})`, description: `${rows.length} of ${total} matching registrations, retrieved ${now().slice(0, 10)}` }), buffer, { rows: rows.length, total_matching: total });
      }),
    tool('build_literature_dataset', 'Export Europe PMC records matching a query to a CSV, one row per article with abstract, MeSH terms, publication types and citation counts. For bibliometric or evidence-mapping studies.',
      z.object({ query: z.string().min(2), max: z.number().int().min(1).max(5000).default(1000) }),
      async (a) => {
        const { rows, total } = await literatureRows(a, signal);
        if (!rows.length) throw new Error('No articles matched.');
        const buffer = Buffer.from(toCsv(rows));
        return saved(store.addFile(project, { name: 'literature.csv', buffer, origin: 'public', source: `Europe PMC (${a.query})`, description: `${rows.length} of ${total} matching records, retrieved ${now().slice(0, 10)}` }), buffer, { rows: rows.length, total_matching: total });
      }),
  ];
}
const isText = (n) => /\.(csv|tsv|txt|json|xml|md)$/i.test(n);

export function journalTools({ store, project, agent, signal }) {
  return [tool('lookup_journal', 'Look a journal up in OpenAlex to confirm it exists and see its publisher, open-access status, DOAJ listing and citation rate.',
    z.object({ name: z.string().min(2) }),
    async ({ name }) => {
      const u = new URL('https://api.openalex.org/sources');
      u.searchParams.set('search', name);
      u.searchParams.set('per-page', '5');
      if (config.openAlexKey) u.searchParams.set('api_key', config.openAlexKey);
      const d = await get(u.href, { signal });
      store.log(project, agent, `Checked the journal record for ${name}`);
      return (d?.results || []).map((s) => ({
        name: s.display_name, issn: s.issn_l, publisher: s.host_organization_name, open_access: s.is_oa, in_doaj: s.is_in_doaj,
        two_year_mean_citedness: s.summary_stats?.['2yr_mean_citedness'], works: s.works_count, homepage: s.homepage_url,
        suspected_hijacked: s.is_suspected_hijacked,
      }));
    })];
}

// ---------- privacy screen for uploads ----------

const ID_HEADERS = /^(patient_?|subject_?|first_?|last_?|full_?|middle_?)?(name|surname)$|^(mrn|medical_?record(_?(no|num|number))?|ssn|social_?security.*|nhs_?(no|number)|dob|date_?of_?birth|birth_?date|e_?mail.*|phone.*|telephone|mobile|(home_?|street_?)?address|zip(_?code)?|postcode|postal_?code|insurance_?(id|no|number)|ip_?address)$/i;
export function screenForIdentifiers(name, buffer) {
  if (!isText(name)) return { checked: false, found: [] };
  const text = buffer.subarray(0, 400_000).toString('utf8').replace(/^\uFEFF/, '');
  const header = text.split(/\r?\n/, 1)[0].split(/[,\t;|]/).map((h) => h.trim().replace(/^"|"$/g, ''));
  const found = header.filter((h) => ID_HEADERS.test(h.replace(/[\s\-.]+/g, '_'))).map((h) => `column "${h}"`);
  if (/\b[\w.+-]+@[\w-]+\.[a-z]{2,}\b/i.test(text)) found.push('email addresses');
  if (/\b\d{3}-\d{2}-\d{4}\b/.test(text)) found.push('numbers shaped like US Social Security numbers');
  return { checked: true, found: [...new Set(found)] };
}
