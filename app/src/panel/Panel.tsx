import { Fragment } from 'react';
import type { View } from '../data/load';
import { CorrectionLink, deepLink, monthParam } from '../correction';
import { StoryLinks } from '../story/Story';
import { CiteThis } from '../cite';
import { yearOf, nearestSnapshot, timetableT, gapWords, rawWords, lifeText, readerClean, tidyCite, type EventView, type ChartView, type ChartGroup, type PlaceView, type Scope } from '../data/derive';
import type { Schematic, Service } from '../data/types';
import { RidePanel, FieldPanel, type Here } from './RideField';
import { FEATURES } from '../features';
import { EventItem, ResearchNotes } from './EventItem';
import type { DayTable } from '../data/day';
import type { DayScene } from '../data/dayscene';
import type { DayKit } from '../data/dayKit';

export type Tab = 'events' | 'data' | 'routes' | 'ride' | 'field' | 'day';
const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const monthLabel = (m: number) => `${MO[m % 12]} ${Math.floor(m / 12)}`;

/** Minutes after midnight of a timetable clock time ("10:40 AM", "9:05 PM"), for sorting. */
function clock(s: string | null): number {
  const m = /(\d{1,2}):(\d{2})\s*([AP])/i.exec(s || '');
  if (!m) return 9999;
  return ((Number(m[1]) % 12) + (m[3].toUpperCase() === 'P' ? 12 : 0)) * 60 + Number(m[2]);
}

/** Trains at a depot from the timetable nearest to month t. No interpolation between timetables. */
export function DepartureBoard({ services, t }: { services: Service[]; t: number }) {
  const tables = new Map<string, Service[]>();
  for (const sv of services) (tables.get(sv.timetable) ?? tables.set(sv.timetable, []).get(sv.timetable)!).push(sv);
  const tt = timetableT;
  const list = [...tables.values()].sort((a, b) => tt(a) - tt(b));
  const near = list.reduce((a, b) => (Math.abs(tt(b) - t) < Math.abs(tt(a) - t) ? b : a));
  const rows = near.filter(sv => sv.arr || sv.dep).sort((a, b) => clock(a.dep || a.arr) - clock(b.dep || b.arr));
  const other = near.filter(sv => !sv.arr && !sv.dep);
  const gap = gapWords(tt(near) - t);
  return (
    <div className="board" data-board={near[0].timetable}>
      <h3>Trains at this depot</h3>
      <p className="meta">From the timetable nearest to {monthLabel(t)}: <b>{near[0].timetable_url ? <a href={near[0].timetable_url} target="_blank" rel="noopener">{near[0].timetable}</a> : near[0].timetable}</b>{gap ? `, ${gap} from the slider date` : ''}. Times are as printed; nothing is filled in between timetables.</p>
      <table className="board-t">
        <thead><tr><th>Time</th><th>Train</th><th style={{ textAlign: 'left' }}>Railroad, direction</th></tr></thead>
        <tbody>{rows.map(sv => (
          <tr key={sv.id}><td className="tm">{sv.dep ? `dep ${sv.dep}` : `arr ${sv.arr}`}</td><td>{sv.train}{sv.name ? ` ${sv.name}` : ''}</td>
            <td style={{ textAlign: 'left' }}>{sv.operator_name}: {sv.direction}{sv.days ? ` · ${sv.days}` : ''}</td></tr>
        ))}</tbody>
      </table>
      {other.map(sv => <p className="meta" key={sv.id}>{sv.operator_name} {sv.train}: {sv.direction}. {sv.note}</p>)}
      {[...new Map(near.filter(sv => sv.placeNote).map(sv => [sv.operator_name, sv])).values()].map(sv => (
        <p className="meta board-inferred" key={'inf' + sv.operator_name}>{sv.operator_name} trains, printed at “{sv.station}”: {sv.placeNote}.</p>))}
      <p className="meta">Source tables: {[...new Set(near.map(sv => sv.cite))].join('; ')}.</p>
      {list.length > 1 && <p className="meta">Other timetables for this depot: {list.filter(x => x !== near).map(x => x[0].timetable).join('; ')}. Move the slider nearer their dates to see them.</p>}
    </div>
  );
}

/** Stop labels placed beside their stop (right, left, above, below), or failing that a little way off with a short
 *  leader line, whichever first clears the other labels and stops and stays inside the drawing. A label that fits
 *  nowhere is left out (its name stays on the stop's tooltip) and counted, so the view can say so. */
type Box = [number, number, number, number];
interface PlacedLabel { x: number; y: number; text: string; lines: string[]; anchor: 'start' | 'end' | 'middle'; leader: [number, number, number, number] | null }
/** A long stop name set on two lines, split at the space nearest its middle (third visual review, A15). */
function labelLines(t: string): string[] {
  if (t.length <= 18) return [t];
  const mid = t.length / 2; let best = -1;
  for (let i = 0; i < t.length; i++) if (t[i] === ' ' && (best < 0 || Math.abs(i - mid) < Math.abs(best - mid))) best = i;
  return best > 0 ? [t.slice(0, best), t.slice(best + 1)] : [t];
}
/** A terminal the schematic leaves unnamed is named for the route that ends there ("Route 2 end"), so no line end on
 *  the diagram is left without a name (third visual review, A15). */
function nameTerminals(d: Schematic): Schematic['stops'] {
  // a railroad diagram ends its lines at the edge ("to Denver"): an unnamed end there continues, it is not a terminus
  if (d.stops.some(s => s.label?.startsWith('to '))) return d.stops;
  return d.stops.map(s => {
    if (s.label || !s.terminal) return s;
    const ends = d.lines.filter(l => l.route && [l.points[0], l.points[l.points.length - 1]].some(p => Math.hypot(p[0] - s.x, p[1] - s.y) < 6));
    const r = ends.length ? d.routes.find(x => x.id === ends[0].route) : null;
    return r ? { ...s, label: `${r.name.split(':')[0]} end` } : s;
  });
}
function placeLabels(d0: Schematic, k: number, right: number, bottom: number): { labels: PlacedLabel[]; dropped: string[] } {
  const d = { ...d0, stops: nameTerminals(d0) };
  const fs = 11 * k, w = (t: string) => Math.max(...labelLines(t).map(x => x.length)) * fs * 0.6, h = fs;
  const nl = (t: string) => labelLines(t).length;
  const boxes: Box[] = d.stops.map(s => [s.x - 4 * k, s.y - 4 * k, s.x + 4 * k, s.y + 4 * k]);
  // the drawn lines are obstacles too (visual review 2, A12: a label lay across a route line): points every 2 units
  const linePts: [number, number][] = [];
  for (const l of d.lines) for (let i = 1; i < l.points.length; i++) {
    const [x0, y0] = l.points[i - 1], [x1, y1] = l.points[i], n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / (2 * k)));
    for (let j = 0; j <= n; j++) linePts.push([x0 + ((x1 - x0) * j) / n, y0 + ((y1 - y0) * j) / n]);
  }
  let avoidLines = true;
  const hit = (b: Box) => b[0] < -28 || b[2] > right || b[1] < -28 || b[3] > bottom || boxes.some(o => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1])
    || (avoidLines && linePts.some(([x, y]) => x > b[0] && x < b[2] && y > b[1] && y < b[3]));
  const out: PlacedLabel[] = [], dropped: string[] = [];
  // a box for text whose anchor point is (ax, ay): 'start' text runs right of ax, 'end' left of it, 'middle' centred
  let lines = 1;
  const at = (ax: number, ay: number, an: 'start' | 'end' | 'middle', W: number): Box => {
    const x0 = an === 'start' ? ax : an === 'end' ? ax - W : ax - W / 2;
    return [x0 - 1, ay - h, x0 + W + 1, ay + 3 + (lines - 1) * h * 1.1];
  };
  // a label belongs to its own stop: no other named stop or junction may lie nearer to it (A15: "Spruce St north loop"
  // was placed beside two other terminals)
  const near = (b: Box, x: number, y: number) => Math.hypot(Math.max(b[0] - x, 0, x - b[2]), Math.max(b[1] - y, 0, y - b[3]));
  const owns = (b: Box, s: Schematic['stops'][number]) => d.stops.every(o => o === s || !(o.terminal || o.junction) || near(b, o.x, o.y) >= near(b, s.x, s.y));
  for (const s of d.stops) {
    if (!s.label) continue;
    lines = nl(s.label);
    const W = w(s.label), g = 7 * k;
    const tries: [number, number, 'start' | 'end' | 'middle', boolean][] = [
      [s.x + g, s.y - g / 2, 'start', false], [s.x - g, s.y - g / 2, 'end', false],
      [s.x, s.y - g - 2, 'middle', false], [s.x, s.y + g + h, 'middle', false],
    ];
    for (const r of [24 * k, 40 * k, 58 * k, 76 * k]) for (const [dx, dy] of [[1, -1], [-1, -1], [1, 1], [-1, 1], [0, -1], [0, 1], [1, 0], [-1, 0]]) {
      const an = dx > 0 ? 'start' : dx < 0 ? 'end' : 'middle';
      tries.push([s.x + dx * r * 0.75, s.y + dy * r * 0.6 + (dy >= 0 ? h * 0.8 : 0), an, true]);
    }
    const all = tries.map(x => ({ x, b: at(x[0], x[1], x[2], W) })), cands = all.filter(c => owns(c.b, s));
    avoidLines = true;
    let t = cands.find(c => !hit(c.b));
    if (!t) { avoidLines = false; t = cands.find(c => !hit(c.b)); avoidLines = true; }   // clear of lines if it can be
    if (!t) t = all.find(c => !hit(c.b));            // else anywhere it fits, with its leader line, rather than not at all
    if (!t) { dropped.push(s.label); continue; }
    const [ax, ay, an, lead] = t.x;
    // the leader runs from the stop's edge to the nearest point of the label's box
    const lx = Math.max(t.b[0], Math.min(s.x, t.b[2])), ly = Math.max(t.b[1], Math.min(s.y, t.b[3]));
    out.push({ x: ax, y: ay, text: s.label, lines: labelLines(s.label), anchor: an, leader: lead ? [s.x, s.y, lx, ly] : null });
    boxes.push(t.b);
  }
  return { labels: out, dropped };
}

export function SchematicView({ d, onLink }: { d: Schematic; onLink: (id: string) => void }) {
  const pad = 30;
  const vw = d.width + 2 * pad + 160;
  const k = Math.max(1, vw / 380);            // drawing units per screen pixel at the panel's width
  const placed = placeLabels(d, k, vw - pad, d.height + pad);
  return (
    <div className="schem" data-dropped={placed.dropped.length}>
      <svg viewBox={`${-pad} ${-pad} ${vw} ${d.height + 2 * pad}`} role="img" aria-label={`Schematic of the routes as operated, ${d.label}`}>
        {d.lines.map((l, i) => (
          <polyline key={i} points={l.points.map(p => p.join(',')).join(' ')} fill="none" stroke={l.color} strokeWidth={2.4 * k}
            strokeLinejoin="round" strokeLinecap="round" data-route={l.route ?? 'shared'} style={{ cursor: 'pointer' }}
            onClick={() => onLink(l.segments[0])}><title>{(l.route ? d.routes.find(r => r.id === l.route)?.name : 'Central loop, used by every route') + ' — click for the evidence'}</title></polyline>
        ))}
        {d.stops.map((st, i) => (
          <circle key={i} cx={st.x} cy={st.y} r={(st.terminal || st.junction ? 4 : 2.5) * k} fill="#fff" stroke="#22201c" strokeWidth={1.3 * k}>
            {st.label && <title>{st.label}</title>}
          </circle>
        ))}
        {placed.labels.map((l, i) => (
          <g key={i}>
            {l.leader && <line x1={l.leader[0]} y1={l.leader[1]} x2={l.leader[2]} y2={l.leader[3]} stroke="#5b3a30" strokeWidth={0.8 * k} />}
            <text x={l.x} y={l.y} fontSize={11 * k} textAnchor={l.anchor} fill="#22201c" stroke="#f7dccd" strokeWidth={3 * k} paintOrder="stroke" data-label={l.text}>
              {l.lines.map((t, j) => <tspan key={j} x={l.x} dy={j ? 11 * k * 1.1 : 0}>{t}</tspan>)}</text>
          </g>
        ))}
      </svg>
      {placed.dropped.length > 0 && <p className="meta">Not enough room to label {placed.dropped.join(', ')}; hover the stop for its name.</p>}
    </div>
  );
}
export { EventText } from './EventItem';

function EventCard({ e, view, sel, onLink }: { e: EventView; view: View; sel: string | null; onLink: (id: string) => void }) {
  return <EventItem e={e} view={view} sel={sel} onLink={onLink} />;
}

/** Short axis label: 9,397,978 -> 9.4M, 523,279 -> 523k. */
function fmtAxis(v: number): string {
  const a = Math.abs(v);
  if (a >= 1e6) return (v / 1e6).toFixed(a >= 1e7 ? 0 : 1).replace(/\.0$/, '') + 'M';
  if (a >= 1e4) return Math.round(v / 1e3) + 'k';
  if (a >= 1e3) return (v / 1e3).toFixed(1).replace(/\.0$/, '') + 'k';
  return String(Math.round(v * 100) / 100);
}

/** How far (in years) a chart value may be from the slider year and still be called the nearest. */
export const NEAR_Y = 5;
/** A place's dates; an end with no dated source is a best guess, marked "about ... (estimated)" with its basis (visual review 2, A5). */
function PlaceDates({ p }: { p: PlaceView }) {
  // dates in words; "about" is not put before a "between ... and ..." range (third visual review, B16)
  const end = (raw: string, k: 'from' | 'to') => { const w = rawWords(raw); return p.estimated.includes(k)
    ? <span className="est" data-est={k}>{/^between /.test(w) ? w : 'about ' + w} <span className="est-tag">estimated</span></span> : <>{w || (k === 'from' ? 'date unknown' : 'no end date recorded')}</>; };
  const which = p.estimated.length > 1 ? 'dates' : p.estimated[0] === 'from' ? 'opening' : 'closing';
  return (
    <>
      <p className="meta" id="place-dates">In use: {end(p.fromRaw, 'from')} to {end(p.toRaw, 'to')}</p>
      {p.estimated.length > 0 && <p className="note" id="place-est"><b>Estimated {p.estimated.length > 1 ? 'dates' : p.estimated[0] === 'from' ? 'start date' : 'end date'}.</b> No source gives the exact {which === 'dates' ? 'opening and closing dates' : which + ' date'}; the estimate rests on: {readerClean(p.dateBasis)}.</p>}
    </>
  );
}

/** A marker of the given shape centred on (x, y); grouped charts give each series its own shape as well as colour. */
function Mark({ shape, x, y, r, fill }: { shape: ChartGroup['shape']; x: number; y: number; r: number; fill: string }) {
  if (shape === 'square') return <rect x={x - r * 0.9} y={y - r * 0.9} width={r * 1.8} height={r * 1.8} fill={fill} stroke="#f7dccd" strokeWidth={1} />;
  if (shape === 'triangle') return <path d={`M${x} ${y - r * 1.15}L${x + r * 1.1} ${y + r * 0.85}L${x - r * 1.1} ${y + r * 0.85}Z`} fill={fill} stroke="#f7dccd" strokeWidth={1} />;
  if (shape === 'diamond') return <path d={`M${x} ${y - r * 1.25}L${x + r * 1.1} ${y}L${x} ${y + r * 1.25}L${x - r * 1.1} ${y}Z`} fill={fill} stroke="#f7dccd" strokeWidth={1} />;
  return <circle cx={x} cy={y} r={r} fill={fill} stroke="#f7dccd" strokeWidth={1} />;
}

export function Chart({ c, y }: { c: ChartView; y: number }) {
  const xs = c.points.map(p => p[0]), vs = c.points.map(p => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), v0 = Math.min(0, ...vs), v1 = Math.max(...vs);
  const W = 360, H = 70, L = 40;                       // L: room for the y-axis labels
  // a unit is named only where the title gives one in brackets ("(USD)", "(cents)"); other brackets are sources or notes
  const unit = /\((USD|cents)\b/.exec(c.title)?.[1] ?? '';
  const px = (x: number) => L + ((x - x0) / (x1 - x0 || 1)) * (W - L - 8);
  const py = (v: number) => H - 6 - ((v - v0) / (v1 - v0 || 1)) * (H - 14);
  const grouped = c.groups.length > 0;
  const path = c.points.map((p, i) => (i ? 'L' : 'M') + px(p[0]).toFixed(1) + ' ' + py(p[1]).toFixed(1)).join(' ');
  // series that share a year are set side by side (5 px apart) so equal values do not hide each other
  const dx = (k: string) => (c.groups.findIndex(g => g.key === k) - (c.groups.length - 1) / 2) * 5;
  // grouped charts (B4, B19): a series is joined only between consecutive years that both have a source
  const gpaths = c.groups.map(g => {
    const ps = c.points.filter(p => p[4] === g.key);
    const d = ps.map((p, i) => (i && p[0] - ps[i - 1][0] === 1 ? 'L' : 'M') + (px(p[0]) + dx(g.key)).toFixed(1) + ' ' + py(p[1]).toFixed(1)).join(' ');
    return { g, d: /L/.test(d) ? d : '' };
  });
  const near = c.points.reduce((a, b) => (Math.abs(b[0] - y) < Math.abs(a[0] - y) ? b : a));
  // one rule for every chart (visual review 2, B18): a value is "nearest" only within NEAR_Y years of the slider year
  const close = Math.abs(near[0] - y) <= NEAR_Y;
  // per series in a grouped chart: its own nearest point, under the same NEAR_Y rule
  const gnear = c.groups.map(g => {
    const ps = c.points.filter(p => p[4] === g.key && Math.abs(p[0] - y) <= NEAR_Y);
    return { g, p: ps.length ? ps.reduce((a, b) => (Math.abs(b[0] - y) < Math.abs(a[0] - y) ? b : a)) : null };
  });
  const inRange = y >= x0 && y <= x1;
  const gOf = (k: string) => c.groups.find(g => g.key === k);
  // min, max and zero; zero is left out where it would sit on top of the min label
  // the zero line of a chart that goes below zero is always labelled; a minimum close under it is set a line lower
  // (third visual review, B26: the dashed zero line read as the minimum)
  const ticks = [...new Set([v0, ...(v0 < 0 ? [0] : []), v1])];
  const tickY = (v: number) => (v === v0 && v0 < 0 && py(v0) - py(0) < 11 ? py(0) + 11 : py(v)) + 3.5;
  const nearText = grouped
    ? (gnear.some(x => x.p)
      ? <>Nearest to {y}: {gnear.filter(x => x.p).map((x, i) => <span key={x.g.key} data-group={x.g.key}>{i ? '; ' : ''}{x.g.label} <b>{(x.p as number[])[1].toLocaleString()}</b> ({(x.p as number[])[0]})</span>)}
        {gnear.some(x => !x.p) && <>; no value within {NEAR_Y} years for {gnear.filter(x => !x.p).map(x => x.g.label).join(', ')}</>}</>
      : `No value within ${NEAR_Y} years of ${y}`)
    : (close ? <>Nearest to {y}: <b>{near[1].toLocaleString()}</b>{unit ? ' ' + unit : ''} ({near[0]}{c.mixed && near[3] ? `, ${near[3]}` : ''})</> : `No value within ${NEAR_Y} years of ${y}`);
  const ariaNear = grouped ? (gnear.filter(x => x.p).map(x => `${x.g.label} ${(x.p as number[])[1]} in ${(x.p as number[])[0]}`).join('; ') || `none within ${NEAR_Y} years`)
    : `${near[1].toLocaleString()} in ${near[0]}`;
  return (
    <div className="chart" data-chart={c.id}>
      <div className="t">{c.title}</div>
      <svg viewBox={`0 0 ${W} ${H + 12}`} role="img" aria-label={`${c.title}, ${x0} to ${x1}, from ${fmtAxis(v0)} to ${fmtAxis(v1)}${unit ? ' ' + unit : ''}; nearest value to ${y}: ${ariaNear}`}>
        <line x1={L - 3} x2={L - 3} y1={py(v1)} y2={py(v0)} stroke="#b98471" />
        {ticks.map(v => <g key={v} className="ytick">
          <line x1={L - 6} x2={L - 3} y1={py(v)} y2={py(v)} stroke="#b98471" />
          <text x={L - 8} y={tickY(v)} fontSize={10} fill="#5b3a30" textAnchor="end">{fmtAxis(v)}</text>
        </g>)}
        {v0 < 0 && <line x1={L} x2={W - 8} y1={py(0)} y2={py(0)} stroke="#c98d76" strokeDasharray="3 3" />}
        {inRange && <line x1={px(y)} x2={px(y)} y1={2} y2={H} stroke="#9e1c24" strokeWidth={1.5} />}
        {!c.mixed && !grouped && <path d={path} fill="none" stroke="#231f1c" strokeWidth={2} />}
        {gpaths.map(({ g, d }) => d && <path key={g.key} className="gline" data-group={g.key} d={d} fill="none" stroke={g.color} strokeWidth={2} />)}
        {grouped
          ? c.points.map((p, i) => { const g = gOf(p[4]) as ChartGroup; return <g key={i} className="gpt" data-group={g.key}><title>{`${p[0]}: ${p[1].toLocaleString()} (${g.label})`}</title><Mark shape={g.shape} x={px(p[0]) + dx(g.key)} y={py(p[1])} r={3.6} fill={g.color} /></g>; })
          : c.points.map(p => <circle key={p[0]} cx={px(p[0])} cy={py(p[1])} r={c.mixed ? 3.4 : 2.4} fill="#231f1c" />)}
        <text x={L} y={H + 11} fontSize={10} fill="#5b3a30">{x0}</text>
        <text x={W - 8} y={H + 11} fontSize={10} fill="#5b3a30" textAnchor="end">{x1}</text>
      </svg>
      {grouped && <div className="chart-key meta">{c.groups.map(g => <span key={g.key} className="ck" data-group={g.key}>
        <svg width={12} height={12} viewBox="0 0 12 12" aria-hidden="true"><Mark shape={g.shape} x={6} y={6} r={4} fill={g.color} /></svg> {g.label}</span>)}</div>}
      <div className="meta chart-near">{nearText}{unit && <> · axis in {unit}</>}</div>
      {c.mixed && <div className="meta chart-mixed">The values come from different places or services, so they are shown as points, not joined by a line; the table names each.</div>}
      {c.note && <div className="meta chart-note">{c.note}</div>}
      <details>
        <summary>Data table and sources</summary>
        <table>
          <caption className="sr-only">{c.title}: values by year, with sources</caption>
          <thead><tr><th scope="col">Year</th><th scope="col">Value</th>{(c.mixed || grouped) && <th scope="col" style={{ textAlign: 'left' }}>{c.groupHead || 'Place or service'}</th>}<th scope="col" style={{ textAlign: 'left' }}>Source</th></tr></thead>
          <tbody>{c.points.map((p, i) => <tr key={i} data-group={p[4] || undefined}><th scope="row">{p[0]}</th><td>{p[1].toLocaleString()}</td>
            {(c.mixed || grouped) && <td style={{ textAlign: 'left' }}>{grouped && gOf(p[4]) && <svg width={10} height={10} viewBox="0 0 12 12" aria-hidden="true" style={{ marginRight: 4 }}><Mark shape={(gOf(p[4]) as ChartGroup).shape} x={6} y={6} r={4} fill={(gOf(p[4]) as ChartGroup).color} /></svg>}{p[3]}{p[5] ? ` (${p[5]})` : ''}</td>}
            <td style={{ textAlign: 'left' }}>{p[2]}</td></tr>)}</tbody>
        </table>
      </details>
    </div>
  );
}

interface Props {
  view: View; t: number; sel: string | null; tab: Tab; scope: 'all' | Scope;
  onTab: (t: Tab) => void; onScope: (s: 'all' | Scope) => void; onLink: (id: string) => void; onBack: () => void;
  onModel: (id: string) => void;
  /** where the selection's back button returns, when not to the open tab (a guided story: "the story") */
  backTo?: string;
  routeMode?: 'map' | 'schematic'; onRouteMode?: (m: 'map' | 'schematic') => void;
  ride?: { route: string | null; step: number; onRoute: (id: string) => void; onStep: (i: number) => void };
  field?: { here: Here | null; picking: boolean; onPicking: (on: boolean) => void; onHere: (h: Here) => void };
  day?: { d: DayTable | null; clock: number; playing: boolean; said: string; onClock: (m: number) => void; onPlay: () => void;
    kit: DayKit | null; scene: DayScene | null; speed: number; onSpeed: (s: number) => void; follow: string | null; onFollow: (id: string | null) => void };
}

const TABS: [Tab, string][] = [['events', 'Events'], ['data', 'Data'], ['routes', 'Routes'], ['ride', 'Ride'], ['field', 'Here'], ['day', 'Day']];

export function Panel({ view, t, sel, tab, scope, onTab, onScope, onLink, onBack, onModel, backTo, routeMode = 'map', onRouteMode, ride, field, day }: Props) {
  const y = yearOf(t);
  // tabs (WAI-ARIA pattern): one tab stop; arrow keys, Home and End move between tabs and select them
  const shown = TABS.filter(([k]) => k !== 'routes' || view.snapshots.length > 0).filter(([k]) => k !== 'ride' || (view.snapshots.length > 0 && ride)).filter(([k]) => k !== 'day' || day);
  const tabKey = (e: React.KeyboardEvent) => {
    const i = shown.findIndex(([k]) => k === tab);
    const j = e.key === 'ArrowRight' ? i + 1 : e.key === 'ArrowLeft' ? i - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? shown.length - 1 : null;
    if (j == null) return;
    e.preventDefault();
    const k = shown[(j + shown.length) % shown.length][0];
    onTab(k);
    requestAnimationFrame(() => document.getElementById('tab-' + k)?.focus());
  };
  const tabs = (
    <div className="tabs">
      <div role="tablist" aria-label="Panel views" onKeyDown={tabKey} className="tablist">
        {shown.map(([k, label]) => (
          <button key={k} className="b" role="tab" id={'tab-' + k} aria-selected={tab === k} aria-controls="tabpanel" tabIndex={tab === k ? 0 : -1}
            onClick={() => onTab(k)}>{label}</button>
        ))}
      </div>
      {FEATURES.models && view.models.length > 0 && <button className="b" onClick={() => onModel(view.models[0].id)}>3D models</button>}
    </div>
  );
  // a selection (line, place, route) shows below the tabs as its own state (owner feedback 2026-12-13 21:11): a back
  // button named for the tab that was open, and a close button; both clear the selection and return focus to the tab
  const tabLabel = shown.find(([k]) => k === tab)?.[1] ?? 'Events';
  const back = () => { onBack(); requestAnimationFrame(() => document.getElementById('tab-' + (shown.some(([k]) => k === tab) ? tab : 'events'))?.focus()); };
  const selBar = (
    <div className="sel-bar">
      <button className="b" id="back" onClick={back}>← Back to {backTo ?? tabLabel}</button>
      <button className="b sel-x" aria-label="Close selection" onClick={back}>×</button>
    </div>
  );
  if (sel && view.routes[sel]) {
    const r = view.routes[sel];
    return (
      <aside id="side" aria-label="Details">
        {tabs}{selBar}<div id="tabpanel" className="sel-state" role="region" aria-labelledby="sel-h">
        <h2 id="sel-h"><span className="swatch" style={{ background: r.color }} /> {r.name}</h2>
        <p className="meta">Route as operated · {r.label}</p>
        {r.summary && <p className="sum" id="sel-sum">{r.summary}</p>}
        <p className="meta">Headway: {r.headway || 'not given'}</p>
        <p className="meta">Source: {r.url ? <a href={r.url} target="_blank" rel="noopener">{r.source}</a> : r.source}{r.page ? `, ${tidyCite(r.page)}` : ''}</p>
        <p className="meta sel-corr"><CorrectionLink item={{ id: r.id, name: r.name, link: deepLink([['date', monthParam(r.snap)], ['view', 'routes'], ['sel', r.id]]),
          date: r.label, source: [r.source, r.page ? tidyCite(r.page) : '', r.url].filter(Boolean).join(', ') }} /></p>
        {r.notes && <ResearchNotes label="How this was drawn" id="how-drawn"><p className="meta">{r.notes}</p></ResearchNotes>}
        <h3>Track it used ({r.segs.length} segment{r.segs.length === 1 ? '' : 's'})</h3>
        <div className="trk-list">{r.segs.map((x, i) => <Fragment key={x}><span><button className="lnk" onClick={() => onLink(x)}>{view.segs[x]?.name ?? x}</button>{i < r.segs.length - 1 ? '\u00a0·' : ''}</span>{' '}</Fragment>)}</div>
        {r.services.length > 0 && (<>
          <h3>Trains ({r.services.length})</h3>
          <table className="board-t"><tbody>{r.services.map(sv => <tr key={sv.id}><td>{sv.train}</td><td style={{ textAlign: 'left' }}>{sv.direction}</td><td className="tm">{sv.dep ? `dep ${sv.dep}` : sv.arr ? `arr ${sv.arr}` : ''}</td></tr>)}</tbody></table>
        </>)}
      </div></aside>
    );
  }
  if (sel && (view.segs[sel] || view.places[sel])) {
    const s = view.segs[sel], p = view.places[sel];
    const ids = view.eventsBy[sel] ?? [];
    const modelId = view.models.find(m => m.subjects.includes(sel))?.id;
    return (
      <aside id="side" aria-label="Details">
        {tabs}{selBar}<div id="tabpanel" className="sel-state" role="region" aria-labelledby="sel-h">
        {s ? (
          <>
            <h2 id="sel-h">{s.name}</h2>
            {s.where && <p className="meta" id="sel-where">{s.where}</p>}
            <p className="meta">{s.mode === 'streetcar' ? 'Streetcar' : s.mode[0].toUpperCase() + s.mode.slice(1)} segment · {lifeText(s.fromRaw, s.toRaw)} · <span className={`tag ${s.confidence}`}>{s.confidence}</span></p>
            {s.operators.length > 0 && <p className="meta">Operator: {s.operators.join('; ')}</p>}
            {s.summary && <p className="sum" id="sel-sum">{s.summary}</p>}
            {s.basisShort && <p className="meta" id="sel-basis">Mainly from: {s.basisShort}</p>}
            <p className="meta sel-corr"><CorrectionLink item={{ id: s.id, name: s.name, link: deepLink([['date', monthParam(t)], ['view', 'map'], ['sel', s.id]]),
              date: lifeText(s.fromRaw, s.toRaw), source: s.basisShort || s.sources }} />{' · '}<CiteThis item={{ id: s.id, kind: 'segment',
              name: s.where ? `${s.name} (${s.where})` : s.name, link: deepLink([['date', monthParam(t)], ['view', 'map'], ['sel', s.id]]), date: lifeText(s.fromRaw, s.toRaw) }} /></p>
            <ResearchNotes label="How this was drawn" id="how-drawn">
              <p className="meta">Basis: {s.sources}</p>
              {s.notes && <p className="meta">{s.notes}</p>}
              <p className="meta">Geometry: {s.geometrySource}</p>
              {s.basis && <p className="meta">Check status: {s.basis}</p>}
            </ResearchNotes>
          </>
        ) : (
          <>
            <h2 id="sel-h">{p.name}</h2>
            <p className="meta">{p.type} · {readerClean(p.location)}</p>
            {p.summary && <p className="sum" id="sel-sum">{p.summary}</p>}
            <PlaceDates p={p} />
            {p.loopUnknown && <p className="note" id="loop-unknown">Turning loop here; shape not known. A source records a loop, but not its track, so no loop track is drawn (the ring on the map marks the place).</p>}
            {p.lat == null || p.lon == null
              ? <p className="note" id="no-position"><b>Position not known.</b> No source places this {p.type.toLowerCase() || 'place'} on the ground, so it is not on the map and the map has not moved. {p.location ? `The sources say: ${readerClean(p.location)}.` : ''}</p>
              : <p className="meta">Position: {readerClean(p.positionConfidence) || 'not located'}</p>}
            {p.basisShort && <p className="meta" id="sel-basis">Mainly from: {p.basisShort}</p>}
            <p className="meta sel-corr"><CorrectionLink item={{ id: p.id, name: p.name, link: deepLink([['date', monthParam(t)], ['view', 'map'], ['sel', p.id]]),
              date: lifeText(p.fromRaw, p.toRaw), source: p.basisShort || p.source }} />{' · '}<CiteThis item={{ id: p.id, kind: 'place', name: p.name,
              link: deepLink([['date', monthParam(t)], ['view', 'map'], ['sel', p.id]]), date: lifeText(p.fromRaw, p.toRaw) }} /></p>
            <ResearchNotes label="How this was drawn" id="how-drawn">
              {p.footprint && <p className="meta">Footprint: "{p.footprint.label}", traced on {p.footprint.source}. {p.footprint.note}</p>}
              <p className="meta">Basis: {p.source}</p>
              {p.estimated.length > 0 && <p className="meta">Date estimate: {p.dateBasis}</p>}
            </ResearchNotes>
            {p.operators.length > 0 && (
              <>
                <h3>Railroads using it</h3>
                {p.operators.map((o, i) => <p className="meta" key={i}><b>{o.name}</b> {o.to ? `${rawWords(o.from) || 'date unknown'} to ${rawWords(o.to)}` : `from ${rawWords(o.from) || 'an unknown date'}; no end date recorded`} · {readerClean(o.source)}</p>)}
              </>
            )}
          </>
        )}
        {p && (view.servicesByPlace[p.id]?.length
          ? <DepartureBoard services={view.servicesByPlace[p.id]} t={t} />
          : p.type.toLowerCase().includes('depot') && <p className="meta">No timetable in the collection for this depot.</p>)}
        {FEATURES.models && modelId && <p><button className="b" onClick={() => onModel(modelId)}>View 3D reconstruction</button></p>}
        <h3>Linked events ({ids.length})</h3>
        {ids.length ? ids.map(id => <EventCard key={id} e={view.events[id]} view={view} sel={sel} onLink={onLink} />) : <p className="meta">No events linked yet.</p>}
      </div></aside>
    );
  }
  if (tab === 'ride' && ride) return <RidePanel view={view} route={ride.route} step={ride.step} onRoute={ride.onRoute} onStep={ride.onStep} onLink={onLink} tabs={tabs} />;
  if (tab === 'field' && field) return <FieldPanel view={view} t={t} here={field.here} picking={field.picking} onPicking={field.onPicking} onHere={field.onHere} onLink={onLink} tabs={tabs} />;
  if (tab === 'day' && day) {
    if (!day.kit) return <aside id="side" aria-label="Details"><h2>{yearOf(t)}</h2>{tabs}<div role="tabpanel" id="tabpanel" aria-labelledby="tab-day"><p className="meta" id="day-loading">Loading the day view…</p></div></aside>;
    const { kit, ...rest } = day;
    return <kit.DayPanel view={view} t={t} {...rest} onLink={onLink} tabs={tabs} />;
  }
  if (tab === 'routes') {
    const sn = nearestSnapshot(view, t);
    if (!sn) return (
      <aside id="side" aria-label="Details"><h2>{y}</h2>{tabs}<div role="tabpanel" id="tabpanel" aria-labelledby="tab-routes">
        <p className="meta" id="snap-label">No dated source for the routes as operated lies within ten years of {y}, so no routes are drawn. Routes are known only on the dates of their sources:</p>
        <ul>{view.snapshots.map(x => <li key={x.snapshot}><button className="lnk" onClick={() => onLink(x.routes[0])}>{x.label}</button> ({x.routes.length} routes)</li>)}</ul>
      </div></aside>
    );
    const d = view.schematics.find(x => x.snapshot === sn.snapshot);
    return (
      <aside id="side" aria-label="Details">
        <h2>{y}</h2>{tabs}<div role="tabpanel" id="tabpanel" aria-labelledby="tab-routes">
        <p className="meta" id="snap-label">Showing routes as operated in <b>{sn.label}</b>, the dated source nearest to {y}. Routes are known only on the dates of their sources: {view.snapshots.map(x => x.snapshot.slice(0, 4)).join(', ')}.</p>
        <div className="tabs">
          <button className="b" aria-pressed={routeMode === 'map'} onClick={() => onRouteMode?.('map')}>On the map</button>
          <button className="b" aria-pressed={routeMode === 'schematic'} onClick={() => onRouteMode?.('schematic')} disabled={!d}>Schematic</button>
        </div>
        {routeMode === 'schematic' && d && <SchematicView d={d} onLink={onLink} />}
        <h3>Routes ({sn.routes.length})</h3>
        {sn.routes.map(id => { const r = view.routes[id]; return (
          <div className="ev" key={id} data-route={id}>
            <button className="lnk" onClick={() => onLink(id)}><span className="swatch" style={{ background: r.color }} /> <b>{r.name}</b></button>
            <div className="meta">Headway: {r.headway || 'not given'} · {r.segs.length} segment{r.segs.length === 1 ? '' : 's'}{r.services.length ? ` · ${r.services.length} trains listed` : ''}</div>
            <div className="meta">Source: {r.url ? <a href={r.url} target="_blank" rel="noopener">{r.source}</a> : r.source}{r.page ? `, ${tidyCite(r.page)}` : ''}</div>
            {(r.summary || r.notes) && <div className="meta">{r.summary || readerClean(r.notes)}</div>}
          </div>
        ); })}
      </div></aside>
    );
  }
  if (tab === 'data') {
    return (
      <aside id="side" aria-label="Details">
        <h2>{y}</h2>{tabs}<div role="tabpanel" id="tabpanel" aria-labelledby="tab-data">
        <p className="meta">On each chart whose years reach {y}, a red line marks it. Each chart has a table with its sources.</p>
        {view.charts.map(c => <Chart key={c.id} c={c} y={y} />)}
        <h3>Rolling stock (roster)</h3>
        <p className="meta">Car groups from the Cafky &amp; Haney equipment roster (p.75; facts only).{FEATURES.models && ' A 3D reconstruction is offered only where the sources give its dimensions and views.'}</p>
        <div className="roster-wrap"><table className="roster">
          <caption className="sr-only">Rolling stock: car groups from the Cafky and Haney roster</caption>
          <thead><tr><th scope="col">Nos.</th><th scope="col" style={{ textAlign: 'left' }}>Type</th><th scope="col">Built</th><th scope="col" style={{ textAlign: 'left' }}>Builder</th><th scope="col">Length</th>{FEATURES.models && <th scope="col"><span className="sr-only">3D model</span></th>}</tr></thead>
          <tbody>{view.vehicles.map(v => {
            const m = view.models.find(x => x.subjects.includes(v.id));
            return <tr key={v.id} data-vehicle={v.id}><td>{v.numbers || '—'} ({v.count})</td><td style={{ textAlign: 'left' }}>{v.type}</td><td>{v.built}</td><td style={{ textAlign: 'left' }}>{v.builder}</td><td>{v.length}</td>
              {FEATURES.models && <td>{m && <button className="lnk" aria-label={`3D model of ${v.type}`} onClick={() => onModel(m.id)}>3D</button>}</td>}</tr>;
          })}</tbody>
        </table></div>
      </div></aside>
    );
  }
  const ids = Object.values(view.events)
    .filter(e => e.t0 != null && yearOf(e.t0) <= y && y <= yearOf(e.t1 ?? e.t0) && (scope === 'all' || e.scope === scope))
    .sort((a, b) => (a.t0 as number) - (b.t0 as number));
  return (
    <aside id="side" aria-label="Details">
      <h2>{y}</h2>{tabs}<div role="tabpanel" id="tabpanel" aria-labelledby="tab-events">
      <StoryLinks />
      <p className="meta">Click a line or a place to see the evidence behind it. Black lines are streetcars, blue are steam railways, green with rack teeth the cog railway and inclines; dashed lines are low confidence. The selected line is printed in red. Track follows modern street centrelines or old grades and is approximate. Places without a dated source for their opening or closing are shown from an estimated date; their panel says “about … estimated” and gives the basis.</p>
      <label className="meta">Show <select id="scope" value={scope} onChange={e => onScope(e.target.value as 'all' | Scope)}>
        <option value="all">all events</option><option value="streetcar">streetcar</option>
        <option value="steam">steam and other railways</option><option value="system">system-wide (fares, finance, people)</option>
      </select></label>
      <h3>Events dated {y} ({ids.length})</h3>
      <p className="ev-tl"><a href={`#date=${y}-07-01&view=timeline&id=year:${y}`}>Open the full timeline at {y}</a></p>
      {ids.length ? ids.map(e => <EventCard key={e.id} e={e} view={view} sel={sel} onLink={onLink} />) : <p className="meta">None recorded for this filter.</p>}
    </div></aside>
  );
}
