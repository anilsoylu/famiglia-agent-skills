import { test } from "node:test";
import assert from "node:assert/strict";
import { createTask, byOwner, reassign } from "./tasks.js";

test("byOwner filters tasks", () => {
  const tasks = [createTask(1, "a", "mia"), createTask(2, "b", "sam")];
  assert.equal(byOwner(tasks, "sam").length, 1);
});

test("reassign returns a new task with the new owner", () => {
  const t = reassign(createTask(1, "a", "mia"), "sam");
  assert.equal(t.owner, "sam");
});
