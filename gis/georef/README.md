# Georeferencing

One JSON per sheet: control points (pixel on the full-size scan, lon/lat from TIGER 2024 intersections), the fitted affine, the error, and features read off the sheet.

- `sanborn-1907-063.json`: 7 control points, RMS 2.8 m (max 4.8 m), 0.069 m per pixel. Locates the car sheds, shops and old power house.
- `sanborn-1907-057.json`: one control point plus the scale from sheet 63; about 15 m. Locates the Santa Fe "Union Depot".

Sanborn sheets show buildings and steam-railroad track but not streetcar track in the streets, so they fix places, not streetcar geometry. Sheet 63 does label the "C&S & Col. Mid. R.R." track in Moreno Ave.

`warp.py` fits and warps the sheets with rasterio (GDAL 3.10 bundled; `pip install --user rasterio`). It writes a GeoTIFF to `media/local/georef/` and a small JPEG overlay to `site/overlays/`, which the map shows as a toggle layer.

- `sanborn-1907-061.json`: left half of the sheet only; three collinear control points on S Sierra Madre, so scale and rotation come from one street (scale 7% off sheet 63). About 10 m. Locates the new power house and the rail and tie yard.
- Sheet 77 (D&RG–Rock Island station) is a composite of insets at different orientations and is not done.

To do: sheets 77 (D&RG–Rock Island station), 99, 107, 112, 37; write warped tiles for the map once a raster toolchain (GDAL) is available.
