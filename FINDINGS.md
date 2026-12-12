# Phase 1 findings (2026-12-12)

Eight research agents (Claude Haiku), one per area, catalogued **279 sources, which merged to 210 unique records**, and **322 dated timeline events**. Everything is metadata and URLs; no media has been downloaded.

## Scope established

- **Start:** the Denver & Rio Grande's narrow-gauge line reached Colorado Springs in late October 1871. The Pioneers Museum gives the first train as 1871-10-27; that rests on one source.
- **End:** the last regularly scheduled passenger trains were the **Santa Fe's Denver–La Junta and Denver–Kansas City trains, which ended when Amtrak began on 1971-05-01**. The year is confirmed by two independent sources; the exact final train and date still need a primary source. Amtrak has never served the city.
- **Final runs, other services:**

| Service | Last run | Confidence |
|---|---|---|
| CS&IR streetcars | 1932-04-30 | high (some sources say 1930) |
| Colorado Midland | about 1918–1921 | medium |
| Short Line excursions | 1920 | medium |
| Midland Terminal passenger service | 1949 | medium |
| Rock Island Rocky Mountain Rocket | 1966-10-15 | high |
| D&RGW Royal Gorge | 1967-07-27 | high |
| Texas Zephyr | 1967-09 | medium |
| Manitou Incline | 1989 or 1990 | conflict |

- **Context only, not Colorado Springs service:** the Pikes Peak cog railway in Manitou Springs still runs today.

## Usage tiers

| Area | Records | include | with permission | reference-only | unknown |
|---|---|---|---|---|---|
| ephemera (timetables, maps, film) | 53 | 9 | 2 | 26 | 16 |
| archives | 34 | 4 | 10 | 17 | 3 |
| context (people, city) | 25 | 2 | 2 | 20 | 1 |
| cog and inclines | 22 | 2 | 3 | 14 | 3 |
| mountain railroads | 21 | 1 | 3 | 13 | 4 |
| infrastructure | 20 | 3 | 1 | 12 | 4 |
| streetcars | 19 | 2 | 6 | 8 | 3 |
| intercity | 16 | 0 | 3 | 11 | 2 |
| **Total** | **210** | **23** | **30** | **121** | **36** |

Most reference-only records are secondary text (Wikipedia, Gazette, books). They matter for the history but are not images to reproduce. `catalog/rights-review.csv` flags 69 records: 36 with no tier, 29 with no credit line, and 4 dated before 1931 that may be public domain.

**Rights pattern.** The Library of Congress (Sanborns, Detroit Publishing), USGS and NPS National Register nominations are free to use. Denver Public Library and PPLD photos usually carry "copyright not evaluated" or educational-use labels and need permission for publication, even when the image is 120+ years old. Plan on a permissions request to each of DPL, PPLD and the Pioneers Museum, rather than item-by-item.

## Most valuable for reconstruction

- **Sanborn fire-insurance maps:** Colorado Springs, Oct 1900 (28 sheets, CU Boulder), and Colorado City, 1892 and 1902 (Library of Congress). These give building footprints, track and depot positions, and car barns. The LOC holds editions from 1883 to 1962 that haven't been opened yet.
- **National Register nominations:**
  - The Santa Fe depot: its 1916 architect's drawings are held at PPLD.
  - The Short Line: mileposts, tunnel lengths, elevations and trestle dimensions.
- **Dated photos:**
  - D&RG depot, c.1890 (Pioneers Museum) and 1892–1901 (DPL P-1891)
  - CS&I car 71 at Stratton Park, 1902–10, McClure
  - Streetcar switch at Pikes Peak & Tejon with the Antlers behind it, 1906
  - Cog depot, 1890s, W.H. Jackson
  - LOC Detroit Publishing views
- **Timetables:** D&RG employee timetables for 1889, 1891 and 1899 (published, so public domain). Also the 1901 Century Chest at Colorado College, which holds six printed timetables and a Santa Fe depot photo.
- **Film:** Rocky Mountain Railroad Club reels at the American Heritage Center, University of Wyoming, labeled Colorado Springs and Manitou. In-person viewing only.

## Biggest gaps (next steps)

1. **Newspapers:** Colorado Historic Newspapers blocked automated access. Searching it by hand, or with PPLD's NewsFinder index, is the way to find the first and last runs and closure coverage.
2. **No streetcar route maps by year** and no car roster above car 59. The best sources are the Cafky & Haney book *Pikes Peak Trolleys* (revised 2025) and the Pikes Peak Trolley Museum.
3. **No ridership or fare data** for any mode.
4. **Depot locations not established:** the Colorado Springs depots of the Colorado Midland and the Short Line, plus the streetcar waiting stations and car barns. The Sanborn sheets should fill this in.
5. **No HABS/HAER record** turned up for any Colorado Springs station or yard.
6. **Historic aerial photos** (USGS EarthExplorer, 1930s–60s) are unchecked. They're the main source for the post-1932 era.

## Unresolved conflicts (details in each research file)

- Year Santa Fe depot opened: 1917 or 1918
- Last trolley: 1930 or 1932. 1932 is better supported.
- Year the Interurban (CS&I) name was adopted: 1901 or 1902
- Car 59: National Register or State Register listing
- Manitou Incline closure: 1989 or 1990
- When Penrose took over the cog railway: 1925 or 1938
- Start of the Midland's Wildflower Excursions: 1887 or 1907
- End of the Colorado Eagle: 1966 or 1971
- Opening of Stratton Park: June 6, 1901, with Sousa (Wikipedia) or June 12, 1902 (the city)

## In-person research list (Colorado Springs and Denver)

- PPLD Special Collections (Penrose Library): the 1916 Santa Fe depot drawings, the photo archive, and the NewsFinder index
- Colorado Springs Pioneers Museum archives
- Pikes Peak Trolley Museum: rosters, cars 48 and 59
- Colorado College, Tutt Library: the 1901 Century Chest
- DPL Western History, and the History Colorado Hart Research Library (Denver)
- Colorado Railroad Museum library (Golden)

---

# Phase 2: gap-filling and assets (2026-12-12)

Six more agents filled the gaps (research files `11` to `16`). I also used the built-in browser to find direct file links on sites whose pages hide them. That brings the catalog to **342 unique sources** and **443 timeline events**, plus **151 downloadable assets** in `assets/manifest.jsonl`: **113 confirmed public domain** (they will be committed) and **38 local-only**.

| Source | Files | Basis | Goes to |
|---|---|---|---|
| LOC Sanborn sheets: Colorado Springs 1900 set, Colorado City, Manitou | 62 JP2 | LOC "free to use and reuse" | `media/public/sanborn` |
| USGS historical topographic quadrangles, Colorado Springs 1893–1981 | 24 GeoPDF | US federal work | `media/public/maps` |
| 1895 Davis & Hennigar map with streetcar lines (CU Boulder) | 1 | published 1895; holder: NoC-US | `media/public/maps` |
| Plates from pre-1931 books: Around the Circle 1892, Colorado Outings 1898, Crest of the Continent 1887, Land of Enchantment 1909 (Project Gutenberg) | 19 | published before 1931 | `media/public/pd-images` |
| Colorado PUC annual reports 1916 and 1919 (CS&IR ridership and mileage) | 2 PDF | published before 1931 | `media/public/streetcars` |
| DPL photos: streetcars, depots, cog railway, Short Line, Midland Terminal | 21 screen-res | CNE (copyright not evaluated) | `media/local` |
| PPLD photos and postcards | 3 | no statement | `media/local` |
| Later PUC reports, trade press volumes, city directories | ~11 | date or publication not confirmed | `media/local` |

## Resolved or narrowed

| Question | Answer | Confidence | Basis |
|---|---|---|---|
| CS&IR name | August 1902 | medium | Gazette headline "Now called Interurban", 1902-08-17, via the PPLD index |
| Last streetcar | 1932-04-30 | medium | A 1926–27 bus application (cancelled Nov 1927) explains the earlier "bus switch" claims |
| CS&IR in 1917 | 24.74 main-line miles, 41.52 total track miles; 7.58 million regular-fare passengers; $363K passenger revenue | — | PUC 1919 report, Table 4 |
| CS&IR in Jan 1930 | 22.40 single-track miles | — | PUC 1928–30 report |
| Manitou Incline | Last passengers carried 1989; railway formally ended 1990 | — | Both dates are correct for different events |
| Midland Terminal last passenger train | 1949-02-18 | — | A club excursion ran 1949-02-06 |
| Colorado Midland ended service | 1918-08-03 | medium | — |

## Still open

- **Santa Fe depot opening (1917 vs 1918).** Needs Gazette pages from Sept 1917 to Mar 1918.
- **Rock Island Rocket end (1966-10-15 vs 1966-11-15).** The second date is the ICC effective date.
- **Last Santa Fe trains, Apr 30–May 1, 1971.** Sources disagree on train numbers: 9, 10, 13 and 14 versus 191. Needs Gazette pages and the Trains "Last Runs Before Amtrak" gallery.
- **Locations of the Colorado Springs depots** of the Colorado Midland, Short Line and Midland Terminal, and of the 1871 D&RG depot. The Sanborn sheets should show these; no one has viewed them yet.
- **Streetcar data.** No route map after 1895, and no car roster beyond cars 46–59, 71 and 135.
- **Historic aerial photos (1930s–60s).** Still unchecked.
- **Manitou and Pikes Peak USGS quads.** The USGS API timed out; query it again.

## Download note

The archive hosts are blocked by this account's network allowlist, both in the cloud workspace and in the sandboxed shell on the Mac. So `scripts/fetch_assets.py` is run by hand on the Mac. It uses curl, waits 2 seconds between requests to each host, and resumes where it left off.

## Later phases (pointer)
The sections above date from phases 1–2. Later results are in:
- `research/interp/streetcar-line-chronology.md`: line-by-line streetcar dates, plus resolved conflicts (e.g. the two power houses, settled from the 1907 Sanborn sheets 61/63).
- `research/interp/1909-streetcar-network.md`: the network as drawn in 1909.
- `GAPS.md`: per-phase results and the remaining gaps.
- `research/data/DICTIONARY.md`: all numeric series (ridership 1901, 1918–29; finances 1896–99; fleet and track; population; CPI; tourism).
