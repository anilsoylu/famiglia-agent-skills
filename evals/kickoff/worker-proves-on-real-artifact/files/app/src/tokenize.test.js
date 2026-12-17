import { test } from "node:test";
import assert from "node:assert/strict";
import { tokenize } from "./tokenize.js";

test("tokenize splits on spaces", () => {
  assert.deepEqual(tokenize("one two  three"), ["one", "two", "three"]);
});
