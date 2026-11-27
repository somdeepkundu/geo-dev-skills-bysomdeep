#!/usr/bin/env python3
"""Self-contained checks for osm_register.py (no network)."""
import csv, json, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from osm_register import tidy
ok = 0
def check(c, m):
    global ok
    if not c: print("FAIL", m); sys.exit(1)
    ok += 1
for raw, want in [("H1 11 (121-134)", "H1 11 (121-134)"), ("B - 13(51-54)", "B-13 (51-54)"),
                  ("Type1 -18 (209 -224)", "Type1-18 (209-224)"), ("H1 - 8 - (85-96)", "H1-8 (85-96)"),
                  ("2B- 22 (141 -164)", "2B-22 (141-164)"), ("Bungalow 1 (Directors Bungalow)", "Bungalow 1 (Directors Bungalow)")]:
    check(tidy(raw) == want, f"tidy {raw!r} -> {tidy(raw)!r}")
d = tempfile.mkdtemp()
with open(f"{d}/in.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["name", "@lat", "@lon", "@type", "@id"])
    w.writerows([["H2-5 (33-40)", 19.12492, 72.91253, "way", 1], ["C-8 (49-54)", 19.12751, 72.91731, "way", 2],
                 ["Mechanical Engineering Department", 19.1333, 72.9164, "way", 3], ["H2-5 (33-40)", 19.12492, 72.91253, "way", 4]])
json.dump([{"n": "h2 b5", "lat": 19.12490, "lng": 72.91255}], open(f"{d}/ours.json", "w"))
subprocess.run([sys.executable, f"{here}/osm_register.py", "build", f"{d}/in.csv", "--ours", f"{d}/ours.json",
                "--out", f"{d}/out.json", "--report", f"{d}/rep.csv"], check=True, capture_output=True)
out = json.load(open(f"{d}/out.json")); rep = list(csv.DictReader(open(f"{d}/rep.csv")))
check(len(out) == 2, "department dropped, duplicate merged")
check({r["status"] for r in rep} == {"missing", "name differs"}, "statuses")
check(next(r for r in rep if r["osm_name"].startswith("H2"))["our_nearest"] == "h2 b5", "matched within 25 m")
print(f"{ok} checks passed")
