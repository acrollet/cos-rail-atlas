// Types for atlas/dist/atlas.json, following docs/DATA-MODEL.md.
// scripts/build_atlas.py is the writer; tests/check_types.py checks a built bundle against these keys.

/** A date with its uncertainty: "1903" is from 1903-01-01 to 1903-12-31; "by 1890-11-01" has only `to`. */
export interface AtlasDate {
  from: string | null;
  to: string | null;
  precision: 'day' | 'month' | 'year' | 'range' | 'circa' | 'by' | 'unknown' | string;
  raw: string;
}

export type Confidence = 'high' | 'medium' | 'low';
/** page: read on the page; ocr: quote found in the scanned text; secondary: rests on a secondary source only;
 *  unreachable: the source could not be reached; none: not yet checked */
export type CheckStatus = 'page' | 'ocr' | 'secondary' | 'unreachable' | 'none';

export interface Source {
  id: string;
  title: string;
  url: string | null;
  holder: string | null;
  type: string | null;
  rights: string | null;
  date: string | null;
}

export interface Media {
  id: string;
  source: string | null;
  title: string;
  area: string;
  path: string | null;
  publishable: boolean;
  pd_basis: string | null;
  credit: string | null;
  date: AtlasDate;
  camera: { lat: number; lon: number; bearing: number | null; confidence: string; basis: string } | null;
  event: string | null;
  page: string | null;
}

export interface Segment {
  id: string;
  line_name: string;
  mode: 'streetcar' | 'steam' | 'cog' | 'incline' | string;
  operators: string[];
  status: string;
  tracks: number;
  tracks_from: AtlasDate;
  scope: string;
  valid_from: AtlasDate;
  valid_to: AtlasDate;
  confidence: Confidence;
  sources_text: string;
  geometry_source: string;
  notes: string;
  basis: string | null;
  /** plain-language summary (GOAL-4 A2), shown first in the panel (atlas/entities/summaries.csv, at most 300 characters) */
  summary: string;
  /** a short phrase naming what the summary rests on */
  basis_short: string | null;
  geometry: GeoJSON.LineString | GeoJSON.MultiLineString;
  /** the research geometry, where the drawn one has its corners rounded (gis/fillet.py); length figures use it */
  geometry_research?: GeoJSON.LineString | GeoJSON.MultiLineString;
  /** the street and its ends ("W Colorado Ave from S Cascade Ave to Manitou Ave"), to tell same-named segments apart */
  where: string;
  /** the segment's geometry for part of its life, a track traced on a Sanborn sheet of that date (GOAL-5 C3) */
  era_geometries?: EraGeometry[];
}

/** A dated geometry of a segment: drawn (and used by Day and Ride) while the date is from..to (YYYY or YYYY-MM). */
export interface EraGeometry {
  from: string; to: string;
  geometry: GeoJSON.LineString | GeoJSON.MultiLineString;
  /** tracks drawn on the source (1 or 2), when it shows them */
  tracks: number | null;
  source: string;
  /** the traced feature it comes from (gis/rails/sanborn-*-track.geojson) */
  trace: string;
}

export interface Operator {
  id: string;
  name: string;
  mode: string;
  valid_from: AtlasDate;
  valid_to: AtlasDate;
  predecessor: string;
  source_note: string;
}

export interface PlaceOperator { id: string; from: string; to: string; source: string }

export interface Place {
  id: string;
  name: string;
  type: string;
  lat: number | null;
  lon: number | null;
  position_confidence: string;
  location_text: string;
  valid_from: AtlasDate;
  valid_to: AtlasDate;
  source_note: string;
  /** which ends of the valid range are best guesses with no dated source (visual review 2, A5) */
  date_estimated: ('from' | 'to')[];
  /** the evidence the estimate rests on; empty when neither end is estimated */
  date_basis: string;
  operators?: PlaceOperator[];
  footprint?: { coordinates: [number, number][]; source: string; label: string; note: string };
  /** plain-language summary (GOAL-4 A2), shown first in the panel (atlas/entities/summaries.csv, at most 300 characters) */
  summary: string;
  /** a short phrase naming what the summary rests on */
  basis_short: string | null;
}

export interface EventLink { id: string; role: string; why?: string }

export interface AtlasEvent {
  id: string;
  date: AtlasDate;
  line_name: string;
  where: string;
  verb: string;
  confidence: Confidence;
  checked: CheckStatus;
  /** how the check was made, or what a secondary-only event rests on (optional; older bundles lack it) */
  checkedHow?: string;
  /** when it was checked (optional) */
  checkedOn?: string;
  source_url: string | null;
  source: string | null;
  cite: string;
  text: string;
  origin_file: string;
  segments: EventLink[];
  places: EventLink[];
  scope?: 'system-wide' | 'steam-other' | 'unresolved' | string;
  scope_note?: string;
  /** a plain sentence, subject first, at most 80 characters, from the event's own fields (owner feedback 2026-12-13) */
  headline: string;
  /** research bookkeeping (GOAL-4 A1), moved out of the reader's text; shown only under the Research notes disclosure */
  research_note: string | null;
}

export interface SeriesPoint {
  place: string;
  year: string;
  value: number | null;
  unit: string;
  source_url: string | null;
  cite: string;
  note: string;
}

export interface Series { id: string; name: string; unit: string; points: SeriesPoint[] }

export interface Claim {
  subject: string; property: string; value: string; date: string; source: string;
  page: string; confidence: string; checked: string; preferred: string; note: string;
}

export interface Vehicle {
  id: string; serial_numbers: string; count: string; type: string; seating: string; length: string;
  motors: string; builder: string; built: string; source: string; note: string;
}

/** One train or car as listed in a timetable (research/timetables/*.csv). */
export interface Service {
  id: string; operator_name: string; train: string; name: string; direction: string; station: string;
  arr: string | null; dep: string | null; origin: string; origin_time: string; destination: string; dest_time: string;
  days: string; effective: AtlasDate; cite: string; note: string; place: string | null;
  timetable: string; timetable_url: string | null;
  /** set by the app where the depot a row is placed at is inferred, not printed (third visual review, B14) */
  placeNote?: string;
}

export interface RouteLink { id: string; source: string; note: string | null }

/** A route as operated on a dated source (atlas/entities/routes.csv, atlas/links/service-segment.csv). */
export interface Route {
  id: string; name: string; mode: string; operator: string; snapshot: string; snapshot_label: string;
  headway: string | null; source: string; source_url: string | null; page: string | null; notes: string | null;
  services: string[]; segments: RouteLink[];
  /** plain-language summary (GOAL-4 A2), shown first in the panel (atlas/entities/summaries.csv, at most 300 characters) */
  summary: string;
  /** a short phrase naming what the summary rests on */
  basis_short: string | null;
}

export interface Atlas {
  schema_version: string | number;
  sources: Record<string, Source>;
  media: Record<string, Media>;
  segments: Record<string, Segment>;
  operators: Record<string, Operator>;
  places: Record<string, Place>;
  events: Record<string, AtlasEvent>;
  series: Record<string, Series>;
  services: Service[];
  routes: Record<string, Route>;
  claims: Claim[];
  vehicles: Record<string, Vehicle>;
  /** guided stories (GOAL-5 B1, atlas/stories/*.json; build_atlas.py checks every cited id) */
  stories: Record<string, Story>;
}

/** One step of a guided story: the view it shows and the records its text rests on. */
export interface StoryStep {
  date: string;
  view: string;
  sel: string | null;
  /** [lon, lat, zoom] */
  at: [number, number, number] | null;
  /** Day clock, HHMM */
  t: string | null;
  route: string | null;
  heading: string;
  text: string;
  /** the event, source, segment, place or route ids the text rests on */
  cites: string[];
}

export interface Story {
  id: string;
  title: string;
  dek: string;
  date_from: string;
  date_to: string;
  steps: StoryStep[];
}

export interface Layers {
  /** one image (url) or, for an edition over warp_topo.py's size limit, 2 x 2 tiles in row order (north-west first), each with its bounds */
  topo: { id: string; year: number; scale: number; bounds: [[number, number], [number, number]]; url?: string; tiles?: { url: string; bounds: [[number, number], [number, number]] }[];
    /** the years of the sheets the edition is made of (the 1893 edition takes the 1894 Pikes Peak sheet west of 105° W) */
    sheets?: number[];
    /** [west, south, east, north] of the part of the box no sheet of this edition covers (blank on the map), or null */
    uncovered?: [number, number, number, number] | null }[];
  sanborn: { id: string; bounds: [[number, number], [number, number]]; url: string;
    /** GOAL-5 C2: the sheet's coverage outline, [lon, lat] points (drawn when the Sanborn base is on), and its fit in metres */
    outline?: [number, number][] | null; rms_m?: number | null; max_m?: number | null }[];
  /** [[west, south], [east, north]]: the area every topo edition covers; the map is limited to it (owner request 2026-12-13) */
  box?: [[number, number], [number, number]];
  /** per topo edition, the sides of the box its quads do not reach (empty when covered) */
  topo_gaps?: Record<string, string[]>;
  /** GOAL-5 C3-C5: track traced on Sanborn sheets (any edition), drawn on the Sanborn base only: the sheets give the
   *  edition a track was drawn on, not when it was laid or taken up. Properties: id, sheet, edition, kind, label, segment, source. */
  sanborn_track?: GeoJSON.FeatureCollection;
}

/** A generated schematic diagram (scripts/build_schematic.py -> data/schematic.json). */
export interface Schematic {
  snapshot: string; label: string; width: number; height: number;
  routes: { id: string; name: string; color: string }[];
  lines: { route: string | null; color: string; segments: string[]; points: [number, number][] }[];
  stops: { x: number; y: number; terminal: boolean; junction: boolean; label: string | null }[];
  params: Record<string, unknown>;
}

/** A street label point (scripts/build_app_data.py -> data/labels.json). `alt` are names in use at other dates. */
/** An end of a line that stops short of the network for a stated reason (gis/geometry-exceptions.csv). */
export interface OpenEnd { seg: string; lon: number; lat: number; reason: string }

export interface StreetLabel {
  n: string; x: number; y: number; a: number; since?: number;
  alt?: { name: string; from: number | null; to: number | null; source: string; url: string | null; note: string }[];
}
