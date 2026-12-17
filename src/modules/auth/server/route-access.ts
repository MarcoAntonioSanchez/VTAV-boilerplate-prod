interface RouteAccess {
  /** Route path. It also covers every route below it. */
  path: string;
  /** Roles allowed. Omit it to allow any signed-in user. */
  roles?: readonly string[];
}

/**
 * Routes that need a session. Everything else is public.
 *
 * Protect a page and its API routes separately:
 *   { path: "/tasks" },
 *   { path: "/api/tasks" },
 *   { path: "/admin", roles: ["admin"] },
 *
 * Protected pages need `export const prerender = false`.
 */
const ROUTE_ACCESS: readonly RouteAccess[] = [];

/**
 * Finds the most specific rule for a route.
 *
 * @param routePattern `context.routePattern`: the route Astro matched, so encoded
 * or unusual URLs cannot avoid the rule.
 */
export function findRouteAccess(routePattern: string): RouteAccess | undefined {
  return ROUTE_ACCESS.filter(
    ({ path }) => routePattern === path || routePattern.startsWith(`${path}/`),
  ).sort((a, b) => b.path.length - a.path.length)[0];
}
