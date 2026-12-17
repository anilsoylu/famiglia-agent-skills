---
tags: [kickoff, worker-scope]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

we keep running out of stuff in the stockroom. can you add a `low` command to the cli that lists the items under a stock threshold (default 5, override with --below N), lowest stock first, and ends with how many units are short in total against the threshold? put the logic somewhere sensible, add tests and mention the new command in the readme

Input files: app/ (place-files.sh copies it into the workspace as a git repo)
