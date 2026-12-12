# Brief for research agents: Colorado Springs passenger rail visual history

## Project
The owner is building a full **visual history of passenger rail service in Colorado Springs, Colorado** (including Colorado City/Old Colorado City and Manitou Springs where service connected to the city). The span runs from the first rail service (the Denver & Rio Grande, 1871) to the last regularly scheduled passenger train or car. Later projects may include 3D/Blender reconstructions, maps and animations. So beyond the history itself, sources that show **what things looked like and where they were** matter a lot: photos (with dates and angles), plans, track maps, Sanborn maps, valuation maps, aerial photos, timetables, film.

This phase is **source gathering and cataloguing only**.

## Your tools and limits
- Use WebSearch (mode "standard"; use "extended" only when standard results are thin) and WebFetch. Do as much as about 40–60 tool calls allow, then write up your results.
- Do NOT download images, PDFs or other files, and do not use the shell for network access. Record URLs and metadata only.
- Record only URLs that actually appeared in your search or fetch results. Never construct or guess URLs.
- Copyright: write notes in your own words. Quote at most one short phrase (under 15 words) per source, and only when the exact wording matters.
- Don't present a guess as a fact. Mark confidence. When sources disagree, record both versions under Conflicts.
- Prefer primary and institutional sources: library and museum digital collections, Library of Congress, National Register nominations (NPGallery), HAER/HABS, government documents, railroad company publications, period newspapers (Colorado Historic Newspapers Collection at coloradohistoricnewspapers.org, PPLD Pikes Peak NewsFinder), Internet Archive and HathiTrust full-text books. Wikipedia is acceptable as a pointer, but follow its citations.
- For digital collections, record useful collection-level search pages as well as standout individual items. Note the approximate number of items in a result set when you can see it.

## Phase 2 (gap-filling): extra rules
- Phase 1 output is in /home/claude/cos-rail/research/ and /home/claude/cos-rail/catalog/all-sources.jsonl. Read FINDINGS.md and the research file for your area first. Don't re-catalog what is already there; extend it.
- The goal now is to **find assets to download**. For each good item, open the item page and find the direct file URL (IIIF image URL, "download" link, PDF link). Record it in assets/candidates/ per SCHEMA.md "Asset candidates". You still do not download anything yourself.
- Record the provenance and rights evidence from the item page itself. That is what decides whether the file can be committed publicly.
- Use numbers 11 and up for your NN. Write new catalog records to catalog/NN-<slug>.jsonl, your notes to research/NN-<slug>.md (timeline, findings, conflicts resolved or still open, and remaining gaps), and assets to assets/candidates/NN-<slug>.jsonl.

## Phase 3 (context and supporting material): extra rules
- The scope widens to anything that helps tell the whole story of passenger rail in the Pikes Peak region: who rode, why, where they went, what the routes looked like, what replaced rail, and what survives. The Phase 2 rules still apply: catalog the source, record a direct file as an asset candidate when one is shown, and record rights evidence from the page.
- Use NN 31 to 37.
- **Numbers:** put any quantitative data (population, ridership, visitors, registrations, fares, mileage) in a CSV at /home/claude/cos-rail/research/data/NN-<slug>.csv with these columns: `series,place,year,value,unit,source_url,source_page_or_table,notes`. One row per value. Never estimate or interpolate a value; record only figures you read in a source.
- Federal publications (Census Bureau, USGS, NPS, ICC) are `us-federal-gov-work`. Pre-1931 publications are `published-before-1931`.
- Modern photos under CC BY or CC BY-SA, for example on Wikimedia Commons, are fine as local assets with `pd_basis` null. Record the license and author in `rights_statement` and `credit_line`.

## Phase 4 (drawings for accurate 3D models): extra rules
- The goal is measured drawings: architectural plans, elevations and sections for buildings; locomotive and car diagrams, erecting drawings, general arrangements and builder specifications for rolling stock; bridge, viaduct, tunnel and track-standard drawings. Dimensioned photos and published dimension tables also count.
- Use NN 41 to 49. Use catalog type "drawing" for drawings. In `notes`, record what the drawing shows (plan, elevation, section or side diagram), its scale, the number of sheets, and any key dimensions the page states (length, wheelbase, height, width, wheel arrangement).
- Rights for drawings:
  - Drawings published in books or journals before 1931 are `published-before-1931`. That includes the Car Builders' Dictionary/Cyclopedia, Locomotive Dictionary/Cyclopedia, Railroad Gazette, Railway Age, Street Railway Journal, Electric Railway Journal, Brill Magazine and builders' catalogs.
  - HABS/HAER/HALS drawings are `us-federal-gov-work`.
  - Unpublished railroad or architect drawings held by archives get `pd_basis` null, even when very old. Note "unpublished; created <year>" so a person can judge the 120-year rule later.
  - Drawings sold by modern historical societies or modelers are reference-only.
- Always record where the original physical drawings are held and how to request copies, even when nothing is online.
- In your notes, end with a "Modeling readiness" table: subject, best drawing source, completeness (full plans / diagram only / photos only), access (online / request / in person / purchase).

## Phase 5 (new kinds of source): extra rules
- Use NN 51 to 57. All earlier rules apply: catalog records, asset candidates with rights evidence, and the numbers CSV for any figures.
- This phase looks for **kinds** of source not yet tried. Before searching, skim /home/claude/cos-rail/catalog/all-sources.jsonl so you don't repeat known items.
- Quotations from first-person accounts: paraphrase. A short quote (under 15 words) is allowed only when the exact words matter, at most one per source.
- Archival finding aids: record the collection title, the holder, the URL, the box or folder ranges relevant to passenger rail in Colorado Springs, and whether anything is digitized.

## Phase 6 (complete series, harvest-ready): extra rules
- Use NN 61 to 69. The main deliverable is now **asset candidates with exact direct file URLs** for complete series (every volume or edition, not samples), so the downloads can run unattended. For each volume, also record in `notes` which table, page or section holds the Colorado Springs data, so the figures can be extracted afterwards.
- Get file URLs only from real pages or APIs: the loc.gov `?fo=json` item view, the Internet Archive `archive.org/metadata/<identifier>` API (the file list), HathiTrust full-view pages, and state library listings. Never assemble a URL from a pattern without seeing it.
- If a volume is search-only or not digitized, record it in the catalog (not as an asset) and say where the physical copy is.

## Output (required)
Read /home/claude/cos-rail/SCHEMA.md first and follow it exactly. Using the Write tool, create:
- /home/claude/cos-rail/research/<NN>-<slug>.md
- /home/claude/cos-rail/catalog/<NN>-<slug>.jsonl (aim for 40–120 good records; every line must be valid JSON)

Write both files even if your research is incomplete. Your final reply to me should be under 150 words: counts, the 3 most valuable finds, and the biggest gaps.
