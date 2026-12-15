#!/usr/bin/env python3
"""Standard double-end Birney safety car (CS&I 100-134): generated from birney-safety-car.json (GOAL-4 F1). See common.py.
Model x runs along the car, y across it, z up from the rail head; origin at the car's centre between the rails."""
import numpy as np
from shapely.geometry import Polygon, box as sbox
from common import Model, box2, cyl, wall, panel, prism_x, extrude, revolve, FT, IN

M = Model('birney-safety-car'); v, raw = M.v, M.raw
Lb, Lc, Lp = v('length_over_bumpers'), v('length_over_corner_posts'), v('platform_length')
Ws, We, H = v('width_over_side_sheets'), v('extreme_width'), v('height_rail_to_roof')
wb, wd, g, sb = v('wheelbase'), v('wheel_diameter'), v('gauge'), v('spring_base')
z_bot, z_belt, z_mid, z_head, z_eave = [h * FT for h in raw('side_heights')]
flat, chx, chy = [x * FT for x in raw('end_plan')]
xe = Lc / 2 + Lp                    # end of the platform (end flat)
bump = (Lb - 2 * xe) / 2            # bumper beyond the end flat (from the NRHP length over bumpers)
th = 0.05                           # sheet thickness (drawing only)
SIDE = ['width_over_side_sheets', 'side_heights', 'length_over_corner_posts', 'platform_length']
nw = raw('side_windows'); pitch = Lc / nw; post = 0.16

def sash(origin, u_dir, w_dir, polys, guards=True):
    """Glass, frames and (level-of-detail) window guards for openings given in (u, v) of one face."""
    gl, fr, gd = [], [], []
    for o in polys:
        u0, v0, u1, v1 = o.bounds
        gl.append(panel(origin, u_dir, w_dir, o, 0.012))
        fr.append(panel(origin, u_dir, w_dir, o.difference(o.buffer(-0.04)), 0.03))
        fr.append(panel(origin, u_dir, w_dir, sbox(u0, z_mid - 0.03, u1, z_mid + 0.03), 0.03))
        if guards:
            for k in range(1, 4):
                vv = v0 + k * (z_mid - v0) / 4
                gd.append(panel([origin[0] + w_dir[0] * -0.03, origin[1] + w_dir[1] * -0.03, 0], u_dir, w_dir, sbox(u0, vv - 0.01, u1, vv + 0.01), 0.02))
    return gl, fr, gd

# ---- body sides between the corner posts: eight windows; platform sides: a door on one side at each end
side_open = [sbox(-Lc / 2 + k * pitch + post / 2, z_belt, -Lc / 2 + (k + 1) * pitch - post / 2, z_head) for k in range(nw)]
xd0, xd1 = Lc / 2 + 0.12, xe - chx - 0.08          # door opening along the platform side
door_lo = z_bot - 0.05
walls, glass, frames, guards = [], [], [], []
for s in (1, -1):
    y0 = s * Ws / 2
    outline = [(-xe + chx, z_bot), (xe - chx, z_bot), (xe - chx, z_eave), (-xe + chx, z_eave)]
    # the door is on the +y side at the +x end and on the -y side at the -x end (Brill fig. 4)
    dx = (xd0, xd1) if s > 0 else (-xd1, -xd0)
    opens = side_open + [sbox(dx[0], door_lo, dx[1], z_head)]
    origin = [0, y0, 0] if s > 0 else [0, y0, 0]
    walls.append(wall(origin, [1, 0, 0], [0, -s, 0], 0, outline, opens, th))
    gl, fr, gd = sash([0, y0 - s * 0.03, 0], [1, 0, 0], [0, -s, 0], side_open)
    glass += gl; frames += fr; guards += gd
M.add('body sides with eight windows and the door openings', walls, 'paint_unknown', SIDE + ['side_windows', 'platform_doors'])
M.add('side windows: glass', glass, 'glass', ['side_windows', 'side_heights'])
M.add('side windows: sash frames', frames, 'sash', ['side_windows', 'side_heights'])
M.add('assumed: window guards (plain bars)', guards, 'paint_unknown_trim', ['side_windows'], assumed='window sash detail', detail=True)
# platform side opposite each door: a plain panel with one window, drawn grey
op = []
for s, sx_ in ((1, -1), (-1, 1)):
    xa, xb = sorted((sx_ * xd0, sx_ * xd1))
    op.append(box2(xa + 0.05, xb - 0.05, s * Ws / 2 + s * 0.005, s * Ws / 2 + s * 0.02, z_belt, z_head))
M.add('assumed: window in the platform side opposite the door', op, 'glass', ['platform_length'], assumed='window sash detail')

# doors: two leaves, three lights each (Brill fig. 2)
leaves, lights = [], []
for s, sx_ in ((1, 1), (-1, -1)):
    xa, xb = sorted((sx_ * xd0, sx_ * xd1)); mid = (xa + xb) / 2
    for a, b in ((xa, mid), (mid, xb)):
        lf = sbox(a + 0.01, door_lo, b - 0.01, z_head)
        holes = [sbox(a + 0.07, z_mid - 0.35, b - 0.07, z_head - 0.08), sbox(a + 0.07, z_belt - 0.05, b - 0.07, z_mid - 0.45),
                 sbox(a + 0.07, door_lo + 0.25, b - 0.07, z_belt - 0.15)]
        for hh in holes: lf = lf.difference(hh)
        leaves.append(panel([0, s * (Ws / 2 - 0.08), 0], [1, 0, 0], [0, -s, 0], lf, 0.03))
        lights += [panel([0, s * (Ws / 2 - 0.09), 0], [1, 0, 0], [0, -s, 0], hh, 0.01) for hh in holes]
M.add('folding doors, two leaves, three lights each', leaves, 'paint_unknown_trim', ['platform_doors', 'side_heights'])
M.add('door lights', lights, 'glass', ['platform_doors'])

# ---- platform ends: two angled faces and a flat centre, a window in each (three end windows)
endw, endg, endf, dash = [], [], [], []
half = flat / 2
for e in (1, -1):
    faces = [((e * (xe - chx), -Ws / 2), (e * xe, -half)), ((e * xe, -half), (e * xe, half)), ((e * xe, half), (e * (xe - chx), Ws / 2))]
    for (ax, ay), (bx, by) in faces:
        if e < 0: (ax, ay), (bx, by) = (bx, by), (ax, ay)
        d = np.array([bx - ax, by - ay, 0.0]); ln = np.linalg.norm(d); d /= ln
        n_in = np.array([-d[1], d[0], 0.0]) * (-e if False else 1)
        # inward normal: towards the car's centre
        if np.dot(n_in, [-ax, -ay, 0]) < 0: n_in = -n_in
        o = sbox(0.1, z_belt, ln - 0.1, z_head)
        endw.append(wall([ax, ay, 0], d, n_in, ln, [(0, z_bot), (ln, z_bot), (ln, z_eave), (0, z_eave)], [o], th))
        gl, fr, _ = sash([ax + n_in[0] * 0.02, ay + n_in[1] * 0.02, 0], d, n_in, [o], guards=False)
        endg += gl; endf += fr
M.add('platform ends: angled corners and flat centre', endw, 'paint_unknown', ['end_plan', 'end_windows', 'side_heights', 'platform_length'])
M.add('end windows: glass', endg, 'glass', ['end_windows', 'side_heights'])
M.add('end windows: frames', endf, 'sash', ['end_windows'])

# ---- belt rail and letter board trims
trims = []
for s in (1, -1):
    trims.append(box2(-xe + chx, xe - chx, s * Ws / 2 - 0.02, s * Ws / 2 + s * 0.025, z_belt - 0.06, z_belt))
    trims.append(box2(-xe + chx, xe - chx, s * Ws / 2 - 0.02, s * Ws / 2 + s * 0.025, z_bot, z_bot + 0.07))
M.add('belt rail and bottom rail', trims, 'paint_unknown_trim', ['side_heights'])

# ---- roof: arched across, eaves at the extreme width, hooded over the platforms
prof = [(We / 2 * np.cos(a), z_eave + (H - z_eave) * np.sin(a)) for a in np.linspace(0, np.pi, 15)]
roof = prism_x(prof + [(-We / 2, z_eave - 0.04), (We / 2, z_eave - 0.04)], -xe + chx, xe - chx)
hoods = []
for e in (1, -1):
    pl = Polygon([(e * (xe - chx), -We / 2), (e * xe + e * 0.04, -half), (e * xe + e * 0.04, half), (e * (xe - chx), We / 2)])
    for k, a in enumerate(np.linspace(0, 1, 5)[:-1]):
        zk = z_eave + (H - z_eave) * (0.3 + 0.6 * a)
        sh = pl.buffer(-0.12 * k * 1.5, join_style=2)
        if sh.is_empty: continue
        m = extrude(sh, (H - z_eave) * 0.25); m.apply_translation([0, 0, z_eave + (H - z_eave) * 0.22 * k]); hoods.append(m)
M.add('arched roof (crest 9 ft 9 5/8 in above rail)', roof, 'canvas', ['height_rail_to_roof', 'extreme_width', 'roof_form', 'side_heights'])
M.add('roof hoods over the platforms', hoods, 'canvas', ['roof_form', 'end_plan'])
M.add('roof ventilators (three)', [revolve([(0, 0), (0.22, 0), (0.2, 0.08), (0.12, 0.14), (0, 0.15)], [x, 0, H - 0.03], 16) for x in (-Lc / 3, 0, Lc / 3)],
      'canvas', ['roof_ventilators'], detail=True)

# ---- underframe, bumpers, dash, headlights, fender and wheel guard
bmp = []
for e in (1, -1):
    pts = [(e * xe, -Ws / 2 * 0.85)] + [(e * (xe + bump * np.cos(a)), Ws / 2 * 0.85 * np.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 9)] + [(e * xe, Ws / 2 * 0.85)]
    pts = [(e * xe - e * 0.05, -Ws / 2 * 0.85)] + pts[1:-1] + [(e * xe - e * 0.05, Ws / 2 * 0.85)]
    m = extrude(Polygon(pts), 0.2); m.apply_translation([0, 0, z_bot - 0.12]); bmp.append(m)
M.add('bowed bumpers (to the length over bumpers)', bmp, 'gear', ['length_over_bumpers', 'end_plan'])
M.add('headlights on the dash', [cyl(0.11, 0.22, [e * (xe + 0.1), 0, (z_bot + z_belt) / 2], 'x', 16) for e in (1, -1)] +
      [cyl(0.085, 0.01, [e * (xe + 0.21), 0, (z_bot + z_belt) / 2], 'x', 16) for e in (1, -1)], 'lamp', ['headlight'])
fen = [box2(-xe + 0.1, -xe + 0.45, y - 0.03, y + 0.03, 0.18, 0.22) for y in np.linspace(-Ws * 0.4, Ws * 0.4, 7)]
fen += [box2(-xe + 0.05, -xe + 0.5, -Ws * 0.42, Ws * 0.42, 0.22, 0.26)]
M.add('slatted fender under the -x end (Brill fig. 2)', fen, 'gear', ['fender'])
M.add('wheel guard under the +x end (Brill fig. 2)', [box2(xe - 0.3, xe - 0.05, -Ws * 0.42, Ws * 0.42, 0.1, z_bot - 0.12)], 'gear', ['fender'])
M.add('assumed: underframe, air tanks and motor (plain block)', box2(-Lc / 2 + 0.3, Lc / 2 - 0.3, -Ws / 2 + 0.35, Ws / 2 - 0.35, z_bot - 0.25, z_bot), 'gear',
      ['length_over_corner_posts'], assumed='underframe')

# ---- interior: floor and seats (grey: floor height and seat form assumed; positions from fig. 4)
zf = z_bot + 0.35
M.add('assumed: floor (height not given)', box2(-xe + 0.1, xe - 0.1, -Ws / 2 + th, Ws / 2 - th, zf - 0.05, zf), 'floor', ['seat_rows'], assumed='seat form')
seats = []
for s in (1, -1):
    for k in range(raw('seat_rows')):
        x = -Lc / 2 + (k + 0.5) * pitch
        seats.append(box2(x - 0.22, x + 0.22, s * 0.25, s * (Ws / 2 - 0.08), zf, zf + 0.45))
        seats.append(box2(x + 0.16, x + 0.22, s * 0.25, s * (Ws / 2 - 0.08), zf + 0.45, zf + 0.85))
M.add('assumed: seats (eight rows each side, fig. 4; form assumed)', seats, 'seat', ['seat_rows'], assumed='seat form')

# ---- truck: four 24 in wheels on an 8 ft wheelbase, side frames to the 12 ft spring base, springs
r = wd / 2
wheels, axles, frames_, springs = [], [], [], []
for x in (-wb / 2, wb / 2):
    for y in (-g / 2, g / 2):
        wheels.append(revolve([(0, -0.05), (r, -0.05), (r, 0.03), (r + 0.025, 0.05), (0, 0.05)], [0, 0, 0], 24))
        wheels[-1].apply_transform(np.array([[1, 0, 0, x], [0, 0, -1, y + np.sign(y) * 0.02], [0, 1, 0, r], [0, 0, 0, 1]], float))
    axles.append(cyl(0.06, g + 0.2, [x, 0, r], 'y', 12))
for y in (-g / 2 - 0.12, g / 2 + 0.12):
    frames_.append(box2(-sb / 2, sb / 2, y - 0.05, y + 0.05, r + 0.12, r + 0.32))
    for x in (-wb / 2, wb / 2): frames_.append(box2(x - 0.15, x + 0.15, y - 0.09, y + 0.09, r - 0.15, r + 0.15))
    for x in (-sb / 2 + 0.1, sb / 2 - 0.1): springs.append(cyl(0.09, z_bot - 0.25 - (r + 0.32), [x, y, (z_bot - 0.25 + r + 0.32) / 2], 'z', 12))
M.add('wheels, 24 in, on an 8 ft wheelbase, standard gauge', wheels, 'gear', ['wheel_diameter', 'wheelbase', 'gauge'])
M.add('axles', axles, 'gear', ['wheelbase', 'gauge'])
M.add('truck side frames to the 12 ft spring base, journal boxes', frames_, 'gear', ['spring_base', 'wheelbase'])
M.add('corner springs', springs, 'gear', ['spring_base'], detail=True)

# ---- trolley poles (grey)
poles = []
for e in (1, -1):
    bx = e * (Lc / 2 - 0.4)
    poles.append(box2(bx - 0.25, bx + 0.25, -0.2, 0.2, H - 0.02, H + 0.1))
    ln = 12 * FT; ang = np.radians(6)
    m = cyl(0.03, ln, [0, 0, 0], 'x', 8)
    c, s_ = np.cos(ang), np.sin(ang)
    m.apply_transform(np.array([[c, 0, -s_, 0], [0, 1, 0, 0], [s_, 0, c, 0], [0, 0, 0, 1]]) if e < 0 else np.array([[c, 0, s_, 0], [0, 1, 0, 0], [-s_, 0, c, 0], [0, 0, 0, 1]]))
    m.apply_translation([bx - e * ln / 2 * c, 0, H + 0.12 + ln / 2 * s_]); poles.append(m)
M.add('assumed: trolley poles and bases', poles, 'gear', ['height_rail_to_roof'], assumed='trolley poles')

# ---- context: a short length of track
tr = []
for y in (-g / 2, g / 2): tr.append(box2(-Lb / 2 - 1.5, Lb / 2 + 1.5, y - 0.035, y + 0.035, -0.15, 0))
for x in np.arange(-Lb / 2 - 1.2, Lb / 2 + 1.5, 0.6): tr.append(box2(x - 0.1, x + 0.1, -1.25, 1.25, -0.3, -0.15))
M.add('track (standard gauge) under the car', tr, 'rail', ['gauge'], context=True)
M.export()
