# App structure and data model

All three apps are static HTML in one Firebase Hosting site (`cleanUrls: true`):
`/` collection book, `/survey` building survey, `/last-year` map. Leaflet 1.9 from unpkg, Google Fonts
(Fraunces for headings, Atkinson Hyperlegible for text), one shared `firebase-config.js`.

## Firestore collections
| collection | doc id | fields | who writes |
|---|---|---|---|
| `members` | auth uid | `k` (password), `ts` | create once, rule checks `k` |
| `entries` | auto | `b, room, floor, name, amt (int), status, who, ts, pay?, note?, bill?` | members; update/delete only within 10 min (`fresh()`) |
| `buildings` | auto | `n, lat, lng, ts` | members, create only |
| `survey` | slug of original name, or `osm-<slug>`, or `new-<slug>-<time>` | `orig, n, lat, lng, kind (ok/fix/new/gone), note, who, ts` | members, create/update |
| `done` | building | free | members |

Rules pattern: `member()` = auth != null && exists(members/uid); every create uses `keys().hasOnly([...])`
and type/size checks. Optional fields: `(!('pay' in data) || data.pay in ['upi','cash'])`.

## Survey "From OSM" state without changing the rules
Imported rows are `kind:'new'` with `note` starting `[OSM] `. The UI treats that prefix as "to check";
saving through the sheet strips the prefix. One doc per building means the latest check wins; `who`/`ts` show
who did it.

## UI conventions that users liked
- Frosted cream cards on a saffron page (`#FFD32C`), dark ink pills for toggles (`aria-pressed`).
- Bottom sheets on phones; buttons ≥ 44 px; legend bottom-left, actions bottom-right.
- Fix Leaflet's layer control when a global `input{width:100%}` exists:
  `.leaflet-control-layers input{width:auto}`.
- Tooltips permanent only at zoom ≥ 17–18 so the overview isn't a wall of text.
- After any change, reload hints: the user's phone and the WhatsApp in-app browser cache aggressively.

## Testing without the internet
Serve the folder locally, stub `firebase-config.js` with `null` (localStorage fallback), vendor Leaflet,
and drive it with Playwright at 390×800. Fake Overpass with `page.route('**/api/interpreter', ...)`.
Tiles won't load; check logic, layout and that `pageerror` is empty.
