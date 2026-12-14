#!/usr/bin/env python3
"""Headless parity tests for the built app (docs/GOAL-2.md F2, F3, G4).
Usage: python3 tests/parity.py [dist-dir]   (default: dist). Needs: pip install playwright; playwright install chromium.
Serves the folder on a local port, drives it with Chromium and exits non-zero if any check fails.
Each check names the prototype feature it covers."""
import sys, os, json, threading, functools, http.server, socketserver, time
from playwright.sync_api import sync_playwright

DIST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'dist'))
results = []

def check(name, ok, detail=''):
    results.append((name, bool(ok), detail))
    print(('PASS ' if ok else 'FAIL ') + name + (f' ({detail})' if detail else ''))

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def serve():
    h = functools.partial(Quiet, directory=DIST)
    s = socketserver.TCPServer(('127.0.0.1', 0), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, s.server_address[1]

JS_READY = "() => window.__atlasMap && window.__atlasMap.isStyleLoaded() && window.__atlasMap.getLayer('seg-solid') && window.__atlasMap.loaded()"
def rendered(page, layer, prop='id'):
    return page.evaluate(f"""() => {{ const m = window.__atlasMap; return [...new Set(m.queryRenderedFeatures({{layers: ['{layer}']}}).map(f => f.properties['{prop}']))]; }}""")
def settle(page):
    page.wait_for_function(JS_READY, timeout=30000)
    page.evaluate("() => new Promise(r => { const m = window.__atlasMap; if (m.loaded()) requestAnimationFrame(() => r()); else m.once('idle', () => r()); })")
    page.wait_for_timeout(250)
def set_slider(page, year, month=7):
    v = year * 12 + month - 1
    page.evaluate(f"""() => {{ const s = document.getElementById('sl'); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
        set.call(s, '{v}'); s.dispatchEvent(new Event('input', {{bubbles: true}})); }}""")
    settle(page)

def _clock_min(s):
    """'10:40', '10:40 am' or '1:05 pm' -> minutes after midnight (None if unreadable)."""
    import re
    m = re.search(r'(\d{1,2}):(\d{2})\s*([ap]\.?m\.?)?', s, re.I)
    if not m: return None
    h, mi = int(m.group(1)), int(m.group(2)); ap = (m.group(3) or '').lower()
    if ap.startswith('p') and h < 12: h += 12
    if ap.startswith('a') and h == 12: h = 0
    return h * 60 + mi

srv, port = serve()
base = f'http://127.0.0.1:{port}/index.html'
atlas = json.load(open(os.path.join(DIST, 'data', 'atlas.json')))
models = json.load(open(os.path.join(DIST, 'data', 'models.json'))).get('models', []) if os.path.exists(os.path.join(DIST, 'data', 'models.json')) else []
# the 3D models switch (src/features.ts; owner request 2026-12-13): model-viewer checks run only when it is on
import re as _re_f
MODELS_ON = bool(_re_f.search(r'models:\s*true', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'features.ts')).read()))
if not MODELS_ON: models = []
with sync_playwright() as p:
    # GOAL-4 D5: ATLAS_BROWSER=webkit runs the same checks in Playwright WebKit (Safari's engine; tests/webkit_checks.py)
    BROWSER = os.environ.get('ATLAS_BROWSER', 'chromium')
    b = p.webkit.launch() if BROWSER == 'webkit' else p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    page = b.new_page(viewport={'width': 1400, 'height': 900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('requestfailed', lambda r: errors.append('request failed: ' + r.url))
    page.on('request', lambda r: (not r.url.startswith(f'http://127.0.0.1:{port}') and not r.url.startswith('data:') and not r.url.startswith('blob:')) and errors.append('external request: ' + r.url))
    page.goto(base + '#date=1907-07-01&view=map&at=38.83500,-104.83500,12.50')
    settle(page)

    # 1. Time slider in month steps, with play
    set_slider(page, 1903, 10)
    check('slider: month steps set the date', page.evaluate("() => +document.getElementById('sl').value") == 1903 * 12 + 9 and '1903' in page.inner_text('#yr'))
    page.click('#play'); page.wait_for_timeout(1300); page.click('#play')
    check('slider: play advances time', page.evaluate("() => +document.getElementById('sl').value") > 1903 * 12 + 9)

    # 2. Segments on and off by date
    page.evaluate("() => window.__atlasMap.jumpTo({center: [-104.835, 38.825], zoom: 12})")
    set_slider(page, 1895); a = set(rendered(page, 'seg-solid') + rendered(page, 'seg-low'))
    set_slider(page, 1910); c = set(rendered(page, 'seg-solid') + rendered(page, 'seg-low'))
    check('segments: on and off by date', 'seg:cheyenne-1' in c and 'seg:cheyenne-1' not in a and 'seg:broadmoor-old' in a and 'seg:broadmoor-old' not in c, f'{len(a)} lines in 1895, {len(c)} in 1910')

    # 3. Steam styled apart from streetcar
    steam = page.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers:['seg-solid','seg-low']}).filter(f => f.properties.steam).length")
    colour = json.dumps(page.evaluate("() => window.__atlasMap.getPaintProperty('seg-solid','line-color')"))
    check('steam lines styled apart', steam > 0 and '#24467a' in colour and '#231f1c' in colour, f'{steam} steam features drawn')

    # 4. Base-layer switch: roads, topo by nearest edition, Sanborn
    vis = lambda: page.evaluate("() => window.__atlasMap.getStyle().layers.filter(l => l.id.startsWith('ov-') && (l.layout||{}).visibility === 'visible').map(l => l.id)")
    page.select_option('#base', 'topo'); set_slider(page, 1907)
    v1907 = vis(); set_slider(page, 1946); v1946 = vis()
    page.select_option('#base', 'sanborn'); settle(page); vs = vis()
    page.select_option('#base', 'roads'); settle(page); vr = vis()
    check('base layers: topo nearest edition', v1907 == ['ov-usgs-topo-1909-125000-402962'] and v1946 == ['ov-usgs-topo-1942-125000-466822'], f'{v1907} / {v1946}')
    nsan = len(json.load(open(os.path.join(DIST, 'data', 'layers.json')))['sanborn'])
    check('base layers: Sanborn sheets and roads', len(vs) == nsan and nsan >= 2 and all(x.startswith('ov-sanborn') for x in vs) and vr == [], f'{vs}')

    # 5. Evidence panel: sources, rights, confidence, check status, clipping
    page.goto(base + '#date=1890-07-01&view=map&sel=seg:west-1'); settle(page)
    page.wait_for_function("() => (document.querySelector('#side h2')||{}).textContent?.includes('Colorado City')", timeout=10000)
    side = page.inner_text('#side')
    has_clip = page.locator('#side details summary', has_text='Page clipping').count()
    srcs = page.locator('#side .ev-src').all_inner_texts()   # event items say confidence and check status in words (owner feedback 2026-12-13)
    conf = sum('confidence ' in t for t in srcs); chk = sum(('read on the page' in t or 'quote found' in t) for t in srcs)
    # GOAL-4 A2: the basis sits behind "How this was drawn" (research notes); the summary leads the panel
    has_basis = page.locator('#how-drawn').count() == 1 and 'Basis:' in page.inner_text('#how-drawn') if page.locator('#how-drawn').count() else False
    if page.locator('#how-drawn').count(): page.click('#how-drawn summary'); has_basis = 'Basis:' in page.inner_text('#how-drawn')
    check('evidence panel: segment with summary, sources (under research notes), confidence, check status', 'Colorado City' in page.inner_text('#side h2') and has_basis and page.locator('#sel-sum').count() == 1 and 'linked events' in side.lower()
          and conf > 0 and chk > 0, f'{conf} confidence tags, {chk} check tags')
    page.goto(base + '#date=1892-01-01&view=map&sel=seg:spruce-1'); settle(page)
    page.wait_for_function("() => (document.querySelector('#side h2')||{}).textContent?.includes('Spruce')", timeout=10000)
    has_clip += page.locator('#side details summary', has_text='Page clipping').count()
    check('evidence panel: rights and a public-domain clipping', 'rights:' in page.inner_text('#side').lower() and has_clip > 0, f'{has_clip} clippings')
    page.click('#back'); page.wait_for_selector('#scope')

    # 6. Event feed with scope filter
    set_slider(page, 1917)
    n_all = page.locator('#side .ev').count(); page.select_option('#scope', 'steam'); n_steam = page.locator('#side .ev').count()
    page.select_option('#scope', 'all')
    check('event feed: scope filter', n_all > n_steam >= 0 and n_all > 0, f'{n_all} all, {n_steam} steam')

    # 7. Data tab with the nine charts
    page.click('button[role=tab]:has-text("Data")'); page.wait_for_selector('.chart')
    n = page.locator('.chart').count()
    check('data tab: nine charts', n == 9, f'{n} charts')
    page.click('button[role=tab]:has-text("Events")')

    # 8. Photo pins follow the slider
    # a photo whose camera lies inside the map limit (the topo box, owner request 2026-12-13): the Pikes Peak summit and
    # Palmer Lake views lie outside it
    _bx = json.load(open(os.path.join(DIST, 'data', 'layers.json'))).get('box') or [[-180, -90], [180, 90]]
    inbox = lambda c: _bx[0][0] <= c['lon'] <= _bx[1][0] and _bx[0][1] <= c['lat'] <= _bx[1][1]
    ph = [m for m in atlas['media'].values() if m.get('camera') and inbox(m['camera']) and (m.get('path') or '').lower().endswith(('.jpg', '.jpeg', '.png'))][0]
    page.evaluate(f"() => window.__atlasMap.jumpTo({{center: [{ph['camera']['lon']}, {ph['camera']['lat']}], zoom: 13}})")
    import re
    ys = [int(x) for x in re.findall(r'1[89]\d\d', str(ph['date']['raw']))] or [1871]
    set_slider(page, ys[0]); on = rendered(page, 'photos'); set_slider(page, 1960); off = rendered(page, 'photos')
    check('photo pins follow the slider', ph['id'] in on and ph['id'] not in off, ph['id'])

    # Streets follow the slider: only streets platted by the chosen year, plus the undated ones
    page.evaluate("() => window.__atlasMap.jumpTo({center: [-104.82, 38.84], zoom: 12})")
    set_slider(page, 1885); y1885 = [y for y in rendered(page, 'roads', 'y') if y is not None]
    set_slider(page, 1965); y1965 = [y for y in rendered(page, 'roads', 'y') if y is not None]
    und = rendered(page, 'roads-undated', 'y')
    check('streets appear from their plat year', y1885 and max(y1885) <= 1885 and max(y1965) > 1900 and len(und) > 0,
          f'1885: {len(y1885)} years up to {max(y1885 or [0])}; 1965: up to {max(y1965 or [0])}')

    # F3a. Low-confidence track is dashed
    page.evaluate("() => window.__atlasMap.jumpTo({center: [-104.835, 38.825], zoom: 12})"); set_slider(page, 1895)
    dash = page.evaluate("() => window.__atlasMap.getPaintProperty('seg-low','line-dasharray')")
    low = rendered(page, 'seg-low')
    lows = {k for k, s in atlas['segments'].items() if s['confidence'] == 'low'}
    check('F3: low-confidence track is dashed', bool(dash) and len(low) > 0 and set(low) <= lows, f'{len(low)} dashed lines in 1895')

    # F3b. Deep links restore the view
    page.goto(base + '#date=1925-06-01&view=map&at=38.80000,-104.84000,14.00&sel=seg:cheyenne-1&layer=topo'); page.reload(); settle(page)
    page.wait_for_function("() => (document.querySelector('#side h2')||{}).textContent?.includes('Cañon')", timeout=10000)
    st = page.evaluate("() => { const m = window.__atlasMap, c = m.getCenter(); return {lat: c.lat, lon: c.lng, z: m.getZoom(), sl: +document.getElementById('sl').value, base: document.getElementById('base').value}; }")
    check('F3: deep link restores date, position, selection and layer',
          abs(st['lat'] - 38.8) < 1e-3 and abs(st['lon'] + 104.84) < 1e-3 and abs(st['z'] - 14) < 0.05 and st['sl'] == 1925 * 12 + 5 and st['base'] == 'topo'
          and 'Cañon' in page.inner_text('#side h2'), json.dumps(st))
    page.evaluate("() => window.__atlasMap.jumpTo({center: [-104.83, 38.83], zoom: 13})"); page.wait_for_timeout(500)
    check('F3: the hash follows the view', 'at=38.83000,-104.83000,13.00' in page.evaluate('() => location.hash'))

    # G4. Model viewer (only when models exist): orbit view, provenance, assumed parts, links from panels and map
    if models:
        m = models[0]['id']
        page.goto(base + f'#date=1907-07-01&view=model&model={m}'); page.reload(); page.wait_for_selector('.model-side h2', timeout=20000)
        page.wait_for_timeout(2500)
        px = page.evaluate("""() => { const c = document.querySelector('.model-canvas canvas'); const g = c.getContext('webgl2') || c.getContext('webgl');
            const d = new Uint8Array(4); g.readPixels(c.width/2|0, c.height/2|0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, d); return [...d]; }""")
        side = page.inner_text('.model-side')
        check('G4: model viewer shows the model with provenance and assumed parts', 'PARAMETERS' in side.upper() and 'ASSUMED' in side.upper() and px[:3] != [235, 230, 218], f'{m}, centre pixel {px}')
        page.screenshot(path=os.path.join(os.path.dirname(__file__), 'model-' + m + '.png'))
        page.click('.model-top button:has-text("Close")')
        for mm in models:
            subj = mm['subjects'][0]
            if subj.startswith('place:'):
                page.goto(base + f'#date=1910-07-01&view=map&sel={subj}'); settle(page)
                page.wait_for_selector('#side button:has-text("View 3D reconstruction")', timeout=10000)
                page.click('#side button:has-text("View 3D reconstruction")'); page.wait_for_selector('.model-side h2', timeout=20000)
                ok = mm['title'][:20] in page.inner_text('.model-side h2'); page.click('.model-top button:has-text("Close")')
                fp = page.evaluate(f"() => {{ const m = window.__atlasMap; m.jumpTo({{center: [{mm['footprint'][0][0]}, {mm['footprint'][0][1]}], zoom: 17}}); return true; }}") if mm.get('footprint') else False
                settle(page)
                on_map = mm['id'] in rendered(page, 'footprints') if mm.get('footprint') else True
                check(f"G4: place panel links to the model and its footprint is on the map ({mm['id']})", ok and on_map)
            elif subj.startswith('veh:'):
                page.goto(base + '#date=1920-07-01&view=data'); page.reload(); page.wait_for_selector('.roster')
                page.click(f'tr[data-vehicle="{subj}"] button'); page.wait_for_selector('.model-side h2', timeout=20000)
                check(f"G4: roster links to the vehicle model ({mm['id']})", mm['title'][:20] in page.inner_text('.model-side h2'))
                page.click('.model-top button:has-text("Close")')

    # GOAL-3 B5. Street labels show the name in use at the slider date
    page.goto(base + '#date=1905-07-01&view=map&at=38.8405,-104.852,15.2'); page.reload(); settle(page); page.wait_for_selector('.slabel')
    h05 = page.eval_on_selector_all('.slabel.hist', 'els => els.map(e => e.textContent)')
    page.goto(base + '#date=1925-07-01&view=map&at=38.8405,-104.852,15.2'); page.reload(); settle(page); page.wait_for_selector('.slabel')
    h25 = page.eval_on_selector_all('.slabel.hist', 'els => els.map(e => e.textContent)')
    check('B5: street labels use the name of the time (Huerfano St in 1905, Colorado Ave in 1925)', 'Huerfano St' in h05 and not h25, f'1905: {sorted(set(h05))[:6]}')

    # GOAL-3 A5 and D4. Place footprints from the Sanborn sheets; modelled buildings extruded when the map is tilted
    page.goto(base + '#date=1910-07-01&view=map&at=38.82590,-104.82470,17.5'); page.reload(); settle(page)
    fps = page.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers:['footprints']}).map(f => f.properties.id)")
    page.evaluate("() => window.__atlasMap.jumpTo({pitch: 55})"); page.wait_for_timeout(400); settle(page)
    ext = page.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers:['footprints-3d']}).map(f => [f.properties.id, f.properties.h, f.properties.hs])")
    page.screenshot(path=os.path.join(os.path.dirname(__file__), 'extrusion.png'))
    check('A5/D4: building footprints from the Sanborn sheets; the car house model stands up when tilted, sourced height in brown',
          'place:csrt-car-house-1890' in fps and any(e[0] == 'csi-car-house-1902' and e[1] > 5 and e[2] for e in ext), f'footprints {sorted(set(fps))[:4]}; extruded {ext[:2]}')

    # GOAL-3 C1. Routes as operated: nearest snapshot, coloured by route, each route listed with its source
    routes = atlas.get('routes', {})
    page.goto(base + '#date=1924-07-01&view=routes&at=38.83,-104.83,12.5'); page.reload(); settle(page)
    page.wait_for_selector('#snap-label')
    lab = page.inner_text('#snap-label')
    r1925 = sorted(k for k, r in routes.items() if r['snapshot'] == '1925-06-06')
    shown = set(rendered(page, 'routes'))
    listed = page.eval_on_selector_all('[data-route]', 'els => els.map(e => e.dataset.route)')
    srcs = page.inner_text('#side')
    check('C1: routes tab shows the nearest snapshot, coloured by route, with sources',
          'June 1925' in lab and set(r1925) <= shown and set(r1925) <= set(listed) and srcs.count('Electric Railway Journal') >= len(r1925),
          f'{len(shown & set(r1925))} of {len(r1925)} routes drawn')
    page.click('[data-route="rt:1925-4"] button'); page.wait_for_selector('#side h2:has-text("Route 4")'); settle(page)
    hi = page.evaluate("() => JSON.stringify(window.__atlasMap.getFilter('seg-sel'))")
    check('C1: a route opens its panel and highlights its track', all(x['id'] in hi for x in routes['rt:1925-4']['segments']))
    page.goto(base + '#date=1902-07-01&view=routes'); page.reload(); page.wait_for_selector('#snap-label')
    check('C1: the snapshot follows the slider', 'October 1903' in page.inner_text('#snap-label'))

    # GOAL-3 C2. Generated schematic: octilinear lines; clicking a line opens the evidence panel
    page.goto(base + '#date=1924-07-01&view=schematic'); page.reload(); page.wait_for_selector('.schem polyline')
    pts = page.eval_on_selector_all('.schem polyline[data-route^="rt:"]', 'els => els.map(e => e.getAttribute("points"))')
    def octi(ps):
        c = [tuple(map(float, q.split(','))) for q in ps.split()]
        for (x0, y0), (x1, y1) in zip(c, c[1:]):
            dx, dy = abs(x1 - x0), abs(y1 - y0)
            if dx > 0.5 and dy > 0.5 and abs(dx - dy) > 1.0: return False
        return True
    first = page.eval_on_selector('.schem polyline[data-route="rt:1925-1"]', 'e => e.getAttribute("data-route")')
    page.dispatch_event('.schem polyline[data-route="rt:1925-1"]', 'click'); page.wait_for_selector('#back')
    seg_title = page.inner_text('#side h2')
    check('C2: schematic lines are octilinear and open the evidence panel', len(pts) > 5 and all(octi(x) for x in pts) and bool(first)
          and any(seg_title == s['line_name'] for s in atlas['segments'].values()), f'{len(pts)} route lines; clicked to "{seg_title}"')

    # GOAL-3 C3. Depot departure board: nearest dated timetable; none for a depot without one
    page.goto(base + '#date=1939-07-01&view=map&sel=place:drg-depot'); page.reload(); page.wait_for_selector('.board')
    b39 = page.inner_text('.board'); n39 = page.locator('.board tbody tr').count()
    page.goto(base + '#date=1909-07-01&view=map&sel=place:drg-depot'); page.reload(); page.wait_for_selector('.board')
    b09 = page.inner_text('.board')
    page.goto(base + '#date=1900-07-01&view=map&sel=place:gulf-depot'); page.reload(); page.wait_for_selector('#side h2')
    none = 'No timetable in the collection' in page.inner_text('#side')
    check('C3: departure board shows the nearest timetable, and says when there is none',
          'November 1939' in b39 and n39 >= 6 and 'December 1909' in b09 and none, f'{n39} trains in 1939')

    # GOAL-3 C4. Phone layout at 390 x 844
    ph = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    ph.on('pageerror', lambda e: errors.append('phone: ' + str(e)))
    ph.goto(base + '#date=1907-07-01&view=map'); ph.reload(); ph.wait_for_selector('#sheet-handle')
    ph.wait_for_function(JS_READY, timeout=30000)
    box = lambda sel: ph.eval_on_selector(sel, 'e => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }')
    sl, hd, mp = box('#sl'), box('#sheet-handle'), box('#map')
    small = ph.eval_on_selector_all('button.b, select, #sheet-handle', 'els => els.filter(e => e.offsetParent && (e.getBoundingClientRect().height < 44 || e.getBoundingClientRect().width < 44)).map(e => e.textContent || e.id)')
    wide = ph.evaluate('() => document.documentElement.scrollWidth')
    ph.click('#sheet-handle'); ph.wait_for_timeout(400); sheet_open = box('#sheet')
    ph.click('[role=tab]:has-text("Data")'); ph.wait_for_selector('.roster')
    wide_data = ph.evaluate('() => Math.max(document.documentElement.scrollWidth, document.getElementById("side").scrollWidth)')
    mb = [0, 0, 0, 0]
    if MODELS_ON:
        ph.click('.roster button.lnk'); ph.wait_for_selector('.model-side h2', timeout=20000)
        mb = box('.modal-body')
        ph.screenshot(path=os.path.join(os.path.dirname(__file__), 'phone-model.png'))
    ok = (sl[3] >= 44 and sl[2] > 300 and mp[3] > 300 and hd[1] < 844 and not small and wide <= 390 and wide_data <= 392
          and sheet_open[3] > 600 and mb[0] >= 0 and mb[2] <= 390 and mb[3] <= 844)
    check('C4: phone layout (390x844): slider, map, bottom sheet, 44 px targets, Data tab and model viewer fit', ok,
          f'slider {sl[3]:.0f}px high, small targets {small[:3]}, page width {wide}, data width {wide_data}, model {mb}')
    ph.close()

    # visual review 2026-12-13: regressions for the bugs found and fixed
    warns = []
    def fresh(h):   # a new page per link: the app rewrites the hash with the map position as it moves
        p_ = b.new_page(viewport={'width': 1400, 'height': 900})
        p_.on('console', lambda m: m.type in ('error', 'warning') and 'GL Driver' not in m.text and warns.append(m.text[:120]))
        p_.goto(base + h); settle(p_); return p_
    vr = fresh('#date=1875-07-01&view=routes')
    none75 = vr.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers: ['routes']}).length") == 0 and 'within ten years' in vr.inner_text('#snap-label')
    vr.close(); vr = fresh('#date=1903-07-01&view=routes')
    some03 = vr.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers: ['routes']}).length") > 0
    check('VR: routes only within ten years of a dated source', none75 and some03, f'1875 none: {none75}, 1903 drawn: {some03}')
    vr.close(); vr = fresh('#date=1907-07-01&view=map&layer=sanborn&at=38.84442,-104.86062,16.30')
    c = vr.evaluate("() => { const c = window.__atlasMap.getCenter(); return [c.lat, c.lng, window.__atlasMap.getZoom()]; }")
    check('VR: a Sanborn deep link keeps its position', abs(c[0] - 38.84442) < 0.0005 and abs(c[1] + 104.86062) < 0.0005 and abs(c[2] - 16.3) < 0.05, f'{c}')
    vr.close(); vr = fresh('#date=1930-07-01&view=map')
    b0 = vr.evaluate("() => { const b = window.__atlasMap.getBounds(); return [b.getWest(), b.getSouth(), b.getEast(), b.getNorth()]; }")
    # the lines that leave the map (data 2026-12-13: traced to the box edge) are marked where the drawing stops: zoom out to see them
    vr.evaluate("() => { const L = window.__atlasMap; L.fitBounds([[-105.06, 38.59], [-104.70, 38.97]], {duration: 0}); }"); settle(vr)
    ends = rendered(vr, 'ends')
    check('VR: open line ends are marked; the opening view shows Manitou to Broadmoor', len(ends) > 0 and b0[0] <= -104.92 and b0[1] <= 38.78,
          f'{len(ends)} end markers; view {[round(x, 3) for x in b0]}')
    vr.close(); vr = fresh('#date=1907-07-01&view=map&sel=seg:mt-1')
    check('VR: a deep link to a line not in service moves the date into its life', '1919' in vr.inner_text('#yr') and len(rendered(vr, 'seg-sel')) > 0, vr.inner_text('#yr'))
    vr.close(); vr = fresh('#date=1903-07-01&view=schematic')
    fs = vr.evaluate("() => { const t = document.querySelector('.schem text'); return t ? t.getBoundingClientRect().height : 0; }")
    check('VR: schematic labels readable; no style warnings in the console', fs >= 9 and not warns, f'label height {fs:.1f}px; warnings {warns[:2]}')
    vr.close()

    # visual review follow-ups (2026-12-13): chart axes, street-label placement, places with no position, Leaflet links
    vr = fresh('#date=1925-07-01&view=data')
    ax = vr.evaluate("() => [...document.querySelectorAll('.chart')].map(c => c.querySelectorAll('.ytick text').length)")
    check('VR2: every chart has a y-axis scale (min and max labels)', ax and all(n >= 2 for n in ax), f'tick labels per chart {ax}')
    vr.close(); vr = fresh('#date=1906-07-01&view=map&at=38.83400,-104.82300,14.80')
    vr.wait_for_timeout(400)
    lab = vr.evaluate("""() => { const m = window.__atlasMap, c = m.getContainer().getBoundingClientRect();
      const els = [...document.querySelectorAll('.slabel')];
      const names = els.map(e => e.dataset.name);
      const marks = m.queryRenderedFeatures({layers: ['places', 'photos', 'ends']}).map(f => m.project(f.geometry.coordinates));
      const out = els.filter(e => { const r = e.firstChild.getBoundingClientRect(); return r.left < c.left || r.right > c.right || r.top < c.top || r.bottom > c.bottom; }).length;
      const onMark = els.filter(e => { const r = e.firstChild.getBoundingClientRect();
        return marks.some(q => q.x + c.left > r.left && q.x + c.left < r.right && q.y + c.top > r.top && q.y + c.top < r.bottom); }).length;
      return [names.length, names.length - new Set(names).size, out, onMark]; }""")
    check('VR2: street labels once per name in the view, inside the map, off the markers', lab[0] > 10 and lab[1:] == [0, 0, 0],
          f'{lab[0]} labels, {lab[1]} repeated, {lab[2]} past the edge, {lab[3]} on a marker')
    vr.close(); vr = fresh('#date=1907-07-01&view=map&sel=place:adams-crossing')
    c0 = vr.evaluate("() => window.__atlasMap.getCenter()")
    check('VR2: a place with no position says so', vr.locator('#no-position').count() == 1 and 'not known' in vr.inner_text('#no-position'), f'centre {c0}')
    vr.close()
    lf = b.new_page(viewport={'width': 1400, 'height': 900})
    lf.on('pageerror', lambda e: errors.append('leaflet: ' + str(e)))
    lf.goto(f'http://127.0.0.1:{port}/atlas-leaflet.html'); lf.wait_for_timeout(1500)
    bb = lf.evaluate("() => { const b = map.getBounds(); return [b.getWest(), b.getSouth(), b.getEast(), b.getNorth()]; }")
    lf.evaluate("() => { location.hash = 'y=1925&m=7&sel=seg:manitou-1'; }"); lf.wait_for_timeout(800)
    yr = lf.inner_text('#yr'); head = lf.inner_text('#side h2')
    lf.evaluate("() => { location.hash = 'date=1913-10-01&sel=place:adams-crossing'; }"); lf.wait_for_timeout(800)
    yr2 = lf.inner_text('#yr'); nopos = lf.locator('#no-position').count()
    check('VR2: Leaflet fallback opens on the whole network and follows link changes',
          bb[0] <= -104.92 and bb[1] <= 38.78 and bb[2] >= -104.77 and '1925' in yr and head and '1913' in yr2 and nopos == 1,
          f'view {[round(x, 3) for x in bb]}; after links: {yr} "{head}", {yr2}, no-position note {nopos}')
    lf.close()

    # Accessibility pass (2026-12-13, Lane 3)
    a = b.new_page(viewport={'width': 1400, 'height': 900})
    a.on('pageerror', lambda e: errors.append('a11y: ' + str(e)))
    a.goto(base + '#date=1907-07-01&view=map'); settle(a)
    seen, ring = [], {}
    for _ in range(40):
        a.keyboard.press('Tab')
        r = a.evaluate("() => { const e = document.activeElement; const cs = getComputedStyle(e); return [e.id || (e.classList.contains('maplibregl-canvas') ? 'canvas' : e.className || e.tagName), cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2]; }")
        seen.append(r[0]); ring[r[0]] = r[1]
    need = ['play', 'sl', 'base', 'tab-events']
    check('A11Y: slider, play, layer switch, map and tabs are reached by Tab with a visible focus ring',
          all(n in seen for n in need) and all(ring[n] for n in need) and ring.get('canvas'), f'order {seen[:8]}')
    a.focus('#tab-events'); a.keyboard.press('ArrowRight'); a.wait_for_timeout(200)
    t1 = a.evaluate("() => [document.activeElement.id, document.querySelector('[role=tab][aria-selected=true]').id, document.getElementById('tab-data').getAttribute('aria-controls'), document.querySelectorAll('[role=tab][tabindex=\"0\"]').length]")
    check('A11Y: tabs follow the tablist pattern (arrow keys, one tab stop, aria-controls)', t1[0] == 'tab-data' and t1[1] == 'tab-data' and t1[2] == 'tabpanel' and t1[3] == 1, f'{t1}')
    capt = a.evaluate("() => [...document.querySelectorAll('.chart table')].every(t => t.querySelector('caption') && t.querySelectorAll('th[scope=col]').length >= 3)")
    check('A11Y: chart tables have captions and column headers', capt and a.locator('.chart table').count() == 9)
    a.focus('#sl'); a.keyboard.press('ArrowRight'); a.wait_for_timeout(1000)
    live = a.evaluate("() => { const e = document.getElementById('date-live'); return [e.getAttribute('aria-live'), e.textContent, document.getElementById('sl').getAttribute('aria-valuetext')]; }")
    check('A11Y: a polite live region announces the date', live[0] == 'polite' and 'Aug 1907' in live[1] and live[2] == 'Aug 1907', f'{live}')
    if MODELS_ON:
        a.goto(base + '#date=1910-07-01&view=map&sel=place:csi-power-house-1902'); a.reload(); settle(a)
        a.focus('#side button:has-text("View 3D reconstruction")'); a.keyboard.press('Enter'); a.wait_for_selector('.model-side h2', timeout=20000); a.wait_for_timeout(800)
        inside = a.evaluate("() => !!document.activeElement.closest('[role=dialog]')")
        a.focus('.model-canvas'); az0 = a.evaluate("() => document.querySelector('.model-canvas').dataset.az"); a.keyboard.press('ArrowLeft'); a.wait_for_timeout(100)
        az1 = a.evaluate("() => document.querySelector('.model-canvas').dataset.az")
        a.keyboard.press('Escape'); a.wait_for_timeout(300)
        back = a.evaluate("() => [!document.querySelector('[role=dialog]'), document.activeElement.textContent]")
        check('A11Y: model viewer takes focus, turns with the arrow keys, closes with Escape and returns focus', inside and az1 is not None and az1 != az0 and back[0] and '3D' in back[1], f'focus inside {inside}, azimuth {az0}->{az1}, after Escape {back}')
    a.goto(base + '#date=1925-06-01&view=routes'); a.reload(); settle(a)
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    cr = lambda x, y: (max(lum(x), lum(y)) + 0.05) / (min(lum(x), lum(y)) + 0.05)
    cols = sorted(set(a.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers: ['routes']}).map(f => f.properties.color)")))
    case = a.evaluate("() => window.__atlasMap.getPaintProperty('routes-case', 'line-color')")
    ncase = a.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers: ['routes-case']}).length")
    worst = min(cr(c, case) for c in cols) if cols else 0
    a.select_option('#base', 'sanborn'); settle(a); sv = a.evaluate("() => window.__atlasMap.getLayoutProperty('seg-case', 'visibility')")
    a.select_option('#base', 'topo'); settle(a); tv = a.evaluate("() => window.__atlasMap.getLayoutProperty('seg-case', 'visibility')")
    check('A11Y: every route colour sits on a white casing (>= 3:1) on each base; lines get a light edge on topo and Sanborn',
          cols and ncase > 0 and worst >= 3 and sv == 'visible' and tv == 'visible', f'{len(cols)} colours, worst {worst:.2f}:1')
    a.close()
    rm = b.new_context(viewport={'width': 1400, 'height': 900}, reduced_motion='reduce').new_page()
    rm.goto(base + '#date=1900-01-01&view=map'); settle(rm)
    t0 = rm.evaluate("() => +document.getElementById('sl').value"); rm.click('#play'); rm.wait_for_timeout(1700); rm.click('#play')
    t1 = rm.evaluate("() => +document.getElementById('sl').value")
    rm.goto(base + '#date=1925-06-01&view=ride&sel=rt:1925-4&step=1'); rm.reload(); settle(rm); rm.click('#ride-next'); rm.wait_for_timeout(60)
    moving = rm.evaluate("() => window.__atlasMap.isMoving() || window.__atlasMap.isEasing()")
    check('A11Y: reduced motion: play steps a year at a time, ride moves the map without animation', (t1 - t0) % 12 == 0 and 12 <= t1 - t0 <= 24 and not moving, f'{t0}->{t1}, moving {moving}')
    rm.context.close()

    # Ride the line (view=ride)
    rd = b.new_page(viewport={'width': 1400, 'height': 900})
    rd.on('pageerror', lambda e: errors.append('ride: ' + str(e)))
    rd.goto(base + '#date=1925-06-01&view=ride&sel=rt:1925-4&step=1'); settle(rd); rd.wait_for_selector('.ride-card')
    rsegs = [x['id'] for x in routes['rt:1925-4']['segments']]
    n = len(rsegs); order = []
    for k in range(n):
        order.append(rd.eval_on_selector('.ride-card', 'e => e.dataset.seg'))
        if k < n - 1: rd.focus('.ride-card'); rd.keyboard.press('ArrowRight'); rd.wait_for_timeout(120)
    rd.wait_for_timeout(450)   # hash writes are coalesced (at most one per 250 ms; owner bug report 2026-12-13)
    h = rd.evaluate('() => location.hash'); last = rd.inner_text('.ride-card h3'); live = rd.inner_text('#ride-live')
    cur = rd.evaluate("() => window.__atlasMap.getFilter('ride-cur')")
    check('Ride: steps through every segment of the route once, by keyboard, with no stops or times added',
          sorted(order) == sorted(rsegs) and f'step={n}' in h and f'step {n} of {n}' in last.lower() and order[-1] in json.dumps(cur) and 'Step' in live,
          f'{n} steps; hash {h[-30:]}')
    rd.keyboard.press('Home'); rd.wait_for_timeout(150)
    sec = rd.inner_text('.ride-card').lower()
    check('Ride: each step shows its evidence, events and photographs; Home goes back to the start',
          rd.eval_on_selector('.ride-card', 'e => e.dataset.step') == '1' and rd.locator('.ride-card .sum').count() == 1 and rd.locator('.ride-card > details.rn').count() == 1
          and 'how this was drawn' in sec and 'linked events' in sec and 'photographs within' in sec)   # GOAL-4 A2: summary first, basis under research notes
    rd.goto(base + '#date=1903-10-01&view=ride&sel=rt:1903-canon&step=2'); rd.reload(); settle(rd); rd.wait_for_selector('.ride-card')
    ok = rd.eval_on_selector('.ride-card', 'e => e.dataset.step') == '2' and rd.input_value('#ride-route') == 'rt:1903-canon'
    rd.select_option('#ride-route', 'rt:1903-manitou'); rd.wait_for_timeout(300)
    check('Ride: deep link restores route and step; choosing a route starts at step 1',
          ok and 'sel=rt:1903-manitou' in rd.evaluate('() => location.hash') and rd.eval_on_selector('.ride-card', 'e => e.dataset.step') == '1')
    rd.close()
    ph = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    ph.goto(base + '#date=1925-06-01&view=ride&sel=rt:1925-1&step=1'); ph.reload(); ph.wait_for_selector('.ride-card'); ph.wait_for_function(JS_READY, timeout=30000)
    small = ph.eval_on_selector_all('#side button.b, #ride-route', 'els => els.filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).length')
    wide = ph.evaluate('() => Math.max(document.documentElement.scrollWidth, document.getElementById("side").scrollWidth)')
    check('Ride: phone layout (390x844): 44 px controls, no sideways scroll', small == 0 and wide <= 392, f'small {small}, width {wide}')
    ph.close()

    # Photo viewpoints (docs/PLAN.md): a pin with a stated bearing flies to the camera, turns and tilts, with the photo
    # beside the map; a pin with no bearing goes to the position only and says the direction is not known
    cams = {m['id']: m['camera'] for m in atlas['media'].values() if m.get('camera') and (m.get('path') or '').lower().endswith(('.jpg', '.jpeg', '.png'))}
    wb = sorted(k for k, c in cams.items() if c['bearing'] is not None); nb = sorted(k for k, c in cams.items() if c['bearing'] is None and inbox(c))
    vpp = b.new_page(viewport={'width': 1400, 'height': 900}); vpp.on('pageerror', lambda e: errors.append('viewpoint: ' + str(e)))
    vpp.goto(base + '#date=1903-10-01&view=map'); settle(vpp)
    k0 = [k for k in wb if 'srj-1903' in k][0]; c0 = cams[k0]   # an SRJ 1903 view: its pin is drawn on the 1903 date
    vpp.evaluate(f"() => window.__atlasMap.jumpTo({{center: [{c0['lon']}, {c0['lat']}], zoom: 15}})"); settle(vpp)
    pt = vpp.evaluate(f"() => {{ const p = window.__atlasMap.project([{c0['lon']}, {c0['lat']}]); const r = document.getElementById('map').getBoundingClientRect(); return [r.x + p.x, r.y + p.y]; }}")
    vpp.mouse.click(pt[0], pt[1]); vpp.wait_for_selector('.vp-go', timeout=5000)
    btn = vpp.inner_text('.vp-go'); vpp.click('.vp-go')
    vpp.wait_for_function("() => !window.__atlasMap.isMoving()", timeout=15000); vpp.wait_for_timeout(300)
    st = vpp.evaluate("() => { const m = window.__atlasMap; return [m.getBearing(), m.getPitch(), m.querySourceFeatures('sight').length]; }")
    want = c0['bearing'] if c0['bearing'] <= 180 else c0['bearing'] - 360
    card = vpp.inner_text('#vp') if vpp.locator('#vp').count() else ''
    focus = vpp.evaluate("() => document.activeElement && document.activeElement.id")
    check('Viewpoints: a pin with a stated bearing has "View from here"; it flies to the camera, turns to the bearing and tilts, the photo beside the map, focus on its close button',
          btn == 'View from here' and abs(st[0] - want) < 1 and st[1] > 45 and st[2] >= 1 and vpp.locator('#vp img').count() == 1
          and f"{round(c0['bearing'])}°" in card and focus == 'vp-close', f"{k0}: bearing {st[0]:.0f}, pitch {st[1]:.0f}")
    vpp.keyboard.press('Escape'); vpp.wait_for_function("() => !window.__atlasMap.isMoving()", timeout=10000); vpp.wait_for_timeout(200)
    lv = vpp.evaluate("() => [window.__atlasMap.getBearing(), window.__atlasMap.getPitch(), window.__atlasMap.querySourceFeatures('sight').length]")
    # keyboard only: the list reaches a photo with no bearing
    vpp.focus('#vp-list summary'); vpp.keyboard.press('Enter')
    vpp.focus(f'#vp-list button[data-photo="{nb[0]}"]'); vpp.keyboard.press('Enter')
    vpp.wait_for_function("() => !window.__atlasMap.isMoving()", timeout=15000); vpp.wait_for_timeout(300)
    c1 = cams[nb[0]]; ctr = vpp.evaluate("() => { const c = window.__atlasMap.getCenter(); return [c.lng, c.lat, window.__atlasMap.getBearing(), window.__atlasMap.getPitch()]; }")
    card = vpp.inner_text('#vp') if vpp.locator('#vp').count() else ''
    check('Viewpoints: Esc leaves the view (level, north up); by keyboard, a photo with no bearing goes to its camera position only and says the direction is not known',
          abs(lv[0]) < 1 and lv[1] < 1 and lv[2] == 0 and abs(ctr[0] - c1['lon']) < 0.002 and abs(ctr[1] - c1['lat']) < 0.002 and abs(ctr[2]) < 1 and ctr[3] < 1
          and 'direction of view not known' in card.lower(), f"{nb[0]}")
    vpp.close()
    rv = b.new_context(viewport={'width': 1400, 'height': 900}, reduced_motion='reduce').new_page()
    rv.goto(base + '#date=1903-10-01&view=map'); settle(rv)
    rv.click('#vp-list summary'); rv.click(f'#vp-list button[data-photo="{wb[-1]}"]'); rv.wait_for_timeout(60)
    mv = rv.evaluate("() => [window.__atlasMap.isMoving() || window.__atlasMap.isEasing(), window.__atlasMap.getPitch()]")
    check('Viewpoints: reduced motion goes to the viewpoint without flying', not mv[0] and mv[1] > 45, str(mv))
    rv.context.close()

    # Field mode (view=field): mocked geolocation only; real GPS and the artifact viewer's permission policy are untested
    seg = atlas['segments']['seg:west-1']['geometry']; cs = seg['coordinates'] if seg['type'] == 'LineString' else seg['coordinates'][0]
    lon, lat = cs[len(cs) // 2]
    fc = b.new_context(viewport={'width': 1400, 'height': 900}, geolocation={'latitude': lat, 'longitude': lon}, permissions=['geolocation'])
    fp = fc.new_page(); fp.on('pageerror', lambda e: errors.append('field: ' + str(e)))
    fp.goto(base + '#date=1907-07-01&view=field'); settle(fp); fp.click('#field-gps'); fp.wait_for_selector('#field-res', timeout=10000)
    txt = fp.inner_text('#field-res'); h = fp.evaluate('() => location.hash')
    here_pt = fp.evaluate("() => window.__atlasMap.querySourceFeatures('here').length")
    check('Field: "Use my location" lists what ran within 150 m, now and over time, with distance and bearing; GPS not written to the link',
          fp.locator('#field-res li[data-seg="seg:west-1"]').count() >= 1 and int(fp.eval_on_selector('#field-res', 'e => e.dataset.nNow')) >= 1
          and ' m ' in txt and '°' in txt and 'pt=' not in h and here_pt > 0, f'{fp.eval_on_selector("#field-res", "e => [e.dataset.nNow, e.dataset.nAll]")}')
    fc.close()
    dc = b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)   # no permission granted: denied
    dp = dc.new_page(); dp.goto(base + '#date=1907-07-01&view=field'); dp.wait_for_function(JS_READY, timeout=30000)
    dp.click('#field-gps'); dp.wait_for_function("() => document.getElementById('field-msg').textContent.includes('refused')", timeout=10000)
    dp.click('#field-pick')
    box = dp.eval_on_selector('#map', 'e => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + 120]; }')
    dp.mouse.click(box[0], box[1]); dp.wait_for_selector('#field-res', timeout=10000)
    try: dp.wait_for_function("() => location.hash.includes('pt=')", timeout=3000)   # the link is written after a short coalescing delay
    except Exception: pass
    h = dp.evaluate('() => location.hash')
    check('Field: a refused permission says so and the "pick a point on the map" fallback works; the picked point is in the link',
          'pick a point on the map' in dp.inner_text('#side').lower() and 'pt=' in h and dp.eval_on_selector('#field-pick', 'e => e.getAttribute("aria-pressed")') == 'false', h[-40:])
    dc.close()

    # A day at the depot (view=day): printed depot times only, on a clock; nothing is placed between depots
    dy = b.new_page(viewport={'width': 1400, 'height': 900})
    dy.on('pageerror', lambda e: errors.append('day: ' + str(e)))
    dclock = lambda pg: pg.evaluate("() => +document.getElementById('day-clock').value")
    def dset(pg, m):
        pg.evaluate(f"""() => {{ const s = document.getElementById('day-clock'); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
            set.call(s, '{m}'); s.dispatchEvent(new Event('input', {{bubbles: true}})); }}""")
        settle(pg)
    trains = lambda pg: pg.eval_on_selector_all('#day-now [data-train]', 'els => Object.fromEntries(els.map(e => [e.dataset.train, e.dataset.act]))')
    dy.goto(base + '#date=1939-11-01&view=day&t=1040'); settle(dy); dy.wait_for_selector('#day-now')
    h = dy.evaluate('() => location.hash'); marks = rendered(dy, 'day-act')
    ok = (dy.get_attribute('#tab-day', 'aria-selected') == 'true' and dclock(dy) == 640 and dy.get_attribute('#day-clock', 'aria-valuetext') == '10:40 AM'
          and 'view=day' in h and 't=1040' in h and 'date=1939-11' in h and set(marks) == {'place:drg-depot', 'place:atsf-depot-1917'})
    dy.evaluate("() => { location.hash = '#date=1909-12-01&view=day&t=1157'; }"); dy.wait_for_timeout(300); settle(dy)
    check('Day: deep link restores the view, date and clock (t=HHMM); a followed link re-applies them; depots with trains are marked',
          ok and dclock(dy) == 717 and 'December 1909' in dy.inner_text('#day-source'), f'{h}; marks {marks}')
    t57 = trains(dy); m57 = rendered(dy, 'day-act')
    dy.focus('#day-clock'); dy.keyboard.press('ArrowLeft'); settle(dy); t56 = trains(dy)
    check('Day: 1909 D&RG No. 5 arrives at the Rio Grande depot at its printed 11:57 AM, and not a minute before',
          t57.get('svc:1909-12-00') == 'arrives' and m57 == ['place:drg-depot'] and 'svc:1909-12-00' not in t56 and dclock(dy) == 716, f'{t57} / {t56}')
    dset(dy, 640); a40 = trains(dy)   # still on the 1909 timetable: no 1939 train may appear
    dy.goto(base + '#date=1939-11-01&view=day&t=1042'); dy.reload(); settle(dy); dy.wait_for_selector('#day-now'); s42 = trains(dy)
    dset(dy, 645); s45 = trains(dy); dset(dy, 625); s25 = trains(dy); m25 = rendered(dy, 'day-act'); txt25 = dy.inner_text('#day-now')
    ri_place = next((sv.get('place') for sv in atlas['services'] if sv['id'] == 'svc:1939-11-13'), None)
    check('Day: 1939 No. 1 Scenic Limited stands at the Rio Grande depot between its printed 10:40 and 10:45 AM and departs at 10:45; '
          'the Rock Island train at 10:25 AM is listed without a map mark',
          s42.get('svc:1939-11-00') == 'stands' and s45.get('svc:1939-11-00') == 'departs' and s25.get('svc:1939-11-13') == 'arrives'
          # GOAL-4 B2: once the Rock Island station is placed from evidence (station-place link), its train is marked there
          and ((m25 == [ri_place]) if ri_place else (m25 == [] and 'not marked on the map' in txt25)) and 'svc:1939-11-00' not in a40, f'{s42} / {s45} / {s25}; marks {m25}')
    check('Day: the view says printed depot times are exact, positions between depots are illustrative at an assumed speed, and what about streetcars',
          all(w in dy.inner_text('#day-note').lower() for w in ('printed depot times are exact', 'assumed speed', 'no times between', 'streetcar')))
    dset(dy, 600); dy.wait_for_timeout(900)
    live = dy.eval_on_selector('#day-live', 'e => [e.getAttribute("aria-live"), e.textContent]')
    dy.focus('#day-play'); dy.keyboard.press('Space'); dy.wait_for_timeout(150); on = dy.get_attribute('#day-play', 'aria-pressed')
    dy.wait_for_timeout(2000); dy.keyboard.press('Space'); off = dy.get_attribute('#day-play', 'aria-pressed'); c1 = dclock(dy)
    dy.wait_for_timeout(400); c2 = dclock(dy)
    dy.focus('#day-clock'); dy.keyboard.press('PageUp'); c3 = dclock(dy)
    check('Day: keyboard play and pause (Space on the button), Page Up moves an hour; a polite live region gives the clock',
          on == 'true' and off == 'false' and c1 > 605 and c1 == c2 and c3 == c2 + 60 and live[0] == 'polite' and '10:00 AM' in live[1], f'{on}/{off} clock 600->{c1}->{c3}; live {live}')
    dy.close()
    rm = b.new_context(viewport={'width': 1400, 'height': 900}, reduced_motion='reduce').new_page()
    rm.goto(base + '#date=1939-11-01&view=day&t=1040'); settle(rm); rm.wait_for_selector('#day-play')
    rm.click('#day-play'); rm.wait_for_timeout(2400); r1 = dclock(rm); rm.click('#day-play')
    check('Day: reduced motion steps from one printed time to the next', r1 == 645, f'10:40 AM -> {r1}')
    rm.context.close()
    ph = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    ph.goto(base + '#date=1939-11-01&view=day&t=1040'); ph.reload(); ph.wait_for_selector('#day-now'); ph.wait_for_function(JS_READY, timeout=30000)
    small = ph.eval_on_selector_all('#side button.b, #day-clock, #day-now button.lnk, #sheet-handle', 'els => els.filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).map(e => e.id || e.textContent)')
    wide = ph.evaluate('() => Math.max(document.documentElement.scrollWidth, document.getElementById("side").scrollWidth)')
    ph.click('#sheet-handle'); ph.wait_for_timeout(400)
    pb = ph.eval_on_selector('#day-play', 'e => { const r = e.getBoundingClientRect(); return [r.top, r.bottom]; }')
    ph.tap('#day-next'); ph.wait_for_timeout(200)
    check('Day: phone layout (390x844): 44 px targets, no sideways scroll, clock and play inside the open sheet',
          not small and wide <= 392 and 0 < pb[0] and pb[1] < 844 and dclock(ph) == 645, f'small {small[:3]}, width {wide}, play {pb}')
    ph.close()

    # ---- the Day view's moving scene (owner decisions 2026-12-13): trains on their lines, illustrative streetcars ----
    import math as _m
    def _dm(a, b):
        kx = 111320 * _m.cos(_m.radians(a[1])); return _m.hypot((a[0] - b[0]) * kx, (a[1] - b[1]) * 110574)
    def _dline(p, ids):
        best = 1e12
        for sid in ids:
            g = atlas['segments'][sid]['geometry']; ls = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
            for ln in ls:
                for a, c in zip(ln, ln[1:]):
                    kx = 111320 * _m.cos(_m.radians(p[1])); ax, ay = (a[0] - p[0]) * kx, (a[1] - p[1]) * 110574; cx, cy = (c[0] - p[0]) * kx, (c[1] - p[1]) * 110574
                    dx, dy_ = cx - ax, cy - ay; L = dx * dx + dy_ * dy_; f = max(0, min(1, -(ax * dx + ay * dy_) / L)) if L else 0
                    best = min(best, _m.hypot(ax + f * dx, ay + f * dy_))
        return best
    VEH = "() => (window.__dayLayer ? window.__dayLayer.vehicles : []).map(v => ({ id: v.id, kind: v.kind, svc: v.svc || null, route: v.route || null, lon: v.lon, lat: v.lat, resting: v.resting }))"
    def dpage(h, vp_=None, mob=False, rmo='no-preference'):
        x = b.new_context(viewport=vp_ or {'width': 1400, 'height': 900}, is_mobile=mob, has_touch=mob, reduced_motion=rmo).new_page()
        x.on('pageerror', lambda e: errors.append('daymove: ' + str(e)))
        x.goto(base + h); settle(x); x.wait_for_selector('#day-play'); x.wait_for_timeout(300); return x
    def vat(x, m):
        dset(x, m); x.wait_for_timeout(150); return {v['id']: v for v in x.evaluate(VEH)}
    drg = atlas['places']['place:drg-depot']; drgp = (drg['lon'], drg['lat'])
    x = dpage('#date=1909-12-01&view=day&t=1157')
    a57 = vat(x, 717).get('tr:svc:1909-12-00'); a45 = vat(x, 705).get('tr:svc:1909-12-00')
    on57 = a57 and _dm((a57['lon'], a57['lat']), drgp) < 150
    on45 = a45 and _dm((a45['lon'], a45['lat']), drgp) > 800 and _dline((a45['lon'], a45['lat']), ['seg:drg-main-n', 'seg:drg-main-s']) < 3 and a45['lat'] > drg['lat']
    check('DAYMOVE: 1909 D&RG No. 5 is at the Rio Grande depot at its printed 11:57 AM, and 12 minutes before is on the D&RG line north of it (southbound from Denver)',
          on57 and on45, f"11:57 {a57 and round(_dm((a57['lon'], a57['lat']), drgp))} m from depot; 11:45 {a45 and round(_dm((a45['lon'], a45['lat']), drgp))} m, {a45 and round(_dline((a45['lon'], a45['lat']), ['seg:drg-main-n', 'seg:drg-main-s']), 1)} m off the line")
    x.close()
    x = dpage('#date=1939-11-01&view=day&t=1040')
    b40 = vat(x, 640).get('tr:svc:1939-11-00'); b44 = vat(x, 644).get('tr:svc:1939-11-00'); b30 = vat(x, 630).get('tr:svc:1939-11-00'); b55 = vat(x, 655).get('tr:svc:1939-11-00')
    ok39 = (b40 and b44 and _dm((b40['lon'], b40['lat']), drgp) < 150 and (b40['lon'], b40['lat']) == (b44['lon'], b44['lat']) and b30 and b55
            and _dm((b30['lon'], b30['lat']), drgp) > 800 and b30['lat'] > drg['lat'] and _dline((b30['lon'], b30['lat']), ['seg:drg-main-n', 'seg:drg-main-s']) < 3
            and b55['lat'] < drg['lat'] and _dm((b55['lon'], b55['lat']), drgp) > 800)
    mt = atlas['places']['place:atsf-depot-1917']; mtp = (mt['lon'], mt['lat'])
    m30 = vat(x, 450).get('tr:svc:1939-11-20'); m20 = vat(x, 440).get('tr:svc:1939-11-20'); dlist = x.inner_text('#day-depot-only') if x.locator('#day-depot-only').count() else ''
    mt_link = any(l['id'] == 'seg:mt-sfe' for l in atlas['routes'].get('rt:1939-mt', {}).get('segments', []))   # GOAL-4 B8: the depot link is drawn
    check('DAYMOVE: 1939 D&RGW No. 1 stands at the Rio Grande depot 10:40-10:45 AM as printed, comes in from the north before and leaves south after, on its line',
          ok39, f'{b30 and (round(b30["lat"], 4))} -> {b40 and round(_dm((b40["lon"], b40["lat"]), drgp))} m -> {b55 and round(b55["lat"], 4)}')
    check('DAYMOVE: the 1939 Midland Terminal motor car No. 4 is at the Santa Fe depot at its printed 7:30 AM and nowhere on a line before (listed as depot only while its link to the Midland line is not drawn)',
          m30 and m30['kind'] == 'motor' and _dm((m30['lon'], m30['lat']), mtp) < (150 if mt_link else 5)
          and ((m20 is None or _dm((m20['lon'], m20['lat']), mtp) > 100) if mt_link else (m20 is None and 'Midland Terminal' in dlist and 'not drawn' in dlist)), f'link drawn {mt_link}; {m30}; {m20}; {dlist[:90]}')
    x.close()
    x = dpage('#date=1903-10-01&view=day&t=1200'); v03 = list(vat(x, 720).values())
    sc03 = [v for v in v03 if v['kind'] == 'streetcar']
    far = [(v['id'], round(_dline((v['lon'], v['lat']), [l['id'] for l in atlas['routes'][v['route']]['segments']]), 1)) for v in sc03]
    far = [f for f in far if f[1] > 3]
    leg = x.inner_text('#day-legend') if x.locator('#day-legend').count() else ''
    known = x.inner_text('#day-known') if x.locator('#day-known').count() else ''
    x.evaluate("() => { location.hash = '#date=1939-11-01&view=day&t=1200'; }"); x.wait_for_timeout(400); settle(x)
    sc39 = [v for v in x.evaluate(VEH) if v['kind'] == 'streetcar']; leg39 = x.inner_text('#day-legend') if x.locator('#day-legend').count() else ''
    x.evaluate("() => { location.hash = '#date=1914-07-01&view=day&t=1200'; }"); x.wait_for_timeout(400); settle(x)
    sc14 = [v for v in x.evaluate(VEH) if v['kind'] == 'streetcar']
    check('DAYMOVE: streetcars run in 1903 (SRJ snapshot) and lie on their route (under 3 m); none in 1914 (no snapshot within 10 years) or 1939',
          len(sc03) >= 6 and not far and not sc14 and not sc39, f'{len(sc03)} cars in 1903, off-route {far[:3]}; 1914 {len(sc14)}; 1939 {len(sc39)}')
    check('DAYMOVE: with illustrative streetcars on the map the legend says so (routes from the source, timing assumed) and the panel has a known / assumed block with each basis',
          'illustrative' in leg.lower() and 'assumed' in leg.lower() and 'Street Railway Journal' in leg and 'known' in known.lower() and 'assumed' in known.lower()
          and ('1907 Information Guide' in known or 'Giles' in known) and 'illustrative' not in leg39.lower(), f'{leg[:80]} | {known[:60]}')
    x.close()
    # popup and follow mode
    x = dpage('#date=1925-06-06&view=day&t=1200')
    tgt = x.evaluate("() => { const L = window.__dayLayer, m = window.__atlasMap; const c = m.getCanvas().getBoundingClientRect(); for (const v of L.vehicles) { if (v.kind !== 'streetcar') continue; const p = m.project([v.lon, v.lat]); if (p.x > 60 && p.y > 60 && p.x < c.width - 400 && p.y < c.height - 150) return [p.x + c.left, p.y + c.top, v.id]; } return null; }")
    pop_ok = False; pin_ok = False
    if tgt:
        x.mouse.move(tgt[0] + 1, tgt[1] + 1); x.wait_for_timeout(300)
        pop = x.evaluate("() => { const e = document.querySelector('.veh-pop'); return e ? [e.dataset.vehicle, e.querySelectorAll('.veh-assumed li').length, e.querySelectorAll('.veh-evidenced li').length, e.textContent] : null; }")
        pop_ok = bool(pop) and pop[1] >= 3 and pop[2] >= 1 and 'Illustrative' in pop[3] and 'assumed' in pop[3]
        x.mouse.click(tgt[0] + 1, tgt[1] + 1); x.wait_for_timeout(300); pin_ok = x.locator('.veh-pop button.veh-follow').count() == 1
    check('DAYMOVE: hovering a streetcar shows what it is, what is evidenced and what is assumed; a click pins it with a follow button', pop_ok and pin_ok, f'{tgt and tgt[2]}: {pop_ok}/{pin_ok}')
    x.keyboard.press('Escape'); x.wait_for_timeout(100)
    x.focus('#day-follow-pick'); x.keyboard.press('Tab'); x.keyboard.press('Enter'); x.wait_for_timeout(500)
    fol = x.locator('#day-unfollow').count() == 1
    near_ = x.evaluate("() => { const m = window.__atlasMap, L = window.__dayLayer, c = m.getContainer(); const id = document.getElementById('day-legend-stop') ? true : false; const v = L.vehicles.find(v => v.id === (window.__fid || '')); return id; }")
    centred = x.evaluate("() => { const m = window.__atlasMap, L = window.__dayLayer; const c = m.getContainer(); return L.vehicles.some(v => { const p = m.project([v.lon, v.lat]); return Math.abs(p.x - c.clientWidth / 2) < 4 && Math.abs(p.y - c.clientHeight / 2) < 4; }); }")
    said_ = x.inner_text('#day-live')
    x.keyboard.press('Escape'); x.wait_for_timeout(300); left1 = x.locator('#day-unfollow').count() == 0 and x.locator('#day-follow').count() == 1
    x.focus('#day-follow'); x.keyboard.press('Enter'); x.wait_for_timeout(300); x.focus('#day-unfollow'); x.keyboard.press('Enter'); x.wait_for_timeout(300)
    left2 = x.locator('#day-unfollow').count() == 0
    check('DAYMOVE: follow mode is entered from the keyboard (Follow button), keeps the vehicle centred, is announced, and is left by Esc or the Stop following button',
          fol and near_ and centred and 'Following' in said_ and left1 and left2, f'follow {fol}, chip {near_}, centred {centred}, said {said_[:50]!r}, esc {left1}, button {left2}')
    x.close()
    # smooth play moves vehicles between frames; reduced motion moves them only at the printed-time steps
    x = dpage('#date=1903-10-01&view=day&t=1200')
    x.click('#day-play'); pos = []
    # the moving vehicles (a car standing at a terminal for its layover does not move; GOAL-4: the 1903 printed layovers)
    for _ in range(6): pos.append(json.dumps([v for v in x.evaluate(VEH) if not v['resting']][:3])); x.wait_for_timeout(120)
    x.click('#day-play'); x.close()
    rmx = dpage('#date=1903-10-01&view=day&t=1150', rmo='reduce')
    f0 = rmx.evaluate("() => window.__dayLayer.frames"); rmx.click('#day-play'); rpos = []
    for _ in range(10): rpos.append(json.dumps(rmx.evaluate(VEH))); rmx.wait_for_timeout(150)
    f1 = rmx.evaluate("() => window.__dayLayer.frames"); rmx.click('#day-play'); rmx.close()
    check('DAYMOVE: play moves vehicles smoothly; with reduced motion nothing moves between printed-time steps (no animation loop)',
          len(set(pos)) >= 4 and len(set(rpos)) <= 2 and f1 - f0 <= 6, f'{len(set(pos))} distinct of 6 frames; reduced: {len(set(rpos))} distinct of 10 samples, {f1 - f0} redraws in 1.5 s')
    # history writes at the fastest speed; night shading by the clock
    HC2 = "window.__hc = []; for (const k of ['replaceState', 'pushState']) { const f = history[k].bind(history); history[k] = (...a) => { window.__hc.push(performance.now()); return f(...a); }; }"
    x = b.new_page(viewport={'width': 1440, 'height': 900}); x.add_init_script(HC2); x.goto(base + '#date=1925-06-06&view=day&t=0600'); settle(x); x.wait_for_selector('#day-play')
    x.click('#day-speed-15'); x.evaluate("() => { window.__hc = []; }"); x.click('#day-play'); x.wait_for_timeout(10500); x.click('#day-play'); x.wait_for_timeout(800)
    hc = x.evaluate("() => window.__hc"); ts_ = sorted(hc); pk = max([sum(1 for u in ts_ if t0 <= u < t0 + 10000) for t0 in ts_] or [0]); c15 = dclock(x)
    dset(x, 1380); x.wait_for_timeout(100); n23 = x.evaluate("() => { const s = document.getElementById('day-shade'); return [s.dataset.night, +getComputedStyle(s).opacity]; }")
    dset(x, 720); x.wait_for_timeout(100); n12 = x.evaluate("() => { const s = document.getElementById('day-shade'); return [s.dataset.night, +getComputedStyle(s).opacity]; }")
    x.close()
    check('DAYMOVE: 10 s of play at 15 min/s makes under 40 history writes per 10 s and covers over two hours of clock', pk < 40 and c15 > 360 + 120, f'{len(hc)} writes, peak {pk}; clock 6:00 -> {c15 // 60}:{c15 % 60:02d}')
    check('DAYMOVE: night shading is on at 11:00 PM and off at 12:00 noon (sun computed for the date)', n23[0] == '1' and n23[1] > 0.3 and n12[0] == '0' and n12[1] == 0, f'23:00 {n23}; 12:00 {n12}')
    # phone layout
    ph = dpage('#date=1903-10-01&view=day&t=1200', {'width': 390, 'height': 844}, True)
    lg = ph.eval_on_selector('#day-legend', "e => { const r = e.getBoundingClientRect(), m = document.getElementById('map').getBoundingClientRect(); return [r.top >= m.top, r.bottom <= m.bottom + 1, r.height, m.height, e.innerText]; }")
    ph.click('#sheet-handle'); ph.wait_for_timeout(400)
    small = ph.eval_on_selector_all('.day-speed button.b, #day-follow, #day-follow-pick, #day-play', 'els => els.filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).map(e => e.id || e.textContent)')
    wide = ph.evaluate('() => Math.max(document.documentElement.scrollWidth, document.getElementById("side").scrollWidth)')
    ph.context.close()
    check('DAYMOVE: phone (390x844): the key sits inside the map and says positions are illustrative; speed and follow controls are 44 px; no sideways scroll',
          lg[0] and lg[1] and lg[2] < lg[3] * 0.4 and 'illustrative' in lg[4].lower() and not small and wide <= 392, f'legend {lg[2]:.0f}/{lg[3]:.0f} px; small {small}; width {wide}')

    # ---- visual review 2 (2026-12-13) ----
    VIS = """pts => { const m = window.__atlasMap, cv = m.getContainer(), sh = document.getElementById('sheet');
        const r = cv.getBoundingClientRect(), s = sh ? sh.getBoundingClientRect() : null;
        const under = s && s.top < r.bottom && s.top > r.top ? r.bottom - s.top : 0;
        return pts.filter(([x, y]) => { const q = m.project([x, y]); return !(q.x >= 0 && q.x <= cv.clientWidth && q.y >= 0 && q.y <= cv.clientHeight - under); }); }"""
    def pts_of(g):
        c = g['coordinates']
        return [list(x) for x in (c if g['type'] == 'LineString' else [q for part in c for q in part])]
    PL = atlas['places']
    def ppt(i): return [PL[i]['lon'], PL[i]['lat']]
    # B2: "Use my location" must never put the device position into the link, by at= or pt=, on any later move
    glat, glon = 38.84123, -104.81234
    for vp_ in ({'width': 1400, 'height': 900}, {'width': 390, 'height': 844}):
        gc = b.new_context(viewport=vp_, geolocation={'latitude': glat, 'longitude': glon}, permissions=['geolocation'])
        gp = gc.new_page(); gp.on('pageerror', lambda e: errors.append('gps: ' + str(e)))
        gp.goto(base + '#date=1910-07-01&view=field'); settle(gp)
        hs = []
        gp.click('#field-gps'); gp.wait_for_selector('#field-res', timeout=10000); gp.wait_for_timeout(1200); hs.append(gp.evaluate('() => location.hash'))
        gp.click('#tab-events'); gp.wait_for_timeout(500); hs.append(gp.evaluate('() => location.hash'))
        gp.evaluate("() => window.__atlasMap.panBy([30, 20], {duration: 0})"); gp.wait_for_timeout(500); hs.append(gp.evaluate('() => location.hash'))
        gp.click('#tab-field'); gp.wait_for_timeout(500); hs.append(gp.evaluate('() => location.hash'))
        def leaks(h):
            import re as _re
            for k in ('at', 'pt'):
                mm = _re.search(k + r'=([-0-9.]+),([-0-9.]+)', h)
                if mm and abs(float(mm[1]) - glat) < 0.02 and abs(float(mm[2]) - glon) < 0.025: return True
            return False
        check(f'VR3 B2: "Use my location" never writes the GPS position into the link (at= or pt=), after the fix and later moves ({vp_["width"]} px)',
              not any(leaks(h) for h in hs) and all('date=1910' in h for h in hs), ' | '.join(h[:70] for h in hs))
        gc.close()
    # A1: the opening view holds the whole network (every streetcar line, the cog depot, the Incline, the Midland end, every placed place)
    want = [q for sg in atlas['segments'].values() if sg['mode'] == 'streetcar' for q in pts_of(sg['geometry'])]
    # since the wider map (2026-12-13) the opening view is the local network: the streetcar lines and the places within
    # 3 km of them (depots, Manitou, Broadmoor, the cog depot, the Incline base); the cog summit and the lines running to
    # the map's edge are reached by zooming out
    _sx = [q[0] for q in want]; _sy = [q[1] for q in want]
    _mx, _my = 3000 / (111320 * 0.778), 3000 / 111320
    _near = lambda q: min(_sx) - _mx <= q[0] <= max(_sx) + _mx and min(_sy) - _my <= q[1] <= max(_sy) + _my
    want += [q for q in [ppt(i) for i in PL if PL[i].get('lon') is not None] if _near(q)]
    want += [q for q in pts_of(atlas['segments']['seg:incline-1']['geometry']) if _near(q)][:1]
    for vp_ in ({'width': 1440, 'height': 900}, {'width': 390, 'height': 844}):
        hp = b.new_page(viewport=vp_); hp.goto(base + '#date=1896-07-01&view=map'); settle(hp)
        out = hp.evaluate(VIS, want)
        home = hp.evaluate('() => window.__atlasHome')
        check(f'VR3 A1: the opening view holds the local network (streetcars, places within 3 km incl. the cog depot and the Incline base), bounds from the data ({vp_["width"]} px)',
              not out and home and home[0][0] < -104.935, f'{len(out)} of {len(want)} points outside; first {out[:2]}; home {home}')
        hp.close()
    # A2: a sel= link moves the map to the selection (segment and place, desktop and phone)
    for h_, vp_, pts in (('#date=1950-07-01&view=map&sel=seg:incline-1', {'width': 1440, 'height': 900}, pts_of(atlas['segments']['seg:incline-1']['geometry'])),
                         ('#date=1907-07-01&view=map&sel=place:cog-depot', {'width': 1440, 'height': 900}, [ppt('place:cog-depot')]),
                         ('#date=1900-07-01&view=map&sel=seg:cm-2', {'width': 1440, 'height': 900}, pts_of(atlas['segments']['seg:cm-2']['geometry'])),
                         ('#date=1910-07-01&view=map&sel=place:drg-manitou-depot', {'width': 390, 'height': 844}, [ppt('place:drg-manitou-depot')])):
        sp = b.new_page(viewport=vp_); sp.goto(base + h_); settle(sp); sp.wait_for_timeout(300)
        out = sp.evaluate(VIS, pts); z = sp.evaluate('() => window.__atlasMap.getZoom()')
        # a long line (cm-2 runs 17 km to the map's edge since 2026-12-13) is framed whole, filling the view, below zoom 14
        fill = sp.evaluate("""(P) => { const m = window.__atlasMap, c = m.getContainer(); const q = P.map(p => m.project(p)); const xs = q.map(a => a.x), ys = q.map(a => a.y);
            return Math.max((Math.max(...xs) - Math.min(...xs)) / c.clientWidth, (Math.max(...ys) - Math.min(...ys)) / c.clientHeight); }""", pts)
        check(f'VR3 A2: a sel= link frames the selection ({h_.split("sel=")[1]}, {vp_["width"]} px)', not out and (z >= 14 or fill >= 0.4), f'{len(out)} of {len(pts)} outside, zoom {z:.1f}, fills {fill:.2f} of the view')
        sp.close()
    # A3: the Midland (to 1918) and the Midland Terminal (1919-1949) west ends in Manitou carry the "line not drawn beyond" ring
    # since 2026-12-13 both lines run up Ute Pass to the map's edge, where the ring now sits
    _we = min((pts_of(atlas['segments']['seg:cm-2']['geometry'])[0], pts_of(atlas['segments']['seg:cm-2']['geometry'])[-1]), key=lambda q: q[0])
    ep = fresh(f'#date=1911-07-01&view=map&at={_we[1]:.5f},{_we[0]:.5f},14.00'); e11 = rendered(ep, 'ends')
    set_slider(ep, 1925); e25 = rendered(ep, 'ends'); ep.close()
    check('VR3 A3: Midland and Midland Terminal west ends (at the edge of the map in Ute Pass) are marked', 'seg:cm-2' in e11 and 'seg:mt-1' in e25 and 'seg:mt-1' not in e11, f'1911 {e11}, 1925 {e25}')
    # A13: on a phone an at= link puts its point in the middle of the map above the sheet, and the link does not drift
    # (since the transfer-slip redesign the phone map ends above the punch strip and sheet, so nothing lies under the sheet)
    ap = b.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
    ap.goto(base + '#date=1906-07-01&view=map&at=38.85800,-104.91500,14.80'); settle(ap); ap.wait_for_timeout(300)
    q = ap.evaluate("""() => { const m = window.__atlasMap, cv = m.getContainer(), s = document.getElementById('sheet').getBoundingClientRect(), r = cv.getBoundingClientRect();
        const under = s.top < r.bottom && s.top > r.top ? r.bottom - s.top : 0; const p = m.project([-104.915, 38.858]); return [p.x - cv.clientWidth / 2, p.y - (cv.clientHeight - under) / 2, under, location.hash, r.bottom <= s.top + 1]; }""")
    check('VR3 A13: a phone at= link centres its point above the sheet; the link keeps the same position', abs(q[0]) < 2 and abs(q[1]) < 2 and (q[2] > 0 or q[4]) and 'at=38.85800,-104.91500,14.80' in q[3], f'{q}')
    ap.close()
    def pg(h, vp_=None, mobile=False):
        x = b.new_page(viewport=vp_ or {'width': 1440, 'height': 900}, is_mobile=mobile, has_touch=mobile)
        x.on('pageerror', lambda e: errors.append('vr3: ' + str(e)))
        x.goto(base + h); x.wait_for_function(JS_READY, timeout=30000); x.wait_for_timeout(400); return x
    PHONE = {'width': 390, 'height': 844}
    # B1 and B3: the model's provenance column is not under the canvas; list parameters read as lists
    if MODELS_ON:
        x = pg('#date=1907-07-01&view=model&model=csi-power-house-1902'); x.wait_for_selector('.model-side summary'); x.click('.model-side summary'); x.wait_for_selector('.model-side table.prov')  # GOAL-4 F2: the table sits behind a disclosure
        r = x.evaluate("""() => { const s = document.querySelector('.model-side').getBoundingClientRect(), c = document.querySelector('.model-canvas').getBoundingClientRect();
            const kids = [...document.querySelectorAll('.model-side > *')].map(e => e.getBoundingClientRect().left);
            return [Math.min(...kids) - s.left, c.right - s.left, document.querySelector('.model-side table.prov').getBoundingClientRect().right - s.right]; }""")
        prov = x.inner_text('.model-side table.prov')
        check('VR3 B1: the model provenance column lies beside the canvas, not under it', r[0] >= 0 and r[1] <= 1 and r[2] <= 1, f'{r}')
        check('VR3 B3: list parameter values are separated (32 × 12 in; pairs in brackets)', ('32 × 12 in' in prov or '32.0 × 12.0 in' in prov) and '(0' in prov, prov[:80].replace('\n', ' '))
        x.close()
    # B5: long event text ends with an ellipsis and a "more" button that shows the rest
    x = pg('#date=1912-07-01&view=map&sel=seg:fontanero-2')
    n0 = x.locator('#side button.ev-more').count(); t0 = x.inner_text('#side')
    if n0: x.locator('#side button.ev-more').first.click(); x.wait_for_timeout(200)
    check('VR3 B5: event text cut at 420 characters ends with … and a "more" button', n0 > 0 and '…' in t0 and x.locator('#side button.ev-more').count() == n0 - 1, f'{n0} cut')
    x.close()
    # B6: the Nov 1939 board at Jul 1939 is not "1 year from the slider date"
    x = pg('#date=1939-07-01&view=map&sel=place:drg-depot'); bt = x.inner_text('.board')
    x.goto(base + '#date=1939-07-01&view=day'); x.reload(); x.wait_for_selector('#day-source'); dt = x.inner_text('#day-source')
    check('VR3 B6: a timetable four months away is not called a year away (board and Day view)', 'from the slider date' not in bt and 'from the slider date' not in dt, bt[:90])
    x.close()
    # B8: the Data tab does not widen the page; on a phone the roster fits its sheet
    x = pg('#date=1901-07-01&view=data'); dw = x.evaluate('() => document.documentElement.scrollWidth'); x.close()
    x = pg('#date=1901-07-01&view=data', PHONE, True)
    rw = x.evaluate("() => { const w = document.querySelector('.roster-wrap'); return [w.scrollWidth, w.clientWidth, document.documentElement.scrollWidth]; }"); x.close()
    check('VR3 B8: no sideways page scroll from the roster (1440 px); the roster fits the phone sheet', dw <= 1440 and rw[0] <= rw[1] + 1 and rw[2] <= 390, f'desktop {dw}, phone {rw}')
    # B9: a link outside a line's life moves to the nearer end of it
    x = pg('#date=1971-07-01&view=map&sel=seg:atsf-1'); yr1 = x.inner_text('#yr'); sl1 = x.evaluate("() => +document.getElementById('sl').value"); x.close()
    check('VR3 B9: sel= after a line closed moves to its last month, not its first', sl1 == 1971 * 12 + 3, f'{yr1} ({sl1})')
    # B10: the 1971 Santa Fe event counts as steam, not streetcar
    x = pg('#date=1971-07-01&view=map'); x.select_option('#scope', 'streetcar'); x.wait_for_timeout(150)
    st_ = x.locator('[data-event="evt:38177883"]').count(); x.select_option('#scope', 'steam'); x.wait_for_timeout(150)
    stm = x.locator('[data-event="evt:38177883"]').count(); x.close()
    check('VR3 B10: an event tied only to a railroad depot is filed under steam, not streetcar', st_ == 0 and stm == 1, f'streetcar {st_}, steam {stm}')
    # B12: pipeline labels stay out of reader text
    x = pg('#date=1891-07-01&view=map'); e91 = x.inner_text('#side')
    x.goto(base + '#date=1939-11-01&view=day&t=1025'); x.reload(); x.wait_for_selector('#day-now'); d39 = x.inner_text('#side'); x.close()
    bad = [k for k in ('pass 2', '1890s pass', '| quote in OCR', 'shown_on_map', 'IMG_', 'see sign #', 'place row') if k in e91 + d39]
    check('VR3 B12: no research-pass tags, photo file numbers, raw types or OCR flags in reader text', not bad, f'{bad}')
    # B13: badge contrast; B25: board times on one line
    x = pg('#date=1941-07-01&view=map')
    x.wait_for_selector('.ev-src')
    bg, pbg = x.evaluate("() => { const e = document.querySelector('.ev-src'); if (!e) return [null, null]; let n = e, b = 'rgba(0, 0, 0, 0)'; while (n && /rgba\\(0, 0, 0, 0\\)|transparent/.test(b = getComputedStyle(n).backgroundColor)) n = n.parentElement; return [getComputedStyle(e).color, n ? b : 'rgb(255,255,255)']; }")   # the check-status words (every event is checked now, so any status line), on its real background
    def lum(c):
        v = [int(q) / 255 for q in c[c.index('(') + 1:c.index(')')].split(',')[:3]]
        v = [q / 12.92 if q <= 0.03928 else ((q + 0.055) / 1.055) ** 2.4 for q in v]; return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    cr_ = (max(lum(pbg), lum(bg)) + 0.05) / (min(lum(pbg), lum(bg)) + 0.05) if bg else 0
    x.goto(base + '#date=1909-07-01&view=map&sel=place:drg-depot'); x.reload(); x.wait_for_selector('.board')
    ws = x.evaluate("() => [...document.querySelectorAll('.board-t tbody td:first-child')].every(td => getComputedStyle(td).whiteSpace === 'nowrap' && td.scrollWidth <= td.clientWidth + 1)"); x.close()
    check('VR3 B13/B25: check-status text at least 4.5:1; board times do not wrap', cr_ >= 4.5 and ws, f'{bg} {cr_:.2f}:1, one line {ws}')
    # A9/B14 and B22: phone targets of 44 px; the Base select is hidden while the sheet is open
    x = pg('#date=1909-07-01&view=map', PHONE, True)
    small = x.evaluate("""() => [...document.querySelectorAll('.maplibregl-ctrl-group button, .maplibregl-ctrl-attrib-button, #vp-list summary')]
        .filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).map(e => e.className || e.textContent)""")
    x.click('#sheet-handle'); x.wait_for_timeout(400); vis = x.evaluate("() => getComputedStyle(document.querySelector('.ctl')).visibility")
    x.click('#tab-data'); x.wait_for_timeout(300)
    small += x.evaluate("() => [...document.querySelectorAll('#side details summary, .ev > span > button.lnk')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 44).map(e => e.textContent)")
    x.close()
    x = pg('#date=1925-06-06&view=routes', PHONE, True); x.click('#sheet-handle'); x.wait_for_timeout(400)
    small += x.evaluate("() => [...document.querySelectorAll('[data-route] > button.lnk')].filter(e => e.getBoundingClientRect().height < 44).map(e => e.textContent)"); x.close()
    check('VR3 A9/B14/B22: phone map controls, summaries and panel link buttons are 44 px; Base select hidden under the open sheet', not small and vis == 'hidden', f'small {small[:4]}, ctl {vis}')
    # B16 and A6: the viewpoint card gives rights and source; on a phone the camera pin is in the free map
    x = pg('#date=1903-10-01&view=map', PHONE, True)
    x.click('#vp-list summary'); x.click('#vp-list button[data-photo="media:srj-1903-p648a"]'); x.wait_for_selector('#vp'); x.wait_for_timeout(1500)
    vr_ = x.evaluate("""() => { const m = window.__atlasMap, f = m.getSource('sight')._data.features[0].geometry.coordinates, q = m.project(f), cr = m.getContainer().getBoundingClientRect();
        const c = document.getElementById('vp').getBoundingClientRect(), s = document.getElementById('sheet').getBoundingClientRect(); return [cr.top + q.y, c.bottom, s.top]; }""")
    rights = x.text_content('#vp-rights') if x.locator('#vp-rights').count() else ''
    x.close()
    check('VR3 A6/B16: phone viewpoint: camera pin between the card and the sheet; the card gives rights and source', vr_[1] < vr_[0] < vr_[2] and 'Rights:' in rights and 'Source:' in rights, f'{[round(v) for v in vr_]} {rights[:60]}')
    # B17: Leaflet fallback credits its data and lists what it lacks
    x = b.new_page(viewport={'width': 1440, 'height': 900}); x.route('**/*leaflet*.js', lambda r: r.abort()) if False else None
    x.goto(f'http://127.0.0.1:{port}/atlas-leaflet.html#date=1907-07-01'); x.wait_for_timeout(1500)
    note = x.inner_text('#simpler') if x.locator('#simpler').count() else ''
    attr = x.inner_text('.leaflet-control-attribution') if x.locator('.leaflet-control-attribution').count() else '(no leaflet)'
    x.close()
    check('VR3 B17: Leaflet notice names ride, field and day as missing; data attribution (when Leaflet loads)', 'day at the depot' in note and ('TIGER' in attr or attr == '(no leaflet)'), attr[:60])
    # B18 and B20: one "nearest" rule for every chart; different fares are not joined by a line
    x = pg('#date=1971-07-01&view=data')
    pop = x.inner_text('.chart[data-chart="ser:population_census"] .chart-near'); intro = x.inner_text('#tabpanel > p.meta')
    x.goto(base + '#date=1901-07-01&view=data'); x.reload(); x.wait_for_selector('.chart')
    fare = x.evaluate("() => { const c = document.querySelector('.chart[data-chart=\"ser:fare_streetcar_cents\"]'); return [c.querySelectorAll('path').length, !!c.querySelector('.chart-mixed')]; }")
    x.close()
    check('VR3 B18/B20: a value one year away is shown as nearest; no "red line" claim; fares of two places are points, not a line', '1970' in pop and 'The red line marks' not in intro and fare == [0, True], f'{pop}; {fare}')
    # B23 and A17: 1939 ride note mentions printed depot times; step distances read as a range
    x = pg('#date=1939-07-01&view=ride&sel=rt:1939-mpp&step=1'); x.wait_for_selector('#ride-note'); rn = x.inner_text('#ride-note')
    x.goto(base + '#date=1925-06-06&view=ride&sel=rt:1925-2&step=12'); x.reload(); x.wait_for_selector('#ride-dist'); rdist = x.inner_text('#ride-dist'); x.close()
    import re as _re
    check('VR3 B23/A17: ride note admits printed depot times; distances are not "11 km to 11 km"', 'depot times' in rn and not _re.search(r'(\d+) km to \1 km', rdist), rdist[:50])
    # B26 and B28: one entry per line in "Here"; no "to ?" for a line with no end date; ranges in words
    x = pg('#date=1910-07-01&view=field&pt=38.83390,-104.82140'); x.wait_for_selector('#field-res')
    names = x.evaluate("() => [...document.querySelectorAll('#field-res ul.field-list:not(.field-all) li > button')].map(e => e.textContent)")
    x.goto(base + '#date=1911-07-01&view=map&sel=seg:mpp-1'); x.reload(); x.wait_for_function(JS_READY, timeout=30000); x.wait_for_timeout(300); mp = x.inner_text('#side')
    x.goto(base + '#date=1912-07-01&view=map&sel=seg:fontanero-2'); x.reload(); x.wait_for_function(JS_READY, timeout=30000); x.wait_for_timeout(300); fo = x.inner_text('#side'); x.close()
    check('VR3 B26/B28: each line listed once in "Here"; "no end date recorded", not "to ?"; date ranges in words', len(names) == len(set(names)) and 'to ?' not in mp and 'no end date recorded' in mp and '/1910' not in fo,
          f'{names}')
    # A10: street labels sit clear of the drawn rail lines
    x = pg('#date=1911-07-01&view=map&at=38.83400,-104.82300,14.80'); x.wait_for_timeout(500)
    over = x.evaluate("""() => { const m = window.__atlasMap, cr = m.getContainer().getBoundingClientRect(); const pts = [];
        for (const f of m.queryRenderedFeatures({ layers: ['seg-solid', 'seg-low'] })) { const g = f.geometry; const ls = g.type === 'LineString' ? [g.coordinates] : g.coordinates;
          for (const l of ls) for (let i = 1; i < l.length; i++) { const a = m.project(l[i - 1]), c = m.project(l[i]); const n = Math.ceil(Math.hypot(c.x - a.x, c.y - a.y) / 3) || 1; for (let j = 0; j <= n; j++) pts.push([a.x + (c.x - a.x) * j / n, a.y + (c.y - a.y) * j / n]); } }
        return [...document.querySelectorAll('.slabel span')].filter(sp => { const r = sp.getBoundingClientRect(), cx = (r.left + r.right) / 2 - cr.left, cy = (r.top + r.bottom) / 2 - cr.top;
          const a = parseFloat((sp.style.transform.match(/-?[\\d.]+/) || ['0'])[0]) * Math.PI / 180, w = sp.offsetWidth, h = sp.offsetHeight;
          return pts.some(([x, y]) => { const dx = x - cx, dy = y - cy; return Math.abs(dx * Math.cos(a) + dy * Math.sin(a)) < w / 2 - 1 && Math.abs(-dx * Math.sin(a) + dy * Math.cos(a)) < h / 2 - 2; }); }).map(sp => sp.textContent); }""")
    nl = x.locator('.slabel').count(); x.close()
    check('VR3 A10: street labels do not lie on the rail lines', nl > 5 and not over, f'{nl} labels; on a line: {over[:5]}')
    # A12 and A16: 1939 schematic names its depots and where the trains go; the legend follows the route colours
    x = pg('#date=1939-11-01&view=schematic'); x.wait_for_selector('.schem svg')
    tx = x.evaluate("() => [...document.querySelectorAll('.schem svg text')].map(e => e.textContent)"); lr = x.locator('#leg-routes').count()
    x.goto(base + '#date=1939-11-01&view=map'); x.reload(); x.wait_for_function(JS_READY, timeout=30000); lm = x.locator('#leg-routes').count(); x.close()
    check('VR3 A12/A16: 1939 schematic labels depots and destinations; route-colour legend in Routes only', 'to Denver' in tx and 'Santa Fe depot' in tx and lr == 1 and lm == 0, f'{tx}')
    # owner rulings 2026-12-13 (visual review 2, A5, B4, B19)
    ests = {k: p for k, p in atlas['places'].items() if p.get('date_estimated')}
    x = pg('#date=1910-07-01&view=map&sel=place:drg-manitou-depot'); x.wait_for_selector('#place-dates')
    pd_, pe_ = x.inner_text('#place-dates'), (x.inner_text('#place-est') if x.locator('#place-est').count() else '')
    ntag = x.locator('#place-dates .est-tag').count()
    x.goto(base + '#date=1939-07-01&view=map&sel=place:drg-depot'); x.reload(); x.wait_for_selector('#place-dates'); plain = [x.locator('#place-est').count(), x.locator('.est-tag').count()]
    x.goto(base + '#date=1910-07-01&view=events'); x.reload(); x.wait_for_selector('#tabpanel > p.meta'); intro = x.inner_text('#tabpanel > p.meta'); x.close()
    check('RUL A5: every place has both dates; estimated ends are flagged with a basis, shown as "about ... estimated" with the basis; legend says so',
          len(ests) >= 8 and all(p['valid_from']['precision'] != 'unknown' and p['valid_to']['precision'] != 'unknown' for p in atlas['places'].values())
          and pd_.startswith('In use: about 1880') and 'about 1931' in pd_ and ntag == 2 and 'Manitou branch' in pe_ and plain == [0, 0] and 'estimated date' in intro,
          f'{len(ests)} estimated; {pd_!r}; tags {ntag}; plain {plain}')
    TR = '.chart[data-chart="ser:daily_passenger_trains_each_way"]'
    res = {}
    for yr, vp_ in ((1921, None), (1942, None), (1942, PHONE)):
        x = pg(f'#date={yr}-07-01&view=data', vp_); x.wait_for_selector(TR)
        res[(yr, bool(vp_))] = x.evaluate("""(s) => { const c = document.querySelector(s); return { near: c.querySelector('.chart-near').innerText,
            keys: [...c.querySelectorAll('.chart-key .ck')].map(e => e.dataset.group), lines: [...c.querySelectorAll('path.gline')].map(e => e.dataset.group),
            plain: c.querySelectorAll('path:not(.gline)').length - c.querySelectorAll('.gpt path, .chart-key path, td path').length,
            note: (c.querySelector('.chart-note') || {}).innerText || '', rows: [...c.querySelectorAll('tbody tr')].map(r => r.textContent) }; }""", TR); x.close()
    r21, r42, r42p = res[(1921, False)], res[(1942, False)], res[(1942, True)]
    check('RUL B4: trains chart has one series per railroad, joins only consecutive years (Rock Island 1941-42, Rio Grande 1956-57), notes coverage, and says "No value" at 1921',
          'No value within' in r21['near'] and '1909' not in r21['near'] and sorted(r42['keys']) == ['atsf', 'crip', 'cs', 'drg'] and sorted(r42['lines']) == ['crip', 'drg']
          and r42['plain'] == 0 and 'not comparable' in r42['note'] and 'Rio Grande (D&RG) 6 (1942)' in r42['near'] and 'Rock Island 4 (1942)' in r42['near']
          and any('1909' in t and 'one direction only' in t for t in r42['rows']) and r42p['keys'] == r42['keys'],
          f"1921 {r21['near']!r}; 1942 {r42['near'][:120]!r}; lines {r42['lines']}")
    PS = '.chart[data-chart="ser:streetcar_passengers_total"]'
    x = pg('#date=1901-07-01&view=data'); x.wait_for_selector(PS)
    ps = x.evaluate("""(s) => { const c = document.querySelector(s); return { near: c.querySelector('.chart-near').innerText, keys: [...c.querySelectorAll('.chart-key .ck')].map(e => e.innerText.trim()),
        pts: [...c.querySelectorAll('.gpt')].map(e => e.dataset.group), lines: [...c.querySelectorAll('path.gline')].map(e => e.dataset.group),
        note: (c.querySelector('.chart-note') || {}).innerText || '', row: [...c.querySelectorAll('tbody tr')].map(r => r.textContent).find(t => t.startsWith('1901')) || '' }; }""", PS); x.close()
    check('RUL B19: passengers chart shows 1901 Rapid Transit as the CS&I predecessor with its own marker, label, table row and cited note',
          ps['pts'].count('csrt') == 1 and ps['lines'] == ['csi'] and any('predecessor' in k for k in ps['keys']) and '5,802,639' in ps['near'] and 'Rapid Transit' in ps['near']
          and 'predecessor company; same system' in ps['row'] and 'Ormes' in ps['note'], f"{ps['near']!r}; {ps['row'][:90]!r}")
    # owner request 2026-12-13 (task 5): topos cover every mapped line; the map cannot zoom out past the topo box
    LAY = json.load(open(os.path.join(DIST, 'data', 'layers.json'))); BOX = LAY.get('box')
    def seg_bb(g):
        pts = pts_of(g); return [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
    sbb = {k: seg_bb(s['geometry']) for k, s in atlas['segments'].items() if s.get('geometry')}
    gaps = LAY.get('topo_gaps', {}); cover = {}
    for o in LAY['topo']:
        (s_, w_), (n_, e_) = o['bounds']
        cover[o['id']] = [k for k, bb in sbb.items() if not (bb[0] >= w_ and bb[1] >= s_ and bb[2] <= e_ and bb[3] <= n_)]
    sizes = {o['id']: os.path.getsize(os.path.join(DIST, o['url'])) for o in LAY['topo']}
    check('TOPO: every topo edition covers every segment (or lists its gaps); files WebP under 2.5 MB; app box = topo box',
          BOX and all(not v or gaps.get(k) for k, v in cover.items()) and all(o['url'].endswith('.webp') for o in LAY['topo'])
          and max(sizes.values()) <= 2_500_000 and all(o['bounds'] == [[BOX[0][1], BOX[0][0]], [BOX[1][1], BOX[1][0]]] for o in LAY['topo']),
          f'box {BOX}; outside per edition {[len(v) for v in cover.values()]}; gaps {gaps}; sizes {sorted(sizes.values())}')
    INSIDE = "(bx) => { const m = window.__atlasMap, b = m.getBounds(), e = 1e-4; return [b.getWest() >= bx[0][0] - e && b.getSouth() >= bx[0][1] - e && b.getEast() <= bx[1][0] + e && b.getNorth() <= bx[1][1] + e, [b.getWest(), b.getSouth(), b.getEast(), b.getNorth()].map(v => +v.toFixed(3)), +m.getZoom().toFixed(2), m.getMinZoom()]; }"
    for vp_, mob in (({'width': 1440, 'height': 900}, False), (PHONE, True), ({'width': 1920, 'height': 1080}, False)):
        zp = b.new_page(viewport=vp_, is_mobile=mob, has_touch=mob); zp.goto(base + '#date=1909-07-01&view=map&layer=topo'); settle(zp)
        home_ = zp.evaluate(INSIDE, BOX)
        zp.evaluate("() => window.__atlasMap.jumpTo({ zoom: 0 })"); zp.wait_for_timeout(300)
        out_ = zp.evaluate(INSIDE, BOX)
        zp.evaluate("() => window.__atlasMap.jumpTo({ center: [-106.5, 40.5] })"); zp.wait_for_timeout(300)
        pan_ = zp.evaluate(INSIDE, BOX); zp.close()
        check(f'TOPO: opening view, full zoom-out and a pan far away stay inside the topo box ({vp_["width"]} px)', home_[0] and out_[0] and pan_[0], f'home {home_[1]} z{home_[2]}; out {out_[1]} z{out_[2]} min {out_[3]:.2f}; pan {pan_[1]}')
    lz = b.new_page(viewport={'width': 1400, 'height': 900}); lz.goto(f'http://127.0.0.1:{port}/atlas-leaflet.html'); lz.wait_for_timeout(1500)
    lb = lz.evaluate("(bx) => { if (typeof map === 'undefined') return null; map.setZoom(0, {animate: false}); map.panTo([40.5, -106.5], {animate: false}); const b = map.getBounds(), e = 1e-3; return [b.getWest() >= bx[0][0] - e && b.getSouth() >= bx[0][1] - e && b.getEast() <= bx[1][0] + e && b.getNorth() <= bx[1][1] + e, [b.getWest(), b.getSouth(), b.getEast(), b.getNorth()].map(v => +v.toFixed(3)), map.getZoom()]; }", BOX); lz.close()
    check('TOPO: Leaflet fallback is limited to the topo box too (when Leaflet loads)', lb is None or lb[0], f'{lb}')

    # owner bug report 2026-12-13 (task 6): history writes stay well under Safari's 100 per 10 s; no crash; paused state kept
    HC = "window.__hc = []; for (const k of ['replaceState', 'pushState']) { const f = history[k].bind(history); history[k] = (...a) => { window.__hc.push(performance.now()); return f(...a); }; }"
    def peak(ts):
        ts = sorted(ts); return max([sum(1 for u in ts if t0 <= u < t0 + 10000) for t0 in ts] or [0])
    def counted(h, vp_=None):
        x = b.new_page(viewport=vp_ or {'width': 1440, 'height': 900}, reduced_motion='no-preference'); errs = []
        x.on('pageerror', lambda e: errs.append(str(e)[:120])); x.add_init_script(HC); x.goto(base + h); settle(x); return x, errs
    x, e1 = counted('#date=1939-11-01&view=day&t=0600'); x.wait_for_selector('#day-play'); x.evaluate("() => { window.__hc = []; }")
    x.click('#day-play'); x.wait_for_timeout(15000); x.click('#day-play'); x.wait_for_timeout(900)
    c1 = x.evaluate("() => window.__hc"); shown = x.inner_text('#day-time'); hh = x.evaluate("() => location.hash"); alive = x.locator('#day-play').count(); x.close()
    import re as _re2
    tq = _re2.search(r'[&#]t=(\d{2})(\d{2})', hh); hm = f'{tq.group(1)}:{tq.group(2)}' if tq else ''
    check('HASH: 15 s of Day play makes under 40 history writes per 10 s, no page error', peak(c1) < 40 and not e1 and alive == 1, f'{len(c1)} writes, peak {peak(c1)}/10 s; errors {e1[:2]}')
    check('HASH: after pausing Day play the hash holds the paused clock and date', bool(tq) and 'date=1939-11' in hh and int(tq.group(1)) * 60 + int(tq.group(2)) == _clock_min(shown), f'{hh}; clock shows {shown!r}')
    x, e2 = counted('#date=1880-07-01&view=map'); x.evaluate("() => { window.__hc = []; }")
    x.click('#play'); x.wait_for_timeout(15000); x.click('#play'); x.wait_for_timeout(900)
    c2 = x.evaluate("() => window.__hc"); yh = x.evaluate("() => location.hash"); yshown = x.inner_text('#yr'); x.close()
    check('HASH: 15 s of year Play makes under 40 history writes per 10 s, no page error; the paused date is in the hash', peak(c2) < 40 and not e2 and yshown[-4:] in yh, f'{len(c2)} writes, peak {peak(c2)}/10 s; {yh[:30]} / {yshown}; errors {e2[:2]}')
    x, e3 = counted('#date=1910-07-01&view=map'); x.evaluate("() => { window.__hc = []; }")
    t_end = time.time() + 10; k_ = 0
    while time.time() < t_end:
        x.mouse.move(700, 450); x.mouse.down(); x.mouse.move(700 + (60 if k_ % 2 else -60), 450 + (40 if k_ % 3 else -40), steps=4); x.mouse.up()
        x.mouse.wheel(0, -120 if k_ % 2 else 120); k_ += 1
    x.wait_for_timeout(900); c3 = x.evaluate("() => window.__hc"); ah = x.evaluate("() => location.hash"); x.close()
    check('HASH: 10 s of continuous pan and zoom makes under 40 history writes per 10 s, no page error; the final position is in the hash', peak(c3) < 40 and not e3 and 'at=' in ah, f'{k_} moves, {len(c3)} writes, peak {peak(c3)}/10 s; errors {e3[:2]}')
    # owner feedback 2026-12-13 (task 7): readable event items
    hl = [e.get('headline', '') for e in atlas['events'].values()]
    codes = sorted({e['verb'] for e in atlas['events'].values() if _re2.search(r'[_]|^[a-z]+-[a-z]+$', e['verb'] or '')})
    yrs = sorted({int(e['date']['from'][:4]) for e in atlas['events'].values() if e['date'].get('from')})
    x = b.new_page(viewport={'width': 1440, 'height': 900}); x.on('pageerror', lambda e: errors.append('events: ' + str(e)))
    seen_, badtxt, dup, notag = 0, [], [], 0
    for yr in yrs:
        if seen_ >= 40: break
        x.goto(base + f'#date={yr}-07-01&view=map'); x.reload(); x.wait_for_selector('#side h2')
        items = x.evaluate("""() => [...document.querySelectorAll('#tabpanel .ev')].map(ev => ({ id: ev.dataset.event,
            h: (ev.querySelector('.ev-hl') || {}).textContent || '', tag: (ev.querySelector('.ev-tag') || {}).textContent || '',
            body: (ev.querySelector('.ev-body') || {}).textContent || '', links: [...ev.querySelectorAll('.ev-links button:not(.more)')].map(b => b.textContent) }))""")
        for it in items:
            seen_ += 1; txt = it['h'] + ' ' + it['body']
            if 'page-checked' in txt.lower() or any(c in it['h'] for c in codes) or 'Stated as' in it['body']: badtxt.append(it['id'])
            if len(it['links']) != len(set(it['links'])): dup.append(it['id'])
            if not it['tag'] or any(c == it['tag'] for c in codes): notag += 1
    x.goto(base + '#date=1891-07-01&view=map'); x.reload(); x.wait_for_selector('.ev[data-event="evt:17570286"]')
    x.evaluate("""() => { const m = document.querySelector('.ev[data-event="evt:17570286"] .ev-links button.more'); if (m) m.click(); }"""); x.wait_for_timeout(200)
    e91 = x.evaluate("""() => { const ev = document.querySelector('.ev[data-event="evt:17570286"]'); return { date: ev.querySelector('.ev-date').textContent, h: ev.querySelector('.ev-hl').textContent, src: ev.querySelector('.ev-src').textContent,
        links: [...ev.querySelectorAll('.ev-links button:not(.more)')].map(b => b.textContent) }; }"""); x.close()
    check('EVENTS: every event has a headline of 80 characters or fewer',
          len(hl) == len(atlas['events']) and all(h.strip() and len(h) <= 80 for h in hl), f'{sum(1 for h in hl if not h.strip() or len(h) > 80)} bad of {len(hl)}')
    check('EVENTS: rendered headlines and bodies carry no raw type code, "page-checked" or "Stated as"; each item has a plain tag; link names are unique (40+ events)',
          seen_ >= 40 and not badtxt and not dup and notag == 0, f'{seen_} items; bad text {badtxt[:3]}; duplicate links {dup[:3]}; missing tag {notag}')
    check('EVENTS: 1891 system item reads "31 Dec 1891", headline first, check status and confidence in words, same-named lines told apart',
          e91['date'].startswith('31 Dec 1891') and e91['h'].startswith('Rapid Transit system described') and 'read on the page' in e91['src'] and 'confidence high' in e91['src']
          and len(e91['links']) == len(set(e91['links'])) and sum('Colorado City-Manitou' in l for l in e91['links']) >= 2, f"{e91['date']} | {e91['h']} | {e91['links'][:6]}")
    # check status (2026-12-13): every rendered event names its check status in words; 'secondary' and 'unreachable' read as such
    WORDS = {'page': 'read on the page', 'ocr': 'quote found in the scanned text', 'secondary': 'secondary source only', 'unreachable': 'source could not be reached', 'none': 'not yet checked'}
    x = b.new_page(viewport={'width': 1440, 'height': 900}); x.on('pageerror', lambda e: errors.append('check status: ' + str(e)))
    seen_cs, empty_cs, wrong_cs, kinds_cs = 0, [], [], set()
    for yr in (1871, 1880, 1890, 1895, 1901, 1907, 1912, 1925, 1932, 1939, 1971):
        x.goto(base + f'#date={yr}-07-01&view=map'); x.reload(); x.wait_for_selector('#side h2'); x.wait_for_timeout(200)
        for it in x.evaluate("() => [...document.querySelectorAll('#tabpanel .ev .ev-check')].map(e => [e.closest('.ev').dataset.event, e.dataset.checked, e.textContent.trim()])"):
            seen_cs += 1; kinds_cs.add(it[1])
            if not it[2]: empty_cs.append(it[0])
            elif it[1] in WORDS and not it[2].startswith(WORDS[it[1]]): wrong_cs.append(it[:2])
    x.close()
    check('EVENTS: no event renders an empty check status; each status reads as its value (page, ocr, secondary, unreachable, none)',
          seen_cs >= 40 and not empty_cs and not wrong_cs, f'{seen_cs} items, values {sorted(kinds_cs)}; empty {empty_cs[:3]}; wrong {wrong_cs[:3]}')
    # rounded corners and turning loops (owner requests 2026-12-13): tests/corners_checks.py
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import corners_checks as _cc
    _draw = json.load(open(os.path.join(DIST, 'data', 'draw.json')))
    _cc.data_checks(atlas, _draw, check)
    _cc.app_checks(b, base, atlas, _draw, DIST, check, errors, settle, dset)
    # ---- full timeline (view=timeline), About and disclaimer, 3D models switch: tests/timeline_checks.py ----
    import timeline_checks; timeline_checks.run(b, base, port, atlas, check, errors)
    import reader_text_checks; reader_text_checks.run(b, base, atlas, check, errors)   # GOAL-4 A1-A3
    reader_text_checks.run_more(b, base, atlas, check, errors)   # third visual review: Day panel, boards, simpler map
    os.environ['ATLAS_DIST'] = DIST; import vr3_checks; vr3_checks.run(b, base, atlas, check, errors)   # third visual review (GOAL-4 D1) fixes
    timeline_checks.run_about(b, base, port, check, errors, MODELS_ON)
    if not MODELS_ON: timeline_checks.run_models_off(b, base, port, check, errors)
    timeline_checks.run_credit(b, base, port, check, errors)
    timeline_checks.run_selection(b, base, port, check, errors)
    import corrections_checks; corrections_checks.run(b, base, port, atlas, DIST, check, errors)   # Report a correction, licences, rights audit
    # ---- end full timeline ----
    import goal4_checks; goal4_checks._DIST[0] = DIST   # GOAL-4 C4, D2, D3, D4, D7
    for _n in goal4_checks.ALL: getattr(goal4_checks, 'run_' + _n)(b, base, check, errors)
    page.screenshot(path=os.path.join(os.path.dirname(__file__), 'last-run.png'))
    # GOAL-4 D5: WebKit reports the app's own data requests cut off by a test's page.reload() ("... due to access control
    # checks.") as page errors; they are aborted loads of this host's files, not app faults, and are counted apart
    import re as _re_w
    aborted = [e for e in errors if BROWSER == 'webkit' and _re_w.search(r'/127\.0\.0\.1:\d+/\S+ due to access control checks\.$', e)]
    errors = [e for e in errors if e not in aborted]
    check('no page errors or external requests', not errors, '; '.join(errors[:5]) + (f' ({len(aborted)} WebKit aborted loads on reload not counted)' if aborted else ''))
    b.close()
srv.shutdown()
bad = [r for r in results if not r[1]]
print(f'{len(results) - len(bad)} of {len(results)} checks passed')
sys.exit(1 if bad else 0)
