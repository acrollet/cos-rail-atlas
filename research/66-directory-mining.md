# Directory mining: Colorado Springs city directories, 1879-1929 (area: manuscripts)

## Overview

Eleven PPLD city directories (1879, 1886, 1890, 1896, 1900, 1905, 1910, 1915, 1920, 1925, 1929) were read from their OCR text extracts with grep and Python. The text is noisy, so the addresses below are marked where the OCR is uncertain. Three facility stories come through clearly. First, the street railway's car barn and office stay in the same Tejon and Moreno area from 1905 to 1929: "NW corner of Moreno" in the 1905, 1910 and 1920 texts, and 520 S. Tejon in the 1925 and 1929 texts. Second, from 1900 the passenger depot for every steam line is a shared Union Depot on the south side of Pikes Peak Avenue, and the 1920 and 1929 street indexes place it at 539 E. Pikes Peak. Third, the freight depot for the Santa Fe is at 505 E. Cucharras in 1920, 1925 and 1929. Rail-employee counts are approximate. They rise to a peak in 1905-1910 and then fall, with motormen replaced in the 1920s by "carman" entries, which may be the same street railway employees under a different title. The directories do not state this.

No PPLD node was found for any year in the candidate files, so every catalog and CSV row uses the fallback URL https://library.ppld.org/city-directories, with the asset id `ppld-directory-<year>` in the notes. The rights status of the PPLD PDFs was not checked in this offline task.

## Year-by-year rail facilities and addresses

"OCR" marks a reading that the text supports but does not confirm. "not recovered" means the directory names the facility but the OCR gives no usable address.

| Year | Steam railroad depots and freight | Ticket and city offices | Street railway offices, car barns, power house |
|---|---|---|---|
| 1879 | D&RG freight depot, no number (OCR places it near Huerfano and Wahsatch). D&RG office on the east side of Tejon, south of a cross street not recovered (line ~1202). | not recovered | none listed; no street railway |
| 1886 | D&RG depot and freight depot, no numbers. D.T.&G. (Denver, Texas & Gulf) listed with agent H. R. Bennett (line ~211). D&RG express office at Kiowa and Tejon corner (lines ~214-217). | D.T.&G. ticket office (line ~1099) | Colorado Springs & Manitou Street Railway Co. listed among directors (line ~384). No barn address. |
| 1890 | ATSF freight house (line ~1589). Colorado Midland depot near Pawnee Ave (line ~6053). D.T.&F.W. depot (line ~3882). | not recovered | none found by grep |
| 1896 | ATSF depot, east end of Pikes Peak Ave (line ~606). Colorado Midland depot, east end of Pikes Peak Ave (lines ~612, ~3013). Denver & Gulf depot at Huerfano and Wahsatch (line ~622). | D&RG city ticket office, 16 N. Tejon (line ~618). Rock Island (C.R.I.&P.) city ticket office at 12 E. Pikes Peak (line ~619). A third ticket office at 14 Pikes Peak Ave, railroad not clear (line ~623). Colorado Midland depot agent at 101 E. Pikes Peak (classified, line ~10913 block). | Colorado Springs Rapid Transit Ry (electric) listed with many motormen and conductors (lines ~2549-5590). No barn address. |
| 1900 | Union Depot, south side of Pikes Peak Ave, used by the steam lines (line ~992). Union freight station one block south of the Union Depot (line ~3106). | ATSF city ticket office at 18 N. Tejon (line ~992). City ticket offices at 13 N. Tejon (line ~1004) and 16 N. Tejon for D&RG (line ~1028). | Rapid Transit power house, "northwest corner Moreno avenue and Tejon street" (lines ~975-977, explicit in the text). Rapid Transit waiting room and lunch room, 2 Manitou Ave (lines ~23321, ~24122). C S & C C Dist Ry listed (line ~2425). |
| 1905 | Union Passenger Depot, Pikes Peak Ave, "s w cor El Paso" (OCR, classified block ~2350-2368). Freight depots at Cucharras s w cor Oak and Cucharras s e cor Corona (OCR). Colorado Midland depot, Pikes Peak Ave. Manitou depot (address garbled in OCR). | ATSF city ticket office, 18 N. Tejon (classified block). C&S passenger and freight office at 119 E. Pikes Peak (probable, OCR-garbled, line ~2353). | Colorado Springs & Interurban Ry listed under "Street Railways" (lines ~2693-2751). Office and car barns, S. Tejon at NW corner of Moreno (line ~8581). Up-Town Office, 117 E. Pikes Peak. Power house listed as "n e cor Moreno ave and Tejon" in OCR, which conflicts with the 1900 NW corner (block ~2690-2760). |
| 1910 | Union Passenger Depot, Pikes Peak Ave (line ~2430). Union Freight Depot, Cucharras (line ~2176). D&RG depot (Manitou). C M Ry depot. | City ticket office entries present; address not recovered. | "Offices and Car Barns, S. Tejon n w cor Moreno av" (lines ~6961-6963). Up-Town Office, 117 E. Pikes Peak Ave. "STREET RAILWAYS" heading (line ~36579): Colorado Springs & Interurban Ry, City. |
| 1915 | Colorado Midland Ry, 121 E. Pikes Peak Ave and Pawnee Ave, Manitou (classified). D&RG pass depot, listed with "121" (line ~4476). Santa Fe depot address garbled. | not recovered | "RAILROADS" classified (line ~29566): Colorado Springs & Interurban Ry at 117 E. Pikes Peak. "C S & I Power House" (line ~5102, address not recovered). "C S & I Ry Co Office and Car Barns" (line ~6209, address not recovered). |
| 1920 | ATSF at 589 E. Pikes Peak Ave (OCR digits uncertain, classified line ~23189). ATSF freight depot, 505 E. Cucharras. Street index on E. Pikes Peak (lines ~4266-4270) gives 539 for the ATSF depot, Midland pass depot, Short Line depot and C&S pass depot. | not recovered | "STREET RAILWAYS" (line ~23396): Colorado Springs & Interurban Ry at 117 E. Pikes Peak. "Car Barns S Tejon nw cor Moreno av" (line ~9230). |
| 1925 | ATSF depot at 539 E. Pikes Peak (line ~18350). ATSF freight depot at 505 E. Cucharras (line ~2192). D&RGW depot at "121" (line ~28156, direction not clear). Rock Island Lines depot (line ~28161). C&S pass depot (line ~28159). | not recovered | "Street Railways" classified (lines ~35080-35084): Colorado Springs & Interurban Ry at 520 S. Tejon. |
| 1929 | Pass depot at 539 E. Pikes Peak for ATSF, C&S, Midland Terminal and Rock Island Lines (lines ~40682-40734). ATSF freight depot at 505 E. Cucharras (line ~21013 and ~36594). D&RGW depot (Manitou). Cog railway depot and shops, Manitou (line ~19353). D&RGW depot at "121" (line ~40681). | ATSF ticket office (line ~40587) | "Offices and Car Barns 520 S. Tejon" (line ~7906). Street index: "TEJON, S-Contd ... 520 C S & I Ry Car Barns" (line ~43177). |

Trend: the car barn stays in the Tejon and Moreno area from 1900 through 1929 (NW corner in the 1900-1920 texts; 520 S. Tejon in the 1925 and 1929 texts, which may or may not be the same corner). The Union Depot stays at Pikes Peak Ave (539 E. in 1920-1929). The Santa Fe freight depot moves to 505 E. Cucharras by 1920. The street railway's up-town office stays at 117 E. Pikes Peak from 1905 to 1920.

## Classified business headings

| Year | Railroads heading | Street Railways heading |
|---|---|---|
| 1879 | not found in the OCR | not found |
| 1886 | "RAILROADS" block lists D&RG and D.T.&G. with agents (lines ~207-211) | not a classified heading; the Colorado Springs & Manitou Street Railway Co. appears in a company listing (line ~384) |
| 1890 | "RAILROADS" text blocks (lines ~395, ~830); no addresses | not found |
| 1896 | "Railroad companies and offices" (line ~10913): ATSF, CRI&P, Colorado Midland, D&RG, with agents and addresses | not found as a heading; Rapid Transit entries appear in the directory body |
| 1900 | "RAILROADS" (line ~987): ATSF city passenger agent (18 N. Tejon); depot = Union depot | not found as a heading |
| 1905 | "RAILROADS" (lines ~2350-2368): Union Passenger Depot, freight depots, ATSF city office, C&S office, Colorado Midland, Manitou depot | "STREET RAILWAYS" (lines ~2693-2751): Colorado Springs & Interurban Ry with office, power house and car barns |
| 1910 | "RAILROADS" (line ~36934) lists Oregon Short Line and points to Pueblo and Grand Junction directories, not local listings | "STREET RAILWAYS" (line ~36579): Colorado Springs & Interurban Ry, City |
| 1915 | "RAILROADS" (line ~29566): ATSF, Colorado Midland, CS&I, D&RG, Florence & Cripple Creek Ry, Grand Junction & Grand River Valley Ry | not found separately |
| 1920 | "RAILROADS" (line ~23189): ATSF at 589 E. Pikes Peak (OCR); freight depot 505 E. Cucharras | "STREET RAILWAYS" (line ~23396): CS&I at 117 E. Pikes Peak |
| 1925 | not recovered as a heading | "Street Railways" (lines ~35080-35084): CS&I at 520 S. Tejon |
| 1929 | not recovered as a heading (the Railroad Supplies heading at line ~50909 is unrelated) | not recovered; the car barns appear in the street index |

## Counts of individuals with rail occupations (approximate)

Two methods are reported, and both are approximate. The **raw** count is every occurrence of an occupation word and its abbreviations, whatever the employer, so it includes non-rail uses such as the city fire department and civil or mining engineers. The **filtered** count keeps an occurrence only if a rail employer abbreviation sits in the same column segment or within about 90 characters after it. The filtered count is the closer figure for rail employees, but it misses employers whose names OCR garbled. Each figure is a count of listing occurrences, which is roughly the number of persons, not an exact headcount.

Filtered counts (rail employees):

| Series | 1879 | 1886 | 1890 | 1896 | 1900 | 1905 | 1910 | 1915 | 1920 | 1925 | 1929 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Motorman, CS&I (street railway) | 0 | 0 | 0 | 19 | 2 | 12 | 42 | 12 | 5 | 0 | 0 |
| Conductor, CS&I (street railway) | 0 | 0 | 0 | 17 | 2 | 23 | 40 | 13 | 4 | 0 | 0 |
| Carman, CS&I (see note) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 | 18 | 16 |
| Conductor, steam railroad | 0 | 1 | 9 | 4 | 16 | 1 | 23 | 4 | 1 | 0 | 2 |
| Railroad engineer | 0 | 4 | 3 | 5 | 36 | 29 | 53 | 14 | 4 | 4 | 7 |
| Fireman, railroad | 0 | 1 | 3 | 3 | 11 | 21 | 40 | 5 | 0 | 1 | 3 |
| Brakeman, railroad | 0 | 1 | 0 | 6 | 20 | 1 | 25 | 5 | 1 | 0 | 2 |
| Switchman, railroad | 0 | 0 | 1 | 8 | 6 | 7 | 1 | 0 | 0 | 1 | 0 |
| Cog (Manitou & Pikes Peak / Short Line) | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

Raw counts (all occurrences of the word):

| Series | 1879 | 1886 | 1890 | 1896 | 1900 | 1905 | 1910 | 1915 | 1920 | 1925 | 1929 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Motorman | 0 | 0 | 0 | 23 | 26 | 27 | 61 | 41 | 23 | 4 | 4 |
| Conductor | 1 | 1 | 28 | 42 | 55 | 74 | 94 | 73 | 34 | 22 | 18 |
| Carman | 0 | 0 | 0 | 0 | 0 | 4 | 8 | 14 | 79 | 90 | 55 |
| Engineer | 4 | 14 | 51 | 88 | 195 | 224 | 269 | 232 | 162 | 154 | 195 |
| Fireman | 1 | 1 | 19 | 21 | 40 | 136 | 166 | 106 | 8 | 95 | 91 |
| Brakeman | 0 | 1 | 20 | 15 | 35 | 30 | 48 | 30 | 19 | 8 | 7 |
| Switchman | 0 | 0 | 6 | 9 | 16 | 25 | 20 | 2 | 0 | 7 | 6 |

Note on carman: "carmn C S & I Ry" is the most common CS&I entry in the 1920s. The street railway unions of the period called their members "carmen", and these are probably motormen and conductors. The directories do not say so, and the term may also cover maintenance staff. Treat this as an open question.

Note on Cog: the cog railway's own employee entries are very few, and the Manitou & Pikes Peak name is rarely written out in full in the employee lines. The count is a lower bound.

The CSV (research/data/66-directory-mining.csv) holds the same figures as one row per series and year, with `source_page_or_table` set to the whole file, because no single line holds a count.

## Method

1. The OCR files were read from `/mnt/user-data/uploads/src/cos-passenger-rail-history/media/local/dirtxt/dir-<YEAR>.txt`. All grep and Python ran on copies of the text, and the scripts were kept in `/tmp/66`, separate from the data.
2. Facility lines were found with keyword searches for employer abbreviations (D&RG, ATSF, Colorado Midland, Rock Island, C S & I, C S & C C, Short Line, Manitou & Pikes Peak) and facility words (depot, ticket, freight, car barn, power house, office). Each hit was then read in context to check its address.
3. Classified headings were found by searching for "RAILROAD" and "STREET RAILWAY" in upper case and read in blocks of about 12 to 40 lines.
4. Counts used the OCR-tolerant regexes for each occupation and its abbreviations (mtrmn, carmn, condr, cond, brkmn, firemn, eng and so on), with raw and employer-filtered totals.
5. Line numbers are 1-based and match `sed -n` and Python's `split('\n')`.

## Conflicts and open questions

- **Power house corner, 1905.** The 1900 text says the power house is at the northwest corner of Moreno and Tejon. The 1905 OCR reads "n e cor Moreno ave and Tejon". Either the 1905 entry is an OCR error for "n w", or the power house moved. The 1905 car barn entry says "n w cor", which supports the OCR-error reading.
- **Union Depot location.** The 1905 classified text reads "Pike's Peak ave s w cor El Paso" for the Union Passenger Depot. The 1920 to 1929 street indexes place the same depots at 539 E. Pikes Peak. These may be different buildings or different years. Check the Sanborn sheets.
- **"121" depot address.** The 1915 Colorado Midland entry reads 121 E. Pikes Peak. The 1925 and 1929 D&RGW entries read "121 D & R G W Ry Depot" with no direction. Both may be correct for different railroads, but the same number on the same avenue is suspicious.
- **Santa Fe at 589 E. Pikes Peak (1920).** The OCR digits are uncertain. The 1920 street index gives 539 for the Santa Fe depot, so 589 is probably an OCR error.
- **Rapid Transit to CS&I.** The directories use "Colorado Springs Rapid Transit Co." in 1896 and 1900 and "Colorado Springs & Interurban Ry" from 1905. The directories I read do not state the link between the two. The directories alone do not show the change. Check the corporate records and research/03-streetcars-and-interurban.md.
- **Carman.** See the note above.
- **Cog counts.** Very low in every year. Check the 1905 and 1915 cog entries directly.
- **Missing years of the 1880s.** No 1879 or 1886 street railway barn address was recovered.

Still to check in person: the PPLD Special Collections copies of the 1905 and 1920 directories, to confirm the power house corner and the 539 and 505 addresses against the original printed pages.

## Caveats on the OCR

- Multi-column pages are scrambled. A house number printed beside an entry is often the number of a different entry, so an address next to a rail name is not always its address. Each address in the table above was checked against the line text, but a few remain uncertain and are marked.
- Digits are often misread (1 for l or I, 5 for S, 0 for O). Numbers that look odd, such as 589 and 121, are flagged.
- Abbreviation spelling varies by year (carmn, carron, mtrmn, condr, brkmn and firemn all occur). The regexes cover the variants found, but some spellings will be missed.
- The 1900s and 1920s directories have many advertisements, and an ad for the Rapid Transit or the Union Depot can look like a listing. Each figure here was read in context.
- Counts are approximate. Use the filtered counts for rail employees and the raw counts only as an upper bound.

## Reconstruction notes

- The strongest facility evidence is the car barn and office corner (Tejon and Moreno) and the Union Depot on Pikes Peak Ave. Both should be checked against the Sanborn sheets (see research/11-sanborn-maps.md).
- The 1900 power house statement is explicit and is the best anchor for the Rapid Transit plant.
- The depot addresses for 1920 to 1929 (539 E. Pikes Peak; freight at 505 E. Cucharras) give three years of consistent evidence for building positions on those blocks.
- The directories do not give dimensions, so they support location, not form.

## Catalog and data

- catalog/66-directory-mining.jsonl: 11 records, one per year, with the notable listings in `notes`. Rights are marked `include-with-permission` (published in the US before 1931), pending a check of the PPLD rights page.
- research/data/66-directory-mining.csv: 176 rows (16 series by 11 years), with the unit "persons listed (approx.)" and the fallback source URL.
- No assets were downloaded or added to assets/candidates.


## Review notes (2026-12-12)
- Source links now point to the PPLD item for each year (asset `ppld-directory-<year>-<node>`). All the volumes were published before 1931.
- **Conflict to resolve.** The 1900 directory puts the Rapid Transit **power house** at the NW corner of Tejon and Moreno. The 1900 Sanborn sheet 20 shows the **car house** at that corner (west side of S. Tejon, north of E. Moreno, about 528 S. Tejon), and indexes the power house to sheet 19. Phase 1 notes put the power house at S. Sierra Madre and Las Animas. Viewing Sanborn 1900 sheet 19 should settle it.
- The "Union Depot" at 539 E. Pikes Peak (1920, 1929) is presumably the 1917 Santa Fe station, whose NRHP address is 555 E. Pikes Peak; it was shared by the Santa Fe, C&S and Rock Island. Check the address difference against Sanborn.
