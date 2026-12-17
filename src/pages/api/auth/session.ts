import type { APIRoute } from "astro";

import { json } from "../../../server/respond";

export const prerender = false;

export const GET: APIRoute = ({ locals }) =>
  locals.user
    ? json({ user: locals.user })
    : json({ message: "No active session." }, 401);
