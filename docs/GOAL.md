# Goal: finish phase 1 and build phase 2 of the atlas

Use this file as the brief for a long agent run (`/goal docs/GOAL.md`). It is self-contained. Read `docs/PLAN.md` and `docs/DATA-MODEL.md` first; they define the product and the data model.

## Outcome
A time map of passenger rail in Colorado Springs, Colorado City and Manitou (1871–1971) where:
1. the streetcar network is drawn from evidence for every year 1887–1932, and the steam railroads and their depots are on the map;
2. every line, place and event opens an evidence panel with sources, confidence and check status;
3. base layers (historical topo, Sanborn sheets) can be switched, and photos and data series follow the time slider.

Done means all acceptance checks under each workstream pass, `bash scripts/rebuild.sh` ends with 0 errors, and `docs/STATUS.md` records what was done, what was not, and why.

## Ground rules
- **Evidence first.** Never add a fact without a source. Every new segment, place, date or number cites a catalogued source and carries a confidence (high / medium / low). Guesses are not allowed; leave a field blank and list it in `docs/STATUS.md` instead.
- **Check what matters.** A date or figure that drives the map (openings, closures, reroutes) should be checked against the page image where one exists, and marked `checked`. OCR readings stay marked as OCR.
- **Rights.** Only assets with a public-domain basis are committed or shown (`pd_basis` in the manifest; the pre-commit hook enforces it). The field photos of Cafky & Haney, Lewis, Ormes and the Official Guide (`media/local/field-2026-12-12/`) are reference only: read them, cite the page, never copy images or trace artwork from them into published files. Tracing track from them onto TIGER or Sanborn geometry as a guide is fine if marked "after Cafky & Haney map, reference".
- **Access.** Respect robots.txt. Do not bypass CAPTCHA, bot checks or paywalls. Overpass has banned this IP; use TIGER. DPL pages need a real browser at about 2 s per page. HathiTrust is behind Cloudflare.
- **Git.** Commit small, with clear messages, on the current branch. Do not push; there is no remote. Do not rewrite history.
- **Files.** Large or non-public files go under `media/local/` (ignored). Generated output goes in `atlas/dist/` (ignored) or `site/`.
- **Do not** add ghost lines (unbuilt proposals) or guided stories to the app; record proposals as events only.
- **Stop and report** if a step needs the user (a login, a purchase, an in-person visit, a rights judgement). Add it to `USER-TODO.md` and carry on with other work.

## How the repo works
- `bash scripts/rebuild.sh` runs everything: merge candidates and catalog, data dictionary, inventory, segments, atlas bundle, site, audit. Run it before every commit.
- `python3 scripts/build_atlas.py` writes `atlas/dist/atlas.json` and `atlas/dist/report.md`. The report is the scoreboard: read it at the start and after each workstream.
- Curated inputs: `gis/segments.csv` (streets and cross streets; geometry cut from TIGER by `gis/build_segments.py`), `atlas/entities/*.csv`, `atlas/links/*.csv`, `atlas/claims.csv`, `research/track-events/*.csv` (per-source files merged into `all-track-events.csv`), `research/data/*.csv`, `research/timetables/*.csv`.
- Event ids are a hash of line, streets, verb, date and citation. Editing those fields changes the id and breaks links; add a correcting event or a claim instead.
- Georeferencing: `gis/georef/warp.py` (rasterio; `pip install --user rasterio pillow-heif shapely pyproj numpy`).
- Gazette: OCR text for about 4,000 issues is in `media/local/work/gazette-text/`; page PDFs download from `https://archive.org/download/<id>/<id>.pdf`. `/tmp` helper scripts from earlier sessions are gone; `research/gazette/themes/README.md` describes the method.

## Starting point (2026-12-12)
42 segments (9 low confidence; all on modern centrelines), 22 places (12 with coordinates), 260 events (131 linked; 12 page-checked), 492 data series, 25 timetable services (1939 only), 1,432 sources, 228 publishable media. Two Sanborn sheets warped. `site/atlas.html` is a Leaflet prototype with slider, evidence panel and a Sanborn toggle.

## Workstreams
Do A first; B–F can run in parallel after it. Each has acceptance checks.

### A. Streetcar network geometry, 1887–1932
The map is only as good as this.
1. Build the street list for each snapshot: 1889 (horse cars), 1890–91 (electrification), 1903, 1910, 1917, 1932. Sources, in order of weight: franchise texts (`research/franchises/`, street by street), the SRJ 1903 article, Gazette events, the 1909 bird's-eye, and the Cafky & Haney 1889/1917/1932 endpaper maps (IMG_5633–5635, reference).
2. Add or fix rows in `gis/segments.csv` so each stretch of track is one segment with `valid_from`/`valid_to`. Known gaps: Roswell branch and loop; Austin Bluffs line; the 1890 depot loop via Cascade, Park Place and Sierra Madre; Santa Fe depot loop; Ivywild cut-off and Broadmoor line (Lake Ave is a stub); Manitou line west of Colorado City including the private right of way and Adams Crossing; Spruce and Walnut; Prospect St and Cache la Poudre extension; Wahsatch–Corona–San Miguel–Weber detail; Costilla–El Paso–Cimarron–Hancock; Stratton Park loop. `atlas/links/unmatched.txt` lists 35 references with no segment.
3. Where the modern grid differs from the historic one (private right of way, vacated streets, loops), add a `geometry` override: a hand-drawn GeoJSON LineString per segment in `gis/overrides/<id>.geojson`, and teach `build_segments.py` to prefer it.
4. Add `tracks` (1 or 2) where sources say so (Tejon 1902, Manitou line 1902, Broadmoor 1906, Huerfano 1891).
5. Link every non-system-wide event to segments or places (`atlas/links/`). Spot-check 30 existing links by hand and fix errors.

Accept when: each snapshot year renders a connected network that matches its sources; no segment is a stub; at least 200 of the events are linked or explicitly marked system-wide (add a `scope` column: `system`, `steam`, `local`); `unmatched.txt` is empty or each line has a reason; the total route length in 1903 is within 10% of SRJ's figures (`research/data/94-srj-1903-csi.csv`) and, at the end of 1891, about 22 route miles and about 28 track miles (Gazette 1890-09-06 p.3 and 1892-01-01 p.15, both page-checked), each within 10%. (Reworded 2026-12-12 at the owner's direction; the earlier wording was "about 22 miles in the mid-1890s", for which no dated mid-1890s figure exists.)

### B. Steam railroads and depots
1. Add `mode: steam|cog|incline` segments for the D&RG main line and Manitou branch, Santa Fe, Rock Island, Colorado Midland, C&S / Denver & New Orleans, Short Line, Midland Terminal, cog railway and Manitou Incline, with dates from `research/track-events/93-railroad-track-maps.csv`, Ormes p.90, and the 1914 Code franchises. Geometry: TIGER rail features (download TIGER/Line Rails for El Paso County) for surviving track; USGS historical topo for abandoned track.
2. Places: every passenger depot with dates and which railroads used it by year (the Gazette depot records in `research/gazette/themes/3-depots*.csv` show the 1905 swap). Model depot use as rows in `atlas/links/operator-place.csv` (`operator_id, place_id, valid_from, valid_to, source`).
3. Georeference the remaining 1907 rail sheets (57 properly, 77 per inset, 78, 99, 107, 112, 37) and read control points at full resolution. Set place coordinates from them.

Accept when: all operators in `atlas/entities/operators.csv` have at least one segment; every depot has building-level coordinates or a stated reason; the map shows steam lines in a second colour with their own legend entry.

### C. Base layers
1. USGS historical topo quads covering the area (Colorado Springs 1:125,000 and later 1:24,000/1:62,500 editions): download GeoTIFFs from the USGS Historical Topographic Map Collection (public domain), cut to the study area, write as web tiles or COGs under `media/local/tiles/`, plus downsized versions the site can load.
2. Sanborn overlay as a proper layer per edition year.
3. Layer control in the app: roads (current), topo by year (nearest to the slider), Sanborn.

Accept when: three or more topo editions and the 1907 Sanborn sheets switch on and off in the app and stay aligned with the road base to within about 20 m.

### D. App (phase 2)
Move from the single-file prototype to the planned stack only if it helps; a single generated HTML file is acceptable for this goal as long as it stays under about 5 MB and loads rasters from files beside it.
1. Slider by year with month steps where events have month precision; play button.
2. Event feed for the current year, filter by scope (streetcar, steam, fares, people).
3. Evidence panel: already there; add the source's rights status, and the page-crop image when a public-domain crop exists (see E).
4. Charts for 6–10 key series (receipts, deficits, fares, employees, car registrations, population, daily trains) that mark the slider year. Follow accessibility basics: keyboard use, visible focus, colour not the only signal, alt text.
5. Photo pins: publishable media with a location, shown when the slider is within their date range.
6. Deep links (`#y=1907&sel=seg:kiowa-2&layer=topo1909`).

Accept when: a headless browser run (Playwright) loads the page with no console errors, steps the slider through 1887, 1890, 1903, 1910, 1917, 1932 and 1939, opens one line and one place, toggles each layer, and saves screenshots to `site/screenshots/`. Review the screenshots yourself before claiming done.

### E. Evidence quality
1. Page-check every event that sets a segment's `valid_from` or `valid_to`. Record the page number and save a public-domain crop (Gazette pre-1931) to `media/public/clippings/<date>-<slug>.jpg` with a manifest entry.
2. Resolve conflicts with `atlas/claims.csv` (for example the first electric car to Manitou: June or October 1890).
3. Second-pass Gazette mining for the years the map is thinnest (1891–1900), using the method in `research/gazette/themes/README.md`.
4. Extract the Cafky & Haney roster (IMG_5636) into `atlas/entities/vehicles.csv` as reference data (facts only).

Accept when: every segment has at least one linked, page-checked event or an explicit `basis` note saying why not; the build report shows page-checked events above 60.

### F. Photos and places for later phases
1. For the publishable route photos, add approximate camera position and bearing where the caption or view makes it clear; leave blank otherwise.
2. List the ten best candidates for viewpoint matching (public domain, known location, building still stands or site is certain).

## Using subagents
- **Models.** The lead runs on Opus at high effort. Subagents that extract facts from text or link events to entities run on Sonnet at default effort. Anything that needs images (georeferencing, reading maps, page checks, screenshots) stays with the lead; do not delegate it. Raise the lead's effort for workstream A only if the first snapshot year comes back with errors.
- Split by independence: one agent per snapshot year in A.1; one per railroad in B.1; one per sheet in B.3; batches of 60–80 issues for Gazette mining.
- Give each agent the exact input files, the output file and schema, and the rule "only what the source states; quote the exact OCR phrase". Have agents write files, not long replies.
- Do not trust agent output blind: run the quote-in-OCR check, validate ids against the bundle, and page-check anything that changes the map.
- Geometry and georeferencing need vision; keep those with the main agent or give agents the image crops.

## Order and checkpoints
1. Read the build report. Write `docs/STATUS.md` with the plan for this run.
2. A (network), committing after each snapshot year.
3. B, C, E in parallel; D once A and C have something to show.
4. After each workstream: rebuild, run the browser check, update `docs/STATUS.md`, commit.
5. Finish by updating `docs/PLAN.md`, `GAPS.md` and `USER-TODO.md`, and summarising in `docs/STATUS.md`: done, not done, known wrong, next.

## Known traps
- "Huerfano St" is today's Colorado Ave east of the creek; "Nob Hill" and "Knob Hill" are the same; Colorado City street names changed after 1917 annexation.
- Sanborn sheets do not draw streetcar track in streets.
- A franchise is permission, not construction. A real-estate ad saying a line "is being extended" is weak evidence of the date.
- Railroad ads repeat for weeks; date an ad by its first appearance.
- OCR digits are unreliable (445,826 was read as 415,826; 11:45 as 11:40).
- The IA Gazette collection ends in 1915. 1916–1932 needs microfilm; do not fill it from memory.
- The device shell limits each command to about 3 minutes and kills background jobs; batch long work.
