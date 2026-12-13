#!/usr/bin/env python3
"""CS&I power house, 1902: generated from csi-power-house-1902.json. See common.py."""
from common import load, val, box, cylinder, export, FT, IN, EVIDENCED, DARK, ASSUMED
import trimesh

P, here = load('csi-power-house-1902')
p = lambda n: P['parameters'][n]['value']
L, W, rw = val(P, 'length'), val(P, 'width'), val(P, 'room_width')
t, tf = val(P, 'wall_thickness'), val(P, 'fire_wall_thickness')
h_truss, h_top = val(P, 'wall_to_truss'), val(P, 'wall_to_truss') + val(P, 'truss_and_parapet')
gird = val(P, 'girder_depth'); low = val(P, 'boiler_floor_below')
nb = p('bays'); bay = L / nb
parts = []
# floors: engine room at grade, boiler room 7 ft lower
parts.append(box([L, rw, 0.15], [L / 2, W - rw / 2, -0.075], [150, 146, 138, 255], 'engine-room floor (section)'))
parts.append(box([L, rw, 0.15], [L / 2, rw / 2, -low - 0.075], [150, 146, 138, 255], 'boiler-room floor (section)'))
# long walls: west from the boiler floor, east from grade; both to the parapet
parts.append(box([L, t, h_top + low], [L / 2, t / 2, (h_top - low) / 2], EVIDENCED, 'west wall, boiler room (text, section)'))
parts.append(box([L, t, h_top], [L / 2, W - t / 2, h_top / 2], EVIDENCED, 'east wall, engine room (text, section)'))
# end walls with the stepped top measured on the section
steps = p('end_wall_steps')
for x, nm in ((t / 2, 'north'), (L - t / 2, 'south')):
    for i, (f, h) in enumerate(steps):
        f2 = steps[i + 1][0] if i + 1 < len(steps) else 1.0
        y0, y1 = f * W, f2 * W; hh = h * FT
        bot = -low if y1 <= rw else 0.0
        parts.append(box([t, y1 - y0, hh - bot], [x, (y0 + y1) / 2, (hh + bot) / 2], EVIDENCED, f'{nm} end wall step {i + 1} (section)'))
# fire wall between the rooms, to the girders
parts.append(box([L, tf, h_truss + low], [L / 2, rw, (h_truss - low) / 2], EVIDENCED, 'brick fire wall (text, section)'))
# roof girders and slab
roof_z = h_truss + gird
parts.append(box([L - 2 * t, W - 2 * t, 0.25], [L / 2, W / 2, roof_z + 0.125], [120, 112, 100, 255], 'roof on 4-ft lattice girders (text, section)'))
for i in range(1, nb):
    parts.append(box([0.3, W - 2 * t, gird], [i * bay, W / 2, h_truss + gird / 2], DARK, f'girder line {i} (text)'))
# monitor over the fire wall (width and height from the section; length assumed)
mw, mt = val(P, 'monitor_width'), val(P, 'monitor_top')
parts.append(box([L - 2 * bay, mw, mt - roof_z], [L / 2, rw, (mt + roof_z) / 2], ASSUMED, 'assumed: monitor length (width and height from section)'))
# windows: one per bay on the east wall (1909 photo), repeated on the west wall (assumed); arched heads drawn square
sill, head, ww = val(P, 'window_sill'), val(P, 'window_head'), val(P, 'window_width')
for i in range(nb):
    xc = (i + 0.5) * bay
    parts.append(box([ww, 0.12, head - sill], [xc, W + 0.03, (sill + head) / 2], DARK, f'east window {i + 1} (section, ERJ 1909 photo)'))
    parts.append(box([ww, 0.12, head - sill], [xc, -0.03, (sill + head) / 2], ASSUMED, f'assumed: west window {i + 1}'))
parts.append(box([5 * FT, 0.14, 9 * FT], [9.5 * bay, W + 0.05, 4.5 * FT], ASSUMED, 'assumed: door position (ERJ 1909 photo shows one door)'))
# pilasters on the east wall every second bay, and at the corners (1909 photo; size from Sanborn)
pw, pd = [v * IN for v in p('pilaster_size')]
for i in range(0, nb + 1, p('pilaster_every')):
    x = min(max(i * bay, pw / 2), L - pw / 2)
    parts.append(box([pw, pd, h_top], [x, W + pd / 2, h_top / 2], EVIDENCED, f'east pilaster {i // 2 + 1} (ERJ 1909 photo; Sanborn size)'))
x = L - pw / 2
parts.append(box([pw, pd, h_top], [x, W + pd / 2, h_top / 2], EVIDENCED, 'east pilaster, south corner (ERJ 1909 photo; Sanborn size)'))
# stack: octagonal concrete base, then the steel stack (text p.649)
sx, sy = val(P, 'stack_from_north'), val(P, 'stack_from_west')
bd, bh = val(P, 'stack_base_diameter'), val(P, 'stack_base_height')
base = trimesh.creation.cylinder(radius=bd / 2, height=bh, sections=8); base.apply_translation([sx, sy, -low + bh / 2])
base.visual.face_colors = [168, 160, 146, 255]; base.metadata['name'] = 'stack concrete base, octagonal (text, plan)'
parts.append(base)
sh, sd = val(P, 'stack_steel_height'), val(P, 'stack_inside_diameter')
parts.append(cylinder(sd / 2 + 0.01, sh, [sx, sy, -low + bh + sh / 2], 'z', [62, 58, 54, 255], 'steel stack (text p.649)'))
glb = export(P, here, parts)
print(glb)
