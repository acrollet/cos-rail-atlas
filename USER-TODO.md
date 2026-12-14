# Things only the owner can do

These are listed in rough order of payoff. None is urgent. Each says what it unlocks and comes with a draft message where one helps. The full legwork list is in LEGWORK.md, and the gap context is in GAPS.md.

## Quick, online (5–15 min each)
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

   Claude can then read and extract from the pages you've found.
3. **PPLD item pages**: 27 PPLD photo candidates are title-only (assets/candidates/104). Opening a few confirms their dates and rights. Optional.

## Requests by email (start now; replies take weeks)

### A. National Archives: ICC valuation maps (RG 134)
To: archives2reference@nara.gov
> Subject: Reproduction request: ICC Bureau of Valuation maps, Colorado railroads (RG 134)
>
> I am researching the history of passenger rail in Colorado Springs, Colorado. I would like to know which digitized or reproducible right-of-way and track maps (about 1915–1920) exist in Record Group 134 for these carriers: Colorado Midland Ry; Colorado Springs & Cripple Creek District Ry; Denver & Rio Grande RR; Manitou & Pikes Peak Ry; Midland Terminal Ry; and, if covered, AT&SF and CRI&P trackage at Colorado Springs. The catalog identifiers I have found are listed in the attached file (research/93-railroad-track-maps.md). Please let me know the cost and lead time for scans of the station-map and right-of-way sheets for Colorado Springs, Colorado City (now Old Colorado City) and Manitou. Thank you.

### B. CU Boulder Map Library: full-size scan of the 1895 Davis & Hennigar map
To: CU Boulder Libraries map library contact (via colorado.edu/libraries "Ask a librarian")
> Subject: Scan request: Davis & Hennigar, Map of Colorado Springs, Colorado City and vicinity (1895)
>
> Your catalogue shows this 1895 map with street car lines. The online image is a small thumbnail. Could you provide a high-resolution scan (600 dpi TIFF or similar) for non-commercial historical research, and tell me the reproduction terms? Thank you.

### C. Colorado Springs Pioneers Museum (Starsmore Center): streetcar map, rosters, oral histories
> Subject: Research request: Colorado Springs & Interurban Railway materials
>
> I am compiling a documented history of passenger rail in Colorado Springs from 1871 to 1971. I would like to know whether your collections include:
> (1) a Colorado Springs & Interurban system or route map, especially about 1919;
> (2) company annual reports, car rosters or employee records;
> (3) oral history interviews with streetcar, cog railway or Incline riders or employees;
> (4) photographs of the Tejon Street car barns and the 1932 conversion to buses.
>
> Please also tell me about access and reproduction terms. Thank you.

### D. PPLD Special Collections: book and maps
Ask whether Cafky & Haney, *Pikes Peak Trolleys*, is available for reading at the library, and whether there are route maps or plates inside it. Also ask about the 1917 and 1922 Sanborn editions and any 1930s–1940s aerial photographs.

## In person (whenever convenient)
- ~~**PPLD or the Pioneers Museum:** read Cafky & Haney and photograph its route maps and roster pages.~~ **Done 2026-12-12** (45 photos). Still missing: pp.1–11, 13–32, 46–61 and 64–72, which include the Roswell, Stratton Park and 1901–02 rebuilding chapters, and the rest of the bibliography.
- **Penrose Library (Colorado Springs):** Gazette microfilm for the four key dates (1917 depot opening; April 30, 1932 last trolley; 1966/67 last Rio Grande and Rock Island trains; April 30, 1971 last Santa Fe train).
- **Field photos:** surviving remnants (Santa Fe and D&RG depots, the Midland roundhouse, the Incline route, cog depot, Stratton Park/Cheyenne Cañon terminal site, Colorado Ave track area).

## Interviews and stories (added 2026-12-12)
- **Pioneers Museum and PPLD:** ask specifically for oral histories from streetcar motormen and conductors, cog railway and Incline employees, and depot workers (request C above covers the museum). Nothing like this was found online.
- **PPLD films on the Internet Archive** (catalog/113): watch "Pikes Peak Cog Railway in 1920" and "Pikes Peak Cog Railway in 1936", "Take A Ride On the Midland", and "Voices of Cripple Creek". They're short; note any rail scenes with timestamps.
- **Family stories:** if you know anyone whose family worked for the CS&I, the cog railway or the Midland Terminal, a recorded conversation is the one source no archive has.

## Before publishing the repo
- [x] **Choose licences** (done 2026-12-13): code MIT, data CC0, writing and images CC BY 4.0. See `LICENSE`.
- **Rights review queue:** `catalog/rights-review.csv` lists records whose usage tier looks inconsistent with their date or rights statement. Skim it before publishing anything derived from them.
- **Repo size:** about 830 MB of history, mostly Sanborn and report derivatives. That's under GitHub's limits. If you'd rather have a lighter repo, the full-sheet Sanborn derivatives could move to Git LFS or a release asset.

## From the Cafky & Haney bibliography (see research/121-cafky-haney-bibliography.md)
- **Penrose Special Collections:** ask for **Haney's taped CS&I employee interviews** (on file at Local History). Also ask for the Chamber "Daily Doings" and "100 Winter Days" booklets, the *Snyder's Guide* of July 1907, King's *From Colorado Springs to Manitou on the Street Cars* (1911), and the Ormes *Index of the Colorado Springs Gazette 1872–1929*.
- **Pioneers Museum:** the Booth manuscripts, Dudley's "I Remember", Shideler's "Street Car Memories", and the **1920 "Street Railway Time Schedule"**.
- **Colorado College Tutt Library:** *Facts* magazine (1898–1902), *Mountain Sunshine* (1899–1902), the Borrup manuscript (1962), and the Beeler report to the Stratton trustees (1925).

## From the 2026-12-12 goal run
- Rights calls needed before more photos can be pinned on the map: the DPL and PPLD route photos marked CNE. Choose 10 to request or clear; docs/VIEWPOINTS.md lists what is usable now.
- At the Pioneers Museum or PPLD: any CS&I system map or route list for 1895–1905. This would settle the Broadmoor and cañon routes before the 1902 cut-off and the Knob Hill routing after 1917.
- At PPLD: Gazette or Telegraph microfilm for July–Dec 1917 (Knob Hill and Institute reroutes after the Santa Fe underpass) and 1926–27 (end of the Wahsatch–Corona–Fontanero line; the PUC mileage fell 2.1 mi between 1926 and 1928).

- ~~1895 Davis & Hennigar map~~ done 2026-12-12 (committed, georeferenced). It does not reach far enough: it stops at about Institute St (east) and Ivywild (south).
- **Optional refinement (no longer blocks the goal):** the 1890s Cañon line beyond the Broadmoor lake, and the Austin Bluffs line and its closing date, are still inferred or traced after reference maps. A source for either would raise their confidence. Where to look: PPLD Special Collections (Penrose, 3rd floor) and the Pioneers Museum archives for 1890s plat or street-railway maps; El Paso County plat books for the Austin Bluffs additions (1889–92); a CSRT franchise or annual report. The 1891 Broadmoor plat (PPLD Digital Collections) already covers Broadmoor itself.

### GOAL-2 A1 (blocked): 1920s streetcar closings
The model matches the PUC mileage for 1926–30 but runs about 19% high for 1921 and 1923. Eight segments (S Nevada, S El Paso, Pine Grove, Oak, Kiowa, Platte, Mesa, Las Animas east) were off every car route by June 1925, but no source dates their end before 1922. Any of these would settle it: a CS&I route map or timetable of 1918–21; Gazette or Evening Telegraph coverage of track removal 1916–24 (PPLD microfilm); PUC case files for those years (Colorado State Archives). Details: GAPS.md, "1920s network length against the PUC".

### GOAL-2 B1, B2, C2 (blocked): 1890s lines
- **Austin Bluffs line closing (B1).** It ran by 24 Aug 1890; the closing ("1892", CSPM) is unconfirmed. Look for Gazette or Evening Telegraph 1891–95 on PPLD microfilm (search "Austin Bluff", "Palmer Park line", "motor line").
- **Cañon line, Broadmoor lake to the cañon mouth, 1890–1902 (B2).** Now evidenced as far as Lake Circle (1891 Broadmoor plat). Needed: an 1890s plat or map west of the Broadmoor lake (PPLD Special Collections; El Paso County plat books, Cheyenne Cañon / Stratton Park area).
- **Circle route streets, 1890 (C2).** The franchise allows alternative streets. A sharper scan of the 1895 Davis & Hennigar map (CU Boulder "Large" export, behind the viewer's reCAPTCHA) might show the track near the Rio Grande depot.

### GOAL-2 G: what would qualify more 3D models (one missing item each)
- **CS&I power house, 1902 (Sierra Madre and Rio Grande):** a second exterior view (only one side is pictured, in Cafky & Haney p.73). SRJ 1903 already gives the section and wall height; Sanborn 1907 sheet 61 the footprint.
- **Denver & Rio Grande depot, 1887:** two public-domain views (a DPL or LOC photo of the track side and the street side).
- **Santa Fe depot, 1917:** the E. A. Harrison drawings of 1916 (reported at the Pikes Peak Regional Building Department).
- **Brill convertible cars 46-50 and Laclede closed cars 51-59 (1901):** truck centres and car height (a Brill or Laclede catalogue page, or an SRJ/ERJ description).
- **Pikes Peak cog engines:** published principal dimensions (a Baldwin specification or erecting drawing, DeGolyer Library).

- **GOAL-3 D3 searches (2026-12-13), none qualifies a new model.** Leads for a visit or a closer look: D&RG depot, DPL digital node 1031728 (H. S. Poley, 1892-1901, street side from the Antlers yard; rights "Copyright Not Evaluated"; a track-side view is still needed); Santa Fe depot, the NRHP nomination (79000597) says Harrison's 1916 drawings are at the Pikes Peak Library District; Brill and Laclede cars, the 1901-02 Street Railway Journal issue PDFs at libraryarchives.metro.net (July 6, Sept 7, Oct 12 1901; June 7 1902) are unsearched; cog engines, an Engineering Magazine article in Columbia's digital texts (ldpd_7203268_000, p.141) is unread.

## Street network over time (added 2026-12-13)
The map's modern streets now appear from the year their subdivision plat was recorded (City of Colorado Springs subdivision layer; `gis/date_streets.py`). A plat is a street on paper, replats replace older plats in that layer, and highways and unplatted roads have no date (drawn dashed in every year).
- **Better:** mark streets present or absent from period maps: the 1893, 1909, 1942 and 1951 USGS topos, the 1895 Davis & Hennigar map, the 1900 Kohler map and the Sanborn sheets. Slow and done by hand, but each street date would then rest on a map of the period.
- **Quick extras** *(done 2026-12-13, GOAL-3 B1 and B2: highways dated from CDOT opening years; Manitou Springs plats dated by document number)*: hide I-25, the Midland Expressway and other post-1950 highways before their opening dates; add the Manitou Springs subdivision layer (a separate city service) for Manitou streets.
- **Street dates, causes found in the GOAL-3 B3 sample:** about 11% of plat-dated pieces appear on maps older than their plat (country and estate roads later platted; replats of the original town). The sampled pieces are corrected; correcting the rest means reading every dated piece outside the 1871 town site against the 1893 and 1909 topos (the contact-sheet tool in `gis/street-check/` does the drawing; about 3,600 pieces). A larger-scale period map (the 1:62,500 topos, or a georeferenced Sanborn set) would make the in-town reading reliable.

### GOAL-3 A4 (blocked): Sanborn 1907 sheets in the creek corridor
Sheets 37, 77 and 78 (37: Boulder Crescent, Bijou and Kiowa west of Cascade; 77: the D&RG and Rock Island passenger depot, Huerfano viaduct and gas works; 78: the D&RG and Rock Island yards and freight depot) cannot be georeferenced from today's streets: I-25 removed the streets between Sierra Madre and Monument Creek, leaving 3-4 usable intersections per sheet (5 needed). Any of these would unblock them: a georeferenceable street map of the area from before 1955 (city engineer's map, 1950s 1:24,000 topo); or a ruling that railroad crossings and bridge abutments may serve as control points. Sheet 112 (Manitou) needs a larger crop reading of the plaza round the fountain; sheet 107 (Ruxton Ave) is all insets.

## Visual review (2026-12-13): open items (details in docs/VISUAL-REVIEW.md)
- **Institute St line, 1902-06:** how did it reach the network before the Nob Hill line (Aug 1906)? A dated map or Gazette item would settle it.
- **Fontanero St line:** opening date. It is shown from 1909-04-01; it may be as early as 1902 (the Weber St line ends at Fontanero).
- **Colorado City corridor:** retrace the D&RG Manitou branch and Midland past the depot from Sanborn sheet 99 (the track is drawn there). Today the line lies 200-300 m south of the depot.
- **1893 topo:** check its georeferencing against control points; the D&RG main line sits west of the sheet's railroad north of town.

### Sanborn sheets 37, 77, 78 under the railroad-control-point ruling (2026-12-13)
Tried; none ships. Since I-25 and the yards, only W Colorado Ave still crosses the railroad in this corridor, and TIGER does not mark bridge ends.
- **37:** 2 good points (Boulder Crescent); Sierra Madre has been realigned and W Bijou and W Kiowa have been rebuilt. A test fit is 14-47 m off.
- **77** (has the D&RG passenger depot): 3 points, all on Huerfano/Colorado Ave, so they lie on one line; a test fit is 6-14 m off.
- **78:** 0 usable points.

Two things would unblock them:
- the DPL/ProQuest Sanborn of about 1950, which still has the pre-freeway grid;
- **your call:** accept a fit on one line of points for sheet 77 at "about 10-15 m". Sheet 61 was placed this way from 3 points. That would give a depot footprint good to 5-10 m.
- **New public-domain sources found 2026-12-13, not yet added:**
  - the USGS 1948 1:24,000 Colorado Springs topo, a candidate base layer and street-dating edition;
  - ERJ 1909-10-02 plate XV, photos of the power house, the central car house and the shops.
- **Sanborn sheet 77, placed but not shipped (2026-12-13).** A 3-point fit works but puts the 1887 depot 16-25 m off. A 4-point fit (adding Sierra Madre at Pikes Peak) is worse, which suggests Sierra Madre has been realigned. The modern building (city footprint 410 x 72 ft) is longer than the 1907 drawing, so its corners cannot serve as control points. To ship: accept about 20 m, or find which walls of the 1887 stone station survive (an NRHP/HABS plan or the city preservation file for 10 S Sierra Madre). `warp.py` carries the sheet marked `hold`; the work files are in `media/local/work/w1/`.
  - **Dating the 1907 stone block (searched 2026-12-13; sheet stays on hold).** Result: the sources found do not place the 1907 block's north end on today's building, not to 2-3 m and not to 10 m.
    - **No NRHP nomination exists.** The D&RG depot (10 S Sierra Madre) is not on the National Register. Wikipedia's El Paso County NRHP list has no D&RG depot and no Sierra Madre address; its railroad entries are the Santa Fe depot (79000597), the Midland Terminal roundhouse (79000600), Calhan, the Corley Mountain Highway and FCMR car 22. NPGallery searches turned up only other towns' D&RG depots. Library of Congress photo searches ("colorado springs depot", "rio grande", "d. & r. g. depot") found no view of this building.
    - **SAH Archipedia (Noel; node 8652; copyrighted, facts only):** built 1887, architect Frederick J. Sterner; Castle Rock rhyolite and sandstone walls; Queen Anne upper storey of shingle, siding and half-timber; "sympathetic additions" of **1901**, 1911 and 1919, plus 1980s restaurant additions. No dimensions, no position for any addition, no sources. The 1901 addition is older than the sheet, so the 1907 drawing should already show it.
    - **Gazette 1910-04-16 (archive.org full text; OCR only, not page-checked):** a proposal under which the Denver and Rio Grande "shall undertake to enlarge its depot and use it as a union depot". This fits the 1911 addition but gives no size and no end of the building.
    - **What the numbers allow.** The 1907 stone block is about 21 m; today's red-tile stone section is about 26-27 m. If the 5-6 m difference is all a north extension, the 1907 north end lies about 13 m north of the pavilion, against about 20 m today. Nothing yet shows that (a) the extension is stone and not the 1911 or 1919 work, (b) it was added at the north end only, or (c) the pavilion was not moved or rebuilt. Without that, the 3-point fit's error (16-25 m) stands.
    - **What would settle it:** (1) the City of Colorado Springs historic preservation file or the History Colorado architectural inventory form (site 5EP.?) for 10 S Sierra Madre, if it gives addition lengths; (2) a dated photo of the track side from before 1911 and one from after 1919 (DPL node 1031728, H. S. Poley 1892-1901, shows only the street side, rights not evaluated); (3) a D&RG or D&RGW station plan (D&RGW engineering drawings at the Colorado Railroad Museum or History Colorado); (4) the Gazette for 1910-1911 and 1919 read on the page around the 1910-04-16 item; (5) a pre-1911 Sanborn edition (the ProQuest 1900 Colorado Springs edition, viewing only) to see whether the 1907 drawing matches the 1900 building.
  - **D&RG depot 3D model: not built (2026-12-13).** Missing: wall and eaves heights, roof pitch and ridge height of the 1887 block and the pavilion; the length and position of each addition (1901, 1911, 1919); a public-domain view of the building (none found at LoC or NPGallery; the DPL view's rights are not evaluated); a dimensioned description or plan. The footprint can come from the city outline (media/local/work/w1/bldg-depot.geojson), but the 1907 extent within it is the open question above.

## NewspaperArchive via PPLD (searched 2026-12-13, about 13 page views)
- **Coverage of the Colorado Springs Gazette:** the daily is dense about 1902-1915. It is absent 1916-1926 (no hits for "street car") and sparse in the 1890s. The Weekly Gazette covers 1879-1906. So this database cannot settle the Austin Bluffs closing (1892) or the 1918-21 closings (A1).
- **Fontanero St:** a franchise was requested in March 1909, the line was building in June 1910, and a "new Tejon-Fontanero car" was running by 1910-07-24. fontanero-1a and 1b are now dated by 1910-07-24.
- **Institute St line:** the first cars ran about 1902-12-17, to Uintah St (the north end was moved from Cache la Poudre). It was delayed by the right to cross the Santa Fe tracks. **Resolved:** the 1902-11-26 letter (p.4, read on the page) says residents paid for a bridge over Shook's Run on Platte Ave for this line, so platte-1, platte-2 and institute-1 now start by 1902-12-18 and institute-2 is no longer an island.
- Events are in research/track-events/140-newspaperarchive-2026-12-13.csv (OCR snippets, not yet page-checked).

- **Colorado Historic Newspapers Collection, searched 2026-12-13 (3 searches):** no Colorado Springs paper turns up for 1890-97: "Austin Bluff" + car finds only Denver and Boulder papers. For 1917-25, "car line" + abandon and "street car" tracks removed find no item on the C.S.&I. closings; the Colorado Springs items there come mostly from the Rocky Mountain News. So neither the Austin Bluffs closing nor the 1918-21 closings is answered here. The remaining route is GenealogyBank (Gazette 1883-1922, paid), or the Gazette microfilm at PPLD or Colorado College.
- **DPL / ProQuest Digital Sanborn Maps, checked 2026-12-13 (viewed only).** Colorado Springs editions held: Nov 1883, Oct 1886, 1886-88, Aug 1890, Oct 1892, Nov 1895, Oct 1900, 1907, and 1907 corrected to Jan 1963 (2 vols; sheet 77 is in vol. 2).
  - The 1963-corrected sheet 77 keeps the 1907 frame and depot drawing. It adds no freeway-era or new street features in the main frame, so it gives no new control points; an inset of W Vermijo and S Chestnut is now shown on sheet 130.
  - The site's terms say the maps may not be downloaded, clipped, printed, resold, retained or used for commercial or business research purposes. Copyright is held by EDR. So these scans are for reading facts only, not for georeferencing.
  - The 1890-1900 editions are a possible source for 1890s buildings (car barns, depots); they were not searched.

## From the 2026-12-13 away session
- [ ] **Gazette for 1902-05-10 to 05-14 and 1902-06-01 to 06-08** (not in NewspaperArchive): first-car day of the new Cheyenne Cañon line, the Wahsatch line and the Broadmoor cut-off. Microfilm at PPLD or GenealogyBank.
- [ ] **Decide:** should canon-old-1 and canon-old-2 (now ending 1902-03) end when the new Cañon line opened? No source gives their closing.
- [ ] **Field mode on your phone:** check that the artifact viewer allows location access and that real GPS works (tested with simulated GPS only).
- [ ] The 1890 and 1892 directory PDFs are still in ~/Downloads (copies are in media/local/directories).

## "A day on the line" (trains only): not built (2026-12-13)
Checked the two tables behind the depot departure board (research/timetables/1909-12-drg-system-timetable.csv, research/timetables/1939-11-official-guide-colorado-springs.csv) and the Official Guide page itself (p.1166, media/local/field-2026-12-12/official-guide-1939-11/jpg/IMG_5716.jpg, read on a crop).
- **Trains with one timed station in the map area** (all D&RG 1909 and D&RGW 1939 trains, AT&SF and C&S, Rock Island): only Colorado Springs is timed inside the map area; Denver and Pueblo are outside. The D&RGW "Manitou Branch" row has no times. The cog's Manitou depot is west of the map area.
- **Trains with two or more timed stations in the area: the four Midland Terminal motor trains** (table dated March 1939, mileposts from the A.T.&S.F. station). No. 1: Colorado Springs 8:30 AM, Colorado City (3.0 mi) 8:45, Manitou (6.1) f8:55, Manitou Iron Springs (6.8) f8:57. No. 2: Manitou Iron Springs f5:06 PM, Manitou f5:08, Colorado City 5:17, Colorado Springs 5:35. No. 3: Colorado Springs 5:40 PM, then 6:00 PM. No. 4: Colorado City 7:10 AM, Colorado Springs 7:30 AM. Only the Colorado Springs times are in the CSV.
- **Why no moving markers:** none of these timed stations can be put on the drawn line without a guess. (1) mt-1 starts at the D&RG main-line junction; the Midland's link to the Santa Fe depot is not drawn. (2) The Midland Terminal's Colorado City and Manitou stations (and Hulbert, Manitou Iron Springs) have no position in atlas/entities/places.csv. (3) mt-1 stops where the Midland Expressway ends, short of Manitou (cm-2's east end is a listed loose end).
- **What would unblock it (any one route is enough):** positions for the Midland's Colorado City and Manitou stations (a Sanborn sheet that draws them, e.g. the Colorado City and Manitou sheets of 1907, or the 1948 1:24,000 topo for the Colorado City station), and the line drawn from the Santa Fe depot to the junction. With the whole line drawn from the Santa Fe station, the timetable's own mileposts (3.0, 6.1, 6.8 mi) would place the stations along it.
- **Checked on the page (2026-12-13):** No. 3's 6:00 PM is printed on the Colorado City row (level with No. 1's 8:45; Hulbert "- -", Manitou and later rows dotted), so No. 3 is a Colorado City turn. research/timetables/1939-11-official-guide-colorado-springs.csv corrected (p.1166, IMG_5716).
- **Manitou ends (2026-12-13):** drg-manitou now runs to the track end at the D&RG Manitou depot (Sanborn 1907 sheet 112, about 30 m; new place place:drg-manitou-depot), and cm-1/mt-1 follow the 1909 southern railroad symbol through Manitou (mt-1 on to the end of cm-2). Still not placed: the Midland Terminal Colorado City and Manitou stations (no map in the repo labels them: sheet 99 draws only the D&RG; sheets 107 and 112 show the Midland track but no station; the 1948 1:24,000 draws the Midland yard and roundhouse at Colorado City but no labelled station; the 1909 and 1893 1:125,000 sheets label no stations) and the Midland link from the Santa Fe depot to mt-1 (on the 1948 sheet the connection between the Shooks Run Santa Fe tracks and the D&RG loop cannot be told apart at that scale). Needed: a Sanborn or valuation station map for the Midland stations.

- [ ] Delete media/local/work/duplicates/1890.pdf and 1892.pdf: byte-identical copies of media/local/manuscripts/ppld-directory-1890-793003.pdf and -1892-793004.pdf (moved out of media/local/directories 2026-12-13; deleting is off for Claude). The ~/Downloads copies item above still stands.

## Places, unresolved events and rights (worker, 2026-12-13)
### Places still without coordinates (3 of 24)
- **Ivywild junction** (place:ivywild-junction): the Gazette 1902-03-16 names "First St, Ivywild"; no First St exists in Ivywild on the modern grid (TIGER "1st St" is elsewhere), the 1906-07 directory street guide OCR gives no Ivywild First St, and the cut-off segments near it are straight-line overrides. Needs a plat or Sanborn sheet of Ivywild naming First St.
- **Adams Crossing wye** (place:adams-crossing): the 1906-07 directory street guide says "ADAMS CROSSING (Manitou) at east end of Manitou ave"; that end is not fixed for 1906 and the wye position is not stated (Cafky & Haney p.42 says only "near"). Needs a map showing the wye or a Manitou Sanborn sheet east of sheet 112.
- **Austin Bluffs terminus** (place:austin-bluffs): "park in the Austin Bluffs addition" (Gazette 1890-11-01); no plat of the addition is in the repo.

### Unresolved events (13; Pikes Peak Ave at Prospect St is now linked to ppeast-1b)
- Candidate segment, two independent sources: **Stratton Home line**, a branch from the Broadmoor line to the Myron Stratton Home (Electric Railway Journal 52:2, 1918-07-13, planned extension; Cafky & Haney 1983 p.43 and their 1932 map, shuttle working c.1927). Streets are not named in either; needs the route read off the 1932 map or a topo before a segment can be drawn.
- Not candidates (one source, or no street named): Boulevard Park (Ivywild) line x2 (no street; the Wikipedia entry may derive from the other source), North Cañon line to Dixon Park (Wikipedia only), Garden of the Gods / Balanced Rock line x2 (Wikipedia 1916; Gazette 1901 is a refused county-road permit), Balanced Rock station (named on the Manitou line, Gazette 1909-10-10, no position), Palmer Park extension (request only, Gazette 1910-01-13), Prospect / Cache la Poudre extension x2 (the same real-estate ad on two days, so one source; no segment within 120 m of that corner), La Vergne car line (one ad), Day's addition line (one ad).

### Rights review
- 25 PPLD-held records published before 1931 (city directories, Gazette index entries) were left unknown because the project treats PPLD scans as reference only. The works themselves are public domain by publication date; decide whether PPLD's terms still apply to their scans.
- 23 assets now carry pd_basis with keep_local true (Street/Electric Railway Journal issues, D&RG 1901 timetable, the 1898 W. H. Jackson print, the state year books 1921-30). Promote with scripts/promote_assets.py if wanted; the Jackson print's museum page carries a site-content statement worth reading first.
- [ ] **Rights decision (2026-12-13 spot-check):** `media/public/` holds 7 images (intercity-timetables-deep-a0004 to a0010) from a 1910 employee timetable (catalog timetables-deep-0002). If employee-only distribution was not "publication", the work is protected until 2030. They are in git but not in the published atlas. Keep, or move to media/local? The 1889-1901 employee timetables are safe under the 120-year rule either way.

## Research queue (Claude)
Questions the owner asked Claude to research (not owner tasks; listed here so they are not lost).

1. **Which Colorado Springs station did the Rock Island use in 1939?** (visual review 2, finding B7; owner asked Claude to research it, 2026-12-13.) The Day view and the depot board list the 1939 Rock Island trains, but they have no map mark because atlas/links/station-place.csv has no depot for them. What the repo already has: the Rock Island shared the D&RG station about 1900 (research note on the 1900 bird's-eye/Sanborn), the Gazette of 1906-08-04 reports plans for a joint "Rio Grande-Rock Island station", and the 1942 and 1956 station timetable summaries list Rock Island trains at the Colorado Springs Rio Grande station. Sources to try, in order: the Official Guide of November 1939 (Rock Island table: station name or footnote for Colorado Springs; the station index at the front lists the depot); a 1939 Rock Island public timetable (Rocky Mountain Rocket era, 1939-41); the 1938-40 R. L. Polk Colorado Springs city directory (railroad and depot listings); the Gazette-Telegraph for 1939 via PPLD NewspaperArchive; D&RGW or Rock Island trackage-rights agreements (ICC Finance Docket records). Once found, add a dated row to atlas/links/station-place.csv with its source.

## From the cog, incline and wider-map run (2026-12-13)
- [x] Cog railway opening (1891): resolved by GOAL-4 B1 (Railroad Gazette 1891-07-03 p.465, read on the page: first passenger train to the summit on 1891-06-30).
- [ ] **Red Mountain Incline closing date (GOAL-4 B3, blocked).** Company names and the 1912 construction start are now read on the page (Scenic Incline Railway Company; work begun 1912-01-27). Still open: the opening day (no 1912 report found in the archive.org Gazette) and the closing (1925 rests only on Ormes 1975, reference). The archive.org Gazette lacks 1913-06/07 and everything after 1915-04, and the result of the receiver's sale of 1914-08-07 is not found. Would unblock: the Gazette or Evening Telegraph 1914-1925 on PPLD microfilm (search "Red Mountain", "Scenic Incline"), or the El Paso County district court record of case No. 9691, J. Frank Campbell v. The Scenic Incline Railway Company (Colorado State Archives).
- [ ] Santa Fe south of town and the Short Line west of -105.0 are not drawn: no same-edition topo covers them.
- [x] The 1894 Pikes Peak 1:125,000 sheet stands in for the 1893 edition west of -105.0 (owner, 2026-12-13).
- [ ] gis/overrides/incline-1 and cs-1 are now unused: delete when convenient.

## GOAL-4 geometry worker (2026-12-13): blocked items
- **B8 Midland stations (Colorado City, Manitou): not positioned.** The Santa Fe depot to Midland link is now drawn (seg:mt-sfe, from the USGS 1948 1:24,000 sheet), so the 1939 motor cars move. Neither station could be placed: the 1907 Sanborn Colorado City sheets 92-95 and 97-106 (read) show no Midland passenger depot (sheet 96 would not decode; Manitou sheets 107-116 not read), the 1948 and 1951 topo sheets do not label stations, and the 1904 Colorado City depot burned in 1931 (Westside Pioneer), so no building stood there in 1939. Would unblock: the Colorado City Sanborn sets of 1890, 1892, 1897 or 1902 (LOC sanborn00975; "Midland depot and shops"), or the 1907 Manitou sheets read for the Midland depot, or an ICC valuation station map (RG 134 request above).
- [x] **C2 1925 routes 2, 3, 4 (resolved 2026-12-13, second approach):** west-1, loop-pp, tejon-s1 and cheyenne-1 split at Spruce St, Tejon St, Costilla St and Fox Ave (new west-1b, loop-pp-b, tejon-s1b, cheyenne-1b; lengths unchanged; links carried). Routes 3 and 4 now run end to end; route 2 runs from North Tejon to Stratton Park. Left for the owner: route 2 has two southern termini, and the one-path route rule runs only the longer; the Broadmoor branch (broadmoor-cutoff, seventh-1, lake-1) would need its own route row (e.g. rt:1925-2b) in atlas/entities/routes.csv. Route 3 is carried on Colorado Ave and Cascade Ave between Spruce St and Pikes Peak Ave (assumed), because the W Pikes Peak Ave track the ERJ map shows there has no segment.
- **C3 Short Line west of -105.0: not drawn.** The Santa Fe south of town is now drawn (seg:atsf-2, USGS 1:24,000 Colorado Springs and Fountain 1948, which name both railroads; drg-main-s moved onto the Rio Grande track by Kelker). For the Short Line, no USGS sheet of 1901-1920 covers -105.055 to -105.0 (TNM has Pikes Peak 1:125,000 1894/1901 and 1:62,500 1901, all before the line, then Big Bull Mountain 1:24,000 1951). The 1913 Pike National Forest map (archive.org CAT31437390) draws the "C.S.&C.C.D. Ry." through Clyde but is too small in scale to trace; on the 1951 Big Bull Mountain sheet the Gold Camp Road (named on the adjoining Mount Big Chief 1951 sheet) and the Old Stage Road both reach Clyde, so the grade cannot be told from the roads. Would unblock: a GLO survey plat of T15S R68W/R69W of 1901-1920 (glorecords.blm.gov, not reachable from the worker), an ICC valuation map of the Cripple Creek Short Line, or a 1910s large-scale map of the Clyde-Cathedral Park area.
