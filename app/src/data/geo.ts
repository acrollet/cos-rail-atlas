// Small plane-geometry helpers for the ride and field views. Distances use a local equirectangular projection
// (good to well under 1% over the few kilometres of the map area).
import type { View } from './load';

export type LonLat = [number, number];
const R = 6371008.8;
const rad = (d: number) => (d * Math.PI) / 180;

/** The line strings of a LineString or MultiLineString geometry. */
export function linesOf(g: GeoJSON.Geometry | null | undefined): LonLat[][] {
  if (!g) return [];
  if (g.type === 'LineString') return [g.coordinates as LonLat[]];
  if (g.type === 'MultiLineString') return g.coordinates as LonLat[][];
  return [];
}

/** Metres east and north of p from o. */
function enu(o: LonLat, p: LonLat): [number, number] {
  return [rad(p[0] - o[0]) * R * Math.cos(rad(o[1])), rad(p[1] - o[1]) * R];
}
export function distM(a: LonLat, b: LonLat): number { const [x, y] = enu(a, b); return Math.hypot(x, y); }

/** Compass bearing in degrees (0 = north, clockwise) from a to b. */
export function bearingDeg(a: LonLat, b: LonLat): number {
  const [x, y] = enu(a, b);
  return (Math.atan2(x, y) * 180 / Math.PI + 360) % 360;
}
const POINTS = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'];
export const compass = (deg: number) => POINTS[Math.round(deg / 45) % 8];

/** Nearest point of a geometry to p, and its distance in metres. */
export function nearestOn(g: GeoJSON.Geometry, p: LonLat): { d: number; at: LonLat } {
  let best = { d: Infinity, at: p as LonLat };
  for (const ln of linesOf(g)) {
    for (let i = 0; i < ln.length; i++) {
      const a = ln[i], b = ln[i + 1] ?? ln[i];
      const [ax, ay] = enu(p, a), [bx, by] = enu(p, b);
      const dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy;
      const t = L ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / L)) : 0;
      const qx = ax + t * dx, qy = ay + t * dy, d = Math.hypot(qx, qy);
      if (d < best.d) best = { d, at: [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])] };
    }
  }
  return best;
}

export function lengthM(g: GeoJSON.Geometry | null | undefined): number {
  let s = 0;
  for (const ln of linesOf(g)) for (let i = 1; i < ln.length; i++) s += distM(ln[i - 1], ln[i]);
  return s;
}

export function boundsOf(gs: (GeoJSON.Geometry | null | undefined)[]): [LonLat, LonLat] | null {
  let w = Infinity, s = Infinity, e = -Infinity, n = -Infinity;
  for (const g of gs) for (const ln of linesOf(g)) for (const [x, y] of ln) { w = Math.min(w, x); e = Math.max(e, x); s = Math.min(s, y); n = Math.max(n, y); }
  return Number.isFinite(w) ? [[w, s], [e, n]] : null;
}

/** A polygon approximating a circle of radius r metres round c (for the field view's search ring). */
/** The point d metres from c along a compass bearing (degrees from north). */
export function along(c: LonLat, bearing: number, d: number): LonLat {
  const a = rad(bearing);
  return [c[0] + (d * Math.sin(a)) / (R * Math.cos(rad(c[1]))) * (180 / Math.PI), c[1] + (d * Math.cos(a)) / R * (180 / Math.PI)];
}

export function circle(c: LonLat, r: number, n = 48): LonLat[] {
  const out: LonLat[] = [];
  for (let i = 0; i <= n; i++) {
    const a = (2 * Math.PI * i) / n;
    out.push([c[0] + (r * Math.sin(a)) / (R * Math.cos(rad(c[1]))) * (180 / Math.PI), c[1] + (r * Math.cos(a)) / R * (180 / Math.PI)]);
  }
  return out;
}

export interface RideStep { seg: string; lengthM: number; startM: number; gapM: number | null; reversed: boolean }

/** A route's segments in riding order, end to end. The sources list a route's segments, not their order, so the order
 *  is taken from the track model: start at the segment end farthest from the route's middle (a terminus), then go on to
 *  whichever remaining segment has an end nearest the current end. Where that end is more than JOIN_M away the step
 *  records the gap: the model does not join the two pieces there. Nothing is added between segments. */
export const JOIN_M = 60;
export function rideSteps(view: View, routeId: string, exclude?: Set<string>): RideStep[] {
  const r = view.routes[routeId];
  if (!r) return [];
  const ends: Record<string, [LonLat, LonLat]> = {};
  for (const id of r.segs) {
    if (exclude?.has(id)) continue;
    const ls = linesOf(view.segs[id]?.geometry);
    if (!ls.length) continue;
    const first = ls[0][0], last = ls[ls.length - 1][ls[ls.length - 1].length - 1];
    ends[id] = [first, last];
  }
  const ids = r.segs.filter(id => ends[id] && !exclude?.has(id));
  if (!ids.length) return [];
  const all = ids.flatMap(id => ends[id]);
  const mid: LonLat = [all.reduce((s, p) => s + p[0], 0) / all.length, all.reduce((s, p) => s + p[1], 0) / all.length];
  // the start: the end farthest from the middle that does not meet another of the route's segments
  let start = ids[0], startRev = false, far = -1;
  for (const id of ids) for (const k of [0, 1] as const) {
    const p = ends[id][k];
    const joined = ids.some(o => o !== id && Math.min(distM(p, ends[o][0]), distM(p, ends[o][1])) <= JOIN_M);
    const d = distM(p, mid) + (joined ? 0 : 1e6);
    if (d > far) { far = d; start = id; startRev = k === 1; }
  }
  const left = new Set(ids); left.delete(start);
  const out: RideStep[] = [];
  let cur = startRev ? ends[start][0] : ends[start][1], pos = 0;
  const L0 = lengthM(view.segs[start].researchGeometry ?? view.segs[start].geometry);
  out.push({ seg: start, lengthM: L0, startM: 0, gapM: null, reversed: startRev }); pos = L0;
  while (left.size) {
    let best = '', bd = Infinity, brev = false;
    for (const id of left) for (const k of [0, 1] as const) {
      const d = distM(cur, ends[id][k]);
      if (d < bd) { bd = d; best = id; brev = k === 1; }
    }
    left.delete(best);
    const L = lengthM(view.segs[best].researchGeometry ?? view.segs[best].geometry);
    out.push({ seg: best, lengthM: L, startM: pos, gapM: bd > JOIN_M ? bd : null, reversed: brev });
    pos += L;
    cur = brev ? ends[best][0] : ends[best][1];
  }
  return out;
}

/** The opening view, derived from the data (visual review 2, A1): every streetcar line, every place with a position,
 *  every "line not drawn beyond" marker, and every other line that stays within 2 km of those (the Incline, say).
 *  Lines that run on out of the area (main lines to Denver and Pueblo, the cog line up the peak) count by their ends
 *  and places only, so the view holds the local network rather than the whole state. */
export function homeBounds(view: View): [LonLat, LonLat] {
  let w = Infinity, s = Infinity, e = -Infinity, n = -Infinity;
  const add = ([x, y]: LonLat) => { w = Math.min(w, x); e = Math.max(e, x); s = Math.min(s, y); n = Math.max(n, y); };
  const segs = Object.values(view.segs);
  for (const sg of segs) if (sg.mode === 'streetcar') for (const ln of linesOf(sg.geometry)) ln.forEach(add);
  for (const p of Object.values(view.places)) if (p.lat != null && p.lon != null) add([p.lon, p.lat]);
  for (const x of view.ends) add([x.lon, x.lat]);
  if (!Number.isFinite(w)) return [[-104.93, 38.77], [-104.76, 38.88]];
  const core: [LonLat, LonLat] = [[w, s], [e, n]];
  const mx = 2000 / (111320 * Math.cos(rad((s + n) / 2))), my = 2000 / 111320;
  const near = ([x, y]: LonLat) => x >= core[0][0] - mx && x <= core[1][0] + mx && y >= core[0][1] - my && y <= core[1][1] + my;
  for (const sg of segs) if (sg.mode !== 'streetcar') { const pts = linesOf(sg.geometry).flat(); if (pts.length && pts.every(near)) pts.forEach(add); }
  return [[w, s], [e, n]];
}
