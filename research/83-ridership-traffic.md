# Ridership and traffic, Colorado Springs rail, 1871-1971 (Phase 8, NN=83)

## Overview

This pass aimed to fill the annual passenger figures that are missing from all-series.csv: the Colorado Springs & Interurban Railway (CS&IR) for 1902-1916 and 1930-1932, the cog railway and Manitou Incline, the Colorado Midland and Midland Terminal, and the steam roads serving the city. No new annual passenger figure for any of these was read. The Colorado State Library's PUC and Railroad Commission volumes for 1907, 1909/11, 1911/13, 1913/14 and 1914/16 were checked through summaries of the PDF text. None gave a CS&IR passenger row. The 1913/14 volume has statistical tables on pp. 180-211 that the OCR renders as garbled text, so they are not readable from the text layer. The state directory lists no PUC volume after the 1928/30 report, so CS&IR 1930-1932 figures are not in that series.

The only numbers added are two fares from a 1911-1913 informal complaint: the cog summit fare at $5 regular and $1.65 excursion. Both are low confidence and are in the CSV. The cog railway, the Manitou Incline and the steam-road sources read here give no per-year passenger counts. Their dates are in the timeline: scheduled Midland passenger service ended in 1931 by one account, the Rock Island Rocket was discontinued on 15 October 1966, the Rio Grande's Royal Gorge in 1967, and the Santa Fe's trains in 1971.

Remaining routes to figures are the Electric Railway Journal annual statistics (an archive.org copy of vol. 47 is catalogued but unread), two manual PDFs that failed to load, and company reports at the Pioneers Museum and PPLD Special Collections.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1907 | State Railroad Commission first annual report read in summary. No CS&IR or Manitou passenger statistics found in the text read (about 117,000 characters). | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71190709internet.pdf | medium (summary read; not checked visually) |
| 1907 | Manitou Incline construction began, to support a hydroelectric plant and waterline. | https://www.visitcos.com/things-to-do/outdoors/manitou-incline/history | medium (tourism site) |
| 1909-1911 | Second biennial report read in summary. Steam-road cases; no CS&IR passenger rows. Pages after about 300,000 characters (of 382,887) were not read. | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71190911internet.pdf | low (partial read) |
| 1911 | Informal complaint No. 57 (about printed p. 78) in the 1911-1913 report: cash fares from Manitou to the Pikes Peak summit. Regular fare $5; excursion rate $1.65. No counts. | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191113internet.pdf | low (summary of OCR; verify on scan) |
| 1911-1913 | Third biennial report read in summary. Steam-road cases; no CS&IR passenger rows. Pages after about 300,000 characters (of 372,854) not read. | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191113internet.pdf | low (partial read) |
| 1913-1914 | Statistical tables on pp. 180-211 exist but OCR is garbled. Named companies not legible. Recapitulation (p. 212) lists Colorado Springs & Cripple Creek District Ry. at 74.25 miles, steam, no passengers. | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191314internet.pdf | medium (location confirmed; content not readable) |
| 1914-1916 | Second and third annual reports. The utility list (about p. 166) names CS&IR and Manitou Electric Railway & Casino Co. under Electric Railways; no statistics table found. | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191416internet.pdf | medium |
| 1917 | CS&IR passengers (Table 4, p. 161) already in all-series.csv from Phase 2 (7,584,059 regular fare; 8,685,991 total). Not re-entered. | https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191718internet.pdf | medium (Phase 2 read) |
| 1928-1930 | Last PUC report in the state series (Dec 1928 to Nov 1930). Directory listing shows no 1930-1932 volume. | https://spl.cde.state.co.us/artemis/regserials/reg71internet/ | high (directory listing) |
| 1931 | Midland Terminal scheduled passenger service ended, according to Wikipedia citing a 2009 history and a 2005 Westside Pioneer article. | https://en.wikipedia.org/wiki/Midland_Terminal_Railway | medium (secondary) |
| 1949-02-20 | Last revenue train, Colorado Springs to Bull Hill, 31 cars. Passenger load not stated. | https://drgw.net/info/MidlandTerminal | medium |
| 1949 | Two special passenger trains ran before the Midland line shut down (footnote). | https://en.wikipedia.org/wiki/Midland_Terminal_Railway | low (conflicts in wording with 1931; see Conflicts) |
| 1966-10-15 | Rock Island discontinues the Rocky Mountain Rocket between Denver and Omaha. | https://american-rails.com/rocky.html | medium (secondary) |
| 1967 | Rio Grande discontinues passenger service; last train the Royal Gorge (formerly Scenic Limited). | https://chicagorailfan.com/stbccsp.html | medium (secondary) |
| 1967-12-01 | Rio Grande discontinuance of Yampa Valley trains (Nos. 9 and 10), per the Rocky Mountain Rail Report, no counts. | https://drgw.net/rmrrc/1967/newsletter-99-nov1967.pdf | medium |
| 1971 | Santa Fe passenger trains end with the creation of Amtrak. | https://chicagorailfan.com/stbccsp.html | medium (secondary) |

## Entities

- **Colorado Springs & Interurban Railway (CS&IR).** No new annual passenger figures. Existing CSV rows: 1901 census (5,802,639 passengers, Rapid Transit); 1917 PUC (7,584,059 regular fare; 8,685,991 total); 1918-1929 PUC. Still missing: 1902-1916 and 1930-1932. Fares were not found for the CS&IR in this pass. Relevant reports: https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71190911internet.pdf ; https://spl.cde.state.co.us/artemis/regserials/reg71internet/reg71191416internet.pdf
- **Manitou & Pikes Peak Railway (cog).** Summit fare in 1911-1913: $5 regular and $1.65 excursion (low confidence; in CSV). Per-year passenger totals not found. The only cumulative figure is "about three million" riders, which is already in the CSV. Sources read: https://en.wikipedia.org/wiki/Pikes_Peak_Cog_Railway (capacity only) ; https://cograilway.com/about-us/cog-history (1938 car of 23 seats; no traffic) ; https://digital.denverlibrary.org/nodes/view/1132168 (photo, about 1915, no traffic).
- **Manitou Incline.** Construction began in 1907 and railway operation ended in 1990, per https://www.visitcos.com/things-to-do/outdoors/manitou-incline/history . The same page gives an undated present-day estimate of about 70,000 visitors a year. That is after 1971 and undated, so it is not recorded in the CSV.
- **Colorado Midland / Midland Terminal.** Scheduled passenger service ended in 1931 per Wikipedia. The 1949 final revenue train is in https://drgw.net/info/MidlandTerminal . No counts. Two manual PDFs that may carry traffic data (labellemodels.com) returned client errors, so their contents are unknown.
- **Rock Island Rocky Mountain Rocket.** Discontinued 15 October 1966. The route-wide average passengers per trip (96 in 1964; 73.5 in 1965; 51.5 for the first half of 1966) is already in the CSV from the Rail Report of November 1966.
- **Rio Grande Royal Gorge and Santa Fe.** End dates only (1967 and 1971). No counts found in the newsletter or the rail-history pages read.

## Conflicts and open questions

- **Midland passenger service end.** Wikipedia gives 1931 for scheduled passenger service and mentions two special passenger trains in 1949. drgw.net gives a 20 February 1949 last revenue train. These may all be true (scheduled service ended in 1931, with specials later), but no primary source was read.
- **Cog summit fare.** The $5 and $1.65 figures come from a summary of OCR text, not from the scan. Whether $5 is one way or a round trip is unknown. The complaint's exact date is not given. Verify on the scan about printed p. 78 of the 1911-1913 report before relying on it.
- **1909-1911 and 1911-1913 volumes.** The text was read in part. The last ~80,000 characters of the 1909/11 PDF and the last ~70,000 of the 1911/13 PDF were not read. A local text-layer search for "Interurban", "passengers" and "Colorado Springs" is the next step.
- **1914-1916 volume.** The local copy (streetcars-a0101 per the asset manifest; see the Asset note below) was described as having more CS&IR material after the truncation point, so the summary read is incomplete.
- **Statistics tables, 1913/14, pp. 180-211.** OCR is too garbled to read. The printed pages should be checked against the scan for any electric railway table.
- **1930-1932.** No PUC volume exists online. The likely places are the company's annual reports (Pioneers Museum), the Electric Railway Journal statistics, or the 1932 Census of Electrical Industries (for sale only; no online copy found).
- **Electric Railway Journal, vol. 47 (1916).** The subject index has no CS&IR entry (Phase 7 read). Annual statistics not reached. Full-text search is the next step (catalog ridership-0001).
- **Census 1907, 1912, 1917 railway volumes.** Still no full-text copy. Phase 7 noted these report by state and class, not by company.
- **Physical copies (not checked):** Pioneers Museum and PPLD Special Collections for company annual reports; History Colorado (Stephen H. Hart Research Center) for the Colorado Midland and Midland Terminal papers.

## Reconstruction notes

- Passenger counts matter less for the visual reconstruction than car counts and stop locations. Ridership would help rank the Short Line stops and the Stratton Park terminal, but no new per-year figure was found here.
- Visual material from this pass is limited to the 1915 DPL photo of the cog train (ridership-0003). Rights are not stated, so it stays reference only until the holder is asked.
- The asset manifest already holds the PUC volumes needed for re-reading. The 1907 (streetcars-a6101) and 1913/14 (regulatory-a0004, streetcars-a6104) volumes are committed or candidates; the 1914/16 volume is streetcars-a0101. No new asset candidate was added in this pass, since the files already exist. Local extraction should start with the 1909/11 and 1911/13 volumes, the 1913/14 pp. 180-211 tables, and the 1914/16 volume after the truncation point.
