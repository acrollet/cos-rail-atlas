# Historical aerials and lidar for El Paso County (gap 72)

## Overview

This pass tried to close the gap in historical aerial photography (1936 to 1975) and modern elevation data for Colorado Springs, Colorado City, Manitou Springs and the Cog Railway and Incline corridor. It produced 27 catalog records (`catalog/72-aerials-lidar.jsonl`) and 16 figures (`research/data/72-aerials-lidar.csv`). No asset candidates were recorded, because no direct file URL for an El Paso County aerial or tile appeared in any fetched page.

The gap is only partly closed. The main findings are:

- **Lidar.** A 2018 USGS 3DEP project named El Paso Priority covers the county area: 6,823 LAS 1.4 tiles and a 2-ft DEM set in NAD83(2011) Colorado Central (ftUS). Its QC reports show a Rail classification value and an elevation maximum of 14,109 ft. Neither report names the county, so coverage is inferred. The county's own 2011 bare-earth lidar is not released as raw points.
- **1962 ASCS index.** The Commodity Stabilization Service and Park Aerial Surveys index sheets for El Paso County (set YL CC) and a second index that also covers El Paso (set YM CC) are online with five JPEG index images each. No file URLs were shown.
- **Aerial frames.** No El Paso frame ID was located. EarthExplorer cannot be queried from here, so the single-frame archive remains open.
- **1947 city imagery.** The city's 1947 comparison was credited to USGS and USDA. Its ArcGIS app returned "Item Replacement" when fetched.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1934/1957 | NARA RG 145 aerial series (USDA, FSA/ASCS holdings) spans this range; El Paso County entry not verified | https://www.archives.gov/research/cartographic/aerial-photography/rg-145-fsa-aerial-photography | high (span), low (El Paso) |
| 1937 | Earliest year stated for USGS EROS single-frame aerials | https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-aerial-photo-single-frames | high |
| 1938-1947 | USFS aerials at CU Boulder (Colorado set); El Paso coverage not confirmed | https://libraries.colorado.edu/libraries-collections/rare-distinctive/map-collection/historical-aerial-photographs-colorado | medium |
| 1942-11-08 | Army Air Forces photo-reconnaissance aerial of Colorado Springs, Pikes Peak and Prospect Lake; no rail named | https://cspm.pastperfectonline.com/photo/78ED539A-E8F9-42A6-91B5-845927339270 | high (date), medium (content) |
| 1947 | Colorado Springs aerial used in the city's then-and-now comparison; credited to USGS and USDA | https://koaa.com/news/colorado-living/2019/03/26/colorado-springs-then-and-now-what-did-your-neighborhood-look-like-in-1947 | medium |
| 1950-10-02 | Example USGS single frame from a 1950 LP project in Colorado (Gunnison area, not El Paso); shows entity-ID format and 1:24,000 scale | https://earthexplorer.usgs.gov/scene/metadata/full/5e83d8e4870f4473/AR1LP0000010193/ | high |
| 1955 | USDA imagery index holdings begin (FSA catalog header, 1955 to present) | https://www.fsa.usda.gov/Internet/FSA_File/catalog.txt | high |
| 1962 | CSS/Park Aerial index, El Paso County (set YL CC), five JPEG index images | https://repository.mines.edu/entities/publication/9ffd53bd-fd89-4e38-93f4-be6485226436 | high (date), medium (coverage) |
| 1962 | CSS/Park Aerial index, Pueblo County with El Paso County among eight counties (set YM CC) | https://repository.mines.edu/entities/publication/e8492622-c046-4c63-bcf8-db61f9666339 | high (date), medium (coverage) |
| 1962-08-10 | USGS index sheet for Colorado (Gunnison and Hinsdale counties, BLM); not El Paso | https://www.usgs.gov/media/images/index-790250-colorado-1962 | high |
| 1971-1973 | Statewide COLORADO black-and-white set indexed to USGS 7.5-minute grid; El Paso inclusion not stated | https://history.denverlibrary.org/research/aerial-imagery-denver-and-colorado | medium |
| 2003 | Earliest El Paso County historical imagery in the county license list | https://admin.elpasoco.com/digital-strategy-and-technology/licensed-gis-data/ | high |
| 2011 | El Paso County LiDAR bare earth (15 cm vertical, about 1.4 m average spacing); county releases 2-ft contours only | https://admin.elpasoco.com/digital-strategy-and-technology/licensed-gis-data/ | high |
| 2018-05-06 to 2018-07-25 | GPS time range of El Paso Priority lidar points | https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CO_EasternColorado_2018_A18/CO_Eastern_ElPaso_2018/reports/USGS_CO_Eastern_ElPaso_2018_LPC_Report_FINAL.txt | high (time range), medium (project coverage) |
| 2019-01-19 | Date printed on the El Paso Priority summary report (QL2) | https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/metadata/CO_EasternColorado_2018_A18/CO_Eastern_ElPaso_2018/reports/CWCB_El_Paso_Priority_Summary_CO_C_QL2.pdf | high |
| 2025-02-14 | Last update of the USGS 3DEP 1 m DEM collection record | https://catalog.data.gov/dataset/1-meter-digital-elevation-models-dems-usgs-national-map-3dep-downloadable-data-collection | high |

## Entities

**USGS EROS Aerial Photo Single Frames (entity IDs).** The collection page states over 6.5 million frames, public domain, EarthExplorer access, free medium-resolution downloads, and high-resolution film scans at $30 per frame. The data dictionary defines the entity ID as DD + A + P + R + F (data set designator, agency, project, roll, frame). The example 1950 frame has project LP000, roll 000001, frame 193, flying height 12,000 ft and focal length 151.5 mm. That is not an El Paso frame. The page names the AHAP, NHAP and NAPP lineage. (https://www.usgs.gov/centers/eros/science/usgs-eros-archive-aerial-photography-aerial-photo-single-frames ; https://www.usgs.gov/centers/eros/science/aerial-photo-single-frames-data-dictionary)

**NARA RG 145 (USDA/FSA/ASCS aerial photographs).** The NARA page says the county-by-county finding aid is Special List 25. Indexes from 1952 are mostly digitized; indexes from 1956 onward are negatives that can only be viewed on a light table on site. Ordering runs through the film can (ON cans at the Lenexa Federal Records Center, DN cans on site). Special List 25 is a downloadable spreadsheet: https://unwritten-record.blogs.archives.gov/wp-content/uploads/sites/6/2020/01/Special-List-25-United-States.xlsx. Opening it and filtering Colorado for El Paso County is the quickest way to check whether ASCS frames for 1950s exist. I did not open it.

**CSS/Park Aerial 1962 index sets.** Both sets are index sheets: each has five JPEG images (roughly 3.4 to 6.4 MB) and is credited to Park Aerial Surveys, Inc. and the United States Commodity Stabilization Service. Both pages carry the NoC-US rights statement. The El Paso set (YL CC) names El Paso County and parts of Elbert, Douglas, Pueblo, Fremont and Lincoln counties. The Pueblo set (YM CC) names El Paso among eight counties. Colorado Springs is not named in either. Frame numbers on these indexes can be used to request the 1962 frames from USDA APFO.

**USDA APFO imagery holdings.** The APFO historical holdings report (Mathews, 2005) describes the vault, and the FSA catalog text covers USDA imagery from 1955 to the present by county. The part of the catalog I could read covered only Alabama, so the Colorado section is unchecked. APFO sales contact: apfo.sales@slc.usda.gov (from the catalog page). (https://www.fsa.usda.gov/Internet/FSA_File/vault_holdings2.pdf ; https://www.fsa.usda.gov/Internet/FSA_File/catalog.txt)

**Colorado School of Mines, Arthur Lakes Library.** The guide describes about 167,000 aerial photographs of Colorado, mostly from the mid-1930s to the early 2000s, with a large-area index and a small-area index that show frame footprints. The guide does not name El Paso County. Paper indexes are in the Map Room. (https://libguides.mines.edu/maps/aerial_photos)

**City of Colorado Springs (1947 swipe app).** The KOAA article credits the 1947 frame to USGS and USDA. The ArcGIS storytelling app that compares 1947 with today could not be read: the fetched page showed only "Item Replacement". (https://coloradosprings.maps.arcgis.com/apps/StorytellingSwipe/index.html?appid=4ea92d97392c48c2ad884a5f0cd1a6ad&webmap=a3e0c4d8c3144a2591161d34ccbfce1b#)

**El Paso County GIS (licensed).** Aerial imagery exists for 2003 to 2024 at 6-inch or 1-foot resolution, sold in 4000 ft tiles at $100 per tile (6-inch) or $50 (1-foot) for a three-year license. The 2011 bare-earth lidar is sold only as 2-ft contours at $100 per tile. The county says it does not release the raw points (15 cm vertical accuracy, about 1.4 m average spacing). (https://admin.elpasoco.com/digital-strategy-and-technology/licensed-gis-data/)

**El Paso County contours service.** The ArcGIS item says the contours were built from the 2011 lidar bare-earth model with hydro breaklines. Its licence text names Sanborn Map Company as publisher and warns that surface conditions may have changed. (https://gisservices.elpasoco.com/arcgis2/rest/services/Public/Contours/MapServer/2/iteminfo?f=pjson)

**USGS 3DEP El Paso Priority, 2018 (CWCB funded, QL2).** This is the most useful find for the gap. Facts from the three reports:

- Project name "El_Paso_Priority". The summary report names no county and gives no work unit ID, sensor or point density. It gives the coordinate system as NAD83(2011) Colorado Central (ftUS, EPSG 6428), NAVD88 height, and tile size 3,000 x 3,000 US survey ft. Tile count: 6,823 LAS files (the tile index is named "6823total"). The report does not give a download URL, only Windows paths.
- The LAS QC summary covers all 6,823 files: LAS 1.4, point format 6, classes 1 unclassified, 2 ground, 7 low point, 9 water, 10 rail, 17 bridge deck and 18 high noise. Files are named LD#####. GPS times run from 6 May to 25 July 2018.
- The DEM QC summary covers 6,823 float32 GeoTIFFs named dem_LD#####.tif with NoData -9999. The cell size is recorded as 2.0 with no unit; given the ftUS CRS it is probably 2 ft, not 1 m. Elevation range 5,052.58 to 14,109 (ftUS).
- The 14,109 ft maximum is consistent with the Pikes Peak massif, but the report does not say so. The tile set is therefore probably at least partly in the county, though the footprint is not confirmed.
- The folder listing shows subfolders USGS/ and contractor_provided/ under the project. Their contents were not opened.

**USGS 3DEP 1 m DEM collection.** The record states that all 3DEP products are public domain. It gives no tile URL, format or El Paso coverage. (https://catalog.data.gov/dataset/1-meter-digital-elevation-models-dems-usgs-national-map-3dep-downloadable-data-collection)

**Pioneers Museum 1942 aerial (a89-89-11).** The photo is marked as a 7th Photo Reconnaissance Squadron print dated 8 November 1942, in the "SCLH Photographs - Aerial" collection. No rights statement or download link is shown. The description names no rail lines, depots or yards.

## Conflicts and open questions

- **Single-frame date range.** The USGS page says "1937 to the present" in the body, but its own table ends at 2014. The collection record gives 1937 to 2014.
- **El Paso in the 2018 lidar.** Project name and elevation range point to El Paso. The reports do not name the county, so this needs a tile-footprint check against the Colorado OIT LiDAR coverage index or The National Map before it is treated as fact. The OIT service was not queried here.
- **1 m or 2 ft.** The 2018 DEM reports a 2.0 cell size, not 1 m. No 1 m DEM tile for El Paso was identified.
- **1947 imagery source.** The city credits USGS and USDA, but the frame's agency, project and roll are unknown. It may be an ASCS frame; that is unverified.
- **EarthExplorer frames.** No El Paso entity IDs were found. EarthExplorer could not be queried from this environment.
- **Gazette 2021 interactive article.** A search returned a Gazette page that compares Colorado Springs over 74 years. The page redirected and could not be read, so it is not cataloged.
- **Index mosaic 790250.** The USGS index for Colorado 1962 lists direct JPG files on an AWS host. It covers Gunnison and Hinsdale counties, not El Paso, so it was not recorded as an asset.

## Reconstruction notes

**Terrain.** The 2018 El Paso Priority LAS and DEM tiles are the best route to 3D terrain for the corridor. Ground (class 2) and rail (class 10) points are both in the classification set, so a rail-point layer may be extractable for the Manitou corridor and the yards. The tile-level download path is still unknown; the tile index is the next target.

**Aerial base for 1937 to 1975.** No frame for the Colorado Springs core is confirmed. Options in order of likely payoff:

1. Use the Mines footprint indexes and the USGS single-frame footprints to find any 1937-1972 frame over the Colorado Springs corridor. Check the city's and downtown's coordinates in the viewer.
2. Filter Special List 25 for El Paso County and check the years listed.
3. Use the 1962 CSS index images (YL CC) to pick frame numbers, then request them from USDA APFO.
4. Use the 1942 Pioneers Museum aerial for the 1942 base of the city; it is a single aerial view, not a mosaic, and its camera angle is not stated.

**Physical copies and access.**

- NARA College Park (Cartographic Research Room): RG 145 ASCS/FSA aerials; ON cans at the Lenexa Federal Records Center, ordered in about three business days; DN cans on site.
- Colorado School of Mines, Arthur Lakes Library Map Room (Golden): about 167,000 Colorado air photos and the paper indexes; flat-file sets for Denver and Jefferson County.
- Denver Public Library, Western History (in person): 1937 eight-county set, 1960s and 1970 Denver sets, 1971-73 COLORADO statewide prints (36 x 24 in), indexed to the USGS grid.
- CU Boulder, Earth Sciences and Map Library: USFS 1938-1947 aerials and indexes; rad@colorado.edu and 303-492-6133 (from the CU guide).
- Pioneers Museum, Colorado Springs: 1942 aerial, object a89-89-11.
- Pikes Peak Library District: the 1947 aerial has not been located in its catalog; not checked in person.
