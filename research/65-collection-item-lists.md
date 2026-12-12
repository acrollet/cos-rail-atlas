# Collection item lists: DPL and PPLD Recollect harvest list

## Overview

This pass produced item-level catalog records for harvesting from the two Recollect-based collections, Denver Public Library (digital.denverlibrary.org) and Pikes Peak Library District (digitalcollections.ppld.org). It is the catalog step only. No asset candidates were written, because download links are to be resolved later in a browser.

Search-page URLs (/nodes/search/?q=...) returned a client error to the fetch tool, so the search results were harvested with site-restricted web searches that return /nodes/view/<id> links, and each item page was then opened for its title, date, call number, creator and rights text. The PPLD /nodes/browse page loaded and gives collection-level counts. About 115 item pages were opened. 95 were kept as relevant to Colorado Springs, Manitou Springs, Colorado City, Stratton Park, the Broadmoor area, the cog railway, the Short Line, the Colorado Midland and Ute Pass, and the Midland Terminal's Colorado Springs and Manitou stops. About 20 were discarded as off-area (Denver streetcars and depots, Telluride, Creede, Glenwood Springs, Pueblo, Salida, Montrose and others).

The file is /home/claude/cos-rail/catalog/65-collection-item-lists.jsonl, with 95 records, all unique by ID and URL. The strongest finds are the dated streetcar views on Pikes Peak Avenue and the Manitou trolley, the 1891 to 1892 summit and cog views, and the 1911 and 1919 Short Line locomotive photos. Rights are the main constraint. Nearly every DPL record shows only the rightsstatements.org CNE URI, with no label text on the page. Under the term rule, McClure (d. 1957) items are in copyright until 2028, and Perry (d. 1970) items until 2040. Jackson, Hook and Beam items are past term on the author-death dates shown on the pages, but the holder still asks for permission, so they are tiered include-with-permission.

Coverage gaps remain: Ivywild, Roswell, Knob Hill and Garden of the Gods have no streetcar view. The Manitou Incline has no period photo. There is no Rock Island depot view for Colorado Springs. The "Pikes Peak Region Oral Histories" collection was not located, and the oral-history items found belong to the Urban Renewal Oral History Project.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1881-1883 | D&RG Manitou depot with passenger coach and freight car | https://digital.denverlibrary.org/nodes/view/1122893 | high (item page date) |
| 1882-1900 | Manitou & Pikes Peak station at Iron Springs; cog train at depot | https://digital.denverlibrary.org/nodes/view/1097534 | medium (date range) |
| 1883-1898 | Trolley car signed for the Colorado Springs and Manitou Springs railway on Pikes Peak Avenue | https://digital.denverlibrary.org/nodes/view/1046309 | high (item page) |
| 1887-1888 | Colorado Midland construction crew near Garden of the Gods | https://digital.denverlibrary.org/nodes/view/1109385 | medium (item page) |
| 1891-06-30 | First train to the Pikes Peak summit | https://digital.denverlibrary.org/nodes/view/1047316 | high (item page date) |
| 1892-06-23 | Cog locomotive and car at the summit | https://digital.denverlibrary.org/nodes/view/1132893 | high (item page date) |
| 1892 | Pikes Peak Avenue, streetcar in the street, Antlers Hotel | https://digital.denverlibrary.org/nodes/view/1026864 | medium (cataloger title) |
| 1895-1900 | Trolley on Manitou Avenue at Cliff House and Soda Spring | https://digital.denverlibrary.org/nodes/view/1015893 | medium (date range) |
| c.1900 | Bird's-eye postcard: streetcar on Pikes Peak Avenue, Santa Fe trestle and depot | https://digitalcollections.ppld.org/nodes/view/1042679 | medium (date on item page) |
| 1902-08-17 | Colorado Springs Gazette item on the street railway ("Now called Interurban") | https://digitalcollections.ppld.org/nodes/view/99376 | high (article date) |
| 1906 | Interurban workers install a switch at Pikes Peak Avenue and Tejon, streetcar in frame | https://digital.denverlibrary.org/nodes/view/1026976 | high (item page date) |
| 1902-1910 | Stratton Park terminal views (car 71 reported in research/32, not re-read here) | https://digital.denverlibrary.org/nodes/view/1122803 | medium |
| 1910-1920 | Streetcar tracks in Colorado City at 26th and West Colorado, streetcar approaching | https://digital.denverlibrary.org/nodes/view/1026754 | medium (date range) |
| 1911-08 | Colorado Springs & Cripple Creek locomotives 4 and 8, envelope note | https://digital.denverlibrary.org/nodes/view/1132158 | high (envelope note) |
| 1919-06-22 | Short Line locomotive 5 photographed in Colorado Springs | https://digital.denverlibrary.org/nodes/view/1086990 | high (item page date) |
| 1946-09-20 | Midland Terminal locomotive 52 near a Colorado Springs smelter | https://digital.denverlibrary.org/nodes/view/1126670 | high (item page date) |
| 1948-1950 | Midland Terminal depot, Manitou, looking east (built 1887) | https://digital.denverlibrary.org/nodes/view/1123003 | medium (date range; closure conflict) |
| 1949-02-06 | Last Midland Terminal passenger train leaving Cripple Creek (two records agree) | https://digital.denverlibrary.org/nodes/view/1016948 | high (two records, same date) |

## Entities

- **Colorado Springs & Interurban / Colorado Springs and Manitou Springs Railway (streetcar).** Pikes Peak Avenue track and aerial cable, 1890-1898 (1026972, 1118436, 1118438). Car signed for the Manitou line, 1883-1898 (1046309). Trolley stop at Soda Spring, 1890-1910 (1123367). Switch at Tejon, 1906 (1026976). Colorado City tracks, 1910-1920 (1026754). Stratton Park terminal (1122803, 1123724).
- **Manitou & Pikes Peak Railway (cog).** Ruxton Park roadbed c.1889 (1046847, 1046840, 1046865), Manitou depot and train 1882-1900 (1097534, 1132892, 1047333), summit train 1891 (1047316, 1036498, 1046895), first-day opening 1891 (1109012), 1910-1920 numbered cars 2, 4 and 5 (1132162, 1132163, 1132164). Summit 1892 (1132893). Timberline (1047299).
- **Colorado Springs & Cripple Creek District Railway (Short Line).** Tunnels 4, 8 and 9 (1052597, 1123428, 1123461), St. Peters Dome (1123453), Silver Cascade trestle (1031134), Point Sublime (1030080), Summit (1052379, 1115607, 1132159), North Cheyenne Canyon with Bruin Inn (1132158), locomotive 5 in 1919 (1086990), and a relief map of the route (1030051).
- **Colorado Midland.** Iron Springs trestle and station (1117372, 1047002), Manitou depot (1047433, 1051140, 1051144), Ute Pass double-header (1132152), Garden of the Gods construction (1109385).
- **Midland Terminal.** Victor yard and station (1124007, 1124008), Manitou depot (1123003), Cripple Creek station signs (1016949), last passenger train 1949 (1016948, 1122278), Colorado Springs locomotive 1946 (1126670).
- **Depots in Colorado Springs and Manitou.** D&RG and Rock Island depots, Antlers yard, 1892-1901 (1031728). Santa Fe trains by the depot (1046291). Depot-front souvenir stand (1123677).

## Conflicts and open questions

1. **Midland Terminal Manitou depot closure.** The annotation on 1123003 reads "Closed, Sept 1948", while the 1949 passenger end date comes from the Cripple Creek records (1016948, 1122278). These may be different events (depot closure and line-end service), but the sources do not say so. Still open.
2. **Penciled "C. S. & C. C. R. R." grade note.** On the Ruxton Park roadbed prints (1046847), the note still conflicts with the cog railway name. Still open.
3. **Pikes Avenue streetcars, 1890s.** Four views (1026864, 1026972, 1118436, 1118438) show track and cable; only 1046309 (1883-1898) and the 1906 switch (1026976) show a car. The 1890s car count is therefore one confirmed view.
4. **Colorado Midland composite 1126002.** The record describes the Loop and Hagerman Tunnel trestle; research/32 cited Manitou and Cascade panels from this composite. Verify on the page before use.
5. **Stratton Park car 71 (1122803).** The car presence was reported in research/32 and was not re-read in this pass.
6. **Manitou Incline (1051109).** The sign reads "Red Mt. Inc", which suggests the incline; the record does not confirm it.
7. **Rights for Poley, High, Richardson, Peyton, Perry and others.** The creators' death years are not on the pages, so the term rule cannot be applied and tiers are unknown or reference-only. Some DPL records also show only the CNE URI with no label text. For each item, the CNE label that the page displays must be checked on the page before any reuse decision.
8. **PPLD oral histories.** Items 967264 and 967266 are in the Urban Renewal Oral History Project. Their rights URL is truncated on the page, and the transcript text was not shown, so the streetcar mentions cannot be confirmed.
9. **PPLD Colorado Midland collection.** The browse page lists a collection titled as photographs of the Colorado Midland Railway by Louis C. McClure (1897-1918) with an item count shown as 1, which may be truncated. Not followed up.

## Reconstruction notes

### Coverage matrix (this pass)

| Segment | Decade | Items | Gaps |
|---|---|---|---|
| Pikes Avenue streetcar | 1880s-1890s | 5 (1046309 shows a car; the rest show track only) | One confirmed car view |
| Pikes Avenue streetcar | 1900s | 2 (1026976 car; 1042679 postcard car) | None |
| Pikes Avenue streetcar | 1910s+ | 0 with a car (1032748, 1920s, mentions tracks only) | No dated downtown car view after 1906 |
| Manitou trolley and Soda Spring | 1890s-1900s | 2 (1015893, 1123367) | No view of the Manitou line route beyond Manitou |
| Colorado City | 1910s | 1 (1026754) | Only one Colorado City view with track |
| Stratton Park | 1900s | 6 (1122803, 1123724, 1123354, 1122809, 1031441, 1031455) | Only one terminal view |
| Broadmoor, Roswell, Knob Hill, Ivywild | 1890s | 6 Broadmoor (incl. 1123576 and 1052367 with rail); none for the others | Roswell, Knob Hill and Ivywild not found |
| Cog railway | 1880s-1910s | over 20 | Minnehaha not covered; no view after 1920 |
| Manitou Incline | any | 0 period views (1051109 sign only) | Only the 1980 Gazette photos from earlier research |
| Colorado Midland / Ute Pass | 1880s-1910s | about 8 | No Colorado Springs Midland depot after 1900 |
| Short Line | 1900s-1920 | 16 | No 1920s excursion view |
| Midland Terminal | 1890s-1940s | 7 | Closure date conflict above |
| Depots, Colorado Springs | 1880s-1920 | 4 | No Rock Island depot; no Santa Fe depot view after 1901 in these sites |

### Harvest notes

- Item pages are the same HTML pattern for both sites. Download links must be resolved in a browser. None were written as assets.
- DPL records show the rights as a bare URI (http://rightsstatements.org/vocab/CNE/1.0/). Where the page shows no label, the rights field records the URI as displayed, not the label text.
- Duplicates of earlier research items: 1122893 (X-1532), 1123003 (X-1507), 1117372 (Z-5407), 1123453 (MCC-743), 1046309 (WHJ-782), 1026976 (X-14812), 1047316 (P-1924). Confirm when assets are pulled.
- Record counts: 95 records in the JSONL. Notes and conflicts are above.
