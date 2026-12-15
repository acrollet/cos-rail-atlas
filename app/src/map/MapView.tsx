import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react';
import { FEATURES } from '../features';
import maplibregl, { type Map as MLMap, type ExpressionSpecification } from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import type { View } from '../data/load';
import { yearOf, labelName, eraAt } from '../data/derive';
import { boundsOf, circle, along, homeBounds, type LonLat } from '../data/geo';
import type { PhotoView } from '../data/derive';
import type { DayLayer } from './DayLayer';
import type { DayScene, VehicleNow } from '../data/dayscene';
import type { DayKit } from '../data/dayKit';

const reduced = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
/** Height of the phone's panel sheet over the map's lower edge, so a fit keeps its subject above the sheet. */
function sheetCover(m: MLMap): number {
  const mr = m.getContainer().getBoundingClientRect(), sr = document.getElementById('sheet')?.getBoundingClientRect();
  return sr && sr.top < mr.bottom && sr.top > mr.top ? mr.bottom - sr.top : 0;
}
/** Route casing: every route colour is drawn on a white edge, so it keeps at least 3:1 contrast on any base layer. */
export const CASING = '#fff6f0';
const CREDIT = 'Roads: US Census TIGER 2024, shown from their subdivision plat year (City of Colorado Springs; approximate). Overlays: USGS, Library of Congress (Sanborn). Curve shapes at street corners are drawn to a nominal radius, not surveyed.';

export type Base = 'roads' | 'topo' | 'sanborn';
export interface MapPos { lat: number; lon: number; zoom: number }
/** A move asked for by the app: ms is the easing time (a guided story's step); 0 or unset jumps. Reduced motion always jumps. */
export type MapJump = MapPos & { ms?: number };

interface Props {
  view: View;
  t: number;
  base: Base;
  sel: string | null;
  fitKey: number; // bump to fit the map to the selection
  initialPos: MapPos | null;
  jump: MapJump | null; // move the map here when it changes
  onSelect: (id: string) => void;
  onMove: (p: MapPos) => void;
  onModel: (id: string) => void;
  onFail?: () => void;
  routesSnap?: string | null; // when set, colour the map by the routes of this snapshot date
  rideRoute?: string | null;  // ride the line: draw only this route
  focusSeg?: string | null;   // ride the line: the current segment, highlighted and brought into view
  here?: LonLat | null;       // field mode: the point and its search ring
  picking?: boolean;          // field mode: the next click on the map picks the point
  onPick?: (lat: number, lon: number) => void;
  viewpoint?: PhotoView | null; // photo viewpoint: fly to the camera position (and, where stated, turn to its bearing)
  onViewpoint?: (id: string) => void;
  /** a click on the map that hits no line, place, route, footprint or photo */
  onEmpty?: () => void;
  dayMarks?: DayMark[] | null; // a day at the depot: depots with a train arriving, standing or departing at the clock minute
  /** a day at the depot: the moving scene, the clock (fractional minutes, read every frame), whether it runs smoothly
   *  (playing without reduced motion), the whole clock minute (redraw when it changes) and the vehicle followed */
  day?: { kit: DayKit; scene: DayScene; clock: { current: number }; animate: boolean; minute: number; follow: string | null;
    onFollow: (id: string | null, why?: string) => void } | null;
  children?: ReactNode;   // overlays drawn over the map (viewpoint card)
  /** notices and the Day legend, stacked at the map's lower left above the credit bar (third visual review, A1) */
  notes?: ReactNode;
  legend?: ReactNode;
}
/** A depot with activity at the day view's clock minute; drawn at the depot only, never between depots. */
export interface DayMark { id: string; lon: number; lat: number; name: string; kind: 'arrives' | 'departs' | 'stands' | 'mixed'; label: string }
const DAY_COLOR: ExpressionSpecification = ['match', ['get', 'kind'], 'arrives', '#231f1c', 'departs', '#24467a', 'stands', '#86661a', '#5b3a30'];
/** How far the drawn line of sight runs from the camera (a guide to the direction, not the extent of the view). */
export const SIGHT_M = 2500;
export const HERE_R = 150;

/** Streetcars print in the slip's ink, steam in its second ink; the red overprint marks the selection. */
export const INK = '#231f1c', BLUE = '#24467a', RED = '#9e1c24', MAPGROUND = '#f5d6c6';
/** GOAL-5 D2: assumed (not sourced) 3D parts and heights, one colour everywhere: the models' plain grey (184, 184, 184;
 *  models/src/common.py), the key's swatch (.as-sw) and the tilted map's assumed building heights. */
export const ASSUMED_GREY = '#b8b8b8';
/** Cog railway and inclines (owner 2026-12-13): their own ink, a thin line with rack teeth across it. */
export const COG = '#2f6b3f';
const corners = (b: [[number, number], [number, number]]): [[number, number], [number, number], [number, number], [number, number]] => {
  const [[s, w], [n, e]] = b;
  return [[w, n], [e, n], [e, s], [w, s]];
};
type Bounds = [[number, number], [number, number]];
type Overlay = { id: string; bounds: Bounds; url?: string; tiles?: { url: string; bounds: Bounds }[] };
/** One image source per overlay, or one per tile when the overlay was cut 2 x 2 (gis/topo/warp_topo.py, 'tiles'):
 * each tile is drawn at its own bounds. Layer ids: 'ov-<id>' or 'ov-<id>-t<row><col>' in tile order. */
export function overlayParts(o: Overlay): { id: string; url: string; bounds: Bounds }[] {
  if (o.tiles?.length) return o.tiles.map((t, i) => ({ id: `ov-${o.id}-t${Math.floor(i / 2)}${i % 2}`, url: t.url, bounds: t.bounds }));
  return o.url ? [{ id: 'ov-' + o.id, url: o.url, bounds: o.bounds }] : [];
}
/** Show or hide an overlay; its image is fetched only the first time it is shown (GOAL-4 D4: overlays on demand). */
function showOverlay(m: MLMap, o: Overlay, on: boolean) {
  for (const p of overlayParts(o)) {
    if (!m.getLayer(p.id)) {
      if (!on) continue;
      m.addSource(p.id, { type: 'image', url: p.url, coordinates: corners(p.bounds) });
      m.addLayer({ id: p.id, type: 'raster', source: p.id, layout: { visibility: 'none' }, paint: { 'raster-opacity': 0.88 } }, 'roads-undated');
    }
    m.setLayoutProperty(p.id, 'visibility', on ? 'visible' : 'none');
  }
}
/** The track as map features: one per segment, or (GOAL-5 C3) for a segment with era geometries (a track traced on a
 *  Sanborn sheet of that date) one per stretch of its life: its own geometry outside the eras, each era's geometry inside
 *  it; the time filter (properties a, b) picks one. Era features carry the trace id as property era. */
export function segFeaturesOf(view: View): GeoJSON.Feature[] {
  return Object.values(view.segs).flatMap(s => {
    const f = (g: GeoJSON.Geometry, a: number, b: number, era?: string): GeoJSON.Feature => ({ type: 'Feature', geometry: g,
      properties: { id: s.id, name: s.name, steam: s.mode !== 'streetcar', cog: s.mode === 'cog' || s.mode === 'incline', low: s.confidence === 'low', a, b, ...(era ? { era } : {}) } });
    if (!s.eras.length) return [f(s.geometry, s.a, s.b)];
    const out: GeoJSON.Feature[] = []; let from = s.a;
    for (const e of [...s.eras].sort((x, y) => x.a - y.a)) {
      const ea = Math.max(e.a, s.a), eb = Math.min(e.b, s.b);
      if (ea > eb) continue;
      if (from <= ea - 1) out.push(f(s.geometry, from, ea - 1));
      out.push(f(e.geometry, ea, eb, e.trace || 'era')); from = eb + 1;
    }
    if (from <= s.b) out.push(f(s.geometry, from, s.b));
    return out;
  });
}
export const inTime = (t: number): ExpressionSpecification => ['all', ['<=', ['get', 'a'], t], ['>=', ['get', 'b'], t]];

export function nearestTopo(view: View, t: number) {
  const y = yearOf(t);
  return view.layers.topo.reduce((a, b) => (Math.abs(b.year - y) < Math.abs(a.year - y) ? b : a), view.layers.topo[0]);
}
/** GOAL-5 C2: the Sanborn sheets on screen and how closely they are placed, for the credit:
 *  "Sanborn 1907 sheets 61, 63, 99 (outlined), placed to within about 5 m (RMS 3.7–4.7 m)." */
export function sanbornCredit(view: View): { short: string; long: string } | null {
  const S = view.layers.sanborn;
  if (!S.length) return null;
  const nums = S.map(o => String(Number((/(\d+)$/.exec(o.id) ?? ['', o.id])[1]) || o.id)).join(', ');
  const r = S.map(o => o.rms_m).filter((x): x is number => typeof x === 'number');
  const fit = r.length === S.length ? `, placed to within about ${Math.ceil(Math.max(...r))} m (RMS ${Math.min(...r).toFixed(1)}–${Math.max(...r).toFixed(1)} m)` : '';
  const short = `Sanborn 1907 sheets ${nums}`;
  const tr = [...new Set((view.layers.sanborn_track?.features ?? []).map(f => String(f.properties?.edition ?? '').replace(/^\D+/, '')))].filter(Boolean).sort();
  return { short, long: `${short} (outlined)${fit}.${tr.length ? ` Dashed: track traced on Sanborn sheets (${tr.join(', ')} editions; dated by the sheet only).` : ''}` };
}
/** A traced Sanborn track's hover text: what the sheet draws, and which sheet. */
export function sanbornTrackText(p: Record<string, unknown> | null | undefined): string {
  const sh = String(p?.sheet ?? ''), n = Number((/(\d+)$/.exec(sh) ?? ['', ''])[1]);
  return `Sanborn track, ${p?.edition ?? ''} sheet ${n || sh}: ${p?.label ?? p?.kind ?? ''}`;
}
const MO3 = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
/** The topo edition's name for readers: "1909", or "1893–94" where a later sheet fills part of it (third visual review, A3). */
export function topoEdition(o: { year: number; sheets?: number[] }): string {
  const more = (o.sheets ?? []).filter(y => y !== o.year);
  return more.length ? `${o.year}–${String(Math.max(...more)).slice(2)}` : String(o.year);
}
/** What the topo base shows at date t, for the credit and the note over the map. */
export function topoCredit(view: View, t: number): { short: string; long: string } | null {
  if (!view.layers.topo.length) return null;
  const o = nearestTopo(view, t), ed = topoEdition(o), y = yearOf(t);
  const more = (o.sheets ?? []).filter(x => x !== o.year);
  const base = `USGS 1:${o.scale.toLocaleString('en-US')} topographic map, ${ed} edition${more.length ? ` (the ${more.join(', ')} Pikes Peak sheet west of 105° W)` : ''}`;
  const when = y !== o.year ? ` Map printed in ${o.year}; lines drawn are for ${MO3[t % 12]} ${y}.` : '';
  return { short: `Base: USGS topo, ${ed} edition.${when}`, long: `Topo base: ${base}.${when}` };
}

/** The prototype's hash form (#y=&m=&sel=&layer=), for the Leaflet fallback page. */
export function legacyHash(): string {
  const q = new URLSearchParams(location.hash.replace(/^#/, ''));
  const d = /^(\d{4})-(\d{2})/.exec(q.get('date') ?? '');
  const parts = d ? [`y=${d[1]}`, `m=${Number(d[2])}`] : [];
  if (q.get('sel')) parts.push('sel=' + q.get('sel'));
  if (q.get('layer')) parts.push('layer=' + q.get('layer'));
  return parts.length ? '#' + parts.join('&') : '';
}

export function MapView({ view, t, base, sel, fitKey, initialPos, jump, onSelect, onMove, onModel, onEmpty, onFail, routesSnap = null, rideRoute = null, focusSeg = null, here = null, picking = false, onPick, viewpoint = null, onViewpoint, dayMarks = null, day = null, children, notes = null, legend = null }: Props) {
  const attrib = useRef<maplibregl.AttributionControl | null>(null);
  const preFollow = useRef<{ center: [number, number]; zoom: number } | null>(null);
  // the left edge of the map is in view while a topo edition with a blank strip there is shown (A4)
  const [westGap, setWestGap] = useState(false);
  const div = useRef<HTMLDivElement>(null);
  const map = useRef<MLMap | null>(null);
  const ready = useRef(false);
  const [failed, setFailed] = useState<string | null>(null);
  const cb = useRef({ onSelect, onMove, onModel, onPick, picking, onViewpoint, onEmpty });
  cb.current = { onSelect, onMove, onModel, onPick, picking, onViewpoint, onEmpty };
  const layer = useRef<DayLayer | null>(null);
  const vehicleAt = useRef<(p: { x: number; y: number }) => VehicleNow | null>(() => null);
  const followRef = useRef<string | null>(null);
  const dayRef = useRef(day); dayRef.current = day;

  useEffect(() => {
    const segFeatures = segFeaturesOf(view);
    const placeFeatures: GeoJSON.Feature[] = Object.values(view.places).filter(p => p.lat != null && p.lon != null).map(p => ({
      type: 'Feature', geometry: { type: 'Point', coordinates: [p.lon as number, p.lat as number] },
      properties: { id: p.id, name: p.loopUnknown ? `${p.name} (turning loop here; shape not known)` : p.name, a: p.a, b: p.b, loop: p.loopUnknown },
    }));
    const photoFeatures: GeoJSON.Feature[] = view.photos.map(p => ({
      type: 'Feature', geometry: { type: 'Point', coordinates: [p.lon, p.lat] },
      properties: { id: p.id, name: p.name, url: p.url, a: p.a * 12, b: p.b * 12 + 11, brg: p.bearing ?? -1 },
    }));
    const footprints: GeoJSON.Feature[] = view.models.filter(x => x.footprint).map(x => {
      const pl = x.subjects.map(id => view.places[id]).find(Boolean);
      return { type: 'Feature', geometry: { type: 'Polygon', coordinates: [[...(x.footprint as [number, number][]), (x.footprint as [number, number][])[0]]] },
        properties: { id: x.id, name: (FEATURES.models ? '3D model: ' : '') + x.title, a: pl?.a ?? 0, b: pl?.b ?? 99999, h: x.height_m ?? 0, hs: !!x.height_sourced } };
    });
    // routes as operated: one feature per (route, segment); routes sharing a segment are drawn side by side
    const routeFeatures: GeoJSON.Feature[] = [];
    for (const sn of view.snapshots) {
      const on: Record<string, string[]> = {};
      for (const rid of sn.routes) for (const sid of view.routes[rid].segs) (on[sid] ??= []).push(rid);
      for (const [sid, rids] of Object.entries(on)) {
        const sg = view.segs[sid];
        const g = sg ? (eraAt(sg, Number(sn.snapshot.slice(0, 4)) * 12 + Number(sn.snapshot.slice(5, 7) || 1) - 1)?.geometry ?? sg.geometry) : null;
        if (!g) continue;
        rids.forEach((rid, i) => routeFeatures.push({ type: 'Feature', geometry: g,
          properties: { id: rid, seg: sid, name: view.routes[rid].name, color: view.routes[rid].color, snap: sn.snapshot, off: (i - (rids.length - 1) / 2) * 4.5 } }));
      }
    }
    // buildings traced on georeferenced Sanborn sheets: clicking one opens its place
    for (const p of Object.values(view.places)) {
      if (!p.footprint) continue;
      footprints.push({ type: 'Feature', geometry: { type: 'Polygon', coordinates: [p.footprint.coordinates] },
        properties: { id: p.id, place: true, name: `${p.name} (${p.footprint.source})`, a: p.a, b: p.b } });
    }
    const endFeatures: GeoJSON.Feature[] = view.ends.map(e => ({ type: 'Feature', geometry: { type: 'Point', coordinates: [e.lon, e.lat] },
      properties: { id: e.seg, name: 'Line not drawn beyond here: ' + e.reason, a: view.segs[e.seg].a, b: view.segs[e.seg].b } }));
    // the opening view holds the whole local network, derived from the data (not a constant): see homeBounds
    const HOME = homeBounds(view);
    (window as unknown as { __atlasHome: [LonLat, LonLat] }).__atlasHome = HOME;
    let m: MLMap;
    try {
    m = new maplibregl.Map({
      container: div.current as HTMLDivElement,
      style: {
        version: 8,
        sources: {
          roads: { type: 'geojson', data: view.roads },
          segs: { type: 'geojson', data: { type: 'FeatureCollection', features: segFeatures } },
          places: { type: 'geojson', data: { type: 'FeatureCollection', features: placeFeatures } },
          photos: { type: 'geojson', data: { type: 'FeatureCollection', features: photoFeatures } },
          footprints: { type: 'geojson', data: { type: 'FeatureCollection', features: footprints } },
          // GOAL-5 C2: what each georeferenced Sanborn sheet covers, outlined when the Sanborn base is on
          'sanborn-outline': { type: 'geojson', data: { type: 'FeatureCollection', features: view.layers.sanborn.filter(o => o.outline && o.outline.length > 2)
            .map(o => ({ type: 'Feature', geometry: { type: 'Polygon', coordinates: [[...o.outline!, o.outline![0]]] }, properties: { id: o.id } })) } },
          routes: { type: 'geojson', data: { type: 'FeatureCollection', features: routeFeatures } },
          // GOAL-5 C3-C5: track traced on Sanborn sheets, shown on the Sanborn base only (dated by its sheet's edition only)
          'sanborn-track': { type: 'geojson', data: view.layers.sanborn_track ?? { type: 'FeatureCollection', features: [] } },
          ends: { type: 'geojson', data: { type: 'FeatureCollection', features: endFeatures } },
          here: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } },
          day: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } },
          sight: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } },
        },
        layers: [
          { id: 'bg', type: 'background', paint: { 'background-color': MAPGROUND } },
          // streets appear from the year their subdivision plat was recorded (property y); pieces with no plat date
          // (section-line roads, highways, unplatted land) are drawn in every year, fainter and dashed
          { id: 'roads-undated', type: 'line', source: 'roads', filter: ['!', ['has', 'y']], paint: { 'line-color': '#e0ac98', 'line-width': 1, 'line-dasharray': [3, 2] } },
          { id: 'roads', type: 'line', source: 'roads', filter: ['has', 'y'], paint: { 'line-color': '#cf9883', 'line-width': 1 } },
          { id: 'sanborn-outline', type: 'line', source: 'sanborn-outline', layout: { visibility: 'none' }, paint: { 'line-color': '#231f1c', 'line-width': 1, 'line-opacity': 0.8 } },
          { id: 'sanborn-track', type: 'line', source: 'sanborn-track', layout: { visibility: 'none', 'line-cap': 'butt' },
            paint: { 'line-color': INK, 'line-width': ['interpolate', ['linear'], ['zoom'], 14, 1.2, 18, 2.4], 'line-dasharray': [2.5, 1.5] } },
          { id: 'footprints', type: 'fill', source: 'footprints', paint: { 'fill-color': ['case', ['to-boolean', ['get', 'place']], '#8a7c64', '#b5543c'], 'fill-opacity': 0.55, 'fill-outline-color': '#22201c' } },
          // modelled buildings stand up when the map is tilted (right-drag or the compass button): brown where the
          // height comes from a cited source, grey where it is assumed
          { id: 'footprints-3d', type: 'fill-extrusion', source: 'footprints', filter: ['>', ['coalesce', ['get', 'h'], 0], 0],
            layout: { visibility: 'none' },
            paint: { 'fill-extrusion-color': ['case', ['to-boolean', ['get', 'hs']], '#b5543c', ASSUMED_GREY], 'fill-extrusion-height': ['get', 'h'], 'fill-extrusion-opacity': 0.9 } },
          // a light edge under the lines on the darker topo and Sanborn bases (shown only there), for contrast
          { id: 'seg-case', type: 'line', source: 'segs', layout: { visibility: 'none', 'line-cap': 'round' }, paint: { 'line-color': CASING, 'line-width': 7, 'line-opacity': 0.85 } },
          { id: 'seg-sel', type: 'line', source: 'segs', filter: ['==', ['get', 'id'], ''], paint: { 'line-color': RED, 'line-width': 11 }, layout: { 'line-cap': 'round' } },
          { id: 'seg-solid', type: 'line', source: 'segs', filter: ['!', ['get', 'low']],
            paint: { 'line-color': ['case', ['get', 'cog'], COG, ['get', 'steam'], BLUE, INK], 'line-width': ['case', ['get', 'cog'], 2.5, ['get', 'steam'], 3.5, 4] }, layout: { 'line-cap': 'round' } },
          { id: 'seg-low', type: 'line', source: 'segs', filter: ['get', 'low'],
            paint: { 'line-color': ['case', ['get', 'cog'], COG, ['get', 'steam'], BLUE, INK], 'line-width': ['case', ['get', 'cog'], 2.5, ['get', 'steam'], 3.5, 4], 'line-dasharray': [1.5, 1.75] } },
          // the rack: short teeth across the cog and incline lines (a wide line dashed into ticks)
          { id: 'seg-rack', type: 'line', source: 'segs', filter: ['get', 'cog'],
            paint: { 'line-color': COG, 'line-width': 8, 'line-dasharray': [0.25, 0.9] } },
          // ride the line: a wide red overprint band under the route marks the current segment
          { id: 'ride-cur', type: 'line', source: 'segs', filter: ['==', ['get', 'id'], ''], paint: { 'line-color': RED, 'line-width': 18, 'line-opacity': 0.4 }, layout: { 'line-cap': 'round' } },
          { id: 'routes-case', type: 'line', source: 'routes', filter: ['==', ['get', 'snap'], ''],
            paint: { 'line-color': CASING, 'line-width': 7.5, 'line-offset': ['get', 'off'] }, layout: { 'line-cap': 'round', 'line-join': 'round' } },
          { id: 'routes', type: 'line', source: 'routes', filter: ['==', ['get', 'snap'], ''],
            paint: { 'line-color': ['get', 'color'], 'line-width': 4, 'line-offset': ['get', 'off'] }, layout: { 'line-cap': 'round', 'line-join': 'round' } },
          { id: 'ends', type: 'circle', source: 'ends',
            paint: { 'circle-radius': 4, 'circle-color': MAPGROUND, 'circle-stroke-color': BLUE, 'circle-stroke-width': 2 } },
          // a turning loop recorded in a source whose track is not known: a ring round the place, not a drawn track
          { id: 'loop-glyph', type: 'circle', source: 'places', filter: ['==', ['get', 'loop'], true],
            paint: { 'circle-radius': 10.5, 'circle-color': 'rgba(0,0,0,0)', 'circle-stroke-color': INK, 'circle-stroke-width': 1.6, 'circle-stroke-opacity': 0.85 } },
          { id: 'places', type: 'circle', source: 'places',
            paint: { 'circle-radius': 6, 'circle-color': '#fff', 'circle-stroke-color': INK, 'circle-stroke-width': 1.5 } },
          // photo viewpoint: the line of sight along the stated bearing, and the camera position
          { id: 'sight-line', type: 'line', source: 'sight', filter: ['==', ['geometry-type'], 'LineString'],
            paint: { 'line-color': INK, 'line-width': 2.5, 'line-dasharray': [3, 2] } },
          { id: 'sight-cam', type: 'circle', source: 'sight', filter: ['==', ['geometry-type'], 'Point'],
            paint: { 'circle-radius': 10, 'circle-color': BLUE, 'circle-stroke-color': '#fff6f0', 'circle-stroke-width': 3 } },
          { id: 'photos', type: 'circle', source: 'photos',
            paint: { 'circle-radius': 6.5, 'circle-color': BLUE, 'circle-stroke-color': '#fff6f0', 'circle-stroke-width': 2 } },
          // a day at the depot: a ring at each depot with a train there at the clock minute (no positions between depots)
          { id: 'day-halo', type: 'circle', source: 'day', paint: { 'circle-radius': 16, 'circle-color': 'rgba(255,246,240,0.8)', 'circle-stroke-color': DAY_COLOR, 'circle-stroke-width': 2 } },
          { id: 'day-act', type: 'circle', source: 'day', paint: { 'circle-radius': 8, 'circle-color': DAY_COLOR, 'circle-stroke-color': '#fff6f0', 'circle-stroke-width': 2 } },
          { id: 'here-ring', type: 'line', source: 'here', filter: ['==', ['geometry-type'], 'Polygon'], paint: { 'line-color': INK, 'line-width': 2, 'line-dasharray': [2, 1.5] } },
          { id: 'here-pt', type: 'circle', source: 'here', filter: ['==', ['geometry-type'], 'Point'],
            paint: { 'circle-radius': 8, 'circle-color': RED, 'circle-stroke-color': '#fff6f0', 'circle-stroke-width': 3 } },
        ],
      },
      ...(initialPos ? { center: [initialPos.lon, initialPos.lat] as [number, number], zoom: initialPos.zoom }
        : { bounds: HOME, fitBoundsOptions: { padding: 20 } }),
      ...(view.layers.box ? { maxBounds: view.layers.box } : {}),
      attributionControl: false,
    });
    } catch (e) {
      // no WebGL (old browser, locked-down viewer): keep the rest of the app working
      setFailed(String((e as Error)?.message ?? e));
      onFail?.();
      return;
    }
    m.addControl(new maplibregl.NavigationControl({ showCompass: true, visualizePitch: true }), 'top-left');
    const tilt = () => { if (m.getLayer('footprints-3d')) m.setLayoutProperty('footprints-3d', 'visibility', m.getPitch() > 10 ? 'visible' : 'none'); };
    m.on('pitchend', tilt); m.on('load', tilt);
    attrib.current = new maplibregl.AttributionControl({ compact: true, customAttribution: CREDIT });
    m.addControl(attrib.current);
    // the notes and the Day legend sit above the credit bar, whose height depends on the window width (A1)
    const br = m.getContainer().querySelector('.maplibregl-ctrl-bottom-right');
    const meas = () => { const h = br?.getBoundingClientRect().height ?? 0; m.getContainer().style.setProperty('--attrib-h', `${Math.ceil(h)}px`); };
    if (br && typeof ResizeObserver === 'function') new ResizeObserver(meas).observe(br);
    meas();
    // on a phone the credit starts folded behind its button, so it does not cover the strip of map above the punch strip
    if (window.matchMedia('(max-width: 860px)').matches) m.once('load', () => m.getContainer().querySelector('.maplibregl-ctrl-attrib')?.classList.remove('maplibregl-compact-show'));
    const tip = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 8 });
    const hoverable = ['seg-solid', 'seg-low', 'routes', 'places', 'photos', 'footprints', 'ends', 'day-act', 'sanborn-track'];
    for (const l of hoverable) {
      m.on('mousemove', l, e => {
        if (vehicleAt.current(e.point)) { tip.remove(); return; }   // a vehicle on top wins (day view)
        m.getCanvas().style.cursor = 'pointer';
        const f = e.features?.[0];
        if (f) tip.setLngLat(e.lngLat).setText(l === 'sanborn-track' ? sanbornTrackText(f.properties) : (l === 'photos' ? 'Photo: ' : '') + f.properties.name).addTo(m);
      });
      m.on('mouseleave', l, () => { m.getCanvas().style.cursor = ''; tip.remove(); });
    }
    // field mode: a click picks the point (and does nothing else)
    m.on('click', e => {
      if (cb.current.picking) { cb.current.onPick?.(e.lngLat.lat, e.lngLat.lng); return; }
      // a click on empty map clears the selection (owner feedback 2026-12-13 21:11); not on a vehicle in the Day view
      const ls = ['seg-solid', 'seg-low', 'places', 'ends', 'routes', 'footprints', 'photos'].filter(l => m.getLayer(l));
      if (cb.current.onEmpty && !vehicleAt.current(e.point) && !m.queryRenderedFeatures(e.point, { layers: ls }).length) cb.current.onEmpty();
    });
    for (const l of ['seg-solid', 'seg-low', 'places', 'ends']) m.on('click', l, e => {
      if (cb.current.picking || vehicleAt.current(e.point)) return;
      if (e.features?.length && m.queryRenderedFeatures(e.point, { layers: ['routes'] }).length) return; // a route line on top wins
      const id = e.features?.[0]?.properties.id; if (id) cb.current.onSelect(id);
    });
    m.on('click', 'routes', e => { if (cb.current.picking || vehicleAt.current(e.point)) return; const id = e.features?.[0]?.properties.id; if (id) cb.current.onSelect(id); });
    m.on('click', 'footprints', e => {
      if (cb.current.picking || vehicleAt.current(e.point)) return;
      const f = e.features?.[0]; if (!f) return;
      if (f.properties.place) cb.current.onSelect(f.properties.id); else cb.current.onModel(f.properties.id);
    });
    m.on('click', 'photos', e => {
      if (cb.current.picking || vehicleAt.current(e.point)) return;
      const f = e.features?.[0];
      if (!f) return;
      const el = document.createElement('div');
      const b = document.createElement('b'); b.textContent = f.properties.name; el.appendChild(b);
      const img = document.createElement('img'); img.src = f.properties.url; img.alt = f.properties.name; img.style.maxWidth = '220px'; img.style.display = 'block';
      el.appendChild(img);
      const known = Number(f.properties.brg) >= 0;
      const go = document.createElement('button');
      go.className = 'b vp-go'; go.type = 'button'; go.dataset.photo = f.properties.id;
      go.textContent = known ? 'View from here' : 'Go to the camera position';
      go.title = known ? 'Fly to where the photographer stood and turn to the direction of view' : 'Fly to where the photographer stood; the direction of view is not known';
      const pop = new maplibregl.Popup({ maxWidth: '260px' }).setLngLat(e.lngLat).setDOMContent(el).addTo(m);
      go.addEventListener('click', () => { pop.remove(); cb.current.onViewpoint?.(f.properties.id); });
      el.appendChild(go);
      if (!known) { const q = document.createElement('p'); q.className = 'meta'; q.textContent = 'Direction of view not known.'; el.appendChild(q); }
    });
    // the position written into the link is the centre of the part of the map the user sees: on a phone the panel
    // sheet covers the lower part, so that is the centre above the sheet (visual review 2, A13); an at= link is
    // opened the same way, so a link opens where it was taken
    m.on('moveend', () => {
      if (followRef.current) return;      // following a vehicle: the link is written once following stops
      const under = sheetCover(m), cv = m.getContainer();
      const c = under ? m.unproject([cv.clientWidth / 2, (cv.clientHeight - under) / 2]) : m.getCenter();
      cb.current.onMove({ lat: c.lat, lon: c.lng, zoom: m.getZoom() });
    });
    // owner request 2026-12-13: no zooming out past the topo coverage box; maxBounds keeps panning inside it, and the
    // minimum zoom is the one at which the box just fills the map in its tighter direction
    const limit = () => {
      const bx = view.layers.box; if (!bx) return;
      const cv = m.getContainer(), mx = (lon: number) => (lon + 180) / 360;
      const my = (lat: number) => (1 - Math.log(Math.tan(Math.PI / 4 + lat * Math.PI / 360)) / Math.PI) / 2;
      const zw = Math.log2(cv.clientWidth / (512 * (mx(bx[1][0]) - mx(bx[0][0]))));
      const zh = Math.log2(cv.clientHeight / (512 * (my(bx[0][1]) - my(bx[1][1]))));
      m.setMinZoom(Math.max(0, zw, zh));
    };
    (window as unknown as { __atlasBox?: unknown }).__atlasBox = view.layers.box ?? null;
    limit(); m.on('resize', limit);
    m.on('load', () => {
      // fit again once the layout has settled (on a phone the map's height is known only after the panel sheet is laid out)
      if (initialPos) {
        m.resize();
        const under = sheetCover(m);
        if (under) m.easeTo({ center: [initialPos.lon, initialPos.lat], zoom: initialPos.zoom, offset: [0, -under / 2], duration: 0 });
      } else {
        m.resize();
        // on a phone the panel is a sheet over the lower part of the map: keep the network above it
        const under = sheetCover(m);
        // the zoom and compass buttons cover the map's left edge: the opening view starts right of them (A14)
        const tl = m.getContainer().querySelector('.maplibregl-ctrl-top-left')?.getBoundingClientRect(), cr = m.getContainer().getBoundingClientRect();
        const left = tl && tl.width ? Math.max(20, Math.round(tl.right - cr.left) + 8) : 20;
        m.fitBounds(HOME, { padding: { top: 20, left, right: 20, bottom: 20 + under }, duration: 0 });
      }
      // overlays are added when their base layer is first shown (GOAL-4 D4: no overlay image is requested at first load)
      ready.current = true;
      m.fire('atlas:ready');
    });
    map.current = m;
    (window as unknown as { __atlasMap: MLMap }).__atlasMap = m;
    return () => { m.remove(); map.current = null; ready.current = false; };
    // the map is built once per data load
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [view]);

  // time, base layer and selection
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const apply = () => {
      const f = inTime(t);
      m.setFilter('seg-solid', ['all', ['!', ['get', 'low']], f]);
      m.setFilter('seg-low', ['all', ['get', 'low'], f]);
      m.setFilter('seg-rack', ['all', ['get', 'cog'], f]);
      m.setFilter('roads', ['all', ['has', 'y'], ['<=', ['get', 'y'], Math.floor(t / 12)]]);
      m.setFilter('places', f);
      m.setFilter('loop-glyph', ['all', ['==', ['get', 'loop'], true], f]);
      m.setFilter('ends', f);
      m.setFilter('photos', f);
      m.setFilter('footprints', f);
      m.setFilter('footprints-3d', ['all', f, ['>', ['coalesce', ['get', 'h'], 0], 0]]);
      const rsel = sel && view.routes[sel] ? view.routes[sel] : null;
      m.setFilter('ride-cur', ['==', ['get', 'id'], focusSeg ?? '']);
      m.setFilter('seg-sel', rsel ? ['in', ['get', 'id'], ['literal', rsel.segs]] : ['all', ['==', ['get', 'id'], sel ?? ''], f]);
      m.setFilter('seg-case', f);
      m.setLayoutProperty('seg-case', 'visibility', base !== 'roads' ? 'visible' : 'none');
      // routes view: colour by route for the snapshot and fade the plain network; a ride draws only its route
      const rf: ExpressionSpecification = rideRoute ? ['all', ['==', ['get', 'snap'], routesSnap ?? ''], ['==', ['get', 'id'], rideRoute]] : ['==', ['get', 'snap'], routesSnap ?? ''];
      m.setFilter('routes', rf);
      m.setFilter('routes-case', rf);
      for (const l of ['seg-solid', 'seg-low', 'seg-rack']) m.setPaintProperty(l, 'line-opacity', routesSnap ? 0.22 : 1);
      m.setPaintProperty('places', 'circle-color', ['case', ['==', ['get', 'id'], sel ?? ''], RED, '#fff']);
      const topo = view.layers.topo.length ? nearestTopo(view, t) : null;
      for (const o of view.layers.topo) showOverlay(m, o, base === 'topo' && topo?.id === o.id);
      for (const o of view.layers.sanborn) showOverlay(m, o, base === 'sanborn');
      m.setLayoutProperty('sanborn-outline', 'visibility', base === 'sanborn' ? 'visible' : 'none');
      m.setLayoutProperty('sanborn-track', 'visibility', base === 'sanborn' ? 'visible' : 'none');
      // the credit names the topo edition on screen and the date the lines are drawn for (third visual review, A3)
      const ac = attrib.current as unknown as { options: { customAttribution?: string }; _updateAttributions?: () => void } | null;
      const tc = base === 'topo' ? topoCredit(view, t) : base === 'sanborn' ? sanbornCredit(view) : null;
      if (ac) { const want = tc ? `${tc.long} ${CREDIT}` : CREDIT; if (ac.options.customAttribution !== want) { ac.options.customAttribution = want; ac._updateAttributions?.(); } }
      m.setPaintProperty('roads', 'line-opacity', base === 'topo' ? 0.3 : 1);   // modern streets fade over the old topo
      m.setPaintProperty('roads-undated', 'line-opacity', base === 'topo' ? 0.3 : 1);
    };
    if (ready.current) apply(); else m.once('atlas:ready', apply);
  }, [t, base, sel, view, routesSnap, rideRoute, focusSeg]);

  // a topo edition that leaves a strip west of 105° W blank says so while that strip is in view (third visual review, A4)
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const check = () => {
      const o = base === 'topo' && view.layers.topo.length ? nearestTopo(view, t) : null;
      const u = o?.uncovered;
      setWestGap(!!u && m.getBounds().getWest() < u[2] && m.getBounds().getSouth() < u[3] && m.getBounds().getNorth() > u[1]);
    };
    if (ready.current) check(); else m.once('atlas:ready', check);
    m.on('moveend', check);
    return () => { m.off('moveend', check); };
  }, [t, base, view]);

  // ride the line: bring the current segment into view (no animation when the user asks for reduced motion)
  useEffect(() => {
    const m = map.current;
    if (!m || !focusSeg) return;
    const go = () => {
      const b = boundsOf([view.segs[focusSeg]?.geometry]);
      if (!b) return;
      m.fitBounds(b, { padding: { top: 60, left: 60, right: 60, bottom: 60 + sheetCover(m) }, maxZoom: 15.5, duration: reduced() ? 0 : 700 });
    };
    if (ready.current) go(); else m.once('atlas:ready', go);
  }, [focusSeg, view]);

  // a day at the depot: rings at the depots with activity, and a short HTML label (no glyph server is needed)
  const dayLabels = useRef<maplibregl.Marker[]>([]);
  const dayKey = JSON.stringify(dayMarks);
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const go = () => {
      (m.getSource('day') as maplibregl.GeoJSONSource | undefined)?.setData({ type: 'FeatureCollection', features: (dayMarks ?? []).map(d => ({
        type: 'Feature', geometry: { type: 'Point', coordinates: [d.lon, d.lat] }, properties: { id: d.id, name: `${d.name}: ${d.label}`, kind: d.kind } })) });
      for (const x of dayLabels.current) x.remove();
      dayLabels.current = (dayMarks ?? []).map(d => {
        const el = document.createElement('div');
        el.className = 'day-label day-' + d.kind; el.dataset.place = d.id; el.textContent = d.label;
        return new maplibregl.Marker({ element: el, anchor: 'left', offset: [18, 0] }).setLngLat([d.lon, d.lat]).addTo(m);
      });
    };
    if (ready.current) go(); else m.once('atlas:ready', go);
  }, [dayKey]);   // eslint-disable-line react-hooks/exhaustive-deps

  // a day at the depot: the vehicles on a canvas over the map, the night shading, hover and tap details, and the camera
  // that follows a chosen vehicle (left by the panel button, Esc, or dragging the map)
  const pop = useRef<maplibregl.Popup | null>(null);
  const popFor = useRef<{ id: string; pinned: boolean } | null>(null);
  const frame = useCallback(() => {
    const m = map.current, L = layer.current, d = dayRef.current;
    if (!m || !L || !d) return;
    L.draw(d.clock.current);
    const f = followRef.current;
    if (f) {
      const v = L.find(f);
      if (!v) {
        // the vehicle ran off the map: following stops with a notice (App), and the map goes back to where it was (A2)
        followRef.current = null; d.onFollow(null, 'gone');
        const b = preFollow.current; preFollow.current = null;
        if (b) m.easeTo({ center: b.center, zoom: b.zoom, duration: reduced() ? 0 : 600 }); else m.fire('moveend');
      }
      else {
        const p = m.project([v.lon, v.lat]), cv = m.getContainer(), under = sheetCover(m);
        const dx = p.x - cv.clientWidth / 2, dy = p.y - (cv.clientHeight - under) / 2;
        if (Math.abs(dx) > 0.5 || Math.abs(dy) > 0.5) m.panBy([dx, dy], { animate: false });
      }
    }
    if (popFor.current && pop.current) {
      const v = L.find(popFor.current.id);
      if (v) pop.current.setLngLat([v.lon, v.lat]); else { pop.current.remove(); pop.current = null; popFor.current = null; }
    }
  }, []);
  const showPop = useCallback((v: VehicleNow, pinned: boolean) => {
    const m = map.current; if (!m) return;
    if (popFor.current?.id === v.id && popFor.current.pinned === pinned) return;
    pop.current?.remove();
    const el = document.createElement('div'); el.className = 'veh-pop'; el.dataset.vehicle = v.id;
    const add = (tag: string, text: string, cls = '') => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; el.appendChild(e); return e; };
    const kindWord = dayRef.current?.kit.kindWord;
    add('b', `${kindWord ? kindWord[v.kind] : v.kind}: ${v.label}`);
    add('p', v.kind === 'streetcar' || v.kind === 'incline'
      ? 'Illustrative: the route is from the source below; this car, its timing and its position are assumed.'
      : v.svc && v.path.len > 0 ? 'At its depot at the printed minute. Away from the depot its position is illustrative (assumed speed).'
      : 'Shown at its depot only, at its printed time.', 'meta veh-what');
    // GOAL-4 D3: a visible scale of what is evidenced for this route or train: one solid cell per evidenced item, one open
    // cell per assumed item (the stamp convention: solid is sourced, outlined is not)
    const ne = v.info.evidenced.length, na = v.info.assumed.length;
    const sc = document.createElement('div'); sc.className = 'veh-scale'; sc.setAttribute('role', 'img');
    sc.setAttribute('aria-label', `What is evidenced: ${ne} of ${ne + na} items; ${na} assumed`);
    const cells = document.createElement('span'); cells.className = 'veh-cells'; cells.setAttribute('aria-hidden', 'true');
    for (let i = 0; i < ne + na; i++) { const c = document.createElement('i'); c.className = i < ne ? 'ev' : 'as'; cells.appendChild(c); }
    const st = document.createElement('span'); st.className = 'veh-scale-t'; st.setAttribute('aria-hidden', 'true'); st.textContent = `Evidenced ${ne} of ${ne + na}`;
    sc.append(cells, st); el.appendChild(sc);
    add('h4', 'Evidenced');
    const ue = document.createElement('ul'); ue.className = 'veh-evidenced'; for (const x of v.info.evidenced) { const li = document.createElement('li'); li.textContent = x; ue.appendChild(li); } el.appendChild(ue);
    add('h4', 'Assumed');
    const ua = document.createElement('ul'); ua.className = 'veh-assumed'; for (const x of v.info.assumed) { const li = document.createElement('li'); li.textContent = x; ua.appendChild(li); } el.appendChild(ua);
    if (pinned && v.path.len > 0) {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'b veh-follow'; b.textContent = v.kind === 'streetcar' || v.kind === 'incline' ? 'Follow this car' : 'Follow this train';
      b.addEventListener('click', () => { pop.current?.remove(); dayRef.current?.onFollow(v.id); });
      el.appendChild(b);
    }
    const pp = new maplibregl.Popup({ closeButton: pinned, closeOnClick: false, maxWidth: '320px', offset: 14, className: 'veh-popup' }).setLngLat([v.lon, v.lat]).setDOMContent(el).addTo(m);
    pp.on('close', () => { if (pop.current === pp) { pop.current = null; popFor.current = null; } });
    pop.current = pp; popFor.current = { id: v.id, pinned };
    if (pinned) (el.querySelector('button.veh-follow') as HTMLElement | null)?.focus({ preventScroll: true });
  }, []);
  const scene = day?.scene ?? null;
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    if (!scene) {
      if (layer.current) { layer.current.destroy(); layer.current = null; }
      vehicleAt.current = () => null; pop.current?.remove(); pop.current = null; popFor.current = null;
      return;
    }
    let on = true;
    const move = (e: maplibregl.MapMouseEvent) => {
      const L = layer.current; if (!L || popFor.current?.pinned) return;
      const v = L.hit(e.point.x, e.point.y);
      if (v) { m.getCanvas().style.cursor = 'pointer'; showPop(v, false); }
      else if (popFor.current) { pop.current?.remove(); pop.current = null; popFor.current = null; m.getCanvas().style.cursor = ''; }
    };
    const click = (e: maplibregl.MapMouseEvent) => { const v = layer.current?.hit(e.point.x, e.point.y); if (v) showPop(v, true); };
    const drag = () => { if (followRef.current) { followRef.current = null; dayRef.current?.onFollow(null, 'moved'); } };
    const go = () => {
      if (!on) return;
      const kit = dayRef.current?.kit; if (!kit) return;
      if (!layer.current) layer.current = new kit.DayLayer(m);
      layer.current.setScene(scene);
      (window as unknown as { __dayLayer?: DayLayer }).__dayLayer = layer.current;
      (window as unknown as { __dayGeo?: unknown }).__dayGeo = { headingAt: kit.headingAt, pointAt: kit.pointAt };   // tests read headings along a car's path
      vehicleAt.current = p => layer.current?.hit(p.x, p.y) ?? null;
      m.on('render', frame); m.on('mousemove', move); m.on('click', click); m.on('dragstart', drag);
      frame();
    };
    if (ready.current) go(); else m.once('atlas:ready', go);
    return () => { on = false; m.off('render', frame); m.off('mousemove', move); m.off('click', click); m.off('dragstart', drag); };
  }, [scene, frame, showPop]);
  // the clock minute changed (or play stepped): draw; while playing smoothly, draw every frame
  useEffect(() => { frame(); }, [day?.minute, frame]);
  const animate = !!day?.animate;
  useEffect(() => {
    if (!animate) return;
    let raf = 0;
    const loop = () => { frame(); raf = requestAnimationFrame(loop); };
    raf = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(raf);
  }, [animate, frame]);
  const follow = day?.follow ?? null;
  useEffect(() => {
    const m = map.current;
    const was = followRef.current;
    followRef.current = follow;
    if (!m) return;
    if (follow) {
      if (!was) { const c = m.getCenter(); preFollow.current = { center: [c.lng, c.lat], zoom: m.getZoom() }; }
      const v = layer.current?.find(follow);
      if (v && m.getZoom() < 14.5) m.jumpTo({ zoom: 14.5 });
      frame();
    } else if (was) { preFollow.current = null; m.fire('moveend'); }   // write the position once following stops
  }, [follow, frame]);
  useEffect(() => () => { layer.current?.destroy(); layer.current = null; }, []);

  // field mode: the point and its ring
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const go = () => {
      const src = m.getSource('here') as maplibregl.GeoJSONSource | undefined;
      src?.setData({ type: 'FeatureCollection', features: here ? [
        { type: 'Feature', geometry: { type: 'Point', coordinates: here }, properties: {} },
        { type: 'Feature', geometry: { type: 'Polygon', coordinates: [circle(here, HERE_R)] }, properties: {} },
      ] : [] });
      if (here) {
        const z = Math.max(m.getZoom(), 15.5);
        const off = sheetCover(m) / 2;
        m.easeTo({ center: here, zoom: z, offset: [0, -off], duration: reduced() ? 0 : 600 });
      }
    };
    if (ready.current) go(); else m.once('atlas:ready', go);
  }, [here?.[0], here?.[1]]);   // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    const c = map.current?.getCanvas();
    if (c) c.style.cursor = picking ? 'crosshair' : '';
  }, [picking]);

  // photo viewpoint: fly to the camera position; where a bearing is stated, turn to it and tilt so the view runs
  // ahead of the camera (the camera point sits low in the frame). No bearing: position only, north up, no tilt.
  // Leaving the view levels the map again. Reduced motion: jump instead of flying.
  const vpWas = useRef(false);
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const go = () => {
      const src = m.getSource('sight') as maplibregl.GeoJSONSource | undefined;
      const v = viewpoint;
      if (!v) {
        src?.setData({ type: 'FeatureCollection', features: [] });
        if (vpWas.current) m.easeTo({ pitch: 0, bearing: 0, duration: reduced() ? 0 : 600 });
        vpWas.current = false;
        return;
      }
      const bx = view.layers.box;
      // a camera outside the map box: no fly to a blank edge; the card says where it is (third visual review, A8)
      if (bx && (v.lon < bx[0][0] || v.lon > bx[1][0] || v.lat < bx[0][1] || v.lat > bx[1][1])) { src?.setData({ type: 'FeatureCollection', features: [] }); return; }
      vpWas.current = true;
      const cam: LonLat = [v.lon, v.lat];
      const fs: GeoJSON.Feature[] = [{ type: 'Feature', geometry: { type: 'Point', coordinates: cam }, properties: {} }];
      if (v.bearing != null) fs.push({ type: 'Feature', geometry: { type: 'LineString', coordinates: [cam, along(cam, v.bearing, SIGHT_M)] }, properties: {} });
      src?.setData({ type: 'FeatureCollection', features: fs });
      // the camera point goes in the part of the map left free: below the photo card on a phone (visual review 2,
      // A6; the card spans the map's width there) and above the panel sheet
      const cv = m.getContainer(), h = cv.clientHeight, under = sheetCover(m);
      const card = document.getElementById('vp')?.getBoundingClientRect(), cr = cv.getBoundingClientRect();
      const top = card && under && card.width > cr.width * 0.8 ? Math.max(0, card.bottom - cr.top) : 0;
      const free0 = top, free1 = h - under;
      const opts = v.bearing != null
        ? { center: cam, zoom: 15.2, bearing: v.bearing, pitch: 60, offset: [0, Math.round(free0 + (free1 - free0) * 0.8 - h / 2)] as [number, number] }
        : { center: cam, zoom: 15.2, bearing: 0, pitch: 0, offset: [0, Math.round((free0 + free1) / 2 - h / 2)] as [number, number] };
      if (reduced()) m.easeTo({ ...opts, duration: 0 }); else m.flyTo({ ...opts, duration: 2200 });
    };
    // on a phone the sheet lowers while a viewpoint is open (a CSS transition): measure once it has settled
    const later = () => { if (viewpoint && sheetCover(m)) window.setTimeout(go, reduced() ? 30 : 260); else go(); };
    if (ready.current) later(); else m.once('atlas:ready', later);
  }, [viewpoint, view]);   // eslint-disable-line react-hooks/exhaustive-deps

  // street labels (HTML, so no glyph server is needed): name in use at the slider date, only streets that exist then
  const labelMarks = useRef<maplibregl.Marker[]>([]);
  useEffect(() => {
    const m = map.current;
    if (!m) return;
    const draw = () => {
      for (const mk of labelMarks.current) mk.remove();
      labelMarks.current = [];
      if (base !== 'roads' || m.getZoom() < 14.5) return;
      const b = m.getBounds(), y = yearOf(t);
      const W = m.getContainer().clientWidth, H = m.getContainer().clientHeight;
      // screen-space placement: a label must fit inside the map with a margin, not cover a place, photo or line-end
      // marker, not overlap another label, and each street name is shown once in the view (pieces of one street, or a
      // street split by a junction, would otherwise be labelled again and again)
      const marks = m.queryRenderedFeatures({ layers: ['places', 'photos', 'ends'].filter(id => m.getLayer(id)) })
        .map(f => m.project((f.geometry as GeoJSON.Point).coordinates as [number, number]));
      const placed: { x0: number; y0: number; x1: number; y1: number }[] = [];
      // the drawn rail lines are kept clear too (visual review 2, A10): screen points every 4 px along each line
      const railPts: { x: number; y: number }[] = [];
      const railLayers = ['seg-solid', 'seg-low', 'routes'].filter(id => m.getLayer(id));
      for (const f of m.queryRenderedFeatures({ layers: railLayers })) {
        const g = f.geometry as GeoJSON.Geometry;
        const lines = g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : [];
        for (const ln of lines) for (let i = 1; i < ln.length; i++) {
          const a = m.project(ln[i - 1] as [number, number]), c = m.project(ln[i] as [number, number]);
          const n = Math.max(1, Math.ceil(Math.hypot(c.x - a.x, c.y - a.y) / 4));
          for (let j = 0; j <= n; j++) railPts.push({ x: a.x + ((c.x - a.x) * j) / n, y: a.y + ((c.y - a.y) * j) / n });
        }
      }
      // the zoom and compass buttons are a keep-out area too
      const cr = m.getContainer().getBoundingClientRect();
      for (const c of m.getContainer().querySelectorAll('.maplibregl-ctrl-top-left .maplibregl-ctrl')) {
        const r = c.getBoundingClientRect(); placed.push({ x0: r.left - cr.left - 4, y0: r.top - cr.top - 4, x1: r.right - cr.left + 4, y1: r.bottom - cr.top + 4 });
      }
      const lastAt: Record<string, { x: number; y: number }[]> = {};
      const cands = view.labels.filter(l => b.contains([l.x, l.y]) && !(l.since && l.since > y))
        .map(l => ({ l, ...labelName(l, y) }))
        .sort((p, q) => Number(!!q.alt) - Number(!!p.alt));       // historic names get the first places
      let n = 0;
      for (const { l, name, alt } of cands) {
        if (n >= 140) break;
        const p0 = m.project([l.x, l.y]);
        const w = name.length * 6.1 + 4, h = 12, a = (l.a * Math.PI) / 180;
        const hw = (Math.abs(w * Math.cos(a)) + Math.abs(h * Math.sin(a))) / 2, hh = (Math.abs(w * Math.sin(a)) + Math.abs(h * Math.cos(a))) / 2;
        if (lastAt[name]) continue;
        // a label on a street that carries a line moves to one side of it (its normal), clear of the line
        const nx = -Math.sin(a), ny = Math.cos(a);
        let pt = p0, box = { x0: 0, y0: 0, x1: 0, y1: 0 }, shift = 0, ok = false;
        for (const d of [0, 11, -11]) {
          pt = { x: p0.x + nx * d, y: p0.y + ny * d } as typeof p0;
          box = { x0: pt.x - hw, y0: pt.y - hh, x1: pt.x + hw, y1: pt.y + hh };
          if (box.x0 < 6 || box.y0 < 6 || box.x1 > W - 6 || box.y1 > H - 26) continue;   // the attribution bar sits at the bottom
          if (marks.some(q => q.x > box.x0 - 9 && q.x < box.x1 + 9 && q.y > box.y0 - 9 && q.y < box.y1 + 9)) continue;
          if (railPts.some(q => { const dx = q.x - pt.x, dy = q.y - pt.y; return Math.abs(dx * Math.cos(a) + dy * Math.sin(a)) < w / 2 + 2 && Math.abs(-dx * Math.sin(a) + dy * Math.cos(a)) < h / 2 + 2; })) continue;
          if (placed.some(o => box.x0 < o.x1 + 3 && box.x1 > o.x0 - 3 && box.y0 < o.y1 + 2 && box.y1 > o.y0 - 2)) continue;
          shift = d; ok = true; break;
        }
        if (!ok) continue;
        placed.push(box); (lastAt[name] ??= []).push({ x: pt.x, y: pt.y });
        const el = document.createElement('div');           // the marker positions el; the inner span is rotated
        const sp = document.createElement('span');
        el.className = 'slabel' + (alt ? ' hist' : ''); el.dataset.name = name;
        sp.textContent = name; sp.style.display = 'inline-block'; sp.style.transform = `rotate(${l.a}deg)`;
        el.appendChild(sp);
        if (alt) {
          el.title = `${name}: the name in ${y}; today ${l.n}. Called ${name}${alt.from ? ' from ' + alt.from : ''} until ${alt.to ?? '?'}. Source: ${alt.source}.${alt.note ? ' ' + alt.note : ''}`;
          el.dataset.hist = '1';
          el.style.cursor = 'pointer';
          el.addEventListener('click', ev => {
            ev.stopPropagation();
            const box = document.createElement('div');
            const h = document.createElement('b'); h.textContent = `${name} (today ${l.n})`; box.appendChild(h);
            const p1 = document.createElement('p'); p1.className = 'meta';
            p1.textContent = `Name in use ${alt.from ? 'from ' + alt.from + ' ' : ''}until ${alt.to ?? '?'}. ${alt.note}`; box.appendChild(p1);
            const p2 = document.createElement('p'); p2.className = 'meta'; p2.textContent = 'Source: ' + alt.source; box.appendChild(p2);
            if (alt.url) { const a = document.createElement('a'); a.href = alt.url; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Open the source'; box.appendChild(a); }
            new maplibregl.Popup({ maxWidth: '300px' }).setLngLat([l.x, l.y]).setDOMContent(box).addTo(m);
          });
        }
        labelMarks.current.push(new maplibregl.Marker({ element: el, rotationAlignment: 'viewport', offset: [nx * shift, ny * shift] }).setLngLat([l.x, l.y]).addTo(m));
        n++;
      }
    };
    const run = () => draw();
    if (ready.current) run(); else m.once('atlas:ready', run);
    m.on('moveend', run);
    return () => { m.off('moveend', run); };
  }, [t, base, view]);

  useEffect(() => {
    const m = map.current;
    if (jump && m) m.easeTo({ center: [jump.lon, jump.lat], zoom: jump.zoom, bearing: 0, pitch: 0, offset: [0, -sheetCover(m) / 2], duration: jump.ms && !reduced() ? jump.ms : 0 });
  }, [jump]);

  // fit to the selection when asked (only when fitKey changes, not on every selection)
  const selRef = useRef(sel);
  selRef.current = sel;
  // A sel= deep link asks for this on load: it waits until the map is ready, so the opening view (fitted on load)
  // does not override it (visual review 2, A2); on a phone the selection is kept above the panel sheet.
  useEffect(() => {
    const m = map.current;
    if (!m || !fitKey) return;
    const go = () => {
      const sel = selRef.current;
      if (!sel) return;
      const s = view.segs[sel], p = view.places[sel], r = view.routes[sel];
      const under = sheetCover(m);
      if (s || r) {
        const b = new maplibregl.LngLatBounds();
        const walk = (c: unknown): void => { if (Array.isArray(c) && typeof c[0] === 'number') b.extend(c as [number, number]); else if (Array.isArray(c)) c.forEach(walk); };
        for (const g of s ? [s.geometry] : r.segs.map(id => view.segs[id]?.geometry).filter(Boolean)) walk((g as GeoJSON.LineString).coordinates);
        const cv = m.getContainer(), pad = Math.min(80, Math.max(20, Math.floor(Math.min(cv.clientWidth, cv.clientHeight - under) / 6)));
        m.fitBounds(b, { padding: { top: pad, left: pad, right: pad, bottom: pad + under }, maxZoom: 16, duration: 0 });
      } else if (p && p.lat != null && p.lon != null) {
        m.easeTo({ center: [p.lon, p.lat], zoom: Math.max(m.getZoom(), 15), offset: [0, -under / 2], duration: 0 });
      }
    };
    if (ready.current) go(); else m.once('atlas:ready', go);
  }, [fitKey, view]);

  // fit to the Sanborn sheets when that base is chosen
  const firstBase = useRef(true);
  useEffect(() => {
    const m = map.current;
    const first = firstBase.current; firstBase.current = false;
    if (first && initialPos) return;      // a deep link's position wins on load
    if (!m || base !== 'sanborn' || !view.layers.sanborn.length) return;
    const b = new maplibregl.LngLatBounds();
    for (const o of view.layers.sanborn) for (const c of corners(o.bounds)) b.extend(c);
    m.fitBounds(b, { padding: 60, duration: 0 });
  }, [base, view]);

  return (
    <div ref={div} id="map" role="main" aria-label="Map of rail lines for the chosen date. When the map has focus, arrow keys pan and plus and minus zoom; lines and places are also listed in the panel.">
      {children}
      <MapStack view={view} t={t} base={base} westGap={westGap} notes={notes} legend={legend} />
      {failed && (
        <div className="nomap" role="status">
          <p><b>The map cannot draw here.</b> This browser did not start WebGL, which the map needs.</p>
          <p className="meta">The timeline, events, evidence, charts and roster still work. <a href={'atlas-leaflet.html' + legacyHash()}>Open the simpler map</a>, which does not need WebGL.</p>
        </div>
      )}
    </div>
  );
}

/** Notes over the map's lower left, above the credit bar: the topo edition on screen and its blank strip (A3, A4), a
 *  notice from the App (A2) and the Day legend (A1). */
function MapStack({ view, t, base, westGap, notes, legend }: { view: View; t: number; base: Base; westGap: boolean; notes: ReactNode; legend: ReactNode }) {
  const tc = base === 'topo' ? topoCredit(view, t) : null;
  const o = base === 'topo' && view.layers.topo.length ? nearestTopo(view, t) : null;
  if (!tc && !notes && !legend) return null;
  return (
    <div className="map-stack">
      {tc && <p className="map-note" id="topo-note" data-edition={o?.year}>{tc.short}</p>}
      {westGap && o && <p className="map-note" id="topo-gap"><b>No {o.year} sheet covers the blank strip west of 105° W.</b> The 1893 sheet is not shown there; the area is drawn on the 1893–94 map at dates up to 1901.</p>}
      {notes}
      {legend}
    </div>
  );
}
