import type { APIRoute } from "astro";

import { requestAccessToken } from "../../../modules/auth/server/auth.nora";
import { startSession } from "../../../modules/auth/server/session";
import type { AuthCredentials } from "../../../modules/auth/types/auth.types";
import { json } from "../../../server/respond";

export const prerender = false;

async function readCredentials(
  request: Request,
): Promise<AuthCredentials | null> {
  try {
    const { username, password } = (await request.json()) as Record<
      string,
      unknown
    >;

    return typeof username === "string" && typeof password === "string"
      ? { username, password }
      : null;
  } catch {
    return null;
  }
}

export const POST: APIRoute = async (context) => {
  const credentials = await readCredentials(context.request);

  if (!credentials) {
    return json({ message: "Username and password are required." }, 400);
  }

  const result = await requestAccessToken(context, credentials);

  if (result.ok) {
    const user = startSession(context.cookies, result.data);

    if (user) {
      return json({ user });
    }
  } else if (result.status === 429) {
    return json({ message: "Too many login attempts." }, 429);
  } else if (result.status !== 400 && result.status !== 401) {
    return json({ message: "Authentication service unavailable." }, 503);
  }

  // Same answer for rejected credentials, credentials NORA considers malformed,
  // and the technical account, which must not sign in through the browser.
  return json({ message: "Invalid username or password." }, 401);
};
