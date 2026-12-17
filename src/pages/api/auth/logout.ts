import type { APIRoute } from "astro";

import { endSession } from "../../../modules/auth/server/session";

export const prerender = false;

export const POST: APIRoute = ({ cookies }) => {
  endSession(cookies);

  return new Response(null, { status: 204 });
};
