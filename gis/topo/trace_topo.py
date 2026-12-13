#!/usr/bin/env python3
"""Trace the railroad drawn on a georeferenced USGS topo near each modelled steam line (docs/GOAL-3.md A3).

For a modelled line, take a profile across it every STEP metres, HALF metres to each side, and read the topo's
"black" ink (dark, unsaturated pixels: railroads, roads and culture; contours are brown and water blue) along it.
Dynamic programming then picks one offset per profile that follows black ink while changing smoothly from profile
to profile (a penalty on the change in offset, none on the offset itself, so the trace is not pulled toward the
model). The traced points are the topo's line as read; the per-segment distances from the model to the trace are
the comparison. Every trace must be looked at on the crop before it is used: in town the search can lock onto a
street that runs beside the railroad.

Usage: trace_topo.py atlas.json overlay.jpg layers.json year out.geojson"""
import json, math, sys
import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely.geometry import shape, LineString, Point
Image.MAX_IMAGE_PIXELS = None
A = json.load(open(sys.argv[1])); IMG = np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(np.int16)
L = json.load(open(sys.argv[3])); YEAR = int(sys.argv[4]); OUT = sys.argv[5]
o = [t for t in L['topo'] if t['year'] == YEAR][0]
(S, W), (N, E) = o['bounds']; H_, W_ = IMG.shape[:2]
r, g, b = IMG[..., 0], IMG[..., 1], IMG[..., 2]
mx = np.maximum(np.maximum(r, g), b); mn = np.minimum(np.minimum(r, g), b)
black = np.clip((150 - mx) / 90.0, 0, 1) * np.clip(1 - (mx - mn) / 70.0, 0, 1)     # 1 = black ink
fwd = Transformer.from_crs('EPSG:4326', 'EPSG:32613', always_xy=True).transform
inv = Transformer.from_crs('EPSG:32613', 'EPSG:4326', always_xy=True).transform
def ink(x, y):
    lon, lat = inv(x, y)
    if not (W < lon < E and S < lat < N): return np.nan
    px = (lon - W) / (E - W) * W_; py = (N - lat) / (N - S) * H_
    i, j = int(py), int(px)
    win = black[max(i-1, 0):i+2, max(j-1, 0):j+2]
    return float(win.max()) if win.size else np.nan
STEP, HALF, DX, LAM = 40.0, 240.0, 8.0, 0.025
offs = np.arange(-HALF, HALF + DX, DX)
feats, report = [], {}
for k, s in A['segments'].items():
    if s['mode'] == 'streetcar': continue
    gm = shape(s['geometry'])
    for pi, part in enumerate(getattr(gm, 'geoms', [gm])):
        line = LineString([fwd(*c) for c in part.coords])
        n = int(line.length // STEP)
        if n < 3: continue
        prof = []
        for i in range(n + 1):
            d = min(i * STEP, line.length)
            p = line.interpolate(d); q = line.interpolate(min(d + 5, line.length)); q0 = line.interpolate(max(d - 5, 0))
            tx, ty = q.x - q0.x, q.y - q0.y; tl = math.hypot(tx, ty) or 1
            nx, ny = -ty / tl, tx / tl
            vals = np.array([ink(p.x + nx * o_, p.y + ny * o_) for o_ in offs])
            prof.append((p, nx, ny, vals))
        inside = [i for i, pr in enumerate(prof) if not np.isnan(pr[3]).any()]
        if len(inside) < 5: continue
        # DP over the profiles inside the sheet (runs of consecutive profiles)
        runs, cur = [], [inside[0]]
        for i in inside[1:]:
            if i == cur[-1] + 1: cur.append(i)
            else: runs.append(cur); cur = [i]
        runs.append(cur)
        pts, dists = [], []
        for run in runs:
            if len(run) < 5: continue
            cost = [1 - prof[run[0]][3]]; back = []
            pen = LAM * np.abs(offs[:, None] - offs[None, :])
            for i in run[1:]:
                tot = cost[-1][None, :] + pen                     # [new, old]
                bi = tot.argmin(axis=1); back.append(bi)
                cost.append(tot[np.arange(len(offs)), bi] + (1 - prof[i][3]))
            j = int(cost[-1].argmin()); sel = [j]
            for bi in reversed(back): j = int(bi[j]); sel.append(j)
            sel.reverse()
            for i, j in zip(run, sel):
                p, nx, ny, vals = prof[i]
                pts.append(inv(p.x + nx * offs[j], p.y + ny * offs[j])); dists.append(abs(offs[j]))
                if vals[j] < 0.25: dists[-1] = None                 # no ink found here: the topo draws nothing to compare
        if len(pts) < 5: continue
        feats.append({'type': 'Feature', 'properties': {'segment': k, 'part': pi, 'edition': YEAR,
                      'method': 'DP trace of black ink across the modelled line (gis/topo/trace_topo.py); checked by eye'},
                      'geometry': {'type': 'LineString', 'coordinates': [[round(x, 6), round(y, 6)] for x, y in pts]}})
        rep = report.setdefault(k, [])
        rep += dists
json.dump({'type': 'FeatureCollection', 'features': feats}, open(OUT, 'w'))
out = {}
for k, ds in report.items():
    # distances every 250 m (every ~6th profile) as the brief asks
    samp = [d for d in ds[::int(250 // STEP)] if d is not None]
    noink = sum(1 for d in ds if d is None) / len(ds)
    if samp: out[k] = (float(np.median(samp)), float(max(samp)), len(samp), noink)
for k, (med, mxd, n_, ni) in sorted(out.items()):
    print(f'{k:16s} median {med:5.0f} m  max {mxd:5.0f} m  samples {n_:3d}  no-ink {ni:.0%}')
json.dump(out, open(OUT.replace('.geojson', '-report.json'), 'w'), indent=1)
