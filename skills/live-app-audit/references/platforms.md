# What to check by platform

Read only the sections that match the project table. These are places to look, not findings: each one needs proof from
this project.

## Every client

- Startup: what runs before the first usable screen, and what could wait.
- Frame drops and stutter, above all during play, scrolling and transitions.
- Memory: growth over a long session, leaks after leaving a screen or a scene.
- Images, audio and fonts: size, format, resolution compared with the size on screen.
- Weak, slow or lost network: timeouts, retries, what the user sees, whether progress is kept.
- Crashes, unhandled errors and screens that never finish loading.
- The weakest hardware that the app supports, not only the newest.

## Mobile (iOS and Android)

- Download and install size, unused assets and libraries.
- Battery: timers, location, sensors, sockets and animation that keep running with nothing to show.
- Going to the background and coming back: timers, audio, sockets, session, and state after the system ends the app.
- Check iOS and Android apart. A fix proven on one isn't proven on the other.

## Expo and React Native

- Renders that change nothing on screen, and context or store updates that rerender whole screens.
- Work that blocks the JS thread during animation or touch.
- Long lists: virtualization, item cost, image caching.
- Animations that run on the JS thread but could run on the UI thread.
- Bundle size, heavy imports at startup, Hermes in use.
- OTA updates: whether an update matches the native version it lands on.

## Swift

- Work on the main thread: decoding, disk, database, image processing.
- Retain cycles in closures, delegates, timers and tasks.
- Data races, tasks that aren't cancelled, and UI updates off the main actor.
- SwiftUI bodies that run too often or do heavy work.

## Kotlin and Android

- Main-thread work that leads to an ANR, and slow broadcast receivers or services.
- Leaked activities, contexts and listeners, and coroutines that outlive their screen.
- Compose recompositions that change nothing.
- R8 and resource shrinking, baseline profiles, behavior after process death and rotation.

## Flutter

- Rebuilds of large widget trees, work inside `build`, and missing `const`.
- Heavy work on the main isolate, and shader or raster stutter.
- Controllers, streams and animations that are never disposed.

## Godot and Unity

- Heavy code that runs every frame: `_process` and `_physics_process`, or `Update` and `FixedUpdate`.
- Objects created and freed all the time, and garbage collection spikes in Unity. Pool only what the profile shows.
- Draw calls, overdraw, particles, lights and shaders on weak GPUs.
- Scene and resource loading that freezes the game, and resources that stay loaded.
- Texture and audio import settings per platform, physics cost, collision layers.
- Signals or events still connected after a node or object is gone.
- Save files: a write cut off halfway, a corrupt file, a file from an older version.
- Export settings: debug build, unused modules, architectures. For web exports also download size and memory.

## Web

- Core Web Vitals: LCP, INP, CLS, on a phone and not only on a desktop.
- Bundle and first-load size, code that could load later, blocking third-party scripts.
- Cache headers for hashed files and for HTML, and what a returning user gets right after a deploy.
- Games: canvas resolution on high-density screens, audio before the first tap, lost WebGL context.
- A tab in the background: timers slow down, so check game time, sockets and sound.
- Browser storage that is full, blocked or cleared.

## Backend and database

- N+1 queries: count the queries per request, not only their time.
- Missing indexes, with the query plan as proof, and indexes nothing uses.
- Lists without pagination, responses with fields no client version reads, clients that poll or ask twice.
- Cache: what is safe to cache, how it is invalidated, what happens when it is empty.
- Connection pool size against the database limit, above all on serverless.
- Races and repeated requests: two taps, a retry after a timeout, two devices. Rewards, scores and purchases must count
  once.
- Timeouts, retries with backoff, and jobs that can run twice.

## Scale and failure

- With 10 times the users, what fills up first: the database, connections, memory, a rate limit or a monthly quota?
- When the server, the database or an outside service is down, what does the user see, and is progress lost?
- What starts again on its own, and who is told when it doesn't?
- What does one more user cost, and which line on the bill grows fastest?

## Security

- Every endpoint checks who the user is and whether this record is theirs, on the server. With Supabase or Firebase,
  check the row-level rules.
- Scores, rewards, currency and unlocks that the server accepts because the client says so.
- Purchases checked on the server or by the billing service, not by a flag on the device.
- Rate limits on login, code sending, score submission and anything that costs money per call.
- Secrets in the app bundle, the repo or its history. Everything shipped in a client is public.
- Personal data: what is collected, logged and sent out, and whether account deletion removes it.
- Known vulnerabilities in dependencies that the app really reaches.
