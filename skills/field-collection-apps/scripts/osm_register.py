#!/usr/bin/env python3
"""Build a door-to-door building register from an Overpass CSV.

  osm_register.py link S W N E
  osm_register.py build interpreter.csv [--ours ours.json] [--out osm-buildings.json] [--report report.csv]
"""
import argparse, csv, json, math, re, sys, urllib.parse

# Residential series to keep. Edit for a new campus/colony; everything else is reported as dropped.
RESIDENTIAL = re.compile(
    r"^(H[12]\b|H[12][\s-]|2B|Type\s*\d|[A-D]\s*-?\s*\d|[A-D]\d|KV-|Bungalow|QIP|Tulsi|MW \d|Vidya Nivas|"
    r"Married Research|Project staff|Staff Hostel|.*\(\s*\d+\s*-\s*\d+\s*\))", re.I)

def link(s, w, n, e):
    box = f"{s},{w},{n},{e}"
    q = (f'[out:csv(name,::lat,::lon,::type,::id;true;",")][timeout:60];'
         f'(way["building"]["name"]({box});relation["building"]["name"]({box}););out center;')
    j = q.replace('[out:csv(name,::lat,::lon,::type,::id;true;",")]', '[out:json]')
    enc = lambda x: urllib.parse.quote(x, safe='')
    print("main CSV  :", "https://overpass-api.de/api/interpreter?data=" + enc(q))
    print("mirror CSV:", "https://overpass.kumi.systems/api/interpreter?data=" + enc(q))
    print("turbo     :", "https://overpass-turbo.eu/?R&Q=" + enc(j))

def tidy(n):
    n = re.sub(r"\s+", " ", n).strip()
    n = re.sub(r"\(\s*([^)]*?)\s*\)", lambda m: "(" + re.sub(r"\s*-\s*", "-", re.sub(r"\s*,\s*", ", ", m[1])) + ")", n)
    n = re.sub(r"(\S)\(", r"\1 (", n)
    i = n.find(" (")
    head, tail = (n[:i], n[i:]) if i > 0 else (n, "")
    return re.sub(r"\s*-\s*", "-", head).rstrip("-").strip() + tail

def dist(a, b):
    r = math.pi / 180
    x = (b[1] - a[1]) * r * math.cos((a[0] + b[0]) / 2 * r); y = (b[0] - a[0]) * r
    return math.hypot(x, y) * 6371e3

def build(a):
    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    ours = json.load(open(a.ours)) if a.ours else []
    keep, dropped, seen = [], [], set()
    for r in rows:
        name = (r.get("name") or "").strip()
        if not name: continue
        if not RESIDENTIAL.match(name): dropped.append(name); continue
        t = tidy(name)
        if t in seen: continue
        seen.add(t)
        p = (float(r["@lat"]), float(r["@lon"]))
        near, d = None, 1e9
        for b in ours:
            dd = dist(p, (b["lat"], b["lng"]))
            if dd < d: near, d = b, dd
        match = near["n"] if near and d < 25 else ""
        status = "missing" if not match else ("same" if re.sub(r"\W", "", match.lower()) == re.sub(r"\W", "", t.lower()) else "name differs")
        keep.append(dict(sug=t, osm=name, note="", lat=round(p[0], 6), lng=round(p[1], 6),
                         id=f'{r["@type"]}/{r["@id"]}', ours=match, m=round(d) if match else "", status=status))
    json.dump([{k: x[k] for k in ("sug", "osm", "note", "lat", "lng", "id")} for x in keep],
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if a.report:
        order = {"missing": 0, "name differs": 1, "same": 2}
        with open(a.report, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["status", "name", "osm_name", "our_nearest", "distance_m", "lat", "lng", "osm_id"])
            for x in sorted(keep, key=lambda x: (order[x["status"]], x["sug"])):
                w.writerow([x["status"], x["sug"], x["osm"], x["ours"], x["m"], x["lat"], x["lng"], x["id"]])
    from collections import Counter
    print(f"{len(rows)} named, kept {len(keep)}, dropped {len(dropped)}:", dict(Counter(x["status"] for x in keep)))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    l = sp.add_parser("link"); [l.add_argument(k, type=float) for k in "SWNE"]
    b = sp.add_parser("build"); b.add_argument("csv"); b.add_argument("--ours"); b.add_argument("--out", default="osm-buildings.json"); b.add_argument("--report")
    a = ap.parse_args()
    link(a.S, a.W, a.N, a.E) if a.cmd == "link" else build(a)
