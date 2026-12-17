import { readFileSync, writeFileSync } from "node:fs";

export function load(path) {
  return JSON.parse(readFileSync(path, "utf8"));
}

export function save(path, tasks) {
  writeFileSync(path, JSON.stringify(tasks, null, 2) + "\n");
}

export function ownersOf(tasks) {
  return [...new Set(tasks.map((t) => t.owner))].sort();
}
