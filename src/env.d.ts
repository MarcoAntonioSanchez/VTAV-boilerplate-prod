/// <reference types="astro/client" />

interface ImportMetaEnv {
  // Server-only variables (NORA_API_URL, NORA_PROJECT_KEY) arrive with the BFF.
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
