// The full timeline (view=timeline): every dated item in one list, with a client-side search index.
// Items: all events, dated public photos, one item per timetable and one per route snapshot. Every count comes from the
// data (atlas.json, labels.json); nothing here is typed in except the synonym table for period spellings.
import type { Atlas, AtlasDate, Service, StreetLabel } from './types';
import { fmtIso, mon, PD_LABEL, rightsShort, timetableT, yearOf, type View } from './derive';

export const Y0 = 1871, Y1 = 1971;
export type Kind = 'event' | 'photo' | 'timetable' | 'route';
export type Mode = 'streetcar' | 'steam';
export const KIND_LABEL: Record<Kind, string> = { event: 'Events', photo: 'Photos', timetable: 'Timetables', route: 'Routes' };
export const MODE_LABEL: Record<Mode, string> = { streetcar: 'Streetcar', steam: 'Steam and cog' };
export const CHECK_LABEL: Record<string, string> = { page: 'read on the page', ocr: 'quote in the scanned text', secondary: 'secondary source only', unreachable: 'source could not be reached', none: 'not yet checked' };

export interface TItem {
  id: string; kind: Kind;
  /** month index (year*12+month-1) for sorting; null when undated */
  t: number | null; year: number | null;
  dateText: string; precision: string;
  headline: string; tag: string;
  where: string; body: string; source: string;
  modes: Mode[]; lines: string[]; companies: string[]; checked: string | null;
  /** search text, folded (see fold) */
  hay: string;
  /** the address the item's "Show on the map" (or Day, Routes) link goes to */
  go: string; goLabel: string;
  /** the time map at the item's date with its (first) line selected */
  map: string;
  /** the words of that link when they are not "Show on the map" */
  mapLabel?: string;
  /** a photo's file, credit and rights */
  img?: string; full?: string; credit?: string | null; rights?: string | null; stated?: string;
  /** an event's linked segment ids (for the map link) */
  segs?: string[];
}

/* ---- folding and synonyms ---- */
/** Lower case, accents and apostrophes dropped, dashes as spaces: "Pike's" -> "pikes", "Cañon" -> "canon". */
export function fold(s: string): string {
  return foldMap(s).out;
}
/** fold() with, for each folded character, the index of the original character it came from (for <mark>). */
export function foldMap(s: string): { out: string; at: number[] } {
  let out = ''; const at: number[] = [];
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (c === "'" || c === '’' || c === '‘') continue;
    let f = c.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
    if (/[–—-]/.test(f)) f = ' ';
    for (const ch of f) { out += ch; at.push(i); }
  }
  return { out, at };
}
/** Period and modern spellings that name the same thing. Street renames come from data/labels.json (alt names). */
const SYN_BASE: string[][] = [
  ['canon', 'canyon'],
  ['colorado city', 'west colorado springs'],
  ['manitou springs', 'manitou'],
  ['nob hill', 'knob hill'],
  ['pikes peak', 'pike peak'],
];
const stripDir = (n: string) => n.replace(/^(N|S|E|W)\s+/, '');
export function synonyms(labels: StreetLabel[]): string[][] {
  // union of each street's modern name and its recorded period names ("W Bijou St" / "Park St", "Monroe St")
  const parent = new Map<string, string>();
  const find = (x: string): string => { const p = parent.get(x) ?? x; if (p === x) return x; const r = find(p); parent.set(x, r); return r; };
  const join = (a: string, b: string) => { parent.set(a, parent.get(a) ?? a); parent.set(b, parent.get(b) ?? b); const ra = find(a), rb = find(b); if (ra !== rb) parent.set(ra, rb); };
  for (const l of labels) for (const a of l.alt ?? []) { const m = fold(stripDir(l.n)), p = fold(a.name); if (m && p && m !== p) join(m, p); }
  const groups = new Map<string, string[]>();
  for (const k of parent.keys()) { const r = find(k); (groups.get(r) ?? groups.set(r, []).get(r)!).push(k); }
  return [...SYN_BASE, ...[...groups.values()].filter(g => g.length > 1)];
}

/* ---- the query: words, synonym groups and a year or range ---- */
export interface Query { terms: string[][]; years: [number, number] | null; text: string }
const YR = '(1[89]\\d\\d|20[0-2]\\d)';
const RANGE_RE = new RegExp(`(?:^|\\s)${YR}(?:\\s*(?:[-–—]|to)\\s*${YR}?)?(?=\\s|$)`);
/** "1906" -> 1906-1906; "1900-1910", "1900–1910", "1900 to 1910" -> a range; the rest of the text is searched. */
export function parseQuery(q: string, syn: string[][]): Query {
  let text = q.trim(), years: [number, number] | null = null;
  const m = RANGE_RE.exec(text);
  if (m) {
    const a = Number(m[1]), b = m[2] ? Number(m[2]) : a;
    years = [Math.max(Y0, Math.min(a, b)), Math.min(Y1, Math.max(a, b))];
    if (years[0] > years[1]) years = null;
    text = (text.slice(0, m.index) + ' ' + text.slice(m.index + m[0].length)).trim();
  }
  let f = ' ' + fold(text).replace(/[^a-z0-9& ]+/g, ' ').replace(/\s+/g, ' ').trim() + ' ';
  const terms: string[][] = [];
  // longest phrase first, so "manitou springs" is taken before "manitou"
  const alts = syn.flatMap(g => g.map(a => [a, g] as [string, string[]])).sort((x, y) => y[0].length - x[0].length);
  for (const [a, g] of alts) {
    const k = ' ' + a + ' ';
    if (f.includes(k)) { f = f.replace(k, ' '); terms.push(g); }
  }
  for (const w of f.trim().split(' ')) if (w) terms.push([w]);
  return { terms, years, text };
}
/** Whether the folded haystack holds every term (any spelling of a synonym group). A one-word term matches anywhere
 *  ("broad" finds "Broadmoor"); a synonym spelling must start a word ("1st st" does not match "21st st"). */
export function matches(hay: string, terms: string[][]): boolean {
  return terms.every(g => g.length === 1 ? hay.includes(g[0]) : g.some(a => startsWord(hay, a)));
}
function startsWord(hay: string, a: string): boolean {
  let i = hay.indexOf(a);
  while (i >= 0) { if (i === 0 || !/[a-z0-9]/.test(hay[i - 1])) return true; i = hay.indexOf(a, i + 1); }
  return false;
}
/** Original-text ranges to mark for these terms. */
export function markRanges(s: string, terms: string[][]): [number, number][] {
  if (!terms.length || !s) return [];
  const { out, at } = foldMap(s);
  const r: [number, number][] = [];
  for (const g of terms) for (const a of g) {
    if (!a) continue;
    let i = out.indexOf(a);
    while (i >= 0) {
      const wordStart = i === 0 || !/[a-z0-9]/.test(out[i - 1]);
      if (g.length === 1 || wordStart) r.push([at[i], at[i + a.length - 1] + 1]);
      i = out.indexOf(a, i + a.length);
    }
  }
  r.sort((x, y) => x[0] - y[0]);
  const m: [number, number][] = [];
  for (const x of r) { const l = m[m.length - 1]; if (l && x[0] <= l[1]) l[1] = Math.max(l[1], x[1]); else m.push([...x]); }
  return m;
}

/* ---- filters ---- */
export interface Filters { off: Set<string>; type: Set<string>; ev: Set<string>; line: Set<string>; co: Set<string> }
export const emptyFilters = (): Filters => ({ off: new Set(), type: new Set(), ev: new Set(), line: new Set(), co: new Set() });
/** f=off:steam~off:photo~type:opened~ev:page~line:Tejon trunk~co:csi */
export function readFilters(f: string | null | undefined): Filters {
  const o = emptyFilters();
  for (const tok of (f || '').split('~')) {
    const i = tok.indexOf(':'); if (i < 1) continue;
    const k = tok.slice(0, i) as keyof Filters, v = tok.slice(i + 1);
    if (v && o[k]) o[k].add(v);
  }
  return o;
}
export function writeFilters(o: Filters): string {
  return (['off', 'type', 'ev', 'line', 'co'] as (keyof Filters)[]).flatMap(k => [...o[k]].sort().map(v => `${k}:${v}`)).join('~');
}
export const filterCount = (o: Filters) => o.off.size + o.type.size + o.ev.size + o.line.size + o.co.size;
export function passes(it: TItem, o: Filters): boolean {
  if (o.off.has(it.kind)) return false;
  const modesOn = (['streetcar', 'steam'] as Mode[]).filter(m => !o.off.has(m));
  if (modesOn.length < 2) {
    if (!it.modes.length || !it.modes.some(m => modesOn.includes(m))) return false;
  }
  if (o.type.size && !o.type.has(it.tag)) return false;
  if (o.ev.size && !(it.checked && o.ev.has(it.checked))) return false;
  if (o.line.size && !it.lines.some(l => o.line.has(l))) return false;
  if (o.co.size && !it.companies.some(c => o.co.has(c))) return false;
  return true;
}

/* ---- building the items ---- */
/** A line's family name: "Broadmoor line (Lake Ave)" -> "Broadmoor line". */
export const family = (n: string) => n.replace(/\s*\(.*\)\s*$/, '').trim();
const PRECISION: Record<string, string> = { day: 'exact day', month: 'month', year: 'year', by: 'by (on or before)', range: 'range', circa: 'about', unknown: 'undated' };
const MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

function plainDate(d: AtlasDate): string {
  const f = d.from, t = d.to;
  if (!f && !t) return 'undated';
  if (d.precision === 'by') return 'by ' + fmtIso((t || f)!);
  if (d.precision === 'day' && f) return fmtIso(f);
  if (d.precision === 'month' && f) return fmtIso(f.slice(0, 7));
  const a = (f || t)!.slice(0, 4), b = (t || f)!.slice(0, 4);
  const y = a === b ? a : `${a} to ${b}`;
  return d.precision === 'circa' ? 'about ' + y : d.precision === 'range' && f && t ? `between ${fmtIso(f)} and ${fmtIso(t)}` : y;
}

export interface LineLife { name: string; a: number; b: number; fuzzyA: boolean; fuzzyB: boolean; color: string; mode: Mode; segs: string[] }
export interface Company { id: string; name: string }
export interface TimelineData { items: TItem[]; lines: LineLife[]; companies: Company[]; tags: string[]; checks: string[]; syn: string[][] }

/** "Denver & Rio Grande (Western)" -> "D&RG"; a timetable's "D&RG" or "D&RGW" is that company. */
function opMatch(name: string, short: string): boolean {
  const init = name.replace(/\s*\(.*$/, '').split(/\s+/).map(w => (w === '&' ? '&' : w[0] || '')).join('').toUpperCase();
  const s = short.trim();
  return s === init || (s.startsWith(init) && s.length === init.length + 1) || fold(name).startsWith(fold(s));
}
const STEAM_INK = '#24467a', INK = '#231f1c';
const FUZZY = new Set(['by', 'range', 'circa', 'unknown']);
const isoMonth = (t: number) => `${Math.floor(t / 12)}-${String(t % 12 + 1).padStart(2, '0')}-01`;

export function buildTimeline(view: View, A: Atlas, labels: StreetLabel[]): TimelineData {
  const syn = synonyms(labels);
  const segMode = (id: string): Mode | null => { const s = A.segments[id]; return !s ? null : s.mode === 'streetcar' ? 'streetcar' : 'steam'; };
  const segOps = (id: string) => A.segments[id]?.operators ?? [];
  // a place's companies at a year (a depot served different railroads over time)
  const yr = (x: string) => { const m = /\d{4}/.exec(x || ''); return m ? Number(m[0]) : null; };
  const placeOps = (id: string, y: number | null) => (A.places[id]?.operators ?? [])
    .filter(o => y == null || ((yr(o.from) ?? 0) <= y && y <= (yr(o.to) ?? 9999))).map(o => o.id);
  const fam = (id: string) => (A.segments[id] ? family(A.segments[id].line_name) : null);
  const uniq = <T,>(a: (T | null | undefined)[]) => [...new Set(a.filter((x): x is T => x != null))];
  const srcTitle = (id: string | null | undefined) => (id ? A.sources[id]?.title ?? '' : '');
  const items: TItem[] = [];

  // events
  for (const raw of Object.values(A.events)) {
    const e = view.events[raw.id]; if (!e) continue;
    const t = e.t0;
    const segs = e.segments.filter(x => A.segments[x]);
    const modes = uniq<Mode>(segs.map(segMode));
    if (!modes.length && (e.scope === 'streetcar' || e.scope === 'steam')) modes.push(e.scope);
    const lines = uniq<string>(segs.map(fam));
    const companies = uniq<string>([...segs.flatMap(segOps), ...(segs.length ? [] : e.places.flatMap(p => placeOps(p, t == null ? null : yearOf(t))))]).map(x => x.replace(/^op:/, ''));
    const placeNames = e.places.map(p => A.places[p]?.name ?? '');
    const segWhere = segs.map(s => A.segments[s]?.where ?? '');
    const hay = fold([e.headline, e.where, e.body, e.line, lines.join(' '), placeNames.join(' '), segWhere.join(' '), e.cite, srcTitle(raw.source)].join(' | '));
    const first = segs[0] ?? e.places.find(p => A.places[p]) ?? null;
    const at = t ?? null;
    items.push({ id: e.id, kind: 'event', t, year: t == null ? null : yearOf(t), dateText: e.dateText, precision: PRECISION[raw.date.precision] ?? raw.date.precision,
      headline: e.headline, tag: e.tag, where: e.where, body: e.body, source: e.cite, modes, lines, companies, checked: e.checked || 'none', hay, segs,
      go: '', goLabel: '', map: `#date=${at != null ? isoMonth(at) : '1907-07-01'}&view=map${first ? `&sel=${first}` : ''}` });
  }

  // dated public photos (page clippings are shown with their event): those with a camera position and (GOAL-4 D2) those
  // whose place is named in their title, each as a thumbnail with the full image on demand (data/photos.json, written by
  // scripts/build_app_data.py). Without photos.json (an older build) only the positioned photos are listed, at full size.
  const TH = view.thumbs ?? {};
  for (const m of Object.values(A.media)) {
    if (!m.publishable || !m.path || !/\.(jpe?g|png|webp)$/i.test(m.path) || m.area === 'clippings' || m.event || !(m.camera || TH[m.id])) continue;
    const th = TH[m.id];
    const t = mon(m.date); if (t == null) continue;
    const mode: Mode | null = /streetcar/.test(m.area) ? 'streetcar' : /cog|mountain|intercity|steam/.test(m.area) ? 'steam' : null;
    const title = srcTitle(m.source);
    const dt = plainDate(m.date), stated = (m.date.raw || '').trim();
    const rights = PD_LABEL[m.pd_basis ?? ''] ?? (m.pd_basis ? m.pd_basis.replace(/-/g, ' ') : rightsShort(m.source ? A.sources[m.source]?.rights ?? null : null));
    const cam = m.camera;
    items.push({ id: m.id, kind: 'photo', t, year: yearOf(t), dateText: dt, precision: PRECISION[m.date.precision] ?? m.date.precision,
      headline: m.title, tag: 'photo', where: th?.place ?? '', body: '', source: title, modes: mode ? [mode] : [], lines: [], companies: [], checked: null,
      hay: fold([m.title, m.credit ?? '', title, stated, th?.place ?? ''].join(' | ')), img: th ? th.thumb : m.path, full: th ? th.full : m.path, credit: m.credit, rights,
      stated: stated && stated !== dt && !/^\d{4}(-\d\d){0,2}$/.test(stated) ? stated : undefined,
      // a photo with a camera position opens its viewpoint on the map; one without says the map only opens at its date
      // (third visual review, B32)
      go: '', goLabel: '', map: `#date=${isoMonth(t)}&view=map${cam ? `&sel=${m.id}` : ''}`, mapLabel: cam ? 'Show the view on the map' : `Open the map at ${yearOf(t)} (no camera position known)` });
  }

  // one item per timetable: trains listed at Colorado Springs (and at Manitou), linking to a day at the depot
  const tables = new Map<string, Service[]>();
  for (const sv of A.services || []) (tables.get(sv.timetable) ?? tables.set(sv.timetable, []).get(sv.timetable)!).push(sv);
  for (const [name, g] of tables) {
    const named = new RegExp(`(${MON.join('|')}) (\\d{4})`).exec(name);
    const t = named ? Number(named[2]) * 12 + MON.indexOf(named[1]) : timetableT(g);
    const trains = g.filter(sv => /\d/.test(sv.train));
    const atM = trains.filter(sv => /manitou/i.test(sv.station)), atCS = trains.filter(sv => !/manitou/i.test(sv.station));
    const ops = uniq<string>(g.map(sv => sv.operator_name.replace(/\s*\(.*$/, '')));
    const daily = trains.every(sv => !sv.days || /^daily$/i.test(sv.days.trim()));
    const who = ops.length === 1 ? `${ops[0]} timetable` : `${name.split(',')[0]} timetable`;
    const n = `${atCS.length} train${atCS.length === 1 ? '' : 's'}${daily ? ' a day' : ''} at Colorado Springs` + (atM.length ? `, ${atM.length} at Manitou` : '');
    // the companies, read from the rows' operator names ("D&RG", "AT&SF", "Midland Terminal")
    const opIds = uniq<string>(Object.values(A.operators).filter(o => ops.some(x => opMatch(o.name, x))).map(o => o.id.replace(/^op:/, '')));
    const segs = Object.values(A.segments).filter(s => s.mode !== 'streetcar' && s.operators.some(o => opIds.includes(o.replace(/^op:/, '')))).map(s => s.id);
    items.push({ id: 'tt:' + fold(name).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''), kind: 'timetable', t, year: yearOf(t), dateText: fmtIso(isoMonth(t).slice(0, 7)), precision: 'month',
      headline: `${who}: ${n}`, tag: 'timetable', where: uniq<string>(trains.map(sv => sv.placeNote ? `${sv.station} (${sv.placeNote})` : sv.station)).join('; '),
      body: daily ? '' : 'Not every train runs every day; the timetable gives the days.', source: name, modes: ['steam'],
      lines: uniq<string>(segs.map(fam)), companies: opIds, checked: null,
      hay: fold([name, who, ops.join(' '), trains.map(sv => `${sv.station} ${sv.origin} ${sv.destination} ${sv.name}`).join(' ')].join(' | ')),
      go: `#date=${isoMonth(t)}&view=day`, goLabel: 'Play this day at the depot', map: `#date=${isoMonth(t)}&view=map${segs[0] ? `&sel=${segs[0]}` : ''}` });
  }

  // one item per route snapshot, linking to Routes at that date
  for (const sn of view.snapshots) {
    const rs = sn.routes.map(id => view.routes[id]).filter(Boolean);
    const segs = uniq<string>(rs.flatMap(r => r.segs)).filter(s => A.segments[s]);
    const src = uniq<string>(rs.map(r => r.source));
    items.push({ id: 'snap:' + sn.snapshot, kind: 'route', t: sn.t, year: yearOf(sn.t), dateText: fmtIso(sn.snapshot.slice(0, 7)), precision: 'month',
      headline: `Routes as operated, ${sn.label.replace(/\s*\(.*\)$/, '')}: ${rs.length} route${rs.length === 1 ? '' : 's'}`, tag: 'routes', where: 'Whole system',
      body: rs.map(r => r.name).join('; ') + '.', source: src.join('; '), modes: uniq<Mode>(rs.map(r => (r.mode === 'streetcar' ? 'streetcar' : 'steam'))),
      lines: uniq<string>(segs.map(fam)), companies: uniq<string>(segs.flatMap(segOps)).map(x => x.replace(/^op:/, '')), checked: null,
      hay: fold([sn.label, rs.map(r => `${r.name} ${r.source}`).join(' '), segs.map(s => `${A.segments[s].line_name} ${A.segments[s].where}`).join(' ')].join(' | ')),
      go: `#date=${sn.snapshot.slice(0, 7)}-01&view=routes`, goLabel: `Open Routes for ${sn.label.replace(/\s*\(.*\)$/, '')}`,
      map: `#date=${sn.snapshot.slice(0, 7)}-01&view=map${segs[0] ? `&sel=${segs[0]}` : ''}` });
  }
  items.sort((a, b) => (a.t ?? 1e9) - (b.t ?? 1e9) || a.kind.localeCompare(b.kind) || a.headline.localeCompare(b.headline));

  // each line's life: the earliest start and latest end of its segments, in the colour of the route it was part of
  const routeColor = new Map<string, string>();
  for (const sn of [...view.snapshots].reverse()) for (const id of sn.routes) for (const s of view.routes[id]?.segs ?? []) if (!routeColor.has(s)) routeColor.set(s, view.routes[id].color);
  const byFam = new Map<string, string[]>();
  for (const s of Object.values(A.segments)) { const f = family(s.line_name); (byFam.get(f) ?? byFam.set(f, []).get(f)!).push(s.id); }
  const lines: LineLife[] = [...byFam].map(([name, ids]) => {
    const sv = ids.map(i => view.segs[i]).filter(Boolean);
    const a = Math.min(...sv.map(s => s.a)), b = Math.max(...sv.map(s => s.b));
    const first = ids.filter(i => view.segs[i]?.a === a), last = ids.filter(i => view.segs[i]?.b === b);
    const steam = ids.some(i => A.segments[i].mode !== 'streetcar');
    const col = steam ? STEAM_INK : ids.map(i => routeColor.get(i)).find(Boolean) ?? INK;
    return { name, a, b, segs: ids, mode: steam ? 'steam' : 'streetcar', color: col,
      fuzzyA: first.every(i => FUZZY.has(A.segments[i].valid_from.precision) || !A.segments[i].valid_from.from && !A.segments[i].valid_from.to),
      fuzzyB: last.every(i => FUZZY.has(A.segments[i].valid_to.precision) || !A.segments[i].valid_to.from && !A.segments[i].valid_to.to) } as LineLife;
  }).sort((x, y) => x.a - y.a || x.name.localeCompare(y.name));

  const usedCo = new Set(items.flatMap(i => i.companies));
  const companies = Object.values(A.operators).map(o => ({ id: o.id.replace(/^op:/, ''), name: o.name })).filter(c => usedCo.has(c.id));
  const tags = [...new Set(items.filter(i => i.kind === 'event').map(i => i.tag))].sort();
  const checks = [...new Set(items.map(i => i.checked).filter((x): x is string => !!x))].sort((a, b) => Object.keys(CHECK_LABEL).indexOf(a) - Object.keys(CHECK_LABEL).indexOf(b));
  return { items, lines, companies, tags, checks, syn };
}
