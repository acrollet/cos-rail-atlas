"""Helpers for the evidence-based model scripts (docs/GOAL-2.md G2-G3).

A model is built from a parameter file models/src/<subject>.json:
  {"subject": ..., "title": ..., "units": "metres", "origin": ..., "orientation": ...,
   "parameters": {"name": {"value": 12.3, "unit": "ft", "source": "src id or short cite", "page": "...", "confidence": "high"}},
   "assumed": {"feature": "why it is assumed"}, "sources": [{"id", "title", "rights", "url"}],
   "checks": [{"name": "overall length", "axis": "x", "parameter": "..."}]}
Every number the script uses comes from "parameters"; a feature built without one is listed in "assumed"
and drawn in ASSUMED grey. The script writes models/dist/<subject>.glb and models/src/<subject>.provenance.json."""
import json, os
import numpy as np
import trimesh

FT = 0.3048
IN = 0.0254
EVIDENCED = [181, 84, 60, 255]   # brick / body colour for parts that rest on a cited source
DARK = [70, 62, 54, 255]         # openings, running gear
ASSUMED = [184, 184, 184, 255]   # plain massing for assumed parts

def load(subject):
    here = os.path.dirname(os.path.abspath(__file__))
    P = json.load(open(os.path.join(here, f'{subject}.json')))
    return P, here

def val(P, name):
    """A parameter's value in metres (if it has a length unit) or as given."""
    p = P['parameters'][name]
    v = p['value']
    u = p.get('unit', '')
    if u == 'ft': return v * FT
    if u == 'in': return v * IN
    if u == 'm': return v
    return v

def box(size, centre, colour, name):
    m = trimesh.creation.box(extents=size)
    m.apply_translation(centre)
    m.visual.face_colors = colour
    m.metadata['name'] = name
    return m

def cylinder(r, h, centre, axis, colour, name, sections=24):
    m = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    if axis == 'x': m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    if axis == 'y': m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    m.apply_translation(centre)
    m.visual.face_colors = colour
    m.metadata['name'] = name
    return m

def export(P, here, parts):
    """Write the GLB (glTF Y-up: model x = length, z = width, y = height) and the provenance file."""
    scene = trimesh.Scene()
    for m in parts:
        g = m.copy()
        # model coordinates are x length, y width, z up -> glTF x, z, -y with y up
        g.apply_transform(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], float))
        scene.add_geometry(g, node_name=m.metadata['name'], geom_name=m.metadata['name'])
    root = os.path.join(here, '..')
    os.makedirs(os.path.join(root, 'dist'), exist_ok=True)
    glb = os.path.join(root, 'dist', f"{P['subject']}.glb")
    scene.export(glb)
    prov = {
        'subject': P['subject'], 'subject_ids': P.get('subject_ids', []), 'title': P['title'], 'units': 'metres (parameters keep the unit of their source)',
        'origin': P['origin'], 'orientation': P['orientation'],
        'parameters': [dict(name=k, **v) for k, v in P['parameters'].items()],
        'assumed': [{'feature': k, 'why': v} for k, v in P['assumed'].items()],
        'sources': P['sources'],
        'checks': P.get('checks', []),
        'bounds_m': [list(map(lambda x: round(float(x), 3), b)) for b in trimesh.util.concatenate(parts).bounds],
    }
    json.dump(prov, open(os.path.join(here, f"{P['subject']}.provenance.json"), 'w'), indent=1, ensure_ascii=False)
    return glb
