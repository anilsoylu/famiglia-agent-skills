import { createTask, byOwner } from "./tasks.js";
import { load, save } from "./storage.js";

export function run(args, path) {
  const tasks = load(path);
  const [command, ...rest] = args;
  if (command === "add") {
    const ownerAt = rest.indexOf("--owner");
    const owner = ownerAt >= 0 ? rest[ownerAt + 1] : "unassigned";
    tasks.push(createTask(tasks.length + 1, rest[0], owner));
    save(path, tasks);
    return `added #${tasks.length} for ${owner}`;
  }
  if (command === "list") {
    const ownerAt = rest.indexOf("--owner");
    const shown = ownerAt >= 0 ? byOwner(tasks, rest[ownerAt + 1]) : tasks;
    return shown.map((t) => `#${t.id} ${t.title} (${t.owner})`).join("\n");
  }
  return "usage: taskboard <add <title> [--owner NAME] | list [--owner NAME]>";
}
