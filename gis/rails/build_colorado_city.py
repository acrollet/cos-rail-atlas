#!/usr/bin/env python3
"""Build gis/rails/drg-manitou-colorado-city.geojson: the D&RG Manitou branch from Manitou Ave (east Manitou) through
Colorado City, spliced into the corridor by gis/build_segments.py ('splice:' token in gis/steam-segments.csv; the row's
path_from is this file's first point, on Manitou Ave, so the corridor west of the rejoin is replaced whole).

Parts, west to east:
  0. east Manitou to about 31st St (refit 2026-12-13): drg-manitou-1909-trace.geojson, a DP trace
     (trace_1909_125k.py) of the northern of the two railroad symbols the 1909 1:125,000 topo draws west of Colorado
     City. The southern one is the Midland grade (US 24, Midland Expressway); the 1893 sheet draws the same pair and
     letters the southern one "Midland Railroad". The trace is cut where it meets Manitou Ave (streetcar manitou-1;
     west of there the sheet draws railroad, road and streetcar as one band) and where it reaches part 1. Simplified
     at 5 m. 1:125,000 drafting: position good to about the 60 m drafting limit, no better.
  1. west of S 24th St (old S 4th St): drg-manitou-west-guide.json, points read by eye on the USGS 1948 1:24,000
     Colorado Springs quadrangle (scan 400772): a railroad symbol along the north bank of Fountain Creek from about
     26th St, then a dashed line to the Midland line near 31st St. Low confidence (the branch west of Colorado City
     was removed in 1939, so the 1948 sheet shows at most its grade). Re-read 2026-12-13 (GOAL-4 C1): one guide point
     (-104.866594, 38.847412, near W Vermijo Ave and S 28th St) lay on the creek bank about 62 m south of the line the
     other points follow and made the 70 m jog; dropped. The Sanborn sheet 99 track enters the sheet at S 4th (24th) St
     dead straight (pixel column 3048-3062 over 1500 px), and that bearing carried west passes within 23 m of every
     remaining guide point to about 29th St, so the splice now runs straight on the Sanborn bearing.
     Third visual review (A12, 2026-12-14): the remaining guide points still alternated 10-24 m either side of that
     bearing (offsets -10, -14, -24, +13 m), which drew a step near -104.8645, 38.8470 (bearing about 39-25-43 deg).
     Guide points within 1,000 m west of the sheet's edge (to about 31st St) are now projected onto the Sanborn
     bearing line (fitted on the first 8 sheet-99 points), so the branch runs straight there; the move is at most
     24 m, inside the guide's stated low accuracy. Further west the 1948 guide and the 1909 trace are kept.
  2. S 24th St to S 22nd St (old 4th to 2nd), past the D&RG Colorado City freight and passenger depot: the track
     centreline drawn on Sanborn 1907 sheet 99 (labelled "D.&R.G. R.R."): feature s99-drg-main of
     sanborn-1907-099-track.geojson (GOAL-5 C3; the east one of the two tracks past the depot, midpoint of the two
     rails), converted with the sheet's similarity fit (gis/georef/sanborn-1907-099.json, RMS 3.7 m). Replaces the
     hand-read sanborn-1907-099-track-px.json (no longer read).
  3. S 22nd St to the Midland line near 21st St and the creek: drg-manitou-1948-trace.geojson, a DP trace of the
     railroad labelled "Denver and Rio Grande Western" on the 1948 1:24,000 sheet (trace_1948_24k.py, checked by eye).
The corridor east and west of the splice is unchanged."""
import json, os, numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import transform
from pyproj import Transformer
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
fwd = Transformer.from_crs(4326, 32613, always_xy=True).transform
inv = Transformer.from_crs(32613, 4326, always_xy=True).transform
# part 2 (GOAL-5 C3, 2026-12-14): the main track of the C3 trace of sheet 99 (gis/georef/sanborn_trace.py: rail-pair
# midpoints snapped every 20 px, converted with the sheet's shipped similarity fit, the same fit as the app overlay).
# It replaces the 22 hand-read pixels of sanborn-1907-099-track-px.json converted by a separate affine fit (moves of
# up to about 7 m). Points north of pixel row 1900 (about 113 m, as the 8 hand-read points before) give the bearing.
_t = [f for f in json.load(open('gis/rails/sanborn-1907-099-track.geojson'))['features'] if f['properties']['id'] == 's99-drg-main'][0]
san = [tuple(c) for c in _t['geometry']['coordinates']]
_nb = max(i for i, p in enumerate(_t['properties']['pixel']) if p[1] <= 1900) + 1
west = [tuple(p) for p in json.load(open('gis/rails/drg-manitou-west-guide.json'))][:-1]   # last point = sheet's NW end
east = [tuple(p) for p in json.load(open('gis/rails/drg-manitou-1948-trace.geojson'))['geometry']['coordinates']][1:]
# A12: project guide points within STRAIGHT_M west of the sheet edge onto the Sanborn bearing (see docstring, part 1)
STRAIGHT_M = 1000
_s = np.array([fwd(*p) for p in san[:_nb]]); _o = _s[0]; _d = (_s[-1] - _s[0]) / np.linalg.norm(_s[-1] - _s[0])
def _on_bearing(p):
    v = np.array(fwd(*p)) - _o; t = v @ _d
    return inv(*(_o + t * _d)) if -STRAIGHT_M <= t <= 0 else p
west = [tuple(_on_bearing(p)) for p in west]
east_m = transform(fwd, LineString(east)).simplify(3.0)                  # drop the trace's pixel jitter
# part 0: the 1909 trace, from where it meets Manitou Ave (snapped onto manitou-1's TIGER line) to just short of part 1
t09 = json.load(open('gis/rails/drg-manitou-1909-trace.geojson'))['geometry']['coordinates']
A_ = [f for f in json.load(open('gis/streetcar-segments.geojson'))['features'] if f['properties']['id'] == 'manitou-1'][0]['geometry']
m1 = transform(fwd, LineString(A_['coordinates'] if A_['type'] == 'LineString' else A_['coordinates'][0]))
t09m = [fwd(*c) for c in t09]
i0 = min(range(len(t09m) // 4), key=lambda i: m1.distance(Point(t09m[i])))             # meeting point, west quarter
w0 = fwd(*west[0])
i1 = min(range(len(t09m)), key=lambda i: Point(t09m[i]).distance(Point(w0)))          # nearest the 1948 guide's start
start = m1.interpolate(m1.project(Point(t09m[i0])))
p0m = LineString([(start.x, start.y)] + t09m[i0 + 1:i1]).simplify(5.0)
p0 = [inv(*c) for c in p0m.coords]
pts = p0 + west + san + [inv(*c) for c in east_m.coords]
line = transform(fwd, LineString(pts))
out = {'type': 'Feature', 'properties': {
    'id': 'drg-manitou-colorado-city', 'segment': 'seg:drg-manitou',
    'sources': 'USGS 1:125,000 topo 1909 (scan 402962; public domain); Sanborn 1907 sheet 99 (Library of Congress; public domain); USGS 1:24,000 Colorado Springs 1948 (scan 400772; public domain)',
    'parts': [{'from': 0, 'to': len(p0), 'basis': '1909 1:125,000 topo, northern railroad symbol west of Colorado City (DP trace, checked by eye); starts on Manitou Ave (manitou-1)'},
              {'from': len(p0), 'to': len(p0) + len(west), 'basis': '1948 1:24,000 topo, read by eye (railroad symbol, then dashed grade); low'},
              {'from': len(p0) + len(west), 'to': len(p0) + len(west) + len(san), 'basis': 'Sanborn 1907 sheet 99 track centreline'},
              {'from': len(p0) + len(west) + len(san), 'to': len(pts), 'basis': '1948 1:24,000 topo, D&RGW railroad symbol (DP trace)'}],
    'length_m': round(line.length)},
    'geometry': {'type': 'LineString', 'coordinates': [[round(x, 6), round(y, 6)] for x, y in pts]}}
json.dump(out, open('gis/rails/drg-manitou-colorado-city.geojson', 'w'), indent=0)
print(len(pts), 'points', round(line.length), 'm; part 0 from trace index', i0, 'to', i1, 'start', [round(v, 6) for v in inv(start.x, start.y)], 'gap to guide', round(Point(t09m[i1-1]).distance(Point(w0))), 'm')
