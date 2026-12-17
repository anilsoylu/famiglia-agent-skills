const PRICES = { apple: 120, bread: 250, cheese: 899 };

export function addItem(cart, sku, qty = 1) {
  if (!(sku in PRICES)) throw new Error(`unknown sku: ${sku}`);
  if (!Number.isInteger(qty) || qty < 1) throw new RangeError("qty must be a positive integer");
  const lines = cart.lines.map((l) => ({ ...l }));
  const line = lines.find((l) => l.sku === sku);
  if (line) line.qty += qty;
  else lines.push({ sku, qty });
  return { ...cart, lines };
}

export function removeItem(cart, sku) {
  return { ...cart, lines: cart.lines.filter((l) => l.sku !== sku) };
}

export function subtotal(cart) {
  return cart.lines.reduce((sum, l) => sum + PRICES[l.sku] * l.qty, 0);
}

export function discount(cart) {
  const total = subtotal(cart);
  const units = cart.lines.reduce((n, l) => n + l.qty, 0);
  let pct = 0;
  if (units >= 10) pct = 10;
  else if (units >= 5) pct = 5;
  if (cart.coupon === "WELCOME") pct += 5;
  return Math.round((total * pct) / 100);
}

export function total(cart) {
  return subtotal(cart) - discount(cart);
}

export function formatCents(cents) {
  const abs = Math.abs(cents);
  const text = `${Math.floor(abs / 100)}.${String(abs % 100).padStart(2, "0")}`;
  return (cents < 0 ? "-" : "") + text;
}

export function emptyCart(coupon = null) {
  return { lines: [], coupon };
}
