# Atlas data model

Principles:
1. **Entities have time.** Each has `valid_from` / `valid_to`, stored as a date range with a precision.
2. **Facts are claims.** A claim = subject entity + property + value + source + confidence + check status. Conflicting claims coexist; one is marked preferred.
3. **Plain files in, static bundle out.** Curated CSV/GeoJSON in the repo; `scripts/build_atlas.py` validates and compiles.
4. **Rights at build time.** Only assets with a public-domain basis are published; others become citation-only.
5. **Stable ids.** `kind:slug`, never reused.

## Dates
`{"from":"1906-06-20","to":"1906-08-01","precision":"day|month|year|range|circa","raw":"<as written>"}`. `from`/`to` bound the uncertainty: "1903" is 1903-01-01 to 1903-12-31; "by 1890-11-01" has only `to`.

### Estimated place dates (owner ruling 2026-12-13, visual review 2 A5)
Every place has both `valid_from` and `valid_to`. Where no dated source gives an end, it is a best guess from evidence in the repo, in this order: the first/last dated source that shows the place (event, directory, map edition), the opening/closing of the segment it serves, otherwise the life of the line it serves (to 1971 for lines still running). `places.csv` marks the guessed end(s) in `date_estimated` (`from`, `to` or `from;to`) and gives the evidence in `date_basis`. `build_atlas.py` rejects a place with a missing end, an unknown `date_estimated` value, or an estimate without a basis; in `atlas.json` `date_estimated` is a list (`[]`, `["from"]`, `["to"]`, `["from","to"]`) and `date_basis` a string (empty when nothing is estimated). The app shows an estimated end as "about 1880 [estimated]" with the basis beside it; `app/tests/check_types.py` checks the two fields.

## Entity kinds
| Kind | Id example | Source file today | Key fields |
|---|---|---|---|
| source | `src:ia-codeofcoloradosp00colo` | `catalog/all-sources.jsonl` | title, url, holder, type, rights, publishable |
| media | `media:a0113` | `assets/manifest.jsonl` | source, path, pd_basis, publishable, (later) camera position and bearing |
| segment | `seg:loop-pp` | `gis/segments.csv` (streetcar) and `gis/steam-segments.csv` (steam, cog, incline), built to `gis/streetcar-segments.geojson` | geometry, mode (streetcar/steam/cog/incline), tracks (1/2), status (built/proposed), valid range, confidence, `where` (street and its ends, from the segment's own columns; tells same-named segments apart), `notes`/`basis` (research text, shown only behind "How this was drawn"), `summary` (see *Reader text*) |
| line | (no entity yet) | the `line` column of segments and events | a name only; the planned `lines.csv` and `links/line-segment.csv` were not needed: routes as operated (below) carry the ordered segments per dated source |
| operator | `op:csi` | `atlas/entities/operators.csv` | name, valid range, predecessor |
| place | `place:santa-fe-depot-1917` | `atlas/entities/places.csv` | type (depot, car barn, power house, park, loop…), lat/lon, location text, valid range, position confidence, `date_estimated`, `date_basis` (see *Estimated place dates*), `summary` |
| event | `evt:0042` | `research/track-events/all-track-events.csv` | date, verb, text, confidence, source, check status, linked segments/places/lines, `headline` (plain sentence, subject first, at most 80 characters, from the event's own fields only; build_atlas rejects a missing or longer one), `checked`/`checked_how`/`checked_on` (see *Event check status*), `research_note` (see *Reader text*) |
| service | `svc:1939-drgw-1` | `research/timetables/*.csv`, headway series | operator, line or train, date, times or headway, stops |
| route | `rt:1925-3` | `atlas/entities/routes.csv`, segments in `atlas/links/service-segment.csv` | name, mode, operator, snapshot (SRJ 1903, ERJ June 1925, Official Guide 1939), headway, source and page, `summary` |
| series | `ser:csi_gross_receipts` | `research/data/all-series.csv` | points (year, value, unit), each with its source |
| vehicle | `veh:csi-car-45` | `atlas/entities/vehicles.csv` (26 groups, 143 units) | type, builder, year, numbers |
| person | `per:d-f-mcgarry` | (to add) | role, dates |
| story | `story:stratton-1901-02` | `atlas/stories/<slug>.json` | title, dek, date range, ordered steps (date, view state, text, cited ids); see *Stories* |

## Reader text and research notes (GOAL-4 A1, A2)
What the public reads carries no research bookkeeping (dates of checks, file names, photo numbers, OCR tags, worker notes).
- `atlas/entities/summaries.csv` (`id,summary,basis_short`): one row per segment, place and route. `summary` is at most 300 characters, written from the entity's own record (what it was, when, how we know, how sure), and is shown first in its panel; `basis_short` names what it rests on ("Mainly from …"). `build_atlas.py` fails on a missing, over-long or unknown-id summary.
- Events: `research_note` in `all-track-events.csv` (and its origin files) holds the research history that used to sit in `notes`; the app shows it only under the "Research notes" disclosure. Segment, place and route `notes`, `basis` and geometry notes appear only under "How this was drawn".
- `app/tests/reader_text_checks.py` (run by parity.py) scans the rendered reader text against a deny-list (the same patterns as `RESEARCH_RE` in `app/src/data/derive.ts`).

## Claims
Events and series points are already claims (they carry a source and confidence). For entity properties that are disputed or derived, use `atlas/claims.csv`:

`subject,property,value,date,source,page,confidence,checked,preferred,note`

- `confidence`: high / medium / low.
- `checked`: `page` (read against the page image), `ocr` (quote found in OCR), `none`. Events use a wider set (`secondary`, `unreachable`); see *Event check status*.
- An entity's `valid_from` should be backed by at least one claim or event; the build reports those that are not.

## Event check status (`all-track-events.csv`)
Since the verification run of 2026-12-13 each event row carries three explicit columns (filled for every row; build_atlas.py reads them and no longer infers the status from the notes, except as a fallback for a row left blank):
- `checked`: `page` (read on the page image or the cited page itself), `ocr` (quote found in OCR only), `secondary` (only a secondary account reached, such as Wikipedia, a society or museum page, a railfan history; `checked_how` says what it rests on), `none` (not yet checked), `unreachable` (the source could not be reached; `checked_how` says why). Any other value fails the build.
- `checked_how`: how and where it was read (archive.org item and leaf, cited web page, owner's photo of a book page), with the outcome when the row was corrected, and caveats such as "headline and deck only" or "1911 'Twenty Years Ago' column; 1891 original not read".
- `checked_on`: ISO date of the check (blank for older page checks whose notes give no date).
- In `atlas.json` each event has `checked`, `checkedHow` and `checkedOn`.
- The per-phase origin files (`research/track-events/NN-*.csv`) keep only the record in `notes` (`page-checked YYYY-MM-DD: …`, or `verification YYYY-MM-DD: secondary source only…` / `…source unreachable`); `scripts/mark_checked.py` sets the columns too.
- Events removed after a check are listed in `research/track-events/withdrawn.csv` (id, original row as JSON, reason, evidence).
- Counts at 2026-12-13 (atlas/dist/report.md): 335 events; page 295, secondary 32, unreachable 8; none or OCR-only 0.

## Links
- `atlas/links/event-segment.csv`: `event_id,segment_id,role` (opens, closes, double-tracks, reroutes, mentions).
- `atlas/links/event-place.csv`; `atlas/links/operator-place.csv` (`operator_id,place_id`).
- `atlas/links/event-scope.csv`: `event_id,scope,why` for events that belong to no single segment: `system-wide`, `steam-other`, or `unresolved` (names a street not yet modelled). CRLF line endings: keep them when rewriting.
- `atlas/links/station-place.csv`: `station,place,from,to,source`: which place a timetable's station name means, dated and cited (the Day view and the depot board use it to put trains on the map).
- `atlas/links/service-segment.csv`: the segments each route as operated runs over.

Event ids are `evt:` + the first 8 hex digits of the SHA-1 of `line|segment_streets|event|date|source_page_or_table`, so they survive re-sorting but **change when any of those five fields is corrected**: carry the event's links to the new id (`media/local/work/verify/id-map.csv` and `media/local/work/g4/*/id-map.csv` show the method).

## Segment splits
Where a route turns at a point inside a segment (C2, 2026-12-13: west-1, loop-pp, tejon-s1, cheyenne-1), the segment is split at the junction: the first part keeps the id and the other gets `<id>b` (`west-1b`, `loop-pp-b`, `tejon-s1b`, `cheyenne-1b`). Both geometries are cut from the built line into `gis/overrides/<id>.geojson`, so the parts sum to the old length (checked to the metre), and every link (event-segment, service-segment, day-params rings and terminals, the schematic, check_model paths) is carried to the part it belongs to.

## Drawing and Day-view parameters (disclosed estimates)
Both files are hand-edited JSON; every figure has a `*_basis` that is either `assumed` (with the reasoning) or a citation, and a build step refuses a figure without one.
- `gis/draw-params.json`: drawing only. `gis/fillet.py`, called by `scripts/build_app_data.py`, rounds street corners and turning loops to a nominal radius (`streetcar_curve_radius_m` and its basis). The research geometry and every length figure are unchanged: a segment whose drawn line was rounded carries the original as `geometry_research` in the app's `atlas.json`, the drawn length must stay within 2% of it, and `app/public/data/draw.json` carries the parameters and the rounding report.
- `gis/day-params.json`: everything the Day view assumes to move vehicles. `streetcars.snapshots` (per route snapshot, e.g. `1903-10-01`, `1925-06-06`: headway, speed, layover, first and last car, per-route overrides, rings and terminals), `extras` (cog, inclines), `trains` (approach speed, stop time, railroads, `depot_only`), `sun` (latitude, longitude and method for sunrise and sunset). `build_app_data.py` copies it to `app/public/data/day-params.json` and stops on a figure without a basis.

## Topo overlays (`gis/topo/usgs-topo-*.json`)
Written by `gis/topo/warp_topo.py` (rasterio; masters in `media/local`), read as inputs by `build_app_data.py`: `id`, `year`, `scale`, `bounds` (`[[S,W],[N,E]]`), `source_crs`, `res_m`, `size`, `quads`, `short_sides` (edges where the edition does not reach the common box), `empty_fraction`, `uncovered` (`[W,S,E,N]` of the part of the box the sheet does not cover, drawn transparent; e.g. west of -105.0 for 1909), `source`, `webp_quality`, and either `file` and `bytes` (one image) or, for an overlay over the size limit, `tiles` (2 x 2, each with its own `file`, `bounds`, `size` and `bytes`). `layers.json` in the app gets the box every edition covers (`box`) and each edition's `topo_gaps`.

## Sanborn traces (GOAL-5 C3)
- **`era_geometries`** on a segment in `gis/*-segments.geojson` holds a list of `{from, to, geometry, tracks, source, trace}` for a part of the segment's life drawn from a dated source, such as a track traced on a georeferenced Sanborn sheet. `from` and `to` are `YYYY` or `YYYY-MM` with `from <= to`. `source` is required, and `geometry` must be a LineString or MultiLineString. `build_atlas.py` keeps the list on the segment in `atlas.json`. While the date is inside an era, the app draws that geometry instead of `geometry`, and Day trains and Ride follow it. Example: `seg:drg-main-s` follows the sheet-61 trace in 1907.
- **`sanborn_track`** in `layers.json` is a FeatureCollection of every track traced in `gis/rails/sanborn-<edition>-<sheet>-track.geojson`. Each feature carries `id`, `sheet`, `edition`, `kind`, `label`, `segment` and `source`, and the build refuses a trace without a source. The records give only the edition a track was drawn on, not when it was laid or taken up. So these tracks are drawn only on the Sanborn base, as the "Sanborn track" layer, and never as dated features on the time map.

## Stories (GOAL-5 B2)
A guided story is a short, ordered walk through the atlas. Each file `atlas/stories/<slug>.json` holds one story:

```
{"id": "story:<slug>", "title": "...", "dek": "<one sentence, at most 140 characters>",
 "date_from": "YYYY-MM-DD", "date_to": "YYYY-MM-DD",
 "steps": [{"date": "YYYY-MM-DD", "view": "map|ride|day|timeline|routes",
            "sel": "<entity id or null>", "at": [lon, lat, zoom] or null,
            "t": "HHMM or null (Day view clock)", "route": "<route id or null> (Ride)",
            "heading": "<at most 60 characters>", "text": "<at most 90 words>",
            "cites": ["evt:...", "seg:...", "place:...", "rt:...", "src:..."]}]}
```
- `sel` is what the view selects (a segment, place, route or event); `at` frames the map (longitude, latitude, zoom); `t` sets the Day clock; `route` is the line ridden in Ride.
- **Prose over evidence.** Every sentence of `text` states only what its cited records say (the record fields in `atlas/dist/atlas.json`; for Day-view times, the printed timetable figures in `gis/day-params.json` whose basis cites the same source). Uncertainty words of the record ("by", "about", "probably", ranges, "not known") are kept. No bookkeeping or research-process words in reader text. The sentence-by-sentence support for the four stories is listed in `media/local/work/g5/stories/review.md`.
- `build_atlas.py` loads every story into `atlas.json` under `stories` (keyed by id) and fails the build when: the id is not `story:` + file name; title or dek is missing or the dek is over 140 characters; a story has fewer than 6 or more than 10 steps; a step's date is outside `date_from`..`date_to`; the view is not one of the five; a step has no cites, or cites an id that is not a source, media, segment, operator, place, event, series, service, route or vehicle; the heading is over 60 characters or the text over 90 words; `sel` or `route` is unknown, or a segment or place `sel` does not exist on the step's date; `t` is not HHMM; `at` is not three numbers. The report counts stories and steps.

## Build
`python3 scripts/build_atlas.py` → `atlas/dist/atlas.json` and `atlas/dist/report.md` (counts, unparsed dates, unlinked events, entities without evidence, unpublishable media). Non-zero exit on schema errors, including a missing summary or headline, an unknown `checked` value and a place estimate without `date_basis`. `scripts/build_app_data.py` then writes the app's copy (drawn geometry, day and draw parameters). The full order is in `scripts/rebuild.sh` and [HOW-TO-RUN.md](HOW-TO-RUN.md).

## Adding a source later
1. Add the catalog record (and asset, if any) as now.
2. Add events, series points or claims citing it.
3. Link events to segments/places.
4. Rebuild. No app change.
