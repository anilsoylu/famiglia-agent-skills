---
name: ultimate-audit
description: >-
  Full-codebase audit that also implements the fixes: performance, database, frontend, reliability, Docker, code
  reduction, property-based tests and invariants, measured before and after with exact parity. For "ultimate audit",
  "audit and optimize the entire codebase". A live app that needs a plan to approve first goes to /live-app-audit,
  one slow routine to /optimize.
argument-hint: "[optional area or known complaint to start with]"
---

# Ultimate audit

The whole brief is in `references/prompt.md`. It is the owner's text, word for word, and it is the instruction to
follow. This page only says how to load it.

1. Read `references/prompt.md` from the first line to the last, all 21 sections and the execution order. If your tool
   returns it in parts, keep reading until the end. Don't work from a summary of it.
2. Load the three skills its section 1 names. They ship with this one, in the folders next to it: `live-app-audit`,
   `optimize` and `docker-tune`. In Claude Code they are `/famiglia:<name>`; in other agents, open each folder's
   SKILL.md and its references.
3. Carry out the brief as written, in its execution order. If the user named an area or a complaint, start there, then
   cover the rest.
4. After a context reset, read `references/prompt.md` again, then continue from the checklist its section 20 asks for.

## If something fails

| Failure | Fix |
|---|---|
| A skill from section 1 isn't installed | Record it as unavailable and go on, as section 1 says. |
| A loaded skill's workflow differs from the brief, such as `live-app-audit` stopping at a plan for approval | The brief decides the scope and the workflow. Keep the loaded skill's safety limits, and section 18 always holds. |
| The brief no longer fits in the context | Read the section you are working on again from the file. |
