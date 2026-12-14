# How to run, rebuild, test and publish

Everything here runs from the repo root. The pipeline is Python; the app is Node (Vite). For what each file means see [DATA-MODEL.md](DATA-MODEL.md); for what the app does see [PLAN.md](PLAN.md).

## 1. Python environment (once per machine)
`requirements.txt` pins the libraries the scripts use (numpy, pillow, pillow_heif, playwright, pyproj, rasterio, shapely, trimesh).
```sh
/opt/homebrew/bin/python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium        # only where the browser tests run
. .venv/bin/activate                          # or call .venv/bin/python3 directly
```
`.venv/` is git-ignored. `scripts/rebuild.sh` and `scripts/deploy.sh` put `.venv/bin` first on the PATH when the venv works on the machine. A venv made on macOS does not run in a Linux VM that mounts the same folder; there the system `python3` is used if it has shapely, pyproj and numpy (rebuild.sh stops with a message if it does not). `trimesh` is optional: without it `models/check_models.py` is skipped with a note. `rasterio` is needed only to re-warp a topo edition (`gis/topo/warp_topo.py`).

Enable the media guard once after cloning: `git config core.hooksPath .githooks`.

## 2. Rebuild (`sh scripts/rebuild.sh [--fetch] [--no-app]`)
The script runs these steps in order and stops at the first failure (`set -e`):

| # | Step | Writes | Fails on |
|---|---|---|---|
| 1 | `scripts/merge_candidates.py` | `assets/manifest.jsonl` (keeps existing records and their fields) | |
| 2 | `scripts/fetch_assets.py` (only with `--fetch`) | missing media, derivatives | |
| 3 | `scripts/merge_catalog.py` | catalog, timeline, rights review, `research/data/all-series.csv` | |
| 4 | `scripts/data_dictionary.py` | `research/data/DICTIONARY.md` | |
| 5 | `scripts/inventory.py` | `catalog/INVENTORY.md` | |
| 6 | `gis/build_segments.py` | `gis/streetcar-segments.geojson` (segments.csv, steam-segments.csv, `gis/overrides/`, `gis/rails/`) | |
| 7 | `scripts/build_atlas.py` | `atlas/dist/atlas.json`, `report.md` | schema errors, including a segment, place or route without a summary in `atlas/entities/summaries.csv` or one over 300 characters, an event without a headline (or over 80 characters), an unknown `checked` value, a place estimate without `date_basis` |
| 8 | `scripts/build_schematic.py` | `atlas/dist/schematic.json` | |
| 9 | `gis/test_geometry_lint.py` | | the lint missing a seeded fault |
| 10 | `scripts/check_model.py` | | any failure: links, dates, islands, mileage targets, routes, geometry lint |
| 11 | `scripts/build_site.py` | `site/atlas.html` (Leaflet fallback) | |
| 12 | `models/check_models.py` (if trimesh) | | a model part without provenance |
| 13 | input check (inline) | | `gis/draw-params.json` or `gis/day-params.json` not valid JSON; no `gis/topo/usgs-topo-*.json`; an overlay file (`file`, or each of `tiles`) missing |
| 14 | `scripts/build_app_data.py` | `app/public/` (git-ignored): atlas.json with the drawn track (corners rounded by `gis/fillet.py` from `gis/draw-params.json`, 2% length check), `draw.json`, `day-params.json`, roads, `layers.json` (topo box and gaps), overlays, media, models, `atlas-leaflet.html` | a corner rounding that changes a length by more than 2%; a Day-view figure without a basis |
| 15 | `app/tests/check_types.py` | | the bundle not matching `app/src/data/types.ts` |
| 16 | `npm run build` in `app/` (skipped with `--no-app` or `SKIP_APP=1`, or without npm) | `app/dist/` | TypeScript or Vite errors |
| 17 | `scripts/audit.py` | `catalog/audit-report.md` | audit errors (warnings do not fail). In a clean checkout without `media/local` (CI, the deploy worktree) the downloaded files kept only there are counted in a note instead of failing |

Inputs no step regenerates: the topo JSONs and overlays (`gis/topo/warp_topo.py`, run by hand after re-warping an edition), `gis/draw-params.json`, `gis/day-params.json`, `gis/schematic-params.json`, `gis/street-years.json` (`gis/date_streets.py`).

**On the owner's Mac, use `--no-app`** whenever the owner's dev server owns `app/node_modules`: never run `npm` there (no `npm ci`, no `npm install`, no `npm run build`). Build and test the app in a clean copy instead (section 3).

The steps can also be run one by one with the same commands, in the same order (each reads only what the steps above it wrote). The whole script with `--no-app` takes a few seconds.

## 3. Cloud tests (a clean copy of the app)
The Mac VM has no Playwright; the cloud workspace has headless Chromium. Build and test there:
1. On the Mac, after `sh scripts/rebuild.sh --no-app`, pack the app without its local folders:
   ```sh
   tar czf media/local/work/<lane>/app-src.tgz --exclude=app/node_modules --exclude=app/dist --exclude=app/.impeccable \
       --exclude='app/public/overlays/*.jpg' app
   ```
   (`app/public/` is included: it holds the data bundle built by step 14.)
2. Stage the archive into the cloud workspace and unpack it in a new, empty folder.
3. `cd app && npm ci && npm run build`.
4. Run the tests against `dist`:
   ```sh
   python3 tests/parity.py dist                                   # every view; also runs timeline, corners and reader-text checks
   python3 tests/prototype_smoke.py dist atlas-leaflet.html <leaflet-dist>   # Leaflet fallback, five years
   ```
   `<leaflet-dist>` is a local `leaflet/dist` folder (`npm i leaflet@1.9` in a scratch folder), because the page loads Leaflet from cdnjs. Chromium needs `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader` for WebGL. One command runs them all: `cd app && tests/run_all.sh [<leaflet-dist>]` (GOAL-4 E2: npm ci if needed, build, check_types, parity with its timeline, corners, reader-text and GOAL-4 checks, the GOAL-5 launch checks `tests/launch_checks.py` (open data, "Cite this", 404 page, robots.txt, sitemap.xml, canonical link, a title per view, landmarks, image alt text), the WebKit run, the axe-core accessibility run and the Leaflet smoke test; one summary line per suite, non-zero exit on any failure).
5. Bring results back as files under `media/local/work/<lane>/`; never copy `node_modules` back to the Mac.

## 4. Publish the private artifact
The app is published as a private claude.ai artifact (slug `86ec57df-5bec-4445-9fa5-f604c8e096ec`, "Colorado Springs passenger rail atlas, 1871–1971"), only after the tests in section 3 pass:
1. `get_artifact` for the current version id (`base_version`) and read mode.
2. Publish the files of the tested `app/dist` (index.html, assets, data, overlays, media, `atlas-leaflet.html`) with `publish_files`, giving the slug and `base_version`; keep it private (do not change sharing).
3. Record the new version id in `docs/STATUS.md`.
In the artifact viewer, hash deep links do not carry across the claude.ai URL; they work on any static host. `scripts/deploy.sh` is the alternative: it builds the last commit in a clean worktree and deploys to the Cloudflare Worker `cos-rail-atlas` (needs `npx wrangler login`; never from uncommitted work).

## 5. Link preview card and `SITE_URL`
Link-preview crawlers need absolute URLs. The build reads an optional `SITE_URL` (environment variable, or `{"SITE_URL": "https://…"}` in `app/site.json`): with it, `og:url` and `og:image` are absolute; without it they are relative, which most crawlers ignore. **Set `SITE_URL` to the public address before a public launch** and rebuild; the public address is not yet decided. The card image (1200 × 630, under 300 KB, `app/public/preview-card.jpg`) is generated from the app itself (GOAL-4 D7): in the cloud, `python3 scripts/build_preview_card.py app/dist`, then build again.

## 6. What not to commit
`media/local/`, `.venv/`, `app/node_modules`, `app/dist`, `app/public/` (generated), `atlas/dist/`, agent settings folders (`.agent/`, `.agents/`, `.claude/`, `.codex/`, `.gemini/`), `app/.impeccable/review/` and test screenshots (`app/tests/*.png`) are ignored. Only public-domain media go under `media/public/`; the pre-commit hook (`scripts/check_public_media.py`) enforces it.

## 7. Continuous integration (`.github/workflows/ci.yml`)
On every push and pull request, once the repository is on GitHub. Two jobs, no deploy step and no secrets:
- **build-and-test** (Ubuntu 24.04): Python 3.12 venv from `requirements.txt`; `sh scripts/rebuild.sh --no-app` (a checkout has no `media/local`: every step reads committed files, and the audit counts the media/local-only files in a note); `python3 scripts/check_public_media.py --all` (every tracked file, not only staged ones); `playwright install --with-deps chromium webkit`; `bash app/tests/run_all.sh` (Chromium with SwiftShader WebGL, then WebKit). The per-suite logs are kept as the `test-logs` artifact.
- **withheld-guard**: `python3 scripts/check_withheld.py --history` fails if a file withheld at the 2026-12-14 history rewrite (the seven 1910 D&RG employee-timetable images) or a removed search snippet reappears, in the tree or in any commit. `scripts/withheld-guard.json` pins them by id and hash only, never by content.

To try the steps before pushing: clone the repository into an empty folder (no `media/local`), then run the same commands.

## 8. Open data (`data/open/`)
`scripts/build_app_data.py` writes `app/public/data/open/`: `lines.geojson` (the research geometry, not the rounded drawing), `places.geojson`, `events.csv`, `routes.csv`, `sources.csv` and `README.txt` (fields, date forms, check values, licences: CC0, quotations excluded). The build stops if they pass 5 MB. The About dialog and the timeline's footer link them; `app/tests/launch_checks.py` validates them (parsing, headers, ids resolve, research geometry, size).

## 9. Check the deployed site (`sh scripts/check_live.sh <url> [--dist <dir>]`)
After a deploy, from any machine with `curl` and `python3`:
```sh
sh scripts/check_live.sh https://cos-rail-atlas.rollett.org/                    # is everything served?
sh scripts/check_live.sh https://cos-rail-atlas.rollett.org/ --dist app/dist    # and is it this build, byte for byte?
```
It fetches the home page, every hashed asset it names (and the chunks those load), `preview-card.jpg`, the data files (with `--dist`: every file under `dist/data`, open data included; without: the files the app loads and the open-data files), ten media files (with `--dist`: spread over `dist/media`; without: five photos and their thumbnails from the served `photos.json`), `robots.txt`, `sitemap.xml`, a missing path (which must answer 404, with `dist/404.html` when `--dist` is given) and the canonical link. One line per file: `ok`, `MISS` (not served, or a wrong status) or `DIFF` (served, but not the same bytes as `--dist`). The exit status is non-zero on any `MISS` or `DIFF`. Use `--dist` only with a build of the deployed commit: `scripts/deploy.sh` runs this check itself against its own build right after deploying; by hand, build that commit in a clean clone (`sh scripts/rebuild.sh`) and pass its `app/dist`. Cloudflare's managed robots.txt may put its content-signal comments in front of the site's own file, so `robots.txt` passes when it contains every line of the built one.

