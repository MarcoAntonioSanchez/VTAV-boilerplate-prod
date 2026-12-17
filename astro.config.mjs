// @ts-check
import { defineConfig, envField } from "astro/config";
import node from "@astrojs/node";
import tailwindcss from "@tailwindcss/vite";
import icon from "astro-icon";

import vue from "@astrojs/vue";

// https://astro.build/config
export default defineConfig({
  // Pages are prerendered by default. Pages and endpoints that need the session
  // or NORA data opt in to on-demand rendering with `prerender = false`.
  adapter: node({
    mode: "standalone",
    bodySizeLimit: 1024 * 1024,
  }),
  env: {
    // Server-only variables, read at runtime through `astro:env/server`.
    schema: {
      NORA_API_URL: envField.string({
        context: "server",
        access: "secret",
        url: true,
      }),
      CLIENT_IP_HEADER: envField.string({
        context: "server",
        access: "secret",
        optional: true,
      }),
    },
  },
  integrations: [icon(), vue()],
  vite: {
    plugins: [tailwindcss()],
    server: {
      // Configure the domains allowed to access the development server.
      allowedHosts: [],
    },
  },
});
