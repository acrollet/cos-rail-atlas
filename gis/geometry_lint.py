"""Geometry lint (docs/GOAL-3.md A1). lint(SEG, exceptions) -> list of fault strings.

Faults:
  doubles-back  a turn sharper than about 135 degrees inside one line (cos < -0.7)
  disjoint      a MultiLineString whose parts do not touch (gap > 5 m)
  loop          a line that ends where it starts (< 5 m), unless the row's line name or notes say "loop"
  loose-end     an end of a steam, cog or incline line that touches no other segment (any mode, within 25 m) or
                place, and lies inside the map area (MAP_BOX)
  self-crosses  one line crosses or touches itself away from its ends (a knot, e.g. a modern roundabout in the
                TIGER centreline: third visual review A11)
  v-dip         a vertex lies more than DIP_M (25 m) off the chord between the points DIP_REACH (100 m) before and
                after it along the line, while the line leaves that chord on the heading it arrived on (within
                DIP_TURN, 25 degrees) and turns sharply at the vertex (DIP_SHARP, 30 degrees within DIP_SHARP_LEG, 25 m,
                either side): a V-shaped dip or step that returns to the same course (third visual review A12,
                A13). Street corners change heading and smooth curves turn gently; neither is caught. Streetcar lines
                only: steam, cog and incline lines drawn on TIGER rails have sparse vertices on mountain and yard
                curves that give the same signature (27 hits on 10 segments when tried, 2026-12-14), so for them the
                rule would be noise; their traced splices are checked by eye.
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

DIP_M, DIP_REACH, DIP_TURN, DIP_SHARP, DIP_SHARP_LEG = 25.0, 100.0, 25.0, 30.0, 25.0
def _heading(a, b): return math.degrees(math.atan2(b[0]-a[0], b[1]-a[1]))
def v_dips(line):
    """Vertices of `line` (metres) that sit in a V-dip: more than DIP_M off the chord between the points DIP_REACH
    either side, with the course before and after the window within DIP_TURN degrees of each other. Returns the worst
    vertex of each dip as (x, y, offset_m)."""
    L = line.length; out = []
    if L < 2 * DIP_REACH + 20: return out
    for c in line.coords:
        s = line.project(Point(c))
        if s < DIP_REACH + 10 or s > L - DIP_REACH - 10: continue
        a, b = line.interpolate(s - DIP_REACH), line.interpolate(s + DIP_REACH)
        cx, cy = b.x - a.x, b.y - a.y; n = math.hypot(cx, cy)
        if n < 1: continue
        off = abs(cx * (c[1] - a.y) - cy * (c[0] - a.x)) / n
        if off <= DIP_M: continue
        a0, b1 = line.interpolate(max(0, s - DIP_REACH - 10)), line.interpolate(min(L, s + DIP_REACH + 10))
        t = (_heading((a0.x, a0.y), (a.x, a.y)) - _heading((b.x, b.y), (b1.x, b1.y)) + 180) % 360 - 180
        if abs(t) > DIP_TURN: continue
        p0, p1 = line.interpolate(max(0, s - DIP_SHARP_LEG)), line.interpolate(min(L, s + DIP_SHARP_LEG))
        k = (_heading((p0.x, p0.y), c) - _heading(c, (p1.x, p1.y)) + 180) % 360 - 180
        if abs(k) < DIP_SHARP: continue                    # a smooth curve (railway S-curves, meanders), not a V
        if out and math.dist(out[-1][:2], c) < 2 * DIP_REACH:
            if off > out[-1][2]: out[-1] = (c[0], c[1], off)
        else: out.append((c[0], c[1], off))
    return out

def self_crossings(line):
    """Points where `line` crosses or touches itself, other than a closed line's start meeting its end."""
    if line.is_simple: return []
    from shapely.ops import unary_union
    from shapely.geometry import LineString
    c = [p for i, p in enumerate(line.coords) if i == 0 or p != line.coords[i-1]]   # repeated vertices are not crossings
    if len(c) < 2 or LineString(c).is_simple: return []
    segs = [LineString([p, q]) for p, q in zip(c, c[1:])]; hits = []
    for i in range(len(segs)):
        for j in range(i + 2, len(segs)):
            if i == 0 and j == len(segs) - 1 and math.dist(c[0], c[-1]) < 5: continue
            if segs[i].distance(segs[j]) < 0.01:
                x = segs[i].intersection(segs[j]); hits.append((x.centroid.x, x.centroid.y) if not x.is_empty else c[j])
    return hits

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
        for p in ps:
            x = self_crossings(p)
            if x: add(k, 'self-crosses', f'{len(x)} crossing(s), first at {x[0][0]:.0f},{x[0][1]:.0f} (UTM 13N)')
            v = v_dips(p) if SEG[k].get('mode') == 'streetcar' else []
            if v: add(k, 'v-dip', f'{len(v)} dip(s), worst {max(d for _, _, d in v):.0f} m off the chord at {v[0][0]:.0f},{v[0][1]:.0f} (UTM 13N)')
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
