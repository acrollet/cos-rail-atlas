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
PATHS = [('GOAL-2 B3: Cañon line, 1891', ['tejon-s1', 'tejon-s2', 'fountain-1', 'nevada-s1', 'broadmoor-old', 'oak-1', 'seventh-1', 'lake-1', 'lakecir-1', 'canon-old-1', 'canon-old-2'], 5.0, 0.15),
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
EXC = {(r['segment_id'], r['fault']) for r in csv.DictReader(open('gis/geometry-exceptions.csv'))} \
    if os.path.exists('gis/geometry-exceptions.csv') else set()
gl = lint(SEG, EXC, PL)
fail += ['geometry: ' + f for f in gl]
print(f'ok  geometry lint: {len(gl)} fault(s); {len(EXC)} listed exception(s)' if not gl else f'geometry lint: {len(gl)} fault(s)')

for f in fail:
    print('FAIL', f)
print(f'check_model: {len(fail)} failure(s)')
sys.exit(1 if fail else 0)
