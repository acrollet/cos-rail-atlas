"""Geometry lint (docs/GOAL-3.md A1). lint(SEG, exceptions) -> list of fault strings.

Faults:
  doubles-back  a turn sharper than about 135 degrees inside one line (cos < -0.7)
  disjoint      a MultiLineString whose parts do not touch (gap > 5 m)
  loop          a line that ends where it starts (< 5 m), unless the row's line name or notes say "loop"
  loose-end     an end of a steam, cog or incline line that touches no other segment (any mode, within 25 m) or
                place, and lies inside the map area (MAP_BOX)
  overlap       two segments in service at the same time lie on top of each other (within 4 m) for more than
                100 m, unless both rows say they share (notes or sources text containing "shares" and the other id,
                or the word "corridor" in both)
gis/geometry-exceptions.csv (segment_id, fault, reason, source, other) excuses one (segment, fault) pair. For a pair fault
(overlap) a row with `other` set (the second segment id) excuses only the overlap with that segment: such rows are passed
as (segment, fault, other) triples, rows without it as (segment, fault) pairs that excuse every overlap of the segment.
"""
import math
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.ops import transform

to_m = Transformer.from_crs('EPSG:4326', 'EPSG:32613', always_xy=True).transform

def _lo(d): return d.get('from') or d.get('to')
def _hi(d): return d.get('to') or d.get('from')
def life(s):
    """(start, end) as point dates: the earliest reading of each. A segment ending "1903" and one starting "1903"
    are successors on the same ground, not both in service; a 'by' end is exclusive."""
    a = _lo(s['valid_from']) or '1871-01-01'
    b = _lo(s['valid_to']) or '2100-01-01'
    return a, b
def overlaps_in_time(s1, s2):
    a1, b1 = life(s1); a2, b2 = life(s2)
    return a1 < b2 and a2 < b1

def parts(g):
    return list(getattr(g, 'geoms', [g]))

def reversals(line, min_leg=3.0):
    c = list(line.coords); out = []
    # drop vertices closer than min_leg metres so tiny digitising jitter does not count
    k = [c[0]]
    for p in c[1:]:
        if math.dist(p, k[-1]) >= min_leg: k.append(p)
    for a, b, d in zip(k, k[1:], k[2:]):
        v1 = (b[0]-a[0], b[1]-a[1]); v2 = (d[0]-b[0], d[1]-b[1])
        m = math.hypot(*v1) * math.hypot(*v2)
        if m and (v1[0]*v2[0] + v1[1]*v2[1]) / m < -0.7: out.append(b)
    return out

def says(s, *words):
    t = ' '.join(str(s.get(k) or '') for k in ('line_name', 'notes', 'sources_text', 'basis')).lower()
    return all(w.lower() in t for w in words)

MAP_BOX = (-104.933, 38.777, -104.747, 38.893)   # the 1909 topo sheet area (less about 200 m) used as the map area

def lint(SEG, exceptions=frozenset(), PLACES=None):
    M = {k: transform(to_m, shape(s['geometry'])) for k, s in SEG.items()}
    fault = []
    def add(k, kind, msg):
        if (k.replace('seg:', ''), kind) not in exceptions: fault.append(f'{k}: {kind}: {msg}')
    for k, g in M.items():
        ps = parts(g)
        for p in ps:
            r = reversals(p)
            if r: add(k, 'doubles-back', f'{len(r)} reversal(s), first at {r[0][0]:.0f},{r[0][1]:.0f} (UTM 13N)')
        if len(ps) > 1:
            # parts must form one connected chain
            seen = {0}; changed = True
            while changed:
                changed = False
                for i in range(len(ps)):
                    if i not in seen and any(ps[i].distance(ps[j]) <= 5 for j in seen): seen.add(i); changed = True
            if len(seen) < len(ps): add(k, 'disjoint', f'{len(ps) - len(seen)} of {len(ps)} parts do not touch the rest')
        for p in ps:
            c = list(p.coords)
            if p.length > 10 and math.dist(c[0], c[-1]) < 5 and not says(SEG[k], 'loop'):
                add(k, 'loop', f'closed line of {p.length:.0f} m not described as a loop')
    pts = [transform(to_m, Point(p['lon'], p['lat'])) for p in (PLACES or {}).values() if p.get('lon') is not None]
    for k, g in M.items():
        if SEG[k].get('mode') == 'streetcar': continue
        ends = [Point(c) for p in parts(g) for c in (p.coords[0], p.coords[-1])]
        for e in ends:
            lon, lat = transform(Transformer.from_crs('EPSG:32613', 'EPSG:4326', always_xy=True).transform, e).coords[0]
            inside = MAP_BOX[0] < lon < MAP_BOX[2] and MAP_BOX[1] < lat < MAP_BOX[3]
            if not inside: continue
            # a line drawn on the same ground (a shared corridor) does not count as a connection
            if any(k2 != k and g2.distance(e) <= 25 and g2.hausdorff_distance(g) > 25 for k2, g2 in M.items()): continue
            if any(q.distance(e) <= 25 for q in pts): continue
            add(k, 'loose-end', f'end at {lon:.5f},{lat:.5f} touches no segment or place')
    keys = sorted(M)
    for i, k1 in enumerate(keys):
        for k2 in keys[i+1:]:
            g1, g2 = M[k1], M[k2]
            if not g1.envelope.buffer(5).intersects(g2.envelope): continue
            if not overlaps_in_time(SEG[k1], SEG[k2]): continue
            shared = g1.intersection(g2.buffer(4)).length
            if shared <= 100: continue
            s1, s2 = SEG[k1], SEG[k2]
            ok = (says(s1, 'shares', k2.replace('seg:', '')) or says(s2, 'shares', k1.replace('seg:', ''))) \
                 or (says(s1, 'corridor') and says(s2, 'corridor'))
            if not ok:
                a, b = k1.replace('seg:', ''), k2.replace('seg:', '')
                if (a, 'overlap') in exceptions or (b, 'overlap') in exceptions \
                   or (a, 'overlap', b) in exceptions or (b, 'overlap', a) in exceptions: continue
                fault.append(f'{k1} / {k2}: overlap: {shared:.0f} m on top of each other while both in service')
    return fault

if __name__ == '__main__':
    import json, sys
    A = json.load(open(sys.argv[1]))
    for f in lint(A['segments'], PLACES=A['places']): print(f)
