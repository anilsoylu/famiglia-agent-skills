export function listNotes(notes) {
  return [...notes].sort((a, b) => b.at.localeCompare(a.at)).map((n) => `${n.id}  ${n.at}  ${n.text}`);
}
