# Verification run 2026-12-13: merged results

Merger's record of the five verification batches (media/local/work/verify/{G1,G2,G3}: Colorado Springs Gazette scans on archive.org; {W1,W2}: other web sources and the owner's book photos). 208 events were queued: 124 with `checked=none` and 84 with `checked=ocr`. Worker reports: media/local/work/verify/*/report.md; old-to-new event ids: media/local/work/verify/id-map.csv.

## Outcomes by batch

| batch | rows | confirmed | corrected | contradicted | secondary_only | unreachable | not_found |
|---|---|---|---|---|---|---|---|
| G1 | 34 | 24 | 9 | 1 | 0 | 0 | 0 |
| G2 | 34 | 15 | 19 | 0 | 0 | 0 | 0 |
| G3 | 35 | 18 | 16 | 1 | 0 | 0 | 0 |
| W1 | 52 | 26 | 13 | 1 | 8 | 4 | 0 |
| W2 | 53 | 8 | 4 | 1 | 39 | 1 | 0 |
| all | 208 | 91 | 61 | 4 | 47 | 5 | 0 |

After merging, all-track-events.csv has 305 events (309 before; 4 removed): `checked` page 247, secondary 53, unreachable 5, ocr 0, none 0. Headline-only confirmations (G2 rows 233, 237) and rows resting on a later retrospective (G1 135 and 136 on 1911 'Twenty Years Ago' columns, G1 138 on a 1905 article) keep `page` and say so in `checked_how`. The four contradicted or reinterpreted web rows (W1 13, W2 59) and the corrected rows that rest only on Wikipedia, its ICC transcriptions or a newspaper column (W2 32, 47, 72, 88) are `secondary`.

## Every correction

Fields changed are those applied from the worker's new_* columns plus the merger's fixes (headline, event wording, notes). `id` changes whenever line, streets, event, date or cite changed; links were carried over.

| batch/row | old id | new id | date | what changed | headline now |
|---|---|---|---|---|---|
| G1 201 | evt:7ed98479 | evt:53c2929d | 1890-02-16 | Voltage reads 500 on the image (first digit slightly broken; OCR gave 300/JOO). 500 V was the usual trolley voltage. | Manitou electric road (Sprague system) described |
| G1 209 | evt:495797a2 | evt:35d6c46e | 1891-01-06 | The offered viaduct is at Huerfano St; Bijou St was the competing site the D&RG opposed. Council meeting probably the evening before. | D&RG offers $12,000 toward a Huerfano St viaduct, not Bijou |
| G1 262 | evt:f50b733e | evt:9351cab2 | 1891-01-06 | Speaker was the D&RG representative Sleeper (the engineer is only cited by him); viaduct under discussion is Huerfano St. Same item as row 209. | D&RG will help only with a Huerfano St viaduct; Rapid Transit to cross it |
| G1 210 | evt:44984a22 | evt:fe3524f4 | 1891-08-21 | The archive.org item labelled 1891-08-20 carries the Friday Aug 21, 1891 issue (editorial-page dateline). The casino is the Broadmoor Casino, not Manitou. If new_line is too strong, keep the old line and just fix the segment. | Rapid Transit puts in new switches; cars for Broadmoor Casino concert |
| G1 269 | evt:973b47d7 | evt:1e83ce52 | 1892-08-08 | Double-tracking is a forecast on this page, not a completed event. Following text is damaged (fold); seems the company could run more cars if allowed more switches. | Rapid Transit widens Manitou roadbed; double track only planned |
| G1 212 | evt:febd2df2 | withdrawn | 1892-12-30 | The item is a New York wire report: the 'local rapid transit franchise' is New York City's (Rapid Transit Commission auction of 29 Dec 1892), not Colorado Springs. The event should be removed from the Colorado Springs data. | - |
| G1 279 | evt:292397f4 | evt:a7f4a97c | 1900-08-07 | Page names South Cheyenne Canon specifically. | Trolley party to Cheyenne Canon end of the car line |
| G1 216 | evt:239c63bb | evt:0d255c9c | 1901-02-16 | The board was the Chamber of Commerce directors; meeting held the day before the issue. | Stratton franchise extensions explained to Chamber of Commerce directors |
| G1 141 | evt:4c4ed07f | evt:01f8e3ff | 1901-03-06 | 1901-03-07 p.3 'Franchise Is Granted': Stratton street railway franchise 'passed by the city council last night by a vote of 8 to 2' (Sinton, Sommers against); goes to the people at spring election. 1901-03-08 p.4 editorial 'TH... | Stratton street railway franchise passed by council |
| G1 219 | evt:ce489cd0 | evt:30fa483d | 1901-03-22 | Old notes misread 'from the business center' as approval by the business center. The page does not describe a council action on this date. | Stratton franchise one of five propositions before taxpaying voters |
| G2 142 | evt:60cfecaf | evt:4209dcc9 | 1901-04-02 | Precinct total is 23, not 21. The paragraph does not name the company; Stratton attribution rests on context, not this paragraph. | Stratton street car franchise approved by voters |
| G2 221 | evt:4b71423a | evt:4b71423a | 1901-07-27 | Editorial says two men were 'said to have been struck'; it does not say anyone died, so 'recent fatality' is unsupported. OCR shows the same text also on leaf 3 (probably a duplicate scan). | Ordinance on double-track spacing criticised |
| G2 222 | evt:b25b07e0 | evt:d71cf1cb | 1901-09-29 | The road is Palmer's new mesa road (replacing the route used before), not the old county road; it was the commissioners who gave Palmer the assurance. | Palmer: new mesa road to Garden of the Gods not for a trolley |
| G2 145 | evt:3d9c7d06 | evt:fbc5c2d4 | 1901-10-29 | Event said cars would run to the Santa Fe station after the loop; the page says that was undecided and depended on the Santa Fe. Loop is the Nevada/Huerfano/Pikes Peak downtown loop, under construction. | Rapid Transit builds Nevada Ave loop; Santa Fe undercrossings awaited |
| G2 148 | evt:4bd6d6c2 | evt:613779a0 | 1902-03-30 | Station was already being built (ground broken Oct 15, 1901), not merely planned. | Stratton street railway: new power station under construction |
| G2 223 | evt:50a0d40f | evt:cf19a912 | 1902-04-27 | Ad names Stratton (line was 'company unnamed' style 'Colorado Springs street railway') and ties completion to a new bridge approved by council. | Ad: street railway to Day's addition due in six weeks |
| G2 224 | evt:0a0498b3 | evt:0a0498b3 | 1902-04-29 | Down payment is $25, not $5; advertiser is South End Realty Co. (location of the power house not stated). | Ad: lots near new power house on the car line |
| G2 153 | evt:279a2f2f | evt:22e08dcf | 1903-01-12 | Event date 1903-01-12 is the Gazette reprint date; the grant was 'Monday night', probably a week or more earlier (Clipper date not given). Grant was by Canon City and South Canon councils (first line partly from OCR, above the ... | Canon City electric street railway franchise granted |
| G2 228 | evt:a5d40fb6 | evt:5cea2e53 | 1905-07-06 | Event notes misread 'Goldfield and Victor branch of Portland'; the page says branch of the Short Line, and trolley/switch-engine use is limited to Hoosier Pass-Cripple Creek. The Divide item is hedged ('it is also understood'). | Short Line's Goldfield and Victor branch trains to be abandoned |
| G2 127 | evt:03185616 | evt:1386ef12 | 1905-11-30 | Page speaks of the Costilla line as to be built ('when the new Costilla street line is built'), not under construction. | CS&I to build Costilla St line with welded joints |
| G2 128 | evt:9ebf0811 | evt:f8e88008 | 1905-12-31 | Page names the company 'Pike's Peak Ry. and Casino Co.', not MER&C; merger should check whether this is the same Manitou car-line company under another name before relinking. The bridge is a separate list item; page does not sa... | Manitou car line route changed ($7,000) |
| G2 229 | evt:ea79ed20 | evt:0f44e767 | 1906-05-23 | Content confirmed; the notice itself is signed by the Colorado Springs and Interurban (so the line need not rest on a later notice). Same notice also lists routes incl. Kiowa to Institute St to Platte, and Boulder St east to th... | CS&I gives notice it will seek a Pikes Peak Ave loop franchise |
| G2 159 | evt:3b479153 | evt:0af1f317 | 1906-05-24 | The page image reads north/west, matching 05-23 and 05-28; the 'south/east' OCR conflict is not on the page and should be dropped. The 05-26 printing (leaf 8, top of the same notice) shows it is a notice of the company's intent... | CS&I franchise notice repeated: Pikes Peak Ave depot loop |
| G2 231 | evt:d7dffee9 | evt:5842edd5 | 1906-05-28 | Signer on page is The Colorado Springs and Interurban Railway Company. The 05-26 printing (leaf 8, top of the same notice) shows it is a notice of the company's intention to apply to council on June 4, 1906 for a franchise ordi... | CS&I franchise notice repeated: Pikes Peak Ave loop |
| G2 232 | evt:be605c15 | evt:3b56d79f | 1906-05-29 | I did not see a 'last publication' label in the portion read; the grant text is confirmed. Same notice also caps fares at five cents (tickets 22 for $1, half fare for children) and gives free transfers valid 30 minutes; $10,000... | CS&I franchise notice printed again: Pikes Peak Ave loop |
| G2 230 | evt:49c17e8d | evt:adb243de | 1906-05-26 | This is a notice of intent to apply (council meeting June 4, 1906), not a published ordinance. The route list is the key new fact. | CS&I gives notice it will seek Institute St and Boulder St franchise |
| G2 161 | evt:7e253f77 | evt:7e253f77 | 1906-06-04 | Earlier summary inverted the point: the company did NOT give a single 5-cent fare to Manitou; the editorial asks for one. Scan faint but legible. | Editorial criticises CS&I franchise terms |
| G2 234 | evt:0b5dbeed | withdrawn | 1906-06-10 | The 'new line' is the city's water pipe line, not a railway line; event and headline misread it. | - |
| G2 235 | evt:55e6843b | evt:55e6843b | 1906-06-20 | Night coal window ends 6:00 a.m., not 4 a.m. (digit legible as 6). This is the proposed ordinance as amended June 12, published for consideration, not a passed ordinance. | Proposed CS&I franchise ordinance: transfers, night coal hauling |
| G3 241 | evt:e1307138 | evt:053506d8 | 1908-07-12 | Distance is over twenty-five miles, not twenty; text is a reading item in a promotional section rather than a display ad. | CS&I sightseeing loop route described |
| G3 131 | evt:91a20423 | evt:78e55199 | 1909-01-28 | Route is via Kiowa, Institute, Boulder and Main (not 'Boulder and Union'). Article also says the Printers Home line might be joined with a cemetery line, and plans a North Tejon extension to the Town and Gown golf grounds (rele... | CS&I plans Printers Home line via Kiowa, Institute, Boulder and Main |
| G3 165 | evt:e75cec5d | evt:41d6207d | 1909-02 | The franchise complaint was speed over eight miles an hour, not 'cars at stated intervals'. 'This city' is Colorado City, not Colorado Springs. Council action dated February 1, 1909; conference February 15. | CS&I stops sprinkling Colorado Ave in Colorado City; franchise dispute |
| G3 243 | evt:3f6fa826 | evt:628d4e47 | 1909-02-08 | The resolution names the Colorado Springs and Interurban Railway company, so the line need not be 'company not named'. | Typographical Union backs CS&I franchises and Printers Home extension |
| G3 170 | evt:679dabd6 | evt:5f62a35c | 1909-06-12 | Destinations are legible on the image: Printers home and new golf grounds. The surname is smudged; 'Tebbs' was an OCR misreading; other 1909 items name Supt. B. M. Lathrop. Last sentence (about the company not buying additional... | CS&I to start Printers Home and golf grounds extensions about July 1 |
| G3 173 | evt:647133e7 | evt:8fcf0642 | 1909-12-14 | Street car share is about 15,360 sq yd on the image, not 45,880 (OCR error). Zoomed crop: first digits clearly 15; the 6 might be an 8. | CS&I share of street paving reported |
| G3 246 | evt:49a68816 | evt:d39503eb | 1910-01-24 | The item is in the Colorado City column: 'this city' and the city hall are Colorado City's, not city-wide Colorado Springs. | Colorado City fare limit: extension to Adams Crossing proposed |
| G3 252 | evt:827a6f14 | evt:dc995a70 | 1910-07-17 | The creek-edge roadbed is further up the line than the derailment, not at the switch. | Manitou & Iron Springs car derailed on Ruxton Ave |
| G3 183 | evt:a463e061 | evt:006baf25 | 1911-02-23 | Old notes tied Dr. Rice's committee to the extension; on the page it is for the street lighting system (to work with Commissioners Lawton and Himebaugh). | Roswell extension under advisement |
| G3 186 | evt:8b6d614d | withdrawn | 1911-06-04 | The item is about the Kansas City street railway (Metropolitan Street, Central Electric and Kansas City Elevated), not the Colorado Springs company. The $1,000,000 profit, Armour holding, extensions under the city franchise and... | - |
| G3 253 | evt:d423c776 | evt:0c7a4214 | 1911-06-18 | The visitors were the Denver Passenger Agents association; the loop location comes from a separate auto-accident item, not the same story. | Special cars take Denver passenger agents to Stratton Park loop |
| G3 254 | evt:1ded2a13 | evt:6a382953 | 1911-06-21 | This is a notice of the district resolution, not yet the assessing ordinance; the district is No. 1 (streets not read from the long notice). | Paving District No. 1 created; CS&I share to be assessed |
| G3 256 | evt:35c8eb2e | evt:decc0b5f | 1911-06-24 | Amount read on a small-type crop (44,320.43; cents uncertain). This is the district notice, not the final assessing ordinance. | Paving District No. 1 notice repeated; CS&I share up to about $44,320 |
| G3 189 | evt:4caa997f | evt:6f6e8926 | 1911-07-06 | Not a court discussion: protests heard on the paving ordinance (property owners and company counsel). The franchise is that of 1890; repair duty is between the tracks and two feet each side. | CS&I franchise dispute over paving |
| G3 193 | evt:048f6cf3 | evt:63f5d2c8 | 1912-06-04 | The 30-minute service, 7 a.m. to 10 p.m., is the Manitou Incline, not the Manitou street cars. The program is for Region Day, June 5, 1912. | Short Line train leaves from the Tejon and Moreno car barns |
| G3 260 | evt:0d8e2c8a | evt:9d7dfe46 | 1913-01-16 | The street is Boulder Street. This is a notice of district creation with a maximum company share, not a final assessing ordinance. Amount read on small type (first digit probably 3). | Boulder St Improvement District created; CS&I share about $3,071 |
| G3 199 | evt:1510b5c6 | evt:a6e54656 | 1914-06-14 | Company is the Manitou Electric Railway & Casino company. Its president is C. W. Sells; Brandenberg is a committee member, not the president. | Manitou Electric Railway franchise on Ruxton Ave expiring |
| W1 13 | evt:12d0b33c | evt:acb3287b | 1918-08-05 | The page has CM operations ending 5 Aug 1918 (last passenger train from Grand Junction 4 Aug), but says the Colorado Springs-Divide section passed to the Midland Terminal, so 'abandoned' on that segment conflicts. Better modell... | Colorado Midland shut down; Midland Terminal takes over Springs-Divide |
| W1 18 | evt:bb879fd5 | evt:fb040207 | 1903-10-03 | Content confirmed; the article has no map, so event type route-described fits better than shown_on_map. | CS&I private right of way, Colorado City to Manitou, described |
| W1 19 | evt:65f8653f | evt:63dc4750 | 1903-10-03 | Content confirmed; text only, no map. p.646 names the park Stratton Park, 5 mi south. | CS&I line described in text |
| W1 20 | evt:64bff3f6 | evt:e3fa3c1f | 1903-10-03 | Content confirmed; text only, no map. | CS&I line described; block not named |
| W1 34 | evt:9eb8d4fb | evt:273cec67 | 1918-07-13 | Future tense: a planned extension, not a completed one. Printed page 85. | CS&I Broadmoor line extension planned |
| W1 35 | evt:5e74b8d9 | evt:bf1c5e85 | 1910-1920 | Record describes track rebuilding, not a streetcar approaching; shows double track. Photograph, not a map. | CS&I track rebuilding photographed at 26th St and W Colorado Ave |
| W1 37 | evt:53ea9ee1 | evt:389f9f24 | 1906-04-14 | Franchise not yet requested or granted, so 'authorized' overstates; also mentions company paying 1/3 of Costilla Street conduit. | CS&I Kiowa St (Nob Hill) line: franchise to be requested |
| W1 38 | evt:4e3644fb | evt:e52dabef | 1890-1898 | Date range and street confirmed. It is a photograph, not a map. The record does not mention an aerial cable; photo itself not examined for overhead wire. Duplicate of row 87. | CS&I Pikes Peak Avenue track photographed |
| W1 39 | evt:9b8b0e34 | evt:f5b416fe | 1906 | Date and place confirmed; photograph, not a map. Duplicate of row 101. | Switch set at Pikes Peak Ave and Tejon (dated photo) |
| W1 41 | evt:764240a1 | evt:7832bfad | 1922-11-01 | Event happened 'a little more than a year ago'; completion about Nov 1, 1922, not Dec 1923. Street still not named in the item. | CS&I repaves ~3 mi of its double track at cost (street not named) |
| W1 62 | evt:0184c362 | evt:7aa09429 | 1903-10-03 | Length is 3/4 mile on the page image, not 1/2. Ruxton Ave is not named in the article. Text only, no map. | Manitou cog road electric line (3/4 mile) described |
| W1 68 | evt:88889829 | evt:dc31c81a | 1890-1910 | Content and date range confirmed; it is a photograph, not a map. Caption names CS&I (post-1901 name), which suggests the view is 1901 or later within the catalogue range. | Manitou terminus with shelter and fountain shown |
| W1 96 | evt:061e9efb | evt:1fc4db5f | 1898 | Wikipedia says only that trolleys ran to Cheyenne Park in 1898, not that the line opened then. The directory confirms the line was running in 1898, so the event is 'in service', not 'opened'. | Rapid Transit cars run to Cheyenne Park in 1898 |
| W1 111 | evt:9c6912b4 | evt:ba206b62 | Dec 23 (c.1926-27) | Item is on p.43, not p.42. Context (follows 1926 auto figures; 'following year' Lloyd proposal precedes 1928-29) suggests Dec 1926 but year still not stated. | CS&I Manitou service cut back to the Adams Crossing wye |
| W2 88 | evt:78bf0b40 | evt:9de9794b | 1906 | Page does not date the Roswell loop to 1903. Corrected to what the citation supports; this then duplicates evt:098c93 (row 61) and the merger may fold them. | Roswell loop on the Clason 1906 map (per Wikipedia) |
| W2 32 | evt:6180927b | evt:6180927b | 1890-10 | Page does not say horse operation was over ("fully electrified") by October 1890; it says the transition was under way. End of horse operation stays undated. Page is a tertiary quote of trainweb.org. | Horse to electric change under way in 1890; end of horse cars undated |
| W2 47 | evt:dba95aaf | evt:71f21fdc | by 1917-12-31 | It is a joint-use arrangement on Rock Island-owned track, not a D&RG lease, and the page dates it as in effect on 1917-12-31. No July/August 1918 rentals appear on this page. Start date not given. | D&RG uses Rock Island track Roswell-Colorado Springs (by 1917) |
| W2 72 | evt:f9465397 | evt:8509c5df | 1919-01-01 | Year is stated, not inferred: joint use began 1919-01-01. Also shows the Short Line (CS&CCD) used the Santa Fe station from 1905-03-01. | Midland Terminal begins joint use of Santa Fe station (1919) |
| W2 59 | evt:a10b05f7 | evt:389764c0 | 1889 | Page dates the incorporation to 1889, not the extensions; they come "after". Same page puts the first electric car to Manitou in October 1890. The page has no year-by-year entries. | El Paso Rapid Transit incorporated in 1889; extensions came later |

Also changed without a content correction: confirmed rows whose worker added a page or headline to the cite (new ids, links carried), G3 172 (date 1909-10 to 1909-10-10), W1 22 (map holder CSPM S2019.45), W1 89 (revenue $572 against $7,900). Merger additions: G3 173, 256 and 260 carry 'Figure uncertain (small type)' in the event text; G2 254/256/260 events reworded from 'assessment' to district creation; W2 30 event is now a trial run (Gazette 1890-06-20 says regular service was to start the following week); W2 31 and 57 cite Gazette 1890-10-14 (cars expected into Manitou by 1890-10-19).

## Withdrawn (research/track-events/withdrawn.csv)

- evt:2680749e (G1 row 211): duplicate of G1 row 267 (same Gazette 1892-01-01 p.5 item); merged into evt:d78b900d. p.5 year review, column 5: 'No new extensions have been made of the rapid transit electric lines', but increased travel made necessary 'a large amount of double track' and additions to machinery.
- evt:febd2df2 (G1 row 212): contradicted: New York wire report. Gazette 1892-12-30 p.1, 'New York Stock Market' (dateline New York, Dec. 29): the 'local rapid transit franchise' auction is New York City's (Rapid Transit Commission). Crop: media/local/work/verify/review/g1-212.jpg
- evt:0b5dbeed (G2 row 234): not a railway event: the "new line" is a city water pipe line. Gazette 1906-06-10 leaf 8, 'Short Line Threatens to Sue City': the city's new pipe line tapping the Beaver Creek line would cut off water to the Short Line power plant above Lake Moraine; Short Line arranged other power. No track or service change.
- evt:8b6d614d (G3 row 186): contradicted: Kansas City wire story. Gazette 1911-06-04 archive.org image n8, 'K. C. Street Railway in Hands of Receivers' (dateline Kansas City, June 3): Armour, the $1,000,000 profit, the franchise extensions and the 1926 expiry belong to the Kansas City Metropolitan Street Railway. Crop: media/local/work/verify/review/g3-186.jpg

Page crops for the two wire stories: media/local/work/verify/review/g1-212.jpg and g3-186.jpg (reference only; NewspaperArchive watermark on the 1911 scan). Links of the withdrawn events were removed.

## Duplicates

- G1 211 merged into G1 267 (same Gazette 1892-01-01 p.5 review of 1891); the kept row is dated 1891, its scope link kept.
- Noticed by the workers but not folded (each pair now carries the same check): W2 24/25 (horse line 1887-88), W2 31/57 (Manitou October 1890), W2 85/86 (Palmer Park short line), W2 88/61 (Roswell loop on the Clason 1906 map), W1 38/87 and 39/101 (same DPL photo records).

## Link changes

- G1 210: Manitou segment link replaced by seg:broadmoor-old and place:broadmoor-casino (the casino is the Broadmoor Casino).
- G1 209/262: both now on place:huerfano-viaduct (the D&RG $12,000 offer was for Huerfano St, not Bijou).
- G2 145: added seg:loop-nevada (Nevada Ave loop under construction Oct 1901).
- G2 148: place:csi-power-house-1902 role proposed -> construction (ground broken 1901-10-15).
- G2 127: seg:costilla-1 role construction -> proposed (line still to be built).
- G2 128: seg:ruxton-1 role reroutes -> mentions (company printed as Pike's Peak Ry. and Casino Co.; the Ruxton Creek bridge is a separate item).
- G2 229/159/231/232: place:atsf-depot-old role franchise -> proposed (notice of intent to apply); G2 230: added kiowa-1, kiowa-2, institute-0, boulder-1 as proposed (routes in the notice).
- G3 131: union-1 role proposed -> mentions ('Main' in 1909, taken as Union Blvd, unconfirmed); added kiowa-1, kiowa-2, institute-0 as proposed.
- G3 165: system-wide scope -> seg:west-1 (Colorado Ave in Colorado City). G3 170: system-wide scope -> place:printers-home-loop.
- G3 193: kept on the car barns and the Cog depot (the 30-minute service is the Manitou Incline; no Incline entity exists).
- W2 30: seg:west-1 role opens -> mentions (trial run, not the start of service). W2 47: link reasons reworded (joint use of Rock Island track, not a lease). W2 72: added place:atsf-depot-1917.

## Knock-on changes to segments and places

| file | id | field | old | new |
|---|---|---|---|---|
| segments.csv | west-1 | valid_from | 1890-06-18 | 1890-06-22/1890-10 |
| segments.csv | west-h | valid_to | 1890-06-18 | 1890-06-22/1890-10 |
| segments.csv | boulder-1 | valid_from | 1906-08 | 1909-07/1917 |
| segments.csv | union-1 | valid_from | 1906-08 | 1909-07/1917 |
| places.csv | place:atsf-depot-loop | valid_from | 1906 | 1911-07-27/1917 |
| places.csv | place:atsf-depot-loop | date_estimated |  | from |
| places.csv | place:bijou-viaduct | valid_from | 1895 | 1891-01/1895-07-17 |

Sources/notes/date_basis text was also updated (citation of the corrected event, what the date now rests on) for: boulder-1, canon-old-2, cm-1, cm-2, costilla-1, lasanimas-e, manitou-1, place:adams-crossing, place:atsf-depot-loop, place:bijou-viaduct, place:csi-power-house-1902, ruxton-1, union-1, west-1, west-h.

Why: west-1/west-h: Gazette 1890-06-20 says electric cars were to start 'some time next week', so regular electric service on the Colorado City line is a range from the following week to October 1890 (cars expected into Manitou by 1890-10-19), not 1890-06-18/19. manitou-1 keeps 1890-10 (CSPM) with the Gazette 1890-10-14 expectation cited. boulder-1/union-1: the 1906 items were a plan and a notice of intent to apply; in January 1909 the Boulder St route to the Printers Home was still to be built (Gazette 1909-01-28), work to begin about 1909-07-01, in use by 1917 (Cafky & Haney p.41); the 1906 loop at the home gate was reached by the old Nob Hill line on E Pikes Peak Ave (ppeast-2, removed 1909-09-23). place:atsf-depot-loop: the 1906 dates were a notice of intent; the loop was still planned on 1911-07-27; upper bound 1917 is a guess. place:bijou-viaduct: on 1891-01-06 the D&RG offered help only for a Huerfano St viaduct, so the Bijou viaduct opened between 1891-01 and 1895-07-17. No segment rested on a 1903 Roswell loop date (roswell-1..5 rest on the 1894-10 Gazette), so the W2 88 correction changes no segment. cm-1/cm-2 keep 1918-08-05 as the end of Colorado Midland operation; notes now say the section passed to the Midland Terminal. The eight 1921/1923 candidate segments were not touched.

## Wire-copy scan

media/local/work/verify/wire-suspects.csv lists 15 Gazette-sourced events whose text names another city. None is wire copy on its face: they are local items naming Denver interurbans, the Central Trust Co. of New York, the Atchison, Topeka & Santa Fe, or Cripple Creek district lines. One to decide: evt:22e08dcf (1903-01-12), a reprint from the Canon City Clipper about a Canon City street railway (scoped steam-other).

## Still unreachable, and how the owner could reach it

- Davis & Hennigar map, Nov 1895 (W1 46, 99): the CU Boulder Digital Library (cudl.colorado.edu) item page now serves a reCAPTCHA; open it in a browser, or ask the CU Map Library for a full-resolution scan.
- CDOT review of the 2005 Bennett trolley study (W1 44, 45): codot.gov review_trolley.pdf returns 404 at the cited and three variant paths; Wayback has only a 404 capture. Ask CDOT Region 2 or the Old Colorado City Historical Society for a copy.
- E. R. Warren 1889 map (W2 51): raremaps.com is behind a Cloudflare bot check; open the dealer page in a browser.
- Colorado Springs Gazette 1917 and 1932 are not on archive.org: the Santa Fe depot opening (W2 4) and the last car of 1932-04-30 (W2 2) need NewspaperArchive via PPLD or microfilm.
- Also not reached this run: the Clason 1906 map image (PPLD CONTENTdm returned 403), ICC Valuation volumes (not found on archive.org; rows rest on the WikiProject transcriptions), Street Railway Review 1902 p.108 (Google Books), the Giles 1903 directory PDF, Gazette OCR for 1887-11-02/03, June 1893 and March 1895 (no item found; images not read).

## Open questions raised by the run

- The 1906-06-13 event 'franchise granted; construction from 1906-06-20' (Nob Hill line over Kiowa, Boulder, Institute) was not in this queue; G2 235 shows the ordinance was only read June 4, amended June 12 and published for consideration, and the 1909 article treats the Boulder route as new. Re-read 1906-06-13/16.
- W2 rows 52, 53, 85, 86 take 'by 1892' as an event date (1892); left as they are (secondary only); austin-1..3 end in 1892 on that basis.
- G2 128: is the 'Pike's Peak Ry. and Casino Co.' the Manitou Electric Railway & Casino Co.?
- W2 43: the Westside Pioneer gives both 1931 and 1932 for the last car through Colorado City. W1 111: the Adams Crossing cut-back year is still not stated (probably Dec 1926).
- 'Main' St in the 1909 Printers Home route is taken to be today's Union Blvd; not confirmed.

## Checks after merging

build_segments: 86 streetcar segments, problems []. build_atlas: 305 events, errors 0. test_geometry_lint: self-test passes. check_model: 0 failures (route miles 1891 20.06, track miles 1891 25.37, 1903 track 37.57, PUC 1926 24.11, 1928 21.87, 1930 21.87; network islands none).

