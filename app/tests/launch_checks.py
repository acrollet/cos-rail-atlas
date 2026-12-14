#!/usr/bin/env python3
"""GOAL-5 A4 and A5: launch checks on a built site (dist).
A4 open data: the files in data/open parse (GeoJSON FeatureCollections, CSV with the documented headers), every id they
name resolves, lines.geojson carries the research geometry (not the rounded drawing), the README states the licence and
describes every file, and the whole is under 5 MB; the About dialog and the timeline's footer link every file; "Cite this"
on a segment, a place and an event gives a plain-text citation with the deep link and the access date.
A5 site basics: 404.html (links home, transfer-slip colours), robots.txt allowing all, sitemap.xml (home, timeline,
about on SITE_URL), the canonical link, no claude:search meta in any page; and, Lighthouse-style, in the browser: a
document title per view, landmark roles (one banner, one main, the panel as complementary), alt text on every image.
Usage: python3 tests/launch_checks.py [dist]   (ATLAS_BROWSER=webkit runs the browser part in WebKit)"""
import csv, functools, glob, http.server, io, json, os, re, socketserver, sys, threading, xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist'))
results = []
def check(n, ok, d=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + (f' ({d})' if d else ''))

def site_url():
    u = os.environ.get('SITE_URL', '')
    if not u and os.path.exists(os.path.join(HERE, '..', 'site.json')):
        u = json.load(open(os.path.join(HERE, '..', 'site.json'))).get('SITE_URL', '')
    u = u.strip()
    return (u if u.endswith('/') else u + '/') if u else ''
SITE = site_url()

# ---------- A4: open data files ----------
OPEN = os.path.join(DIST, 'data', 'open')
FILES = ['lines.geojson', 'places.geojson', 'events.csv', 'routes.csv', 'sources.csv', 'README.txt']
have = [f for f in FILES if os.path.isfile(os.path.join(OPEN, f))]
total = sum(os.path.getsize(p) for p in glob.glob(os.path.join(OPEN, '*')))
check('A4 open data: all six files built, under 5 MB in all', have == FILES and 0 < total < 5e6, f'{len(have)} files, {total / 1e6:.2f} MB')
def gj(f):
    try: d = json.load(open(os.path.join(OPEN, f), encoding='utf-8'))
    except Exception as e: return None, str(e)
    return d, ''
def rows(f):
    try: return list(csv.DictReader(open(os.path.join(OPEN, f), encoding='utf-8', newline='')))
    except Exception: return None
def header(f):
    try: return next(csv.reader(open(os.path.join(OPEN, f), encoding='utf-8', newline='')))
    except Exception: return None
L, e1 = gj('lines.geojson'); P, e2 = gj('places.geojson')
def fc_ok(d, kinds):
    if not d or d.get('type') != 'FeatureCollection' or not d.get('features'): return False
    for f in d['features']:
        g = f.get('geometry')
        if f.get('type') != 'Feature' or not f.get('properties', {}).get('id'): return False
        if g is None: continue
        if g.get('type') not in kinds: return False
        cs = g['coordinates'] if g['type'] != 'Point' else [g['coordinates']]
        if not cs or not all(len(c) >= 2 and -180 <= c[0] <= 180 and -90 <= c[1] <= 90 for c in cs): return False
    return True
check('A4 open data: lines.geojson and places.geojson parse as GeoJSON with an id on every feature',
      fc_ok(L, ('LineString', 'MultiLineString')) and fc_ok(P, ('Point',)), f'{len((L or {}).get("features", []))} lines, {len((P or {}).get("features", []))} places {e1}{e2}')
WANT = {'events.csv': ['id', 'date', 'date_earliest', 'date_latest', 'date_precision', 'headline', 'segments', 'places', 'confidence', 'checked', 'source', 'cite', 'source_url'],
        'routes.csv': ['id', 'name', 'snapshot', 'segments', 'source', 'source_url'],
        'sources.csv': ['id', 'title', 'url', 'holder', 'rights']}
miss = {f: [c for c in cols if c not in (header(f) or [])] for f, cols in WANT.items()}
check('A4 open data: CSV headers carry ids, dates as stored, confidence, check status and citations',
      not any(miss.values()), '; '.join(f'{f} lacks {m}' for f, m in miss.items() if m) or ', '.join(f'{f} {len(header(f) or [])} columns' for f in WANT))
LP = [f['properties'] for f in (L or {}).get('features', [])]
need = ['valid_from', 'valid_from_earliest', 'valid_from_latest', 'valid_to', 'confidence', 'check_status', 'linked_events_checked', 'sources']
check('A4 open data: lines and places carry dates as stored, confidence, check status and sources',
      LP and all(all(k in p for k in need) for p in LP) and all(all(k in f['properties'] for k in ('valid_from', 'linked_events_checked', 'sources')) for f in (P or {}).get('features', [])))
E, R, S = rows('events.csv') or [], rows('routes.csv') or [], rows('sources.csv') or []
ids = {'seg': {p['id'] for p in LP}, 'place': {f['properties']['id'] for f in (P or {}).get('features', [])},
       'evt': {r['id'] for r in E}, 'src': {r['id'] for r in S}, 'rt': {r['id'] for r in R}}
split = lambda s: [x for x in (s or '').split(';') if x]
bad = []
for p in LP + [f['properties'] for f in (P or {}).get('features', [])]:
    bad += [f"{p['id']} -> {x}" for x in split(p.get('linked_events')) if x not in ids['evt']]
for r in E:
    bad += [f"{r['id']} -> {x}" for x in split(r['segments']) if x not in ids['seg']]
    bad += [f"{r['id']} -> {x}" for x in split(r['places']) if x not in ids['place']]
    if r['source'] and r['source'] not in ids['src']: bad.append(f"{r['id']} -> {r['source']}")
    if len(split(r.get('segment_roles'))) != len(split(r['segments'])): bad.append(f"{r['id']}: segment_roles do not match segments")
for r in R: bad += [f"{r['id']} -> {x}" for x in split(r['segments']) if x not in ids['seg']]
ndates = sum(1 for r in E if r['date'].startswith(('by ', 'c.')) or '/' in r['date']) + sum(1 for p in LP if p['valid_from'].startswith('by ') or '/' in p['valid_from'])
check('A4 open data: every id named resolves; dates kept as stored ("by", "c.", ranges)', E and R and S and not bad and ndates > 0,
      f'{len(E)} events, {len(R)} routes, {len(S)} sources; {ndates} "by"/"c."/range dates; ' + '; '.join(bad[:4]))
A = json.load(open(os.path.join(DIST, 'data', 'atlas.json'), encoding='utf-8'))
geo = {f['properties']['id']: f['geometry'] for f in (L or {}).get('features', [])}
rounded = {k: s for k, s in A['segments'].items() if s.get('geometry_research')}
same = [k for k, s in rounded.items() if geo.get(k) == s['geometry_research']]
check('A4 open data: lines.geojson is the research geometry, not the rounded drawing',
      rounded and len(same) == len(rounded) and all(geo.get(k) != s['geometry'] for k, s in rounded.items()), f'{len(same)} of {len(rounded)} rounded segments')
rd = open(os.path.join(OPEN, 'README.txt'), encoding='utf-8').read() if 'README.txt' in have else ''
check('A4 open data: README describes every file and the licence (CC0; quotations excluded)',
      all(f in rd for f in FILES[:5]) and 'CC0' in rd and 'Quotations' in rd and 'NOT covered' in rd)

# ---------- A5: static site basics ----------
idx = open(os.path.join(DIST, 'index.html'), encoding='utf-8').read()
canon = re.findall(r'<link rel="canonical" href="([^"]+)">', idx)
check('A5 canonical link: one, to SITE_URL', (canon == [SITE]) if SITE else canon == [], f'{canon} / SITE_URL {SITE or "(unset)"}')
stale = [os.path.relpath(p, DIST) for p in glob.glob(os.path.join(DIST, '**', '*.html'), recursive=True) if 'claude:search' in open(p, encoding='utf-8', errors='replace').read()]
check('A5 no page carries the stale claude:search meta', not stale, ', '.join(stale))
rb = open(os.path.join(DIST, 'robots.txt')).read() if os.path.exists(os.path.join(DIST, 'robots.txt')) else ''
rl = [l.strip() for l in rb.splitlines()]
check('A5 robots.txt allows all and names the sitemap', 'User-agent: *' in rl and 'Allow: /' in rl and not any(l.startswith('Disallow:') and l != 'Disallow:' for l in rl)
      and (not SITE or f'Sitemap: {SITE}sitemap.xml' in rl), ' | '.join(rl))
try:
    sm = ET.parse(os.path.join(DIST, 'sitemap.xml')).getroot()
    locs = [e.text for e in sm.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
except Exception as e:
    locs = [f'error: {e}']
check('A5 sitemap.xml: home, timeline and about on SITE_URL', SITE and locs == [SITE, SITE + '#view=timeline', SITE + '#about'], ', '.join(locs))
nf = open(os.path.join(DIST, '404.html'), encoding='utf-8').read() if os.path.exists(os.path.join(DIST, '404.html')) else ''
home = SITE or '/'
check('A5 404 page: a real page in the transfer-slip look that links home', '<title>Page not found' in nf and f'href="{home}"' in nf
      and '#f1c3ae' in nf and '<main>' in nf and 'lang="en"' in nf)

# ---------- browser: titles, landmarks, alt text, downloads, Cite this ----------
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=DIST)); threading.Thread(target=srv.serve_forever, daemon=True).start()
port = srv.server_address[1]; base = f'http://127.0.0.1:{port}/index.html'
READY = "() => window.__atlasMap && window.__atlasMap.loaded() && document.querySelector('#side h2')"
LAND = """() => { const vis = e => !e.closest('[aria-hidden=true]') && e.getClientRects().length > 0;
  const q = s => [...document.querySelectorAll(s)].filter(vis);
  return { main: q('main,[role=main]').length, banner: q('header,[role=banner]').filter(e => !e.closest('article,aside,main,section,[role=main],[role=dialog]')).length,
           comp: q('aside,[role=complementary]').filter(e => !e.getAttribute('role') || e.getAttribute('role') === 'complementary').length }; }"""
ALT = """() => [...document.querySelectorAll('img')].filter(i => { if (!i.hasAttribute('alt')) return true;
  if (i.getAttribute('alt').trim()) return false;
  return !(i.closest('[aria-hidden=true],[role=presentation]') || i.closest('a[aria-label],button[aria-label]')); }).map(i => i.getAttribute('src'))"""
with sync_playwright() as p:
    wk = os.environ.get('ATLAS_BROWSER') == 'webkit'
    b = p.webkit.launch() if wk else p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    ctx = b.new_context(viewport={'width': 1400, 'height': 900}, reduced_motion='reduce')
    errors = []
    def fresh(h, sel_ready=None):
        # a fresh page for each view (no reload: WebKit aborts a page's pending data loads on reload)
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(base + h); pg.wait_for_function(READY, timeout=60000)
        if sel_ready: pg.wait_for_selector(sel_ready, timeout=30000)
        return pg
    VIEWS = [('map', '#date=1907-07-01&view=map', None, 'Map, Jul 1907'),
             ('segment', '#date=1907-07-01&view=map&sel=seg:west-1', '#sel-h', 'Jul 1907'),
             ('place', '#date=1910-07-01&view=map&sel=place:csrt-car-house-1890', '#sel-h', 'Jul 1910'),
             ('data', '#date=1920-07-01&view=data', '.chart', 'Data and charts, 1920'),
             ('routes', '#date=1925-06-01&view=routes', '#side [role=tablist]', 'Routes as operated'),
             ('ride', '#date=1925-06-01&view=ride&sel=rt:1925-4&step=1', '.ride-card', 'Ride the line'),
             ('field', '#date=1907-07-01&view=field', '#field-gps', 'What ran here'),
             ('day', '#date=1909-12-01&view=day&t=1157', '#day-play', 'A day at the depot')]
    titles, lands, alts = {}, {}, {}
    for name, h, sr, want in VIEWS:
        pg = fresh(h, sr); pg.wait_for_function(f"() => document.title.includes({json.dumps(want)})", timeout=15000)
        titles[name] = pg.title(); lands[name] = pg.evaluate(LAND); alts[name] = pg.evaluate(ALT)
        if name == 'segment':
            seg_side = pg
        else:
            pg.close()
    tl = ctx.new_page(); tl.on('pageerror', lambda e: errors.append(str(e)))
    tl.goto(base + '#date=1903-07-01&view=timeline'); tl.wait_for_selector('#tl .tl-item', timeout=60000)
    tl.wait_for_function("() => document.title.startsWith('Timeline')", timeout=15000)
    titles['timeline'] = tl.title(); lands['timeline'] = tl.evaluate(LAND); alts['timeline'] = tl.evaluate(ALT)
    T = list(titles.values())
    check('A5 a document title per view, naming the view (and the date or selection) and the atlas',
          len(set(T)) == len(T) and all(t.endswith('· Colorado Springs Passenger Rail Atlas') for t in T)
          and all(w in titles[n] for n, _, _, w in VIEWS) and 'Colorado City' in titles['segment'], ' | '.join(f'{k}: {v}' for k, v in titles.items()))
    badl = {k: v for k, v in lands.items() if v['main'] != 1 or v['banner'] != 1 or (k != 'timeline' and v['comp'] < 1)}
    check('A5 landmarks: one banner and one main in every view; the panel is complementary', not badl, json.dumps(badl or lands['map']))
    noalt = {k: v for k, v in alts.items() if v}
    check('A5 every image has alt text (or is marked decorative inside a labelled link)', not noalt, json.dumps(noalt)[:300])
    # downloads: the timeline's footer and the About dialog list every file, and each link is served
    foot = tl.eval_on_selector_all('#tl footer.tl-foot a[download]', 'as => as.map(a => a.getAttribute("href"))')
    tl.click('#tl footer.tl-foot button.lnk'); tl.wait_for_selector('.about', timeout=10000)
    about = tl.eval_on_selector_all('.about .open-data a[download]', 'as => as.map(a => a.getAttribute("href"))')
    served = [tl.evaluate(f"() => fetch({json.dumps(h)}).then(r => r.ok ? r.text().then(t => t.length) : -r.status)") for h in foot]
    want_links = [f'data/open/{f}' for f in FILES]
    check('A4 downloads: the timeline footer and the About dialog link every file, each served', foot == want_links and about == want_links and all(s > 0 for s in served),
          f'footer {len(foot)}, About {len(about)}, sizes {served}')
    tl.close()
    # Cite this: segment, place, event
    def cite(pg, scope):
        box = pg.locator(scope).filter(has=pg.locator('.cite-b')).first
        box.locator('.cite-b').click(); box.locator('.cite-t').wait_for(timeout=5000)
        return box.locator('.cite-t').inner_text()
    import datetime
    today = datetime.date.today(); acc = f'(accessed {today.day} {today.strftime("%B")} {today.year})'
    cs = cite(seg_side, '#side .sel-corr')
    ce = cite(seg_side, '#side .ev .ev-corr') if seg_side.locator('#side .ev .cite-b').count() else ''
    seg_side.close()
    pl = fresh('#date=1910-07-01&view=map&sel=place:csrt-car-house-1890', '#sel-h'); cp = cite(pl, '#side .sel-corr'); pl.close()
    link = (SITE or f'http://127.0.0.1:{port}/index.html')
    ok = (cs.startswith('"Colorado City') and 'Record seg:west-1.' in cs and f'{link}#date=1907-07-01&view=map&sel=seg:west-1' in cs and acc in cs
          and 'Record place:csrt-car-house-1890.' in cp and 'sel=place:csrt-car-house-1890' in cp and acc in cp
          and 'Record evt:' in ce and 'view=timeline' in ce and acc in ce and 'Colorado Springs Passenger Rail Atlas, 1871–1971.' in cs)
    check('A4 "Cite this" on a segment, a place and an event: plain text with the deep link and the access date', ok, f'{cs[:150]} || {ce[:80]} || {cp[:60]}')
    # GOAL-5 C2: with the Sanborn base on, each shipped sheet's coverage outline is drawn and the credit gives the fit
    LY = json.load(open(os.path.join(DIST, 'data', 'layers.json')))['sanborn']
    sb = fresh('#date=1907-07-01&view=map&layer=sanborn')
    sb.wait_for_function("() => window.__atlasMap.getLayoutProperty('sanborn-outline', 'visibility') === 'visible' && window.__atlasMap.loaded()", timeout=30000)
    sb.wait_for_timeout(500)
    drawn = sb.evaluate("() => [...new Set(window.__atlasMap.queryRenderedFeatures({layers: ['sanborn-outline']}).map(f => f.properties.id))].sort()")
    sb.wait_for_function("() => (document.querySelector('.maplibregl-ctrl-attrib-inner') || {}).textContent?.includes('Sanborn 1907 sheets')", timeout=10000)
    cred = sb.evaluate("() => document.querySelector('.maplibregl-ctrl-attrib-inner').textContent")
    sb.select_option('#base', 'roads'); sb.wait_for_timeout(300)
    off = sb.evaluate("() => window.__atlasMap.getLayoutProperty('sanborn-outline', 'visibility')")
    sb.close()
    want_sheets = sorted(o['id'] for o in LY if o.get('outline'))
    rms = [o['rms_m'] for o in LY if o.get('rms_m') is not None]
    check('C2 Sanborn base: each shipped sheet outlined; the credit gives the sheets and their fit; outlines off on other bases',
          LY and drawn == want_sheets and len(rms) == len(LY) and 'placed to within about' in cred and f'{max(rms):.1f} m' in cred and off == 'none',
          f'{len(drawn)} of {len(LY)} outlined; "{cred[:110]}"')
    check('launch checks: no page errors', not errors, '; '.join(errors[:3]))
    b.close()
srv.shutdown()
print(f'{sum(results)}/{len(results)} launch checks passed')
sys.exit(0 if all(results) else 1)
