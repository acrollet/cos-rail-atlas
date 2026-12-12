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

## Output (required)
Read /home/claude/cos-rail/SCHEMA.md first and follow it exactly. Using the Write tool, create:
- /home/claude/cos-rail/research/<NN>-<slug>.md
- /home/claude/cos-rail/catalog/<NN>-<slug>.jsonl (aim for 40–120 good records; every line must be valid JSON)

Write both files even if your research is incomplete. Your final reply to me should be under 150 words: counts, the 3 most valuable finds, and the biggest gaps.
