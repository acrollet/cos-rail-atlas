#!/usr/bin/env python3
"""GOAL-5 C6: every line traced from a Sanborn sheet (gis/rails/sanborn-*-track.geojson) lies within 6 m of the
sheet's drawn track. The line is sampled every SAMPLE_M metres; each sample is taken back to the scan by the sheet's
fit (gis/georef/sanborn_geo.py) and passes if a drawn rail pair (two ink lines one gauge apart, 16-30 px, read across
the line as in gis/georef/rail_tracker.py) lies within TOL_M of it, or if one does within REACH_M along the line
(labels, bridge decks and switch frogs break the drawn rails for a few metres: on 2026-12-14 the compass meridian
across the 1892 sheet 12 lead, a letter of "SPRINGS" on 1895 sheet 19 and a lot-corner mark touching a rail on
1907 sheet 99, each one sample). A feature listed in
gis/geometry-exceptions.csv with fault 'trace-off-track' is reported but not failed.
check() -> (failures, report lines). Run directly to print the report."""
import csv, json, glob, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rail_tracker import ink, profile, lines_in, pairs
from sanborn_geo import fit, ROOT
SAMPLE_M, TOL_M, REACH_M = 5.0, 6.0, 6.0
def check():
    from pyproj import Transformer
    from shapely.geometry import shape, LineString
    from shapely.ops import transform
    fwd = Transformer.from_crs(4326, 32613, always_xy=True).transform; inv = Transformer.from_crs(32613, 4326, always_xy=True).transform
    exc = {r['segment_id'] for r in csv.DictReader(open(os.path.join(ROOT, 'gis/geometry-exceptions.csv'))) if r['fault'] == 'trace-off-track'}
    fails, rep = [], []
    for fn in sorted(glob.glob(os.path.join(ROOT, 'gis/rails/sanborn-*-track.geojson'))):
        for f in json.load(open(fn))['features']:
            sheet = f['properties']['sheet']; J, p2l, l2p, mpp = fit(sheet); g = ink(os.path.join(ROOT, J['image']))
            line = transform(fwd, shape(f['geometry'])); n = max(2, int(line.length // SAMPLE_M) + 1)
            tol = TOL_M / mpp; ok = []
            for i in range(n):
                d = line.length * i / (n - 1)
                a = line.interpolate(max(0, d - 1)); b = line.interpolate(min(line.length, d + 1)); c = line.interpolate(d)
                pa, pb, pc = (l2p(*inv(p.x, p.y)) for p in (a, b, c))
                hx, hy = pb[0] - pa[0], pb[1] - pa[1]; hn = math.hypot(hx, hy) or 1
                ts, v = profile(g, pc[0], pc[1], hx/hn, hy/hn, half=int(tol + 34))
                ok.append(any(abs(p[0]) <= tol for p in pairs(lines_in(ts, v))))
            step = line.length / (n - 1); k = int(REACH_M // step) if step else 0
            bad = [i for i in range(n) if not any(ok[max(0, i-k):i+k+1])]
            fid = f['properties']['id']
            msg = f"{fid} ({sheet}): {n} samples every {step:.1f} m, {len(bad)} with no drawn rail pair within {TOL_M:g} m"
            if bad:
                where = ', '.join(f"{line.length * i / (n - 1):.0f} m" for i in bad[:6])
                msg += f' (at {where})'
                if fid in exc: msg += ' [listed in geometry-exceptions.csv]'
                else: fails.append(msg)
            rep.append(msg)
    return fails, rep
if __name__ == '__main__':
    f, r = check(); print('\n'.join(r)); print(len(f), 'failures'); sys.exit(1 if f else 0)
