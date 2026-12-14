#!/bin/sh
# Build the atlas app from the last commit (HEAD) in a clean temporary worktree and deploy
# it to Cloudflare (Worker "cos-rail-atlas", static assets only). Uncommitted work in this
# checkout is never deployed.
# Needs: the project venv (.venv, from requirements.txt; PYTHON_BIN_DIR overrides it),
# npm, and `npx wrangler login` with Workers access.
# Usage: sh scripts/deploy.sh [--dry-run]
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
REV="$(git -C "$ROOT" rev-parse --short HEAD)"
WT="$(mktemp -d)/deploy-$REV"
PYTHON_BIN_DIR="${PYTHON_BIN_DIR:-$ROOT/.venv/bin}"
[ -d "$PYTHON_BIN_DIR" ] && PATH="$PYTHON_BIN_DIR:$PATH"
python3 -c 'import shapely, pyproj' || { echo "python3 needs shapely and pyproj: see requirements.txt"; exit 1; }
git -C "$ROOT" worktree add --quiet --detach "$WT" HEAD
trap 'git -C "$ROOT" worktree remove --force "$WT"' EXIT
echo "building $REV in $WT"
# rebuild.sh ends with the audit, which reports media/local files missing in a fresh
# checkout; that is expected, so its exit status is not used. The app build is checked below.
( cd "$WT" && sh scripts/rebuild.sh >"$WT.log" 2>&1 ) || true
[ -f "$WT/app/dist/index.html" ] || { echo "app build failed; see $WT.log"; exit 1; }
echo "built $(find "$WT/app/dist" -type f | wc -l | tr -d ' ') files"
# link-preview check: the card must be in the build and the preview tags must use absolute URLs
D="$WT/app/dist"
[ -s "$D/preview-card.jpg" ] || { echo "preview-card.jpg missing from the build"; exit 1; }
OGI="$(grep -o '<meta property="og:image" content="[^"]*"' "$D/index.html" | sed 's/.*content="//; s/"$//')"
OGU="$(grep -o '<meta property="og:url" content="[^"]*"' "$D/index.html" | sed 's/.*content="//; s/"$//')"
case "$OGI" in https://*/preview-card.jpg) ;; *) echo "og:image is not an absolute URL to preview-card.jpg: '$OGI' (set SITE_URL in app/site.json)"; exit 1;; esac
case "$OGU" in https://*) ;; *) echo "og:url is not absolute: '$OGU' (set SITE_URL in app/site.json)"; exit 1;; esac
echo "preview tags ok: $OGI"
# site basics (GOAL-5 A5) and the open-data downloads (A4) must be in the build
for f in 404.html robots.txt sitemap.xml data/open/README.txt data/open/lines.geojson data/open/places.geojson \
         data/open/events.csv data/open/routes.csv data/open/sources.csv; do
  [ -s "$D/$f" ] || { echo "$f missing from the build"; exit 1; }
done
grep -q "<loc>$OGU</loc>" "$D/sitemap.xml" || { echo "sitemap.xml does not list $OGU"; exit 1; }
grep -q "<link rel=\"canonical\" href=\"$OGU\">" "$D/index.html" || { echo "index.html has no canonical link to $OGU"; exit 1; }
if grep -l 'claude:search' "$D"/*.html >/dev/null 2>&1; then echo "a page still carries the claude:search meta"; exit 1; fi
echo "site basics ok: 404.html, robots.txt, sitemap.xml, canonical link, open data"
[ "$1" = "--dry-run" ] && { echo "dry run: not deploying"; exit 0; }
( cd "$WT/app" && npx -y wrangler@4 deploy --message "$REV" )
# then check the live site against this build, byte for byte (docs/HOW-TO-RUN.md section 9; GOAL-5 A6)
sleep 10
sh "$ROOT/scripts/check_live.sh" "$OGU" --dist "$D" || { echo "deployed $REV, but the live check found problems (above)"; exit 1; }
