# Building register from OpenStreetMap

## Get the data
`python3 scripts/osm_register.py link S W N E` prints three URLs (main server CSV, kumi mirror CSV, Overpass
Turbo). The CSV query is:

    [out:csv(name,::lat,::lon,::type,::id;true;",")][timeout:60];
    (way["building"]["name"](S,W,N,E);relation["building"]["name"](S,W,N,E););out center;

## Build the register
`python3 scripts/osm_register.py build interpreter.csv --ours ours.json --out osm-buildings.json --report report.csv`

- keeps names matching residential series (edit `RESIDENTIAL` in the script for a new place),
- tidies spacing but keeps the full name with flat ranges,
- matches each to the nearest building in `ours.json` (`[{n,lat,lng}]`) within 25 m,
- writes the app file (`[{sug, osm, note, lat, lng, id}]`) and a report sorted missing → name differs → same.

## Things that went wrong before
- Converting `H2-5 (33-40)` to `H2 B5` + note: users wanted the full OSM name back.
- Dropping duplicates by name only: OSM has two `H2 24` blocks with different flat ranges; dedupe by
  full name, not by series+number.
- Counting imported buildings as "checked": progress jumped to 159/159 before anyone walked.
