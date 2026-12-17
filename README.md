## 1. Scalable Architecture

VTAV follows a progressive, responsibility-driven architecture. Its structure is designed to start simple and grow organically as project requirements demand, without introducing unnecessary abstractions, dependencies, or empty directories.

**The core principle is simple: architecture grows with the complexity of its responsibilities, not with the size of the project.**

### Project Structure

```text
src/
├── components/    # Reusable, domain-independent UI components
├── layouts/       # Shared page composition and HTML structures
├── modules/       # Functional domains and business responsibilities
├── pages/         # Astro routes and HTTP endpoints
├── assets/        # Static assets and resources
└── styles/        # Global styles and design tokens
```

**`assets/` vs. `public/`**

- `src/assets/`: Resources imported by application code and processed by Astro/Vite when applicable.
- `public/`: Files served directly through public URLs without the normal asset processing pipeline.

Use `public/` when a resource requires a stable public URL. Avoid duplicating resources between both locations without a concrete reason.

### Architecture Responsibilities

**`components/` - Reusable UI**

Components solve a clear visual or interactive responsibility without implementing business rules or depending on module-specific services and composables.

They should be configurable through props, events, slots, and styles, remain autonomous, and compose naturally with other components.

When a component becomes too complex, it can be divided into smaller, cohesive components under its own responsibility.

**`modules/` - Functional domains**

Modules encapsulate application functionality and business responsibilities.

A module starts with only the structure it needs and can progressively incorporate:

- `components/`: Module-specific UI components.
- `composables/`: Reactive logic and functional coordination.
- `services/`: API communication, persistence, and external services.
- `types/`: TypeScript contracts and interfaces.
- `index.ts`: Public API and exports, when needed.

As complexity increases, modules may introduce `constants/`, `utils/`, `schemas/`, `adapters/`, and `guards/` when their responsibilities justify them.

**`pages/` - Routing**

Astro's reserved routing directory. Each page or endpoint defines a route.

Pages primarily use Astro and compose shared layouts, global components, and module functionality. They should not implement internal module logic directly.

Directories and dynamic route parameters can organize growing navigation structures.

**`layouts/` - Page composition**

Layouts define shared HTML structures, metadata, content slots, and common navigation elements.

Specialized layouts can be introduced when different application areas require distinct composition or navigation experiences.

**`styles/` - Global styling**

`global.css` is the main entry point for Tailwind CSS and global styles, including design tokens and document-level rules.

Styles can be divided into tokens, themes, and utilities when their volume and responsibilities justify the separation.

### Growth Rules

1. Create directories and files only when required by an actual responsibility.
2. Never create empty folders or speculative abstractions.
3. Keep global components independent from business domains and module functionality.
4. Keep module-specific logic inside its corresponding module.
5. Separate responsibilities when complexity makes their boundaries necessary.
6. Introduce public module exports only when a public API is needed.
7. Preserve clear dependencies and avoid unnecessary coupling.

**VTAV does not enforce a fixed architecture size. It establishes clear responsibility boundaries so each project can evolve at its own pace without sacrificing maintainability.**

## 2. Design System Reusability

VTAV provides a foundational design system that centralizes visual resources and reusable interface components. Its purpose is to establish a consistent starting point while allowing each project to adapt its visual identity without duplicating components or scattering styles throughout the codebase.

**Principle:** Reuse and customize existing design system resources before creating new implementations.

### Visual Catalog

`src/pages/design-system.astro` serves as the visual reference catalog for the design system. It demonstrates the available resources, their appearance, and examples of how to use them.

Before creating or modifying visual elements, consult the catalog and locate the corresponding implementation.

Files named `*Demo.vue` are demonstration components intended to showcase behavior and integration patterns. They are not production components and should not be imported into application features.

### Visual Identity and Typography

The visual identity is centralized under `src/styles/`:

- `tokens.css`: semantic colors, light and dark themes, font families, and typography scale.
- `fonts.css`: `@font-face` declarations and local font loading.
- `global.css`: Tailwind CSS entry point and imports for the files above.

Local font assets are stored under `src/assets/fonts/`:

- `heading/`: Ubuntu, used for headings.
- `body/`: Inter, used for general content.
- `accent/`: JetBrains Mono, used for labels, metadata, and technical details.

Colors are organized by semantic responsibility: brand, surfaces, text, borders, links, and feedback states. These tokens allow projects to adapt their visual identity by changing centralized values instead of rebuilding the components that consume them.

Typography follows a semantic scale covering display text, headings, body text, and captions. Reuse these tokens instead of introducing arbitrary font families or sizes.

The dark theme is activated through the `data-theme="dark"` attribute on the relevant element. New styles should rely on semantic tokens to remain compatible with both themes.

### Layout and Containers

`src/components/layout/Container.astro` provides a reusable structure for controlling content width.

- `width="boxed"`: centers content and constrains its maximum width.
- `width="full"`: occupies the available width without a maximum-width constraint.
- `size`: selects `sm`, `md`, `lg`, `xl`, or `2xl` when using boxed mode. The default is `2xl`.

Both modes preserve responsive horizontal padding. The component also accepts additional CSS classes and HTML attributes.

Use `Container` to maintain consistent page and section widths. Avoid recreating equivalent container structures with repeated utility classes when this component already meets the requirement.

### Iconography

The catalog uses `astro-icon` with Iconify icons, including the `tabler` and `simple-icons` collections.

Consult the examples in `design-system.astro` to identify the supported syntax, collections, and demonstrated sizes. Reuse this integration before introducing another icon library.

### Vue Integration

Astro remains the primary framework. Use Vue only when reactive state or interactive behavior is required.

Each hydrated Vue island is an independent Vue application. Vue context mechanisms such as `Provide / Inject` only share state within the same Vue application tree.

Components that depend on shared Vue context must belong to a common root component and be hydrated together.

### Interface Components

Reusable visual components that are independent of business domains belong under `src/components/`. Shared interface resources are organized under `src/components/ui/`.

**Button**

`src/components/ui/Button.vue` is the standard component for actions and navigation.

Its rendered HTML element depends on the provided properties:

- Without `href`, it renders a native HTML button.
- With `href`, it renders an HTML anchor.
- `type` supports `button`, `submit`, and `reset`.
- `disabled` prevents interaction.
- `loading` represents an ongoing operation.
- `iconPosition` controls the icon placement.
- `iconOnHover` reveals the icon on hover or focus.
- `variant` identifies the requested visual variant.

The component supports a default content slot, a named `icon` slot, and a public `click` event.

**Usage rules:**

- Use `Button` for actions and navigation instead of rebuilding equivalent buttons or links.
- For asynchronous operations, manage the state in the parent component and bind it to `loading`.
- Do not implement alternative spinners for the same purpose.
- Inside forms, use `type="submit"`, `type="reset"`, or `type="button"` according to the intended action.
- Use `href` for navigation instead of simulating links through click events.
- Add icons through the corresponding named slot.

The component represents loading and disabled states, but it does not execute or manage business operations. That responsibility belongs to the consuming component.

The files `ButtonLoadingDemo.vue`, `ButtonEventsDemo.vue`, and `ButtonFormDemo.vue` demonstrate integration patterns. They must not be used as production components.

Before using a visual variant, verify that its styles are actually implemented in `Button.vue`. Declaring a variant in the component API does not guarantee that its visual appearance is complete.

### Customization and Evolution

The design system is a reusable foundation, not a mandatory visual identity.

- Adapt colors and typography through the existing tokens.
- Preserve shared components and customize their presentation through their supported configuration mechanisms.
- Extend an existing component when the new requirement belongs to its responsibility.
- Create a new component when a distinct visual responsibility cannot reasonably be handled by existing components.
- Avoid duplicating components or introducing visual dependencies without a concrete requirement.

The visual catalog should remain the reference for available resources and their demonstrable behavior.

**General rule:** Before creating a visual resource, locate its equivalent in the design system, verify its implementation, and reuse or extend it whenever appropriate.

## 3. Authentication (BFF → NORA)

VTAV-boilerplate-prod is used only for approved projects that run with a backend. Authentication always goes through VTAV's Backend-for-Frontend (BFF), which delegates to the NORA backend. There is no local or demonstration authentication.

**The core principle is simple: the browser talks only to the BFF; NORA is the authority.**

### Flow

```text
Browser (LoginForm) → /api/auth/* (BFF, server-side) → NORA
```

- The browser calls VTAV's internal endpoints under `/api/auth/*` from the same origin.
- The BFF delegates authentication to NORA and keeps NORA's access token on the server.
- The browser session is an HttpOnly cookie. Browser JavaScript never reads tokens.
- NORA owns users, roles, and permissions, and checks every data request again.
- `src/middleware.ts` rejects early: no session → `/login`, role not allowed → 403. This is UX and early rejection; NORA is the real security.

### Authentication Module

`src/modules/auth/` is a special module: it is the only one that creates and destroys the session. Other modules consume the session; they never manage it.

| File                        | Runs in | Responsibility                                                  |
| --------------------------- | ------- | --------------------------------------------------------------- |
| `types/auth.types.ts`       | Browser | `AuthCredentials`, `AuthUser`, `AuthSession`. Never tokens.     |
| `services/auth.api.ts`      | Browser | `login()`, `getSession()`, `logout()` against `/api/auth/*`.    |
| `composables/useSession.ts` | Browser | Session state, loading, and errors for the island that uses it. |
| `components/LoginForm.vue`  | Browser | Login and logout UI.                                            |
| `server/auth.nora.ts`       | Server  | Calls NORA `POST /auth/login`.                                  |
| `server/session.ts`         | Server  | Sets, reads, and clears the session cookie.                     |
| `server/route-access.ts`    | Server  | Which routes need a session and which roles.                    |

### Internal Endpoints

The browser consumes this contract. The BFF implements it; NORA's own contract defines what the BFF sends upstream.

| Endpoint                | Request                  | Response                                   |
| ----------------------- | ------------------------ | ------------------------------------------ |
| `POST /api/auth/login`  | `{ username, password }` | 200 `{ user }` \| 400 \| 401 \| 429 \| 503 |
| `GET /api/auth/session` | —                        | 200 `{ user }` \| 401                      |
| `POST /api/auth/logout` | —                        | 204                                        |

Writes to `/api/*` must send `Content-Type: application/json`; otherwise the BFF answers 415. The technical account of NORA cannot sign in through VTAV.

### Session

- The `nora_session` cookie is HttpOnly, `SameSite=Lax`, and `Secure` in production. It expires together with NORA's access token.
- `src/middleware.ts` sets `Astro.locals.user` (`displayName` and `role`, or `null`) on every on-demand route.
- VTAV reads the token claims without verifying the signature: they only drive the UI and early rejection. NORA verifies the token on every request.
- Signing out clears the cookie. The token itself remains valid in NORA until it expires.

### Protecting Routes

Add the page and its API routes to `src/modules/auth/server/route-access.ts`:

```ts
const ROUTE_ACCESS: readonly RouteAccess[] = [
  { path: "/tasks" },
  { path: "/api/tasks" },
  { path: "/admin", roles: ["admin"] },
];
```

Each rule also covers the routes below it. Protected pages need `export const prerender = false`: the build fails if a protected page is prerendered, because it would be published as a public file.

### Calling NORA from a Module

`src/server/nora.ts` is the only HTTP client to NORA. It adds the session token and the user IP, and returns `{ ok: true, data }` or `{ ok: false, status, message }`. A module calls it from its own `server/<domain>.nora.ts`, validates `data`, and translates it to its types. `src/modules/auth/server/auth.nora.ts` is the reference.

### NORA Backend Configuration

The BFF reaches NORA through server-only environment variables:

```env
NORA_API_URL=http://nora:3000
CLIENT_IP_HEADER=cf-connecting-ip
```

| Variable           | Required | Purpose                                                                                                                                                                   |
| ------------------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `NORA_API_URL`     | Yes      | NORA base URL on the internal network.                                                                                                                                    |
| `CLIENT_IP_HEADER` | No       | Header with the real user IP, so that NORA limits requests per user. Set it only when a proxy always overwrites that header: `cf-connecting-ip` behind Cloudflare Tunnel. |

They are declared in `env.schema` (`astro.config.mjs`) and read at runtime through `astro:env/server`. They must never use the `PUBLIC_` prefix or be read by browser-side code. NORA must include the address of the VTAV server in its `TRUST_PROXY`.

### Implementation Status

| Capability                              | Status      |
| --------------------------------------- | ----------- |
| Login UI and browser session client     | Implemented |
| Internal endpoints `/api/auth/*` (BFF)  | Implemented |
| HttpOnly session cookie management      | Implemented |
| Route protection in `src/middleware.ts` | Implemented |
| Authentication through NORA             | Implemented |
| Several projects on one NORA instance   | Pending     |

Update this table whenever these capabilities change. Never report a capability as implemented without code and verification.

### Growth Rules

1. The browser never talks to NORA and never sees access tokens.
2. Only `src/modules/auth/` creates or destroys the session.
3. Code under a `server/` folder is never imported from components, composables, or browser services.
4. Never disable Astro's `security.checkOrigin`; `/api/*` writes accept JSON only.
5. NORA validates every request; VTAV checks are early rejection, not authority.

### Target Architecture

The target folder structure for modules, the BFF (`src/modules/<domain>/server/`, `src/server/`, `src/middleware.ts`), and the authentication module is documented in `docs/architecture/vtav-prod-architecture.png` (editable source: `vtav-prod-architecture.excalidraw`).

## 4. Project Initialization and Customization

VTAV is designed to serve as a reusable foundation for independent projects.

Every project derived from VTAV must establish its own repository identity, application configuration, and product direction without inheriting unnecessary metadata or depending on the original template repository.

**The core principle is simple: inherit the foundation, establish your own identity.**

### Creating a Project from VTAV

The official method for creating a new project is GitHub's **Use this template** feature.

Generated repositories have independent Git histories, tags, and remotes. They do not inherit VTAV's commit history or repository connection.

Direct `git clone` remains available for developers contributing to VTAV itself.

### Project Customization

Every derived project must review and customize the following:

- `package.json`: Project name and initial version, defined according to the project's identity and release strategy.
- `astro.config.mjs`: Project-specific configuration, including explicitly allowed development hosts.
- `README.md`: Replace VTAV documentation with project-specific documentation and setup instructions.
- `AGENTS.md`: Review and adapt development instructions according to project requirements.
- `.env.example`: Review environment variables, retain only those required by the project, and document its own configuration.
- `src/pages/index.astro`: Replace the template homepage with the application's own homepage and initial content.
- `src/layouts/Layout.astro`: Adapt the document language, default page title, metadata, and initial theme according to the application.
- `src/styles/tokens.css`: Customize design tokens to establish the project's visual identity.
- `src/styles/fonts.css` and `src/assets/fonts/`: Review local fonts and adapt font declarations and typography tokens when necessary.

### Application Setup

Review the included examples, routes, and modules before starting development:

- Keep, adapt, or remove the design system catalog according to project needs.
- Replace VTAV-specific branding, metadata, and demonstration content.
- Review demonstration components and module examples in their existing directories. Keep them as implementation references or remove them when no longer useful.
- Adapt configuration and implementation references that explicitly depend on VTAV.
- Review the login page branding and the server-only NORA configuration.
- Never expose private credentials or secrets through public environment variables.

Demonstration examples remain alongside their corresponding components and modules to make their evolution and scalability easier to observe.

Every derived project runs with the BFF, NORA, and its own database. Do not assume other optional integrations are available.

Do not remove reusable functionality simply because it originated in VTAV.

### Reusability Rules

1. Preserve the architectural foundation unless project requirements justify changes.
2. Reuse and extend existing components before creating duplicates.
3. Customize design tokens and typography instead of duplicating the design system.
4. Keep project-specific functionality within its appropriate modules.
5. Remove unused examples and dependencies when they are no longer needed.
6. Never retain VTAV-specific metadata, identifiers, branding, or configuration unintentionally.

**VTAV provides the foundation; each derived project owns its identity, configuration, and evolution.**

### Versioning and Releases

VTAV follows a release-based versioning strategy.

- `package.json` defines the current project version.
- Git tags identify formal releases using the `v` prefix followed by the corresponding package version.
- The package version and Git release tag must match.
- Commit messages describe individual development changes, milestones, or internal project states. They do not determine the project's released version.
- Development pauses, resumptions, or changes in project scope do not require rewriting historical commits or tags.
- Release notes must accurately describe the functionality implemented and verified in each release.

A new release must update the package version and create its corresponding Git tag as part of the same release process.

## Development Commands

Run all commands from the project root using pnpm.

| Command             | Purpose                                            |
| ------------------- | -------------------------------------------------- |
| `pnpm dev`          | Start the development server.                      |
| `pnpm build`        | Generate the production build.                     |
| `pnpm preview`      | Preview the production build.                      |
| `pnpm start`        | Start the production build with graceful shutdown. |
| `pnpm check`        | Validate Astro and Vue TypeScript diagnostics.     |
| `pnpm format`       | Format project files with Prettier.                |
| `pnpm format:check` | Verify formatting without modifying files.         |

Run `pnpm check`, `pnpm format:check`, and `pnpm build` before promoting changes into a release.

To sign in during development, copy `.env.example` to `.env` and run NORA with its database. See NORA's README to create the first administrator.

## Deployment

VTAV runs as a Node.js server. The `Dockerfile` builds the project and starts it on port 4321 with `server.mjs`, which finishes active requests on `SIGTERM`:

```bash
docker build -t vtav .
docker run -p 4321:4321 -e NORA_API_URL=http://nora:3000 vtav
```

- `NORA_API_URL` and `CLIENT_IP_HEADER` are runtime variables: they are not needed to build the image.
- Serve VTAV through HTTPS: browsers do not store the session cookie otherwise, except on `localhost`.
- Publish only VTAV. NORA and PostgreSQL stay on the internal network.

## Project Status and Roadmap

Derived projects track their status, implementation progress, pending work, and milestones in `docs/ROADMAP.md`, the single source of truth for project planning and progress. The boilerplate itself does not keep its roadmap inside this repository.

Keep this README focused on project architecture, setup, development guidelines, and customization. Do not duplicate implementation status or pending task lists here.

Projects derived from VTAV should maintain their own `docs/ROADMAP.md`, adapted to their requirements and development goals.

### Comments in Astro Components

- Use JavaScript-style comments (`{/* ... */}`) for development-only comments inside Astro component templates.
- Use JavaScript comments (`//` or `/* ... */`) inside component frontmatter.
- Avoid HTML comments (`<!-- ... -->`) for internal development notes, as they are included in the generated HTML and exposed in the browser DOM.
- Keep internal comments concise and written in English to maintain consistency across derived projects.
