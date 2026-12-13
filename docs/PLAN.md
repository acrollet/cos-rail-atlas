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
Status after the 2026-12-12 goal run (see docs/STATUS.md):
1. Tie the track events to segments. **Largely done:**
   - 81 segments: 69 streetcar, 12 steam, cog and incline.
   - 168 of 280 events linked; 259 linked or scoped as system-wide or steam.
   - 21 events are unresolved; each has a stated reason (atlas/links/event-scope.csv, unmatched.txt).
2. Georeference the Sanborn sheets and the reference maps. **Partly done:**
   - two Sanborn sheets and four USGS topo editions (1893, 1909, 1942, 1951) are warped;
   - Sanborn sheets 57, 77, 78, 99, 107, 112 and 37 remain.
   - The Cafky & Haney maps are read as references only.
3. Locate places to the lot. **Partly done:** 16 of 22 placed, 3 at building level.
4. Camera positions for the publishable photos. **Started:** 5 positioned (assets/camera-positions.csv); see docs/VIEWPOINTS.md.
5. Fill 1916–1932 from microfilm. **Open.** The PUC reports (1917–30) now give route mileage and decisions.
6. Rights review of the ~300 unknown-rights sources. **Open.**
7. The 1890s Cheyenne Cañon and Broadmoor routes before the 1902 cut-off. **Open:** the network is disconnected there in 1890–1901.

## Risks
- Geometry is approximate (TIGER centrelines) until Sanborn tracing is done.
- 1916–1932 will look thin.
- Few publishable photos; viewpoint matching starts small.
