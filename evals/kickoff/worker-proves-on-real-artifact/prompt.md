---
tags: [kickoff, worker-proves]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

the word counter gives me wrong numbers. `node bin/freq.js notes.txt --top 3` lists 'the' and 'The' as two different words, and words with a comma or period stuck on them like 'boats,' get counted on their own. please fix it

Input files: app/ (place-files.sh copies it into the workspace as a git repo)
