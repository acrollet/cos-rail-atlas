import { useEffect, useRef } from 'react';
import maplibregl, { type Map as MLMap, type ExpressionSpecification } from 'maplibre-gl';
import type { View } from '../data/load';
import { rawAtlas } from '../data/load';
import type { TItem } from '../data/timeline';
import { boundsOf, homeBounds } from '../data/geo';
import { segFeaturesOf, inTime, INK, BLUE, RED, MAPGROUND, COG } from '../map/MapView';

/* GOAL-5 D1: the timeline's map pane (desktop, 1200 px and wider). A small, still map beside the list, drawn at the date
 * of the item at the top of the list, with that item's lines (and places, or a photo's camera position) in red. It is a
 * picture of the list's position, not a second control: it takes no input and no focus. */
const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const reduced = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;

/** What the pane marks for an item: its lines, and its places or camera position. */
export function itemMarks(view: View, it: TItem | null): { segs: string[]; pts: [number, number][] } {
  if (!it) return { segs: [], pts: [] };
  const segs = (it.segs ?? []).filter(s => view.segs[s]);
  const pts: [number, number][] = [];
  const e = it.kind === 'event' ? view.events[it.id] : null;
  for (const p of e?.places ?? []) { const q = view.places[p]; if (q && q.lat != null && q.lon != null) pts.push([q.lon, q.lat]); }
  const cam = it.kind === 'photo' ? rawAtlas?.media[it.id]?.camera : null;
  if (cam) pts.push([cam.lon, cam.lat]);
  return { segs, pts };
}

export function TimelineMap({ view, item }: { view: View; item: TItem | null }) {
  const div = useRef<HTMLDivElement>(null);
  const map = useRef<MLMap | null>(null);
  const ready = useRef(false);
  useEffect(() => {
    let m: MLMap;
    try {
      m = new maplibregl.Map({
        container: div.current as HTMLDivElement, interactive: false, attributionControl: false,
        bounds: homeBounds(view), fitBoundsOptions: { padding: 16 },
        style: { version: 8, sources: {
          roads: { type: 'geojson', data: view.roads },
          segs: { type: 'geojson', data: { type: 'FeatureCollection', features: segFeaturesOf(view) } },
          pts: { type: 'geojson', data: { type: 'FeatureCollection', features: [] } },
        }, layers: [
          { id: 'bg', type: 'background', paint: { 'background-color': MAPGROUND } },
          { id: 'roads', type: 'line', source: 'roads', filter: ['has', 'y'], paint: { 'line-color': '#cf9883', 'line-width': 0.8 } },
          { id: 'hl', type: 'line', source: 'segs', filter: ['==', ['get', 'id'], ''], paint: { 'line-color': RED, 'line-width': 9, 'line-opacity': 0.9 }, layout: { 'line-cap': 'round' } },
          { id: 'segs', type: 'line', source: 'segs', filter: ['!', ['get', 'low']], paint: { 'line-color': ['case', ['get', 'cog'], COG, ['get', 'steam'], BLUE, INK], 'line-width': ['case', ['get', 'steam'], 2.2, 2.6] }, layout: { 'line-cap': 'round' } },
          { id: 'segs-low', type: 'line', source: 'segs', filter: ['get', 'low'], paint: { 'line-color': ['case', ['get', 'cog'], COG, ['get', 'steam'], BLUE, INK], 'line-width': ['case', ['get', 'steam'], 2.2, 2.6], 'line-dasharray': [1.5, 1.5] } },
          { id: 'pts', type: 'circle', source: 'pts', paint: { 'circle-radius': 6, 'circle-color': RED, 'circle-stroke-color': '#fff6f0', 'circle-stroke-width': 2 } },
        ] },
      });
    } catch { return; }   // no WebGL: the pane stays blank (the list does not depend on it)
    map.current = m;
    (window as unknown as { __atlasTlMap?: MLMap }).__atlasTlMap = m;
    m.on('load', () => { ready.current = true; m.fire('tl:ready'); });
    return () => { m.remove(); map.current = null; ready.current = false; };
  }, [view]);

  const t = item?.t ?? (item?.year != null ? item.year * 12 + 6 : null);
  const marks = itemMarks(view, item);
  const key = `${t}|${marks.segs.join(',')}|${marks.pts.join(';')}`;
  useEffect(() => {
    const m = map.current; if (!m) return;
    const apply = () => {
      const f: ExpressionSpecification = t == null ? ['>=', ['get', 'b'], 0] : inTime(t);
      m.setFilter('segs', ['all', ['!', ['get', 'low']], f]);
      m.setFilter('segs-low', ['all', ['get', 'low'], f]);
      m.setFilter('roads', t == null ? ['has', 'y'] : ['all', ['has', 'y'], ['<=', ['get', 'y'], Math.floor(t / 12)]]);
      m.setFilter('hl', ['all', ['in', ['get', 'id'], ['literal', marks.segs]], f]);
      (m.getSource('pts') as maplibregl.GeoJSONSource).setData({ type: 'FeatureCollection', features: marks.pts.map(p => ({ type: 'Feature', geometry: { type: 'Point', coordinates: p }, properties: {} })) });
      // frame the marked lines and points; with nothing marked, the whole network
      const gs: GeoJSON.Geometry[] = [...marks.segs.map(s => view.segs[s].geometry), ...marks.pts.map(p => ({ type: 'LineString', coordinates: [p, p] }) as GeoJSON.LineString)];
      const b = gs.length ? boundsOf(gs) : homeBounds(view);
      if (b) m.fitBounds(b as [[number, number], [number, number]], { padding: 40, maxZoom: 15, duration: reduced() ? 0 : 450 });
    };
    if (ready.current) apply(); else m.once('tl:ready', apply);
  }, [key, view]);

  const when = t == null ? 'undated' : `${MO[t % 12]} ${Math.floor(t / 12)}`;
  return (
    <aside className="tl-map" aria-label="Map at the date of the item at the top of the list" data-item={item?.id ?? ''} data-t={t ?? ''} data-hl={marks.segs.join(',')}>
      <div className="tl-map-cap"><b>Map, {when}</b>{item ? <> · {item.headline}</> : null}</div>
      <div className="tl-map-box" ref={div} aria-hidden="true" />
      <p className="tl-map-key">{marks.segs.length || marks.pts.length ? 'Red: the lines and places of the item at the top of the list. ' : ''}Track in service at that date; roads from their plat year (US Census TIGER 2024).</p>
    </aside>
  );
}
