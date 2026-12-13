#!/usr/bin/env python3
"""Generate subway-style (octilinear) diagrams of the routes as operated (docs/GOAL-3.md C2).

Input: atlas/dist/atlas.json (routes and segments). Parameters: gis/schematic-params.json.
Output: atlas/dist/schematic.json: one diagram per route snapshot date.

Method (no hand placement; every output is regenerated from the model):
  1. Nodes are segment ends, merged within `merge_m` metres. Edges are the route-linked segments.
  2. Chains of degree-2 nodes are collapsed, so a diagram edge runs between junctions and termini and carries the
     list of segments it stands for.
  3. Node positions are the geographic positions, projected to metres, then compressed radially about the centre
     (r -> r_ref * (r / r_ref) ** exponent), so the dense centre opens up and long country runs shrink, then snapped
     to a grid of `grid` units. Nodes that land on the same grid point are nudged apart.
  4. Each edge is drawn as at most two legs: a 45-degree leg and a horizontal or vertical leg (the "octilinear L"),
     so every line is at 0, 45 or 90 degrees. Which leg comes first is chosen to keep the bend nearer the junction.
  5. Routes that share an edge are drawn side by side, offset by `line_gap`.
Generated, not tidied by hand: if a diagram reads badly, change the parameters and regenerate."""
import json, math, os, re, sys
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform as _tr

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(R)
A = json.load(open('atlas/dist/atlas.json'))
P = json.load(open('gis/schematic-params.json'))
to_m = Transformer.from_crs('EPSG:4326', 'EPSG:32613', always_xy=True).transform
PALETTE = P['palette']
transform_m = lambda g: _tr(lambda x, y, z=None: to_m(x, y), g)

def ends(seg):
    g = shape(seg['geometry']); ls = list(getattr(g, 'geoms', [g]))
    a = ls[0].coords[0]; b = ls[-1].coords[-1]
    if len(ls) > 1:       # a multi-part line: take the two ends farthest apart
        pts = [p for l in ls for p in (l.coords[0], l.coords[-1])]
        a, b = max(((p, q) for p in pts for q in pts), key=lambda pq: math.dist(to_m(*pq[0]), to_m(*pq[1])))
    return to_m(*a), to_m(*b)

def build(snapshot, routes):
    cx, cy = to_m(*P['centre'])
    nodes, edges = [], []          # nodes: [x, y]; edges: (u, v, seg_id)
    def node(p):
        for i, q in enumerate(nodes):
            if math.dist(p, q) <= P['merge_m']: return i
        nodes.append(list(p)); return len(nodes) - 1
    segroutes = {}
    for r in routes:
        for l in r['segments']: segroutes.setdefault(l['id'], []).append(r['id'])
    # segments every route of the snapshot shares but no source assigns to one route (the central loop): drawn grey
    for sid in P.get('shared', {}).get(snapshot, []):
        segroutes.setdefault(sid, ['shared'])
    geoms = {}
    for sid in segroutes:
        a, b = ends(A['segments'][sid])
        node(a), node(b)
        g = shape(A['segments'][sid]['geometry'])
        geoms[sid] = transform_m(g)
    # an edge is split where another segment's end (a node) lies on it, e.g. where a route leaves the central loop
    # part-way along one side; otherwise the route would not touch the loop in the diagram
    for sid, g in geoms.items():
        a, b = ends(A['segments'][sid])
        u, v = node(a), node(b)
        on = sorted((g.project(Point(q)), i) for i, q in enumerate(nodes)
                    if i not in (u, v) and g.distance(Point(q)) <= P['merge_m'])
        da = g.project(Point(nodes[u]))
        seq = [u] + [i for _, i in (on if da <= g.length / 2 else on[::-1])] + [v]
        for x, y in zip(seq, seq[1:]):
            if x != y: edges.append((x, y, sid))
    # collapse degree-2 chains whose edges carry the same set of routes
    adj = {}
    for i, (u, v, s) in enumerate(edges):
        adj.setdefault(u, []).append(i); adj.setdefault(v, []).append(i)
    used, chains = set(), []
    key = lambda i: tuple(sorted(segroutes[edges[i][2]]))
    def walk(start, ei):
        path, segs, cur = [start], [], start
        while True:
            used.add(ei); u, v, s = edges[ei]; segs.append(s)
            nxt = v if u == cur else u; path.append(nxt); cur = nxt
            nb = [e for e in adj[cur] if e not in used]
            if len(adj[cur]) != 2 or not nb or key(nb[0]) != key(ei): break
            ei = nb[0]
        return path, segs
    for n in adj:
        if len(adj[n]) != 2:
            for ei in adj[n]:
                if ei not in used: chains.append(walk(n, ei))
    for ei in range(len(edges)):
        if ei not in used: chains.append(walk(edges[ei][0], ei))
    # a chain that closes on itself (a loop with one way in) would collapse to a point: keep each of its nodes
    split = []
    for path, segs in chains:
        if path[0] == path[-1] and len(path) > 2:
            split += [([x, y], [sg]) for x, y, sg in zip(path, path[1:], segs)]
        else: split.append((path, segs))
    chains = split
    keep = sorted({c[0][0] for c in chains} | {c[0][-1] for c in chains})
    # positions: radial compression and grid snapping
    pos = {}
    for n in keep:
        x, y = nodes[n][0] - cx, nodes[n][1] - cy
        r = math.hypot(x, y)
        k = (P['r_ref'] * (r / P['r_ref']) ** P['exponent'] / r) if r else 0
        gx, gy = round(x * k / P['unit']), round(-y * k / P['unit'])
        while (gx, gy) in pos.values(): gx += 1
        pos[n] = (gx, gy)
    xs = [p[0] for p in pos.values()]; ys = [p[1] for p in pos.values()]
    x0, y0 = min(xs) - 2, min(ys) - 2
    G = P['grid']
    XY = {n: ((p[0] - x0) * G, (p[1] - y0) * G) for n, p in pos.items()}
    W, H = (max(xs) - x0 + 2) * G, (max(ys) - y0 + 2) * G
    color = {r['id']: PALETTE[i % len(PALETTE)] for i, r in enumerate(routes)}
    color['shared'] = P['shared_color']
    lines, drawn = [], []
    for path, segs in chains:
        a, b = XY[path[0]], XY[path[-1]]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = min(abs(dx), abs(dy))
        diag = (math.copysign(d, dx), math.copysign(d, dy))
        # diagonal first when the start is a junction (degree > 2), else straight first
        if len(adj.get(path[0], [])) > 2:
            pts = [a, (a[0] + diag[0], a[1] + diag[1]), b]
        else:
            pts = [a, (b[0] - diag[0], b[1] - diag[1]), b]
        pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
        rs = sorted(set(r for s in segs for r in segroutes[s]))
        if 'shared' in rs and len(rs) > 1: rs.remove('shared')
        for i, rid in enumerate(rs):
            off = (i - (len(rs) - 1) / 2) * P['line_gap']
            lines.append({'route': None if rid == 'shared' else rid, 'color': color[rid], 'segments': segs, 'points': offset(pts, off)})
        drawn.append((path, segs, pts))
    term = [n for n in keep if len(adj[n]) == 1]
    stops = []
    for n in keep:
        near = [p for p in A['places'].values() if p.get('lon') is not None and math.dist(to_m(p['lon'], p['lat']), nodes[n]) < P['label_m']]
        lab = near[0]['name'].split(' (')[0] if near and (n in term or len(adj[n]) > 2) else None
        stops.append({'x': XY[n][0], 'y': XY[n][1], 'terminal': n in term, 'junction': len(adj[n]) > 2, 'label': lab})
    # visual review 2 (A12): stops named from the sources, not only from places beside a node.
    # (a) a terminal with no place near it is named by where the trains go, as the timetable rows of the routes on
    #     that line print it ("northbound to Denver", "southbound from Denver", "up to Summit"); a destination
    #     printed with "only" is a short working and is skipped. (b) depots that the routes' timetable rows name and
    #     that have a position become stops on their line, placed along the drawn edge in proportion to the ground.
    svc = {x['id']: x for x in A.get('services', [])}
    opp = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
    def heads(d):
        d = d or ''; out = []
        m = re.match(r'(north|south|east|west)bound\b(.*)', d)
        if m:
            h, rest = m[1], m[2]
            for x in re.findall(r'\bto ([A-Z][A-Za-z .]+?)(?=[;),]|$| only| via)', rest):
                if not re.search(r'\bto ' + re.escape(x) + r' only', rest): out.append((h, x.strip()))
            for x in re.findall(r'\bfrom ([A-Z][A-Za-z .]+?)(?=[;),]|$| via)', rest): out.append((opp[h], x.strip()))
            pm = re.search(r'([A-Z][A-Za-z .]+?)-([A-Z][A-Za-z .]+?)(?=[;),]|$)', rest)
            if pm and 'Colorado Springs' in (pm[1].strip(), pm[2].strip()):
                if pm[2].strip() == 'Colorado Springs': out.append((opp[h], pm[1].strip()))
                else: out.append((h, pm[2].strip()))
        m = re.match(r'(up|down) (?:to|from) ([A-Z][A-Za-z .]+)', d)
        if m: out.append(('up', m[2].strip()))
        return out
    rsvc = {}
    for r in routes:
        for sv in r.get('services') or []:
            if sv in svc: rsvc.setdefault(r['id'], []).append(svc[sv])
    seg_at = {}
    for path, segs, pts in drawn:
        seg_at.setdefault(path[0], segs[0]); seg_at.setdefault(path[-1], segs[-1])
    for n, st in zip(keep, stops):
        if st['label'] or not st['terminal'] or n not in seg_at: continue
        sid = seg_at[n]; sg = A['segments'][sid]
        a, b = ends(sg); far = b if math.dist(a, nodes[n]) < math.dist(b, nodes[n]) else a
        dx, dy = nodes[n][0] - far[0], nodes[n][1] - far[1]
        h = ('east' if dx > 0 else 'west') if abs(dx) > abs(dy) else ('north' if dy > 0 else 'south')
        dests = []
        for rid in segroutes.get(sid, []):
            for sv in rsvc.get(rid, []):
                for hh, x in heads(sv.get('direction')):
                    if (hh == h or (hh == 'up' and sg.get('mode') == 'cog')) and x != 'Colorado Springs': dests.append(x)
        if dests: st['label'] = 'to ' + max(dests, key=lambda x: (dests.count(x), -dests.index(x)))   # the most printed
    for r in routes:
        for sv in rsvc.get(r['id'], []):
            pl = A['places'].get(sv.get('place') or '')
            if not pl or pl.get('lon') is None: continue
            pm_ = to_m(pl['lon'], pl['lat'])
            best = None
            for path, segs, pts in drawn:
                if not set(segs) & {l['id'] for l in r['segments']}: continue
                dd = min(geoms[x].distance(Point(pm_)) for x in segs)
                if dd < 150 and (best is None or dd < best[0]): best = (dd, path, segs, pts)
            if not best: continue
            _, path, segs, pts = best
            da, db = math.dist(nodes[path[0]], pm_), math.dist(nodes[path[-1]], pm_)
            f = da / ((da + db) or 1)
            L = sum(math.dist(p, q) for p, q in zip(pts, pts[1:])); want = f * L; xy = list(pts[0])
            for p, q in zip(pts, pts[1:]):
                l_ = math.dist(p, q)
                if want <= l_: xy = [p[0] + (q[0] - p[0]) * want / (l_ or 1), p[1] + (q[1] - p[1]) * want / (l_ or 1)]; break
                want -= l_; xy = list(q)
            name = pl['name'].split(' (')[0]
            if any(x['label'] == name for x in stops): continue
            near = [x for x in stops if math.dist((x['x'], x['y']), xy) < P['grid'] * 1.5]
            if near:
                if not near[0]['label']: near[0]['label'] = name
                continue
            stops.append({'x': round(xy[0], 1), 'y': round(xy[1], 1), 'terminal': False, 'junction': False, 'label': name, 'depot': True})
    seen = set()
    for st in stops:                       # one label per place
        if st['label'] in seen: st['label'] = None
        elif st['label']: seen.add(st['label'])
    return {'snapshot': snapshot, 'label': routes[0]['snapshot_label'], 'width': W, 'height': H,
            'routes': [{'id': r['id'], 'name': r['name'], 'color': color[r['id']]} for r in routes],
            'lines': lines, 'stops': stops, 'params': P}

def offset(pts, d):
    if not d: return [list(p) for p in pts]
    out = []
    for i, p in enumerate(pts):
        nv = []
        for a, b in ((pts[i - 1], p) if i else (None, None), (p, pts[i + 1]) if i < len(pts) - 1 else (None, None)):
            if a is None: continue
            L = math.dist(a, b) or 1; nv.append(((b[1] - a[1]) / L, -(b[0] - a[0]) / L))
        nx, ny = sum(v[0] for v in nv), sum(v[1] for v in nv); L = math.hypot(nx, ny) or 1
        cos = max(0.5, (nx * nv[0][0] + ny * nv[0][1]) / L) if nv else 1
        out.append([round(p[0] + d * nx / L / cos, 1), round(p[1] + d * ny / L / cos, 1)])
    return out

if __name__ == '__main__':
    snaps = {}
    for r in A.get('routes', {}).values():
        if r['segments']: snaps.setdefault(r['snapshot'], []).append(r)
    out = [build(s, sorted(rs, key=lambda r: r['id'])) for s, rs in sorted(snaps.items())]
    json.dump(out, open('atlas/dist/schematic.json', 'w'), separators=(',', ':'))
    for d in out: print(f"schematic {d['snapshot']}: {len(d['routes'])} routes, {len(d['lines'])} lines, {len(d['stops'])} stops")
