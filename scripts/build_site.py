#!/usr/bin/env python3
"""Build site/atlas.html: a self-contained time map with an evidence panel, from atlas/dist/atlas.json."""
import json, os
from shapely.geometry import shape, mapping
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
A = json.load(open('atlas/dist/atlas.json'))
roads = []
for f in json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']:
    g = shape(f['geometry']).simplify(0.00008)
    def r(c): return [[round(x, 5), round(y, 5)] for x, y in c]
    for part in getattr(g, 'geoms', [g]): roads.append(r(part.coords))
yr = lambda d: int((d.get('from') or d.get('to') or '0')[:4]) if d else 0
ev = {k: {'d': e['date']['raw'], 'y': yr(e['date']), 'l': e['line_name'], 'w': e['where'], 'v': e['verb'], 'c': e['confidence'], 'k': e['checked'],
          'u': e['source_url'], 's': e['cite'], 't': (e['text'] or '')[:420], 'g': [x['id'] for x in e['segments']], 'p': [x['id'] for x in e['places']]} for k, e in A['events'].items()}
seg = {k: {'n': s['line_name'], 'a': yr(s['valid_from']) or 1887, 'b': yr(s['valid_to']) or 1932, 'ar': s['valid_from']['raw'], 'br': s['valid_to']['raw'], 'c': s['confidence'],
           'src': s['sources_text'], 'note': s['notes'], 'geo': s['geometry']} for k, s in A['segments'].items()}
pl = {k: {'n': p['name'], 't': p['type'], 'lat': p['lat'], 'lon': p['lon'], 'a': yr(p['valid_from']) or 1871, 'b': yr(p['valid_to']) or 1971, 'pc': p['position_confidence'],
          'loc': p['location_text'], 'src': p['source_note']} for k, p in A['places'].items()}
import base64, glob
ovs = []
for g in sorted(glob.glob('gis/georef/sanborn-*.json')):
    m = json.load(open(g))
    if m.get('overlay') and os.path.exists(m['overlay']['file']):
        ovs.append({'n': m['sheet'], 'b': m['overlay']['bounds'], 'u': 'data:image/jpeg;base64,' + base64.b64encode(open(m['overlay']['file'], 'rb').read()).decode()})
data = json.dumps({'ov': ovs, 'roads': roads, 'ev': ev, 'seg': seg, 'pl': pl}, separators=(',', ':'))
html = open('site/atlas.template.html').read().replace('/*DATA*/', 'const D=' + data + ';')
open('site/atlas.html', 'w').write(html)
print('site/atlas.html', len(html) // 1024, 'KB;', len(seg), 'segments,', len(pl), 'places,', len(ev), 'events')
