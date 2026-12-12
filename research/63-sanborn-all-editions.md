# Sanborn fire insurance maps: all LOC editions, Colorado Springs, Colorado City, Manitou Springs (asset harvest)

## Overview
This run produced asset candidates for the Library of Congress Sanborn editions for Colorado Springs, Colorado City and Manitou Springs, excluding the Oct 1900 Colorado Springs set and any sheet already in 11-sanborn-maps. Each file came from the LOC item JSON view (`?fo=json`), read through the fetch tool. Every LOC item states the same rights text: the content of the LOC Sanborn Maps Collection is in the public domain and free to use and reuse. Edition-level asset records are in `assets/candidates/63-sanborn-all-editions.jsonl` (307 records, all with `pd_basis` `loc-no-known-restrictions`). Catalog records are in `catalog/63-sanborn-all-editions.jsonl` (21 records, one per edition, IDs sanborn-6301 to sanborn-6321).

Readable and recorded: Colorado Springs 1883, 1890, 1895, 1907 (sheets 0010-0113), and the two 1907-1962 update volumes; Colorado City 1890 and 1897. Not recorded because the item JSON could not be read: Colorado Springs 1886, 1888; Colorado City 1892; Manitou 1886, 1890, 1892, 1895. The fetch service returned server errors for these items on every attempt in this session, so they need a retry. The 1917 and 1922 Colorado Springs sheets are not digitized (LOC JSON: `digitized` false, `resources` empty). No sheet image was viewed, so no sheet has been matched to a rail site.

## Timeline (edition dates, LOC item metadata)

| Date | Event | Source URL | Confidence |
|---|---|---|---|
| 1883-11 | Colorado Springs, 3 sheets; 3 JP2 recorded | https://www.loc.gov/item/sanborn00976_001/ | high |
| 1886-10 | Colorado Springs, 5 sheets; not read | https://www.loc.gov/item/sanborn00976_002/ | high (existence) |
| 1888 | Colorado Springs, Oct 1886 corrected to 1888, 5 sheets; not read | https://www.loc.gov/item/sanborn00976_003/ | high (existence) |
| 1890-08 | Colorado Springs, 12 sheets; 12 JP2 recorded | https://www.loc.gov/item/sanborn00976_004/ | high |
| 1890-10 | Colorado City, 3 sheets; 3 JP2 recorded | https://www.loc.gov/item/sanborn00975_001/ | high |
| 1892-10 | Colorado City, 3 sheets; not read (Colorado Springs 1892 already in 11-sanborn-maps) | https://www.loc.gov/item/sanborn00975_002/ | high (existence) |
| 1895-11 | Colorado Springs, 24 sheets; 24 JP2 recorded | https://www.loc.gov/item/sanborn00976_006/ | high |
| 1897-08 | Colorado City, 3 sheets; 3 JP2 recorded | https://www.loc.gov/item/sanborn00975_003/ | high |
| 1907 | Colorado Springs set, 116 sheets (titl, ind1, 0000-0113); 104 new JP2 recorded (0010-0113) | https://www.loc.gov/item/sanborn00976_008/ | high |
| 1917-09 | Colorado Springs update sheet, not digitized | https://www.loc.gov/item/sanborn00976_011/ | high |
| 1922-04 | Colorado Springs supplement, not digitized | https://www.loc.gov/item/sanborn00976_012/ | high |
| 1962-04 | 1907 set, vol. 1 (updated), 92 sheets per LOC; 93 JP2 entries recorded | https://www.loc.gov/item/sanborn00976_009/ | high |
| 1962-04 | 1907 set, vol. 2 (updated), 65 sheets; 65 JP2 entries recorded | https://www.loc.gov/item/sanborn00976_010/ | high |

Manitou items (01039_001 to _004) and Colorado City 1902 (already in 11-sanborn-maps) are in the edition table below.

## Edition table

| Edition | Item | Sheets (LOC) | JP2 recorded | Index or key sheet | Status |
|---|---|---|---|---|---|
| Colorado Springs Nov 1883 | https://www.loc.gov/item/sanborn00976_001/ | 3 | 3 | Not identified | Recorded |
| Colorado Springs Oct 1886 | https://www.loc.gov/item/sanborn00976_002/ | 5 | 0 | Not identified | Item JSON not read; retry |
| Colorado Springs Oct 1886, corr. 1888 | https://www.loc.gov/item/sanborn00976_003/ | 5 | 0 | Not identified | Item JSON not read; retry |
| Colorado Springs Aug 1890 | https://www.loc.gov/item/sanborn00976_004/ | 12 | 12 | Not identified | Recorded |
| Colorado Springs Oct 1892 | https://www.loc.gov/item/sanborn00976_005/ | 13 | 0 new (13 already in 11) | Not identified | Already covered |
| Colorado Springs Nov 1895 | https://www.loc.gov/item/sanborn00976_006/ | 24 | 24 | Not identified | Recorded |
| Colorado Springs Oct 1900 | https://www.loc.gov/item/sanborn00976_007/ | 28 | excluded | sheet 1 not confirmed as index | Excluded by assignment (11 has it) |
| Colorado Springs 1907 set | https://www.loc.gov/item/sanborn00976_008/ | 116 | 104 new (+ 12 in 11) | ind1 (confirmed by name); titl | Recorded |
| Colorado Springs 1907-1962 vol. 1 | https://www.loc.gov/item/sanborn00976_009/ | 92 | 93 (LOC says 92) | ind1-ind4; covr; titl | Recorded |
| Colorado Springs 1907-1962 vol. 2 | https://www.loc.gov/item/sanborn00976_010/ | 65 | 65 (0129 cut off in read) | ind1-ind4; covr; titl | Recorded |
| Colorado Springs Sep 1917 | https://www.loc.gov/item/sanborn00976_011/ | 1 | 0 | n/a | NOT DIGITIZED (LOC) |
| Colorado Springs Apr 1922 | https://www.loc.gov/item/sanborn00976_012/ | 1 | 0 | n/a | NOT DIGITIZED (LOC) |
| Colorado City Oct 1890 | https://www.loc.gov/item/sanborn00975_001/ | 3 | 3 | Not identified | Recorded |
| Colorado City Oct 1892 | https://www.loc.gov/item/sanborn00975_002/ | 3 | 0 | Not identified | Item JSON not read; retry |
| Colorado City Aug 1897 | https://www.loc.gov/item/sanborn00975_003/ | 3 | 3 | Not identified | Recorded |
| Colorado City Nov 1902 | https://www.loc.gov/item/sanborn00975_004/ | 6 | 0 new (6 already in 11) | Not identified | Already covered |
| Manitou Oct 1886 | https://www.loc.gov/item/sanborn01039_001/ | 2 | 0 | Not identified | Item JSON not read; retry |
| Manitou Aug 1890 | https://www.loc.gov/item/sanborn01039_002/ | 3 | 0 | Not identified | Item JSON not read; retry |
| Manitou Oct 1892 | https://www.loc.gov/item/sanborn01039_003/ | 3 | 0 | Not identified | Item JSON not read; retry |
| Manitou Nov 1895 | https://www.loc.gov/item/sanborn01039_004/ | 3 | 0 | Not identified | Item JSON not read; retry |
| Manitou Oct 1900 | https://www.loc.gov/item/sanborn01039_005/ | 3 | 0 new (3 already in 11) | Not identified | Already covered |

Totals: 307 new asset records (Colorado Springs 1883 3; 1890 12; 1895 24; 1907 104; vol. 1 93; vol. 2 65; Colorado City 1890 3; 1897 3).

## Entities
- Sanborn Map Company: publisher of every edition. Credit line per LOC: Library of Congress, Geography and Map Division, Sanborn Maps Collection (https://www.loc.gov/item/sanborn00976_008/).
- Not digitized, request a copy: Colorado Springs Sep 1917 (https://www.loc.gov/item/sanborn00976_011/) and Apr 1922 (https://www.loc.gov/item/sanborn00976_012/).

## Conflicts and open questions
- Vol. 1 (1907-1962): LOC says 92 sheets; the JSON lists 93 JP2 entries. The extra entry is most likely one of the lettered sub-sheets (0069A-0069R, no P) and not a separate sheet. Unresolved.
- Vol. 2: LOC says 65 sheets; the JSON lists 65 JP2 entries excluding 0129. Sheet 0129 shows in the list, but its URL was cut off in the read, so it was not recorded. A retry of the vol. 2 JSON may recover it.
- The 1883 to 1962 range from the earlier run stands. The Colorado Springs 1907 set also covers Colorado City and Manitou per LOC; Manitou sheets in that set are not separated.
- Index sheets: only the 1907 set (ind1) and the vol. 1 and 2 updates (ind1-ind4) are confirmed by name. For the other editions, sheet 0001 is not confirmed as an index.

## Reconstruction notes
- Ready to download: 307 JP2 sheets with direct tile.loc.gov URLs read from the item JSON, public domain per LOC.
- Not yet recorded: Colorado Springs 1886, 1888; Colorado City 1892; Manitou 1886, 1890, 1892, 1895. Retry the `?fo=json` item pages, then add the JP2 list.
- Sheet-to-site mapping (D&RG depot and yard, Santa Fe, Rock Island, Antlers, Midland, Short Line, car barns, power house, Manitou depots) has not been done. A visual pass is needed for every sheet before sites are attached to sheet numbers.
