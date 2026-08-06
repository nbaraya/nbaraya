import crypto from "node:crypto";

export const SESSION_COOKIE = "ai_tutor_session";

function getSessionSecret(): string {
  const secret = process.env.SESSION_SECRET;
  if (!secret) {
    throw new Error("SESSION_SECRET environment variable is not set");
  }
  return secret;
}

export function createSessionToken(): string {
  return crypto
    .createHmac("sha256", getSessionSecret())
    .update("authorized")
    .digest("hex");
}

export function isValidSessionToken(token: string | undefined): boolean {
  if (!token) return false;
  const expected = createSessionToken();
  const tokenBuf = Buffer.from(token);
  const expectedBuf = Buffer.from(expected);
  if (tokenBuf.length !== expectedBuf.length) return false;
  return crypto.timingSafeEqual(tokenBuf, expectedBuf);
}

export function isValidPassword(password: string): boolean {
  const expected = process.env.ACCESS_PASSWORD;
  if (!expected) {
    throw new Error("ACCESS_PASSWORD environment variable is not set");
  }
  const passwordBuf = Buffer.from(password);
  const expectedBuf = Buffer.from(expected);
  if (passwordBuf.length !== expectedBuf.length) return false;
  return crypto.timingSafeEqual(passwordBuf, expectedBuf);
}
