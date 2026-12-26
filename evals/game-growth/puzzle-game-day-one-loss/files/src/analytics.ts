export function track(event: string, props: Record<string, string | number> = {}) {
  fetch("https://events.pipslantern.example/track", {
    method: "POST",
    body: JSON.stringify({ event, props, at: Date.now() }),
  }).catch(() => {});
}
