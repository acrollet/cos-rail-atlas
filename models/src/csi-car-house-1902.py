#!/usr/bin/env python3
"""CS&I new car house (Car Shed No. 1), 1902-03: generated from csi-car-house-1902.json. See common.py."""
from common import load, val, box, export, FT, IN, EVIDENCED, DARK, ASSUMED

P, here = load('csi-car-house-1902')
L, W = val(P, 'length'), val(P, 'width')
bay, nb = val(P, 'bay'), P['parameters']['bays']['value']
h_end, h_mid, truss, parapet = val(P, 'clear_height_ends'), val(P, 'clear_height_middle'), val(P, 'truss_depth'), val(P, 'front_parapet')
t = 13 * IN                                  # wall thickness (assumed)
parts = []
roof_at = lambda x: h_end + (h_mid - h_end) * (1 - abs(x - L / 2) / (L / 2)) + truss   # roof rises to the middle
# floor
parts.append(box([L, W, 0.15], [L / 2, W / 2, -0.075], [150, 146, 138, 255], 'floor slab (plan)'))
# side walls (north and south), stepped to follow the roof line bay by bay
for i in range(nb):
    x0 = i * bay; xm = x0 + bay / 2; h = roof_at(xm)
    for y, nm in ((t / 2, 'south'), (W - t / 2, 'north')):
        parts.append(box([bay, t, h], [xm, y, h / 2], EVIDENCED, f'{nm} wall bay {i + 1} (plan, section)'))
# rear wall
hr = roof_at(L)
parts.append(box([t, W, hr], [L - t / 2, W / 2, hr / 2], EVIDENCED, 'rear wall (plan, section)'))
# front wall with parapet and door openings
hf = h_end + truss + parapet
nd = P['parameters']['doors']['value']; dh = val(P, 'door_height'); dw = 10 * FT     # door width assumed
gap = (W - nd * dw) / (nd + 1)
y = 0.0
for k in range(nd + 1):                       # piers between doors
    parts.append(box([t, gap, dh], [t / 2, y + gap / 2, dh / 2], EVIDENCED, f'front pier {k + 1} (photo p.650)'))
    if k < nd:
        parts.append(box([0.08, dw, dh], [t * 0.75, y + gap + dw / 2, dh / 2], ASSUMED, f'assumed: rolling door {k + 1}'))
    y += gap + dw
parts.append(box([t, W, hf - dh], [t / 2, W / 2, dh + (hf - dh) / 2], EVIDENCED, 'front wall above the doors with parapet (section p.650)'))
# roof, bay by bay
for i in range(nb):
    xm = i * bay + bay / 2; h = roof_at(xm)
    parts.append(box([bay, W, 0.2], [xm, W / 2, h + 0.1], [120, 112, 100, 255], f'roof bay {i + 1} (section)'))
# roof monitors (positions from the section; size assumed)
for k, f in enumerate(P['parameters']['monitor_positions']['value']):
    xm = f * L; h = roof_at(xm)
    parts.append(box([bay, 10 * FT, 4 * FT], [xm, W / 2, h + 0.2 + 2 * FT], ASSUMED, f'assumed: monitor {k + 1} size (position from section)'))
# centre row of columns (position from plan; size assumed) and trusses
yc = val(P, 'column_row_from_south')
for i in range(1, nb):
    x = i * bay; hc = roof_at(x) - truss
    parts.append(box([1 * FT, 1 * FT, hc], [x, yc, hc / 2], ASSUMED, f'assumed: column {i} size (row from plan)'))
    parts.append(box([0.25, W - 2 * t, truss], [x, W / 2, hc + truss / 2], DARK, f'truss line {i} (section)'))
glb = export(P, here, parts)
print(glb)
