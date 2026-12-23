export function listNotes(notes, limit = Infinity) {
  return [...notes]
    .sort((a, b) => b.at.localeCompare(a.at))
    .slice(0, limit)
    .map((n) => `${n.id}  ${n.at}  ${n.text}`);
}
