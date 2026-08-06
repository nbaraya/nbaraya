import Anthropic from "@anthropic-ai/sdk";
import { getSystemPrompt } from "@/lib/systemPrompt";

export const runtime = "nodejs";

const anthropic = new Anthropic();

type ChatMessage = { role: "user" | "assistant"; content: string };

function isChatMessage(value: unknown): value is ChatMessage {
  if (typeof value !== "object" || value === null) return false;
  const record = value as Record<string, unknown>;
  return (
    (record.role === "user" || record.role === "assistant") &&
    typeof record.content === "string"
  );
}

export async function POST(request: Request) {
  let body: { messages?: unknown };
  try {
    body = await request.json();
  } catch {
    return Response.json({ error: "Invalid JSON body" }, { status: 400 });
  }

  const messages = body.messages;
  if (!Array.isArray(messages) || messages.length === 0 || !messages.every(isChatMessage)) {
    return Response.json({ error: "messages must be a non-empty array of { role, content }" }, { status: 400 });
  }

  try {
    const response = await anthropic.messages.create({
      model: "claude-sonnet-5",
      max_tokens: 1536,
      system: getSystemPrompt(),
      messages,
    });

    const textBlock = response.content.find((block) => block.type === "text");
    const reply = textBlock?.type === "text" ? textBlock.text : "";

    return Response.json({ reply });
  } catch (error) {
    console.error("Anthropic API error", error);
    return Response.json(
      { error: "The tutor is temporarily unavailable. Please try again." },
      { status: 502 }
    );
  }
}
