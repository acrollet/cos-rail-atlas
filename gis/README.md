# GIS layers

**Format decision.** The source of truth is **plain GeoJSON in git** (text, diffable, readable directly by QGIS and by web maps). Each track segment is one feature, and its time attributes drive the interactive map:

| field | meaning |
|---|---|
| `id` | stable segment id |
| `line` | line name, as in research/interp/streetcar-line-chronology.md |
| `valid_from`, `valid_to` | ISO date or year; empty means unknown |
| `confidence` | H / M / L (see the chronology) |
| `sources` | short citations; full detail in research/ |
| `geometry_source` | how the line was drawn |

**Files.**
- `segments.csv`: the editable table (street, from-street, to-street, dates, sources).
- `build_segments.py`: cuts each segment from the street centrelines and writes `streetcar-segments.geojson`.
- `base/tiger2024-roads-cos.geojson`: US Census TIGER/Line 2024 roads for the area, public domain. These are **modern** centrelines. Downtown streets are almost unchanged since 1890, but outlying alignments, private rights of way and since-closed blocks have to be traced from georeferenced historic maps (1909 bird's-eye, Sanborn sheets, USGS 1893/1909 topos, 1895 Davis & Hennigar once scanned).

**Checks so far.** West side + Manitou Ave from the Cascade/Colorado corner comes to 6.4 mi; SRJ 1903 gives the Manitou line as 34,000 ft (6.44 mi) from the central loop. The Ruxton segment is 0.61 mi; the sources give "½ mile" (SRJ 1903) and 0.70 mi (PUC 1930).

**Planned stack for the interactive version.**
- Vector layers: this GeoJSON, plus railroads and stations, all with `valid_from`/`valid_to`.
- Historic rasters: each map is georeferenced in QGIS (GCPs saved in git), exported as Cloud-Optimized GeoTIFF, then tiled to PMTiles. Only public-domain sheets go public.
- Viewer: MapLibre GL JS with a year slider that filters features by date and cross-fades the nearest-dated historic map, plus click-through to sources and photos.
- Hosting: a static site (GitHub Pages works with PMTiles); no server needed.

**Prototype viewer.** `site/streetcar-map.html` is a self-contained Leaflet page (TIGER street context, year slider, segment popups). The data is embedded inline, so regenerate it after rebuilding the segments. It's published privately as a claude.ai artifact for review.

## Street years (`gis/street-years.json`)
Approximate first year for each TIGER road piece, from subdivision plat recording dates (City of Colorado Springs GIS, `https://gis.coloradosprings.gov/arcgis/rest/services/GeneralUse/LandRecords/MapServer/2`, fields RECDATE / ORIG_RECDATE). The raw layer is kept local only (`media/local/work/cos-subdiv/`, fetched 2026-12-13 for the map bounding box, 6,070 plats). Regenerate with `python3 gis/date_streets.py`; the method is in the script's docstring.

Limited-access roads take their opening year from `gis/street-years-manual.csv` (sources in the file). Manitou Springs plats come from the Manitou Springs subdivision layer, dated through the county DOCUMENT numbers it shares with the Colorado Springs layer.
