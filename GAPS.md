# Gaps audit (2026-12-12)

This is a short list of what the collection still lacks before interpretation can start. Each gap comes with how to close it. Desk tasks are marked [desk]; tasks that need a visit, a request or payment are marked [legwork], with details in LEGWORK.md.

## Numbers
- **CS&IR ridership, 1902–1916 and 1930–32.** We have the 1901 figure (1902 Census) and 1918–29 (PUC). Close it with the PUC reports for 1930–32 [legwork], the ICC/Census street-railway volumes of 1907, 1912 and 1917 (only 1902 is online) [desk, HathiTrust search], and the company annual reports at the Pioneers Museum [legwork].
- **Steam-road passenger counts by station.** The ICC Statistics of Railways give figures for the whole road only, and nothing has been extracted for Colorado Springs. A per-station count probably exists only in railroad records (DPL Western History, CRRM) [legwork].
- **Census 1907–1932 street-railway special reports.** Only 1902 is digitized and extracted [desk].

## Maps and drawings
- **Streetcar route maps after 1895.** We have the 1895 map and route lists, but no dated system map for 1905–1932 [legwork: PPLD, Pioneers Museum].
- **Sanborn 1917 and 1922.** These editions are not on LOC [legwork: PPLD, ProQuest via library].
- **ICC valuation maps (NARA RG 134)** for D&RG, Midland, Santa Fe, CRI&P and M&PP, about 1917–19 [legwork: NARA request].
- **Car drawings.** We have drawings for Birney 135 and generic car types, but none for the CS&IR cars beyond those or for cars 48 and 59; the car roster above no. 59 is incomplete [legwork: Trolley Museum, Fort Collins Birney 21].
- **Aerial photography 1936–70 and lidar.** USGS EarthExplorer and NAIP/3DEP have not been searched yet [desk].

## Images
- **Thin decades.** Photo coverage for 1910–40 is thin, as are the Colorado City, Broadmoor, Roswell, Knob Hill and Ivywild lines and Manitou Incline photos before 1980 [desk: further DPL and PPLD searches; legwork: Pioneers Museum].
- **Rights.** About 440 catalog items are flagged as "copyright not evaluated" or unknown, so they stay local. Each needs a rights decision before publication [desk triage, then permission requests].

## Narrative and events
- **Newspapers for key dates.** Gazette and Telegraph coverage is missing for the Santa Fe depot (1917), the end of the streetcars (1932), the end of Rio Grande passenger service (1966) and the last Santa Fe train (30 Apr 1971) [legwork: PPLD microfilm and paywalled archives].
- **Short Line excursion end date and the details of the last Santa Fe train** (consist, crew, ridership) are unconfirmed [desk and legwork].
- **People.** Almost no sources cover labor, Black and Hispanic railroad and streetcar workers, or Camp Carson troop trains (WWII) [desk: union and Census records; legwork: Pioneers Museum oral histories, Fort Carson museum].

## Phase 7 results (2026-12-12)
- Ridership: still open. The 1912 and 1917 Census volumes are now in the repo, but they report by state and class, not by company. The 1917 volume confirms which class Colorado Springs & Interurban was in and lists the Mount Manitou Park & Incline Ry. as an electric railway. No 1930–32 PUC report exists online. The next desk try is McGraw Electric Railway Manual, Moody's, and the Electric Railway Journal (archive.org). See research/71.
- Aerials/lidar: USGS 3DEP "CO_Eastern_ElPaso_2018" QL2 lidar (LAS plus a 2-ft DEM, rail class included). The 1962 aerial index sheets and the RG 145 list are catalogued. EarthExplorer frame IDs need a manual search (login). See research/72.
- Photos: 12 new DPL photos (local, CNE), including 1953 M&PP excursions, Santa Fe and Rio Grande diesels from 1962–70, and the Midland Terminal in 1947. Branch lines, the pre-1980 Incline and the last 1971 train are still missing online. See research/73.

## Phase 8 results (timetables, ridership, economics, tourism)
- New data: 1,283 values in 357 series (research/data/all-series.csv).
  - Streetcar company finances for 1896–99, plus track miles and car counts for 1899–1905 (data/86, from the street-railway manuals).
  - CPI-U 1913–75 for deflating dollar figures, plus a pre-1913 index. The two use different bases, so don't chain them.
  - Cripple Creek gold output 1891–1903; El Paso County car registrations 1945–47.
  - State tourism estimates for 1924, NPS visitor counts 1908–40, and sanatorium figures 1906–47 (data/84, data/85).
  - Fares: the 1917–18 CS&I average fare and free transfers, plus cog fare notes (data/82). Station train lists for 1942/1956/1971 (data/81).
- Still open:
  - CS&I ridership for 1902–16 and 1930–32. The McGraw manuals carry no ridership after 1903, and the PUC reports for 1909–16 have no street-railway statistics table.
  - Streetcar headways and first/last car times.
  - Cog, Incline and summit visitor counts.
  - Pikes Peak visitor numbers before 1975.
  - Cripple Creek gold output 1904–58.
  - Colorado Springs manufacturing, assessed valuation and building permits.
  - Official Guide page runs by railroad.
- Likely sources for those: Pioneers Museum company records, Chamber of Commerce reports, Gazette annual reviews, and the Minerals Yearbook (U. Wisconsin digital collections).

## Phase 9 results (track maps)
- research/track-events/all-track-events.csv: 97 dated segment events (opened, extended, abandoned, shown on map) for the streetcars and the railroads.
- Streetcars: the 1909 Benford-Bryan bird's-eye (public) draws the trolley lines and is the best online snapshot. The 1917 PUC decisions date the east-side route changes, and the Roswell loop was discontinued on 15 Jan 1925. The SRJ 1903 article gives route lengths and plans of the plant, car houses and shops. Still missing:
  - double-track dates;
  - dated routes for the North Tejon, Spruce/Walnut and Broadmoor lines;
  - the 1919 CS&I system map (Pioneers Museum or PPLD);
  - a full-resolution scan of the 1895 Davis & Hennigar map (CU);
  - the 1906 Clason map;
  - newspapers (the Colorado Historic Newspapers site blocks automated fetching; search it by hand).
- Railroads: NARA RG 134 valuation NAIDs are in research/93; they need a request. The 1900 Waggener Short Line map is at Yale. Open conflicts: the D&RG Manitou branch opening (1880 vs 1882) and the last Midland Terminal passenger train (6 vs 20 Feb 1949).

## Phase 10 results (timetables and photos deep search)
- Timetables:
  - D&RG system timetable, Dec 1909 (public, with OCR).
  - 34 drgw.net Rio Grande timetables and about 28 american-rails.com Official Guide pages; 21 of these are dated before 1931.
  - Official Guides for 1945 (1,434 pp.) and Feb 1952, kept locally; the rough page map is in the manifest notes.
  - Royal Gorge 1957 Colorado Springs times, and the Missouri Pacific July 1944 Colorado Eagle schedule.
- Still missing: any timetable for the Short Line, the cog railway or the Colorado Midland with times; streetcar headways after 1903.
- Photos:
  - LOC cog-railway and Short Line views (public).
  - 27 PPLD items, title only, marked "In Copyright – Educational Use" where checked.
  - Denver Public Library: 150 more photos were resolved slowly (with the owner's approval) and downloaded locally (research/harvest/dpl-2026-12-12.json; assets/candidates/106). All are marked "copyright not evaluated", so they stay local.

## Phase 11 results (decline years, voices)
- Discontinuance cases (research/111, data/111, 60 values):
  - The Rio Grande Prospector (ICC Finance Docket 24404, approved 15 May 1967).
  - The Rock Island Rocket ICC order of 11 Oct 1966, with route-wide passengers per trip and about $433k a year in losses.
  - Royal Gorge losses 1962–67. This was a Colorado PUC case, not an ICC one.
  - Not yet found: the dockets for the 1971 Santa Fe, the C&S, and the 1949 Midland Terminal. No ridership specific to Colorado Springs yet.
  - The ICC Reports (2nd series) for 1958–71 aren't on the Internet Archive. HathiTrust has them, but it puts up a bot challenge, so search it by hand or use a law library. The Rocket's final run date (15 vs 16 Oct 1966) is unresolved.
- Oral histories (research/112):
  - First-person accounts: Midland Terminal foreman Sherbak (1947–49), and cog conductor Art Crawford (1990s, plus secondhand stories of his grandfather, a 1907–08 motorman).
  - No interviews with streetcar, cog, Incline or troop-train people were found online; ask the Pioneers Museum and PPLD (see USER-TODO).
  - PPLD films on the Internet Archive are catalogued in catalog/113.
- City directories (research/directories) give the CS&I power house as "n e cor Moreno ave and Tejon" (1907) and company officers and offices each year, but no route lists.

## Goal-run results (2026-12-12, see docs/STATUS.md)
- **Network length checks.**
  - The PUC "miles of road operated" figures (1921–30) are in. The model tracks their changes but runs about 2.8 mi high every year.
  - In 1903 the model gives 25.8 route / 29 track miles against SRJ's 39 track miles.
  - In 1895 it gives 16.6 route miles against "22 miles".
  - Likely missing: the 1890s Cheyenne Cañon line, the Boulevard Park/Ivywild line, the Austin Bluffs right of way beyond Yampa St, double track and sidings.
  - Likely overstated in the 1920s: one or more of nevada-s1, oak-1, elpaso-2, spruce-1.
  - [desk: Sanborn sheets; legwork: Pioneers Museum system maps]
- **Route detail that the sources leave open.**
  - Pre-1902 Broadmoor and cañon routes.
  - Knob Hill routing after 1917 (PUC Decision 120 vs Cafky & Haney p.41).
  - Fontanero between Tejon and Weber after 1917 (p.41 vs PUC Decision 121).
  - Central loop extent (SRJ 1903: one block; 1917 map: Cascade to Nevada).
  - All are recorded in atlas/claims.csv.
- **Steam lines.**
  - Geometry for abandoned lines follows modern roads on the old grades, checked against the 1909 topo.
  - The Colorado & Southern route into town is not established.
  - The Santa Fe's in-town line is only roughly placed.
  - [desk: NARA RG 134 valuation maps]
- **Depots.** Building-level positions wait on Sanborn sheets 57 (properly), 77–78, 99, 107, 112, 37.

## Data values without a source URL (GOAL-2 D1, 2026-12-13)

All 35 come from printed books or periodicals photographed at the Penrose Library on 2026-12-12. None is online, so there is no URL to give; each row cites the book, page and photo number in `source_page_or_table`, and the photos are catalogued under the ids below (`catalog/120-penrose-field.jsonl`). Closing this would need an online copy of the same pages, which does not exist for these titles.

| Source | Values | Series (file, rows) |
|---|---|---|
| Cafky & Haney 1983 (field photos; catalog id field-cafky-haney-1983) | 27 | automobiles_registered (2); cs_bus_co_new_buses (1); csi_car_receipts_aug (1); csi_car_receipts_feb (1); csi_car_receipts_jul_sep (1); csi_city_property_tax (1); csi_deficit (3); csi_fare_base (1); csi_purchase_offer_price (1); horses_owned (1); streetcar_cars_owned (1); streetcar_headway_broadmoor (1); streetcar_headway_cheyenne_canon (1); streetcar_headway_institute_st (1); streetcar_headway_knob_hill (1); streetcar_headway_north_tejon (1); streetcar_headway_peak_manitou (1); streetcar_headway_prospect_lake (1); streetcar_headway_spruce_st (1); streetcar_headway_wahsatch (1); streetcar_motor_cars (2); streetcar_trail_cars (2) — 120-penrose-field.csv |
| Lewis, Railroads of the Pikes Peak Region (field photos; field-lewis-pikes-peak-railroads) | 1 | csrt_track_miles (1) — 120-penrose-field.csv |
| Official Guide, Nov 1939 (field photos; field-official-guide-1939-11) | 7 | daily_passenger_trains_each_way_at_cos (4); manitou_branch_passenger_service (1); train_time_denver_to_cos_minutes (2) — 115-timetable-extract.csv |

## 1920s network length against the PUC (GOAL-2 A2, 2026-12-13)

PUC "miles of road operated (single track)", Colorado Springs & Interurban, against the model's route miles (`python3 gis/route_length.py`; updated 2026-12-13 after the street-geometry fix, which removed about 1.3 mi of doubled-back centreline from manitou-1, ppeast-1a and ehuerfano-1):

| Date | PUC | Model | Difference |
|---|---|---|---|
| 1921-12-31 | 24.92 | 28.63 | +14.9% |
| 1923-12-31 | 25.02 | 28.37 | +13.4% |
| 1926-01-01 | 24.56 | 23.82 | −3.0% |
| 1928-01-01 | 22.46 | 21.58 | −3.9% |
| 1930-01-01 | 22.40 | 21.58 | −3.7% |

What was established:
- "Road operated (single track)" is first-track mileage of road in operation (PUC biennial report headings, `media/local/work/puc/`). The Manitou Electric Railway (0.70 mi) is listed separately and is excluded from the model's count.
- **Electric Railway Journal 65:23 (1925-06-06) p.885** (public domain; page-checked) maps the five car routes as operated in June 1925. Eight modelled segments are on no route, and now end "by 1925-06-06". With them out, 1926–30 agree within 4%.
- The Wahsatch route closed in March 1926 (Cafky & Haney p.42), which is the PUC's 2.10-mile drop between 1926 and 1928.
- The Knob Hill line moved from Platte Ave to Boulder St in 1921 (Cafky & Haney p.42).
- The Cemetery line (Cimarron and Hancock) was still operated in 1918–25, though the Nov 1917 map draws it abandoned (claims.csv).

Why 1921 and 1923 still fail: the same eight segments are in the model until June 1925, because no source dates their end earlier. The PUC totals change by only 0.10 mi from 1921 to 1923 and by 0.46 mi across the Roswell closure, which suggests they were already out of operation in 1921; but that inference comes from the total itself, and GOAL-2 forbids moving a date to fit the number.

| Segment | Miles | Confidence | Evidence it ran in the 1920s | Evidence against | Model 1921 if it ended before 1921 |
|---|---|---|---|---|---|
| nevada-s1 (S Nevada, Las Animas–Cheyenne Rd) | 1.13 | low | 1901 franchise; none later | Not on a 1925 route; the 1932 map draws it abandoned | |
| elpaso-2 (S El Paso, Colorado Ave–Fountain) | 0.75 | low | 1909 bird's-eye only | Not on a 1925 route (only the Costilla–Cimarron block, now elpaso-5) | |
| pinegrove-1 (Pine Grove Ave) | 0.48 | low | Built 1910; on the 1917 and 1932 maps as track | No 1925 route links Broadmoor and Stratton Park | |
| oak-1 (Oak Ave) | 0.37 | low | 1891 plat; track on the 1917 and 1932 maps | Not on a 1925 route | |
| kiowa-2 (Kiowa, El Paso–Institute) | 0.26 | high (opening) | Opened 1910 | Institute cars use Pikes Peak Ave from 1917 (p.41) and in 1925 | |
| platte-1 (Platte, Wahsatch–El Paso) | 0.26 | medium | 1909 bird's-eye | Not on a 1925 route | |
| mesa-1 (Mesa Ave) | 0.23 | low | Built 1910; track on 1917 and 1932 maps | As pinegrove-1 | |
| lasanimas-e (Las Animas, Tejon–Nevada) | 0.09 | low | 1901 franchise | Not on a 1925 route | |
| **All eight** | **3.58** | | | | **25.05 (+0.5%); 1923: 24.79 (−0.9%)** |

Also small: on 1921-12-31 both platte-2 (ends "1921") and boulder-0 (from "1921") count, because both dates are year-precision (+0.3 mi).

What would close it: a dated source for any of these closures before 1922: a PUC abandonment order (none found in the 1917–30 reports), a 1918–21 route map or timetable, or Gazette/Telegraph coverage after 1915 (not online).
