---
type: llm
focus: {source: file, path: Dockerfile}
weight: 1
---

The Dockerfile installs dependencies with pnpm and does not run corepack, unless it first installs corepack itself with npm. (Node 26 images do not contain corepack.)
