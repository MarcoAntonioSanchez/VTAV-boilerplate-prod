FROM node:24-slim AS base

WORKDIR /app

RUN corepack enable

COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./

FROM base AS build

RUN pnpm install --frozen-lockfile

COPY . .
RUN pnpm build

FROM base AS production

RUN pnpm install --prod --frozen-lockfile

COPY --from=build /app/dist ./dist
COPY server.mjs ./

ENV NODE_ENV=production HOST=0.0.0.0 PORT=4321

USER node
EXPOSE 4321

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s \
  CMD ["node", "-e", "fetch(`http://127.0.0.1:${process.env.PORT}/login`).then((r) => process.exit(r.ok ? 0 : 1), () => process.exit(1))"]

CMD ["node", "server.mjs"]
