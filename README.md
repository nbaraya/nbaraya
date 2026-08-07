# Intern Evaluation Generator

A small Next.js app that turns notes (and links) about an intern's work into an
AI-written performance evaluation, which you can edit and then email directly
to the intern.

## How it works

1. Add an intern: name, email, free-text notes about their work, and optionally
   links to their work (GitHub PRs, docs, articles, etc.).
2. Click **Generate evaluation** — the server fetches the linked pages, feeds
   everything to Claude, and returns a structured evaluation (summary,
   strengths, areas for growth, overall assessment).
3. Edit the generated text if you want, then click **Send email to intern** —
   this opens your default mail client with the subject/body pre-filled, or
   use **Copy text** to paste it anywhere.

Nothing is persisted server-side — the intern list lives only in the browser
tab for that session (prototype scope; no login, no database).

## Local development

```bash
npm install
cp .env.example .env.local  # then fill in ANTHROPIC_API_KEY
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Environment variables

| Variable | Required | Description |
| --- | --- | --- |
| `ANTHROPIC_API_KEY` | Yes | API key from [console.anthropic.com](https://console.anthropic.com/settings/keys), used server-side in `app/api/evaluate/route.ts` to call Claude. |

## Deploying

This is a stock Next.js App Router project, so it deploys to Vercel with no
extra configuration — just import the repo in Vercel and set
`ANTHROPIC_API_KEY` in the project's Environment Variables.
