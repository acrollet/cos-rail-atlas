#!/usr/bin/env python3
"""Fit and warp Sanborn sheets. Writes gis/georef/<name>.json, a GeoTIFF in media/local/georef/ and a small WebP overlay in site/overlays/.

GOAL-5 C2 (2026-12-14): every sheet is fitted by least-squares similarity (rotation, one scale, shift) to TIGER 2024
intersections (street centrelines; the control pixel is the centre of the drawn street crossing, found from the corner
lot lines and the street widths printed on the sheet). Railroad crossings and bridge ends may serve (owner ruling
2026-12-13) and are marked lower accuracy. A sheet ships (overlay written) only if the residuals are <= 8 m RMS and
<= 15 m maximum and nothing holds it; otherwise only its JSON is written, with the numbers and the reason.
Run with sheet names to refit only those (a held sheet is then still recorded, never shipped)."""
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
RMS_MAX, MAX_MAX = 8.0, 15.0      # GOAL-5 C2 shipping thresholds (m)
WEBP_MAX = 200 * 1024             # GOAL-5 C2: each shipped overlay <= 200 KB
SHEETS = {
 # Control pixels for 063 and 099 as read earlier (063 on a 1282-px thumbnail, times F; 099 on full-size crops).
 'sanborn-1907-063': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0063.jpg', 'crop': None,
   'px_note': 'control pixels read on a 1282-px thumbnail (about 2-3 m)',
   'gcp': [((637,572),'S Tejon St','E Moreno Ave|W Moreno Ave'),((637,37),'S Tejon St','E Cimarron St|W Cimarron St'),((637,957),'S Tejon St','E Rio Grande St|W Rio Grande St'),((637,1470),'S Tejon St','E Las Animas St|W Las Animas St'),
           ((1210,572),'S Nevada Ave','E Moreno Ave'),((1210,957),'S Nevada Ave','E Rio Grande St'),((1210,37),'S Nevada Ave','E Cimarron St')],
   'features': {'car_sheds_1_4': ((467,393),'Car Shed No. 1-4, NW corner E Moreno and S Tejon'), 'shops': ((225,330),'Paint, woodworking, machine and blacksmith shops'), 'old_power_house': ((165,470),'Old Power Ho. (vacant)')}},
 # 061 refit 2026-12-14 (GOAL-5 C2): control read on full-size crops. S Sierra Madre is 100 ft wide on the sheet (printed
 # width) and only its west line is drawn (the east side is sheet 62), so its centre is the west lot line + 50 ft;
 # W Moreno and W Rio Grande are 100 ft (printed), Baltic St 30 ft (printed). Baltic St adds two points off the
 # Sierra Madre line, so the fit is no longer from one street.
 'sanborn-1907-061': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0061.jpg', 'crop': (0, 0, 590, 1500),
   'px_note': 'control pixels read on full-size crops (about 1-3 m); S Sierra Madre centre = west lot line + 50 ft (printed width 100 ft)',
   'gcp': [((2326/F,395/F),'S Sierra Madre St','W Moreno Ave'),((2326/F,2479/F),'S Sierra Madre St','W Rio Grande St'),((2326/F,4460/F),'S Sierra Madre St','W Las Animas St'),
           ((1130/F,393/F),'Baltic St','W Moreno Ave'),((1130/F,2526/F),'Baltic St','W Rio Grande St')],
   # the right-hand panel (W Fountain to W Mill, drawn elsewhere) reaches into the crop below y 4550: masked
   'mask': [(0,0),(2360,0),(2360,4550),(2150,4550),(2150,6000),(0,6000)],
   'features': {'power_house': ((347,795),'Colorado Springs Inter Urban Ry Co. Power House (fireproof; generator room)'), 'rail_tie_yard': ((350,1320),'CS&I rail and tie yard, south of W Las Animas')}},
 # Colorado City (1907 street names; renamed after the 1917 annexation: Washington Ave became W Cucharras St and the
 # numbered streets gained 20, Westside Pioneer 2012-01-05). Control pixels read on full-size crops (divided by F here).
 # gis/rails/build_colorado_city.py refits its own affine from these gcps for the D&RG line.
 'sanborn-1907-099': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0099.jpg', 'crop': None,
   'px_note': 'control pixels read on full-size crops',
   'gcp': [((4624/F,415/F),'W Colorado Ave','S 24th St'),((4633/F,2958/F),'W Colorado Ave','S 23rd St'),((4633/F,5493/F),'W Colorado Ave','S 22nd St'),
           ((3035/F,436/F),'W Cucharras St','S 24th St'),((3050/F,2961/F),'W Cucharras St','S 23rd St')],
   'features': {}},
 # Sheet 77: W Huerfano (today W Colorado Ave) viaduct, Conejos, the D&RG and Rock Island yards and passenger depot.
 # I-25 removed the grid; the only surviving control points lie on Huerfano/Colorado Ave, one of them the crossing of
 # the railroad under the viaduct (owner ruling 2026-12-13: railroad crossings may serve). Re-examined 2026-12-14
 # (GOAL-5 C2): W Cucharras is not drawn east of the yard on this sheet and Conejos is realigned, so no point off
 # that line exists; the rail-crossing rule adds nothing new. Recorded, not shipped.
 'sanborn-1907-077': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0077.jpg', 'crop': None,
   'px_note': 'control pixels read on full-size crops',
   'gcp': [((1633/F,3645/F),'Conejos St','W Colorado Ave'),
           ((4175/F,3645/F),(-104.829493,38.832636),'railroad crossing: centre of the 1907 track band under the Huerfano viaduct x TIGER 2024 rails 21/45 under W Colorado Ave (about 15 m; lower accuracy)'),
           ((4850/F,3645/F),'S Sierra Madre St','W Colorado Ave')],
   'scale_bar_m_per_px': 0.06607,   # 150 ft = 692 px on the sheet's scale bar
   'mask': [(4083,0),(5133,0),(5133,6000),(0,6000),(0,3145),(1080,3145),(2394,1353),(4083,1353)],
   'accuracy': 'lower: 3 collinear control points on Huerfano/Colorado Ave (owner ruling 2026-12-13)',
   'hold': 'all control on one line (W Huerfano/Colorado Ave), so the residuals say nothing across it; the independent check, the surviving 1887 D&RG depot (10 S Sierra Madre; 38.83407, -104.828945), lands 22 m from its drawn stone building (2026-12-13); fitted scale 7% off the printed scale bar',
   'features': {}},
 # Sheet 112 (Manitou), attempted 2026-12-14 (GOAL-5 C2). Manitou's streets are curved and mostly realigned since
 # 1907 (Ute Ave is Duclo Ave, Navajo Ave is partly Prospect Pl); Pawnee Ave lies on the sheet edge (centre = park
 # edge + 33 ft, printed width 66 ft). First attempt 9.3 m RMS / 12.8 m max (Pawnee points on water-pipe junctions);
 # the one fix (Pawnee centres from the printed width) gave the numbers recorded. The D&RG depot is drawn in the
 # framed inset at the top right, which is NOT in place: its Old Man's Trail meets Manitou Ave at TIGER
 # (-104.910331, 38.857543), about 390 m east of where the inset sits on the sheet.
 'sanborn-1907-112': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0112.jpg', 'crop': None,
   'px_note': 'control pixels read on full-size crops; Manitou Ave centre between the drawn lot lines (printed width 80 ft at Pawnee)',
   'gcp': [((1990/F,2850/F),'Otoe Pl','Manitou Ave'),((1745/F,4150/F),'Otoe Pl','Duclo Ave'),((4947/F,3072/F),'Pawnee Ave','Manitou Ave'),
           ((4947/F,4546/F),'Pawnee Ave','Duclo Ave'),((765/F,490/F),'Canon Ave','Washington Ave')],
   # GOAL-5 place fix (2026-12-14): the framed D&RG depot inset fitted on its own (two-point similarity; no residual
   # check is possible with two points). Pixels on the full-size scan; the depot placed from it (place:drg-manitou-depot).
   'inset_fit': {'method': 'two-point similarity of the framed inset alone', 'm_per_px': 0.048, 'rotation_deg_vs_inset_north_arrow': 7.0,
                 'control': [{'pixel': [3910, 2300], 'lonlat': [-104.910331, 38.857543], 'at': "Old Man's Trail (centre, by the frame) x Manitou Ave (centre between the drawn edges)"},
                             {'pixel': [4233, 111], 'lonlat': [-104.910301, 38.8585], 'at': "Old Man's Trail x the road on the inset's top edge (El Paso Blvd in TIGER 2024; the 1948 1:24,000 sheet draws the trail crossing the creek to it)"}],
                 'features': {'drg_depot': {'pixel': [4160, 2667], 'lonlat': [-104.910169, 38.857399], 'label': 'D.& R.G.R.R. Depot (centre of the drawn building)'},
                              'track_west_at_frame': {'pixel': [3870, 2800], 'lonlat': [-104.910319, 38.857326]},
                              'track_east_at_frame': {'pixel': [4330, 2800], 'lonlat': [-104.910066, 38.85735]}},
                 'accuracy': 'about 15 m: a one-point placement (Manitou Ave x Old Man\'s Trail, the sheet scale 0.0634 m/px and the inset north arrow) puts the depot 7.5 m away'},
   'features': {}},
 # GOAL-5 C5 (2026-12-14): earlier editions covering the Rapid Transit car house and power house at Tejon and Moreno.
 # Drawn with north to the left. Control: street-crossing centres from the drawn block lines on both sides of each
 # street, each street's centreline fitted through 5-8 readings along it (Moreno, Rio Grande; Tejon, Cascade,
 # Sahwatch); a street drawn on one side only (Sahwatch on 1890/1892 sheet 12, Sierra Madre on 1895 sheet 19) is
 # centred by its printed width (100 ft). Sahwatch St is the street between Cascade and Sierra Madre (in TIGER).
 # GIS-only: the app's Sanborn layer shows every overlay at once, not by date, so these are not shipped (GeoTIFF in
 # media/local/georef only; no WebP, no 'overlay' key, so scripts/build_app_data.py skips them).
 'sanborn-1890-012': {'img': 'media/public/sanborn/sanborn-colorado-springs-1890-0012.jpg', 'crop': None, 'gis_only': True,
   'px_note': 'control pixels from block-line ink profiles on the full-size scan (street centrelines fitted through several readings)',
   'gcp': [((2556.7/F,946.6/F),'S Tejon St','E Moreno Ave|W Moreno Ave'), ((2517.6/F,3383.8/F),'S Cascade Ave','E Moreno Ave|W Moreno Ave'), ((2478.3/F,5829.1/F),'Sahwatch St','E Moreno Ave|W Moreno Ave'), ((4256.2/F,969.6/F),'S Tejon St','E Rio Grande St|W Rio Grande St'), ((4337.7/F,3408.3/F),'S Cascade Ave','E Rio Grande St|W Rio Grande St'), ((4419.6/F,5857.0/F),'Sahwatch St','E Rio Grande St|W Rio Grande St')],
   'features': {}},
 'sanborn-1892-012': {'img': 'media/public/sanborn/sanborn-a0052.jpg', 'crop': None, 'gis_only': True,
   'px_note': 'control pixels from block-line ink profiles on the full-size scan (street centrelines fitted through several readings)',
   'gcp': [((2500.6/F,970.2/F),'S Tejon St','E Moreno Ave|W Moreno Ave'), ((2500.6/F,3391.0/F),'S Cascade Ave','E Moreno Ave|W Moreno Ave'), ((2500.6/F,5820.8/F),'Sahwatch St','E Moreno Ave|W Moreno Ave'), ((4168.4/F,970.8/F),'S Tejon St','E Rio Grande St|W Rio Grande St'), ((4285.3/F,3391.7/F),'S Cascade Ave','E Rio Grande St|W Rio Grande St'), ((4402.7/F,5823.2/F),'Sahwatch St','E Rio Grande St|W Rio Grande St')],
   'features': {}},
 'sanborn-1895-019': {'img': 'media/public/sanborn/sanborn-colorado-springs-1895-0019.jpg', 'crop': None, 'gis_only': True,
   'px_note': 'control pixels from block-line ink profiles on the full-size scan (street centrelines fitted through several readings)',
   'gcp': [((2493.8/F,1311.9/F),'S Cascade Ave','E Moreno Ave|W Moreno Ave'), ((2494.1/F,3721.4/F),'Sahwatch St','E Moreno Ave|W Moreno Ave'), ((2494.5/F,6056.5/F),'S Sierra Madre St','E Moreno Ave|W Moreno Ave'), ((4256.0/F,1312.9/F),'S Cascade Ave','E Rio Grande St|W Rio Grande St'), ((4353.7/F,3722.5/F),'Sahwatch St','E Rio Grande St|W Rio Grande St'), ((4448.2/F,6055.9/F),'S Sierra Madre St','E Rio Grande St|W Rio Grande St')],
   'features': {}},
}
# Sheets with too few surviving control points to fit at all (GOAL-5 C2, 2026-12-14): recorded in their JSON only.
NOFIT = {
 'sanborn-1907-057': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0057.jpg', 'n': 1,
   'reason': 'one surviving intersection in the Union Depot panel (N El Paso x E Kiowa); N El Paso is cut by the panel boundary and realigned at Pikes Peak Ave in TIGER, the A.T.&S.F. tracks are gone from TIGER 2024 (no railroad crossing to use), and Shook\'s Run is not in TIGER (no bridge ends). The earlier one-point placement (scale from sheet 63) stands for the depot only.'},
 'sanborn-1907-078': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0078.jpg', 'n': 0,
   'reason': 'no surviving control: the Conejos/Vermijo/Costilla/Cucharras grid west of the yards is under I-25 and the realigned Conejos St, S Sierra Madre has no cross street drawn on this sheet (its east side is sheets 49 and 54), and no 1907 track crosses a street that is still in TIGER.'},
 'sanborn-1907-107': {'img': 'media/public/sanborn/sanborn-colorado-springs-1907-0107.jpg', 'n': 1,
   'reason': 'one intersection (Ruxton Ave x High St, now Hydro St); Ruxton Ave is curved and the cog depot panel is drawn not to scale ("not in scale 615 ft"); the M&PP track in TIGER is a line, not a point, and crosses no street on the sheet.'},
}
ONLY = sys.argv[1:]
lat0 = 38.8255; kx = 111320 * math.cos(math.radians(lat0)); ky = 110950
for name, S in NOFIT.items():
    if ONLY and name not in ONLY: continue
    p = f'gis/georef/{name}.json'; meta = json.load(open(p)) if os.path.exists(p) else {'sheet': name, 'image': S['img']}
    meta['c2_fit'] = {'n_control': S['n'], 'rms_m': None, 'max_m': None, 'shipped': False, 'reason': S['reason'], 'checked': '2026-12-14'}
    meta.pop('overlay', None); json.dump(meta, open(p, 'w'), indent=1); print(name, 'not fitted:', S['reason'][:80])
for name, S in SHEETS.items():
    if ONLY and name not in ONLY: continue
    pts = [(px*F, py*F, tuple(a), b) if isinstance(a, (tuple, list)) else (px*F, py*F, X(a, b), a + ' x ' + b) for (px, py), a, b in S['gcp']]
    pts = [p for p in pts if p[2]]
    P = np.array([[p[0], p[1]] for p in pts]); W = np.array([[p[2][0]*kx, p[2][1]*ky] for p in pts])
    if S.get('fit') == 'affine' and len(pts) >= 4:
        A = np.linalg.lstsq(np.c_[P, np.ones(len(P))], W, rcond=None)[0]; method = 'affine'
    else:  # least-squares similarity (rotation, one scale, shift), y flipped
        zp = np.array([complex(x, -y) for x, y in P]); zw = np.array([complex(u, v) for u, v in W])
        k = np.sum((zw - zw.mean()) * np.conj(zp - zp.mean())) / np.sum(abs(zp - zp.mean()) ** 2); t = zw.mean() - k * zp.mean()
        A = np.array([[k.real, k.imag], [k.imag, -k.real], [t.real, t.imag]]); method = 'similarity (least squares)'
    err = np.sqrt((((np.c_[P, np.ones(len(P))]) @ A - W) ** 2).sum(axis=1)); mpp = math.hypot(A[0,0], A[0,1])
    rms = float(np.sqrt((err**2).mean())); mx = float(err.max())
    ll = lambda px, py: [round(float((np.array([px*F, py*F, 1]) @ A)[1] / ky), 6), round(float((np.array([px*F, py*F, 1]) @ A)[0] / kx), 6)]
    reasons = []
    if len(pts) < 3: reasons.append(f'only {len(pts)} control points')
    if rms > RMS_MAX: reasons.append(f'RMS {rms:.1f} m > {RMS_MAX:g} m')
    if mx > MAX_MAX: reasons.append(f'max {mx:.1f} m > {MAX_MAX:g} m')
    if S.get('hold'): reasons.append('held: ' + S['hold'])
    ship = not reasons
    meta = {'sheet': name, 'image': S['img'], 'method': method + '; ' + S.get('px_note', ''), 'm_per_px': mpp, 'rms_m': rms, 'max_m': mx,
            'rotation_deg': round(math.degrees(math.atan2(A[0,1], A[0,0])), 2),
            'gcps': [{'pixel': [p[0], p[1]], 'lonlat': [round(p[2][0], 6), round(p[2][1], 6)], 'at': p[3], 'residual_m': round(float(e), 2)} for p, e in zip(pts, err)],
            'features': {k: {'latlon': ll(*v[0]), 'label': v[1]} for k, v in S['features'].items()},
            'c2_fit': {'n_control': len(pts), 'rms_m': round(rms, 2), 'max_m': round(mx, 2), 'thresholds_m': {'rms': RMS_MAX, 'max': MAX_MAX},
                       'shipped': ship, 'reason': 'passes' if ship else '; '.join(reasons), 'checked': '2026-12-14'}}
    for key in ('accuracy', 'scale_bar_m_per_px', 'inset_fit'):
        if S.get(key): meta[key] = S[key]
    if not ship:
        json.dump(meta, open(f'gis/georef/{name}.json', 'w'), indent=1)
        print(name, 'NOT SHIPPED', method, 'gcps', len(pts), 'rms', round(rms, 1), 'max', round(mx, 1), '|', meta['c2_fit']['reason'][:90]); continue
    im = Image.open(S['img']).convert('RGB')
    c = [0, 0]
    if S['crop']: c = [int(v*F) for v in S['crop']]; im = im.crop((c[0], c[1], min(c[2], im.width), min(c[3], im.height)))
    arr = np.asarray(im).transpose(2, 0, 1); h, w = arr.shape[1:]
    # pixel -> world uses full-sheet pixels; the cropped image starts at (c[0], c[1])
    world = lambda x, y: (np.array([x + c[0], y + c[1], 1]) @ A)
    corners = [(0, 0), (w, 0), (w, h), (0, h), (w/2, h/2)]
    gcps = [G(row=y, col=x, x=float(world(x, y)[0] / kx), y=float(world(x, y)[1] / ky)) for x, y in corners]
    src_t = from_gcps(gcps); crs = CRS.from_epsg(4326)
    os.makedirs('media/local/georef', exist_ok=True); os.makedirs('site/overlays', exist_ok=True)
    lons = [g.x for g in gcps]; lats = [g.y for g in gcps]
    dst_t, dw, dh = calculate_default_transform(crs, crs, w, h, left=min(lons), bottom=min(lats), right=max(lons), top=max(lats))
    out = np.zeros((3, dh, dw), dtype='uint8')
    reproject(arr, out, src_transform=src_t, src_crs=crs, dst_transform=dst_t, dst_crs=crs, resampling=Resampling.bilinear)
    with rasterio.open(f'media/local/georef/{name}.tif', 'w', driver='GTiff', width=dw, height=dh, count=3, dtype='uint8', crs=crs, transform=dst_t, compress='jpeg', tiled=True, photometric='ycbcr') as d: d.write(out)
    if S.get('gis_only'):   # GOAL-5 C5: fitted and warped, kept out of the app (see the SHEETS comment)
        meta['c2_fit']['shipped'] = False; meta['c2_fit']['reason'] = 'passes; GIS-only (the app Sanborn layer cannot pick sheets by date)'
        meta['gis_only'] = {'geotiff': f'media/local/georef/{name}.tif', 'reason': 'earlier edition; the app shows all Sanborn overlays at once, not by date'}
        json.dump(meta, open(f'gis/georef/{name}.json', 'w'), indent=1)
        print(name, 'GIS-ONLY', method, 'gcps', len(pts), 'm/px', round(mpp, 4), 'rms', round(rms, 1), 'max', round(mx, 1)); continue
    west, north = dst_t.c, dst_t.f; east = west + dst_t.a * dw; south = north + dst_t.e * dh
    # the area outside the sheet is transparent (WebP with alpha), not black
    alpha = np.zeros((1, dh, dw), dtype='uint8')
    src_a = np.full((1, h, w), 255, dtype='uint8')
    if S.get('mask'):  # only the sheet's main area (insets drawn elsewhere are left transparent)
        from PIL import ImageDraw as _D
        mk = Image.new('L', (w, h), 0); _D.Draw(mk).polygon([(x - c[0], y - c[1]) for x, y in S['mask']], fill=255)
        src_a = np.asarray(mk)[None, :, :].copy()
    reproject(src_a, alpha, src_transform=src_t, src_crs=crs, dst_transform=dst_t, dst_crs=crs, resampling=Resampling.nearest)
    ov = Image.fromarray(np.concatenate([out, alpha]).transpose(1, 2, 0), 'RGBA'); ov.thumbnail((1400, 1400))
    q = 78
    while True:
        ov.save(f'site/overlays/{name}.webp', quality=q)
        if os.path.getsize(f'site/overlays/{name}.webp') <= WEBP_MAX or q <= 40: break
        q -= 6
    if os.path.exists(f'site/overlays/{name}.jpg'): os.replace(f'site/overlays/{name}.jpg', f'media/local/georef/{name}-overlay-old.jpg')
    # coverage outline: the shipped part of the sheet (mask, or crop, or whole sheet) as [lat, lon] pairs
    ring = S.get('mask') or [(c[0], c[1]), (c[0] + w, c[1]), (c[0] + w, c[1] + h), (c[0], c[1] + h)]
    outline = [[round(float((np.array([x, y, 1]) @ A)[1] / ky), 6), round(float((np.array([x, y, 1]) @ A)[0] / kx), 6)] for x, y in ring]
    meta['overlay'] = {'file': f'site/overlays/{name}.webp', 'bounds': [[round(south, 6), round(west, 6)], [round(north, 6), round(east, 6)]],
                       'outline': outline, 'webp_quality': q, 'bytes': os.path.getsize(f'site/overlays/{name}.webp')}
    json.dump(meta, open(f'gis/georef/{name}.json', 'w'), indent=1)
    print(name, 'SHIPPED', method, 'gcps', len(pts), 'm/px', round(mpp, 4), 'rms', round(rms, 1), 'max', round(mx, 1), 'webp', meta['overlay']['bytes'], 'q', q)
