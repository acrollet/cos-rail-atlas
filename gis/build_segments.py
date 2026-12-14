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

import heapq, math
def _reversals(line):
    """Count places where the line doubles back on itself (a turn of more than about 135 degrees)."""
    c = list(line.coords); n = 0
    for a, b, d in zip(c, c[1:], c[2:]):
        v1 = (b[0]-a[0], (b[1]-a[1])*1.28); v2 = (d[0]-b[0], (d[1]-b[1])*1.28)
        m = math.hypot(*v1) * math.hypot(*v2)
        if m and (v1[0]*v2[0] + v1[1]*v2[1]) / m < -0.7: n += 1
    return n
def street_path(names, a, b, gap=0.0004):
    """Shortest path along the named street's TIGER edges between the vertices nearest a and b; dead ends closer
    than `gap` (degrees) to another piece of the street are bridged. Used where the
    stitched centreline doubles back (divided carriageways, ramps that share the street name)."""
    adj = {}
    for f in ROADS:
        if f['properties']['name'] not in names.split('|'): continue
        g = shape(f['geometry'])
        for l in getattr(g, 'geoms', [g]):
            c = [tuple(round(v, 6) for v in p) for p in l.coords]
            for p, q in zip(c, c[1:]):
                w = math.hypot(p[0]-q[0], (p[1]-q[1])*1.28)
                adj.setdefault(p, []).append((q, w)); adj.setdefault(q, []).append((p, w))
    if not adj: return None
    comp = {}                                            # bridge gaps between separate TIGER pieces (dead end to the
    for p0 in adj:                                       # nearest vertex of another piece, if closer than `gap`)
        if p0 in comp: continue
        stack = [p0]; comp[p0] = p0
        while stack:
            u = stack.pop()
            for v, _ in adj[u]:
                if v not in comp: comp[v] = p0; stack.append(v)
    for p in [p for p in adj if len(adj[p]) == 1]:
        cand = [(math.hypot(p[0]-q[0], (p[1]-q[1])*1.28), q) for q in adj if comp[q] != comp[p]]
        if cand:
            w, q = min(cand)
            if w < gap: adj[p].append((q, w)); adj[q].append((p, w))
    near = lambda pt: min(adj, key=lambda v: (v[0]-pt.x)**2 + ((v[1]-pt.y)*1.28)**2)
    s, t = near(a), near(b)
    dist, prev, pq = {s: 0}, {}, [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t: break
        if d > dist[u]: continue
        for v, w in adj[u]:
            if d + w < dist.get(v, 1e9): dist[v] = d + w; prev[v] = u; heapq.heappush(pq, (d + w, v))
    if t not in dist: return None
    path = [t]
    while path[-1] != s: path.append(prev[path[-1]])
    from shapely.geometry import LineString
    return LineString(path[::-1]) if len(path) > 1 else None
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
    if b is not None:   # where the stitched centreline doubles back or detours (divided carriageways, ramps and
        sp = street_path(r['street'], a, b) or street_path(r['street'], a, b, gap=0.003)   # loops that share the street's name), take the shortest path along it
        if sp is not None and not _reversals(sp) and (_reversals(seg) or seg.length > 1.05 * sp.length):
            seg = sp; props['geometry_source'] = 'TIGER 2024 centreline, shortest path along the street (approximate)'
        elif _reversals(seg): problems.append((r['id'], 'centreline doubles back'))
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
# Junction snap: where two segments both end at the same named cross street but their ends lie apart (the street
# is offset or changes name there, e.g. E and W Tyler St at N Cascade Ave), the second segment is extended straight
# to the first one's end, at most 80 m, so the line is continuous. Each snapped end is recorded in the geometry source.
def _m(p, q): return math.hypot((p[0]-q[0]) * 111000 * 0.779, (p[1]-q[1]) * 111000)
def _ends(f):
    c = f['geometry']['coordinates']
    return (c[0], c[-1]) if f['geometry']['type'] == 'LineString' else (c[0][0], c[-1][-1])
def _names(f): return {(f['properties'].get(k) or '').strip().lower() for k in ('from_street', 'to_street')} - {''}
for i, f in enumerate(feats):
    for g in feats[i+1:]:
        if f['geometry']['type'] != 'LineString' or g['geometry']['type'] != 'LineString': continue
        if not (_names(f) & _names(g)): continue
        fe, ge = _ends(f), _ends(g)
        if min(_m(p, q) for p in fe for q in ge) < 1: continue
        d, pi, qi = min((_m(p, q), pi, qi) for pi, p in enumerate(fe) for qi, q in enumerate(ge))
        if d >= 80: continue
        cs = g['geometry']['coordinates'] = [list(c) for c in g['geometry']['coordinates']]
        new = [list(fe[pi])] + cs if qi == 0 else cs + [list(fe[pi])]
        if _reversals(LineString(new)): continue          # joining would double the line back on itself
        cs[:] = new
        g['properties']['geometry_source'] += f"; end joined to {f['properties']['id']} at the shared cross street ({d:.0f} m)"
        print('junction snap:', g['properties']['id'], '->', f['properties']['id'], f'{d:.0f} m')
# Loop corner snap (owner request 2026-12-13, loops depicted): the sides of a drawn loop are cut from different
# streets, and where a street is a divided boulevard (Nevada Ave) the corners miss by about 10 m. Segments with the
# same `line` whose name contains "loop" have an end moved onto the nearest end of another side of that loop when the
# two lie 1-25 m apart, so the ring closes. Each snapped end is recorded in the geometry source.
_loops = {}
for f in feats:
    ln = (f['properties'].get('line') or '')
    if 'loop' in ln.lower() and f['geometry']['type'] == 'LineString': _loops.setdefault(ln, []).append(f)
for ln, fs in _loops.items():
    for i, f in enumerate(fs):
        for g in fs[i+1:]:
            fe, ge = _ends(f), _ends(g)
            d, pi, qi = min((_m(p, q), pi, qi) for pi, p in enumerate(fe) for qi, q in enumerate(ge))
            if not 1 <= d <= 25: continue
            cs = g['geometry']['coordinates'] = [list(c) for c in g['geometry']['coordinates']]
            if qi == 0: cs[0] = list(fe[pi])
            else: cs[-1] = list(fe[pi])
            g['properties']['geometry_source'] += f"; loop corner joined to {f['properties']['id']} ({d:.0f} m)"
            print('loop corner snap:', g['properties']['id'], '->', f['properties']['id'], f'{d:.0f} m')
json.dump({'type': 'FeatureCollection', 'features': feats}, open('gis/streetcar-segments.geojson', 'w'), indent=0)

def piece_path(geom, a_txt, b_txt, bridge_m):
    """Shortest path through the parts of geom from the vertex nearest a to the vertex nearest b. The stated ends
    are added to the line when they lie off it (within 150 m), so a junction given as an end is touched exactly."""
    from shapely.geometry import LineString
    K = 1 / 111000.0                                      # metres to degrees of latitude
    a = tuple(map(float, a_txt.split())); b = tuple(map(float, b_txt.split()))
    adj = {}
    lines = list(getattr(geom, 'geoms', [geom]))
    for l in lines:
        c = [tuple(round(v, 6) for v in p) for p in l.coords]
        for p, q in zip(c, c[1:]):
            w = math.hypot(p[0]-q[0], (p[1]-q[1])*1.28)
            adj.setdefault(p, []).append((q, w)); adj.setdefault(q, []).append((p, w))
    comp = {}
    for p0 in adj:
        if p0 in comp: continue
        st = [p0]; comp[p0] = p0
        while st:
            u = st.pop()
            for v, _ in adj[u]:
                if v not in comp: comp[v] = p0; st.append(v)
    for p in list(adj):
        cand = [(math.hypot(p[0]-q[0], (p[1]-q[1])*1.28), q) for q in adj if comp[q] != comp[p]]
        if cand:
            w, q = min(cand)
            if w < bridge_m * K * 1.28: adj[p].append((q, w)); adj[q].append((p, w))
    near = lambda pt: min(adj, key=lambda v: (v[0]-pt[0])**2 + ((v[1]-pt[1])*1.28)**2)
    s0, t0 = near(a), near(b)
    dist, prev, pq = {s0: 0}, {}, [(0, s0)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t0: break
        if d > dist[u]: continue
        for v, w in adj[u]:
            if d + w < dist.get(v, 1e9): dist[v] = d + w; prev[v] = u; heapq.heappush(pq, (d + w, v))
    if t0 not in dist: return None
    path = [t0]
    while path[-1] != s0: path.append(prev[path[-1]])
    path = path[::-1]
    gap = lambda p, q: math.hypot(p[0]-q[0], (p[1]-q[1])*1.28) / K / 1.28
    if 0.5 < gap(a, path[0]) < 150: path.insert(0, a)
    if 0.5 < gap(b, path[-1]) < 150: path.append(b)
    return LineString(path)
# Steam, cog and incline lines: gis/steam-segments.csv, geometry from TIGER rails ('rail:i+j'), TIGER roads on old
# grades ('road:Name'), traced lines ('file:gis/rails/<name>.geojson') or gis/overrides/<id>.geojson ('ovr'); parts joined with '+'. With path_from and path_to
# ('lon lat') the line is the single path between them through those parts (see piece_path).
RAILS = json.load(open('gis/base/tiger2024-rails-cos.geojson'))['features']
sfeats = []
def splice_in(line, piece):
    """Replace the stretch of `line` between the points nearest the two ends of `piece` with `piece` (a traced
    alignment that leaves and rejoins the corridor). The piece is oriented along the line; its ends are joined to the
    line exactly at the projected points."""
    from shapely.geometry import LineString, Point
    pc = list(piece.coords)
    da, db = line.project(Point(pc[0])), line.project(Point(pc[-1]))
    if da > db: pc.reverse(); da, db = db, da
    head = list(substring(line, 0, da).coords) if da > 0 else [line.coords[0]]
    tail = list(substring(line, db, line.length).coords) if db < line.length else [line.coords[-1]]
    return LineString(head + pc + tail)
for r in csv.DictReader(open('gis/steam-segments.csv')):
    parts = []; spec = r['geom']; splices = []; extends = []; files = []; eras = []
    if spec == 'ovr':
        parts.append(shape(json.load(open(f"gis/overrides/{r['id']}.geojson"))['geometry']))
    else:
        kind = None
        for tok in spec.split('+'):
            if ':' in tok: kind, tok = tok.split(':', 1)
            if kind == 'splice': splices.append(tok); continue
            if kind == 'extend': extends.append(tok); continue
            if kind == 'era': eras.append(tok); continue
            if kind == 'rail': parts.append(shape(RAILS[int(tok)]['geometry']))
            elif kind == 'file':   # a traced line (gis/rails/*.geojson, one Feature with a 'sources' property)
                parts.append(shape(json.load(open(tok))['geometry'])); files.append(tok)
            elif kind == 'road':
                g = street(tok)
                if g is None: problems.append((r['id'], 'road not found: ' + tok))
                else: parts.append(g)
    if not parts: problems.append((r['id'], 'no geometry')); continue
    u = unary_union(parts); m = linemerge(u) if u.geom_type == 'MultiLineString' else u
    if r.get('path_from') and r.get('path_to'):
        # one line between two stated ends through the pieces: drops divided-carriageway duplicates, loops and spurs,
        # and bridges gaps between pieces up to bridge_m metres (straight; stated in the row's notes)
        pth = piece_path(m, r['path_from'], r['path_to'], float(r.get('bridge_m') or 120))
        if pth is None: problems.append((r['id'], 'no path between path_from and path_to'))
        else: m = pth
    # 'splice:<file>' (gis/steam-segments.csv geom): a traced stretch that replaces part of the corridor
    for sp in splices:
        if m.geom_type != 'LineString': problems.append((r['id'], 'splice needs a single line')); continue
        m = splice_in(m, shape(json.load(open(sp))['geometry']))
    # 'extend:<file>': a traced piece that carries the line past one of its ends. The piece starts on or near the
    # line; the line is cut at the point nearest the piece's start and the piece is appended from there.
    for ex in extends:
        if m.geom_type != 'LineString': problems.append((r['id'], 'extend needs a single line')); continue
        pc = list(shape(json.load(open(ex))['geometry']).coords); d = m.project(Point(pc[0]))
        if d < m.length / 2:   # piece leaves from the start end: reverse, extend, reverse back
            rev = LineString(list(m.coords)[::-1]); d = rev.project(Point(pc[0]))
            m = LineString((list(substring(rev, 0, d).coords) + pc)[::-1])
        else:
            m = LineString(list(substring(m, 0, d).coords) + pc)
    props = {k: (v or None) for k, v in r.items()}
    # 'era:<from>|<to>|<file>|<feature id>|<tracks>' (GOAL-5 C3): a trace that holds only for one edition's dates (a
    # Sanborn sheet). The line spliced with it is stored as era_geometries [{from, to, geometry, ...}]; the segment's
    # own geometry (all other dates) is unchanged. Readers that do not know era_geometries draw the segment as before.
    for er in eras:
        frm, to, fn, fid, ntr = er.split('|')
        tf = [f for f in json.load(open(fn))['features'] if f['properties']['id'] == fid]
        if not tf or m.geom_type != 'LineString': problems.append((r['id'], 'era trace not found or line not single: ' + er)); continue
        # taper: join the trace from points TAPER (about 30 m) along the line before and after its ends, so the splice
        # does not step sideways where the trace starts off the line (sheet 61: about 6 m)
        from shapely.geometry import LineString as _LS
        pc = list(shape(tf[0]['geometry']).coords); TAPER = 0.0003
        da, db = m.project(Point(pc[0])), m.project(Point(pc[-1]))
        if da > db: pc.reverse(); da, db = db, da
        if m.distance(Point(pc[0])) > 1e-5: pc.insert(0, m.interpolate(max(0, da - TAPER)).coords[0])
        if m.distance(Point(pc[-1])) > 1e-5: pc.append(m.interpolate(min(m.length, db + TAPER)).coords[0])
        em = splice_in(m, _LS(pc))
        props.setdefault('era_geometries', []).append({'from': frm, 'to': to, 'geometry': mapping(em), 'trace': fid,
            'tracks': int(ntr) if ntr else None, 'source': tf[0]['properties']['sources'] + ': ' + tf[0]['properties']['label']})
    props['geometry_source'] = 'TIGER 2024 rails/roads on the old grade (approximate)' if spec != 'ovr' else 'hand-placed override'
    if files: props['geometry_source'] = ('traced: ' if len(files) == len(parts) else props['geometry_source'] + '; traced: ') + '; '.join(json.load(open(f))['properties'].get('sources', f) for f in files)
    if splices: props['geometry_source'] += '; spliced: ' + ', '.join(json.load(open(sp))['properties'].get('sources', sp) for sp in splices)
    if extends: props['geometry_source'] += '; extended: ' + ', '.join(json.load(open(ex))['properties'].get('sources', ex) for ex in extends)
    sfeats.append({'type': 'Feature', 'properties': props, 'geometry': mapping(m)})
json.dump({'type': 'FeatureCollection', 'features': sfeats}, open('gis/steam-segments.geojson', 'w'), indent=0)
print(len(sfeats), 'steam/cog/incline segments')
print(len(feats), 'segments;', 'problems:', problems)
