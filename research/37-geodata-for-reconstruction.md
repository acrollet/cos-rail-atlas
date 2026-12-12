# Geodata for reconstruction (elevation, historic imagery, vector, georeferencing)

## Overview
This pass looked for the geospatial inputs needed to model Colorado Springs rail in 2D and 3D: terrain, historic aerial photos, georeferenceable maps, and vector layers for track, buildings and landmarks. It is catalog-only. Nothing was downloaded.

The main finding is a gap. I could not confirm a USGS 3DEP lidar project or 1 m DEM that covers El Paso County, Colorado Springs, Manitou Springs or Pikes Peak. The one 3DEP page that names El Paso refers to El Paso, Texas. The best candidates are a statewide Colorado lidar archive on AWS (CC0, coverage not verified), the Colorado OIT lidar coverage index, and two USGS 2018 Colorado Priority projects whose footprints are still unconfirmed. The county sells 2011 lidar-derived 2-ft contours, not the point cloud.

Historic aerials are better documented. USGS Aerial Photo Single Frames is public domain and includes entity IDs, but I could not reach EarthExplorer, so no El Paso frame IDs were found. CU Boulder holds about 4,700 Forest Service Colorado photos from 1938 to 1947, and the Pioneers Museum has a 1942 Colorado Springs aerial. Sanborn coverage is strong: Colorado Springs editions from 1883 to 1962 are listed by holder, and the LOC Colorado City 1902 item carries a public-domain statement.

Vector data is mostly available. CDOT rail lines are a small shapefile with an unverified public-domain claim. Geofabrik and OSM cover the abandoned-railway tagging, under ODbL. Microsoft US building footprints are ODbL. NRHP spatial data is a federal dataset. Abandoned-rail sites (Palmer Lake to Crews) exist but carry no reuse terms.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1883 | First Sanborn edition of Colorado Springs listed (3 sheets) in the DPL inventory; LC and CU hold copies | https://history.denverlibrary.org/sites/history/files/Colorado_Fire_Insurance_Maps_2023May.pdf | high |
| 1900-10 | Sanborn Colorado Springs, 28 sheets, color, scale about 1:600 | https://cudl.colorado.edu/luna/servlet/detail/UCBOULDERCB1~21~21~103372~125223:Insurance-maps-of-Colorado-Springs, | high |
| 1902-11 | Sanborn Colorado City, 6 sheets, LOC item marked public domain | https://www.loc.gov/item/sanborn00975_004/ | high |
| 1907 | Colorado Springs Sanborn volumes begin (116 to 117 sheets, updated through 1948 to 1962) | https://history.denverlibrary.org/sites/history/files/Colorado_Fire_Insurance_Maps_2023May.pdf | medium |
| 1937 | Earliest date in USGS Aerial Photo Single Frames; the page says "1937 to the present" | https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-aerial-photo-single-frames | high |
| 1938-1947 | About 4,700 US Forest Service Colorado aerials, digitized at CU Boulder; El Paso County share not stated | https://libraries.colorado.edu/libraries-collections/rare-distinctive/map-collection/historical-aerial-photographs-colorado | high |
| 1942-11-08 | Pioneers Museum aerial photo (cat. a89-89-11) showing Pikes Peak, the Front Range and Colorado Springs | https://cspm.pastperfectonline.com/photo/78ED539A-E8F9-42A6-91B5-845927339270 | high (date); medium (content) |
| 1947 | Aerial base used in UCCS East Library animation with parcels and streets | https://labs.uccs.edu/crefdh/urban-animations/east-library/ | medium |
| 1971-1973 | DPL "COLORADO" statewide black-and-white set, indexed to USGS 7.5' grid | https://history.denverlibrary.org/research/aerial-imagery-denver-and-colorado | medium |
| 1980-1989 | NHAP, about 500,000 frames, conterminous US | https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-national-high-altitude-photography-nhap | high |
| 1987-2007 | NAPP, more than 1.3 million frames, 1:40,000 | https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-national-aerial-photography-program-napp | high |
| 2003-2024 | El Paso County aerial series at 6-inch and 1-foot; years 2003 to 2024 | https://admin.elpasoco.com/digital-strategy-and-technology/licensed-gis-data/ | high |
| 2011 | El Paso County LiDAR bare-earth; the county publishes only derived 2-ft contours | https://admin.elpasoco.com/digital-strategy-and-technology/licensed-gis-data/ | high |
| 2011-02-01 | CDOT rail lines dataset issued | https://geo.colorado.edu/catalog/47540-5c9bea1b8b8df0000ae3d5ad | high |
| 2017-03 | Microsoft building footprints: Denver only for Colorado | https://wiki.openstreetmap.org/wiki/Microsoft_Building_Footprints | high |
| 2018-05-07 to 2018-06-23 | CWCB Eastern North Priority collection, QL2 (LAS 1.4); coverage not stated | https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CO_EasternColorado_2018_A18/USGS_CO_EasternColorado_2018_A18_Project_Report.pdf | high (dates); low (coverage) |
| 2018-05-23 to 2018-08-12 | CWCB Priority 2 South flights, QL2, 1,642 tiles of 3,000 ft; counties not stated | https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CO_EasternColorado_2018_A18/CO_Eastern_South_Priority2_2018/reports/CWCB_South_Priority2_Summary_Report.pdf | high (dates); low (coverage) |
| 2018-06 | Microsoft footprints, about 125 million across 50 states | https://wiki.openstreetmap.org/wiki/Microsoft_Building_Footprints | high |
| 2020 | USGS Fountain Creek survey: lidar, RTK points and DEMs, Colorado Springs to Pueblo | https://doi.org/10.5066/P98J7DRO | high |
| 2026-06-04 | NPS NRHP public spatial dataset last updated | https://home.nps.gov/subjects/nationalregister/data-downloads.htm | high |

## Entities

**Elevation and lidar**
- USGS "3DEP, El Paso" (https://www.usgs.gov/media/images/3dep-el-paso): El Paso, Texas, lidar, c.2014. Not Colorado. Do not use for this project.
- CWCB Eastern Colorado 2018 A18 (project name CO_EasternColorado_2018_A18, work unit CO_Eastern_North_Priority_2018): QL2, Optech Galaxy linear-mode lidar, EPSG 6430/6360 with GEOID12B, DEM GSD 2.0 (units not stated). Tile index not given. Coverage unconfirmed.
- CWCB Priority 2 South: tile shapefile "CWCB_South_Priority_tiles_1642total_CO_S.shp", tiles 3000 x 3000 US survey ft, no overlap. Aggregate density 3.692 points per m2. NVA RMSE(z) 0.044 m. Coverage unconfirmed.
- Fountain Creek 2020 (USGS, DOI 10.5066/P98J7DRO): 10 study areas, lidar point clouds, DEMs and elevation-change rasters (v2.0 added 2015 to 2020 change). Bounding box -104.8563 to -104.5706 longitude, 38.2357 to 38.8458 latitude. Public, no license stated; the metadata XML is at data.usgs.gov.
- Colorado OIT statewide lidar on AWS (bucket colorado-public-elevation-data, us-west-2; CC0 1.0). Coverage and file list not verified.
- Colorado OIT LiDARcoverage MapServer (https://gis.colorado.gov/public/rest/services/OIT/LiDARcoverage/MapServer): LAS and DEM coverage index. Use it to check tile footprints over Colorado Springs before any download.
- El Paso County licensed data: 4000 x 4000 ft tiles; 2-ft contours from 2011 LiDAR bare earth, $100 per tile on a 3-year license. Original lidar not released. Aerial tiles: 6-inch $100 per tile, 1-foot $50 per tile.

**Historic aerial imagery**
- USGS Aerial Photo Single Frames: over 6.5 million frames, USGS 2,960,599, BLM 903,900, NASA JSC 374,533, NASA Ames 338,503, USAF 263,450, Army Map Service 227,789. Scales 1:1,000 to 1:199,000. Frames not georeferenced. Entity ID format DDAPPPPPRRRFFFF (example AR5750022260121) and Photo ID APPPPPRRRFFFF. Medium-resolution (400 dpi) files and existing 1000 dpi scans are free.
- NAPP (1987 to 2007) and NHAP (1980 to 1989): both public domain per USGS, free medium-resolution downloads on EarthExplorer.
- CU Boulder historical aerials: about 4,700 Forest Service Colorado photos (1938 to 1947) on CU Digital Library. ArcGIS index: https://ucboulder.maps.arcgis.com/apps/webappviewer/index.html?id=7ef03caa3cd848139ce0e9176da9b7e8. CU's "Indexes to aerial photographs of Colorado" are scanned.
- Mines discovery interfaces (footprint indexes, no scans): large-area 1:34,000 to 1:120,000, small-area 1:2,000 to 1:33,000.
- DPL: COLORADO statewide 1971 to 1973, 36 x 24 in prints, indexed; a 1937 survey covers Adams, Arapahoe, Boulder, Denver, Jefferson, Larimer, Morgan and Weld, not El Paso.
- Pioneers Museum aerial a89-89-11 (1942-11-08), marked "Compliments of the 7th Photo Rcn. Sqdn." No rights statement or download on the page.

**Sanborn and historic maps**
- Colorado Springs editions (DPL inventory): 1883 (3 sheets), 1886, 1886 to 1888, 1890 (12), 1892 (13), 1895 (24), 1900 (28), 1907 (116, includes Colorado City and Manitou), 1917 update, 1922 supplement, 1907 to 1948 (117, History Colorado), 1907 to 1954 (116, PPLD), 1907 vol. 1 and 2 updated 1962 (92 and 65 sheets, LC).
- Colorado City editions: 1890 (3), 1892 (3), 1897 (3), 1902 (6).
- Oct 1900 set (CU, 28 sheets): rights statement NoC-US (publisher believes public domain); viewing by appointment only; no download link on the page.
- Colorado City 1902 (LOC sanborn00975_004): LOC says "free to use and reuse". IIIF manifest is listed but no URL shown on the item page.
- USGS historical topographic maps: Manitou Springs 1948 is sold as a historical topo; a 1961 reprint is on pastmaps.com. The USGS collection page is at https://www.usgs.gov/core-science-systems/ngp/topo-maps/historical-topographic-map-collection (not fetched this pass).
- PPLD city directories 1879 to 1929, digitized: https://digitalcollections.ppld.org/nodes/view/793034
- City of Colorado Springs plat viewer: https://web1.coloradosprings.gov/subdivview/ (original plats)
- David Rumsey georeferencer: https://www.davidrumsey.com/view/georeferencer. No Colorado Springs warped map identified.

**Vector**
- CDOT Rail Lines (CU Colorado GeoLibrary, ARK 47540/5c9bea1b8b8df0000ae3d5ad): polyline shapefile, issued 2011-02-01. Direct zip https://geo.colorado.edu/apps/geolibrary/datasets/railroads_X4.zip. WFS layer railroads_x4. The host says it "believes" the item is public domain; CDOT is a state agency, so the claim is not a federal basis.
- abandonedrails.com Colorado index: Palmer Lake to Crews (AT&SF, CB&Q, C&S, D&RGW) and the Manitou Incline. No mileposts or reuse terms on the index page.
- OSM Colorado/Railroads wiki: tagging notes; one line says parts are "tagged railway=disused"; abandoned sections are listed by railroad.
- Geofabrik technical page: ODbL 1.0, daily extracts, .osm.pbf and .shp.zip. A Colorado extract is not named on the fetched page.
- Microsoft US building footprints (ODbL): June 2018 release, GeoJSON, GitHub. Colorado coverage in the 2017 release was Denver only.
- NRHP Public Dataset spatial data (NPS, IRMA 2210280): file geodatabase; the page names no shapefile or KML.

## Conflicts and open questions

- **Which "El Paso"?** The USGS image page for 3DEP El Paso is El Paso, Texas. Keep it out of the Colorado Springs data set.
- **Lidar coverage unknown.** Neither CWCB 2018 project names its counties, and the only coordinate in the Priority 2 report sits in an unrelated NOAA link. Check tile footprints in the OIT MapServer before assuming coverage.
- **DRCOG 2020 lidar** (rockyweb CO_DRCOG_2020_B20) is the Denver region, so it does not cover El Paso County.
- **Aerial coverage period.** Mines says "mid-1930s through early 2000s"; USGS says "1937 to the present"; data.gov labels the frames "1937 - 2014". Not resolved.
- **Fountain Creek date:** 2020 (data collection) vs 2021 (v2.0 posting). Both are shown in the record.
- **Sanborn holders:** DPL lists PPLD's 1907 to 1954 set as an oversized in-person book. LOC shows the same editions online, but the LOC item IDs for Colorado Springs were not all confirmed.
- **Still open:** El Paso frame IDs in USGS Aerial Photo Single Frames (need EarthExplorer; no project codes found). Whether the CU USFS photos include El Paso. The rights text on CU item pages (CU Digital Library pages were behind an access check). NRHP rights.

## Reconstruction notes

**Recommended minimal stack for one reconstruction: the 1900 downtown depot district.**

1. **Base map:** Sanborn Colorado Springs, Oct 1900 (28 sheets). Use the LOC or CU copy. The LOC set is already in the phase 2 manifest. Sheets give footprints, materials and tracks. Sizes not shown on the pages I saw; check the manifest.
2. **Street and parcel alignment:** USGS Colorado Springs historical quad (GeoPDF already in the manifest) and the OSM current street network. Add the Colorado City 1902 sheets for the west edge.
3. **Terrain:** Two options. (a) Buy 2011 El Paso 2-ft contours, one or two 4000-ft tiles at $100 each, and interpolate a DEM in QGIS. (b) Check the OIT lidar coverage index and the AWS bucket; if a tile covers downtown, derive a 1 m DEM from ground returns. The 1 m DEM is not confirmed to exist for El Paso.
4. **Imagery check:** one 1937 to 1947 frame (USFS in CU, or USGS ASF via EarthExplorer) and the 1942 Pioneers Museum aerial. Use them to check footprints and the rail corridor, not as textures.
5. **Vector overlays:** CDOT rail zip (small), OSM railway history with abandoned and disused tags, and Microsoft footprints clipped to the district for current buildings (ODbL share-alike applies).
6. **Tools:** QGIS Georeferencer for Sanborn sheets (ground control points on intersections and building corners), GDAL (gdal_translate, gdalwarp, gdalbuildvrt) for mosaics and tiling, and the BlenderGIS add-on to import the DEM and footprints into Blender. This tool list is from general knowledge, not from a fetched source.

**Size estimates (my arithmetic, not from a source):** A 2 km x 2 km 1 m float32 DEM is about 16 MB. Lidar for that area at about 2 to 8 points per m2 is roughly 4 to 16 million points, which is tens to a few hundred MB in LAS. Sanborn JP2 sheets: check the manifest. Statewide Colorado lidar and the Microsoft footprint file are far larger than 500 MB, so clip them before download.

**Asset decision:** No image or PDF direct file was tied to this area beyond existing manifest items. The one small direct download is the CDOT rail zip, recorded in the catalog only: its asset format list does not include zip and its public-domain claim is the holder's, so pd_basis stays null.
