# Source catalog schema

Each research area produces two files:

- `research/NN-<slug>.md`: narrative notes
- `catalog/NN-<slug>.jsonl`: one JSON object per source, one per line

## research/NN-<slug>.md layout

1. `# <Area title>`
2. `## Overview`: at most 300 words, in the agent's own words
3. `## Timeline`: markdown table `| Date | Event | Source URL | Confidence |`
   - Date as ISO (`1871-10-26`), partial (`1871-10`, `1871`), or `c.1905`
   - Confidence: `high` (primary source or 2+ independent sources agree), `medium` (one good secondary source), `low` (single weak or unsourced claim)
4. `## Entities`: lines, companies, named trains, stations, cars and equipment, people. For each: key facts and source URLs
5. `## Conflicts and open questions`: any place where sources disagree, plus gaps worth chasing in person (PPLD Special Collections, Pioneers Museum, Pikes Peak Trolley Museum, Colorado Railroad Museum, History Colorado / Stephen H. Hart Research Center)
6. `## Reconstruction notes`: what material exists for visual/3D work (track maps, elevations, plans, photo coverage by angle and decade)

## catalog JSONL record

```json
{
  "id": "streetcars-0001",
  "title": "Colorado Springs and Interurban car 48 at Stratton Park",
  "url": "https://...",
  "holder": "Pikes Peak Library District",
  "type": "photo | photo-collection | map | timetable | book | article | newspaper | film | dataset | document | drawing | website | oral-history | ephemera",
  "subjects": ["CS&IR", "Stratton Park", "streetcar"],
  "date_start": "1905",
  "date_end": "1905",
  "rights": "as stated by the holder, e.g. 'No known restrictions', 'InC-EDU', 'CC BY 4.0', or 'unknown'",
  "access": "online-free | online-account | online-paywall | in-person | purchase",
  "item_count_est": 1,
  "reconstruction_value": "high | medium | low",
  "notes": "short description in your own words: what it shows, why it is useful",
  "area": "streetcars"
}
```

### Provenance and licensing fields (required in every record)

Add these keys to every record:

```json
{
  "creator": "photographer, author, publisher or company, as the holder credits it; null if unknown",
  "creator_death_year": "a year, only if found in a source; otherwise null",
  "date_created": "date the item itself was made (not the date it depicts), if known",
  "published": "true | false | unknown (for example: a postcard, book or timetable was published; a negative in an archive usually was not)",
  "first_publication_year": "a year or null",
  "original_holder": "institution holding the physical original, if different from the website hosting it",
  "call_number": "holder's identifier or call number, if shown",
  "rights_statement": "verbatim short rights text or label from the item page, e.g. 'No known restrictions on publication', 'InC-EDU', 'CC BY-SA 4.0'",
  "rights_url": "link to the rights or license page, if one is given",
  "credit_line": "the credit line the holder asks for, if given",
  "usage_tier": "include | include-with-permission | reference-only | unknown",
  "usage_basis": "one line on why you chose that tier"
}
```

How to assign `usage_tier` (a working heuristic, not legal advice; it will be reviewed by a person):

- **include**: an explicit public-domain mark, CC0, "No known restrictions", or a CC license that allows reuse (CC BY or CC BY-SA; note the attribution or share-alike terms in `usage_basis`). Also US federal government works (HABS/HAER, USGS) and items published in the US before 1931, which are public domain as of 2026. Reproductions of public-domain 2D works stay public domain, even when a holder claims otherwise; note the holder's claim anyway.
- **include-with-permission**: the item is probably public domain or reusable but the holder requests permission or a fee (for example, many PPLD/DPL "InC-EDU" or "contact us for reproduction" items with pre-1931 subjects), or a non-commercial CC license (BY-NC).
- **reference-only**: in copyright, or rights reserved. Examples: modern books, articles, recent photos and documentaries, most Wikipedia text, newspaper articles after 1930. These can be cited, summarized, or briefly quoted, not reproduced.
- **unknown**: no rights info was visible and the date or publication status can't be determined.

Collection-level records: fill in the collection's general rights policy, and say in `usage_basis` that individual items may differ.

## Asset candidates (downloadable files)

When you find a **direct link to a file** (an image, PDF, TIFF/JP2, or IIIF full-size image URL) for a source worth having locally, add a record to `assets/candidates/NN-<slug>.jsonl`. Also add the source to the catalog as usual. Asset records feed `assets/manifest.jsonl` and `scripts/fetch_assets.py`.

```json
{
  "asset_id": "streetcars-a0001",
  "catalog_id": "streetcars-0007",
  "title": "...",
  "area": "streetcars",
  "source_page_url": "item page where you found it",
  "download_url": "direct file URL, exactly as seen in a fetched page (link, IIIF 'full/full/0/default.jpg', 'download' button target)",
  "format": "jpg | tif | jp2 | pdf | png | mp4",
  "holder": "...", "creator": "...", "date_created": "...", "published": true,
  "first_publication_year": 1906,
  "rights_statement": "verbatim short rights text from the item page",
  "rights_url": "...", "credit_line": "...",
  "pd_basis": "us-federal-gov-work | published-before-1931 | cc0 | public-domain-mark | loc-no-known-restrictions | null",
  "pd_evidence": "what on the item page supports pd_basis, e.g. 'LOC rights: No known restrictions on publication' or 'title page: Chicago, Rand McNally, 1908'",
  "est_size": "if shown",
  "notes": "why it matters (reconstruction value, coverage)"
}
```

Set `pd_basis` only when the evidence is on the page. Otherwise leave it `null`, and the file will be kept locally but never committed. Unpublished photographs, and items labeled "copyright not evaluated" or "educational use", get `null`, even if they are very old. Prefer the largest openly offered file, but avoid files over about 500 MB.

Rules: record only real URLs that you actually saw in search or fetch results, never constructed or guessed ones. Use `null` for unknown fields.
