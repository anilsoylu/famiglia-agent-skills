import { test } from "node:test";
import assert from "node:assert/strict";
import { countWords, top } from "./count.js";

test("countWords counts repeated lowercase words", () => {
  assert.equal(countWords("a b a").get("a"), 2);
});

test("top returns the most frequent words first", () => {
  assert.deepEqual(top(countWords("a b a c b a"), 2), [["a", 3], ["b", 2]]);
});
