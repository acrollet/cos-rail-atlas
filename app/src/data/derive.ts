// Everything the views need, derived from the atlas bundle (port of scripts/build_site.py).
import type { Atlas, AtlasDate, Layers, OpenEnd, Schematic, Service, StreetLabel } from './types';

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

export interface SegView {
  id: string; name: string; mode: string; operators: string[]; a: number; b: number;
  fromRaw: string; toRaw: string; confidence: string; sources: string; notes: string;
  geometrySource: string; basis: string | null; geometry: GeoJSON.Geometry;
}
export interface PlaceView {
  id: string; name: string; type: string; lat: number | null; lon: number | null; a: number; b: number;
  positionConfidence: string; location: string; source: string;
  operators: { name: string; from: string; to: string; source: string }[];
  footprint: { coordinates: [number, number][]; source: string; label: string; note: string } | null;
}
export interface EventView {
  id: string; dateRaw: string; t0: number | null; line: string; where: string; verb: string;
  confidence: string; checked: string; url: string | null; cite: string; rights: string | null;
  text: string; segments: string[]; places: string[]; scope: Scope; clip: string | null;
}
export interface ChartView { id: string; title: string; unit: string; points: [number, number, string][] }
export interface ModelInfo {
  id: string; title: string; subjects: string[]; footprint: [number, number][] | null;
  height_m?: number | null; height_sourced?: boolean; height_basis?: string;
}
export interface VehicleView { id: string; numbers: string; count: string; type: string; seating: string; length: string; builder: string; built: string; source: string }
/** A photograph at its stated camera position; bearing is the stated or evidenced direction of view (degrees from
 *  north), null where it is not known (assets/camera-positions.csv). */
export interface PhotoView { id: string; name: string; lat: number; lon: number; a: number; b: number; url: string; confidence: string; bearing: number | null; basis: string }

export interface RouteView {
  id: string; name: string; mode: string; snap: number; snapshot: string; label: string; headway: string | null;
  source: string; url: string | null; page: string | null; notes: string | null; segs: string[]; color: string;
  services: Service[];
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
}

const CHARTS: [string, string, string][] = [
  ['ser:streetcar_passengers_total', 'Colorado Springs & Interurban', 'Streetcar passengers carried'],
  ['ser:streetcar_revenue_transportation', 'Colorado Springs & Interurban', 'Streetcar revenue (USD)'],
  ['ser:streetcar_operating_income', 'Colorado Springs & Interurban', 'Streetcar operating income (USD; below 0 = deficit)'],
  ['ser:miles_of_road_operated', 'Colorado Springs & Interurban', 'Streetcar miles of road (PUC)'],
  ['ser:fare_streetcar_cents', '', 'Streetcar fare (cents)'],
  ['ser:count_motorman_street_railway', '', 'Motormen in the city directory'],
  ['ser:population_census', 'Colorado Springs, CO', 'Population, Colorado Springs (census)'],
  ['ser:vehicle_registrations_automobiles', 'Colorado', 'Automobiles registered in Colorado'],
  ['ser:daily_passenger_trains_each_way', '', 'Daily passenger trains (listed, one direction)'],
];

export function derive(A: Atlas, layers: Layers, roads: GeoJSON.FeatureCollection, models: ModelInfo[], schematics: Schematic[] = [], labels: StreetLabel[] = [], ends: OpenEnd[] = []): View {
  const opName = (id: string) => A.operators[id]?.name ?? id;
  const rights = (id: string | null) => (id ? A.sources[id]?.rights ?? null : null);
  const clip: Record<string, string> = {};
  for (const m of Object.values(A.media)) if (m.event && m.path) clip[m.event] = m.path;
  const steam = new Set(Object.values(A.segments).filter(s => s.mode !== 'streetcar').map(s => s.id));

  const segs: Record<string, SegView> = {};
  for (const s of Object.values(A.segments)) {
    segs[s.id] = {
      id: s.id, name: s.line_name, mode: s.mode, operators: (s.operators || []).map(opName),
      a: mon(s.valid_from) ?? 1887 * 12,
      b: mon(s.valid_to, true) ?? (s.mode === 'streetcar' ? SC_END : ALL_END),
      fromRaw: s.valid_from.raw, toRaw: s.valid_to.raw, confidence: s.confidence, sources: s.sources_text,
      notes: s.notes, geometrySource: s.geometry_source, basis: s.basis, geometry: s.geometry,
    };
  }
  const places: Record<string, PlaceView> = {};
  for (const p of Object.values(A.places)) {
    places[p.id] = {
      id: p.id, name: p.name, type: p.type, lat: p.lat, lon: p.lon,
      a: mon(p.valid_from) ?? T0, b: mon(p.valid_to, true) ?? ALL_END,
      positionConfidence: p.position_confidence, location: p.location_text, source: p.source_note,
      operators: (p.operators || []).map(o => ({ name: opName(o.id), from: o.from, to: o.to, source: o.source })),
      footprint: p.footprint ?? null,
    };
  }
  const events: Record<string, EventView> = {};
  const eventsBy: Record<string, string[]> = {};
  for (const e of Object.values(A.events)) {
    const g = e.segments.map(x => x.id), p = e.places.map(x => x.id);
    let sc: string = e.scope || (g.length && g.every(x => steam.has(x)) ? 'steam' : g.length || p.length ? 'streetcar' : 'other');
    sc = ({ 'system-wide': 'system', 'steam-other': 'steam', unresolved: 'streetcar' } as Record<string, string>)[sc] ?? sc;
    events[e.id] = {
      id: e.id, dateRaw: e.date.raw, t0: mon(e.date), line: e.line_name, where: e.where, verb: e.verb,
      confidence: e.confidence, checked: e.checked, url: e.source_url, cite: e.cite, rights: rights(e.source),
      text: (e.text || '').slice(0, 420), segments: g, places: p, scope: sc as Scope, clip: clip[e.id] ?? null,
    };
    for (const x of [...g, ...p]) (eventsBy[x] ??= []).push(e.id);
  }
  for (const k of Object.keys(eventsBy)) eventsBy[k].sort((a, b) => (events[a].t0 ?? 0) - (events[b].t0 ?? 0));

  const charts: ChartView[] = [];
  for (const [sid, place, title] of CHARTS) {
    const s = A.series[sid];
    if (!s) continue;
    const pts = new Map<number, [number, string]>();
    for (const p of s.points) {
      const m = /^(\d{4})$/.exec(String(p.year).trim());
      if (!m || (place && !(p.place || '').includes(place)) || p.value == null) continue;
      const y = Number(m[1]);
      if (y >= 1860 && y <= 1975 && !pts.has(y)) pts.set(y, [p.value, p.cite || p.source_url || '']);
    }
    if (pts.size >= 2) charts.push({ id: sid, title, unit: s.unit, points: [...pts].sort((a, b) => a[0] - b[0]).map(([y, [v, c]]) => [y, v, c]) });
  }
  const photos: PhotoView[] = [];
  for (const m of Object.values(A.media)) {
    if (!m.camera || !m.path || !/\.(jpe?g|png)$/i.test(m.path)) continue;
    const ys = (String(m.date?.raw ?? '').match(/1[89]\d\d/g) || ['1871']).map(Number);
    photos.push({ id: m.id, name: m.title, lat: m.camera.lat, lon: m.camera.lon, a: Math.min(...ys) - 5, b: Math.max(...ys) + 5, url: m.path, confidence: m.camera.confidence,
      bearing: m.camera.bearing ?? null, basis: m.camera.basis });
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
      source: r.source, url: r.source_url, page: r.page, notes: r.notes, segs: r.segments.map(l => l.id),
      color: ROUTE_COLORS[sn.routes.length % ROUTE_COLORS.length], services: r.services.map(id => svcById[id]).filter(Boolean),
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

/** Month index of a service's timetable date. */
export const serviceT = (sv: Service) => mon(sv.effective) ?? 0;

/** The name a street label shows in year y: a historic name whose dates include y, else today's name. */
export function labelName(l: StreetLabel, y: number): { name: string; alt: NonNullable<StreetLabel['alt']>[number] | null } {
  for (const a of l.alt ?? []) if ((a.from == null || a.from <= y) && (a.to == null || y < a.to)) return { name: a.name, alt: a };
  return { name: l.n, alt: null };
}
