# Georeferencing

One JSON per sheet: control points (pixel on the full-size scan, lon/lat from TIGER 2024 intersections, residual), the fitted transform, the error, a `c2_fit` block (GOAL-5 C2: n, RMS, max, shipped, reason) and features read off the sheet.

`warp.py` fits every sheet by least-squares similarity (rotation, one scale, shift) and writes the overlay only if the residuals are at most 8 m RMS and 15 m maximum (GOAL-5 C2). It uses rasterio (GDAL 3.10 bundled; `pip install --user rasterio`), writes a GeoTIFF to `media/local/georef/` and a WebP (at most 200 KB, transparent outside the sheet or its mask) to `site/overlays/`, with `overlay.bounds` and `overlay.outline` (the shipped part of the sheet as [lat, lon] pairs) in the JSON. `scripts/build_app_data.py` copies shipped overlays to `app/public/overlays/` and lists them in `layers.json`.

- `sanborn-index.csv`: all 133 sheet files in `media/public/sanborn` (edition, correction date, volume, sheet, area from the edition's key map, and whether the sheet draws streetcar track, steam track, a depot, a car barn or power house). `never_trace_as_1907 = yes` marks the 1907-corrected-to-1962 sheets: never trace them for 1907. Only the 1890 and 1892 sheet 12 draw streetcar track (the lead out of the Rapid Transit car house); no 1907 sheet draws streetcar track in the streets.
- `sanborn-fit.csv`: one row per 1907 sheet attempted (n, RMS, max, shipped, reason).

Shipped (2026-12-14):
- `sanborn-1907-063.json`: 7 control points, 4.7 m RMS (max 7.6 m). Car sheds, shops and old power house.
- `sanborn-1907-061.json`: left panel; 3 points on S Sierra Madre and 2 on Baltic St, 4.6 m RMS (max 6.0 m). New power house, rail and tie yard. The right-hand panel (W Fountain to W Mill) is masked.
- `sanborn-1907-099.json`: Colorado City, 5 points, 3.7 m RMS (max 6.5 m). D&RG depot.

Not shipped (numbers in the JSONs and `sanborn-fit.csv`): 77 (D&RG–Rock Island station; all control on W Huerfano, check point 22 m), 112 (Manitou; 9.9 m RMS; the D&RG depot is in an inset that is not in place), 57 (one control point; the earlier one-point placement of the Union Depot stands), 78 and 107 (no usable control).

Sanborn 1907 sheets show buildings and steam-railroad track but not streetcar track in the streets, so they fix places, not streetcar geometry. Sheet 63 does label the "C&S & Col. Mid. R.R." track in Moreno Ave.

GOAL-5 C3-C6 (2026-12-14):
- `sanborn_geo.py`: pixel <-> lon/lat for a fitted sheet (the warp.py similarity, refitted from the JSON's control points).
- `rail_tracker.py`: snaps a hand-read guide to the drawn rail pair (Sanborn draws a track as its two rails, one gauge, about 22 px, apart).
- `sanborn_trace.py`: the traces, guides and what each sheet draws; writes `gis/rails/sanborn-<edition>-<sheet>-track.geojson` (one Feature per drawn track, with its pixel trace). 1907 sheets 61 (D&RG and Rock Island yard and through tracks, coal spur), 63 (two tracks in E Moreno, spur to the old power house), 99 (D&RG main track and the second track past the Colorado City depot). No 1907 sheet draws streetcar track, so none is traced.
- `check_traces.py` (run by `scripts/check_model.py`, check 10): every traced line lies within 6 m of a drawn rail pair at points every 5 m.
- Earlier editions (C5), fitted GIS-only (GeoTIFF in `media/local/georef/`, no overlay; the app's Sanborn layer shows every overlay at once, not by date): `sanborn-1890-012.json` (6 points, 1.0 m RMS, 1.5 m max), `sanborn-1892-012.json` (0.8/1.2 m), `sanborn-1895-019.json` (1.4/2.0 m). Each draws the track out of the Rapid Transit car house past the power house, curving south into Moreno Ave to the railroad track there; the three traces agree within 5 m. No streetcar segment runs over it.
- `sanborn-1907-112.json` has an `inset_fit`: the framed D&RG depot inset fitted on its own (two points on Old Man's Trail), which places `place:drg-manitou-depot` (about 15 m).
- `sanborn-1907-099-track-px.json` (hand-read pixels) is superseded by the sheet 99 trace and no longer read.
