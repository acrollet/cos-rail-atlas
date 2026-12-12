# Railroad timetables, deep search (Phase 10, NN 101)

## Overview
This pass looked for digitized public and employee timetables for every passenger railroad serving Colorado Springs, Colorado City and Manitou, 1871 to 1971. It added 26 catalog records and 79 asset candidates (about half with a direct file URL seen in a fetched page; the rest are browser-resolve pages). The most useful find is the Internet Archive copy of the Denver & Rio Grande System Time Table of December 1909, which is marked public domain, carries a full OCR text, and lists Denver-Colorado Springs-Pueblo trains (some labelled Daily). Its OCR is garbled, so the times are low confidence until the page images are read. The best readable post-war evidence is the Official Guide page for June 1957, which gives Royal Gorge times at Colorado Springs, and a July 1944 Missouri Pacific timetable that gives Colorado Springs times for the Rio Grande Colorado Eagle. The drgw.net employee-timetable gallery is the largest set of Rio Grande employee timetables found (1902-1983), but its album pages are image viewers and no Colorado Springs page was read. Still missing: Manitou & Pikes Peak cog schedules, Colorado Springs & Cripple Creek District (Short Line) passenger timetables, Colorado Midland timetable pages with times, and any Texas Zephyr or Denver Zephyr page with station times for 1941 to 1971 beyond the 1957 Official Guide. Duplicate URLs already in the manifest (Denver Public Library depot photo, several 1891-1900 D&RG issues) were removed from this pass.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1909-12 | D&RG System Time Table: Denver departures to Colorado Springs (e.g. 9:05 p.m. to 11:40 p.m.); trains 9, 11, 16 labelled Daily in OCR | https://archive.org/stream/DenverRioGrandeSystemTimeTableDecember1909/1909DRG_djvu.txt | low (OCR) |
| 1910-06-19 | D&RG Colorado Lines Second Division Timetable No. 92 (7 pages, viewer and thumbnails) | https://www.drgw.net/gallery/v/EmployeeTTs/ETTSecondDiv92/ | medium (album metadata only) |
| 1911-11-12 | D&RG Colorado Lines Second Division Timetable No. 97 (7 pages) | https://www.drgw.net/gallery/v/EmployeeTTs/ETTSecondDiv97/ | medium |
| 1941-05 | Rock Island Rocket section: train 7 arrives Colorado Springs 8:35 a.m.; train 8 departs 12:45 p.m. | https://www.american-rails.com/rocky-mountain-rocket.html | medium (table read via fetch summary) |
| 1941-02 | C&S Texas Zephyr timetable (image only; Colorado Springs named as a stop, no times in text) | https://american-rails.com/tzr.html | medium |
| 1944-07 | Missouri Pacific timetable: Rio Grande No. 4 leaves Colorado Springs 7:50 a.m.; No. 3 arrives 6:25 p.m. | https://american-rails.com/eagle.html | medium (table read via fetch summary) |
| 1952-07 | Royal Gorge timetable and consist scanned (no station times in text) | https://www.american-rails.com/gorge.html | medium |
| 1952-08 | Rock Island public timetable (Official Guide), 24 scans | https://www.american-rails.com/rcktt1952.html | medium |
| 1957-04-28 | Denver Zephyr (CB&Q Nos. 1 and 10); No. 1 continues as D&RGW No. 2 Royal Gorge to Colorado Springs | https://www.streamlinerschedules.com/concourse/track8/denverzephyr195705.html | medium-low (column alignment) |
| 1957-06-16 | Royal Gorge Nos. 1 and 2 at Colorado Springs: No. 1 arr 10:40 a.m., dep 10:50 a.m.; No. 2 arr 1:00 p.m., dep 1:10 p.m.; Denver to Colorado Springs 1 hour 40 minutes | https://streamlinerschedules.com/concourse/track8/royalgorge195707.html | medium-high |
| 1961-05 | Burlington Route Time Tables (C&S and FW&D); no times on the museum page | https://hub.catalogit.app/broomfield-history-collections/folder/entry/burlington-route-passenger-timetable | medium |
| 1963-04-28 | D&RGW Colorado Division Timetable No. 3 (39 pages; subdivision not named) | https://www.drgw.net/gallery/v/EmployeeTTs/ETTColoDiv3/ | low (Colorado Springs not confirmed) |
| 1971-04 | Santa Fe Grand Canyon schedule (trains 23 and 24): no Colorado Springs stop; bus from La Junta to Denver and Colorado Springs | https://streamlinerschedules.com/concourse/track8/grandcanyon197104.html | medium |
| 1977-02-06 | ATSF / D&RGW Joint Line Timetable No. 2 (20 pages) | https://www.drgw.net/gallery/v/EmployeeTTs/ETTJointLine2/ | medium (metadata only) |

## Entities

**Denver & Rio Grande / D&RGW**
- 1909 System Time Table: named trains including Colorado Express (16, Daily label), Pueblo and Cripple Creek District Express (11, Daily), Canon City, Pueblo and Colorado Springs Express (10, Daily), Kansas City and St. Louis Express (9, Daily), San Juan Express (7). Source: https://archive.org/details/DenverRioGrandeSystemTimeTableDecember1909
- Royal Gorge (Nos. 1 and 2, Denver-Ogden, June 1946 to May 1967 per drgw.net summary). Colorado Springs times read in this pass only for 1957. Sources: https://streamlinerschedules.com/concourse/track8/royalgorge195707.html and https://utahrails.net/drgw/drgw-prospector-royal-gorge.php (the second page cites no Colorado Springs time).
- Prospector (Nos. 7 and 8): no Colorado Springs times on the 1957 page.
- Colorado Eagle (Rio Grande Nos. 3 and 4 via Pueblo, in MP 1944 timetable): Colorado Springs stop, 7:50 a.m. departure and 6:25 p.m. arrival. Source: https://american-rails.com/eagle.html
- Employee timetables, D&RG and D&RGW: 1889-1900 utahrails PDFs (in manifest); 1902-1983 index at https://www.drgw.net/info/EmployeeTimetables (about 90 entries; Colorado Division 1962-1970; Joint Line 1963-1983; Second/Third/Fourth Division 1902-1930s).

**Rock Island (CRI&P)**
- Rocky Mountain Rocket: trains 7 and 8 with a Colorado Springs section (1941 table; 1942 and 1956 Railfan rows in 81). Source: https://www.american-rails.com/rocky-mountain-rocket.html
- Rock Island Official Guide 1952 (24 scans, Colorado Springs section not read): https://www.american-rails.com/rcktt1952.html

**Colorado & Southern / Burlington Route**
- Texas Zephyr (C&S Nos. 1 and 2, service 1940-1967 per the page): no times in text. Source: https://american-rails.com/tzr.html
- Denver Zephyr (CB&Q Nos. 1 and 10, with the D&RGW No. 2 connection to Colorado Springs in 1957). Source: https://www.streamlinerschedules.com/concourse/track8/denverzephyr195705.html
- C&S 1963 index (cs63-1 to cs63-3 images, not read): https://timetableimages.com/btrl/rail/cs63.htm

**Santa Fe (AT&SF)**
- Grand Canyon, April 1971 (trains 23 and 24, no Colorado Springs stop): https://streamlinerschedules.com/concourse/track8/grandcanyon197104.html
- 1907 system timetable (10 page images, All Rights Reserved on the UNL copy): https://railroads.unl.edu/documents/view_document_id=rail.ATSF_1907.001.html

**Colorado Midland, Short Line, Manitou & Pikes Peak**
- Colorado Midland 1915 wildflower excursion timetable (UA, times not read; existing record ephemera-0030).
- Colorado Springs & Cripple Creek District Railway: a 1900-1920 relief map of the line (DPL, already in manifest). No passenger timetable with times found. The Century Chest folder (existing) lists a CS&CCD timetable with no digital file.
- Manitou & Pikes Peak: the American-Rails history page has no timetable or times. No cog schedule found.

## Conflicts and open questions
- The 1971 Colorado Springs station list in the Railfan summary (Santa Fe trains 9, 10, 13 and 14) and the April 1971 Santa Fe Grand Canyon schedule (trains 23 and 24, no Colorado Springs stop) cover different trains. Both are kept; they are not reconciled.
- The 1957 Denver Zephyr page prints two Colorado Springs times for the Burlington and D&RG connection (10:45 a.m. arrival, with departure 1:10 p.m. or 10:50 a.m. and 1:00 p.m. printed in different columns). Times are taken from the Royal Gorge page for the D&RG trains only.
- 1909 D&RG OCR: column pairing is unreliable (for example, "Lv Colorado Springs 10.35 a.m." appears next to a Denver 8.00 a.m. departure). Only train pairs with an arrival and a departure time both read are used. Running times of 137 and 155 minutes are derived and low confidence.
- The 1909 railroad attribution of the Rocky Mountain Limited (trains 7 and 8, Daily) and the Colorado and California Express is not clear from the OCR. The same name appears in the 1901 Rock Island guide in the 81 research file.
- Daily status: only the 1909 OCR labels and the 1954 C&S count (in 81) say daily. All other counts are listed trains, not confirmed daily.
- Earlier asset candidates from the utahrails D&RG issues (1889-1900) set pd_basis to published-before-1931 on the strength of the file name date. The PDF page itself shows no rights statement. This pass did not change those rows; they should be reviewed. New rows in this pass set pd_basis to null.
- Gaps for a visit or a request: PPLD Western History timetables (in person); Colorado Railroad Museum timetable holdings; Pioneers Museum (Short Line and Manitou schedules); HathiTrust full-view check of the Official Guide volumes for 1910 and 1952 (robots blocked earlier); CSPM and Colorado Springs Gazette for 1900 to 1920 schedule notices.

## Reconstruction notes
- Train-stop data for Colorado Springs now exist for 1909 (OCR), 1941 (Rocket), 1944 (Colorado Eagle), 1957 (Royal Gorge and Denver Zephyr) and 1971 (Santa Fe). Times are sparse: only 1957 Royal Gorge and 1944 Colorado Eagle have arrival and departure times read on a page summary.
- Photos of the station area: the DPL cabinet card of the Rio Grande and Rock Island depots with the Antlers Hotel yard (1892-1901) is already in the manifest, so it is not repeated here.
- Car lists (consists) for Royal Gorge in July 1952 are scanned on American-Rails (asset candidate). They are the only car-list source found in this pass.
- Station and track layout for Colorado Springs is not covered by any timetable read here. The 1957 Royal Gorge and Denver Zephyr pages name the Colorado Springs stop, but not its track plan.

## Modeling readiness
Not applicable. This is a source-gathering pass. Drawings were not sought.
