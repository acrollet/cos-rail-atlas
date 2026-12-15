#!/usr/bin/env python3
"""GOAL-5 app checks for C3 (era geometry and Sanborn track), D1 (timeline map pane) and D2 (3D consistency).
C3: seg:drg-main-s carries its 1907 era geometry (the track traced on Sanborn 1907 sheet 61) in the bundle; at a 1907 date
the map draws the traced line (and not the older one) at a point where the two lie 6 m apart, at 1930 the older one;
the Day view's D&RG trains run on the traced line in 1907 and on the older one in 1930; the traced Sanborn tracks (the
sheet 63 power-house spur, the 1890/1892/1895 car-house lead and the rest) are a "Sanborn track" layer shown on the
Sanborn base only, with a legend entry and hover text naming the sheet.
D1: on a desktop (1400 px) the timeline has a map pane beside the list that stays in view, shows the date of the item at
the top of the list and highlights its lines; with reduced motion it changes only when scrolling stops, without it it
follows the scroll; there is no pane on a phone or below 1200 px.
D2: assumed 3D parts are one grey everywhere (the models' materials, the key's swatch, the map's assumed heights, and the
viewer's "Show what is assumed"); the Birney's body, whose paint is assumed, is drawn in neutral greys. The viewer part
runs on a TEST build with the 3D switch on (tests/models_on_build.sh), given as --models=<dir>.
Usage: python3 tests/goal5_app_checks.py [dist] [--models=<flag-on test build>]   (ATLAS_BROWSER=webkit runs it in WebKit)"""
import functools, http.server, json, math, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from nav import open_at
ARGS = [x for x in sys.argv[1:] if not x.startswith('--models=')]
DIST = os.path.abspath(ARGS[0] if ARGS else os.path.join(HERE, '..', 'dist'))
MODELS_DIST = next((os.path.abspath(x.split('=', 1)[1]) for x in sys.argv[1:] if x.startswith('--models=')), None)
A = json.load(open(os.path.join(DIST, 'data', 'atlas.json'), encoding='utf-8'))
LY = json.load(open(os.path.join(DIST, 'data', 'layers.json'), encoding='utf-8'))
results = []
def check(n, ok, d=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + (f' ({d})' if d else ''), flush=True)

# ---------- C3: the bundle ----------
SEG = 'seg:drg-main-s'
s = A['segments'][SEG]; eras = s.get('era_geometries') or []
check('C3 bundle: seg:drg-main-s carries its 1907 era geometry (Sanborn 1907 sheet 61 trace, 2 tracks, with its source)',
      len(eras) == 1 and eras[0]['from'] == '1907' and eras[0]['to'] == '1907' and eras[0]['tracks'] == 2 and 'sheet 61' in eras[0]['source']
      and eras[0]['geometry']['type'] == 'LineString' and eras[0]['geometry']['coordinates'] != s['geometry']['coordinates'],
      json.dumps([{k: v for k, v in e.items() if k != 'geometry'} for e in eras])[:200])
def xy(p, lat0=38.82): return (p[0] * 111320 * math.cos(math.radians(lat0)), p[1] * 110540)
def dseg(p, a, b):
    px, py = xy(p); ax, ay = xy(a); bx, by = xy(b); dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
    f = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L)); return math.hypot(px - ax - f * dx, py - ay - f * dy), (a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]))
def near(p, L): return min((dseg(p, L[i], L[i + 1]) for i in range(len(L) - 1)), key=lambda x: x[0])
E = eras[0]['geometry']['coordinates'] if eras else []; B = s['geometry']['coordinates']
TR = {f['properties']['id']: f for f in (LY.get('sanborn_track') or {}).get('features', [])}
T = TR.get('s61-through-east', {}).get('geometry', {}).get('coordinates', [])
# the point of the sheet-61 trace farthest from the older drawn line, and the older line's nearest point to it
cand = sorted(((near(p, B)[0], p) for p in T), reverse=True)
PE = cand[0][1] if cand else None; GAP = cand[0][0] if cand else 0
PB = near(PE, B)[1] if PE else None
check('C3 bundle: the traced and the older line lie apart on sheet 61 (test point)', GAP > 4, f'{GAP:.1f} m at {PE}')
want_track = ['s63-power-house-spur', 's1890-12-car-house-lead', 's1892-12-car-house-lead', 's1895-19-car-house-lead']
check('C3 bundle: layers.json carries the traced Sanborn tracks (power-house spur, the three car-house leads and the rest), each with sheet, edition and source',
      all(k in TR for k in want_track) and all(f['properties'].get('sheet') and f['properties'].get('edition') and f['properties'].get('source') for f in TR.values()),
      f'{len(TR)} tracks')

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=DIST)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
READY = "() => window.__atlasMap && window.__atlasMap.loaded() && document.querySelector('#side')"
HIT = """([lon, lat, seg]) => { const m = window.__atlasMap, p = m.project([lon, lat]);
  return m.queryRenderedFeatures([[p.x - 3, p.y - 3], [p.x + 3, p.y + 3]], { layers: ['seg-solid', 'seg-low'] }).filter(f => f.properties.id === seg).map(f => f.properties.era || 'own'); }"""
PATHD = """([lon, lat]) => { const s = window.__atlasDayScene; if (!s) return null; const k = 111320 * Math.cos(lat * Math.PI / 180);
  const d = (q, a, b) => { const ax = (a[0] - q[0]) * k, ay = (a[1] - q[1]) * 110540, bx = (b[0] - q[0]) * k, by = (b[1] - q[1]) * 110540, dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy;
    const f = L ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / L)) : 0; return Math.hypot(ax + f * dx, ay + f * dy); };
  return s.runs.filter(r => r.kind === 'steam').map(r => { let best = 1e9; const P = r.path.pts; for (let i = 1; i < P.length; i++) best = Math.min(best, d([lon, lat], P[i - 1], P[i])); return [r.label, best]; }); }"""
with sync_playwright() as p:
    wk = os.environ.get('ATLAS_BROWSER') == 'webkit'
    b = p.webkit.launch() if wk else p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 1400, 'height': 900}, reduced_motion='reduce')
    errors = []
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
    def go(h, ready=READY):
        open_at(pg, BASE + h); pg.wait_for_function(ready, timeout=60000)
    # ---------- C3: the map ----------
    hits = {}
    if PE:
        for d in ('1907-07', '1930-07'):
            go(f'#date={d}-01&view=map&at={PE[1]:.6f},{PE[0]:.6f},19')
            pg.wait_for_function("() => window.__atlasMap.loaded() && !window.__atlasMap.isMoving()", timeout=30000); pg.wait_for_timeout(300)
            hits[d] = {'traced': pg.evaluate(HIT, [PE[0], PE[1], SEG]), 'older': pg.evaluate(HIT, [PB[0], PB[1], SEG])}
    check('C3 map: at 1907 seg:drg-main-s is drawn on the Sanborn sheet 61 trace (not the older line); at 1930 on the older line',
          hits.get('1907-07') == {'traced': ['s61-through-east'], 'older': []} and hits.get('1930-07') == {'traced': [], 'older': ['own']}, json.dumps(hits))
    # ---------- C3: the Day view ----------
    dd = {}
    if PE:
        for d in ('1907-07', '1930-07'):
            go(f'#date={d}-01&view=day&t=1200&at={PE[1]:.6f},{PE[0]:.6f},14', "() => window.__atlasMap && window.__atlasMap.loaded() && window.__atlasDayScene")
            r = pg.evaluate(PATHD, [PE[0], PE[1]]) or []; rb = pg.evaluate(PATHD, [PB[0], PB[1]]) or []
            on = [x for x in r if x[1] < 1]; onb = [x for x in rb if x[1] < 1]
            dd[d] = (len(on), len(onb), len(r))
    check('C3 Day: in 1907 the D&RG trains run on the traced line (through the test point), in 1930 on the older line', dd.get('1907-07', (0,))[0] > 0 and dd['1907-07'][1] == 0
          and dd.get('1930-07', (1,))[0] == 0 and dd['1930-07'][1] > 0, f'{dd} (trains within 1 m of the traced point, of the older point, steam runs)')
    # ---------- C3: the Sanborn track layer ----------
    go('#date=1907-07-01&view=map&layer=sanborn&at=38.8250,-104.8500,13')
    pg.wait_for_function("() => window.__atlasMap.getLayoutProperty('sanborn-track', 'visibility') === 'visible'", timeout=20000)
    ids = pg.evaluate("() => [...new Set(window.__atlasMap.querySourceFeatures('sanborn-track').map(f => f.properties.id))].sort()")
    leg = pg.locator('#leg-sanborn-track').count()
    cred = pg.evaluate("() => (document.querySelector('.maplibregl-ctrl-attrib-inner') || {}).textContent || ''")
    # hover text on the power-house spur
    sp = TR['s63-power-house-spur']['geometry']['coordinates']; mid = sp[len(sp) // 2]
    pg.evaluate("([lon, lat]) => window.__atlasMap.jumpTo({ center: [lon, lat], zoom: 18 })", mid)
    pg.wait_for_function("() => window.__atlasMap.loaded() && !window.__atlasMap.isMoving()", timeout=20000); pg.wait_for_timeout(300)
    pt = pg.evaluate("([lon, lat]) => { const m = window.__atlasMap, p = m.project([lon, lat]), r = m.getCanvas().getBoundingClientRect(); return [r.left + p.x, r.top + p.y]; }", mid)
    pg.mouse.move(pt[0] - 6, pt[1]); pg.mouse.move(pt[0], pt[1]); pg.wait_for_timeout(300)
    tip = pg.evaluate("() => [...document.querySelectorAll('.maplibregl-popup-content')].map(e => e.textContent).join(' | ')")
    pg.select_option('#base', 'roads'); pg.wait_for_timeout(300)
    off = pg.evaluate("() => window.__atlasMap.getLayoutProperty('sanborn-track', 'visibility')")
    leg_off = pg.locator('#leg-sanborn-track').count()
    check('C3 Sanborn track: on the Sanborn base every traced track is drawn (power-house spur and car-house leads included), with a legend entry, credit and hover text; off on other bases',
          ids == sorted(TR) and leg == 1 and 'track traced on Sanborn sheets' in cred and 'sheet 63' in tip and 'power house' in tip and off == 'none' and leg_off == 0,
          f'{len(ids)} drawn, legend {leg}/{leg_off}, off {off}, tip {tip[:90]!r}')
    check('C3: no page errors', not errors, '; '.join(errors[:2]))

    # ---------- D1: the timeline's map pane ----------
    PANE = "() => { const a = document.querySelector('#tl .tl-map'); return a && { item: a.dataset.item, t: a.dataset.t, hl: a.dataset.hl } }"
    TOP = """() => { const el = document.querySelector('#tl'), yh = el.querySelector('.tl-year').getBoundingClientRect().height, line = el.getBoundingClientRect().top + yh + 8;
      const it = [...el.querySelectorAll('.tl-list .tl-item[data-item]')].find(x => x.getBoundingClientRect().bottom > line); return it && it.dataset.item; }"""
    ITEMS = {}
    def pane_ok(pg):
        pg.wait_for_timeout(400)
        p_ = pg.evaluate(PANE); top = pg.evaluate(TOP)
        if not p_ or p_['item'] != top: return False, f'pane {p_} top {top}'
        e = A['events'].get(top)
        if e:
            segs = sorted(x['id'] if isinstance(x, dict) else x for x in (e.get('segments') or []))
            segs = [x for x in segs if x in A['segments']]
            if sorted(filter(None, p_['hl'].split(','))) != segs: return False, f'hl {p_["hl"]} != {segs}'
            filt = pg.evaluate("() => JSON.stringify(window.__atlasTlMap.getFilter('segs'))")
            if f'"<=",["get","a"],{p_["t"]}]' not in filt: return False, f'map not at {p_["t"]}: {filt[:120]}'
        return True, f'{top} at {p_["t"]}, lines {p_["hl"] or "none"}'
    ok1 = []
    pg2 = ctx.new_page(); pg2.on('pageerror', lambda e: errors.append(str(e)))
    open_at(pg2, BASE + '#date=1903-07-01&view=timeline&id=year:1903'); pg2.wait_for_selector('#tl .tl-map', timeout=60000)
    pg2.wait_for_function("() => window.__atlasTlMap && window.__atlasTlMap.loaded()", timeout=30000)
    ok1.append(pane_ok(pg2))
    pg2.evaluate("() => document.querySelector('#tl').scrollBy(0, 2600)"); ok1.append(pane_ok(pg2))
    pg2.evaluate("() => document.querySelector('#tl').scrollBy(0, 9000)"); ok1.append(pane_ok(pg2))
    sticky = pg2.evaluate("() => { const r = document.querySelector('#tl .tl-map').getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight + 1 && r.left > innerWidth / 2; }")
    check('D1 desktop (1400 px): the map pane stays beside the list and redraws to the date of the item at the top, with its lines highlighted',
          all(o for o, _ in ok1) and sticky, ' | '.join(d for _, d in ok1) + f' sticky {sticky}')
    # reduced motion (this context): while scrolling the pane does not change; it changes once the scrolling stops
    before = pg2.evaluate(PANE)['item']; seen = set()
    for _ in range(12):
        pg2.evaluate("() => document.querySelector('#tl').scrollBy(0, 220)"); pg2.wait_for_timeout(60); seen.add(pg2.evaluate(PANE)['item'])
    pg2.wait_for_timeout(500); after = pg2.evaluate(PANE)['item']; top_after = pg2.evaluate(TOP)
    check('D1 reduced motion: the pane updates on scroll end only', seen == {before} and after == top_after and after != before, f'during {len(seen)} value(s), after {after}')
    pg2.close()
    ctx2 = b.new_context(viewport={'width': 1400, 'height': 900}, reduced_motion='no-preference')
    pg3 = ctx2.new_page(); open_at(pg3, BASE + '#date=1903-07-01&view=timeline&id=year:1903'); pg3.wait_for_selector('#tl .tl-map', timeout=60000)
    pg3.wait_for_timeout(500); seen = []
    for _ in range(12):
        pg3.evaluate("() => document.querySelector('#tl').scrollBy(0, 220)"); pg3.wait_for_timeout(60); seen.append(pg3.evaluate(PANE)['item'])
    check('D1 full motion: the pane follows the list while it scrolls', len(set(seen[:-1])) > 1, f'{len(set(seen))} items seen during the scroll')
    ctx2.close()
    off = {}
    for w, h, mob in ((390, 844, True), (1100, 900, False)):
        c3 = b.new_context(viewport={'width': w, 'height': h}, reduced_motion='reduce', **({'has_touch': True} if mob else {}))
        q = c3.new_page(); open_at(q, BASE + '#date=1903-07-01&view=timeline'); q.wait_for_selector('#tl .tl-item', timeout=60000); q.wait_for_timeout(500)
        off[w] = q.evaluate("() => [!!document.querySelector('#tl .tl-map'), !!window.__atlasTlMap && document.contains(window.__atlasTlMap.getContainer())]")
        c3.close()
    check('D1: no map pane on a phone (390 px) or below 1200 px', off == {390: [False, False], 1100: [False, False]}, str(off))

    # ---------- D2: 3D consistency (static: the published build has the 3D viewer switched off) ----------
    import re, struct, glob as _g
    def glb_json(path):
        d = open(path, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; return json.loads(d[20:20 + n])
    GREY = [184, 184, 184]; mats = {}
    # the models as built (models/dist; the published build ships none while the 3D switch is off)
    for f in sorted(_g.glob(os.path.join(HERE, '..', '..', 'models', 'dist', '*.glb'))):
        J = glb_json(f); mats[os.path.basename(f)] = [(m.get('name'), [round(c * 255) for c in m.get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1])[:3]]) for m in J.get('materials', [])]
    bad_grey = {k: [m for m in v if (m[0] == 'assumed') != (m[1] == GREY)] for k, v in mats.items()}
    bir = dict(mats.get('birney-safety-car.glb', []))
    paint = [bir.get('paint_unknown'), bir.get('paint_unknown_trim')]
    css = ''.join(open(f, encoding='utf-8').read() for f in _g.glob(os.path.join(DIST, 'assets', '*.css')))
    js = ''.join(open(f, encoding='utf-8').read() for f in _g.glob(os.path.join(DIST, 'assets', 'index-*.js')))
    sw = re.search(r'\.as-sw\{background:(#[0-9a-f]{6})', css)
    check('D2 static: assumed parts are 184,184,184 grey in every model and only they; the key swatch and the map extrusion use the same grey; the Birney body paint (assumed) is neutral grey, no hue',
          mats and not any(bad_grey.values()) and sw and sw.group(1) == '#b8b8b8' and '#b8b8b8' in js and all(p and p[0] == p[1] == p[2] and p != GREY for p in paint) and 'body' not in bir,
          f'{ {k: len(v) for k, v in mats.items()} } swatch {sw and sw.group(1)} paint {paint} bad {bad_grey}')
    if MODELS_DIST:
        # the viewer in a TEST build with the 3D switch on (tests/models_on_build.sh)
        srv2 = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=MODELS_DIST)); srv2.daemon_threads = True
        threading.Thread(target=srv2.serve_forever, daemon=True).start()
        mb = f'http://127.0.0.1:{srv2.server_address[1]}/index.html'
        MS = json.load(open(os.path.join(MODELS_DIST, 'data', 'models.json')))['models']
        res = {}
        q = ctx.new_page(); q.on('pageerror', lambda e: errors.append(str(e)))
        for mm in MS:
            open_at(q, mb + f"#date=1907-07-01&view=model&model={mm['id']}"); q.wait_for_selector('.model-canvas[data-ready="1"]', timeout=60000)
            key = q.evaluate("() => { const s = document.querySelector('.model-side .as-sw'); return s && getComputedStyle(s).backgroundColor; }")
            q.click('.model-side button:has-text("Show what is assumed")'); q.wait_for_timeout(300)
            col = q.evaluate("() => document.querySelector('.model-canvas').dataset.assumedColour")
            note = q.inner_text('.model-side [role=status]') if q.locator('.model-side [role=status]').count() else ''
            res[mm['id']] = (key, col, 'grey' in note and 'orange' not in note)
        q.close(); srv2.shutdown()
        check('D2 viewer (flag-on test build): the key swatch and "Show what is assumed" use the same grey (184,184,184) in every model, and say so',
              res and all(k == 'rgb(184, 184, 184)' and c == '#b8b8b8' and n for k, c, n in res.values()), json.dumps(res))
    else:
        print('NOTE D2 viewer checks skipped: no --models <flag-on test build> given')
    b.close()
srv.shutdown()
print(f'{sum(results)} of {len(results)} GOAL-5 app checks passed')
sys.exit(0 if all(results) else 1)
