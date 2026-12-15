// Everything the views need, derived from the atlas bundle (port of scripts/build_site.py).
import type { Atlas, AtlasDate, Layers, OpenEnd, Schematic, Series, SeriesPoint, Service, StreetLabel } from './types';

/** Months are counted as year*12 + (month-1). */
export const T0 = 1871 * 12;
export const T1 = 1971 * 12 + 11;
export const yearOf = (m: number) => Math.floor(m / 12);
const SC_END = 1932 * 12 + 3; // last streetcar ran 30 April 1932
const ALL_END = 1971 * 12 + 11;

/** Month index of a date: start of its range, or end (end=true). A 'by X' end with X on the 1st means gone by X. */
export function mon(d: AtlasDate | null | undefined, end = false): number | null {
  if (!d) return null;
  const s = (end ? d.to : d.from) || d.from || d.to;
  if (!s) return null;
  const m = /^(\d{4})(?:-(\d{2}))?/.exec(s);
  if (!m) return null;
  let i = Number(m[1]) * 12 + (m[2] ? Number(m[2]) - 1 : end ? 11 : 0);
  if (end && d.precision === 'by' && s.slice(8, 10) === '01') i -= 1;
  return i;
}

export type Scope = 'streetcar' | 'steam' | 'system' | 'other';

/** The wording gis data uses for a place where a turning loop is recorded but its track is not known. */
export const LOOP_UNKNOWN = /turning loop here;\s*shape not known/i;

export interface SegView {
  id: string; name: string; mode: string; operators: string[]; a: number; b: number;
  fromRaw: string; toRaw: string; confidence: string; sources: string; notes: string;
  geometrySource: string; basis: string | null; geometry: GeoJSON.Geometry; where: string;
  /** the research geometry (corners not rounded): what lengths are measured on */
  researchGeometry: GeoJSON.Geometry;
  /** GOAL-5 C3: geometries for part of the segment's life (months a..b), drawn and used instead of geometry then */
  eras: { a: number; b: number; geometry: GeoJSON.Geometry; tracks: number | null; source: string; trace: string }[];
  /** GOAL-4 A2: the plain-language summary shown first; sources, notes, basis and geometry sit behind "How this was drawn" */
  summary: string; basisShort: string;
}
export interface PlaceView {
  id: string; name: string; type: string; lat: number | null; lon: number | null; a: number; b: number;
  positionConfidence: string; location: string; source: string;
  operators: { name: string; from: string; to: string; source: string }[];
  footprint: { coordinates: [number, number][]; source: string; label: string; note: string } | null;
  fromRaw: string; toRaw: string; estimated: ('from' | 'to')[]; dateBasis: string;
  /** a source records a turning loop here but not its track: marked with a loop glyph, no track drawn */
  loopUnknown: boolean;
  /** GOAL-4 A2: plain-language summary, shown first */
  summary: string; basisShort: string;
}
export interface EventView {
  id: string; dateRaw: string; t0: number | null;
  /** last month of a span written "1919-1925" (the event held through those years); t0 otherwise (third visual review, B2) */
  t1: number | null; line: string; where: string; verb: string;
  confidence: string; checked: string; url: string | null; cite: string; rights: string | null;
  text: string; segments: string[]; places: string[]; scope: Scope; clip: string | null;
  /** reader-facing parts (owner feedback 2026-12-13): headline, plain-language type tag, readable date with its
   *  exactness, body without research bookkeeping, and the check details moved out of the body */
  headline: string; tag: string; dateText: string; dateNote: string; body: string; checkedOn: string; checkedHow: string;
  /** GOAL-4 A1: research bookkeeping, shown only under the item's "Research notes" disclosure */
  researchNote: string;
}
/** A chart series drawn in its own colour and marker shape (visual review 2, B4 and B19). */
export interface ChartGroup { key: string; label: string; color: string; shape: 'circle' | 'square' | 'triangle' | 'diamond' }
/** points: [year, value, citation, place or service, group key ('' when the chart has no groups), note] */
export interface ChartView {
  id: string; title: string; unit: string; points: [number, number, string, string, string, string][]; mixed: boolean;
  groups: ChartGroup[]; groupHead: string; note: string;
}
export interface ModelInfo {
  id: string; title: string; subjects: string[]; footprint: [number, number][] | null;
  height_m?: number | null; height_sourced?: boolean; height_basis?: string;
}
export interface VehicleView { id: string; numbers: string; count: string; type: string; seating: string; length: string; builder: string; built: string; source: string }
/** A photograph at its stated camera position; bearing is the stated or evidenced direction of view (degrees from
 *  north), null where it is not known (assets/camera-positions.csv). */
export interface PhotoView { id: string; name: string; lat: number; lon: number; a: number; b: number; url: string; confidence: string; bearing: number | null; basis: string;
  rights: string | null; credit: string | null; sourceTitle: string | null; sourceUrl: string | null; holder: string | null }

export interface RouteView {
  id: string; name: string; mode: string; snap: number; snapshot: string; label: string; headway: string | null;
  source: string; url: string | null; page: string | null; notes: string | null; segs: string[]; color: string;
  services: Service[];
  /** GOAL-4 A2: plain-language summary, shown first */
  summary: string; basisShort: string;
}
export interface Snapshot { snapshot: string; t: number; label: string; routes: string[] }

// same palette as gis/schematic-params.json; it leaves out the steam-line blue so a streetcar route is not read as steam
const ROUTE_COLORS = ['#a8321d', '#2e7d32', '#b07a12', '#6a3d9a', '#00838f', '#c2185b', '#5d4037'];

export interface View {
  segs: Record<string, SegView>;
  places: Record<string, PlaceView>;
  events: Record<string, EventView>;
  eventsBy: Record<string, string[]>;
  charts: ChartView[];
  photos: PhotoView[];
  layers: Layers;
  roads: GeoJSON.FeatureCollection;
  models: ModelInfo[];
  vehicles: VehicleView[];
  routes: Record<string, RouteView>;
  snapshots: Snapshot[];
  schematics: Schematic[];
  servicesByPlace: Record<string, Service[]>;
  /** every timetable entry (a day at the depot plays the nearest timetable) */
  allServices: Service[];
  labels: StreetLabel[];
  ends: OpenEnd[];
  /** the Day view's parameters (data/day-params.json), when present */
  dayParams?: import('./dayscene').DayParams | null;
  /** operator id -> name (segments carry operator names) */
  operatorNames?: Record<string, string>;
  /** GOAL-4 D2: timeline pictures (data/photos.json): thumbnail, full image, and the place named in the title when there is no camera position */
  thumbs?: Record<string, PhotoThumb>;
}
export interface PhotoThumb { thumb: string; full: string; w: number; h: number; place: string | null; place_basis: string | null; new: boolean }

const CHARTS: [string, string, string][] = [
  ['ser:streetcar_passengers_total', 'Colorado Springs & Interurban', 'Streetcar passengers carried'],
  ['ser:streetcar_revenue_transportation', 'Colorado Springs & Interurban', 'Streetcar revenue (USD)'],
  ['ser:streetcar_operating_income', 'Colorado Springs & Interurban', 'Streetcar operating income (USD; below 0 = deficit)'],
  ['ser:miles_of_road_operated', 'Colorado Springs & Interurban', 'Streetcar miles of road (PUC)'],
  ['ser:fare_streetcar_cents', '', 'Streetcar fare (cents)'],
  ['ser:count_motorman_street_railway', '', 'Motormen in the city directory'],
  ['ser:population_census', 'Colorado Springs, CO', 'Population, Colorado Springs (census)'],
  ['ser:vehicle_registrations_automobiles', 'Colorado', 'Automobiles registered in Colorado'],
  ['ser:daily_passenger_trains_each_way', '', 'Daily passenger trains by railroad (listed, both directions)'],
];

const TRAINS = 'ser:daily_passenger_trains_each_way', PASSENGERS = 'ser:streetcar_passengers_total';
const yearOfPoint = (p: SeriesPoint) => { const m = /^(\d{4})$/.exec(String(p.year).trim()); return m ? Number(m[1]) : null; };

/** Visual review 2, B4 (lead's default; the owner may change it): one series per railroad, both directions summed per year.
 *  The railroad is named in brackets in the station rows ("Santa Fe Station (Rio Grande; northbound ...)"), otherwise in the
 *  place text. A row naming one direction (southbound, northbound, arrivals, departures) counts once; a row with no direction
 *  gives trains each way (the unit of the series), so it counts twice. */
const RAILROADS: [RegExp, ChartGroup][] = [
  [/Rio Grande|D&RG/, { key: 'drg', label: 'Rio Grande (D&RG)', color: '#24467a', shape: 'circle' }],
  [/Santa Fe/, { key: 'atsf', label: 'Santa Fe', color: '#231f1c', shape: 'square' }],
  [/Burlington|C&S|Colorado & Southern/, { key: 'cs', label: 'Burlington / C&S', color: '#7a5146', shape: 'triangle' }],
  [/Rock Island/, { key: 'crip', label: 'Rock Island', color: '#86661a', shape: 'diamond' }],
];
export function railroadOf(place: string): ChartGroup | null {
  const br = /\(([^;)]*)/.exec(place)?.[1] ?? '';
  for (const txt of [br, place]) for (const [re, g] of RAILROADS) if (re.test(txt)) return g;
  return null;
}
const ONE_WAY = /southbound|northbound|arrivals|departures/i;
function trainsChart(s: Series, title: string): ChartView | null {
  const sum = new Map<string, { y: number; g: ChartGroup; v: number; cites: Set<string>; places: string[]; dirs: number }>();
  for (const p of s.points) {
    const y = yearOfPoint(p), g = railroadOf(p.place || '');
    if (y == null || !g || p.value == null) continue;
    const k = y + '|' + g.key, one = ONE_WAY.test(p.place || '');
    const e = sum.get(k) ?? { y, g, v: 0, cites: new Set<string>(), places: [], dirs: 0 };
    e.v += one ? p.value : 2 * p.value; e.cites.add(p.cite || p.source_url || ''); e.places.push(p.place || '');
    e.dirs |= /southbound|departures/i.test(p.place || '') ? 1 : /northbound|arrivals/i.test(p.place || '') ? 2 : 3;
    sum.set(k, e);
  }
  if (sum.size < 2) return null;
  const used = RAILROADS.map(r => r[1]).filter(g => [...sum.values()].some(e => e.g.key === g.key));
  const points = [...sum.values()].sort((a, b) => a.y - b.y || used.indexOf(a.g) - used.indexOf(b.g))
    .map(e => [e.y, e.v, [...e.cites].join('; '), e.g.label, e.g.key, e.dirs !== 3 ? 'one direction only listed' : ''] as [number, number, string, string, string, string]);
  return { id: TRAINS, title, unit: 'trains a day, both directions', points, mixed: false, groups: used, groupHead: 'Railroad',
    note: 'Each railroad is its own series: both directions added per year, points joined only between consecutive years with a source. Coverage differs by year (one timetable in some years, a whole station summary in others), so totals across railroads are not comparable.' };
}

/** Visual review 2, B19 (lead's default; the owner may change it): the 1901 census figure for the Colorado Springs Rapid
 *  Transit is shown as the predecessor of the CS&I, with its own marker. Ormes (1975) p.90 map: "CS Rapid Transit 1890 ...
 *  succeeded by CS & Interurban" (research/120-penrose-field-visit.md); 1903 city directory: "Rapid Transit Ry Co see Colorado
 *  Springs & Interurban Ry Co" (research/directories/1903-rail-excerpts.txt). */
const PRED = 'Colorado Springs Rapid Transit';
function passengersChart(s: Series, title: string, place: string): ChartView | null {
  const main: ChartGroup = { key: 'csi', label: 'Colorado Springs & Interurban', color: '#231f1c', shape: 'circle' };
  const pred: ChartGroup = { key: 'csrt', label: 'Colorado Springs Rapid Transit (predecessor)', color: '#24467a', shape: 'square' };
  const pts = new Map<number, [number, number, string, string, string, string]>();
  for (const p of s.points) {
    const y = yearOfPoint(p); if (y == null || p.value == null || pts.has(y)) continue;
    const pl = p.place || '';
    const g = pl.includes(place) ? main : pl.includes(PRED) ? pred : null;
    if (g) pts.set(y, [y, p.value, p.cite || p.source_url || '', g === pred ? PRED : pl, g.key, g === pred ? 'predecessor company; same system' : '']);
  }
  if (pts.size < 2) return null;
  const points = [...pts.values()].sort((a, b) => a[0] - b[0]);
  const groups = [main, ...(points.some(p => p[4] === pred.key) ? [pred] : [])];
  return { id: PASSENGERS, title, unit: s.unit, points, mixed: false, groups, groupHead: 'Company',
    note: groups.length > 1 ? 'The 1901 value is the Colorado Springs Rapid Transit: predecessor company; same system (Ormes 1975, p.90 map: Rapid Transit "succeeded by CS & Interurban"; 1903 city directory: "Rapid Transit Ry Co see Colorado Springs & Interurban Ry Co"). Points are joined only between consecutive years.' : '' };
}

export function derive(A: Atlas, layers: Layers, roads: GeoJSON.FeatureCollection, models: ModelInfo[], schematics: Schematic[] = [], labels: StreetLabel[] = [], ends: OpenEnd[] = []): View {
  A = { ...A, services: (A.services || []).map(sv => ({ ...sv, cite: readerClean(sv.cite), days: tidyDays(sv.days), placeNote: INFERRED_PLACE[`${sv.operator_name}|${sv.place}`] })) };
  // an entity id in reader text ("seg:drg-manitou") reads as the name of the line or place (third visual review, B7)
  const nameIds = (t: string | null | undefined) => (t || '').replace(/\b(seg|place):[\w-]+/g, id => A.segments[id]?.line_name ?? A.places[id]?.name ?? 'a recorded line');
  const opName = (id: string) => A.operators[id]?.name ?? id;
  // the catalogue's review date is bookkeeping (GOAL-4 A1)
  const rights = (id: string | null) => (id ? (A.sources[id]?.rights ?? null)?.replace(/;\s*rights review 20\d\d-\d\d-\d\d/g, '') ?? null : null);
  const clip: Record<string, string> = {};
  for (const m of Object.values(A.media)) if (m.event && m.path) clip[m.event] = m.path;
  const steam = new Set(Object.values(A.segments).filter(s => s.mode !== 'streetcar').map(s => s.id));
  const scOps = new Set(Object.values(A.segments).filter(s => s.mode === 'streetcar').flatMap(s => s.operators || []));

  const segs: Record<string, SegView> = {};
  for (const s of Object.values(A.segments)) {
    segs[s.id] = {
      id: s.id, name: s.line_name, mode: s.mode, operators: (s.operators || []).map(opName),
      a: mon(s.valid_from) ?? 1887 * 12,
      b: mon(s.valid_to, true) ?? (s.mode === 'streetcar' ? SC_END : ALL_END),
      fromRaw: s.valid_from.raw, toRaw: s.valid_to.raw, confidence: s.confidence, sources: s.sources_text,
      notes: s.notes, geometrySource: s.geometry_source, basis: s.basis, geometry: s.geometry, where: s.where ?? '',
      researchGeometry: s.geometry_research ?? s.geometry,
      eras: (s.era_geometries ?? []).map(e => ({ a: eraMonth(e.from, false), b: eraMonth(e.to, true), geometry: e.geometry, tracks: e.tracks ?? null, source: e.source, trace: e.trace })),
      summary: s.summary ?? '', basisShort: s.basis_short ?? '',
    };
  }
  const places: Record<string, PlaceView> = {};
  for (const p of Object.values(A.places)) {
    places[p.id] = {
      id: p.id, name: p.name, type: p.type, lat: p.lat, lon: p.lon,
      a: mon(p.valid_from) ?? T0, b: mon(p.valid_to, true) ?? ALL_END,
      positionConfidence: p.position_confidence, location: p.location_text, source: p.source_note,
      operators: (p.operators || []).map(o => ({ name: opName(o.id), from: o.from, to: o.to, source: tidyCite(o.source) })),
      footprint: p.footprint ?? null,
      fromRaw: p.valid_from.raw, toRaw: p.valid_to.raw, estimated: p.date_estimated ?? [], dateBasis: nameIds(p.date_basis),
      loopUnknown: LOOP_UNKNOWN.test([p.position_confidence, p.location_text, p.source_note].join(' ')),
      summary: p.summary ?? '', basisShort: p.basis_short ?? '',
    };
  }
  const events: Record<string, EventView> = {};
  const eventsBy: Record<string, string[]> = {};
  for (const e of Object.values(A.events)) {
    const g = e.segments.map(x => x.id), p = e.places.map(x => x.id);
    // an event tied only to places counts as steam when every place belongs to railroads that ran no streetcar
    // (visual review 2, B10: the 1971 Santa Fe event at the Santa Fe depot was filed as streetcar)
    const railPlace = (id: string) => { const ops = A.places[id]?.operators ?? []; return ops.length > 0 && ops.every(o => !scOps.has(o.id)); };
    let sc: string = e.scope || (g.length ? (g.every(x => steam.has(x)) ? 'steam' : 'streetcar') : p.length ? (p.every(railPlace) ? 'steam' : 'streetcar') : 'other');
    sc = ({ 'system-wide': 'system', 'steam-other': 'steam', unresolved: 'streetcar' } as Record<string, string>)[sc] ?? sc;
    events[e.id] = {
      id: e.id, dateRaw: e.date.raw, t0: mon(e.date), t1: /^\d{4}\s*[-–]\s*\d{4}$/.test((e.date.raw || '').trim()) ? mon(e.date, true) : mon(e.date), line: e.line_name, where: tidyList(e.where), verb: tidyVerb(e.verb),
      confidence: e.confidence, checked: e.checked, url: e.source_url, cite: readerClean(nameIds(e.cite)), rights: rights(e.source),
      text: tidyText(e.text), segments: g, places: p, scope: sc as Scope, clip: clip[e.id] ?? null,
      headline: e.headline || `${e.line_name}: ${tidyVerb(e.verb)}`, tag: eventTag(e.verb), dateText: readDate(e.date), ...withCheck(readerBody(tidyText(e.text)), e),
      researchNote: e.research_note ?? '',
    };
    for (const x of [...g, ...p]) (eventsBy[x] ??= []).push(e.id);
  }
  for (const k of Object.keys(eventsBy)) eventsBy[k].sort((a, b) => (events[a].t0 ?? 0) - (events[b].t0 ?? 0));

  const charts: ChartView[] = [];
  for (const [sid, place, title] of CHARTS) {
    const s = A.series[sid];
    if (!s) continue;
    if (sid === TRAINS) { const c = trainsChart(s, title); if (c) charts.push(c); continue; }
    if (sid === PASSENGERS) { const c = passengersChart(s, title, place); if (c) charts.push(c); continue; }
    const pts = new Map<number, [number, string, string]>();
    for (const p of s.points) {
      const m = /^(\d{4})$/.exec(String(p.year).trim());
      if (!m || (place && !(p.place || '').includes(place)) || p.value == null) continue;
      const y = Number(m[1]);
      if (y >= 1860 && y <= 1975 && !pts.has(y)) pts.set(y, [p.value, p.cite || p.source_url || '', p.place || '']);
    }
    // values from different places or services are not joined by a line (visual review 2, B20)
    if (pts.size >= 2) charts.push({ id: sid, title, unit: s.unit, points: [...pts].sort((a, b) => a[0] - b[0]).map(([y, [v, c, pl]]) => [y, v, c, pl, '', '']),
      mixed: new Set([...pts.values()].map(x => x[2])).size > 1, groups: [], groupHead: '', note: '' });
  }
  const photos: PhotoView[] = [];
  for (const m of Object.values(A.media)) {
    if (!m.camera || !m.path || !/\.(jpe?g|png)$/i.test(m.path)) continue;
    const ys = (String(m.date?.raw ?? '').match(/1[89]\d\d/g) || ['1871']).map(Number);
    photos.push({ id: m.id, name: m.title, lat: m.camera.lat, lon: m.camera.lon, a: Math.min(...ys) - 5, b: Math.max(...ys) + 5, url: m.path, confidence: m.camera.confidence,
      bearing: m.camera.bearing ?? null, basis: m.camera.basis,
      // visual review 2, B16: the rights basis, credit and source travel with the photograph
      rights: PD_LABEL[m.pd_basis ?? ''] ?? m.pd_basis ?? (m.source ? rights(m.source) : null), credit: m.credit,
      sourceTitle: m.source ? A.sources[m.source]?.title ?? null : null, sourceUrl: m.source ? (A.sources[m.source] as { url?: string })?.url ?? null : null,
      holder: m.source ? (A.sources[m.source] as { holder?: string })?.holder ?? null : null });
  }
  const vehicles: VehicleView[] = Object.values(A.vehicles || {}).map(v => ({
    id: v.id, numbers: v.serial_numbers, count: v.count, type: v.type, seating: v.seating, length: v.length, builder: v.builder, built: v.built, source: v.source,
  }));
  // routes as operated, grouped by the date of their source (a snapshot)
  const svcById: Record<string, Service> = {};
  for (const sv of A.services || []) svcById[sv.id] = sv;
  const routes: Record<string, RouteView> = {};
  const snaps: Record<string, Snapshot> = {};
  for (const r of Object.values(A.routes || {}).sort((a, b) => a.id.localeCompare(b.id))) {
    const sn = (snaps[r.snapshot] ??= { snapshot: r.snapshot, t: mon({ from: r.snapshot, to: r.snapshot, precision: 'day', raw: r.snapshot }) ?? 0, label: r.snapshot_label, routes: [] });
    routes[r.id] = {
      id: r.id, name: r.name, mode: r.mode, snap: sn.t, snapshot: r.snapshot, label: r.snapshot_label, headway: r.headway,
      source: tidyCite(r.source), url: r.source_url, page: r.page ? tidyCite(r.page) : r.page, notes: r.notes, segs: r.segments.map(l => l.id),
      color: ROUTE_COLORS[sn.routes.length % ROUTE_COLORS.length], services: r.services.map(id => svcById[id]).filter(Boolean),
      summary: r.summary ?? '', basisShort: r.basis_short ?? '',
    };
    sn.routes.push(r.id);
  }
  const snapshots = Object.values(snaps).sort((a, b) => a.t - b.t);
  const servicesByPlace: Record<string, Service[]> = {};
  for (const sv of A.services || []) if (sv.place) (servicesByPlace[sv.place] ??= []).push(sv);
  return { segs, places, events, eventsBy, charts, photos, layers, roads, models, vehicles, routes, snapshots, schematics, servicesByPlace, allServices: A.services || [], labels, ends: ends.filter(e => segs[e.seg]) };
}

/** Whether any event dated in year y carries a month, so the label shows the month. */
export function hasMonthlyEvents(v: View, y: number): boolean {
  return Object.values(v.events).some(e => e.t0 != null && yearOf(e.t0) === y && /^\d{4}-\d{2}/.test(e.dateRaw || ''));
}

/** The route snapshot nearest to month t (routes are known only on the dates of their sources). */
/** Routes are shown for the dated source nearest to t, but only within this many months of it: a 1903 route
 *  drawn on an 1875 or a 1960 map would show service that did not run then. */
export const SNAPSHOT_WINDOW = 10 * 12;
export function nearestSnapshot(v: View, t: number): Snapshot | null {
  const n = v.snapshots.reduce<Snapshot | null>((a, b) => (!a || Math.abs(b.t - t) < Math.abs(a.t - t) ? b : a), null);
  return n && Math.abs(n.t - t) <= SNAPSHOT_WINDOW ? n : null;
}

/** How far a timetable lies from the slider date, in words: "" within half a year, "8 months", "2 years". */
export function gapWords(months: number): string {
  const m = Math.abs(months);
  if (m < 6) return '';                 // within half a year: the timetable of that season (visual review 2, B6)
  if (m < 12) return `${m} months`;
  const y = Math.round(m / 12);
  return `${y} year${y > 1 ? 's' : ''}`;
}
/** Timetable rows placed at a depot the timetable does not name (third visual review, B14; wording decided by the
 *  overnight run of 2026-12-14, the owner may change it): the 1939 Official Guide prints "Rock Island station" with no
 *  address; the row is drawn at the joint Rio Grande depot. */
export const INFERRED_PLACE: Record<string, string> = {
  'CRI&P|place:drg-depot': 'probably the joint D&RG depot (inferred from the 1900 and 1907 Sanborn maps; the 1939 guide gives no address)',
};
/** Month index of a service's timetable date. */
/** A raw date as read: a range written "1910-07-21/1910-07-28" reads "between 1910-07-21 and 1910-07-28" (visual review 2, B28). */
export const rawDate = (r: string | null | undefined) => (r || '').replace(/(\d{4}(?:-\d\d){0,2})\/(\d{4}(?:-\d\d){0,2})/g, 'between $1 and $2');
/** "in use" text for a segment: a missing end says that no end date is recorded, not "to ?". */
/** A raw date as words ("1890-06-22/1890-10" reads "between 22 Jun 1890 and Oct 1890"); empty for none (third visual review, B17). */
export const rawWords = (r: string | null | undefined) => ((r || '').trim() ? readDate({ raw: (r || '').trim() } as AtlasDate) : '');
/** The whole "in use" phrase: dates in words; an opening known only between two dates is not stacked onto the
 *  closing ("between ... and ... to ..." read as one range, third visual review B17). */
export const lifeText = (from: string | null | undefined, to: string | null | undefined) => {
  const f = rawWords(from), t = rawWords(to);
  if (!t) return `in use from ${f || 'an unknown date'}; no end date recorded`;
  if (/^between /.test(f)) return `opened ${f}; in use to ${t}`;
  return `in use ${f || 'from an unknown date'} to ${t}`;
};
/** Plain words for the public-domain basis codes of the media manifest. */
export const PD_LABEL: Record<string, string> = {
  'published-before-1931': 'public domain (published before 1931)',
  'loc-no-known-restrictions': 'public domain; Library of Congress: no known restrictions on publication',
  'us-federal-gov-work': 'public domain (U.S. federal government work)',
  // served-media rights audit 2026-12-14: the holding institution marks the item public domain (Amon Carter Museum, DPL)
  'public-domain-mark': 'public domain (marked public domain by the holding institution)',
};
/** Pipeline labels kept out of the text a reader sees (visual review 2, B12): research-pass tags in citations, photo file
 *  numbers, "place row", the " | quote in OCR" flag, underscores in event types, unspaced lists. The data keep them. */
export const tidyCite = (c: string | null | undefined) => (c || '')
  .replace(/\s*\((?:theme [^)]*|[^)]*\bpass(?: \d+)?)\)/g, '')
  .replace(/,?\s*IMG_\d+/g, '').replace(/;\s*place row\b/g, '')
  .replace(/\(OCR,\s*/g, '(').replace(/\s*\(OCR\)|,\s*OCR\b/g, '')
  .replace(/\s*\((?:[a-z]+-)+[a-z]?\d{4}\)/g, '')   // catalogue ids such as (route-photos-0017), GOAL-4 A1
  .replace(/\bp\.(\d+)x\b/g, 'p.$10–$19')        // a page whose last digit is not legible: the range it lies in
  .replace(/\s*\(checked\)/g, '').replace(/\s*\(\s*\)/g, '')   // a check mark and empty brackets (third visual review, B15, B23)
  .replace(/[\s;,]+$/, '').trim();
/** GOAL-4 A1: research-process text (check dates, OCR, photo file numbers, file and script names, research passes).
 *  The same list is the deny-list of the parity check (tests/parity.py, READER_DENY). */
export const RESEARCH_RE = /verification 20\d\d|page-checked|checked 20\d\d|\bpass ?\d\b|\bOCR\b|IMG_\d+|\b[\w.-]+\.(?:csv|py|jpe?g|png|json|geojson|md|pdf)\b|scripts\/|traced 20\d\d|202[5-9]-\d\d-\d\d|\bloops pass\b|theme[- ]mining|duplicate row|phase[- ]?\d\b|media\/local|\bresearch\/|via research|\bplace row\b|\b(?:seg|place|evt|rt|media):[a-z0-9]/i;
/** Text a reader sees in a panel outside the research-notes disclosure, with research bookkeeping taken out: "page-checked"
 *  as a word goes, a bracket or sentence that still carries bookkeeping is dropped. The full text stays behind the disclosure. */
export function readerClean(t: string | null | undefined): string {
  let s = tidyCite(t || '')
    .replace(/\(page-checked(?:[^:()]*)?:\s*/gi, '(').replace(/\s*\(page-checked[^()]*\)/gi, '').replace(/\bpage-checked\s+(?=[a-z(])/g, '')
    .replace(/,?\s*page-checked\b/gi, '');
  s = s.replace(/\s*\([^()]*\)/g, m => (RESEARCH_RE.test(m) ? '' : m));
  s = s.split(/;\s+/).map(c => c.split(/(?<=\.)\s+(?=[A-Z])/).filter(x => !RESEARCH_RE.test(x)).join(' ').trim()).filter(Boolean).join('; ');
  return s.replace(/\s{2,}/g, ' ').trim();
}
export const tidyText = (t: string | null | undefined) => (t || '').replace(/\s*\|\s*quote in OCR: [^;|]*;?\s*/gi, ' ').trim();
export const tidyVerb = (v: string | null | undefined) => (v || '').replace(/_/g, ' ');
export const tidyList = (v: string | null | undefined) => (v || '').replace(/;(?=\S)/g, '; ');
export const tidyDays = (d: string | null | undefined) => (d || '').replace(/^see sign #$/, 'see the timetable footnote marked # (not transcribed)');
export const serviceT = (sv: Service) => mon(sv.effective) ?? 0;
/** The date of a timetable (a group of rows from one source), from its most precise row: a row dated to the year only
 *  (an added branch-line row, say) must not pull a November timetable back to January (visual review 2, B6). */
export function timetableT(g: Service[]): number {
  const rank = (sv: Service) => ({ day: 3, month: 2, range: 1, year: 0 } as Record<string, number>)[sv.effective?.precision ?? ''] ?? 0;
  const best = Math.max(...g.map(rank));
  // the month most of those rows carry (a branch table of March in a November Official Guide does not move it to March;
  // third visual review, B13); the earliest such month on a tie
  const ms = g.filter(sv => rank(sv) === best).map(serviceT), n = new Map<number, number>();
  for (const m of ms) n.set(m, (n.get(m) ?? 0) + 1);
  return [...n].sort((a, b) => b[1] - a[1] || a[0] - b[0])[0][0];
}

/** The name a street label shows in year y: a historic name whose dates include y, else today's name. */
export function labelName(l: StreetLabel, y: number): { name: string; alt: NonNullable<StreetLabel['alt']>[number] | null } {
  for (const a of l.alt ?? []) if ((a.from == null || a.from <= y) && (a.to == null || y < a.to)) return { name: a.name, alt: a };
  return { name: l.n, alt: null };
}

/* ---- event items for readers (owner feedback 2026-12-13) ---- */
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
/** "1891-12-31" -> "31 Dec 1891", "1902-03" -> "Mar 1902", "1888" -> "1888". */
export function fmtIso(iso: string): string {
  const m = /^(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?$/.exec(iso.trim());
  if (!m || (m[2] && !(Number(m[2]) >= 1 && Number(m[2]) <= 12))) return iso;
  const mo = m[2] ? MON[Number(m[2]) - 1] : '';
  return m[3] ? `${Number(m[3])} ${mo} ${m[1]}` : mo ? `${mo} ${m[1]}` : m[1];
}
/** A date as a reader says it: exact dates in words, "by 1888", "about 1926", "between ... and ...", "1902 to 1906". */
export function readDate(d: AtlasDate): string {
  const raw = (d.raw || '').trim();
  if (!raw) return 'undated';
  // (?!\d): "1890-1898" is a span of two years, not 1890 with a month "18" (third visual review, B2)
  const iso: string[] = raw.match(/\d{4}(?:-\d{2}(?!\d)){0,2}/g) ?? [];
  if (!iso.length) return raw;
  const t = raw.toLowerCase();
  const rest = raw.replace(/\d{4}(?:-\d{2}(?!\d)){0,2}/g, '').replace(/^(by|c\.|ca\.?|circa|about)\s*/i, '').replace(/[\s/–-]+/g, ' ').trim();
  if (rest && !/^(to|and)$/i.test(rest)) return raw.replace(/\d{4}(?:-\d{2}(?!\d)){0,2}/g, x => fmtIso(x));   // free text such as "Dec 23 (c.1926-27)"
  if (t.startsWith('by ')) return 'by ' + fmtIso(iso[iso.length - 1]);
  if (/^(c\.|ca\.?|circa|about)/.test(t)) return 'about ' + iso.map(fmtIso).join(' to ');
  if (iso.length > 1) return raw.includes('/') ? `between ${fmtIso(iso[0])} and ${fmtIso(iso[1])}` : `${fmtIso(iso[0])} to ${fmtIso(iso[iso.length - 1])}`;
  return fmtIso(iso[0]);
}
/** The event type as a small plain-language tag; raw type codes ("route-described", "shown_on_map") never reach the reader. */
export function eventTag(verb: string): string {
  const v = (verb || '').toLowerCase();
  const T: [RegExp, string][] = [
    [/abandon|clos|removed|ended|ceased|replaced by buses|dissolv|torn up|forfeit|discontinu/, 'closed'],
    [/^(opened|opens)\b|in.service|operated|loop service begins|in operation/, 'opened'],
    [/^extended|extending/, 'extended'],
    [/propos|plann|expected|sought|request|urge|advoca|discuss|advisement|postpon|petition/, 'planned'],
    [/rerout|reroutes|cut back|seasonal|gauge|transfer|fare|service|switch/, 'service change'],
    [/built|construct|laid|double|install|grading|rebuild|started|begun|complete|being built|engine|cutting/, 'built'],
    [/franchise|ordinance|right of way|right-of-way|authori|incorporat|charter|assessment|paving|litigation|receivership|court|appropriation|organized/, 'franchise or law'],
    [/shown_on_map|route-mapped|map/, 'map'],
    [/photo|illustration|caption|exhibit/, 'picture'],
    [/described|route|listed|named|review|history|reveal|referenc|ad\b|ad:/, 'described'],
  ];
  return T.find(([re]) => re.test(v))?.[1] ?? 'reported';
}
/** Research bookkeeping moved out of the reader's text: the page-check date goes with the check status, "Stated as ..."
 *  notes about an inexact date go with the date, and notes about the type code are dropped. */
/** The bundle's own checkedHow and checkedOn (when present) win over what is read out of the event text. */
function withCheck(rb: ReturnType<typeof readerBody>, e: { checkedHow?: string; checkedOn?: string }) {
  const on = (e.checkedOn || '').trim(), how = (e.checkedHow || '').trim();
  return { ...rb, checkedOn: on ? (/^\d{4}-\d{2}-\d{2}$/.test(on) ? fmtIso(on) : on) : rb.checkedOn, checkedHow: how || rb.checkedHow };
}
export function readerBody(text: string): { body: string; dateNote: string; checkedOn: string; checkedHow: string } {
  let body = text, dateNote = '', checkedOn = '', checkedHow = '';
  body = body.replace(/;?\s*page-checked (\d{4}-\d{2}-\d{2})(?:\s*(\([^)]*\)|against the scan(?: \([^)]*\))?))?\s*:?\s*/gi, (_m, d: string, how: string) => {
    if (!checkedOn) { checkedOn = fmtIso(d); checkedHow = (how || '').replace(/^\(|\)$/g, '').trim(); }
    return ' ';
  });
  body = body.replace(/(^|[.;|]\s*)checked p\.?\s*([\dx/]+)\s*:\s*/gi, (_m, pre: string, pg: string) => { if (!checkedHow) checkedHow = `p.${pg}`; return pre; });
  body = body.replace(/\s*\((?:checked)(?: [^)]*)?\)/gi, '');
  body = body.replace(/\s*\|\s*checked:\s*/gi, '; checked on the page: ');
  body = body.replace(/(?:^|(?<=[.;]\s))Stated as ([^.;]*?)(?:\s*\(([^)]*)\))?(?:[.;]|$)/g, (_m, a: string, b: string) => { dateNote = `stated as ${a.trim()}${b ? ' (' + b.trim() + ')' : ''}`; return ''; });
  body = body.replace(/(?:^|(?<=[.;]\s))[^.;]*\b(?:event (?:'[^']*' )?(?:used|recorded as)|outside the schema list|event outside the schema)[^.;]*[.;]?/gi, '');
  body = body.replace(/\s{2,}/g, ' ').replace(/^[\s;,.|]+|[\s;,|]+$/g, '').trim();
  body = body.replace(/^(?:text|lines?|notes?|quote)\s*:\s*/i, '');   // a field label left at the start (third visual review, B22)
  body = body ? body[0].toUpperCase() + body.slice(1) : body;
  return { body, dateNote, checkedOn, checkedHow };
}
/** One short phrase for a source's rights. */
export const rightsShort = (r: string | null) => (!r ? '' : /public.domain|pd\b|no known restrictions|federal/i.test(r) && !/unknown|not established/i.test(r) ? 'public domain' : 'rights not established');

/** An era bound ("1907" or "1907-05") as a month index: its first month for a start, its last for an end. */
export function eraMonth(d: string, end: boolean): number {
  const m = /^(\d{4})(?:-(\d{2}))?/.exec(String(d));
  if (!m) return end ? -Infinity : Infinity;
  return Number(m[1]) * 12 + (m[2] ? Number(m[2]) - 1 : end ? 11 : 0);
}
/** The era geometry of a segment in force at month t, if any. */
export const eraAt = (s: SegView, t: number) => s.eras.find(e => e.a <= t && t <= e.b) ?? null;
/** Which era geometries are in force at month t (a key for memoising viewAt). */
export const eraKey = (view: View, t: number) => Object.values(view.segs).filter(s => s.eras.length && eraAt(s, t)).map(s => `${s.id}@${s.eras.indexOf(eraAt(s, t)!)}`).join(',');
/** The view with each segment's geometry as at month t (GOAL-5 C3: the Day scene and Ride use it). Lengths stay those of
 *  the research geometry. Returns the same view when no era geometry is in force. */
export function viewAt(view: View, t: number): View {
  if (!eraKey(view, t)) return view;
  const segs: Record<string, SegView> = {};
  for (const [k, s] of Object.entries(view.segs)) { const e = eraAt(s, t); segs[k] = e ? { ...s, geometry: e.geometry } : s; }
  return { ...view, segs };
}
