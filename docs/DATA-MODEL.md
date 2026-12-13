# Atlas data model

Principles:
1. **Entities have time.** Each has `valid_from` / `valid_to`, stored as a date range with a precision.
2. **Facts are claims.** A claim = subject entity + property + value + source + confidence + check status. Conflicting claims coexist; one is marked preferred.
3. **Plain files in, static bundle out.** Curated CSV/GeoJSON in the repo; `scripts/build_atlas.py` validates and compiles.
4. **Rights at build time.** Only assets with a public-domain basis are published; others become citation-only.
5. **Stable ids.** `kind:slug`, never reused.

## Dates
`{"from":"1906-06-20","to":"1906-08-01","precision":"day|month|year|range|circa","raw":"<as written>"}`. `from`/`to` bound the uncertainty: "1903" is 1903-01-01 to 1903-12-31; "by 1890-11-01" has only `to`.

## Entity kinds
| Kind | Id example | Source file today | Key fields |
|---|---|---|---|
| source | `src:ia-codeofcoloradosp00colo` | `catalog/all-sources.jsonl` | title, url, holder, type, rights, publishable |
| media | `media:a0113` | `assets/manifest.jsonl` | source, path, pd_basis, publishable, (later) camera position and bearing |
| segment | `seg:loop-pp` | `gis/streetcar-segments.geojson` | geometry, mode (streetcar/steam/cog/incline), tracks (1/2), status (built/proposed), valid range, confidence |
| line | `line:knob-hill` | `atlas/entities/lines.csv` | name, operator, mode; ordered segments per period come from `links/line-segment.csv` |
| operator | `op:csi` | `atlas/entities/operators.csv` | name, valid range, predecessor |
| place | `place:santa-fe-depot-1917` | `atlas/entities/places.csv` | type (depot, car barn, power house, park, loop…), lat/lon, location text, valid range, position confidence |
| event | `evt:0042` | `research/track-events/all-track-events.csv` | date, verb, text, confidence, source, check status, linked segments/places/lines |
| service | `svc:1939-drgw-1` | `research/timetables/*.csv`, headway series | operator, line or train, date, times or headway, stops |
| series | `ser:csi_gross_receipts` | `research/data/all-series.csv` | points (year, value, unit), each with its source |
| vehicle | `veh:csi-car-45` | (to add, from the Cafky & Haney roster; reference only) | type, builder, year, numbers |
| person | `per:d-f-mcgarry` | (to add) | role, dates |
| story | — | deferred | ordered steps of (date, view, selection, text) |

## Claims
Events and series points are already claims (they carry a source and confidence). For entity properties that are disputed or derived, use `atlas/claims.csv`:

`subject,property,value,date,source,page,confidence,checked,preferred,note`

- `confidence`: high / medium / low.
- `checked`: `page` (read against the page image), `ocr` (quote found in OCR), `none`.
- An entity's `valid_from` should be backed by at least one claim or event; the build reports those that are not.

## Links
- `atlas/links/event-segment.csv`: `event_id,segment_id,role` (opens, closes, double-tracks, reroutes, mentions).
- `atlas/links/event-place.csv`, `atlas/links/line-segment.csv` (with `valid_from`,`valid_to`,`seq`).
- `atlas/links/event-scope.csv`: `event_id,scope,why` for events that belong to no single segment: `system-wide`, `steam-other`, or `unresolved` (names a street not yet modelled).
Event ids are assigned by row order in `all-track-events.csv` plus a content hash, so links survive re-sorting.

## Build
`python3 scripts/build_atlas.py` → `atlas/dist/atlas.json` and `atlas/dist/report.md` (counts, unparsed dates, unlinked events, entities without evidence, unpublishable media). Non-zero exit on schema errors.

## Adding a source later
1. Add the catalog record (and asset, if any) as now.
2. Add events, series points or claims citing it.
3. Link events to segments/places.
4. Rebuild. No app change.
