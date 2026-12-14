#!/usr/bin/env python3
"""Check each model against its cited figures (docs/GOAL-2.md G3, extended for docs/GOAL-4.md F1).
For every models/src/<subject>.provenance.json:
  - the GLB exists and is at most 1.5 MB;
  - its overall dimensions (parts not flagged context) are within 5% of each 'checks' target;
  - every parameter names a source and a confidence (high, medium or low);
  - every mesh node in the GLB is listed in 'parts', and every part is in the GLB;
  - every part rests on at least one parameter that exists and has a source, or names an 'assumed' entry that exists;
  - a part is grey (184, 184, 184) exactly when it is assumed;
  - every source flagged reference_only (or whose rights say "reference only") is flagged reference_only: true and
    has no url into media/public (reference-only material is never published).
Exits non-zero on any failure. Needs trimesh and numpy."""
import glob, json, os, sys
import numpy as np, trimesh
here = os.path.dirname(os.path.abspath(__file__))
GREY = (184, 184, 184)
MAX_BYTES = 1_500_000
fails = []

def colour(geom):
    """The sRGB colour of a mesh: its PBR base colour, else its first face colour."""
    vis = geom.visual
    mat = getattr(vis, 'material', None)
    if mat is not None and getattr(mat, 'baseColorFactor', None) is not None:
        c = np.asarray(mat.baseColorFactor, float)
        c = c * 255 if c.max() <= 1.0 else c
        return tuple(int(round(x)) for x in c[:3])
    if hasattr(vis, 'face_colors') and len(geom.faces):
        return tuple(int(x) for x in np.asarray(vis.face_colors)[0][:3])
    return None

for pf in sorted(glob.glob(os.path.join(here, 'src', '*.provenance.json'))):
    P = json.load(open(pf)); sid = P['subject']
    glb = os.path.join(here, 'dist', sid + '.glb')
    if not os.path.exists(glb): fails.append(f'{sid}: no GLB'); continue
    size = os.path.getsize(glb)
    if size > MAX_BYTES: fails.append(f'{sid}: GLB is {size} bytes, over {MAX_BYTES}')
    sc = trimesh.load(glb, process=False)
    T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)   # glTF y-up back to z-up
    meshes = {}
    for name in sc.graph.nodes_geometry:
        tf, gname = sc.graph[name]
        m = sc.geometry[gname].copy(); m.apply_transform(tf); m.apply_transform(T); meshes[name] = (m, colour(sc.geometry[gname]))
    parts = {p['id']: p for p in P.get('parts', [])}
    if not parts: fails.append(f'{sid}: provenance has no parts list')
    params = {p['name']: p for p in P['parameters']}
    assumed = {a['feature'] for a in P['assumed']}
    for p in P['parameters']:
        if not p.get('source') or p.get('confidence') not in ('high', 'medium', 'low'):
            fails.append(f"{sid}: parameter {p['name']} lacks a source or a confidence of high/medium/low")
    for name in meshes:
        if name not in parts: fails.append(f'{sid}: mesh node {name} is not in the parts list')
    for pid, part in parts.items():
        if pid not in meshes: fails.append(f'{sid}: part {pid} ({part["name"]}) is not in the GLB'); continue
        ok_params = [q for q in part['params'] if q in params and params[q].get('source')]
        bad = [q for q in part['params'] if q not in params]
        if bad: fails.append(f'{sid}: part {pid} ({part["name"]}) names unknown parameter(s) {bad}')
        if part.get('assumed') is not None and part['assumed'] not in assumed:
            fails.append(f'{sid}: part {pid} ({part["name"]}) names unknown assumed entry {part["assumed"]!r}')
        if not ok_params and part.get('assumed') is None:
            fails.append(f'{sid}: part {pid} ({part["name"]}) rests on no sourced parameter and is not flagged assumed')
        col = meshes[pid][1]
        if (part.get('assumed') is not None) != (col == GREY):
            fails.append(f'{sid}: part {pid} ({part["name"]}) colour {col} does not match its assumed/evidenced flag')
    for s in P['sources']:
        ref = s.get('reference_only') or 'reference only' in s.get('rights', '').lower()
        if ref and s.get('reference_only') is not True:
            fails.append(f"{sid}: source {s['id']} is reference only but not flagged reference_only: true")
        if ref and str(s.get('url', '')).startswith('media/public'):
            fails.append(f"{sid}: reference-only source {s['id']} points into media/public")
    body = [m for pid, (m, _) in meshes.items() if pid in parts and not parts[pid].get('context')]
    if not body: fails.append(f'{sid}: no evidenced parts to measure'); continue
    allm = trimesh.util.concatenate(body)
    ext = allm.bounds[1] - allm.bounds[0]
    for c in P['checks']:
        if c.get('match'):          # a check on the parts whose name contains this text (e.g. the front wall only)
            sel = [m for pid, (m, _) in meshes.items() if pid in parts and c['match'] in parts[pid]['name']]
            if not sel: fails.append(f"{sid}: check {c['name']} matches no part"); continue
            sm = trimesh.util.concatenate(sel); got = (sm.bounds[1] - sm.bounds[0])[c['axis']]
        elif c.get('evidenced_only'):   # leave out assumed and detail parts (e.g. trolley poles, ventilators above the roof boards)
            sel = [m for pid, (m, _) in meshes.items() if pid in parts and not parts[pid].get('context') and not parts[pid].get('detail') and parts[pid].get('assumed') is None]
            sm = trimesh.util.concatenate(sel); got = (sm.bounds[1] - sm.bounds[0])[c['axis']]
        else:
            got = ext[c['axis']]
        err = abs(got - c['target_m']) / c['target_m']
        (fails.append if err > 0.05 else (lambda s: print('ok ', s)))(f"{sid}: {c['name']} {got:.3f} m vs {c['target_m']} m ({c['source']}), {err:.1%}")
    n_as = sum(1 for p in parts.values() if p.get('assumed') is not None)
    print(f'{sid}: {len(meshes)} parts ({n_as} assumed, {sum(1 for p in parts.values() if p.get("context"))} context, '
          f'{sum(1 for p in parts.values() if p.get("detail"))} detail), {size / 1e6:.2f} MB')
for f in fails: print('FAIL', f)
print(f'check_models: {len(fails)} failure(s)')
sys.exit(1 if fails else 0)
