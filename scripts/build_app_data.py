#!/usr/bin/env python3
"""Copy the data the new app needs into app/public/ (generated; git-ignored).

  app/public/data/atlas.json   copy of atlas/dist/atlas.json (run build_atlas first)
  app/public/data/roads.json   simplified TIGER 2024 road centrelines, one feature per plat year (property y; none = undated)
  app/public/data/layers.json  topo editions and Sanborn sheets with their bounds and image paths
  app/public/data/day-params.json  the Day view's assumed and evidenced headways, speeds and stops (gis/day-params.json)
  app/public/overlays/...      the warped overlay images (from site/overlays/)
  app/public/media/public/...  public-domain media the app links to (clippings, located photos, models)

The app reads these through app/src/data/ only. Paths inside atlas.json (media/public/...) are kept,
so they resolve against the app's base URL."""
import json, os, glob, re, shutil, struct, base64
from shapely.geometry import shape
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
OUT = 'app/public'
for d in ('data', 'overlays', 'media'):
    os.makedirs(f'{OUT}/{d}', exist_ok=True)
A = json.load(open('atlas/dist/atlas.json'))
# owner request 2026-12-13 ("can we add radius to the sharp turns?"): the app draws the track with its corners rounded
# to a nominal radius (gis/fillet.py, gis/draw-params.json). A drawing step only: atlas/dist/atlas.json and the GIS files
# keep the research geometry; each changed segment carries it on as geometry_research (the app's length figures use it).
import sys as _sys0; _sys0.path.insert(0, 'gis')
from fillet import fillet_segments as _fillet, check as _fcheck
_DP = json.load(open('gis/draw-params.json'))
for _k in ('streetcar_curve_radius_basis', 'other_curve_radius_basis', 'disclosure'):
    if not str(_DP.get(_k, '')).strip(): raise SystemExit(f'gis/draw-params.json: {_k} is missing')
_drawn, _frep = _fillet(A['segments'], A['routes'], _DP)
_fbad = _fcheck(A['segments'], _drawn, _DP, _frep)
if _fbad: raise SystemExit('rounded track fails its checks: ' + '; '.join(_fbad[:5]))
_AD = json.loads(json.dumps(A))
for _k, _g in _drawn.items():
    _s = _AD['segments'][_k]
    if _g['coordinates'] != _s['geometry']['coordinates']:
        _s['geometry_research'] = _s['geometry']; _s['geometry'] = _g
json.dump(_AD, open(f'{OUT}/data/atlas.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump({'params': _DP, 'report': {k: v for k, v in _frep.items()}}, open(f'{OUT}/data/draw.json', 'w'), indent=0)
print(f"rounded corners: {_frep['interior']} within streetcar segments, {_frep['pair']} between two segments, {_frep['branch']} branch junctions, "
      f"{_frep['other']} on steam/cog/incline lines; {len(_frep['skipped'])} junctions left square; {len(_frep['snapped'])} ends joined")
def fix_schematic(S, places):
    """Third visual review (GOAL-4 D1, A5/A6), applied to the generated schematic on its way into the app:
    - two routes drawn on exactly the same points (the Santa Fe and the D&RGW south of town in 1939) are set apart by the
      snapshot's line_gap, as routes on one segment already are, so neither hides the other;
    - a stop named after a place already closed at the snapshot date (the pre-1917 Santa Fe "Union Depot" in 1939) takes
      the name of the place in service within the label distance (the 1917 Santa Fe depot), or loses its name; a
      depot-only stop that then repeats a name on the line is dropped."""
    import math as _m
    strip = lambda n: re.sub(r'\s*\([^)]*\)\s*$', '', n or '').strip()
    def life(p):
        a = (p.get('valid_from') or {}).get('from') or '0000'; b = (p.get('valid_to') or {}).get('to') or '9999'
        return a[:10], b[:10]
    def to_m(lon, lat):
        return (lon * 111320 * _m.cos(_m.radians(38.83)), lat * 110540)
    for d in S:
        snap = d['snapshot'][:10]; gap = float(d.get('params', {}).get('line_gap', 9))
        groups = {}
        for ln in d['lines']: groups.setdefault(json.dumps(ln['points']), []).append(ln)
        for pts, lns in groups.items():
            if len({x['route'] for x in lns}) < 2: continue
            P = json.loads(pts); n = len(lns)
            def nrm(a, b):
                dx, dy = b[0] - a[0], b[1] - a[1]; L = _m.hypot(dx, dy) or 1
                return (-dy / L, dx / L)
            for k, ln in enumerate(lns):
                off = (k - (n - 1) / 2) * gap; out = []
                for i in range(len(P)):
                    # a mitred offset: each leg moves along its own normal, so the legs stay parallel (octilinear)
                    ns_ = ([nrm(P[i - 1], P[i])] if i > 0 else []) + ([nrm(P[i], P[i + 1])] if i < len(P) - 1 else [])
                    mx, my = sum(q[0] for q in ns_), sum(q[1] for q in ns_); L = _m.hypot(mx, my) or 1
                    mx, my = mx / L, my / L; c = mx * ns_[0][0] + my * ns_[0][1] or 1
                    out.append([round(P[i][0] + mx * off / c, 1), round(P[i][1] + my * off / c, 1)])
                ln['points'] = out
        inserv = [p for p in places.values() if p.get('lat') not in (None, '') and life(p)[0] <= snap <= life(p)[1]]
        for st in d['stops']:
            if not st.get('label'): continue
            named = [p for p in places.values() if strip(p.get('name')) == st['label'] or p.get('name') == st['label']]
            # only a place already gone by the snapshot is renamed (a later first source does not mean it was not there)
            if not named or any(snap <= life(p)[1] for p in named): continue
            q = named[0]
            if q.get('lat') in (None, ''): st['label'] = None; continue
            qm = to_m(float(q['lon']), float(q['lat']))
            near = sorted((_m.dist(qm, to_m(float(p['lon']), float(p['lat']))), strip(p['name'])) for p in inserv)
            st['label'] = near[0][1] if near and near[0][0] < float(d.get('params', {}).get('label_m', 120)) else None
        seen = {}
        for st in d['stops']:
            if st.get('label') and not st.get('depot'): seen[st['label']] = st
        d['stops'] = [st for st in d['stops'] if not (st.get('depot') and st.get('label') in seen)]
    return S

if os.path.exists('atlas/dist/schematic.json'):  # GOAL-3 C2
    json.dump(fix_schematic(json.load(open('atlas/dist/schematic.json')), A['places']), open(f'{OUT}/data/schematic.json', 'w'))

# streets grouped by approximate first year (gis/street-years.json, from subdivision plat dates); y absent = undated
SY = json.load(open('gis/street-years.json'))['years'] if os.path.exists('gis/street-years.json') else {}
byyear = {}
for f in json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']:
    g = shape(f['geometry'])
    for i, part0 in enumerate(getattr(g, 'geoms', [g])):
        y = SY.get(f"{f['properties']['linearid']}:{i}")
        part = part0.simplify(0.00008)
        byyear.setdefault(y, []).append([[round(x, 5), round(v, 5)] for x, v in part.coords])
roads = [c for cs in byyear.values() for c in cs]
json.dump({'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'properties': ({'y': y} if y is not None else {}), 'geometry': {'type': 'MultiLineString', 'coordinates': cs}}
    for y, cs in sorted(byyear.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))]},
    open(f'{OUT}/data/roads.json', 'w'), separators=(',', ':'))

# street labels (GOAL-3 B5): one point per street name per ~500 m, with the names in use at other dates
# from atlas/entities/street-names.csv (the label shows the name in use at the slider date)
import csv as _csv, math as _math
SN = list(_csv.DictReader(open('atlas/entities/street-names.csv'))) if os.path.exists('atlas/entities/street-names.csv') else []
def _yr(v):
    return int(v) if v else None
labels, seen = [], set()
for f in json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']:
    nm = f['properties']['name']; g = shape(f['geometry'])
    for i, part in enumerate(getattr(g, 'geoms', [g])):
        if part.length < 0.0015 or f['properties'].get('mtfcc') in ('S1100', 'S1630'): continue
        for k in range(max(1, int(part.length / 0.006))):
            p = part.interpolate((k + 0.5) / max(1, int(part.length / 0.006)), normalized=True)
            cell = (nm, round(p.x / 0.005), round(p.y / 0.004))
            if cell in seen: continue
            seen.add(cell)
            q0 = part.interpolate(max(part.project(p) - 0.0003, 0)); q1 = part.interpolate(min(part.project(p) + 0.0003, part.length))
            ang = _math.degrees(_math.atan2(-(q1.y - q0.y), (q1.x - q0.x) * 0.78))
            if ang > 90: ang -= 180
            if ang < -90: ang += 180
            alt = [{'name': r['historic_name'], 'from': _yr(r['from']), 'to': _yr(r['to']), 'source': r['source'], 'url': r['page'] or None, 'note': r['note']}
                   for r in SN if nm in r['modern_name'].split('|')
                   and (not r['lon_min'] or p.x >= float(r['lon_min'])) and (not r['lon_max'] or p.x < float(r['lon_max']))]
            lab = {'n': nm, 'x': round(p.x, 5), 'y': round(p.y, 5), 'a': round(ang)}
            yy = SY.get(f"{f['properties']['linearid']}:{i}")
            if yy: lab['since'] = yy
            if alt: lab['alt'] = alt
            labels.append(lab)
json.dump(labels, open(f'{OUT}/data/labels.json', 'w'), separators=(',', ':'))

# open ends (visual review 2026-12-13): a steam line that stops short of the network for a stated reason (listed in
# gis/geometry-exceptions.csv) gets an end marker, so the map does not read as broken track; the reason shows on hover
import sys as _sys; _sys.path.insert(0, 'gis')
from geometry_lint import lint as _lint
_EXC = {}
for r in _csv.DictReader(open('gis/geometry-exceptions.csv')):
    if r['fault'] == 'loose-end': _EXC.setdefault('seg:' + r['segment_id'], []).append(r['reason'])
_ends = []
for msg in _lint(A['segments'], frozenset(), A['places']):
    m_ = re.match(r'(seg:[^:]+): loose-end: end at ([-0-9.]+),([-0-9.]+)', msg)
    if not m_ or m_[1] not in _EXC: continue
    sid, lon, lat = m_[1], float(m_[2]), float(m_[3])
    g = shape(A['segments'][sid]['geometry']); c = [p for part in getattr(g, 'geoms', [g]) for p in part.coords]
    far = max(c, key=lambda q: _math.dist(q, (lon, lat)))          # the line's other end, to name this end's side
    dx, dy = lon - far[0], lat - far[1]
    side = ('east' if dx > 0 else 'west') if abs(dx) * 0.78 > abs(dy) else ('north' if dy > 0 else 'south')
    rs = [x for x in _EXC[sid] if x.lower().startswith(side)] or [x for x in _EXC[sid] if not re.match(r'(east|west|north|south) end', x.lower())] or _EXC[sid]
    _ends.append({'seg': sid, 'lon': round(lon, 6), 'lat': round(lat, 6), 'reason': rs[0]})
# visual review 2 (A3): the lint counts any touching segment as a join, whatever its dates, so the Midland's west end
# (cm-2), which touches only its successor mt-1, was dropped. An end of a listed segment is also open when nothing in
# service at the same time (and no place) lies within 25 m of it; such an end is marked for that segment's life.
from pyproj import Transformer as _T
_to_m = _T.from_crs('EPSG:4326', 'EPSG:32613', always_xy=True).transform
from shapely.ops import transform as _tf
from shapely.geometry import Point as _Pt
def _life(s):
    a = (s.get('valid_from') or {}); b = (s.get('valid_to') or {})
    return (a.get('from') or a.get('to') or '1871-01-01', b.get('to') or b.get('from') or '9999-12-31')
_M = {k: _tf(_to_m, shape(s['geometry'])) for k, s in A['segments'].items() if s.get('geometry')}
_P = [_tf(_to_m, _Pt(p['lon'], p['lat'])) for p in A['places'].values() if p.get('lon') is not None]
_have = {(e['seg'], round(e['lon'], 4), round(e['lat'], 4)) for e in _ends}
for sid in sorted(_EXC):
    if sid not in _M: continue
    g = _M[sid]; L = _life(A['segments'][sid])
    for part in getattr(g, 'geoms', [g]):
        for c in (part.coords[0], part.coords[-1]):
            e = _Pt(c)
            lon, lat = _T.from_crs('EPSG:32613', 'EPSG:4326', always_xy=True).transform(*c)
            if (sid, round(lon, 4), round(lat, 4)) in _have: continue
            joined = False
            for k2, g2 in _M.items():
                if k2 == sid or g2.distance(e) > 25 or g2.hausdorff_distance(g) <= 25: continue
                L2 = _life(A['segments'][k2])
                if L2[0] <= L[1] and L[0] <= L2[1]: joined = True; break
            if joined or any(q.distance(e) <= 25 for q in _P): continue
            dist = lambda q: _math.dist(q, c)
            far = max(part.coords, key=dist)
            dx, dy = c[0] - far[0], c[1] - far[1]
            side = ('east' if dx > 0 else 'west') if abs(dx) > abs(dy) else ('north' if dy > 0 else 'south')
            rs = [x for x in _EXC[sid] if x.lower().startswith(side)]
            if not rs: continue          # only an end whose side the exception names
            _ends.append({'seg': sid, 'lon': round(lon, 6), 'lat': round(lat, 6), 'reason': rs[0]})
json.dump(_ends, open(f'{OUT}/data/ends.json', 'w'), indent=0)

def _tidy_cite(c):
    """as tidyCite in app/src/data/derive.ts: photo file numbers and catalogue ids are not for readers"""
    c = re.sub(r',?\s*IMG_\d+', '', c or '')
    c = re.sub(r'\(OCR,\s*', '(', c); c = re.sub(r'\s*\(OCR\)|,\s*OCR\b', '', c)
    c = re.sub(r'\s*\((?:[a-z]+-)+[a-z]?\d{4}\)', '', c)
    return c.strip()

def copy(src, rel):
    dst = f'{OUT}/{rel}'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        shutil.copyfile(src, dst)

def topo_entry(m, copy=copy):
    """layers.json entry for one gis/topo/<id>.json: one image ('file') or, when warp_topo.py cut it 2 x 2, its tiles,
    each with its own bounds (app: overlayParts in src/map/MapView.tsx; test: app/tests/fixtures/topo-tiles)."""
    e = {'id': m['id'], 'year': m['year'], 'scale': m['scale'], 'bounds': m['bounds'],
         # third visual review (A3, A4): the years of the sheets in the edition and the part of the box left blank
         'sheets': sorted({int(q.split('-')[2]) for q in m.get('quads', []) if re.match(r'usgs-topo-\d{4}-', q)}) or [m['year']],
         'uncovered': m.get('uncovered')}
    if m.get('tiles'):
        if not all(os.path.exists(t['file']) for t in m['tiles']): return None
        e['tiles'] = []
        for t in m['tiles']:
            rel = 'overlays/' + os.path.basename(t['file']); copy(t['file'], rel)
            e['tiles'].append({'url': rel, 'bounds': t['bounds']})
        return e
    if not m.get('file') or not os.path.exists(m['file']): return None
    rel = 'overlays/' + os.path.basename(m['file']); copy(m['file'], rel)
    e['url'] = rel
    return e

layers = {'sanborn': [], 'topo': []}
for g in sorted(glob.glob('gis/georef/sanborn-*.json')):
    m = json.load(open(g))
    o = m.get('overlay')
    if o and os.path.exists(o['file']):
        rel = 'overlays/' + os.path.basename(o['file']); copy(o['file'], rel)
        # GOAL-5 C2: the sheet's coverage outline ([lon, lat], drawn on the map) and its fit (gis/georef/sanborn-fit.csv)
        fit = m.get('c2_fit') or {}
        layers['sanborn'].append({'id': m['sheet'], 'bounds': o['bounds'], 'url': rel,
                                  'outline': [[q[1], q[0]] for q in o['outline']] if o.get('outline') else None,
                                  'rms_m': fit.get('rms_m', m.get('rms_m')), 'max_m': fit.get('max_m', m.get('max_m'))})
for g in sorted(glob.glob('gis/topo/usgs-topo-*.json')):
    m = json.load(open(g))
    e = topo_entry(m)
    if e: layers['topo'].append(e)
# owner request 2026-12-13: the topo editions cover one box (gis/topo/warp_topo.py); the map may not show beyond it
_tb = [json.load(open(g)) for g in sorted(glob.glob('gis/topo/usgs-topo-*.json'))]
if _tb:
    _s = max(m['bounds'][0][0] for m in _tb); _w = max(m['bounds'][0][1] for m in _tb); _n = min(m['bounds'][1][0] for m in _tb); _e = min(m['bounds'][1][1] for m in _tb)
    layers['box'] = [[_w, _s], [_e, _n]]          # [[west, south], [east, north]]: the area every topo edition covers
    layers['topo_gaps'] = {m['id']: m.get('short_sides', []) for m in _tb}
# GOAL-5 C3/C4/C5: track traced on Sanborn sheets (gis/rails/sanborn-<edition>-<sheet>-track.geojson), drawn as a
# "Sanborn track" layer on the Sanborn base only: the records give the edition a track was drawn on, not when it was laid
# or taken up, so it is not drawn on the time map. Each feature keeps its sheet, edition, kind, label and source.
_st = []
for g in sorted(glob.glob('gis/rails/sanborn-*-track.geojson')):
    _fc = json.load(open(g)); _cp = _fc.get('properties') or {}
    for _f in _fc['features']:
        _p = _f['properties']
        if not _p.get('sources') and not _cp.get('sources'): raise SystemExit(f'{g}: a traced track without a source')
        _gm = _f['geometry']
        _r = lambda c: [round(c[0], 6), round(c[1], 6)]
        _gm = {'type': _gm['type'], 'coordinates': [_r(c) for c in _gm['coordinates']] if _gm['type'] == 'LineString' else [[_r(c) for c in l] for l in _gm['coordinates']]}
        _st.append({'type': 'Feature', 'geometry': _gm, 'properties': {'id': _p['id'], 'sheet': _p.get('sheet') or _cp.get('sheet'), 'edition': _cp.get('edition') or '',
                    'kind': _p.get('kind') or '', 'label': _p.get('label') or '', 'segment': _p.get('segment'), 'source': _p.get('sources') or _cp.get('sources')}})
layers['sanborn_track'] = {'type': 'FeatureCollection', 'features': _st}
json.dump(layers, open(f'{OUT}/data/layers.json', 'w'), indent=1)

# the Day view's parameters (owner decision 2026-12-13): every figure that moves a vehicle, each with its basis
# ("assumed" or a citation). A figure without a basis is refused, so no unstated assumption reaches the app.
def _day_params():
    P = json.load(open('gis/day-params.json'))
    bad = []
    for sn, d in P['streetcars']['snapshots'].items():
        for k, b in (('headway_min', 'headway_basis'), ('speed_kmh', 'speed_basis'), ('layover_min', 'layover_basis'), ('first', 'service_basis')):
            if not str(d.get(b, '')).strip(): bad.append(f'{sn}: {k} has no {b}')
        for rid, r in d.get('routes', {}).items():
            if ('headway_min' in r or 'headway_periods' in r) and not r.get('headway_basis'): bad.append(f'{rid}: headway has no basis')
            if ('first' in r or 'last' in r) and not r.get('service_basis'): bad.append(f'{rid}: service day has no basis')
            if 'speed_kmh' in r and not r.get('speed_basis'): bad.append(f'{rid}: speed has no basis')
    for x in P.get('extras', []):
        for b in ('headway_basis', 'trip_basis', 'layover_basis'):
            if not x.get(b): bad.append(f"{x['id']}: no {b}")
    T = P['trains']
    for b in ('approach_speed_basis', 'stop_basis'):
        if not T.get(b): bad.append(f'trains: no {b}')
    if bad: raise SystemExit('gis/day-params.json: ' + '; '.join(bad))
    return P
if os.path.exists('gis/day-params.json'):
    json.dump(_day_params(), open(f'{OUT}/data/day-params.json', 'w'), indent=1)

PREVIEW_TITLE = 'Colorado Springs Passenger Rail Atlas, 1871\u20131971'
PREVIEW_DESC = ('An interactive time map of streetcars, steam railroads, the cog railway and the inclines of Colorado Springs, '
                'Colorado City and Manitou: every line traced to its sources.')
def site_links():
    """SITE_URL (with a trailing slash) and CORRECTIONS_URL, from the environment, else app/site.json."""
    j = json.load(open('app/site.json')) if os.path.exists('app/site.json') else {}
    u = (os.environ.get('SITE_URL') or j.get('SITE_URL') or j.get('site_url') or '').strip()
    c = (os.environ.get('CORRECTIONS_URL') or j.get('CORRECTIONS_URL') or j.get('corrections_url') or '').strip()
    return {'site': (u if u.endswith('/') else u + '/') if u else '', 'corr': c}
def preview_tags(html):
    """Title, description, Open Graph and Twitter card tags, favicon and theme colour (as app/index.html)."""
    import html as _h
    u = os.environ.get('SITE_URL') or ((lambda j: j.get('SITE_URL') or j.get('site_url') or '')(json.load(open('app/site.json'))) if os.path.exists('app/site.json') else '')
    u = u.strip(); u = (u if u.endswith('/') else u + '/') if u else ''
    e = lambda x: _h.escape(x, quote=True)
    alt = ('The atlas map of Colorado Springs, Colorado City and Manitou in 1909, streetcar and railroad lines printed in ink on the '
           'salmon transfer-slip ground, with the title in condensed capitals.')
    tags = (f'<title>{e(PREVIEW_TITLE)} (simpler map)</title>\n<meta name="description" content="{e(PREVIEW_DESC)}">\n'
            '<meta name="theme-color" content="#f1c3ae">\n<link rel="icon" href="./favicon.svg" type="image/svg+xml">\n'
            '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Colorado Springs Passenger Rail Atlas">\n'
            f'<meta property="og:title" content="{e(PREVIEW_TITLE)}">\n<meta property="og:description" content="{e(PREVIEW_DESC)}">\n'
            f'<meta property="og:url" content="{e(u + "atlas-leaflet.html" if u else "./atlas-leaflet.html")}">\n'
            f'<meta property="og:image" content="{e(u)}preview-card.jpg">\n<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{e(alt)}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{e(PREVIEW_TITLE)}">\n'
            f'<meta name="twitter:description" content="{e(PREVIEW_DESC)}">\n<meta name="twitter:image" content="{e(u)}preview-card.jpg">')
    return re.sub(r'<title>.*?</title>', lambda m: tags, html, count=1, flags=re.S)


# third visual review (GOAL-4 D1, B35): the simpler map's text is cleaned as the app's is (app/src/data/derive.ts:
# tidyCite, readerClean, readerBody); the same deny-list as tests/reader_text_checks.py READER_DENY applies to both
_RESEARCH = re.compile(r"verification 20\d\d|page-checked|checked 20\d\d|\bpass ?\d\b|\bOCR\b|IMG_\d+|\b[\w.-]+\.(?:csv|py|jpe?g|png|json|geojson|md|pdf)\b"
                       r"|scripts/|traced 20\d\d|202[5-9]-\d\d-\d\d|\bloops pass\b|theme[- ]mining|duplicate row|phase[- ]?\d\b|media/local|\bresearch/"
                       r"|via research|\bplace row\b|\b(?:seg|place|evt|rt|media):[a-z0-9]", re.I)
def _reader_cite(c):
    c = re.sub(r'\s*\((?:theme [^)]*|[^)]*\bpass(?: \d+)?)\)', '', c or '')
    c = re.sub(r',?\s*IMG_\d+', '', c); c = re.sub(r';\s*place row\b', '', c)
    c = re.sub(r'\(OCR,\s*', '(', c); c = re.sub(r'\s*\(OCR\)|,\s*OCR\b', '', c)
    c = re.sub(r'\s*\((?:[a-z]+-)+[a-z]?\d{4}\)', '', c)
    c = re.sub(r'\bp\.(\d+)x\b', r'p.\g<1>0–\g<1>9', c)
    c = re.sub(r'\s*\(checked\)', '', c); c = re.sub(r'\s*\(\s*\)', '', c)
    return re.sub(r'[\s;,]+$', '', c).strip()
def _reader_clean(t, names=None):
    s = t or ''
    if names: s = re.sub(r'\b(?:seg|place):[\w-]+', lambda m: names.get(m.group(0), 'a recorded line'), s)
    s = _reader_cite(s)
    s = re.sub(r'\(page-checked(?:[^:()]*)?:\s*', '(', s, flags=re.I); s = re.sub(r'\s*\(page-checked[^()]*\)', '', s, flags=re.I)
    s = re.sub(r'\bpage-checked\s+(?=[a-z(])', '', s); s = re.sub(r',?\s*page-checked\b', '', s, flags=re.I)
    s = re.sub(r'\s*\([^()]*\)', lambda m: '' if _RESEARCH.search(m.group(0)) else m.group(0), s)
    parts = [' '.join(x for x in re.split(r'(?<=\.)\s+(?=[A-Z])', c) if not _RESEARCH.search(x)).strip() for c in re.split(r';\s+', s)]
    return re.sub(r'\s{2,}', ' ', '; '.join(p for p in parts if p)).strip()
def _reader_body(t, names=None):
    b = re.sub(r'\s*\|\s*quote in OCR: [^;|]*;?\s*', ' ', t or '', flags=re.I)
    b = re.sub(r';?\s*page-checked \d{4}-\d{2}-\d{2}(?:\s*(?:\([^)]*\)|against the scan(?: \([^)]*\))?))?\s*:?\s*', ' ', b, flags=re.I)
    b = re.sub(r'(^|[.;|]\s*)checked p\.?\s*[\dx/]+\s*:\s*', r'\1', b, flags=re.I)
    b = re.sub(r'\s*\(checked(?: [^)]*)?\)', '', b, flags=re.I); b = re.sub(r'\s*\|\s*checked:\s*', '; checked on the page: ', b, flags=re.I)
    b = _reader_clean(b, names)
    b = re.sub(r'^(?:text|lines?|notes?|quote)\s*:\s*', '', re.sub(r'^[\s;,.|]+|[\s;,|]+$', '', b), flags=re.I)
    return (b[:1].upper() + b[1:]) if b else b
_MON3 = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def _iso_words(x):
    m = re.match(r'^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$', x)
    if not m or (m[2] and not 1 <= int(m[2]) <= 12): return x
    return f"{int(m[3])} {_MON3[int(m[2]) - 1]} {m[1]}" if m[3] else f"{_MON3[int(m[2]) - 1]} {m[1]}" if m[2] else m[1]
def _date_words(raw):
    """as readDate in app/src/data/derive.ts"""
    raw = (raw or '').strip()
    if not raw: return ''
    rx = r'\d{4}(?:-\d{2}(?!\d)){0,2}'
    iso = re.findall(rx, raw)
    if not iso: return raw
    t = raw.lower()
    rest = re.sub(r'[\s/–-]+', ' ', re.sub(r'^(by|c\.|ca\.?|circa|about)\s*', '', re.sub(rx, '', raw), flags=re.I)).strip()
    if rest and not re.match(r'^(to|and)$', rest, re.I): return re.sub(rx, lambda m: _iso_words(m.group(0)), raw)
    if t.startswith('by '): return 'by ' + _iso_words(iso[-1])
    if re.match(r'^(c\.|ca\.?|circa|about)', t): return 'about ' + ' to '.join(_iso_words(x) for x in iso)
    if len(iso) > 1: return f"between {_iso_words(iso[0])} and {_iso_words(iso[1])}" if '/' in raw else f"{_iso_words(iso[0])} to {_iso_words(iso[-1])}"
    return _iso_words(iso[0])
def leaflet_reader(D, A, cut=420):
    names = {k: x.get('line_name') or x.get('name') for d in (A['segments'], A['places']) for k, x in d.items()}
    def _cut(x):
        if len(x) <= cut: return x
        sp = x.rfind(' ', 0, cut); return x[:sp if sp > cut * 0.7 else cut].rstrip(' ,;:.(|-') + '…'
    for k, e in D.get('ev', {}).items():
        a = A['events'].get(k)
        if not a: continue
        e['h'] = a.get('headline') or e.get('v')
        e['x'] = _cut(_reader_body(a.get('text') or '', names))
        e['s'] = _reader_clean(a.get('cite') or '', names)
        e['dt'] = _date_words(a['date'].get('raw'))
        if isinstance(e.get('r'), str): e['r'] = re.sub(r';\s*rights review 20\d\d-\d\d-\d\d', '', e['r'])   # as the app's rights()
        r = (a['date'].get('raw') or '').strip()
        if re.match(r'^\d{4}\s*[-–]\s*\d{4}$', r):   # a span of years: listed in each of them (B2), as in the app
            e['t1'] = int(r[-4:]) * 12 + 11
    for k, p in D.get('pl', {}).items():
        for f in ('loc', 'pc'): p[f] = _reader_clean(p.get(f), names)
        for o in p.get('ops', []):
            o['s'] = _reader_clean(o.get('s'), names); o['f'] = _date_words(o.get('f')); o['to'] = _date_words(o.get('to'))
    for k, x in D.get('seg', {}).items():
        x['ar'] = _date_words(x.get('ar')); x['br'] = _date_words(x.get('br'))
    return D
LEAFLET_LOCAL = (('https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css', 'vendor/leaflet/leaflet.css'),
                 ('https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js', 'vendor/leaflet/leaflet.js'))

# the Leaflet prototype, as a fallback for browsers without WebGL (the app links to it and switches to it)
if os.path.exists('site/atlas.html'):
    html = open('site/atlas.html').read().replace('../media/public/', 'media/public/')
    note = ('<div id="simpler" role="note" style="flex:1 1 100%;padding:6px 10px;background:#fff6dc;border:1px solid #d8d2c4;border-radius:6px;font:13px system-ui">'
            'This is the <b>simpler map</b> (Leaflet), for browsers without WebGL. It has the same track, streets and evidence, '
            'but not the routes view, schematic, departure boards, ride the line, field mode (Here) or the day at the depot. <a href="index.html">Open the full atlas</a>.</div>')
    html = html.replace('<header>', '<header>' + note, 1)
    # the same rounded track as the app (gis/fillet.py): replace each segment's line in the page's embedded data
    i0 = html.index('const D=') + len('const D=')
    D, i1 = json.JSONDecoder().raw_decode(html, i0)
    for _k, _g in _drawn.items():
        if _k in D['seg']: D['seg'][_k]['geo'] = {'type': 'LineString', 'coordinates': [[round(x, 5), round(y, 5)] for x, y in _g['coordinates']]}
    # GOAL-4 A1/A2: the simpler map also reads as prose: each segment and place panel leads with its summary, and the
    # long basis, notes and geometry sit behind "How this was drawn (research notes)"; photo file numbers and catalogue
    # ids leave the citations. A template the page no longer has is reported, not forced.
    for _k, _x in D.get('seg', {}).items():
        if _k in A['segments']: _x['sum'] = A['segments'][_k].get('summary') or ''
    for _k, _x in D.get('pl', {}).items():
        if _k in A['places']: _x['sum'] = A['places'][_k].get('summary') or ''
    for _x in D.get('ev', {}).values():
        if isinstance(_x.get('s'), str): _x['s'] = _tidy_cite(_x['s'])
    _RN = '<details class="meta rn"><summary>How this was drawn (research notes)</summary>'
    for _old, _new in (
        ('<p class="meta">Basis: ${esc(s.src)}</p>${s.note?`<p class="meta">${esc(s.note)}</p>`:\'\'}<p class="meta">Geometry: ${esc(s.gs)}</p>${s.bn?`<p class="meta">Check status: ${esc(s.bn)}</p>`:\'\'}',
         '${s.sum?`<p class="sum">${esc(s.sum)}</p>`:\'\'}' + _RN + '<p class="meta">Basis: ${esc(s.src)}</p>${s.note?`<p class="meta">${esc(s.note)}</p>`:\'\'}<p class="meta">Geometry: ${esc(s.gs)}</p>${s.bn?`<p class="meta">Check status: ${esc(s.bn)}</p>`:\'\'}</details>'),
        ('<p class="meta">Basis: ${esc(p.src)}</p>',
         '${p.sum?`<p class="sum">${esc(p.sum)}</p>`:\'\'}' + _RN + '<p class="meta">Basis: ${esc(p.src)}</p></details>'),
        ("e.k==='ocr'?'quote in OCR'", "e.k==='ocr'?'quote found in the scanned text'"),
    ):
        if _old in html: html = html.replace(_old, _new)
        else: print('leaflet page: template not found, left as is:', _old[:50])
    # GOAL-4 C5: open line ends as in the app (data/ends.json and, as app/src/data/geo.ts edgeEnds, every non-streetcar
    # line end within 300 m of the map box), drawn by the page as rings in the app's style
    _E = [dict(e) for e in _ends if e['seg'] in D['seg']]
    if layers.get('box'):
        import math as _m
        (_w, _s), (_e, _n) = layers['box']; _my = 300 / 111320; _mx = 300 / (111320 * _m.cos(_m.radians((_s + _n) / 2)))
        _edge = lambda x, y: x - _w < _mx or _e - x < _mx or y - _s < _my or _n - y < _my
        _have = lambda x, y: any(abs(q['lon'] - x) < _mx / 10 and abs(q['lat'] - y) < _my / 10 for q in _E)
        _new = []
        for _k, _x in D['seg'].items():
            if _x.get('m') == 'streetcar': continue
            _g = _x['geo']; _lines = [_g['coordinates']] if _g['type'] == 'LineString' else _g['coordinates'] if _g['type'] == 'MultiLineString' else []
            for _ln in _lines:
                for _p in (_ln[0], _ln[-1]):
                    if _edge(*_p) and not _have(*_p) and not any(q['seg'] == _k and q['lon'] == _p[0] and q['lat'] == _p[1] for q in _new):
                        _new.append({'seg': _k, 'lon': _p[0], 'lat': _p[1], 'reason': 'The line runs on beyond the edge of the map; it is not drawn further.'})
        _E += _new
    D['ends'] = [{'s': e['seg'], 'lon': e['lon'], 'lat': e['lat'], 'r': e['reason']} for e in _E]
    # the credit says, as the app's does, that corner curves are drawn to a nominal radius (this page draws the rounded track)
    _cr = "Overlays: USGS, Library of Congress (Sanborn).'"
    if _cr in html: html = html.replace(_cr, "Overlays: USGS, Library of Congress (Sanborn). Curve shapes at street corners are drawn to a nominal radius, not surveyed.'", 1)
    else: print('leaflet page: credit not found, curve disclosure not added')
    leaflet_reader(D, A)
    html = html[:i0] + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + html[i1:]
    # third visual review (B34): Leaflet comes from the app itself (dist/vendor/leaflet, copied from node_modules by
    # app/vite.config.ts at build time); the page loads nothing from another host (after the data is put back: the
    # replacement moves the offsets i0 and i1)
    for _cdn, _local in LEAFLET_LOCAL:
        if _cdn in html: html = html.replace(_cdn, _local)
        else: print('leaflet page: CDN reference not found:', _cdn)
    # GOAL-4 D7: the same link-preview tags as the app's index.html (app/vite.config.ts), SITE_URL from the environment or app/site.json
    html = preview_tags(html)
    # "Report a correction" links: SITE_URL and CORRECTIONS_URL read as preview_tags reads SITE_URL (environment, else app/site.json)
    _links = site_links()
    if "const LINKS={site:'',corr:''};" in html:
        html = html.replace("const LINKS={site:'',corr:''};", 'const LINKS=' + json.dumps(_links, ensure_ascii=False).replace('</', '<\\/') + ';', 1)
    else: print('leaflet page: LINKS placeholder not found; correction links use the defaults')
    open(f'{OUT}/atlas-leaflet.html', 'w').write(html)   # its clippings and photos are the media copied below

n = 0
for m in A['media'].values():
    p = m.get('path') or ''
    if p.startswith('media/public/') and (m.get('event') or m.get('camera')) and os.path.exists(p):
        copy(p, 'media/' + p[len('media/'):]); n += 1
# GOAL-4 D2: timeline photos. Every dated public-domain picture the app shows in the timeline gets a thumbnail (<= 40 KB,
# webp, lazy-loaded) and a full image opened on demand. Shown: the photos with a camera position (as before) and the
# photos whose place is known from their title (assets/manifest.jsonl 'place_named', 'place_basis'). Each source must be
# commit-eligible as scripts/check_public_media.py requires (a pd_basis in COMMIT_BASES with pd_evidence). The pages of the
# 1910 D&RG employee timetable stay out until the owner rules (USER-TODO). The added files stay under 6 MB in all.
THUMB_MAX, ADDED_MAX, FULL_MAX, FULL_EDGE = 40_000, 6_000_000, 300_000, 1600
NO_PHOTO = {f'intercity-timetables-deep-a{i:04d}' for i in range(4, 11)}     # the 1910 employee timetable (owner ruling pending)
def _photos():
    from PIL import Image
    sys_path = os.path.join(os.getcwd(), 'scripts')
    import sys as _s
    if sys_path not in _s.path: _s.path.insert(0, sys_path)
    from fetch_assets import COMMIT_BASES
    man = {}
    for line in open('assets/manifest.jsonl', encoding='utf-8'):
        if line.strip():
            r = json.loads(line); man[r['asset_id']] = r
    out, added, bad = {}, 0, []
    os.makedirs(f'{OUT}/media/thumbs', exist_ok=True); os.makedirs(f'{OUT}/media/photos', exist_ok=True)
    for mid, m in A['media'].items():
        aid = mid.split(':', 1)[1]; r = man.get(aid, {})
        p = m.get('path') or ''
        if aid in NO_PHOTO or not m.get('publishable') or m.get('event') or m.get('area') == 'clippings': continue
        if not re.search(r'\.(jpe?g|png|webp)$', p, re.I) or not p.startswith('media/public/') or not os.path.exists(p): continue
        if not (m.get('camera') or r.get('place_named')): continue
        if r.get('pd_basis') not in COMMIT_BASES or not r.get('pd_evidence'):
            bad.append(f'{aid}: pd_basis {r.get("pd_basis")!r} not commit-eligible'); continue
        im = Image.open(p); im.load(); im = im.convert('RGB')
        th = im.copy(); th.thumbnail((336, 252), Image.LANCZOS)
        tdst = f'{OUT}/media/thumbs/{aid}.webp'
        for q in (78, 70, 60, 50, 40):
            th.save(tdst, 'WEBP', quality=q, method=6)
            if os.path.getsize(tdst) <= THUMB_MAX: break
        if os.path.getsize(tdst) > THUMB_MAX: bad.append(f'{aid}: thumbnail over {THUMB_MAX} bytes')
        # the full image: the public file as is, or, when it is large, a 1600 px copy (the original stays linked in the credit)
        # (a positioned photo the app already carried keeps its file as the full image)
        if m.get('camera') or (os.path.getsize(p) <= FULL_MAX and max(im.size) <= 2400):
            full = 'media/' + p[len('media/'):]; copy(p, full); fb = os.path.getsize(p)
        else:
            fi = im.copy(); fi.thumbnail((FULL_EDGE, FULL_EDGE), Image.LANCZOS); full = f'media/photos/{aid}.jpg'
            fi.save(f'{OUT}/{full}', 'JPEG', quality=82, optimize=True, progressive=True); fb = os.path.getsize(f'{OUT}/{full}')
        tb = os.path.getsize(tdst)
        # added to the app in GOAL-4: every thumbnail, and the full files of the pictures new to the app
        added += tb + (0 if m.get('camera') else fb)
        out[mid] = {'thumb': f'media/thumbs/{aid}.webp', 'full': full, 'w': th.size[0], 'h': th.size[1], 'thumb_bytes': tb, 'full_bytes': fb,
                    'place': r.get('place_named') or None, 'place_basis': r.get('place_basis') or None, 'new': not m.get('camera')}
    if added > ADDED_MAX: bad.append(f'added photo payload {added} bytes over {ADDED_MAX}')
    if bad: raise SystemExit('timeline photos: ' + '; '.join(bad))
    json.dump(out, open(f'{OUT}/data/photos.json', 'w'), indent=0)
    print(f'timeline photos: {len(out)} ({sum(1 for x in out.values() if x["new"])} new, with a place named in the title), added {added / 1e6:.2f} MB')
_photos()

def glb_to_gltf_json(src, dst):
    """GLB -> glTF JSON with the binary buffer embedded as a data URI (served as .json; three.js parses it)."""
    b = open(src, 'rb').read()
    magic, version, length = struct.unpack_from('<4sII', b, 0)
    assert magic == b'glTF' and version == 2
    off, doc, binchunk = 12, None, b''
    while off < length:
        clen, ctype = struct.unpack_from('<II', b, off)
        chunk = b[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A: doc = json.loads(chunk)
        elif ctype == 0x004E4942: binchunk = chunk
        off += 8 + clen
    if doc.get('buffers'):
        doc['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binchunk).decode()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(doc, open(dst, 'w'), separators=(',', ':'))

models = []
for f in sorted(glob.glob('models/dist/*.glb')):
    sid = os.path.basename(f)[:-4]
    prov = f'models/src/{sid}.provenance.json'
    if not os.path.exists(prov):
        continue                                   # a model without provenance is not published
    glb_to_gltf_json(f, f'{OUT}/media/models/{sid}.gltf.json'); copy(prov, f'media/models/{sid}.provenance.json')
    P = json.load(open(prov)); src = json.load(open(f'models/src/{sid}.json'))
    fp = (src.get('footprint_lonlat') or {}).get('value')
    # height for the map extrusion (GOAL-3 D4): the model's own height (glTF is y-up), and whether the parameters
    # that set it are sourced (any height parameter with a source and confidence other than 'assumed')
    G = json.load(open(f'{OUT}/media/models/{sid}.gltf.json'))
    h = max((a['max'][1] for a in G['accessors'] if len(a.get('max') or []) == 3), default=None)
    hp = [q for q in P['parameters'] if 'height' in q['name'] and 'door' not in q['name']]
    ext = src.get('map_extrusion')       # a model whose top is not the building's (a stack) names the parameters
    if ext:                              # that make up the wall height to extrude on the map
        U = {'ft': 0.3048, 'in': 0.0254, 'm': 1.0}
        hp = [q for q in P['parameters'] if q['name'] in ext['height_parameters']]
        h = sum(q['value'] * U.get(q.get('unit', 'm'), 1.0) for q in hp)
    models.append({'id': sid, 'title': P['title'], 'subjects': P.get('subject_ids', []), 'footprint': fp,
                   'height_m': round(h, 2) if h else None,
                   'height_sourced': bool(hp) and all(q.get('source') and q.get('confidence') in ('high', 'medium') for q in hp),
                   'height_basis': '; '.join(f"{q['name']} {q['value']} ({q.get('source', '')[:60]})" for q in hp)})
json.dump({'models': models}, open(f'{OUT}/data/models.json', 'w'), indent=1)
print(f'app/public: atlas.json, roads ({len(roads)} lines), {len(layers["topo"])} topo, {len(layers["sanborn"])} sanborn, {n} media files, {len(models)} models')

# GOAL-5 A4: open-data downloads (app/public/data/open/, served as data/open/ and linked from About and the Timeline's
# footer). Built from atlas/dist/atlas.json as stored: the research geometry (not the rounded drawing above), dates as
# stored (raw, with "by", "c." and ranges, plus the earliest and latest day they allow), confidence, check status and the
# citations. The data are CC0; quotations from other sources inside the text fields are not (README.txt). Checked by
# app/tests/launch_checks.py (parses, headers, ids resolve, under 5 MB in all).
import csv as _csv, io as _io
OPEN = f'{OUT}/data/open'
os.makedirs(OPEN, exist_ok=True)
_ev_by = {}
for _e in A['events'].values():
    for _x in _e.get('segments', []) + _e.get('places', []):
        _ev_by.setdefault(_x['id'] if isinstance(_x, dict) else _x, []).append(_e)
def _od_link(xs, k='id'): return ';'.join(str((x.get(k) or '') if isinstance(x, dict) else (x if k == 'id' else '')) for x in xs or [])
def _od_date(prefix, d):
    d = d or {}
    return {prefix: d.get('raw') or '', prefix + '_earliest': d.get('from') or '', prefix + '_latest': d.get('to') or '',
            prefix + '_precision': d.get('precision') or ''}
def _od_checked(k):
    c = {}
    for _e in _ev_by.get(k, []): c[_e.get('checked') or 'none'] = c.get(_e.get('checked') or 'none', 0) + 1
    return '; '.join(f'{v} {w}' for w, v in sorted(c.items())) or 'no linked events'
def _od_ids(xs): return ';'.join(xs or [])
_lines = []
for _k, _s in sorted(A['segments'].items()):
    _p = {'id': _k, 'name': _s.get('line_name', ''), 'where': _s.get('where', ''), 'mode': _s.get('mode', ''),
          'status': _s.get('status', ''), 'operators': _od_ids(_s.get('operators')), 'tracks': _s.get('tracks'),
          **_od_date('tracks_from', _s.get('tracks_from')), 'scope': _s.get('scope', ''),
          **_od_date('valid_from', _s.get('valid_from')), **_od_date('valid_to', _s.get('valid_to')),
          'confidence': _s.get('confidence', ''), 'check_status': _s.get('basis') or '',
          'linked_events_checked': _od_checked(_k), 'linked_events': _od_ids(sorted(_e['id'] for _e in _ev_by.get(_k, []))),
          'summary': _s.get('summary', ''), 'sources': _s.get('sources_text', ''), 'sources_short': _s.get('basis_short', ''),
          'geometry_source': _s.get('geometry_source', ''), 'notes': _s.get('notes', '')}
    _lines.append({'type': 'Feature', 'id': _k, 'geometry': _s.get('geometry'), 'properties': _p})
_places = []
for _k, _s in sorted(A['places'].items()):
    _p = {'id': _k, 'name': _s.get('name', ''), 'type': _s.get('type', ''), 'location_text': _s.get('location_text', ''),
          'position_confidence': _s.get('position_confidence', ''),
          **_od_date('valid_from', _s.get('valid_from')), **_od_date('valid_to', _s.get('valid_to')),
          'dates_estimated': _od_ids(_s.get('date_estimated')), 'date_basis': _s.get('date_basis', ''),
          'linked_events_checked': _od_checked(_k), 'linked_events': _od_ids(sorted(_e['id'] for _e in _ev_by.get(_k, []))),
          'summary': _s.get('summary', ''), 'sources': _s.get('source_note', ''), 'sources_short': _s.get('basis_short', ''),
          'footprint': (_s.get('footprint') or {}).get('coordinates') and {'type': 'Polygon', 'coordinates': [_s['footprint']['coordinates']]},
          'footprint_source': (_s.get('footprint') or {}).get('source', '')}
    _g = {'type': 'Point', 'coordinates': [_s['lon'], _s['lat']]} if _s.get('lat') is not None and _s.get('lon') is not None else None
    _places.append({'type': 'Feature', 'id': _k, 'geometry': _g, 'properties': _p})
for _f, _fs in (('lines.geojson', _lines), ('places.geojson', _places)):
    json.dump({'type': 'FeatureCollection', 'name': _f[:-8], 'licence': 'CC0-1.0 (quotations from other sources excluded; README.txt)',
               'features': _fs}, open(f'{OPEN}/{_f}', 'w'), ensure_ascii=False, separators=(',', ':'))
def _od_csv(name, cols, rows):
    with open(f'{OPEN}/{name}', 'w', newline='', encoding='utf-8') as fh:
        w = _csv.DictWriter(fh, fieldnames=cols, lineterminator='\n'); w.writeheader()
        for r in rows: w.writerow({c: ('' if r.get(c) is None else r.get(c)) for c in cols})
_src = A['sources']
EV_COLS = ['id', 'date', 'date_earliest', 'date_latest', 'date_precision', 'headline', 'verb', 'line_name', 'where', 'text',
           'segments', 'segment_roles', 'places', 'place_roles', 'confidence', 'checked', 'checked_how', 'checked_on', 'source', 'source_title', 'cite', 'source_url']
_od_csv('events.csv', EV_COLS, [{**{'id': _k}, **_od_date('date', _e.get('date')), 'headline': _e.get('headline', ''),
          'verb': _e.get('verb', ''), 'line_name': _e.get('line_name', ''), 'where': _e.get('where', ''), 'text': _e.get('text', ''),
          'segments': _od_link(_e.get('segments')), 'segment_roles': _od_link(_e.get('segments'), 'role'),
          'places': _od_link(_e.get('places')), 'place_roles': _od_link(_e.get('places'), 'role'), 'confidence': _e.get('confidence', ''),
          'checked': _e.get('checked', ''), 'checked_how': _e.get('checkedHow', ''), 'checked_on': _e.get('checkedOn', ''),
          'source': _e.get('source', ''), 'source_title': (_src.get(_e.get('source') or '') or {}).get('title', ''),
          'cite': _e.get('cite', ''), 'source_url': _e.get('source_url', '')} for _k, _e in sorted(A['events'].items())])
RT_COLS = ['id', 'name', 'mode', 'operator', 'snapshot', 'snapshot_label', 'headway', 'segments', 'summary',
           'source', 'page', 'source_url', 'notes']
_od_csv('routes.csv', RT_COLS, [{'id': _k, 'name': _r.get('name', ''), 'mode': _r.get('mode', ''), 'operator': _r.get('operator', ''),
          'snapshot': _r.get('snapshot', ''), 'snapshot_label': _r.get('snapshot_label', ''), 'headway': _r.get('headway', ''),
          'segments': _od_ids([x['id'] for x in _r.get('segments', [])]),
          'summary': _r.get('summary', ''), 'source': _r.get('source', ''), 'page': _r.get('page', ''),
          'source_url': _r.get('source_url', ''), 'notes': _r.get('notes', '')} for _k, _r in sorted(A['routes'].items())])
SRC_COLS = ['id', 'title', 'url', 'holder', 'type', 'rights', 'date_earliest', 'date_latest']
_od_csv('sources.csv', SRC_COLS, [{'id': _k, 'title': _s.get('title', ''), 'url': _s.get('url', ''), 'holder': _s.get('holder', ''),
          'type': _s.get('type', ''), 'rights': _s.get('rights', ''), 'date_earliest': (_s.get('date') or {}).get('from') or '',
          'date_latest': (_s.get('date') or {}).get('to') or ''} for _k, _s in sorted(_src.items())])
_site = ''
try: _site = (os.environ.get('SITE_URL') or json.load(open('app/site.json')).get('SITE_URL') or '').strip()
except Exception: pass
open(f'{OPEN}/README.txt', 'w', encoding='utf-8').write(f"""Colorado Springs Passenger Rail Atlas, 1871-1971: open data
{_site or '(the atlas site)'}

These files are the atlas's own record, as the site uses it: {len(_lines)} track segments, {len(_places)} places,
{len(A['events'])} dated events, {len(A['routes'])} routes as operated and the {len(_src)} catalogued sources they cite.
They are generated by the build (scripts/build_app_data.py) from atlas/dist/atlas.json; the repository holds the inputs.

LICENCE
The data in these files are dedicated to the public domain under CC0 1.0
(https://creativecommons.org/publicdomain/zero/1.0/). Quotations from other sources that appear inside text fields
(marked with quotation marks, for example in "sources", "notes", "text" and "checked_how") are NOT covered by that
dedication and belong to their owners. No images are included; each source's rights are in sources.csv. Credit is
welcome but not required: "Colorado Springs Passenger Rail Atlas" and the link above.

FILES
lines.geojson   One LineString per track segment (WGS 84 longitude, latitude). This is the research geometry, traced
                from the cited maps and street centrelines; the site draws a copy with corners rounded to a nominal
                radius, which is not this file.
places.geojson  One Point per place (depot, car barn, power house, loop and so on); geometry is null where no source
                places it on the ground. "footprint" is a building outline (GeoJSON Polygon) where one was traced.
events.csv      One row per dated event (openings, closings, changes), with its citation and check status.
routes.csv      Routes as operated at a dated snapshot, each an ordered list of segment ids.
sources.csv     The catalogued sources (title, address, holder, type, rights, date).

IDS
seg:...  segments (lines.geojson "id")      place:...  places        evt:...  events
rt:...   routes                             src:...    sources       op:...   operators (named in the atlas only)
Every id used in one file and listed in another resolves (lines and places name their linked events; events name
their segments, places and source; routes name their segments).

DATES (as stored, never smoothed)
<field>            the date as the sources give it: "1903-10-01", "1890" (a year), "1890-06-22/1890-10" (a range),
                   "by 1910-07-24" (no later than), "c.1935" (about); empty when not known
<field>_earliest   the first day that date allows (ISO 8601), empty when not known
<field>_latest     the last day it allows
<field>_precision  day, month, year, range, by, circa or unknown
Segments: valid_from, valid_to (in service), tracks_from (when the track count given in "tracks" began).
Places: valid_from, valid_to. Events: date. Sources: date_earliest, date_latest only.

CONFIDENCE AND CHECKS
confidence             high, medium or low: how well the sources support the item (segments: the line's position and
                       dates; events: the event and its date).
checked (events)       page = read on the page image; ocr = quote found in the scanned text, not yet read on the page;
                       secondary = rests on a secondary source only; unreachable = the source could not be reached;
                       empty = not yet checked. checked_how and checked_on say how and when.
check_status (lines)   the segment's own check note, where one is recorded.
linked_events_checked  for lines and places: how many of the linked events have each check status ("3 page; 1 secondary").

CITATIONS
lines, places: "sources" (the full citation text), "sources_short" (the main sources in a few words),
"geometry_source" (lines: what the geometry was traced from).
events: "segments" and "places" (ids, ";"-separated) with "segment_roles" and "place_roles" in the same order (what
the event does to each: opens, closes, mentions and so on); "source" (a src: id in sources.csv), "source_title", "cite" (page, date or passage) and "source_url".
routes: "source", "page" and "source_url".

Corrections are welcome as issues on the project's repository (the "Report a correction" link on any item in the atlas).
""")
_od_total = sum(os.path.getsize(f) for f in glob.glob(f'{OPEN}/*'))
print(f'open data: {len(_lines)} lines, {len(_places)} places, {len(A["events"])} events, {len(A["routes"])} routes, '
      f'{len(_src)} sources; {_od_total / 1e6:.2f} MB in {OPEN}')
if _od_total > 5e6: raise SystemExit(f'open data: {_od_total / 1e6:.2f} MB, over the 5 MB limit (docs/GOAL-5.md A4)')
