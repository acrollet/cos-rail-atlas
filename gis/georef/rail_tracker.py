#!/usr/bin/env python3
"""Follow one railroad track drawn on a Sanborn sheet (GOAL-5 C3). Sanborn draws a track as its two rails, two thin
ink lines about one gauge apart (4 ft 8.5 in = 1.435 m; 20-25 px on the 1907 scans). From a seed (the midpoint of the
pair) and a heading, the tracker steps along the track, reads the ink profile across it and takes the midpoint of the
rail pair nearest the predicted position. It stops where no pair is found for `miss` steps (a stub end, a building,
a label or the sheet edge) or at `stop` (pixel)."""
import math
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
_cache = {}
def ink(path):
    if path not in _cache:
        g = np.asarray(Image.open(path).convert('L')).astype(np.int16)
        _cache[path] = g
    return _cache[path]
def profile(g, x, y, ux, uy, half=45):
    """Ink darkness along the perpendicular through (x, y); (ux, uy) is the unit heading. Averaged over 5 px along."""
    nx, ny = -uy, ux; ts = np.arange(-half, half + 1)
    acc = np.zeros(len(ts))
    for a in (-4, -2, 0, 2, 4):
        xs = np.clip(np.round(x + a*ux + ts*nx).astype(int), 0, g.shape[1]-1); ys = np.clip(np.round(y + a*uy + ts*ny).astype(int), 0, g.shape[0]-1)
        acc += g[ys, xs]
    return ts, acc / 5
def lines_in(ts, v):
    bg = np.median(v); d = v < bg - 35; out = []; i = 0
    while i < len(d):
        if d[i]:
            j = i
            while j < len(d) and d[j]: j += 1
            if j - i <= 9: out.append((ts[i] + ts[j-1]) / 2)
            i = j
        else: i += 1
    return out
def pairs(ls, gmin=16, gmax=30):
    return [((a + b)/2, b - a) for i, a in enumerate(ls) for b in ls[i+1:] if gmin <= b - a <= gmax]
def track(path, seed, heading, step=30, tol=6, miss=4, maxlen=20000, stop=None, gmin=16, gmax=30):
    g = ink(path); x, y = seed; ux, uy = heading; n = math.hypot(ux, uy); ux, uy = ux/n, uy/n
    pts = []; misses = 0; travelled = 0
    # snap the seed
    ts, v = profile(g, x, y, ux, uy); ps = pairs(lines_in(ts, v), gmin, gmax)
    if ps:
        c = min(ps, key=lambda p: abs(p[0])); x, y = x - uy*c[0], y + ux*c[0]
    pts.append((x, y))
    while travelled < maxlen:
        px, py = x + ux*step, y + uy*step; travelled += step
        if not (0 <= px < g.shape[1] and 0 <= py < g.shape[0]): break
        ts, v = profile(g, px, py, ux, uy); ps = [p for p in pairs(lines_in(ts, v), gmin, gmax) if abs(p[0]) <= tol]
        if not ps:
            misses += 1; x, y = px, py
            if misses >= miss: break
            continue
        c = min(ps, key=lambda p: abs(p[0])); nx_, ny_ = px - uy*c[0], py + ux*c[0]
        if misses: pts = pts[:]   # gap bridged
        misses = 0
        # update heading from the last few points (smooth)
        ref = pts[max(0, len(pts)-4)]; hx, hy = nx_ - ref[0], ny_ - ref[1]; hn = math.hypot(hx, hy)
        if hn > 1: ux, uy = hx/hn, hy/hn
        x, y = nx_, ny_; pts.append((x, y))
        if stop and math.hypot(x - stop[0], y - stop[1]) < step: break
    return pts

def snap_guide(path, guide, step=20, tol=8, gmin=16, gmax=30):
    """Walk a hand-read guide polyline (pixel centres of the rail pair, read every 100-400 px off ink profiles) and
    snap every `step` px to the midpoint of the drawn rail pair within `tol` px of the guide. Returns the snapped
    points and the number of guide samples with no pair found (labels, switches, bridge decks)."""
    g = ink(path); out = []; miss = 0
    for (x0, y0), (x1, y1) in zip(guide, guide[1:]):
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0)/L, (y1 - y0)/L
        for s in np.arange(0, L, step):
            x, y = x0 + ux*s, y0 + uy*s
            ts, v = profile(g, x, y, ux, uy, half=int(tol + gmax + 4))
            ps = [p for p in pairs(lines_in(ts, v), gmin, gmax) if abs(p[0]) <= tol]
            if not ps: miss += 1; continue
            c = min(ps, key=lambda p: abs(p[0])); out.append((x - uy*c[0], y + ux*c[0]))
    return out, miss
