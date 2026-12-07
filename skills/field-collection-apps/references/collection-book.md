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
