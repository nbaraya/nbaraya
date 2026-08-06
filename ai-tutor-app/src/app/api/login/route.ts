import { cookies } from "next/headers";
import { SESSION_COOKIE, createSessionToken, isValidPassword } from "@/lib/auth";

export async function POST(request: Request) {
  let body: { password?: string };
  try {
    body = await request.json();
  } catch {
    return Response.json({ error: "Invalid request" }, { status: 400 });
  }

  if (typeof body.password !== "string" || body.password.length === 0) {
    return Response.json({ error: "Password is required" }, { status: 400 });
  }

  let valid: boolean;
  try {
    valid = isValidPassword(body.password);
  } catch {
    return Response.json(
      { error: "Server is not configured. Missing ACCESS_PASSWORD." },
      { status: 500 }
    );
  }

  if (!valid) {
    return Response.json({ error: "Incorrect password" }, { status: 401 });
  }

  const cookieStore = await cookies();
  cookieStore.set(SESSION_COOKIE, createSessionToken(), {
    httpOnly: true,
    secure: true,
    sameSite: "lax",
    path: "/",
    maxAge: 60 * 60 * 24 * 30,
  });

  return Response.json({ ok: true });
}
