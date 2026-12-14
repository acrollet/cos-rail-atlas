#!/usr/bin/env python3
"""Pixel in a topo_crop.py crop -> lon lat. Usage: crop_px.py lon0 lat0 lon1 lat1 res px py [px py ...]"""
import sys
sys.path.insert(0, 'gis/topo')
from topo_crop import FWD, INV
lon0, lat0, lon1, lat1, res = map(float, sys.argv[1:6])
xs, ys = zip(*[FWD(a, b) for a in (lon0, lon1) for b in (lat0, lat1)])
x0, y1 = min(xs), max(ys); v = list(map(float, sys.argv[6:]))
for px, py in zip(v[::2], v[1::2]):
    lon, lat = INV(x0 + px * res, y1 - py * res); print(round(lon, 6), round(lat, 6))
