#!/usr/bin/env python3
"""Standard double-end Birney safety car (CS&I 100-134): generated from birney-safety-car.json. See common.py."""
from common import load, val, box, cylinder, export, FT, IN, EVIDENCED, DARK, ASSUMED

P, here = load('birney-safety-car')
Lb, Lc, Lp = val(P, 'length_over_bumpers'), val(P, 'length_over_corner_posts'), val(P, 'platform_length')
Ws, We, H = val(P, 'width_over_side_sheets'), val(P, 'extreme_width'), val(P, 'height_rail_to_roof')
wb, wd, g = val(P, 'wheelbase'), val(P, 'wheel_diameter'), val(P, 'gauge')
floor = 2.75 * FT                                   # floor above rail (assumed)
parts = []
body_h = H - floor - 0.25                           # body to the eaves; roof on top
# body between the corner posts
parts.append(box([Lc, Ws, 1.05], [0, 0, floor + 0.525], EVIDENCED, 'body below the windows (Brill fig. 2, NRHP)'))
nw = P['parameters']['side_windows']['value']; pitch = Lc / nw
for k in range(nw + 1):                             # window posts
    x = -Lc / 2 + k * pitch
    parts.append(box([0.12, Ws, body_h - 1.05], [x, 0, floor + 1.05 + (body_h - 1.05) / 2], EVIDENCED, f'window post {k + 1} (Brill fig. 2)'))
for side in (-1, 1):                                # window glass band (size assumed)
    parts.append(box([Lc, 0.04, (body_h - 1.05) * 0.8], [0, side * (Ws / 2 - 0.03), floor + 1.05 + (body_h - 1.05) * 0.45], ASSUMED, f'assumed: window band size, side {side}'))
# platforms (vestibules), narrowed toward the ends (rounded in plan; shape assumed)
for e in (-1, 1):
    xc = e * (Lc / 2 + Lp / 2)
    parts.append(box([Lp, Ws * 0.92, body_h], [xc, 0, floor + body_h / 2], ASSUMED, f'assumed: platform end shape ({"+x" if e > 0 else "-x"} end; length from Brill)'))
    door_side = 1 if e > 0 else -1
    parts.append(box([Lp * 0.55, 0.05, body_h * 0.85], [xc - e * Lp * 0.15, door_side * Ws * 0.46, floor + body_h * 0.45], DARK, f'folding door, {"+x" if e > 0 else "-x"} end (Brill fig. 2 and 4)'))
    # bumper/anticlimber out to the length over bumpers
    bl = (Lb - Lc - 2 * Lp) / 2
    parts.append(box([max(bl, 0.05), Ws * 0.7, 0.18], [e * (Lc / 2 + Lp + max(bl, 0.05) / 2), 0, floor - 0.1], DARK, f'bumper, {"+x" if e > 0 else "-x"} end (NRHP length over bumpers)'))
# roof to the full height, extreme width at the eaves
parts.append(box([Lc + 2 * Lp, We, 0.12], [0, 0, floor + body_h + 0.06], EVIDENCED, 'eaves at the extreme width (Brill)'))
parts.append(box([Lc + 2 * Lp - 0.3, Ws * 0.6, H - (floor + body_h + 0.12)], [0, 0, (floor + body_h + 0.12 + H) / 2], ASSUMED, 'assumed: roof profile (height from NRHP)'))
for k in range(P['parameters']['roof_ventilators']['value']):
    x = (-1 + k) * Lc / 3
    parts.append(box([0.35, 0.3, 0.12], [x, 0, H + 0.06 - 0.12], DARK, f'roof ventilator {k + 1} (Brill fig. 2)'))
# single truck: wheels on an 8 ft wheelbase, standard gauge
r = wd / 2
for x in (-wb / 2, wb / 2):
    for y in (-g / 2, g / 2):
        parts.append(cylinder(r, 0.1, [x, y, r], 'y', DARK, f'wheel (24 in, wheelbase 8 ft, gauge 4 ft 8 1/2 in)'))
    parts.append(cylinder(0.06, g, [x, 0, r], 'y', DARK, 'axle'))
parts.append(box([wb + 2 * r, g * 0.9, 0.25], [0, 0, r + 0.35], ASSUMED, 'assumed: truck frame'))
glb = export(P, here, parts)
print(glb)
