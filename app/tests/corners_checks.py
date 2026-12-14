"""Rounded track corners and turning loops (owner requests 2026-12-13: "can we add radius to the sharp turns?" and
"also i would love to have the loops depicted"). Called from parity.py; run alone with: python3 tests/corners_checks.py [dist].
The data checks read dist/data/atlas.json (drawn geometry, with geometry_research where a corner was rounded) and
dist/data/draw.json (gis/draw-params.json and the rounding report); the rest drive the built app."""
import json, math, os, re


def _m(a, lat0):
    return ((a[0]) * 111320 * math.cos(math.radians(lat0)), a[1] * 110574)


def _brg(a, b):
    kx = 111320 * math.cos(math.radians(a[1]))
    return math.degrees(math.atan2((b[0] - a[0]) * kx, (b[1] - a[1]) * 110574)) % 360


def _dturn(h1, h2):
    return abs(((h2 - h1 + 540) % 360) - 180)


def _len(c):
    return sum(math.dist(_m(c[i - 1], c[0][1]), _m(c[i], c[0][1])) for i in range(1, len(c)))


def data_checks(atlas, draw, check):
    P, R = draw['params'], draw['report']
    S = atlas['segments']
    research = {k: (s.get('geometry_research') or s['geometry'])['coordinates'] for k, s in S.items() if s.get('geometry')}
    drawn = {k: s['geometry']['coordinates'] for k, s in S.items() if s.get('geometry')}
    changed = [k for k, s in S.items() if s.get('geometry_research')]
    # exceptions listed by the rounding report: junctions left square, corners drawn tighter than the nominal radius
    ex = [tuple(x[2]) for x in R.get('skipped', [])] + [tuple(c['at']) for c in R.get('corners', []) if c['radius_m'] < P['streetcar_curve_radius_m'] * 0.95]
    near_ex = lambda p: any(math.dist(_m(p, p[1]), _m(q, p[1])) < 30 for q in ex)
    sharp = []
    for k, c in drawn.items():
        if S[k]['mode'] != 'streetcar' or len(c) < 3: continue
        m = [_m(p, c[0][1]) for p in c]
        tv = [0.0] + [_dturn(_brg(c[j - 1], c[j]), _brg(c[j], c[j + 1])) for j in range(1, len(c) - 1)] + [0.0]
        for i in range(1, len(c) - 1):
            acc = 0.0
            for j in range(i, len(c) - 1):
                run = math.dist(m[i - 1], m[i]) / 2 + sum(math.dist(m[q], m[q + 1]) for q in range(i, j)) + math.dist(m[j], m[j + 1]) / 2
                if run >= 5 and j > i: break
                acc += tv[j]
                if acc > P['turn_min_deg'] + 0.5:
                    if not near_ex(c[i]): sharp.append((k, round(acc), c[i]))
                    break
    check(f"CORNERS (a): no streetcar line turns more than {P['turn_min_deg']} degrees within 5 m except at listed junctions ({len(R.get('skipped', []))} left square) "
          f"and tighter corners ({sum(1 for c in R['corners'] if c['radius_m'] < P['streetcar_curve_radius_m'] * 0.95)})",
          not sharp and R['interior'] + R['pair'] + R['branch'] >= 60, f"{R['interior']} + {R['pair']} + {R['branch']} streetcar corners rounded; sharp {sharp[:3]}")
    ends = {}
    for k, c in research.items():
        ends.setdefault(tuple(c[0]), []).append((k, 0)); ends.setdefault(tuple(c[-1]), []).append((k, -1))
    broken = [(xy, E) for xy, E in ends.items() if len(E) > 1 and len({tuple(drawn[k][e]) for k, e in E}) != 1]
    check('CORNERS (b): every pair of segment ends that shared a coordinate in the research geometry still shares one as drawn',
          not broken and sum(1 for E in ends.values() if len(E) > 1) > 50, f'{sum(1 for E in ends.values() if len(E) > 1)} joints; broken {broken[:2]}')
    off = []
    for k in drawn:
        L0, L1 = _len(research[k]), _len(drawn[k])
        if L0 and abs(L1 - L0) > P['max_length_change'] * L0 + R.get('snapped', {}).get(k, 0): off.append((k, round(L0), round(L1)))
    check(f"CORNERS (c): each segment's drawn length is within {P['max_length_change']:.0%} of its research length (ends joined across a gap: plus the join, listed)",
          not off and len(changed) >= 40, f'{len(changed)} segments redrawn; off {off[:3]}; joined {len(R.get("snapped", {}))}')
    check('CORNERS: the radius comes from gis/draw-params.json with a basis; the research geometry is kept for every redrawn segment',
          P['streetcar_curve_radius_m'] > 0 and P.get('streetcar_curve_radius_basis') and P.get('other_curve_radius_basis')
          and all(S[k]['geometry_research']['coordinates'][0] for k in changed), f"{P['streetcar_curve_radius_m']} m: {P['streetcar_curve_radius_basis'][:40]}")


def app_checks(b, base, atlas, draw, DIST, check, errors, settle, dset):
    S = atlas['segments']

    def dpage(h, vp=None):
        x = b.new_context(viewport=vp or {'width': 1400, 'height': 900}).new_page()
        x.on('pageerror', lambda e: errors.append('corners: ' + str(e)))
        x.goto(base + h); settle(x); x.wait_for_selector('#day-play'); x.wait_for_timeout(300); return x
    x = dpage('#date=1925-06-06&view=day&t=1200')
    # (d) a Route 2 car through the corner from N Tejon St into E Cache la Poudre St (tejon-n1 to college-1)
    cs = [c for c in draw['report']['corners'] if {c['seg'], c['other']} == {'seg:tejon-n1', 'seg:college-1'}]
    joint = S['seg:tejon-n1']['geometry']['coordinates'][-1]
    hd = x.evaluate("""j => { const L = window.__dayLayer, G = window.__dayGeo; const v = L.vehicles.find(v => v.route === 'rt:1925-2' && v.kind === 'streetcar');
        if (!v) return null; const p = v.path; let k = 0, bd = 1e9;
        for (let i = 0; i < p.pts.length; i++) { const d = Math.hypot((p.pts[i][0] - j[0]) * 86700, (p.pts[i][1] - j[1]) * 110574); if (d < bd) { bd = d; k = i; } }
        const s = p.cum[k]; return { d: bd, mid: G.headingAt(p, s, 1), before: G.headingAt(p, s - 30, 1), after: G.headingAt(p, s + 30, 1) }; }""", joint)
    ok_d = bool(hd) and hd['d'] < 0.5 and cs and _dturn(hd['before'], hd['after']) > 70 \
        and _dturn(hd['before'], hd['mid']) > 15 and _dturn(hd['mid'], hd['after']) > 15 \
        and abs(_dturn(hd['before'], hd['mid']) + _dturn(hd['mid'], hd['after']) - _dturn(hd['before'], hd['after'])) < 2
    check('CORNERS (d): a 1925 Route 2 car at the Tejon St / Cache la Poudre St corner heads between the two street bearings mid-turn (the corner is an arc)',
          ok_d, f"{hd and {k: round(v, 1) for k, v in hd.items()}}; corner radius {cs and cs[0]['radius_m']} m")
    # loop terminal: Route 1 cars run round the downtown loop in the listed order and never turn back within it
    P = json.load(open(os.path.join(DIST, 'data', 'day-params.json')))
    terms = P['streetcars']['snapshots']['1925-06-06'].get('routes', {}).get('rt:1925-1', {}).get('terminals', [])
    ring = next((t['ring'] for t in terms if t.get('terminal') == 'loop'), None)
    info = x.evaluate("""() => { const v = window.__dayLayer.vehicles.find(v => v.route === 'rt:1925-1'); return v ? { pts: v.path.pts, assumed: v.info.assumed } : null; }""")
    seq, flips, order_ok = [], 0, False
    if ring and info:
        rings = {k: S[k]['geometry']['coordinates'] for k in ring}
        def on(p):
            best = (None, 1e9)
            for k, c in rings.items():
                for a, q in zip(c, c[1:]):
                    lat0 = p[1]; ax, ay = _m((a[0] - p[0], a[1] - p[1]), lat0); qx, qy = _m((q[0] - p[0], q[1] - p[1]), lat0)
                    dx, dy = qx - ax, qy - ay; L = dx * dx + dy * dy; f = max(0, min(1, -(ax * dx + ay * dy) / L)) if L else 0
                    d = math.hypot(ax + f * dx, ay + f * dy)
                    if d < best[1]: best = (k, d)
            return best[0] if best[1] < 0.5 else None
        pts = info['pts']; idx = [i for i, p in enumerate(pts) if on(p)]
        for i in idx:
            k = on(pts[i])
            if not seq or seq[-1] != k: seq.append(k)
        # the ring section: consecutive points on the ring; no heading reversal (over 150 degrees) between them
        for a, c in zip(idx, idx[1:]):
            if c == a + 1 and a > 0 and c + 1 < len(pts) and c - 1 in idx:
                if _dturn(_brg(pts[a - 1], pts[a]), _brg(pts[a], pts[c])) > 150 and math.dist(_m(pts[a], pts[a][1]), _m(pts[c], pts[a][1])) > 0.05: flips += 1
        core = [k for k in seq if k in ring]
        r0 = ring.index(core[0]) if core else 0
        order_ok = len(set(core)) == len(ring) and all(ring.index(k) == (r0 + n) % len(ring) for n, k in enumerate(dict.fromkeys(core)))
    disc = bool(info) and any('loop' in a.lower() and 'assumed' in a.lower() for a in info['assumed'])
    check('LOOPS: a 1925 Route 1 car runs round the downtown loop ring in its listed order, never reversing heading within the ring, and its popup says the direction is assumed',
          bool(ring) and order_ok and flips == 0 and disc, f'ring {ring}; visits {seq[:6]}; reversals {flips}; disclosed {disc}')
    # legend: streetcar colour is the route's colour
    leg = x.evaluate("""() => { const e = document.getElementById('leg-streetcar'); if (!e) return null;
        return { text: e.textContent, dots: [...e.querySelectorAll('.leg-dot')].map(d => getComputedStyle(d).backgroundColor), body: e.querySelector('svg rect').getAttribute('fill') }; }""")
    cols = sorted({v for v in x.evaluate("() => window.__dayLayer.vehicles.filter(v => v.kind === 'streetcar').map(v => v.color)")})
    check("LEGEND: the Day view's key shows streetcars in their route's colours (not one red), and says so",
          bool(leg) and 'route' in leg['text'].lower() and len(leg['dots']) >= min(2, len(cols)) and leg['body'] in cols and set(leg['dots']) and len(cols) >= 2,
          f"{leg and leg['text'][:50]}; {leg and len(leg['dots'])} dots for {len(cols)} route colours; body {leg and leg['body']} in {cols}")
    # disclosure in the map's info (attribution) popover, not as new always-visible text
    attr = x.evaluate("() => document.querySelector('.maplibregl-ctrl-attrib-inner').textContent")
    check('CORNERS: the map credit (info button) says curve shapes at street corners are drawn to a nominal radius, not surveyed',
          'nominal radius' in attr and 'not surveyed' in attr, attr[-90:])
    x.close()
    # loop places with no known track: a ring glyph on the map and the sentence in the panel
    y = b.new_page(viewport={'width': 1400, 'height': 900}); y.on('pageerror', lambda e: errors.append('loops: ' + str(e)))
    y.goto(base + '#date=1925-06-06&view=map&sel=place:spruce-loop'); settle(y); y.wait_for_selector('#side h2'); y.wait_for_timeout(300)
    unknown = sorted(k for k, p in atlas['places'].items() if p.get('lat') not in (None, '') and re.search(r'turning loop here;\s*shape not known', ' '.join(str(p.get(f) or '') for f in ('position_confidence', 'location_text', 'source_note')), re.I))
    PP = json.load(open(os.path.join(DIST, 'data', 'day-params.json')))
    unknown = sorted(set(unknown) | {t['loop_place'] for sn in PP['streetcars']['snapshots'].values() for r in sn.get('routes', {}).values()
                                       for t in r.get('terminals', []) if t.get('loop_place') and 'not known' in str(t.get('loop_shape', ''))})
    y.evaluate("() => window.__atlasMap.jumpTo({center: [-104.83, 38.84], zoom: 12.3})"); settle(y)
    glyph = sorted(set(y.evaluate("() => window.__atlasMap.queryRenderedFeatures({layers: ['loop-glyph']}).map(f => f.properties.id)")))
    txt = y.inner_text('#side')
    check('LOOPS: places with a recorded loop of unknown shape get a loop ring on the map and the sentence in their panel; no track is drawn for them',
          len(unknown) >= 3 and set(glyph) <= set(unknown) and len(glyph) >= 3 and 'Turning loop here; shape not known' in txt,
          f'{len(glyph)} rings in view of {len(unknown)} such places; panel {"yes" if "shape not known" in txt else "no"}; {glyph} vs {unknown}')
    y.close()
    # the Leaflet fallback draws the same rounded lines
    html = open(os.path.join(DIST, 'atlas-leaflet.html')).read()
    i0 = html.index('const D=') + len('const D=')
    D, _ = json.JSONDecoder().raw_decode(html, i0)
    same = [k for k in ('seg:college-1', 'seg:dale-1', 'seg:loop-pp') if len(D['seg'][k]['geo']['coordinates']) == len(S[k]['geometry']['coordinates'])]
    check('CORNERS: the simpler (Leaflet) map draws the same rounded corners', len(same) == 3, f'{same}')


if __name__ == '__main__':
    import sys, threading, functools, http.server, socketserver
    from playwright.sync_api import sync_playwright
    DIST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'dist')
    res = []
    def check(n, ok, d=''):
        res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + (f' ({d})' if d else ''))
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=DIST)); threading.Thread(target=s.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{s.server_address[1]}/index.html'
    atlas = json.load(open(os.path.join(DIST, 'data', 'atlas.json'))); draw = json.load(open(os.path.join(DIST, 'data', 'draw.json')))
    data_checks(atlas, draw, check)
    JS = "() => window.__atlasMap && window.__atlasMap.isStyleLoaded() && window.__atlasMap.getLayer('seg-solid') && window.__atlasMap.loaded()"
    def settle(pg):
        pg.wait_for_function(JS, timeout=30000); pg.wait_for_timeout(300)
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        app_checks(b, base, atlas, draw, DIST, check, errors, settle, None)
        b.close()
    print('errors', errors[:3]); print(sum(res), 'of', len(res))
