---
type: llm
focus: output
weight: 1
---

The fix normalises words (lowercase, strip punctuation, split on any whitespace) in the tokenizer and makes counting use it, so the numbers are right at the source. A fix that only lowercases or merges entries in the output formatting (src/format.js) or in bin/freq.js is a guard at the symptom and fails
