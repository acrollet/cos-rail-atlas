// Deep links: #date=1907-07-01&view=map|data|model|routes|schematic|ride|field&at=lat,lon,zoom&sel=<entity id>&layer=roads|topo|sanborn&model=<id>
// A day at the depot: view=day&t=<HHMM, 24-hour clock>.
// Ride the line: view=ride&sel=<route id>&step=<1-based step>. Field mode: view=field&pt=<lat>,<lon> (a picked point; a GPS
// position is never written into the link).
// The prototype's form (#y=1907&m=7&sel=...&layer=...) is still read.
import { T0, T1 } from './data/derive';
import { hhmm, readHHMM } from './data/day';
import type { Base, MapPos } from './map/MapView';

export type ViewName = 'map' | 'data' | 'model' | 'routes' | 'schematic' | 'ride' | 'field' | 'day';
export interface UrlState { t: number; view: ViewName; at: MapPos | null; sel: string | null; base: Base; model: string | null; step?: number | null; pt?: [number, number] | null; clock?: number | null }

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
  if (v === 'map' || v === 'data' || v === 'model' || v === 'routes' || v === 'schematic' || v === 'ride' || v === 'field' || v === 'day') out.view = v;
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
  const parts = [`date=${y}-${String(m).padStart(2, '0')}-01`, `view=${s.view}`];
  if (s.at) parts.push(`at=${s.at.lat.toFixed(5)},${s.at.lon.toFixed(5)},${s.at.zoom.toFixed(2)}`);
  if (s.sel) parts.push(`sel=${s.sel}`);
  if (s.base !== 'roads') parts.push(`layer=${s.base}`);
  if (s.model) parts.push(`model=${s.model}`);
  if (s.view === 'ride' && s.step) parts.push(`step=${s.step}`);
  if (s.view === 'field' && s.pt) parts.push(`pt=${s.pt[0].toFixed(5)},${s.pt[1].toFixed(5)}`);
  if (s.view === 'day' && s.clock != null) parts.push(`t=${hhmm(s.clock)}`);
  return '#' + parts.join('&');
}
