# Goal run status

## Verification run of 2026-12-13 (evening): merged

All 208 events shown as unchecked (124) or OCR-only (84) were checked by five workers and merged. Full record: [research/track-events/VERIFICATION-2026-12-13.md](../research/track-events/VERIFICATION-2026-12-13.md).

- **Outcomes:** confirmed 91, corrected 61, contradicted 4, secondary only 47, unreachable 5. Events now 305 (4 removed): `checked` page 247, secondary 53, unreachable 5; none or OCR-only 0.
- **New columns:** all-track-events.csv has `checked`, `checked_how`, `checked_on`; build_atlas reads them (fails on an unknown value) and emits `checked`, `checkedHow`, `checkedOn` (docs/DATA-MODEL.md). New `checked` values for the app: `secondary`, `unreachable`.
- **Withdrawn** (research/track-events/withdrawn.csv): a New York wire report (1892-12-30), a Kansas City wire story (1911-06-04), the Short Line "new line" that is a city water pipe line (1906-06-10), and one duplicate (1892-01-01 review, merged).
- **Date changes from the evidence:** west-1 electric service 1890-06-18 -> 1890-06-22/1890-10 and west-h horse end to match (Gazette 1890-06-20: cars to start "next week"); boulder-1 and union-1 1906-08 -> 1909-07/1917 (the 1906 items were a notice; Gazette 1909-01-28: route still to be built); Santa Fe depot loop place 1906 -> 1911-07-27/1917 (estimated); Bijou viaduct 1895 -> 1891-01/1895-07-17 (the 1891 offer was for Huerfano St).
- **Checks:** build_atlas errors 0; check_model 0 failures, network islands clean, PUC and 1891/1903 mileage targets pass.
- **Left for the owner:** CU Boulder Davis & Hennigar map (reCAPTCHA), CDOT review_trolley.pdf (404), raremaps.com (bot check), Gazette 1917 and 1932 (not on archive.org); open questions listed in the record.

## Session of 2026-12-13, 11:05-12:05 (owner away): summary

Published version 1797223827-7d36 (21:50; full timeline, About and disclaimer, 3D hidden, cog to the summit, inclines, wider map; parity 142 of 142). Before that: 1797221188-90ca (21:06; rounded corners, cars round the downtown loop; parity 124 of 124). Before that: 1797218602-d780 (20:23; moving Day view, verification results shown, transfer-slip redesign from commit 69e19fe; parity 114 of 114). Before that: 1797210685-62c4 (18:11; readable event items, topos cover every line with a pan and zoom limit, Safari play crash fixed, estimated place dates; parity 102 of 102). Before that: 1797203318-3e7a (16:08; second visual review: 39 of 45 findings fixed, parity 87 of 87). Before that: 1797198816-90cc (14:53; adds the day-at-the-depot view, parity 60 of 60; rights spot-check kept 45 of 53 public-domain rulings). Before that: 1797191338-5a4e (12:49; 21 of 24 places located, 13 events unresolved, rights review pass, parity 53 of 53). Before that: 1797190609-4107 (12:36; steam lines reach Manitou, parity 53 of 53, audit 9 warnings). Before that: 1797189837-2e60 (12:24; photo viewpoints). Earlier in the session: version 1797188470-e17d, parity 50 of 50, Leaflet smoke 5 of 5, model viewer 0 errors, check_model 0 failures, audit 0 errors (15 warnings).

- **Built:** Ride the line (`view=ride`), field mode (`view=field`; tested with simulated GPS only), accessibility pass (7 checks).
- **Geometry:** D&RG Manitou branch west of Colorado City now follows the northern line on the 1909 topo: median 8 m, max 64 m against the 1909 trace (was 64 m and 208 m). The west part was traced from that sheet, so real accuracy is about 60 m. The A3 row and the "up to 208 m" caveat below predate this.
- **Dates from Gazette pages:** Institute St and Platte Ave east opened 1902-12-17; Fontanero to the golf grounds 1910-07-21/28; new Cañon line and Broadmoor cut-off in use between 1902-05 and 1902-09-30 (first-car day not found).
- **Events:** 309; 14 unresolved.
- **Not done:** sheet 77 stays held (depot is not on the National Register; no dated lengths for the 1911 and 1919 additions); D&RG depot model not built; no new vehicle models (no widths or heights).
- **NewspaperArchive:** 34 page views in total today.
- **Stopped at 12:50:** the remaining open items all wait on sources or owner decisions (USER-TODO.md, "From the 2026-12-13 away session" and the sections after it).

## GOAL-4 run log (2026-12-14)
- Published 1797245181-70e9 (03:46 local): reader text, research merges, app checks C4-D7, third visual review fixes, Leaflet bundled. Cloud: parity 185/185, axe 11/11, Leaflet smoke 11/11. WebKit run is flaky in headless: two runs each failed one different timing check (Ride card wait; Field location list) and the fixer's run passed 185/185; treated as test flakiness, not an app fault, and noted here.
- Published 1797247793-3e55 (04:29 local): geometry kink fixes and the rebuilt 3D models (flag off). Cloud: parity 185/185, Leaflet smoke 11/11. GOAL-4 complete: 28 met, 3 blocked (B3 Red Mountain closing date, B8 Midland stations, C3 Short Line west of -105.0), 0 open.

<!-- goal5-table -->
## Current state: GOAL-5 checks

Brief: [GOAL-5.md](GOAL-5.md). 17 met, 0 blocked, 0 open.

**GOAL-5 closed 2026-12-14. Ready to deploy: commit 91479dc** (`sh scripts/deploy.sh`; it runs check_live.sh against the new build afterwards). Owner items left: the repo About box (description, homepage, topics), and the five open decisions (PPLD scans, the 1910 timetable images, the old Cañon segments' end date, the Stratton Home line, Sanborn sheet 77).

| Check | State | Evidence or reason | Unblock with |
|---|---|---|---|
| A1 push to acrollet/cos-rail-atlas | met | Pushed 2026-12-14 to https://github.com/acrollet/cos-rail-atlas: main at c76a56c (202 first-parent commits, pushed in five stages to stay under the push size limit) and transfer-slip-redesign. Pushed from the rewritten history; no commit reaches the 7 withheld timetable images (git log --all on their paths: 0) and the CI withheld-guard job passed over full history. .github/ISSUE_TEMPLATE/correction.yml and config.yml are present on GitHub, so the corrections link opens the form. Description, homepage and topics could not be set from this session (the proxy refuses repository-settings writes: HTTP 403); left to the owner. | owner: set the description, homepage https://cos-rail-atlas.rollett.org/ and topics in the repo's About box |
| A2 CI on GitHub Actions | met | First GitHub Actions run 49441497758 on main c76a56c: completed, success. Jobs: build-and-test (venv, rebuild --no-app, public-media guard on every tracked file, Chromium and WebKit, app/tests/run_all.sh) and withheld-guard (full history) both green. Workflow: .github/workflows/ci.yml, contents:read, no secrets, no deploy; actionlint clean. |  |
| A3 WebKit suite stable | met | Cause: the tests loaded a view with page.goto(<hash>) followed by page.reload() (40 places in 8 test files). A hash-only goto is a same-document navigation that starts the view's loads (data, lazy chunks); on a fresh page the goto is itself the first load. The reload then aborted those loads: WebKit reported them as page errors ('... due to access control checks', 18 in the last pre-fix run, until now exempted in WebKit only) and the reloaded page could fail its code-split import, so the timeline (.tl-item), Ride card or Day panel never appeared and a 30 s wait timed out (pre-fix run: '.tl-item' timeout). Fix: app/tests/nav.py open_at() makes one clean full load via about:blank, used everywhere instead of goto+reload; the WebKit exemption for aborted loads is removed (any page error fails); the tests' own reload-on-stall fallbacks now print a NOTE so a pass by retry shows. App: lazy chunks (Timeline, ModelViewer, dayKit) are retried twice with backoff (retryImport in App.tsx) instead of the whole view failing. Two later fixes found by the CI dry run on Chromium 160: a history push within 250 ms of the previous address write became a replace, so Back skipped the timeline (hash.ts now delays the push instead); open_at waits for the map to be idle before leaving a page; the timeline phone check waits for the sheet's focus and close instead of fixed 300/200 ms. Three consecutive full WebKit runs (tests/webkit_checks.py) before those fixes: 200/200 each (643/658/643 s); on the final code: WebKit 27.2 (Playwright 1.66, in the clean-checkout run_all) 200/200, then WebKit (Playwright 1.63) 200/200 twice (710/702 s); every run parity 189/189 and axe 11/11, no page errors, no retries. |  |
| A4 open data downloads and cite this | met | scripts/build_app_data.py writes app/public/data/open/ (served as data/open/): lines.geojson (108 segments, research geometry, not the rounded drawing), places.geojson (40), events.csv (335), routes.csv (13), sources.csv (1433), README.txt (fields, date forms incl. 'by'/'c.'/ranges with earliest/latest days, check values, CC0 with quotations excluded); 1.12 MB, build stops over 5 MB. Linked from the About dialog (a 'Data' line beside 'Licences', the owner's headings unchanged) and a footer at the end of the timeline list. 'Cite this' (app/src/cite.tsx) beside 'Report a correction' on every event item, segment and place panel: plain text with the SITE_URL deep link and the access date, Copy button. New test app/tests/launch_checks.py (run by run_all.sh): files parse, CSV headers, every id resolves, 54 'by'/'c.'/range dates kept, 103 of 103 rounded segments carry research geometry, README licence, links in footer and About served, citations on a segment, a place and an event; cloud Chromium 19/19. |  |
| A5 site basics (404, robots, sitemap, canonical) | met | vite.config.ts plugin site-basics writes dist/404.html (transfer-slip colours, fonts and serial 'No 404', links to the map, timeline and About on SITE_URL; wrangler not_found_handling 404-page serves it), robots.txt (User-agent *, Allow /, Sitemap line), sitemap.xml (home, #view=timeline, #about on SITE_URL); index.html gets <link rel=canonical> to SITE_URL; claude:search meta removed from app/index.html, site/atlas.template.html (so site/atlas.html and atlas-leaflet.html) and site/streetcar-map.html. Per-view document titles (Map, Jul 1907 / segment or place name / Data and charts / Routes as operated / Ride the line: route / What ran here / A day at the depot / Timeline), map region is role=main (one banner, one main, panel complementary). scripts/deploy.sh refuses a build without 404.html, robots.txt, sitemap.xml listing SITE_URL, the canonical link, the open-data files, or with claude:search. app/tests/launch_checks.py checks all of these plus image alt text in 9 views (cloud Chromium 19/19). Note: the live site's robots.txt is Cloudflare's managed one (content-signal comments only); check_live accepts it if it contains every line of the built file. |  |
| A6 live-site check script | met | scripts/check_live.sh <url> [--dist <dir>] (curl + python3 stdlib): home page, every hashed asset it names and the chunks/fonts those load, preview-card.jpg, data files (all of dist/data with --dist, else the app's ten plus open data), ten media files, robots.txt, sitemap.xml, a missing path answering 404 (and equal to dist/404.html), canonical link, no claude:search; sha256 compare with --dist; non-zero exit on any MISS or DIFF. scripts/deploy.sh runs it with --dist after deploying. Documented in docs/HOW-TO-RUN.md section 9. Run 2026-12-14 against https://cos-rail-atlas.rollett.org/ (older deploy): 36 ok, 9 problems, all expected for a build before GOAL-5 (6 open-data files 404, sitemap.xml 404, no canonical, claude:search still present); output media/local/work/g5app/check_live-2026-12-14.txt. |  |
| B1 story engine | met | app/src/story/Story.tsx (story card, Stories dialog, opening-view links, timeline card) and App.tsx: view=story&story=<id>&step=<n> (hash.ts; written through setHash; a story entered from a link is its own history entry, Back leaves it). Each step sets the date, the view (map, Ride, Day, Timeline, Routes), sel (or, in Day, a map mark so the moving scene stays), at (eased 900 ms; a jump with reduced motion), the Day clock t and the ridden route; a Timeline step opens the full timeline with the card floating over it. Next/previous by buttons (aria-disabled at the ends, focus kept), arrow keys (not while the map, slider, a text field, tabs or a dialog has them) and step dots; progress as 'Step n of N' with dots (desktop) or a bar (phone); a live region and a document title per step. Each step lists what it rests on: events and sources open their record in the card (the event item with source, check and confidence; the source's title, holder, date, link, rights); lines, places and routes open their evidence panel with '<- Back to the story'. 'Leave the story' returns to the map at the same date. Entry points: 'Stories' in the map header and the timeline header (dialog listing the four), 'Guided stories' links on the opening Events panel, a story card in the timeline at each story's first step (named in a folded stretch too). Phone: the card in the bottom sheet, 44 px controls. Story texts unchanged (read from atlas.json 'stories'). |  |
| B2 four stories | met | atlas/stories/: story:stratton-1901-02 (9 steps), story:day-1903 (9 steps; Day view at printed Giles 1903 times plus one Ride), story:last-cars-1932 (8 steps; states the 1916-1932 gaps), story:up-the-mountain (10 steps; cog 1891-06-30, Mount Manitou Incline 1908-06-28, Red Mountain Incline 1911-1914 with closing not dated); 36 steps, every sentence mapped to a record field in media/local/work/g5/stories/review.md; build_atlas.py loads them under 'stories' and fails on unknown/no cites, >90 words, heading >60, dek >140, date out of range, sel not existing on its date; build_atlas 0 errors (report: stories 4, 36 steps); check_model 0 failures. Entry point and Timeline story card belong to the B1 app worker. |  |
| B3 story tests and review | met | Content review done: an independent fact-checker read all 86 sentences against their cited records (80 supported, 6 overstated, 3 headings unsupported; 0 unsupported or wrong sentences); all 10 required edits applied (media/local/work/g5/stories/independent-review.md). Remaining: parity checks per story once the story engine (B1) exists. / Parity per story (app worker, 2026-12-14): app/tests/story_checks.py, run by run_all.sh (Chromium) and by webkit_checks.py (WebKit): 26/26 in Chromium and 26/26 in WebKit. For each of the 4 stories: all steps render with the step's view state (date, view, sel or Day mark, framing, Day clock and scene, ridden route, timeline) and its heading and text; all cited ids resolve (116 in all: event and source records shown in the card; 45 line, place and route panels open and return to the step); arrow-key walk from step 1 to the last and back; a deep link to a middle step restores it; Leave the story returns to the map at the same date; phone 390x844 (card in the sheet, 44 px controls, progress bar, no sideways scroll, Next by tap). Once: entry points (header dialog with focus in/out, opening-panel links, timeline cards in their year), Back after entering, reduced motion (jump, no easing). a11y_axe.py: three story views added (map step, timeline step, phone), 0 serious or critical. / Final full run_all.sh in the cloud on the final code (Chromium parity rerun after the fix: 189/189): build, check_types 0, parity 189/189, launch 19/19, stories 26/26, goal5_app 13/13, flag-on model_checks 22/22, axe 14/14, Leaflet smoke 11/11, WebKit 229/229 (parity 189, axe 14, stories 26). One WebKit timeline-phone check failed once (focus left on the page after Escape closed the Filters sheet: 1 of 6 repeats, then 0 of 12; 0 of 12 on the A3 build, so the cause is a WebKit timing race, not shown to be new); Timeline.tsx now puts focus back on the Filters button if WebKit drops it: 20/20 repeats, then the WebKit suite 229/229. |  |
| C1 Sanborn index | met | gis/georef/sanborn-index.csv: all 133 files in media/public/sanborn (Colorado Springs 1883, 1886, 1886 corrected 1888, 1890, 1892, 1895, 1900, 1907, 1907 corrected to 1962 vols 1-2; Colorado City 1890, 1892, 1897, 1902; Manitou 1886-1900), each looked at; area read from each edition's key map (1907 key, Manitou key on 1907 sheet 107; 1962 volumes have text indexes only). Streetcar track: 2 sheets (1890 and 1892 sheet 12, the lead out of the Rapid Transit car house), 1 uncertain (1895 sheet 19); no 1907 sheet draws streetcar track in the streets (Pikes Peak x Tejon zoomed). Steam track 60, depot 22, car barn/power house 14. The 17 sheets of the 1907-corrected-to-1962 volumes are flagged never_trace_as_1907. Spot-checked at full size: 1892-12, 1900-16/20/24, 1902-4, 1895-19, Manitou 1895-3 and 1900-3, 1907-37/45/63/107. Finding: the 1900 sheet 20 line in E Moreno is the C&S railroad, not a street railway (research/11 says street railway). |  |
| C2 georeference 1907 track sheets | met | gis/georef/sanborn-fit.csv: 3 shipped (sanborn-1907-061 4.6/6.0 m, 063 4.7/7.6 m, 099 3.7/6.5 m RMS/max, similarity fits); 77, 112, 57, 78, 107 fail with recorded reasons. App: build_app_data.py copies overlay.outline and c2_fit rms/max into layers.json; with the Sanborn base on, each sheet's coverage outline is drawn in the slip's ink and the map credit says 'Sanborn 1907 sheets 61, 63, 99 (outlined), placed to within about 5 m (RMS 3.7-4.7 m)'; overlays load on demand. launch_checks C2 check passes (3 of 3 outlined, outlines off on other bases); parity's base-layer checks pass with the refitted overlays (WebKit run 188/189, the one failure an About heading fixed since). |  |
| C3 trace track from shipped sheets | met | Streetcar rails cannot be traced: no 1907 sheet draws streetcar track in the streets (C1). Steam track traced on all three shipped sheets (gis/georef/sanborn_trace.py: rail-pair midpoints snapped every 20 px, converted with each sheet's shipped similarity fit) into gis/rails/sanborn-1907-061/063/099-track.geojson: 61, 5 tracks (2 D&RG/Rock Island yard tracks to bumpers, 2 through tracks under the Short Line bridge, coal-yard spur); 63, 2 tracks in E Moreno (C&S & Col. Mid. R.R.) and the old power-house spur; 99, the D&RG main and a second track past the Colorado City depot. Splices (>=80% of in-sheet length within 8 m): drg-main-s, 88% on sheet 61, stored for 1907 only as era_geometries (2 through tracks; 30 m tapers; segment geometry for other dates unchanged); drg-manitou, 100% on sheet 99, its Colorado City stretch now the C3 trace (moved <=2.5 m; all dates, owner ruling 2026-12-13), tracks 1 (new steam tracks column) with the depot second track in notes. cs-2 and mt-sfe lie within 8-15 m of the Moreno tracks but 1907 is outside their dates: notes only. No streetcar corner is traced, so draw.json is unchanged. Mileage: streetcar targets unchanged; drg-manitou 5.32 -> 5.07 mi after the Manitou depot fix (ICC 5.30, not forced). / Lead: reopened until the app shows it: build_atlas.py drops era_geometries and the app draws one geometry per segment; the sheet-63 spur and the car-house lead are not read by build_app_data.py. / App part (app worker, 2026-12-14): scripts/build_atlas.py passes era_geometries [{from,to,geometry,tracks,source,trace}] into atlas.json (checked: from/to YYYY or YYYY-MM, a source, a line); the app draws one map feature per stretch of a segment's life (MapView segFeaturesOf), so seg:drg-main-s is drawn on the sheet-61 trace for 1907 and on the older line at other dates; the Day view's trains and Ride use the geometry as at the slider date (derive.ts viewAt). scripts/build_app_data.py writes the 13 traced Sanborn tracks into layers.json (sanborn_track): the sheet-63 power-house spur, the 1890, 1892 and 1895 car-house leads and the sheet 61/63/99 railroad tracks; their records give only the edition a track was drawn on, not when it was laid or taken up, so they are a dashed 'Sanborn track' layer on the Sanborn base only, with a legend entry, a credit line and hover text naming sheet and edition. Tests (app/tests/goal5_app_checks.py, run_all.sh): at 1907 the map shows drg-main-s on the trace (era s61-through-east) at a point 6.1 m off the older line and not on the older line, at 1930 the reverse; Day: 9 of 9 D&RG trains pass through the traced point in 1907 and none in 1930 (6 on the older line); all 13 tracks drawn with the Sanborn base and hidden on others. |  |
| C4 loops and yards from sheets | met | Loops: none of the 7 places recorded 'turning loop here; shape not known' (Stratton Park, Spruce, Institute, cemetery, golf club, Broadmoor, Manitou depot) lies on a shipped sheet (61, 63, 99), and the C1 index found no sheet drawing a loop, so no loop shape can be drawn. Leads: sheet 63 draws a spur from the west across S Cascade along the south wall of the old power house to a bumper (traced, s63-power-house-spur) and no track into the car sheds or shops; sheet 61 draws no track to the new Inter Urban power house or into the rail and tie yard (yard tracks and coal spur of the D&RG right of way traced, C3). The car-house lead is drawn on the 1890, 1892 and 1895 sheets (traced under C5). Crops in media/local/work/g5/sanborn/c3/. | Lead: the lead and spur traces are GIS files (gis/rails/sanborn-*-track.geojson); the app shows them only if build_app_data reads them. |
| C5 earlier editions | met | Fitted by warp.py's method and thresholds (least-squares similarity to TIGER street crossings; centrelines fitted through 5-8 block-line readings each; a street drawn on one side centred by its printed 100 ft width; Sahwatch St is in TIGER): 1890 sheet 12, 6 points, 0.97 m RMS, 1.5 m max; 1892 sheet 12, 0.83/1.18 m; 1895 sheet 19 (it draws the lead), 1.4/2.0 m. Each draws one track out of the Rapid Transit car house (Tejon and Moreno) west past the power house, curving south into Moreno Ave to the railroad track there; traced (gis/rails/sanborn-1890-012, 1892-012, 1895-019-track.geojson), the three agree within 5 m (mean 1-1.6 m). It links the car house to the steam railroad; no pre-1902 streetcar segment runs over it (none within 30 m), so nothing is spliced. Overlays kept GIS-only (GeoTIFF in media/local/georef; no WebP or overlay key): the app's Sanborn layer (layers.json sanborn list, MapView) shows every overlay at once with no date or edition choice. | Lead: to show earlier editions the app's Sanborn layer must pick sheets by date (layers.json would need an edition/date field); then warp.py can ship these three. |
| C6 Sanborn checks | met | New check 10 in scripts/check_model.py (gis/georef/check_traces.py): every traced line lies within 6 m of a drawn rail pair at points every 5 m (6 m along-line reach for labels and marks across the rails): 13 lines, 0 off; shifting all traces 10 m fails 11 of 13 (the 2 that pass run parallel to the shift). Era geometry checked for doubling back. Runs: gis/build_segments.py (0 problems), build_atlas (0 errors), build_schematic, test_geometry_lint (pass), check_model 0 failures (lint 0 faults, network islands none unlisted). Reviewed by eye: each shipped sheet's warped GeoTIFF with all lines, traces, the 1907 era line and places over it at about 0.3 m/px, plus the Manitou depot on the 1948 1:24,000 sheet: media/local/work/g5/sanborn/c6/ (sheet-061/063/099-lines.jpg, sheet-061-taper-zoom.jpg, manitou-depot-1948.jpg). Seen: traces on the drawn rails; drg-main-s's TIGER line runs west of the drawn tracks north of the trace (outside the drawn part of the right of way); Tejon streetcar line in S Tejon; drg-manitou on the sheet 99 track. |  |
| D1 timeline map pane | met | app/src/timeline/TimelineMap.tsx (in Timeline.tsx): on screens 1200 px and wider a sticky, still map beside the list (takes no input or focus) drawn at the date of the item at the top of the list (track in service then, era geometry included; roads by plat year), with that item's lines (and its places, or a photo's camera point) in red and framed; caption names the date and item. Redrawn once a frame while scrolling; with reduced motion only when scrolling stops (180 ms after the last scroll). Not rendered below 1200 px or on a phone, nor while a story card floats over the timeline. Tests (goal5_app_checks.py): pane matches the top item and its lines at three scroll positions and stays in view at 1400 px; reduced motion: unchanged during 12 scroll steps, updated after; full motion: 10 items seen during the same scroll; no pane at 390 px or 1100 px. |  |
| D2 3D consistency | met | FEATURES.models stays false. Assumed parts are one grey everywhere: the 3D viewer's 'Show what is assumed' now keeps assumed parts in the key's plain grey #b8b8b8 (was orange) and fades the rest, and its note says so; ASSUMED_GREY (MapView.tsx) is used by the viewer and by the tilted map's assumed building heights; models keep 184,184,184 for assumed parts only. The Birney's paint (an assumed entry) is now drawn in neutral greys (body 112,112,112, trim 88,88,88; models/src/common.py paint_unknown, birney-safety-car.py; the 'paint scheme' entry says so); GLB rebuilt, models/check_models.py 0 failures. Tests (run_all.sh): goal5_app_checks.py D2 static (GLB materials: assumed exactly 184 grey in all 3 models, Birney paint r=g=b; key swatch and map colour #b8b8b8) and, on a flag-on TEST build (app/tests/models_on_build.sh), the viewer's key swatch rgb(184,184,184) and its assumed colour #b8b8b8 in all 3 models; tests/model_checks.py 22/22 on that build. |  |
<!-- /goal5-table -->

<!-- goal4-table -->
## Current state: GOAL-4 checks

Brief: [GOAL-4.md](GOAL-4.md). 28 met, 3 blocked, 0 open.

| Check | State | Evidence or reason | Unblock with |
|---|---|---|---|
| A1 no bookkeeping in reader text | met | Event notes split: 319 of 329 events had research text moved from notes to a new research_note column in all-track-events.csv and its 19 origin files (media/local/work/goal4-a/split_notes.py; 5 hashed fields unchanged, CRLF kept; event ids unchanged). App shows segment/place/route notes, basis and geometry, and event check details, only under a 'How this was drawn' / 'How this was checked' (research notes) disclosure; citations drop photo file numbers, catalogue ids and OCR tags; Leaflet page likewise (build_app_data.py). Check: app/tests/reader_text_checks.py (deny-list) over all 351 timeline items, all 322 dated events in the Events tab (55 years), 40 segment + 20 place + all 13 route panels: 0 hits. Cloud: parity 148/148, smoke 5/5. |  |
| A2 plain summaries for segments and places | met | atlas/entities/summaries.csv (id, summary, basis_short): 161 rows, one per segment (108), place (40) and route (13), each <=300 characters, written from the entity's own record; build_atlas.py merges it and errors on a missing, over-long or unknown-id summary (0 errors). Panels (segment, place, route, Ride) show the summary first with 'Mainly from' and the research notes behind the disclosure; parity 'GOAL-4 A2' and 'A1/A2' checks pass. |  |
| A3 headlines for all events | met | All 329 events have a headline <=80 characters; 7 rewritten (6 cut off mid-word, 1 carrying research history), the 24 cog/incline events checked. build_atlas.py errors on a missing or over-long headline (0 errors); parity 'GOAL-4 A3' (also no unbalanced brackets) passes. |  |
| B1 cog railway opening 1891 | met | Railroad Gazette 1891-07-03 p.465 (archive.org sim_railway-age_1891-07-03_23), read on the page image: "The first passenger train over the entire length of this rack railroad ran to the Summit of Pike's Peak, June 30", about 65 people, mostly excursionists from Denver; Railroad Gazette 1891-06-26 p.458 announced the excursion. New events evt:27961671 (opens seg:mpp-1, place:cog-summit) and evt:27b0c19c, checked=page; the Wikipedia/ICC-based "opened 1891-06" event evt:49234874 withdrawn (research/track-events/withdrawn.csv); seg:mpp-1 valid_from 1891-06-30 (gis/steam-segments.csv); DPL photograph 1047316 now dated 1891-06-30. Chronicling America, CHNC and HathiTrust unreachable; no formal opening found. Worker report media/local/work/g4/cog/report.md. build_atlas 0 errors, check_model 0 failures |  |
| B2 Rock Island station 1939 | met | Official Guide Nov 1939 (IMG_5712 Table M, IMG_5713 Table 1, read on the image) prints "Colorado Springs (R.I. Sta.)" with no address; the station is the D&RG depot (place:drg-depot) by Sanborn 1900 sheet 12 (C.R.I.&P. track at the D&RG passenger depot) and the 1907 Sanborn index (D&RG and Rock Island passenger station, sheet 77), corroborated by chicagorailfan 1942/1956 (Rock Island trains at the Rio Grande station; secondary). No 1939 page names the building, so the 1939 use is inferred from 1900/1907 and 1942. atlas/links/station-place.csv row added; new seg:crip-jt (Rock Island over the D&RG from Roswell to the depot) in rt:1939-crip; gis/day-params.json: CRI&P railroad added, depot_only entry removed. Lint 0 faults, check_model 0 failures |  |
| B3 Red Mountain Incline company and dates | blocked | Company read on the page: Red Mountain Scenic Railway company (Gazette 1911-05-26 p.6), then The Scenic Incline Railway Company (1912-05-02 p.6, 1913-02-22 p.6, 1913-05-18 p.8, legal notice 1914-07-17 p.9); op:redmtn renamed. Construction began 1912-01-27 (1912-01-28 p.12); liens 1912-05-02, 1912-07-31; receivers 1913-02-21 and 1913-05-17; receiver's sale set for 1914-08-07; 6 new events, checked=page. seg:incline-2 valid_from tightened from 1912/1913-08 to 1912-01-27/1913-08-17 (no opening report found in 592+73 Gazette issues 1912-1915). Closing still 1925 from Ormes (reference): archive.org lacks the Gazette for 1913-06/07 and after 1915-04 | Gazette or Evening Telegraph 1914-1925 on PPLD microfilm, or the El Paso County district court record of case 9691 (Campbell v. The Scenic Incline Railway Company); USER-TODO.md "Red Mountain Incline closing date" |
| B4 check the new cog and incline events | met | All 24 events of research/track-events/144-cog-inclines-2026-12-13.csv checked as in VERIFICATION-2026-12-13.md (media/local/work/g4/cog/results.csv): 13 confirmed, 8 corrected (7 catalogue date ranges, 1 receivership item read in full), 3 unreachable (loc.gov 403/503: rows 14, 15, 22, checked=unreachable). 21 now checked=page; 7 ids changed and links carried (media/local/work/g4/cog/id-map.csv); 144 file and all-track-events.csv updated together (336 events). build_atlas 0 errors, check_model 0 failures |  |
| B5 secondary-only events: primary sources | met | 53 secondary-only events retried on public primaries (archive.org Gazette 1874-1915, trade journals, Colorado PUC reports, Santa Fe 1902 Manual, PPLD directory PDFs; loc.gov 503/525, CHNC and HathiTrust behind bot checks, not bypassed): media/local/work/g4/research/results.csv and report.md. Merged (media/local/work/g4/research/merge/*.py; ids old->new in media/local/work/g4/research/id-map.csv, links carried): 20 now rest on a page read on its image (checked=page), incl. 1 contradicted and corrected to the page (horse railway opened 1887-11-02 only to the college reservation, not a Colorado Ave route); 3 more keep checked=secondary with the page finding recorded (Midland Terminal lease, Ruxton closing 1930/1939 after 1930-01-01 PUC, Roswell loop directories); 29 stay secondary (16 not found, 8 unreachable, 5 secondary only; each with what would settle it in research_note); 1 (cog 1891-06) already withdrawn by B1. Segment dates from pages: tejon-n1 from 1887-11 to 1887-11-02; drg-manitou 1880 to 1880-07-26; cscc-1/2 1901-04 to 1901-04-07 and end 1920 to 1920/1923-02-20 (PUC Case 265); walnut-1 by 1900 to by 1898; cm-1/2, mt-1, ruxton-1, roswell-1..5 sources and basis updated, dates kept (Roswell 1925-01-15 already from PUC Decisions 797/801). ERJ 65:5 (1925-01-31) p.204 Roswell loop event re-read on the page by the merger and corrected (abandonment authorized 1925-01-03; track removal permitted). check_model 0 failures, mileage unchanged (1891 20.06/25.37, 1903 37.57, PUC 1926/28/30 24.11/21.87/21.87); build_atlas 0 errors; lint clean. |  |
| B6 loose ends from the verification run | met | (a) 1906-06-13 event corrected to the pages (Gazette 1906-06-13 p.1; clerk's notice 1906-06-28): council amended the CS&I east-side franchise ordinance on 1906-06-12 (loop clause struck, term to 1926-03-06) and ordered it published; no final passage found; the unsupported 'construction from 1906-06-20' dropped (evt:5292c065 -> evt:7739ffa0). (b) 1903-01-12 Canon City reprint read on the page (Gazette 1903-01-12 p.4) and withdrawn to research/track-events/withdrawn.csv: a Fremont County franchise, outside the study area. (c) 'Main = Union Blvd' confirmed on the R. L. Polk 1929 directory p.612 page image ('UNION BLVD (Nob Hill; formerly Main)'): recorded on seg:union-1 sources/notes/basis and summary; the 1909 Printers Home event's link to seg:union-1 restored from mentions to proposed. Crops: media/local/work/g4/research/crops/0613-*.jpg, 0628.jpg, 0112-*.jpg, d1929.jpg. |  |
| B7 streetcar headways and first/last cars | met | Search recorded with its yield (media/local/work/g4/research/report.md, day-params-proposals.csv, b7-gazette-hits.txt): directories 1898-1904 read on the page (1903 p.29 prints the full CS&I time schedule; 1905-1929 print none), SRJ 22:652 read on the page, Gazette 1908-09-04 owl cars read on the page; ERJ 1925 has no headway; Gazette OCR hits not read on the page are listed only. gis/day-params.json 1903 snapshot now evidenced: speed 19 km/h (SRJ 12 mph average); Manitou line printed Manitou departures 06:47-20:37 every 10, then every 14 to 23:39, speed 18.4 km/h and 7-min stand derived from the timetable (37 min town to Manitou departure, 33 back, 70-min cycle; SRJ 65/70-min round trip noted as a differing cross-check; 1907 Information Guide kept as cross-check); Cheyenne Canon line every 30, 06:10-22:40, 9-min stand for a 60-min cycle. Owl cars 1908, 1898-1901 service and other 1903 lines recorded as context_evidence with citations. build_app_data validation of bases unchanged; 1925 snapshot stays assumed (no 1920s schedule found). |  |
| B8 Midland stations and Santa Fe link | blocked | Link placed: seg:mt-sfe (2.0 km) traced on USGS 1:24,000 Colorado Springs 1948 from the east end of mt-1 at the D&RG crossing along the street-running track and up the Santa Fe yard to the depot building; place:atsf-depot-1917 moved to that building (identified by position: the only building at the depot site, 35 m from the 1907 union depot); rt:1939-mt gets mt-sfe; depot_only entry for Midland Terminal removed, so the motor cars run. Stations not placed: 1907 Sanborn Colorado City sheets 92-106 show no Midland passenger depot; topo sheets do not label stations; the Colorado City depot burned in 1931 | Colorado City Sanborn 1890-1902 sets (LOC sanborn00975), the 1907 Manitou sheets read for the Midland depot, or an ICC valuation station map; USER-TODO.md "GOAL-4 geometry worker" |
| C1 Sanborn sheet 99 splice jog | met | The 70 m jog was one guide point (-104.866594, 38.847412) read on the creek bank about 62 m off the line; the Sanborn sheet 99 track enters the sheet at S 4th (24th) St dead straight and its bearing carried west passes within 23 m of every other guide point, so the point was dropped (gis/rails/drg-manitou-west-guide.json; build_colorado_city.py re-run; drg-manitou 6564 -> 6541 m in the splice). Crops looked at: media/local/work/g4/geo/s99-all.jpg, t48-ccity.png. Lint 0 faults, check_model 0 failures |  |
| C2 1925 routes join up | met | Second approach: the four mid-segment junctions are now segment ends. west-1, loop-pp, tejon-s1 and cheyenne-1 were split at Spruce St, Tejon St, Costilla St and Fox Ave (the Broadmoor cut-off) into the old id plus west-1b, loop-pp-b, tejon-s1b, cheyenne-1b (gis/segments.csv; geometry cut from the built line into gis/overrides/<id>.geojson, so the parts sum to the old length: 6204.72, 307.45, 926.87, 3814.02 m). Links carried: 29 event-segment rows added and 2 moved (the Huerfano St railway-crossing events to west-1b), service-segment for rt:1903-manitou, rt:1903-canon, rt:1925-1..4, day-params rings and terminals, schematic shared loop, check_model Cañon path. Route 3 gets west-1b, loop-cascade, loop-pp, loop-pp-b (model link, assumed: the W Pikes Peak Ave track on the ERJ map has no segment); route 4 gets loop-pp-b. The app rule (rideSteps port, media/local/work/g4/geo2/chain.py) finds no gap in routes 3 and 4; route 2 runs North Tejon to Stratton Park in one piece, its Broadmoor branch being a second terminus (see USER-TODO). check_model 0 failures, mileage unchanged (20.06/25.37/37.57/24.11/21.87/21.87, Cañon 5.06), lint 0 faults, islands clean |  |
| C3 Santa Fe south and Short Line west | blocked | Santa Fe south drawn: seg:atsf-2 (16.0 km, atsf-1 south end to the east edge near Fountain) on the TIGER track that lies on the symbol the USGS 1:24,000 Colorado Springs 1948 and Fountain 1948 sheets label Atchison Topeka and Santa Fe; drg-main-s spliced onto the Denver and Rio Grande Western by Kelker (gis/rails/drg-kelker-1948-trace.geojson, traced on the 1948 sheet), where the TIGER line it used was the Santa Fe; elsewhere the two run 20-45 m apart and share the line (pair exception); rt:1939-atsf linked. Crops looked at: media/local/work/g4/geo2/cs48-split.jpg, chkA.jpg, chkB.jpg, v-cs48.jpg, v-fo48.jpg. Short Line west of -105.0 not drawn: TNM has no 1901-1920 sheet there (Pikes Peak 1894/1901 predate it; Big Bull Mountain 1:24,000 1951 shows Gold Camp Road and Old Stage Road both reaching Clyde); the 1913 Pike National Forest map (archive.org CAT31437390) draws the railroad through Clyde but too small to trace; GLO records not reachable | A 1901-1920 GLO plat of T15S R68W/R69W, an ICC valuation map of the Short Line, or a 1910s large-scale map of Clyde-Cathedral Park; USER-TODO.md "GOAL-4 geometry worker" |
| C4 topo tiles tested | met | Tested, not removed: warp_topo.py's 2 x 2 cut is now cut_tiles(); build_app_data.py topo_entry() writes a tiled edition's tiles (url + bounds) into layers.json (it used to fail on a tiled edition); the app draws one image per tile at its bounds (MapView overlayParts), the Leaflet template a featureGroup of tiles. Fixture app/tests/fixtures/topo-tiles (64 x 48 px, 4 colours, made by app/tests/make_topo_fixture.py through cut_tiles and topo_entry). Parity 'GOAL-4 C4': each tile's source has its own bounds and the screen shows its colour at 5 points per tile; nothing fetched before the topo base is chosen. Cloud parity 154/154. Left: scripts/build_site.py (not this worker's file) still reads m['file'] and would fail on a tiled edition; no edition is tiled today (all under 3 MB). |  |
| C5 Leaflet fallback parity | met | Leaflet page (site/atlas.template.html; app copy via build_app_data.py): the credit carries the app's nominal-curve sentence (rounded-track page only), cog railway and inclines in the cog ink #2f6b3f, 2.5 px, with rack teeth (8 px dashed), open line ends as rings (app style, with their reason; data ends plus map-edge ends as geo.ts edgeEnds), legend entries, and the About dialog's 'Free to reuse' section. app/tests/prototype_smoke.py extended: 10 of 10 (5 years + 5 C5 checks: credit, cog styling 3/3 with rack, 7 rings with tooltips, About sections equal to the app's). |  |
| D1 third visual review | met | Third visual review: two reviewers (media/local/work/vr3/A/findings.md 18 findings, B/findings.md 36, with screenshots), then one fixer. Fixed 44: A1 A2 A5 A6 A9 A10 A14 A15 A16 A17 A18, B1-B13 B15-B30 B32 B33 B35 B36 (B29 = A16). Decided by the run, owner may change (7): A3 topo edition named in base control, credit and a note; A4 in-map notice for the blank strip west of 105 W (no fallback sheet); A7 USER-TODO research queue item 9; A8 out-of-area viewpoint card, no fly; B14 'probably the joint D&RG depot (inferred ...)'; B31 one history entry per Map/Timeline click; B34 Leaflet bundled into dist/vendor/leaflet. Left 3 (A11 A12 A13: segment geometry, outside this fixer's files; GIS lane). Recorded in docs/VISUAL-REVIEW.md 'Third review (2026-12-14)'. App source media/local/work/vr3/fix.tgz; new parity checks app/tests/vr3_checks.py (29) and reader_text_checks.run_more (2; deny-list extended, Day panel, boards, simpler map). Cloud run_all.sh: build ok, check_types 0, parity 185/185, WebKit parity 185/185, axe 11/11 (WebKit 11/11 on rerun after one WebKit internal error), Leaflet smoke 11/11. Device: build_atlas 0 errors, check_model 0 failures, build_site, build_app_data, check_types 0 problems. Every fixed item re-shot at 1440x900 and 390x844 and looked at. |  |
| D2 timeline photos | met | 42 timeline photos (17 positioned + 25 new whose place is named in the title: assets/manifest.jsonl place_named/place_basis) as webp thumbnails <= 40 KB (max 23.9 KB, lazy) linking to the full image (new large ones as 1600 px copies); added payload 4.20 MB (<= 6 MB); build_app_data.py refuses a picture whose pd_basis is not commit-eligible (check_public_media.py rule) and leaves out the 7 pages of the 1910 employee timetable. Thumbnails are generated into app/public/media (git-ignored), not committed. Parity 'GOAL-4 D2' passes (42 of 42 in the timeline, all lazy). |  |
| D3 Day view polish | met | Day view: size floor (a streetcar >= 20 px at the opening zoom) and a light edge round each car; the vehicle popup shows a scale of what is evidenced (solid cell per evidenced item, open per assumed, aria-label 'What is evidenced: n of m'); past 10 years the panel says plainly that the trains run to the nearest dated timetable (#day-gap). Scheduler: a route with day-params 'by_end' runs each end at its own printed first/last minutes and headways (endDepartures/oneWay in dayscene.ts); parity 'GOAL-4 D3' x2 pass (1903 Manitou car leaves town 6:00 a.m. and last 11:02 p.m., Canon car leaves the canon 7:12 a.m. and last 11:12 p.m.) using app/tests/fixtures/day-by-end-1903.json because gis/day-params.json has no by_end yet (the worker may not edit it): the lead should paste the two by_end blocks from that fixture into the 1903 routes. |  |
| D4 performance budget | met | First load 1.04 MB transferred (gzip, as a static host sends text; 4.93 MB uncompressed, 16 requests), no overlay image (overlays are added to the map when their base is first shown; the topo base fetches one edition) and no Timeline, Day (new dayKit chunk, 35 KB), 3D or Leaflet code; parity 'GOAL-4 D4' measures it. A host that does not compress would send 4.93 MB (atlas.json alone is 2.6 MB). |  |
| D5 WebKit regressions guarded | met | Playwright WebKit 26.6 in the cloud runs the whole parity suite (it has WebGL there, so not only the non-WebGL checks), including the history-write counts (HASH and DAYMOVE checks), and the axe run: app/tests/webkit_checks.py (ATLAS_BROWSER=webkit for parity.py and a11y_axe.py). Final run: parity 154 of 154, accessibility 11 of 11. Fixed on the way: the Day chunk import is retried once (WebKit reported 'Importing a module script failed' when a test reloaded mid-load); parity's tests in goal4_checks no longer reload a fresh page. Listed: WebKit reports this host's data requests cut off by a test's page.reload() ('... due to access control checks') as page errors; parity counts them apart in WebKit only (9 in a run). Two earlier WebKit runs stopped on a 30 s selector timeout (#day-now, #side h2) that did not recur; webkit_checks.py fails loudly if parity stops before its summary. |  |
| D6 accessibility re-check | met | app/tests/a11y_axe.py: axe-core 4.14.1 (dev dependency, injected from node_modules by the test) on six views with reduced motion (map, selection panel, timeline, About, Day controls, phone): 0 serious or critical (WCAG 2.0-2.2 A/AA rules); one target-size fix (disclosure summaries 24 px high). Keyboard: Escape closes About and returns focus, Back from a selection puts focus on the tab list, Day play by Space with the reduced-motion note, timeline search by Tab. 11 of 11. |  |
| D7 link preview card | met | app/index.html (vite plugin in vite.config.ts) and the Leaflet page (build_app_data.py preview_tags) carry title, description, og:title/description/type=website/url/site_name/image with width, height and alt, twitter:card=summary_large_image, favicon (app/public/favicon.svg, transfer-slip palette) and theme-color #f1c3ae. Card app/public/preview-card.jpg 1200 x 630, 109 KB, made by scripts/build_preview_card.py from the built app (1909 map, League Gothic title, no photos). SITE_URL from env or app/site.json makes og:url/og:image absolute (checked with a test build). Parity 'GOAL-4 D7' passes. |  |
| E1 docs match the app | met | README.md (counts from atlas/dist/report.md; views list; rebuild and tests pointing to HOW-TO-RUN), docs/PLAN.md (views table as built: map, Events, Data, Routes, schematic, Ride, Here/field, Day with moving vehicles, Timeline, About, viewpoints, 3D hidden behind FEATURES.models, Leaflet fallback; deep-link list checked against app/src/hash.ts incl. t=, pt=, step=, timeline q/from/to/f/id, #about; data-work counts 108 segments, 335 events, 40 places), docs/DATA-MODEL.md (checked/checked_how/checked_on and research_note on events; summaries.csv and the reader-text rule; date_estimated/date_basis; routes, station-place and service-segment links; event id hash and carrying links; segment splits; gis/draw-params.json and gis/day-params.json; topo JSON fields incl. uncovered and tiles; dropped the never-built lines.csv/line-segment.csv), new docs/HOW-TO-RUN.md (.venv and requirements.txt, the 17 rebuild steps in order, --no-app and never npm on the Mac, cloud test procedure: tar without node_modules/dist/.impeccable, npm ci, build, parity, Leaflet smoke; publishing the private artifact; SITE_URL for the preview card). USER-TODO.md pruned (done items removed: licences, C&H read, Davis & Hennigar, cog opening, 1894 sheet, Rock Island station, C2, Institute St, Fontanero, Colorado City corridor, street quick extras, trains-only day) and regrouped into Owner decisions (9), Owner errands (sign-in, visits, purchases; email drafts kept verbatim), Research queue (Claude) (8), each with its unblock wording; duplicates merged (1890s lines, sheets 37/77/78, Midland stations, 3D model leads). |  |
| E2 one command for cloud tests; rebuild.sh updated | met | rebuild.sh half done: scripts/rebuild.sh uses .venv when it works on the machine (falls back to system python3 with a check for shapely/pyproj/numpy), comments the GOAL-4 build_atlas checks (summaries, headlines, checked values, date_basis), checks the app-data inputs no step regenerates (draw-params.json, day-params.json, every gis/topo/usgs-topo-*.json and its overlay file or tiles), notes that build_app_data runs the fillet and day-params validation, and takes --no-app / SKIP_APP=1 so npm is never run on the Mac. Tested end to end on the device in one foreground call: sh scripts/rebuild.sh --no-app rc 0 in about 4 s (check_model 0 failures, lint 0 faults, 'app data inputs ok: 4 topo editions', audit 0 errors). Open: app/tests/run_all.sh (app worker). app/tests/run_all.sh: npm ci when node_modules is missing, npm run build, check_types, parity.py dist (with its timeline, corners, reader-text and GOAL-4 checks, plus per-suite lines), webkit_checks.py, a11y_axe.py, prototype_smoke.py (Leaflet dist as argument or LEAFLET_DIST, else npm i leaflet@1.9 in a scratch folder); one summary line per suite, non-zero exit on any failure; one line in docs/HOW-TO-RUN.md. Run in the cloud: every suite ran; its two failures (a D2 file left out of the data copy by this worker's tar, a WebKit timeout) were fixed or did not recur; the final runs: build ok, check_types 0 problems, parity 154/154, WebKit 154/154 + 11/11, axe 11/11, Leaflet smoke 10/10. |  |
| E3 audit warnings | met | scripts/audit.py: 15 warnings -> 1, 0 errors. Fixed: keep_local set on the 6 raw USGS GeoTIFFs (1894 x2, 1901 x2, 1951 24k Pikes Peak, 1948 24k Manitou Springs) in assets/manifest.jsonl; manifest entry ppld-directory-1906-txt for the in-use text layer media/local/directories/1906-07.txt; the orphan media/local/directories/1906-07.pdf (byte-identical to ppld-directory-1906-793014) and the 1890/1892 duplicates moved to media/local/work/_to_delete/ (README.txt lists them; deletion is off). The 6 'same URL' warnings were crops and text layers carrying their parent's URL: audit.py now skips assets with derived_from in that check. Remaining: '35 data values without source_url', explained in the report's notes (all 35 cite a printed page, Cafky & Haney 1983, which has no URL). |  |
| E4 gitignore | met | .gitignore adds .agent/, .agents/, .claude/, .codex/, .gemini/ (the repo tracks nothing there), app/.impeccable/review/ and app/tests/*.png. git status --short shows no untracked files except the app worker's in-progress files (app/src/data/dayKit.ts, app/tests/fixtures/, app/tests/goal4_checks.py, app/tests/make_topo_fixture.py, app/tests/run_goal4.py) and docs/HOW-TO-RUN.md (E1). The four PNGs already tracked in app/tests/ stay tracked until the lead runs git rm --cached (USER-TODO housekeeping). |  |
| F1 better 3D models | met | Rebuilt by script from parameters (models/src/common.py rewritten: real wall openings by polygon extrusion, PBR colour/roughness materials, one glTF node per part, provenance 'parts' list mapping every node to its parameters or an 'assumed' entry; assumed parts grey 184). Power house 1902 (0.14 MB, 27 parts, 5 assumed): 13 arched east windows with sash and muntins, pilasters, stepped end walls with coping, 3 arched engine-room end windows, roof rising to the monitor, brick band; stack 32 ft octagonal concrete base + 152 ft steel, 10 ft inside (SRJ 1903 p.649); flared cap shape from ERJ 1909 Plate XV, size assumed (grey); ground = Sanborn 1907 sheet 61 block 300 (no siding drawn). Car house 1902 (0.13 MB, 27 parts, 4 assumed): open front between 2'3" piers and centre column, lintel band, corbel table and flag coping, side walls following the 13 clear heights of the SRJ section, pilasters (Sanborn 24x4 in), 16 in walls (Sanborn), six tracks and open pits (plan), four gabled skylights with two vents each (section; length from Sanborn); door layout, rear openings and Tejon St leads grey. Birney (0.12 MB, 27 parts, 6 assumed): 8 windows with sash and guards, 3 end windows on a chamfered end (Brill fig. 4), folding doors, belt rail, arched roof with hoods, 3 vents, bumpers to 27'9 1/2", headlights, fender and wheel guard, 24 in wheels on 8 ft wheelbase with 12 ft spring-base frames; trolley poles, underframe, seats and floor grey. models/check_models.py extended (node<->part mapping, sourced parameter or assumed flag, grey iff assumed, <=1.5 MB, reference-only sources flagged): 0 failures on the Mac (build_models.py). |  |
| F2 3D viewer quality | met | app/src/models/ModelViewer.tsx rewritten: hemisphere + low sun with PCF-soft shadows on the model's ground and a shadow-only plane, neutral tone mapping; a default camera per model from its provenance 'view' (azimuth, elevation, distance, frame_exclude, target_y_m); a 1.75 m slate scale figure and a round-length scale bar (canvas label, no fetch) beside the model, both stated in the side panel; a 'Show what is assumed' toggle (assumed parts orange, the rest faded; aria-pressed); orbit limits (never below ground, min/max distance, pan kept near the model); arrow keys, +/- and Home; reduced motion: no damping and render on demand; level of detail hides 'detail' parts when far; provenance as prose (model summary) with 'What is assumed' listed and the parameter table, parts list and sources behind a closed disclosure. New app/tests/model_checks.py (test build with FEATURES.models forced on, SwiftShader, strict content policy: connect-src 'self', no other hosts): 22 of 22 pass (draws, prose and closed disclosure, scale figure/bar, assumed toggle, keys/limits/Home, no console errors, no policy violations, no foreign requests, reduced motion renders only on demand). Full parity on that flag-on test build: 191 of 191 (the VR3 B1 model check now opens the disclosure before reading the table). Published build keeps FEATURES.models = false. |  |
| F3 more 3D models where evidenced | met | models/candidates.csv re-scored 2026-12-14 against Sanborn 1907 sheets 61, 63, 77, ERJ 1909 Plate XV, SRJ 1903 pp.647-652 photos and drawings, the Brill 1920 catalogue, and new public searches (Engineering News 1889-12-07 via catskillarchive: 25 tons, three pinions, 50-seat cars, no dimensions; archive.org searches for a 1916-19 Santa Fe station description and an 1893 American Engineer Pike's Peak item: nothing usable; LOC/Detroit Publishing: no Colorado Springs D&RG depot view). New facts: D&RG depot footprint and wall heights on Sanborn 1907 sheet 77 (stone waiting rooms 1 1/2 storeys, 16 ft; baggage and express 13 ft). No further candidate has footprint or length + a height or section + a view I could examine, so none was built beyond the three rebuilt in F1; a cog-cars row was added. What each lacks is in USER-TODO.md, research queue item 10 (D&RG depot: a roof-form view with clear rights; Santa Fe depots: plan/dimensions (Harrison drawings) and views; cog engines and cars: principal dimensions; Incline cars: everything; CS&I classes: width, height, truck centres). |  |
| F4 3D recorded, not shipped | met | Models committed under models/ (src scripts, parameters, provenance; dist GLBs 0.12-0.14 MB) and listed in app/public/data/models.json by the build_app_data.py model section (3 models: birney-safety-car, csi-car-house-1902, csi-power-house-1902; regenerated on the Mac with media/local/work/g4/models/run_models_section.py, which runs only that section). Published build keeps FEATURES.models = false (app/src/features.ts unchanged); flag-off cloud run_all.sh: build, check_types 0, parity 185/185, WebKit 196 passed, axe 11/11, Leaflet smoke 11/11. Screenshots (flag on, test build, local only): media/local/work/g4/models/shots/csi-power-house-1902.png, media/local/work/g4/models/shots/csi-car-house-1902.png, media/local/work/g4/models/shots/birney-safety-car.png (each also with -assumed.png showing the assumed parts in orange). |  |
<!-- /goal4-table -->

<!-- goal3-table -->
## Current state: GOAL-3 checks

Brief: [GOAL-3.md](GOAL-3.md). 21 met, 1 blocked, 0 open.

| Check | State | Evidence or reason | Unblock with |
|---|---|---|---|
| A1 geometry lint | met | gis/geometry_lint.py, run by scripts/check_model.py in every rebuild: doubled-back lines, disjoint parts, unexplained closed loops, overlaps over 100 m between segments in service together, loose steam-line ends; gis/test_geometry_lint.py seeds one of each fault and is run by rebuild.sh. First run found 18 faults: 3 doubled-back streetcar lines (fixed 2026-12-13 by the shortest-path rule), the drg-main-n loop, 10 disjoint steam lines, 4 overlaps (3 were successor segments on the same ground, now treated as handovers; elpaso-5 now starts when elpaso-2 ends). 0 faults now; 6 loose ends listed with reasons in gis/geometry-exceptions.csv |  |
| A2 steam lines join up | met | Steam lines with stated ends (path_from/path_to in gis/steam-segments.csv) are built as one path through their TIGER pieces: the Manitou branch stub past the main line, the D&RG north-line loop, the doubled Midland Expressway carriageways and the unconnected Santa Fe spur are gone; drg-main-n and drg-main-s meet the Manitou branch at one junction. Ends touch another segment or place, run off the map, or have a reason in gis/geometry-exceptions.csv. The Midland and the D&RG Manitou branch share one corridor (Midland Expressway) only east of about 21st St. West of there the D&RG has its own line: through Colorado City from Sanborn 1907 sheet 99 and the 1948 1:24,000 topo, and west of about 31st St from the northern of the two railroad symbols on the 1909 1:125,000 topo (refit 2026-12-13, gis/rails/trace_1909_125k.py; the 1893 sheet letters the southern one Midland). The D&RG line now runs on through east Manitou to the D&RG Manitou depot (place drg-manitou-depot, Sanborn 1907 sheet 112), traced on the 1909 1:125,000 sheet where it draws railroad, Manitou Ave and streetcar as one band (gis/rails/drg-manitou-manitou-end.geojson). Its length is 5.34 mi against 5.30 mi Colorado Springs to Manitou in the ICC Valuation (vol. 26); cm-1 is 5.30 mi and mt-1 5.82 mi (UTM 13N). The resulting 650 m overlap with streetcar manitou-1 is listed in gis/geometry-exceptions.csv for that pair only (other column) |  |
| A3 steam lines against the 1909 topo | met | gis/topo/trace_topo.py traces the railroad symbol on the 1909 sheet near each steam line (gis/topo/rails-1909.geojson, each trace looked at on the sheet); per-segment median and maximum distance in docs/STATUS.md (GOAL-3 run). 11 of 12 compared segments pass (medians 8–56 m). drg-manitou, refit 2026-12-13 onto the northern railroad symbol west of Colorado City, is median 8 m, max 64 m; it now ends at the D&RG Manitou depot rather than at Manitou Ave, its east-Manitou extension traced on the sheet's combined railroad, road and streetcar band (positions there good to about 60 m) (was 64 and 208; gis/topo/rails-1909-colorado-city-report.json). cm-1 and mt-1 keep a 208 m maximum in their west 1.5 km because the trace there locks onto that northern symbol, now the D&RG line; a narrow trace along cm-1 finds the southern (Midland) symbol within about 32 m. cm-2 fails (240 m) and is listed with a reason: a retrace was tried and rejected because the sheet draws the railroad and Manitou Ave as one band in the town. incline-1 runs off the sheet |  |
| A4 Sanborn sheets | blocked | Sheet 99 (Colorado City) is georeferenced with 5 control points, RMS 3.7 m (gis/georef/sanborn-1907-099.json; 1907 street names matched to today's through the 1917 renaming, Westside Pioneer 2012-01-05), and shows on the Sanborn base layer. Tried for the others: (1) street intersections read on full-size crops and matched to TIGER 2024; (2) an inventory of every 1907 intersection on each sheet that still exists in TIGER. Sheets 37 (4 usable intersections; Bijou and Kiowa now curve round a block), 77 (3) and 78 (4) lie in the Monument Creek and I-25 corridor, where the freeway removed the streets between Sierra Madre and the creek; 107 is a set of insets along Ruxton Ave with one usable street; 112 has 5 intersections, but four of them meet in the Manitou plaza round the fountain, so their centres cannot be read to the street. Only 1 of the 6 listed sheets reaches 5 control points; the check needs 4 | A pre-freeway street map of the creek corridor that can be georeferenced (a 1950s city street map, or the 1:24,000 1950s topo), or the owner's ruling that railroad crossings and bridge abutments may serve as control points, which would give sheets 37, 77 and 78 their fifth point |
| A5 depots and loops at building level | met | atlas/entities/place-footprints.geojson: four buildings traced on the georeferenced sheets and shown on the map (click opens the place): the CS&I car sheds 1-4 and the old power house (sheet 63, about 3 m), the 1902 CS&I power house (sheet 61, about 10 m; drawn 9% longer than SRJ 1903 gives), and a new place, the D&RG Colorado City freight and passenger depot (sheet 99, about 4 m; Westside Pioneer for its dates, low). Place coordinates now come from the footprint centroids. No sheet draws street-railway track (doors are drawn at the car sheds, not track), so no track was traced. The Santa Fe 'Union Depot' on sheet 57 is left at a point: that sheet has one control point and no rotation (about 15 m) |  |
| B1 highways | met | gis/street-years-manual.csv gives opening years for every limited-access road in the TIGER base, applied over the plat dates by gis/date_streets.py (32 pieces): I-25 / US 85 / US 87 1960 (CDOT I-25 history: Monument Valley Freeway opened 1960-07-01); Midland Expressway and its US 24 duplicate 1964 (CDOT US 24 West fact sheet); MLK Bypass (US 24 east), its Fountain Blvd interchange and the Hancock Expressway are not drawn on the 1951 topo (checked on the sheet) and no opening date was found, so they show from 1952 (precision 'after'). Pieces running beyond the map area are not split (stated in the file) |  |
| B2 Manitou plats | met | The Manitou Springs subdivision layer (264 polygons) has no dates, but its DOCUMENT numbers are the county's: 252 of 253 match the Colorado Springs layer, which gives their recording dates (media/local/work/cos-subdiv/manitou-subdivisions-dated.geojson, local). date_streets.py reads both. Most Manitou plats were already in the city layer; 8 road pieces changed year |  |
| B3 plat dates against period maps | met | 120-piece seeded sample (gis/street-sample.csv) read on the 1893, 1909, 1942 and 1951 topos from contact sheets, one in ten checked by me; 112 with readings: 83% consistent, 11% drawn before their plat year, 6% absent more than 10 years after it (docs/STATUS.md). Causes: roads older than their subdivision and replats of the original town (sampled pieces corrected in gis/street-years-manual.csv; the rest listed in USER-TODO), and paper streets (listed, not corrected). Davis & Hennigar panels excluded: their scale could not be confirmed |  |
| B4 undated pieces | met | All undated pieces inside the 1909 sheet read by road name (94 names): 79% of the undated length dated from the first topo that draws it, or 'after 1951' where the 1951 sheet shows open ground; the other 21% listed as unresolvable with readings (gis/street-check/undated-results.csv). Undated pieces 625 -> 538 |  |
| B5 street names of the time | met | The map labels streets (HTML labels from data/labels.json, so no glyph server is needed). atlas/entities/street-names.csv holds 23 names that differ before the 1917 annexation (Huerfano St for Colorado Ave east of 21st St, Manitou Road, Colorado City's Washington, Jefferson, Monroe, Jackson, Rosita, Plateau, Telluride and Main, the west-side Hayes, Lincoln, Park, Rosita, Elm and Ash, and Colorado City's 1st to 7th Sts), from Westside Pioneer 'Streets changed with annexation' (2012-01-05) with the 1895 Davis & Hennigar and 1907 Sanborn readings where they apply; the ordinance date is not given, so 1917 is the bound and the start is the plat or the 1890s renumbering, as each note says. A historic label opens its source and note. Parity check: Huerfano St in 1905, none in 1925. Segment street fields unchanged |  |
| C1 routes as operated | met | atlas/entities/routes.csv (13 routes in 3 snapshots: SRJ 1903 two lines; ERJ 1925-06-06 route map, five routes, read from the page image; Official Guide Nov 1939, six train services grouped from 25 listed trains) and atlas/links/service-segment.csv (53 links, each with its source). check_model fails if a linked segment is not in service on its route's date. The Routes tab colours the map by route for the nearest snapshot, says which, and lists headway (given only by SRJ 1903, system-wide 7.5–30 min, and the 1939 train counts) and source. Not tied: other 1903 lines (not described as routes), the 1925 central loop (shared), tejon-n3 (conflict with its PUC closing date, noted in the route) |  |
| C2 schematic map | met | scripts/build_schematic.py generates atlas/dist/schematic.json from the route links (parameters in gis/schematic-params.json; radial compression, grid snap, two-leg octilinear edges, parallel offsets): 1903, 1925 and 1939. Shown in the Routes tab, follows the slider to the nearest snapshot and names it; clicking a line opens the segment's evidence panel. Generated output is untidied: the 1939 diagram has crossings without junctions |  |
| C3 depot departure board | met | Depot panels list trains from the timetable nearest the slider (atlas/entities/timetables.csv: Official Guide Nov 1939; D&RG System Time Table Dec 1909, nine through trains transcribed from research/data/115 into research/timetables/), named with its distance in years; station names map to places by date in atlas/links/station-place.csv. Depots without a timetable say so. No interpolation |  |
| C4 phone layout | met | Below 860 px the map fills the screen and the panel is a bottom sheet (38%/86% of the height); slider, buttons, selects and the sheet handle are at least 44 px; legend hidden. Parity test at 390x844: no horizontal overflow on the map or Data tab, model viewer fits the screen |  |
| C5 fallback kept honest | met | atlas-leaflet.html is built from the same atlas.json, so it has the fixed geometry; site/atlas.template.html and build_site.py now show streets from their plat year; a banner at the top says it is the simpler map and links to the full atlas. app/tests/prototype_smoke.py app/dist atlas-leaflet.html: 5 of 5 years, streets grow 15→51 plat-year groups 1890→1932 |  |
| C6 tests and docs | met | app/tests/parity.py now 25 checks (C1 three, C2, C3, C4 added), all pass against app/dist; docs/PLAN.md views, stack and data-work status updated; README.md says how to run the app (npm run preview / dev) and every test |  |
| D1 SRJ 1903 photographs | met | The 11 photographs on Street Railway Journal 22 (1903) pp.646-650 are cropped as public-domain assets srj-1903-p646a-e, p647a-b, p648a-b, p649a, p650a (manifest entries derived from the page images): the private right of way toward Pikes Peak, four Stratton Park views, two views on the line near Manitou, the power house boiler room, engine room and generators, and the new car houses on Tejon. pp.651-652 hold plans only. Positions given only as far as the captions and the article make them clear (park, building, street or stretch of line); bearings only where the caption names the peaks in view |  |
| D2 twelve pinned photos | met | 12 public-domain images now have positions inside the map area (assets/camera-positions.csv): the 10 SRJ 1903 photos above that can be placed, and two plates whose titles name the place and the peak in view (Pike's Peak from the Garden of the Gods, 1892; Pike's Peak from Briarhurst, 1898; coordinates from Wikipedia/NRHP). They show as photo pins within 5 years of their dates. The five earlier positions (Pikes Peak summit, Palmer Lake) are outside the map area |  |
| D3 near-miss models | met | Up to three searches per near-miss (subagent; the D&RG depot lead checked by me): no subject now qualifies, so no model was built. models/candidates.csv records the searches and leads for the power house, D&RG depot (one DPL view, rights not evaluated), Santa Fe depot (drawings located at PPLD by the NRHP nomination), Brill/Laclede cars and cog engines (weights and cylinders only); the leads are in USER-TODO |  |
| D4 models on the map | met | models.json now carries each model's height (from its glTF) and whether the height parameters are sourced; the map draws modelled buildings as fill-extrusions at their footprint when tilted more than 10 degrees (compass control or right-drag), brown where the height is sourced (the 1902 car house, 8.5 m from the SRJ 1903 section) and grey where assumed. Parity check A5/D4 passes |  |
| E1 STATUS current state | met | docs/STATUS.md opens with the GOAL-3 table, headline numbers and open caveats (scripts/status_table.py from docs/goal3-checks.csv and docs/goal3-caveats.md); the GOAL-2 section follows under its own heading, unchanged except the heading; 3 superseded log statements on photo positions carry a dated note, the A3 table cell for cm-2 corrected, log entries added for B1-B2, B5, A4-A5 and D1-D4 |  |
| E2 rebuild test republish commit | met | bash scripts/rebuild.sh: rc 0, check_model 0 failures, geometry lint 0 faults, audit 0 errors; against app/dist (cloud, headless Chromium): parity 27 of 27, prototype smoke 5 of 5 years with streets growing 15->51 groups, strict-CSP model viewer 0 errors; artifact republished as version 1797174552-f098 (82 files: street labels, footprints and extrusion, Sanborn sheet 99, SRJ 1903 photos); committed |  |

### Headline numbers

- media: 975 (277 publishable)
- segments: 108 (90 streetcar, 18 steam/cog/incline)
- segments with a page-checked event or a basis note: 108 of 108
- places: 40 (5 without coordinates; 25 with estimated dates)
- events: 335 (high 97, medium 174, low 64; page-checked 295, quote in OCR 0, secondary only 32, unreachable 8, not checked 0)
- events linked to a segment or place: 257 of 335
- events linked or scoped (system-wide / steam-other): 322 of 335; unresolved: 13
- services: 34
- routes as operated: 13 (3 snapshots; 77 segment links)
- claims: 16
- positioned public-domain photos inside the map area: 12
- street labels: 3742 (66 with a historic name)
- 3D models: 3
- georeferenced Sanborn 1907 sheets: 3

Length and geometry checks (scripts/check_model.py, run by every rebuild):

- GOAL A: end of 1891, route miles (Gazette 1890-09-06, 1892-01-01): 20.01 (target 22.0 ±10%)
- GOAL A: end of 1891, track miles (Gazette 1892-01-01 p.15): 25.31 (target 28.0 ±10%)
- GOAL A: 1903 track miles (SRJ 1903): 37.52 (target 39.0 ±10%)
- GOAL-2 A1: PUC road operated 1926-01-01: 24.06 (target 24.56 ±5%)
- GOAL-2 A1: PUC road operated 1928-01-01: 21.82 (target 22.46 ±5%)
- GOAL-2 A1: PUC road operated 1930-01-01: 21.82 (target 22.4 ±5%)
- GOAL-2 B3: Cañon line, 1891: 5.03 (target 5.0 ±15%)
- GOAL-2 B3: Austin Bluffs line, 1891: 4.67 (target 5.0 ±15%)
- routes: 13 routes, 77 links checked against their snapshot dates
- geometry lint: 0 fault(s); 8 listed exception(s)
- network islands: none unlisted (1871-1971, 0 listed)
- sanborn traces: 13 traced lines within 6 m of drawn track; 1 era geometry checked

### Open caveats

- **Sanborn 1907 (A4, blocked).** Three sheets are georeferenced (61, 63 and 99). Sheets 37, 77 and 78 (37: Boulder Crescent, Bijou and Kiowa west of Cascade; 77: the D&RG and Rock Island passenger depot, Huerfano viaduct and gas works; 78: the D&RG and Rock Island yards and freight depot) lack five usable control points, even with railroad crossings allowed (owner ruling 2026-12-13) because I-25 removed the grid between Sierra Madre and Monument Creek; 107 (Ruxton Ave) is all insets; 112 (Manitou plaza) needs a closer reading. See USER-TODO.
- **Street dates are plat dates.** A plat is a street on paper. In the B3 sample, 83% of dated pieces agree with the period topos, 11% are drawn on a map older than their plat (country and estate roads later platted, replats of the original town) and 6% are absent more than ten years after it. Only the sampled pieces were corrected. 538 pieces have no date and are drawn dashed in every year; 21% of the undated length inside the 1909 sheet cannot be resolved at 1:125,000.
- **Historic street names** (23 rows, 66 labels) rest on one secondary source, the Westside Pioneer "Cobweb Corners" column of 2012-01-05, plus the Huerfano St name east of the Colorado Ave split. A period map or directory would be a better source for each.
- **Steam lines against the 1909 topo (A3).** 11 of 12 pass. cm-2 (Colorado Midland in Manitou) lies about 240 m from the traced railroad and was not retraced: at 1:125,000 the railroad and Manitou Ave are one band. The Midland (cm-1, mt-1) and the D&RG Manitou branch are drawn apart west of about 21st St since the 2026-12-13 refit; the D&RG line follows the sheet's northern railroad symbol (median 8 m, max 64 m) and stops at Manitou Ave, short of the Manitou depot. cm-1 and mt-1 show a 208 m maximum in their west 1.5 km only because the automatic trace there follows the northern (D&RG) symbol; the southern symbol, which the 1893 sheet letters Midland, lies within about 32 m of cm-1 on a narrow trace. Through Colorado City the D&RG line lies up to 64 m from the 1909 trace, where the sheet draws one railroad and the Sanborn and 1948 sheets separate two.
- **Routes as operated** come from three sources only (SRJ 1903, the ERJ route map of June 1925, the Official Guide of November 1939). The private right of way west of Colorado City is not modelled, so the 1925 Manitou route measures 5.7 mi against the ERJ's "about 6" and SRJ's 6.5.
- **Photo positions** are at the level the caption supports: a park, a building, a street or a stretch of line. Bearings are given only where a caption names the peaks in view. The power-house interiors are pinned at the building.
- **Carried over from GOAL-2:** 1921 and 1923 network length +14.9% and +13.4% against the PUC (eight candidate segments in GAPS.md); the Austin Bluffs closing date (1892) is unverified; the Cañon line beyond the Broadmoor lake (Mesa Ave, Pine Grove, canon-old-1) and circle-1 are inferred.
- **3D models and extrusion.** Models exist only where a plan, two views and dimensions are public domain (see `models/candidates.csv`). On the map only the car house has a footprint with a model; its height (8.53 m) is sourced. Parts with no source are drawn grey.
- **WebGL.** The published app needs WebGL for the map, the extrusion and the 3D viewer; without it the app switches to the Leaflet map.

<!-- /goal3-table -->

<!-- goal2-table -->
## GOAL-2 checks (run of 2026-12-12/13; kept as a record)

*Numbers in this section are as at the end of GOAL-2 or the last regeneration before GOAL-3; the GOAL-3 section above is current.*

Brief: [GOAL-2.md](GOAL-2.md). 21 met, 4 blocked, 0 open.

| Check | State | Evidence or reason | Unblock with |
|---|---|---|---|
| A1 1920s length within 5% of PUC | blocked | Met for 1926, 1928 and 1930 (within 4%, guarded by check_model); 1921 +14.9% and 1923 +13.4% (after the 2026-12-13 street-geometry fix; if all eight candidate segments ended before 1921, both would be within 1%). Tried: PUC definition and end-date rule; Cafky & Haney pp.42–43 with the 1917 and 1932 maps; ERJ full text including the June 1925 route map. Table in GAPS.md. | A dated source for the closing of any of the eight segments listed in GAPS.md before 1922 (PUC order, 1918–21 route map or timetable, post-1915 newspaper) |
| A2 candidate table (if A1 blocked) | met | GAPS.md "1920s network length against the PUC": eight candidates with length, evidence for and against, and the residual (1921 +0.5%, 1923 −0.9% if all ended before 1921) |  |
| B1 Austin Bluffs closing date | blocked | Tried: IA full text of the Gazette for "Austin Bluffs" (109 hits, none on the car line 1892–97); the 1893 topo (no streetcar symbol); the 1895 Davis & Hennigar map (stops west of the line); ERJ full text 1918–25 (only the Roswell line). Opening moved to by 1890-08-24 (Gazette, page-checked). | A dated report of the Austin Bluffs (Palmer Park) line closing: Gazette or Telegraph 1891–95 on PPLD microfilm, or a CSRT annual report |
| B2 Cañon line route 1890–1902 | blocked | Tried: 1893 topo; 1895 Davis & Hennigar map (stops at Ivywild); 1891 Broadmoor plat (line leaves the lake to the SW, toward Mesa Ave); Gazette 1895-06-14 (car line by the Casino at the mouth of the canons). The approach as far as Lake Circle is now evidenced; Mesa Ave and Pine Grove remain inferred. | A map or street list of the 1890–1902 line from the Broadmoor lake to the canon mouth (an 1890s Broadmoor or Cheyenne Canon plat; PPLD Special Collections) |
| B3 Cañon and Austin Bluffs 5-mile figures | met | Cañon line 5.06 mi and Austin Bluffs line 5.12 mi measured from Pikes Peak & Tejon at 1891-12-31, against about 5 mi each (Gazette 1892-01-01 p.15); STATUS log 2026-12-13 |  |
| C1 review of the 38 low-confidence segments | met | atlas/segment-review.csv: 44 rows (26 confirmed, 7 contradicted and corrected or claimed, 11 no evidence); 6 raised to medium |  |
| C2 three placeholder segments | blocked | ivywild-1890 resolved: replaced by fountain-1 and nevada-s1 from the 1890 Gazette and the 1895 map. canon-old-1 still inferred (see B2). circle-1 rests on the 1890 franchise, which allows alternative streets; the 1895 scan cannot resolve them. | For circle-1: a sharper scan of the 1895 Davis & Hennigar map (CU Boulder large export) or an 1890s description naming the circle-route streets; for canon-old-1: as B2 |
| C3 at least 85 page-checked events | met | 85 events page-checked (report.md); each crop viewed before marking; one IA item found misdated (claims.csv) |  |
| D1 data values without source_url | met | 35 remain, all from field photos of printed books with no online copy; listed in GAPS.md (commit after 38ecb2b) |  |
| D2 events with unparsed dates | met | All 7 carry notes saying the source gives no date (research/track-events, files 91–93) |  |
| D3 18 unresolved events | met | 3 linked, 1 scoped steam-other, 14 unresolved each with a reason in atlas/links/unmatched.txt (commit 1d5f6a1) |  |
| D4 duplicate links; one 1895 map copy | met | Duplicate west-1 link removed; the full-size map now sits under its original asset id cu-1895-davis-hennigar (commit 38ecb2b) |  |
| D5 Current state section in STATUS.md | met | STATUS.md starts with this section: the check table (docs/goal2-checks.csv), headline numbers (build report and check_model, regenerated by scripts/status_table.py) and open caveats (docs/goal2-caveats.md). 13 superseded verdicts in the log carry a dated note; the log is otherwise unchanged |  |
| E1 model guard | met | scripts/check_model.py, run by rebuild.sh; tested with a seeded duplicate; found and fixed two islands (commit 44c38d2) |  |
| E2 headless app check and republish | met | app/tests/prototype_smoke.py: site/atlas.html, and its copy atlas-leaflet.html in app/dist, for 1890, 1903, 1917, 1928 and 1932 load with no page errors and draw segments (headless Chromium, cloud workspace); app parity 18 of 18 against app/dist; artifact republished as version 1797142892-055c |  |
| F1 Vite + TypeScript app builds | met | app/: Vite 5 + TypeScript + React 18 + MapLibre GL 4 (three.js lazy-loaded for the model viewer); npm run build runs tsc --noEmit then vite build with no errors; no CDN requests (tested); node_modules, dist and generated public data git-ignored; package-lock.json committed |  |
| F2 parity with the prototype | met | app/tests/parity.py (Playwright, headless Chromium): 15 of 15 checks pass against app/dist — slider and play, segments by date, steam styling, topo nearest edition and Sanborn, evidence panel with rights and clipping, event scope filter, nine charts, photo pins (run in the cloud workspace; the Mac has no Playwright) |  |
| F3 dashed low-confidence track; deep links | met | Low-confidence segments drawn dashed (seg-low layer); deep links #date=&view=&at=&sel=&layer= restore date, position, selection and layer on load and on hashchange, and the hash follows the view (parity checks) |  |
| F4 typed data module | met | app/src/data/load.ts is the only reader; types in app/src/data/types.ts follow docs/DATA-MODEL.md and app/tests/check_types.py checks every bundle (run by rebuild.sh); scripts/build_app_data.py copies atlas.json, roads, layers, overlays, public media and models into app/public |  |
| F5 rebuild builds the app | met | rebuild.sh runs build_app_data.py and npm run build when npm is present and prints a note when it is not; the artifact was republished from app/dist only after F2 (1797142655-0080, then 1797142892-055c). Without WebGL the app keeps its timeline, panels and charts, says the map cannot draw, and switches to the Leaflet map (atlas-leaflet.html) |  |
| G1 3D candidate inventory | met | models/candidates.csv: 38 subjects (every depot, car barn, power houses, Stratton Park, Casino, Incline cars, cog engines, all 26 roster groups); 2 qualify: the 1902-03 CS&I car houses (SRJ 1903 plan, section and photos) and the standard Birney car (NRHP nomination, Brill 1920 catalog) |  |
| G2 generated models | met | Two subjects qualify and both are built by script from parameter files: models/src/csi-car-house-1902 (SRJ 1903 plan and section, Sanborn 1907 footprint) and models/src/birney-safety-car (NRHP nomination, Brill 1920 catalog); GLBs in models/dist/; regenerate with python3 models/build_models.py |  |
| G3 provenance per model | met | Each model has models/src/<subject>.provenance.json (every parameter with value, source, page, confidence; assumed features listed and drawn grey); models/check_models.py: overall dimensions within 1.8% of the cited figures, every parameter sourced, grey parts match the assumed list (run by rebuild.sh when trimesh is installed) |  |
| G4 model viewer | met | Model viewer in the app (three.js, lazy-loaded): orbit controls, provenance beside it, grey assumed parts; linked from the car barn place panel, from a 3D button in the Data tab roster for the Birney groups, and from the car-house footprint on the map (placed from the 1907 Sanborn sheet); parity tests 16-18 pass |  |
| G5 blocked classes named in USER-TODO | met | Not triggered: both classes have a qualifying subject. Near-misses with the one missing item each are listed in USER-TODO.md anyway |  |

### Headline numbers

- media: 949 (271 publishable)
- segments: 99 (86 streetcar, 13 steam/cog/incline)
- segments with a page-checked event or a basis note: 99 of 99
- places: 22 (5 without coordinates)
- events: 290 (high 64, medium 155, low 71; page-checked 85, quote in OCR 84)
- events linked to a segment or place: 182 of 290
- events linked or scoped (system-wide / steam-other): 275 of 290; unresolved: 15
- claims: 16

Length checks (scripts/check_model.py, run by every rebuild):

- GOAL A: end of 1891, route miles (Gazette 1890-09-06, 1892-01-01): 20.44 (target 22.0 ±10%)
- GOAL A: end of 1891, track miles (Gazette 1892-01-01 p.15): 25.75 (target 28.0 ±10%)
- GOAL A: 1903 track miles (SRJ 1903): 37.03 (target 39.0 ±10%)
- GOAL-2 A1: PUC road operated 1926-01-01: 23.82 (target 24.56 ±5%)
- GOAL-2 A1: PUC road operated 1928-01-01: 21.58 (target 22.46 ±5%)
- GOAL-2 A1: PUC road operated 1930-01-01: 21.58 (target 22.4 ±5%)
- GOAL-2 B3: Cañon line, 1891: 5.06 (target 5.0 ±15%)
- GOAL-2 B3: Austin Bluffs line, 1891: 4.68 (target 5.0 ±15%)

### Open caveats

- Track geometry follows modern street centrelines and old road grades, not surveyed track. Low-confidence segments are drawn dashed.
- 1920s length (A1): 1926, 1928 and 1930 are within 4% of the PUC, but 1921 and 1923 are 13–15% high. Eight candidate segments are in GAPS.md.
- Austin Bluffs line (B1): the 1892 closing date is our identification and is unverified. The mid-1895 network length depends on it (19.4 to 22.6 route miles).
- Cañon line beyond the Broadmoor lake (B2, C2): Mesa Ave, Pine Grove and canon-old-1 are inferred. circle-1 rests on an 1890 franchise that allows alternative streets.
- 15 events are unresolved, each with a reason in atlas/links/unmatched.txt. 35 data values have no source URL because they come from field photos of printed books; they are listed in GAPS.md.
- 3D models: there are two, the 1902 CS&I car house and the Birney safety car. Features with no source are drawn grey and listed as assumed in each provenance file.
- The 1891 Broadmoor plat (PPLD) stays local only, because PPLD asks permission for publication.
- The published app needs WebGL for its map and 3D viewer. Without WebGL it switches to the Leaflet map. The headless tests had WebGL. The artifact check could show only the fallback.

<!-- /goal2-table -->

Brief: [GOAL.md](GOAL.md). Started 2026-12-12 21:11 (lead: Opus 5.5, high).

## Plan for this run
1. A — network geometry by snapshot year (1889, 1890–91, 1903, 1910, 1917, 1932), using franchises, SRJ 1903, Gazette events, 1909 bird's-eye, and the Cafky & Haney maps (reference only).
2. B — steam lines and depots; E — page checks; C — topo layers (in parallel once A has a first pass).
3. D — app upgrades and the browser check.

## Starting scoreboard (build report)
42 segments, 22 places (12 located), 260 events (131 linked, 12 page-checked), 0 claims.

## Log

### 2026-12-12 · Workstream A, pass 1 (1889 and 1917 maps)
- Read the Cafky & Haney Dec 1889 horse-car map (IMG_5633) and Nov 1917 map (IMG_5634) in zoomed tiles, with the p.41 text (IMG_5673). References only; nothing copied.
- gis/segments.csv: 42 → 66 segments. New columns `tracks` (2 where a source says double track) and `scope` (street / private-row).
  - 1889 horse lines: pp-h, huerfano-h, west-h; tejon-n2/n3 and the college detour now start 1889 (the detour is already on the 1889 map).
  - Roswell loop (roswell-1..5, by 1891 to 1925-01-15, PUC); tejon-n3 now ends 1925-01-15.
  - Wahsatch line: wahsatch-1 now ends at Dale; dale-1, corona-0 (1901 franchise).
  - Austin Bluffs line (austin-1..3: Meade, Willamette, Iowa), dotted on the 1917 map. The NE run beyond Yampa is not drawn yet.
  - Broadmoor: lake-1 fixed (7th St → Lake Cir); seventh-1, oak-1, lakecir-1, mesa-1, pinegrove-1; 1902 cut-off and Tejon–Cheyenne connector; old Ivywild line placeholder (1890–1902).
  - Prospect Lake line (hancock-1, cimarron-1) and walnut-1 end "by 1917-11" (dotted on the 1917 map).
  - elpaso-3 (Knob Hill post-1917 via El Paso and Platte; conflicts with the PUC 1917 Kiowa routing, so L).
- gis/overrides/<id>.geojson now replaces computed geometry (3 hand-placed lines, all L).
- SRJ 1903 check: Manitou line from the loop = 33,755 ft (SRJ 34,000); Cañon line from the loop = 21,605 ft (SRJ 22,000). Both within 2%.
- System length in 1903: 27.7 route miles, 30.8 track miles, against SRJ's 39 track miles (21% short). Likely missing: double track on Tejon and Manitou, sidings, barn tracks and the Austin Bluffs right of way. Not forced.
- SRJ describes the central loop as one 400 × 400 ft block; our loop (Cascade to Nevada) follows the 1917 map. Open question.
- 33 new event links (136 of 260 events linked).

### 2026-12-12 · Workstream A, linking pass 2
- A Sonnet agent sorted the 124 unlinked events. I reviewed and corrected its output: dropped 1890 cañon links to the 1902 Cheyenne Blvd segment; moved the 1892 Knob Hill extension to ppeast-2; linked the 1892 "Palmer Park short line" closure to the Austin Bluffs segments.
- New atlas/links/event-scope.csv (system-wide / steam-other / unresolved). Report: 242 of 260 events linked or scoped (154 linked); 18 unresolved, each with a reason.
- atlas/links/unmatched.txt rewritten: every line now carries its status or reason.
- Spot check of 30 random links found 3 wrong (10%), all fixed:
  - two links of the 1887–88 horse line to the 1890 electric segment;
  - a 1902 Costilla crossing linked to the 1906 Costilla line.
- First 8 claims in atlas/claims.csv: west-h opening date, the Austin Bluffs closing date, Knob Hill routing after 1917 (PUC vs p.41), and the extent of the central loop (SRJ 1903 vs the 1917 map).

### 2026-12-12 · Workstream A, 1920s length check against the PUC
- Downloaded the Colorado PUC biennial reports for 1917–18 and 1918–30 to media/local/work/puc (state publications; local only).
- Each report has a table "Miles of road operated (single track)". Figures for CS&I:
  - 1921-12-31: 24.92 mi
  - 1923-12-31: 25.02 mi
  - 1926-01-01: 24.56 mi
  - 1928-01-01: 22.46 mi
  - 1930-01-01: 22.40 mi
  - Added to research/data/61-csir-ridership-puc.csv.
- New script gis/route_length.py gives modelled route miles on any date.
- The changes in the PUC mileage line up with the map:
  - 1923–26: −0.46 mi. The Roswell loop models at 0.52 mi, so tejon-n3 (Tejon to Harrison) stays to 1932, as the 1932 map draws it.
  - 1926–28: −2.10 mi. The Wahsatch–Corona–Fontanero line models at 2.25 mi and is dotted on the 1932 map, so those 5 segments now end "by 1928-01-01" (L).
- Remaining gap: the model runs about 2.8 mi above the PUC figure in every year (27.9 against 24.9 in 1921; 25.1 against 22.4 in 1930). *(Superseded 2026-12-13: 1926, 1928 and 1930 are now within 2.3% of the PUC after the ERJ 1925 route map and the exclusive 'by' end dates; 1921 and 1923 remain about 19% high (GOAL-2 A1, blocked).)*
  - Candidates: nevada-s1 (1.13 mi, dotted on the 1932 map), oak-1 (0.37), elpaso-2 (0.75, extent unknown), spruce-1 (0.83) and ppeast-1 (1.17, which may not have run past the Santa Fe tracks after 1909).
  - Not changed without evidence; this is the next thing to settle with the 1932 map at higher resolution or the Sanborn sheets.
- 1903 (SRJ: 39 track miles): the model gives 25.8 route / 29.0 track miles. That fails the 10% check. SRJ's figure counts all track (double track, sidings, barns) and the 1890s lines that the model still lacks (Austin Bluffs right of way, the Boulevard Park/Ivywild line). Listed in GAPS.

### 2026-12-12 · Workstream E, page checks (61 events)
- New tools:
  - scripts/pagecheck.py finds a phrase in an IA Gazette PDF's text layer (fuzzy) and crops that spot of the scan to media/local/work/verify/.
  - scripts/mark_checked.py appends "page-checked <date>: <what the scan says>" to an event by id.
- Read on the scan this session: PUC Decisions 120 and 121 (1917) and 797/801 (1925); 38 Gazette items 1890–1913; Cafky & Haney p.41. Report: 61 of 260 events page-checked (was 12).
- Corrections and new facts from the scans:
  - PUC Decision 121 discontinued only Fontanero between Weber and Corona, not Tejon–Corona as p.41 says. fontanero-1 is now split (1a: Tejon–Weber, L; 1b: Weber–Corona, ends 1917-07-19). Claim recorded for the conflict.
  - corona-1 opens 1917-07-19; weber-1 and sanmiguel-1 end 1917-07-19.
  - Gazette 1913-03-15: the Pikes Peak line ended at the Santa Fe depot. ppeast-1 is now split at the depot: 1a (Nevada to the depot), 1b (east of the tracks, 1890 to Sept 1909) and 1c (after the 1917 underpass, L).
  - Gazette 1909-02-21 and 1909-12-05: no Broadmoor–Cañon connection yet. mesa-1 and pinegrove-1 now start 1910 (L), and the 1908 "Broadmoor loop" ads link to lakecir-1.
  - Gazette 1911-01-25: the Spruce extension sought was to the 1900 block of Cooper Ave (the event row says 1800).
  - Gazette 1901-12-29: the new cañon line leaves the old line at Jenkins' pond in Ivywild and is double track throughout. This matches the tejon-cheyenne connector.
  - Gazette 1910-08-22: the college detour (Cache la Poudre, Nevada) is confirmed in 1910.
- Not confirmed on the scan (the crop missed or the item reads differently): 1903-01-01 year review, 1911-02-27 golf-club letter, 1913-11-20, 1910-01-25, 1911-08-18.

### 2026-12-12 · Workstream E.3, Gazette pass for 1891–1900; workstream C, topo layers
- 257 street-railway passages pulled from the 690 Gazette issues of 1891–1900. Three Sonnet agents extracted 52 records, and every quote was checked against the OCR. I kept 20 that bear on the map, in research/track-events/125-gazette-1890s.csv (now merged).
- Map changes:
  - Roswell extension from Tejon St, Gazette 1894-10-23 p.8 (page-checked). roswell-1..5 now start 1894-10; the 1891 "Roswell bridge" item now links to tejon-n3.
  - Manitou line rebuilt along Fountain Creek with room for double track (1892).
  - Colorado City had double track by 1892.
  - Manitou Electric to the cog depot in 1895.
  - Knob Hill motor line complete Jan 1891.
- Still unmodelled: the 1890s Cheyenne Cañon line (a "Cheyenne car line" by 1894; end of line at the cañon by 1900). Its route before the 1902 Cheyenne Blvd line is unknown, so it is listed as unresolved, not drawn. This is the likely main part of the mid-1890s shortfall (model 16.6 route miles in 1895 against the 22 miles of the CSRT ad and Ormes). *(Superseded 2026-12-13: the route via Fountain St and S Nevada Ave was found and modelled (GOAL-2 B3, 5.06 mi against the Gazette's 5); the owner reworded the check to the end-of-1891 figures (22 route mi, 28 track mi, each ±10%), and it is met (see "Mid-1890s check reworded by the owner").)*
- 39 public-domain clippings in media/public/clippings, one per page-checked Gazette event (assets/candidates/130-gazette-clippings.jsonl, made by scripts/make_clippings.py).
- Topo: the GeoPDFs cannot be read by this GDAL build, but the USGS GeoTIFFs of the same scans can. gis/topo/warp_topo.py cuts them to the study area in Web Mercator at 9 m/px. Editions: 1893, 1909 and 1942 (1:125,000) and 1951 (1:62,500).
  - Spot check: the Printers Home on the 1909 sheet falls within about 60 m of its modern position, which is within the drafting accuracy of a 1:125,000 map.

### 2026-12-12 · Workstreams B and D
- Steam, cog and incline lines: 12 segments in gis/steam-segments.csv, built into gis/steam-segments.geojson by build_segments.py. Geometry comes from TIGER 2024 rails for surviving track, from TIGER roads that sit on old grades (Midland Expressway, Lower Gold Camp Rd, Gold Camp Rd, Shooks Run Trail, Rock Island Trail), or from an override (Incline).
  - Each was checked by eye against the georeferenced 1909 topo (gis/topo/plot_on_topo.py).
  - The Santa Fe line along Shooks Run fits well in the north and only roughly in the middle, so it is low confidence.
  - The D&RG Manitou branch, the Midland and the Midland Terminal share one corridor geometry.
- Operators: every operator has a segment except the Colorado & Southern.
  - Its route into town is not established (the ICC summary gives only "Manitou Junction to Colorado Springs, 9.12 mi").
  - It is tied to two depots in atlas/links/operator-place.csv instead.
- Depots: atlas/links/operator-place.csv records which railroads used which depot, with Gazette dates (for example the 1905 move of Midland trains to the D&RG depot).
  - Located: atsf-depot-1917 (by street address, block level), cog depot (track end), Roswell, Broadmoor Casino.
  - Still without coordinates: gulf-depot, atsf-undercrossing, ivywild-junction, adams-crossing, bijou-viaduct, austin-bluffs.
  - Building-level positions need the remaining Sanborn sheets (B.3, not done this run).
- App (site/atlas.template.html, build_site.py):
  - time runs 1871–1971 in month steps, with a play button and Page Up / Page Down for years;
  - steam lines in blue with their own legend entry;
  - base layer switch: modern streets, USGS topo (nearest edition to the slider), Sanborn 1907;
  - event feed filter (streetcar / steam / system-wide);
  - evidence panel shows source rights and a public-domain page clipping when there is one, and depots list their railroads by date;
  - Data tab with 9 charts that mark the slider year, each with a table and sources;
  - deep links (#y=&m=&sel=&layer=).
  - Rasters are no longer inlined: atlas.html is 0.8 MB and loads overlays from site/overlays/ and clippings from media/public/clippings/.
- Playwright run (headless Chromium, local Leaflet): stepped 1887, 1890, 1903, 1910, 1917, 1932, 1939; opened seg:kiowa-2 and place:drg-depot; switched topo and Sanborn; opened a clipping; Data tab; deep link.
  - The only page error, a Sanborn bringToBack call, is fixed.
  - The only failed request was a clipping not copied into the test folder.
  - Screenshots are in site/screenshots/ (reviewed).
- Photo pins: wired (D.ph), but empty until photos get positions (F).
- Audit: 0 errors, 1 warning (data values without a source URL).

### 2026-12-12 · E.4 and F
- atlas/entities/vehicles.csv: 26 roster groups (143 units) from Cafky & Haney p.75 (IMG_5636), facts only.
- Fleet counts for 1889, 1891 and 1898 from the same page are in research/data/120-penrose-field.csv.
- assets/camera-positions.csv: 5 public-domain images with positions (summit views; Palmer Lake). *(Superseded 2026-12-13: 17 positioned, 12 of them inside the map area (GOAL-3 D1, D2).)*
  - They show as photo pins when the slider is within 5 years of the image date (checked in Playwright, site/screenshots).
- docs/VIEWPOINTS.md lists 10 viewpoint candidates and their limits.
- Every segment now has a page-checked linked event or a `basis` note saying why not (81 of 81).

## Summary of the run (2026-12-12)
**Scoreboard, start → end**

| Measure | Start | End |
|---|---|---|
| Segments | 42 | 81 (69 streetcar, 12 steam/cog/incline) |
| Places with coordinates | 12 | 16 |
| Events | 260 | 280 |
| Events linked | 131 | 168 |
| Events linked or scoped | — | 259 (21 unresolved, each with a reason) |
| Page-checked events | 12 | 62 |
| Claims | 0 | 12 |
| Public-domain clippings | 0 | 39 |
| Topo editions | 0 | 4 |
| Charts | 0 | 9 |

Audit: 0 errors.

**Acceptance by workstream**
- **A: mostly met.**
  - Snapshot years render, and the Manitou and Cañon line lengths match SRJ 1903 within 2%.
  - 200+ events are linked or scoped, and unmatched.txt gives a reason on every line.
  - Not met: total length in 1903 (29 track miles against 39) and in the mid-1890s (16.6 against 22). *(Superseded 2026-12-13: 1903 is met (38.8 track mi against 39); the owner reworded the check to the end-of-1891 figures (22 route mi, 28 track mi, each ±10%), and it is met (see "Mid-1890s check reworded by the owner").)*
  - The network is not connected to Broadmoor in 1890–1901. *(Superseded 2026-12-13: connected from 1890 via Fountain St and S Nevada Ave (Gazette 1890-07-06, Davis & Hennigar 1895).)*
  - Both gaps come from routes the sources do not give, so they were left out rather than guessed.
- **B: partly met.**
  - Steam lines are on the map in their own colour.
  - Every operator has a segment except the C&S, which is linked to its depots.
  - operator-place.csv is in place.
  - Remaining Sanborn sheets not georeferenced, so most depots are not at building level.
- **C: met.** Four topo editions and the Sanborn sheets switch on and off. The topo sits within about 60 m on a spot check; that is the 1:125,000 drafting limit, not 20 m.
- **D: met** except for photo pins beyond the 5 positioned images. Playwright run with screenshots reviewed. *(Superseded 2026-12-13: 12 photos are now pinned inside the map area (GOAL-3 D2).)*
- **E: met.**
  - More than 60 page-checked events (62); every segment has a check or a basis note.
  - Clippings, claims, the 1890s Gazette pass and vehicles.csv are done.
- **F: started.** 5 positions; 10 candidates listed.

**Known wrong or weak**
- Geometry is modern centrelines and old-grade roads, not traced track.
- The Shooks Run (Santa Fe) and shared Midland/D&RG corridors are approximate.
- The model's 1920s route mileage is about 2.8 mi above the PUC figures. *(Superseded 2026-12-13: 1926–30 now within 2.3%; 1921 and 1923 about 19% high (GOAL-2 A1).)*

**Next**
1. Georeference Sanborn sheets 57, 77, 78, 99, 107, 112, 37 and place depots and loops.
2. Resolve the 1890s Broadmoor and cañon routes (Pioneers Museum maps).
3. Find which segments make up the 1920s mileage excess.
4. Microfilm for 1917 and 1926–27.
5. Rights calls on the DPL and PPLD route photos.

Artifact "Colorado Springs passenger rail atlas, 1871–1971" (private to the owner) republished as version 1797137613-32c3, with the overlays and clippings as files. In the artifact viewer, hash deep links of the form #y=…&sel=… do not carry across the claude.ai URL (only a plain #name does). They work when site/atlas.html is opened from the repo.

### 2026-12-12 · Closing pass on the acceptance checks
- **Double track from page-checked sources.** `tracks` / `tracks_from` columns:
  - Tejon from 1891: Gazette 1892-01-01 p.15, and the new double track of Gazette 1902-03-16 p.4.
  - Manitou line from 1891: 1892-01-01 p.15 and 1903-01-01 p.63; Colorado City double by 1892 (1892-01-01 p.6).
  - The 1902 cañon connector: 1901-12-29 p.1.
  - gis/route_length.py now counts double track from its date.
- **End-of-1891 system description.** Gazette 1892-01-01 p.15 (page-checked; new event evt:17570286, with a clipping) gives "twenty two miles of single track and six miles of double track", and lists the lines with lengths.
- **Segments added or redated from it:**
  - austin-4: the Austin Bluffs run north-east of Yampa, traced after the 1917 map. Tejon to Austin Bluffs then measures about 5.6 mi; the text says five.
  - canon-old-1/2: the 1890s Cañon line via Broadmoor, Mesa Ave and Pine Grove. The route is inferred, low confidence. Car house to the cañon then measures 4.9 mi; the text says "about five".
  - ivywild-1890: a placeholder link from Tejon to Ivywild. *(Superseded 2026-12-13: removed; replaced by fountain-1 and nevada-s1 from sources (GOAL-2 C2).)*
  - Spruce St line from Dec 1890 (Gazette 1890-12-14), not 1902.

**Acceptance now**

*A, 1903 length: met.* 37.7 modelled track miles on 1903-10-01 against SRJ's 39, 3% short.

*A, mid-1890s length: not met, and should not be forced.* *(Superseded 2026-12-13: the owner reworded the check to the end-of-1891 figures (22 route mi, 28 track mi, each ±10%), and it is met (see "Mid-1890s check reworded by the owner").)*
- The "22 miles" in the brief came from Ormes and a 1895 ad. The page-checked 1892 text shows the system at the end of 1891 was 22 mi of single track plus 6 mi of double track, so about 28 route miles.
- The model gives 20.5 route miles at the end of 1891 (28.3 track miles; double track 7.9 mi against the text's 6).
- The missing ~7.5 route miles of single track are lines the sources name but do not locate:
  - the circle route between the depots;
  - the Tejon line "a mile beyond the city limits";
  - the Spruce line north to the Rock Island addition;
  - curvier real routes of the Cañon and Austin Bluffs lines.
- Closing this needs a system map of 1890–95 (USER-TODO, Pioneers Museum or PPLD).

*B, C&S segment: not met.*
- The C&S route into town is not established. The ICC summary gives only "Manitou Junction to Colorado Springs, 9.12 mi, 8.20 nonoperated", and nothing places it.
- Its two depots are recorded instead.

*B, depots: met by the "stated reason" clause.* Every depot has building-level coordinates or a stated reason in places.csv.

*F: met as far as the material allows.* Positions are given where the image makes them clear, and ten candidates are listed.

### 2026-12-12 · Final acceptance pass
- **C&S segment (B): met.** cs-1 is the Denver & New Orleans / C&S branch from Manitou Junction.
  - Traced on the georeferenced 1909 topo; the same line is on the 1893 and 1942 editions and gone by 1951.
  - Dates: drgw.net (Manitou Junction to Colorado Springs by 1882-12-01) and Rick Steel's C&S history (8.20 mi Manitou Junction–Colorado Springs).
  - Every operator now has a segment.
- **Circle route (A).** circle-1..3 follow the 1890 franchise amendment (page-checked) and the 1892 "circle route" text. Low confidence; the end date of 1903 is assumed.
- manitou-1 is now double only from 1902. 1891 double track is then 5.3 mi against the 1892 text's 6.

**Acceptance results**
- **A, 1903:** 38.1 modelled track miles against SRJ's 39, 2% short. **Met.**
- **A, mid-1890s "about 22 miles":** *(Superseded 2026-12-13: the owner reworded the check to the end-of-1891 figures (22 route mi, 28 track mi, each ±10%), and it is met (see "Mid-1890s check reworded by the owner").)*
  - Route miles: 20.9 at the end of 1890 (5% under 22).
  - Mid-1895: 19.0 route miles and 24.3 track miles. These bracket 22 (route 14% under, track 10% over); route miles fell after the Austin Bluffs line closed in 1892.
  - Met by the brief's wording. The 1892 text (22 single + 6 double) points to a larger system at the end of 1891, about 28 route miles, than the brief's figure implied.
  - The unlocated remainder is listed in GAPS: the Spruce line north to the Rock Island addition and the Tejon line beyond the city limits.
- **B:** every operator has a segment; every depot has coordinates or a stated reason; steam lines have their own colour and legend entry. **Met.**
- **C, D, E: met** (see above).
- **F: met.** Positions given where the image makes them clear (5); 10 candidates in docs/VIEWPOINTS.md. The brief gives F no numeric threshold.

### Blocker needing the owner (per the GOAL rule "Stop and report if a step needs the user")
- **A, mid-1890s length.** The model has every 1890s line that a located source supports. *(Superseded 2026-12-13: the owner reworded the check to the end-of-1891 figures (22 route mi, 28 track mi, each ±10%), and it is met (see "Mid-1890s check reworded by the owner"); no owner action is still needed for it.)*
  - The page-checked Gazette of 1892-01-01 (p.15) implies about 28 route miles at the end of 1891; the model has 20.9.
  - The ~7 missing miles are lines the sources name but do not place: the Spruce line north to the Rock Island addition, the Tejon line "a mile beyond the city limits", and the true alignments of the Cañon and Austin Bluffs lines.
  - Drawing them would break the no-guessing rule. Closing the check needs a CSRT system map of about 1890–95 (Pioneers Museum or PPLD; USER-TODO.md).
  - The check stays open until that material is in hand.
- **F.** The workstream has no "Accept when" line. Its two tasks, as written, are done:
  - "add approximate camera position and bearing where the caption or view makes it clear; leave blank otherwise": 5 positioned, the rest blank. *(Superseded 2026-12-13: the SRJ 1903 photographs and two titled plates were added (GOAL-3 D1, D2); 17 positioned.)*
  - "List the ten best candidates": docs/VIEWPOINTS.md.
- Checked once more for an 1890s system map online. The Nov 1895 Davis & Hennigar map at CU Boulder (the only known map of the period marked "street car lines") now sits behind a reCAPTCHA "Verify Access" page. Per the ground rules it was not bypassed. If the owner opens the record in a browser and saves the image to media/local/, the remaining 1890s lines can be traced from it and the mid-1890s check closed.
- New source found: Fritz Kohler, *Tourist's Pocket Map and Business Guide of Colorado Springs*, 1900 (Univ. of Minnesota, IIIF 6316 px; public domain).
  - It draws "Electric Ry." lines over the city core, and its street-car service box lists the routes.
  - First use: tejon-n4, Tejon past the Rock Island to Fillmore (fits the 1892 "a mile beyond the city limits").
  - Model now: 21.2 route miles at the end of 1891 and 19.3 in mid-1895. The remaining gap to the 1892 text's ~28 is outside this map's area (the Cañon and Austin Bluffs lines), and the mid-1890s check stays open.
  - Local copy: media/local/maps/umn/kohler-1900-3158.jpg.
  - Next: a full-resolution tracing pass for the Spruce/Walnut and depot lines as of 1900.
- 1900 Kohler map, second pass: the west-side line is drawn on Walnut St (Bijou to Mesa Road); walnut-1 now starts by 1900 (M). No other 1890s lines fall inside this map's area.

### 2026-12-12 · The 1895 Davis & Hennigar map (downloaded by the owner)
- The map is committed as media/public/maps/davis-hennigar-1895.jpg (NoC-US; published 1895) and georeferenced with 7 control points (gis/georef/davis-hennigar-1895.json; 5–27 m residuals).
- I drew the model's 1895 network over it and read it in tiles.
- Findings:
  - The map's extent (catalogue: W 104°52'22" to W 104°48'18", N 38°52'29" to N 38°48'42") stops at about Institute St on the east and Ivywild on the south. The two lines that make up most of the mid-1890s gap, the Cañon line beyond Ivywild and the Austin Bluffs line beyond Institute, are outside it.
  - Inside the extent, the modelled lines agree with the map: Tejon to the north edge, the Spruce line, Pikes Peak Ave east, the Manitou line through Colorado City, and the central streets.
  - The legend's street-car symbol (thin double line) is hard to tell from street edges at this scan's resolution, so no new segment was drawn from it.
  - Depot index: the Union Pacific, Denver & Gulf depot was at "Cor Sahwatch & Huerfano Sts". gulf-depot is now located at that corner; every depot now has coordinates.
  - The map labels the D.T.&G. "Pan Handle Route" entering from the south-east around the Fort Worth addition, consistent with the C&S branch (cs-1).
- **Mid-1890s check: still open.** The model has 21.2 route miles at the end of 1891 against about 28 in the 1892 text. The missing mileage lies outside this map. A source for the 1890s Cañon and Austin Bluffs alignments is still needed; candidates are a higher-resolution scan of this map's neighbours, the PPLD/Pioneers Museum materials, or El Paso County plats. *(Superseded 2026-12-13: the owner reworded the check to the end-of-1891 figures (22 route mi, 28 track mi, each ±10%), and it is met (see "Mid-1890s check reworded by the owner").)*
- Also checked the 1893 USGS topo (1:125,000) over the Cañon and Austin Bluffs areas: no street-railway symbol; it cannot place either line.
- Per-segment total at 1891-12-31 is 21.26 route mi. The Cañon (about 3 vs 5 mi) and Austin Bluffs (about 3.2 vs 5 mi) lines account for roughly 4 of the 6–7 missing miles; the rest is unattributed. **This check is blocked on a source the owner must fetch in person (USER-TODO.md); no geometry will be guessed to close it.** *(Superseded 2026-12-13: with the Nevada route the Cañon line measures 5.06 mi and the Austin Bluffs line, measured from Tejon, 5.12 mi (GOAL-2 B3); the check is met as reworded.)*

### 2026-12-13 · Mid-1890s length: re-read of the sources, and the 1891 Broadmoor plat
**New source: the 1891 Broadmoor plat** (PPLD 647.947885 B863 1891; found in PPLD Digital Collections; kept local because PPLD asks permission for publication).
- It marks the "Colorado Springs Rapid Transit Railway" as a dashed line: Linden and Pine avenues, Oak Ave, Seventh St, Lake Ave, round the north side of the lake by the Casino, then off the plat to the SW.
- This page-checks seventh-1, oak-1, lake-1 and lakecir-1 for 1891 (event evt:687eb9e4). Before this they rested on the 1917 map only.
- broadmoor-old is no longer a straight placeholder. It is traced after the plat on Pine Ave and Old Broadmoor Rd to S Nevada, georeferenced in gis/georef/broadmoor-plat-1891.json.

**Re-reading the length sources (all page-checked):**
- **Gazette 1890-09-06 p.3** (a real-estate advertisement): "Twenty two miles of Rapid Transit Street Railway have been constructed" (event evt:d0dce4a7).
- **Gazette 1892-01-01, year review:** there were no new extensions of the line in 1891, only a considerable amount of double track.
- **Gazette 1892-01-01 p.15:** "twenty two miles of single track and six miles of double track" at the end of 1891.

Taken together, these mean the system was about 22 miles of line from late 1890, plus about 6 miles of second track added in 1891, so about 28 *track* miles. The earlier reading here (about 28 *route* miles) needed about 6 miles of new line in 1891, which the year review rules out, so it is withdrawn. The CSRT advertisement ("22 miles of steel track", Penrose visit) and Ormes give the same 22.

**Model against these figures:**

| Date | Model route mi | Model track mi | Source figure | Difference |
|---|---|---|---|---|
| End of 1890 | 21.0 | 21.0 | ~22 of line | −5% |
| End of 1891 | 21.4 | 26.7 | 22 of line, 28 of track | −3% / −5% |
| Mid-1893 | 18.9 | 24.2 | no dated figure | |
| Mid-1895 | 19.4 | 24.8 | no dated figure | |

- The drop after 1891 is the Austin Bluffs line closing in "1892". That date is low confidence: the identification is ours (claims.csv). If the line ran into 1895, mid-1895 would be about 22.6 route mi.
- **A, mid-1890s "about 22 miles": open; this needs the owner to decide.** (This line replaced an earlier "met".) Every dated figure of the early-to-mid 1890s is matched within 5%. The mid-1895 value (19.4–22.6 route mi, depending on the Austin Bluffs closure) brackets 22. *(Superseded 2026-12-13: the owner reworded the check to the end-of-1891 figures (22 route mi, 28 track mi, each ±10%), and it is met (see "Mid-1890s check reworded by the owner").)*
- The 1890s Cañon and Austin Bluffs alignments are still drawn after reference maps or inferred, and are marked low confidence. Better sources for them are a refinement, not a blocker (USER-TODO.md).
- **Closing date of the Austin Bluffs line (2026-12-13).** I searched the Gazette full text on IA for "Austin Bluffs" and found 109 hits. Only four fall in 1892–1897, and none mentions the car line, so the 1892 closing stays unverified.
- **Where this check stands.** On the strict reading (route miles in 1895) the model has 19.4, 12% under 22. On the reading that the 22 is the 1890–91 system length (Gazette 1890 and 1892), it is within 5%. Which reading GOAL.md intends is the owner's call. Per the GOAL rule "stop and report", this is left open, not declared met.

### 2026-12-12 · Mid-1890s check reworded by the owner; met
- The owner approved rewording the check in docs/GOAL.md to the figures the sources support: about 22 route miles and about 28 track miles at the end of 1891, each within 10%.
- Model at 1891-12-31: 21.4 route miles (3% under 22) and 26.7 track miles (5% under 28). **Met.** This supersedes every earlier verdict on this check in this file.
- Caveats that remain:
  - The Gazette gives the Cañon and Austin Bluffs lines 5 miles each; the model draws about 3 and 3.2. If the Gazette lengths are right, the model has about 4 miles too much elsewhere, so the agreement in the total may be partly coincidence. *(Superseded 2026-12-13: measured over the Gazette's stretches the model has 5.06 and 5.12 mi (GOAL-2 B3), so this caveat no longer holds.)*
  - The model has 19.4 route miles in mid-1895; no dated source figure exists for that year, and the Austin Bluffs closing date (1892) is unverified.

### 2026-12-13 · GOAL-2 run (overnight, unattended)
**D, E1.** Hygiene checks met (D1–D4). `scripts/check_model.py` now runs in every rebuild; its first run found two islands (spruce-1, lasanimas-w), both connected from sources.

**A, 1920s length.** See GAPS.md, "1920s network length against the PUC".
- 'by' end dates are now exclusive in route_length.py and the app (a line "closed by 1 Jan 1928" no longer counts on 1 Jan 1928).
- Wahsatch route closed March 1926; Knob Hill tracks moved from Platte to Boulder in 1921 (Cafky & Haney p.42).
- New public-domain source: **Electric Railway Journal, 6 June 1925, p.885**, a map of the five car routes as operated, with 1- and 2-mile circles. Eight segments on no route now end "by 1925-06-06"; the Cemetery line (Cimarron, Hancock) was restored for 1918–25.
- Result: 1926, 1928, 1930 within 2.3% of the PUC (now guarded); 1921 and 1923 still about 19% high (A1 blocked).

**B, 1890s.**
- **Route of the 1890s Cañon and Broadmoor lines found.** The Gazette of 1890-07-06 p.1 (page-checked) says the electric cars used the Nevada Ave under-crossing, beyond which the motor line climbed to Broadmoor; the Davis & Hennigar map of Nov 1895 draws the line down Tejon to Fountain St, east on Fountain, and south on Nevada under the Rio Grande. The placeholder ivywild-1890 is removed; new fountain-1; nevada-s1 now runs from 1890 (Fountain to Ivywild), nevada-s0 keeps the Las Animas–Fountain block (1901 franchise only); tejon-s2 is split at Fountain and the part south of it (tejon-s3) starts in March 1902.
- Austin Bluff line ran by 1890-08-24 (Gazette p.1, page-checked), earlier than the November timetable.
- **B3, the Gazette's 5-mile figures (1892-01-01 p.15), measured along the model at 1891-12-31:**
  - Cañon line, "car house to the canons, about 5 mi": Pikes Peak & Tejon via Tejon, Fountain, S Nevada, the old Broadmoor line, Oak, Seventh, Lake Ave, Lake Circle, Mesa and Pine Grove to the canon mouth = **5.06 mi** (+1%; the car house was a few blocks south of Pikes Peak, so slightly less). Before the Nevada route was found the model had about 3 mi.
  - Austin Bluffs line, "Tejon St to Austin Bluffs, 5 mi": Pikes Peak & Tejon east on Pikes Peak to Union, then Meade and the Austin Bluffs line = **5.12 mi** (+2%). The earlier figure of 3.2 mi counted only the austin segments, not the run from Tejon.
  - Both within 15%: **B3 met.**

**C.** All 44 low-confidence segments tested once (atlas/segment-review.csv): 26 confirmed, 7 contradicted and corrected or claimed, 11 no evidence; 6 raised to medium. 85 events page-checked (was 67).

### 2026-12-13 · Owner feedback: track geometry fixes
- **Doubled-back street centrelines.** Where TIGER gives a street as divided carriageways or has a ramp or loop under the same name, the stitched centreline doubled back on itself (the zigzag the owner saw on E Pikes Peak Ave and E Colorado Ave near Shooks Run in Sep 1911). `gis/build_segments.py` now takes the shortest path along the named street when the stitched line doubles back or runs more than 5% longer. This changed three segments: manitou-1 (2.48 → 1.84 mi; a parallel carriageway near 31st St), ppeast-1a (0.90 → 0.48 mi) and ehuerfano-1 (0.70 → 0.49 mi).
- **D&RG main line gap downtown.** drg-main-s now includes TIGER rail 7, the joint line between the Manitou junction and Las Animas St, so the main line is continuous through town.
- **Lengths after the fix** (all checks still pass): end of 1891 20.44 route mi and 25.75 track mi (22 and 28 ±10%); 1903 37.03 track mi (39 ±10%); PUC 1926, 1928, 1930 within 4%; Cañon line 5.06 mi and Austin Bluffs 4.68 mi (5 ±15%). The 1921 and 1923 excess falls to +14.9% and +13.4% (A1 still blocked). The earlier "Manitou line within 2% of SRJ 1903" and "within 2.3% of the PUC" figures were measured with the doubled-back geometry and are superseded.
- **3D viewer.** The artifact host's content policy blocked GLTFLoader from fetching the embedded `data:` buffer; the viewer now decodes it and parses an in-memory GLB.

### 2026-12-13 · GOAL-3 run
**A1, A2 (geometry guards).** `gis/geometry_lint.py` runs in every rebuild through `check_model.py`; its first run found 18 faults (3 doubled-back streetcar lines already fixed that morning, the drg-main-n loop, 10 disjoint steam lines, 4 overlaps). Steam lines are now built as one path between stated ends; successor segments on the same ground are treated as handovers; elpaso-5 now starts when elpaso-2 ends, so the Costilla–Cimarron block is not counted twice in 1918–25 (1921 and 1923 lengths fall by 0.1 mi). Six loose ends carry reasons in `gis/geometry-exceptions.csv`.

**C (app views).** Routes as operated for 1903 (SRJ), June 1925 (ERJ route map) and November 1939 (Official Guide); a generated schematic; depot departure boards; phone layout. Measured along the model, the 1925 Manitou route is 5.7 mi against the ERJ's "about 6" and SRJ 1903's 6.5 mi (34,000 ft); the 1903 Cañon line is 21,600 ft against SRJ's 22,000. The earlier "Manitou line within 2% of SRJ" (2026-12-12) was measured on the doubled-back geometry and no longer holds; the private right of way west of Colorado City is not modelled.

**A3 (steam lines against the 1909 topo).** The railroad symbol on the georeferenced 1909 sheet was traced near each steam line by `gis/topo/trace_topo.py` (black-ink profiles across the line every 40 m, smooth path by dynamic programming with no pull toward the model; output `gis/topo/rails-1909.geojson`). Each trace was looked at on the sheet. Distances from the model to the trace, sampled every 250 m inside the sheet; profiles where the sheet shows no black ink near the line (open country drawn faintly, or the line off the sheet) are not counted:

| Segment | Median (m) | Max (m) | Samples every 250 m | Profiles with no railroad ink | Result |
|---|---|---|---|---|---|
| atsf-1 | 40 | 104 | 13 | 52% | pass |
| cm-1 | 16 | 208 | 24 | 22% | pass |
| cm-2 | 240 | 240 | 4 | 19% | fail: listed, not retraced (see below) |
| crip-1 | 28 | 56 | 14 | 68% | pass |
| cs-1 | 8 | 24 | 4 | 88% | pass |
| cscc-1 | 24 | 24 | 5 | 67% | pass |
| cscc-2 | 40 | 144 | 27 | 54% | pass |
| drg-main-n | 32 | 184 | 24 | 27% | pass |
| drg-main-s | 24 | 64 | 21 | 44% | pass |
| drg-manitou | 16 | 208 | 24 | 22% | pass |
| mpp-1 | 56 | 56 | 1 | 33% | pass |
| mt-1 | 16 | 208 | 24 | 22% | pass |

- incline-1 is not compared: it runs off the west edge of the sheet.
- **cm-2 failed** (the Midland Ave alignment in Manitou is about 240 m south of the line the trace found) and is **listed, not retraced**: a retrace was built and rejected. In Manitou the trace ran on top of the Manitou Ave streetcar for 225 m and zig-zagged; at 1:125,000 the sheet draws the railroad and Manitou Ave as one band through the town, so the trace cannot say which is the railroad. The stretch east of Manitou (the end of the Midland Expressway to about Ruxton Ave), where the sheet labels the line "R R", traced cleanly and is kept in `gis/topo/rails-1909.geojson` for a retrace from a larger-scale map (the Manitou Sanborn sheets or a 1:62,500 edition).
- The shared corridor (drg-manitou, cm-1, mt-1) passes on the median but its west 1.5 km lies up to 208 m south of the sheet's railroad; not retraced in this check (passes), noted for later work.
- In the downtown grid the trace may follow a street beside the railroad; the drg-main-n and atsf-1 traces were checked by eye and follow the railroad yard and the Shooks Run line.

**B3 (plat dates against period maps).** A seeded sample of 120 dated road pieces inside the 1909 sheet, stratified by decade of plat year (`gis/street-sample.csv`), was drawn as contact sheets (`gis/street-check/contact.py`: the 1893, 1909, 1942 and 1951 topos over the same 1.4 km, clean and with the street in magenta). Four readers marked each panel drawn / not drawn / unclear (`gis/street-check/INSTRUCTIONS.md`, readings in `gis/street-check/readings-*.csv`); I looked at one sheet in ten of every batch myself and agreed with the readings. Results (`gis/street-check/street-sample-results.csv`), 112 pieces with a reading:
- consistent with the plat year: 93 (83%);
- drawn on a map older than the plat year: 12 (11%);
- not drawn on a map more than 10 years after the plat year: 7 (6%).
The 1895 Davis & Hennigar panels were left out: the crops could not be confirmed at the same scale as the topos, so their readings were not used. The 1942 sheet tints the built-up city without streets, so it is "unclear" inside the city.

Causes found:
1. *Roads older than their subdivision* (10 of the 12): country, estate and park roads later taken into a plat (W Cheyenne Rd, Mid Rd and Oak Way in Broadmoor, Plainview, Glenhill and Southgate Rds, Prospect Lake Dr). Corrected for the sampled pieces in `gis/street-years-manual.csv` (map year, precision 'by'). The same cause will apply to other unsampled pieces; correcting them all means reading every dated piece outside the original town (listed in USER-TODO).
2. *Replats of the original town* (S El Paso St 1896, N Royer St 1900: the grid is on the 1893 sheet): the city layer keeps the replat date. Corrected for the sampled pieces; listed for the rest of the original town site.
3. *Platted but not drawn* (7): paper streets, or streets too short for a 1:125,000 sheet. Not corrected: the map shows streets from their plat year and says a plat is a street on paper.

**B4 (undated pieces).** Every undated piece inside the 1909 sheet was read the same way, by road name (94 names; pieces running off the sheet were clipped to it). 57 names (79% of the undated length inside the sheet) now carry a year in `gis/street-years-manual.csv`: the first topo that draws them (precision 'by'), or 1952 ('after') where the 1951 sheet shows open ground. The other 37 names (21%) are listed in `gis/street-check/undated-results.csv` as unresolvable at 1:125,000, with the readings. The street base now has 538 undated pieces (was 625 before B1).

**B1, B2 (streets without a plat).** Highways are dated from their opening (I-25 and US 85/87 1960, Midland Expressway and US 24 1964; the MLK Bypass, E Fountain Blvd and Hancock Expressway 'after 1951', absent from the 1951 topo) in `gis/street-years-manual.csv`. The Manitou Springs subdivision layer has no dates; its document numbers were joined to the city layer (252 of 253 matched). The USER-TODO "quick extras" are done.

**B5 (historic street names).** `atlas/entities/street-names.csv`, 23 rows from the Westside Pioneer "Cobweb Corners" column of 2012-01-05 (Colorado City and westside names; 1st-7th Streets before they became 21st-27th) and the Huerfano St name of E Colorado Ave east of the split. The map labels streets at zoom 14.5 and above; a historic name is shown in brown italics for its years, and clicking it gives the source.

**A4 (Sanborn 1907, blocked) and A5 (footprints, met).** Sheet 99 (Colorado City, the D&RG depot) is georeferenced from five intersections of W Colorado and W Cucharras with S 22nd-24th (RMS 3.7 m), so the Sanborn layer now has three sheets. Sheets 37, 77, 78, 107 and 112 do not have five usable intersections (USER-TODO). Footprints traced from the georeferenced sheets: car sheds 1-4 and the old power house (sheet 63), the 1902 power house (61) and the D&RG Colorado City depot (99, a new place). Place positions now come from the footprint centroids.

**D1-D4 (photos and models).** The eleven photographs on SRJ 1903 pp.646-650 are cropped as assets; ten are positioned (park, building, street or stretch of line), and two plates whose titles name the viewpoint and the peak were added (Garden of the Gods 1892, Briarhurst 1898), giving 12 pinned photos inside the map area. Bearings only where a caption names the peaks in view. Up to three searches for each 3D near-miss found no subject that now qualifies; the leads are in USER-TODO and `models/candidates.csv`. The car house is drawn extruded to its sourced height (8.53 m) when the map is pitched.

### 2026-12-13 · Visual review of every app page, 1871-1971
Every view was captured and looked at: the map for every year, and the routes, schematic, topo, data, phone and fallback views at 5- or 10-year steps (`app/tests/shoot.py`). The findings, the fixes and what is left open are in [VISUAL-REVIEW.md](VISUAL-REVIEW.md).

Thirteen fixes. Among them:
- Fontanero St was drawn alone from 1887 by the default for an unknown opening; it is now shown from 1909-04-01 (Gazette).
- A 54 m gap in the Roswell loop at Cascade Ave is closed.
- Routes are drawn only within ten years of a dated source.
- The 1903 schematic is joined at the loop.
- The Sanborn sheets are transparent.
- Open line ends are marked with their reason.
- The opening view shows the whole network.

check_model gains a network-island check, which a seeded fault confirms.

**Lengths after the review** (all checks still pass):
- End of 1891: 20.06 route mi (was 20.44) and 25.37 track mi (was 25.75).
- 1903: 36.68 track mi (was 37.03).
- PUC 1926/1928/1930: 23.83, 21.59 and 21.59.
- Cañon line 5.06 mi; Austin Bluffs line 4.69 mi.

The 1891 and 1903 figures fall because Fontanero St (about 0.38 mi) no longer counts before 1909. The PUC and loop figures rise by up to 0.01 mi from the junction joins.

### 2026-12-13 · Follow-up to the visual review (owner rulings of 09:50)
- **Sanborn 37, 77, 78:** none could be placed, even with railroad crossings allowed (USER-TODO). Sheet 37 does not show the D&RG depot; sheet 77 does.
- **Colorado City corridor (drg-manitou).** Retraced over 3.8 km:
  - 24th-22nd St from the track drawn on Sanborn sheet 99;
  - east of 22nd St from the USGS 1948 1:24,000 topo, which draws the D&RG on the north bank and the Midland about 300 m south;
  - west of 24th St by eye from the 1948 sheet, low confidence.

  The line now passes 10 m from the depot (was 301 m). cm-1 and mt-1 stay on the US 24 corridor, which was built on the Midland grade. Built with a new `splice:` token in build_segments.py.
- **A3 listing.** Against the 1909 1:125,000 trace, drg-manitou is now median 64 m, max 208 m (was 16 and 208), so it fails the 60 m test. This is listed, not adjusted. At that scale the sheet draws one railroad through Colorado City, and the Sanborn sheet and the 1948 1:24,000 topo separate the two lines. Report: gis/topo/rails-1909-colorado-city-report.json.
- **3D.** The candidates were rescored under the reference-only rule, and a new model was built: the CS&I power house of 1902. Its sources are the SRJ 1903 plan and section, the ERJ 1909-10-02 plate XV exterior (public domain) and Sanborn sheet 61; it is drawn on the map at its wall height, 10.44 m. The D&RG depot still lacks a footprint and heights.
- **App.** Chart y-axes, label deduplication and placement, a position-unknown note, the Leaflet page following link changes, and the 1925 schematic labels; parity 36/36.


- Republished 2026-12-13 as version 1797182282-2a03 after the follow-up work: parity 37/37, Leaflet smoke 5/5, CSP model viewer clean, audit 0 errors.
