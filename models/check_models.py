#!/usr/bin/env python3
"""Check each model against its cited figures (docs/GOAL-2.md G3).
For every models/src/<subject>.provenance.json: the GLB exists; its overall dimensions are within 5% of each
'checks' target; every parameter names a source and a confidence; every mesh named 'assumed:' is grey and every
grey mesh is named 'assumed:'. Exits non-zero on any failure. Needs trimesh."""
import glob, json, os, sys
import numpy as np, trimesh
here = os.path.dirname(os.path.abspath(__file__))
GREY = (184, 184, 184)
fails = []
for pf in sorted(glob.glob(os.path.join(here, 'src', '*.provenance.json'))):
    P = json.load(open(pf)); sid = P['subject']
    glb = os.path.join(here, 'dist', sid + '.glb')
    if not os.path.exists(glb): fails.append(f'{sid}: no GLB'); continue
    sc = trimesh.load(glb)
    T = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)   # glTF y-up back to z-up
    meshes = []
    for name in sc.graph.nodes_geometry:
        tf, gname = sc.graph[name]
        m = sc.geometry[gname].copy(); m.apply_transform(tf); m.apply_transform(T); meshes.append((name, m))
    allm = trimesh.util.concatenate([m for _, m in meshes])
    ext = allm.bounds[1] - allm.bounds[0]
    for c in P['checks']:
        got = ext[c['axis']]; err = abs(got - c['target_m']) / c['target_m']
        (fails.append if err > 0.05 else (lambda s: print('ok ', s)))(f"{sid}: {c['name']} {got:.3f} m vs {c['target_m']} m ({c['source']}), {err:.1%}")
    for p in P['parameters']:
        if not p.get('source') or not p.get('confidence'): fails.append(f"{sid}: parameter {p['name']} lacks a source or confidence")
    for name, m in meshes:
        col = tuple(int(x) for x in np.asarray(m.visual.face_colors)[0][:3]) if len(m.faces) else None
        if name.startswith('assumed:') != (col == GREY):
            fails.append(f'{sid}: mesh "{name}" colour {col} does not match its assumed/evidenced label')
    print(f'{sid}: {len(meshes)} parts, {sum(n.startswith("assumed:") for n, _ in meshes)} assumed')
for f in fails: print('FAIL', f)
print(f'check_models: {len(fails)} failure(s)')
sys.exit(1 if fails else 0)
