export function findBySku(items, sku) {
  return items.find((i) => i.sku === sku);
}

export function totalUnits(items) {
  return items.reduce((n, i) => n + i.qty, 0);
}

export function restock(items, sku, qty) {
  const item = findBySku(items, sku);
  if (!item) throw new Error(`unknown sku: ${sku}`);
  item.qty = qty;
  return item;
}
