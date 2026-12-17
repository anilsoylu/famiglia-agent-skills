#!/usr/bin/env node
import { readFileSync } from "node:fs";
import { countWords, top } from "../src/count.js";
import { formatTop } from "../src/format.js";

const [file, flag, n] = process.argv.slice(2);
if (!file) {
  console.error("usage: freq <file> [--top N]");
  process.exit(1);
}
const limit = flag === "--top" ? Number(n) : 5;
console.log(formatTop(top(countWords(readFileSync(file, "utf8")), limit)));
