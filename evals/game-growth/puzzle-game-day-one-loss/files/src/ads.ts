import { track } from "./analytics";
import { config } from "./config";
import { showInterstitial } from "./native/interstitial";

const FIRST_AD_LEVEL = 2;

export async function maybeShowAd(level: number) {
  if (!config.adsEnabled || level < FIRST_AD_LEVEL) return;
  track("ad_shown", { level });
  await showInterstitial();
}
