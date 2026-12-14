#!/usr/bin/env python3
"""DP trace of black ink (railroad symbols) on a USGS GeoTIFF along a guide line, the method of
gis/rails/trace_1909_125k.py (ink model, offset penalty LAM) read straight from the GeoTIFF's own registration.
Usage: trace_guided.py <tif> <guide.geojson> <half_width_m> <out.geojson> [step_m] [lon_min lon_max]
The guide is a LineString read by eye or a modern line seen to lie on the symbol; the trace is the sheet's line.
Only the part of the guide inside [lon_min, lon_max] (default: the whole guide) is traced. Every trace is looked at
on a crop (topo_crop.py) before use."""
import sys, json, math, numpy as np
sys.path.insert(0, 'gis/topo')
from topo_crop import crop, FWD, INV, lines_of
from shapely.geometry import LineString
tif, gpath, HALF, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
STEP = float(sys.argv[5]) if len(sys.argv) > 5 else 20.0
g = [c for c in lines_of(gpath)][0]
if len(sys.argv) > 7:
    lo, hi = float(sys.argv[6]), float(sys.argv[7]); g = [c for c in g if lo <= c[0] <= hi]
lons = [c[0] for c in g]; lats = [c[1] for c in g]; pad = 0.004
RES = 2.0
rgb, tr = crop(tif, min(lons) - pad, min(lats) - pad, max(lons) + pad, max(lats) + pad, RES)
I = rgb.astype(np.int16); mx = I.max(2); mn = I.min(2)
import os
T0, T1, T2 = map(float, os.environ.get('INK', '150,90,70').split(','))   # INK=160,70,90 for yellowed scans
black = np.clip((T0 - mx) / T1, 0, 1) * np.clip(1 - (mx - mn) / T2, 0, 1)
H, W = black.shape
def ink(x, y):
    j = int((x - tr.c) / RES); i = int((tr.f - y) / RES)
    if not (0 <= i < H and 0 <= j < W): return 0.0
    return float(black[max(i-1, 0):i+2, max(j-1, 0):j+2].max())
DX, LAM = 2.0, 0.025
line = LineString([FWD(*c[:2]) for c in g]); offs = np.arange(-HALF, HALF + DX, DX); prof = []
for i in range(int(line.length // STEP) + 1):
    d = min(i * STEP, line.length); p = line.interpolate(d); q = line.interpolate(min(d + 5, line.length)); q0 = line.interpolate(max(d - 5, 0))
    tx, ty = q.x - q0.x, q.y - q0.y; tl = math.hypot(tx, ty) or 1; nx, ny = -ty / tl, tx / tl
    prof.append((p, nx, ny, np.array([ink(p.x + nx * o, p.y + ny * o) for o in offs])))
pen = LAM * np.abs(offs[:, None] - offs[None, :]); cost = [1 - prof[0][3]]; back = []
for pr in prof[1:]:
    tot = cost[-1][None, :] + pen; bi = tot.argmin(axis=1); back.append(bi); cost.append(tot[np.arange(len(offs)), bi] + (1 - pr[3]))
j = int(cost[-1].argmin()); sel = [j]
for bi in reversed(back): j = int(bi[j]); sel.append(j)
sel.reverse(); pts = []; weak = 0
for pr, j in zip(prof, sel):
    p, nx, ny, v = pr; pts.append([round(c, 6) for c in INV(p.x + nx * offs[j], p.y + ny * offs[j])]); weak += v[j] < 0.25
off = np.abs(offs[sel])
json.dump({'type': 'Feature', 'properties': {'source': tif.split('/')[-1].replace('.tif', ''), 'method': f'gis/topo/trace_guided.py, half width {HALF:g} m, step {STEP:g} m, ink {T0:g},{T1:g},{T2:g}',
           'weak_points': int(weak), 'median_offset_m': float(np.median(off)), 'max_offset_m': float(off.max())},
           'geometry': {'type': 'LineString', 'coordinates': pts}}, open(out, 'w'))
print(out, len(pts), 'pts weak', weak, 'median|off|', float(np.median(off)), 'max', float(off.max()))
