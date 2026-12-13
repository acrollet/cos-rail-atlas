#!/usr/bin/env python3
"""Capture every app view across 1871-1971 for a visual review.
Usage: python3 app/tests/shoot.py <dist> <outdir> [sets]   (sets: map,zoom,topo,routes,schem,data,sel,phone,model,leaflet; visual review 2026-12-13)"""
import sys, os, json, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright

DIST, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
SETS = sys.argv[3].split(',') if len(sys.argv) > 3 else ['map', 'zoom', 'topo', 'routes', 'schem', 'data', 'sel', 'phone', 'model', 'leaflet']
os.makedirs(OUT, exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=DIST))
threading.Thread(target=s.serve_forever, daemon=True).start()
port = s.server_address[1]
base = f'http://127.0.0.1:{port}/index.html'
log = open(os.path.join(OUT, 'log.txt'), 'w')
def L(*a):
    print(*a); print(*a, file=log); log.flush()

READY = "() => window.__atlasMap && window.__atlasMap.isStyleLoaded() && window.__atlasMap.getLayer('seg-solid') && window.__atlasMap.loaded()"
def settle(page, ms=350):
    try:
        page.wait_for_function(READY, timeout=30000)
        page.evaluate("() => new Promise(r => { const m = window.__atlasMap; if (m.loaded()) requestAnimationFrame(() => r()); else m.once('idle', () => r()); })")
    except Exception as e:
        L('settle failed', e)
    page.wait_for_timeout(ms)
def set_year(page, y, m=7):
    v = y * 12 + m - 1
    page.evaluate(f"""() => {{ const s = document.getElementById('sl'); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
        set.call(s, '{v}'); s.dispatchEvent(new Event('input', {{bubbles: true}})); }}""")
    settle(page)

YEARS = list(range(1871, 1972))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    def newpage(w=1400, h=900, mobile=False):
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, is_mobile=mobile, has_touch=mobile)
        pg = ctx.new_page()
        pg.on('pageerror', lambda e: L('PAGEERROR', pg.url[-80:], str(e)[:300]))
        pg.on('console', lambda m: m.type in ('error', 'warning') and L('CONSOLE', m.type, m.text[:300]))
        pg.on('requestfailed', lambda r: L('REQFAIL', r.url))
        return pg

    if 'map' in SETS:
        pg = newpage(); pg.goto(base + '#date=1871-07-01&view=map'); settle(pg, 800)
        for y in YEARS:
            set_year(pg, y); pg.screenshot(path=f'{OUT}/map-{y}.png')
        L('map done')
    if 'zoom' in SETS:
        pg = newpage(); pg.goto(base + '#date=1871-07-01&view=map&at=38.83400,-104.82300,14.80'); settle(pg, 800)
        for y in range(1871, 1972, 5):
            set_year(pg, y); pg.screenshot(path=f'{OUT}/zoom-{y}.png')
        pg.goto(base + '#date=1905-07-01&view=map&at=38.84700,-104.86500,15.00'); settle(pg, 800)
        for y in (1890, 1905, 1925, 1960):
            set_year(pg, y); pg.screenshot(path=f'{OUT}/zoomwest-{y}.png')
        L('zoom done')
    if 'topo' in SETS:
        pg = newpage(); pg.goto(base + '#date=1871-07-01&view=map&layer=topo'); settle(pg, 800)
        for y in range(1871, 1972, 5):
            set_year(pg, y); pg.screenshot(path=f'{OUT}/topo-{y}.png')
        pg.goto(base + '#date=1907-07-01&view=map&layer=sanborn&at=38.83500,-104.84000,14.00'); settle(pg, 1200)
        pg.screenshot(path=f'{OUT}/sanborn-1907.png')
        pg.goto(base + '#date=1907-07-01&view=map&layer=sanborn&at=38.84700,-104.86800,16.00'); settle(pg, 1200)
        pg.screenshot(path=f'{OUT}/sanborn-099.png')
        L('topo done')
    if 'routes' in SETS:
        pg = newpage(); pg.goto(base + '#date=1871-07-01&view=routes'); settle(pg, 800)
        for y in range(1871, 1972, 5):
            set_year(pg, y); pg.screenshot(path=f'{OUT}/routes-{y}.png')
        L('routes done')
    if 'schem' in SETS:
        pg = newpage(); pg.goto(base + '#date=1871-07-01&view=schematic'); settle(pg, 800)
        for y in range(1871, 1972, 5):
            set_year(pg, y); pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/schem-{y}.png')
        L('schem done')
    if 'data' in SETS:
        pg = newpage(); pg.goto(base + '#date=1871-07-01&view=data'); settle(pg, 800)
        for y in range(1871, 1972, 10):
            set_year(pg, y); pg.screenshot(path=f'{OUT}/data-{y}.png')
            # scroll panel to the bottom too
            pg.evaluate("() => { const p = document.querySelector('#panel') || document.querySelector('aside'); if (p) p.scrollTop = p.scrollHeight; }")
            pg.wait_for_timeout(150); pg.screenshot(path=f'{OUT}/data-{y}-end.png')
            pg.evaluate("() => { const p = document.querySelector('#panel') || document.querySelector('aside'); if (p) p.scrollTop = 0; }")
        L('data done')
    if 'sel' in SETS:
        A = json.load(open(os.path.join(DIST, 'data', 'atlas.json')))
        segs = A['segments'] if isinstance(A['segments'], list) else list(A['segments'].values())
        places = A['places'] if isinstance(A['places'], list) else list(A['places'].values())
        ids = [x['id'] for x in segs[::7]] + [x['id'] for x in places[::3]] + list(A.get('routes', {}))[:3]
        for i in ids:
            pg = newpage(); pg.goto(base + f'#date=1907-07-01&view=map&sel={i}'); settle(pg, 600)
            pg.screenshot(path=f"{OUT}/sel-{i.replace(':', '_')}.png"); pg.close()
        pg = newpage(); pg.goto(base + '#date=1907-07-01&view=map'); settle(pg)
        for y in range(1871, 1972, 10):
            set_year(pg, y); pg.screenshot(path=f'{OUT}/events-{y}.png')
        L('sel done', len(ids))
    if 'phone' in SETS:
        pg = newpage(390, 844, True); pg.goto(base + '#date=1871-07-01&view=map'); settle(pg, 800)
        for y in range(1871, 1972, 10):
            set_year(pg, y); pg.screenshot(path=f'{OUT}/phone-{y}.png')
        pg.click('#sheet-handle'); pg.wait_for_timeout(400); pg.screenshot(path=f'{OUT}/phone-sheet.png')
        pg.goto(base + '#date=1903-07-01&view=schematic'); settle(pg, 800); pg.click('#sheet-handle'); pg.wait_for_timeout(400)
        pg.screenshot(path=f'{OUT}/phone-schem.png')
        pg.goto(base + '#date=1925-07-01&view=data'); settle(pg, 800); pg.click('#sheet-handle'); pg.wait_for_timeout(400)
        pg.screenshot(path=f'{OUT}/phone-data.png')
        L('phone done')
    if 'model' in SETS:
        M = json.load(open(os.path.join(DIST, 'data', 'models.json')))['models']
        pg = newpage()
        for m in M:
            mid = m.get('id') or m.get('subject')
            pg.goto(base + f'#date=1907-07-01&view=model&model={mid}'); settle(pg, 3000)
            pg.screenshot(path=f'{OUT}/model-{mid}.png')
        pg.goto(base + '#date=1907-07-01&view=map&at=38.82700,-104.82300,17.00'); settle(pg, 600)
        pg.evaluate("() => window.__atlasMap.easeTo({pitch: 60, bearing: -30, duration: 0})"); settle(pg, 800)
        pg.screenshot(path=f'{OUT}/extrude-1907.png')
        L('model done', len(M))
    if 'leaflet' in SETS:
        for y in range(1871, 1972, 5):
            pg = newpage(); pg.goto(f'http://127.0.0.1:{port}/atlas-leaflet.html#y={y}&m=7'); pg.wait_for_timeout(1500)
            pg.screenshot(path=f'{OUT}/leaflet-{y}.png'); pg.close()
        L('leaflet done')
    b.close()
