// Deep links: #date=1907-07-01&view=map|data|model|routes|schematic|ride|field&at=lat,lon,zoom&sel=<entity id>&layer=roads|topo|sanborn&model=<id>
// A day at the depot: view=day&t=<HHMM, 24-hour clock>.
// Ride the line: view=ride&sel=<route id>&step=<1-based step>. Field mode: view=field&pt=<lat>,<lon> (a picked point; a GPS
// position is never written into the link).
// The full timeline: view=timeline&q=<search>&from=<year>&to=<year>&f=<filters>&id=<item id or year:YYYY>.
// A guided story (GOAL-5 B1): view=story&story=<id, with or without "story:">&step=<1-based step>; the step names the view.
// The prototype's form (#y=1907&m=7&sel=...&layer=...) is still read.
import { T0, T1 } from './data/derive';
import { hhmm, readHHMM } from './data/day';
import type { Base, MapPos } from './map/MapView';

export type ViewName = 'map' | 'data' | 'model' | 'routes' | 'schematic' | 'ride' | 'field' | 'day' | 'timeline';
/** The full timeline's state in the link (search text, year range, filters, the item to scroll to). */
export interface TlLink { q: string; from: number | null; to: number | null; f: string; id: string | null }
/** A guided story and its step (0-based here; the link writes it 1-based). */
export interface StoryLink { id: string; step: number }
export interface UrlState { t: number; view: ViewName; at: MapPos | null; sel: string | null; base: Base; model: string | null; step?: number | null; pt?: [number, number] | null; clock?: number | null; tl?: TlLink | null; story?: StoryLink | null }
/** The story's id as written in the link (without the "story:" prefix). */
export const storySlug = (id: string) => id.replace(/^story:/, '');

const clamp = (t: number) => Math.max(T0, Math.min(T1, t));

export function readHash(h: string): Partial<UrlState> {
  const q = new URLSearchParams(h.replace(/^#/, ''));
  const out: Partial<UrlState> = {};
  const d = q.get('date');
  if (d) {
    const m = /^(\d{4})(?:-(\d{2}))?/.exec(d);
    if (m) out.t = clamp(Number(m[1]) * 12 + (m[2] ? Number(m[2]) - 1 : 6));
  } else if (q.get('y')) {
    out.t = clamp(Number(q.get('y')) * 12 + ((Number(q.get('m')) || 7) - 1));
  }
  const v = q.get('view');
  if (v === 'map' || v === 'data' || v === 'model' || v === 'routes' || v === 'schematic' || v === 'ride' || v === 'field' || v === 'day' || v === 'timeline') out.view = v;
  if (v === 'timeline') {
    const yr = (k: string) => { const n = Number(q.get(k)); return q.get(k) && Number.isInteger(n) && n >= 1871 && n <= 1971 ? n : null; };
    out.tl = { q: q.get('q') ?? '', from: yr('from'), to: yr('to'), f: q.get('f') ?? '', id: q.get('id') };
  }
  if (v === 'story' && q.get('story')) {
    const n = Number(q.get('step'));
    out.story = { id: 'story:' + storySlug(q.get('story') as string), step: Number.isInteger(n) && n >= 1 ? n - 1 : 0 };
    return out;
  }
  const ck = readHHMM(q.get('t'));
  if (ck != null) out.clock = ck;
  const st = Number(q.get('step'));
  if (Number.isInteger(st) && st >= 1) out.step = st;
  const pt = (q.get('pt') ?? '').split(',').map(Number);
  if (pt.length === 2 && pt.every(Number.isFinite) && Math.abs(pt[0]) <= 90 && Math.abs(pt[1]) <= 180) out.pt = [pt[0], pt[1]];
  const at = q.get('at');
  if (at) {
    const [lat, lon, zoom] = at.split(',').map(Number);
    if ([lat, lon, zoom].every(Number.isFinite)) out.at = { lat, lon, zoom };
  }
  if (q.get('sel')) out.sel = q.get('sel');
  const l = q.get('layer');
  if (l === 'roads' || l === 'topo' || l === 'sanborn') out.base = l;
  if (q.get('model')) out.model = q.get('model');
  return out;
}

export function writeHash(s: UrlState): string {
  const y = Math.floor(s.t / 12), m = (s.t % 12) + 1;
  if (s.story) return `#date=${y}-${String(m).padStart(2, '0')}-01&view=story&story=${storySlug(s.story.id)}&step=${s.story.step + 1}`;
  const parts = [`date=${y}-${String(m).padStart(2, '0')}-01`, `view=${s.view}`];
  if (s.at) parts.push(`at=${s.at.lat.toFixed(5)},${s.at.lon.toFixed(5)},${s.at.zoom.toFixed(2)}`);
  if (s.sel) parts.push(`sel=${s.sel}`);
  if (s.base !== 'roads') parts.push(`layer=${s.base}`);
  if (s.model) parts.push(`model=${s.model}`);
  if (s.view === 'ride' && s.step) parts.push(`step=${s.step}`);
  if (s.view === 'field' && s.pt) parts.push(`pt=${s.pt[0].toFixed(5)},${s.pt[1].toFixed(5)}`);
  if (s.view === 'day' && s.clock != null) parts.push(`t=${hhmm(s.clock)}`);
  if (s.view === 'timeline' && s.tl) {
    const e = (x: string) => encodeURIComponent(x).replace(/%20/g, '+').replace(/%3A/gi, ':').replace(/%2C/gi, ',');
    if (s.tl.q) parts.push(`q=${e(s.tl.q)}`);
    if (s.tl.from != null) parts.push(`from=${s.tl.from}`);
    if (s.tl.to != null) parts.push(`to=${s.tl.to}`);
    if (s.tl.f) parts.push(`f=${e(s.tl.f)}`);
    if (s.tl.id) parts.push(`id=${e(s.tl.id)}`);
  }
  return '#' + parts.join('&');
}

/* Every write of the address bar goes through setHash (owner bug report 2026-12-13: Safari throws a SecurityError after
 * 100 history.replaceState calls in 10 s, and the throw unmounted the app). Writes are skipped when the hash is unchanged,
 * coalesced (trailing debounce of DEBOUNCE ms for continuous changes such as the slider, the clock or map moves), never
 * closer together than MIN_GAP ms (at most 40 in 10 s), and a refused write is caught. */
const DEBOUNCE = 400, MIN_GAP = 250;
let pending: string | null = null, timer = 0, last = -Infinity, due = 0, base = '', pendingPush = false;
export const hashStats = { writes: 0, refused: 0 };
function flush() {
  timer = 0;
  const h = pending; pending = null;
  // the address changed under us (a link, the back button, a test) since the write was asked for: that address wins
  const push = pendingPush; pendingPush = false;
  if (h == null || location.hash === h || location.hash !== base) return;
  last = Date.now();
  try { if (push) history.pushState(null, '', h); else history.replaceState(null, '', h); hashStats.writes++; } catch { hashStats.refused++; }
}
/** Ask for the hash to become h. continuous: part of a stream of changes (slider, clock, map move), written once it settles. */
export function setHash(h: string, continuous = false) {
  if (location.hash === h && pending == null) return;
  if (pending == null) base = location.hash;
  pending = h;
  const now = Date.now(), gap = Math.max(0, MIN_GAP - (now - last)), at = now + (continuous ? Math.max(DEBOUNCE, gap) : gap);
  if (timer && !continuous && due <= at) return;      // a write is already due as soon as the cap allows; it takes the new hash
  if (timer) clearTimeout(timer);
  due = at; timer = window.setTimeout(flush, at - now);
}
/** A new history entry for h (a selection opened by a click, so the browser's Back undoes it): at most one per user
 *  click, never closer than MIN_GAP to the last write, and a refused push is caught. Within MIN_GAP of the last write
 *  the push waits for the gap (GOAL-5 A3: it used to become a replace, so a click just after a map move or the first
 *  position write lost its history entry and Back skipped the view); later writes before it is made join it. */
export function pushHash(h: string) {
  if (location.hash === h && pending == null) return;
  const wait = MIN_GAP - (Date.now() - last);
  if (wait > 0) {
    if (pending == null) base = location.hash;
    pending = h; pendingPush = true;
    if (timer) clearTimeout(timer);
    due = Date.now() + wait; timer = window.setTimeout(flush, wait);
    return;
  }
  if (timer) clearTimeout(timer); timer = 0; pending = null; pendingPush = false;
  last = Date.now();
  try { history.pushState(null, '', h); hashStats.writes++; } catch { hashStats.refused++; }
}
/** Drop a write not yet made (a link followed inside the page has set the hash itself). */
export function cancelHash() { if (timer) clearTimeout(timer); timer = 0; pending = null; pendingPush = false; }
if (typeof window !== 'undefined') window.addEventListener('pagehide', () => { if (timer) { clearTimeout(timer); flush(); } });
