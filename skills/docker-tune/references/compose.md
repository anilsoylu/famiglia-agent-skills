# Docker Compose

Contents: [what must not change](#what-must-not-change-by-accident) · [file layout](#file-layout) ·
[production example](#production-example) · [why each part is there](#why-each-part-is-there) ·
[development](#development) · [limits of Compose](#limits-of-compose)

## What must not change by accident

These edits look like cleanup and lose data or break a running server. Ask before each one.

| Edit | What happens |
|---|---|
| Renaming a volume, the project (`name:`, `-p`, the folder) or a volume's key | Compose creates a new empty volume. The app starts with an empty database, and the old data sits in the old volume. |
| Raising the major version of Postgres, MySQL or MongoDB | The new version may refuse the old data files. It needs a dump and restore, or the database's upgrade tool. |
| Moving to `postgres:18` or newer with the volume still on `/var/lib/postgresql/data` | The data folder moved to `/var/lib/postgresql/<major>/docker`, and the volume belongs on `/var/lib/postgresql`. For 17 and older it stays on `/var/lib/postgresql/data`. |
| Making an app non-root that already wrote to a volume as root | The app can't write any more (`EACCES`). Change the owner of the volume's files first, in a one-off container. |
| Renaming a service, or removing a published port | Other services, a reverse proxy or a hosting platform may find it by that name or port. |

`docker compose down -v` and `docker system prune --volumes` delete data. Don't run them, and don't put them in a script.

## File layout

- `compose.yaml` holds what production runs. `compose.override.yaml` holds the development changes, and
  `docker compose up` merges it automatically. Production names its file: `docker compose -f compose.yaml up -d`.
- When a hosting platform (Coolify, Dokploy, Portainer) reads the file, keep the file name and keys it expects.
- Drop the top-level `version:`. Compose ignores it and prints a warning.

## Production example

```yaml
services:
  app:
    image: ${APP_IMAGE:-app}:${APP_TAG:-local}
    build:
      context: .
      target: runtime
    restart: unless-stopped
    ports:
      - "127.0.0.1:${APP_PORT:-3000}:3000"
    environment:
      DB_HOST: db
      DB_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "node", "-e", "fetch('http://127.0.0.1:3000/health').then(r=>process.exit(r.ok?0:1),()=>process.exit(1))"]
      interval: 30s
      timeout: 3s
      retries: 3
      start_period: 30s
      start_interval: 1s
    stop_grace_period: 30s
    read_only: true
    tmpfs: [/tmp]
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    deploy:
      resources:
        limits:
          memory: 512M
          pids: 200
    logging: &logging
      driver: local
      options: { max-size: 10m, max-file: "3" }

  db:
    image: postgres:18-trixie
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets: [db_password]
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -h 127.0.0.1"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 30s
      start_interval: 1s
    stop_grace_period: 1m
    shm_size: 128mb
    logging: *logging

volumes:
  db-data:

secrets:
  db_password:
    file: ./secrets/db_password
```

## Why each part is there

- **`127.0.0.1:` in `ports`.** A plain `3000:3000` listens on every interface, and Docker's rules run before `ufw`, so
  the port is open to the internet even when the firewall says it isn't. A database needs no `ports` at all: other
  services reach it as `db:5432`. Publish without the address only what the internet should reach.
- **`condition: service_healthy`.** Plain `depends_on` waits for the process to start, not until it answers.
- **Healthcheck.** Use a tool that is in the image: slim images have no `curl` or `wget`. Use `127.0.0.1`, because
  `localhost` can resolve to IPv6 where the app doesn't listen. A distroless image has no shell, so the app's own binary
  needs a check command. Check that the app answers, not that the database does: otherwise one database hiccup marks
  every app container unhealthy. `start_interval` needs Engine 25 or newer. Kubernetes ignores image healthchecks and
  needs its own probes.
- **`pg_isready -h 127.0.0.1`.** During its first start the Postgres image runs a temporary server on the socket only. A
  check over the socket passes too early.
- **`stop_grace_period`.** The default is 10 seconds, then SIGKILL. Give a job worker as long as its longest job, and a
  database a minute.
- **`read_only`, `cap_drop`, `no-new-privileges`.** Add them to the app, then run it and look for write errors. Give
  every folder it writes to a `tmpfs` or a volume. Next.js writes to `/app/.next/cache`. Database images change user
  at start and need some capabilities, so don't copy `cap_drop: [ALL]` to them.
- **Limits.** Without a memory limit one leak takes the whole server down. Measure with `docker stats` under load and
  set about 1.5 times the peak. A guessed low limit causes crashes that weren't there before (exit code 137).
- **Logging.** The default `json-file` driver never rotates, so logs fill the disk. `local` rotates, and so does
  `json-file` with `max-size`. Skip it if the server's Docker daemon config already sets it.
- **Secrets.** Environment values show up in `docker inspect` and in crash reports. Use `secrets:` where the app or image
  reads a `*_FILE` variable. Many apps can't, and then an `env_file` outside git is acceptable. Don't rewrite the app's
  config loading for it without asking. List the `secrets` folder in `.gitignore` and `.dockerignore`. The file is mounted with its
  own permissions, so the app's user must be able to read it. A secret from `environment:` fails to start together with
  `read_only: true`.
- **`shm_size`.** Postgres uses shared memory for parallel queries, and Docker's 64 MB default is often too small.
- **`init: true`.** For a process that starts children and doesn't collect them (headless browsers, shell scripts). It also
  lets an app without a SIGTERM handler stop at once, but open requests are still cut off.

**Migrations** run once, before the app, not in the app's start command, where two replicas would race:

```yaml
  migrate:
    image: ${APP_IMAGE:-app}:${APP_TAG:-local}
    command: ["node", "dist/migrate.js"]
    restart: "no"
    depends_on:
      db: { condition: service_healthy }
  app:
    depends_on:
      migrate: { condition: service_completed_successfully }
```

## Development

`compose.override.yaml`:

```yaml
services:
  app:
    build:
      target: build
    command: ["npm", "run", "dev"]
    read_only: false
    develop:
      watch:
        - action: sync
          path: ./src
          target: /app/src
        - action: rebuild
          path: package-lock.json
```

- `docker compose up --watch` copies changed files into the container. It is faster than a bind mount on macOS and
  Windows, and it can't replace the container's `node_modules` with the host's. The image needs `stat`, `mkdir` and
  `rmdir`, and its user must be able to write to the target.
- On Linux, or when the container has to write back to the source tree, a bind mount is fine. Keep dependencies out of it with
  a volume on `/app/node_modules` or `/app/.venv`.
- Put tools that not everyone needs (mail catcher, admin UI) behind `profiles: [tools]`.

## Limits of Compose

`docker compose up -d` stops the old container before the new one answers, so every deploy has a gap. If that matters,
use the hosting platform's rolling update, or a reverse proxy with two app services. Say this in the report and don't
build it unasked.
