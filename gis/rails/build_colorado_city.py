#!/usr/bin/env python3
"""Build gis/rails/drg-manitou-colorado-city.geojson: the D&RG Manitou branch through Colorado City, spliced into
the shared Fountain Creek corridor by gis/build_segments.py ('splice:' token in gis/steam-segments.csv).

Parts, west to east:
  1. west of S 24th St (old S 4th St): drg-manitou-west-guide.json, points read by eye on the USGS 1948 1:24,000
     Colorado Springs quadrangle (scan 400772): a railroad symbol along the north bank of Fountain Creek from about
     26th St, then a dashed line to the Midland line near 31st St. Low confidence (the branch west of Colorado City
     was removed in 1939, so the 1948 sheet shows at most its grade).
  2. S 24th St to S 22nd St (old 4th to 2nd), past the D&RG Colorado City freight and passenger depot: the track
     centreline drawn on Sanborn 1907 sheet 99 (labelled "D.&R.G. R.R."), pixels in sanborn-1907-099-track-px.json
     (main track; midpoint of the two rail lines), converted with the sheet's affine fit (gis/georef/sanborn-1907-099.json,
     RMS 3.7 m).
  3. S 22nd St to the Midland line near 21st St and the creek: drg-manitou-1948-trace.geojson, a DP trace of the
     railroad labelled "Denver and Rio Grande Western" on the 1948 1:24,000 sheet (trace_1948_24k.py, checked by eye).
The corridor east and west of the splice is unchanged."""
import json, os, numpy as np
from shapely.geometry import LineString
from shapely.ops import transform
from pyproj import Transformer
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
fwd = Transformer.from_crs(4326, 32613, always_xy=True).transform
inv = Transformer.from_crs(32613, 4326, always_xy=True).transform
J = json.load(open('gis/georef/sanborn-1907-099.json'))
P = np.array([g['pixel'] + [1] for g in J['gcps']]); W = np.array([g['lonlat'] for g in J['gcps']])
A = np.linalg.lstsq(P, W, rcond=None)[0]
san = [tuple(np.array([x, y, 1]) @ A) for y, x in json.load(open('gis/rails/sanborn-1907-099-track-px.json'))]
west = [tuple(p) for p in json.load(open('gis/rails/drg-manitou-west-guide.json'))][:-1]   # last point = sheet's NW end
east = [tuple(p) for p in json.load(open('gis/rails/drg-manitou-1948-trace.geojson'))['geometry']['coordinates']][1:]
east_m = transform(fwd, LineString(east)).simplify(3.0)                  # drop the trace's pixel jitter
pts = west + san + [inv(*c) for c in east_m.coords]
line = transform(fwd, LineString(pts))
out = {'type': 'Feature', 'properties': {
    'id': 'drg-manitou-colorado-city', 'segment': 'seg:drg-manitou',
    'sources': 'Sanborn 1907 sheet 99 (Library of Congress; public domain); USGS 1:24,000 Colorado Springs 1948 (scan 400772; public domain)',
    'parts': [{'from': 0, 'to': len(west), 'basis': '1948 1:24,000 topo, read by eye (railroad symbol, then dashed grade); low'},
              {'from': len(west), 'to': len(west) + len(san), 'basis': 'Sanborn 1907 sheet 99 track centreline'},
              {'from': len(west) + len(san), 'to': len(pts), 'basis': '1948 1:24,000 topo, D&RGW railroad symbol (DP trace)'}],
    'length_m': round(line.length)},
    'geometry': {'type': 'LineString', 'coordinates': [[round(x, 6), round(y, 6)] for x, y in pts]}}
json.dump(out, open('gis/rails/drg-manitou-colorado-city.geojson', 'w'), indent=0)
print(len(pts), 'points', round(line.length), 'm')
