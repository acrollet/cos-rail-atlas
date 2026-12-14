// "A day at the depot" as a moving scene (owner decisions 2026-12-13). Two kinds of vehicle, told apart everywhere:
//  - trains of the nearest printed timetable: at their depot at the printed minute, exactly; between the edge of the map
//    (or the end of the drawn line) and the depot they run at an assumed speed on their own line, in their printed direction;
//  - streetcars (and the Incline) on the routes of the nearest route snapshot: illustrative only. No streetcar schedule
//    is known; the headway, speed, layover and service day come from gis/day-params.json, each with its basis.
// Every figure that is not printed in a source comes from that file, and each vehicle carries the list of what about it
// is evidenced and what is assumed.
import type { View } from './load';
import type { Service } from './types';
import { nearestSnapshot, SNAPSHOT_WINDOW, mon } from './derive';
import { linesOf, distM, rideSteps, lengthM, bearingDeg, JOIN_M, type LonLat } from './geo';
import { DAY_MIN, parseClock, fmtClock, type DayTable, type DayTrain } from './day';

// ---- parameters (gis/day-params.json) ----
type Periods = [string, string, number][];
/** How cars use one end of a route (gis/day-params.json, terminals): 'loop' runs once round ring (segment ids in
 *  running order) and leaves the way it came; 'reverse' (or anything else, or no entry) stops and runs back. */
export interface Terminal {
  end: string; at: string; terminal: string; basis?: string;
  ring?: string[]; place?: string; direction?: string; direction_note?: string;
  loop_place?: string; loop_shape?: string;
}
export interface RouteParams {
  terminals?: Terminal[];
  headway_min?: number; headway_periods?: Periods; headway_basis?: string;
  speed_kmh?: number; speed_basis?: string; layover_min?: number; layover_basis?: string;
  first?: string; last?: string; service_basis?: string;
  /** each end's own printed service (GOAL-4 D3): keyed by a terminal's 'end' (town, outer, ...); cars leave that end
   *  at its own first and last minutes and headway; by_end_basis gives the source */
  by_end?: Record<string, EndService>; by_end_basis?: string;
}
export interface EndService { first: string; last: string; headway_min?: number; headway_periods?: Periods }
export interface SnapParams extends Required<Pick<RouteParams, 'headway_min' | 'headway_basis' | 'speed_kmh' | 'speed_basis' | 'layover_min' | 'layover_basis' | 'first' | 'last' | 'service_basis'>> {
  routes?: Record<string, RouteParams>;
}
export interface ExtraParams {
  id: string; kind: 'incline'; name: string; seg: string; evidence_date: string; window_years: number;
  headway_min: number; first: string; last: string; headway_basis: string; trip_min: number; trip_basis: string; layover_min: number; layover_basis: string;
}
export interface RailroadParams { operator: string; kind: 'steam' | 'motor' | 'cog'; line_km?: number; speed?: 'printed'; speed_basis?: string; note?: string }
export interface DayParams {
  streetcars: { note: string; snapshots: Record<string, SnapParams> };
  extras?: ExtraParams[];
  trains: {
    approach_speed_kmh: number; approach_speed_basis: string; stop_min: number; stop_basis: string;
    railroads: Record<string, RailroadParams>; motive_power_basis: string; depot_only: Record<string, string>;
  };
  sun: { latitude: number; longitude: number; basis: string };
}

// ---- paths along the drawn track ----
export interface Path { pts: LonLat[]; cum: number[]; len: number }
export function makePath(pts: LonLat[]): Path {
  const clean: LonLat[] = [];
  for (const p of pts) if (!clean.length || distM(clean[clean.length - 1], p) > 0.05) clean.push(p);
  const cum = [0];
  for (let i = 1; i < clean.length; i++) cum.push(cum[i - 1] + distM(clean[i - 1], clean[i]));
  return { pts: clean, cum, len: cum[cum.length - 1] ?? 0 };
}
/** The point s metres along a path (clamped to its ends). */
export function pointAt(p: Path, s: number): LonLat {
  if (p.pts.length < 2 || s <= 0) return p.pts[0];
  if (s >= p.len) return p.pts[p.pts.length - 1];
  let lo = 0, hi = p.cum.length - 1;
  while (hi - lo > 1) { const mid = (lo + hi) >> 1; if (p.cum[mid] <= s) lo = mid; else hi = mid; }
  const a = p.pts[lo], b = p.pts[hi], f = (s - p.cum[lo]) / ((p.cum[hi] - p.cum[lo]) || 1);
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
}
/** Nearest position along a path to point q: distance along (s) and off (d), in metres. */
function locate(p: Path, q: LonLat): { s: number; d: number } {
  let best = { s: 0, d: Infinity };
  for (let i = 1; i < p.pts.length; i++) {
    const a = p.pts[i - 1], b = p.pts[i], L = p.cum[i] - p.cum[i - 1];
    if (!L) continue;
    // local metres, a at the origin
    const kx = 111320 * Math.cos(a[1] * Math.PI / 180), ky = 110574;
    const bx = (b[0] - a[0]) * kx, by = (b[1] - a[1]) * ky, qx = (q[0] - a[0]) * kx, qy = (q[1] - a[1]) * ky;
    const f = Math.max(0, Math.min(1, (qx * bx + qy * by) / (bx * bx + by * by)));
    const d = Math.hypot(qx - f * bx, qy - f * by);
    if (d < best.d) best = { s: p.cum[i - 1] + f * L, d };
  }
  return best;
}
const segPts = (view: View, id: string, rev: boolean): LonLat[] => {
  const ls = linesOf(view.segs[id]?.geometry);
  const pts = ls.flat() as LonLat[];
  return rev ? [...pts].reverse() : pts;
};
const inBox = (box: [[number, number], [number, number]] | undefined, p: LonLat) =>
  !box || (p[0] >= box[0][0] && p[0] <= box[1][0] && p[1] >= box[0][1] && p[1] <= box[1][1]);

// ---- vehicles ----
export type VKind = 'streetcar' | 'steam' | 'motor' | 'cog' | 'incline';
export interface Disclosure { evidenced: string[]; assumed: string[] }
interface Run {
  id: string; kind: VKind; label: string; group: string; color: string;
  path: Path;
  /** position along the path (metres) at clock minute m, or null when the vehicle is not on the map */
  at: (m: number) => number | null;
  /** at a depot or terminal at minute m (not moving) */
  resting: (m: number) => boolean;
  info: Disclosure; source: string; svc?: string; route?: string; rev?: boolean;
}
export interface VehicleNow {
  id: string; kind: VKind; label: string; group: string; color: string; lon: number; lat: number;
  /** a point a little further on in the direction of travel, and one a little behind: the heading is the line between
   *  them, so through a rounded corner it turns smoothly with the arc */
  ahead: LonLat; behind: LonLat; heading: number; resting: boolean; illustrative: boolean; info: Disclosure; source: string; svc?: string; route?: string;
  /** the vehicle's path and position on it (for drawing following cars behind a locomotive) */
  path: Path; s: number; dir: 1 | -1;
}
export interface RouteNote { id: string; name: string; color: string; runKm: number; routeKm: number; pieces: number; headway: string; params: { label: string; value: string; basis: string }[]; circuit?: boolean }
export interface DepotOnly { svc: string; label: string; station: string; why: string }
export interface DayScene {
  runs: Run[];
  /** streetcar snapshot in use (null: none within the window, or no streetcar routes in it) */
  snapshot: { date: string; label: string; source: string } | null;
  routes: RouteNote[];
  extras: RouteNote[];
  trains: { svc: string; label: string; kind: VKind; line: string }[];
  depotOnly: DepotOnly[];
  trainParams: { label: string; value: string; basis: string }[];
  sun: { rise: number; set: number; basis: string; doy: number; lat: number; lon: number };
  illustrativeStreetcars: boolean;
  /** 'all' when every streetcar route's headway is evidenced (printed), 'some', or 'none' */
  streetcarTiming: 'all' | 'some' | 'none';
}

const hm = (s: string) => { const m = /^(\d{1,2}):(\d{2})$/.exec(s); return m ? Number(m[1]) * 60 + Number(m[2]) : 0; };
const isEvidenced = (b?: string) => !!b && /^(evidenced|derived)/i.test(b);

function departures(first: number, last: number, dflt: number, periods?: Periods): number[] {
  const out: number[] = [];
  const at = (x: number) => { for (const [a, b, h] of periods ?? []) if (x >= hm(a) && x < hm(b)) return h; return dflt; };
  for (let x = first; x <= last && out.length < 400; x += Math.max(2, at(x))) out.push(x);
  return out;
}

/** Departures from one end with its printed first and last minutes honoured: stepped from the first by the headway; where
 *  the steps miss the printed last minute, the last car is drawn at it (in place of a step less than half a headway before). */
function endDepartures(e: EndService, dflt: number): number[] {
  const f = hm(e.first), l = hm(e.last), h = e.headway_min ?? dflt;
  const out = departures(f, l, h, e.headway_periods);
  const at = (x: number) => { for (const [a, b, hh] of e.headway_periods ?? []) if (x >= hm(a) && x < hm(b)) return hh; return h; };
  const z = out[out.length - 1];
  if (z != null && z !== l) { if (l - z < at(z) / 2) out[out.length - 1] = l; else out.push(l); }
  return out;
}

/** One-way trips that start at one end at its own printed departures (GOAL-4 D3, routes with by_end): a car runs from
 *  s0 to s1 along the path (s1 < s0 runs it backwards) at the given speed (metres a minute) and, at a far terminal,
 *  stands for the layover; a car ending part-way (leaving a circuit's loop) is not shown after it gets there. */
function oneWay(path: Path, deps: number[], s0: number, s1: number, vMin: number, layMin: number, key: string, from: string,
  base: Omit<Run, 'id' | 'path' | 'at' | 'resting' | 'label' | 'rev'> & { label: string; idp: string }): Run[] {
  const runMin = Math.abs(s1 - s0) / vMin;
  return deps.filter(d => d < DAY_MIN).map(d => ({
    ...base, rev: s1 < s0, id: `${base.idp}:${key}${String(d).padStart(4, '0')}`, path, label: `${base.label}, car leaving ${from} ${fmtClock(d)}`,
    at: (m: number) => (m < d || m > d + runMin + layMin ? null : s0 + (s1 - s0) * Math.min(1, (m - d) / runMin)),
    resting: (m: number) => m > d + runMin,
  }));
}

/** Back-and-forth trips over one path: a car leaves each end at each departure, runs at the given running time and
 *  stands at the far end for the layover. */
function shuttle(path: Path, deps: number[], runMin: number, layMin: number, base: Omit<Run, 'id' | 'path' | 'at' | 'resting' | 'label' | 'rev'> & { label: string; idp: string }): Run[] {
  const out: Run[] = [];
  for (const rev of [false, true]) for (const d of deps) {
    const end = d + runMin + layMin;
    if (d >= DAY_MIN) continue;
    out.push({
      ...base, rev, id: `${base.idp}:${rev ? 'b' : 'a'}${String(d).padStart(4, '0')}`, path, label: `${base.label}, car leaving ${fmtClock(d)}`,
      at: m => (m < d || m > end ? null : (() => { const f = Math.min(1, (m - d) / runMin); return (rev ? 1 - f : f) * path.len; })()),
      resting: m => m > d + runMin,
    });
  }
  return out;
}

/** One-way trips round a circuit (a route with a turning loop, or a circle route): a car leaves the start at each
 *  departure, runs the whole circuit at the given running time and stands at the start for the layover. */
function circuit(path: Path, deps: number[], runMin: number, layMin: number, base: Omit<Run, 'id' | 'path' | 'at' | 'resting' | 'label' | 'rev'> & { label: string; idp: string }): Run[] {
  return deps.filter(d => d < DAY_MIN).map(d => ({
    ...base, rev: false, id: `${base.idp}:c${String(d).padStart(4, '0')}`, path, label: `${base.label}, car leaving ${fmtClock(d)}`,
    at: (m: number) => (m < d || m > d + runMin + layMin ? null : Math.min(1, (m - d) / runMin) * path.len),
    resting: (m: number) => m > d + runMin,
  }));
}

/** Points along a list of points, trimmed by d metres at its start (head) or end (tail). */
function trim(pts: LonLat[], d: number, tail: boolean): LonLat[] {
  const q = tail ? [...pts].reverse() : pts;
  let left = d, i = 1;
  for (; i < q.length; i++) {
    const L = distM(q[i - 1], q[i]);
    if (L >= left) { const f = left / (L || 1); const cut: LonLat = [q[i - 1][0] + (q[i][0] - q[i - 1][0]) * f, q[i - 1][1] + (q[i][1] - q[i - 1][1]) * f]; const out = [cut, ...q.slice(i)]; return tail ? out.reverse() : out; }
    left -= L;
  }
  return tail ? [q[q.length - 1]] : [q[q.length - 1]];
}
/** Join two runs of points end to start. Where the second sets off back the way the first came (a car leaving a loop
 *  the way it came in, at a corner the track model draws square), the corner is cut over JOIN_CUT_M each side, so the
 *  car turns rather than reversing on the spot. */
const JOIN_CUT_M = 15;
function joinRuns(a: LonLat[], b: LonLat[]): LonLat[] {
  if (a.length < 2 || b.length < 2) return [...a, ...b];
  const h1 = bearingDeg(a[a.length - 2], a[a.length - 1]), h2 = bearingDeg(b[0], b[1]);
  const turn = Math.abs(((h2 - h1 + 540) % 360) - 180);
  return turn > 100 ? [...trim(a, JOIN_CUT_M, true), ...trim(b, JOIN_CUT_M, false)] : [...a, ...b];
}
/** A ring's points in running order (segments as listed, each turned to follow on from the last), starting from the
 *  ring point nearest q and closed back to it. */
function ringFrom(view: View, ring: string[], q: LonLat): LonLat[] | null {
  const pts: LonLat[] = [];
  for (const id of ring) {
    const p = segPts(view, id, false);
    if (p.length < 2) return null;
    if (!pts.length) {
      // the first segment is turned so that its far end meets the next one
      const nx = ring.length > 1 ? segPts(view, ring[1], false) : p;
      const dEnd = Math.min(distM(p[p.length - 1], nx[0]), distM(p[p.length - 1], nx[nx.length - 1]));
      const dStart = Math.min(distM(p[0], nx[0]), distM(p[0], nx[nx.length - 1]));
      pts.push(...(dEnd <= dStart ? p : [...p].reverse()));
    } else {
      const last = pts[pts.length - 1];
      pts.push(...(distM(last, p[0]) <= distM(last, p[p.length - 1]) ? p : [...p].reverse()));
    }
  }
  if (distM(pts[0], pts[pts.length - 1]) > JOIN_M) return null;           // not a closed ring in the model
  let k = 0, bd = Infinity;
  for (let i = 0; i < pts.length; i++) { const d = distM(pts[i], q); if (d < bd) { bd = d; k = i; } }
  if (bd > JOIN_M) return null;
  return [...pts.slice(k), ...pts.slice(1, k + 1)];
}

export interface RouteShape { path: Path | null; pieces: number; routeM: number; legM: number; circuit: boolean; notes: string[]; assumedNotes: string[] }
/** Order a route's segments end to end (the Ride view's rule) and keep the longest piece that joins in the model and is
 *  in service at month t. Where a terminal is a loop (gis/day-params.json terminals) and its ring is drawn and in service,
 *  the path runs round the ring and back out (one circuit); a route whose track closes on itself is a circle. */
function routePath(view: View, rid: string, t: number, terms: Terminal[] = []): RouteShape {
  const live = (id: string) => { const sg = view.segs[id]; return !!sg && sg.a <= t && sg.b >= t; };
  const loops = terms.filter(x => x.terminal === 'loop' && x.ring?.length);
  const ringSegs = new Set(loops.flatMap(x => x.ring ?? []));
  const steps = rideSteps(view, rid, ringSegs);
  const pieces: { seg: string; rev: boolean }[][] = [];
  let cur: { seg: string; rev: boolean }[] = [];
  let routeM = 0;
  for (const st of steps) {
    routeM += st.lengthM;
    const on = live(st.seg);
    if (!on || st.gapM != null) { if (cur.length) pieces.push(cur); cur = []; }
    if (on) cur.push({ seg: st.seg, rev: st.reversed });
  }
  if (cur.length) pieces.push(cur);
  let best: LonLat[] | null = null, bl = -1;
  for (const pc of pieces) {
    const pts = pc.flatMap(x => segPts(view, x.seg, x.rev));
    const p = makePath(pts);
    if (p.len > bl) { bl = p.len; best = p.pts; }
  }
  const out: RouteShape = { path: best ? makePath(best) : null, pieces: pieces.length, routeM, legM: Math.max(0, bl), circuit: false, notes: [], assumedNotes: [] };
  if (!best || best.length < 2) return out;
  // turning loops at either end
  let atStart: LonLat[] | null = null, atEnd: LonLat[] | null = null;
  for (const x of loops) {
    if (!(x.ring ?? []).every(live)) continue;
    for (const which of ['end', 'start'] as const) {
      const q = which === 'end' ? best[best.length - 1] : best[0];
      if ((which === 'end' ? atEnd : atStart)) continue;
      const r = ringFrom(view, x.ring as string[], q);
      if (!r) continue;
      if (which === 'end') atEnd = r; else atStart = r;
      const where = (x.place && view.places[x.place]?.name) || `the ${x.end} end`;
      const dir = x.direction_note ? `; ${x.direction_note}` : '';
      (x.direction === 'assumed' || !x.direction ? out.assumedNotes : out.notes).push(`Turns on the loop at ${where}, then leaves the way it came (running direction ${x.direction ?? 'assumed'}${dir})`);
      break;
    }
  }
  for (const x of terms) if (x.terminal !== 'loop' && x.loop_place && /not known/i.test(x.loop_shape ?? '')) {
    const nm = view.places[x.loop_place]?.name ?? x.loop_place;
    out.assumedNotes.push(`At ${nm} a turning loop is recorded but its track is not known: cars are shown reversing at the drawn end`);
  }
  const back = [...best].reverse();
  let c: LonLat[] | null = null;
  if (atEnd && atStart) c = joinRuns(joinRuns(joinRuns(best, atEnd), back), atStart);
  else if (atEnd) c = joinRuns(joinRuns(best, atEnd), back);
  else if (atStart) c = joinRuns(joinRuns(back, atStart), best);
  else if (bl > 300 && distM(best[0], best[best.length - 1]) <= JOIN_M) { c = best; out.assumedNotes.push('Cars run round the route in one direction (direction assumed)'); }
  if (c) { out.path = makePath(c); out.circuit = true; }
  return out;
}

// ---- trains ----
type Dir = LonLat | 'away';
function dirOf(sv: Service): { arrive: Dir; depart: Dir } | null {
  const txt = `${sv.direction}`.toLowerCase();
  const m = /(north|south|east|west)bound/.exec(txt);
  if (m) {
    const v: Record<string, LonLat> = { north: [0, 1], south: [0, -1], east: [1, 0], west: [-1, 0] };
    const d = v[m[1]];
    return { arrive: [-d[0], -d[1]], depart: d };
  }
  if (/^(up|down)\b/.test(txt)) return { arrive: 'away', depart: 'away' };
  return null;
}
/** The track from the depot outwards along one direction: start on the segment nearest the depot, go to whichever of
 *  its ends lies more in that direction, then on through joining segments (ends within JOIN_M) that run on most in it. */
function branch(view: View, segs: string[], depot: LonLat, dir: Dir): { path: Path; names: string[] } | null {
  let near: { id: string; path: Path; s: number; d: number } | null = null;
  for (const id of segs) {
    const p = makePath(segPts(view, id, false));
    if (p.len < 1) continue;
    const l = locate(p, depot);
    if (!near || l.d < near.d) near = { id, path: p, ...l };
  }
  if (!near || near.d > 200) return null;
  const score = (from: LonLat, to: LonLat, L: number) => {
    if (dir === 'away') return L;
    const kx = Math.cos(from[1] * Math.PI / 180);
    return (to[0] - from[0]) * kx * dir[0] + (to[1] - from[1]) * dir[1];
  };
  const opts = [false, true].map(rev => {
    const pts: LonLat[] = [pointAt(near!.path, near!.s)];
    if (rev) { for (let i = near!.path.pts.length - 1; i >= 0; i--) if (near!.path.cum[i] < near!.s) pts.unshift(near!.path.pts[i]); pts.reverse(); }
    else for (let i = 0; i < near!.path.pts.length; i++) if (near!.path.cum[i] > near!.s) pts.push(near!.path.pts[i]);
    const used = new Set([near!.id]), names = [near!.id];
    for (;;) {
      const end = pts[pts.length - 1];
      let pick: { id: string; pts: LonLat[]; sc: number } | null = null;
      for (const id of segs) {
        if (used.has(id)) continue;
        const sp = segPts(view, id, false);
        if (sp.length < 2) continue;
        for (const rv of [false, true]) {
          const q = rv ? [...sp].reverse() : sp;
          if (distM(end, q[0]) > JOIN_M) continue;
          const sc = score(end, q[q.length - 1], lengthM(view.segs[id].geometry));
          if (!pick || sc > pick.sc) pick = { id, pts: q, sc };
        }
      }
      if (!pick || (dir !== 'away' && pick.sc <= 0)) break;
      used.add(pick.id); names.push(pick.id); pts.push(...pick.pts);
    }
    const path = makePath(pts);
    return { path, names, sc: score(pts[0], pts[pts.length - 1], path.len) };
  });
  const best = opts.reduce((a, b) => (b.sc > a.sc ? b : a));
  return best.path.len > 1 ? { path: best.path, names: best.names } : null;
}

const town = (s: string) => s.replace(/\s+(depot|station)$/i, '').trim().toLowerCase();
const here = (place: string, station: string) => !!place && (town(station).startsWith(place.toLowerCase()) || /^colorado springs$/i.test(place.trim()));

/** Sun altitude in degrees at minute m (Mountain Standard Time) of day-of-year doy (NOAA general solar position). */
export function sunAlt(doy: number, m: number, lat: number, lon: number): number {
  const g = 2 * Math.PI / 365 * (doy - 1 + (m / 60 - 12) / 24);
  const eq = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
  const dec = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
  const tst = m + eq + 4 * lon + 60 * 7;           // true solar time, minutes (Mountain Standard Time is UTC-7)
  const ha = (tst / 4 - 180) * Math.PI / 180, la = lat * Math.PI / 180;
  const cz = Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(ha);
  return 90 - Math.acos(Math.max(-1, Math.min(1, cz))) * 180 / Math.PI;
}
/** How dark the map is drawn (0 = day, up to 0.55 = night): full day above the horizon, darkening through civil and
 *  nautical twilight. */
export function darkness(sc: DayScene, m: number): number {
  const a = sunAlt(sc.sun.doy, m, sc.sun.lat, sc.sun.lon);
  return a >= -0.833 ? 0 : a <= -12 ? 0.55 : 0.55 * (-0.833 - a) / (12 - 0.833);
}

export function buildScene(view: View, t: number, d: DayTable | null, P: DayParams | null | undefined): DayScene {
  const runs: Run[] = [];
  const routes: RouteNote[] = [], extras: RouteNote[] = [];
  const box = view.layers.box;
  let snapshot: DayScene['snapshot'] = null;
  // ---- streetcars: the snapshot nearest the slider date (the Routes view's window) ----
  const sn = nearestSnapshot(view, t);
  const sp = sn && P ? P.streetcars.snapshots[sn.snapshot] : undefined;
  if (sn && sp) {
    const rids = sn.routes.filter(r => view.routes[r]?.mode === 'streetcar');
    for (const rid of rids) {
      const r = view.routes[rid], o = sp.routes?.[rid] ?? {};
      const { path, pieces, routeM, legM, circuit: circ, notes: tNotes, assumedNotes: tAssumed } = routePath(view, rid, t, o.terminals);
      const hw = o.headway_min ?? sp.headway_min, hb = o.headway_basis ?? sp.headway_basis;
      const sk = o.speed_kmh ?? sp.speed_kmh, sb = o.speed_basis ?? sp.speed_basis;
      const lay = o.layover_min ?? sp.layover_min, lb = o.layover_basis ?? sp.layover_basis;
      const first = o.first ?? sp.first, last = o.last ?? sp.last, fb = o.service_basis ?? sp.service_basis;
      const ends = o.by_end && Object.keys(o.by_end).length ? o.by_end : null;
      const endName = (k: string) => { const x = (o.terminals ?? []).find(q => q.end === k); return (x?.place && view.places[x.place]?.name) || (k === 'outer' ? 'the outer end' : k); };
      const hwOf = (h: number | undefined, pr?: Periods) => (pr ? pr.map(([a, b, x]) => `${x} min ${a}-${b}`).join(', ') : `${h ?? hw} min`);
      const hwText = ends ? Object.entries(ends).map(([k, e]) => `from ${endName(k)}: ${hwOf(e.headway_min, e.headway_periods)}`).join('; ') : hwOf(hw, o.headway_periods);
      const params = [
        { label: 'Headway', value: hwText, basis: ends ? o.by_end_basis ?? hb : hb },
        { label: 'Running speed', value: `${sk} km/h (${Math.round(sk / 1.609)} mph)`, basis: sb },
        { label: 'Layover at each end', value: `${lay} min`, basis: lb },
        { label: 'First and last car', value: ends ? Object.entries(ends).map(([k, e]) => `from ${endName(k)} ${e.first} to ${e.last}`).join('; ') : `${first} to ${last}`, basis: ends ? o.by_end_basis ?? fb : fb },
      ];
      routes.push({ id: rid, name: r.name, color: r.color, runKm: (circ ? legM : path?.len ?? 0) / 1000, routeKm: routeM / 1000, pieces, headway: hwText, params, circuit: circ });
      if (!path || path.len < 100) continue;
      snapshot = { date: sn.snapshot, label: sn.label, source: r.source };
      const runMin = path.len / (sk * 1000 / 60);
      const evid = [`Route: ${r.name}, as operated (${r.source}${r.page ? ', ' + r.page : ''}); drawn on the track model`];
      const assumed = ['This car and its position (illustrative)'];
      for (const x of params) (isEvidenced(x.basis) ? evid : assumed).push(`${x.label}: ${x.value} (${x.basis})`);
      if (pieces > 1) assumed.push(`Cars run only on the longest part of the route that joins in the track model (${((circ ? legM : path.len) / 1000).toFixed(1)} of ${(routeM / 1000).toFixed(1)} km)`);
      evid.push(...tNotes); assumed.push(...tAssumed);
      const base = { kind: 'streetcar' as const, label: r.name, idp: 'sc:' + rid, group: rid, color: r.color, info: { evidenced: evid, assumed }, source: r.source, route: rid };
      if (ends) {
        // each end at its own printed times (GOAL-4 D3). A circuit's path starts at the far end, runs in, round the loop and
        // back out: cars from the far end run to where they leave the loop; cars from the loop end run from there out to
        // the far end and stand. A shuttle's cars run end to end from whichever end they leave.
        const vMin = sk * 1000 / 60;
        const loopEnd = (o.terminals ?? []).find(q => q.terminal === 'loop')?.end;
        const startEnd = (() => {
          if (circ) return Object.keys(ends).find(k => k !== loopEnd) ?? 'outer';
          // the end whose terminal segment lies nearer the path's first point
          let best = '', bd = Infinity;
          for (const q of o.terminals ?? []) {
            const g = view.segs[q.at]?.geometry; if (!g) continue;
            const d0 = Math.min(...linesOf(g).flat().map(c => distM(c as LonLat, path.pts[0])));
            if (d0 < bd) { bd = d0; best = q.end; }
          }
          return best;
        })();
        const sExit = circ ? Math.max(0, path.len - Math.min(legM, path.len)) : 0;
        for (const [k, e] of Object.entries(ends)) {
          const deps = endDepartures(e, hw), from = endName(k), key = k.slice(0, 1);
          if (circ) runs.push(...(k === startEnd ? oneWay(path, deps, 0, sExit, vMin, 0, key, from, base) : oneWay(path, deps, sExit, path.len, vMin, lay, key, from, base)));
          else runs.push(...(k === startEnd ? oneWay(path, deps, 0, path.len, vMin, lay, key, from, base) : oneWay(path, deps, path.len, 0, vMin, lay, key, from, base)));
        }
        continue;
      }
      // a circuit (out, round the loop and back) is one trip; a car leaves the start at each departure
      runs.push(...(circ ? circuit(path, departures(hm(first), hm(last), hw, o.headway_periods), runMin, lay, base)
        : shuttle(path, departures(hm(first), hm(last), hw, o.headway_periods), runMin, lay, base)));
    }
  }
  // the Incline (and any other line given in extras), within its window of the dated evidence
  for (const x of P?.extras ?? []) {
    const sg = view.segs[x.seg];
    const et = mon({ from: x.evidence_date, to: x.evidence_date, precision: 'day', raw: x.evidence_date }) ?? 0;
    if (!sg || sg.a > t || sg.b < t || Math.abs(et - t) > x.window_years * 12) continue;
    const path = makePath(segPts(view, x.seg, false));
    const params = [
      { label: 'Headway', value: `${x.headway_min} min each way, ${x.first} to ${x.last}`, basis: x.headway_basis },
      { label: 'Trip time', value: `${x.trip_min} min`, basis: x.trip_basis },
      { label: 'Stand at each end', value: `${x.layover_min} min`, basis: x.layover_basis },
    ];
    extras.push({ id: x.id, name: x.name, color: '#5b3a30', runKm: path.len / 1000, routeKm: path.len / 1000, pieces: 1, headway: `${x.headway_min} min`, params });
    const evid = [`Line: ${sg.name} (track model)`], assumed = ['This car and its position (illustrative)'];
    for (const q of params) (isEvidenced(q.basis) ? evid : assumed).push(`${q.label}: ${q.value} (${q.basis})`);
    runs.push(...shuttle(path, departures(hm(x.first), hm(x.last), x.headway_min), x.trip_min, x.layover_min, {
      kind: 'incline', label: x.name, idp: 'ex:' + x.id, group: 'ex:' + x.id, color: '#5b3a30', info: { evidenced: evid, assumed }, source: x.headway_basis.replace(/^evidenced:\s*/i, ''),
    }));
  }
  // ---- trains of the nearest timetable ----
  const trains: DayScene['trains'] = [], depotOnly: DepotOnly[] = [];
  const T = P?.trains;
  const v0 = (T?.approach_speed_kmh ?? 40) * 1000 / 60;   // metres a minute
  const stop = T?.stop_min ?? 5;
  for (const tr of d?.trains ?? []) {
    const sv = tr.sv, label = `No. ${sv.train}${sv.name ? ' ' + sv.name : ''}, ${sv.operator_name}`;
    const pl = sv.place ? view.places[sv.place] : null;
    if (!pl || pl.lat == null || pl.lon == null) continue;          // listed without a mark, as before
    const rr = T?.railroads[sv.operator_name];
    // a train kept at its depot: drawn standing there from its printed arrival to its printed departure (an assumed
    // stop where only one time is printed), never on a line
    const atDepot = (why: string) => {
      depotOnly.push({ svc: sv.id, label, station: sv.station, why });
      const a = tr.arr ?? (tr.dep != null ? tr.dep - stop : null);
      let b = tr.dep ?? (tr.arr != null ? tr.arr + stop : null);
      if (a == null || b == null) return;
      if (b < a) b += DAY_MIN;
      const on = (m: number) => [m, m + DAY_MIN].some(x => x >= a && x <= b);
      const printed = [sv.arr ? `arr ${sv.arr}` : '', sv.dep ? `dep ${sv.dep}` : ''].filter(Boolean).join(', ');
      const assumed = [`Not moved on a line: ${why}`];
      if (tr.arr == null || tr.dep == null) assumed.push(`Time standing at the depot: ${stop} min, as only one time is printed (${T?.stop_basis ?? 'assumed'})`);
      runs.push({ id: 'tr:' + sv.id, kind: /motor car/i.test(sv.note) ? 'motor' : rr?.kind ?? 'steam', label, group: 'tr', color: '#7a5146',
        path: makePath([[pl!.lon as number, pl!.lat as number]]), at: m => (on(m) ? 0 : null), resting: () => true,
        info: { evidenced: [`Printed at ${sv.station}: ${printed} (${sv.timetable}; ${sv.cite})`, `Direction: ${sv.direction}`, ...(sv.note ? [`Note in the table: ${sv.note}`] : [])], assumed },
        source: sv.cite, svc: sv.id });
    };
    const why = T?.depot_only[sv.operator_name];
    if (!T || why) { atDepot(why ?? 'no parameters'); continue; }
    const dir = dirOf(sv);
    // the line: the 1939 route that lists this train, otherwise the railroad's lines in service at the timetable's date
    const route = Object.values(view.routes).find(r => r.services.some(x => x.id === sv.id));
    const segs = route ? route.segs : rr ? Object.values(view.segs).filter(s => s.operators.includes(view.operatorNames?.[rr.operator] ?? rr.operator) && s.mode !== 'streetcar' && s.a <= d!.t && s.b >= d!.t).map(s => s.id) : [];
    if (!rr || !dir || !segs.length) {
      atDepot(!dir ? 'the timetable does not print a direction the map can follow' : 'the line is not known in the model');
      continue;
    }
    const depot: LonLat = [pl.lon, pl.lat];
    const starts = here(sv.origin, sv.station), ends = here(sv.destination, sv.station);
    const inB = starts ? null : branch(view, segs, depot, dir.arrive);
    const outB = ends ? null : branch(view, segs, depot, dir.depart);
    if ((!starts && !inB) || (!ends && !outB)) { atDepot('the depot is not on the drawn line'); continue; }
    // one path: in from the edge, through the depot, out to the edge (each branch runs outward from the depot)
    const inPts = inB ? [...inB.path.pts].reverse() : [];
    const outPts = outB ? outB.path.pts : [];
    const path = makePath([...inPts, ...outPts]);
    const sDep = inB ? inB.path.len : 0;
    // speed: printed for the cog (terminal times over the line's length), otherwise the assumed approach speed
    let v = v0, speedTxt = `${T.approach_speed_kmh} km/h (${Math.round(T.approach_speed_kmh / 1.609)} mph)`, speedBasis = T.approach_speed_basis;
    if (rr.speed === 'printed' && rr.line_km) {
      const o = parseClock(sv.origin_time), e = parseClock(sv.dest_time);
      if (o != null && e != null && e > o) { v = rr.line_km * 1000 / (e - o); speedTxt = `${(v * 60 / 1000).toFixed(1)} km/h`; speedBasis = rr.speed_basis ?? 'derived'; }
    }
    // printed times: arrival and departure; one missing → an assumed stop; starting or ending here → stands for the stop
    const arr = tr.arr ?? (tr.dep != null ? tr.dep - stop : null);
    let dep = tr.dep ?? (tr.arr != null ? tr.arr + stop : null);
    if (arr == null || dep == null) continue;
    if (dep < arr) dep += DAY_MIN;                                    // stands over midnight
    const tIn = starts ? arr : arr - sDep / v;
    const tOut = ends ? dep : dep + (path.len - sDep) / v;
    const at = (m0: number): number | null => {
      for (const m of [m0, m0 + DAY_MIN, m0 - DAY_MIN]) {
        if (m < tIn || m > tOut) continue;
        const s = m < arr ? sDep - (arr - m) * v : m <= dep ? sDep : sDep + (m - dep) * v;
        const p = pointAt(path, s);
        return inBox(box, p) ? s : null;
      }
      return null;
    };
    const kind: VKind = rr.kind === 'cog' ? 'cog' : /motor car/i.test(sv.note) ? 'motor' : rr.kind;
    const printed = [tr.sv.arr ? `arr ${tr.sv.arr}` : '', tr.sv.dep ? `dep ${tr.sv.dep}` : ''].filter(Boolean).join(', ');
    const evid = [
      `Printed at ${sv.station}: ${printed} (${sv.timetable}; ${sv.cite})`,
      `Direction: ${sv.direction}${sv.origin ? `; from ${sv.origin}${sv.origin_time ? ' ' + sv.origin_time : ''}` : ''}${sv.destination ? `; to ${sv.destination}${sv.dest_time ? ' ' + sv.dest_time : ''}` : ''} (same table)`,
      `Line: ${(route ? route.name + ' (' + route.label + ')' : [...new Set([...(inB?.names ?? []), ...(outB?.names ?? [])].map(id => view.segs[id]?.name))].join(', '))}; drawn on the track model`,
    ];
    if (sv.days) evid.push(`Days: ${sv.days}`);
    if (sv.note) evid.push(`Note in the table: ${sv.note}`);
    const assumed = [`Position away from the depot (illustrative): ${speedTxt} between the depot and the edge of the map or the end of the drawn line (${speedBasis})`];
    if (tr.arr == null || tr.dep == null) assumed.push(`Stop at the depot: ${stop} min, as only one time is printed (${T.stop_basis})`);
    if (kind === 'steam') assumed.push(`Motive power: ${T.motive_power_basis}`);
    if (kind === 'cog') assumed.push('Drawn as a cog train; the timetable does not state the motive power (assumed)');
    runs.push({
      id: 'tr:' + sv.id, kind, label, group: 'tr', color: kind === 'cog' ? '#2f6b3f' : '#24467a', path, at,   // cog trains in the cog ink (not the red selection overprint)
      resting: m => { for (const x of [m, m + DAY_MIN]) if (x >= arr && x <= dep) return true; return false; },
      info: { evidenced: evid, assumed }, source: sv.cite, svc: sv.id,
    });
    trains.push({ svc: sv.id, label, kind, line: evid[2].replace(/^Line: /, '').replace(/; drawn on the track model$/, '') });
  }
  // the sun on the 15th of the slider month
  const mo = t % 12, doy = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334][mo] + 15;
  const lat = P?.sun.latitude ?? 38.834, lon = P?.sun.longitude ?? -104.821;
  let rise = 0, set = 0;
  for (let m = 1; m < DAY_MIN; m++) {
    const a0 = sunAlt(doy, m - 1, lat, lon), a1 = sunAlt(doy, m, lat, lon);
    if (a0 < -0.833 && a1 >= -0.833) rise = m;
    if (a0 >= -0.833 && a1 < -0.833) set = m;
  }
  const trainParams = T ? [
    { label: 'Speed between a depot and the edge of the map', value: `${T.approach_speed_kmh} km/h (${Math.round(T.approach_speed_kmh / 1.609)} mph)`, basis: T.approach_speed_basis },
    { label: 'Stop where only one time is printed', value: `${T.stop_min} min`, basis: T.stop_basis },
    ...Object.entries(T.railroads).filter(([, r]) => r.speed === 'printed').map(([k, r]) => ({ label: `${k} speed`, value: 'from printed times', basis: r.speed_basis ?? '' })),
    { label: 'Motive power of the main-line trains', value: 'steam', basis: T.motive_power_basis },
  ] : [];
  return {
    runs, snapshot, routes, extras, trains, depotOnly, trainParams,
    sun: { rise, set, basis: P?.sun.basis ?? 'computed', doy, lat, lon },
    illustrativeStreetcars: runs.some(r => r.kind === 'streetcar' || r.kind === 'incline'),
    streetcarTiming: (() => { const ev = routes.map(r => isEvidenced(r.params?.[0]?.basis)); return ev.length && ev.every(Boolean) ? 'all' : ev.some(Boolean) ? 'some' : 'none'; })(),
  };
}

/** Half the chord the heading is taken over (metres): short against the 15 m corner radius, so it follows the arc. */
export const HEAD_M = 4;
/** Compass heading (degrees) of travel at s metres along a path, over the chord from HEAD_M behind to HEAD_M ahead. */
export function headingAt(path: Path, s: number, dir: 1 | -1 = 1): number {
  const a = pointAt(path, Math.max(0, Math.min(path.len, s - dir * HEAD_M))), b = pointAt(path, Math.max(0, Math.min(path.len, s + dir * HEAD_M)));
  return bearingDeg(a, b);
}

/** Every vehicle on the map at clock minute m (fractional minutes move smoothly). */
export function vehiclesAt(sc: DayScene, m: number): VehicleNow[] {
  const out: VehicleNow[] = [];
  for (const r of sc.runs) {
    const s = r.at(m);
    if (s == null) continue;
    const s2 = r.at(m + 0.05);
    const dir: 1 | -1 = s2 != null && s2 < s ? -1 : r.rev ? -1 : 1;
    const p = pointAt(r.path, s), q = pointAt(r.path, s + dir * HEAD_M), bh = pointAt(r.path, s - dir * HEAD_M);
    out.push({ id: r.id, kind: r.kind, label: r.label, group: r.group, color: r.color, lon: p[0], lat: p[1], ahead: q, behind: bh,
      heading: headingAt(r.path, s, dir), resting: r.resting(m),
      illustrative: true, info: r.info, source: r.source, svc: r.svc, route: r.route, path: r.path, s, dir });
  }
  return out;
}

export const kindWord: Record<VKind, string> = { streetcar: 'Streetcar', steam: 'Train', motor: 'Motor car', cog: 'Cog train', incline: 'Incline car' };
export type { DayTrain };
export { SNAPSHOT_WINDOW };
