#!/usr/bin/env bash
# A TEST build with FEATURES.models switched on (the published build keeps it off; GOAL-5 D2 and tests/model_checks.py
# check the 3D viewer in it): tests/models_on_build.sh <out-dir>. Copies the app source to a scratch folder (node_modules
# linked), sets models: true in src/features.ts there, and builds into <out-dir>. The real source is not changed.
set -eu
cd "$(dirname "$0")/.."
OUT=$(realpath -m "$1"); W=$(mktemp -d)
cp -r index.html package.json vite.config.ts tsconfig.json src public "$W"/
for f in site.json wrangler.jsonc; do [ -f "$f" ] && cp "$f" "$W"/; done
ln -s "$PWD/node_modules" "$W/node_modules"
sed -i.bak 's/models: false/models: true/' "$W/src/features.ts" && rm -f "$W/src/features.ts.bak"
grep -q 'models: true' "$W/src/features.ts"
(cd "$W" && npx vite build >/dev/null)
rm -rf "$OUT"; mkdir -p "$(dirname "$OUT")"; mv "$W/dist" "$OUT"
rm -rf "$W"
echo "$OUT"
