#!/bin/sh
# Rebuild every generated file from the committed inputs, in dependency order (docs/HOW-TO-RUN.md).
# Usage: sh scripts/rebuild.sh [--fetch] [--no-app]
#   --fetch   also download missing media (slow)
#   --no-app  skip `npm run build` (also SKIP_APP=1). Use it on the Mac while the owner's dev server owns
#             app/node_modules; build and test the app in a clean copy instead (docs/HOW-TO-RUN.md, "Cloud tests").
set -e
cd "$(dirname "$0")/.."
FETCH=0; APP=1
for a in "$@"; do case "$a" in --fetch) FETCH=1;; --no-app) APP=0;; *) echo "unknown option $a"; exit 2;; esac; done
[ "${SKIP_APP:-0}" = 1 ] && APP=0
# The project venv (requirements.txt), when it exists and works on this machine (a venv made on macOS does not run in a
# Linux VM that mounts the same folder; the system python3 is used there if it has the libraries).
if [ -x .venv/bin/python3 ] && .venv/bin/python3 -c 'import shapely' 2>/dev/null; then
  PATH="$PWD/.venv/bin:$PATH"; export PATH; echo "using .venv ($(python3 -V 2>&1))"
fi
python3 -c 'import shapely, pyproj, numpy' || { echo "python3 needs shapely, pyproj and numpy: see requirements.txt"; exit 1; }

python3 scripts/merge_candidates.py          # assets/candidates/*.jsonl -> assets/manifest.jsonl
[ "$FETCH" = 1 ] && python3 scripts/fetch_assets.py   # download missing files, make derivatives
python3 scripts/merge_catalog.py             # catalog, timeline, rights review, data/all-series.csv
python3 scripts/data_dictionary.py           # research/data/DICTIONARY.md
python3 scripts/inventory.py                 # catalog/INVENTORY.md
python3 gis/build_segments.py                # gis/streetcar-segments.geojson (needs shapely)
# atlas/dist/atlas.json + report.md (docs/DATA-MODEL.md). Fails on schema errors, including (GOAL-4) a segment, place or
# route without a summary in atlas/entities/summaries.csv or one over 300 characters, an event without a headline or with
# one over 80 characters, an unknown `checked` value, and a place estimate without date_basis.
python3 scripts/build_atlas.py >/dev/null
python3 scripts/build_schematic.py >/dev/null  # atlas/dist/schematic.json (gis/schematic-params.json)
python3 gis/test_geometry_lint.py >/dev/null || { echo "geometry lint self-test failed"; exit 1; }
python3 scripts/check_model.py               # model guard (GOAL-2 E1, GOAL-3 A1); non-zero exit on failure
python3 scripts/build_site.py >/dev/null     # site/atlas.html (time map + evidence panel; the Leaflet fallback)
if python3 -c 'import trimesh' 2>/dev/null; then python3 models/check_models.py >/dev/null || { echo 'models: check failed'; exit 1; }; else echo 'note: trimesh not installed; skipped models/check_models.py'; fi
# Inputs of the app data step that no step here regenerates. The topo JSONs and their overlays come from
# gis/topo/warp_topo.py (run by hand when an edition is re-warped: it needs rasterio and the masters in media/local);
# gis/draw-params.json (rounded corners) and gis/day-params.json (the Day view) are edited by hand, each figure with a basis.
python3 - <<'PY'
import glob, json, os, sys
bad = []
for f in ('gis/draw-params.json', 'gis/day-params.json'):
    try: json.load(open(f))
    except Exception as e: bad.append(f'{f}: {e}')
tj = sorted(glob.glob('gis/topo/usgs-topo-*.json'))
if not tj: bad.append('gis/topo: no usgs-topo-*.json')
for g in tj:
    m = json.load(open(g))
    files = [m['file']] if 'file' in m else [t['file'] for t in m.get('tiles', [])]
    if not files: bad.append(f'{g}: neither file nor tiles')
    bad += [f'{g}: overlay {x} missing' for x in files if not os.path.exists(x)]
if bad: sys.exit('app data inputs: ' + '; '.join(bad))
print(f'app data inputs ok: {len(tj)} topo editions, draw-params, day-params')
PY
# app/public/: atlas.json with the drawn (rounded) track from gis/fillet.py and its 2% length check, draw.json,
# day-params.json (refuses a figure without a basis), roads, layers (topo box and gaps), media, models, the Leaflet page
python3 scripts/build_app_data.py >/dev/null
python3 app/tests/check_types.py app/public/data/atlas.json >/dev/null  # bundle matches app/src/data/types.ts
if [ "$APP" = 0 ]; then
  echo "note: --no-app; skipped building app/ (site/atlas.html is still built)"
elif command -v npm >/dev/null 2>&1; then          # the app (docs/GOAL-2.md F5): Vite + TypeScript -> app/dist/
  ( cd app && { [ -d node_modules ] || npm ci --no-audit --no-fund >/dev/null; } && npm run build >/dev/null ) || { echo "app build failed"; exit 1; }
  echo "app/dist built"
else
  echo "note: npm not found; skipped building app/ (site/atlas.html is still built)"
fi
python3 scripts/audit.py                     # catalog/audit-report.md; non-zero exit on errors
