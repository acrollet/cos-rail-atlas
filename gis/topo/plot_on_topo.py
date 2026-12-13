#!/usr/bin/env python3
"""Draw candidate line geometries on a topo overlay to check them by eye.
Usage: python3 gis/topo/plot_on_topo.py <topo-id> <out.jpg> <lon0,lat0,lon1,lat1> name1 [name2 ...]
Names are TIGER road names, 'rail:<i>' for TIGER rail feature i, or 'seg:<id>' / 'ovr:<path>'."""
import sys, json, math
from PIL import Image, ImageDraw
from shapely.geometry import shape
from shapely.ops import unary_union
tid, out, bb = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3].split(',')]
meta = json.load(open(f'gis/topo/{tid}.json')); im = Image.open(meta['file']).convert('RGB')
(s, w), (n, e) = meta['bounds']; W, H = im.size
my = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
def px(lon, lat): return ((lon - w) / (e - w) * W, (my(n) - my(lat)) / (my(n) - my(s)) * H)
roads = json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']
rails = json.load(open('gis/base/tiger2024-rails-cos.geojson'))['features']
segs = {f['properties']['id']: f for f in json.load(open('gis/streetcar-segments.geojson'))['features']}
d = ImageDraw.Draw(im); cols = ['#e00', '#00c', '#0a0', '#c0c', '#e80', '#0cc']
for i, nm in enumerate(sys.argv[4:]):
    if nm.startswith('rail:'): gs = [shape(rails[int(nm[5:])]['geometry'])]
    elif nm.startswith('seg:'): gs = [shape(segs[nm[4:]]['geometry'])]
    elif nm.startswith('ovr:'): gs = [shape(json.load(open(nm[4:]))['geometry'])]
    else: gs = [shape(f['geometry']) for f in roads if f['properties']['name'] == nm]
    for g in gs:
        for part in getattr(unary_union(g), 'geoms', [g]):
            d.line([px(x, y) for x, y in part.coords], fill=cols[i % 6], width=3)
x0, y0 = px(bb[0], bb[3]); x1, y1 = px(bb[2], bb[1])
im.crop((int(x0), int(y0), int(x1), int(y1))).save(out, quality=80)
print(out, int(x1 - x0), int(y1 - y0))
