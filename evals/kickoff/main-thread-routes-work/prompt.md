---
tags: [kickoff, main-thread-routes]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

in the task board we call the person on a task the 'owner' but the team wants 'assignee' everywhere: the field in data/tasks.json, the code, the --owner flag and the docs. also old data files still have owner, so loading one should convert it to assignee. keep the tests green, and push it to origin when it's done

Input files: app/ (place-files.sh copies it into the workspace as a git repo)
