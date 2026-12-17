import { defineMiddleware } from "astro:middleware";

import { findRouteAccess } from "./modules/auth/server/route-access";
import { readSession } from "./modules/auth/server/session";
import { json } from "./server/respond";

const READ_METHODS = ["GET", "HEAD", "OPTIONS"];

// Early rejection and UX. NORA checks every data request again.
export const onRequest = defineMiddleware(async (context, next) => {
  const { request, routePattern } = context;
  const access = findRouteAccess(routePattern);

  if (context.isPrerendered) {
    // A prerendered page is a public file: the middleware cannot protect it.
    if (access) {
      throw new Error(
        `${routePattern} is protected: add "export const prerender = false".`,
      );
    }

    return next();
  }

  const isApi = routePattern.startsWith("/api/");

  // Together with Astro's checkOrigin, JSON-only writes prevent CSRF: browsers
  // cannot send JSON to another origin without a CORS preflight.
  if (isApi && !READ_METHODS.includes(request.method)) {
    const mediaType = request.headers.get("content-type")?.split(";")[0];

    if (mediaType?.trim().toLowerCase() !== "application/json") {
      return json({ message: "Content-Type must be application/json." }, 415);
    }
  }

  const user = readSession(context.cookies)?.user ?? null;
  context.locals.user = user;

  if (!access) {
    return next();
  }

  if (!user) {
    return isApi
      ? json({ message: "Authentication required." }, 401)
      : context.redirect("/login");
  }

  if (access.roles && !access.roles.includes(user.role)) {
    return isApi
      ? json({ message: "Forbidden." }, 403)
      : new Response("No tienes permiso para ver esta página.", {
          status: 403,
        });
  }

  const response = await next();
  response.headers.set("Cache-Control", "private, no-store");

  return response;
});
