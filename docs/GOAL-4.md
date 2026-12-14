# Goal 4: finish what is open, clean the reader's text, and deepen the record

Brief for an unattended overnight run (`/goal docs/GOAL-4.md`). Read first: the "Ground rules", "How the repo works" and "Known traps" sections of `docs/GOAL.md`, the trap sections of `docs/GOAL-2.md` and `docs/GOAL-3.md`, `media/local/work/WORKER-BRIEF.md`, `app/PRODUCT.md`, and the top of `docs/STATUS.md`. They all apply.

## Outcome
A member of the public can read any panel, event or timeline item without meeting research bookkeeping; the open research questions of 2026-12-13 are each answered from a primary source or recorded as blocked with what would settle them; the map, Day view and timeline have no known visual faults; the repo's docs describe the app as it is.

## When this goal is done (read this first)
Every check ends in exactly one of two states, in a table at the top of `docs/STATUS.md` (use `scripts/status_table.py` with a new `docs/goal4-checks.csv`; keep the GOAL-3 table below as a record):
- **met**: passes, with the command or evidence;
- **blocked**: cannot pass with the sources and access available, with (a) what was tried, (b) the specific thing that would unblock it, (c) an entry in `USER-TODO.md`.

**Complete when no check is "open", the foreground rebuild steps end with 0 errors, `check_model.py` has 0 failures, the cloud tests pass (parity, Leaflet smoke), the work is committed, and the private artifact is republished if the app or its data changed.** A run in which every check is blocked is a complete run.

Rules for an unattended run:
- **Never ask the owner a question and never wait.** Decide by the rulings below; where none applies, take the conservative reading, say so in STATUS, and go on.
- **Never edit this file** to make a check pass.
- **Attempt budget:** three distinct approaches per check; do not retry one STATUS records as failed. A blocked check is final for this run.
- **Usage limits:** delegate to Opus subagents (never forks of the lead); the lead only reviews, commits, rebuilds, tests and republishes. If a worker stops on a usage limit, resume it after the reset; results are written incrementally.
- **Stop when done.** Do not invent more work.

## Standing rulings (owner, 2026-12-13)
- Evidence first; no guesses presented as fact. Estimates are allowed where disclosed (places.csv `date_estimated`/`date_basis`; `gis/day-params.json` and `gis/draw-params.json` with a `basis`).
- Reference-only sources (Cafky & Haney, Ormes, Street View, city aerials, PPLD images, ProQuest Sanborn) may be read for facts and shape, never published or traced into published files.
- Sanborn control points may be railroad crossings and bridge ends (marked lower accuracy).
- Do not end the eight 1921/1923 candidate segments without a dated source.
- The 1894 Pikes Peak sheet stands in for the 1893 edition west of -105.0.
- 3D models stay hidden (`FEATURES.models = false`) for the whole run. 3D work happens only in workstream F, last, and does not turn the flag on.
- Republishing the private artifact after tests pass is approved. No pushes. No history rewrites.
- Public web sources only. **No Chrome, no library proxies** (NewspaperArchive, NewsBank, ProQuest, GenealogyBank): the owner is asleep and cannot sign in. archive.org: one request per 3 s per worker, cache, no bulk volume downloads. Never bypass a CAPTCHA or bot check.
- Do not run `npm` on the Mac (its `node_modules` is the owner's); build and test the app in the cloud workspace. Use the repo's `.venv` if scripts expect it.
- Wikipedia and wiki mirrors never count as confirmation.

## Starting point (2026-12-13 21:53, commit 7da26d7, published 1797223827-7d36)
- 329 events (all with a check status; 24 new cog/incline events are unchecked or lightly checked), 4 withdrawn; about 100 segments; places with estimated dates disclosed.
- Tests: parity 142 of 142, Leaflet smoke 5 of 5, check_model 0 failures, audit 0 errors (15 warnings).
- Views: map, Events, Data, Routes, schematic, Ride, Here (field), Day (moving), Timeline, About. 3D hidden.

## Checks

### A. Reader text (do first)
- **A1. No bookkeeping in reader text.** Across every event, segment, place, route and photo: headline, body, "Where", panel notes and timeline items contain no research-process text ("verification 2026-12-13", "page-checked", "pass 2", "OCR", file names, IMG numbers, script names, "traced 2026-12-13", worker notes). Move such text to `checked_how`/source fields or a `research_note` field the app does not show to readers (it may show under a "Research notes" disclosure). A parity check scans all rendered event items and a sample of 40 segment and 20 place panels for a deny-list of patterns.
- **A2. Segment and place panels read as prose for the public.** Each segment and place has a short `summary` (≤ 300 characters, facts only from its own record: what it was, when, how we know, how sure) shown first; the long basis and geometry notes sit behind "How this was drawn". Written for all segments and places; no new claims. Parity: every segment and place has a summary; none exceeds the limit.
- **A3. Headlines for the 24 new events** and any event lacking one; all ≤ 80 characters; `build_atlas.py` fails on a missing headline.

### B. Research, public sources only
- **B1. Cog railway opening (1891).** A primary or near-primary source for the first train to the summit and the opening to the public: Chronicling America, Colorado Historic Newspapers, Railroad Gazette / Engineering News / Railway Age / Scientific American 1891, Poor's Manual 1892, and the Gazette page images for 25 June to 10 July 1891 read directly. Met when the event cites a page read on the image; else blocked.
- **B2. Rock Island station in 1939** (research queue item 1): Official Guide pages already photographed, the 1939-era topo, Sanborn, ICC. Met when the place is positioned from evidence and the Day view marks its trains; else blocked.
- **B3. Red Mountain Incline company and dates.** Operating company's name read on a page; opening and closing dates tightened (Gazette 1912–1914, 1919–1925 on archive.org where held).
- **B4. Check the 24 new cog and incline events** on the page (same method and result columns as `research/track-events/VERIFICATION-2026-12-13.md`).
- **B5. Secondary-only events (53).** For each, one more attempt to reach a primary source that is publicly online; upgrade to `page` where read, else leave with what it rests on. Report counts.
- **B6. Loose ends from the verification run:** re-read the 1906-06-13 "franchise granted" event against the notice finding; decide the 1903-01-12 Cañon City reprint by reading it (keep only if it is about this system); confirm or flag the "Main St = Union Blvd" assumption from a period map or directory in the repo.
- **B7. Streetcar headways and first/last cars.** Search the Gazette (archive.org), SRJ/ERJ and the directories already downloaded for printed schedules for 1903–1932; every find replaces an assumed value in `gis/day-params.json` with a citation. Met when the search is recorded with its yield (which may be none).
- **B8. Midland stations and the Santa Fe depot link.** Position the Midland's Colorado City and Manitou stations and the Santa Fe depot to Midland connection from maps in the repo or public-domain maps; if placed, the 1939 Midland Terminal motor cars move in the Day view. Else blocked.

### C. Map and geometry
- **C1. Sanborn sheet 99 splice:** remove the 70 m jog in the D&RG through Colorado City (visual review 2, A11) by re-reading the sheet; lint and check_model pass.
- **C2. 1925 routes join up.** Routes 2, 3 and 4 do not join in the track model, so Day cars run only part of each. Find the missing links from the ERJ 1925 map (public domain) and the segment table; fix where evidenced; else list each gap with its reason.
- **C3. Lines still not drawn:** Santa Fe south of town and the Short Line west of -105.0. Draw from any public-domain map that shows them (other USGS series, GLO plats, ICC valuation maps on archive.org); else blocked.
- **C4. Topo tiles tested.** The 2×2 tile path in `warp_topo.py` and the app is untested: add a test fixture and a parity check, or remove the dead path.
- **C5. Leaflet fallback parity:** nominal-curve disclosure, cog/incline styling and end rings match the main map; smoke test extended.

### D. App
- **D1. Third visual review** of every view at desktop and phone, including Timeline, About, the moving Day view at four times of day for 1903, 1909, 1925 and 1939, cog and inclines, full zoom-out on each topo edition, and selection/back behaviour. Two reviewers (review only), then one fixer. Fix everything that needs no owner input; record the rest in `docs/VISUAL-REVIEW.md` under "Third review".
- **D2. Timeline photos.** Add the public-domain, dated photos that have a known place (not only those with camera positions) to the app as thumbnails (≤ 40 KB each, lazy-loaded) with full image on demand; total added payload ≤ 6 MB; each passes `scripts/check_public_media.py`. The 7 images from the 1910 employee timetable are excluded until the owner rules.
- **D3. Day view polish:** vehicle markers legible at the opening zoom (size floor or clustering dot), a visible scale of "what is evidenced" per route in the follow popup, and the nearest-timetable rule shown plainly when the gap exceeds 10 years. No change to the rule itself.
- **D4. Performance budget.** First load ≤ 2.5 MB transferred before any overlay is requested; overlays load on demand per base layer; main JS chunk split so Timeline, Day and Leaflet code load when used. A test measures it.
- **D5. Safari-class regressions guarded.** A WebKit run of the parity suite in the cloud (Playwright WebKit) for the checks that do not need WebGL, including history write counts; failures fixed or listed.
- **D6. Accessibility re-check** of Timeline, About, Day controls and the back-from-selection flow with keyboard only and with reduced motion; axe-core (bundled, not fetched at runtime) reports no serious or critical issues on six views.

- **D7. Link preview card.** `index.html` (and the Leaflet page) carry a title, `meta name="description"`, Open Graph tags (`og:title`, `og:description`, `og:type=website`, `og:image` with width, height and alt, `og:site_name`) and `twitter:card=summary_large_image`, plus a favicon and `theme-color` in the transfer-slip palette. The image is 1200 × 630, under 300 KB, generated by a script (`scripts/build_preview_card.py` or a cloud Playwright step) from the app itself: the map at a well-filled year in the transfer-slip look with the title set in the bundled League Gothic; only the app's own drawing and public-domain overlays, no photos of unclear rights. Because preview crawlers need an absolute image URL and the public address is not yet decided, the build reads an optional `SITE_URL` (env or `app/site.json`): with it, `og:url` and `og:image` are absolute; without it they are relative and `docs/HOW-TO-RUN.md` says to set it before a public launch. Title and description text: "Colorado Springs Passenger Rail Atlas, 1871–1971" and "An interactive time map of streetcars, steam railroads, the cog railway and the inclines of Colorado Springs, Colorado City and Manitou: every line traced to its sources." A test checks the tags, the image size and weight, and that no tag points at another host.

### E. Repo
- **E1. Docs match the app:** README, `docs/PLAN.md`, `docs/DATA-MODEL.md`, deep-link list, a `docs/HOW-TO-RUN.md` (venv, rebuild steps, cloud tests, publish), and `USER-TODO.md` pruned of done items and regrouped (owner decisions; owner errands; research queue).
- **E2. One command for the cloud tests** (`app/tests/run_all.sh`: build, parity, timeline, corners, smoke) and `scripts/rebuild.sh` updated for the steps added since GOAL-3 (fillet, day-params, topo JSONs).
- **E3. Audit warnings** back to 9 or fewer, or each new one explained.
- **E4. `.gitignore`** covers agent settings folders and review screenshots; nothing else untracked.

### F. 3D models (last; only if usage remains)
Do this only after A to E are met or blocked and published. The flag stays off; the owner will look and decide.
- **F1. Better models of what exists.** The 1902 car house, the 1902 power house and the Birney car are plain massing. Rebuild each from its sources to a much higher standard, still by script from parameters with provenance per parameter: real wall openings (windows, doors, car-house bays) at their drawn or photographed positions, roof forms (monitors, trusses' outline, parapets, cornices), the power-house stack with its concrete base and flared cap, brick and stone courses as simple materials (colour and roughness; no photo textures of unclear rights), ground plane with the track leads from the Sanborn sheet; for the Birney: body panels, window bays, doors, roof, trolley pole, truck with wheels, fender and headlight, lettering only where a public-domain photo shows it. Evidenced parts in material colour; assumed parts stay visibly distinct (the grey convention) and are listed. Each model gets level-of-detail so the viewer stays fast (≤ 1.5 MB per model, Draco or meshopt only if bundled locally). `models/check_models.py` extended: every mesh part maps to a parameter with a source or an "assumed" flag.
- **F2. Viewer quality.** Lighting, soft ground shadow, sensible default camera per model, a scale figure (1.75 m) and scale bar, a toggle "show what is assumed", orbit limits, keyboard control kept, reduced-motion respected; the provenance panel reads as prose with the parameter table behind a disclosure. Tested in the cloud with SwiftShader and under the strict content policy.
- **F3. More models where the evidence supports them.** Re-score `models/candidates.csv` against everything gathered since (Sanborn sheets, ERJ 1909 plate XV, SRJ 1903 photos and drawings, the 1948 topo, city footprints as derived data, reference-only views for shape). Search public-domain sources for dimensioned drawings: SRJ/ERJ car descriptions and builders' plates (Brill, St. Louis Car, Laclede) for the CS&I car classes, Railroad Gazette for the cog locomotives and cars (Baldwin Vauclain compounds), depot plans. Build each candidate that has a footprint or length, at least one height or section, and one view; candidates named by the owner earlier: the D&RG depot (still lacks heights and a track-side view), CS&I car classes, the cog locomotive and car, the Incline car, the Santa Fe depot. For each not built, list exactly what is missing in `USER-TODO.md`.
- **F4. Record, do not ship.** Models are committed and listed in `data/models.json` so the viewer has them when the flag is turned on; the published build keeps the flag off. STATUS gets one screenshot path per model (local, not published) for the owner to look at.

## Order
1. A1–A3 (everything the public reads). Publish.
2. B1–B4 and C1–C2 in parallel workers. Publish when merged.
3. B5–B8, C3–C5.
4. D2–D6, then D1 last so the review sees the final state; fix; publish.
5. E1–E4 (D7 goes with the D group).
6. F1–F4, only if usage remains; if a usage limit stops F part-way, mark its unfinished checks **blocked: not reached in this run**.
If time runs short, finish the workstream in hand and mark untouched checks **blocked: not reached in this run**. Commit after each check changes state.

## Not in this goal
Turning the 3D models on (F builds them; the flag stays off); ghost lines and guided stories; the timeline's map pane; anything needing the owner's sign-in, a purchase or a visit (GenealogyBank, microfilm, History Colorado papers, the CU Boulder and CDOT pages); the owner decisions listed in `USER-TODO.md` (PPLD scans, the 1910 employee-timetable images, the old Cañon segments' end date, the Stratton Home line, sheet 77); hosting.

## Traps specific to this goal
- **Two wire stories were filed as local events.** A Gazette item is about Colorado Springs only if the page says so; check the dateline.
- **An OCR hit is not a read.** Mark `page` only after reading the image.
- **Event ids hash line, streets, event, date and cite.** Any correction changes the id: carry links (`media/local/work/verify/id-map.csv` shows the method).
- **The lint reads the word "corridor"** in both notes to excuse an overlap; pair-scoped exceptions use the `other` column.
- **Rounded corners are drawing only** (`gis/fillet.py`); lengths and research geometry must not change. The 2% drawn-length test guards it.
- **The hash helper** limits history writes; never write per tick or per keystroke. Safari throws at 100 per 10 s.
- **Workers collide in `app/src`.** One app worker at a time, or new files plus a rebase at the end; data workers stay out of `app/` and `scripts/build_app_data.py`.
- **`sed`/Python rewrites must keep CRLF** where a CSV has it (event-scope.csv, goal checks).
- device_bash calls end at about 178 s and background jobs do not survive; the Mac has no Playwright.
