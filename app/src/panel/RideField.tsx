// "Ride the line" (view=ride) and "Field mode" (view=field). Both read only the atlas: a ride steps through the
// segments a dated source lists for a route; field mode lists what the track model puts near a point.
import { useEffect, useMemo, useRef, useState } from 'react';
import type { View } from '../data/load';
import { yearOf, rawDate, lifeText, type EventView } from '../data/derive';
import { rideSteps, nearestOn, distM, bearingDeg, compass, type LonLat } from '../data/geo';

const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const monthLabel = (m: number) => `${MO[m % 12]} ${Math.floor(m / 12)}`;
const CHECK: Record<string, string> = { page: 'checked on page', ocr: 'quote in OCR', none: 'unchecked' };
const fmtM = (m: number) => (m >= 1000 ? `${(m / 1000).toFixed(m >= 10000 ? 0 : 1)} km` : `${Math.round(m / 5) * 5} m`);
export const PHOTO_NEAR_M = 150;
/** A from-to distance in one unit and precision, so a short step never reads "11 km to 11 km" (visual review 2, A17). */
export const fmtRange = (a: number, b: number) => (b >= 1000 ? `${(a / 1000).toFixed(1)} to ${(b / 1000).toFixed(1)} km` : `${Math.round(a / 5) * 5} to ${Math.round(b / 5) * 5} m`);

/** Photos whose stated camera position lies within r metres of a geometry. */
function photosNear(view: View, g: GeoJSON.Geometry, r: number) {
  return view.photos.map(p => ({ p, d: nearestOn(g, [p.lon, p.lat]).d })).filter(x => x.d <= r).sort((a, b) => a.d - b.d);
}

function ShortEvent({ e }: { e: EventView }) {
  return (
    <li className="ev" data-event={e.id}>
      <b>{rawDate(e.dateRaw) || 'undated'}</b> · {e.verb} <span className={`tag ${e.confidence}`}>{e.confidence}</span><span className={`tag ${e.checked}`}>{CHECK[e.checked] ?? e.checked}</span>
      <p>{e.text.length > 220 ? e.text.slice(0, 220) + '…' : e.text}</p>
      <div className="meta">Source: {e.url ? <a href={e.url} target="_blank" rel="noopener">{e.cite || e.url}</a> : e.cite}</div>
    </li>
  );
}

interface RideProps {
  view: View; route: string | null; step: number; onRoute: (id: string) => void; onStep: (i: number) => void;
  onLink: (id: string) => void; tabs: React.ReactNode;
}

export function RidePanel({ view, route, step, onRoute, onStep, onLink, tabs }: RideProps) {
  const steps = useMemo(() => (route ? rideSteps(view, route) : []), [view, route]);
  const r = route ? view.routes[route] : null;
  const i = Math.max(0, Math.min(step, steps.length - 1));
  const cur = steps[i];
  const s = cur ? view.segs[cur.seg] : null;
  const total = steps.length ? steps[steps.length - 1].startM + steps[steps.length - 1].lengthM : 0;
  const card = useRef<HTMLDivElement>(null);
  const key = (e: React.KeyboardEvent) => {
    if ((e.target as HTMLElement).tagName === 'SELECT') return;
    const go = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? i + 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? steps.length - 1 : null;
    if (go == null) return;
    e.preventDefault();
    onStep(Math.max(0, Math.min(steps.length - 1, go)));
  };
  const photos = s ? photosNear(view, s.geometry, PHOTO_NEAR_M) : [];
  const evs = s ? (view.eventsBy[s.id] ?? []).map(id => view.events[id]) : [];
  return (
    <aside id="side" aria-label="Ride the line">
      <h2>Ride the line</h2>{tabs}
      <div role="tabpanel" id="tabpanel" aria-labelledby="tab-ride">
      <label className="meta" htmlFor="ride-route">Route </label>
      <select id="ride-route" value={route ?? ''} onChange={e => e.target.value && onRoute(e.target.value)}>
        {!route && <option value="">Choose a route…</option>}
        {view.snapshots.map(sn => (
          <optgroup key={sn.snapshot} label={sn.label}>
            {sn.routes.map(id => <option key={id} value={id}>{view.routes[id].name}</option>)}
          </optgroup>
        ))}
      </select>
      {!r && <p className="meta">Pick a route as operated on the date of one of its sources ({view.snapshots.map(x => x.snapshot.slice(0, 4)).join(', ')}). The ride steps through the track it used, one segment at a time, with the photographs, events and evidence for each.</p>}
      {r && (
        <>
          <p className="meta"><span className="swatch" style={{ background: r.color }} /> {r.label}. Headway: {r.headway || 'not given'}. Source: {r.url ? <a href={r.url} target="_blank" rel="noopener">{r.source}</a> : r.source}{r.page ? `, ${r.page}` : ''}.</p>
          <p className="meta" id="ride-note">{r.services.some(sv => sv.arr || sv.dep)
            ? <>The source prints depot times for these trains ({r.services.length} listed; see the Day tab), but no stops or times along the track between depots, so none are shown here.</>
            : <>The source lists the track, not stops or times, so none are shown.</>} The order of the segments, and the distances (about {fmtM(total)} in all), come from the track model, which follows modern centrelines and is approximate.</p>
          <div className="ride-nav" role="group" aria-label="Step through the route" onKeyDown={key}>
            <button className="b" id="ride-first" onClick={() => onStep(0)} disabled={i === 0} aria-label="First segment">⏮</button>
            <button className="b" id="ride-prev" onClick={() => onStep(i - 1)} disabled={i === 0}><span aria-hidden="true">◀ </span>Previous</button>
            <span className="ride-count" aria-hidden="true">{i + 1} / {steps.length}</span>
            <button className="b" id="ride-next" onClick={() => onStep(i + 1)} disabled={i >= steps.length - 1}>Next<span aria-hidden="true"> ▶</span></button>
            <button className="b" id="ride-last" onClick={() => onStep(steps.length - 1)} disabled={i >= steps.length - 1} aria-label="Last segment">⏭</button>
          </div>
          <div className="sr-only" role="status" aria-live="polite" id="ride-live">{s ? `Step ${i + 1} of ${steps.length}: ${s.name}` : ''}</div>
          {s && cur && (
            <div className="ride-card" ref={card} tabIndex={0} onKeyDown={key} data-step={i + 1} data-seg={s.id}
              aria-label={`Step ${i + 1} of ${steps.length}: ${s.name}. Arrow keys move along the route.`}>
              <h3>Step {i + 1} of {steps.length}</h3>
              <p className="ride-name"><b>{s.name}</b> <span className={`tag ${s.confidence}`}>{s.confidence}</span></p>
              <p className="meta" id="ride-dist">About {fmtRange(cur.startM, cur.startM + cur.lengthM)} from the start ({fmtM(cur.lengthM)} of track) · in use {lifeText(s.fromRaw, s.toRaw)}</p>
              {cur.gapM != null && <p className="note ride-gap"><b>Gap of about {fmtM(cur.gapM)} before this piece.</b> The track model does not join it to the previous segment; the route is known to have used both, but not how they connected.</p>}
              <p className="meta">Basis: {s.sources}</p>
              {s.basis && <p className="meta">Check status: {s.basis}</p>}
              <p className="meta">Geometry: {s.geometrySource}</p>
              <p><button className="lnk" onClick={() => onLink(s.id)}>Open the full evidence for this segment</button></p>
              <h3>Photographs within {PHOTO_NEAR_M} m ({photos.length})</h3>
              {photos.length ? (
                <ul className="ride-photos">{photos.map(({ p, d }) => (
                  <li key={p.id} data-photo={p.id}>
                    <img loading="lazy" src={p.url} alt={p.name} />
                    <span className="meta">{p.name} · camera about {fmtM(d)} from the track ({p.confidence})</span>
                  </li>
                ))}</ul>
              ) : <p className="meta">No public-domain photograph with a known camera position near this segment.</p>}
              <h3>Linked events ({evs.length})</h3>
              {evs.length ? <ul className="ride-events">{evs.map(e => <ShortEvent key={e.id} e={e} />)}</ul> : <p className="meta">No events linked to this segment yet.</p>}
            </div>
          )}
          <h3>All steps</h3>
          <ol className="ride-list">{steps.map((st, k) => (
            <li key={st.seg}>
              <button className="lnk" aria-current={k === i ? 'step' : undefined} onClick={() => onStep(k)}>{view.segs[st.seg].name}</button>
              <span className="meta"> · {fmtM(st.lengthM)}{st.gapM != null ? ` · gap ${fmtM(st.gapM)} before` : ''}</span>
            </li>
          ))}</ol>
        </>
      )}
      </div>
    </aside>
  );
}

export type Here = { lat: number; lon: number; source: 'gps' | 'map' | 'link'; acc?: number };
export const FIELD_R = 150;

interface FieldProps {
  view: View; t: number; here: Here | null; picking: boolean; onPicking: (on: boolean) => void; onHere: (h: Here) => void;
  onLink: (id: string) => void; tabs: React.ReactNode;
}

export function FieldPanel({ view, t, here, picking, onPicking, onHere, onLink, tabs }: FieldProps) {
  const [msg, setMsg] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const locate = () => {
    setMsg(null);
    if (!('geolocation' in navigator) || !window.isSecureContext) {
      setMsg('This browser or page does not offer your location. Pick a point on the map instead.');
      return;
    }
    setBusy(true);
    navigator.geolocation.getCurrentPosition(
      pos => { setBusy(false); onPicking(false); onHere({ lat: pos.coords.latitude, lon: pos.coords.longitude, source: 'gps', acc: pos.coords.accuracy }); },
      err => {
        setBusy(false);
        setMsg(err.code === 1 ? 'Location permission was refused, so the page cannot see where you are. You can allow it in the browser settings, or pick a point on the map instead.'
          : err.code === 3 ? 'Finding your location took too long. Try again outdoors, or pick a point on the map instead.'
          : 'Your location is not available right now. Pick a point on the map instead.');
      },
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 },
    );
  };
  useEffect(() => { if (picking) setMsg(null); }, [picking]);
  const res = useMemo(() => {
    if (!here) return null;
    const p: LonLat = [here.lon, here.lat];
    const segs = Object.values(view.segs).map(s => { const n = nearestOn(s.geometry, p); return { s, d: n.d, brg: bearingDeg(p, n.at) }; });
    const near = segs.filter(x => x.d <= FIELD_R).sort((a, b) => a.s.a - b.s.a || a.d - b.d);
    const nearest = segs.reduce((a, b) => (b.d < a.d ? b : a), segs[0]);
    const places = Object.values(view.places).filter(q => q.lat != null && q.lon != null)
      .map(q => { const at: LonLat = [q.lon as number, q.lat as number]; return { q, d: distM(p, at), brg: bearingDeg(p, at) }; })
      .sort((a, b) => a.d - b.d).slice(0, 3);
    const photos = view.photos.map(ph => { const at: LonLat = [ph.lon, ph.lat]; return { ph, d: distM(p, at), brg: bearingDeg(p, at) }; })
      .filter(x => x.d <= 2 * FIELD_R).sort((a, b) => a.d - b.d);
    return { near, nearest, places, photos };
  }, [view, here]);
  const y = yearOf(t);
  // one entry per line: two segments with one name (and, over time, the same dates) are listed once, at the nearer
  // distance (visual review 2, B26)
  const once = <X extends { s: { id: string; name: string; fromRaw: string; toRaw: string }; d: number }>(xs: X[], key: (x: X) => string) => {
    const best = new Map<string, X>();
    for (const x of xs) { const k = key(x), o = best.get(k); if (!o || x.d < o.d) best.set(k, x); }
    return xs.filter(x => best.get(key(x)) === x);
  };
  const now = res ? once(res.near.filter(x => x.s.a <= t && t <= x.s.b), x => x.s.name) : [];
  const overTime = res ? once(res.near, x => `${x.s.name}|${x.s.fromRaw}|${x.s.toRaw}`) : [];
  const dir = (d: number, b: number) => `${fmtM(d)} ${compass(b)} (${Math.round(b)}°)`;
  return (
    <aside id="side" aria-label="What ran here">
      <h2>What ran here</h2>{tabs}
      <div role="tabpanel" id="tabpanel" aria-labelledby="tab-field">
      <p className="meta">Lines, places and photographs near one point: where you stand, or a point you pick on the map. Your position is used in this page only and is not sent anywhere or written into the link.</p>
      <div className="field-btns">
        <button className="b" id="field-gps" onClick={locate} disabled={busy}>{busy ? 'Finding your location…' : 'Use my location'}</button>
        <button className="b" id="field-pick" aria-pressed={picking} onClick={() => onPicking(!picking)}>{picking ? 'Tap the map… (cancel)' : 'Pick a point on the map'}</button>
      </div>
      <div role="status" aria-live="polite" id="field-msg" className={msg ? 'note' : 'sr-only'}>{msg ?? (picking ? 'Tap or click the map to choose a point.' : '')}</div>
      {here && res && (
        <div id="field-res" data-n-now={now.length} data-n-all={overTime.length}>
          <p className="meta">Point {here.lat.toFixed(5)}, {here.lon.toFixed(5)} · {here.source === 'gps' ? `from your device${here.acc ? `, accurate to about ${fmtM(here.acc)}` : ''}` : here.source === 'map' ? 'picked on the map' : 'from the link'}. Distances and directions are from the point to the nearest part of each line, as the track model draws it (approximate, tens of metres).</p>
          {here.acc != null && here.acc > FIELD_R && <p className="note">Your device reports an accuracy of about {fmtM(here.acc)}, wider than the {FIELD_R} m search ring; lines a little farther away may belong here too.</p>}
          <h3>In {monthLabel(t)}, within {FIELD_R} m ({now.length})</h3>
          {now.length ? <ul className="field-list">{now.map(({ s, d, brg }) => (
            <li key={s.id} data-seg={s.id}><button className="lnk" onClick={() => onLink(s.id)}>{s.name}</button> · {s.mode} · <span className="field-dir">{dir(d, brg)}</span></li>
          ))}</ul> : <p className="meta">Nothing the atlas records ran within {FIELD_R} m in {y}. Move the time slider, or see the list over time below.</p>}
          <h3>Over time, within {FIELD_R} m ({overTime.length})</h3>
          {overTime.length ? <ul className="field-list field-all">{overTime.map(({ s, d, brg }) => (
            <li key={s.id} data-seg={s.id}><button className="lnk" onClick={() => onLink(s.id)}>{s.name}</button> · {lifeText(s.fromRaw, s.toRaw)} · {s.mode} · {dir(d, brg)} <span className={`tag ${s.confidence}`}>{s.confidence}</span></li>
          ))}</ul> : <p className="meta">No line in the atlas passes within {FIELD_R} m of this point. The nearest is {res.nearest.s.name}, {dir(res.nearest.d, res.nearest.brg)}.</p>}
          <h3>Nearest places</h3>
          <ul className="field-list">{res.places.map(({ q, d, brg }) => (
            <li key={q.id} data-place={q.id}><button className="lnk" onClick={() => onLink(q.id)}>{q.name}</button> · {dir(d, brg)} · {q.type}</li>
          ))}</ul>
          <h3>Photographs taken within {2 * FIELD_R} m ({res.photos.length})</h3>
          {res.photos.length ? <ul className="ride-photos">{res.photos.map(({ ph, d, brg }) => (
            <li key={ph.id} data-photo={ph.id}><img loading="lazy" src={ph.url} alt={ph.name} /><span className="meta">{ph.name} · camera {dir(d, brg)} ({ph.confidence})</span></li>
          ))}</ul> : <p className="meta">No public-domain photograph with a known camera position this close.</p>}
        </div>
      )}
      </div>
    </aside>
  );
}
