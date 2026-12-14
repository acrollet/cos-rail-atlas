---
version: 1
slug: "src-app-tsx"
primary_target: "src/App.tsx"
related_targets: ["src/styles.css","src/map/MapView.tsx","src/panel/Panel.tsx"]
---

# Surface brief: the atlas (time map, evidence panel, all tabs)

Scope: the whole React app in app/ (header, time control, map styling, panel and tabs, viewpoint card, 3D modal, phone sheet). Not the Leaflet fallback (site/, app/dist/atlas-leaflet.html).
Mode: Experience. The map at one moment leads; the chrome is the transfer slip it is printed on.
Audience and job: see PRODUCT.md. The owner's signature interaction: "being there" (Ride, Day, photo viewpoints, 3D).
Constraints: keep every view, tab, id and deep link working; tests in app/tests must still pass; bundle fonts (no outside hosts); 44 px phone targets; reduced motion; visible focus.
Must not feel like: an app-store app (owner's words).
Open decisions: intro splash or video (owner floated it; no video asset exists); the Leaflet fallback's look.

## Direction contract

THESIS: The atlas is a punched streetcar transfer from the Colorado Springs & Interurban, and the map is printed on it. It refuses the category default of a grey basemap under white floating cards.

OWN-WORLD: Salmon transfer stock as the ground of every surface; one ink (warm black) for lines, rules and text; a red overprint for the date serial and the current selection only; steam blue as the second printing ink. Display set in Alternate Gothic (League Gothic) caps; text in News Gothic (News Cycle). Ruled cells, not cards: hairline and 2–3 px ink rules divide the slip; holes are the only round things. Stamps mark confidence: solid stamp high, outlined medium, dashed low, the same rule as the map lines.

STORY: The visitor sees the city's rail network on one date, printed on the slip, with the date as the slip's serial number. They punch or drag along the decade strip, watch lines appear and vanish, click a line to read its "conditions" (sources, confidence, check status), and go on to ride a line, watch a depot's day, or stand where a photographer stood.

FIRST VIEWPORT: Desktop 1440x900: a ruled top band with the atlas name in condensed caps at left and the red serial "Nº 1907-07" at right; the map fills the left body; a 420 px conditions column at right with its heading in condensed caps; the decade punch strip runs the full width at the bottom, with Play at its left and the punched hole as the slider thumb. Phone: band, map, punch strip, then the slip-coloured bottom sheet.

FORM: Transfer slip, position 1 of my grounded list (presented as the pick card in re-roll round 1); seed:5255d7b92549456d.

FINISH: "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"
