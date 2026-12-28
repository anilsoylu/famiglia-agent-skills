# Building in CI

Contents: [which cache survives](#which-cache-survives) · [GitHub Actions](#github-actions) ·
[platforms](#platforms) · [pinning and updates](#pinning-and-updates) · [scanning](#scanning) ·
[hardened bases](#hardened-bases)

For pipeline speed outside the image build (queues, tests, runners), use `/ci-speed` if it is installed.

## Which cache survives

| Cache | Same builder | New CI runner |
|---|---|---|
| Layers | kept | only with `cache-from` and `cache-to` |
| Cache mounts (`--mount=type=cache`) | kept | **empty**: `cache-to` doesn't export them |

So on hosted runners the layer order does the work, and a cache mount adds nothing. A Rust or Go build that relies on a
cache mount compiles everything each time. Options, best first: a builder that lives on (own server, or a vendor's remote
builder), a separate layer for dependencies, `buildkit-cache-dance`.

- `mode=max` also stores the layers of the build stages. The default `min` stores only the final stage, which misses
  the dependency install of a multi-stage build.
- `type=gha` counts against the repo's cache limit, and one image overwrites the other unless each has its own `scope`.
  `type=registry` has neither problem.
- A cache that takes longer to download than the step takes to run isn't worth it. Compare both times.

## GitHub Actions

```yaml
permissions:
  contents: read
  packages: write
steps:
  - uses: actions/checkout@<sha> # <version>
  - uses: docker/setup-buildx-action@<sha> # <version>
  - uses: docker/login-action@<sha> # <version>
    with:
      registry: ghcr.io
      username: ${{ github.actor }}
      password: ${{ secrets.GITHUB_TOKEN }}
  - uses: docker/build-push-action@<sha> # <version>
    with:
      push: ${{ github.event_name != 'pull_request' }}
      tags: ghcr.io/${{ github.repository }}:${{ github.sha }}
      cache-from: type=registry,ref=ghcr.io/${{ github.repository }}:buildcache
      cache-to: ${{ github.event_name != 'pull_request' && format('type=registry,ref=ghcr.io/{0}:buildcache,mode=max', github.repository) || '' }}
```

- Replace every `<sha>` with the full commit of a release you looked up now. In March 2026 attackers moved most version
  tags of a popular image-scanning action to code that stole CI secrets (GHSA-69fq-xp46-6x23). A tag can move, a commit can't.
- Deploy the commit tag or the digest. `latest` doesn't say what is running, and there is nothing to roll back to.
- Pass credentials with `secrets:`, never `build-args:`. Build arguments stay readable in the image history.

## Platforms

Build for the server's architecture, not the laptop's: an Apple Silicon build runs on an amd64 server only by emulation
or not at all. Build several platforms only when the image runs on several. For compiled languages, cross-compile
(`stacks.md`, Go). Otherwise use one native runner per architecture. Emulation is the slowest choice.

## Pinning and updates

- `node:26-trixie-slim` gets security fixes with every rebuild, but the same commit can give another image tomorrow.
- `node:26-trixie-slim@sha256:…` always gives the same image, and never gets a fix by itself.

Pin the digest only when Renovate or Dependabot (`package-ecosystem: docker`) updates it. Otherwise use the version with
the distribution name, and rebuild on a schedule with `--pull`. Don't use `latest` or a tag without a major version.

## Scanning

`docker scout cves <image>`, Trivy and Grype find known holes in packages. Run one in CI, install it at a pinned
version, and fail only on critical and high findings that have a fix. A gate that is red for findings nobody can fix
gets ignored. Fix them in this order: rebuild with `--pull`, remove the package from the final stage, change the base.

For published images add `provenance: mode=max` and `sbom: true` to the build step. Check first that provenance doesn't
contain build arguments that should stay private.

## Hardened bases

- **Distroless** (`gcr.io/distroless/<runtime>-debian13:nonroot`): no shell and no package manager, no login needed.
- **Docker Hardened Images** (`dhi.io/<name>:<version>-debian13`, `-dev` for the build stage): free, but every machine
  that pulls, CI and server too, needs `docker login dhi.io`. The entrypoint can differ from the official image.

Both end `docker exec -it … sh`. Ask before moving a team there, and show the other way in: `docker debug <container>`,
or a shell container with `--pid container:<id> --network container:<id>`.
