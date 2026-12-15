# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
The main audience is the local-history public: Colorado Springs, Colorado City and Manitou residents, rail fans and curious visitors. They open the atlas to see what ran past their street, how the system grew and shrank, and what riding it was like. They explore rather than research. They skim a line, a date or a photo, and some go on to read the sources and confidence behind what they see.

The owner, who built the research archive, also uses the app, to check the model against its sources. That is secondary. The app is designed for the public reader, and the evidence stays one click away.

## Product Purpose
An interactive time map of passenger rail in Colorado Springs, Colorado City and Manitou from 1871 to 1971: steam railroads, mountain lines, horsecars, streetcars and the interurban, the cog railway and the inclines. One evidence-backed dataset feeds every view, so a new source is added as data, not code.

Success has two parts, held together:
1. **A trustworthy record.** Every line, date, number and photo traces to a catalogued source, with its confidence and check status visible.
2. **The feel of the city then.** A visitor gets a felt sense of moving through the period city: riding a line, watching a day at the depot, standing where a photographer stood, looking at a reconstructed building.

Neither goal is traded for the other. Atmosphere never invents a fact, and the evidence never buries the experience.

## Positioning
The atlas has to earn its atmosphere from evidence. Each drawn line, moving train and 3D part is reconstructed from sources the visitor can open, and it says what is not known: dashed low-confidence track, grey assumed model parts, stated gaps where the model does not join, "no timetable for this date" rather than an interpolation. Rail-fan maps and nostalgia sites don't offer this.

## Operating Context
- People browse on desktop and phone. The phone layout (bottom-sheet panel, 44 px targets, tested at 390 × 844) and the GPS field mode ("what ran where you stand") support use out in town.
- One time slider (month steps, play) controls every view. Views: time map, evidence panel, event feed and charts, routes as operated, generated schematic, depot departure board, a day at the depot, ride the line, photo viewpoints, field mode, guided stories, the full timeline (with a map pane on wide screens), 3D models (switched off for now), and a Leaflet fallback for browsers without WebGL.
- Every view state has a deep link (`#date=…&view=…&sel=…`), so links can be shared.
- Base layers by period: modern streets shown from their plat year, USGS topo editions (1893, 1909, 1942, 1951), Sanborn 1907 sheets, and street names of the time.

## Capabilities and Constraints
- Stack (existing): static React + TypeScript + Vite app, MapLibre GL, three.js loaded lazily. All libraries are bundled, and the built app loads nothing from other hosts. The data is compiled by `scripts/build_atlas.py` and `scripts/build_app_data.py`.
- Hosting today: a private claude.ai artifact. It is meant to become a public site, and any static host works. No hosting decision yet.
- **Evidence first:** no fact without a source; each carries confidence (high / medium / low). Unknowns stay blank and are stated, never guessed or interpolated.
- **Rights:** only assets with a public-domain basis are shown. Reference-only material (Cafky & Haney, Lewis, Ormes, Official Guide field photos; PPLD-held items) is cited, never reproduced.
- Terms the app uses: segment, place, event, service, snapshot, confidence, check status (page-checked), `pd_basis`, "nearest dated timetable."
- Guided stories (GOAL-5 B1): four short walks through the atlas (`view=story&story=<id>&step=<n>`), each step setting the date and view and citing the records its text rests on; entered from the header's "Stories", the opening panel and the timeline.
- Not yet built: ghost lines (proposals never built). The data model already carries them.

## Brand Commitments
- Name in use: "Colorado Springs passenger rail atlas, 1871–1971."
- Voice: plain, exact and modest about certainty. It states what a source says and what is not known ("no stops or times (none in the sources)"). No nostalgia boilerplate and no superlatives.

## Evidence on Hand
- ~1,560 catalogued sources; 228 committed public-domain media files (`media/public/`); 1,421 numeric values in 435 series (`research/data/all-series.csv`); ~1,200 dated timeline events.
- Two evidence-built 3D models (1902 car house, Birney car); 17 camera positions for photos (12 in the map area).
- Timetables: D&RG Dec 1909 and Official Guide Nov 1939. Route snapshots: SRJ 1903, ERJ June 1925, Official Guide 1939.
- Public-domain page clippings from the Gazette (pre-1931).
- None exist, so don't fabricate: modern then/now photographs, testimonials, visitor numbers, partner endorsements.

## Product Principles
1. **Show the source behind every claim.** The visitor can always get from what they see to where it came from, and to how sure we are.
2. **State the gaps.** An unknown is shown as unknown, never smoothed over, interpolated or quietly left out.
3. **The period first, the interface second.** The maps, photos, timetables and reconstructions carry the experience, and the chrome stays out of their way.
4. **Exploration for the public, rigour on demand.** The first look is inviting to a curious resident, and the full evidence is one step deeper.
5. **Data, not code.** New sources extend the atlas through the dataset, so every view stays consistent with the same record.

## Accessibility & Inclusion
Established in the current build: keyboard operation (photo list, day clock steps, Esc to leave views), a polite live region for the day clock, reduced-motion behaviour (steps or jumps instead of animation), 44 px touch targets on phones, charts that come with data tables, and a no-WebGL fallback page. No formal standard has been adopted yet. WCAG 2.2 AA is the obvious target for a public launch, but the owner hasn't confirmed it.
