export function formatTop(entries) {
  return entries.map(([word, n]) => `${String(n).padStart(3)}  ${word}`).join("\n");
}
