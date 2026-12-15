#!/usr/bin/env bash
# One command for the cloud tests (GOAL-4 E2). Run from app/ in the cloud workspace (never on the Mac: no npm there).
#   tests/run_all.sh [leaflet-dist]      leaflet-dist: a local leaflet/dist folder for the Leaflet smoke test
#                                        (or LEAFLET_DIST; default: npm i leaflet@1.9 into a scratch folder)
# Steps: npm ci (when node_modules is missing), npm run build, check_types, parity.py dist (which also runs the timeline,
# corners, reader-text and GOAL-4 checks), the GOAL-5 launch checks (open data, Cite this, site basics), the WebKit run,
# the guided-story checks (GOAL-5 B3), the GOAL-5 C3/D1/D2 app checks (with a 3D-on test build), the axe-core accessibility run and the Leaflet smoke test.
# Prints one summary line per suite and exits non-zero if any suite fails.
set -u
cd "$(dirname "$0")/.."
LOG=$(mktemp -d); FAIL=0; SUM=()
step() { local name=$1; shift; if "$@" >"$LOG/$name.log" 2>&1; then SUM+=("PASS $name: $(tail -n 1 "$LOG/$name.log")"); else FAIL=1; SUM+=("FAIL $name: $(grep -m 3 '^FAIL' "$LOG/$name.log" | tr '\n' ' ' | cut -c1-300) | $(tail -n 1 "$LOG/$name.log")"); fi; }
[ -d node_modules ] || npm ci >"$LOG/npm-ci.log" 2>&1 || { echo "FAIL npm ci (see $LOG/npm-ci.log)"; exit 1; }
step build npm run build
if [ ! -f dist/index.html ]; then printf '%s\n' "${SUM[@]}"; exit 1; fi
step check_types python3 tests/check_types.py dist/data/atlas.json
step parity python3 tests/parity.py dist
# per-suite lines from the parity run (its checks are named by suite)
for p in 'TIMELINE' 'CORNERS\|LOOPS' 'GOAL-4 A' 'GOAL-4 [CD]' 'DAYMOVE\|Day:'; do
  n=$(grep -c "^PASS .*\($p\)" "$LOG/parity.log"); f=$(grep -c "^FAIL .*\($p\)" "$LOG/parity.log"); SUM+=("  parity [$p]: $n passed, $f failed")
done
[ -f tests/launch_checks.py ] && step launch python3 tests/launch_checks.py dist   # GOAL-5 A4 open data, Cite this; A5 site basics
[ -f tests/story_checks.py ] && step stories python3 tests/story_checks.py dist   # GOAL-5 B1/B3 guided stories
# GOAL-5 C3 (era geometry, Sanborn track), D1 (timeline map pane), D2 (3D consistency): D2's viewer part and the 3D viewer
# checks (tests/model_checks.py) run on a TEST build with the 3D switch on (tests/models_on_build.sh; the published build keeps it off)
if [ -f tests/goal5_app_checks.py ]; then
  MD="$LOG/dist-models"
  step models_on_build bash tests/models_on_build.sh "$MD"
  if [ -f "$MD/index.html" ]; then step goal5_app python3 tests/goal5_app_checks.py dist --models="$MD"; step models_viewer python3 tests/model_checks.py "$MD" "$LOG/model-shots"
  else step goal5_app python3 tests/goal5_app_checks.py dist; fi
fi
[ -f tests/webkit_checks.py ] && step webkit python3 tests/webkit_checks.py dist
[ -f tests/a11y_axe.py ] && step axe python3 tests/a11y_axe.py dist
LEAF=${1:-${LEAFLET_DIST:-}}
if [ -z "$LEAF" ]; then
  S=$(mktemp -d); (cd "$S" && npm i --silent leaflet@1.9 >/dev/null 2>&1); LEAF="$S/node_modules/leaflet/dist"
fi
step leaflet_smoke python3 tests/prototype_smoke.py dist atlas-leaflet.html "$LEAF"
printf '%s\n' "${SUM[@]}"
echo "logs: $LOG"
exit $FAIL
