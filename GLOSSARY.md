# famiglia

A set of agent skills and the working rules that drive them, shipped as one repo and plugin.

## Language

**Finished unit of work**:
A change that has passed its gate, been committed, opened as a PR and reviewed when code changed. It includes the merge only when the user or their rules ask for it, and never the deploy.
_Avoid_: Done, shipped

**Own skill**:
A skill written and edited in this repo, not listed in `vendor.json`.
_Avoid_: Our skill, custom skill

**Vendored skill**:
A byte-for-byte copy of a third-party skill, pinned in `vendor.json` and never edited here.
_Avoid_: Bundled skill, external skill

**Orchestrator skill**:
A skill whose steps call other skills in a fixed order, such as `dev-flow`, `commit-gate` or `ui-flow`. The skills it calls are its chain.
_Avoid_: Flow, meta-skill
