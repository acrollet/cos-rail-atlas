#!/usr/bin/env python3
"""Pixel <-> lon/lat for a fitted Sanborn sheet (GOAL-5 C3/C6). Uses the same least-squares similarity as warp.py,
refitted from the control points stored in gis/georef/<sheet>.json (full-size scan pixels)."""
import json, math, os
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LAT0 = 38.8255; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110950
def fit(sheet):
    J = json.load(open(os.path.join(ROOT, 'gis/georef', sheet + '.json')))
    P = np.array([g['pixel'] for g in J['gcps']], float); W = np.array([[g['lonlat'][0]*KX, g['lonlat'][1]*KY] for g in J['gcps']])
    zp = P[:, 0] - 1j*P[:, 1]; zw = W[:, 0] + 1j*W[:, 1]
    k = np.sum((zw - zw.mean()) * np.conj(zp - zp.mean())) / np.sum(abs(zp - zp.mean())**2); t = zw.mean() - k*zp.mean()
    def px2ll(x, y):
        z = k*(x - 1j*y) + t; return (z.real/KX, z.imag/KY)
    def ll2px(lon, lat):
        z = (lon*KX + 1j*lat*KY - t)/k; return (z.real, -z.imag)
    return J, px2ll, ll2px, abs(k)
