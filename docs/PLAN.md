# Interactive atlas: plan

Goal: a web app for exploring passenger rail in Colorado Springs, Colorado City and Manitou, 1871–1971. Desktop first; a phone "field mode" later. Every view reads one evidence-backed dataset (see [DATA-MODEL.md](DATA-MODEL.md)), so new sources are added as data, not code.

## Views
| View | What it does | Phase |
|---|---|---|
| Time map | 2D map with one time slider; base layers USGS historical topo, NAIP aerial, Sanborn sheets, 1909 bird's-eye; low-confidence track dashed | 2 |
| Evidence panel | Click anything: the claims behind it, sources, confidence, page crop | 1 |
| Event feed and linked charts | Dated events and data series (receipts, fares, car registrations) that follow the slider | 2 |
| A day in 1907 | Cars and trains move by the real timetables (1907 headways, 1939 Official Guide) | 3 |
| Depot departure board | Trains at each depot on a chosen date | 3 |
| Schematic (subway-style) map | Generated from the line graph; hand-tuned layouts for 1890, 1903, 1910, 1917, 1932 | 3 |
| Ride the line | Follow one car end to end with photos and clippings | 4 |
| Photo viewpoints | Fly to the photographer's position; then/now slider; depth parallax. No generative animation | 4 |
| Field mode (phone) | GPS: what ran where you stand, including buried track | 4 |
| 3D | Town massing from Sanborn footprints; hand models for the Santa Fe depot, 1890 car barn, Stratton Park, one car | 5 |

Deferred: ghost lines (proposals never built) and guided stories. The data model already carries them (`status: proposed`, `story` entities) so they can be switched on later.

## Stack
- Static site: React + TypeScript + Vite. MapLibre GL with PMTiles (vectors) and COGs (rasters); three.js for hero 3D.
- Data: `scripts/build_atlas.py` compiles repo files to `atlas/dist/atlas.json` (later split by entity and tiled).
- Hosting: static host for the app; tiles and rasters in object storage, not in git.
- Deep links: `#date=1907-07-01&view=map&at=lat,lon,zoom&sel=<entity id>`.

## Phases
1. **Spine**: data model, build and validation, evidence panel on the existing prototype.
2. **Time map**: layers, photo pins, event feed, charts.
3. **Timetable simulation**, departure board, schematic map.
4. **Photo viewpoints**, ride the line, field mode.
5. **Hero 3D**.

## Data work the app depends on
1. Tie the track events to segments. **Started 2026-12-12:** 41 segments drawn; 112 of 260 events linked (`atlas/links/`). `atlas/links/unmatched.txt` lists 66 streets and places that events name but that have no segment or place yet (Roswell, the Santa Fe depot loop, Ivywild/Broadmoor, Austin Bluffs, Spruce extension). New segments from the 1932 reference map are low confidence until traced from Sanborn sheets.
2. Georeference the Sanborn sheets and the 1889/1917/1932 reference maps; trace segments from them.
3. Locate places (depots, barns, power houses, parks) to the lot.
4. Camera positions for the publishable photos.
5. Fill 1916–1932 from microfilm.
6. Rights review of the ~300 unknown-rights sources.

## Risks
- Geometry is approximate (TIGER centrelines) until Sanborn tracing is done.
- 1916–1932 will look thin.
- Few publishable photos; viewpoint matching starts small.
