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
python3 scripts/check_model.py               # model guard (docs/GOAL-2.md E1); non-zero exit on failure
python3 scripts/build_site.py >/dev/null     # site/atlas.html (time map + evidence panel)
python3 scripts/audit.py                     # catalog/audit-report.md; non-zero exit on errors
