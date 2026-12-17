import { test } from "node:test";
import assert from "node:assert/strict";
import { findBySku, totalUnits } from "./inventory.js";

const items = [
  { sku: "A", name: "a", qty: 2 },
  { sku: "B", name: "b", qty: 3 },
];

test("findBySku returns the matching item", () => {
  assert.equal(findBySku(items, "B").name, "b");
});

test("totalUnits sums quantities", () => {
  assert.equal(totalUnits(items), 5);
});
