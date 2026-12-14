# Colorado Springs Passenger Rail: A Visual History

Sources for a visual history of passenger rail service in Colorado Springs, Colorado City and Manitou Springs. It covers every mode, from the Denver & Rio Grande's arrival in 1871 to the last regularly scheduled passenger service:

- Intercity steam and diesel railroads: D&RG/D&RGW, Santa Fe, Rock Island, Colorado & Southern / Fort Worth & Denver
- Mountain railroads: Colorado Midland, Midland Terminal, and the Colorado Springs & Cripple Creek District "Short Line"
- Horsecars, streetcars and the Colorado Springs & Interurban Railway (1887–1932)
- The Manitou Incline, the Pikes Peak cog railway and other inclines
- Stations, shops and infrastructure
- People and urban context

## Status

**Source gathering is substantially complete for what can be found online.**

| What | Where | Count |
|---|---|---|
| Catalogued sources (links and metadata) | `catalog/all-sources.jsonl` / `.csv` | 1,432 unique records |
| Downloaded files | `assets/manifest.jsonl` | 972 (284 committed public domain, 688 local) |
| Numeric values read from sources | `research/data/all-series.csv` | 1,500 values in 497 series |
| Dated timeline events | `research/00-master-timeline.md` | ~1,200 |
| Dated track/line events | `research/track-events/all-track-events.csv` | 335, each with a check status (295 read on the page) |

Generated overviews: `catalog/INVENTORY.md` (holdings by area, decade and rights), `catalog/audit-report.md` (integrity check), `research/data/DICTIONARY.md` (every data series), `research/INDEX.md` (every research note).

What's still missing, and why, is in `GAPS.md`. Mostly it's paper-only material: newspapers, company records, the 1919 system map, NARA valuation maps and oral histories.

## Key documents

| File | Purpose |
|---|---|
| `FINDINGS.md` | What is established, conflicts between sources, open questions |
| `GAPS.md` | Gaps audit, updated after each research phase |
| `USER-TODO.md` | Owner decisions, owner errands (sign-in, visits, purchases, with draft request emails) and the research queue |
| `docs/HOW-TO-RUN.md` | Set up, rebuild, test (cloud), publish |
| `docs/STATUS.md` | Goal checks (met or blocked, with evidence) and session notes |
| `LEGWORK.md` | Full checklist of in-person visits, requests and manual searches |
| `MODELING.md` | Drawings and dimensions available for 3D work |
| `SCHEMA.md` | Catalog and asset record schemas |
| `AGENT_BRIEF.md` | The brief the research agents worked from (all phases) |

## Repository map

| Path | Contents |
|---|---|
| `research/NN-*.md` | Notes for each research area: overview, dated timeline with confidence, entities, conflicts, reconstruction notes (index: `research/INDEX.md`) |
| `research/data/` | Numeric series, one CSV per area (`series,place,year,value,unit,source_url,source_page_or_table,notes`), merged into `all-series.csv` |
| `research/track-events/` | Dated line/segment events for track maps |
| `research/interp/` | Early interpretation drafts (1909 network reading, streetcar chronology) |
| `research/directories/`, `research/harvest/` | Directory excerpts; raw harvest lists kept for provenance |
| `catalog/NN-*.jsonl` | Source records per area; merged into `catalog/all-sources.*` |
| `assets/candidates/` | File URLs found by research; merged into `assets/manifest.jsonl` |
| `media/public/` | Committed public-domain files (see below) |
| `media/local/` | Ignored local copies; re-fetchable from the manifest |
| `gis/` | Segment tables, builder, streetcar segments GeoJSON, TIGER street base, overrides and traced rails, topo warps (`gis/topo/`), Sanborn georeferencing (`gis/georef/`), drawing and Day-view parameters (`draw-params.json`, `day-params.json`) (see `gis/README.md`) |
| `atlas/` | Entities, links and claims compiled by `scripts/build_atlas.py` into `atlas/dist/` (docs/DATA-MODEL.md) |
| `app/` | The interactive atlas (Vite, TypeScript, React, MapLibre GL) and its tests (`app/tests/`) |
| `models/` | 3D models built by script from sourced parameters (hidden in the app for now) |
| `site/` | The Leaflet prototype (`site/atlas.html`), shipped as the app's fallback |
| `scripts/` | Pipeline (below) |

## Rebuilding

Full steps, in order, with the cloud test procedure and publishing: [docs/HOW-TO-RUN.md](docs/HOW-TO-RUN.md). In short:

```sh
git config core.hooksPath .githooks   # enable the media guard once after cloning
/opt/homebrew/bin/python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt   # once
sh scripts/rebuild.sh                 # regenerate every derived file and run the audit (uses .venv when it works)
sh scripts/rebuild.sh --no-app        # the same without `npm run build` (while a dev server owns app/node_modules)
sh scripts/rebuild.sh --fetch         # also download missing media (local copies included)
sh scripts/deploy.sh                  # build the last commit in a clean worktree and deploy it (Cloudflare Worker)
```

`fetch_assets.py --dry-run` shows what would be downloaded. `promote_assets.py` moves selected public-domain local files to `media/public/` as derivatives. `resolve_dpl.py` and the browser notes in `research/harvest/` document how DPL items were resolved.

## Licences

The licence depends on the kind of file. `LICENSE` has the details, `LICENSE-DATA` and `LICENSE-NOTES` summarise the data and notes licences, and the full texts are in `LICENSES/`.

| What | Licence | Why |
|---|---|---|
| Code (`.py`, `.ts`/`.tsx`, `.js`, `.css`, `.html`, `.sh`, build config) | MIT (`LICENSES/MIT.txt`) | Standard and permissive |
| Data (`.csv`, `.json`, `.jsonl`, `.geojson`: geometry, dates, timetables, catalog, manifest, model definitions) | CC0 1.0 (`LICENSE-DATA`) | So OpenHistoricalMap and Wikidata, which accept only CC0, can take the routes and dates |
| Writing and images (`.md` research notes, screenshots, renders) | CC BY 4.0 (`LICENSE-NOTES`) | Free reuse with credit |
| Historical media in `media/public/` | Public domain in the United States | The basis for each file is recorded in `assets/manifest.jsonl` (`pd_basis`, `pd_evidence`) |

Quotations from other sources, in the notes or in data fields, are not covered by these licences (the CC0 dedication excludes them): they remain their rights holders' property and are quoted for research and criticism.

Third-party fonts and libraries keep their own licences: League Gothic and News Cycle (SIL Open Font License 1.1), Leaflet (BSD-2-Clause), MapLibre GL JS (BSD-3-Clause), three.js (MIT) and React (MIT). The built site serves their texts in `licenses/` (`THIRD-PARTY-NOTICES.txt` has them all), linked from the About dialog.

Corrections are welcome as GitHub issues: every item in the atlas has a "Report a correction" link that opens a prefilled form (`.github/ISSUE_TEMPLATE/correction.yml`).

## Media: what gets committed

| Path | In git? | What goes there |
|---|---|---|
| `media/public/<area>/` | **yes** | Files confirmed public domain (see the bases below): JPEG derivatives for images, original PDFs up to 15 MB (whole-volume reference PDFs stay in media/local/ with `keep_local`) |
| `media/local/<area>/` | no (ignored) | Local working copies of everything else: permission-required, reference-only, unknown, CC BY-NC |
| `media/local/pd-masters/` | no (ignored) | Full-resolution public-domain masters: every JP2/TIFF, plus any other image over 8 MB. A JPEG derivative (quality 85, long edge 6000 px; about 2.5 MB per Sanborn sheet) is committed in `media/public/` in its place. Run `scripts/make_derivatives.py`, which `fetch_assets.py` also calls automatically |
| `assets/manifest.jsonl` | **yes** | One record per downloaded file, committed or not: source page, download URL, holder, creator, dates, rights statement, PD basis and evidence, sha256, size, local path |
| `assets/candidates/` | **yes** | File URLs found by research, waiting to be merged into the manifest |

A file is committed only if its manifest record has a `pd_basis` from this list, plus `pd_evidence` quoting the page that supports it:

- `us-federal-gov-work`: HABS/HAER, USGS, NPS, NARA
- `published-before-1931`: published in the US before 1931, which makes it public domain as of 2026
- `cc0`
- `public-domain-mark`
- `loc-no-known-restrictions`: the Library of Congress rights statement "No known restrictions on publication"

Old but unpublished photographs, and items labeled "copyright not evaluated" (CNE) or "educational use only", stay local until a person reviews them. So do CC BY / BY-SA items: they could be committed with attribution, but they are not public domain.

A pre-commit hook (`.githooks/pre-commit`, running `scripts/check_public_media.py`) blocks commits of anything under `media/` that the manifest doesn't support, and any file over 95 MB. Enable it after cloning:

```sh
git config core.hooksPath .githooks
```

Because the manifest records every file's source URL and sha256, the ignored local copies can be rebuilt on another machine:

```sh
python3 scripts/fetch_assets.py            # downloads whatever is missing
python3 scripts/fetch_assets.py --dry-run
```

## Provenance and usage tiers

Every catalog record carries provenance fields (creator, creation and publication dates, holder, call number, rights statement and URL, credit line) and a `usage_tier`:

| Tier | Meaning | What we can do |
|---|---|---|
| `include` | Public domain, CC0, "No known restrictions", a reuse-permitting CC license, a US government work, or published in the US before 1931 | Reproduce it in the project, with credit |
| `include-with-permission` | Probably reusable, but the holder asks for permission or a fee, or the license is non-commercial | Request permission, or use under the license terms |
| `reference-only` | In copyright, or rights reserved | Cite, summarize, or briefly quote it, and link to it |
| `unknown` | Rights or date not established | Research further before using |

`scripts/merge_catalog.py` writes `catalog/rights-review.csv`, which lists records whose tier looks inconsistent with their dates or rights statement. Examples: a work published before 1931 marked reference-only, or an `include` record with no open license.

The tiers are a working heuristic, not legal advice. Unpublished photos and negatives follow different rules from published works (in the US, life of the author plus 70 years, or 120 years from creation if the author is unknown). For those, and for anything going into a commercial product, confirm with the holder first.

## Caveats

- AI research agents compiled this first pass. Treat each claim's `Confidence` as a starting point, and check high-stakes facts against the primary source before using them.
- Rights vary. Many PPLD and DPL items are marked for educational use only (`InC-EDU`). Library of Congress and Detroit Publishing items are mostly unrestricted. Check each item before republishing it.

## Interactive atlas
Plan and what exists: [docs/PLAN.md](docs/PLAN.md). Data model: [docs/DATA-MODEL.md](docs/DATA-MODEL.md). Running and testing: [docs/HOW-TO-RUN.md](docs/HOW-TO-RUN.md).

The app is in `app/` (Vite, TypeScript, React, MapLibre GL; three.js for 3D models, which are hidden for now). Views: the time **map**; panel tabs **Events**, **Data**, **Routes** (with the **schematic**), **Ride**, **Here** (field mode) and **Day** (one day with moving trains and streetcars); the full **Timeline**; **About**. Every view state has a deep link (list in docs/PLAN.md). The map needs WebGL; without it the app switches to `atlas-leaflet.html`, the Leaflet map built from the same data.

`sh scripts/rebuild.sh` builds the data bundle (`atlas/dist/`), copies it into `app/public/` and, when Node is installed and `--no-app` is not given, builds `app/dist/`. Locally: `cd app && npm run preview` (serves app/dist at http://localhost:4173) or `npm run dev`.

**Tests** (Python with Playwright and Chromium; run in a clean copy, see docs/HOW-TO-RUN.md):
```sh
python3 app/tests/check_types.py app/public/data/atlas.json        # bundle matches app/src/data/types.ts (run by rebuild.sh)
python3 app/tests/parity.py app/dist                               # every view; calls timeline_checks, corners_checks, reader_text_checks
python3 app/tests/prototype_smoke.py app/dist atlas-leaflet.html   # the Leaflet fallback, five sample years
python3 gis/test_geometry_lint.py                                  # the geometry lint catches seeded faults (run by rebuild.sh)
```
`scripts/check_model.py` (run by every rebuild) guards the model: links, dates, islands, length checks against the 1891, 1903 and PUC 1926-30 mileage, routes against their dates, and the geometry lint.
