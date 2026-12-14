#!/usr/bin/env python3
"""Build site/atlas.html: a time map with layers, an event feed, charts and an evidence panel, from atlas/dist/atlas.json.
Rasters are not inlined: overlays load from site/overlays/ and clippings from media/public/clippings/ (paths relative to site/)."""
import json, os, glob, re
from shapely.geometry import shape
def _cut(x, n=420):   # visual review 2, B5: a long text is cut at a word, with an ellipsis
    if len(x) <= n: return x
    sp = x.rfind(' ', 0, n)
    return x[:sp if sp > n * 0.7 else n].rstrip(' ,;:.(|-') + '…'
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
A = json.load(open('atlas/dist/atlas.json'))
# modern streets grouped by subdivision plat year (gis/street-years.json); 'u' = undated, shown in every year
SY = json.load(open('gis/street-years.json'))['years'] if os.path.exists('gis/street-years.json') else {}
roads = {}
for f in json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']:
    g = shape(f['geometry'])
    for i, part in enumerate(getattr(g, 'geoms', [g])):
        y = SY.get(f"{f['properties']['linearid']}:{i}")
        roads.setdefault(str(y) if y else 'u', []).append([[round(x, 5), round(v, 5)] for x, v in part.simplify(0.00008).coords])
def mon(d, end=False):
    """Date dict -> month index (year*12 + month-1); None if undated."""
    if not d: return None
    s = (d.get('to') if end else d.get('from')) or d.get('from') or d.get('to')
    if not s: return None
    m = re.match(r'(\d{4})(?:-(\d{2}))?', s)
    i = int(m.group(1)) * 12 + (int(m.group(2)) - 1 if m.group(2) else (11 if end else 0))
    if end and d.get('precision') == 'by' and s[8:10] == '01':
        i -= 1   # 'by 1928-01-01': gone by that date, so last shown the month before
    return i
def rd(g, n=5):
    if isinstance(g, list): return [rd(x, n) for x in g]
    return round(g, n) if isinstance(g, float) else g
def geo(g): return {'type': g['type'], 'coordinates': rd(g['coordinates'])}
src_rights = {k: s.get('rights') for k, s in A['sources'].items()}
clip = {m['event']: '../' + m['path'] for m in A['media'].values() if m.get('event') and m.get('path')}
ops = {k: o['name'] for k, o in A['operators'].items()}
steam_segs = {k for k, s in A['segments'].items() if s['mode'] != 'streetcar'}
ev = {}
for k, e in A['events'].items():
    segs = [x['id'] for x in e['segments']]
    sc = e.get('scope') or ('steam' if segs and all(s in steam_segs for s in segs) else 'streetcar' if segs or e['places'] else 'other')
    sc = {'system-wide': 'system', 'steam-other': 'steam', 'unresolved': 'streetcar'}.get(sc, sc)
    ev[k] = {'d': e['date']['raw'], 't0': mon(e['date']), 'l': e['line_name'], 'w': e['where'], 'v': e['verb'], 'c': e['confidence'], 'k': e['checked'],
             'u': e['source_url'], 's': e['cite'], 'r': src_rights.get(e.get('source')), 'x': _cut(e['text'] or ''), 'g': segs,
             'p': [x['id'] for x in e['places']], 'sc': sc, 'clip': clip.get(k)}
seg = {k: {'n': s['line_name'], 'm': s['mode'], 'o': [ops.get(o, o) for o in s.get('operators', [])],
           'a': mon(s['valid_from']) or 1887 * 12, 'b': mon(s['valid_to'], True) or (1932 * 12 + 3 if s['mode'] == 'streetcar' else 1971 * 12 + 11),
           'ar': s['valid_from']['raw'], 'br': s['valid_to']['raw'], 'c': s['confidence'], 'src': s['sources_text'], 'note': s['notes'],
           'gs': s.get('geometry_source'), 'bn': s.get('basis'), 'geo': geo(s['geometry'])} for k, s in A['segments'].items()}
pl = {k: {'n': p['name'], 't': p['type'], 'lat': p['lat'], 'lon': p['lon'], 'a': mon(p['valid_from']) or 1871 * 12, 'b': mon(p['valid_to'], True) or 1971 * 12 + 11,
          'pc': p['position_confidence'], 'loc': p['location_text'], 'src': p['source_note'],
          'ops': [{'n': ops.get(o['id'], o['id']), 'f': o['from'], 'to': o['to'], 's': o['source']} for o in p.get('operators', [])]} for k, p in A['places'].items()}
ovs = []
for g in sorted(glob.glob('gis/georef/sanborn-*.json')):
    m = json.load(open(g))
    if m.get('overlay') and os.path.exists(m['overlay']['file']):
        ovs.append({'n': m['sheet'], 'b': m['overlay']['bounds'], 'u': os.path.relpath(m['overlay']['file'], 'site')})
topo = []
for g in sorted(glob.glob('gis/topo/usgs-topo-*.json')):
    m = json.load(open(g)); topo.append({'id': m['id'], 'y': m['year'], 's': m['scale'], 'b': m['bounds'], 'u': os.path.relpath(m['file'], 'site')})
CHARTS = [  # series id, place filter (substring), title
    ('ser:streetcar_passengers_total', 'Colorado Springs & Interurban', 'Streetcar passengers carried'),
    ('ser:streetcar_revenue_transportation', 'Colorado Springs & Interurban', 'Streetcar revenue (USD)'),
    ('ser:streetcar_operating_income', 'Colorado Springs & Interurban', 'Streetcar operating income (USD; below 0 = deficit)'),
    ('ser:miles_of_road_operated', 'Colorado Springs & Interurban', 'Streetcar miles of road (PUC)'),
    ('ser:fare_streetcar_cents', '', 'Streetcar fare (cents)'),
    ('ser:count_motorman_street_railway', '', 'Motormen in the city directory'),
    ('ser:population_census', 'Colorado Springs, CO', 'Population, Colorado Springs (census)'),
    ('ser:vehicle_registrations_automobiles', 'Colorado', 'Automobiles registered in Colorado'),
    ('ser:daily_passenger_trains_each_way', '', 'Daily passenger trains (listed, one direction)')]
charts = []
for sid, place, title in CHARTS:
    s = A['series'].get(sid)
    if not s: continue
    pts = {}
    for p in s['points']:
        m = re.match(r'(\d{4})$', str(p['year']).strip())
        if not m or (place and place not in (p.get('place') or '')) or p.get('value') is None: continue
        y = int(m.group(1))
        if 1860 <= y <= 1975: pts.setdefault(y, (p['value'], p.get('cite') or p.get('source_url')))
    if len(pts) >= 2:
        charts.append({'id': sid, 't': title, 'u': s.get('unit'), 'p': sorted([y, v, c] for y, (v, c) in pts.items())})
ph = []
for k, m in A['media'].items():
    if m.get('camera') and m.get('path') and m['path'].lower().endswith(('.jpg', '.jpeg', '.png')):
        ys = [int(x) for x in re.findall(r'(1[89]\d\d)', str(m['date'].get('raw') or ''))] or [1871]
        ph.append({'id': m.get('id') or k, 'src': ' '.join(x for x in ((A['sources'].get(m.get('source') or '') or {}).get('title'), m.get('credit')) if x), 'n': m['title'], 'lat': m['camera']['lat'], 'lon': m['camera']['lon'], 'a': min(ys) - 5, 'b': max(ys) + 5, 'u': '../' + m['path'], 'pc': m['camera']['confidence']})
data = json.dumps({'ov': ovs, 'topo': topo, 'roads': roads, 'ev': ev, 'seg': seg, 'pl': pl, 'ch': charts, 'ph': ph}, separators=(',', ':'), ensure_ascii=False)
html = open('site/atlas.template.html').read().replace('/*DATA*/', 'const D=' + data + ';')
open('site/atlas.html', 'w').write(html)
print('site/atlas.html', len(html) // 1024, 'KB;', len(seg), 'segments,', len(pl), 'places,', len(ev), 'events,', len(charts), 'charts,', len(topo), 'topo')
