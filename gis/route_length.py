#!/usr/bin/env python3
"""Route miles of the modelled streetcar network on given dates, compared with published figures.
Usage: python3 gis/route_length.py [YYYY-MM-DD ...]. Uses atlas/dist/atlas.json (run build_atlas first).
A segment counts on a date if valid_from.from (or .to for 'by' dates) <= date <= valid_to.to (date < valid_to for 'by' ends).
Segments of other companies (ruxton-1, Manitou Electric) are excluded."""
import json, sys
from pyproj import Geod
from shapely.geometry import shape
import os
G = Geod(ellps='WGS84'); A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'atlas/dist/atlas.json')))
EXCLUDE = {'seg:ruxton-1'}
def on(s, d):
    """In service on date d (ISO). An end given as 'by X' (precision 'by') means closed on or
    before X, so the segment is out of service on X itself (the PUC counts on 1 January)."""
    a = s['valid_from']; b = s['valid_to']
    lo = a.get('from') or a.get('to') or '1887-01-01'
    hi = b.get('to') or b.get('from') or ('1932-04-30' if s.get('mode', 'streetcar') == 'streetcar' else '9999-12-31')  # no end: streetcars ended 1932; other lines still run
    if b.get('precision') == 'by':
        return lo <= d < hi
    return lo <= d <= hi
def miles(d):
    r = t = 0.0; ids = []
    for k, s in A['segments'].items():
        if k in EXCLUDE or s.get('mode', 'streetcar') != 'streetcar' or not on(s, d): continue
        l = G.geometry_length(shape(s['geometry'])) / 1609.344; r += l
        tf = (s.get('tracks_from') or {}).get('from')
        t += l * ((s.get('tracks') or 1) if (not tf or tf <= d) else 1); ids.append(k)
    return r, t, ids
if __name__ == '__main__':
    for d in sys.argv[1:] or ['1889-12-31', '1903-10-01', '1921-12-31', '1923-12-31', '1926-01-01', '1928-01-01', '1930-01-01', '1932-04-30']:
        r, t, ids = miles(d); print(f'{d}: {r:.2f} route mi, {t:.2f} track mi, {len(ids)} segments')
