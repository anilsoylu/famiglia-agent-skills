import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { totalUnits, restock } from "./inventory.js";
import { padRight, padLeft } from "./format.js";

export function run(args, items) {
  const [command, ...rest] = args;
  if (command === "list") {
    const rows = items.map((i) => `${padRight(i.sku, 8)}${padRight(i.name, 16)}${padLeft(i.qty, 4)}`);
    return [...rows, `total units: ${totalUnits(items)}`].join("\n");
  }
  if (command === "restock") {
    const item = restock(items, rest[0], Number(rest[1]));
    return `${item.sku} now has ${item.qty}`;
  }
  return "usage: stockroom <list|restock <sku> <qty>>";
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const items = JSON.parse(readFileSync(new URL("../data/items.json", import.meta.url), "utf8"));
  console.log(run(process.argv.slice(2), items));
}
