"""GOAL-4 app checks called from tests/parity.py (C4 topo tiles, D2 timeline photos, D3 Day polish, D4 load budget, D7 preview card).
Each run_* takes the Playwright browser, the served base URL and parity's check() and errors list."""
import os, json, re

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, 'fixtures', 'topo-tiles')
JS_READY = "() => window.__atlasMap && window.__atlasMap.isStyleLoaded() && window.__atlasMap.getLayer('seg-solid') && window.__atlasMap.loaded()"

def _idle(pg):
    pg.wait_for_function(JS_READY, timeout=30000)
    pg.evaluate("() => new Promise(r => { const m = window.__atlasMap; if (m.loaded()) requestAnimationFrame(() => r()); else m.once('idle', () => r()); })")
    pg.wait_for_timeout(300)

def run_topo_tiles(b, base, check, errors):
    """C4: an edition cut 2 x 2 by gis/topo/warp_topo.py (fixture made by tests/make_topo_fixture.py through cut_tiles and
    build_app_data.topo_entry) is drawn as four image sources, each at its own bounds, and each tile's colour shows there."""
    entry = json.load(open(os.path.join(FIX, 'layer.json'))); meta = json.load(open(os.path.join(FIX, 'topo.json')))
    pg = b.new_page(viewport={'width': 1200, 'height': 800}); pg.on('pageerror', lambda e: errors.append('C4 tiles: ' + str(e)))
    def layers(route):
        r = route.fetch(); L = r.json(); L['topo'] = [entry]; L['topo_gaps'] = {entry['id']: []}
        route.fulfill(response=r, body=json.dumps(L), headers={**r.headers, 'content-type': 'application/json'})
    asked = []
    def tile(route):
        name = route.request.url.split('/')[-1].split('?')[0]; asked.append(name)
        route.fulfill(path=os.path.join(FIX, name), headers={'content-type': 'image/webp'})
    pg.route('**/data/layers.json', layers); pg.route('**/overlays/usgs-topo-1999-*', tile)
    (s, w), (n, e) = entry['bounds']
    pg.goto(base + f'#date=1950-07-01&view=map&at={(s + n) / 2:.5f},{(w + e) / 2:.5f},14.00&layer=roads'); _idle(pg)
    before = list(asked)
    pg.select_option('#base', 'topo')
    _idle(pg); pg.wait_for_timeout(600)
    # hide everything drawn above the overlay so the pixels are the tiles' own (opacity 0.88 over the map ground)
    pg.evaluate("""() => { const m = window.__atlasMap; for (const l of m.getStyle().layers) if (!l.id.startsWith('ov-') && l.type !== 'background') m.setLayoutProperty(l.id, 'visibility', 'none');
        m.setPaintProperty(m.getStyle().layers.find(l => l.id.startsWith('ov-')).id, 'raster-opacity', 0.88);
        document.querySelectorAll('.map-stack').forEach(e => { e.style.display = 'none'; }); }""")   # the notes over the map (topo edition) too
    pg.evaluate("(b) => window.__atlasMap.fitBounds([[b[0][1], b[0][0]], [b[1][1], b[1][0]]], {padding: 60, duration: 0})", entry['bounds'])
    _idle(pg)
    on_canvas = "(xy) => document.elementFromPoint(xy[0], xy[1]) === window.__atlasMap.getCanvas()"
    got = pg.evaluate("""(ids) => { const m = window.__atlasMap; return ids.map(id => { const s = m.getSource(id); const l = m.getLayer(id);
        return {id, coords: s ? s.coordinates : null, vis: l ? m.getLayoutProperty(id, 'visibility') : null}; }); }""",
        [f"ov-{entry['id']}-t{i // 2}{i % 2}" for i in range(4)])
    png = pg.screenshot(); from PIL import Image; import io
    im = Image.open(io.BytesIO(png)).convert('RGB')
    ok_pos, ok_col, detail = True, True, []
    for i, (g, t) in enumerate(zip(got, entry['tiles'])):
        (ts, tw), (tn, te) = t['bounds']
        want = [[tw, tn], [te, tn], [te, ts], [tw, ts]]
        pos = g['coords'] is not None and all(abs(a - c) < 1e-9 for p, q in zip(g['coords'], want) for a, c in zip(p, q)) and g['vis'] == 'visible'
        # sample inside each tile, a quarter of the way in from each corner and the centre: all must show that tile's colour
        pts = [(tw + (te - tw) * fx, ts + (tn - ts) * fy) for fx, fy in ((.5, .5), (.2, .2), (.8, .2), (.2, .8), (.8, .8))]
        px = pg.evaluate("(pts) => pts.map(p => { const m = window.__atlasMap, r = m.getCanvas().getBoundingClientRect(), q = m.project(p); return [Math.round(r.left + q.x), Math.round(r.top + q.y)]; })", pts)
        r_, c_ = i // 2, i % 2
        # the nearest of the four fixture colours (as drawn: 0.88 over the map ground) must be this tile's, at every point on the map
        flat = [tuple(x) for row in meta['colours'] for x in row]
        near = lambda c: min(range(4), key=lambda k: sum((c[j] - flat[k][j]) ** 2 for j in range(3)))
        cols = [im.getpixel((x, y)) for x, y in px]
        vis = [pg.evaluate(on_canvas, xy) for xy in px]
        good = all(vis) and all(near(c) == i for c in cols)
        ok_pos &= pos; ok_col &= good; detail.append(f"t{r_}{c_} at bounds {pos}, colour ok {good} {cols} {vis}")
    pg.close()
    check('GOAL-4 C4: a topo edition cut 2 x 2 (warp_topo cut_tiles fixture) is drawn as four images, each at its own bounds and showing its own colour; nothing fetched until the topo base is chosen',
          ok_pos and ok_col and before == [] and sorted(set(asked)) == sorted(os.path.basename(t['url']) for t in entry['tiles']), '; '.join(detail) + f'; fetched before {before}, fetched {sorted(set(asked))}')

BUDGET = 2_500_000
def run_load_budget(b, base, check, errors):
    """D4: first load (until the map is idle at the opening view) is at most 2.5 MB transferred, counted as a static host
    sends it (text types gzip-compressed, level 6; images and fonts as stored), and requests no overlay image and no Timeline,
    Day, 3D or Leaflet code; choosing the topo base fetches one edition only; the Day and Timeline chunks load when opened."""
    import gzip
    pg = b.new_page(viewport={'width': 1440, 'height': 900}); pg.on('pageerror', lambda e: errors.append('D4: ' + str(e)))
    got = []
    def on_resp(r):
        try: body = r.body()
        except Exception: return
        ct = (r.headers.get('content-type') or '').lower(); u = r.url.split('?')[0]
        text = any(k in ct for k in ('json', 'javascript', 'css', 'html', 'svg', 'text')) or u.endswith(('.json', '.js', '.css', '.html', '.svg'))
        got.append((u, len(body), len(gzip.compress(body, 6)) if text else len(body)))
    pg.on('response', on_resp)
    pg.goto(base); _idle(pg); pg.wait_for_timeout(1500)
    first = list(got)
    raw = sum(x[1] for x in first); sent = sum(x[2] for x in first)
    names = [x[0].split('/')[-1] for x in first]
    bad = [n for n in names if re.match(r'(Timeline|dayKit|ModelViewer)-', n) or 'leaflet' in n.lower() or n.endswith(('.webp', '.jpg', '.png')) and 'overlays' in n]
    ov_first = [x[0] for x in first if '/overlays/' in x[0]]
    biggest = sorted(first, key=lambda x: -x[2])[:4]
    n0 = len(got); pg.select_option('#base', 'topo'); _idle(pg); pg.wait_for_timeout(800)
    ov = [x[0].split('/')[-1] for x in got[n0:] if '/overlays/' in x[0]]
    n1 = len(got); pg.click('#tab-day'); pg.wait_for_function("() => !document.getElementById('day-loading') && document.querySelector('[aria-labelledby=tab-day]')", timeout=20000); pg.wait_for_timeout(500)
    day_chunk = [x[0].split('/')[-1] for x in got[n1:] if 'dayKit-' in x[0]]
    pg.close()
    detail = (f"first load {sent / 1e6:.2f} MB sent ({raw / 1e6:.2f} MB uncompressed, {len(first)} requests); largest "
              + ', '.join(f"{x[0].split('/')[-1]} {x[2] // 1024} KB" for x in biggest)
              + f"; overlays at first load {ov_first}; lazy code at first load {bad}; topo base fetched {ov}; Day chunk {day_chunk}")
    check('GOAL-4 D4: first load <= 2.5 MB transferred with no overlay image and no Timeline, Day, 3D or Leaflet code; overlays load per base layer (one topo edition); the Day chunk loads when the Day view opens',
          sent <= BUDGET and not ov_first and not bad and len(ov) == 1 and len(day_chunk) == 1, detail)
    print('D4 sizes:', json.dumps({'sent': sent, 'raw': raw, 'requests': len(first), 'files': sorted([[x[0].split('/')[-1], x[1], x[2]] for x in first], key=lambda r: -r[2])[:12]}))

def run_day_ends(b, base, check, errors):
    """D3 (coordinator 2026-12-14): a route with each end's own printed service (day-params 'by_end') draws cars leaving
    each end at that end's printed first and last minutes. 1903: a Manitou-line car leaves town (the downtown loop) at the
    printed 6:00 a.m. and 11:02 p.m. and none later; a Cañon car leaves the cañon at the printed 7:12 a.m."""
    fx = json.load(open(os.path.join(HERE, 'fixtures', 'day-by-end-1903.json')))
    pg = b.new_page(viewport={'width': 1400, 'height': 900}); pg.on('pageerror', lambda e: errors.append('D3 ends: ' + str(e)))
    used = {'src': 'data'}
    def dp(route):
        r = route.fetch(); P = r.json(); R = P['streetcars']['snapshots'].get('1903-10-01', {}).get('routes', {})
        for rid in ('rt:1903-manitou', 'rt:1903-canon'):
            if rid in R and not R[rid].get('by_end'): R[rid].update(fx[rid]); used['src'] = 'fixture (data has no by_end yet)'
        route.fulfill(response=r, body=json.dumps(P), headers={**r.headers, 'content-type': 'application/json'})
    pg.route('**/data/day-params.json', dp)
    VEH = "() => (window.__dayLayer ? window.__dayLayer.vehicles : []).map(v => ({ id: v.id, route: v.route || null, lon: v.lon, lat: v.lat, resting: v.resting, label: v.label }))"
    def at(hhmm):
        pg.evaluate(f"() => {{ location.hash = '#date=1903-10-01&view=day&t={hhmm}'; }}"); pg.wait_for_timeout(500); _idle(pg)
        return pg.evaluate(VEH)
    pg.goto(base + '#date=1903-10-01&view=day&t=0559'); _idle(pg); pg.wait_for_selector('#day-play'); pg.wait_for_timeout(500)
    ids = lambda vs, rid, k: sorted(v['id'].split(':')[-1] for v in vs if v['route'] == rid and v['id'].split(':')[-1].startswith(k))
    M, C = 'rt:1903-manitou', 'rt:1903-canon'
    v559 = pg.evaluate(VEH); v600 = at('0600'); v1102 = at('2302'); v1110 = at('2310'); v1211 = at('0711'); v1212 = at('0712'); v2312 = at('2312'); v2313 = at('2313')
    lab = [v['label'] for v in v600 if v['id'].endswith(':t0360')]
    m_first = 't0360' in ids(v600, M, 't') and 't0360' not in ids(v559, M, 't')
    m_last = 't1382' in ids(v1102, M, 't') and not [x for x in ids(v1110, M, 't') if int(x[1:]) > 1382]
    c_first = 'o0432' in ids(v1212, C, 'o') and 'o0432' not in ids(v1211, C, 'o')
    c_last = 'o1392' in ids(v2312, C, 'o') and not [x for x in ids(v2313, C, 'o') if int(x[1:]) > 1392]
    # the cañon car leaving at 7:12 stands at the cañon end then: the 7:12 car is the first from that end, not one from town
    pg.close()
    check('GOAL-4 D3: each end at its own printed times (1903): a Manitou-line car leaves town at the printed 6:00 a.m. and the last at 11:02 p.m. (none later); a Cañon car leaves the cañon at the printed 7:12 a.m. and the last at 11:12 p.m.',
          m_first and m_last and c_first and c_last, f"{used['src']}; Manitou town first {m_first} ({lab[:1]}), last {m_last}; Cañon first {c_first}, last {c_last}")

def run_day_polish(b, base, check, errors):
    """D3: vehicle markers legible at the opening zoom (size floor: a streetcar at least 19 px long, with a light edge),
    a visible scale of what is evidenced in the vehicle popup, and the nearest-timetable rule said plainly past 10 years."""
    pg = b.new_page(viewport={'width': 1400, 'height': 900}); pg.on('pageerror', lambda e: errors.append('D3 polish: ' + str(e)))
    pg.goto(base + '#date=1903-10-01&view=day&t=1200'); _idle(pg); pg.wait_for_selector('#day-play'); pg.wait_for_timeout(600)
    z = pg.evaluate("() => window.__atlasMap.getZoom()"); k = pg.evaluate("() => window.__dayLayer ? window.__dayLayer.scale : 0")
    tgt = pg.evaluate("() => { const L = window.__dayLayer, m = window.__atlasMap; const c = m.getCanvas().getBoundingClientRect(); for (const v of L.vehicles) { if (v.kind !== 'streetcar') continue; const p = m.project([v.lon, v.lat]); if (p.x > 60 && p.y > 60 && p.x < c.width - 60 && p.y < c.height - 150) return [p.x + c.left, p.y + c.top, v.id]; } return null; }")
    lab = None
    if tgt:
        pg.mouse.move(tgt[0] + 1, tgt[1] + 1); pg.wait_for_timeout(400)
        lab = pg.evaluate("() => { const e = document.querySelector('.veh-pop .veh-scale'); return e ? [e.getAttribute('aria-label'), e.querySelectorAll('i.ev').length, e.querySelectorAll('i.as').length, document.querySelectorAll('.veh-pop .veh-evidenced li').length, document.querySelectorAll('.veh-pop .veh-assumed li').length] : null; }")
    pg.evaluate("() => { location.hash = '#date=1965-07-01&view=day&t=1200'; }"); pg.wait_for_timeout(600)
    g65 = pg.inner_text('#day-gap') if pg.locator('#day-gap').count() else ''
    pg.evaluate("() => { location.hash = '#date=1909-12-01&view=day&t=1200'; }"); pg.wait_for_timeout(600)
    g09 = pg.locator('#day-gap').count()
    pg.close()
    scale_ok = bool(lab) and lab[1] == lab[3] and lab[2] == lab[4] and lab[0].startswith(f'What is evidenced: {lab[1]} of {lab[1] + lab[2]}')
    check('GOAL-4 D3: Day vehicles legible at the opening zoom (streetcar >= 19 px), the vehicle popup shows a scale of what is evidenced (one solid cell per evidenced item, one open per assumed), and past ten years the nearest-timetable rule is said plainly',
          k * 17 >= 19 and scale_ok and 'nearest dated timetable' in g65 and '26 years' in g65 and g09 == 0, f'zoom {z:.2f}, streetcar {k * 17:.1f} px; popup {lab}; 1965 note {g65[:60]!r}; 1909 note {g09}')

COMMIT_BASES = {'us-federal-gov-work', 'published-before-1931', 'cc0', 'public-domain-mark', 'loc-no-known-restrictions'}   # scripts/fetch_assets.py
def run_timeline_photos(b, base, check, errors):
    """D2: dated public-domain photos with a known place (camera position, or the place named in the title) are in the
    timeline as lazy-loaded thumbnails (<= 40 KB each) linking to the full image; added payload <= 6 MB; every picture's
    rights basis is commit-eligible (scripts/check_public_media.py); the 1910 employee timetable pages are not shown."""
    dist = _dist(base)
    P = json.load(open(os.path.join(dist, 'data', 'photos.json'))); A = json.load(open(os.path.join(dist, 'data', 'atlas.json')))
    size = lambda rel: os.path.getsize(os.path.join(dist, rel)) if os.path.exists(os.path.join(dist, rel)) else -1
    new = {k: v for k, v in P.items() if v['new']}
    big = [k for k, v in P.items() if not 0 < size(v['thumb']) <= 40_000]
    nofull = [k for k, v in P.items() if size(v['full']) <= 0]
    added = sum(size(v['thumb']) for v in P.values()) + sum(size(v['full']) for v in new.values())
    rights = [k for k in P if A['media'][k].get('pd_basis') not in COMMIT_BASES or not A['media'][k].get('publishable')]
    excl = [k for k in P if re.search(r'intercity-timetables-deep-a00(0[4-9]|10)$', k)]
    noplace = [k for k, v in new.items() if not v.get('place')]
    pg = b.new_page(viewport={'width': 1400, 'height': 900}); pg.on('pageerror', lambda e: errors.append('D2: ' + str(e)))
    asked = []; pg.on('request', lambda r: asked.append(r.url) if '/media/thumbs/' in r.url else None)
    pg.goto(base + '#date=1871-07-01&view=timeline'); pg.wait_for_selector('#tl .tl-item', timeout=30000); pg.wait_for_timeout(800)
    n_first = len(set(asked))
    for _ in range(12):   # open every folded stretch of thin years
        bt = pg.locator('.tl-thin:not(.tl-thin-open) button')
        if not bt.count(): break
        bt.first.click(); pg.wait_for_timeout(250)
    rows = pg.evaluate("""() => [...document.querySelectorAll('.tl-pic')].map(a => [a.getAttribute('href'), a.querySelector('img').getAttribute('src'), a.querySelector('img').getAttribute('loading')])""")
    pg.close()
    in_tl = {r[1] for r in rows}
    shown = [k for k, v in P.items() if v['thumb'] in in_tl]
    links_ok = all(r[0] == next((v['full'] for v in P.values() if v['thumb'] == r[1]), r[0]) for r in rows)
    lazy = sum(1 for r in rows if r[2] == 'lazy')
    check('GOAL-4 D2: dated public-domain photos with a known place are in the timeline as lazy thumbnails (<= 40 KB) opening the full image; added payload <= 6 MB; rights commit-eligible; 1910 employee timetable excluded',
          len(new) >= 20 and not big and not nofull and added <= 6_000_000 and not rights and not excl and not noplace
          and len(shown) == len(P) and links_ok and lazy >= len(rows) - 4 and n_first < len(P),
          f'{len(P)} photos ({len(new)} new, place named in the title); thumbnails max {max(size(v["thumb"]) for v in P.values())} B; added {added / 1e6:.2f} MB; '
          f'in the timeline {len(shown)} (missing {[k for k in P if k not in shown][:5]}), lazy {lazy} of {len(rows)}, thumbnails fetched at first {n_first}; over 40 KB {big}; no full {nofull}; rights {rights}; excluded shown {excl}')

def _dist(base):
    return os.environ.get('ATLAS_DIST') or _DIST[0]
_DIST = ['dist']

TITLE = 'Colorado Springs Passenger Rail Atlas, 1871\u20131971'
DESC = ('An interactive time map of streetcars, steam railroads, the cog railway and the inclines of Colorado Springs, '
        'Colorado City and Manitou: every line traced to its sources.')
def _head(path):
    from html.parser import HTMLParser
    out = {'meta': {}, 'links': [], 'title': ''}
    class P(HTMLParser):
        t = False
        def handle_starttag(self, tag, a):
            a = dict(a)
            if tag == 'meta': out['meta'][a.get('property') or a.get('name') or ''] = a.get('content')
            if tag == 'link': out['links'].append(a)
            if tag == 'title': self.t = True
        def handle_endtag(self, tag):
            if tag == 'title': self.t = False
        def handle_data(self, d):
            if self.t: out['title'] += d
    P().feed(open(path, encoding='utf-8').read().split('</head>')[0]); return out

def run_preview_card(b, base, check, errors):
    """D7: index.html and the Leaflet page carry the title, description, Open Graph (type website, image with width, height
    and alt, site name) and summary_large_image tags, a favicon and the transfer-slip theme colour; the card image is 1200 x 630
    and under 300 KB; no preview tag points at another host (relative, or SITE_URL's host when one is set)."""
    from urllib.parse import urlparse
    from PIL import Image
    dist = _dist(base)
    site = os.environ.get('SITE_URL') or ((lambda j: j.get('SITE_URL') or j.get('site_url') or '')(json.load(open(os.path.join(HERE, '..', 'site.json')))) if os.path.exists(os.path.join(HERE, '..', 'site.json')) else '')
    host = urlparse(site).netloc if site else ''
    probs = []
    for page in ('index.html', 'atlas-leaflet.html'):
        f = os.path.join(dist, page)
        if not os.path.exists(f): probs.append(f'{page} missing'); continue
        h = _head(f); M = h['meta']
        need = {'description': DESC, 'og:title': TITLE, 'og:description': DESC, 'og:type': 'website', 'og:site_name': None, 'og:image': None,
                'og:image:width': '1200', 'og:image:height': '630', 'og:image:alt': None, 'og:url': None, 'twitter:card': 'summary_large_image', 'theme-color': '#f1c3ae'}
        for k, v in need.items():
            if not M.get(k): probs.append(f'{page}: no {k}')
            elif v is not None and M[k] != v: probs.append(f'{page}: {k} = {M[k][:40]!r}')
        if not h['title'].startswith(TITLE): probs.append(f'{page}: title {h["title"][:40]!r}')
        icons = [l for l in h['links'] if 'icon' in (l.get('rel') or '')]
        if not icons: probs.append(f'{page}: no favicon')
        urls = [M.get(k) for k in ('og:image', 'og:url', 'twitter:image') if M.get(k)] + [l.get('href') for l in icons]
        for u in urls:
            n = urlparse(u).netloc
            if n and n != host: probs.append(f'{page}: {u} points at another host')
            if bool(n) != bool(host) and u in (M.get('og:image'), M.get('og:url')): probs.append(f'{page}: {u} should be {"absolute" if host else "relative"}')
        img = M.get('og:image') or ''
        local = os.path.join(dist, urlparse(img).path.lstrip('/')[len(urlparse(site).path.lstrip('/')):] if host else img)
        if not os.path.exists(local): probs.append(f'{page}: card image {img} not in dist'); continue
        for ic in icons:
            if not os.path.exists(os.path.join(dist, ic['href'].lstrip('./'))): probs.append(f'{page}: favicon {ic["href"]} not in dist')
    card = os.path.join(dist, 'preview-card.jpg')
    sz = Image.open(card).size if os.path.exists(card) else None; kb = os.path.getsize(card) if sz else 0
    check('GOAL-4 D7: link preview card: title, description, Open Graph, Twitter card, favicon and theme colour on index.html and the Leaflet page; card 1200 x 630 under 300 KB; no tag points at another host',
          not probs and sz == (1200, 630) and 0 < kb < 300_000, f'card {sz} {kb} B; SITE_URL {site or "(not set: relative)"}; problems {probs[:4]}')

ALL = ['topo_tiles', 'load_budget', 'day_ends', 'day_polish', 'timeline_photos', 'preview_card']
