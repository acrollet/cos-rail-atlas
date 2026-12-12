# Population, demand and context statistics (Phase 3, NN=31, area context-stats)

## Overview

This pass collected the numbers behind passenger rail's rise and fall in the Pikes Peak region. Every figure is in `research/data/31-population-and-demand.csv` with its source. The strongest series are the FHWA Colorado vehicle registrations (1900 to 1995), the 1919 Colorado PUC report (Colorado Springs & Interurban Railway ridership for 1917), and El Paso County census totals for 1960 and 1970 from a 1981 county profile. Most city population figures come from Wikipedia tables that cite the census without table references, so they are unverified. Two Wikipedia series for Colorado Springs match county totals and are recorded as disputed.

What the numbers show. The streetcar carried its peak load as the car arrived. The CS&IR reported 7,584,059 regular-fare passengers for 1917. Against a rounded 1910 city figure of about 32,000, that is roughly 230 rides per resident (my arithmetic, low-confidence denominator). Colorado registrations rose from 4,680 (1910) to 129,255 (1920) and 310,839 (1930), peaked at 310,945 in 1931, and fell to 289,071 in 1932, the year the last streetcar ran (medium confidence). A bus conversion had been proposed in 1926-27.

After the 1930s the region grew, but on the road and around the military. Camp Carson trained 104,165 soldiers in WWII; Ent AFB opened in 1951 and hosted NORAD from 1957. El Paso County grew from 143,742 (1960) to 235,972 (1970), while statewide registrations went from 924,459 to 1,442,478. Intercity trains lasted until 1971 (earlier research), when the county was still growing. Population and car ownership rose together; rail ridership did not follow. The tuberculosis health-seeker market, the one passenger trade tied to rail arrivals, has only claims here (one-third of the state's population in 1900; up to 60% by 1925), not counts. The Manitou & Pikes Peak cog railway, running since 1891, is the exception: 275,864 riders in 2014.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1863 | Colorado City census count of 300 people | https://www.cspm.org/?p=22013 | medium (count source not stated) |
| 1870 | Colorado City population 81 | https://www.cspm.org/?p=22013 | medium |
| 1860-1880 | Colorado state population 34,277 (1860), "very nearly 195,000" (1880) | https://census.gov/library/publications/1901/dec/vol-01-population.html | medium (OCR text) |
| 1880 | Manitou Springs population 422 (decennial table) | https://en.wikipedia.org/wiki/Manitou_Springs,_Colorado | medium |
| 1880 | Colorado Springs population 17,406 per Wikipedia; not verified against census | https://en.wikipedia.org/wiki/History_of_Colorado_Springs,_Colorado | low |
| 1885 | City buys 640 acres in North Cheyenne Canon | https://en.wikipedia.org/wiki/History_of_Colorado_Springs,_Colorado | low |
| 1890 | Colorado Springs 28,546 (Wikipedia); Manitou 1,439 | https://en.wikipedia.org/wiki/History_of_Colorado_Springs,_Colorado | low / medium |
| 1891-06-30 | Cog railway: first passenger train carries a choir to the summit | https://cograilway.com/about-us/cog-history | medium |
| 1900 | Colorado state population 539,700 (Table I OCR); text OCR reads 589,700 | https://www2.census.gov/library/publications/decennial/1900/volume-1/volume-1-p2.pdf | low (conflict) |
| 1900 | Cripple Creek 10,147; Victor 4,986; Manitou 1,303 | https://en.wikipedia.org/wiki/Cripple_Creek,_Colorado ; https://en.wikipedia.org/wiki/Victor,_Colorado ; https://en.wikipedia.org/wiki/Manitou_Springs,_Colorado | medium |
| 1909-1947 | Modern Woodmen Sanatorium: about 12,000 patients over its life | https://en.wikipedia.org/wiki/Tuberculosis_treatment_in_Colorado_Springs | medium |
| 1910 | Colorado registrations 4,680 (total) | https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf | high |
| 1910 | Colorado Springs about 32,000 (rounded) | https://en.wikipedia.org/wiki/History_of_Colorado_Springs,_Colorado | low |
| 1917 | CS&IR: 7,584,059 regular-fare passengers (year ended 1917-12-31 per table) | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191718internet.pdf | medium (OCR) |
| 1917-04 | Voters approve annexing Colorado City; effective 1917-06-10 | https://www.cspm.org/?p=22013 | medium |
| 1920 | Colorado registrations 129,255 | https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf | high |
| 1921 | Glockner 200 beds; Sunnyrest 45 beds (American Medical Directory) | https://en.wikipedia.org/wiki/Tuberculosis_treatment_in_Colorado_Springs | medium |
| 1925 | Registrations 241,095; claim that up to 60% of Colorado's population came for TB care | https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf ; https://exhibits.library.du.edu/librariespresents/exhibits/show/chasing-the-cure/chasing-the-cure/health-seekers-in-colorado | high / low |
| 1930 | Registrations 310,839; 1931 peak 310,945 | https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf | high |
| 1932 | Registrations fall to 289,071 | https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf | high |
| 1932-04-30 | Last CS&IR streetcar (from earlier research) | https://en.wikipedia.org/wiki/Colorado_Springs_and_Interurban_Railway | medium |
| 1942 | Camp Carson: facilities for 35,000 enlisted and nearly 2,000 officers | https://www.army.mil/article/72554/7_decades_of_growth__change | medium |
| 1945 | WWII training total 104,165 soldiers; POW peak 9,000 (Army) | https://www.army.mil/article/72554/7_decades_of_growth__change | medium |
| 1950 | Colorado registrations 564,210; Colorado Springs 45,472 (Wikipedia) | https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf ; https://en.wikipedia.org/wiki/History_of_Colorado_Springs,_Colorado | high / low |
| 1951-01-08 | Ent AFB opens | https://en.wikipedia.org/wiki/Ent_AFB | medium |
| 1957-09-12 | NORAD activated at Ent AFB | https://en.wikipedia.org/wiki/Ent_AFB | medium |
| 1958 | Ent AFB payroll $36,904,558 for 3,639 military and 1,222 civilian personnel and dependents | https://en.wikipedia.org/wiki/Ent_AFB | medium |
| 1960 | El Paso County 143,742; Colorado registrations 924,459 | https://dnrweblink.state.co.us/CWCB/0/doc/96272/Page26.aspx ; https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf | high |
| 1965-1967 | 29,000 Fort Carson soldiers deployed (Vietnam buildup) | https://www.army.mil/article/72554/7_decades_of_growth__change | medium |
| 1970 | El Paso County 235,972; Colorado registrations 1,442,478 | https://dnrweblink.state.co.us/CWCB/0/doc/96272/Page26.aspx ; https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf | high |
| 1973 | Fort Carson: 20,400 soldiers and 2,900 civilians | https://www.army.mil/article/72554/7_decades_of_growth__change | medium |
| 1976 | Cog railway: "about three million passengers" (cumulative, undated) | https://www.asme.org/wwwasmeorg/media/ResourceFiles/AboutASME/Who We Are/Engineering History/Landmarks/16-Manitou-and-Pikes-Peak-Cog-Railway.pdf | low |
| 1980 | El Paso County 333,100 (estimate, not census count); registrations 2,342,293 | https://dnrweblink.state.co.us/CWCB/0/doc/96272/Page26.aspx ; https://www.fhwa.dot.gov/ohim/Summary95/mv201.pdf | medium / high |
| 1988 | Banning Lewis Ranch annexation creates Cimarron Hills enclave (4,796 acres) | https://flycos.coloradosprings.gov/system/files/2024-05/2006_annexation_plan.pdf | medium |
| c.2006 | City covers about 194 square miles (121 developed) | https://flycos.coloradosprings.gov/system/files/2024-05/2006_annexation_plan.pdf | medium |
| 2014 | Pikes Peak: 614,091 visitors; 313,227 highway drivers; 275,864 cog riders | https://www.denvergazette.com/?p=108543 | medium |
| 2023 | Pikes Peak region visitation about 24.8 million | https://www.visitcos.com/media/press-releases/2023-pikes-peak-region-visitation-reaches-24-8m/ | medium |

## Entities

- **Colorado Springs & Interurban Railway (CS&IR).** 1917 ridership 7,584,059 regular-fare passengers; 8,685,991 total; passenger revenue $363,178.25; 24.74 main-line and 41.52 track miles; operating expenses $299,533.17. Source: https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191718internet.pdf (Table 4, p.161, OCR). The report's transmittal describes fiscal years ended November 30; the table says year ended December 31. Last run 1932-04-30 (earlier research). The 1911 peak figure is not found.
- **Manitou & Pikes Peak Railway (cog).** Operating since 1891. 2014 riders 275,864 (https://www.denvergazette.com/?p=108543). Cumulative about three million (undated, https://www.asme.org/wwwasmeorg/media/ResourceFiles/AboutASME/Who We Are/Engineering History/Landmarks/16-Manitou-and-Pikes-Peak-Cog-Railway.pdf). Operations were limited early on to the Halfway House Hotel (https://cograilway.com/about-us/cog-history).
- **Pikes Peak Highway.** Completed 1915 with a hill climb right after; placed in city care 1948 (https://www.pikes-peak.com/history-of-the-pikes-peak-highway/). Drivers 313,227 in 2014 (Gazette). No historic counts found.
- **Modern Woodmen Sanatorium.** About 12,000 patients 1909-1947; peak 180 people; 80 employees (https://en.wikipedia.org/wiki/Tuberculosis_treatment_in_Colorado_Springs, citing Gazette).
- **Glockner, Sunnyrest, Cragmor, Knob Hill Lodge, Star Ranch.** Bed and patient figures from the 1921 American Medical Directory via https://en.wikipedia.org/wiki/Tuberculosis_treatment_in_Colorado_Springs.
- **Camp Carson / Fort Carson.** WWII training 104,165; POW peak 9,000 (Army) vs 12,000 (Gazette, earlier note); 20,400 soldiers in 1973 (https://www.army.mil/article/72554/7_decades_of_growth__change).
- **Ent AFB.** Opened 1951-01-08; NORAD activated 1957-09-12; 1958 personnel 3,639 military and 1,222 civilian (https://en.wikipedia.org/wiki/Ent_AFB).
- **Peterson Field.** No personnel or population figure found in this pass.
- **Colorado City.** Annexed to Colorado Springs (vote April 1917; effective 1917-06-10). 1863 count 300; 1870 count 81 (https://www.cspm.org/?p=22013). No decennial figures after 1870 found.
- **Manitou Springs, Cripple Creek, Victor.** Decennial tables on Wikipedia (see CSV). Not verified against the census.

## Conflicts and open questions

1. **Colorado Springs 1960-1990.** Wikipedia's History article gives 143,742 (1960), 235,972 (1970), 309,524 (1980) and 397,014 (1990) for the city. The first two are El Paso County census totals (CWCB 1981, Table 4), and 397,014 is the 1990 county total (citypopulation.de). The 1980 city figure is unexplained. These rows are kept under `population_disputed` in the CSV.
2. **Colorado Springs 1880.** Wikipedia gives 17,406 for 1880 and a c.1879 estimate of 5,000-5,500. The census value has not been checked.
3. **Colorado state population 1900.** Table I OCR reads 539,700; narrative OCR reads 589,700. Check the scan.
4. **Colorado state population 1880.** "Very nearly 195,000" is approximate wording, not a count.
5. **Cripple Creek gold-rush population.** Wikipedia gives 5,000 (1892) and 35,000 in town (1894-1902), both unsourced. The 1900 census table gives 10,147 for the town.
6. **Victor peak.** An unsourced claim of about 18,000 around 1900 conflicts with the 1900 census figure of 4,986. A separate claim of 8,000 in 1894 is cited to a city history page.
7. **Camp Carson POWs.** Army: capacity 12,000, peak 9,000. Earlier Gazette-based note: 12,000 peak.
8. **CS&IR fiscal period.** The table says year ended December 31, 1917; the transmittal says fiscal years ended November 30.
9. **Tuberculosis claims.** One-third of the state's population (1900) and up to 60% (1925) are historians' or exhibit claims. They are not counts and use different methods.
10. **Colorado Springs 1950.** 45,472 from Wikipedia; no primary census check.

### Still missing (ranked by value for the rail story)

- **Primary census counts** for Colorado Springs 1870-1950, Colorado City 1880-1910, and Manitou, Cripple Creek and Victor decennially. The census.gov PDFs were the target, but the fetches returned empty or landing pages (see catalog population-0004 to 0007). The state CSV (population-0008) is the best machine-readable route and needs a non-binary read.
- **Colorado Springs 1980 and 1990 city counts** (the 1980 census city figure is not in any source read).
- **Ridership before and after 1917.** No count for the CS&IR before 1917 or after it. The 1911 peak number is still missing. No passenger counts for the Colorado Midland, the Short Line, the Midland Terminal, or the D&RG Manitou branch. The ICC valuation volumes (earlier research) would be the place to look.
- **Cog railway annual riders** before 2014. No year-by-year series found. The cumulative "three million" is undated.
- **Pikes Peak Highway and Garden of the Gods visitor counts** before 2014. The Garden of the Gods figures were not read.
- **Health-seeker counts** from the Colorado State Board of Health or the 1900/1910 censuses (special tabulations of sanatorium patients). Only anecdotes found.
- **Peterson Field** and **NORAD** personnel series (only Ent's 1958 figure found).
- **Annexation acreage by year.** The city's area is available for 2006 only (about 194 square miles).
- **Colorado registration check.** The Colorado rows come from a WebFetch extraction of the FHWA scan, checked in two passes. A person should check at least one value (for example 1930, 310,839) against the scan.

## Reconstruction notes

Population and registration series are not spatial, but they set the scale for any visual piece. Annexation years (Colorado City, 1917; Roswell, 1880; North End and Wood Avenue by 1912; several divisions 1960-1970) matter when a map of city limits by decade is drawn. No acreage by year was found. The 1900 Sanborn set and USGS quadrangles (other research files) should be used for footprints. The military installations (Camp Carson from 1942, Ent AFB from 1951, Peterson) are outside the streetcar and rail maps, but they are the largest reason for the post-1940 population jump.


## Review note (2026-12-12)

The Colorado Springs city series in `data/31-population-and-demand.csv` comes from Wikipedia and is **not reliable**. The 1880 (17,406) and 1890 (28,546) values look like county totals, and the 1960 to 1990 values are El Paso County totals (the agent flagged these as `population_disputed`). Don't use these rows. The State Demography Office's historical census CSV (asset `sdo-historical-census-csv`) will replace them once downloaded.

**Replaced (2026-12-12).** Census counts from the State Demography Office CSV are now in `data/38-census-municipal.csv`: Colorado Springs, Colorado City, Manitou Springs, Cripple Creek, Victor, El Paso County and Teller County, 1870–2020. Colorado Springs: 4,226 (1880), 11,140 (1890), 21,085 (1900), 29,078 (1910), 30,105 (1920), 33,237 (1930), 36,789 (1940), 45,472 (1950), 70,194 (1960), 135,517 (1970). Use these, and ignore the Wikipedia-derived `population` and `population_disputed` rows for Colorado Springs in `data/31`. The figures show the city barely grew from 1910 to 1940 (+27% in 30 years), the period when streetcar ridership peaked and the system collapsed, before the postwar military boom.
