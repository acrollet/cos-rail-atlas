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

srv, port = serve()
base = f'http://127.0.0.1:{port}/index.html'
atlas = json.load(open(os.path.join(DIST, 'data', 'atlas.json')))
models = json.load(open(os.path.join(DIST, 'data', 'models.json'))).get('models', []) if os.path.exists(os.path.join(DIST, 'data', 'models.json')) else []
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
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
    check('steam lines styled apart', steam > 0 and '#1f4e8c' in colour and '#a8321d' in colour, f'{steam} steam features drawn')

    # 4. Base-layer switch: roads, topo by nearest edition, Sanborn
    vis = lambda: page.evaluate("() => window.__atlasMap.getStyle().layers.filter(l => l.id.startsWith('ov-') && (l.layout||{}).visibility === 'visible').map(l => l.id)")
    page.select_option('#base', 'topo'); set_slider(page, 1907)
    v1907 = vis(); set_slider(page, 1946); v1946 = vis()
    page.select_option('#base', 'sanborn'); settle(page); vs = vis()
    page.select_option('#base', 'roads'); settle(page); vr = vis()
    check('base layers: topo nearest edition', v1907 == ['ov-usgs-topo-1909-125000-402962'] and v1946 == ['ov-usgs-topo-1942-125000-466822'], f'{v1907} / {v1946}')
    check('base layers: Sanborn sheets and roads', len(vs) == 2 and all(x.startswith('ov-sanborn') for x in vs) and vr == [], f'{vs}')

    # 5. Evidence panel: sources, rights, confidence, check status, clipping
    page.goto(base + '#date=1890-07-01&view=map&sel=seg:west-1'); settle(page)
    page.wait_for_function("() => (document.querySelector('#side h2')||{}).textContent?.includes('Colorado City')", timeout=10000)
    side = page.inner_text('#side')
    has_clip = page.locator('#side details summary', has_text='Page clipping').count()
    conf = page.locator('#side .tag.medium, #side .tag.high, #side .tag.low').count(); chk = page.locator('#side .tag.page, #side .tag.ocr').count()
    check('evidence panel: segment with sources, confidence, check status', 'Colorado City' in page.inner_text('#side h2') and 'Basis:' in side and 'linked events' in side.lower()
          and conf > 0 and chk > 0, f'{conf} confidence tags, {chk} check tags')
    page.goto(base + '#date=1892-01-01&view=map&sel=seg:spruce-1'); settle(page)
    page.wait_for_function("() => (document.querySelector('#side h2')||{}).textContent?.includes('Spruce')", timeout=10000)
    has_clip += page.locator('#side details summary', has_text='Page clipping').count()
    check('evidence panel: rights and a public-domain clipping', 'rights:' in page.inner_text('#side') and has_clip > 0, f'{has_clip} clippings')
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
    ph = [m for m in atlas['media'].values() if m.get('camera') and (m.get('path') or '').lower().endswith(('.jpg', '.jpeg', '.png'))][0]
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

    page.screenshot(path=os.path.join(os.path.dirname(__file__), 'last-run.png'))
    check('no page errors or external requests', not errors, '; '.join(errors[:5]))
    b.close()
srv.shutdown()
bad = [r for r in results if not r[1]]
print(f'{len(results) - len(bad)} of {len(results)} checks passed')
sys.exit(1 if bad else 0)
