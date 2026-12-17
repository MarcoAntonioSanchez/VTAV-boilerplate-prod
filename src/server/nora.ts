import { isIP } from "node:net";

import type { APIContext } from "astro";
import { CLIENT_IP_HEADER, NORA_API_URL } from "astro:env/server";

import { endSession, readSession } from "../modules/auth/server/session";

// The single HTTP client from VTAV to NORA. Server-only: never import it from
// components, composables, or browser services.

const TIMEOUT_MS = 10_000;

/** Available in API routes (`context`) and on-demand pages (`Astro`). */
export type ServerContext = Pick<
  APIContext,
  "cookies" | "request" | "clientAddress"
>;

export type NoraResult<T = unknown> =
  { ok: true; data: T } | { ok: false; status: number; message: string };

interface NoraRequest {
  method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  body?: unknown;
}

/**
 * Real user IP, so that NORA applies its rate limits per user.
 */
function getClientIp(context: ServerContext): string {
  const forwarded = CLIENT_IP_HEADER
    ? context.request.headers.get(CLIENT_IP_HEADER)?.trim()
    : undefined;

  return forwarded && isIP(forwarded) ? forwarded : context.clientAddress;
}

/**
 * Calls NORA with the current session, when there is one.
 *
 * `data` is the parsed response body: each module validates it and translates
 * it to its own types. A 401 from NORA ends the browser session.
 */
export async function noraRequest(
  context: ServerContext,
  path: string,
  { method = "GET", body }: NoraRequest = {},
): Promise<NoraResult> {
  const session = readSession(context.cookies);

  const headers = new Headers({
    Accept: "application/json",
    "X-Forwarded-For": getClientIp(context),
  });

  if (session) {
    headers.set("Authorization", `Bearer ${session.token}`);
  }

  if (body !== undefined) {
    headers.set("Content-Type", "application/json");
  }

  let response: Response;
  let data: unknown;

  try {
    response = await fetch(new URL(path, NORA_API_URL), {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      redirect: "error",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });

    const text = await response.text();
    data = text ? JSON.parse(text) : null;
  } catch (error) {
    console.error(`NORA request failed: ${method} ${path}`, error);

    return { ok: false, status: 503, message: "NORA is unavailable." };
  }

  if (response.ok) {
    return { ok: true, data };
  }

  if (response.status === 401 && session) {
    endSession(context.cookies);
  }

  const { message } = (data ?? {}) as { message?: unknown };

  return {
    ok: false,
    status: response.status,
    message: typeof message === "string" ? message : "NORA request failed.",
  };
}
