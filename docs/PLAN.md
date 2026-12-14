# Interactive atlas: plan

Goal: a web app for exploring passenger rail in Colorado Springs, Colorado City and Manitou, 1871–1971. Desktop first; a phone "field mode" later. Every view reads one evidence-backed dataset (see [DATA-MODEL.md](DATA-MODEL.md)), so new sources are added as data, not code.

## Views
Status as of 2026-12-13, during GOAL-4 (docs/GOAL-4.md; checks in docs/STATUS.md). "Built" means in `app/` with a test in `app/tests/parity.py` (or a module it calls). The header has **Map** and **Timeline**; the panel beside the map (a bottom sheet on a phone) has the tabs **Events, Data, Routes, Ride, Here, Day**; **About** opens from the header.

| View (link) | What it does | Status |
|---|---|---|
| Map (`view=map`) | MapLibre time map, one slider (month steps, play). Base layers: modern streets shown from their plat year; USGS topo by nearest edition (1893, with the 1894 Pikes Peak sheet west of -105.0; 1909; 1942; 1951) inside the box every edition covers; Sanborn 1907 sheets 61, 63, 99 (sheet 57 is placed from one control point and used only to position the Santa Fe union depot; it is not shown as an overlay). Track drawn with rounded corners and turning loops (drawing only, `gis/draw-params.json`); low-confidence track dashed; cog and inclines in their own colour; end rings at the map edge; photo pins; building footprints. Clicking a line or place opens its panel: plain summary first, then sources, rights, confidence and check status, with research notes behind "How this was drawn" | Built |
| Events (tab; default) | The slider year's events with a scope filter; each with its headline, check status and source; research history only under "Research notes" | Built |
| Data (`view=data`) | Charts of the numeric series near the slider year, each with its table and sources; vehicle roster | Built |
| Routes (`view=routes`) | Map coloured by route for the dated source nearest the slider (SRJ 1903, ERJ June 1925, Official Guide 1939); headway and source per route; depot departure boards (D&RG Dec 1909, Official Guide Nov 1939; no interpolation) | Built |
| Schematic (`view=schematic`) | Generated octilinear diagram per route snapshot (`scripts/build_schematic.py`, `gis/schematic-params.json`); click a line for its evidence | Built (generated, not hand-tuned) |
| Ride (`view=ride&sel=<route>&step=<n>`) | Steps through the segments a dated route source lists, in track-model order, with each segment's photos, events and evidence; gaps where the model does not join are stated; no stops or times (none in the sources) | Built |
| Here / field mode (`view=field&pt=<lat,lon>`) | What ran within 150 m at the slider date and over time, nearest places and photos, with distance and bearing; location only on a tap, or a point picked on the map (a GPS fix is never written into the link) | Built; tested with simulated GPS only |
| Day (`view=day&t=<HHMM>`) | One day played at 1, 5 or 15 clock minutes a second, vehicles drawn moving on a canvas over the map; follow-a-vehicle camera; night shading from computed sunrise and sunset; reduced motion steps between printed times. **Trains** of the nearest timetable (D&RG Dec 1909, Official Guide Nov 1939) stand at their depot at the printed minute and run on their own line in their printed direction, including the Rock Island at the joint D&RG depot (1939 use inferred, GOAL-4 B2) and the Midland Terminal motor cars from the Santa Fe depot over the 1948-traced link (B8). **Streetcars** run on every route of the nearest route snapshot (SRJ 1903, ERJ June 1925) at the headway, speed, layover and hours in `gis/day-params.json`, each figure marked evidenced (with its citation, e.g. the 1903 directory timetable, SRJ 1903 speed) or assumed; the legend, each vehicle's popup and the panel's "What is known, what is assumed" say which. Routes 3 and 4 of 1925 run end to end since the C2 segment splits | Built |
| Timeline (`view=timeline&q=&from=&to=&f=&id=`) | Every dated item in one searchable list: events, dated public photos, one item per timetable and per route snapshot; search with period spellings and street renames; filter chips; overview strip with a year brush and each line's life; sticky year headers; thin stretches folded; "Show on the map"; phone layout with a Filters sheet | Built (not built: a map pane beside the list) |
| About (`#about`, alone or added to any link) | What the atlas is, how to read evidence and estimates, the disclaimer and licences | Built |
| Photo viewpoints | "View from here" flies to 17 camera positions (12 in the map area), turning and tilting to the bearing where known | Built; no then/now slider (no publishable modern photographs) |
| 3D models (`view=model&model=<id>`) | three.js viewer for models built by script from sourced parameters (1902 car house, 1902 power house, Birney car), provenance beside it, assumed parts grey | Hidden: `FEATURES.models = false` in `app/src/features.ts` removes every entry point; `view=model` links open the map at their date and the viewer code is not loaded. Building heights on the tilted map stay |
| Leaflet fallback (`atlas-leaflet.html`) | The simpler Leaflet map from the same data, for browsers without WebGL; the app switches to it on its own | Built; smoke-tested |

Deferred: ghost lines (proposals never built) and guided stories. The data model already carries them (`status: proposed`, `story` entities) so they can be switched on later.

## Stack
- Static site: React + TypeScript + Vite, MapLibre GL, three.js (lazy-loaded). All libraries are bundled; the built app loads nothing from other hosts.
- Data: `scripts/build_atlas.py` compiles repo files to `atlas/dist/atlas.json`; `scripts/build_app_data.py` copies it, the dated street base, overlays, public media, models (as `.gltf.json`) and the schematic into `app/public/`. The data is small enough that PMTiles and COGs are not needed yet.
- Hosting: the built app is published as a private claude.ai artifact ([HOW-TO-RUN.md](HOW-TO-RUN.md)); `scripts/deploy.sh` can also deploy to a Cloudflare Worker; any static host works. The public address is not decided (set `SITE_URL` before a public launch).
- Deep links (the list `app/src/hash.ts` reads; the hash follows the view and is written at most every 250 ms, never per tick or keystroke):
  - `date=YYYY-MM-DD` (month precision) and `view=map|data|routes|schematic|ride|field|day|timeline|model`;
  - `at=<lat>,<lon>,<zoom>`, `sel=<entity id>` (segment, place, route, event), `layer=roads|topo|sanborn`;
  - `view=ride`: `sel=<route id>&step=<n>`; `view=field`: `pt=<lat>,<lon>`; `view=day`: `t=<HHMM>`; `view=model`: `model=<id>` (falls back to the map while 3D is hidden);
  - `view=timeline`: `q=<search>&from=<year>&to=<year>&f=<filters, e.g. off:steam~type:opened~line:Tejon trunk~co:csi>&id=<item id or year:YYYY>`;
  - `about` (alone or added to any link) opens About; the prototype's `#y=1907&m=7&sel=…&layer=…` is still read.
  In the claude.ai artifact viewer the hash does not carry across the claude.ai URL; links work on any static host.

## Phases
1. **Spine**: data model, build and validation, evidence panel on the existing prototype. *Done.*
2. **Time map**: layers, photo pins, event feed, charts. *Done (GOAL-2), streets over time added (GOAL-3).*
3. **Timetable simulation**, departure board, schematic map. *Done: departure board and schematic (GOAL-3); moving Day view (2026-12-13), streetcars on disclosed parameters, 1903 partly evidenced.*
4. **Photo viewpoints**, ride the line, field mode, full timeline. *Done (2026-12-13).*
5. **Hero 3D**. *Three evidence-built models; hidden behind `FEATURES.models` until the owner decides (GOAL-4 F).*

## Data work the app depends on
Counts from atlas/dist/report.md, 2026-12-13 (GOAL-4); history in docs/STATUS.md:
1. Tie the track events to segments. **Largely done:** 108 segments (90 streetcar, 18 steam, cog and incline); 335 events, all with a check status (page 295, secondary 32, unreachable 8); 257 linked to a segment or place, 322 linked or scoped; 13 unresolved, each with a reason (atlas/links/event-scope.csv). The Stratton Home line is the one candidate segment (USER-TODO.md).
2. Georeference the Sanborn sheets and reference maps. **Partly done:** Sanborn 1907 sheets 57, 61, 63, 99; four topo editions; the USGS 1948 1:24,000 sheets used for tracing. Sheets 37, 77, 78, 107, 112 remain (USER-TODO.md).
3. Locate places to the lot. **Partly done:** 40 places, 5 without coordinates; 25 with estimated dates, each with its basis.
4. Camera positions for publishable photos: 17 (assets/camera-positions.csv; docs/VIEWPOINTS.md).
5. Fill 1916–1932 from microfilm. **Open** (owner errand; PUC reports 1917–30 give route mileage and decisions).
6. Rights review of unknown-rights sources. **Partly done** (catalog/rights-review.csv).
7. Routes as operated: 1903 (two lines), June 1925 (five routes), 1939 (train services). Streetcar timetables: only 1903 printed (directory); 1925 stays assumed.

## Risks
- Geometry is approximate where it follows TIGER centrelines; traced stretches state their source and accuracy.
- 1916–1932 will look thin.
- Few publishable photos; viewpoint matching starts small.
