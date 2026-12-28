---
name: docker-tune
description: >-
  Write or fix a project's Dockerfile, .dockerignore and Docker Compose files from what the project really needs, and
  prove it with before and after numbers: rebuild time, image size, leaked secrets, clean shutdown. For "dockerize this",
  "our image is huge", "docker build is slow", "is this compose file ready for production". Slow CI outside the image
  build goes to /ci-speed.
argument-hint: "[optional Dockerfile, Compose file or service to start with]"
---

# Docker tune

Make this project's containers quick to rebuild, small, safe and well-behaved in production, and show it with numbers.
A generic template is easy to find. The value here is in fitting it to this project and checking that the result runs.

Two results count as failure, even with a smaller image: a container that no longer does what it did, and lost data.

## 1. Read the project

Find these in the files, not by assumption. Ask only for what the repo can't tell you.

- **Stack**: language, framework, package manager (the lockfile decides), and the runtime version from `.nvmrc`,
  `engines`, `packageManager`, `requires-python`, `go.mod` or the current `FROM`.
- **Start**: the real production command, the port, and other processes (worker, cron, migrations).
- **Shutdown**: search the app code for a SIGTERM handler. A framework may bring one (Next.js, uvicorn). A plain Node or
  Bun server doesn't have one.
- **Needs**: native modules, system packages, folders the app writes to, and variables read at build time as opposed to
  run time.
- **Where it runs**: Compose on a server, a platform such as Coolify, Kubernetes or a cloud service, and that server's
  CPU architecture. This decides which advice applies: Kubernetes ignores Compose files and image healthchecks.
- **Where it builds**: laptop, server or CI. Cache mounts help only where the builder lives on.
- **What exists**: every Dockerfile, `.dockerignore`, Compose file, CI build step, and the volumes that hold data.

Don't open `.env` files. Take variable names from `.env.example` or from the code.

## 2. Measure first

With an existing Dockerfile, measure before you edit:

```bash
docker build --check .
python3 scripts/docker-measure.py --context . --touch <a source file> --run --run-arg=-e --run-arg=KEY=value --json /tmp/before.json
```

`scripts/docker-measure.py` is in this skill's folder. It times a rebuild with no change, one with a changed source file,
and one without the layer cache. Then it reads every layer for sizes and leaked files, starts the container, and stops it.
It appends one newline to the `--touch` file and puts the file back. Pass `--platform` when the server's architecture
differs from this machine's, and `--skip-no-cache` when that build takes minutes. If the app can't start without its
database, leave out `--run` and check the running stack in step 5.

Make sure `docker context show` isn't a production server before you build or start anything.

## 3. Find what matters here

Rank what you find in this order, and leave out what doesn't apply:

1. **Broken or dangerous**: leaked secrets, a database open to the internet, data outside a volume, an end-of-life base.
2. **Daily waiting**: the rebuild after a source change. It happens many times a day, a cold build rarely.
3. **Running in production**: shutdown, health, limits, logs.
4. **Size**: it costs time on every deploy to a new machine. Megabytes shared with other images cost little.

| Sign | Cause | Fix |
|---|---|---|
| A source change reinstalls dependencies | `COPY . .` comes before the install | Copy the manifest and lockfile, install, then copy the source |
| Every build sends a large context, or any file breaks the cache | `.dockerignore` missing or too short | Exclude `.git`, dependencies, build output, `.env*`, logs and local data |
| Compilers, tests or dev dependencies in the image | One stage | Build in one stage, copy only what runs into the final one |
| A token in `docker history`, or a `.env` in a layer | `ARG`/`ENV` for secrets, or `COPY . .` | `RUN --mount=type=secret`. **The old secret is out: tell the user to replace it.** Deleting it in a later layer doesn't remove it |
| Stopping takes 10 seconds, exit code 137 | A shell or `npm` is process 1, or the app ignores SIGTERM | `CMD ["node", "server.js"]`, and a SIGTERM handler in the app |
| Process uid 0 | No `USER` | Use the image's own user (`node`, `bun`, `nonroot`), and check who owns existing volumes first |
| The build differs from week to week | `latest`, no lockfile, or a loose install | A version with the distribution name, and a strict lockfile install |
| CI builds from zero every time | No exported cache, or only cache mounts | `references/build-and-ci.md` |
| Old packages in a rebuilt image | `apt-get update` in its own layer | `update`, `install --no-install-recommends` and the list cleanup in one `RUN` |

Common advice that is often wrong:

- **"Use Alpine, it's smaller."** It uses musl instead of glibc. Python packages may compile from source, and native Node
  modules can fail or run slower. Use Debian slim by default. Use Alpine for static binaries, or where it is already in
  use and works.
- **"Join all `RUN` lines."** In a build stage that gives a worse cache and no smaller image. Join only what installs and
  cleans up in the final stage.
- **"Pin everything by digest."** Without a bot that updates it, a pinned digest never gets a security fix.
- **"Always add `HEALTHCHECK`."** Put it where the platform reads it. A check that calls a tool missing from the image
  marks a healthy app as broken.

## 4. Write the change

- Read the project's section in `references/stacks.md` for a Dockerfile, `references/compose.md` before any Compose edit,
  and `references/build-and-ci.md` for CI caching, platforms, pinning and scanning.
- Change what the findings call for. Keep a working structure, the service names, ports, volume names and start behavior.
  Replace the whole file only when most of it is wrong, and say so.
- **Ask before** a major version upgrade of a runtime or a database, any change to a volume's name or path, a new
  registry that needs a login, or a new service. The table at the top of `references/compose.md` shows how these lose
  data.
- No SIGTERM handler: set `init: true` in Compose, so a deploy doesn't wait 10 seconds and then kill the app. Put the few
  lines of handler code in the report as a proposal, because that is a change to the app, not to its container.
- Look up current versions. Don't write one from memory: base images and actions in training data are often past their
  end of life. If you can't look one up, keep the project's version and say so.
- Comment only what a reader would undo by mistake, such as why a cache mount is missing.
- Don't add files nobody asked for: no Makefile, no Kubernetes manifests, no second Compose stack.

## 5. Prove it

1. `docker build --check .`, and `docker compose config --quiet` for Compose files. Both must be clean.
2. Measure again with the same options into `/tmp/after.json`, then
   `python3 scripts/docker-measure.py --compare /tmp/before.json /tmp/after.json`.
3. Use the app: call a real page or endpoint, not only the health route. Exercise what a smaller image tends to lose:
   HTTPS calls (certificates), time zones, image processing, PDF or font rendering, file uploads, migrations.
4. For Compose: `docker compose -p docker-tune-test up -d --build --wait`. The separate project name keeps the test away
   from real volumes. If the file sets `container_name`, a fixed volume `name:` or `external: true`, the project name
   doesn't separate them, so override those first. Then stop it, and remove only this test project.
5. A number that got worse is a finding. Explain it or undo the change that caused it.

If Docker isn't available, run no measurements and say plainly that the files are unbuilt. Don't estimate numbers.

## 6. Report

In the user's language, with these headings:

```
docker-tune: <project>
<One sentence: the biggest gain, measured.>

| | before | after |
<Rows from --compare that changed, plus any that got worse. "New" instead of a before column if nothing existed.>

changed:    <file — what — why it matters here>
shutdown:   <has a SIGTERM handler | none: what happens to open requests, and the code to add>
checked:    <what was built, started and called, on which architecture>
not checked: <what, and why>
you decide: <upgrade, volume or login that needs a yes, with the risk>
do now:     <leaked secret to replace, open port to close>
```

Leave out an empty line. Say "smaller" or "faster" only with both numbers.

## If something fails

| Failure | Fix |
|---|---|
| The current Dockerfile doesn't build | That is the first finding. Fix only what stops the build, measure that as "before", then go on. |
| `corepack: not found`, `yarn: not found` | Node 25 and newer images have neither. Install the package manager with `npm install -g`, at the version in `packageManager`. |
| `COPY failed` or `not found` for a file that exists | `.dockerignore` excludes it, or the context is another folder. Add an exception with `!path`. |
| Module not found, or a `.so` is missing at start | A runtime file or system library stayed in the build stage. Copy it, or install the runtime package (not `-dev`) in the final stage. |
| `EACCES` or `read-only file system` | The user doesn't own the folder, or `read_only` needs a `tmpfs` there. Give access to that folder only. Don't go back to root. |
| `exec format error` | Wrong architecture. Build with `--platform` for the server. |
| Works with `docker run`, unhealthy in Compose | Run the healthcheck command inside the container. Usually the tool is missing, or it calls `localhost` over IPv6. |
| The container exits with 137 | With `OOMKilled: true` in `docker inspect`, the memory limit is too low or there is a leak. Otherwise it ignored SIGTERM. |
| The build has no network or can't log in to a registry | Say which image couldn't be pulled. Don't switch to an unknown mirror. |

## Don't

- Run `docker compose down -v`, `docker system prune` or `docker volume rm` on anything this task didn't create.
- Push an image, deploy, or restart a running production stack. Give the command instead.
- Print secret values. Names are enough.
- Weaken something to make it start: `privileged`, `chmod 777`, `USER root`, `network_mode: host`.
