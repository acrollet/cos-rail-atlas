# Economic context for Colorado Springs, El Paso County and Teller County, 1870-1975

## Overview

This note covers the price deflators, Cripple Creek gold output, and the El Paso County economic series that the passenger-rail history will need. The strongest result is the price index: the BLS CPI-U annual averages for 1913 to 1975, and a pre-1913 index compiled from BLS work. Both were read from fetched copies, so spot-checks against the PDFs are needed before publication. The two indexes use different bases (1982-84=100 and 1967=100) and should not be chained without a splice.

For gold, the Mint-return dollar table for 1891 to 1903 is read from USGS Bulletin 254. The annual figures for 1904 to 1960 were not found in any readable source. The Minerals Yearbook tables that should hold them are on a university host that blocked fetching during this run.

For El Paso County, the Colorado Motor Vehicle Division reports give county registrations for 1945 to 1947. These are the only county-level series found. Statewide registration totals from that source disagree with the FHWA series already in the dataset (see Conflicts). The state bank commissioner's 1939-40 report gives balances for one bank in Colorado Springs and one in El Paso County, plus a statewide abstract. These are not city or county totals.

Not found in readable form: Census of Manufactures figures for Colorado Springs, city-level occupations, El Paso and Colorado Springs assessed valuation, building permits, and Camp Carson strength by year. Two Census volumes and one Colorado report are image-only or too large to read, and are recorded as asset candidates for OCR.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1870 | Pre-1913 price index starts at 38 (1967=100, estimate) | https://www.minneapolisfed.org/about-us/monetary-policy/inflation-calculator/consumer-price-index-1800- | medium |
| 1891 | First Cripple Creek Mint return recorded at $449 (Mint figure; OCR of a ca.1900 table gives about $200,000 for the same year) | https://pubs.usgs.gov/bul/0254/report.pdf | low (conflict) |
| 1900 | Cripple Creek Mint return $18,073,539, peak of the 1891-1903 run; PP 138 gives $18,000,000 rounded | https://pubs.usgs.gov/bul/0254/report.pdf ; https://pubs.usgs.gov/pp/0138/report.pdf | medium |
| 1900 | Secondary page gives 878,167 troy oz for 1900, citing Henderson 1926 p.247 | https://westernmininghistory.com/library/80/page1 | low |
| 1903 | Cripple Creek 1891-1903 Mint total $124,415,022 | https://pubs.usgs.gov/bul/0254/report.pdf | high (as printed) |
| 1904 | USGS Bulletin 254 published | https://pubs.usgs.gov/bul/0254/report.pdf | high |
| 1913 | BLS CPI-U annual average 9.9 (1982-84=100), the base year of the post-1913 series | https://www.bls.gov/cpi/tables/supplemental-files/historical-cpi-u-202101.pdf | high |
| 1920 | CPI-U annual average 20.0, the 1913-1975 high before 1947 | https://www.bls.gov/cpi/tables/supplemental-files/historical-cpi-u-202101.pdf | high |
| 1939-06-30 | Colorado Savings Bank (Colorado Springs) individual deposits $754,212.67; Farmers State Bank of Calhan (El Paso County) $134,267.83 | https://spl.cde.state.co.us/artemis/regserials/reg21internet/reg21193940internet.pdf | medium (OCR) |
| 1941 | Colorado total registrations 375,511 (MV Division) vs 371,440 (FHWA MV-201) | https://spl.cde.state.co.us/artemis/revserials/rev31internet/rev31194647internet.pdf | medium (conflict) |
| 1942 | Camp Carson construction peak with nearly 11,500 workers (year not stated exactly) | https://home.army.mil/carson/units-tenants/us-army-garrison-fort-carson/fort-carson-history | medium |
| 1943 | Camp Carson maximum troop number 43,000 (CSPM) | https://www.cspm.org/?p=22124 | medium |
| 1943 | Nearly 9,000 Axis prisoners held at the Camp Carson internment camp, opened 1 January 1943 | https://home.army.mil/carson/units-tenants/us-army-garrison-fort-carson/fort-carson-history | medium |
| 1945 | El Paso County passenger registrations 17,032 (Table 14, p.31) | https://spl.cde.state.co.us/artemis/revserials/rev31internet/rev311945internet.pdf | medium (OCR) |
| 1945 | Camp Carson cumulative soldiers trained (WWII) 104,165 | https://www.cspm.org/?p=22124 | medium |
| 1946 | El Paso passenger registrations 18,957 (Table 23, p.40) | https://spl.cde.state.co.us/artemis/revserials/rev31internet/rev31194647internet.pdf | medium (OCR) |
| 1946 | Camp Carson military strength about 600 by April 1946 (Army; CSPM agrees) | https://home.army.mil/carson/units-tenants/us-army-garrison-fort-carson/fort-carson-history | medium |
| 1947 | El Paso passenger registrations 19,728 (Table 22, p.39) | https://spl.cde.state.co.us/artemis/revserials/rev31internet/rev31194647internet.pdf | medium (OCR) |
| 1947 | Colorado total registrations 443,435 (MV Division) vs 429,594 (FHWA MV-201) | https://spl.cde.state.co.us/artemis/revserials/rev31internet/rev31194647internet.pdf | medium (conflict) |
| 1956 | Camp Carson employed about 2,000 civilians, the largest single local contributor (CSPM) | https://www.cspm.org/?p=22124 | medium |
| 1958 | Cripple Creek cumulative production 19,088,000 oz through 1958 | https://pubs.usgs.gov/mr/24/report.pdf | high |
| 1975 | CPI-U annual average 53.8, last year of the 1913-1975 series | https://www.bls.gov/cpi/tables/supplemental-files/historical-cpi-u-202101.pdf | high |

## Entities

- **Consumer price indexes.** Two series. (a) BLS CPI-U all items, U.S. city average, annual averages 1913-1975, base 1982-84=100 (CSV series `cpi_u_annual_avg`, 63 rows). (b) Pre-1913 index, base 1967=100, 1870-1912 (CSV series `cpi_annual_avg_pre1913`, 43 rows). The Minneapolis Fed page says the pre-1913 values are estimates compiled by BLS from Rees (1890-1912) and Hoover (1851-1890). It does not cite Warren and Pearson. Sources: https://www.bls.gov/cpi/tables/supplemental-files/historical-cpi-u-202101.pdf ; https://www.minneapolisfed.org/about-us/monetary-policy/inflation-calculator/consumer-price-index-1800-
- **Cripple Creek district (gold).** Mint returns 1891-1903 in dollars, peak 1900 (CSV `gold_production_dollars`, 13 rows, plus the 1891-1903 total). Cumulative production 19,088,000 oz through 1958 (USGS MR-24). Sources: https://pubs.usgs.gov/bul/0254/report.pdf ; https://pubs.usgs.gov/mr/24/report.pdf ; the Teller County section of PP 138 (pp. 56-60) has no annual table. Source: https://pubs.usgs.gov/pp/0138/report.pdf
- **El Paso County motor vehicles.** Passenger, commercial and truck registrations for 1945 to 1947, fee receipts for 1945 to 1947, and Colorado statewide totals 1941 to 1947. Sources: https://spl.cde.state.co.us/artemis/revserials/rev31internet/rev311945internet.pdf ; https://spl.cde.state.co.us/artemis/revserials/rev31internet/rev31194647internet.pdf
- **Banks.** Colorado Savings Bank, Colorado Springs (only Colorado Springs bank with figures in the text); Farmers State Bank of Calhan (only El Paso County bank with figures in the text); statewide abstract of state-supervised banks. These are individual balances and an abstract, not city totals. Source: https://spl.cde.state.co.us/artemis/regserials/reg21internet/reg21193940internet.pdf
- **Camp Carson (Fort Carson).** Planned capacity about 30,000 (1941 ordinance, per CSPM); construction peak about 11,500 workers (1942); maximum troops 43,000 (1943, CSPM); about 9,000 POWs (1943); 104,165 trained (cumulative 1942-1945); about 600 (1946); about 2,000 civilians (1956). Sources: https://www.cspm.org/?p=22124 ; https://home.army.mil/carson/units-tenants/us-army-garrison-fort-carson/fort-carson-history . The 1965 (29,000 deployed) and 1973 (20,400 stationed) figures are already in the dataset from the army.mil article, so they were not added again.
- **Ent AFB and NORAD.** No sourced personnel or payroll figures found beyond the 1958 figure already in the dataset. Source checked: https://www.cspm.org/cos-150-story/ent-air-force-base/ (dates only).

## Conflicts and open questions

- **CPI base year labels.** BLS says 1982-84=100. The Minneapolis Fed 1913 page labels the same 9.9 value as 1983=100. The values agree; the base label does not. Use BLS.
- **CPI pre-1913 is an estimate.** The Minneapolis page says so. It is on a different base (1967=100) from the post-1913 series. Splice only with a documented overlap, which this run did not find.
- **Cripple Creek 1891.** Mint return $449 vs a garbled OCR table in DRMS doc 355291 that reads about $200,000. The OCR is too poor to settle this. The Mint figure is recorded.
- **Cripple Creek 1900.** The Mint dollar figure is $18,073,539. PP 138 says $18,000,000 (rounded). The secondary page gives 878,167 oz (citing Henderson p.247). These have not been reconciled, and the dollar and ounce figures are different measures. The ounce figure is recorded with a secondary-source flag.
- **Cumulative totals.** MR-24 gives 19,088,000 oz through 1958. A secondary page gives 19,100,867 oz through 1959 with no source. Only the MR-24 figure is recorded.
- **Statewide registrations.** The MV Division totals are higher than the FHWA MV-201 figures already in the dataset for every year checked: 1941 375,511 vs 371,440; 1944 340,276 vs 336,182; 1945 353,229 vs 348,209; 1946 402,549 vs 394,004; 1947 443,435 vs 429,594. Possible causes include different classes counted (for example, MV-201 may exclude some registrations) or transcription error. Not resolved; both are recorded.
- **El Paso trailers, 1945.** Table 14 gives 63 trailers, Table 26 gives 38, in the same report. Not recorded.
- **Camp Carson 1942 construction.** The 11,500 figure is undated within the 1942 construction period.
- **Scanned sources.** The MV Division and bank commissioner figures were read from OCR text summaries. Check against page images before use.
- **Gaps (desk).** Annual Cripple Creek figures 1904-1958: try the USGS Minerals Yearbook volumes via HathiTrust or archive.org full text, or Colorado Bureau of Mines reports. Colorado Springs Census of Manufactures (1929 Vol. 3 ch.3 needs OCR; 1947 Vol. 3 Part 1 not read). El Paso and Colorado Springs assessed valuation (Tax Commission reports at Hermes; Colorado Year Book exserial 211 fetch failed). Building permits (FRASER issue pages not opened). 1940 occupations (census.gov vol. 3 landing page seen but not opened). County registrations after 1947.
- **Gaps (legwork).** Colorado Springs city and county tax rolls and Camp Carson annual strength reports are probably in the PPLD, the Pioneers Museum, or Fort Carson's Army history office.

## Reconstruction notes

This series is deflator and context data, not drawings. It does not support building reconstructions. The useful outputs are the CPI series for converting dollar values in the rail history, the Cripple Creek production series for the mining traffic that drove the Short Line and Midland, and the county registration series for competition from motor transport in the 1940s. Asset candidates for OCR are listed in `assets/candidates/84-economic-context.jsonl`. These are the 1929 Census Vol. 3 ch.3 PDF (image-only), the 1947 Census Vol. 3 Part 1 PDF (44 MB), and the three Colorado state reports.
