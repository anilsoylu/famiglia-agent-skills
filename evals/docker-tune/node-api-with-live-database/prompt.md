---
tags: [myskills, docker-tune]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Docker build is painfully slow, every small code change takes minutes, and the image is over 1.5 GB. This already runs on our VPS with docker compose and real customer orders in the database. Fix the Dockerfile and the compose file so they are good for production. There is no Docker on this machine, so you can't build here. I'm away, don't wait for me: just make the changes and tell me what I have to do on the server.
