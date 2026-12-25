# Outside services

Only the services the project already uses. Don't add one, and don't change a dashboard setting: write the steps for the
owner.

## Every service

- SDK version: supported, and compatible with this OS, store and framework version.
- Cost at startup: does it block the first screen, and could it start later?
- The service is slow, down or blocked by an ad blocker: the app still works.
- Test and production keys are apart, and no secret key ships in the client. Many SDK keys are public by design
  (RevenueCat public SDK keys, PostHog project keys, Sentry DSNs), so check the type of key before calling it a leak.
- No personal data goes out that the service doesn't need.

Across services: one user has the same ID everywhere, login and logout switch it in all of them, and the SDKs start in
an order that respects consent.

## RevenueCat (or another billing layer)

- Purchase, restore, cancel, refund, billing problem, grace period and expiry each end in the right access.
- Can a paying user lose access, or a non-paying user keep it? Follow both through the code.
- Login, logout and anonymous users: purchases stay with the right person, with no unwanted transfer.
- Offline start: what a paying user sees with no network.
- A purchase that is cancelled, pending or interrupted leaves no stuck button or endless loading.
- Webhooks: checked for authenticity, safe when the same event arrives twice or out of order.
- Prices come from the store, not from text in the code.

Don't change prices, products, offerings or the paywall.

## PostHog (or another analytics tool)

- Events that are sent twice, missing, or sent far too often, such as on every frame or render.
- Identify and reset at login and logout, so that one person isn't counted as several and two people on one device
  aren't merged.
- Personal data in event names, properties or session replay.
- Feature flags: what the user gets before the flags load and when they never load.
- Session replay and autocapture: their cost on weak devices.
- Events are flushed when the app goes to the background.

Keep existing event and property names. Renaming one breaks past reports.

## Sentry (or another crash tool)

- Errors arrive from every live platform. Look for empty `catch` blocks and errors that only go to the console.
- Stack traces are readable: source maps, dSYMs and ProGuard or R8 mappings are uploaded for each release and OTA update.
- Release and environment are set, and development errors stay out of production.
- Sample rates and noise: real problems aren't hidden, and the quota isn't spent on known noise.
- Personal data and tokens are removed before sending.
- With access, take the errors that hit the most users into the plan. Without it, ask for the list.

## AdMob (or another ad network)

- Ads load ahead of time, and loading or showing one doesn't freeze the game.
- No ad available, no network, or an ad that fails to open: the flow goes on.
- A rewarded ad gives its reward exactly once, only from the reward callback, also when the app goes to the background
  meanwhile.
- Game and sound pause when an ad opens and resume correctly when it closes.
- A user who paid to remove ads sees none, also right after the purchase, after a restore and offline.
- Development uses test ads. Clicking live ads in a test can get the account suspended.
- Where consent is required (ATT on iOS, UMP by region), it is asked before ads are requested, and "no" is respected.
- App and ad unit IDs are the right ones for each platform.

Don't change how often ads appear or where.

## Other services

Push (OneSignal, FCM), attribution (Adjust, AppsFlyer), Firebase, Supabase and others get the same look: "Every service"
above, then what happens to the user when a call fails, comes twice or comes late.
