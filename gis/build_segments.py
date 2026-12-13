#!/usr/bin/env python3
"""Build gis/streetcar-segments.geojson from gis/segments.csv using TIGER 2024 road centrelines
(gis/base/tiger2024-roads-cos.geojson, US Census, public domain). Each row names a street and two
cross streets ('|' separates alternative names); the segment is cut between the intersections.
An empty to_street runs to the far end of the street. Geometry is the modern centreline, an
approximation of the historic track until traced from georeferenced historic maps.
A file gis/overrides/<id>.geojson (one Feature) replaces the computed geometry for that row."""
import csv, json
from shapely.geometry import shape, mapping, Point
from shapely.ops import linemerge, substring, unary_union
ROADS = json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']
def street(names):
    geoms = [shape(f['geometry']) for f in ROADS if f['properties']['name'] in names.split('|')]
    if not geoms: return None
    u = unary_union(geoms)
    return linemerge(u) if u.geom_type == 'MultiLineString' else u
def cross_pt(line, names):
    other = street(names)
    if other is None: return None
    x = line.intersection(other)
    if x.is_empty: return None
    pts = [g for g in getattr(x, 'geoms', [x]) if g.geom_type == 'Point'] or [x.centroid]
    return pts[0]
feats, problems = [], []
import os
for r in csv.DictReader(open('gis/segments.csv')):
    ovp = f"gis/overrides/{r['id']}.geojson"
    if os.path.exists(ovp):
        o = json.load(open(ovp)); props = {k: (v or None) for k, v in r.items()}
        props['geometry_source'] = o['properties'].get('geometry_source', 'override')
        feats.append({'type': 'Feature', 'properties': props, 'geometry': o['geometry']}); continue
    s = street(r['street'])
    if s is None: problems.append((r['id'], 'street not found')); continue
    parts = list(getattr(s, 'geoms', [s]))
    best = None
    for part in parts:
        a = cross_pt(part, r['from_street'])
        if a is None: continue
        b = cross_pt(part, r['to_street']) if r['to_street'] else None
        if r['to_street'] and b is None: continue
        best = (part, a, b); break
    if best is None and len(parts) > 1:
        # stitch parts into one line (ordered along the street's main axis); small gaps are bridged
        from shapely.geometry import LineString
        xs = [c for p in parts for c in p.coords]
        span_x = max(c[0] for c in xs) - min(c[0] for c in xs); span_y = max(c[1] for c in xs) - min(c[1] for c in xs)
        k = 0 if span_x >= span_y else 1
        ordered = sorted(parts, key=lambda p: min(c[k] for c in p.coords))
        coords = []
        for p in ordered:
            cs = list(p.coords)
            if cs[0][k] > cs[-1][k]: cs.reverse()
            coords += cs
        part = LineString(coords)
        a = cross_pt(part, r['from_street']); b = cross_pt(part, r['to_street']) if r['to_street'] else None
        if a is not None and (b is not None or not r['to_street']): best = (part, a, b)
    if best is None: problems.append((r['id'], 'cross streets not found')); continue
    part, a, b = best
    da = part.project(a)
    db = part.project(b) if b is not None else (part.length if da < part.length/2 else 0)
    seg = substring(part, min(da, db), max(da, db))
    props = {k: (v or None) for k, v in r.items()}
    props['geometry_source'] = 'TIGER 2024 centreline (approximate)'
    feats.append({'type': 'Feature', 'properties': props, 'geometry': mapping(seg)})
# Manual segments where the historic street no longer exists in TIGER
from shapely.geometry import LineString
def _u(n): return street(n)
def _manual(rid, a_street, a_cross, to_street, note):
    a = _u(a_street).intersection(_u(a_cross))
    a = list(getattr(a, 'geoms', [a]))[0]
    tgt = _u(to_street)
    b = tgt.interpolate(tgt.project(a))
    return a, b
for r in csv.DictReader(open('gis/segments.csv')):
    if r['id'] == 'elpaso-1':
        a, b = _manual(r['id'], 'N El Paso St', 'E Kiowa St', 'E Pikes Peak Ave', '')
        props = {k: (v or None) for k, v in r.items()}
        props['geometry_source'] = 'Manual: straight line from N El Paso St x E Kiowa St due to E Pikes Peak Ave; El Paso St no longer runs through this block'
        feats.append({'type': 'Feature', 'properties': props, 'geometry': mapping(LineString([a, b]))})
        problems = [p for p in problems if p[0] != 'elpaso-1']
json.dump({'type': 'FeatureCollection', 'features': feats}, open('gis/streetcar-segments.geojson', 'w'), indent=0)
# Steam, cog and incline lines: gis/steam-segments.csv, geometry from TIGER rails ('rail:i+j'), TIGER roads on old
# grades ('road:Name'), or gis/overrides/<id>.geojson ('ovr'); parts joined with '+'.
RAILS = json.load(open('gis/base/tiger2024-rails-cos.geojson'))['features']
sfeats = []
for r in csv.DictReader(open('gis/steam-segments.csv')):
    parts = []; spec = r['geom']
    if spec == 'ovr':
        parts.append(shape(json.load(open(f"gis/overrides/{r['id']}.geojson"))['geometry']))
    else:
        kind = None
        for tok in spec.split('+'):
            if ':' in tok: kind, tok = tok.split(':', 1)
            if kind == 'rail': parts.append(shape(RAILS[int(tok)]['geometry']))
            elif kind == 'road':
                g = street(tok)
                if g is None: problems.append((r['id'], 'road not found: ' + tok))
                else: parts.append(g)
    if not parts: problems.append((r['id'], 'no geometry')); continue
    u = unary_union(parts); m = linemerge(u) if u.geom_type == 'MultiLineString' else u
    props = {k: (v or None) for k, v in r.items()}
    props['geometry_source'] = 'TIGER 2024 rails/roads on the old grade (approximate)' if spec != 'ovr' else 'hand-placed override'
    sfeats.append({'type': 'Feature', 'properties': props, 'geometry': mapping(m)})
json.dump({'type': 'FeatureCollection', 'features': sfeats}, open('gis/steam-segments.geojson', 'w'), indent=0)
print(len(sfeats), 'steam/cog/incline segments')
print(len(feats), 'segments;', 'problems:', problems)
