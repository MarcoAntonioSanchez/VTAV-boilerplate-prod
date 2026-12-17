/**
 * JSON response for API routes. Never cached: it may depend on the session.
 */
export function json(body: unknown, status = 200): Response {
  return Response.json(body, {
    status,
    headers: { "Cache-Control": "no-store" },
  });
}
