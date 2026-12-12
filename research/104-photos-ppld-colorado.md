# Photos: Pikes Peak Library District and other regional photo collections (Phase 10, NN 104)

## Overview
This pass searched the PPLD Digital Collections through the search engine, with a site restriction, and checked the Pioneers Museum, Colorado College, the Pikes Peak Trolley Museum, and a Flickr photo. The result is smaller than the 80 to 200 asset target. Most PPLD node pages returned a client error when fetched, so for about two thirds of the PPLD hits the only metadata is the title shown in search. Those items are recorded with `resolve: browser` and no date or rights. Verified items are a few: a Pioneers Museum depot view (c.1890), a Colorado Midland wreck (1902), a Midland Terminal view (1949), and a 1981 Flickr depot photo. The PPLD search pages themselves (nodes/search?q=...) also failed to load, so no result count was seen. Rights labels on the verified PPLD items are "In Copyright - Educational Use", which makes them reference-only. The Denver Public Library hits that surfaced were mostly Denver and Pueblo street railway photos. They are outside the Colorado Springs scope, so they were not catalogued. Nothing was downloaded.

Totals: 30 catalog records (`catalog/104-photos-ppld-colorado.jsonl`), 27 asset candidates (`assets/candidates/104-photos-ppld-colorado.jsonl`), all with `resolve: browser` and no `download_url`. The PPLD node 1042679 (Bird's Eye View, c.1900) is already in the manifest and was not repeated.

## Timeline
| Date | Event | Source URL | Confidence |
|---|---|---|---|
| c.1890 | Denver & Rio Grande depot, Colorado Springs, east view with carriages, cars and staff (CSPM 41-214) | https://cspm.pastperfectonline.com/photo/635190AA-B234-4909-97A9-295055414900 | medium (record date only) |
| c.1891 | Street car on Tejon Street crossing Pikes Peak Avenue, Antlers Hotel behind; credited to W. H. Jackson | https://faculty1.coloradocollege.edu/~bloevy/trolley/CosTrolleyOne.htm | low (caption on a student site, not the original) |
| 1902-06 | Wreck on the Colorado Midland Railway (PPLD) | https://digitalcollections.ppld.org/nodes/view/14751 | high (item page title) |
| 1915 | A horse car brought out for display (caption; no photo date) | https://faculty1.coloradocollege.edu/~bloevy/trolley/CosTrolleyOne.htm | low |
| 1917 | Santa Fe depot built (taken from the existing photo-gaps note, not re-checked in this pass) | research/73-photo-gaps.md | low |
| 1949-02-18 | Midland Terminal photograph (PPLD) | https://digitalcollections.ppld.org/nodes/view/75671 | high (item page date) |
| 1981-08-28 | Manitou cog depot photographed (Flickr, All Rights Reserved) | https://flic.kr/photos/hardhatmak/22917814404/in/album-72157661330720809 | high (photo date on the page) |

## Entities
- **Denver & Rio Grande depot, Colorado Springs.** Pioneers Museum 41-214 (c.1890), anonymous, no rights statement. PPLD node 1044291 has the same title, date unknown. Both are high value for depot reconstruction.
- **Colorado Midland Railway / Midland Terminal.** PPLD 14751 (1902-06 wreck), PPLD 75671 (1949-02-18), PPLD 79208 (aerial of the Midland roundhouse, date unknown), PPLD 1045236 (former terminal, date unknown), PPLD 15377 (Ute Pass Branch, title only).
- **Manitou and Pikes Peak Railway (cog).** Six same-title PPLD nodes (1044228, 1044238, 1044239, 1044241, 1044243, 1044245), plus 1044230 (snow removal), 1044215 (diesel railcar), 1045453 (old cog engine), 1045268 (cog engine in Memorial Park). All title-only. Flickr 1981 depot photo (All Rights Reserved). The Flickr page gives the depot as built in 1890 by the Gillis Brothers and enlarged twice.
- **Stratton Park and the streetcar system.** PPLD 1045156 (Stratton Park Trolley Station, title only), PPLD 1035017 (a motorman's 25-year service item, possibly a clipping), PPLD 1044337 and 1045747 (Pikes Peak Avenue and Tejon Street street scenes, possible cars, unverified).
- **Santa Fe depot.** PPLD 116341 and 117325 (Santa Fe Station; possible duplicates), 891916 (construction news item), 847096 (grounds clipping). Santa Fe depot photos from the period are still missing.
- **Pikes Peak Historical Street Railway (Pikes Peak Trolley Museum).** Equipment list at coloradospringstrolleys.com/collection: Birney 135 (operating), LaClede 59 (original Colorado Springs car, restoration under way), Brill 48 (built 1901, stored), PCC 2129, Denver Tramway MOW 724, and cog car 17 "Aspen" (retired 1965). The site shows all rights reserved and no photo archive.

## Conflicts and open questions
- The Colorado College page places a car at Tejon Street and Pikes Peak Avenue as c.1891, while the item is attributed to W. H. Jackson. The date and the attribution need the original print to confirm.
- PPLD 1044291 and the Pioneers Museum 41-214 may be one depot photo held twice. Compare them before counting both.
- Titles from search do not show which PPLD items are clippings. Several look like newspaper headlines (1035017, 847096, 891916). Check the format first.
- PPLD 1046224 ("Aftermath of Locomotive Explosion") has no place or railroad in its title, so it may be outside Colorado Springs.
- Not verified: the rights and date of every title-only PPLD item. The PPLD Image Use page was not re-read in this pass; the manifest already lists it.

Next steps for the browser pass (Claude in Chrome or the built-in browser): open each of the 24 title-only PPLD nodes in asset_candidates and record the date, creator, rights label and download option. Run the PPLD search (nodes/search with the keywords streetcar, depot, Santa Fe, Midland, cog) in the browser, because the fetch tool returned client errors on the search pages. Ask the Pioneers Museum for its digital files of 41-214 and any car-barn images. Ask the Pikes Peak Trolley Museum for its photo files, since its website has no archive.

## Reconstruction notes
- Depot coverage: one c.1890 Colorado Springs D&RG depot view (Pioneers Museum), plus Santa Fe and D&RG depot items that still need dates. The Santa Fe 1917 depot has no period photo in this pass.
- Streetcar coverage: the car at Tejon Street (c.1891) and the Birney at Pikes Peak Avenue (undated) are the only street-level cars found in this pass. Stratton Park and the car barns remain unphotographed here.
- Cog railway: several Manitou and Pikes Peak items, all unverified, plus a dated 1981 depot view. Verified equipment: cog car 17 (retired 1965) and the diesel railcar (date unknown).
- Decades: 1900-1910 and 1920-1950 are thin. Nothing dated 1910-1940 was verified for a rail subject in Colorado Springs.
