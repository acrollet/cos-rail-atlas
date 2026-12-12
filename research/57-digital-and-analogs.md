# Digital work and analogs (Phase 5, area: analogs)

## Overview
This pass checked three things: existing digital work that could be reused (OpenHistoricalMap, Wikidata, 3D model sites, model kits, video and digital-humanities projects), and analog subjects with better documentation than Colorado Springs. Nothing new was found for Colorado Springs itself. No HABS or HAER record covers any Colorado Springs, Colorado City or Manitou rail structure, and no 3D model of a Colorado Springs rail vehicle or building surfaced. The usable findings are on the analog side and on the licensing side.

Three of the brief's premises did not hold up and should be corrected before anyone relies on them. First, OpenHistoricalMap data is mainly CC0, but individual features can carry their own licence tags; the one Colorado feature checked was a Denver tramway tagged CC BY 3.0. Second, no evidence turned up that HAER documented the Lookout Mountain Incline in Chattanooga. The NRHP record lists the incline and does not mention HAER. Third, the Santa Fe depots by E. A. Harrison do not share a standard plan with the 1917 Colorado Springs depot. His listed works show different styles in different places.

The best proxies found are the Denver & Rio Grande depot at Littleton (HABS, same railroad, photos and data pages but no drawings), the Fort Collins Birney car survivors (same builder type and operator as the Colorado Springs Birney, with car 26 documented at The Henry Ford), and a Mount Washington roster that gives builder and sequence but no dimensions. The Mount Washington line uses a different rack system from the Manitou line, so it is a weak proxy. Wikidata's licence is CC0, but I did not capture any item IDs for the Colorado Springs lines, stations or companies, because the Wikipedia pages fetched did not expose them.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| c.1875 | D&RGW depot at Littleton: HABS data gives initial construction about 1875; the record lists 17 photos and 11 data pages, with no drawings | https://www.loc.gov/item/co0033 | high (HABS record) |
| 1898 | Atchison, Topeka & Santa Fe depot at Las Vegas, NM, built in Mission Revival style; HABS NM-208 | https://www.loc.gov/item/nm0274 | high (HABS record) |
| 1899-12-31 to 1950-06-03 | Denver tramway segment on Colorado Boulevard, dated in OHM with a fixme note that segment dates are incomplete | https://openhistoricalmap.org/way/199789211 | low (crowd-sourced, incomplete) |
| 1906 | Moffat Station, Denver, initial construction; HABS record gives 8 photos and 4 measured drawings | https://www.loc.gov/item/co0206 | high (HABS record) |
| 1907 | Fort Collins municipal streetcar operation with three cars on three lines (per the city page) | https://history.fcgov.com/explore/trolley | medium (one municipal source) |
| 1917 | Atchison, Topeka & Santa Fe depot, 555 E. Pikes Peak Ave., Colorado Springs; architect E. A. Harrison; Jacobethan style (Archipedia); the Wikipedia list gives the same year and style | https://archipediavm.upress.virginia.edu/buildings/CO-01-EP48 ; https://en.wikipedia.org/wiki/Edward_Alfred_Harrison | high (two independent sources agree) |
| 1917 | Santa Fe depot, Eureka, KS, by Harrison, in Prairie style, NRHP 12001119; a different design from Colorado Springs | https://en.wikipedia.org/wiki/Edward_Alfred_Harrison | medium (one secondary source) |
| 1924 | Fort Collins Municipal Railway Birney car 26 joins the railway (per The Henry Ford caption) | https://www.thehenryford.org/collections/explore/artifact/224778 | medium |
| 1866 | Mount Washington cog engine Hero (Peppersass) built by Campbell & Whittier, Cambridgeport, MA | https://www.thecog.com/s/steam_roster.pdf | medium (company roster) |
| 1869–1870 | Mount Washington engines George Stephenson, Hercules, Atlas and Cloud built by Walter Aiken, Franklin, NH | https://www.thecog.com/s/steam_roster.pdf | medium (company roster) |
| 1874–1908 | Mount Washington engines built by Manchester Locomotive Works (Tip Top 1874, Eagle 1878, Falcon 1883, Pilgrim 1892, the 1908 engine later No. 9) | https://www.thecog.com/s/steam_roster.pdf | medium (company roster) |
| 1895 (title) | ASME landmark brochure for the Lookout Mountain Incline Railway, dated 1895 in its file title | https://www.asme.org/wwwasmeorg/media/ResourceFiles/AboutASME/Who We Are/Engineering History/Landmarks/156-Lookout-Mountain-Incline-Railway-1895.pdf | low (file title only, not opened) |
| 2022-08-25 | KOAA feature on the Pikes Peak Trolley Museum with embedded video; four trolleys described as being restored | https://www.koaa.com/news/news5-originals/a-tale-of-trolleys-at-the-heart-of-colorado-springs | high (dated news item) |

## Entities

**Digital platforms and licences**
- **OpenHistoricalMap (OHM).** Data is mainly CC0. Imported OSM water data is CC BY-SA 2.0, and per-feature license=* tags apply where present. Sources: https://openhistoricalmap.org/copyright ; https://wiki.openstreetmap.org/wiki/OpenHistoricalMap/License. The railway project page is a stub. It recommends mapping track with start and end dates, using railway=abandoned for corridors that remain, and using owner and operator relations for changes. It does not cover Colorado or American interurbans. Source: https://wiki.openstreetmap.org/wiki/Open_Historical_Map/Projects/Railway
- **One OHM feature checked.** Way 199789211 is a Denver Tramway line on Colorado Boulevard, tagged railway=narrow_gauge, network=Tramway, electrified=yes, gauge 1067 mm, and license CC BY 3.0. Its sources are a City and County of Denver open-data set and a Hermsen Consultants report. This shows the per-feature licence pattern. I did not open any other OHM ways. Search returned openhistoricalmap.org/way/199789147 and /199789216, but they were not fetched, so their subject and licence are unknown. Source: https://openhistoricalmap.org/way/199789211
- **Wikidata.** The licensing page says all Wikidata structured data is CC0. Source: https://www.wikidata.org/wiki/Wikidata:Licensing. Wikipedia pages for the Colorado Springs and Interurban, Colorado Midland and Pikes Peak Cog railways did not expose Q-identifiers in the fetch, and I did not construct any. Q-IDs still need to be pulled from Wikidata directly.
- **Smithsonian 3D (3d.si.edu).** The site hosts 3D records, but I found no rail vehicle or depot in this pass. Source: https://3d.si.edu/explore

**3D models and model kits (reference-only unless licence is checked)**
- **CGTrader, Rio Grande Southern Galloping Goose 1946.** A Colorado narrow-gauge vehicle model. Licence not checked. Source: https://www.cgtrader.com/3d-models/vehicle/train/rio-grande-southern-galloping-goose-1946
- **free3d, Birney Safety Car 819.** A Birney-type model; prototype and licence not checked. Source: https://free3d.com/3d-model/birney-safety-car-819.html
- **Sketchfab car barn.** A generic car-barn model; no Colorado link. Source: https://sketchfab.com/3d-models/car-barn-0424191a7eb64eeb9babdbcc601bbb4e
- **NASG D&RGW station and depot models.** Three entries: Cumbres Station (Building & Structure Co. wood kit, footprint 6-1/4 by 9-1/8 in), a Dulce, NM depot by Foothill Model Works, and a Sargents, CO depot by Foothill Model Works. None is Colorado Springs or Colorado Midland. Photos are marked as copyright; the site footer reads all rights reserved. Source: https://nasg.org/Gallery/reports/scale/structures/rr/indexDenver___Rio_Grande_Western_(D_RGW)Station___Depot.php
- **American Models Dolores depot, HO kit 803.** Kit listing from search; the prototype railroad and dimensions were not checked. Source: https://www.hobbylinc.com/american-models-dolores-depot-kit-ho-scale-model-railroad-building-803
- **Walthers Birney single-truck safety streetcar, DCC.** A Birney model, with the product title naming a Philadelphia prototype. Dimensions were not checked. Source: https://www.walthers.com/birney-single-truck-safety-streetcar-dcc-spectrum-r-philadelphia
- **Trains.com, Hartland Birney review.** Product review; useful only as a proportions check. Source: https://www.trains.com/?p=12724
- **Sierra Scale Models, Manitou and Pikes Peak Cog gallery.** Company photographs of the prototype line and its points (Windy Point about 12,130 ft; summit 14,110 ft). No scale or drawing named. Source: https://sierrascalemodels.com/Gallery/Pikes/pikes.htm

**Digital humanities and video**
- **Story of Us Mobile (Colorado Springs Pioneers Museum).** Mobile history experience with maps, tours and a "then and now" photo feature. Its page does not mention streetcars, depots, the cog or the Midland. Access is through mobile.cspmstoryofus.com, as the CSPM page names it. Rights: copyright 2026, all rights reserved. Source: https://www.cspm.org/?p=21078
- **KOAA feature, 2022.** Pikes Peak Trolley Museum in its 1880s roundhouse, with video. Source: https://www.koaa.com/news/news5-originals/a-tale-of-trolleys-at-the-heart-of-colorado-springs
- **Trolley Tuesdays blog (2020).** Colorado Springs trolley post; not opened. Source: https://trolleytuesdays.blogspot.com/2020/04/trolley-tuesday-41420-colorado-springs.html

**Analog proxies (documented elsewhere)**
- **HABS CO, Littleton D&RGW depot (co0033).** Same railroad as the Colorado Springs D&RG depot, built about 1875. 17 photos, 11 data pages, no drawings. Rights: "No known restrictions on images made by the U.S. Government." Valid proxy for the railroad's depot practice and era, not for the plan. Source: https://www.loc.gov/item/co0033
- **HABS CO, Moffat Station, Denver (co0206).** Built 1906, architect Edwin Moorman, served the Denver, Northwestern & Pacific terminus. 8 photos, 4 measured drawings, 20 data pages. Useful for measured-drawing practice in Denver. Ownership of the station is not explicit in the record. Source: https://www.loc.gov/item/co0206
- **HABS NM-208, Santa Fe depot, Las Vegas, NM (nm0274).** Built 1898 in Mission Revival style. 2 photos, 4 data pages. Same railroad but a different design, so not a proxy for the 1917 Colorado Springs building. Source: https://www.loc.gov/item/nm0274
- **Santa Fe depot, Colorado Springs (E. A. Harrison, 1917).** Jacobethan depot, NRHP 79000597. Source: https://npgallery.nps.gov/AssetDetail/NRIS/79000597 (search result; I did not open the nomination for this pass).
- **Santa Fe depot, Eureka, KS (Harrison, 1917).** Prairie style, NRHP 12001119. Different design from Colorado Springs. Source: https://npgallery.nps.gov/AssetDetail/afcbfb9b-7fe6-4cbb-b600-33625b1babb7 (search result; not opened).
- **Texas Digital Library, Atchison, Topeka & Santa Fe Railway architectural drawings, 1905–1973.** A drawing collection covering Santa Fe depots, offices and businesses. The page does not name the holder, though the handle prefix points to the Texas Digital Library. No Colorado depot or Colorado Springs item is named. Source: https://swco-ir.tdl.org/collections/73aba80d-a0cc-4966-8696-d4ff6c64ac74. Worth a targeted check for Colorado items.
- **Fort Collins Birney car 21 (survivor, operating).** The city page says car 21 was the first original Birney to run, was kept and put on display, and was restored. It has run on weekends since 1984. No dimensions or drawings are given. Source: https://history.fcgov.com/explore/trolley
- **The Henry Ford, Fort Collins Street Car #26 (print, c.1935).** A Birney safety car that joined the Fort Collins railway in 1924. The record gives no length or builder. The image is a print, not a drawing. Credit line: "From the Collections of The Henry Ford. Gift of Ford Motor Company." Source: https://www.thehenryford.org/collections/explore/artifact/224778
- **The Henry Ford, American Car Company Streetcar, 1922.** Listed in search results (artifact 209550), not opened. It may be a Birney, which would make it a second same-type proxy. Source: https://www.thehenryford.org/collections/explore/artifact/209550
- **Birney Safety Streetcar No. 224 (Wikipedia).** Article surfaced in search, not opened. Source: https://wikipedia.com/wiki/Birney_Safety_Streetcar_No._224
- **Lookout Mountain Incline, Chattanooga.** NRHP record 73001774 lists the incline. It does not mention HAER or HABS documentation. The ASME landmark brochure is a possible dimension source, not opened. Sources: https://npgallery.nps.gov/AssetDetail/NRIS/73001774 ; https://www.asme.org/wwwasmeorg/media/ResourceFiles/AboutASME/Who We Are/Engineering History/Landmarks/156-Lookout-Mountain-Incline-Railway-1895.pdf
- **Mount Washington Cog Railway, engine roster.** Builders and build dates for each engine, using the Marsh rack system. No dimensions. Source: https://www.thecog.com/s/steam_roster.pdf
- **D&RGW Depots, vol. 2 (Carter, 2013).** A PDF book on D&RGW depots on utahrails.net. Not opened, so I cannot tell whether it has plans. Source: https://utahrails.net/pdf/Carter_D&RGW-Depots_Vol-2_2013.pdf

## Conflicts and open questions

1. **OHM licence.** The brief says OHM is CC0. That is correct for most data, but per-feature tags can differ. The Denver feature is CC BY 3.0, so each feature needs its own check before reuse.
2. **Lookout Mountain Incline and HAER.** The brief says HAER covered this incline. Searches surfaced two LOC records (tn0294 and tn0275), but both are unrelated HAER records in Gatlinburg, TN (a bridge and the park road system). The NRHP record makes no mention of HAER. Premise not verified. A direct search of the LOC HAER TN survey list, or the NPS HAER index, is the next step.
3. **Mount Washington as a proxy for the Manitou line.** The Mount Washington roster names the Marsh rack system and Manchester or Aiken builders. Earlier notes name Baldwin for the Manitou engines. I did not verify the Manitou rack system in this pass, so I cannot confirm the two lines share a rack. Treat Mount Washington as a weak proxy until the Manitou rack system and builder are checked.
4. **Harrison standard plan.** The brief supposes some Santa Fe depots are of the same standard design as Colorado Springs. The Harrison list shows different styles for Eureka (Prairie), Colorado Springs (Jacobethan) and Amarillo (Spanish Mission Revival). I found no Harrison plan that matches the 1917 Colorado Springs depot. The Wikipedia list is not exhaustive.
5. **Birney survivors.** The NRHP form for CS&I 135 says it was ex-Fort Collins No. 22. The Fort Collins page says car 21 survives and runs in Fort Collins. Both may survive as sister cars. The Fort Collins roster is needed to resolve this.
6. **OHM Denver dates.** The Denver tramway segment has partial start and end dates, flagged with a fixme note. Do not use these dates without a second source.
7. **Story of Us launch year.** The CSPM page says the mobile experience launched on January 30 but does not give the year.
8. **Wikidata Q-IDs.** Not captured. Query Wikidata directly for the Colorado Springs and Interurban Railway, the Colorado Midland Railway, the Manitou and Pikes Peak Railway, the Atchison, Topeka & Santa Fe Colorado Springs depot and the Pikes Peak Trolley Museum.

Gaps worth chasing in person or by request:
- Pikes Peak Trolley Museum: measure car 48 and car 59 and their trucks, as in the existing notes. Also ask whether the museum holds any Birney or Brill plans.
- History Colorado (Stephen H. Hart Research Center): check the Colorado Midland car 111 file for measured data.
- Colorado Railroad Museum: check the Midland car 111 and any Midland or Manitou drawings.

## Reconstruction notes

- **No HABS or HAER record exists for any Colorado Springs rail building, yard or vehicle.** The nearest documented depots are at Littleton (photos and data only) and Denver (Moffat Station, with four measured drawings). Both are proxies for the period and railroad, not for the building.
- **Birney car proxies.** For the Birney body, the NRHP dimension table for CS&I 135 is the only figure set. Fort Collins car 21 (operating) and car 26 (The Henry Ford print) are same-type survivors and can serve for proportions and details once measured.
- **Model kits and models for proportions only.** The Walthers and Hartland Birney models and the NASG D&RGW depot kits can serve as proportion checks. Do not use any of them as a source for dimensions without a licence and prototype check.
- **Denver tramway data in OHM** is useful as a schema example for time-aware tram lines, not for Colorado Springs geometry.

## Modeling readiness

| Subject | Best drawing source | Completeness | Access |
|---|---|---|---|
| D&RG depot, Colorado Springs (1887) | None found; HABS analog co0033 (Littleton) gives photos and data pages only | photos only (analog) | online (LOC) |
| Santa Fe depot, Colorado Springs (1917) | NRHP nomination; 1916 Harrison drawings reported at PPLD (from Phase 1 notes), not seen | photos and text online; drawings unverified | request (PPLD) |
| Birney car, CS&I 135 (1919) | NRHP dimension table; no plans | dimensions only | in person (museum) |
| Birney car, Fort Collins 21 and 26 | Photos and museum notes; no dimensions | photos only | in person (Fort Collins; operating) and online (THF print) |
| Moffat Station, Denver (1906) | HABS co0206, 4 measured drawings | full measured set (analog, different building) | online (LOC) |
| Lookout Mountain Incline, Chattanooga | NRHP record; ASME brochure (not opened) | text and brochure only | online |
| Mount Washington cog engines | Company roster; no dimensions | text only | online |

## Asset candidates

None recorded. No direct file URL (IIIF, PDF or download link) appeared in any fetched page for these items. HABS record pages were fetched as metadata only, and their download links were not visible in the pages read.
