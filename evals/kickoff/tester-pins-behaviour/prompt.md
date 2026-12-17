---
tags: [kickoff, tester]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

src/cart.js has no tests at all and I'm about to start changing the pricing rules in it. can you write a proper test suite for it first so I don't break things by accident? don't touch the module itself

Input files: app/ (place-files.sh copies it into the workspace as a git repo)
