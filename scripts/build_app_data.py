#!/usr/bin/env python3
"""Copy the data the new app needs into app/public/ (generated; git-ignored).

  app/public/data/atlas.json   copy of atlas/dist/atlas.json (run build_atlas first)
  app/public/data/roads.json   simplified TIGER 2024 road centrelines (the modern-street base)
  app/public/data/layers.json  topo editions and Sanborn sheets with their bounds and image paths
  app/public/overlays/...      the warped overlay images (from site/overlays/)
  app/public/media/public/...  public-domain media the app links to (clippings, located photos, models)

The app reads these through app/src/data/ only. Paths inside atlas.json (media/public/...) are kept,
so they resolve against the app's base URL."""
import json, os, glob, re, shutil, struct, base64
from shapely.geometry import shape
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
OUT = 'app/public'
for d in ('data', 'overlays', 'media'):
    os.makedirs(f'{OUT}/{d}', exist_ok=True)
A = json.load(open('atlas/dist/atlas.json'))
shutil.copyfile('atlas/dist/atlas.json', f'{OUT}/data/atlas.json')

roads = []
for f in json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']:
    g = shape(f['geometry']).simplify(0.00008)
    for part in getattr(g, 'geoms', [g]):
        roads.append([[round(x, 5), round(y, 5)] for x, y in part.coords])
json.dump({'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'properties': {}, 'geometry': {'type': 'MultiLineString', 'coordinates': roads}}]},
    open(f'{OUT}/data/roads.json', 'w'), separators=(',', ':'))

def copy(src, rel):
    dst = f'{OUT}/{rel}'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        shutil.copyfile(src, dst)

layers = {'sanborn': [], 'topo': []}
for g in sorted(glob.glob('gis/georef/sanborn-*.json')):
    m = json.load(open(g))
    o = m.get('overlay')
    if o and os.path.exists(o['file']):
        rel = 'overlays/' + os.path.basename(o['file']); copy(o['file'], rel)
        layers['sanborn'].append({'id': m['sheet'], 'bounds': o['bounds'], 'url': rel})
for g in sorted(glob.glob('gis/topo/usgs-topo-*.json')):
    m = json.load(open(g))
    if os.path.exists(m['file']):
        rel = 'overlays/' + os.path.basename(m['file']); copy(m['file'], rel)
        layers['topo'].append({'id': m['id'], 'year': m['year'], 'scale': m['scale'], 'bounds': m['bounds'], 'url': rel})
json.dump(layers, open(f'{OUT}/data/layers.json', 'w'), indent=1)

# the Leaflet prototype, as a fallback for browsers without WebGL (the app links to it and switches to it)
if os.path.exists('site/atlas.html'):
    html = open('site/atlas.html').read().replace('../media/public/', 'media/public/')
    open(f'{OUT}/atlas-leaflet.html', 'w').write(html)   # its clippings and photos are the media copied below

n = 0
for m in A['media'].values():
    p = m.get('path') or ''
    if p.startswith('media/public/') and (m.get('event') or m.get('camera')) and os.path.exists(p):
        copy(p, 'media/' + p[len('media/'):]); n += 1
def glb_to_gltf_json(src, dst):
    """GLB -> glTF JSON with the binary buffer embedded as a data URI (served as .json; three.js parses it)."""
    b = open(src, 'rb').read()
    magic, version, length = struct.unpack_from('<4sII', b, 0)
    assert magic == b'glTF' and version == 2
    off, doc, binchunk = 12, None, b''
    while off < length:
        clen, ctype = struct.unpack_from('<II', b, off)
        chunk = b[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A: doc = json.loads(chunk)
        elif ctype == 0x004E4942: binchunk = chunk
        off += 8 + clen
    if doc.get('buffers'):
        doc['buffers'][0]['uri'] = 'data:application/octet-stream;base64,' + base64.b64encode(binchunk).decode()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(doc, open(dst, 'w'), separators=(',', ':'))

models = []
for f in sorted(glob.glob('models/dist/*.glb')):
    sid = os.path.basename(f)[:-4]
    prov = f'models/src/{sid}.provenance.json'
    if not os.path.exists(prov):
        continue                                   # a model without provenance is not published
    glb_to_gltf_json(f, f'{OUT}/media/models/{sid}.gltf.json'); copy(prov, f'media/models/{sid}.provenance.json')
    P = json.load(open(prov)); src = json.load(open(f'models/src/{sid}.json'))
    fp = (src.get('footprint_lonlat') or {}).get('value')
    models.append({'id': sid, 'title': P['title'], 'subjects': P.get('subject_ids', []), 'footprint': fp})
json.dump({'models': models}, open(f'{OUT}/data/models.json', 'w'), indent=1)
print(f'app/public: atlas.json, roads ({len(roads)} lines), {len(layers["topo"])} topo, {len(layers["sanborn"])} sanborn, {n} media files, {len(models)} models')
