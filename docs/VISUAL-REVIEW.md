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
