# Open items for the owner, and Claude's research queue

Pruned and regrouped 2026-12-13 (GOAL-4 E1): done items removed, duplicates merged. Three groups: **Owner decisions** (a ruling unblocks it), **Owner errands** (needs your sign-in, a visit, a request or a purchase), **Research queue (Claude)** (public sources Claude can still try). Each item says what would unblock it. Background: LEGWORK.md (full legwork list), GAPS.md (gap context), docs/STATUS.md (what was tried).

## Owner decisions

1. **Old Cañon segments' end date.** Should canon-old-1 and canon-old-2 (now ending 1902-03) end when the new Cañon line opened? No source gives their closing.
2. **Sanborn sheet 77 (D&RG and Rock Island passenger depot).** The railroad-control-point ruling (2026-12-13) was tried on sheets 37, 77 and 78; none ships (37: 2 good points, a test fit 14-47 m off; 77: 3 points, all on Huerfano/Colorado Ave, so on one line, a test fit 6-14 m off; 78: 0 usable points). A 3-point fit puts the 1887 depot 16-25 m off; a 4-point fit (adding Sierra Madre at Pikes Peak) is worse, which suggests Sierra Madre has been realigned. **Your call:** accept a fit on one line of points at about 10-20 m (sheet 61 was placed this way from 3 points), or wait for a source under "D&RG depot" in the errands. `warp.py` carries the sheet marked `hold`; work files in `media/local/work/w1/`.
3. **Stratton Home line** (candidate segment, two independent sources): a branch from the Broadmoor line to the Myron Stratton Home (Electric Railway Journal 52:2, 1918-07-13, planned extension; Cafky & Haney 1983 p.43 and their 1932 map, shuttle working c.1927). Streets are not named in either; needs the route read off the 1932 map or a topo before a segment can be drawn. Decide whether to add it on that basis.
4. **1925 route 2's Broadmoor branch.** Route 2 has two southern termini, and the one-path route rule runs only the longer (North Tejon to Stratton Park). The Broadmoor branch (broadmoor-cutoff, seventh-1, lake-1) would need its own route row (e.g. rt:1925-2b) in atlas/entities/routes.csv. Route 3 is carried on Colorado Ave and Cascade Ave between Spruce St and Pikes Peak Ave (assumed), because the W Pikes Peak Ave track the ERJ map shows there has no segment.
5. **1910 employee timetable images.** `media/public/` holds 7 images (intercity-timetables-deep-a0004 to a0010) from a 1910 employee timetable (catalog timetables-deep-0002). If employee-only distribution was not "publication", the work is protected until 2030. They are in git but not in the published atlas. Keep, or move to media/local? The 1889-1901 employee timetables are safe under the 120-year rule either way.
6. **PPLD scans of public-domain works.** 25 PPLD-held records published before 1931 (city directories, Gazette index entries) were left unknown because the project treats PPLD scans as reference only. The works themselves are public domain by publication date; decide whether PPLD's terms still apply to their scans.
7. **23 assets with a pd_basis kept local** (keep_local: Street/Electric Railway Journal issues, D&RG 1901 timetable, the 1898 W. H. Jackson print, the state year books 1921-30). Promote with scripts/promote_assets.py if wanted; the Jackson print's museum page carries a site-content statement worth reading first.
8. **Rights calls on photos.** Before more photos can be pinned on the map: the DPL and PPLD route photos marked CNE. Choose 10 to request or clear; docs/VIEWPOINTS.md lists what is usable now.
9. **Before publishing the repo:** skim the rights review queue (`catalog/rights-review.csv`: records whose usage tier looks inconsistent with their date or rights statement) before publishing anything derived from them. Repo size is about 830 MB of history, mostly Sanborn and report derivatives, under GitHub's limits; for a lighter repo, the full-sheet Sanborn derivatives could move to Git LFS or a release asset.

## Owner errands (sign-in, visits, purchases)

### Online, needs your sign-in or hand searching (5-15 min each)
1. **USGS EarthExplorer** (free login). Search El Paso County for "Aerial Photo Single Frames" from 1936–1975 and export the result list as CSV into `research/harvest/`. This gives frame IDs for aerial views of the rail corridors before and after abandonment. Claude can then fetch and georeference them.
2. **Colorado Historic Newspapers** (coloradohistoricnewspapers.org). The site blocks automated access, so these searches have to be done by hand. Save the hit lists (URL plus date) to `research/harvest/chnc-<term>.txt`:
   - "Interurban" + "Colorado Springs", 1902–1932
   - "street car" + "Colorado Springs", 1887–1932
   - "Stratton Park"
   - "last car" or "last trolley", 1932
   - "Manitou Incline", 1907–1925
   - "Short Line" + "excursion", 1901–1920
   - "Midland" + "last train", 1949
   - "Santa Fe" + "depot" + "Colorado Springs", 1916–1918 (the 1917 depot)
   - Also Gazette ads headed "Time card" or "Time table" for any year

   Claude can then read and extract from the pages you've found. (Three searches on 2026-12-13 found no Colorado Springs paper for 1890-97 and no item on the 1917-25 C.S.&I. closings; see "Source coverage" below.)
3. **PPLD item pages** (optional): 27 PPLD photo candidates are title-only (assets/candidates/104). Opening a few confirms their dates and rights.
4. **GenealogyBank** (Gazette 1883-1922, paid), or the Gazette microfilm at PPLD or Colorado College, for the Gazette items listed under "Visits" below where NewspaperArchive has a gap.
5. **Field mode on your phone:** check that the artifact viewer allows location access and that real GPS works (tested with simulated GPS only).

### Requests by email (replies take weeks)

#### A. National Archives: ICC valuation maps (RG 134)
To: archives2reference@nara.gov
> Subject: Reproduction request: ICC Bureau of Valuation maps, Colorado railroads (RG 134)
>
> I am researching the history of passenger rail in Colorado Springs, Colorado. I would like to know which digitized or reproducible right-of-way and track maps (about 1915–1920) exist in Record Group 134 for these carriers: Colorado Midland Ry; Colorado Springs & Cripple Creek District Ry; Denver & Rio Grande RR; Manitou & Pikes Peak Ry; Midland Terminal Ry; and, if covered, AT&SF and CRI&P trackage at Colorado Springs. The catalog identifiers I have found are listed in the attached file (research/93-railroad-track-maps.md). Please let me know the cost and lead time for scans of the station-map and right-of-way sheets for Colorado Springs, Colorado City (now Old Colorado City) and Manitou. Thank you.

(An ICC valuation map would also unblock the Midland stations and the Short Line west of -105.0; see the research queue.)

#### B. CU Boulder Map Library: full-size scan of the 1895 Davis & Hennigar map
To: CU Boulder Libraries map library contact (via colorado.edu/libraries "Ask a librarian")
> Subject: Scan request: Davis & Hennigar, Map of Colorado Springs, Colorado City and vicinity (1895)
>
> Your catalogue shows this 1895 map with street car lines. The online image is a small thumbnail. Could you provide a high-resolution scan (600 dpi TIFF or similar) for non-commercial historical research, and tell me the reproduction terms? Thank you.

(The committed copy is georeferenced but stops at about Institute St (east) and Ivywild (south); a sharper scan might show the 1890 circle route's track near the Rio Grande depot, GOAL-2 C2. The "Large" export is behind the viewer's reCAPTCHA.)

#### C. Colorado Springs Pioneers Museum (Starsmore Center): streetcar map, rosters, oral histories
> Subject: Research request: Colorado Springs & Interurban Railway materials
>
> I am compiling a documented history of passenger rail in Colorado Springs from 1871 to 1971. I would like to know whether your collections include:
> (1) a Colorado Springs & Interurban system or route map, especially about 1919;
> (2) company annual reports, car rosters or employee records;
> (3) oral history interviews with streetcar, cog railway or Incline riders or employees;
> (4) photographs of the Tejon Street car barns and the 1932 conversion to buses.
>
> Please also tell me about access and reproduction terms. Thank you.

#### D. PPLD Special Collections: book and maps
Ask about the 1917 and 1922 Sanborn editions and any 1930s–1940s aerial photographs, and whether Cafky & Haney, *Pikes Peak Trolleys*, can be read there for the pages still missing (below).

### Visits (PPLD Penrose Library, Pioneers Museum, Colorado College, State Archives)
- **Cafky & Haney, the rest of the book** (45 pages photographed 2026-12-12). Still missing: pp.1–11, 13–32, 46–61 and 64–72, which include the Roswell, Stratton Park and 1901–02 rebuilding chapters, and the rest of the bibliography.
- **Gazette microfilm, key dates (Penrose Library):** 1917 depot opening; April 30, 1932 last trolley; 1966/67 last Rio Grande and Rock Island trains; April 30, 1971 last Santa Fe train.
- **Gazette or Telegraph microfilm, July–Dec 1917** (Knob Hill and Institute reroutes after the Santa Fe underpass) **and 1926–27** (end of the Wahsatch–Corona–Fontanero line; the PUC mileage fell 2.1 mi between 1926 and 1928).
- **Gazette for 1902-05-10 to 05-14 and 1902-06-01 to 06-08** (not in NewspaperArchive): first-car day of the new Cheyenne Cañon line, the Wahsatch line and the Broadmoor cut-off. Microfilm at PPLD or GenealogyBank.
- **1920s streetcar closings (GOAL-2 A1, blocked).** The model matches the PUC mileage for 1926–30 but runs about 19% high for 1921 and 1923. Eight segments (S Nevada, S El Paso, Pine Grove, Oak, Kiowa, Platte, Mesa, Las Animas east) were off every car route by June 1925, but no source dates their end before 1922. Any of these would settle it: a CS&I route map or timetable of 1918–21; Gazette or Evening Telegraph coverage of track removal 1916–24 (PPLD microfilm); PUC case files for those years (Colorado State Archives). Details: GAPS.md, "1920s network length against the PUC".
- **Red Mountain Incline closing date (GOAL-4 B3, blocked).** Company names and the 1912 construction start are read on the page (Scenic Incline Railway Company; work begun 1912-01-27). Still open: the opening day (no 1912 report found in the archive.org Gazette) and the closing (1925 rests only on Ormes 1975, reference). The archive.org Gazette lacks 1913-06/07 and everything after 1915-04, and the result of the receiver's sale of 1914-08-07 is not found. Would unblock: the Gazette or Evening Telegraph 1914-1925 on PPLD microfilm (search "Red Mountain", "Scenic Incline"), or the El Paso County district court record of case No. 9691, J. Frank Campbell v. The Scenic Incline Railway Company (Colorado State Archives).
- **1890s lines (GOAL-2 B1, B2, blocked; optional refinement).**
  - *Austin Bluffs line closing (B1).* It ran by 24 Aug 1890; the closing ("1892", CSPM) is unconfirmed. Look for Gazette or Evening Telegraph 1891–95 on PPLD microfilm (search "Austin Bluff", "Palmer Park line", "motor line"); El Paso County plat books for the Austin Bluffs additions (1889–92).
  - *Cañon line, Broadmoor lake to the cañon mouth, 1890–1902 (B2).* Evidenced as far as Lake Circle (1891 Broadmoor plat). Needed: an 1890s plat or map west of the Broadmoor lake (PPLD Special Collections, Penrose 3rd floor; the Pioneers Museum archives for 1890s plat or street-railway maps; El Paso County plat books, Cheyenne Cañon / Stratton Park area); a CSRT franchise or annual report.
  - *Circle route streets, 1890 (C2).* The franchise allows alternative streets; see request B.
- **A CS&I system map or route list for 1895–1905** (Pioneers Museum or PPLD). This would settle the Broadmoor and cañon routes before the 1902 cut-off and the Knob Hill routing after 1917.
- **Oral histories and manuscripts.**
  - Pioneers Museum and PPLD: oral histories from streetcar motormen and conductors, cog railway and Incline employees, and depot workers (request C covers the museum). Nothing like this was found online.
  - Penrose Special Collections: **Haney's taped CS&I employee interviews** (on file at Local History); the Chamber "Daily Doings" and "100 Winter Days" booklets, the *Snyder's Guide* of July 1907, King's *From Colorado Springs to Manitou on the Street Cars* (1911), and the Ormes *Index of the Colorado Springs Gazette 1872–1929* (from the Cafky & Haney bibliography, research/121-cafky-haney-bibliography.md).
  - Pioneers Museum: the Booth manuscripts, Dudley's "I Remember", Shideler's "Street Car Memories", and the **1920 "Street Railway Time Schedule"**.
  - Colorado College Tutt Library: *Facts* magazine (1898–1902), *Mountain Sunshine* (1899–1902), the Borrup manuscript (1962), and the Beeler report to the Stratton trustees (1925).
  - **Family stories:** if you know anyone whose family worked for the CS&I, the cog railway or the Midland Terminal, a recorded conversation is the one source no archive has.
- **PPLD films on the Internet Archive** (catalog/113): watch "Pikes Peak Cog Railway in 1920" and "Pikes Peak Cog Railway in 1936", "Take A Ride On the Midland", and "Voices of Cripple Creek". They're short; note any rail scenes with timestamps.
- **Field photos:** surviving remnants (Santa Fe and D&RG depots, the Midland roundhouse, the Incline route, cog depot, Stratton Park/Cheyenne Cañon terminal site, Colorado Ave track area).
- **Sanborn sheets 37, 77, 78 (GOAL-3 A4, blocked).** Since I-25 and the yards, only W Colorado Ave still crosses the railroad in this corridor, and TIGER does not mark bridge ends. Would unblock: the DPL/ProQuest Sanborn of about 1950, which still has the pre-freeway grid (viewing only under its terms; see "Source coverage"); or a georeferenceable street map of the area from before 1955 (city engineer's map). Or the decision on sheet 77 above.
- **D&RG depot (10 S Sierra Madre): dating the 1907 stone block, and a 3D model.** The sources found do not place the 1907 block's north end on today's building (no NRHP nomination exists; SAH Archipedia gives additions of 1901, 1911 and 1919 but no dimensions; Gazette 1910-04-16, OCR only, fits the 1911 addition). What would settle it: (1) the City of Colorado Springs historic preservation file or the History Colorado architectural inventory form (site 5EP.?) for 10 S Sierra Madre, if it gives addition lengths; (2) a dated photo of the track side from before 1911 and one from after 1919 (DPL node 1031728, H. S. Poley 1892-1901, shows only the street side, rights not evaluated); (3) a D&RG or D&RGW station plan (D&RGW engineering drawings at the Colorado Railroad Museum or History Colorado); (4) the Gazette for 1910-1911 and 1919 read on the page around the 1910-04-16 item; (5) a pre-1911 Sanborn edition (the ProQuest 1900 Colorado Springs edition, viewing only) to see whether the 1907 drawing matches the 1900 building. The 3D model also lacks wall and eaves heights, roof pitch and ridge height of the 1887 block and the pavilion, the length and position of each addition, a public-domain view of the building, and a dimensioned description or plan.
- **What would qualify more 3D models (one missing item each; GOAL-2 G, GOAL-3 D3):**
  - CS&I power house, 1902: a second exterior view (only one side is pictured, in Cafky & Haney p.73; ERJ 1909 Plate XV now gives one public-domain exterior).
  - Santa Fe depot, 1917: the E. A. Harrison drawings of 1916 (the NRHP nomination 79000597 says they are at the Pikes Peak Library District; also reported at the Pikes Peak Regional Building Department).
  - Brill convertible cars 46-50 and Laclede closed cars 51-59 (1901): truck centres and car height (a Brill or Laclede catalogue page, or an SRJ/ERJ description; the 1901-02 Street Railway Journal issue PDFs at libraryarchives.metro.net, July 6, Sept 7, Oct 12 1901 and June 7 1902, are unsearched).
  - Pikes Peak cog engines: published principal dimensions (a Baldwin specification or erecting drawing, DeGolyer Library; an Engineering Magazine article in Columbia's digital texts, ldpd_7203268_000 p.141, is unread).

### Housekeeping (deleting is off for Claude)
- Delete `media/local/work/_to_delete/` (its README.txt lists each file; all are byte-identical copies of manifested files: the 1906-07 directory PDF and the 1890 and 1892 directory PDFs formerly in media/local/work/duplicates).
- The 1890 and 1892 directory PDFs are still in ~/Downloads (copies are in media/local/manuscripts).
- gis/overrides/incline-1 and cs-1 are unused: delete when convenient.
- app/tests/*.png are now git-ignored, but four are still tracked (extrusion, last-run, model-birney-safety-car, phone-model): `git rm --cached` them if they are only test output.

## Research queue (Claude)
Questions Claude can still take further from public sources (not owner tasks; listed so they are not lost).

1. **Midland Terminal stations, Colorado City and Manitou (GOAL-4 B8, blocked).** The Santa Fe depot to Midland link is drawn (seg:mt-sfe), so the 1939 motor cars move; with the stations placed, the timetable's own mileposts (3.0, 6.1, 6.8 mi from the A.T.&S.F. station) would place them along the line. Tried: the 1907 Sanborn Colorado City sheets 92-95 and 97-106 (no Midland passenger depot; sheet 96 would not decode), the 1948 and 1951 topo sheets (no station labels); the 1904 Colorado City depot burned in 1931 (Westside Pioneer). Would unblock: the Colorado City Sanborn sets of 1890, 1892, 1897 or 1902 (LOC sanborn00975; "Midland depot and shops"; loc.gov returned 403/503 on 2026-12-13), the 1907 Manitou sheets 107-116 read for the Midland depot, or an ICC valuation station map (request A).
2. **Short Line west of -105.0 (GOAL-4 C3, blocked).** No USGS sheet of 1901-1920 covers -105.055 to -105.0 (TNM has Pikes Peak 1:125,000 1894/1901 and 1:62,500 1901, all before the line, then Big Bull Mountain 1:24,000 1951, where the Gold Camp Road and the Old Stage Road both reach Clyde). The 1913 Pike National Forest map (archive.org CAT31437390) draws the "C.S.&C.C.D. Ry." through Clyde but is too small to trace. Would unblock: a GLO survey plat of T15S R68W/R69W of 1901-1920 (glorecords.blm.gov, not reachable from the worker), an ICC valuation map of the Cripple Creek Short Line (request A), or a 1910s large-scale map of the Clyde-Cathedral Park area.
3. **Places still without coordinates.**
   - Ivywild junction (place:ivywild-junction): the Gazette 1902-03-16 names "First St, Ivywild"; no First St exists in Ivywild on the modern grid (TIGER "1st St" is elsewhere), the 1906-07 directory street guide OCR gives no Ivywild First St, and the cut-off segments near it are straight-line overrides. Needs a plat or Sanborn sheet of Ivywild naming First St.
   - Adams Crossing wye (place:adams-crossing): the 1906-07 directory street guide says "ADAMS CROSSING (Manitou) at east end of Manitou ave"; that end is not fixed for 1906 and the wye position is not stated (Cafky & Haney p.42 says only "near"). Needs a map showing the wye or a Manitou Sanborn sheet east of sheet 112.
   - Austin Bluffs terminus (place:austin-bluffs): "park in the Austin Bluffs addition" (Gazette 1890-11-01); no plat of the addition is in the repo.
4. **Unresolved events (13; atlas/links/event-scope.csv).** Besides the Stratton Home line (decision 3), not candidates (one source, or no street named): Boulevard Park (Ivywild) line x2 (no street; the Wikipedia entry may derive from the other source), North Cañon line to Dixon Park (Wikipedia only), Garden of the Gods / Balanced Rock line x2 (Wikipedia 1916; Gazette 1901 is a refused county-road permit), Balanced Rock station (named on the Manitou line, Gazette 1909-10-10, no position), Palmer Park extension (request only, Gazette 1910-01-13), Prospect / Cache la Poudre extension x2 (the same real-estate ad on two days, so one source; no segment within 120 m of that corner), La Vergne car line (one ad), Day's addition line (one ad). A second independent source naming the streets would make any of them a candidate.
5. **The 1893 topo and the D&RG main line.** On the 1893 sheet the main line north of downtown lies visibly west of the railroad drawn on the sheet; the 1909 sheet agrees within 32 m (median), so the 1893 sheet's georeferencing is the likelier cause. Check it against control points in gis/topo.
6. **Sanborn sheets 112 and 107.** Sheet 112 (Manitou) needs a larger crop reading of the plaza round the fountain; sheet 107 (Ruxton Ave) is all insets.
7. **Street network over time.** The map's modern streets appear from the year their subdivision plat was recorded (`gis/date_streets.py`); a plat is a street on paper, replats replace older plats, and highways and unplatted roads have no date (drawn dashed). About 11% of plat-dated pieces appear on maps older than their plat (GOAL-3 B3 sample; the sampled pieces are corrected). Better: mark streets present or absent from period maps (the 1893, 1909, 1942 and 1951 USGS topos, the 1895 Davis & Hennigar map, the 1900 Kohler map, the Sanborn sheets): read every dated piece outside the 1871 town site against the 1893 and 1909 topos (the contact-sheet tool in `gis/street-check/` does the drawing; about 3,600 pieces). A larger-scale period map (the 1:62,500 topos, or a georeferenced Sanborn set) would make the in-town reading reliable.
8. **USGS 1948 1:24,000 Colorado Springs sheet as a base layer.** Already used for tracing (mt-sfe, atsf-2, drg-kelker, drg-manitou); a candidate base layer and street-dating edition, not yet added to the map.
9. **Colorado & Southern south of Colorado Springs in 1939 (third visual review A7).** rt:1939-cs ("Colorado & Southern Pueblo–Denver trains") runs only on seg:atsf-1, north of town; the Official Guide calls the trains Pueblo–Denver, but no source in the repo says which track the C&S used south of Colorado Springs in 1939 (its own line, the Santa Fe under a joint arrangement, or the D&RGW). No geometry was added. Would unblock: the 1939 Official Guide C&S table's footnotes or station list south of Colorado Springs, a C&S or Santa Fe employee timetable of the 1930s, or an ICC valuation map of the joint Colorado Springs-Pueblo line.
10. **3D models not built (GOAL-4 F3, 2026-12-14).** A model is built when there is a footprint or length, at least one height or section, and one view (models/candidates.csv has the full scoring). What each candidate still lacks:
   - D&RG depot (place:drg-depot): footprint and wall heights are now on Sanborn 1907 sheet 77 (stone waiting rooms 1 1/2 storeys, 16 ft walls; stone baggage and express 1 storey, 13 ft; frame open sheds; split over match line A-B). Lacks any view showing the roof form, ideally the track side, with clear rights. Owner errand: decide whether DPL 1031728 (H. S. Poley, "Copyright Not Evaluated") may be read for shape, or find a public-domain view (LOC, Colorado Outings 1898, a railroad promotional booklet).
   - Santa Fe depot, pre-1917 (place:atsf-depot-old): lacks the Sanborn sheet that shows it (1900 or 1907 set), any dimension and two views.
   - Santa Fe depot, 1917 (place:atsf-depot-1917): lacks a plan or footprint with dimensions; the E. A. Harrison drawings of 1916 (Pikes Peak Regional Building Dept. / PPLD, per NRHP 79000597) are the only dimensioned source. Owner errand: ask for copies; a public-domain photograph is also needed (the NRHP photos are not in the repo).
   - Cog locomotives (cog-engines) and cars (cog-cars): weights, pinions and seats are known (Engineering News 1889-12-07); length, width, height and wheelbase are not. Would unblock: Baldwin erecting drawings (DeGolyer Library, not digitised), a Baldwin "Record of Recent Construction" covering 1890-91, or a Railroad Gazette 1890-91 description with a dimensioned elevation.
   - Incline cars (incline-cars): no dimensions and no identified view. Owner errand: Manitou Springs Heritage Center or PPLD local history for the 1907 Mt. Manitou Incline cars.
   - CS&I car classes other than the Birney (veh:csi-*): each has a roster length and at most one reference-only side view; width, height and truck centres are missing. Would unblock: an SRJ/ERJ description of the 1901-02 Brill convertibles (46-50, 70-84) and Laclede closed cars (51-59), or Brill/Laclede builder's photographs with dimensions (Brill 27-F truck data).

## Source coverage (for planning the errands)
- **NewspaperArchive via PPLD** (searched 2026-12-13, about 13 page views): the daily Colorado Springs Gazette is dense about 1902-1915, absent 1916-1926 (no hits for "street car") and sparse in the 1890s; the Weekly Gazette covers 1879-1906. So this database cannot settle the Austin Bluffs closing (1892) or the 1918-21 closings (A1).
- **Colorado Historic Newspapers Collection** (3 searches, 2026-12-13): no Colorado Springs paper for 1890-97 ("Austin Bluff" + car finds only Denver and Boulder papers); for 1917-25 no item on the C.S.&I. closings; Colorado Springs items there come mostly from the Rocky Mountain News.
- **DPL / ProQuest Digital Sanborn Maps** (viewed only, 2026-12-13): Colorado Springs editions Nov 1883, Oct 1886, 1886-88, Aug 1890, Oct 1892, Nov 1895, Oct 1900, 1907, and 1907 corrected to Jan 1963 (2 vols; sheet 77 is in vol. 2). The 1963-corrected sheet 77 keeps the 1907 frame and depot drawing, so it gives no new control points. The terms forbid downloading, clipping, printing or retaining the maps (copyright EDR): reading facts only, not georeferencing. The 1890-1900 editions are a possible source for 1890s buildings (car barns, depots); not searched.
