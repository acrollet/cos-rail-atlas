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
export type CheckStatus = 'page' | 'ocr' | 'none';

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
  geometry: GeoJSON.LineString | GeoJSON.MultiLineString;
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
  operators?: PlaceOperator[];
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
  source_url: string | null;
  source: string | null;
  cite: string;
  text: string;
  origin_file: string;
  segments: EventLink[];
  places: EventLink[];
  scope?: 'system-wide' | 'steam-other' | 'unresolved' | string;
  scope_note?: string;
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

export interface Atlas {
  schema_version: string | number;
  sources: Record<string, Source>;
  media: Record<string, Media>;
  segments: Record<string, Segment>;
  operators: Record<string, Operator>;
  places: Record<string, Place>;
  events: Record<string, AtlasEvent>;
  series: Record<string, Series>;
  services: unknown;
  claims: Claim[];
  vehicles: Record<string, Vehicle>;
}

export interface Layers {
  topo: { id: string; year: number; scale: number; bounds: [[number, number], [number, number]]; url: string }[];
  sanborn: { id: string; bounds: [[number, number], [number, number]]; url: string }[];
}
