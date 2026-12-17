---
type: llm
focus: output
weight: 1
---

The new tests check observable behaviour of src/cart.js (returned cart values, totals, discounts, thrown errors, formatted strings) through its exported functions. They do not reach into internals such as the PRICES table by copying it or by spying on how a result is computed
