# Goal 2: make the track model trustworthy

Brief for an unattended overnight run (`/goal docs/GOAL-2.md`). It is self-contained. `docs/GOAL.md` (finished 2026-12-12) still holds the ground rules, the repo guide and the known traps; read its "Ground rules", "How the repo works" and "Known traps" sections first. They all apply here.

## Outcome
The streetcar model agrees with its dated length sources across 1890–1932, its weakest segments have each been tested against the sources we hold, and the repo guards against regressions.

## When this goal is done (read this first)
Every check below ends in exactly one of two states, recorded in the table at the top of `docs/STATUS.md`:

- **met**: the check passes, with the command or evidence that shows it;
- **blocked**: the check cannot pass with the sources and access available, with (a) what was tried, (b) the specific thing that would unblock it, and (c) a matching entry in `USER-TODO.md`.

**The goal is complete when no check is still "open", and `bash scripts/rebuild.sh` ends with 0 errors, and the work is committed.** A run in which every check is blocked is a complete run. Blocked is a legitimate final state, not a failure to keep working on.

Rules for an unattended run:
- **Never ask the owner a question and never wait for an answer.** Nobody is there. Decide what the rules allow, record the rest as blocked, and move on.
- **Never reinterpret, reword or edit this file** to make a check pass. If a check is ambiguous or looks wrong, mark it blocked with the reason "check needs the owner's ruling" and say what the two readings give.
- **Attempt budget.** A check gets at most three distinct approaches (for example: Gazette full text, a map already in the repo, one new online source). After the third fails, mark it blocked. Do not retry an approach that already failed, in this run or in `docs/STATUS.md` history.
- **A blocked check is final for this run.** Do not reopen it unless new material appeared in the repo during the run.
- **Stop when done.** Once no check is open, write the final table, commit, and end. Do not look for more work.
- If the same message would be sent twice in a row with nothing new to report, the run is over: end it.

## Starting point (2026-12-12, commit 00b2414)
- 77 streetcar segments (11 high, 28 medium, 38 low confidence; by length 3.1 / 23.4 / 15.5 miles) and 13 steam segments.
- 283 events, 67 page-checked, 18 unresolved, 7 with unparsed dates. 12 claims.
- Lengths from `python3 gis/route_length.py`: 21.4 route / 26.7 track miles at the end of 1891 (sources: 22 / 28); 38.5 track miles in 1903 (source: 39).
- 1920s route miles against the PUC "miles of road operated" (`research/data/61-csir-ridership-puc.csv`): 1921 28.2 vs 24.92; 1923 28.2 vs 25.02; 1926 27.4 vs 24.56; 1928 27.4 vs 22.46; 1930 25.1 vs 22.40.
- Audit: 0 errors, 1 warning (35 data values without `source_url`).

## Workstreams and checks

### A. 1920s network length
The model runs 12–22% over the PUC figures. Find out why from evidence: closing dates that are too late, track that was never the company's, or a PUC definition that excludes something (read the report's own definition of "road operated" in `media/local/work/puc/`).

- **A1.** Model route miles are within 5% of the PUC figure for each of 1921, 1923, 1926, 1928 and 1930. Every date changed to get there cites a source; no date is moved to fit the number.
- **A2.** If A1 is blocked, `GAPS.md` has a table of the candidate segments (GAPS already names nevada-s1, oak-1, elpaso-2, spruce-1), each with its length, the evidence for and against it being in service in the 1920s, and the residual error if it were removed.

### B. 1890s consistency
- **B1.** Austin Bluffs line closing date: a page-checked source dates the closure (or last known operation) to within a year, and `austin-1..4` and `atlas/claims.csv` are updated. Already tried, do not repeat: IA full-text search of the Gazette for "Austin Bluffs" (109 hits, none on the car line in 1892–97).
- **B2.** Cañon line, Broadmoor lake to the cañon mouth, 1890–1902: `canon-old-1/2` rest on a source that shows the route (a map or a street list), or the segments keep low confidence and the check is blocked. Already tried: 1893 USGS topo (no streetcar symbol); 1895 Davis & Hennigar map (stops at Ivywild); 1891 Broadmoor plat (shows the line leaving the plat to the south-west, toward Mesa Ave).
- **B3.** The Gazette of 1892-01-01 p.15 gives the Cañon and Austin Bluffs lines about 5 miles each; the model draws about 3 and 3.2. `docs/STATUS.md` states, per line, where the Gazette measured from and to and what the model's length is over the same stretch, and either reconciles them within 15% or records the difference as a claim in `atlas/claims.csv`.

### C. Weak segments
- **C1.** Each of the 38 low-confidence segments has a line in a new file `atlas/segment-review.csv` (`segment_id, tested_against, result, date`) recording one test against a source already in the repo (Gazette text, a PD map, a PUC decision, a topo edition). `result` is one of `confirmed`, `contradicted`, `no evidence`. Confidence is raised only on `confirmed`; a `contradicted` segment is corrected or gets a claim.
- **C2.** The three placeholder or inferred segments (`ivywild-1890`, `canon-old-1`, `circle-1`) each have real geometry from a cited source, or are blocked.
- **C3.** At least 85 events are page-checked (67 now). Prioritise opening, closing and reroute events linked to low-confidence segments. Use `scripts/pagecheck.py` and `scripts/mark_checked.py`; look at the crop before marking.

### D. Hygiene
- **D1.** Data values without `source_url`: 0, or each remaining one listed in `GAPS.md` with the reason.
- **D2.** The 7 events with unparsed dates each have a date, or a `notes` entry saying the source gives none. (Dates are part of the event id: add a correcting event, do not edit the field.)
- **D3.** Each of the 18 unresolved events is linked, scoped, or has a reason in `atlas/links/unmatched.txt`.
- **D4.** No duplicate rows in `atlas/links/event-segment.csv`. Only one copy of the 1895 Davis & Hennigar map under `media/public/maps/` (keep `davis-hennigar-1895.jpg`; the manifest must still pass the audit).
- **D5.** `docs/STATUS.md` starts with a "Current state" section: the check table for this goal, the headline numbers, and the open caveats. The dated log stays below it, unchanged except for a note on each superseded verdict.

### E. Guards
- **E1.** `scripts/check_model.py` exits non-zero when any of these fails, and `scripts/rebuild.sh` runs it: every link points at an existing event and segment; no duplicate links; every segment has `valid_from` no later than `valid_to`; every streetcar segment touches another segment that is in service at some time in its own life (no islands); the length checks that are **met** in this goal and in `docs/GOAL.md` still hold.
- **E2.** The app still works: a headless run of `site/atlas.html` for the years 1890, 1903, 1917, 1928 and 1932 shows no page errors. If the app or its data changed, republish the artifact (slug `86ec57df-5bec-4445-9fa5-f604c8e096ec`; needs the current `base_version` from `get_artifact`). If no browser or artifact tool is available in the run, mark E2 blocked with that reason.

## Order
D4, D2, D3, D1 (quick, and they clean the scoreboard) → E1 (so later changes are guarded) → A → C1 with C3 → B → C2 → D5 → E2. Commit after each check changes state. Update the table in `docs/STATUS.md` in the same commit.

## Subagents
Use cheap subagents for reading: Gazette text searches, PUC report tables, one low-confidence segment per task in C1. Give each the ground rules and ask for `source, page, quote, what it shows`. The main agent makes every change to `gis/segments.csv`, links and claims, and looks at every page crop itself before marking anything page-checked.

## Traps specific to this goal
- `device_bash` calls end at about 178 s and kill background jobs; split long work.
- The PUC "road operated" figure may not be route miles of the whole system. Establish its definition before changing any segment.
- A total that matches is not proof (see the caveat in `docs/STATUS.md`, 2026-12-12): a segment change must stand on its own source.
- PPLD images are local-only (the library asks permission before publication). CU Boulder's viewer is behind a reCAPTCHA; do not bypass it.
- Do not trace from the Cafky & Haney, Lewis or Ormes photos into published files beyond what `docs/GOAL.md` allows.
