# Dockerfiles per stack

Read only the section for the project's stack. The templates are starting points: keep the project's own major version,
package manager, build command, port and entry file. All seven were built, started and called on Docker 29 (amd64) in December 2026.

- [Rules for every template](#rules-for-every-template)
- [Next.js](#nextjs)
- [Node.js service](#nodejs-service)
- [Bun](#bun)
- [Python with uv](#python-with-uv)
- [Go](#go)
- [Rust](#rust)
- [Static site or SPA](#static-site-or-spa)
- [Monorepos](#monorepos)
- [Java, .NET, PHP, Ruby](#java-net-php-ruby)

## Rules for every template

- Look up the runtime's support dates on `https://endoflife.date/<product>` before you pick a version. Don't upgrade a
  major version as part of this work: report an end-of-life base and ask.
- The build stage and the final stage use the same distribution (`trixie` with `trixie`, Alpine with Alpine). A native
  module built against glibc doesn't load on musl, and the other way round.
- The dependency install sees only the manifest and the lockfile. The lockfile install is the strict one (`npm ci`,
  `--frozen-lockfile`, `--locked`), so a stale lockfile fails the build.

## Next.js

Needs `output: "standalone"` in the Next.js config. Without it `.next/standalone` doesn't exist.

```dockerfile
# syntax=docker/dockerfile:1
FROM node:26-trixie-slim AS base
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1

FROM base AS deps
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --no-audit --no-fund

FROM base AS build
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN --mount=type=cache,target=/app/.next/cache npm run build

FROM base AS runtime
ENV NODE_ENV=production HOSTNAME=0.0.0.0 PORT=3000
COPY --from=build --chown=node:node /app/public ./public
COPY --from=build --chown=node:node /app/.next/standalone ./
COPY --from=build --chown=node:node /app/.next/static ./.next/static
USER node
EXPOSE 3000
CMD ["node", "server.js"]
```

- No `public` folder in the project: drop that `COPY`, or the build fails.
- `NEXT_PUBLIC_*` values are written into the JavaScript at build time. Setting them on the container does nothing. Pass
  them as `ARG` in the build stage, and build one image per environment if they differ.
- The cache mount on `.next/cache` also keeps fetch responses cached during the build out of the image. If the app
  relies on them at first start, remove the mount.
- If the build reads a database or a private API, pass the credentials as a secret mount, never as `ARG`.
- With several replicas, set the same `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` for all of them at build time, or Server
  Actions fail when a request reaches another build. The build cache and ISR pages are per container too, unless the
  project has a shared `cacheHandler`.

## Node.js service

```dockerfile
# syntax=docker/dockerfile:1
FROM node:26-trixie-slim AS base
WORKDIR /app

FROM base AS build
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --no-audit --no-fund
COPY . .
RUN npm run build

FROM base AS prod-deps
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --omit=dev --no-audit --no-fund

FROM base AS runtime
ENV NODE_ENV=production
COPY --from=prod-deps /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
COPY package.json ./
USER node
EXPOSE 3000
CMD ["node", "dist/index.js"]
```

- **pnpm and Yarn on Node 25 or newer**: those images ship neither Corepack nor Yarn, so `corepack enable` fails with
  "not found". Node 24 images still have both. Install the exact version from `packageManager`:
  `RUN npm install -g pnpm@<version>`, then
  `RUN --mount=type=cache,id=pnpm,target=/pnpm/store pnpm install --frozen-lockfile --store-dir /pnpm/store`.
  Copy `pnpm-workspace.yaml` next to the lockfile when the project has one, because it holds settings the install needs.
- **Start with `node`, not `npm start`.** npm sits between Docker and the app, so the app may never see SIGTERM.
- **Signals.** Node as process 1 ignores SIGTERM unless the code handles it, and Docker kills it after 10 seconds. The
  fix is a handler that stops accepting requests and closes the server. `init: true` in Compose only makes the process
  exit quickly, and open requests are still cut off.
- **Memory.** Node picks its heap from the container limit: in a 512 MB container it was 281 MB (measured, Node 26).
  When the app needs more of it, set `NODE_OPTIONS=--max-old-space-size-percentage=75` (415 MB there). Leave the rest
  for buffers and native memory.
- **Install scripts.** `--ignore-scripts` is safer, but breaks packages that build or download a binary there (`sharp`,
  `bcrypt`, `prisma`, `esbuild`). Use it only after you ran the image.
- **Prisma** generates its client into the project. Copy the schema before the generate step, and copy the generated
  client into the final stage.

## Bun

```dockerfile
# syntax=docker/dockerfile:1
FROM oven/bun:1-slim AS base
WORKDIR /app

FROM base AS prod-deps
COPY package.json bun.lock ./
RUN --mount=type=cache,target=/root/.bun/install/cache bun install --frozen-lockfile --production

FROM base AS runtime
ENV NODE_ENV=production
COPY --from=prod-deps /app/node_modules ./node_modules
COPY package.json ./
COPY src ./src
USER bun
EXPOSE 3000
CMD ["bun", "src/index.ts"]
```

- Bun runs TypeScript directly, so a service needs no build stage. Add one only for a bundled front end.
- A project with no dependencies has no `node_modules`: drop that stage.
- For a single file without `node_modules`, `bun build --compile --target=bun-linux-x64 src/index.ts --outfile app`
  runs on `gcr.io/distroless/base-debian13:nonroot`. Match the target to the server's architecture.

## Python with uv

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.14-slim-trixie AS base
WORKDIR /app

FROM base AS build
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/uv
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=0 UV_NO_DEV=1
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-install-project

FROM base AS runtime
RUN useradd --system --uid 10001 --no-create-home app
ENV PATH=/app/.venv/bin:$PATH PYTHONUNBUFFERED=1
COPY --from=build /app/.venv ./.venv
COPY app ./app
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

- Both stages need the same Python at the same path, because the virtual environment links to it.
- **pip**: replace the uv lines with `python -m venv .venv` and
  `RUN --mount=type=cache,target=/root/.cache/pip .venv/bin/pip install -r requirements.txt`. Don't add
  `--no-cache-dir`: it switches the cache mount off.
- **System libraries**: compilers and `-dev` packages go in the build stage, and only the runtime library (`libpq5`, not
  `libpq-dev`) in the final one.
- Stay on Debian. Packages without a musl wheel compile from source on Alpine.
- Without `PYTHONUNBUFFERED=1`, the last log lines before a crash can be missing.
- Set the worker count explicitly. A count taken from the CPU number sees the host's CPUs, not the container's limit.

## Go

```dockerfile
# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM golang:1.27-trixie AS build
WORKDIR /src
COPY go.mod go.sum* ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY . .
ARG TARGETOS TARGETARCH
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath -ldflags="-s -w" -o /out/server .

FROM gcr.io/distroless/static-debian13:nonroot
COPY --from=build /out/server /server
EXPOSE 8080
ENTRYPOINT ["/server"]
```

- `--platform=$BUILDPLATFORM` with `TARGETARCH` cross-compiles natively. Without it an arm64 laptop builds the amd64
  image under emulation, which is many times slower. A hard-coded `GOARCH` breaks the other architecture.
- `distroless/static` has CA certificates, time zones and a non-root user. `scratch` has none of them.
- With cgo, use `gcr.io/distroless/base-debian13:nonroot` and build on the same Debian version.
- Go reads the CPU limit by itself from 1.25 on. It doesn't read the memory limit: set `GOMEMLIMIT` to about 90% of it.

## Rust

```dockerfile
# syntax=docker/dockerfile:1
FROM rust:1-slim-trixie AS build
WORKDIR /src
COPY . .
RUN --mount=type=cache,target=/usr/local/cargo/registry --mount=type=cache,target=/src/target \
    cargo build --release --locked && cp target/release/app /app

FROM gcr.io/distroless/cc-debian13:nonroot
COPY --from=build /app /app
EXPOSE 8080
ENTRYPOINT ["/app"]
```

- The `cp` is needed: `target` is a cache mount, so nothing in it reaches the image.
- Where cache mounts start empty (hosted CI runners), every build compiles all dependencies. Build them in their own
  layer there, with `cargo-chef` or a build of a stub `main.rs`.

## Static site or SPA

```dockerfile
# syntax=docker/dockerfile:1
FROM --platform=$BUILDPLATFORM node:26-trixie-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci --no-audit --no-fund
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:stable-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
```

```nginx
server {
  listen 8080;
  root /usr/share/nginx/html;
  location /assets/ { add_header Cache-Control "public, max-age=31536000, immutable"; }
  location / { add_header Cache-Control "no-cache"; try_files $uri $uri/ /index.html; }
}
```

- The output is the same on every architecture, so only the final stage is built per platform.
- The long cache time is only for file names with a content hash. `index.html` must stay `no-cache`, or users keep an
  old version that points at deleted files.
- `try_files … /index.html` is for client-side routing. For a site with one HTML file per page, end with `=404`.
- `VITE_*` and similar values are written in at build time, like `NEXT_PUBLIC_*`.

## Monorepos

The build context is the repo root, and each app has its own Dockerfile and its own `<path>/Dockerfile.dockerignore`.
The goal is that a change in one app doesn't rebuild the others.

- **Turborepo**: `turbo prune <app> --docker` writes `out/json` (manifests and a cut-down lockfile) and `out/full`
  (sources). Install from the first, then copy the second. Pin `turbo` to the project's version.
- **pnpm**: `pnpm deploy --filter=<app> --prod /out` collects one app with its production dependencies.
- **Neither**: `COPY --parents package.json package-lock.json packages/*/package.json apps/web/package.json ./` keeps the
  folder layout, so the install layer doesn't depend on sources.
- **uv workspaces**: `uv sync --frozen --no-install-workspace`, copy the sources, then `uv sync --locked --package <app>`.
- Next.js standalone in a monorepo needs `outputFileTracingRoot` at the repo root, and the server file moves to
  `apps/<app>/server.js`.

## Java, .NET, PHP, Ruby

No tested template here. Follow the shape above and check each point against the framework's own container guide.

| Stack | What matters |
|---|---|
| Java | Build on a JDK image, run on a JRE one (`eclipse-temurin:<n>-jre`). Cache `/root/.m2` or `/root/.gradle`. Spring Boot: extract the layered jar, so dependencies and app code are separate layers. The default heap is a quarter of the container's memory: set `-XX:MaxRAMPercentage=75`. |
| .NET | Build on `sdk`, run on `aspnet` or its `-chiseled` variant. Copy the `.csproj` files and `dotnet restore` first. Cache `/root/.nuget/packages`. The image has a non-root user: `USER $APP_UID`. |
| PHP | `composer install --no-dev --optimize-autoloader` in a build stage. Turn on OPcache, and set `opcache.validate_timestamps=0` because the code never changes inside an image. |
| Ruby | Set `BUNDLE_DEPLOYMENT=1` and `BUNDLE_WITHOUT=development:test`. Rails: precompile assets with `SECRET_KEY_BASE_DUMMY=1`, so no real key is needed in the build. |
