/// <reference types="astro/client" />

// Environment variables are declared in `env.schema` (astro.config.mjs).

declare namespace App {
  interface Locals {
    /** Signed-in user, or null. Set by src/middleware.ts on on-demand routes. */
    user: import("./modules/auth/types/auth.types").AuthUser | null;
  }
}
