#!/usr/bin/env python3
"""Reproject a window of a USGS GeoTIFF (its own neatline registration) to UTM 13N and return it; used by
trace_guided.py and for crop checks. CLI: topo_crop.py <tif> lon0 lat0 lon1 lat1 res_m out.png [line.geojson ...]
draws each GeoJSON line (red, then blue, green, magenta) over the crop so a trace can be looked at on the sheet."""
import sys, json, numpy as np, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
FWD = Transformer.from_crs(4326, 32613, always_xy=True).transform
INV = Transformer.from_crs(32613, 4326, always_xy=True).transform
def crop(tif, lon0, lat0, lon1, lat1, res):
    xs, ys = zip(*[FWD(a, b) for a in (lon0, lon1) for b in (lat0, lat1)])
    x0, y1 = min(xs), max(ys); w = int((max(xs) - x0) / res); h = int((y1 - min(ys)) / res)
    tr = from_origin(x0, y1, res, res)
    with rasterio.open(tif) as src:
        if src.count == 1:
            idx = np.zeros((h, w), dtype=src.dtypes[0])
            reproject(rasterio.band(src, 1), idx, dst_transform=tr, dst_crs='EPSG:32613', resampling=Resampling.nearest)
            try: cmap = src.colormap(1)
            except ValueError: cmap = {i: (i, i, i, 255) for i in range(256)}
            lut = np.array([cmap.get(i, (255, 255, 255, 255))[:3] for i in range(256)], dtype=np.uint8)
            rgb = lut[idx.astype(np.uint8)]
        else:
            out = np.zeros((3, h, w), dtype=np.uint8)
            for i in range(3):
                reproject(rasterio.band(src, i + 1), out[i], dst_transform=tr, dst_crs='EPSG:32613', resampling=Resampling.bilinear)
            rgb = out.transpose(1, 2, 0)
    return rgb, tr
def lines_of(path):
    g = json.load(open(path)); fs = g['features'] if g.get('type') == 'FeatureCollection' else [g]
    for f in fs:
        geom = f['geometry']; cs = [geom['coordinates']] if geom['type'] == 'LineString' else geom['coordinates'] if geom['type'] == 'MultiLineString' else []
        if geom['type'] == 'Point': cs = [[geom['coordinates']]]
        for c in cs: yield c
if __name__ == '__main__':
    tif = sys.argv[1]; lon0, lat0, lon1, lat1, res = map(float, sys.argv[2:7]); out = sys.argv[7]
    rgb, tr = crop(tif, lon0, lat0, lon1, lat1, res)
    im = Image.fromarray(rgb).convert('RGB'); d = ImageDraw.Draw(im)
    cols = [(255, 0, 0), (0, 90, 255), (0, 170, 0), (220, 0, 220)]
    for k, p in enumerate(sys.argv[8:]):
        for c in lines_of(p):
            px = [((FWD(*q[:2])[0] - tr.c) / res, (tr.f - FWD(*q[:2])[1]) / res) for q in c]
            if len(px) == 1: d.ellipse([px[0][0]-5, px[0][1]-5, px[0][0]+5, px[0][1]+5], outline=cols[k % 4], width=2)
            else: d.line(px, fill=cols[k % 4], width=1)
    import os
    g = int(os.environ.get('GRID', '0'))          # GRID=100: pixel grid with labels, for reading guide points by eye
    if g:
        for x in range(0, im.width, g): d.line([(x, 0), (x, im.height)], fill=(0, 160, 255), width=1); d.text((x + 2, 2), str(x), fill=(0, 0, 255))
        for y in range(0, im.height, g): d.line([(0, y), (im.width, y)], fill=(0, 160, 255), width=1); d.text((2, y + 2), str(y), fill=(0, 0, 255))
    im.save(out); print(out, im.size)
