#!/usr/bin/env python3
"""Regenerate every model: runs models/src/<subject>.py for each <subject>.json, then models/check_models.py.
Needs: pip install trimesh numpy."""
import glob, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
ok = True
for j in sorted(glob.glob(os.path.join(here, 'src', '*.json'))):
    if j.endswith('.provenance.json'): continue
    py = j[:-5] + '.py'
    r = subprocess.run([sys.executable, os.path.basename(py)], cwd=os.path.join(here, 'src'))
    ok &= r.returncode == 0
r = subprocess.run([sys.executable, os.path.join(here, 'check_models.py')])
sys.exit(0 if ok and r.returncode == 0 else 1)
