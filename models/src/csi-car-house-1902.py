#!/usr/bin/env python3
"""CS&I new car house (Car Shed No. 1), 1902-03: generated from csi-car-house-1902.json (GOAL-4 F1). See common.py.
Model x runs west from the Tejon St front, y south from the north wall, z up from rail level."""
import numpy as np
from shapely.geometry import Polygon, box as sbox
from common import Model, box2, cyl, wall, panel, prism_x, prism_y, extrude, FT, IN

M = Model('csi-car-house-1902'); v, raw = M.v, M.raw
L, W, bay, nb = v('length'), v('width'), v('bay'), raw('bays')
truss, parapet, t = v('truss_depth'), v('front_parapet'), v('wall_thickness')
ch = [h * FT for h in raw('clear_heights')]           # from the rear wall (x = L) to the front (x = 0)
rot = v('roof_over_truss'); spar = v('side_parapet'); fstep = v('front_step'); cop = v('coping')
cp = v('corner_pier'); ycol = W - v('column_row_from_south')
lint, corb_d, corb_below = [x * FT for x in raw('front_details')]
hf = ch[-1] + truss + parapet                          # front wall top: 17 + 4 + 7 ft

def clear_at(x):
    """Clear height at distance x from the front, interpolated between column lines (rear = index 0)."""
    xs = [L - i * bay for i in range(len(ch) - 1)] + [0.0]
    return float(np.interp(x, xs[::-1], ch[::-1]))
roof_at = lambda x: clear_at(x) + truss + rot
xs = [min(i * bay, L) for i in range(nb + 1)]

# ---- floor with the pit area cut out; pits 4 ft 6 in deep under the three south tracks
p0, p1, pd = raw('pits')[0] * FT, raw('pits')[1] * FT, raw('pits')[2] * FT
tc = [y * FT for y in raw('track_centres')]
pit_y0, pit_y1 = ycol + 1.0, W - t
floor = sbox(0, t, L - t, W - t).difference(sbox(p0, pit_y0, p1, pit_y1))
fm = extrude(floor, 0.15); fm.apply_translation([0, 0, -0.15])
M.add('concrete and plank floor', fm, 'floor', ['length', 'width', 'pits'])
M.add('open pits, 4 ft 6 in deep, under the three south tracks', [box2(p0, p1, pit_y0, pit_y1, -pd - 0.15, -pd)] +
      [box2(p0, p1, y0, y0 + 0.2, -pd, 0) for y0 in (pit_y0, pit_y1 - 0.2)] + [box2(x, x + 0.2, pit_y0, pit_y1, -pd, 0) for x in (p0, p1 - 0.2)],
      'concrete', ['pits', 'track_centres'])
rails, posts = [], []
g = v('gauge')
for k, y in enumerate(tc):
    for s in (-1, 1):
        rails.append(box2(0.0, L - t, y + s * g / 2 - 0.035, y + s * g / 2 + 0.035, 0.0, 0.12))
    if k >= 3:   # stringers on posts across the pits
        for s in (-1, 1):
            rails.append(box2(p0, p1, y + s * g / 2 - 0.12, y + s * g / 2 + 0.12, -0.3, 0.0))
        for x in np.arange(p0 + 1.0, p1, 12.75 * FT):
            for s in (-1, 1): posts.append(box2(x - 0.13, x + 0.13, y + s * g / 2 - 0.13, y + s * g / 2 + 0.13, -pd, -0.3))
M.add('six tracks (rails), with stringers over the pits', rails, 'rail', ['track_centres', 'gauge', 'pits'])
M.add('pit posts, 10 x 10 in', posts, 'tie', ['pits'], detail=True)

# ---- long walls: north (outer, pilastered) and south (party wall to Car Shed No. 2)
def side_outline():
    pts = [(0, 0), (L, 0)] + [(x, roof_at(x) + spar) for x in reversed(xs) if x > fstep] + [(fstep, roof_at(fstep) + spar), (fstep, hf), (0, hf)]
    return pts
for y0, nm in ((0.0, 'north'), (W - t, 'south')):
    M.add(f'{nm} wall, brick, top following the roof, stepped up at the front', wall([0, y0, 0], [1, 0, 0], [0, 1, 0], L, side_outline(), [], t),
          'brick', ['length', 'wall_thickness', 'clear_heights', 'truss_depth', 'side_parapet', 'front_step', 'front_parapet'])
pw, pdp = [x * IN for x in raw('pilaster_size')]
M.add('north-wall pilasters at each column line', [box2(x - pw / 2, x + pw / 2, -pdp, 0, 0, roof_at(x) + spar - 0.1) for x in xs[1:-1]],
      'brick', ['pilaster_size', 'bay'])
cops = []
for i in range(len(xs) - 1):
    a, b = xs[i], xs[i + 1]
    if b <= fstep: continue
    a = max(a, fstep); h = roof_at((a + b) / 2) + spar
    for y0 in (0, W - t): cops.append(box2(a, b, y0 - 0.05, y0 + t + 0.05, h, h + cop))
for y0 in (0, W - t): cops.append(box2(0, fstep, y0 - 0.05, y0 + t + 0.05, hf, hf + cop))
M.add('flag coping on the side walls', cops, 'stone', ['coping', 'side_parapet', 'front_step'])

# ---- rear wall with three openings (positions from the plan; form assumed)
hr = roof_at(L) + spar
rear_open = [Polygon([(y - 4 * FT, 0), (y + 4 * FT, 0), (y + 4 * FT, 10 * FT), (y - 4 * FT, 10 * FT)]) for y in tc[3:]]
M.add('rear wall, brick', wall([L - t, 0, 0], [0, 1, 0], [1, 0, 0], W, [(0, 0), (W, 0), (W, hr), (0, hr)], rear_open, t),
      'brick', ['width', 'wall_thickness', 'clear_heights', 'side_parapet'])
M.add('assumed: rear-wall openings (three, in line with the pit tracks)', [box2(L - t * 0.6, L - t * 0.4, y - 4 * FT, y + 4 * FT, 0, 10 * FT) for y in tc[3:]],
      'door', ['track_centres'], assumed='rear-wall openings')
M.add('rear coping', box2(L - t - 0.05, L + 0.05, 0, W, hr, hr + cop), 'stone', ['coping'])

# ---- front: corner piers, centre column, lintel band, brick front to the parapet, corbel table, coping
dh = v('door_height')
front_bits = [box2(0, t, 0, cp, 0, hf), box2(0, t, W - cp, W, 0, hf)]
front_bits.append(wall([0, 0, 0], [0, 1, 0], [1, 0, 0], W, [(0, dh + lint), (W, dh + lint), (W, hf), (0, hf)], [], t))
M.add('front wall above the doors and corner piers (2 ft 3 in)', front_bits, 'brick', ['corner_pier', 'front_parapet', 'truss_depth', 'clear_height_front', 'width'])
M.add('front lintel band over the door openings', box2(-0.08, t, cp, W - cp, dh, dh + lint), 'steel', ['front_details', 'door_height'])
zc = hf - corb_below
dent = [box2(-0.18, 0, y, y + 0.18, zc - 0.25, zc) for y in np.arange(cp + 0.2, W - cp - 0.2, 0.42)]
M.add('front corbel table: band', box2(-0.12, 0, 0, W, zc, zc + corb_d), 'brick_trim', ['front_details'])
M.add('front corbel table: dentils', dent, 'brick_trim', ['front_details'], detail=True)
M.add('front flag coping', box2(-0.1, t + 0.05, 0, W, hf, hf + cop), 'stone', ['coping', 'front_parapet'])
mids = [(tc[0] + tc[1]) / 2, (tc[1] + tc[2]) / 2, ycol, (tc[3] + tc[4]) / 2, (tc[4] + tc[5]) / 2]
M.add('assumed: door posts midway between tracks', [box2(0.05, 0.35, y - 0.13, y + 0.13, 0, dh) for y in mids if abs(y - ycol) > 0.5],
      'steel', ['track_centres'], assumed='door layout')
edges = [cp] + mids + [W - cp]
curt = [box2(0.15, 0.22, a + 0.13, b - 0.13, dh * 0.42, dh) for a, b in zip(edges[:-1], edges[1:])]
M.add('assumed: rolling doors, part-lowered as in the 1903 photo', curt, 'door', ['rolling_doors', 'door_height'], assumed='door layout')

# ---- centre row of columns, lengthwise lattice girder, roof, skylights
cs = v('column_size')
M.add('centre row of steel columns', [box2(x - cs / 2, x + cs / 2, ycol - cs / 2, ycol + cs / 2, 0, clear_at(x)) for x in [t] + xs[1:-1]],
      'steel', ['column_row_from_south', 'column_size', 'bay', 'clear_heights'])
xg = [t] + xs[1:-1] + [L - t]
gird = [(x, clear_at(x)) for x in xg] + [(x, clear_at(x) + truss) for x in reversed(xg)]
M.add('lengthwise lattice girder over the columns (outline)', prism_y(gird, ycol - 0.12, ycol + 0.12), 'steel', ['truss_depth', 'clear_heights'], detail=True)
rp = [(x, roof_at(x)) for x in xg] + [(x, roof_at(x) + 0.2) for x in reversed(xg)]
M.add('roof: pitch and gravel, rising to the middle', prism_y(rp, t, W - t), 'roof', ['clear_heights', 'truss_depth', 'roof_over_truss'])
sw, sr, curb = [x * FT for x in raw('skylight_section')]
sl = v('skylight_length'); sy0 = max(t, (W - sl) / 2); sy1 = min(W - t, sy0 + sl)
nv, vd = raw('skylight_vents'); vd *= IN
curbs, glass, ends, vents = [], [], [], []
for xc in [x * FT for x in raw('skylight_positions')]:
    z0 = roof_at(xc) + 0.2
    curbs.append(box2(xc - sw / 2, xc + sw / 2, sy0, sy1, z0, z0 + curb))
    gab = [(xc - sw / 2 - 0.1, z0 + curb), (xc + sw / 2 + 0.1, z0 + curb), (xc, z0 + sr)]
    glass.append(prism_y(gab, sy0 + 0.1, sy1 - 0.1))
    ends += [prism_y(gab, sy0, sy0 + 0.1), prism_y(gab, sy1 - 0.1, sy1)]
    for k in range(nv):
        yv = sy0 + sl * (k + 1) / (nv + 1)
        vents.append(cyl(vd / 2, 1.2, [xc, yv, z0 + sr + 0.5]))
        vents.append(cyl(vd * 0.9, 0.12, [xc, yv, z0 + sr + 1.15]))
M.add('skylight curbs (iron)', curbs, 'iron_sheet', ['skylight_positions', 'skylight_section', 'skylight_length'])
M.add('skylights: ribbed glass in galvanized-iron frames', glass, 'glass', ['skylight_positions', 'skylight_section', 'skylight_length'])
M.add('skylight gable ends', ends, 'iron_sheet', ['skylight_section'])
M.add('skylight vents, two 12 in to each', vents, 'iron_sheet', ['skylight_vents', 'skylight_section'], detail=True)

# ---- ground and Tejon St; track leads in grey
sw_ = v('street_width')
gm = extrude(sbox(-sw_, -25 * FT, L + 25 * FT, W + 25 * FT).difference(sbox(0, 0, L, W)), 0.05); gm.apply_translation([0, 0, -0.06])
M.add('ground and S. Tejon St (100 ft)', gm, 'street', ['street_width'], context=True)
lad = v('ladder_track'); R = 30 * FT; xl = -R
lead = []
for y in tc:
    a = np.linspace(0, np.pi / 2, 9)
    for s in (-1, 1):
        r = R + s * g / 2
        pts = [(-r * np.sin(q), y + R - r * np.cos(q)) for q in a]   # centre at (0, y + R): from the door eastward, curving south
        for (x0_, y0_), (x1_, y1_) in zip(pts[:-1], pts[1:]):
            d = np.hypot(x1_ - x0_, y1_ - y0_); m = box2(0, d, -0.035, 0.035, 0, 0.12)
            m.apply_transform(np.array([[np.cos(np.arctan2(y1_ - y0_, x1_ - x0_)), -np.sin(np.arctan2(y1_ - y0_, x1_ - x0_)), 0, x0_],
                                        [np.sin(np.arctan2(y1_ - y0_, x1_ - x0_)), np.cos(np.arctan2(y1_ - y0_, x1_ - x0_)), 0, y0_], [0, 0, 1, 0], [0, 0, 0, 1]]))
            lead.append(m)
for xc in (xl - R + R, xl - lad, xl - lad - 11 * FT):
    for s in (-1, 1):
        lead.append(box2(xc + s * g / 2 - 0.035, xc + s * g / 2 + 0.035, -25 * FT, W + 25 * FT, 0, 0.12))
M.add('assumed: track leads, ladder track and Tejon St main line', lead, 'rail', ['ladder_track', 'track_centres'], assumed='track leads', context=True)
M.export()
