# AI Co-Scientist

You bring a question. A team of AI agents reads the literature, proposes studies, runs the one you approve, and gives you a manuscript with suggested journals. You make the decisions along the way.

1. **Ask.** Type a topic or a question.
2. **Choose an idea.** Two agents search the literature, propose 4 to 6 studies, and score each for novelty, feasibility and impact.
3. **Approve a plan.** You see the design, data, statistics and which agents will do what. Change it by chatting. Nothing runs until you approve it.
4. **Let it run.** Progress shows live. If the team needs something only you have, it stops and asks.
5. **Give feedback.** Ask for changes in plain words. Each revision is reviewed and checked again.

## Start it

Needs [Node.js](https://nodejs.org) 20 or later.

```bash
cd ai-co-scientist
npm install
npm start
```

Open http://localhost:3000. Without an API key it starts in **demo mode**: a scripted run of one sample study, free of charge.

To research your own questions, run `cp .env.example .env`, put your key from the [Claude Console](https://platform.claude.com) after `ANTHROPIC_API_KEY=`, and restart. You can also sign in with `ant auth login` ([CLI quickstart](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)) and set `ANTHROPIC_PROFILE=default` in `.env`.

Each project has a spending cap ($25 unless you change it), checked before every model call, so one call can run slightly past it. The figure shown is an estimate; your Console has the actual bill.

## What it can and cannot study

| It can run | It can only write the protocol for |
|---|---|
| Analyses of public datasets (NHANES, ClinicalTrials.gov and others) | Clinical trials |
| Analyses of a dataset you upload | Surveys and interviews |
| Evidence synthesis from published papers | Lab experiments |
| Simulation and modelling | Anything that needs new participants |

If data are missing, it stops and asks. It never makes up a stand-in dataset.

## The agents

| Agent | Job |
|---|---|
| Scout | Searches for open questions and proposes studies |
| Critic | Looks for work that already answers each one, and scores it |
| Lead | Talks with you and passes work to the team |
| Planner | Writes the study plan |
| Literature | Reads papers; one agent per question, side by side |
| Data | Downloads and checks datasets |
| Analysis | Writes and runs Python in an isolated sandbox |
| Replication | Recomputes the results without seeing the originals |
| Writing | Drafts and revises the manuscript |
| Review | Peer reviews it and compares each citation with its source |
| Journals | Suggests journals and drafts the cover letter |

## How it guards against made-up results

Published AI scientists are known to produce wrong citations and overreaching interpretation, so these rules are enforced in code, not left to the agents:

- **Citations.** An agent can cite only papers that a database returned. Each cited DOI is looked up again, and retracted papers are rejected.
- **Numbers.** Each result must appear in the output of code that ran. Results enter the text through placeholders, and decimals typed by hand in the abstract or results are flagged.
- **Replication.** A second agent recomputes every result from its definition, and differences are shown to you.
- **Plan.** The approved plan is time-stamped and fingerprinted. Changing it after seeing results is recorded and disclosed.

Passing these checks does not make a paper right. They cannot tell whether the question is worth asking, the method is suitable or the interpretation is fair. The check that citations support the text is a model's judgement.

## Before you submit

- You are the author. Under the [ICMJE recommendations](https://www.icmje.org/recommendations/), AI cannot be one, and its use must be disclosed. The platform adds a disclosure statement; adapt it to your journal's policy.
- Decide on ethics review with your institution. The plan's ethics note is a prompt, not a ruling.
- You submit the paper yourself.

## Privacy

Projects are stored in `data/` on your computer. Your messages and data files go to Anthropic's API; search terms go to Europe PMC, OpenAlex, Crossref and ClinicalTrials.gov. The default model, Claude Opus 5.6, requires 30-day data retention at Anthropic.

**Do not upload identifiable patient data.** The upload screen looks for obvious identifiers in text files such as CSV. It does not inspect Excel or statistical files, and it is not a de-identification tool.

The app has no user accounts, so it listens only on your own computer. Add sign-in and per-user storage before putting it on a server.

## For developers

```bash
npm test            # offline; no API key needed
npm run typecheck
```

| File | What it holds |
|---|---|
| `src/pipeline.js` | Phases, approval gates and stages |
| `src/agents.js` | Each agent's instructions |
| `src/schemas.js` | What each agent must hand back |
| `src/llm.js` | The agent loop, cost tracking and spending cap |
| `src/sources.js` | Literature, registry, dataset and journal tools |
| `src/audit.js` | The integrity checks |
| `src/export.js` | Word, references, code and research record |
| `demo/` | The sample study and its scripted agents |

The design draws on [Google's Co-Scientist](https://doi.org/10.1038/s41586-026-10644-y), [Robin](https://doi.org/10.1038/s41586-026-10652-y) and [The AI Scientist](https://doi.org/10.1038/s41586-026-10265-5), all published in Nature in 2026.
