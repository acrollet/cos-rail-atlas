#!/usr/bin/env python3
"""Regenerate gis/topo/rails-1909-colorado-city-report.json: the GOAL-3 A3 distances of the Manitou-corridor steam
segments (drg-manitou, cm-1, mt-1, cm-2) to the 1909 1:125,000 topo trace, before and after the latest D&RG
Manitou branch change. Runs gis/topo/trace_topo.py on the current atlas into a temporary folder (the committed
gis/topo/rails-1909.geojson is not touched); 'before' is the previous report's 'after'.
Usage: python3 gis/topo/colorado_city_report.py "note on the change"   (run after build_atlas and build_app_data)"""
import json, os, subprocess, sys, tempfile
from shapely.geometry import shape, Point
from shapely.ops import transform
from pyproj import Transformer
OUT = 'gis/topo/rails-1909-colorado-city-report.json'
SEGS = ['seg:drg-manitou', 'seg:cm-1', 'seg:mt-1', 'seg:cm-2']
SPLICE = 'gis/rails/drg-manitou-colorado-city.geojson'
old = json.load(open(OUT))
tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, 'gis/topo/trace_topo.py', 'atlas/dist/atlas.json',
                'site/overlays/usgs-topo-1909-125000-402962.webp', 'app/public/data/layers.json', '1909',
                f'{tmp}/rails-1909.geojson'], check=True, stdout=subprocess.DEVNULL)
new = json.load(open(f'{tmp}/rails-1909-report.json'))
fwd = Transformer.from_crs(4326, 32613, always_xy=True).transform
A = json.load(open('atlas/dist/atlas.json'))['segments']
splice = transform(fwd, shape(json.load(open(SPLICE))['geometry']))
model = transform(fwd, shape(A['seg:drg-manitou']['geometry']))
own = []   # drg-manitou trace points every ~240 m (6 profiles of 40 m) where the model is on its own line (the splice)
for f in json.load(open(f'{tmp}/rails-1909.geojson'))['features']:
    if f['properties']['segment'] != 'seg:drg-manitou': continue
    for p in f['geometry']['coordinates'][::6]:
        q = Point(fwd(*p))
        if splice.distance(model.interpolate(model.project(q))) < 5: own.append(round(q.distance(model)))
rep = {'note': sys.argv[1] if len(sys.argv) > 1 else old.get('note', ''),
       'method': 'gis/topo/colorado_city_report.py: gis/topo/trace_topo.py rerun on atlas/dist/atlas.json; [median_m, max_m, samples every 250 m, share of profiles with no ink]'}
for k in SEGS:
    rep[k] = {'before': old[k]['after'], 'after': [round(v, 3) if isinstance(v, float) else v for v in new[k]]}
rep['own_line_stretch_every_250m'] = own
json.dump(rep, open(OUT, 'w'), indent=1, ensure_ascii=False)
for k in SEGS: print(k, rep[k])
print('own line:', own)
