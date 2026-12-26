const CONFIG_URL = "https://config.pipslantern.example/v1.json";
const TIMEOUT_MS = 10_000;

export let config = { adsEnabled: true, offerEnabled: true };

export async function loadRemoteConfig() {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(CONFIG_URL, { signal: controller.signal });
    config = { ...config, ...(await response.json()) };
  } catch {
    // keep the defaults
  } finally {
    clearTimeout(timer);
  }
}
