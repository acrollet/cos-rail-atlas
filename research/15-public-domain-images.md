# Public-domain images of passenger rail in Colorado Springs, Colorado City and Manitou

## Overview
This pass looked for images whose public-domain status can be checked on the page itself. It produced 22 catalog records and 20 asset candidates. Of those, 20 have a direct file URL seen in a fetched page and a stated PD basis (all but one are published books from before 1931; the other is a LOC photo with a "No known restrictions" statement). The asset set is strong on Manitou and the Pikes Peak cog railway. It is weak on Colorado Springs depots and streetcars, which is the part the reconstruction most needs.

The main limit was technical rather than a lack of material. Library of Congress, Denver Public Library (DPL), Pikes Peak Library District (PPLD), Detroit Public Library, NYPL and Pioneers Museum item pages gave the metadata, but the summarized fetch never exposed a full-size file URL. The brief forbids constructing URLs, so those items are catalogued with no asset record. Most DPL items carry the rights statement "copyright not evaluated" (rightsstatements.org CNE), which the schema treats as no PD basis.

Wikimedia Commons could not be reached in this pass. The Santa Fe depot category returned "not found", and the locomotive file page failed on every URL form. The 60-candidate target was not met. Reaching it needs direct-file extraction from the LOC, PPLD and DPL item pages, either by hand or with their IIIF/JSON endpoints, plus a Commons pass.

## Timeline

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1885 | Ingersoll's guide "The Crest of the Continent" copyrighted; it includes a Palmer Lake depot plate and a Manitou view | https://gutenberg.org/files/43020/old/43020-h/43020-h.htm | high |
| 1892 | D&RG tour booklet "Around the Circle" published (Knight, Leonard & Co., Chicago); plates for Manitou, Pike's Peak, Seven Falls, Palmer Lake | https://www.gutenberg.org/ebooks/67539 | high |
| c.1890 | Photo of the D&RG depot at Colorado Springs, taken east to west, with coaches, cars and station staff | https://cspm.pastperfectonline.com/photo/635190AA-B234-4909-97A9-295055414900 | low |
| 1892-1901 | Poley photo of the D&RG and Rock Island depots, with the Antlers yard in front | https://digital.denverlibrary.org/nodes/view/1031728 | medium |
| 1898 | "Colorado Outings" (Burlington Route) published; plates of the cog car and engine climbing Pikes Peak | https://gutenberg.org/cache/epub/59923/pg59923-images.html | high |
| 1900 | Jackson photo of a cog train at the Pikes Peak summit (LOC, "taken sometime in 1900") | https://www.flickr.com/photos/library_of_congress/53992385694/ | medium |
| c.1900 | Bird's-eye view looking northwest down Pikes Peak Avenue, with the Santa Fe depot, street-railroad and railroad bridges | https://digitalcollections.ppld.org/nodes/view/1042679 | medium |
| 1901 | F. P. Stevens photo of the Santa Fe depot on East Pikes Peak Avenue, Century Chest collection | https://digitalcc.coloradocollege.edu/record/3713 | medium |
| 1902-1910 | McClure photos of Stratton Park, including a trestle with the lake (DPL) | https://digital.denverlibrary.org/nodes/view/1122803 | medium |
| 1906 | Whiting's "The Land of Enchantment" copyright page year (published 1909, Little, Brown) | https://www.gutenberg.org/files/55718/55718-h/55718-h.htm | high |
| 1908 | Detroit Publishing postcard "Cheyenne Mountains, Colorado Springs" (NYPL dates 1908-1909) | https://digitalcollections.nypl.org/items/510d47da-3777-a3d9-e040-e00a18064a99 | high |
| 1909 | Glidden Tour photos in Colorado Springs: an automobile in front of the Antlers, and a car beside a streetcar | https://digitalcollections.detroitpubliclibrary.org/eb01g470 | medium |
| 1917 | Santa Fe depot built as a joint Santa Fe and Colorado & Southern facility, with a Harvey House | https://en.wikipedia.org/wiki/Atchison,_Topeka_and_Santa_Fe_Passenger_Depot_(Colorado_Springs,_Colorado) | medium |
| 1918 | Arend photos of Colorado Midland locomotives in the Colorado Springs yard and engine shed (Ingenium) | https://collection.ingenium.ca/en/id/MAT-01810 | medium |

## Entities

- **Denver & Rio Grande depot, Colorado Springs.** A c.1890 view from the east (CSPM, low-confidence date). Other D&RG depots: the Palmer Lake depot (Ingersoll plate, https://gutenberg.org/files/43020/old/43020-h/43020-h.htm). The Poley 1892-1901 photo shows D&RG and Rock Island depots side by side (DPL 1031728).
- **Atchison, Topeka & Santa Fe depot, East Pikes Peak Avenue.** Built 1917 per Wikipedia (https://en.wikipedia.org/wiki/Atchison,_Topeka_and_Santa_Fe_Passenger_Depot_(Colorado_Springs,_Colorado)), which links a Commons category it did not show. Views: Stevens 1901 (Colorado College), the ca.1900 bird's-eye (PPLD 1042679).
- **Antlers Hotel.** Appears in the 1900 bird's-eye, the 1909 Glidden Tour views (Detroit PL) and the ca.1908 Cascade and Kiowa view (PPLD 999314). The Antlers is the reference point for the depot yard.
- **Colorado Springs and Interurban Railway (CS&I).** Wikipedia gives the 1902 consolidation, the 1911 ridership peak and the 30 April 1932 last run (https://en.wikipedia.org/wiki/Colorado_Springs_and_Interurban_Railway). Car 48 and car 59 are named there. Views: the 1909 Glidden photo of a car beside a streetcar (Detroit PL islandora:156059), and the McClure Stratton Park views.
- **Stratton Park.** McClure photos, 1902-1910, DPL MCC-595 and MCC-813. The trestle view names the Colorado Springs & Cripple Creek District Railway.
- **Manitou and Pike's Peak Railway (cog).** Jackson summit view (LOC/Flickr, asset a0001); Poley cog road and summit views (DPL 1046704, 1046895); Colorado Outings car-and-engine plate (asset a0007); Ingersoll and Whiting plates.
- **Colorado Midland Railway.** Arend 1918 yard and engine-shed views (Ingenium, MAT-01809 and MAT-01810). Hell Gate plate in Colorado Outings (asset a0010), which is outside the city. Yard location is recorded as Colorado Springs.

## Conflicts and open questions

- **Santa Fe depot year.** Wikipedia says 1917. Phase 1 recorded 1917 or 1918. The 1917 date comes from one secondary article; check the NRHP nomination (79000597) and the PPLD 1916 drawings.
- **Colorado Outings copyright.** The Gutenberg text says the copyright is held by the Chicago, Burlington & Quincy Railroad Company. The book is dated 1898, so any copyright has expired. Recorded as a conflict in the catalog, not a rights issue.
- **Canadian PD marks on US subjects.** The Ingenium records say "Public domain/Domaine public (Canada)" on 1918 photos of Colorado Springs. That is not a US basis, so no assets were recorded.
- **Gutenberg plate credits.** Gutenberg does not name plate photographers or engravers for any of the four books. Each plate is PD as a book illustration, but the photographer of an 1890s view is unknown. Keep these records as book-plate sources.
- **Unverified Commons file.** The Wikipedia/Commons file for Manitou locomotive 1 (Baldwin 0-4-2T, 22811471315) could not be read. Its license is unknown.
- **Crofutt 1872.** The nbmg PDF failed to fetch, so the guide's Colorado Springs content is still unchecked.

## Reconstruction notes

- **Dated depot and street views (best so far):** c.1890 D&RG depot from the east (CSPM, camera direction recorded); c.1900 bird's-eye looking NW down Pikes Peak Avenue (PPLD 1042679, Santa Fe depot and street railroad); 1892-1901 D&RG and Rock Island depots with the Antlers yard in front (DPL 1031728). These are the layout anchors for the depot area, but none has a direct file URL yet.
- **Streetcar coverage:** 1902-1910 Stratton Park (McClure, DPL); 1909 car beside a streetcar (Detroit PL). Still no route maps or car-by-car dating.
- **Cog railway:** the strongest PD train images are the Jackson summit (LOC, asset a0001, 1024 px) and the 1898 Burlington Route car-and-engine plate (asset a0007). Both are for equipment, not track geometry.
- **Facility:** Arend 1918 photos of Midland locomotives in the Colorado Springs yard and engine shed (Ingenium, thumbnails only). These are the only yard views found so far.
- **Federal HABS/HAER records outside the scope:** co0033 (Littleton D&RGW depot), co0206 (Moffat Station, Denver), co0987 (Trout Lake water tank, HAER CO-98). All are US federal works, so PD, but none is in Colorado Springs, Colorado City or Manitou. Record them in another area if the broader Colorado railroad work needs them.
- **Next steps for an asset pass:** (1) extract full-size file URLs from the LOC item pages (det.4a09176 series and the Detroit "ppmsca" photochroms), since the LOC blog lists them; (2) get PPLD's image-download links for 1042679 and 999314, and clarify PPLD's rights; (3) read the Commons category for the Santa Fe depot and the Manitou locomotive file; (4) search HathiTrust full-text for a Colorado Springs or Colorado Midland depot plate.
