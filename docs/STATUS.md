# Goal run status

<!-- goal2-table -->
## Current state: GOAL-2 checks

Brief: [GOAL-2.md](GOAL-2.md). 18 met, 4 blocked, 3 open.

| Check | State | Evidence or reason | Unblock with |
|---|---|---|---|
| A1 1920s length within 5% of PUC | blocked | Met for 1926, 1928 and 1930 (within 2.3%, guarded by check_model); 1921 +19.8% and 1923 +18.2%. Tried: PUC definition and end-date rule; Cafky & Haney pp.42–43 with the 1917 and 1932 maps; ERJ full text including the June 1925 route map. Table in GAPS.md. | A dated source for the closing of any of the eight segments listed in GAPS.md before 1922 (PUC order, 1918–21 route map or timetable, post-1915 newspaper) |
| A2 candidate table (if A1 blocked) | met | GAPS.md "1920s network length against the PUC": eight candidates with length, evidence for and against, and the residual (1921 +5.4%, 1923 +3.9% if all ended before 1921) |  |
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
| D5 Current state section in STATUS.md | open |  |  |
| E1 model guard | met | scripts/check_model.py, run by rebuild.sh; tested with a seeded duplicate; found and fixed two islands (commit 44c38d2) |  |
| E2 headless app check and republish | open |  |  |
| F1 Vite + TypeScript app builds | met | app/: Vite 5 + TypeScript + React 18 + MapLibre GL 4 (three.js lazy-loaded for the model viewer); npm run build runs tsc --noEmit then vite build with no errors; no CDN requests (tested); node_modules, dist and generated public data git-ignored; package-lock.json committed |  |
| F2 parity with the prototype | met | app/tests/parity.py (Playwright, headless Chromium): 15 of 15 checks pass against app/dist — slider and play, segments by date, steam styling, topo nearest edition and Sanborn, evidence panel with rights and clipping, event scope filter, nine charts, photo pins (run in the cloud workspace; the Mac has no Playwright) |  |
| F3 dashed low-confidence track; deep links | met | Low-confidence segments drawn dashed (seg-low layer); deep links #date=&view=&at=&sel=&layer= restore date, position, selection and layer on load and on hashchange, and the hash follows the view (parity checks) |  |
| F4 typed data module | met | app/src/data/load.ts is the only reader; types in app/src/data/types.ts follow docs/DATA-MODEL.md and app/tests/check_types.py checks every bundle (run by rebuild.sh); scripts/build_app_data.py copies atlas.json, roads, layers, overlays, public media and models into app/public |  |
| F5 rebuild builds the app | open |  |  |
| G1 3D candidate inventory | met | models/candidates.csv: 38 subjects (every depot, car barn, power houses, Stratton Park, Casino, Incline cars, cog engines, all 26 roster groups); 2 qualify: the 1902-03 CS&I car houses (SRJ 1903 plan, section and photos) and the standard Birney car (NRHP nomination, Brill 1920 catalog) |  |
| G2 generated models | met | Two subjects qualify and both are built by script from parameter files: models/src/csi-car-house-1902 (SRJ 1903 plan and section, Sanborn 1907 footprint) and models/src/birney-safety-car (NRHP nomination, Brill 1920 catalog); GLBs in models/dist/; regenerate with python3 models/build_models.py |  |
| G3 provenance per model | met | Each model has models/src/<subject>.provenance.json (every parameter with value, source, page, confidence; assumed features listed and drawn grey); models/check_models.py: overall dimensions within 1.8% of the cited figures, every parameter sourced, grey parts match the assumed list (run by rebuild.sh when trimesh is installed) |  |
| G4 model viewer | met | Model viewer in the app (three.js, lazy-loaded): orbit controls, provenance beside it, grey assumed parts; linked from the car barn place panel, from a 3D button in the Data tab roster for the Birney groups, and from the car-house footprint on the map (placed from the 1907 Sanborn sheet); parity tests 16-18 pass |  |
| G5 blocked classes named in USER-TODO | met | Not triggered: both classes have a qualifying subject. Near-misses with the one missing item each are listed in USER-TODO.md anyway |  |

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
- Remaining gap: the model runs about 2.8 mi above the PUC figure in every year (27.9 against 24.9 in 1921; 25.1 against 22.4 in 1930).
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
- Still unmodelled: the 1890s Cheyenne Cañon line (a "Cheyenne car line" by 1894; end of line at the cañon by 1900). Its route before the 1902 Cheyenne Blvd line is unknown, so it is listed as unresolved, not drawn. This is the likely main part of the mid-1890s shortfall (model 16.6 route miles in 1895 against the 22 miles of the CSRT ad and Ormes).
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
- assets/camera-positions.csv: 5 public-domain images with positions (summit views; Palmer Lake).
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
  - Not met: total length in 1903 (29 track miles against 39) and in the mid-1890s (16.6 against 22).
  - The network is not connected to Broadmoor in 1890–1901.
  - Both gaps come from routes the sources do not give, so they were left out rather than guessed.
- **B: partly met.**
  - Steam lines are on the map in their own colour.
  - Every operator has a segment except the C&S, which is linked to its depots.
  - operator-place.csv is in place.
  - Remaining Sanborn sheets not georeferenced, so most depots are not at building level.
- **C: met.** Four topo editions and the Sanborn sheets switch on and off. The topo sits within about 60 m on a spot check; that is the 1:125,000 drafting limit, not 20 m.
- **D: met** except for photo pins beyond the 5 positioned images. Playwright run with screenshots reviewed.
- **E: met.**
  - More than 60 page-checked events (62); every segment has a check or a basis note.
  - Clippings, claims, the 1890s Gazette pass and vehicles.csv are done.
- **F: started.** 5 positions; 10 candidates listed.

**Known wrong or weak**
- Geometry is modern centrelines and old-grade roads, not traced track.
- The Shooks Run (Santa Fe) and shared Midland/D&RG corridors are approximate.
- The model's 1920s route mileage is about 2.8 mi above the PUC figures.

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
  - ivywild-1890: a placeholder link from Tejon to Ivywild.
  - Spruce St line from Dec 1890 (Gazette 1890-12-14), not 1902.

**Acceptance now**

*A, 1903 length: met.* 37.7 modelled track miles on 1903-10-01 against SRJ's 39, 3% short.

*A, mid-1890s length: not met, and should not be forced.*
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
- **A, mid-1890s "about 22 miles":**
  - Route miles: 20.9 at the end of 1890 (5% under 22).
  - Mid-1895: 19.0 route miles and 24.3 track miles. These bracket 22 (route 14% under, track 10% over); route miles fell after the Austin Bluffs line closed in 1892.
  - Met by the brief's wording. The 1892 text (22 single + 6 double) points to a larger system at the end of 1891, about 28 route miles, than the brief's figure implied.
  - The unlocated remainder is listed in GAPS: the Spruce line north to the Rock Island addition and the Tejon line beyond the city limits.
- **B:** every operator has a segment; every depot has coordinates or a stated reason; steam lines have their own colour and legend entry. **Met.**
- **C, D, E: met** (see above).
- **F: met.** Positions given where the image makes them clear (5); 10 candidates in docs/VIEWPOINTS.md. The brief gives F no numeric threshold.

### Blocker needing the owner (per the GOAL rule "Stop and report if a step needs the user")
- **A, mid-1890s length.** The model has every 1890s line that a located source supports.
  - The page-checked Gazette of 1892-01-01 (p.15) implies about 28 route miles at the end of 1891; the model has 20.9.
  - The ~7 missing miles are lines the sources name but do not place: the Spruce line north to the Rock Island addition, the Tejon line "a mile beyond the city limits", and the true alignments of the Cañon and Austin Bluffs lines.
  - Drawing them would break the no-guessing rule. Closing the check needs a CSRT system map of about 1890–95 (Pioneers Museum or PPLD; USER-TODO.md).
  - The check stays open until that material is in hand.
- **F.** The workstream has no "Accept when" line. Its two tasks, as written, are done:
  - "add approximate camera position and bearing where the caption or view makes it clear; leave blank otherwise": 5 positioned, the rest blank.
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
- **Mid-1890s check: still open.** The model has 21.2 route miles at the end of 1891 against about 28 in the 1892 text. The missing mileage lies outside this map. A source for the 1890s Cañon and Austin Bluffs alignments is still needed; candidates are a higher-resolution scan of this map's neighbours, the PPLD/Pioneers Museum materials, or El Paso County plats.
- Also checked the 1893 USGS topo (1:125,000) over the Cañon and Austin Bluffs areas: no street-railway symbol; it cannot place either line.
- Per-segment total at 1891-12-31 is 21.26 route mi. The Cañon (about 3 vs 5 mi) and Austin Bluffs (about 3.2 vs 5 mi) lines account for roughly 4 of the 6–7 missing miles; the rest is unattributed. **This check is blocked on a source the owner must fetch in person (USER-TODO.md); no geometry will be guessed to close it.**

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
- **A, mid-1890s "about 22 miles": open; this needs the owner to decide.** (This line replaced an earlier "met".) Every dated figure of the early-to-mid 1890s is matched within 5%. The mid-1895 value (19.4–22.6 route mi, depending on the Austin Bluffs closure) brackets 22.
- The 1890s Cañon and Austin Bluffs alignments are still drawn after reference maps or inferred, and are marked low confidence. Better sources for them are a refinement, not a blocker (USER-TODO.md).
- **Closing date of the Austin Bluffs line (2026-12-13).** I searched the Gazette full text on IA for "Austin Bluffs" and found 109 hits. Only four fall in 1892–1897, and none mentions the car line, so the 1892 closing stays unverified.
- **Where this check stands.** On the strict reading (route miles in 1895) the model has 19.4, 12% under 22. On the reading that the 22 is the 1890–91 system length (Gazette 1890 and 1892), it is within 5%. Which reading GOAL.md intends is the owner's call. Per the GOAL rule "stop and report", this is left open, not declared met.

### 2026-12-12 · Mid-1890s check reworded by the owner; met
- The owner approved rewording the check in docs/GOAL.md to the figures the sources support: about 22 route miles and about 28 track miles at the end of 1891, each within 10%.
- Model at 1891-12-31: 21.4 route miles (3% under 22) and 26.7 track miles (5% under 28). **Met.** This supersedes every earlier verdict on this check in this file.
- Caveats that remain:
  - The Gazette gives the Cañon and Austin Bluffs lines 5 miles each; the model draws about 3 and 3.2. If the Gazette lengths are right, the model has about 4 miles too much elsewhere, so the agreement in the total may be partly coincidence.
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
