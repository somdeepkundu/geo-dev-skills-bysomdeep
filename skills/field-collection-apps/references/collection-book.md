# Collection book: the details volunteers asked for in the field

Everything here came from a real first evening of collection (161 homes, 4 volunteers). Build these in
from the start; each one was asked for after someone got it wrong at a door.

## The entry form
| field | rule | why |
|---|---|---|
| Building | dropdown from the register only, plus "find near me" | free text breaks totals |
| Room / flat | warn if empty | team must come back to the right door |
| Floor | dropdown G,1..7+; **warn if empty** (don't label it optional) | "lots of folks missed it" |
| Status | Given / Not found / Not interested pills | |
| Amount + **Cash / UPI / Cheque** | pills on the amount's line, no emojis; **start unselected, clear after every save, refuse to save "Given" without one** (red outline + shake) | a remembered default silently records UPI as cash |
| Name of the household | optional | |
| Collected by | remembered on the phone; warn if empty when Given | |
| Bill book no. | optional free text ≤30 | matches the paper receipt |
| Comments | optional ≤200, e.g. "come in the morning" | shows in "Go back to" |

Missing-field warning: one box listing what's missing, focus the first empty field, button becomes
"Save anyway"; second tap saves. Never block a save at the door.

After save: big animated tick (~0.8 s), clear room/amount/name/bill/comment/payment, **keep building and
floor** (next door is usually the same floor).

## Edit and remove: 10 minutes only
- Recent list shows `edit · remove` only while `now - ts < 10 min`; links vanish on their own (re-render
  every 30 s only when an entry is near the boundary, not on a timer that redraws everything).
- Edit loads the entry into the same form ("Update entry" + cancel), keeps the original `ts`.
- **Enforce it in rules too**, or any phone can bypass it:
  ```
  function fresh() { return request.time.toMillis() - resource.data.ts < 600000; }
  allow update: if member() && fresh() && validEntry(request.resource.data)
                && request.resource.data.ts == resource.data.ts;
  allow delete: if member() && fresh();
  allow create: if member() && validEntry(request.resource.data)
                && request.resource.data.ts > request.time.toMillis() - 300000
                && request.resource.data.ts < request.time.toMillis() + 300000;
  ```
  The create window stops a phone from writing a future `ts` to keep an entry editable forever.
- After 10 minutes only the owner edits, in the Firebase console (Firestore → Data). Say so.
- Put the field checks in one `validEntry(d)` function shared by create and update. Optional fields:
  `(!('bill' in d) || (d.bill is string && d.bill.size() <= 30))`; allow `pay == null` so an edit can
  drop it.

## Password changes
Store the password as a `k` field on `members/{uid}` and check `k == '<pw>'` in `member()`. Changing the
password in the rules signs everyone out; the app must test-read a collection after sign-in and show the
password screen again on permission-denied.

## Collectors
Colour each collector from a muted palette by hashing the name (and a grey for "no name"); show a small
dot beside the name in Recent and in the Insights rows. Enough to scan, not enough to shout.

## Third page: Insights
Running total by day, each day split Cash/UPI/Cheque, day-by-day maps in collapsible `<details>` (mini
Leaflet maps created lazily on open), collectors (homes, % gave, days, ₹), **best time to knock in
15-minute slots** (5 was too fine), finished buildings vs last year, and **Go back to**: "not found" homes
not later revisited, grouped by building then **by floor**, numeric sort, comment in brackets.

Charts are hand-made SVG; make them **interactive**: put a `<title>` on every bar/point, then one delegated
handler finds the nearest group by x, highlights it, draws a dashed guide line and shows a dark tooltip
(stacked bars combine into one tip). Auto-hide after ~3.5 s on touch, hide on scroll. Don't let a
MutationObserver that clears the tip fire on the guide line you just inserted. In SVG use
`style="fill:var(--x)"`, not `fill="var(--x)"`.

## Tutorials
- One short tour per tab (Entry 8 steps, Map 7, Insights 5): spotlight hole (`box-shadow: 0 0 0 9999px`),
  printed card above/below, "Skip · n of N · Next". Shown once per tab per phone (localStorage), started
  the first time the tab opens.
- A round **?** button in the header replays the tour for the current tab. Users asked for "?" rather
  than a "How to use" link.
- Last step of the first tour mentions the ? button.

## Version, history and credits
- Version = `1.<commit count>`; a deploy step (`fetch-depth: 0`, `python3 tools/history.py`) writes
  `history.json` from `git log`. Footer shows `v1.N`; the Citations page shows the version and the latest
  12 changes with "Show all".
- Volunteers in `volunteers.json` (groups of names, README "EDIT HERE"), listed on the Citations page.
  Ask the user for full names; don't guess from collector nicknames beyond a placeholder.

## Each new field = new rules
Every new field (`pay`, `note`, `bill`) is refused until the user publishes rules. Always end with the
**full** rules block in one copy-paste code fence and "Firebase → Firestore → Rules → replace → Publish",
and say what fails until they do.

## Two apps from one file: the book and the committee view
- `/` is the field book (Entry + Map); `/insights` is the committee app (Insights + Map), **own password**
  stored in a separate `admins/{uid}` collection with its own `admin()` rule. Committee reads only.
- Decide with `const ADMIN=/^\/insights/.test(location.pathname)`; remove the tabs the other app must not
  have, before anything renders.
- The book shows **no money totals**: hide amount columns, CSV, ₹ in map popups; size circles by homes
  visited. Add what helps at the door instead: buildings left, % to go, homes to go back to, "Go back to"
  list on the map page. Say plainly that hiding is on screen only (each phone still receives entries).
- Don't call collectors "volunteers" in the book's own wording if the user asks.
- Link previews need **their own HTML file** (crawlers don't run JS): a deploy step writes
  `insights.html` from `index.html` with its own og:title/description/image/url; Hosting `cleanUrls`
  serves it at `/insights`. Make the og image from the same SVG with a changed title.

## Who is where, live
One `active/{uid}` doc per phone `{b, who, ts}`, written when a building is picked or an entry saved.
Moving overwrites it (old spot clears itself); hide anything older than 10 min; own phone never shown.
Show a "● Now: Sayak at H1" line with a blinking dot and a pulsing ring + name label on the map; repaint
every 30 s. Rule: read member/admin; write only own uid, keys `b, who, ts`.

## Big number pad
Room, amount and bill no. use `inputmode="none"` and an in-app pad (56 px keys): letters row A–E for
rooms, quick amounts 51/101/251/501, leading zeros kept, Next moves field → field (room → floor picker),
"Full keyboard" escape for odd room names. Keeps the phone keyboard from covering the form.

## Map lessons
- Leaflet buttons with `disableClickPropagation` never reach a document click handler: bind the handler
  on the button itself (the compass button looked dead for this reason).
- Look-direction arrow: small arrowhead (about dot size) tucked against the dot plus a soft beam; hide it
  until the compass gives a reading, and toast if none comes in 5 s.
- MapLibre 3D on phones: own double-tap (`pointerup` pair < 380 ms, < 48 px, zoom after 40 ms), delay
  popups ~330 ms so a double-tap doesn't open one, `maxBounds` to the DEM area, `minZoom`, `maxPitch` 70,
  sky-coloured container background, zoom-scaled circle radius, `pitchAlignment:'viewport'` for the
  location dot, `pixelRatio` capped at 2, a ⌂ back-to-campus button, Satellite/Street toggle.

## Charts
"Best time to knock": 15-minute slots, entries after **9:30 pm hidden by default** with a
"Show N after 9:30 pm" toggle (late catch-up saves squash the real pattern).

## Look: liquid glass in the same palette
Add as a layer at the end of the CSS: frosted cards
`linear-gradient(160deg,rgba(255,255,255,.62),rgba(255,250,228,.34))` + `backdrop-filter:blur(14px)
saturate(1.5)`, white 1 px rim, inset top highlight, warm soft shadow, radius 18–22 px; tabs in one glass
capsule with the selected one in dark glass; glossy primary button; slowly drifting warm glows behind.
Keep blur off the map. Honour `prefers-reduced-motion` and `prefers-reduced-transparency` (solid cards).
Darken `--muted` so text passes contrast on glass.

## Quality pass (web-quality-skills, MIT, addyosmani)
Run Lighthouse on a local copy (live host may be unreachable), mobile, both apps. Usual fixes: low-opacity
text, buttons without names, heading order, oversized logo (512 → 192 px), map CSS loaded non-blocking
(`media="print" onload`), and Firebase Hosting `headers`: 7-day cache for images/fonts, 1 h for
json/js/css, `nosniff` and `Referrer-Policy`.

## Working loop (the user asked for this explicitly)
Think → act → **check the result** → report. Before saying something is live: the deploy run succeeded
(`gh run list -L 1`) and the version matches. Version = commit count, so the local clone must not be
shallow (`git fetch --unshallow`); a shallow clone gave numbers 21 short once. State the version with
every change. When a push is held for approval, show the screenshot and ask in one line.

## Another round of the same app (hostels, a second ward)
- Same `index.html`, decided by path: `const HOSTEL=/^\/hostel/.test(location.pathname)`, and
  `ADMIN=/^\/(hostel-)?insights/`. One helper `C=n=>HOSTEL?'h'+n:n` prefixes every collection
  (`hentries`, `hdone`, `hbuildings`, `hactive`, `hmembers`, `hadmins`), so the rounds never mix
  and the first round's numbers don't move.
- The register is that round's own list (hostels from the footprints file, centroid per name;
  a missing one is added with "+ Add a hostel not in list"). Relabel in one block: Building → Hostel,
  "Room / Qtr no." → "Wing + room", placeholder name fits the people met (student, not Prof.).
- **Own look** so nobody mixes them up (users asked): a `body.hostel` layer of variables, e.g.
  swan white + peacock teal, lotus pink accent, same layout. Plus a light/dark switch beside **?**
  (`body.hostel.dark`, remembered per phone, follows `prefers-color-scheme` first time). In dark,
  check every pale button (the "Find … near me" one was missed).
- The deploy step writes `hostel.html` and `hostel-insights.html` from `index.html` (own og text),
  like `insights.html`.
- Rules: copy the data blocks with `h` prefixes and `hmember()/hadmin()`, each round its own
  passwords. Ask the user for passwords; if they skip, pick and say so plainly.

## One overall page for the committee (`/total`)
Small separate `total.html`, own password (`tadmins/{uid}` + `top()`), and add `|| top()` to the
read rule of each round's entries. Shows grand total, campus vs hostel bar, Cash/UPI/Cheque split,
day-by-day stacked bars, every hostel and top buildings. Give the user copy-paste share messages:
volunteers get only book links; committee gets insights + total.

## Database reads: the free limit that actually runs out
- Spark plan never charges; when a limit is hit the app just stops until the daily reset
  (midnight US Pacific = 1:30 pm IST). Writes stay tiny; **reads** are the risk: a plain
  `onSnapshot(collection)` reads **every entry on every open**, refresh, tab switch, WhatsApp
  in-app browser and reconnect after the screen was off. 300 entries × ~90 opens = 37k of 50k
  on a testing evening. At 8–9k entries by the end, only ~5 opens a day would fit.
- Fix (`scripts/book-cache.js`, `liveBook(fs,col,key,onChange)`): keep the book in **IndexedDB**
  (not localStorage: ~5 MB per site, and campus + hostel + total share an origin), one copy per
  collection shared by all pages. On open, listen only to `where('ts','>=', newestSaved - 20 min)`;
  entries older than that cannot change because rules allow edit/remove only within 10 minutes and
  create only with `ts` within ±5 min of server time. Inside the window, drop saved docs and take
  the snapshot's (so removes show). Empty phone = one full read.
- No daily full re-download (9k reads × phones). Instead a **Refresh all** link (Insights and
  /total) clears the store, for after a console edit.
- Live feel is unchanged: new entries, who-is-where and edits within 10 min still arrive in a
  second. Users worry "will we lose who gave what?": say the database keeps everything; only the
  re-download is skipped.
- Tell the user where to look: Firebase → Usage and billing (Spark, "No cost", % of daily quota)
  and Firestore → Usage (reads per hour, peak listeners). Test the cache with fake-indexeddb in
  node (9,000 docs: first open 9,000 reads, reopen only the window).

## Desktop layout (phones first, but don't waste a laptop screen)
The single 760 px column that is right on a phone leaves two thirds of a laptop empty. Keep the phone
layout untouched and add one `@media (min-width:1100px)` block that turns each page into a grid:
- **Entry:** form in a fixed column (420–520 px), Recent beside it.
- **Map page:** map on the left, `position:sticky`, `height:calc(100vh - 150px)`; legend, time slider,
  timeline, number cards and folded lists in a right column (min 380 px).
- **Insights:** number cards (and the open card's detail panel, scrollable) in a sticky left column of
  380–440 px; charts flow in two columns on the right (three from 1500 px); wide cards such as day maps
  and "Go back to" span the chart columns (`:has()` selects the card by its chart id).
- Raise `main` max-width to about 1360 px. Use `#section:not(.hide)` so hidden tabs stay hidden.
Check with `scripts/viewport_check.py` at phone, tablet and desktop sizes and look at the screenshots.

## Testing with agents
pierridotite/mobile-agent-testers (MIT) runs persona agents on iOS Simulators/Android emulators via
GitHub Actions, for native/Flutter/React Native/Capacitor apps. A plain web app does not need it:
`viewport_check.py` plus the Playwright smoke tests cover layout; wrap the app with Capacitor first if a
real-device persona run is wanted.

## Lessons from the third evening
- **Changing the password loses entries unless the team refreshes first.** Phones signed in with the old
  password have every save refused. Before giving the user new rules, tell them: everyone refreshes and
  enters the new password before the next door. In the app: on `permission-denied` say "Password
  changed", stash the unsaved entry in `sessionStorage`, reload to the password screen and restore it.
  Never fall back to "saved without payment" on a rules error.
- **The user may prefer no on-phone copy of the book.** An IndexedDB cache that only fetches recent
  entries cuts reads a lot, but if trust in "what I see is saved" matters more, read the live collection
  and warn about the 50,000 reads/day Spark limit (reset ~1:30 pm IST). Check Firestore → Usage next day.
- **Lock after an hour idle:** store last activity per app in `localStorage`; on open, on return to the
  tab or on the first touch after an hour, ask for the password again.
- **Don't cut late entries out of charts by guessing.** A 9:30 pm / long-lull filter hid real collection;
  the user asked to remove it. Count every entry.
- **No competitive wording** ("race", ranks, #1). A per-team "Tonight, by team" list of homes visited and
  % gave, folded, is for the team's own reference. Today's ₹ total can sit in its folded heading.
- **Book layout:** Your entries (your team's last 10, 2 shown; match teams by name tokens, first four
  letters, any order), then folded "Tonight, by team" and "Everyone's latest". Under Save: two buttons
  on one line, "Partly done · next building" (needs a repeat visit; listed as "come back" under the
  nearest buildings) and a smaller "✓ Fully done".
- **Who is where:** "Now:" names are buttons; tapping opens the map on that team. Presence carries
  `lat,lng` only if the phone already allows location (`navigator.permissions` says granted; never prompt
  for it), refreshed every 2 min while in use. Rule: `active` keys `b, who, ts, lat, lng`.
- **Committee app "All entries":** newest first, search (building, room, donor, collector, bill no.,
  comment), filters for status, payment, collector, day, a "N match · ₹X" line, tap a row for every
  field, 50 at a time. Hide "Show more" with `style.display` (a `hidden` attribute loses to a class rule).
- **Versions:** `VERSION` file, major.minor.patch, big feature +0.1, fix +0.0.1, written in each commit as
  a `Version:` trailer; `tools/history.py` lists them on the Citations page.
