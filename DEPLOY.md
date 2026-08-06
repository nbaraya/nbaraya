# Reasoning Rounds — deploy notes

A small Next.js chat app that runs the "Reasoning Rounds" clinical-reasoning-coach
prompt against the Anthropic API. Synthetic teaching cases only — see the system
prompt in `lib/system-prompt.ts` for the full behavior spec.

## Local dev

```bash
npm install
cp .env.example .env.local   # fill in ANTHROPIC_API_KEY
npm run dev
```

## Deploying to Vercel

The app expects `ANTHROPIC_API_KEY` as a server-side environment variable
(read in `app/api/chat/route.ts`). `vercel.json` wires that variable to a
Vercel secret named `im_coach_2`:

```json
{ "env": { "ANTHROPIC_API_KEY": "@im_coach_2" } }
```

Before deploying, the secret has to exist on the Vercel account/team the
project deploys under:

```bash
vercel secrets add im_coach_2 <the-real-anthropic-api-key>
```

Then, from the repo root:

```bash
vercel link      # first time only — connect this repo to a Vercel project
vercel --prod
```

Or connect the GitHub repo in the Vercel dashboard (Import Project) and set
`ANTHROPIC_API_KEY` there directly (either as a literal value, or by
referencing the `im_coach_2` secret) — either path works, the app only cares
that `ANTHROPIC_API_KEY` is populated at runtime.

Optional: `CLAUDE_MODEL` overrides the model id (defaults to `claude-sonnet-5`).
