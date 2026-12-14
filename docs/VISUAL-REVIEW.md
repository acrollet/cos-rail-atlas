# Visual review of the app, 1871–1971 (2026-12-13)

Every page of the app was captured in headless Chromium (WebGL through SwiftShader) and looked at. Desktop 1400×900 unless stated.

| What | Coverage |
|---|---|
| Map, modern streets | every year 1871–1971 |
| Map zoomed to downtown, with street labels | every 5 years |
| Map zoomed to Colorado City | 1890, 1905, 1925, 1960 |
| USGS topo base | every 5 years |
| Sanborn base | overview and sheet 99 |
| Routes view and schematic | every 5 years |
| Data tab, top and bottom | every 10 years |
| Events tab | every 10 years |
| Evidence panel | 26 selected segments, places and routes |
| Phone layout (390×844) | every 10 years, plus the sheet, schematic and data views |
| Both 3D models; the tilted map | once each |
| Leaflet fallback | every 5 years |

The capture script is `app/tests/shoot.py`. A second script, `app/tests/temporal.py`, finds segment ends and networks that are joined in some months and cut off in others.

## Fixed

1. **A line drawn alone, years before the first horsecar.** Fontanero St (fontanero-1a and 1b) had no opening date. The app's default for an unknown start (January 1887) drew it from 1887, cut off from the rest of the network. It now starts "by 1909-04-01". The source is the Gazette of 1909-04-01, which reports a franchise to extend the Fontanero line, so the line existed by then. The note says it may be as early as 1902.
   - New guard in check_model (section 9): on every July 1871–1971, the streetcar lines in service must form one network, apart from listed islands. A seeded fault (Fontanero back to 1887) is caught.
2. **A 54 m gap in the Roswell loop.** E and W Tyler St do not meet at Cascade Ave. `gis/build_segments.py` now joins two segments that end at the same named cross street, if their ends lie up to 80 m apart. It skips a join that would make the line double back. Each join is recorded in the segment's geometry source. Three joins were made: Roswell 54 m, ppeast-1a 8 m, lasanimas-w 5 m.
3. **The opening view cut off Manitou and the Broadmoor and Cañon lines.** The map now opens on the whole network. On a phone it keeps the network above the panel sheet.
4. **The Routes view drew routes in years they did not run.** The 1903 routes appeared on the 1871 map, and the 1939 trains in 1971. Routes are now drawn only within ten years of a dated source. Outside that window the panel says so and links to the three sources.
5. **Route colours.** One streetcar route was drawn in the steam-line blue. The palette now leaves that blue out, on both the map and the schematic.
6. **Generated schematic.**
   - In 1903 the Cañon line did not touch the central loop: it leaves the loop part-way along a side, and the loop had collapsed to a point. Edges are now split where another line's end lies on them, and closed loops keep their nodes.
   - Labels were about 5 px high. They are now sized for the panel, with a halo, and placed so they do not overlap. A label that fits nowhere moves to the stop's tooltip.
   - Santa Fe and C&S trains on the same track were drawn on top of each other (`line_gap` 5 → 9).
   - The note "Grey is the central loop" shows only when a loop is drawn.
7. **Black rectangles round the Sanborn sheets.** `gis/georef/warp.py` now writes transparent WebP overlays.
8. **A Sanborn deep link lost its position.** Choosing the Sanborn base fitted the map to the sheets, even on load from a link that names a position. It now fits only when the base is switched.
9. **A link to a segment or place not in service at its date drew nothing.** For example `sel=seg:mt-1` at 1907. The date now moves into the segment's life, as it does when a link is clicked inside the app.
10. **Lines that stop short looked like broken track.** The C&S at its west end, the Short Line, the Santa Fe north end, the Midland in Manitou and the Incline base are drawn this way for a stated reason. Their ends now carry a ring marker whose tooltip gives the reason from `gis/geometry-exceptions.csv`. The legend has a "line not drawn beyond" entry. Data: `data/ends.json`, written by build_app_data.
11. **44 console warnings per run** ("Expected value to be of type boolean, but found null"). Footprints without a `place` property made a style expression null. Fixed with `to-boolean`.
12. **Modern streets cluttered the topo base.** They are drawn at 30% over the topo.
13. **The phone header jumped by a line when scrubbing**, between "1871" and "Jul 1871". The date now has a fixed width.

Six of these have regression checks in `app/tests/parity.py` (VR checks). Results against the rebuilt app: parity 32 of 32, Leaflet smoke test 5 of 5 years, strict-CSP model viewer test with no errors. The rebuild ended with check_model at 0 failures and the audit at 0 errors. The atlas was republished as version 1797180271-9c43.

### Follow-up fixes (2026-12-13, after the review)
14. **Chart scale.** Each Data-tab chart has a y-axis with its minimum and maximum (and zero where a chart goes below it), in short form (11M, 538k). The unit is named where the title gives one (USD, cents).
15. **Street labels.**
    - Each name appears once in the view; a street in several pieces is no longer labelled again and again.
    - Labels are placed in screen space: inside the map, clear of the zoom buttons and the attribution bar, and not over place, photo or line-end markers or each other. Historic names are placed first.
16. **Places with no position.** Selecting one (the Bijou viaduct, the Austin Bluffs terminus and three others) now shows "Position not known" in the panel. Before, the map silently stayed put. The Leaflet page does the same.
17. **Leaflet fallback.**
    - It follows link changes (hashchange) and reads both its own form and the main app's `#date=` form.
    - A link to a line or place that is not in service at the link's date moves the date into its life.
    - It opens on the same whole-network view as the main app.
18. **1925 schematic labels.** A stop name that does not fit beside its stop is placed a little way off with a leader line. The Union Printers Home loop is now labelled, and no 1925 name is left to the tooltip. Any name that still cannot be placed is listed under the diagram.

Four parity checks cover 14-17 (VR2). Parity: 36 of 36. Leaflet smoke test: 5 of 5.

## Seen, not fixed (needs a source or a decision)

- **Institute St line, 1902–1906.** *(Resolved 2026-12-13: it ran along Platte Ave over a new Shook's Run bridge; Gazette 1902-11-26 p.4.)* institute-2 is drawn on its own: the 1901 franchise and the Gazette date it to 1902, but nothing says how it reached the network before the Nob Hill line opened in August 1906. It is listed as an island in `gis/geometry-exceptions.csv`.
- **Colorado City: the railroad lies 200–300 m south of the D&RG depot.** The depot comes from the georeferenced Sanborn sheet 99. The shared D&RG Manitou branch and Colorado Midland corridor follows today's roads. A3 already notes that the corridor's west 1.5 km lies up to 208 m south of the 1909 topo's railroad. Sheet 99 draws the track by the depot, so it could serve to retrace that stretch. This is not done: it changes segment geometry and needs the same check as A3.
- **The 1893 topo and the D&RG main line.** On the 1893 sheet, the main line north of downtown lies visibly west of the railroad drawn on the sheet. A3 found the line within 32 m (median) on the 1909 sheet, so the 1893 sheet's georeferencing is the likelier cause. It has not been checked.
- **Data tab.** Most charts are about streetcars, so after 1932 the tab has little to show. The roster table wraps in the narrow panel.
- **Street labels:** the modern name shows wherever `atlas/entities/street-names.csv` has no historic name (a source question).

## Owner rulings (2026-12-13, 09:50)
- **Sanborn control points:** railroad crossings and bridge ends may serve as control points where I-25 removed the street grid (sheets 37, 77, 78). Sheets placed this way are marked lower accuracy.
- **Colorado City corridor:** retrace the shared D&RG Manitou branch and Colorado Midland past the depot from Sanborn sheet 99.
- **1921 and 1923 lengths:** keep as a caveat. Do not end the eight candidate segments without a dated source.
- **3D sources:** copyrighted or rights-unclear photos may be used as reference only (read for shape and facts, never published or traced into published files). Parameters taken from them are flagged in the model's provenance.

## Open items reviewed (2026-12-13, Lane 3)
- **Institute St line, 1902–1906:** done (data). It ran along Platte Ave over the new Shook's Run bridge (Gazette 1902-11-26 p.4); the island exception was removed.
- **Colorado City: railroad south of the D&RG depot:** done (data). drg-manitou was retraced from Sanborn sheet 99 and the 1948 1:24,000 topo and now passes 10 m from the depot (STATUS, follow-up to the review).
- **The 1893 topo and the D&RG main line:** left. Checking it means measuring the 1893 sheet's registration in gis/topo, which belongs to the GIS lane.
- **Data tab after 1932:** left. It needs post-1932 series from sources, not an app change.
- **Roster table wraps in the narrow panel:** fixed. Numbers, years and lengths no longer wrap; the table scrolls sideways inside its own box if it must, so the panel does not.
- **Street labels with the modern name:** left. This is a source question (atlas/entities/street-names.csv).

Also fixed in the accessibility pass (parity checks "A11Y"):
- visible focus ring on every control, including the text-style links and the phone sheet handle (they had none);
- the panel tabs follow the tablist pattern (arrow keys, Home and End, one tab stop);
- the date is announced by a polite live region once the slider settles; the panel no longer re-reads itself;
- chart and roster tables have captions and header scopes;
- the 3D viewer takes focus, turns with the arrow keys and zooms with + and -, closes with Escape, and gives focus back;
- route colours are drawn on a white casing, so each keeps at least 3:1 contrast on the street, topo and Sanborn bases (on the Sanborn sheets, four of the seven colours were below 2:1 without it); lines get a light edge on the topo and Sanborn bases;
- with reduced motion, Play steps a year every 1.5 s and the map moves without animation.

## Second review (2026-12-13)

Findings: `media/local/work/vr2/A/findings.md` (A1-A17, map views) and `media/local/work/vr2/B/findings.md` (B1-B28, panels and other views). Every fixed item was re-shot at 1440x900 and 390x844 and looked at. Parity: 87 of 87 (60 before, 27 new "VR3" checks). Leaflet smoke test 5 of 5 years; check_types 0 problems; geometry lint 0 faults; check_model 0 failures.

### Fixed
- **B2 (privacy).** "Use my location" wrote the device position into the link as `at=` (the map centres on the fix). No `at=` is written while the map centre is within 2 km of any GPS fix taken in the page; `pt=` is never written for a GPS point. Parity reads `location.hash` after a mocked fix and after later tab changes and pans, at both sizes.
- **A1.** The opening view is derived from the data (`homeBounds` in `app/src/data/geo.ts`): every streetcar line, every placed place, every "line not drawn beyond" marker, and every other line that stays within 2 km of those (the Incline, the Midland in Manitou). The Leaflet page uses the same rule. Parity checks every such point is on screen, desktop and phone.
- **A3.** The open-end markers now take dates into account (`scripts/build_app_data.py`): the Midland's west end (cm-2, to 1918) and the Midland Terminal's (mt-1, 1919-1949) touch only each other, which the lint counted as a join. New exception row for mt-1 (ICC Valuation vol. 110 summary: leased to Divide).
- **A2.** A `sel=` link frames its selection once the map is ready (the opening fit no longer overrides it); on a phone the selection sits above the sheet.
- **A13.** An `at=` link on a phone centres its point in the map above the sheet, and the link written back names the same point (no drift).
- **B8.** The page widened by the roster's screen-reader caption (absolutely placed with no positioned ancestor). Fixed; the roster also fits the phone sheet.
- **A4.** The W-shaped notch at the cm-1/cm-2 join came from the 1909 trace hooking south to the east end of Midland Ave. The guide (`gis/rails/midland-manitou-1909-guide.json`) runs on about 120 m west along the railroad symbol to where it meets Midland Ave; the trace was re-run with `gis/rails/trace_1909_125k.py` (half width 30 m), its last point snapped 8 m onto the avenue, cm-2's `path_from` moved there, and `gis/rails/mt-manitou-end.geojson` recopied. One gentle bend remains where the trace meets the avenue.
- **B1** model provenance column no longer under the canvas; **B3** list parameters read "32 × 12 in", pairs bracketed; **B5** long event text cut at a word with "…" and a "more" button (Leaflet: ellipsis); **B6** a timetable's date comes from its most precise row (the year-only Manitou Branch row made Nov 1939 read as Jan 1939); **B9** a link outside a feature's life moves to the nearer end (app and Leaflet).
- **A6** phone viewpoint: the sheet lowers and the camera pin is placed between the card and the sheet; **A9/B14** 44 px phone targets (map controls, attribution toggle, popup close, summaries, stand-alone link buttons); **A10** street labels kept off the drawn rail lines (moved to one side, else skipped); **A12** 1939 schematic: terminals named from the timetable rows' printed destinations ("northbound to Denver", "up to Summit"; a "… only" short working is skipped), depots named in the rows placed on their line, labels kept off route lines where they fit; **A16** header legend says "route colours" in Routes and Ride; **A17** ride distances as one range ("10.8 to 11.3 km").
- **B10** an event tied only to railroad depots counts as steam; **B12** research-pass tags, photo file numbers, "place row", the "| quote in OCR" flag, underscores in event types and an unreadable page digit are tidied for display (data unchanged); **B13** "unchecked" badge #666 (5.7:1); **B16** viewpoint card gives rights, holder and source; **B17** Leaflet: data attribution and the full list of missing views; **B18** one "nearest" rule for every chart (within 5 years), and the intro no longer claims a red line on every chart; **B20** values from different places or services are drawn as points, not joined, with the place in the table; **B22** the Base select is hidden under the open phone sheet; **B23** 1939 ride note says the source prints depot times; **B25** board times on one line; **B26** "Here" lists each line once; **B28** "no end date recorded" instead of "to ?", "between A and B" for slash ranges, "Back to the events of 1903".

### Left (owner input or a source needed)
- **A5 undated places.** Places with no dates (D&RG Manitou depot, Bijou St viaduct) draw at every date. Question: hide an undated place outside the lives of the lines that serve it, or find dates? No dates were invented.
  - *Done 2026-12-13 (owner ruling: best guess, disclosed).* All 8 places with an open end now have a best-guess date, flagged in places.csv `date_estimated` with the evidence in `date_basis` (first/last dated source: Gulf depot to 1905, Adams Crossing from 1910, Bijou viaduct from 1895; life of the line served: D&RG Manitou depot 1880-1931, Austin Bluffs terminus to 1892, viaducts and Santa Fe undercrossing to 1971; cog depot to 1971, end of the period). build_atlas rejects a place with a missing end or an estimate without a basis; the place panel shows "about 1880 [estimated]" with the basis, and the Events intro says places without a dated source are shown from an estimated date. docs/DATA-MODEL.md, check_types and parity cover it.
- **A7.** Pikes Peak summit and Palmer Lake photos lie outside the mapped area. Question: zoom out to show context, or say "outside the mapped area"?
- **A8.** Phone deep links to schematic, ride and field open with the content under the collapsed sheet. Question: open the sheet for these views?
- **A14, A15.** Field mode lists nearest places and photographs whatever their dates. Question: filter by the slider date, or label them "over time"?
- **B4 chart method.** "Daily passenger trains" keeps one row per year out of several railroads and directions. Question: sum per year, or one line per railroad? (Now drawn as points, since the rows are from different services.)
  - *Done 2026-12-13 (lead's default; the owner can change it).* One series per railroad (Rio Grande, Santa Fe, Burlington/C&S, Rock Island), both directions summed per year (a row with no direction counts each way twice; 1909 is marked "one direction only listed"), colour plus marker shape, key and table; points joined only between consecutive years with a source. Note under the chart: coverage differs by year, so totals across railroads are not comparable. The NEAR_Y rule applies per railroad: at 1921 it reads "No value within 5 years of 1921".
- **B7.** 1939 Rock Island trains have no depot: which station did the Rock Island use in 1939? Needs a source. The "see sign #" footnote now reads as an untranscribed footnote.
  - *2026-12-13:* owner asked Claude to research this; queued in USER-TODO.md, "Research queue (Claude)", item 1, with the sources to try.
- **B11.** Working notes and change logs in evidence text ("narrowed 2026-12-13 (was …)"): keep or strip?
- **B15.** Escape outside the dialog and the photo view: intended behaviour?
- **B19.** The passengers chart leaves out 1901 (Colorado Springs Rapid Transit, CS&I's predecessor). Should the predecessor count?
  - *Done 2026-12-13 (lead's default; the owner can change it).* The 1901 Colorado Springs Rapid Transit census figure is shown as a separate orange square labelled "Colorado Springs Rapid Transit (predecessor)" in the key, nearest line and table, with the note "predecessor company; same system" citing Ormes 1975 p.90 map ("succeeded by CS & Interurban", research/120-penrose-field-visit.md) and the 1903 directory ("Rapid Transit Ry Co see Colorado Springs & Interurban Ry Co", research/directories/1903-rail-excerpts.txt). It is not joined to the 1918-29 CS&I line.
- **B21.** Motormen chart: the source note "see note" is not shown, and the values (0 in 1925 and 1929) conflict with ridership. Needs the note or a source.
- **B24.** A 1939 board shown at 1909 (30 years away, labelled). Should depot boards follow the Routes view's 10-year rule?
- **B27.** A 1941 event typed "abandoned" whose text says partial removal: a data correction for the owner.
- **A11 (not done).** The D&RG Manitou branch jogs about 70 m near W Vermijo Ave and S 28th St, where the Sanborn sheet 99 retrace meets the 1909 trace. Fixing it means re-reading the splice on sheet 99 against the 1909 sheet (GIS lane); not attempted in this pass.
- Related to B6, not changed: from 1938 to 1940 the header shows the year without the month (the month shows only in years with monthly events).
