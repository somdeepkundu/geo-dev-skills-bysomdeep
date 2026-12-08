"""Screenshot a static web app at phone and desktop sizes so layout can be checked by eye.

Usage: python3 viewport_check.py http://localhost:8765/index.html out_dir [--tabs entry,campus,insights]
Serve the app locally first (python3 -m http.server 8765). Needs: pip install playwright && playwright install chromium.
Writes <out_dir>/<size>_<tab>.png for 400x860 (phone), 820x1180 (tablet) and 1440x900 (desktop),
and prints any page errors. Wide screens should fill the width: side-by-side columns, no huge empty margins.
"""
import sys, os
from playwright.sync_api import sync_playwright
url, out = sys.argv[1], sys.argv[2]
tabs = (sys.argv[sys.argv.index('--tabs') + 1].split(',') if '--tabs' in sys.argv else [None])
os.makedirs(out, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, w, h in [('phone', 400, 860), ('tablet', 820, 1180), ('desktop', 1440, 900)]:
        pg = b.new_page(viewport={'width': w, 'height': h}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(1200)
        for t in tabs:
            if t:
                sel = f'nav [data-t="{t}"]'
                if pg.locator(sel).count(): pg.click(sel); pg.wait_for_timeout(900)
            pg.screenshot(path=f'{out}/{name}_{t or "page"}.png', full_page=True)
        print(name, 'errors:', errs or 'none')
