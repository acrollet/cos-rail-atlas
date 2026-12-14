"""GOAL-2 E2: headless smoke test of the Leaflet prototype.

Usage: python3 app/tests/prototype_smoke.py <root> [page] [leaflet_dist_dir]
  root     directory to serve (the repo root, or app/dist)
  page     page under root (default site/atlas.html; atlas-leaflet.html in app/dist)
  leaflet  optional local leaflet/dist folder; the page loads Leaflet from cdnjs, and a
           sandbox without that host can serve a local copy instead

For each year 1890, 1903, 1917, 1928 and 1932 the page must load with no page errors,
show the year, and draw at least one segment; the street base must grow with the date (plat years).
GOAL-4 C5 (parity with the main map): the credit carries the nominal-curve disclosure (when the page draws the rounded
track, i.e. app/dist/atlas-leaflet.html), the cog railway and inclines are drawn in the cog ink with rack teeth, open line
ends carry rings, and the About dialog has the same sections as the main app's (read from index.html#about when served).
Third visual review (B34): app/dist/atlas-leaflet.html loads nothing from another host (Leaflet is served from
dist/vendor/leaflet); every request the page makes over the five years is recorded and checked.
Exit status 1 on any failure.
"""
from nav import open_at   # GOAL-5 A3: a full load without reload() (tests/nav.py)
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
    errs, streets, outside = [], {}, []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('request', lambda r: outside.append(r.url) if not r.url.startswith(('http://127.0.0.1:', 'data:', 'blob:', 'about:')) else None)
    for y in [1890, 1903, 1917, 1928, 1932]:
        errs.clear()
        open_at(pg, f'{base}#y={y}&m=7')   # the prototype reads the hash on load only: a full load each time
        pg.wait_for_timeout(1500)
        n = pg.evaluate("Object.keys(segL).filter(id => map.hasLayer(segL[id])).length")
        lab = pg.inner_text('#yr')
        roads = pg.evaluate("typeof roadG === 'undefined' ? -1 : Object.entries(roadG).filter(([k, l]) => k !== 'u' && map.hasLayer(l)).length")
        ok = not errs and str(y) in lab and n > 0 and roads != 0
        streets[y] = roads
        bad += not ok
        print('PASS' if ok else 'FAIL', y, lab, n, 'segments', errs[:2])
    b.close()
# ---- GOAL-4 C5: parity with the main map ----
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': 1400, 'height': 860})
    if leaflet:
        pg.route('**/leaflet.min.js', lambda r: r.fulfill(path=f'{leaflet}/leaflet.js', content_type='application/javascript'))
        pg.route('**/leaflet.min.css', lambda r: r.fulfill(path=f'{leaflet}/leaflet.css', content_type='text/css'))
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    open_at(pg, f'{base}#y=1925&m=7'); pg.wait_for_timeout(1500)
    credit = pg.inner_text('.leaflet-control-attribution')
    rounded = 'atlas-leaflet' in page
    st = pg.evaluate("""() => { const out = {cog: 0, cogOk: 0, rack: 0, ends: 0, endsOk: 0};
        for (const [id, l] of Object.entries(segL)) { const s = D.seg[id]; if (!map.hasLayer(l) || !(s.m === 'cog' || s.m === 'incline')) continue; out.cog++;
          l.eachLayer(x => { if (x.options.color === '#2f6b3f' && x.options.weight === 2.5) out.cogOk++; });
          if (rackL[id] && map.hasLayer(rackL[id])) rackL[id].eachLayer(x => { if (x.options.dashArray && x.options.weight === 8 && x.options.color === '#2f6b3f') out.rack++; }); }
        for (const [sid, m] of endL) if (map.hasLayer(m)) { out.ends++; if (m.options.color === '#24467a' && m.options.fillColor === '#f5d6c6' && m.getTooltip()) out.endsOk++; }
        out.nEnds = (D.ends || []).length; return out; }""")
    ok_credit = ('nominal radius' in credit) == rounded
    ok_cog = st['cog'] >= 2 and st['cogOk'] >= st['cog'] and st['rack'] >= st['cog']
    ok_ends = st['ends'] >= 3 and st['endsOk'] == st['ends'] if rounded else True
    pg.click('#about-b'); pg.wait_for_timeout(300)
    lh = pg.evaluate("() => [...document.querySelectorAll('#about h3')].map(h => h.textContent.trim())")
    ah = None
    if os.path.exists(os.path.join(root, 'index.html')) and rounded:
        a = b.new_page(); a.goto(base.rsplit('/', 1)[0] + '/index.html#about'); a.wait_for_selector('.about h3', timeout=30000)
        ah = a.evaluate("() => [...document.querySelectorAll('.about h3')].map(h => h.textContent.trim())"); a.close()
    ok_about = len(lh) >= 4 and (ah is None or lh == ah)
    b.close()
    for name, ok, det in (('credit carries the nominal-curve disclosure (rounded track only)', ok_credit, credit[-90:]),
                          ('cog railway and inclines in the cog ink with rack teeth, as on the main map', ok_cog, st),
                          ('open line ends carry rings with their reason, as on the main map', ok_ends, st),
                          ('About dialog has the main app\'s sections', ok_about, f'{lh} vs {ah}'),
                          ('no page errors (C5 checks)', not errs, errs[:2])):
        bad += not ok; print('PASS' if ok else 'FAIL', 'C5:', name, det)
if streets.get(1890, 0) >= streets.get(1932, 0):
    bad += 1; print('FAIL streets do not grow with the date', streets)
else:
    print('PASS streets follow their plat year:', streets)
n = 10
if 'atlas-leaflet' in page:   # the app's simpler map: nothing from another host (B34)
    n += 1
    if outside: bad += 1; print('FAIL the simpler map loads from other hosts:', sorted(set(outside))[:3])
    else: print('PASS the simpler map loads nothing from another host (Leaflet from vendor/leaflet)')
print(f'{n - bad} of {n} checks passed (5 years, 5 C5 parity checks{", no outside hosts" if n > 10 else ""})')
sys.exit(1 if bad else 0)
