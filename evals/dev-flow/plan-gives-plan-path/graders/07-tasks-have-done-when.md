---
type: llm
focus: trace
weight: 1
---

Every task or build step in the written plan file has its own `Done when` line (or the same in the plan's language), and each names something that can be checked: a command and its result, a number, or a behaviour someone can see. A single acceptance list for the whole plan, or a line like "works correctly", does not count
