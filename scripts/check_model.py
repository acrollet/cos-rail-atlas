#!/usr/bin/env python3
"""Model guard (docs/GOAL-2.md, E1). Exits non-zero if any check fails.

Checks, against atlas/dist/atlas.json (run build_atlas first) and atlas/links/*.csv:
  1. every event-segment / event-place link names an existing event and segment/place;
  2. no duplicate (event, segment) or (event, place) link rows;
  3. every segment's valid_from is no later than its valid_to;
  4. no islands: every streetcar segment touches (within TOL metres) another streetcar
     segment that is in service at some time during its own life;
  5. the length checks recorded as met in docs/GOAL.md and docs/GOAL-2.md still hold
     (LENGTH_CHECKS below; add a row when a new length check is met);
  10. Sanborn traces within 6 m of the sheet's drawn track (GOAL-5 C6; see check 10 below).
  7. geometry lint (docs/GOAL-3.md A1, gis/geometry_lint.py): no doubled-back lines, disjoint parts, unexplained
     loops, unexplained overlaps between segments in service together, or loose steam-line ends, except the
     (segment, fault) pairs listed with a reason in gis/geometry-exceptions.csv.
"""
import csv, json, sys, os
from collections import Counter
from pyproj import Geod, Transformer
from shapely.geometry import shape
from shapely.ops import transform

ROOT = os.path.join(os.path.dirname(__file__), '..')
os.chdir(ROOT)
TOL = 20.0  # metres

# (label, date, measure, target, tolerance as a fraction)
LENGTH_CHECKS = [
    ('GOAL A: end of 1891, route miles (Gazette 1890-09-06, 1892-01-01)', '1891-12-31', 'route', 22.0, 0.10),
    ('GOAL A: end of 1891, track miles (Gazette 1892-01-01 p.15)', '1891-12-31', 'track', 28.0, 0.10),
    ('GOAL A: 1903 track miles (SRJ 1903)', '1903-10-01', 'track', 39.0, 0.10),
    ('GOAL-2 A1: PUC road operated 1926-01-01', '1926-01-01', 'route', 24.56, 0.05),
    ('GOAL-2 A1: PUC road operated 1928-01-01', '1928-01-01', 'route', 22.46, 0.05),
    ('GOAL-2 A1: PUC road operated 1930-01-01', '1930-01-01', 'route', 22.40, 0.05),
]

A = json.load(open('atlas/dist/atlas.json'))
SEG, EV, PL = A['segments'], A['events'], A['places']
fail = []

# 1, 2: links
for fname, key, table in (('atlas/links/event-segment.csv', 'segment_id', SEG),
                          ('atlas/links/event-place.csv', 'place_id', PL)):
    rows = list(csv.DictReader(open(fname)))
    for i, r in enumerate(rows, start=2):
        if r['event_id'] not in EV:
            fail.append(f'{fname}:{i}: unknown event {r["event_id"]}')
        if r[key] not in table:
            fail.append(f'{fname}:{i}: unknown {key} {r[key]}')
    for (e, t), n in Counter((r['event_id'], r[key]) for r in rows).items():
        if n > 1:
            fail.append(f'{fname}: duplicate link {e} -> {t} ({n} rows)')

# 3: dates
def lo(d):
    return d.get('from') or d.get('to')
def hi(d):
    return d.get('to') or d.get('from')
for k, s in SEG.items():
    a, b = lo(s['valid_from']), hi(s['valid_to'])
    if a and b and a > b:
        fail.append(f'{k}: valid_from {s["valid_from"]["raw"]} is after valid_to {s["valid_to"]["raw"]}')

# 4: islands
to_m = Transformer.from_crs('EPSG:4326', 'EPSG:32613', always_xy=True).transform
def life(s):
    return (lo(s['valid_from']) or '1887-01-01', hi(s['valid_to']) or '1932-04-30')
sc = {k: (transform(to_m, shape(s['geometry'])), life(s)) for k, s in SEG.items()
      if s.get('mode', 'streetcar') == 'streetcar'}
for k, (g, (a, b)) in sc.items():
    ok = False
    for k2, (g2, (a2, b2)) in sc.items():
        if k2 == k or a2 > b or b2 < a:
            continue
        if g.distance(g2) <= TOL:
            ok = True
            break
    if not ok:
        fail.append(f'{k}: island (touches no streetcar segment in service during {a}..{b})')

# 5: lengths (same rule as gis/route_length.py, which is the one place it is defined)
sys.path.insert(0, 'gis')
from route_length import miles, G
for label, d, measure, target, tol in LENGTH_CHECKS:
    r, t, _ = miles(d)
    v = r if measure == 'route' else t
    if abs(v - target) > tol * target:
        fail.append(f'{label}: {v:.2f} {measure} miles on {d}, target {target} ±{tol:.0%}')
    else:
        print(f'ok  {label}: {v:.2f} (target {target} ±{tol:.0%})')

# 6: GOAL-2 B3, line lengths in the Gazette of 1892-01-01 p.15 (about 5 mi each), measured from Pikes Peak & Tejon
PATHS = [('GOAL-2 B3: Cañon line, 1891', ['tejon-s1', 'tejon-s1b', 'tejon-s2', 'fountain-1', 'nevada-s1', 'broadmoor-old', 'oak-1', 'seventh-1', 'lake-1', 'lakecir-1', 'canon-old-1', 'canon-old-2'], 5.0, 0.15),
         ('GOAL-2 B3: Austin Bluffs line, 1891', ['ppeast-1a', 'ppeast-1b', 'ppeast-2', 'austin-1', 'austin-2', 'austin-3', 'austin-4'], 5.0, 0.15)]
from route_length import on as _on
for label, ids, target, tol in PATHS:
    miss = [i for i in ids if 'seg:' + i not in SEG or not _on(SEG['seg:' + i], '1891-12-31')]
    if miss:
        fail.append(f'{label}: segments missing or not in service on 1891-12-31: {miss}'); continue
    v = sum(G.geometry_length(shape(SEG['seg:' + i]['geometry'])) for i in ids) / 1609.344
    if abs(v - target) > tol * target: fail.append(f'{label}: {v:.2f} mi, target {target} ±{tol:.0%}')
    else: print(f'ok  {label}: {v:.2f} (target {target} ±{tol:.0%})')

# 8: routes as operated (GOAL-3 C1): every linked segment is in service on the route's snapshot date
for rid, rt in A.get('routes', {}).items():
    for l in rt['segments']:
        if not _on(SEG[l['id']], rt['snapshot']):
            fail.append(f"route {rid}: {l['id']} is not in service on the snapshot date {rt['snapshot']}")
print(f"ok  routes: {len(A.get('routes', {}))} routes, {sum(len(r['segments']) for r in A.get('routes', {}).values())} links checked against their snapshot dates")

# 7: geometry lint
import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)
from geometry_lint import lint
# a row with `other` set excuses a pair fault only with that segment: (segment, fault, other)
EXC = {(r['segment_id'], r['fault']) + ((r['other'].strip(),) if (r.get('other') or '').strip() else ())
       for r in csv.DictReader(open('gis/geometry-exceptions.csv'))} \
    if os.path.exists('gis/geometry-exceptions.csv') else set()
gl = lint(SEG, EXC, PL)
fail += ['geometry: ' + f for f in gl]
print(f'ok  geometry lint: {len(gl)} fault(s); {len(EXC)} listed exception(s)' if not gl else f'geometry lint: {len(gl)} fault(s)')

# 9: streetcar network islands (visual review 2026-12-13): at the end of July of every year, the streetcar segments in
# service form one connected network, apart from islands listed with a reason in gis/geometry-exceptions.csv
# (fault 'island'). Catches a segment drawn from a default or wrong date, cut off from the lines it joins.
from shapely.geometry import shape as _shape
from shapely.ops import transform as _tf
from pyproj import Transformer as _T
_tm = _T.from_crs('EPSG:4326', 'EPSG:32613', always_xy=True).transform
_G = {k: _tf(_tm, _shape(s['geometry'])) for k, s in SEG.items() if s.get('mode') == 'streetcar'}
_ISL = {('seg:' + r['segment_id']) for r in csv.DictReader(open('gis/geometry-exceptions.csv')) if r['fault'] == 'island'}
_touch = {k: {j for j in _G if j != k and _G[k].distance(_G[j]) < 30} for k in _G}
_bad = {}
for _y in range(1871, 1972):
    act = {k for k in _G if _on(SEG[k], f'{_y}-07-31')}   # the app works in months: test the end of July
    if not act: continue
    comps, seen = [], set()
    for k in sorted(act):
        if k in seen: continue
        stack, c = [k], set()
        while stack:
            x = stack.pop()
            if x in c: continue
            c.add(x); stack += [j for j in _touch[x] if j in act and j not in c]
        seen |= c; comps.append(c)
    comps.sort(key=len, reverse=True)
    for c in comps[1:]:
        if not c <= _ISL: _bad.setdefault(tuple(sorted(c)), []).append(_y)
for c, ys in _bad.items():
    fail.append(f"network island {', '.join(c)} in {ys[0]}-{ys[-1]}: touches no other line in service")
print(f'ok  network islands: none unlisted (1871-1971, {len(_ISL)} listed)' if not _bad else f'network islands: {len(_bad)}')

# 10: Sanborn traces (GOAL-5 C6): every line traced from a Sanborn sheet (gis/rails/sanborn-*-track.geojson) lies within
# 6 m of a rail pair drawn on its sheet at points sampled every 5 m (gis/georef/check_traces.py), unless listed in
# gis/geometry-exceptions.csv (fault 'trace-off-track'); and an era geometry spliced from a trace (era_geometries,
# gis/build_segments.py) does not double back. Needs the sheet scans in media/public/sanborn (in git).
sys.path.insert(0, 'gis/georef')
from check_traces import check as _check_traces
from geometry_lint import reversals as _rev
_tf_fail, _tf_rep = _check_traces()
fail += ['sanborn trace: ' + f for f in _tf_fail]
_era = [('seg:' + f['properties']['id'], e) for fn in ('gis/streetcar-segments.geojson', 'gis/steam-segments.geojson')
        for f in json.load(open(fn))['features'] for e in (f['properties'].get('era_geometries') or [])]
for k, e in _era:
    if _rev(_tf(_tm, _shape(e['geometry']))): fail.append(f"{k}: era geometry {e['from']}-{e['to']} doubles back")
print(f'ok  sanborn traces: {len(_tf_rep)} traced lines within 6 m of drawn track; {len(_era)} era geometr' + ('y' if len(_era) == 1 else 'ies') + ' checked'
      if not _tf_fail else f'sanborn traces: {len(_tf_fail)} off the drawn track')

for f in fail:
    print('FAIL', f)
print(f'check_model: {len(fail)} failure(s)')
sys.exit(1 if fail else 0)
