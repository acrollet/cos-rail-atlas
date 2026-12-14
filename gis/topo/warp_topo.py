#!/usr/bin/env python3
"""Cut USGS historical topo GeoTIFFs (public domain) to the mapped area and write web overlays.
Usage: python3 gis/topo/warp_topo.py <asset_id> [--check]
Reads media/local/maps/geotiff/<asset_id>.tif (the USGS GeoTIFF of the same scan as the GeoPDF) and, where that quad does
not reach the box, the adjacent quads of the same edition listed in ADJACENT. Each quad is clipped to its own neatline (the
nominal quad cell in its NAD27 coordinates, so the collar of one never covers the map of the next) and reprojected to Web
Mercator over BBOX at RES metres per pixel. Writes
  site/overlays/<asset_id>.webp  (the overlay; must stay under MAX_BYTES)
  gis/topo/<asset_id>.json       (bounds in lat/lon, edition, scale, sources, and any side of BBOX the quads do not reach)
BBOX (owner requests 2026-12-13, 20:43 "wider map"): fixed, so that lines drawn "to the edge of the map area" do not grow it on
every run. It is the bounding box of every mapped segment and placed place after the cog railway was drawn to the summit and
the inclines were traced (atlas/dist/atlas.json without the intercity extensions to the edge), plus MARGIN degrees, rounded
outward to 0.005 degree, south to PHONE_SOUTH, and never smaller than the earlier box (BOX_MIN) on any side. `--box` prints
the box mapped_box() gives today, to check it still lies inside BBOX. The app limits the map to this box (layers.json 'box').
Where no quad of the same edition and scale exists for part of BBOX, that part is left transparent and named in
'short_sides'. An overlay over TILE_BYTES is split into 2 x 2 tiles, each with its own bounds ('tiles' in the JSON).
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
MAX_BYTES = 3_000_000    # one image (or one tile) at most this; over it at quality 62 the overlay is tiled 2 x 2
BOX_MIN = (-104.99, 38.60, -104.71, 38.96)   # the box before 2026-12-13 20:43
BBOX = (-105.055, 38.60, -104.71, 38.96)      # west: cog summit (-105.0424) - MARGIN, rounded out
# quad cells (lon0, lat0, lon1, lat1; NAD27) from the USGS TNM API (boundingBox), and the adjacent quads of the same edition
CELL = {
    'usgs-topo-1893-125000-232598': (-105.0, 38.5, -104.5, 39.0),     # Colorado Springs 30'
    'usgs-topo-1894-125000-234096': (-105.5, 38.5, -105.0, 39.0),     # Pikes Peak 30', 1894 (west; first edition, as 1893)
    'usgs-topo-1909-125000-402962': (-105.0, 38.5, -104.5, 39.0),
    'usgs-topo-1942-125000-466822': (-105.0, 38.5, -104.5, 39.0),
    'usgs-topo-1951-62500-402256': (-105.0, 38.75, -104.75, 39.0),    # Colorado Springs 15'
    'usgs-topo-1951-62500-402898': (-104.75, 38.75, -104.5, 39.0),    # Falcon 15', 1951 (east)
    'usgs-topo-1951-62500-402714': (-105.0, 38.5, -104.75, 38.75),    # Mount Big Chief 15', 1951 (south)
    'usgs-topo-1951-62500-466932': (-104.75, 38.5, -104.5, 38.75),    # Fountain 15', 1951 (south-east)
}
# No Pikes Peak 30' sheet of 1909 or 1942 and no Pikes Peak 15' 1:62,500 of 1951 is in the TNM collection (TNM API,
# 2026-12-13: Pikes Peak 1:125,000 1894 and 1901 only; 1:62,500 1901 only, and its registration is off by about 0.15 deg),
# so those editions stay uncovered west of -105.0.
ADJACENT = {'usgs-topo-1893-125000-232598': ['usgs-topo-1894-125000-234096'],
            'usgs-topo-1951-62500-402256': ['usgs-topo-1951-62500-402898', 'usgs-topo-1951-62500-402714', 'usgs-topo-1951-62500-466932']}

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

def uncovered(have, tr):
    """Bounding box [west, south, east, north] (lon/lat) of the part of BBOX no quad covers, or None."""
    if have.all(): return None
    rows = np.where((~have).any(1))[0]; cols = np.where((~have).any(0))[0]
    inv = Transformer.from_crs('EPSG:3857', 'EPSG:4326', always_xy=True).transform
    (w, s), (e, n) = inv(*(tr * (cols[0], rows[-1] + 1))), inv(*(tr * (cols[-1] + 1, rows[0])))
    return [round(w, 4), round(s, 4), round(e, 4), round(n, 4)]

def save_webp(arr, dst):
    for q in (62, 55, 48, 40):
        Image.fromarray(arr).save(dst, 'WEBP', quality=q, method=6)
        if os.path.getsize(dst) <= MAX_BYTES: return q
    return q

def cut_tiles(img, dst_tr, aid, outdir='site/overlays'):
    """Cut an overlay (rows x cols x bands, Web Mercator transform dst_tr) into 2 x 2 tiles on pixel rows/columns, in row
    order from the north-west; each tile's bounds [[south, west], [north, east]] from the transform. The app draws each tile
    at its bounds (tested with the fixture app/tests/fixtures/topo-tiles, made by app/tests/make_topo_fixture.py)."""
    h, w = img.shape[:2]
    tiles = []; inv = Transformer.from_crs('EPSG:3857', 'EPSG:4326', always_xy=True).transform
    for ty, (r0, r1) in enumerate(((0, h // 2), (h // 2, h))):
        for tx, (c0, c1) in enumerate(((0, w // 2), (w // 2, w))):
            tdst = f'{outdir}/{aid}-t{ty}{tx}.webp'; q = save_webp(np.ascontiguousarray(img[r0:r1, c0:c1]), tdst)
            assert os.path.getsize(tdst) <= MAX_BYTES, f'{tdst} over {MAX_BYTES}'
            x0, y0 = dst_tr * (c0, r1); x1, y1 = dst_tr * (c1, r0)
            (W_, S_), (E_, N_) = inv(x0, y0), inv(x1, y1)
            tiles.append({'file': tdst, 'bounds': [[round(S_, 6), round(W_, 6)], [round(N_, 6), round(E_, 6)]], 'size': [c1 - c0, r1 - r0],
                          'bytes': os.path.getsize(tdst), 'webp_quality': q})
    return tiles

def main(aid):
    assert all(BBOX[i] <= BOX_MIN[i] for i in (0, 1)) and all(BBOX[i] >= BOX_MIN[i] for i in (2, 3)), 'BBOX smaller than BOX_MIN'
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
    near = have.copy()                     # only pixels within 2 px of the mapped area (the seams), never the sheet collars
    for _ in range(2):
        n2 = near.copy(); n2[1:] |= near[:-1]; n2[:-1] |= near[1:]; n2[:, 1:] |= near[:, :-1]; n2[:, :-1] |= near[:, 1:]; near = n2
    for out, msk in outs:
        put = ~have & near & (out.max(0) > 0)
        rgb[:, put] = out[:, put]; have |= put
    # sides of the box the quads do not reach (a side counts as short where more than 1% of its edge pixels are empty)
    short = [side for side, edge in (('north', have[0]), ('south', have[-1]), ('west', have[:, 0]), ('east', have[:, -1])) if (~edge).mean() > 0.01]
    os.makedirs('site/overlays', exist_ok=True); os.makedirs('app/public/overlays', exist_ok=True)
    img = rgb.transpose(1, 2, 0)
    if (~have).any(): img = np.dstack([img, np.where(have, 255, 0).astype(np.uint8)])    # uncovered parts transparent
    year, scale = aid.split('-')[2], aid.split('-')[3]
    meta = {'id': aid, 'year': int(year), 'scale': int(scale), 'bounds': [[BBOX[1], BBOX[0]], [BBOX[3], BBOX[2]]],
            'source_crs': crs, 'res_m': RES, 'size': [w, h], 'quads': used, 'short_sides': short,
            'empty_fraction': round(float((~have).mean()), 4), 'uncovered': uncovered(have, dst_tr),
            'source': f'USGS Historical Topographic Map Collection, {", ".join(used)}'}
    dst = f'site/overlays/{aid}.webp'
    Image.fromarray(img).save(dst, 'WEBP', quality=62, method=6)
    if os.path.getsize(dst) <= MAX_BYTES:
        meta.update({'file': dst, 'bytes': os.path.getsize(dst), 'webp_quality': 62})
    else:   # 2 x 2 tiles, cut on pixel rows/columns; each tile's bounds from the Web Mercator transform
        os.remove(dst) if os.path.exists(dst) else None
        tiles = cut_tiles(img, dst_tr, aid)
        meta.update({'tiles': tiles, 'bytes': sum(t['bytes'] for t in tiles)})
    for f in [meta['file']] if 'file' in meta else [t['file'] for t in meta['tiles']]:
        with open(f, 'rb') as a, open('app/public/overlays/' + os.path.basename(f), 'wb') as o: o.write(a.read())
    json.dump(meta, open(f'gis/topo/{aid}.json', 'w'), indent=1)
    print(aid, BBOX, w, h, meta['bytes'], 'tiles' if 'tiles' in meta else 'one', 'quads', used, 'short', short, 'empty', meta['empty_fraction'])

if __name__ == '__main__':
    if sys.argv[1] == '--box': print('mapped', mapped_box(), 'fixed', BBOX)
    else: main(sys.argv[1])
