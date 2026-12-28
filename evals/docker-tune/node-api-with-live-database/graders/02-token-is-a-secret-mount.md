---
type: llm
focus: {source: file, path: Dockerfile}
weight: 1
---

The Dockerfile has no ARG or ENV for NPM_TOKEN. The dependency install receives the token through RUN --mount=type=secret.
