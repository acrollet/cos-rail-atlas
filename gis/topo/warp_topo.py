#!/usr/bin/env python3
"""Cut USGS historical topo GeoPDFs (public domain) to the study area and write web overlays.
Usage: python3 gis/topo/warp_topo.py <asset_id> [dpi]
Reads media/local/maps/geotiff/<asset_id>.tif (the USGS GeoTIFF of the same scan as the GeoPDF), reprojects to Web Mercator over BBOX at RES metres per pixel, and writes
  site/overlays/<asset_id>.jpg   (the overlay)
  gis/topo/<asset_id>.json       (bounds in lat/lon for Leaflet, edition year, scale, source)
The GeoPDF's own georeferencing is used as is (USGS neatline registration)."""
import sys, json, os, glob
import numpy as np, rasterio
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.transform import from_bounds
from PIL import Image
BBOX = (-104.935, 38.775, -104.745, 38.895)  # lon/lat: Manitou to east of Union Blvd, Broadmoor to Roswell
RES = 9.0
aid = sys.argv[1]; dpi = sys.argv[2] if len(sys.argv) > 2 else '150'
src_path = f'media/local/maps/geotiff/{aid}.tif'  # USGS GeoTIFF of the same scan (GDAL here cannot read the GeoPDFs)
l, b, r, t = transform_bounds('EPSG:4326', 'EPSG:3857', *BBOX)
w, h = int((r - l) / RES), int((t - b) / RES)
dst_tr = from_bounds(l, b, r, t, w, h)
with rasterio.open(src_path) as src:
    out = np.zeros((3, h, w), dtype=np.uint8)
    if src.count == 1:  # paletted: warp indices (nearest), then apply the colour map
        idx = np.zeros((h, w), dtype=src.dtypes[0])
        reproject(rasterio.band(src, 1), idx, src_transform=src.transform, src_crs=src.crs,
                  dst_transform=dst_tr, dst_crs='EPSG:3857', resampling=Resampling.nearest)
        try: cmap = src.colormap(1)
        except ValueError: cmap = {i: (i, i, i, 255) for i in range(256)}
        lut = np.array([cmap.get(i, (255, 255, 255, 255))[:3] for i in range(256)], dtype=np.uint8)
        out = lut[idx.astype(np.uint8)].transpose(2, 0, 1)
    else:
        for i in range(3):
            reproject(rasterio.band(src, i + 1), out[i], src_transform=src.transform, src_crs=src.crs,
                      dst_transform=dst_tr, dst_crs='EPSG:3857', resampling=Resampling.bilinear)
    crs = str(src.crs)
img = Image.fromarray(out.transpose(1, 2, 0))
os.makedirs('site/overlays', exist_ok=True)
img.save(f'site/overlays/{aid}.jpg', quality=70)
year, scale = aid.split('-')[2], aid.split('-')[3]
json.dump({'id': aid, 'year': int(year), 'scale': int(scale), 'bounds': [[BBOX[1], BBOX[0]], [BBOX[3], BBOX[2]]],
           'file': f'site/overlays/{aid}.jpg', 'source_crs': crs, 'dpi': int(dpi), 'res_m': RES, 'size': [w, h],
           'source': f'USGS Historical Topographic Map Collection, {aid}'}, open(f'gis/topo/{aid}.json', 'w'), indent=1)
print(aid, w, h, crs, os.path.getsize(f'site/overlays/{aid}.jpg'))
