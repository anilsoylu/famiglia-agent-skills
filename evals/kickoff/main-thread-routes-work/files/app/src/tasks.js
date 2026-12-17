export function createTask(id, title, owner) {
  return { id, title, owner, done: false };
}

export function byOwner(tasks, owner) {
  return tasks.filter((t) => t.owner === owner);
}

export function reassign(task, owner) {
  return { ...task, owner };
}
