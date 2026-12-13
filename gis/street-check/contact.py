#!/usr/bin/env python3
"""Contact sheets for reading street presence on period maps (docs/GOAL-3.md B3, B4).
For each item (a list of road pieces), one image: a row of clean crops (1893 topo, 1895 Davis & Hennigar if inside it,
1909, 1942, 1951 topo) over the same area, and below it the same crops with the pieces drawn in magenta."""
import json, math, sys, random, csv, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, box
Image.MAX_IMAGE_PIXELS = None
U = '/mnt/user-data/uploads/src/cos-passenger-rail-history/'
L = json.load(open('/home/claude/pubapp/data/layers.json'))
TOPO = {t['year']: (Image.open('/home/claude/pubapp/' + t['url']).convert('RGB'), t['bounds']) for t in L['topo']}
DH = json.load(open(U + 'gis/georef/davis-hennigar-1895.json'))
DHIMG = Image.open(U + DH['image']).convert('RGB')
G = np.array(DH['gcps_px_lon_lat'], float)
A = np.linalg.lstsq(np.c_[G[:, 2], G[:, 3], np.ones(len(G))], G[:, :2], rcond=None)[0]   # lon, lat -> px
DHBOX = box(-104.872778, 38.811667, -104.805, 38.874722)   # catalogue extent
def dh_px(lon, lat): return tuple(np.array([lon, lat, 1]) @ A)
PANEL = 300
def topo_crop(year, bb):
    im, ((s, w), (n, e)) = TOPO[year]; W, H = im.size
    x0, y0, x1, y1 = bb
    box_px = ((x0 - w) / (e - w) * W, (n - y1) / (n - s) * H, (x1 - w) / (e - w) * W, (n - y0) / (n - s) * H)
    c = im.crop(tuple(int(v) for v in box_px)).resize((PANEL, PANEL), Image.NEAREST if box_px[2]-box_px[0] < PANEL else Image.LANCZOS)
    return c, lambda lon, lat: ((lon - x0) / (x1 - x0) * PANEL, (y1 - lat) / (y1 - y0) * PANEL)
def dh_crop(bb):
    x0, y0, x1, y1 = bb
    pts = [dh_px(x, y) for x, y in ((x0, y1), (x1, y1), (x1, y0), (x0, y0))]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    c = DHIMG.crop((int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)))).resize((PANEL, PANEL), Image.LANCZOS)
    return c, lambda lon, lat: ((lon - x0) / (x1 - x0) * PANEL, (y1 - lat) / (y1 - y0) * PANEL)
def sheet(item_id, title, geoms, out):
    u = geoms[0]
    for g in geoms[1:]: u = u.union(g)
    x0, y0, x1, y1 = u.bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    half = max((x1 - x0) * 0.6 * 0.78, (y1 - y0) * 0.6, 0.0065)        # at least ~1.4 km across
    bb = (cx - half / 0.78, cy - half, cx + half / 0.78, cy + half)
    eds = [('1893 topo', lambda b: topo_crop(1893, b))]
    if DHBOX.contains(u.centroid): eds.append(('1895 Davis & Hennigar', dh_crop))
    eds += [('1909 topo', lambda b: topo_crop(1909, b)), ('1942 topo', lambda b: topo_crop(1942, b)), ('1951 topo', lambda b: topo_crop(1951, b))]
    W = PANEL * len(eds); img = Image.new('RGB', (W, PANEL * 2 + 46), 'white'); d = ImageDraw.Draw(img)
    d.text((6, 4), f'{item_id}: {title}'[:150], fill='black')
    for i, (lab, fn) in enumerate(eds):
        c, tr = fn(bb)
        img.paste(c, (i * PANEL, 30)); d.text((i * PANEL + 4, 18), lab, fill='black')
        c2 = c.copy(); d2 = ImageDraw.Draw(c2)
        for g in geoms:
            for part in getattr(g, 'geoms', [g]):
                d2.line([tr(x, y) for x, y in part.coords], fill=(230, 0, 200), width=3)
        img.paste(c2, (i * PANEL, 30 + PANEL + 16))
    d.text((6, 30 + PANEL + 2), 'same areas with the TIGER 2024 street drawn in magenta', fill='black')
    img.save(out, quality=85)
    return [e[0] for e in eds]
