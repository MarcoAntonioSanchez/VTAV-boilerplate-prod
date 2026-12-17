import type { AstroCookies } from "astro";

import type { AuthUser } from "../types/auth.types";

// Only this file sets, reads, and clears the session cookie.

const SESSION_COOKIE = "nora_session";

interface ServerSession {
  /** NORA access token. It must never reach the browser's JavaScript. */
  token: string;
  user: AuthUser;
  /** Expiration in seconds since the epoch. */
  expiresAt: number;
}

/**
 * Reads the session from the token claims.
 *
 * The signature is not verified here: NORA holds the secret and verifies it on
 * every request. VTAV uses these claims only for UI and early rejection.
 * Technical account tokens carry no role, so they never become a session.
 */
function decodeSession(token: string): ServerSession | null {
  try {
    const payload = Buffer.from(token.split(".")[1] ?? "", "base64url");
    const claims = JSON.parse(payload.toString("utf8")) as Record<
      string,
      unknown
    >;
    const { accountType, displayName, role, exp } = claims;

    if (
      accountType !== "user" ||
      typeof displayName !== "string" ||
      typeof role !== "string" ||
      typeof exp !== "number" ||
      exp * 1000 <= Date.now()
    ) {
      return null;
    }

    return { token, user: { displayName, role }, expiresAt: exp };
  } catch {
    return null;
  }
}

/**
 * Creates the browser session from a NORA access token.
 *
 * @returns The signed-in user, or null when the token is not a user session.
 */
export function startSession(
  cookies: AstroCookies,
  token: string,
): AuthUser | null {
  const session = decodeSession(token);

  if (!session) {
    return null;
  }

  cookies.set(SESSION_COOKIE, token, {
    path: "/",
    httpOnly: true,
    secure: import.meta.env.PROD,
    sameSite: "lax",
    expires: new Date(session.expiresAt * 1000),
  });

  return session.user;
}

/**
 * Returns the current session, or null when it is missing or expired.
 */
export function readSession(cookies: AstroCookies): ServerSession | null {
  const token = cookies.get(SESSION_COOKIE)?.value;

  return token ? decodeSession(token) : null;
}

/**
 * Clears the browser session.
 */
export function endSession(cookies: AstroCookies): void {
  cookies.delete(SESSION_COOKIE, { path: "/" });
}
