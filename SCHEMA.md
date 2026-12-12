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

Rules: record only real URLs that you actually saw in search or fetch results, never constructed or guessed ones. Use `null` for unknown fields.
