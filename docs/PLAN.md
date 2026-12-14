# Interactive atlas: plan

Goal: a web app for exploring passenger rail in Colorado Springs, Colorado City and Manitou, 1871–1971. Desktop first; a phone "field mode" later. Every view reads one evidence-backed dataset (see [DATA-MODEL.md](DATA-MODEL.md)), so new sources are added as data, not code.

## Views
Status as of 2026-12-13 (GOAL-3). "Built" means in `app/` with a test in `app/tests/parity.py`.

| View | What it does | Status |
|---|---|---|
| Time map | MapLibre map with one time slider (month steps, play); base layers modern streets (shown from their plat year), USGS topo by nearest edition (1893, 1909, 1942, 1951), Sanborn 1907 sheets; low-confidence track dashed; photo pins | Built |
| Evidence panel | Click a line or place: sources, rights, confidence, check status, page clipping | Built |
| Event feed and linked charts | Events of the slider year with a scope filter; nine charts with tables and sources | Built |
| Routes as operated | Map coloured by route for the dated source nearest the slider (SRJ 1903, ERJ June 1925, Official Guide 1939); headway and source per route | Built |
| Schematic (subway-style) map | Generated octilinear diagram per route snapshot (`scripts/build_schematic.py`, parameters in `gis/schematic-params.json`); click a line for its evidence | Built (generated; not hand-tuned) |
| Depot departure board | Trains at a depot from the nearest dated timetable (D&RG Dec 1909, Official Guide Nov 1939); no interpolation | Built |
| Phone layout | Full-screen map with a bottom-sheet panel, 44 px targets (tested at 390 × 844) | Built |
| 3D models | three.js viewer for models built by script from sourced parameters (1902 car house, Birney car); provenance beside it, assumed parts grey | Built; hidden for now (owner 2026-12-13): `FEATURES.models = false` in `app/src/features.ts` removes every entry point, view=model links open the map at their date, and the viewer is not loaded. Building heights on the tilted map stay |
| Fallback | `atlas-leaflet.html`, the Leaflet prototype, for browsers without WebGL | Built |
| A day in 1907 | Cars and trains move by the real timetables | Moving scene built (2026-12-13, owner decisions 19:35): the Day tab (`view=day&t=HHMM`) plays one day at 1, 5 or 15 clock minutes a second, drawn on a canvas over the map (pauses when the tab is hidden; the link is written only on pause or scrub). **Trains** of the nearest timetable (D&RG Dec 1909, Official Guide Nov 1939) are at their depot at the printed minute and run on their own line in their printed direction between the depot and the edge of the map (or the end of the drawn line) at an assumed 40 km/h; one printed time gets an assumed 5-minute stop; the cog trains' speed is derived from their printed Manitou and Summit times. The Midland Terminal motor cars stay at the depot (the depot-to-line link is not drawn) and the Rock Island trains stay list-only (no station position). **Streetcars** are illustrative: cars run on every route of the nearest route snapshot (SRJ 1903, ERJ June 1925; 10-year window), only on the longest joined part of each route, at the headway, speed, layover and hours in `gis/day-params.json`, each with its basis (evidenced: 1903 Manitou line 8/10 min and last car 11:04 from the 1907 Information Guide, Cheyenne Cañon line 15 min from a 1901 Gazette ad, Incline 30 min 7 a.m.-10 p.m. from the Gazette 1912; everything else assumed). The map legend, each vehicle's popup and the panel's "What is known, what is assumed" block say what is evidenced and what is assumed. Night shading follows the computed sunrise and sunset for the date; follow-a-vehicle camera (Esc or Stop following leaves); reduced motion steps between printed times. Still waiting: streetcar schedules for any year; positions of stations between depots; the Midland Terminal link from the Santa Fe depot |
| Ride the line | Follow one car end to end with photos and clippings | Built (view=ride): steps through the segments a dated route source lists, in an order taken from the track model, with each segment's photos, linked events and evidence; gaps where the model does not join are stated; no stops or times (none in the sources) |
| Photo viewpoints | Fly to the photographer's position; then/now slider | Built (2026-12-13) for 17 camera positions (12 in the map area): "View from here" flies to the camera, turns to the stated bearing and tilts, with the photo beside the map (4 with a bearing); the other 13 go to the position only and say the direction is not known. Keyboard list, Esc to leave, reduced motion jumps. No then/now slider: no publishable modern photographs |
| Field mode (phone, GPS) | What ran where you stand | Built (view=field): lines within 150 m at the slider date and over time, nearest places, photos, with distance and bearing; location only on a tap, with a pick-on-the-map fallback. Tested with mocked geolocation only; real GPS and the artifact viewer's permission policy are untested |
| Full timeline | Every dated item in one searchable list | Built (2026-12-13, view=timeline; owner's pick "A · Reading list with overview strip"): all events, the dated public photos the app carries (those with a camera position; 49 other public pictures, about 26 MB, are not yet copied into the app), one item per timetable (D&RG Dec 1909, Official Guide Nov 1939; trains counted from the rows) and one per route snapshot (SRJ 1903, ERJ June 1925, Official Guide 1939), all counts from the data. Search over headline, text, lines, streets, places and source titles, accent- and case-insensitive, with period spellings (Cañon/Canon/Canyon, Pike's/Pikes, Colorado City/West Colorado Springs, Manitou Springs, Nob/Knob Hill, street renames from labels.json); a typed year or range sets the years; matches marked. Filter chips (mode, kind, event type, evidence, line, company), an overview strip (items per year with a year brush, drag or keyboard; each line's life in its route colour, faded where an end is not exact; click a line to filter), sticky year headers, thin stretches folded ("Few local sources survive" inside 1916–1932), Show on the map, phone layout with a Filters sheet. Not built: the sticky map pane beside the list |

Deferred: ghost lines (proposals never built) and guided stories. The data model already carries them (`status: proposed`, `story` entities) so they can be switched on later.

## Stack
- Static site: React + TypeScript + Vite, MapLibre GL, three.js (lazy-loaded). All libraries are bundled; the built app loads nothing from other hosts.
- Data: `scripts/build_atlas.py` compiles repo files to `atlas/dist/atlas.json`; `scripts/build_app_data.py` copies it, the dated street base, overlays, public media, models (as `.gltf.json`) and the schematic into `app/public/`. The data is small enough that PMTiles and COGs are not needed yet.
- Hosting: the built app is published as a private claude.ai artifact; any static host works.
- Deep links: `#date=1907-07-01&view=map|data|routes|schematic|model|ride|field|day|timeline&at=lat,lon,zoom&sel=<entity id>&layer=roads|topo|sanborn&model=<id>&step=<n>&pt=<lat,lon>&t=<HHMM>`; the full timeline adds `q=<search>&from=<year>&to=<year>&f=<filters, e.g. off:steam~type:opened~line:Tejon trunk~co:csi>&id=<item id or year:YYYY>`; `#about` (alone or added to any link) opens About and disclaimer.

## Phases
1. **Spine**: data model, build and validation, evidence panel on the existing prototype. *Done.*
2. **Time map**: layers, photo pins, event feed, charts. *Done (GOAL-2), streets over time added (GOAL-3).*
3. **Timetable simulation**, departure board, schematic map. *Departure board and schematic done (GOAL-3); the simulation waits on streetcar schedules.*
4. **Photo viewpoints**, ride the line, field mode.
5. **Hero 3D**. *Started: two evidence-built models (GOAL-2).*

## Data work the app depends on
Status after the 2026-12-12 goal run, with GOAL-2 and GOAL-3 changes noted (see docs/STATUS.md); counts from atlas/dist/report.md, 2026-12-13:
1. Tie the track events to segments. **Largely done:**
   - 99 segments: 86 streetcar, 13 steam, cog and incline.
   - 224 of 309 events linked; 296 linked or scoped as system-wide or steam.
   - 13 events are unresolved; each has a stated reason (atlas/links/event-scope.csv, unmatched.txt). Only the Stratton Home line has two independent sources; it is a candidate segment in USER-TODO.md.
2. Georeference the Sanborn sheets and the reference maps. **Partly done:**
   - two Sanborn sheets and four USGS topo editions (1893, 1909, 1942, 1951) are warped;
   - Sanborn sheets 57, 77, 78, 99, 107, 112 and 37 remain.
   - The Cafky & Haney maps are read as references only.
3. Locate places to the lot. **Partly done:** 21 of 24 placed, 7 at building level. The Santa Fe undercrossing and the Bijou St viaduct were placed 2026-12-13 from the modern grid (about 30 m and 150 m); Ivywild junction, Adams Crossing wye and the Austin Bluffs terminus have no map or address that fixes them (USER-TODO.md).
4. Camera positions for the publishable photos. **Started:** 5 positioned (assets/camera-positions.csv); see docs/VIEWPOINTS.md.
5. Fill 1916–1932 from microfilm. **Open.** The PUC reports (1917–30) now give route mileage and decisions.
6. Rights review of the unknown-rights sources. **Partly done (2026-12-13):** of 566 catalog records with unknown rights, 49 set public domain by stated publication before 1931, 4 as U.S. federal works, 58 marked not publishable (published after 1977, in copyright); 455 stay unknown (70 of them PPLD-held, reference only by project rule). 23 downloaded assets got a pd_basis from their own metadata and stay local (keep_local) until promoted.
7. The 1890s Cheyenne Cañon and Broadmoor routes before the 1902 cut-off. **Partly done (GOAL-2):** connected via Fountain St and S Nevada Ave from 1890; the line beyond the Broadmoor lake is still inferred.
8. Routes as operated. **Started (GOAL-3):** 1903 (two lines), June 1925 (five routes), 1939 (train services). Streetcar headways by route are not in any source found.

## Risks
- Geometry is approximate (TIGER centrelines) until Sanborn tracing is done.
- 1916–1932 will look thin.
- Few publishable photos; viewpoint matching starts small.
