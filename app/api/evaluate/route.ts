import Anthropic from "@anthropic-ai/sdk";

export const runtime = "nodejs";

interface EvaluateRequestBody {
  name?: string;
  notes?: string;
  links?: string[];
}

const MAX_LINKS = 5;
const MAX_CHARS_PER_LINK = 6000;
const FETCH_TIMEOUT_MS = 8000;

function stripHtml(html: string): string {
  return html
    .replace(/<script[\s\S]*?<\/script>/gi, " ")
    .replace(/<style[\s\S]*?<\/style>/gi, " ")
    .replace(/<!--[\s\S]*?-->/g, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, "&")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/\s+/g, " ")
    .trim();
}

async function fetchLinkContent(url: string): Promise<string> {
  try {
    const parsed = new URL(url);
    if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
      return `[Skipped ${url}: unsupported protocol]`;
    }

    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), FETCH_TIMEOUT_MS);

    const res = await fetch(parsed.toString(), {
      signal: controller.signal,
      redirect: "follow",
      headers: {
        "User-Agent": "Mozilla/5.0 (compatible; InternEvalBot/1.0)",
      },
    });
    clearTimeout(timeout);

    if (!res.ok) {
      return `[Could not fetch ${url}: HTTP ${res.status}]`;
    }

    const contentType = res.headers.get("content-type") || "";
    if (!contentType.includes("text/html") && !contentType.includes("text/plain")) {
      return `[Skipped ${url}: unsupported content type "${contentType}"]`;
    }

    const raw = await res.text();
    const text = stripHtml(raw).slice(0, MAX_CHARS_PER_LINK);
    return `[Content from ${url}]\n${text}`;
  } catch (err) {
    const reason = err instanceof Error ? err.message : "unknown error";
    return `[Could not fetch ${url}: ${reason}]`;
  }
}

export async function POST(request: Request) {
  const apiKey = process.env.ANTHROPIC_API_KEY;
  if (!apiKey) {
    return Response.json(
      { error: "Server is missing ANTHROPIC_API_KEY." },
      { status: 500 }
    );
  }

  let body: EvaluateRequestBody;
  try {
    body = await request.json();
  } catch {
    return Response.json({ error: "Invalid JSON body." }, { status: 400 });
  }

  const name = (body.name || "").trim();
  const notes = (body.notes || "").trim();
  const links = (body.links || []).map((l) => l.trim()).filter(Boolean).slice(0, MAX_LINKS);

  if (!name) {
    return Response.json({ error: "Intern name is required." }, { status: 400 });
  }
  if (!notes && links.length === 0) {
    return Response.json(
      { error: "Provide some notes or at least one link to evaluate." },
      { status: 400 }
    );
  }

  const linkContents = await Promise.all(links.map(fetchLinkContent));

  const promptParts = [
    `Intern name: ${name}`,
    notes ? `Notes on their work (from their manager):\n${notes}` : null,
    linkContents.length > 0
      ? `Supporting material fetched from links the manager provided:\n\n${linkContents.join("\n\n")}`
      : null,
  ].filter(Boolean);

  const userPrompt = promptParts.join("\n\n---\n\n");

  const client = new Anthropic({ apiKey });

  try {
    const message = await client.messages.create({
      model: "claude-sonnet-5",
      max_tokens: 1500,
      system: `You are an experienced manager writing a performance evaluation summary for an intern, based on notes and work samples provided by their supervisor. Write a fair, specific, evidence-based evaluation in plain text (no markdown symbols like # or **). Structure it with these clearly labeled sections, each on its own line followed by content:

SUMMARY
A short 2-3 sentence overview of the intern's performance.

STRENGTHS
2-4 bullet points (using "- ") citing specific, concrete examples from the notes/material.

AREAS FOR GROWTH
1-3 bullet points (using "- ") with constructive, actionable suggestions.

OVERALL ASSESSMENT
A closing paragraph with an overall rating framed in words (e.g., exceeds expectations, meets expectations, needs improvement) and a brief recommendation.

Keep the tone professional, warm, and constructive. Base everything strictly on the provided notes and material — do not invent accomplishments that weren't mentioned. If the material is sparse, keep the evaluation appropriately brief rather than padding it with generic filler.`,
      messages: [
        {
          role: "user",
          content: userPrompt,
        },
      ],
    });

    const textBlock = message.content.find((b) => b.type === "text");
    const evaluation = textBlock && textBlock.type === "text" ? textBlock.text : "";

    return Response.json({ evaluation });
  } catch (err) {
    const reason = err instanceof Error ? err.message : "unknown error";
    return Response.json(
      { error: `Failed to generate evaluation: ${reason}` },
      { status: 502 }
    );
  }
}
