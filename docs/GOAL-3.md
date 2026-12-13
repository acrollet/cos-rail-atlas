# Goal 3: geometry at street scale, streets from period maps, and the next app views

Brief for an unattended run (`/goal docs/GOAL-3.md`). It is self-contained apart from two files to read first: the "Ground rules", "How the repo works" and "Known traps" sections of `docs/GOAL.md`, and the "Traps specific to this goal" section of `docs/GOAL-2.md`. They all apply here.

## Outcome
Zoomed in to a few blocks, the map holds up: no line doubles back, steam lines join where they joined, and depots sit on their buildings. The street base rests on period maps where we hold them, with street names of the time. The app gains the route (schematic) view, a depot departure board and a phone layout. More photos are pinned and, where a source can be found online, more models are built.

## When this goal is done (read this first)
Every check below ends in exactly one of two states, recorded in a table at the top of `docs/STATUS.md`:

- **met**: the check passes, with the command or evidence that shows it;
- **blocked**: the check cannot pass with the sources and access available, with (a) what was tried, (b) the specific thing that would unblock it, and (c) a matching entry in `USER-TODO.md`.

**The goal is complete when no check is still "open", `bash scripts/rebuild.sh` ends with 0 errors, the work is committed, and the artifact is republished if the app or its data changed.** A run in which every check is blocked is a complete run.

Rules for an unattended run (unchanged from GOAL-2):
- **Never ask the owner a question and never wait for an answer.**
- **Never reword or edit this file** to make a check pass. If a check is ambiguous, mark it blocked with the reason "check needs the owner's ruling" and say what the two readings give.
- **Attempt budget:** at most three distinct approaches per check. Do not retry an approach that `docs/STATUS.md` records as failed.
- **A blocked check is final for this run** unless new material appears in the repo.
- **Stop when done.** Do not look for more work. If the same message would be sent twice with nothing new, end the run.

## Not in this goal
- The four checks GOAL-2 left blocked (A1, B1, B2, C2). They wait on sources the owner must fetch (`USER-TODO.md`). Do not reopen them; if a source found for another check happens to settle one, record it and update the model.
- Ghost lines, guided stories, the "day in 1907" simulation, GPS field mode, town massing in 3D, PMTiles/COGs and hosting.

## Starting point (2026-12-13, commit 5876d0c)
- 86 streetcar and 13 steam, cog and incline segments; 290 events (85 page-checked); 16 claims; 22 places (5 without coordinates).
- `check_model.py`: 0 failures. Lengths: 20.44 route / 25.75 track miles at the end of 1891; 37.03 track miles in 1903; PUC 1926–30 within 4%.
- Streets: 4,212 TIGER road pieces, 3,569 dated from subdivision plats (`gis/street-years.json`), 643 undated.
- Georeferenced: four USGS topo editions, Sanborn 1907 sheets 57, 61 and 63, the 1895 Davis & Hennigar map, the 1891 Broadmoor plat (local only).
- App: Vite + TypeScript + React + MapLibre + three.js; 19 parity checks pass; two 3D models; five pinned photos; Leaflet fallback page.
- Known faults seen by the owner or in review on 2026-12-13: the D&RG Manitou branch draws a stub past the main line on the Midland Expressway alignment; the Santa Fe spur near Shooks Run ends unconnected; drg-main-n starts and ends at the same point (two parallel TIGER tracks merged into a loop); the Colorado Midland, D&RG Manitou branch and Midland Terminal share one line.

## Checks

### A. Geometry at street scale
- **A1. Geometry lint.** `scripts/check_model.py` also fails when: a segment's line doubles back on itself (a turn sharper than about 135°) without an entry in a new allow-list `gis/geometry-exceptions.csv` (`segment_id, reason, source`); a segment is a MultiLineString whose parts do not touch; a segment's geometry is a closed loop that is not described as a loop in `segments.csv`; two segments in service at the same time lie on top of each other for more than 100 m unless both rows say they share track or corridor. Show the lint catching a seeded fault. Every fault it finds in the current model is fixed or listed with a reason.
- **A2. Steam lines join up.** The four faults under "Starting point" are fixed. Each steam, cog and incline segment's ends either touch another segment or a place it served, or run off the map area, or have a stated reason in `gis/steam-segments.csv`. The Midland and the D&RG Manitou branch are drawn as two lines where the 1909 topo or a Sanborn sheet shows two, and as a shared corridor (stated) where it does not resolve them.
- **A3. Steam lines against the 1909 topo.** For each steam segment inside the 1909 sheet, sample a point every 250 m and measure the distance to the railroad drawn on the georeferenced 1909 topo (digitise the topo's lines once into `gis/topo/rails-1909.geojson`, public domain). Report the median and maximum per segment in `docs/STATUS.md`. A segment passes at a median within 60 m (the sheet's drafting limit); a segment that fails is retraced from the topo or listed with a reason.
- **A4. Sanborn sheets.** Georeference the remaining 1907 sheets named in `docs/PLAN.md` (37, 77, 78, 99, 107, 112) with at least five control points each and residuals recorded in `gis/georef/`. A sheet whose scan is not in the repo and cannot be fetched from the Library of Congress is blocked individually; the check is met if at least four are done and the rest are listed.
- **A5. Depots and loops at building level.** Using A4, each depot, car barn and power house that falls on a georeferenced sheet has coordinates taken from its footprint and a `footprint` polygon (shown on the map like the car house). Where a sheet draws street-railway track (loops, spurs into the barns, the Santa Fe depot loop), trace it as an override with `geometry_source` naming the sheet, and raise confidence only for what the sheet shows.

### B. Streets over time
- **B1. Highways and expressways.** I-25 (the Monument Valley Freeway), US 24 (Midland Expressway), the Martin Luther King Jr Bypass and any other limited-access road in the TIGER base carry an opening year per section in a new file `gis/street-years-manual.csv` (`linearid or name, from_point, to_point, year, source`), each from a citable source (CDOT, a newspaper, a dated USGS topo showing it absent then present). `date_streets.py` applies the file over the plat dates. A section with no source keeps the earliest topo edition that shows it, marked `precision: by`.
- **B2. Manitou Springs plats.** Add the Manitou Springs subdivision layer (a separate city service; find its recording-date field) to `date_streets.py`, or mark this blocked with what the service lacks.
- **B3. Test the plat dates against period maps.** Draw a random sample of 120 dated road pieces inside the 1909 topo, stratified by decade of plat year (seeded; the sample is committed as `gis/street-sample.csv`). For each, record whether the street is drawn on the 1893 topo, the 1895 Davis & Hennigar map (if inside it), the 1900 Kohler map (if inside it), the 1909 topo, the 1942 topo and the 1951 topo. Look at the map crop for each; do not infer. Report, in `docs/STATUS.md`: the share of pieces whose plat year is contradicted by a map (drawn on a map older than the plat year, or absent from a map more than 10 years after it), and the causes. Met when the table exists and every systematic cause found (for example replats of the original town site) is corrected in `gis/street-years-manual.csv` with the map as source, or listed.
- **B4. Undated pieces.** Each of the 643 undated pieces gets a year from the earliest topo edition that draws it (`precision: by`, source the edition), by the same crop-by-crop reading for pieces inside the 1909 sheet, in batches by road name. Pieces not resolvable at 1:125,000 stay undated. Met when at least 80% of undated length inside the 1909 sheet is dated or individually listed as unresolvable.
- **B5. Street names of the time.** The map labels streets (it has no labels now). A new file `atlas/entities/street-names.csv` (`modern_name, historic_name, from, to, source, page`) holds names that differ on the 1895 and 1900 maps and in page-checked Gazette text (start with Huerfano St for Colorado Ave). The label shows the name in use at the slider date; a rename with no dated source uses the map dates as bounds and says so in the evidence panel. Segment `street` fields are not rewritten.

### C. App: the next views
- **C1. Routes as operated.** `atlas/entities/services.csv` (25 services) is tied to segments in `atlas/links/service-segment.csv`, each link with a source (the ERJ June 1925 route map for 1925; SRJ 1903; Gazette route descriptions; the 1907 headway table). A "Routes" toggle colours the map by service at the slider date and lists the services with headway and source in the panel. A service whose route cannot be tied to segments from a source is listed as such, not guessed.
- **C2. Schematic map.** A generated subway-style diagram (octilinear, from the segment graph and C1) for the snapshot years that have sourced routes; at minimum 1903 and 1925. It follows the slider to the nearest snapshot, says which snapshot it shows, and clicking a line opens the same evidence panel. No hand-drawn layouts in this goal; generated output is tidied by parameters in a committed file so it can be regenerated.
- **C3. Depot departure board.** For a selected depot, the panel lists the trains on the slider date from the timetable data already in the repo (`research/data/115-timetable-extract.csv`, the Official Guide extracts, Gazette timetables), with the nearest dated timetable named. Depots and dates without a timetable say so. No interpolation between timetables.
- **C4. Phone layout.** At 390 × 844 the app is usable: slider, map, and a bottom sheet for the panel; tap targets at least 44 px; the Data tab and model viewer fit. Shown by Playwright tests at that viewport.
- **C5. Fallback kept honest.** The Leaflet fallback gets the fixed geometry and the plat-year streets automatically from the same data, and states at its top that it is the simpler map. `prototype_smoke.py` runs against `app/dist/atlas-leaflet.html` in the documented test command.
- **C6. Tests and docs.** Each of C1–C4 has a parity-style check in `app/tests/`. `docs/PLAN.md` is updated to what exists (phases, stack, data-work status). `README.md` says how to run the app locally (`npm run preview`) and how to run the tests.

### D. Photos and models
- **D1. SRJ 1903 photographs.** Review the page images of Street Railway Journal 1903 pp.646–652 (public domain): crop each photograph as a media asset, identify what and where it shows, and give a camera position and bearing only where the view makes it clear. Add any other public-domain photo found during this goal the same way.
- **D2. Twelve pinned photos.** At least 12 public-domain images have positions in `assets/camera-positions.csv` (5 now), each inside the map area, or the check is blocked with the count reached and the reason.
- **D3. Near-miss models.** For each near-miss in `USER-TODO.md` ("GOAL-2 G"), make up to three online searches for the one missing item (LOC, DPL digital, HathiTrust and Internet Archive trade journals and Brill or Laclede catalogues, DeGolyer digital). Update `models/candidates.csv`. Build each subject that now qualifies, under the GOAL-2 G rules, up to **two more models**. If none qualifies the check is met by the updated inventory.
- **D4. Models on the map.** Buildings with a model and a sourced height are drawn extruded on the map (MapLibre fill-extrusion at the footprint, visible when the map is pitched), grey where the height is assumed.

### E. Close-out
- **E1.** `docs/STATUS.md` opens with the GOAL-3 check table, headline numbers and open caveats (move the GOAL-2 table below it under its own heading; do not delete it). Superseded statements in the log get a dated note.
- **E2.** `bash scripts/rebuild.sh` ends with 0 errors; all app tests pass against `app/dist`; the artifact (slug `86ec57df-5bec-4445-9fa5-f604c8e096ec`) is republished with the current `base_version`; everything is committed.

## Order
1. A1, A2. They are quick, and the app views are built on the segment graph: a loop, an overlap or an unconnected end would show up in the Routes view and distort the generated schematic.
2. C1, C2, C3, C4, C5, C6 (the owner's priority).
3. A3, then B1, B2, then B3 and B4 together (they read the same crops), then B5.
4. A4, A5.
5. D1, D2, D3, D4.
6. E1, E2.

Later geometry work (A3, A5) changes line shapes, not segment ids, so the C views pick it up on the next rebuild. If A5 splits a segment, update `atlas/links/service-segment.csv` in the same commit and regenerate the schematic.

Commit after each check changes state and update the table in the same commit. If time runs short, finish the workstream in hand and mark untouched checks **blocked: not reached in this run**.

## Subagents
Use cheap subagents for crop reading in B3 and B4 (one batch of streets each; they return `piece, edition, drawn yes/no/unclear, note`), for the D3 searches, and for the D1 photo identification. The main agent draws the samples, spot-checks one crop in ten from every batch itself, and makes every change to segments, street years, links and claims.

## Traps specific to this goal
- **A length that still passes is not proof the geometry is right.** The doubled-back centrelines fixed on 2026-12-13 had been inside passing totals. After any geometry change, rerun `check_model.py` and record the new lengths; if a GOAL or GOAL-2 length check now fails, do not adjust anything to restore it: record the failure and the cause.
- **A plat is not a built street, and a 1:125,000 topo does not draw every street.** Absence from a topo contradicts a plat year only where the topo draws the neighbouring streets.
- **TIGER names repeat** on ramps, divided carriageways and disconnected pieces; `build_segments.py` now takes the shortest path along a street. Check any new street segment at zoom 16.
- **Street renames are evidence, not decoration.** A historic name needs a map or a page; "everyone knows" is not a source.
- The schematic must be generated. If the generator's output is poor for a year, say so and show it anyway with a note; do not redraw by hand.
- City and county GIS services are the cities' data: keep raw downloads under `media/local/`, commit only derived years with the source named.
- The artifact host blocks `data:` fetches and most outside hosts; test the built app under a strict content policy (see the model-viewer fix of 2026-12-13). The owner's viewer has WebGL; the checking emulator does not, so test MapLibre and three.js views in headless Chromium.
- `device_bash` calls end at about 178 s; the Mac has no Playwright, so browser tests run in the cloud workspace against a copy of `app/dist`.
