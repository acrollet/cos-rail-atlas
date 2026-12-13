#!/bin/sh
# Rebuild every generated file from the committed inputs, in dependency order.
# Usage: sh scripts/rebuild.sh [--fetch]   (--fetch also downloads missing media; slow)
set -e
cd "$(dirname "$0")/.."
python3 scripts/merge_candidates.py          # assets/candidates/*.jsonl -> assets/manifest.jsonl
[ "$1" = "--fetch" ] && python3 scripts/fetch_assets.py   # download missing files, make derivatives
python3 scripts/merge_catalog.py             # catalog, timeline, rights review, data/all-series.csv
python3 scripts/data_dictionary.py           # research/data/DICTIONARY.md
python3 scripts/inventory.py                 # catalog/INVENTORY.md
python3 gis/build_segments.py                # gis/streetcar-segments.geojson (needs shapely)
python3 scripts/build_atlas.py >/dev/null    # atlas/dist/atlas.json + report.md (docs/DATA-MODEL.md)
python3 scripts/build_schematic.py >/dev/null  # atlas/dist/schematic.json (GOAL-3 C2)
python3 gis/test_geometry_lint.py >/dev/null || { echo "geometry lint self-test failed"; exit 1; }
python3 scripts/check_model.py               # model guard (GOAL-2 E1, GOAL-3 A1); non-zero exit on failure
python3 scripts/build_site.py >/dev/null     # site/atlas.html (time map + evidence panel)
if python3 -c 'import trimesh' 2>/dev/null; then python3 models/check_models.py >/dev/null || { echo 'models: check failed'; exit 1; }; else echo 'note: trimesh not installed; skipped models/check_models.py'; fi
python3 scripts/build_app_data.py >/dev/null # app/public/: atlas.json, roads, layers, media, models (git-ignored)
python3 app/tests/check_types.py app/public/data/atlas.json >/dev/null  # bundle matches app/src/data/types.ts
if command -v npm >/dev/null 2>&1; then          # the new app (docs/GOAL-2.md F5): Vite + TypeScript -> app/dist/
  ( cd app && { [ -d node_modules ] || npm ci --no-audit --no-fund >/dev/null; } && npm run build >/dev/null ) || { echo "app build failed"; exit 1; }
  echo "app/dist built"
else
  echo "note: npm not found; skipped building app/ (site/atlas.html is still built)"
fi
python3 scripts/audit.py                     # catalog/audit-report.md; non-zero exit on errors
