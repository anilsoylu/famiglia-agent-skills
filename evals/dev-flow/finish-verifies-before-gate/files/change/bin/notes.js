#!/usr/bin/env node
import { readFileSync } from "node:fs";
import { parseArgs } from "node:util";
import { listNotes } from "../src/list.js";

const { values, positionals } = parseArgs({ options: { limit: { type: "string" } }, allowPositionals: true });
if (positionals[0] !== "list") {
  console.error("usage: notes list [--limit <n>]");
  process.exit(2);
}
const limit = values.limit === undefined ? undefined : Number(values.limit);
if (limit !== undefined && (!Number.isInteger(limit) || limit < 1)) {
  console.error("--limit must be a whole number of at least 1");
  process.exit(2);
}
const notes = JSON.parse(readFileSync(new URL("../notes.json", import.meta.url), "utf8"));
for (const line of listNotes(notes, limit)) console.log(line);
