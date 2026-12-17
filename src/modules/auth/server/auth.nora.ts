import {
  noraRequest,
  type NoraResult,
  type ServerContext,
} from "../../../server/nora";
import type { AuthCredentials } from "../types/auth.types";

/**
 * Requests an access token from NORA. `data` is the token when successful.
 */
export async function requestAccessToken(
  context: ServerContext,
  credentials: AuthCredentials,
): Promise<NoraResult<string>> {
  const result = await noraRequest(context, "/auth/login", {
    method: "POST",
    body: credentials,
  });

  if (!result.ok) {
    return result;
  }

  const body = result.data as { data?: { accessToken?: unknown } } | null;
  const accessToken = body?.data?.accessToken;

  return typeof accessToken === "string"
    ? { ok: true, data: accessToken }
    : { ok: false, status: 502, message: "Unexpected NORA response." };
}
