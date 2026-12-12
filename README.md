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

## Caveats

- AI research agents compiled this first pass. Treat each claim's `Confidence` as a starting point, and check high-stakes facts against the primary source before using them.
- Rights vary. Many PPLD and DPL items are marked for educational use only (`InC-EDU`). Library of Congress and Detroit Publishing items are mostly unrestricted. Check each item before republishing it.

## Rebuild the merged catalog

```sh
python3 scripts/merge_catalog.py
```
