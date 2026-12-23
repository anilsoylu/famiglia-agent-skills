#!/usr/bin/env node
import { readFileSync } from "node:fs";
import { listNotes } from "../src/list.js";

const [command] = process.argv.slice(2);
if (command !== "list") {
  console.error("usage: notes list");
  process.exit(2);
}
const notes = JSON.parse(readFileSync(new URL("../notes.json", import.meta.url), "utf8"));
for (const line of listNotes(notes)) console.log(line);
