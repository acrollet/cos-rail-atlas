"""GOAL-2 E2: headless smoke test of the Leaflet prototype.

Usage: python3 app/tests/prototype_smoke.py <root> [page] [leaflet_dist_dir]
  root     directory to serve (the repo root, or app/dist)
  page     page under root (default site/atlas.html; atlas-leaflet.html in app/dist)
  leaflet  optional local leaflet/dist folder; the page loads Leaflet from cdnjs, and a
           sandbox without that host can serve a local copy instead

For each year 1890, 1903, 1917, 1928 and 1932 the page must load with no page errors,
show the year, and draw at least one segment; the street base must grow with the date (plat years). Exit status 1 on any failure.
"""
import functools, http.server, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright

root = os.path.abspath(sys.argv[1])
page = sys.argv[2] if len(sys.argv) > 2 else 'site/atlas.html'
leaflet = sys.argv[3] if len(sys.argv) > 3 else None


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=root))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{srv.server_address[1]}/{page}'

bad = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1400, 'height': 860})
    if leaflet:
        pg.route('**/leaflet.min.js', lambda r: r.fulfill(path=f'{leaflet}/leaflet.js', content_type='application/javascript'))
        pg.route('**/leaflet.min.css', lambda r: r.fulfill(path=f'{leaflet}/leaflet.css', content_type='text/css'))
    errs, streets = [], {}
    pg.on('pageerror', lambda e: errs.append(str(e)))
    for y in [1890, 1903, 1917, 1928, 1932]:
        errs.clear()
        pg.goto(f'{base}#y={y}&m=7')
        pg.reload()                      # the prototype reads the hash on load only
        pg.wait_for_timeout(1500)
        n = pg.evaluate("Object.keys(segL).filter(id => map.hasLayer(segL[id])).length")
        lab = pg.inner_text('#yr')
        roads = pg.evaluate("typeof roadG === 'undefined' ? -1 : Object.entries(roadG).filter(([k, l]) => k !== 'u' && map.hasLayer(l)).length")
        ok = not errs and str(y) in lab and n > 0 and roads != 0
        streets[y] = roads
        bad += not ok
        print('PASS' if ok else 'FAIL', y, lab, n, 'segments', errs[:2])
    b.close()
if streets.get(1890, 0) >= streets.get(1932, 0):
    bad += 1; print('FAIL streets do not grow with the date', streets)
else:
    print('PASS streets follow their plat year:', streets)
print(f'{5 - bad} of 5 years passed')
sys.exit(1 if bad else 0)
