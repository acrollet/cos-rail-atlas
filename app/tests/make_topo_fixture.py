#!/usr/bin/env python3
"""Make the 2 x 2 tiled topo fixture (GOAL-4 C4): app/tests/fixtures/topo-tiles/.
Usage (repo root, a Python with numpy, rasterio, pyproj, Pillow): python3 app/tests/make_topo_fixture.py
A 64 x 48 px overlay over a small box in the city, each quarter one flat colour, goes through the same code the real
editions use: gis/topo/warp_topo.py cut_tiles (2 x 2 cut, bounds per tile) and scripts/build_app_data.py topo_entry
(layers.json entry). Writes the four tiles, the gis/topo-style JSON (topo.json) and the layers.json entry (layer.json).
tests/parity.py serves the entry in place of the real topo editions and checks that each tile is drawn at its bounds."""
import os, sys, ast, json, shutil
import numpy as np
from rasterio.transform import from_bounds
from rasterio.warp import transform_bounds
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'gis', 'topo'))
import warp_topo
OUT = os.path.join(ROOT, 'app', 'tests', 'fixtures', 'topo-tiles')
AID = 'usgs-topo-1999-125000-fixture'
BOX = (-104.84, 38.825, -104.80, 38.85)            # west, south, east, north: downtown, inside the map box
COLOURS = [[(200, 30, 30), (30, 160, 40)], [(30, 60, 200), (220, 200, 20)]]   # rows north to south, columns west to east
W, H = 64, 48

def main():
    os.makedirs(OUT, exist_ok=True)
    img = np.zeros((H, W, 3), dtype=np.uint8)
    for r in range(2):
        for c in range(2):
            img[r * H // 2:(r + 1) * H // 2, c * W // 2:(c + 1) * W // 2] = COLOURS[r][c]
    l, b, r, t = transform_bounds('EPSG:4326', 'EPSG:3857', *BOX)
    tiles = warp_topo.cut_tiles(img, from_bounds(l, b, r, t, W, H), AID, outdir=OUT)
    for x in tiles: x['file'] = os.path.relpath(x['file'], ROOT)
    meta = {'id': AID, 'year': 1999, 'scale': 125000, 'bounds': [[BOX[1], BOX[0]], [BOX[3], BOX[2]]], 'size': [W, H],
            'tiles': tiles, 'colours': COLOURS, 'note': 'test fixture, not a map'}
    json.dump(meta, open(os.path.join(OUT, 'topo.json'), 'w'), indent=1)
    # build_app_data.topo_entry, taken from the script's source (running the script would rebuild all app data)
    src = open(os.path.join(ROOT, 'scripts', 'build_app_data.py')).read()
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == 'topo_entry')
    ns = {'os': os, 'copy': lambda a, b: None}
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        exec(compile(ast.Module([fn], []), 'build_app_data.py', 'exec'), ns)
        entry = ns['topo_entry'](meta, copy=lambda a, b: None)
    finally:
        os.chdir(cwd)
    assert entry and len(entry['tiles']) == 4, entry
    json.dump(entry, open(os.path.join(OUT, 'layer.json'), 'w'), indent=1)
    print(json.dumps(entry, indent=1))

if __name__ == '__main__':
    main()
