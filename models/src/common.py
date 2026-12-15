"""Helpers for the evidence-based model scripts (docs/GOAL-2.md G2-G3; rebuilt for docs/GOAL-4.md F1).

A model is built from a parameter file models/src/<subject>.json:
  {"subject": ..., "title": ..., "origin": ..., "orientation": ...,
   "parameters": {"name": {"value": 12.3, "unit": "ft", "source": "short cite", "page": "...", "confidence": "high|medium|low"}},
   "assumed": {"feature": "why it is assumed"}, "sources": [{"id", "title", "rights", "url", "reference_only"?}],
   "checks": [{"name", "axis", "target_m", "source"}]}

Every mesh part is added through Model.add(), which records the parameters it rests on (each must exist and name a
source) or the "assumed" entry it is drawn under (each must exist in "assumed"). Assumed parts are drawn in ASSUMED grey
whatever their material; evidenced parts get their material colour, never that grey. Parts flagged context=True (ground,
street, track leads) are left out of the dimension checks. Parts flagged detail=True are fine detail the viewer may hide
when the camera is far away (level of detail). The script writes models/dist/<subject>.glb and
models/src/<subject>.provenance.json, whose "parts" list maps each glTF node id to its parameters, and which
models/check_models.py verifies."""
import json, os
import numpy as np
import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
import trimesh
from trimesh.visual.material import PBRMaterial

FT = 0.3048
IN = 0.0254
GREY = (184, 184, 184)
# material colours (sRGB) and roughness; simple materials only: no photo textures
MAT = {
    'brick':     ((160, 78, 58), 0.88, 0.0),
    'brick_trim': ((134, 64, 48), 0.85, 0.0),
    'stone':     ((204, 194, 172), 0.8, 0.0),
    'concrete':  ((178, 172, 160), 0.92, 0.0),
    'floor':     ((150, 146, 138), 0.95, 0.0),
    'roof':      ((98, 92, 86), 0.97, 0.0),
    'steel':     ((64, 62, 60), 0.55, 0.45),
    'iron_sheet': ((104, 106, 104), 0.6, 0.3),
    'glass':     ((52, 66, 74), 0.12, 0.1),
    'sash':      ((214, 206, 186), 0.7, 0.0),
    'door':      ((92, 88, 82), 0.6, 0.3),
    'opening':   ((30, 28, 26), 1.0, 0.0),
    'ground':    ((198, 186, 160), 1.0, 0.0),
    'street':    ((176, 168, 152), 1.0, 0.0),
    'rail':      ((96, 92, 88), 0.4, 0.6),
    'tie':       ((112, 92, 72), 1.0, 0.0),
    'body':      ((92, 60, 44), 0.55, 0.1),
    'body_trim': ((70, 46, 34), 0.55, 0.1),
    # GOAL-5 D2: a car body whose paint is not documented is drawn in neutral greys (no hue), darker than the light grey
    # of assumed parts, so the drawing claims no colour; its "paint scheme" assumed entry says so
    'paint_unknown':      ((112, 112, 112), 0.55, 0.1),
    'paint_unknown_trim': ((88, 88, 88), 0.55, 0.1),
    'canvas':    ((126, 118, 108), 0.9, 0.0),
    'gear':      ((40, 40, 40), 0.5, 0.5),
    'seat':      ((176, 146, 98), 0.8, 0.0),
    'lamp':      ((226, 214, 170), 0.2, 0.3),
}
ASSUMED_MAT = (GREY, 0.9, 0.0)

def load(subject):
    here = os.path.dirname(os.path.abspath(__file__))
    P = json.load(open(os.path.join(here, f'{subject}.json')))
    return P, here

def val(P, name):
    """A parameter's value in metres (if it has a length unit) or as given."""
    p = P['parameters'][name]
    v, u = p['value'], p.get('unit', '')
    k = {'ft': FT, 'in': IN, 'm': 1.0}.get(u.split(' ')[0] if u else '', None)
    if k is None: return v
    return np.asarray(v, float) * k if isinstance(v, list) else v * k

# ---------------------------------------------------------------- primitives (model coords: x, y, z up)
def box(size, centre):
    m = trimesh.creation.box(extents=size); m.apply_translation(centre); return m

def box2(x0, x1, y0, y1, z0, z1):
    return box([abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])

def cyl(r, h, centre, axis='z', sections=24):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    if axis == 'x': m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    if axis == 'y': m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation(centre); return m

def revolve(profile, centre, sections=32):
    """Surface of revolution about z from a list of (radius, z) points (bottom to top)."""
    m = trimesh.creation.revolve(np.asarray(profile, float), sections=sections)
    m.apply_translation(centre); return m

def extrude(poly, depth):
    """Extrude a shapely Polygon (holes allowed) in its own (u, v) plane by depth along +w. Returns vertices in (u, v, w)."""
    poly = orient(poly, 1.0)
    tris = shapely.constrained_delaunay_triangles(poly)
    V, F = [], []
    def add(p): V.append(p); return len(V) - 1
    for t in tris.geoms:
        c = list(t.exterior.coords)[:3]
        a = np.array(c)
        if (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[1, 1] - a[0, 1]) * (a[2, 0] - a[0, 0]) < 0: c = c[::-1]
        top = [add((x, y, depth)) for x, y in c]; F.append(top)
        bot = [add((x, y, 0.0)) for x, y in c]; F.append(bot[::-1])
    for ring in [poly.exterior] + list(poly.interiors):
        pts = list(ring.coords)[:-1]
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            a0, b0, b1, a1 = add((*a, 0.0)), add((*b, 0.0)), add((*b, depth)), add((*a, depth))
            F += [[a0, b0, b1], [a0, b1, a1]]
    return trimesh.Trimesh(np.array(V, float), np.array(F), process=False)

def place_uvw(m, origin, u_dir, w_dir):
    """Map local (u, v, w) to model coords: u along u_dir (horizontal), v up (z), w along w_dir (wall thickness)."""
    u, w = np.asarray(u_dir, float), np.asarray(w_dir, float)
    T = np.eye(4); T[:3, 0] = u; T[:3, 1] = [0, 0, 1]; T[:3, 2] = w; T[:3, 3] = origin
    m = m.copy(); m.apply_transform(T)
    if np.linalg.det(T[:3, :3]) < 0: m.invert()
    return m

def arch_head(u0, u1, spring, rise, n=10):
    """Points of a segmental (or, when rise = half the width, semicircular) arch from (u1, spring) over to (u0, spring)."""
    w = (u1 - u0) / 2; c = (u0 + u1) / 2
    if rise <= 1e-6: return [(u1, spring), (u0, spring)]
    R = (w * w + rise * rise) / (2 * rise); cy = spring + rise - R
    a0 = np.arctan2(spring - cy, w)
    return [(c + R * np.cos(t), cy + R * np.sin(t)) for t in np.linspace(a0, np.pi - a0, n)]

def opening_poly(u0, width, sill, head, rise=0.0, n=10):
    """An opening: rectangle from sill to the springing line (head - rise) with an arched head of the given rise."""
    spring = head - rise
    pts = [(u0, sill), (u0 + width, sill)] + arch_head(u0, u0 + width, spring, rise, n)
    return Polygon(pts)

def wall(origin, u_dir, w_dir, length, outline, openings=(), thickness=0.4):
    """A wall slab: outline is a list of (u, v) points (or None for a rectangle 0..length x outline height),
    openings are shapely Polygons in (u, v). Returns the wall mesh with real holes."""
    poly = Polygon(outline)
    for o in openings: poly = poly.difference(o)
    meshes = []
    for g in getattr(poly, 'geoms', [poly]):
        meshes.append(place_uvw(extrude(g, thickness), origin, u_dir, w_dir))
    return trimesh.util.concatenate(meshes)

def panel(origin, u_dir, w_dir, poly, thickness):
    return place_uvw(extrude(poly, thickness), origin, u_dir, w_dir)

def prism_y(profile_xz, y0, y1):
    """A prism along y from a polygon in the (x, z) plane (e.g. a gable)."""
    m = extrude(Polygon(profile_xz), y1 - y0)
    return place_uvw(m, [0, y0, 0], [1, 0, 0], [0, 1, 0])

def prism_x(profile_yz, x0, x1):
    m = extrude(Polygon(profile_yz), x1 - x0)
    return place_uvw(m, [x0, 0, 0], [0, 1, 0], [1, 0, 0])

# ---------------------------------------------------------------- the model and its parts
class Model:
    def __init__(self, subject):
        self.P, self.here = load(subject)
        self.parts = []

    def v(self, name): return val(self.P, name)
    def raw(self, name): return self.P['parameters'][name]['value']

    def add(self, name, meshes, mat, params=(), assumed=None, context=False, detail=False):
        """One logical part (one glTF node). params: the parameter names it rests on. assumed: the key in "assumed"
        that it is drawn under; an assumed part is drawn grey. A part may name both (e.g. position from a source,
        size assumed): it is then assumed."""
        if isinstance(meshes, trimesh.Trimesh): meshes = [meshes]
        meshes = [m for m in meshes if m is not None and len(m.faces)]
        if not meshes: return
        for p in params:
            if p not in self.P['parameters']: raise KeyError(f'{name}: no parameter {p}')
        if assumed is not None and assumed not in self.P['assumed']: raise KeyError(f'{name}: no assumed entry {assumed}')
        if assumed is None and not params: raise ValueError(f'{name}: neither a parameter nor an assumed entry')
        m = trimesh.util.concatenate(meshes)
        pid = f'p{len(self.parts):03d}'
        self.parts.append({'id': pid, 'name': name, 'material': mat, 'params': list(params), 'assumed': assumed,
                           'context': context, 'detail': detail, 'mesh': m})

    def export(self, extra=None):
        P, here = self.P, self.here
        scene = trimesh.Scene()
        Y = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float)   # z-up -> glTF y-up
        mats = {}
        for part in self.parts:
            g = part['mesh'].copy(); g.apply_transform(Y)
            g.merge_vertices(); g.remove_unreferenced_vertices()
            col, rough, metal = ASSUMED_MAT if part['assumed'] else MAT[part['material']]
            key = (col, rough, metal)
            if key not in mats:
                mats[key] = PBRMaterial(name=('assumed' if part['assumed'] else part['material']),
                                        baseColorFactor=[c / 255 for c in col] + [1.0], roughnessFactor=rough, metallicFactor=metal,
                                        doubleSided=True)
            g.visual = trimesh.visual.TextureVisuals(material=mats[key])
            scene.add_geometry(g, node_name=part['id'], geom_name=part['id'])
        root = os.path.join(here, '..')
        os.makedirs(os.path.join(root, 'dist'), exist_ok=True)
        glb = os.path.join(root, 'dist', f"{P['subject']}.glb")
        open(glb, 'wb').write(trimesh.exchange.gltf.export_glb(scene, include_normals=False))
        body = [p['mesh'] for p in self.parts if not p['context']]
        allb = trimesh.util.concatenate([p['mesh'] for p in self.parts])
        prov = {
            'subject': P['subject'], 'subject_ids': P.get('subject_ids', []), 'title': P['title'],
            'summary': P.get('summary', ''),
            'units': 'metres (parameters keep the unit of their source)',
            'origin': P['origin'], 'orientation': P['orientation'],
            'view': P.get('view', {}),
            'parameters': [dict(name=k, **v) for k, v in P['parameters'].items()],
            'assumed': [{'feature': k, 'why': v} for k, v in P['assumed'].items()],
            'sources': P['sources'],
            'checks': P.get('checks', []),
            'parts': [{k: p[k] for k in ('id', 'name', 'material', 'params', 'assumed', 'context', 'detail')} for p in self.parts],
            'bounds_m': [list(map(lambda x: round(float(x), 3), b)) for b in trimesh.util.concatenate(body).bounds],
            'bounds_with_context_m': [list(map(lambda x: round(float(x), 3), b)) for b in allb.bounds],
            'triangles': int(sum(len(p['mesh'].faces) for p in self.parts)),
        }
        if extra: prov.update(extra)
        json.dump(prov, open(os.path.join(here, f"{P['subject']}.provenance.json"), 'w'), indent=1, ensure_ascii=False)
        print(f"{glb}: {os.path.getsize(glb) / 1e6:.2f} MB, {len(self.parts)} parts, {prov['triangles']} triangles")
        return glb
