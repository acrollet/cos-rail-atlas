#!/usr/bin/env python3
"""Owner request 2026-12-13 20:43: intercity lines extended to the edge of the wider map box (gis/topo/warp_topo.py BBOX).
Each extension is a DP trace (gis/topo/trace_guided.py) of the railroad symbol on a USGS sheet, along a guide read by eye
on a gridded crop (gis/topo/topo_crop.py, GRID=100) or along the TIGER 2024 rail where it lies on the symbol. Traces are
clipped to BBOX and written to gis/rails/ext-<name>.geojson; each was looked at on a crop before use.
Usage: python3 gis/rails/trace_extensions.py [name ...]"""
import json, subprocess, sys, os
sys.path.insert(0, 'gis/topo')
from topo_crop import FWD, INV
from shapely.geometry import LineString, box, Point
BBOX = (-105.055, 38.60, -104.71, 38.96)
T = 'media/local/maps/geotiff/usgs-topo-%s.tif'
def clip(coords):
    """Coordinates from the start up to where the line first leaves BBOX (cut at the edge); keeps the order."""
    W, S, E, N = BBOX; out = []
    for p in coords:
        if W <= p[0] <= E and S <= p[1] <= N: out.append(list(p)); continue
        if out:
            q = out[-1]; ts = [t for t in ((N - q[1]) / (p[1] - q[1]) if p[1] > N else None, (S - q[1]) / (p[1] - q[1]) if p[1] < S else None,
                                          (E - q[0]) / (p[0] - q[0]) if p[0] > E else None, (W - q[0]) / (p[0] - q[0]) if p[0] < W else None) if t is not None]
            t = min(ts); out.append([q[0] + t * (p[0] - q[0]), q[1] + t * (p[1] - q[1])]); break
    return out
def despike(coords):
    """Drop points where the trace turns back on itself (more than about 135 degrees; the DP trace can zigzag between
    neighbouring ink pixels), repeated until none is left, so the line passes the geometry lint's doubled-back check."""
    c = [list(p) for p in coords]; changed = True
    while changed and len(c) > 2:
        changed = False
        for i in range(1, len(c) - 1):
            a, b, d = c[i - 1], c[i], c[i + 1]
            v1 = (b[0] - a[0], (b[1] - a[1]) * 1.28); v2 = (d[0] - b[0], (d[1] - b[1]) * 1.28)
            m = (v1[0] ** 2 + v1[1] ** 2) ** .5 * (v2[0] ** 2 + v2[1] ** 2) ** .5
            if m == 0 or (v1[0] * v2[0] + v1[1] * v2[1]) / m < -0.6: del c[i]; changed = True; break
    return c
def px2ll(crop, pts):
    lon0, lat0, lon1, lat1, res = crop
    xs, ys = zip(*[FWD(a, b) for a in (lon0, lon1) for b in (lat0, lat1)]); x0, y1 = min(xs), max(ys)
    return [list(INV(x0 + px * res, y1 - py * res)) for px, py in pts]
G09N = (-104.845, 38.865, -104.795, 38.965, 7); GE = (-104.76, 38.81, -104.70, 38.88, 7)
GM09 = (-105.0, 38.85, -104.915, 38.965, 8); GM94 = (-105.06, 38.89, -104.99, 38.965, 8); GSL = (-105.0, 38.69, -104.87, 38.80, 9)
JOBS = {   # name: (sheet, half width m, guide crop, guide px, source text)
 'atsf-north': ('1909-125000-402962', 60, G09N, [(336,1454),(335,1400),(330,1300),(328,1200),(330,1100),(340,1000),(355,900),(375,800),(400,680),(430,600),(430,540),(415,450),(405,380),(380,330),(330,230),(280,130),(255,70),(245,40)],
                'USGS 1:125,000 Colorado Springs 1909 ("A T and S F R R" east of Monument Creek, past Breed)'),
 'crip-east': ('1909-125000-402962', 60, GE, [(490,190),(520,172),(555,180),(590,205),(612,235),(625,258),(640,282)], 'USGS 1:125,000 Colorado Springs 1909 (railroad east of Elsmere)'),
 'cs-east': ('1909-125000-402962', 60, GE, [(185,825),(230,815),(280,803),(350,800),(450,797),(540,795),(590,783),(615,760),(640,733)], 'USGS 1:125,000 Colorado Springs 1909 ("Colorado (& Southern)" east of Sand Creek)'),
 'midland-ute-09': ('1909-125000-402962', 120, GM09, [(836,1483),(820,1400),(780,1330),(720,1270),(650,1230),(560,1200),(480,1170),(420,1120),(380,1060),(340,1010),(310,960),(305,900),(290,830),(260,760),(200,700),(130,650),(60,600),(5,560)],
                'USGS 1:125,000 Colorado Springs 1909 ("Ute Pass", "Colorado Midland", Crags to Cascade and on to the sheet edge)'),
 'midland-ute-94': ('1894-125000-234096', 120, GM94, [(640,525),(600,505),(560,480),(520,455),(495,420),(488,380),(470,320),(430,270),(395,225),(378,180),(370,120),(362,69),(358,40),(330,0),(298,-35),(273,-139)],
                'USGS 1:125,000 Pikes Peak 1894 (railroad past Green Mountain Falls; the 1909 and 1942 editions of this sheet are not in the TNM collection)'),
 'shortline-west': ('1909-125000-402962', 100, GSL, [(850,775),(800,730),(760,740),(720,770),(650,790),(600,800),(560,810),(520,815),(470,800),(420,780),(400,800),(350,820),(300,830),(250,840),(200,830),(150,815),(100,800),(50,795),(3,795)],
                'USGS 1:125,000 Colorado Springs 1909 ("Colorado Springs and Cripple Creek" past Rosemont and Summit to the west edge of the sheet)'),
}
def run(name):
    sheet, half, crop, px, src = JOBS[name]
    g = px2ll(crop, px); gp = f'media/local/work/topo-extend/guide-{name}.geojson'; out = f'media/local/work/topo-extend/tr-{name}.geojson'
    json.dump({'type': 'Feature', 'properties': {}, 'geometry': {'type': 'LineString', 'coordinates': g}}, open(gp, 'w'))
    env = dict(os.environ, INK=os.environ.get('INK', '160,70,90'))
    r = subprocess.run([sys.executable, 'gis/topo/trace_guided.py', T % sheet, gp, str(half), out, '20'], capture_output=True, text=True, env=env)
    print(name, r.stdout.strip().split(' ', 1)[-1], r.stderr[-300:])
    tr = json.load(open(out)); line = LineString(tr['geometry']['coordinates'])
    cs = list(line.coords) if name == 'midland-ute-94' else clip(line.coords)   # the 1894 piece is shifted first (midland()), then clipped
    cs = [[round(x, 6), round(y, 6)] for x, y in despike(cs)]
    json.dump({'type': 'Feature', 'properties': {'sources': src, 'method': tr['properties']['method'] + '; clipped to the map box',
               'median_offset_m': tr['properties']['median_offset_m'], 'weak_points': tr['properties']['weak_points']},
               'geometry': {'type': 'LineString', 'coordinates': cs}}, open(f'gis/rails/ext-{name}.geojson', 'w'))
for n in (sys.argv[1:] or JOBS): run(n)

def midland():
    """Colorado Midland up Ute Pass: the 1909 trace to the sheet edge (-105.0), then the 1894 trace shifted so it meets it."""
    import math
    a = json.load(open('gis/rails/ext-midland-ute-09.geojson')); b = json.load(open('gis/rails/ext-midland-ute-94.geojson'))
    ac = a['geometry']['coordinates']; bc = b['geometry']['coordinates']
    dx, dy = ac[-1][0] - bc[0][0], ac[-1][1] - bc[0][1]
    L = LineString(despike(clip(ac + [[x + dx, y + dy] for x, y in bc[1:]])))
    shift = round(math.hypot(dx * 86700, dy * 111000))
    json.dump({'type': 'Feature', 'properties': {'sources': a['properties']['sources'] + '; west of -105.0: ' + b['properties']['sources'] +
               f'; the 1894 trace is shifted {shift} m (east {dx * 86700:.0f} m, north {dy * 111000:.0f} m) to meet the 1909 trace at the sheet edge, where the two sheets draw the line that far apart',
               'method': a['properties']['method']}, 'geometry': {'type': 'LineString', 'coordinates': [[round(x, 6), round(y, 6)] for x, y in L.coords]}},
              open('gis/rails/ext-midland-ute.geojson', 'w'))
    print('midland: shift', shift, 'm; end', L.coords[-1])
if not sys.argv[1:] or 'midland-ute-94' in sys.argv[1:] or 'midland-ute-09' in sys.argv[1:]: midland()
