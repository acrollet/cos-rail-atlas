# Colorado Springs Passenger Rail: A Visual History

Sources for a visual history of passenger rail service in Colorado Springs, Colorado City and Manitou Springs. It covers every mode, from the Denver & Rio Grande's arrival in 1871 to the last regularly scheduled passenger service:

- Intercity steam and diesel railroads: D&RG/D&RGW, Santa Fe, Rock Island, Colorado & Southern / Fort Worth & Denver
- Mountain railroads: Colorado Midland, Midland Terminal, and the Colorado Springs & Cripple Creek District "Short Line"
- Horsecars, streetcars and the Colorado Springs & Interurban Railway (1887–1932)
- The Manitou Incline, the Pikes Peak cog railway and other inclines
- Stations, shops and infrastructure
- People and urban context

## Phase 1: Source gathering (current)

This phase catalogs sources. It stores only URLs and metadata; no images or documents have been downloaded yet.

| Path | Contents |
|---|---|
| `research/NN-*.md` | Notes for each area: overview, dated timeline with confidence levels, entities, conflicts between sources, and notes for reconstruction work |
| `catalog/NN-*.jsonl` | Source records for each area (schema in `SCHEMA.md`) |
| `catalog/all-sources.jsonl` | Merged and deduplicated catalog, built by `scripts/merge_catalog.py` |
| `catalog/all-sources.csv` | The same catalog as CSV, for opening in a spreadsheet |
| `research/00-master-timeline.md` | All area timelines merged and sorted by date |
| `scripts/` | Merge, dedupe and link-check tools |
| `media/` | Reserved for downloaded material in a later phase. Record each file's rights before adding it |
| `AGENT_BRIEF.md` | The brief the research agents worked from |

## Provenance and usage tiers

Every catalog record carries provenance fields (creator, creation and publication dates, holder, call number, rights statement and URL, credit line) and a `usage_tier`:

| Tier | Meaning | What we can do |
|---|---|---|
| `include` | Public domain, CC0, "No known restrictions", a reuse-permitting CC license, a US government work, or published in the US before 1931 | Reproduce it in the project, with credit |
| `include-with-permission` | Probably reusable, but the holder asks for permission or a fee, or the license is non-commercial | Request permission, or use under the license terms |
| `reference-only` | In copyright, or rights reserved | Cite, summarize, or briefly quote it, and link to it |
| `unknown` | Rights or date not established | Research further before using |

`scripts/merge_catalog.py` writes `catalog/rights-review.csv`, which lists records whose tier looks inconsistent with their dates or rights statement. Examples: a work published before 1931 marked reference-only, or an `include` record with no open license.

The tiers are a working heuristic, not legal advice. Unpublished photos and negatives follow different rules from published works (in the US, life of the author plus 70 years, or 120 years from creation if the author is unknown). For those, and for anything going into a commercial product, confirm with the holder first.

## Caveats

- AI research agents compiled this first pass. Treat each claim's `Confidence` as a starting point, and check high-stakes facts against the primary source before using them.
- Rights vary. Many PPLD and DPL items are marked for educational use only (`InC-EDU`). Library of Congress and Detroit Publishing items are mostly unrestricted. Check each item before republishing it.

## Rebuild the merged catalog

```sh
python3 scripts/merge_catalog.py
```
