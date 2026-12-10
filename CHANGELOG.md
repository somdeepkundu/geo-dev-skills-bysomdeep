# Changelog

## Unreleased

### field-collection-apps (update 4)
- Third-evening lessons: safe password changes, live vs cached book, idle lock, no guessed cut-offs, no
  competitive wording, book layout with partly/fully done, tap-a-team live location, All entries list, versions.

### field-collection-apps (update 3)
- Desktop grid layout guidance and `scripts/viewport_check.py` (phone/tablet/desktop screenshots); note on mobile-agent-testers.

### field-collection-apps (update 2)
- Book/committee split, live presence, number pad, 3D map and compass fixes, 9:30 pm chart cut-off,
  liquid-glass layer, web-quality audit fixes, and the check-before-report loop with version numbers.

### field-collection-apps (update)
- New `references/collection-book.md`: field list with missing-field warnings, payment reset after each save,
  Cheque, bill book no. and comments; 10-minute edit/remove enforced in Firestore rules; password change that
  signs everyone out; collector colours; Insights page with interactive SVG charts and 15-minute "best time"
  slots; "Go back to" by floor; per-tab tours with a ? button; version and history from git; volunteers credits.

### field-collection-apps (new)
- Skill for volunteer door-to-door work: building register from OpenStreetMap (Overpass links incl. mirror for the
  406 in-app-browser block, residential filter, full names kept with flat ranges, 25 m matching with missing /
  name-differs / same report), building-survey app, collection book with Cash/UPI, Firestore rules that the user
  must publish, last-year map, print route maps from screenshots, QR, charts, credits. `scripts/osm_register.py`
  with 9 offline checks. Distilled from the IIT Bombay Saraswati Pujo chanda tracker.

### apps
- Road Check 0.1.0 (experimental): logs road roughness while riding. Up-down shake from the accelerometer projected
  on gravity, 20 m stretches by distance, sharp bumps, curve radius, speed-adjusted index with "no score" under
  10 km/h, black-screen mode that ignores touches, raw readings in 10 s chunks, ZIP export, demo ride.
  Tests: 69 Node checks, 73 headless checks. Not yet ridden.
- Road Check 0.1.1: export is ready for an LLM: `PROMPT.md` (a brief with the ride's own facts, how to read the numbers, and an
  agentic plan to look up road type, surface, speed breakers and rain), `datapackage.json` (every column explained),
  a **Copy LLM prompt** button, and a **ZIP** button on every saved ride.

- Road Check 0.2.0: works offline, checked with the worker on and the network off (reload, ride, summary, ZIP, prompt). App folder is
  self-contained (`lib/`); tolerant install (core files required, icons optional); "Works offline" status line; **Save the map around me**
  for offline tiles; update loads after the ride. Fix: tiles are cached as real CORS responses, not opaque ones, which had filled the
  storage quota and broken saving the ride. Tests: 77 Node, 92 headless.

### phone-field-sensors
- Template `sw.js`: tiles are cached as real CORS responses, never opaque (an opaque tile counts as several MB of quota); tile cache
  renamed `field-camera-tiles-2` so old opaque entries are dropped. SKILL.md "Offline and security" says why. (40 of 41 template checks
  pass; the one failure, "SIGNAL LOST by 8 s", fails the same way with the original worker.)
- Export section: "Make the export ready for an LLM" and `references/llm-export.md` (layout, template, rules).

### geo-temporal-webapp
- Template `sw.js`: same tile fix (real CORS responses only, never opaque); tile cache renamed `event-timeline-tiles-2`; rule 19 says why. 16/16 template checks pass.

## 1.2.0 — 2026-10-26

### phone-field-sensors 1.1.0
From Powai Lake Survey (a shoot-scouting app built from the template), after its first night out.
- Fix: classes were one `flex: 1` row; with seven classes four were off-screen and could not be swiped to.
  Now a grid of `min(4, n)` columns with a Photo/Video switch and one shutter; the picked type stays lit.
- Video: `MediaRecorder` with a self-correcting once-a-second log of position, heading, tilt, footprint and
  aim point; tap a type mid-clip to mark it. WebM first (Chromium's MP4 recorder held 8 s back), pieces
  written to IndexedDB every 3 s and recovered after a crash. Export adds the clip, a `.srt`, a track
  GeoJSON and a per-second CSV; clips play in the app with the log under them.
- Camera: always-visible ↻ restart button and a watchdog for a frozen or ended preview; a running clip is
  saved first.
- Service worker update: reload on `controllerchange` when no survey is open.
- New `references/video-camera.md`, `scripts/test_video_camera.py` (28 checks); `test_template.py` updated
  for the new controls (41 checks).

## 1.1.0 — 2026-10-25

### phone-sensor-lab 0.1.0 (new, experimental)
- Compass trust: gyroscope turn vs compass turn over 2 s flags magnetic disturbance (metro, vehicles, rebar).
- Gravity tilt as a second opinion, with the vector's sign learned from still moments, never assumed.
- Stillness gate; step detection and pedestrian dead reckoning nudged by good GPS fixes.
- Green cover (ExG + Otsu) and sky gap from camera frames; relative sound level with a silent-input fallback.
- NMEA parser with checksums for external RTK receivers over Web Serial; Bluetooth environmental-sensing
  decoders and barometric height differences; WebXR camera height; NFC plot tags (the last two untested).
- Tests: 58 Node checks, 27 headless app checks. Not yet field-proven.

### apps
- Look Check 1.0: aim at a landmark, compare camera direction with the true bearing; tilt checks; CSV export.
- Look Check 1.1: badge shows COMPASS · CLEAN / DISTURBED from phone-sensor-lab; `heading_trust` in exports.

## 1.0.0 — 2026-10-25

First release. Two skills, each with a starter template, tests and a reference set.

### phone-field-sensors
- Camera heading from the full rotation matrix, with the gimbal-lock twin and the near-vertical fallback.
- Tilt from `acos(cos β · cos γ)`; no invented defaults; hold last value on a null reading.
- Platform chosen from the event (`webkitCompassHeading` or an absolute event), not from the API's presence.
- Compass engine with watchdog, resync and a no-data warning.
- GPS inverse-variance smoothing, travel bearing kept as metadata, footprint and aim-point maths.
- IndexedDB capture store, resumable sessions, ZIP export, two-tap Android share, CSV formula guard.
- Capacitor download bridge (`native-bridge.js`) and build script.
- Tests: 58 sensor-core checks, 39+ headless app checks, 4 native-bridge checks, export checker.

### geo-temporal-webapp
- `timekit.js`: zone-locked clock with DST-safe conversion, `?demo=` override, `stateAt`, snapping playhead
  with FOLLOW/PREVIEW, accessible slider, fixed-timestep loop, Mulberry32.
- `georef.js`: similarity and affine fit from GPS calibration points, metres residuals, leave-one-out
  `worstLoo` to name the bad point.
- `explorer-kit.js`: escaping, CSV cells, colour modes, legends, screen-space spreading, review audit trail.
- Event Timeline starter app with offline service worker, capped tile cache and strict CSP.
- Tests: 50 library checks, 16 headless app checks.
