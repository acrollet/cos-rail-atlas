#!/usr/bin/env python3
"""CS&I power house, 1902: generated from csi-power-house-1902.json (GOAL-4 F1). See common.py.
Model x runs south from the north (W. Rio Grande St) wall, y east from the west (boiler-room) wall, z up from the
engine-room floor. Every part names the parameters it rests on or the "assumed" entry it is drawn under."""
import numpy as np
from shapely.geometry import Polygon, box as sbox
from common import Model, box2, cyl, revolve, wall, panel, opening_poly, prism_x, FT, IN

M = Model('csi-power-house-1902'); v, raw = M.v, M.raw
L, W, rw = v('length'), v('width'), v('room_width')
t, tf = v('wall_thickness'), v('fire_wall_thickness')
h_truss = v('wall_to_truss'); h_top = h_truss + v('truss_and_parapet')
gird, low, rise = v('girder_depth'), v('boiler_floor_below'), v('roof_rise')
nb = raw('bays'); bay = L / nb
sill, head, ww, arise = v('window_sill'), v('window_head'), v('window_width'), v('window_arch_rise')
band_h, band_p = raw('cornice_band')[0] * FT, raw('cornice_band')[1] * IN
WALL = ['length', 'width', 'wall_thickness', 'wall_to_truss', 'truss_and_parapet']

def windows(n_bays):
    return [opening_poly((i + 0.5) * bay - ww / 2, ww, sill, head, arise) for i in range(n_bays)]

def glazing(origin, u_dir, w_dir, polys, depth_in, lights):
    """Glass set back in each opening, with a sash frame, meeting rail and muntins (the bars are level-of-detail)."""
    glass, frames, bars = [], [], []
    nx, ny = lights
    for o in polys:
        u0, v0, u1, v1 = o.bounds
        glass.append(panel(origin, u_dir, w_dir, o, 0.03))
        ring = o.difference(o.buffer(-0.09))
        frames.append(panel(origin, u_dir, w_dir, ring, 0.07))
        mid = v0 + (v1 - v0 - arise) / 2
        frames.append(panel(origin, u_dir, w_dir, sbox(u0, mid - 0.05, u1, mid + 0.05), 0.07))
        for k in range(1, nx):
            uu = u0 + k * (u1 - u0) / nx
            bars.append(panel(origin, u_dir, w_dir, sbox(uu - 0.025, v0, uu + 0.025, v1 - arise), 0.05))
        for half in (0, 1):
            a = v0 + half * (mid - v0); b = mid if half == 0 else v1 - arise
            for k in range(1, ny):
                vv = a + k * (b - a) / ny
                bars.append(panel(origin, u_dir, w_dir, sbox(u0, vv - 0.025, u1, vv + 0.025), 0.05))
    return glass, frames, bars

# ---- floors
M.add('engine-room floor', box2(0, L, rw, W, -0.15, 0), 'floor', ['length', 'room_width'])
M.add('boiler-room floor', box2(0, L, 0, rw, -low - 0.15, -low), 'floor', ['length', 'room_width', 'boiler_floor_below'])

# ---- long walls with real window openings
east_open = windows(nb)
door = Polygon([(9.5 * bay - 2.5 * FT, 0), (9.5 * bay + 2.5 * FT, 0), (9.5 * bay + 2.5 * FT, 9 * FT), (9.5 * bay - 2.5 * FT, 9 * FT)])
east_open[9] = east_open[9].difference(sbox(-1e3, -1e3, 1e3, 9.6 * FT))      # bay 10: shorter window over the door
east_open.append(door)
M.add('east wall, engine room, with 13 arched windows',
      wall([0, W - t, 0], [1, 0, 0], [0, 1, 0], L, [(0, 0), (L, 0), (L, h_top), (0, h_top)], east_open, t),
      'brick', WALL + ['bays', 'window_sill', 'window_head', 'window_width', 'window_arch_rise'])
M.add('assumed: door in bay 10, east wall', box2(9.5 * bay - 2.5 * FT, 9.5 * bay + 2.5 * FT, W - t * 0.55, W - t * 0.45, 0, 9 * FT), 'door', assumed='door')
west_open = windows(nb)
M.add('west wall, boiler room (from the boiler-room floor)',
      wall([0, 0, -low], [1, 0, 0], [0, 1, 0], L, [(0, 0), (L, 0), (L, h_top + low), (0, h_top + low)], [], t),
      'brick', WALL + ['boiler_floor_below'])
M.add('assumed: west-wall windows (13, repeating the east side)',
      [panel([0, -0.035, 0], [1, 0, 0], [0, 1, 0], o, 0.03) for o in west_open], 'glass', assumed='west-wall windows')
g, f, b = glazing([0, W - t * 0.5, 0], [1, 0, 0], [0, 1, 0], windows(nb)[:9] + windows(nb)[10:], 0, raw('window_lights'))
M.add('east windows: glass', g, 'glass', ['bays', 'window_sill', 'window_head', 'window_width'])
M.add('east windows: sash frames and meeting rails', f, 'sash', ['window_lights', 'window_arch_rise'])
M.add('east windows: muntins', b, 'sash', ['window_lights'], detail=True)
o10 = east_open[9]
g, f, b = glazing([0, W - t * 0.5, 0], [1, 0, 0], [0, 1, 0], [o10], 0, raw('window_lights'))
M.add('east window over the door: glass and frame', g + f, 'sash', ['window_head', 'window_width'])

# ---- end walls: stepped tops measured on the section; engine-room end windows
steps = raw('end_wall_steps')
def end_outline():
    top = []
    for i in reversed(range(len(steps))):
        f0, h = steps[i]; f1 = steps[i + 1][0] if i + 1 < len(steps) else 1.0
        top += [(f1 * W, h * FT), (f0 * W, h * FT)]
    return [(0, -low), (rw, -low), (rw, 0), (W, 0)] + top
ew, es, eh = [x * FT for x in raw('end_window_size')]
n_end = raw('end_windows'); span = W - rw - tf / 2
end_open = [opening_poly(rw + tf / 2 + span * (k + 1) / (n_end + 1) - ew / 2, ew, es, eh, ew / 2, 14) for k in range(n_end)]
for x0, nm, assumed in ((0.0, 'north', False), (L - t, 'south', True)):
    M.add(f'{nm} end wall, stepped top (section)', wall([x0, 0, 0], [0, 1, 0], [1, 0, 0], W, end_outline(), end_open, t),
          'brick', WALL + ['end_wall_steps', 'end_windows', 'end_window_size', 'room_width'])
    gl, fr, bars = glazing([x0 + t * 0.5, 0, 0], [0, 1, 0], [1, 0, 0], end_open, 0, raw('window_lights'))
    if assumed:
        M.add('assumed: south end windows (repeating the north end)', gl + fr, 'glass', assumed='south end windows')
    else:
        M.add('north end windows, engine room: glass and frames', gl + fr, 'glass', ['end_windows', 'end_window_size'])
    # coping along the stepped top
    cop = []
    for i, (f0, h) in enumerate(steps):
        f1 = steps[i + 1][0] if i + 1 < len(steps) else 1.0
        cop.append(box2(x0 - band_p, x0 + t + band_p, f0 * W, f1 * W, h * FT - 0.12, h * FT + 0.05))
    M.add(f'{nm} end wall coping', cop, 'stone', ['end_wall_steps', 'cornice_band'])

# ---- fire wall, girders, roof, parapet band
M.add('brick fire wall between boiler and engine rooms', box2(t, L - t, rw - tf / 2, rw + tf / 2, -low, h_truss), 'brick',
      ['fire_wall_thickness', 'wall_to_truss', 'room_width'])
gl = []
for i in range(1, nb):
    gl.append(box2(i * bay - 0.15, i * bay + 0.15, t, W - t, h_truss, h_truss + gird))
M.add('lattice roof girders (12 lines)', gl, 'steel', ['girder_depth', 'wall_to_truss', 'bays'], detail=True)
mw = v('monitor_width'); mt, me = v('monitor_top'), v('monitor_eaves')
r0 = h_truss + gird                     # roof surface at the side walls
rc = r0 + rise                          # at the monitor curb
roof_prof = [(t, r0), (rw - mw / 2, rc), (rw + mw / 2, rc), (W - t, r0), (W - t, r0 + 0.25), (rw + mw / 2, rc + 0.25),
             (rw - mw / 2, rc + 0.25), (t, r0 + 0.25)]
M.add('roof: tile and gravel on the girders, rising to the monitor', prism_x(roof_prof, t, L - t), 'roof',
      ['roof_rise', 'girder_depth', 'wall_to_truss', 'monitor_width'])
x0m, x1m = bay, L - bay
mon = [(rw - mw / 2, rc), (rw + mw / 2, rc), (rw + mw / 2, me), (rw + mw / 2 + 0.4, me), (rw, mt), (rw - mw / 2 - 0.4, me), (rw - mw / 2, me)]
M.add('assumed: monitor length (section and sash from SRJ 1903)', prism_x(mon, x0m, x1m), 'roof',
      ['monitor_width', 'monitor_top', 'monitor_eaves', 'monitor_sash'], assumed='monitor length')
band = []
for y0, y1 in ((-band_p, t), (W - t, W + band_p)):
    band.append(box2(-band_p, L + band_p, y0, y1, h_top - band_h, h_top))
M.add('brick band and coping at the top of the side walls', band, 'brick_trim', ['cornice_band', 'truss_and_parapet', 'wall_to_truss'])

# ---- pilasters on the east wall: every second bay and the corners (1909 photo; Sanborn size)
pw, pd = [x * IN for x in raw('pilaster_size')]
pil = []
for i in range(0, nb + 1, raw('pilaster_every')):
    x = min(max(i * bay, pw / 2), L - pw / 2)
    pil.append(box2(x - pw / 2, x + pw / 2, W, W + pd, 0, h_top - band_h))
pil.append(box2(L - pw, L, W, W + pd, 0, h_top - band_h))
M.add('east-wall pilasters, every second bay and the corners', pil, 'brick', ['pilaster_size', 'pilaster_every', 'bays'])
sills = [box2((i + 0.5) * bay - ww / 2 - 0.1, (i + 0.5) * bay + ww / 2 + 0.1, W - 0.02, W + 0.12, sill - 0.12, sill) for i in range(nb) if i != 9]
M.add('east window sills', sills, 'stone', ['window_sill', 'window_width'], detail=True)

# ---- stack: octagonal concrete base, steel stack, flared cap (cap size assumed)
sx, sy = v('stack_from_north'), v('stack_from_west')
bd, bh = v('stack_base_diameter'), v('stack_base_height')
base = cyl(bd / 2 / np.cos(np.pi / 8), bh, [sx, sy, -low + bh / 2], sections=8)
M.add('stack base: octagonal concrete, 20 ft across, 32 ft high', base, 'concrete', ['stack_base_diameter', 'stack_base_height', 'stack_from_north', 'stack_from_west'])
sh, sd = v('stack_steel_height'), v('stack_inside_diameter')
ro, ri = sd / 2 + 0.03, sd / 2
z0, z1 = -low + bh, -low + bh + sh
steel = revolve([(ri, z1), (ri, z0), (ro, z0), (ro, z1), (ri, z1)], [sx, sy, 0], sections=40)
M.add('steel stack, 152 ft, 10 ft inside', steel, 'steel', ['stack_steel_height', 'stack_inside_diameter', 'stack_base_height'])
capd = 6 * FT; capr = ro * 1.25
cap = revolve([(ri, z1 + 0.25), (ro, z1 - capd), (ro + 0.05, z1 - capd), (capr * 0.92, z1 - 0.5), (capr, z1), (capr, z1 + 0.25), (ri, z1 + 0.25)], [sx, sy, 0], sections=40)
M.add('assumed: flared stack cap (shape from ERJ 1909 photo; size assumed)', cap, 'steel', ['stack_steel_height'], assumed='stack cap')

# ---- ground: the block from Sanborn 1907 sheet 61, cut round the building; no siding is drawn on the sheet
n_, e_, s_, w_ = [x * FT for x in raw('lot_lines')]
lot = sbox(-n_, -w_, L + s_, W + e_).difference(sbox(0, 0, L, W))
from common import extrude, place_uvw
gm = extrude(lot, 0.05); gm.apply_translation([0, 0, -0.06])
M.add('ground: block 300 (Sanborn 1907 sheet 61)', gm, 'ground', ['lot_lines'], context=True)
M.export()
