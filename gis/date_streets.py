#!/usr/bin/env python3
"""Give each TIGER 2024 road piece an approximate first year from subdivision plat recording dates.

Source: City of Colorado Springs GIS, GeneralUse/LandRecords/MapServer layer 2 "Subdivisions" (RECDATE, or
ORIG_RECDATE where RECDATE is empty), downloaded for the map area to
media/local/work/cos-subdiv/cos-subdivisions-mapbbox.geojson (local only; re-fetch with the URL in gis/README.md).

Method, for each road piece (one part of a TIGER feature):
  - sample points every ~25 m along it;
  - for each sample, the earliest recording year of any subdivision within 15 m (a street on a plat boundary takes
    the older side; the ROW of a dedicated street lies inside or along its plat);
  - the piece's year is the median of the dated samples, if at least half the samples are dated; otherwise null.
A recorded plat is not a built street: the year is the earliest date the street existed on paper, so the map
shows streets no earlier than their plat. Replats in this layer replace older plats, so some old streets carry
a later date. Undated pieces (section-line roads, highways, unplatted land) are shown in every year.

Writes gis/street-years.json: {"source": ..., "years": {"<linearid>:<part>": year or null}}.
"""
import datetime, json, math, statistics, sys
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

SUB = sys.argv[1] if len(sys.argv) > 1 else 'media/local/work/cos-subdiv/cos-subdivisions-mapbbox.geojson'
# Manitou Springs keeps its own subdivision layer (services6.arcgis.com/JvLU4FaQtqrjGWfU, Manitou_Springs_Subdivisions):
# it has no dates, but its DOCUMENT numbers are the county's, and 252 of its 253 documents are in the Colorado Springs
# layer with a recording date; manitou-subdivisions-dated.geojson carries those dates (GOAL-3 B2)
MAN = 'media/local/work/cos-subdiv/manitou-subdivisions-dated.geojson'
polys, years = [], []
import os as _os
feats_in = json.load(open(SUB))['features'] + (json.load(open(MAN))['features'] if _os.path.exists(MAN) else [])
for f in feats_in:
    p = f['properties']
    y = None
    if p.get('RECDATE') is not None:
        y = (datetime.datetime(1970, 1, 1) + datetime.timedelta(milliseconds=p['RECDATE'])).year
    elif p.get('ORIG_RECDATE'):
        y = int(str(p['ORIG_RECDATE'])[:4])
    if not y or y < 1860 or not f.get('geometry'):
        continue
    g = shape(f['geometry'])
    if not g.is_valid:
        g = g.buffer(0)
    polys.append(g); years.append(y)
tree = STRtree(polys)
D = 15 / 111000.0          # 15 m in degrees of latitude
STEP = 25 / 111000.0

out = {}
for f in json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']:
    g = shape(f['geometry'])
    for i, part in enumerate(getattr(g, 'geoms', [g])):
        n = max(2, int(part.length / STEP) + 1)
        ys = []
        for k in range(n):
            pt = part.interpolate(k / (n - 1), normalized=True)
            idx = tree.query(pt, predicate='dwithin', distance=D)
            cand = [years[j] for j in idx]
            ys.append(min(cand) if cand else None)
        dated = [y for y in ys if y is not None]
        out[f"{f['properties']['linearid']}:{i}"] = int(statistics.median(dated)) if len(dated) * 2 >= len(ys) else None

# limited-access roads: opening years from gis/street-years-manual.csv override the plat dates (GOAL-3 B1).
# A row matches a TIGER feature by linearid or name (and mtfcc if given); from_point/to_point are reserved for
# cutting a piece and are not used yet (every row applies to whole pieces).
import csv, os
manual = 0
if os.path.exists('gis/street-years-manual.csv'):
    rows = list(csv.DictReader(open('gis/street-years-manual.csv')))
    for f in json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']:
        pr = f['properties']
        for r in rows:
            if r['match'] in (pr['name'], pr['linearid']) and (not r['mtfcc'] or r['mtfcc'] == pr.get('mtfcc')):
                g = shape(f['geometry'])
                for i in range(len(getattr(g, 'geoms', [g]))): out[f"{pr['linearid']}:{i}"] = int(r['year']); manual += 1
json.dump({'source': 'City of Colorado Springs GIS, LandRecords/Subdivisions (recording dates), fetched 2026-12-13; '
                     'limited-access roads from gis/street-years-manual.csv; '
                     'year = median over the street of the earliest plat within 15 m (approximate)',
           'years': out}, open('gis/street-years.json', 'w'), separators=(',', ':'))
v = [y for y in out.values() if y is not None]
print(f'street-years: {len(out)} road pieces, {len(v)} dated ({min(v)}-{max(v)}), {len(out) - len(v)} undated; {manual} set from gis/street-years-manual.csv')
for dec in range(1870, 1980, 10):
    print(f'  by {dec + 9}: {sum(1 for y in v if y <= dec + 9)} dated pieces')
