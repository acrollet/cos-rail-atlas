#!/usr/bin/env python3
"""Cut USGS historical topo GeoTIFFs (public domain) to the mapped area and write web overlays.
Usage: python3 gis/topo/warp_topo.py <asset_id> [--check]
Reads media/local/maps/geotiff/<asset_id>.tif (the USGS GeoTIFF of the same scan as the GeoPDF) and, where that quad does
not reach the box, the adjacent quads of the same edition listed in ADJACENT. Each quad is clipped to its own neatline (the
nominal quad cell in its NAD27 coordinates, so the collar of one never covers the map of the next) and reprojected to Web
Mercator over BBOX at RES metres per pixel. Writes
  site/overlays/<asset_id>.webp  (the overlay; must stay under MAX_BYTES)
  gis/topo/<asset_id>.json       (bounds in lat/lon, edition, scale, sources, and any side of BBOX the quads do not reach)
BBOX (owner request 2026-12-13): the bounding box of every mapped segment and every placed place at any date (atlas/dist/
atlas.json), plus MARGIN degrees, rounded outward to 0.005 degree, and south to PHONE_SOUTH. The app limits the map to this box (layers.json 'box').
The GeoTIFFs' own georeferencing is used as is (USGS neatline registration)."""
import sys, json, os, math
import numpy as np, rasterio
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.transform import from_bounds
from pyproj import Transformer
from PIL import Image
MARGIN = 0.01
# On a phone the opening view puts the network above the bottom sheet, so it reaches further south than the network
# (measured 2026-12-13: south edge 38.644 at 390x844, 38.673 at 360x640). The box goes down to PHONE_SOUTH so that the
# opening view fits inside it and the map limit does not crop it.
PHONE_SOUTH = 38.60
RES = 10.0            # m/px in Web Mercator; no finer than the earlier 9 m/px overlays
MAX_BYTES = 2_500_000
# quad cells (lon0, lat0, lon1, lat1; NAD27) from the USGS TNM API (boundingBox), and the adjacent quads of the same edition
CELL = {
    'usgs-topo-1893-125000-232598': (-105.0, 38.5, -104.5, 39.0),     # Colorado Springs 30'
    'usgs-topo-1909-125000-402962': (-105.0, 38.5, -104.5, 39.0),
    'usgs-topo-1942-125000-466822': (-105.0, 38.5, -104.5, 39.0),
    'usgs-topo-1951-62500-402256': (-105.0, 38.75, -104.75, 39.0),    # Colorado Springs 15'
    'usgs-topo-1951-62500-402898': (-104.75, 38.75, -104.5, 39.0),    # Falcon 15', 1951 (east)
    'usgs-topo-1951-62500-402714': (-105.0, 38.5, -104.75, 38.75),    # Mount Big Chief 15', 1951 (south)
    'usgs-topo-1951-62500-466932': (-104.75, 38.5, -104.5, 38.75),    # Fountain 15', 1951 (south-east)
}
ADJACENT = {'usgs-topo-1951-62500-402256': ['usgs-topo-1951-62500-402898', 'usgs-topo-1951-62500-402714', 'usgs-topo-1951-62500-466932']}

def mapped_box(path='atlas/dist/atlas.json'):
    A = json.load(open(path)); xs, ys = [], []
    def walk(c):
        if isinstance(c[0], (int, float)): xs.append(c[0]); ys.append(c[1])
        else:
            for d in c: walk(d)
    for s in A['segments'].values():
        if s.get('geometry'): walk(s['geometry']['coordinates'])
    for p in A['places'].values():
        if p.get('lon') is not None: xs.append(p['lon']); ys.append(p['lat'])
    f, c = lambda v: math.floor(v / 0.005) * 0.005, lambda v: math.ceil(v / 0.005) * 0.005
    return tuple(round(v, 3) for v in (f(min(xs) - MARGIN), min(f(min(ys) - MARGIN), PHONE_SOUTH), c(max(xs) + MARGIN), c(max(ys) + MARGIN)))

def warp_one(aid, dst_tr, w, h):
    """Reproject one quad, clipped to its neatline cell; returns (rgb, valid mask)."""
    with rasterio.open(f'media/local/maps/geotiff/{aid}.tif') as src:
        # neatline mask in source pixels (every 4th pixel, then repeated): inside the quad cell in the source's own NAD27 lon/lat
        step = 4; rr, cc = np.mgrid[0:src.height:step, 0:src.width:step]
        xs, ys = rasterio.transform.xy(src.transform, rr.ravel(), cc.ravel())
        lon, lat = Transformer.from_crs(src.crs, 'EPSG:4267', always_xy=True).transform(np.array(xs), np.array(ys))
        x0, y0, x1, y1 = CELL[aid]
        ins = ((lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)).reshape(rr.shape).astype(np.uint8)
        ins = np.repeat(np.repeat(ins, step, 0), step, 1)[:src.height, :src.width]
        msk = np.zeros((h, w), dtype=np.uint8)
        reproject(ins, msk, src_transform=src.transform, src_crs=src.crs, dst_transform=dst_tr, dst_crs='EPSG:3857', resampling=Resampling.nearest, src_nodata=None)
        out = np.zeros((3, h, w), dtype=np.uint8)
        if src.count == 1:
            idx = np.zeros((h, w), dtype=src.dtypes[0])
            reproject(rasterio.band(src, 1), idx, src_transform=src.transform, src_crs=src.crs, dst_transform=dst_tr, dst_crs='EPSG:3857', resampling=Resampling.nearest)
            try: cmap = src.colormap(1)
            except ValueError: cmap = {i: (i, i, i, 255) for i in range(256)}
            lut = np.array([cmap.get(i, (255, 255, 255, 255))[:3] for i in range(256)], dtype=np.uint8)
            out = lut[idx.astype(np.uint8)].transpose(2, 0, 1)
        else:
            for i in range(3):
                reproject(rasterio.band(src, i + 1), out[i], src_transform=src.transform, src_crs=src.crs, dst_transform=dst_tr, dst_crs='EPSG:3857', resampling=Resampling.bilinear)
        return out, msk.astype(bool), str(src.crs)

def main(aid):
    BBOX = mapped_box()
    l, b, r, t = transform_bounds('EPSG:4326', 'EPSG:3857', *BBOX)
    w, h = int((r - l) / RES), int((t - b) / RES)
    dst_tr = from_bounds(l, b, r, t, w, h)
    rgb = np.full((3, h, w), 255, dtype=np.uint8); have = np.zeros((h, w), dtype=bool); used = []; crs = ''; outs = []
    for q in [aid] + ADJACENT.get(aid, []):
        if not os.path.exists(f'media/local/maps/geotiff/{q}.tif'): continue
        out, msk, c = warp_one(q, dst_tr, w, h); crs = crs or c
        put = msk & ~have
        if put.any(): rgb[:, put] = out[:, put]; have |= put; used.append(q)
        outs.append((out, msk))
    # hairline seams left by the neatline masks: fill from whichever quad has image there (its collar edge)
    for out, msk in outs:
        put = ~have & (out.max(0) > 0)
        rgb[:, put] = out[:, put]; have |= put
    # sides of the box the quads do not reach (a side counts as short where more than 1% of its edge pixels are empty)
    short = [side for side, edge in (('north', have[0]), ('south', have[-1]), ('west', have[:, 0]), ('east', have[:, -1])) if (~edge).mean() > 0.01]
    os.makedirs('site/overlays', exist_ok=True)
    dst = f'site/overlays/{aid}.webp'
    for q in (62, 55, 48, 40):
        Image.fromarray(rgb.transpose(1, 2, 0)).save(dst, 'WEBP', quality=q, method=6)
        if os.path.getsize(dst) <= MAX_BYTES: break
    size = os.path.getsize(dst)
    assert size <= MAX_BYTES, f'{dst} is {size} bytes, over {MAX_BYTES}'
    year, scale = aid.split('-')[2], aid.split('-')[3]
    json.dump({'id': aid, 'year': int(year), 'scale': int(scale), 'bounds': [[BBOX[1], BBOX[0]], [BBOX[3], BBOX[2]]],
               'file': dst, 'source_crs': crs, 'res_m': RES, 'size': [w, h], 'bytes': size, 'webp_quality': q,
               'quads': used, 'short_sides': short, 'empty_fraction': round(float((~have).mean()), 4),
               'source': f'USGS Historical Topographic Map Collection, {", ".join(used)}'}, open(f'gis/topo/{aid}.json', 'w'), indent=1)
    print(aid, BBOX, w, h, size, 'q', q, 'quads', used, 'short', short, 'empty', round(float((~have).mean()), 4))

if __name__ == '__main__':
    main(sys.argv[1])
