// Moves a project through its phases: ideas, plan, run, manuscript. Agents do the work; the order,
// the approval gates and the checks are ordinary code, so no agent can skip one.
import fs from 'node:fs';
import crypto from 'node:crypto';
import { toFile } from '@anthropic-ai/sdk';
import { config } from './config.js';
import { AGENTS } from './agents.js';
import { runAgent, SERVER_TOOLS, Stopped, BudgetExceeded } from './llm.js';
import { literatureTools, dataTools, journalTools } from './sources.js';
import * as S from './schemas.js';
import { analysisProblems, manuscriptProblems, auditManuscript, isPrinted, numbersIn, renderManuscript, compareReplication } from './audit.js';
import { now } from './store.js';

/** Thrown when the run needs something from the scientist before it can go on. */
class NeedsInput extends Error {}

export const STAGES = [
  ['literature', 'Read the literature'], ['data', 'Get the data'], ['analysis', 'Run the analysis'],
  ['replication', 'Repeat it blind'], ['writing', 'Write the draft'], ['review', 'Review and revise'], ['journals', 'Choose journals'],
];
const usesData = (plan) => plan.mode !== 'protocol';
export const stagesFor = (plan) => STAGES.filter(([k]) => usesData(plan) || !['data', 'analysis', 'replication'].includes(k));

const j = (x) => JSON.stringify(x, null, 1);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

export class Pipeline {
  constructor(store, client) {
    this.store = store;
    this.client = client;
    this.jobs = new Map();
  }

  // ---------- job control ----------

  /** Starts one background job per project. `job` is saved so a failed or interrupted job can be retried. */
  start(p, job) {
    if (this.jobs.has(p.id)) throw Object.assign(new Error('The team is already working on this project.'), { status: 409 });
    const abort = new AbortController();
    const work = {
      explore: () => this.explore(p, abort.signal, job.instructions),
      chat: () => this.chat(p, abort.signal, job.text),
      draft_plan: () => this.draftPlan(p, abort.signal, job),
      revise_plan: () => this.revisePlan(p, abort.signal, job.instructions),
      run: () => this.run(p, abort.signal),
      revise_manuscript: () => this.reviseManuscript(p, abort.signal, job.instructions),
    }[job.type];
    p.lastJob = job;
    p.error = null;
    this.busy(p, 'Starting');
    const done = (async () => {
      try {
        await work();
      } catch (err) {
        for (const s of Object.values(p.stages)) if (s.status === 'running') s.status = 'pending';
        const kind = err instanceof Stopped ? 'stopped' : err instanceof BudgetExceeded ? 'budget' : err instanceof NeedsInput ? 'needs_input' : 'failed';
        if (kind === 'failed') console.error(`[${p.id}]`, err);
        p.error = { kind, message: friendly(err), retry: p.lastJob };
        this.store.log(p, 'Platform', p.error.message);
      } finally {
        this.jobs.delete(p.id);
        p.busy = null;
        this.store.save(p);
      }
    })();
    this.jobs.set(p.id, { abort, done });
    return done;
  }

  stop(p) { this.jobs.get(p.id)?.abort.abort(); }
  busy(p, label) { p.busy = { label, since: now() }; this.store.save(p); }
  say(p, role, text) { p.messages.push({ role, text, at: now() }); this.store.save(p); }

  agent(p, key, signal, o) {
    const a = AGENTS[key];
    const ctx = { store: this.store, project: p, agent: o.label || a.name, signal };
    return runAgent({ client: this.client, ...ctx, system: a.system, ...o, tools: (o.toolsets || []).flatMap((t) => t(ctx)) });
  }

  // ---------- ideas ----------

  async explore(p, signal, instructions) {
    this.busy(p, 'Searching the literature for open questions');
    const ideas = await this.agent(p, 'scout', signal, {
      effort: 'medium', schema: S.Ideas, toolsets: [literatureTools],
      input: `The scientist wrote:\n<topic>\n${p.question}\n</topic>\n${filesNote(p)}`
        + (p.ideas.length ? `\nIdeas already shown:\n${j(p.ideas.map((i) => i.title))}\n` : '')
        + (instructions ? `\nWhat they want now:\n${instructions}\n` : '')
        + `\nToday is ${now().slice(0, 10)}. Search, then submit 4 to 6 ideas.`,
      check: (r) => badRefs(p, r.ideas.flatMap((i) => i.key_refs)),
    });
    this.busy(p, 'Checking each idea for novelty and feasibility');
    const { result } = await this.agent(p, 'critic', signal, {
      effort: 'medium', schema: S.IdeaReviews, toolsets: [literatureTools],
      input: `Topic: ${p.question}\n${filesNote(p)}\nReview every idea. Indexes start at 0.\n${j(ideas.result.ideas.map((x, index) => ({ index, ...x })))}`,
      check: (r) => (ideas.result.ideas.every((_, i) => r.reviews.some((v) => v.index === i)) ? [] : ['Review every idea, one entry per index.']),
    });
    p.ideas = ideas.result.ideas
      .map((x, i) => ({ ...x, review: result.reviews.find((r) => r.index === i) || null }))
      .sort((a, b) => total(b) - total(a));
    p.phase = 'ideas';
    p.selectedIdea = null;
    this.say(p, 'assistant', `${ideas.result.message}\n\nThe ideas are ranked by novelty, feasibility and impact. Pick one, or tell me what you would change.`);
  }

  async chat(p, signal, text) {
    this.busy(p, 'Thinking');
    const { result } = await this.agent(p, 'lead', signal, {
      effort: 'low', schema: S.Reply, toolsets: [literatureTools],
      input: `<project_state>\n${this.describe(p)}\n</project_state>\n\n<conversation>\n${p.messages.slice(-24).map((m) => `${m.role === 'user' ? 'Scientist' : 'You'}: ${m.text}`).join('\n\n')}\n</conversation>\n\nAnswer the scientist's last message.`,
      check: (r) => actionProblems(r, p),
    });
    this.say(p, 'assistant', result.reply);
    // From here a retry should repeat the work, not the conversation.
    const next = {
      new_ideas: { type: 'explore', instructions: result.instructions },
      draft_plan: { type: 'draft_plan', idea: result.idea_index, instructions: result.instructions },
      revise_plan: { type: 'revise_plan', instructions: result.instructions },
      revise_manuscript: { type: 'revise_manuscript', instructions: result.instructions },
    }[result.action];
    if (!next || actionProblems(result, p).length) return;
    p.lastJob = next;
    if (next.type === 'explore') await this.explore(p, signal, next.instructions);
    if (next.type === 'draft_plan') await this.draftPlan(p, signal, next);
    if (next.type === 'revise_plan') await this.revisePlan(p, signal, next.instructions);
    if (next.type === 'revise_manuscript') await this.reviseManuscript(p, signal, next.instructions);
  }

  describe(p) {
    const v = p.versions.at(-1);
    return [
      `Original topic: ${p.question}`, `Phase: ${p.phase}`, filesNote(p),
      p.ideas.length && `Ideas on screen (index order):\n${j(p.ideas)}`,
      p.plan && `Current plan (version ${p.plan.version}, ${p.plan.approvedAt ? 'approved' : 'waiting for approval'}):\n${j(p.plan)}`,
      p.error && `Last problem: ${p.error.message}`,
      v && `Latest manuscript (version ${v.number}):\n${j(renderManuscript(v.manuscript, p, p.stages.analysis?.output))}`,
      v && `Audit:\n${j(v.audit.checks)}`,
      v && `Open review points:\n${j(v.openIssues)}`,
      p.stages.journals?.output && `Journals suggested:\n${j(p.stages.journals.output.journals)}`,
    ].filter(Boolean).join('\n\n');
  }

  // ---------- plan ----------

  async draftPlan(p, signal, { idea, instructions }) {
    const chosen = Number.isInteger(idea) ? p.ideas[idea] : null;
    this.busy(p, 'Designing the study');
    const { result } = await this.agent(p, 'planner', signal, {
      effort: 'high', schema: S.Plan, toolsets: [literatureTools], serverTools: [SERVER_TOOLS.web],
      input: `The scientist started from: ${p.question}\n${filesNote(p)}\n`
        + (chosen ? `They chose this idea:\n${j(chosen)}\n` : 'They described the study themselves.\n')
        + (instructions ? `Their instructions:\n${instructions}\n` : '')
        + `\nLibrary so far:\n${library(p)}\n\nToday is ${now().slice(0, 10)}. Write the plan.`,
    });
    if (chosen) p.selectedIdea = idea;
    this.adoptPlan(p, result);
    this.say(p, 'assistant', `The plan is ready: "${result.title}". Read it through, tell me anything you want changed, and approve it when it is right. Nothing runs until you do.`);
  }

  async revisePlan(p, signal, instructions) {
    this.busy(p, 'Revising the plan');
    const { result } = await this.agent(p, 'planner', signal, {
      effort: 'high', schema: S.Plan, toolsets: [literatureTools], serverTools: [SERVER_TOOLS.web],
      input: `Current plan:\n${j(p.plan)}\n${filesNote(p)}\n\nWhat the scientist wants changed:\n${instructions}\n\n`
        + (p.stages.analysis?.output ? `Results already exist for this plan:\n${j(p.stages.analysis.output.findings.map((f) => f.statement))}\nMark new analyses as post hoc in analysis_steps. Keep the original primary outcome unless the scientist explicitly replaced it.\n\n` : '')
        + 'Change what was asked and leave the rest word for word. Submit the complete plan.',
    });
    this.adoptPlan(p, result);
    this.say(p, 'assistant', `I have updated the plan (version ${p.plan.version}). Approve it when you are happy with it.`);
  }

  adoptPlan(p, plan) {
    const amended = Boolean(p.plan?.amendedAfterResults || p.stages.analysis?.output);
    if (p.plan) p.planHistory.push(p.plan);
    p.plan = { ...plan, version: (p.plan?.version || 0) + 1, createdAt: now(), approvedAt: null, hash: null, amendedAfterResults: amended };
    p.title = plan.title;
    p.phase = 'plan';
    this.store.save(p);
  }

  approve(p) {
    if (!p.plan || p.phase !== 'plan') throw Object.assign(new Error('There is no plan waiting for approval.'), { status: 400 });
    if (this.jobs.has(p.id)) throw Object.assign(new Error('Wait for the current step to finish.'), { status: 409 });
    p.plan.approvedAt = now();
    // The fingerprint shows later that the plan being reported is the one that was approved.
    p.plan.hash = planHash(p.plan);
    const before = p.planHistory.findLast((x) => x.approvedAt);
    const keep = {
      literature: before && same(before.literature_questions, p.plan.literature_questions),
      data: before && same(before.data_needed, p.plan.data_needed) && before.mode === p.plan.mode,
    };
    const old = p.stages;
    p.stages = {};
    for (const [k] of stagesFor(p.plan)) p.stages[k] = keep[k] && old[k]?.status === 'done' ? old[k] : { status: 'pending' };
    p.phase = 'run';
    p.signoff = null;
    this.say(p, 'user', `Approved plan version ${p.plan.version}.`);
    return this.start(p, { type: 'run' });
  }

  /** Drops an unapproved change and goes back to the finished manuscript. */
  discardPlan(p) {
    if (!canDiscard(p)) throw Object.assign(new Error('There is no unapproved change to discard.'), { status: 400 });
    while (p.plan.version !== p.versions.at(-1).planVersion) p.plan = p.planHistory.pop();
    Object.assign(p, { phase: 'manuscript', title: p.plan.title, error: null });
    this.say(p, 'user', 'Discarded the plan change and kept the current manuscript.');
  }

  // ---------- run ----------

  async run(p, signal) {
    p.phase = 'run';
    for (const [key, label] of stagesFor(p.plan)) {
      const stage = (p.stages[key] ||= { status: 'pending' });
      if (stage.status === 'done') continue;
      if (signal.aborted) throw new Stopped('Stopped by you.');
      Object.assign(stage, { status: 'running', startedAt: now() });
      this.busy(p, label);
      Object.assign(stage, await this[`stage_${key}`](p, signal), { status: 'done', finishedAt: now() });
      this.store.save(p);
    }
    p.phase = 'manuscript';
    const v = p.versions.at(-1);
    const flagged = v.audit.checks.filter((c) => c.status !== 'pass').length;
    this.say(p, 'assistant', `The manuscript is ready, with ${p.stages.journals.output.journals[0].name} as my first choice of journal. `
      + (flagged ? `${flagged} of the ${v.audit.checks.length} integrity checks ${flagged === 1 ? 'needs' : 'need'} your attention, so start with the Checks tab. ` : 'All integrity checks passed. ')
      + 'Tell me what to change, and I will revise it.');
  }

  async stage_literature(p, signal) {
    const { literature_questions: qs } = p.plan;
    // Independent questions, so they run side by side. If one fails, the rest stop spending.
    const group = new AbortController();
    const both = AbortSignal.any([signal, group.signal]);
    const jobs = qs.map((q, i) => this.agent(p, 'literature', both, {
      label: qs.length > 1 ? `Literature ${i + 1}` : 'Literature', effort: 'medium', schema: S.Evidence, toolsets: [literatureTools],
      input: `Study: ${p.plan.title}\nMain question: ${p.plan.question}\n\nYour question: ${q}\n\nAlready in the library:\n${library(p)}`,
      check: (r) => [...badRefs(p, r.findings.map((f) => f.ref)), ...badRefs(p, r.summary.match(/R\d+(?=[\],;])/g) || [])],
    }).then((r) => ({ question: q, ...r.result })));
    try {
      return { output: await Promise.all(jobs) };
    } catch (err) {
      group.abort();
      await Promise.allSettled(jobs);
      throw err;
    }
  }

  async stage_data(p, signal) {
    if (p.plan.mode === 'simulation' && p.plan.data_needed.every((d) => d.how === 'generate')) {
      this.store.log(p, 'Data', 'Simulation study: no outside data needed.');
      return { output: { ready: true, summary: 'Simulation study; data are generated by the analysis code as the plan describes.', files: [], missing: [] } };
    }
    if (p.plan.mode === 'uploaded_data' && !p.files.some((f) => f.origin === 'upload')) {
      throw new NeedsInput(`This plan uses your own data. Upload it in the Data panel, then resume. Needed: ${p.plan.data_needed.map((d) => `${d.name} (${d.notes})`).join('; ')}`);
    }
    const { result } = await this.agent(p, 'data', signal, {
      effort: 'medium', schema: S.DataReport, toolsets: [literatureTools, dataTools], serverTools: [SERVER_TOOLS.web],
      input: `Approved plan:\n${j(p.plan)}\n\nFiles already in the project:\n${j(p.files.map((f) => ({ file_id: f.id, name: f.name, bytes: f.bytes, origin: f.origin, description: f.description, first_lines: peek(this.store.filePath(p, f)) })))}\n\nObtain whatever is still needed.`,
      check: (r) => [
        ...r.files.filter((f) => !p.files.some((x) => x.id === f.file_id)).map((f) => `${f.file_id} is not a saved file.`),
        ...(r.ready && !r.files.length ? ['ready is true but no files are listed.'] : []),
        ...(!r.ready && !r.missing.length ? ['Say what is missing and where to get it.'] : []),
      ],
    });
    if (!result.ready || !result.files.length) throw new NeedsInput(`${result.summary} Please upload: ${result.missing.join('; ') || 'the planned dataset'}. Then resume.`);
    return { output: result };
  }

  async uploads(p) {
    const wanted = new Set((p.stages.data?.output?.files || []).map((f) => f.file_id));
    const blocks = [];
    for (const f of p.files.filter((x) => wanted.has(x.id))) {
      const up = await this.client.files.upload({ file: await toFile(fs.createReadStream(this.store.filePath(p, f)), f.stored), expires_in_seconds: 7 * 86400 });
      blocks.push({ type: 'container_upload', file_id: up.id });
    }
    return blocks;
  }

  dataBrief(p) {
    const d = p.stages.data.output;
    return `${d.summary}\n${j(d.files.map((f) => { const x = p.files.find((y) => y.id === f.file_id); return { ...f, filename: x?.stored, source: x?.source, description: x?.description }; }))}`;
  }

  async stage_analysis(p, signal) {
    const r = await this.agent(p, 'analysis', signal, {
      effort: 'high', schema: S.Analysis, serverTools: [SERVER_TOOLS.code],
      input: [{ type: 'text', text: `Approved plan:\n${j(p.plan)}\n\nData:\n${this.dataBrief(p)}\n\nRun the analysis and submit the results.` }, ...await this.uploads(p)],
      check: (x, { stdout }) => analysisProblems(x, stdout),
    });
    const byName = new Map();
    for (const id of [...new Set(r.outputFiles)]) {
      const meta = await this.client.files.retrieveMetadata(id);
      if (!/\.png$/i.test(meta.filename)) continue;
      const res = await this.client.files.download(id);
      byName.set(meta.filename.split('/').pop(), Buffer.from(await res.arrayBuffer())); // a later version replaces an earlier one
    }
    const figures = r.result.figures.filter((f) => {
      if (byName.has(f.filename.split('/').pop())) return true;
      this.store.log(p, 'Platform', `${f.id} was described but never saved, so it is left out.`);
      return false;
    }).map((f) => ({ ...f, file_id: this.store.addFile(p, { name: f.filename, buffer: byName.get(f.filename.split('/').pop()), origin: 'figure', description: f.caption }).id }));
    return { output: { ...r.result, figures }, stdout: r.stdout, code: r.executions };
  }

  async stage_replication(p, signal) {
    const a = p.stages.analysis.output;
    const r = await this.agent(p, 'replication', signal, {
      effort: 'medium', schema: S.Replication, serverTools: [SERVER_TOOLS.code],
      input: [{ type: 'text', text: `Approved plan:\n${j(p.plan)}\n\nData:\n${this.dataBrief(p)}\n\nCompute these, using the same finding and key names:\n${j(a.findings.map((f) => ({ finding: f.id, definition: f.definition, values: f.values.map(({ key, label }) => ({ key, label })) })))}` }, ...await this.uploads(p)],
      check: (x, { stdout }) => {
        const printed = numbersIn(stdout).map((n) => n.value);
        return x.values.filter((v) => v.value !== null && !isPrinted({ value: v.value, decimals: Math.min((String(v.value).split('.')[1] || '').length, 12) }, printed))
          .slice(0, 10).map((v) => `${v.finding}.${v.key} = ${v.value} is not in your printed output.`);
      },
    });
    const rows = compareReplication(a, r.result);
    this.store.log(p, 'Replication', `Matched ${rows.filter((x) => x.status === 'agrees').length} of ${rows.length} values`);
    return { output: r.result, code: r.executions };
  }

  writerContext(p) {
    const a = p.stages.analysis;
    const rep = p.stages.replication?.output;
    return `Approved plan (version ${p.plan.version}${p.plan.amendedAfterResults ? '; amended after results were seen, which the Methods must disclose' : ''}):\n${j(p.plan)}\n\n`
      + `Evidence:\n${j(p.stages.literature.output)}\n\nLibrary:\n${library(p, true)}\n\n`
      + (a ? `Data:\n${this.dataBrief(p)}\n\nVerified results:\n${j(a.output)}\n\n` : 'This is a protocol. There are no results.\n\n')
      + (rep ? `Independent recomputation:\n${j({ differences: compareReplication(a.output, rep).filter((r) => r.status !== 'agrees'), concerns: rep.concerns })}\nDo not hide disagreements: where a value did not replicate, say so.\n` : '');
  }

  async write(p, signal, task) {
    const analysis = p.stages.analysis?.output;
    const { result } = await this.agent(p, 'writing', signal, {
      effort: 'medium', schema: S.Manuscript, input: `${this.writerContext(p)}\n${task}`,
      check: (m) => [
        ...(/^abstract/i.test(m.sections[0].heading) ? [] : ['The first section must be Abstract.']),
        ...manuscriptProblems(m, p, analysis),
      ],
    });
    return result;
  }

  async stage_writing(p, signal) {
    return { output: await this.write(p, signal, 'Write the full manuscript.') };
  }

  async review(p, signal, manuscript) {
    const { result } = await this.agent(p, 'review', signal, {
      effort: 'high', schema: S.Review, toolsets: [literatureTools],
      input: `Approved plan:\n${j(p.plan)}\n\nManuscript as readers will see it:\n${j(renderManuscript(manuscript, p, p.stages.analysis?.output))}\n\nIts source, showing which ref each citation is:\n${j(manuscript.sections)}\n\nLibrary:\n${library(p, true)}\n\n`
        + (p.stages.analysis ? `Analysis output:\n${j(p.stages.analysis.output)}` : 'This is a protocol paper.'),
    });
    return result;
  }

  async stage_review(p, signal) {
    const draft = p.stages.writing.output;
    const first = await this.review(p, signal, draft);
    this.store.log(p, 'Review', `First review: ${first.issues.length} points, ${first.claims.filter((c) => c.verdict !== 'supported').length} citations questioned`);
    this.busy(p, 'Revising after review');
    const revised = await this.write(p, signal, `Your draft:\n${j(draft)}\n\nReview:\n${j(first)}\n\nRevise. Fix every point that wording can fix, and correct or remove each citation judged not_supported or partly. Where a point needs new analysis or a decision by the scientist, state the limitation honestly instead. Submit the complete manuscript.`);
    this.busy(p, 'Checking the revision');
    const second = await this.review(p, signal, revised);
    await this.addVersion(p, signal, revised, second, 'First complete draft');
    return { output: { first, second } };
  }

  async addVersion(p, signal, manuscript, review, note) {
    this.busy(p, 'Running integrity checks');
    const a = p.stages.analysis;
    const audit = await auditManuscript({ manuscript, project: p, analysis: a?.output, stdout: a?.stdout || '', replication: p.stages.replication?.output, review, signal });
    p.versions.push({
      number: p.versions.length + 1, at: now(), note, manuscript, audit, planVersion: p.plan.version,
      openIssues: review.issues, recommendation: review.recommendation, assessment: review.assessment, missingItems: review.missing_guideline_items,
    });
    p.signoff = null; // a new text needs a new sign-off
    this.store.log(p, 'Platform', `Version ${p.versions.length}: ${audit.checks.filter((c) => c.status === 'pass').length} of ${audit.checks.length} checks passed`);
  }

  async stage_journals(p, signal) {
    const v = p.versions.at(-1);
    const { result } = await this.agent(p, 'journals', signal, {
      effort: 'medium', schema: S.Journals, toolsets: [journalTools], serverTools: [SERVER_TOOLS.web],
      input: `Study type: ${S.STUDY_MODES[p.plan.mode]}\nReviewer's view: ${v.assessment}\n\nManuscript:\n${j(renderManuscript(v.manuscript, p, p.stages.analysis?.output))}`,
    });
    return { output: result };
  }

  async reviseManuscript(p, signal, instructions) {
    this.busy(p, 'Revising the manuscript');
    const current = p.versions.at(-1);
    const revised = await this.write(p, signal, `Current manuscript:\n${j(current.manuscript)}\n\nOpen review points:\n${j(current.openIssues)}\n\nThe scientist asks:\n${instructions}\n\nDo what they ask, and leave the rest as it is. If a request would misstate the results, keep the text accurate. Submit the complete manuscript.`);
    this.busy(p, 'Checking the revision');
    const review = await this.review(p, signal, revised);
    await this.addVersion(p, signal, revised, review, instructions);
    const flagged = p.versions.at(-1).audit.checks.filter((c) => c.status !== 'pass').map((c) => c.name.toLowerCase());
    this.say(p, 'assistant', `Version ${p.versions.length} is ready.${flagged.length ? ` Still worth a look: ${flagged.join(', ')}.` : ' All integrity checks passed.'}`);
  }
}

// ---------- helpers ----------

export const canDiscard = (p) => Boolean(p.phase === 'plan' && !p.plan.approvedAt && p.versions.length
  && p.planHistory.some((x) => x.version === p.versions.at(-1).planVersion) && p.planHistory.findLast((x) => x.approvedAt)?.version === p.versions.at(-1).planVersion);

export function planHash(plan) {
  const { approvedAt, hash, createdAt, ...content } = plan;
  return crypto.createHash('sha256').update(JSON.stringify(content)).digest('hex');
}
const total = (i) => (i.review ? i.review.novelty + i.review.feasibility + i.review.impact : 0);
const badRefs = (p, refs) => [...new Set(refs)].filter((r) => !p.library[r]).map((r) => `${r} is not in the library.`);
const filesNote = (p) => {
  const mine = p.files.filter((f) => f.origin === 'upload');
  return mine.length ? `The scientist uploaded: ${mine.map((f) => `${f.name}${f.description ? ` (${f.description})` : ''}`).join(', ')}` : 'The scientist has not uploaded any data.';
};
function library(p, abstracts = false) {
  const rs = Object.values(p.library);
  if (!rs.length) return '(empty)';
  return rs.map((r) => `${r.ref}: ${r.authors[0] || 'Unknown'} ${r.year || ''}. ${r.title}. ${r.journal}${r.retracted ? ' [RETRACTED]' : ''}${abstracts && r.abstract ? `\n  ${r.abstract}` : ''}`).join('\n');
}
function peek(file) {
  if (!/\.(csv|tsv|txt|json)$/i.test(file)) return '(binary)';
  const fd = fs.openSync(file, 'r');
  try {
    const b = Buffer.alloc(1200);
    return b.subarray(0, fs.readSync(fd, b, 0, 1200, 0)).toString('utf8');
  } finally { fs.closeSync(fd); }
}
function actionProblems(r, p) {
  const out = [];
  if (r.action === 'draft_plan' && r.idea_index !== null && !p.ideas[r.idea_index]) out.push(`There is no idea with index ${r.idea_index}.`);
  if (r.action === 'revise_plan' && !p.plan) out.push('There is no plan yet; use draft_plan.');
  if (r.action === 'revise_manuscript' && (!p.versions.length || p.phase !== 'manuscript')) out.push('There is no finished manuscript to revise.');
  if (r.action !== 'none' && !r.instructions.trim()) out.push('Give instructions for the action.');
  return out;
}
function friendly(err) {
  if (err.status === 401) return 'The Claude API key was rejected. Check ANTHROPIC_API_KEY in .env and restart.';
  if (err.status === 429) return 'The Claude API rate limit was reached. Wait a minute, then resume.';
  if (err.status >= 500 || err.status === 529) return 'The Claude API is having trouble right now. Resume in a few minutes; finished steps are kept.';
  return err.message || String(err);
}
