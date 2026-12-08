---
name: field-collection-apps
description: Build the small set of apps a volunteer committee needs for door-to-door work across a campus, housing colony, village or ward — a shared collection book (who gave, how much, cash or UPI, synced live between phones), a building-survey app to verify, rename and add buildings on the ground, a building register pulled from OpenStreetMap, a last-year map with circles or heatmap, print-ready route maps cleaned from a screenshot, QR codes and year-on-year charts. Distilled from the IIT Bombay Saraswati Pujo chanda tracker. Use it whenever someone wants to track donations, chanda, subscriptions, census-style visits, surveys or deliveries building by building, fix inconsistent building names, pull building names from OSM or Overpass, map last year's collection, or make a venue/route map for a flyer, even if they only say "we need to know which buildings are left".
license: MIT
---

# Field collection apps: one register of buildings, many volunteers, no paper

The real problem is never the form. It is that every volunteer writes the same building differently
("h2 b1", "H2-1", "H2 Building 1"), so totals cannot be added up and nobody knows what is left. Everything
below exists to protect one thing: **a single, agreed register of buildings with stable names and pins**,
which the collection book, the survey and every map read from.

Build in this order. Each step is useful alone, and each later step depends on the earlier one being right.

1. Building register (OSM + your own list) → `references/osm-register.md`, `scripts/osm_register.py`
2. Survey app to verify it on the ground → `references/apps.md`
3. Collection book that uses only register names → `references/apps.md`, `references/collection-book.md`
4. Maps and charts for the meeting → `references/maps-and-charts.md`

## 1. The building register

- **Start from OpenStreetMap, not from memory.** Campuses and colonies are usually mapped with names that
  include flat ranges, e.g. `H1 11 (121-134)`. Pull every *named* building in a bounding box with Overpass
  (`scripts/osm_register.py link` prints a ready URL). Why: an old hand-typed list was 73 buildings; OSM had
  146 residences, 84 of them missing from the list.
- **The user downloads, not you, if your sandbox can't reach Overpass.** Give them a GET link that returns CSV.
  The main server (overpass-api.de) answers **406** to some in-app browsers (WhatsApp, Instagram); give the
  mirror `overpass.kumi.systems` too, and Overpass Turbo (`https://overpass-turbo.eu/?R&Q=...`) as a last resort.
  Tell them to open it in real Chrome, not inside the messaging app. Do not try to route around a blocked
  network through CI or other workarounds.
- **Filter to what you visit.** Departments, labs, hostels, shops and outside housing societies are noise for
  a door-to-door round. Filter by name patterns of residential series (see the script), then let the user
  review the dropped list once.
- **Keep the OSM name in full, flat range included.** Users wanted `H1 11 (121-134)`, not a re-coded
  `H1 B11` with the range in a note: the board on the building and everyone's memory use the OSM-style name.
  Only tidy spacing (`B - 13(51-54)` → `B-13 (51-54)`). Offer, don't force, making series consistent
  (`H1 11` vs `H1-12`), because OSM itself is inconsistent.
- **Match against the existing list by distance (≈25 m), and report three groups:** missing, same, and
  *name differs*. The "name differs" group is the valuable one: it exposes mislabelled pins
  (e.g. a whole "type2 7/8/16" series that was really Type 1).
- **Say how old the data is.** An Overpass download is today's OSM, but each building was drawn when it was
  last mapped. Way IDs give only a rough era (≈2010 for ~5×10⁷, ≈2015 for ~3.5×10⁸, ≈2018 for ~6×10⁸,
  ≈2024 for ~1.5×10⁹); say "roughly" and that demolished buildings stay on OSM until someone deletes them.
- **Ship the register inside the app** (`osm-buildings.json` next to the HTML) instead of a live Overpass call.
  Live calls hang on busy servers and from local `content://` files, and the app looks broken.

## 2. Survey app (verify on the ground)

Full layout and data model in `references/apps.md`. The decisions that mattered:

- One full-screen map, **satellite by default** (Esri World Imagery) with an **OSM street** switch, live GPS dot,
  and an **OSM building names** overlay. Satellite tiles fail on some networks: after ~4 tile errors with no
  success, switch to street automatically and say so.
- Tap a dot → bottom sheet: **Name is correct / Save correction / Move pin / Demolished or not here**, plus a
  note. Show "OpenStreetMap nearby: H2-5 (33-40) · 14 m [Use name]" so volunteers copy, not type.
- **+ Add building** uses a centre cross on the map (move the map, not a tiny pin) and prefills from OSM.
- **Import OSM names** adds every missing register building as *"From OSM, to check"* (yellow). Imported
  rows do not count as checked until a person confirms one on the ground; otherwise progress lies.
- A **name builder** (series dropdown + number + wing/note in brackets, "+ New category…") for buildings OSM
  doesn't have; categories typed by one volunteer appear for all, inferred from saved names.
- Statuses with fixed colours and a legend: not checked (white), correct (green), corrected (blue),
  new (orange), from OSM to check (yellow), demolished/not found (grey).
- Export CSV and a clean JSON (demolished removed, `was` kept) that becomes the collection book's list.

## 3. Collection book

- Building dropdown fed only by the register; "+ Add a building" pins on satellite, so new names enter the
  register, not free text.
- Per entry: room/flat, floor, amount, **Cash | UPI | Cheque** pills on the amount's line (no emojis;
  users asked twice), status (given / not found / said no), volunteer name, optional bill book no. and
  comments, time. Payment starts unselected and clears after each save; warn (don't block) on missing
  floor, room or collector. Full field list in `references/collection-book.md`.
- Edit/remove only for 10 minutes after saving, enforced in Firestore rules as well as the UI.
- A tick after each save; collector colour dots; a third **Insights** page (running total, daily
  Cash/UPI/Cheque, day maps, best 15-minute slots, "Go back to" by floor) with tap-for-value charts.
- Phone-first, but a `min-width:1100px` grid layout so laptops use the width; check with
  `scripts/viewport_check.py`.
- Two apps from one file (field book at `/`, committee Insights at `/insights`, own password); more rounds (`/hostel`) with own look and data, one `/total` page; keep the book on the phone so reads stay inside the free limit (`scripts/book-cache.js`); live
  "who is where" markers, a big in-app number pad, liquid-glass look; see `references/collection-book.md`.
- First-time tour per tab, replayed from a **?** button; version number and change history from git,
  volunteers listed on the Citations page.
- "Nearest buildings left" with last year's amount faint beside each, and a **Map** button that jumps to the
  map tab, flies to the building and pulses a red ring for ~9 s.
- Campus map tab: circles by status/amount; same satellite→street fallback; call `invalidateSize()` when a
  hidden tab becomes visible or the map draws grey.
- Footer credit set by the user ("Developed by … Committee 2027 ♥") and an **ⓘ Sources** panel.

## 4. Backend, deploy and the user's own steps

- Firebase (Firestore + anonymous auth + a shared committee password stored as a members doc) on the free
  Spark plan; GitHub Actions deploys hosting on push. **Firestore rules do not deploy with hosting:** every new
  field or collection (e.g. `pay`, `survey`) needs the user to paste the rules in the console and Publish.
  Make the client degrade (save without the new field and show a notice) until they do.
- Check the live rules from the user's screenshot; "we already have it" often means the old rules.
- The user is not a developer: give tiny numbered steps with a time for each ("~2 min, from now on").
- Repo private does not mean site private: say clearly when a page (e.g. last-year amounts) is public to anyone
  with the link, and offer the password gate.

## 5. Maps, QR and charts for the meeting

See `references/maps-and-charts.md`: cleaning a hand-annotated screenshot into a print map (black and white,
solid line = vehicle, thick dots = walking), labels with a soft blurred halo, legend placement, QR to a
Google Maps pin checked by decoding at print size, year-on-year grouped bars and one "thought-provoking" chart.

## Credits and honesty

- Credit OSM data as "© OpenStreetMap contributors, ODbL 1.0", Esri imagery as "Esri, Maxar, Earthstar
  Geographics", in the map's attribution *and* an ⓘ panel. Put the credit where the data is actually used.
- If the basemap came from a Google Maps screenshot, don't label it OpenStreetMap; say so once.
- List only tools and skills actually used. Don't add private data descriptions the user didn't ask for.
- Approximate numbers (read off a chart) are labelled as approximate on the figure itself.
