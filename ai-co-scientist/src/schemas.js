import { z } from 'zod';

const score = z.number().int().min(1).max(5);

export const STUDY_MODES = {
  public_data: 'Public dataset analysis',
  uploaded_data: 'Your own dataset',
  evidence_synthesis: 'Evidence synthesis',
  simulation: 'Simulation or modelling',
  protocol: 'Protocol only',
};
const mode = z.enum(['public_data', 'uploaded_data', 'evidence_synthesis', 'simulation', 'protocol'])
  .describe('protocol means the study needs new participants, wet-lab work or other data collection, so only a protocol manuscript can be produced');

const idea = z.object({
  title: z.string(),
  question: z.string().describe('One answerable research question'),
  gap: z.string().describe('What the literature you just searched does not answer, in one or two sentences'),
  approach: z.string().describe('Data and method in one or two sentences'),
  mode,
  data_source: z.string().describe('The specific dataset, registry or corpus, or what the scientist must supply'),
  key_refs: z.array(z.string()).describe('Library refs such as R3 that this idea builds on'),
});
export const Ideas = z.object({
  message: z.string().describe('Two or three sentences to the scientist about what the search showed'),
  ideas: z.array(idea).min(3).max(6),
});

export const IdeaReviews = z.object({
  reviews: z.array(z.object({
    index: z.number().int().min(0),
    novelty: score, feasibility: score, impact: score,
    strongest_objection: z.string().describe('The objection a sceptical reviewer would raise first, in one sentence'),
    already_done_by: z.array(z.string()).describe('Library refs of papers that already answer this, if any'),
  })),
});

export const Reply = z.object({
  reply: z.string().describe('What the scientist reads. Plain, direct, short.'),
  action: z.enum(['none', 'new_ideas', 'draft_plan', 'revise_plan', 'revise_manuscript']),
  idea_index: z.number().int().min(0).nullable().describe('For draft_plan: index of the chosen idea, or null when the scientist described their own'),
  instructions: z.string().describe('For any action other than none: exactly what to do, including everything relevant the scientist said. Otherwise empty.'),
});

export const AGENT_KEYS = ['literature', 'data', 'analysis', 'replication', 'writing', 'review', 'journals'];
export const Plan = z.object({
  title: z.string(),
  question: z.string(),
  hypothesis: z.string().describe('State it so it could turn out false. For descriptive work, state the primary estimand instead.'),
  mode,
  design: z.string().describe('Study design in two to four sentences, including population, exposure or comparison, and unit of analysis'),
  reporting_guideline: z.string().describe('For example STROBE, PRISMA 2020, STARD, TRIPOD+AI, SPIRIT, STRESS'),
  primary_outcome: z.string(),
  secondary_outcomes: z.array(z.string()),
  literature_questions: z.array(z.string()).min(1).max(5).describe('Each goes to its own literature agent working in parallel'),
  data_needed: z.array(z.object({
    name: z.string(), source: z.string(), how: z.enum(['fetch', 'upload', 'generate']).describe('generate is only for simulation studies'),
    notes: z.string().describe('Files, years, variables, size'),
  })),
  analysis_steps: z.array(z.string()).describe('Ordered and specific: models, covariates, missing data, multiplicity, sensitivity analyses. Empty for protocol.'),
  agents: z.array(z.object({
    key: z.enum(['literature', 'data', 'analysis', 'replication', 'writing', 'review', 'journals']),
    task: z.string().describe('What this agent will do in this particular project, in one sentence'),
  })),
  limitations: z.array(z.string()),
  ethics: z.string().describe('Whether this likely needs IRB/ethics review or a data use agreement, and why. The scientist decides.'),
  needs_from_scientist: z.array(z.string()).describe('Anything only the scientist can supply or decide. Empty if nothing.'),
});

export const Evidence = z.object({
  summary: z.string().describe('What the evidence says on this question, with refs in brackets such as [@R3]'),
  findings: z.array(z.object({
    ref: z.string(), finding: z.string().describe('What this paper actually reports, with its numbers'), read: z.enum(['full_text', 'abstract']),
  })),
  gaps: z.array(z.string()),
});

export const DataReport = z.object({
  ready: z.boolean().describe('true only if the saved files are enough to run the planned analysis'),
  summary: z.string(),
  files: z.array(z.object({ file_id: z.string(), role: z.string(), key_variables: z.array(z.string()) })),
  missing: z.array(z.string()).describe('What the scientist must upload, and where to get it. Empty when ready.'),
});

const value = z.object({
  key: z.string().regex(/^[a-z][a-z0-9_]*$/).describe('snake_case, unique within the finding'),
  label: z.string().describe('What the number is, with units'),
  value: z.number().describe('Exactly as your code printed it, unrounded or lightly rounded'),
  display: z.string().describe('As it should read in the paper, for example "1.42 (95% CI 1.10 to 1.83)". Every number here must appear in your code output.'),
});
export const Analysis = z.object({
  summary: z.string(),
  findings: z.array(z.object({
    id: z.string().regex(/^F\d+$/),
    kind: z.enum(['primary', 'secondary', 'sensitivity', 'descriptive', 'exploratory']),
    statement: z.string().describe('What was found, in words, including null results'),
    definition: z.string().describe('Precisely how each value was computed (sample, model, variables, rounding), so another analyst can recompute it without seeing your answer'),
    values: z.array(value).min(1),
  })).min(1),
  tables: z.array(z.object({
    id: z.string().regex(/^Table\d+$/), caption: z.string(), columns: z.array(z.string()), rows: z.array(z.array(z.string())),
  })),
  figures: z.array(z.object({ id: z.string().regex(/^Figure\d+$/), filename: z.string().describe('PNG name in $OUTPUT_DIR'), caption: z.string() })),
  deviations: z.array(z.string()).describe('Every departure from the approved plan and why. Empty if none.'),
  assumptions_checked: z.array(z.string()),
});

export const Replication = z.object({
  values: z.array(z.object({
    finding: z.string(), key: z.string(), value: z.number().nullable().describe('null if it could not be recomputed'), note: z.string(),
  })),
  concerns: z.array(z.string()).describe('Problems with the method itself, such as leakage, a wrong denominator or an unsuitable model'),
});

export const Manuscript = z.object({
  title: z.string(),
  keywords: z.array(z.string()),
  sections: z.array(z.object({
    heading: z.string(),
    body: z.string().describe('Markdown: paragraphs, ### subheadings, - bullets, **bold**, *italic*. No tables or images.'),
  })).min(4).describe('Starts with Abstract. Do not include References, AI disclosure, author names or a data file list; the platform adds them.'),
});

export const Review = z.object({
  assessment: z.string(),
  recommendation: z.enum(['accept', 'minor_revision', 'major_revision', 'reject']),
  issues: z.array(z.object({
    severity: z.enum(['major', 'minor']), section: z.string(), problem: z.string(), fix: z.string(),
    needs: z.enum(['text', 'analysis', 'scientist']).describe('What it takes to fix: rewording, new analysis, or a decision by the scientist'),
  })),
  claims: z.array(z.object({
    ref: z.string(), claim: z.string().describe('The sentence that cites it, shortened'),
    verdict: z.enum(['supported', 'partly', 'not_supported', 'cannot_tell']), reason: z.string(),
  })).describe('One entry per cited ref'),
  missing_guideline_items: z.array(z.string()),
});

export const Journals = z.object({
  journals: z.array(z.object({
    name: z.string(), publisher: z.string(), fit: z.string().describe('Why this paper suits this journal, specifically'),
    risk: z.string().describe('The likeliest reason for rejection here'),
    article_type: z.string(), limits: z.string().describe('Word, figure and reference limits, or "Not found"'),
    cost: z.string().describe('Article charge, or "Not found"'), ai_policy: z.string().describe('What the journal requires about AI use, or "Not found"'),
    url: z.string().describe('Author guidelines page you actually found'),
  })).min(2).max(5).describe('Best first'),
  cover_letter: z.string().describe('To the first journal. Use [brackets] for facts only the authors know.'),
});
