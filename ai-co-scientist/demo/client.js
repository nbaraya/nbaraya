// Stand-in for the Claude API, used by demo mode and the tests. It follows a script for one sample
// study, but everything around it is real: the tool loop, the literature lookups, the checks and the
// exports. The study's numbers come from coverage.py and replicate.py, whose real output is saved here.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { AGENTS } from '../src/agents.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const read = (f) => fs.readFileSync(path.join(here, f), 'utf8');
const DOI = {
  brown: '10.1214/ss/1009213286', agresti: '10.1080/00031305.1998.10480550', stard: '10.1136/bmj.h5527',
  wilson: '10.1080/01621459.1927.10502953', clopper: '10.1093/biomet/26.4.404',
};
const usage = { input_tokens: 0, output_tokens: 0 };
let n = 0;
const use = (name, input) => ({ type: 'tool_use', id: `demo_${++n}`, name, input });

export class DemoClient {
  constructor({ delay = 900 } = {}) {
    this.delay = delay;
    this.requests = [];
    this.beta = { messages: { stream: (params, opts) => ({ finalMessage: () => this.answer(params, opts?.signal) }) } };
    this.files = {
      upload: async () => ({ id: 'file_demo_upload' }),
      retrieveMetadata: async () => ({ filename: 'coverage.png' }),
      download: async () => new Response(new Uint8Array(fs.readFileSync(path.join(here, 'coverage.png')))),
    };
  }

  async answer(params, signal) {
    this.requests.push(params);
    await new Promise((r, x) => {
      const t = setTimeout(r, this.delay);
      signal?.addEventListener('abort', () => { clearTimeout(t); x(new Error('aborted')); }, { once: true });
    });
    const agent = Object.keys(AGENTS).find((k) => AGENTS[k].system === params.system);
    const turn = params.messages.filter((m) => m.role === 'assistant').length;
    const text = params.messages.map((m) => (typeof m.content === 'string' ? m.content : JSON.stringify(m.content))).join('\n');
    const content = script[agent](turn, text, params);
    return { content, usage, model: 'demo', stop_reason: content.some((b) => b.type === 'tool_use') ? 'tool_use' : 'end_turn', container: null };
  }
}

/** Finds the library ref a DOI got, from the text the agent was given. */
function finder(text) {
  const titles = {
    brown: /(R\d+): [^\n]*Interval Estimation for a Binomial Proportion/i, agresti: /(R\d+): [^\n]*Approximate is Better/i,
    stard: /(R\d+): [^\n]*STARD 2015/i, wilson: /(R\d+): [^\n]*Probable Inference/i, clopper: /(R\d+): [^\n]*confidence or fiducial limits/i,
  };
  const ref = (k) => text.match(titles[k])?.[1];
  return { ref, cite: (...ks) => { const rs = ks.map(ref).filter(Boolean); return rs.length ? ` [${rs.map((r) => `@${r}`).join(',')}]` : ''; } };
}

const ran = (code, out, files = []) => {
  const id = `demo_${++n}`;
  return [
    { type: 'server_tool_use', id, name: 'bash_code_execution', input: { command: code } },
    { type: 'bash_code_execution_tool_result', tool_use_id: id, content: { type: 'bash_code_execution_result', stdout: out, stderr: '', return_code: 0, content: files.map((file_id) => ({ type: 'bash_code_execution_output', file_id })) } },
  ];
};

const script = {
  scout: (turn) => (turn === 0
    ? [use('search_papers', { query: 'sensitivity confidence interval small sample diagnostic accuracy artificial intelligence', database: 'europe_pmc', limit: 6 }), use('add_paper_by_doi', { doi: DOI.brown })]
    : [use('submit', IDEAS)]),
  critic: () => [use('submit', { reviews: [
    { index: 0, novelty: 2, feasibility: 5, impact: 4, strongest_objection: 'Statisticians have known this about the Wald interval for decades; the contribution is showing its size in the range AI studies report.', already_done_by: [] },
    { index: 1, novelty: 3, feasibility: 4, impact: 3, strongest_objection: 'Registry entries name the software inconsistently, so a keyword search will miss trials.', already_done_by: [] },
    { index: 2, novelty: 3, feasibility: 3, impact: 4, strongest_objection: 'Abstracts often omit the sample details, so most data would need full-text extraction.', already_done_by: [] },
    { index: 3, novelty: 4, feasibility: 1, impact: 4, strongest_objection: 'It needs ethics approval, readers and a funded site before any result exists.', already_done_by: [] },
  ] })],
  lead: () => [use('submit', { reply: 'I am running from a script in demo mode, so I cannot act on that. Choose an idea or approve the plan to see the rest of the sample study. With a Claude API key, I would answer you here and pass changes to the team.', action: 'none', idea_index: null, instructions: '' })],
  planner: () => [use('submit', PLAN)],
  literature: (turn, text) => {
    if (turn === 0) return [DOI.brown, DOI.agresti, DOI.stard, DOI.wilson, DOI.clopper].map((doi) => use('add_paper_by_doi', { doi }));
    const got = (doi) => refFor(text, doi);
    const findings = [
      ['brown', 'Shows that the Wald interval has erratic, often poor coverage even for fairly large samples, and recommends the Wilson or Jeffreys interval for small ones.'],
      ['agresti', 'Finds that approximate score intervals usually cover closer to the nominal level than the exact interval, which is conservative.'],
      ['stard', 'Lists 30 essential reporting items for diagnostic accuracy studies, including estimates of accuracy with their precision.'],
    ].map(([k, finding]) => ({ ref: got(DOI[k]), finding, read: 'abstract' })).filter((f) => f.ref);
    return [use('submit', { summary: `The Wald interval is known to cover poorly for proportions near 0 or 1.${findings[0] ? ` [@${findings[0].ref}]` : ''}`, findings, gaps: ['How large the shortfall is across the sensitivities and case counts typical of small AI diagnostic studies'] })];
  },
  data: () => [use('submit', { ready: false, summary: 'Demo mode has no data step.', files: [], missing: ['Nothing'] })],
  analysis: (turn) => (turn === 0 ? ran(read('coverage.py'), read('coverage.out'), ['file_demo_figure']).concat(use('submit', ANALYSIS)) : [use('submit', ANALYSIS)]),
  replication: () => ran(read('replicate.py'), read('replicate.out')).concat(use('submit', REPLICATION)),
  writing: (_turn, text) => [use('submit', manuscript(finder(text), /\nReview:\n/.test(text)))],
  review: (_turn, text) => {
    const f = finder(text);
    const claims = [
      ['brown', 'Coverage of the Wald interval is erratic and often poor', 'The abstract states this directly.'],
      ['agresti', 'The exact interval is conservative', 'This is the paper\'s central argument.'],
      ['stard', 'STARD asks for accuracy estimates with their precision', 'The checklist includes this item.'],
      ['wilson', 'Source of the Wilson score interval', 'Original description of the method.'],
      ['clopper', 'Source of the exact interval', 'Original description of the method.'],
    ].filter(([k]) => f.ref(k)).map(([k, claim, reason]) => ({ ref: f.ref(k), claim, verdict: 'supported', reason }));
    const revised = /known since at least/.test(text);
    return [use('submit', {
      assessment: 'Sound and clearly bounded. The phenomenon is not new, so the value lies in the practical figures for small studies with high sensitivity.',
      recommendation: revised ? 'minor_revision' : 'major_revision',
      issues: revised
        ? [{ severity: 'minor', section: 'Discussion', problem: 'The paper does not show how often published AI studies use the Wald interval.', fix: 'Add a survey of recent studies, or keep this as a stated limitation.', needs: 'analysis' }]
        : [{ severity: 'major', section: 'Introduction', problem: 'The draft does not say that the weakness of the Wald interval is well established.', fix: 'State what was known and what this paper adds.', needs: 'text' }],
      claims, missing_guideline_items: [],
    })];
  },
  journals: (turn) => (turn === 0 ? ['Diagnostic and Prognostic Research', 'BMC Medical Research Methodology'].map((name) => use('lookup_journal', { name })) : [use('submit', JOURNALS)]),
};

function refFor(text, doi) {
  // Tool results are JSON inside JSON: match each result to the call that asked for this DOI.
  const id = text.match(new RegExp(`"id":"(demo_\\d+)","name":"add_paper_by_doi","input":\\{"doi":"${doi.replace(/[.()]/g, '\\$&')}"`))?.[1];
  return id && text.match(new RegExp(`"tool_use_id":"${id}","content":"\\{\\\\"ref\\\\":\\\\"(R\\d+)`))?.[1];
}

const IDEAS = {
  message: 'This is demo mode, so these are fixed sample ideas and do not depend on what you typed. They all concern how AI diagnostic tools are evaluated.',
  ideas: [
    { title: 'Can you trust the confidence intervals in small AI diagnostic studies?', question: 'How far does the real coverage of standard 95% confidence intervals for sensitivity fall below 95% when a study has few diseased patients and the tool performs well?', gap: 'The weakness of the common Wald interval is well known in statistics, but its size is rarely shown for the range where AI studies sit: few cases and sensitivity above 0.80.', approach: 'Exact calculation of coverage for three interval methods across realistic case counts. No patient data needed.', mode: 'simulation', data_source: 'None: calculated from the binomial distribution', key_refs: [] },
    { title: 'Are trials of AI diagnostic tools reporting their results?', question: 'What share of completed trials of AI diagnostic tools on ClinicalTrials.gov posted results within 12 months, and does it differ by sponsor?', gap: 'Results reporting has been studied for drugs far more than for software.', approach: 'Cross-sectional analysis of registry records with a time-to-reporting model.', mode: 'public_data', data_source: 'ClinicalTrials.gov', key_refs: [] },
    { title: 'How many diseased patients do AI accuracy studies include?', question: 'What is the median number of diseased patients in the test sets of recent AI diagnostic accuracy studies, and which interval method do they report?', gap: 'Total sample size is usually reported and discussed; the number of cases, which limits precision for sensitivity, is not.', approach: 'Systematic review with structured extraction from open-access papers.', mode: 'evidence_synthesis', data_source: 'Europe PMC open-access articles', key_refs: [] },
    { title: 'Does showing uncertainty change how clinicians use AI output?', question: 'Do clinicians override a wrong AI result more often when it is shown with a confidence interval?', gap: 'Displays of model uncertainty are often recommended with little evidence from clinicians.', approach: 'Randomised crossover reader study.', mode: 'protocol', data_source: 'New recruitment', key_refs: [] },
  ],
};

const PLAN = {
  title: 'Coverage of 95% confidence intervals for sensitivity in small diagnostic accuracy studies of high-performing tools',
  question: IDEAS.ideas[0].question,
  hypothesis: 'At 50 diseased patients, the Wald interval covers the true sensitivity less than 90% of the time on average, while the Wilson interval stays within one percentage point of 95%.',
  mode: 'simulation',
  design: 'Exact numerical study. For each case count and true sensitivity, every possible number of detected cases is enumerated and weighted by its binomial probability, so there is no simulation error. The unit is a combination of interval method, case count and true sensitivity.',
  reporting_guideline: 'ADEMP structure for simulation studies',
  primary_outcome: 'Mean coverage of the 95% Wald interval at 50 diseased patients, over true sensitivity 0.80 to 0.99',
  secondary_outcomes: ['Mean and minimum coverage of the Wald, Wilson and Clopper-Pearson intervals at 20, 30, 50, 100, 200 and 500 cases', 'Probability that a study detects every case when true sensitivity is 0.95', 'Smallest case count from which Wald coverage at sensitivity 0.95 stays at or above 93%'],
  literature_questions: ['What is known about the coverage of confidence intervals for a proportion, and what do reporting guidelines ask of diagnostic accuracy studies?'],
  data_needed: [{ name: 'Binomial probabilities', source: 'Calculated', how: 'generate', notes: '191 sensitivities from 0.80 to 0.99 in steps of 0.001, and six case counts' }],
  analysis_steps: ['Compute limits for the Wald, Wilson score and Clopper-Pearson intervals for every possible count of detected cases.', 'Sum the binomial probability of the counts whose interval contains the true sensitivity.', 'Average and take the minimum over the 191 sensitivities at each case count.', 'Compute the probability of detecting every case at sensitivity 0.95.', 'Scan case counts from 10 to 1000 for the last one with Wald coverage below 93% at sensitivity 0.95.', 'Plot coverage against sensitivity at 30, 50 and 200 cases.'],
  agents: [
    { key: 'literature', task: 'Find the main papers on interval coverage and the reporting guidance for diagnostic accuracy.' },
    { key: 'data', task: 'Confirm that no outside data are needed.' },
    { key: 'analysis', task: 'Calculate coverage for the three methods and draw the figure.' },
    { key: 'replication', task: 'Recompute the main values with separate code that finds the limits a different way.' },
    { key: 'writing', task: 'Write the paper from the verified results.' },
    { key: 'review', task: 'Check each citation and review the draft before and after revision.' },
    { key: 'journals', task: 'Suggest methods journals and draft a cover letter.' },
  ],
  limitations: ['Assumes independent patients and a fixed threshold.', 'Does not measure how often published studies use each method.'],
  ethics: 'No human participants or patient data, so ethics review is unlikely to be needed. Confirm this with your institution.',
  needs_from_scientist: [],
};

const v = (key, label, value, display) => ({ key, label, value, display });
const pct = (key, label, value) => v(key, label, value, `${value.toFixed(1)}%`);
const ANALYSIS = {
  summary: 'The Wald interval falls well short of 95% when cases are few and sensitivity is high. Wilson and Clopper-Pearson do not.',
  findings: [
    { id: 'F1', kind: 'primary', statement: 'At 50 cases the Wald interval covers the truth far less often than 95%.', definition: 'Percent coverage at n=50 for true sensitivity 0.800 to 0.990 in steps of 0.001 (191 values); mean and minimum over the grid, one decimal.', values: [pct('wald_mean', 'Mean Wald coverage, n=50', 87.6), pct('wald_min', 'Minimum Wald coverage, n=50', 39.5)] },
    { id: 'F2', kind: 'secondary', statement: 'The Wilson and Clopper-Pearson intervals average at or above 95% at 50 cases.', definition: 'As F1, for the Wilson score interval (no continuity correction) and the Clopper-Pearson interval.', values: [pct('wilson_mean', 'Mean Wilson coverage, n=50', 95.4), pct('wilson_min', 'Minimum Wilson coverage, n=50', 89.5), pct('exact_mean', 'Mean Clopper-Pearson coverage, n=50', 97.5), pct('exact_min', 'Minimum Clopper-Pearson coverage, n=50', 95.3)] },
    { id: 'F3', kind: 'secondary', statement: 'A small study often detects every case even when true sensitivity is 0.95, and the Wald interval then has zero width.', definition: 'Percent probability 0.95^n for n=30 and n=50, one decimal.', values: [pct('all_30', 'Probability of detecting all 30 cases', 21.5), pct('all_50', 'Probability of detecting all 50 cases', 7.7)] },
    { id: 'F4', kind: 'secondary', statement: 'At sensitivity 0.95, hundreds of cases are needed before Wald coverage is dependable.', definition: 'One more than the largest n in 10..1000 whose Wald coverage at sensitivity 0.95 is below 93%.', values: [v('n_needed', 'Cases needed', 526, '526')] },
  ],
  tables: [{ id: 'Table1', caption: 'Coverage (%) of nominal 95% confidence intervals for sensitivity: mean (minimum) over true sensitivity 0.80 to 0.99', columns: ['Diseased patients', 'Wald', 'Wilson', 'Clopper-Pearson'], rows: read('coverage.out').split('\n').filter((l) => /^\d+ \|/.test(l)).map((l) => [l.split(' ')[0], ...[...l.matchAll(/mean ([\d.]+) min ([\d.]+)/g)].map((m) => `${m[1]} (${m[2]})`)]) }],
  figures: [{ id: 'Figure1', filename: 'coverage.png', caption: 'Actual coverage of three nominal 95% confidence intervals by true sensitivity, for 30, 50 and 200 diseased patients. The dotted line marks 95%.' }],
  deviations: [], assumptions_checked: ['Binomial probabilities sum to 1 at every setting'],
};
const REPLICATION = {
  values: [['F1', 'wald_mean', 87.6], ['F1', 'wald_min', 39.5], ['F2', 'wilson_mean', 95.4], ['F2', 'wilson_min', 89.5], ['F2', 'exact_mean', 97.5], ['F2', 'exact_min', 95.3], ['F3', 'all_30', 21.5], ['F3', 'all_50', 7.7], ['F4', 'n_needed', 526]].map(([finding, key, value]) => ({ finding, key, value, note: '' })),
  concerns: [],
};

const manuscript = ({ cite }, revised) => ({
  title: 'Coverage of 95% confidence intervals for sensitivity in small diagnostic accuracy studies: an exact numerical study',
  keywords: ['diagnostic accuracy', 'confidence interval', 'sensitivity', 'artificial intelligence', 'sample size'],
  sections: [
    { heading: 'Abstract', body: `**Background.** Studies of diagnostic artificial intelligence (AI) tools can include few diseased patients and report high sensitivity. Under those conditions the common Wald confidence interval may mislead.\n\n**Methods.** We calculated the exact coverage of nominal 95% Wald, Wilson and Clopper-Pearson intervals for true sensitivity from 0.80 to 0.99 with 20 to 500 diseased patients. The primary outcome was mean coverage of the Wald interval at 50 diseased patients.\n\n**Results.** At 50 diseased patients, mean coverage was {{F1.wald_mean}} for the Wald interval, {{F2.wilson_mean}} for the Wilson interval and {{F2.exact_mean}} for the Clopper-Pearson interval. The lowest Wald coverage was {{F1.wald_min}}. With a true sensitivity of 0.95, Wald coverage stayed at or above 93% only from {{F4.n_needed}} diseased patients.\n\n**Conclusions.** Wald intervals overstate certainty in small studies of high-performing tests. Wilson or Clopper-Pearson intervals are better choices.` },
    { heading: 'Introduction', body: `Sensitivity is estimated only from patients who have the disease. A study of a thousand people may therefore rest its sensitivity on a few dozen, and the confidence interval has to convey how little that is. The STARD 2015 guideline asks authors to report accuracy estimates with their precision${cite('stard')}. It is less often asked whether the interval itself is accurate.\n\nA 95% confidence interval should contain the true value in 95% of repeated studies. The Wald interval, taught in most introductory courses, does not reliably do so for proportions.${revised ? ` This has been known since at least 2001, when a detailed review showed that its coverage is erratic and often poor, even in fairly large samples${cite('brown')}. We do not claim that finding as new. We add figures for the setting of small studies of high-performing diagnostic tools, where the error is largest.` : ` Its coverage can be erratic and poor${cite('brown')}.`}\n\nWe asked how far the coverage of three standard intervals departs from 95% when diseased patients are few and sensitivity is between 0.80 and 0.99.` },
    { heading: 'Methods', body: `### Design\nThis was an exact numerical study, reported by aims, data-generating mechanism, estimands, methods and performance measures. The plan was fixed before the calculations were run.\n\n### Data-generating mechanism\nWe assumed that each diseased patient is detected independently with the same probability, the true sensitivity. The number detected then follows a binomial distribution. We studied 191 sensitivities (0.80 to 0.99 in steps of 0.001) and 20, 30, 50, 100, 200 and 500 diseased patients.\n\n### Interval methods\nWe compared the Wald interval, the Wilson score interval${cite('wilson')} and the Clopper-Pearson exact interval${cite('clopper')}, each at the 95% level and without continuity correction.\n\n### Performance measures\nCoverage was the total probability of all counts whose interval contained the true sensitivity. Because every possible count was enumerated, the results have no simulation error. The primary outcome was mean coverage of the Wald interval at 50 diseased patients over the 191 sensitivities. We also report minimum coverage, the probability of detecting every case when sensitivity is 0.95, and the number of cases from which Wald coverage at that sensitivity stays at or above 93%, scanning up to 1000 cases.\n\n### Verification\nThe values quoted in the text were recomputed with separate code that found interval limits by inverting the corresponding tests.` },
    { heading: 'Results', body: `At 50 diseased patients, the Wald interval covered the true sensitivity {{F1.wald_mean}} of the time on average, and {{F1.wald_min}} at worst (Table 1). The Wilson interval averaged {{F2.wilson_mean}}, with a minimum of {{F2.wilson_min}}. The Clopper-Pearson interval averaged {{F2.exact_mean}} and never fell below {{F2.exact_min}}.\n\n[[Table1]]\n\nWald coverage dropped most sharply as sensitivity approached 1 (Figure 1). It also moved up and down as sensitivity changed, so a slightly larger study was not always better covered.\n\n[[Figure1]]\n\nIf true sensitivity is 0.95, a study with 30 diseased patients detects all of them with probability {{F3.all_30}}, and a study with 50 does so with probability {{F3.all_50}}. In those studies the Wald interval runs from 100% to 100% and conveys no uncertainty at all. At the same sensitivity, Wald coverage stayed at or above 93% only from {{F4.n_needed}} diseased patients.` },
    { heading: 'Discussion', body: `When a test performs well and few diseased patients are studied, a nominal 95% Wald interval for sensitivity can be far from a 95% interval. The Wilson interval stayed close to the nominal level on average. The Clopper-Pearson interval was conservative, as others have described${cite('agresti')}, which means it is wider than it needs to be but does not overstate certainty.\n\nThe practical message is simple. Authors can report Wilson or Clopper-Pearson intervals, which standard software provides, and name the method they used. Reviewers can be wary of a sensitivity of 100% with an interval of zero width.\n\n### Limitations\nWe assumed independent patients and a fixed threshold. Several images per patient, or a threshold chosen on the test data, would make all three intervals too narrow. We considered one proportion only, not paired comparisons or areas under the curve. We did not measure how often published AI studies use the Wald interval, so we cannot say how many are affected. Averaging over sensitivities treats all values from 0.80 to 0.99 as equally relevant, which is a simplification.` },
    { heading: 'Funding and conflicts of interest', body: '[AUTHORS: state funding and any conflicts of interest]' },
  ],
});

const JOURNALS = {
  journals: [
    { name: 'Diagnostic and Prognostic Research', publisher: 'BioMed Central', fit: 'Publishes methods for studies of diagnostic tests, which is exactly this paper\'s audience.', risk: 'Editors may find the statistical point already well known.', article_type: 'Methodology', limits: 'Not found', cost: 'Not found', ai_policy: 'Not found', url: 'https://diagnprognres.biomedcentral.com/' },
    { name: 'BMC Medical Research Methodology', publisher: 'BioMed Central', fit: 'Broad scope in applied health research methods, including numerical studies of estimators.', risk: 'A wider field of submissions, so the practical message must be clear early.', article_type: 'Research article', limits: 'Not found', cost: 'Not found', ai_policy: 'Not found', url: 'https://bmcmedresmethodol.biomedcentral.com/' },
  ],
  cover_letter: 'Dear Editor,\n\nPlease consider our manuscript, "Coverage of 95% confidence intervals for sensitivity in small diagnostic accuracy studies: an exact numerical study".\n\nStudies of diagnostic AI tools can rest their sensitivity on a few dozen diseased patients. We calculated how well three standard confidence intervals perform in that setting. The common Wald interval falls well short of its stated 95%, and it has zero width whenever every case is detected. The Wilson and Clopper-Pearson intervals avoid the problem and are available in standard software.\n\nThe weakness of the Wald interval is not a new discovery, and the paper says so. Its contribution is a set of concrete figures that authors and reviewers of small diagnostic studies can apply directly.\n\n[Confirm that the work is original, not under review elsewhere, and approved by all authors.]\n[State conflicts of interest and use of AI tools as the journal requires.]\n\nSincerely,\n[Corresponding author]',
};
