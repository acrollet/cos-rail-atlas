---
name: Colorado Springs passenger rail atlas, 1871–1971
description: A time map of the city's passenger rail, printed on a punched Colorado Springs & Interurban streetcar transfer.
colors:
  stock: "#f1c3ae"
  stock-hi: "#f7dccd"
  stock-lo: "#e6ad95"
  map-ground: "#f5d6c6"
  ink: "#231f1c"
  ink-2: "#5b3a30"
  overprint-red: "#9e1c24"
  steam-blue: "#24467a"
  hole: "#3a2e29"
  casing: "#fff6f0"
  stand-ochre: "#86661a"
typography:
  serial:
    fontFamily: "League Gothic, Arial Narrow, sans-serif"
    fontSize: "54px"
    fontWeight: 400
    lineHeight: 0.9
    letterSpacing: "0.01em"
  masthead:
    fontFamily: "League Gothic, Arial Narrow, sans-serif"
    fontSize: "30px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "0.02em"
  headline:
    fontFamily: "League Gothic, Arial Narrow, sans-serif"
    fontSize: "34px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "0.02em"
  section:
    fontFamily: "League Gothic, Arial Narrow, sans-serif"
    fontSize: "19px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "0.06em"
  button:
    fontFamily: "League Gothic, Arial Narrow, sans-serif"
    fontSize: "19px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "0.03em"
  stamp:
    fontFamily: "League Gothic, Arial Narrow, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "0.06em"
  body:
    fontFamily: "News Cycle, Helvetica Neue, Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.45
  body-strong:
    fontFamily: "News Cycle, Helvetica Neue, Arial, sans-serif"
    fontSize: "15.5px"
    fontWeight: 700
    lineHeight: 1.3
  meta:
    fontFamily: "News Cycle, Helvetica Neue, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
  fine-print:
    fontFamily: "News Cycle, Helvetica Neue, Arial, sans-serif"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "0.08em"
rounded:
  none: "0px"
  hole: "50%"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "22px"
components:
  button:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    typography: "{typography.button}"
    rounded: "{rounded.none}"
    padding: "7px 11px 6px"
  button-hover:
    backgroundColor: "{colors.stock-lo}"
  button-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.stock}"
  tab:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "8px 4px 7px"
  stamp-high:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.stock}"
    typography: "{typography.stamp}"
    rounded: "{rounded.none}"
    padding: "3px 6px 2px"
  stamp-medium:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    typography: "{typography.stamp}"
    padding: "3px 6px 2px"
  stamp-low:
    textColor: "{colors.ink-2}"
    typography: "{typography.stamp}"
    padding: "3px 6px 2px"
  stamp-page-checked:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.stock}"
    typography: "{typography.stamp}"
    padding: "3px 6px 2px"
  band:
    backgroundColor: "{colors.stock}"
    padding: "10px 20px 8px"
    height: "84px"
  conditions-column:
    backgroundColor: "{colors.stock}"
    padding: "16px 22px 28px"
    width: "420px"
  punch-strip:
    backgroundColor: "{colors.stock}"
    height: "64px"
  punch-hole:
    backgroundColor: "{colors.hole}"
    rounded: "{rounded.hole}"
    size: "26px"
  note:
    backgroundColor: "{colors.stock-hi}"
    textColor: "{colors.ink}"
    typography: "{typography.meta}"
    padding: "8px 10px"
  ride-card:
    backgroundColor: "{colors.stock-hi}"
    padding: "10px 12px"
  viewpoint-card:
    backgroundColor: "{colors.stock}"
    padding: "10px 12px"
    width: "360px"
---

# Design System: Colorado Springs passenger rail atlas

## Overview

**Creative North Star: "The Transfer Slip"**

The atlas is a punched Colorado Springs & Interurban streetcar transfer, and the map is printed on it. Every surface is the same salmon transfer stock; one warm-black ink prints the lines, the rules and the text; a red overprint carries the date as the slip's serial number and marks whatever the visitor has picked out; steam blue is the second printing ink, kept for steam, cog and incline lines and the steam railroads. The chrome is not a set of panels floating over a map. It is the slip itself, divided by printed rules into cells: the top band with the atlas name and the serial, the map, the conditions column where the evidence is read, and the punch strip along the bottom edge where the visitor punches a decade.

The world exists to make the record feel like a period object without inventing anything. The typography is the transfer's own: condensed gothic caps for the printed headings and stamps, a plain news gothic for everything read at length. Confidence is printed with the same marks on the map and in the panel, so a dashed line and a dashed stamp mean the same thing. Holes are the only round things; everything else is square and ruled.

It refuses the category default of a grey basemap under white floating cards, anything that reads as an app-store app, and the earlier warm-paper, red-and-blue, system-sans look this world replaced.

**Key Characteristics:**
- One paper (salmon stock) under every surface, including the map, which is the same stock printed paler.
- One ink for text, rules and streetcar lines; steam blue as the second ink; red only as an overprint.
- Ruled cells, not cards: 2–3 px ink rules divide the slip, 1 px translucent hairlines divide items.
- Two faces: League Gothic for printed heads, buttons and stamps; News Cycle for reading.
- Flat print: no shadows except on things laid over the slip (the 3D modal, the phone sheet, a map popup).
- Solid, outlined and dashed mean high, medium and low confidence, on the map and in the panel.

## Colors

A two-ink letterpress palette on salmon stock, with a red overprint that is the only loud colour on the slip.

### Primary
- **Transfer Ink** (#231f1c): the one printing ink. Body text, every rule, button borders, the selected-state fill, streetcar lines on the map (4 px), chart lines and points. 10.3:1 on stock.
- **Faded Ink** (#5b3a30): secondary text tinted from the stock: meta lines, fine print, chart axis labels, low-confidence stamps, event dates. 6.3:1 on stock.

### Secondary
- **Steam Blue** (#24467a): the second ink. Steam, cog and incline lines on the map (3.5 px), photo viewpoint pins, line-end rings, the "departs" stamp on the Day view, the D&RG and Rapid Transit chart series. 5.9:1 on stock; white text on it for filled stamps.

### Tertiary
- **Overprint Red** (#9e1c24): the date serial ("Nº Jul 1907"), the name in the band's "Good on" line, the selected line (11 px band under the ink), the selected place's dot, the current piece of a ride (18 px band at 40% opacity), the field-mode "here" point, the chart's year marker, and the focus ring. Nothing else on the slip prints red. 5.0:1 on stock.
- **Stand Ochre** (#86661a): only the Day view's "stands" state (border; its text prints darker at #5e4712) and the Rock Island chart series.

### Neutral
- **Transfer Stock** (#f1c3ae): the ground of the band, the conditions column, the punch strip, buttons, the phone sheet and the 3D modal.
- **Pale Stock** (#f7dccd): a cell printed paler on the same stock: the punched decade cell, notes, ride stubs, selects, the schematic ground, label halos in SVG.
- **Deep Stock** (#e6ad95): button hover; the punch backing.
- **Map Ground** (#f5d6c6): the map's background on the modern-streets base, the 3D scene background, the fill of open line-end rings.
- **Hole** (#3a2e29): what shows through a punched hole: the slider thumb and the Day clock thumb.
- **Casing** (#fff6f0): the pale halo under lines on route and steam layers, and the ring around pins and Day markers so they read over ink.

### Named Rules
**The Overprint Rule.** Red is printed over the slip, never as its ground or as a decorative accent: it marks the date, what is selected, where the visitor is, and where focus is. Stamps, labels and links never print red. Links print in ink, underlined, never in red or blue.

**The One Mark Rule.** On track and on stamps, dashed means low confidence and nothing else: the same colour and weight as the line, dashed 1.5/1.75 on the map; a dashed rule on a stamp. The other dashes the slip prints are guides, never track: the photo sight line and the GPS search ring (ink, 2.5px and 2px, longer dashes, shown only with their card or view), undated modern streets (a 1px road-colour hairline), a chart's zero line, and a disabled button's rule.

## Typography

**Display Font:** League Gothic (400 only, self-hosted woff2), falling back to Arial Narrow. The transfer's printed gothic: condensed, upright, set tight.
**Body Font:** News Cycle (400 and 700, self-hosted woff2), falling back to Helvetica Neue and Arial. A news gothic for everything read at length, with tabular figures on by default (`font-variant-numeric: tabular-nums` on the root).

### Hierarchy
- **Serial** (League Gothic 400, 54px, line-height 0.9, red; 34px on phone): the date as the slip's number, preceded by a smaller "Nº".
- **Masthead** (League Gothic 400, 30px, line-height 1, 0.02em, uppercase; 20px on phone): the atlas name in the band, with its fine-print subtitle beneath.
- **Headline** (League Gothic 400, 34px, line-height 1, 0.02em, mixed case; 28px on phone): the conditions column's title (the selected line, place or year). The viewpoint card's title is the same at 26px.
- **Section** (League Gothic 400, 19px, 0.06em, uppercase, 2px ink rule beneath): section heads in the column and the 3D side panel.
- **Button** (League Gothic 400, 19px, 0.03em, mixed case; tabs 18px; Play 24px): every button.b, tab and Play.
- **Stamp** (League Gothic 400, 15px, 0.06em, uppercase): confidence and check stamps, Day activity stamps; event kind tags and the "estimated" tag at 14px; table heads at 15px uppercase; event dates at 16px uppercase in Faded Ink.
- **Body** (News Cycle 400, 16px, line-height 1.45, measure 62ch): prose in the column.
- **Event headline** (News Cycle 700, 15.5px, line-height 1.3): the headline of each event item.
- **Meta** (News Cycle 400, 13–14.5px, Faded Ink for meta lines): sources, ride and field lists, tables (13px), notes (14px).
- **Fine print** (News Cycle 700, 12px, 0.08em, uppercase via the h1): the masthead subtitle.

### Named Rules
**The Mixed-Case Button Rule.** Buttons, tabs and the column headline are set in mixed case and never CSS-uppercased: their innerText is read by the tests and by assistive tech, and must match the words as written. Uppercase is applied only to the masthead (h1), section heads (h3), stamps, legend labels, the "Good on" line (#good), table heads and event dates.

**The Two-Face Rule.** League Gothic prints; News Cycle reads. Nothing longer than a heading, a button label or a stamp is set in League Gothic.

## Layout

The slip is a full-height CSS grid of ruled cells, not a page of cards.

- **Desktop (above 860px):** three rows by two columns. The top band spans both columns (min-height 84px, padding 10px 20px 8px, 3px ink rule beneath): masthead at left, legend and base-layer select as a line of fine print, the red serial pushed to the right. The map fills the left body; the conditions column is a fixed 420px at right, divided from the map by a 3px ink rule, padded 16px 22px 28px. The punch strip spans the full width as the slip's bottom edge (min-height 64px, 3px ink rule above), with Play in a 96px cell at left.
- **Punch strip:** one cell per decade, each divided by a 1px ink rule, the decade label top-left (19px gothic), an open 22px ring centred beneath it. The current decade's cell prints in Pale Stock and its ring is replaced by the punched-hole slider thumb.
- **Phone (860px and below):** the band (compact, 20px masthead, 34px serial, legend hidden), then the map, then the punch strip riding on top of the bottom sheet (fixed, 52px, moving with the sheet's height: 38dvh resting, 100dvh minus 170px open, 22dvh while a viewpoint is open). The sheet is the same stock with a 3px ink rule on top and a 44px handle marked by a square 48×6px ink bar.
- **Spacing rhythm:** 4 / 8 / 12 / 16 / 22px; sections in the column are separated by 22px above the section head and 8px below its rule; event items are separated by a hairline and 10px padding.
- **Touch:** every button, select, summary and text link that acts as a control is at least 44px tall on phone.

## Elevation & Depth

The slip is flat print. Depth comes from rules and from printing a cell paler (Pale Stock) or darker (Deep Stock), never from shadows. Shadows appear only on things laid over the slip.

**Shadow Vocabulary**
- **Laid-over slip** (`box-shadow: 0 18px 50px rgba(20,12,8,.45)`): the 3D model modal, over a 62% ink scrim.
- **Phone sheet** (`box-shadow: 0 -8px 22px rgba(20,12,8,.22)`): the bottom sheet's top edge.
- **Map popup** (`box-shadow: 0 8px 20px rgba(20,12,8,.25)`): MapLibre popups.

### Named Rules
**The Flat Print Rule.** Cells, cards, buttons, the viewpoint card and the map controls carry no shadow; a 2–3px ink rule is how they separate from the map.

## Shapes

Square corners everywhere (0 radius, including MapLibre's control group and popups, forced to 0). Borders are printed rules: 2px solid ink for buttons, stamps, notes, selects, images and the viewpoint list; 3px solid ink for the slip's structural divisions (band, column, punch strip, viewpoint card, modal); 4px ink on the top edge of a ride stub; 1px translucent ink (rgba(35,31,28,.28)) as the hairline between items.

### Named Rules
**The Holes Rule.** Holes are the only round things: the decade rings, the punched slider thumb, the Day clock thumb, and on the map the station and place dots and photo pins. No rounded rectangles, pills or soft corners.

## Components

### Buttons
Ruled stamps. Square, 2px ink rule, stock ground, League Gothic 19px mixed case, padding 7px 11px 6px. Hover prints in Deep Stock (0.15s ease-out). Selected (`aria-selected`) and pressed (`aria-pressed`) invert to an ink fill with stock text. Disabled drops to 45% opacity with a dashed rule. Focus is a 3px red outline offset 2px. Text-link buttons (`button.lnk`) look like links: ink, 1px underline thickening to 2px on hover.

### Tabs
A row of equal ruled cells sharing their rules (grid columns of 1fr, each button overlapping its neighbour by 2px), 18px gothic, padding 8px 4px 7px. The selected tab inverts to ink. A trailing standalone button (3D models) sits outside the grid with its own padding.

### Stamps
Confidence and check status, drawn with the same rule as the map lines. League Gothic 15px uppercase, 2px rule, padding 3px 6px 2px. **High:** solid ink fill, stock text. **Medium:** outlined in ink. **Low:** dashed rule in Faded Ink. **Page-checked:** solid ink with a second 2px ink outline offset 2px (a double rule). **OCR quote:** outlined in ink. **Unchecked:** dotted Faded Ink. Event kind tags and the "estimated" tag are smaller (14px, 1.5px rule) in Faded Ink, outlined for kind and dashed for estimated. Day activity stamps: arrives solid ink, departs solid blue, stands outlined ochre.

### Punch Strip and Punched-Hole Thumb
The timeline is the slip's bottom edge. Decade cells with open 2px ink rings; a native range input spans the strip transparently, its thumb a 26px Hole-coloured disc with a 2px ink ring (the punched hole), sitting where the rings sit. Play sits in its own ruled cell at left and inverts while playing. Focus draws a 3px red outline inset.

### Day Clock
The Day view's time readout in League Gothic 44px beside a range slider whose track is a 4px ink rule and whose thumb is a 22px Hole disc with a 3px stock ring and 2px ink outline. Activity at each depot is shown as stamps in the list and as gothic labels on the map (stock ground, 2px ink rule; arrives ink, departs blue, stands ochre), which pop in over 0.35s unless reduced motion is set.

### Ride Stub Card
Each step of a ride is a stub torn from the slip: Pale Stock ground, 2px ink rule with a 4px top rule, padding 10px 12px, section head inside. A gap in the track model is stated in a note inside the stub.

### Viewpoint Card and List
Over the map, top right. The list is a details element on stock with a 2px rule and a CSS-drawn triangle that rotates when open. The card is stock with a 3px ink rule, padding 10px 12px, width min(360px, 46%), title in gothic 26px, the photo bordered by a 2px rule. On phone it spans the top of the map.

### Note Box
Statements of method and of what is not known: Pale Stock, 2px ink rule, padding 8px 10px, 14px News Cycle, a bold lead sentence.

### Charts
84px-high SVG sparklines in the column: a 2px ink line with ink points, axis ticks and labels in muted stock tones and Faded Ink, a 1.5px red vertical at the current year. Grouped series (railroads, predecessor companies) are told apart by colour and by point shape (circle, square, triangle, diamond) with a key, and every chart carries a data table.

### Map Paint Vocabulary
- **Ground:** Map Ground; modern streets as 1px hairlines (#cf9883), undated streets dashed and lighter (#e0ac98).
- **Streetcar lines:** ink, 4px, round caps. **Steam, cog and incline:** steam blue, 3.5px. **Low confidence:** the same colour, dashed (1.5, 1.75).
- **Selection:** an 11px red band under the selected line; the selected place's dot fills red. **Ride:** an 18px red band at 40% opacity under the current piece.
- **Places:** white 6px dots with a 1.5px ink ring. **Line ends not drawn beyond:** 4px Map Ground rings with a 2px blue stroke. **Photo pins:** blue discs with a casing ring (10px, 6.5px). **GPS position:** an 8px red dot with a 3px casing ring and a dashed ink search ring.
- **Routes as operated:** per-route colours (`ROUTE_COLORS`, from the data) at 4px over a 7.5px casing, offset so shared track shows each route. This palette is an open owner decision, not part of the world; do not extend it or reuse its colours elsewhere until the owner rules on it.
- **Labels:** News Cycle 12px in Faded Ink with a Map Ground halo; period street names bold italic in ink.
- **Controls:** MapLibre zoom and attribution printed on the slip: square, 2px ink rule, stock ground, no shadow. On phone the map credit starts folded into a square ruled stock cell (44px, 11px text when open), and the zoom group is hidden while the sheet is open.

## Do's and Don'ts

### Do:
- **Do** print every surface on Transfer Stock (#f1c3ae) and the map on Map Ground (#f5d6c6); a paler cell is Pale Stock (#f7dccd), never white.
- **Do** divide the slip with ink rules (3px for structure, 2px for components, 1px hairline rgba(35,31,28,.28) between items).
- **Do** keep red (#9e1c24) for the serial, the "Good on" name, the selected line and place, the ride band, the "here" point, the chart year marker and the focus ring.
- **Do** draw confidence the same way on the map and in stamps: solid high, outlined medium, dashed low.
- **Do** set buttons, tabs and the column headline in mixed case and let only the masthead, section heads, stamps, labels, #good, table heads and event dates be uppercase.
- **Do** invert to an ink fill with stock text for a selected or pressed control.
- **Do** keep 44px targets on phone and the 3px red focus outline everywhere.

### Don't:
- **Don't** put a grey basemap under white floating cards, or build anything that looks like an app-store app.
- **Don't** carry forward the replaced look: warm white paper, system sans, red and blue as general accents.
- **Don't** round a corner. Holes (rings, thumbs, map dots and pins) are the only round things.
- **Don't** add shadows to cells, buttons, cards or the viewpoint card; shadows belong only to the 3D modal, the phone sheet and map popups.
- **Don't** dash a track line or a stamp for any reason but low confidence.
- **Don't** CSS-uppercase a button, tab or headline; tests and screen readers read the text as written.
- **Don't** colour links red or blue; links print in ink with an underline.
- **Don't** print a stamp or a map label in red; check status is told by ink rules (double, solid, outlined, dotted).
- **Don't** set prose in League Gothic, or load either face from another host.
