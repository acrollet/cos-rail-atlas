#!/usr/bin/env python3
"""Fit and warp Sanborn sheets. Writes gis/georef/<name>.json, a GeoTIFF in media/local/georef/ and a small JPEG overlay in site/overlays/."""
import json, math, os, sys
import numpy as np, rasterio
from rasterio.control import GroundControlPoint as G
from rasterio.transform import from_gcps
from rasterio.warp import reproject, calculate_default_transform, Resampling
from rasterio.crs import CRS
from shapely.geometry import shape
from shapely.ops import unary_union
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
R = json.load(open('gis/base/tiger2024-roads-cos.geojson'))['features']
def st(n): return unary_union([shape(f['geometry']) for f in R if f['properties']['name'] in n.split('|')])
def X(a, b):
    x = st(a).intersection(st(b)); return None if x.is_empty else (x.centroid.x, x.centroid.y)
F = 4.0
SHEETS = {
 'sanborn-1907-063': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0063.jpg', 'crop': None,
   'gcp': [((637,572),'S Tejon St','E Moreno Ave|W Moreno Ave'),((637,37),'S Tejon St','E Cimarron St|W Cimarron St'),((637,957),'S Tejon St','E Rio Grande St|W Rio Grande St'),((637,1470),'S Tejon St','E Las Animas St|W Las Animas St'),
           ((1210,572),'S Nevada Ave','E Moreno Ave'),((1210,957),'S Nevada Ave','E Rio Grande St'),((1210,37),'S Nevada Ave','E Cimarron St')],
   'features': {'car_sheds_1_4': ((467,393),'Car Shed No. 1-4, NW corner E Moreno and S Tejon'), 'shops': ((225,330),'Paint, woodworking, machine and blacksmith shops'), 'old_power_house': ((165,470),'Old Power Ho. (vacant)')}},
 'sanborn-1907-061': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0061.jpg', 'crop': (0, 0, 590, 1500),
   'gcp': [((560,95),'S Sierra Madre St','W Moreno Ave'),((560,625),'S Sierra Madre St','W Rio Grande St'),((560,1115),'S Sierra Madre St','W Las Animas St')],
   'features': {'power_house': ((347,795),'Colorado Springs Inter Urban Ry Co. Power House (fireproof; generator room)'), 'rail_tie_yard': ((350,1320),'CS&I rail and tie yard, south of W Las Animas')}},
 # Colorado City (1907 street names; renamed after the 1917 annexation: Washington Ave became W Cucharras St and the
 # numbered streets gained 20, Westside Pioneer 2012-01-05). Control pixels read on full-size crops (divided by F here).
 'sanborn-1907-099': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0099.jpg', 'crop': None,
   'gcp': [((4624/F,415/F),'W Colorado Ave','S 24th St'),((4633/F,2958/F),'W Colorado Ave','S 23rd St'),((4633/F,5493/F),'W Colorado Ave','S 22nd St'),
           ((3035/F,436/F),'W Cucharras St','S 24th St'),((3050/F,2961/F),'W Cucharras St','S 23rd St')],
   'features': {}},
}
ONLY = sys.argv[1:]
lat0 = 38.8255; kx = 111320 * math.cos(math.radians(lat0)); ky = 110950
for name, S in SHEETS.items():
    if ONLY and name not in ONLY: continue
    pts = [(px*F, py*F, X(a, b), a + ' x ' + b) for (px, py), a, b in S['gcp']]
    pts = [p for p in pts if p[2]]
    P = np.array([[p[0], p[1]] for p in pts]); W = np.array([[p[2][0]*kx, p[2][1]*ky] for p in pts])
    if len(pts) >= 4 and np.linalg.matrix_rank(np.c_[P, np.ones(len(P))]) == 3:
        A = np.linalg.lstsq(np.c_[P, np.ones(len(P))], W, rcond=None)[0]; method = 'affine'
    else:  # similarity from collinear points: scale and rotation from first and last, y flipped
        (x1, y1), (x2, y2) = P[0], P[-1]; (u1, v1), (u2, v2) = W[0], W[-1]
        zp = complex(x2-x1, -(y2-y1)); zw = complex(u2-u1, v2-v1); k = zw / zp
        a, b = k.real, k.imag  # world = k * (x - i y) + t
        A = np.array([[a, b], [b, -a], [0, 0]]); t = W[0] - np.array([x1, y1]) @ A[:2]; A[2] = t; method = 'similarity (collinear control points)'
    err = np.sqrt((((np.c_[P, np.ones(len(P))]) @ A - W) ** 2).sum(axis=1)); mpp = math.hypot(A[0,0], A[0,1])
    ll = lambda px, py: [round(float((np.array([px*F, py*F, 1]) @ A)[1] / ky), 6), round(float((np.array([px*F, py*F, 1]) @ A)[0] / kx), 6)]
    meta = {'sheet': name, 'image': S['img'], 'method': method + '; control pixels read from a 1282-px thumbnail (about 2-3 m)', 'm_per_px': mpp, 'rms_m': float(np.sqrt((err**2).mean())), 'max_m': float(err.max()),
            'gcps': [{'pixel': [p[0], p[1]], 'lonlat': [round(p[2][0], 6), round(p[2][1], 6)], 'at': p[3]} for p in pts],
            'features': {k: {'latlon': ll(*v[0]), 'label': v[1]} for k, v in S['features'].items()}}
    im = Image.open(S['img']).convert('RGB')
    if S['crop']: c = [int(v*F) for v in S['crop']]; im = im.crop((c[0], c[1], min(c[2], im.width), min(c[3], im.height)))
    arr = np.asarray(im).transpose(2, 0, 1); h, w = arr.shape[1:]
    corners = [(0, 0), (w, 0), (w, h), (0, h), (w/2, h/2)]
    gcps = [G(row=y, col=x, x=float((np.array([x, y, 1]) @ A)[0] / kx), y=float((np.array([x, y, 1]) @ A)[1] / ky)) for x, y in corners]
    src_t = from_gcps(gcps); crs = CRS.from_epsg(4326)
    os.makedirs('media/local/georef', exist_ok=True); os.makedirs('site/overlays', exist_ok=True)
    lons = [g.x for g in gcps]; lats = [g.y for g in gcps]
    dst_t, dw, dh = calculate_default_transform(crs, crs, w, h, left=min(lons), bottom=min(lats), right=max(lons), top=max(lats))
    out = np.zeros((3, dh, dw), dtype='uint8')
    reproject(arr, out, src_transform=src_t, src_crs=crs, dst_transform=dst_t, dst_crs=crs, resampling=Resampling.bilinear)
    with rasterio.open(f'media/local/georef/{name}.tif', 'w', driver='GTiff', width=dw, height=dh, count=3, dtype='uint8', crs=crs, transform=dst_t, compress='jpeg', tiled=True, photometric='ycbcr') as d: d.write(out)
    west, north = dst_t.c, dst_t.f; east = west + dst_t.a * dw; south = north + dst_t.e * dh
    # the area outside the sheet is transparent (WebP with alpha), not black
    alpha = np.zeros((1, dh, dw), dtype='uint8')
    reproject(np.full((1, h, w), 255, dtype='uint8'), alpha, src_transform=src_t, src_crs=crs, dst_transform=dst_t, dst_crs=crs, resampling=Resampling.nearest)
    ov = Image.fromarray(np.concatenate([out, alpha]).transpose(1, 2, 0), 'RGBA'); ov.thumbnail((1400, 1400))
    ov.save(f'site/overlays/{name}.webp', quality=78)
    if os.path.exists(f'site/overlays/{name}.jpg'): os.replace(f'site/overlays/{name}.jpg', f'media/local/georef/{name}-overlay-old.jpg')
    meta['overlay'] = {'file': f'site/overlays/{name}.webp', 'bounds': [[round(south, 6), round(west, 6)], [round(north, 6), round(east, 6)]]}
    json.dump(meta, open(f'gis/georef/{name}.json', 'w'), indent=1)
    print(name, method, 'gcps', len(pts), 'm/px', round(mpp, 4), 'rms', round(meta['rms_m'], 1), meta['features'])
