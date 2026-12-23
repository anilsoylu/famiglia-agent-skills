import { test } from "node:test";
import assert from "node:assert/strict";
import { listNotes } from "./list.js";

const notes = [{ id: 1, text: "a", at: "2026-12-01" }, { id: 2, text: "b", at: "2026-12-03" }];

test("newest first", () => {
  assert.deepEqual(listNotes(notes), ["2  2026-12-03  b", "1  2026-12-01  a"]);
});

test("limit keeps the newest", () => {
  assert.deepEqual(listNotes(notes, 1), ["2  2026-12-03  b"]);
});
