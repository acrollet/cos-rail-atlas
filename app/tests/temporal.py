#!/usr/bin/env python3
"""Find segment ends that dangle in time: an end that touches nothing in service at that month,
although it touches something in some other month (or nothing ever). Mirrors the app's date rules."""
import json, sys, re
from shapely.geometry import shape, Point
from pyproj import Transformer
from shapely.ops import transform
TR = Transformer.from_crs(4326, 32613, always_xy=True).transform
A = json.load(open(sys.argv[1]))
SC_END, ALL_END, T0, T1 = 1932*12+3, 1971*12+11, 1871*12, 1971*12+11
def mon(d, end=False):
    if not d: return None
    s = (d.get('to') if end else d.get('from')) or d.get('from') or d.get('to')
    if not s: return None
    m = re.match(r'(\d{4})(?:-(\d{2}))?', s)
    if not m: return None
    i = int(m[1])*12 + (int(m[2])-1 if m[2] else (11 if end else 0))
    if end and d.get('precision') == 'by' and s[8:10] == '01': i -= 1
    return i
S = {}
for k, s in A['segments'].items():
    a = mon(s['valid_from']); a = 1887*12 if a is None else a
    b = mon(s['valid_to'], True); b = (SC_END if s['mode'] == 'streetcar' else ALL_END) if b is None else b
    g = transform(TR, shape(s['geometry']))
    S[k] = dict(a=a, b=b, g=g, mode=s['mode'], name=s['line_name'])
P = {}
for k, p in A['places'].items():
    if p.get('lat') is None: continue
    a = mon(p.get('valid_from')) or T0; b = mon(p.get('valid_to'), True) or ALL_END
    P[k] = dict(a=a, b=b, g=transform(TR, Point(p['lon'], p['lat'])))
BOX = transform(TR, shape({'type': 'Polygon', 'coordinates': [[[-104.933, 38.777], [-104.747, 38.777], [-104.747, 38.893], [-104.933, 38.893], [-104.933, 38.777]]]}))
def ends(g):
    gs = list(g.geoms) if g.geom_type.startswith('Multi') else [g]
    return [Point(gs[0].coords[0]), Point(gs[-1].coords[-1])]
TOL = 30
out = []
for k, s in S.items():
    for i, e in enumerate(ends(s['g'])):
        if not BOX.contains(e): continue
        near = [j for j, o in S.items() if j != k and o['g'].distance(e) < TOL]
        nearp = [j for j, o in P.items() if o['g'].distance(e) < 60]
        # months of this segment's life when the end touches nothing in service
        bad = []
        for t in range(max(s['a'], T0), min(s['b'], T1) + 1):
            if any(S[j]['a'] <= t <= S[j]['b'] for j in near) or any(P[j]['a'] <= t <= P[j]['b'] for j in nearp):
                continue
            bad.append(t)
        if bad and near:  # touches something, but not always
            # compress to ranges
            rs = []; st = pv = bad[0]
            for t in bad[1:]:
                if t != pv + 1: rs.append((st, pv)); st = t
                pv = t
            rs.append((st, pv))
            f = lambda t: f'{t//12}-{t%12+1:02d}'
            out.append((k, i, s['mode'], [f'{f(a)}..{f(b)}' for a, b in rs], near))
for o in sorted(out):
    print(o[0], 'start' if o[1] == 0 else 'end', o[2], o[3][:4], ('+%d more' % (len(o[3]) - 4)) if len(o[3]) > 4 else '', 'touches', o[4][:4])
print(len(out), 'ends dangle in part of their life')
