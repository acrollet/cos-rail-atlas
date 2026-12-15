import { Fragment, useCallback, useDeferredValue, useEffect, useLayoutEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import type { View } from '../data/load';
import { rawAtlas } from '../data/load';
import { EventItem } from '../panel/EventItem';
import type { TlLink } from '../hash';
import {
  buildTimeline, CHECK_LABEL, emptyFilters, filterCount, KIND_LABEL, markRanges, matches, MODE_LABEL, parseQuery, passes,
  readFilters, writeFilters, Y0, Y1, type Filters, type Kind, type Mode, type TItem, type TimelineData,
} from '../data/timeline';
import { Overview } from './Overview';
import { TimelineMap } from './TimelineMap';
import { MultiMenu } from './MultiMenu';
import './timeline.css';
import { AboutButton, linkAsksAbout, openAbout } from '../about/About';
import { OpenData } from '../opendata';
import { CorrectionLink, deepLink, monthParam } from '../correction';
import { allStories, stepMonth, storyHref, StoriesButton, TimelineStoryCard } from '../story/Story';

/* The full timeline (owner's pick "A · Reading list with overview strip", design canvas Main and Phone artboards):
 * search, filter chips, an overview strip (items per year with a year-range brush, each line's life), and the list by
 * year. Its state lives in the link (#view=timeline&q=&from=&to=&f=&id=), written through the debounced hash helper. */

const NARROW = '(max-width: 860px)';
const WIDE = '(min-width: 1200px)';
const useWide = () => {
  const [w, setW] = useState(() => typeof matchMedia === 'function' && matchMedia(WIDE).matches);
  useEffect(() => {
    if (typeof matchMedia !== 'function') return;
    const q = matchMedia(WIDE), on = () => setW(q.matches);
    q.addEventListener('change', on); return () => q.removeEventListener('change', on);
  }, []);
  return w;
};
const reducedMotion = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
const useNarrow = () => {
  const [n, setN] = useState(() => typeof matchMedia === 'function' && matchMedia(NARROW).matches);
  useEffect(() => {
    if (typeof matchMedia !== 'function') return;
    const q = matchMedia(NARROW), on = () => setN(q.matches);
    q.addEventListener('change', on); return () => q.removeEventListener('change', on);
  }, []);
  return n;
};
/** Years with this many items or fewer, four or more in a row, fold into one row when nothing narrows the list. */
const THIN = 3, THIN_SPAN = 4;
/** docs/PLAN.md, "Data work" 5 and Risks: 1916–1932 is thin because the local sources for it are not yet read. */
const GAP: [number, number] = [1916, 1932];
const KINDS: Kind[] = ['event', 'photo', 'timetable', 'route'];
const MODES: Mode[] = ['streetcar', 'steam'];
const domId = (id: string) => 'tl-' + id.replace(/[^A-Za-z0-9_-]+/g, '-');

type Row = { y: number | null; items: TItem[] } | { stretch: [number, number]; years: { y: number; items: TItem[] }[]; n: number };

export function Timeline({ view, state, onState, onMap, keepFocus = false, mapPane = true }: {
  view: View; state: TlLink; onState: (s: Partial<TlLink>, continuous?: boolean) => void; onMap: () => void;
  /** a guided story keeps the focus on its card (the page heading does not take it) */
  keepFocus?: boolean;
  /** GOAL-5 D1: the map pane beside the list (desktop only; off while a story card floats over the timeline) */
  mapPane?: boolean;
}) {
  const data = useMemo<TimelineData | null>(() => (rawAtlas ? buildTimeline(view, rawAtlas, view.labels) : null), [view]);
  const narrow = useNarrow();
  const qDeferred = useDeferredValue(state.q);
  const syn = data?.syn ?? [];
  const query = useMemo(() => parseQuery(qDeferred, syn), [qDeferred, syn]);
  const filters = useMemo(() => readFilters(state.f), [state.f]);
  const from = query.years?.[0] ?? state.from ?? Y0, to = query.years?.[1] ?? state.to ?? Y1;
  const full = from === Y0 && to === Y1;
  const setFilters = useCallback((f: Filters) => onState({ f: writeFilters(f), id: null }), [onState]);

  // matching items before the year range (the histogram) and after it (the list)
  const hit = useMemo(() => (data ? data.items.filter(it => passes(it, filters) && matches(it.hay, query.terms)) : []), [data, filters, query]);
  const shown = useMemo(() => hit.filter(it => (it.year == null ? full : it.year >= from && it.year <= to)), [hit, from, to, full]);
  const counts = useMemo(() => { const c = new Array(Y1 - Y0 + 1).fill(0); for (const it of hit) if (it.year != null && it.year >= Y0 && it.year <= Y1) c[it.year - Y0]++; return c; }, [hit]);
  const narrowed = query.terms.length > 0 || filterCount(filters) > 0;

  // rows: one per year with items; thin stretches fold into one row
  const [open, setOpen] = useState<Set<string>>(new Set());
  const rows = useMemo<Row[]>(() => {
    const by = new Map<number | null, TItem[]>();
    for (const it of shown) (by.get(it.year) ?? by.set(it.year, []).get(it.year)!).push(it);
    const n = (y: number) => by.get(y)?.length ?? 0;
    const out: Row[] = [];
    let y = from;
    while (y <= to) {
      // a run of calendar years with THIN items or fewer each
      let z = y;
      if (!narrowed) while (z <= to && n(z) <= THIN) z++;
      const ys: { y: number; items: TItem[] }[] = [];
      for (let k = y; k < z; k++) if (n(k)) ys.push({ y: k, items: by.get(k)! });
      if (z - y >= THIN_SPAN && ys.length >= 2) {
        out.push({ stretch: [ys[0].y, ys[ys.length - 1].y], years: ys, n: ys.reduce((s, x) => s + x.items.length, 0) });
      } else for (const x of ys) out.push(x);
      if (z === y) { if (n(y)) out.push({ y, items: by.get(y)! }); z = y + 1; }
      y = z;
    }
    if (by.has(null)) out.push({ y: null, items: by.get(null)! });
    return out;
  }, [shown, narrowed, from, to]);

  // the live count, said once typing or dragging settles
  const [said, setSaid] = useState('');
  const kindsOn = KINDS.filter(k => !filters.off.has(k)).map(k => KIND_LABEL[k].toLowerCase());
  const summary = `${shown.length} item${shown.length === 1 ? '' : 's'}${query.text ? ` for “${query.text}”` : ''} · ${kindsOn.length === 4 ? 'events, photos, timetables and routes' : kindsOn.join(', ') || 'no kinds chosen'} · ${from === to ? from : `${from}–${to}`}`;
  useEffect(() => { const id = window.setTimeout(() => setSaid(summary), 700); return () => clearTimeout(id); }, [summary]);

  // the item or year named in the link: expand its stretch, scroll to it and mark it
  const scroller = useRef<HTMLDivElement>(null);
  const [hl, setHl] = useState<string | null>(null);
  const want = useRef<string | null>(state.id), lastId = useRef(state.id);
  if (lastId.current !== state.id) { lastId.current = state.id; want.current = state.id; }
  useLayoutEffect(() => {
    const id = want.current; if (!id || !data) return;
    const yearOnly = /^year:(\d{4})$/.exec(id);
    const it = yearOnly ? null : data.items.find(x => x.id === id);
    const y = yearOnly ? Number(yearOnly[1]) : it?.year ?? null;
    if (!yearOnly && !it) { want.current = null; return; }
    const st = rows.find(r => 'stretch' in r && r.years.some(x => (yearOnly ? x.y >= y! : x.items.includes(it!)))) as Extract<Row, { stretch: unknown }> | undefined;
    const key = st ? st.stretch.join('-') : null;
    if (st && key && !open.has(key)) { setOpen(o => new Set(o).add(key)); return; }
    const el = yearOnly ? nearestYear(y!) : document.getElementById(domId(id));
    if (!el) return;
    want.current = null;
    el.scrollIntoView({ block: yearOnly ? 'start' : 'center' });
    if (!yearOnly) { setHl(id); (el as HTMLElement).focus({ preventScroll: true }); }
  }, [rows, open, data, state.id]);
  const nearestYear = (y: number) => {
    const hs = [...document.querySelectorAll<HTMLElement>('#tl [data-year]')];
    return hs.find(h => Number(h.dataset.year) >= y) ?? hs[hs.length - 1] ?? null;
  };
  /** Jump to a year from the overview: widen the range if needed, open its stretch, scroll to its header. */
  const jump = useCallback((y: number) => {
    if (y < from || y > to) onState({ from: null, to: null, q: query.years ? query.text : state.q });
    want.current = `year:${y}`;
    const st = rows.find(r => 'stretch' in r && r.stretch[0] <= y && y <= r.stretch[1]) as Extract<Row, { stretch: unknown }> | undefined;
    if (st) setOpen(o => new Set(o).add(st.stretch.join('-')));
    else { const el = nearestYear(y); if (el) { want.current = null; el.scrollIntoView({ block: 'start' }); } }
  }, [from, to, rows, onState, query, state.q]);

  const setRange = useCallback((a: number, b: number) => {
    // a range set on the strip replaces a year typed in the search box
    onState({ from: a === Y0 && b === Y1 ? null : a, to: a === Y0 && b === Y1 ? null : b, ...(query.years ? { q: query.text } : {}), id: null }, true);
  }, [onState, query]);

  const mark = useCallback((s: string): ReactNode => {
    const r = markRanges(s, query.terms);
    if (!r.length) return s;
    const out: ReactNode[] = []; let k = 0;
    r.forEach(([a, b], i) => { if (a > k) out.push(s.slice(k, a)); out.push(<mark key={i}>{s.slice(a, b)}</mark>); k = b; });
    if (k < s.length) out.push(s.slice(k));
    return out;
  }, [query]);

  // GOAL-5 D1: the map pane follows the item at the top of the list (desktop, 1200 px and wider). While scrolling it is
  // redrawn once a frame; with reduced motion only when the scrolling stops.
  const wide = useWide();
  const pane = wide && mapPane;
  const [top, setTop] = useState<TItem | null>(null);
  useEffect(() => {
    const el = scroller.current;
    if (!pane || !data || !el) return;
    const byId = new Map(data.items.map(i => [i.id, i]));
    const find = () => {
      const its = el.querySelectorAll<HTMLElement>('.tl-list .tl-item[data-item]');
      if (!its.length) { setTop(null); return; }
      // the line under the sticky year heading; the first item whose bottom is below it (items are in date order)
      const yh = el.querySelector<HTMLElement>('.tl-year')?.getBoundingClientRect().height ?? 50;
      const line = el.getBoundingClientRect().top + yh + 8;
      let lo = 0, hi = its.length - 1;
      while (lo < hi) { const mid = (lo + hi) >> 1; if (its[mid].getBoundingClientRect().bottom > line) hi = mid; else lo = mid + 1; }
      setTop(byId.get(its[lo].dataset.item as string) ?? null);
    };
    let raf = 0, tm = 0;
    const on = () => {
      if (reducedMotion()) { clearTimeout(tm); tm = window.setTimeout(find, 180); return; }
      if (!raf) raf = requestAnimationFrame(() => { raf = 0; find(); });
    };
    find();
    el.addEventListener('scroll', on, { passive: true });
    return () => { el.removeEventListener('scroll', on); cancelAnimationFrame(raf); clearTimeout(tm); };
  }, [pane, data, rows, open]);

  const [sheet, setSheet] = useState(false);
  const sheetBtn = useRef<HTMLButtonElement>(null);
  const h1 = useRef<HTMLHeadingElement>(null);
  // the page heading takes focus, unless the link opens the About dialog over the timeline (third visual review, B12)
  useEffect(() => { if (!keepFocus && (!state.id || /^year:/.test(state.id)) && !linkAsksAbout(location.hash) && !document.querySelector('[role=dialog], .about-back')) h1.current?.focus({ preventScroll: true }); }, []);

  if (!data) return <div id="tl" className="tl"><p className="meta" style={{ padding: 20 }}>Loading the timeline…</p></div>;

  const nf = filterCount(filters);
  const toggle = (k: string) => { const f = { ...filters, off: new Set(filters.off) }; f.off.has(k) ? f.off.delete(k) : f.off.add(k); setFilters(f); };
  const setSet = (key: 'type' | 'ev' | 'line' | 'co') => (v: Set<string>) => setFilters({ ...filters, [key]: v });
  const chips = (
    <div className="tl-chips" role="group" aria-label="Filters">
      {MODES.map(m => <button key={m} className="tl-chip" aria-pressed={!filters.off.has(m)} onClick={() => toggle(m)}>{MODE_LABEL[m]}</button>)}
      {KINDS.map(k => <button key={k} className="tl-chip" aria-pressed={!filters.off.has(k)} onClick={() => toggle(k)}>{KIND_LABEL[k]}</button>)}
      <MultiMenu label="Type" options={data.tags.map(t => ({ v: t, label: t }))} value={filters.type} onChange={setSet('type')} note="Event types, in plain words." />
      <MultiMenu label="Evidence" options={data.checks.map(c => ({ v: c, label: CHECK_LABEL[c] ?? c }))} value={filters.ev} onChange={setSet('ev')}
        note="How each event was checked. Photos, timetables and routes are left out while this is set." />
      <MultiMenu label="Line" options={data.lines.map(l => ({ v: l.name, label: l.name }))} value={filters.line} onChange={setSet('line')} />
      <MultiMenu label="Company" options={data.companies.map(c => ({ v: c.id, label: c.name }))} value={filters.co} onChange={setSet('co')} />
      {nf > 0 && <button className="tl-chip tl-clear" onClick={() => setFilters(emptyFilters())}>Clear filters</button>}
    </div>
  );

  let yearIdx = 0;
  // GOAL-5 B1: a guided story's card at its first step's date (when no search or filter narrows the list)
  const storiesIn = (y: number | null) => (narrowed || y == null ? [] : allStories().filter(s => Number(s.steps[0].date.slice(0, 4)) === y));
  const yearBlock = (y: number | null, items: TItem[]) => {
    // each story's card goes before the first item dated after its first step (or at the end of its year)
    const ss = storiesIn(y).map(s => ({ s, t: stepMonth(s.steps[0].date) })), placed = new Set<string>();
    const cardsBefore = (it: TItem) => ss.filter(x => !placed.has(x.s.id) && x.t < (it.t ?? Infinity)).map(x => { placed.add(x.s.id); return <TimelineStoryCard key={x.s.id} s={x.s} />; });
    const rowsOut = items.map(it => <Fragment key={it.id}>{cardsBefore(it)}<ItemRow it={it} view={view} mark={mark} hl={hl === it.id} eager={yearIdx++ < 2} /></Fragment>);
    return (
      <section key={y ?? 'undated'} className="tl-yblock" aria-labelledby={`tl-y-${y ?? 'undated'}`}>
        <h2 className="tl-year" id={`tl-y-${y ?? 'undated'}`} data-year={y ?? 9999} tabIndex={-1}>{y ?? 'Undated'}<span className="tl-n">{items.length} item{items.length === 1 ? '' : 's'}</span></h2>
        {rowsOut}
        {ss.filter(x => !placed.has(x.s.id)).map(x => <TimelineStoryCard key={x.s.id} s={x.s} />)}
      </section>
    );
  };


  return (
    <div id="tl" className={'tl' + (narrow ? ' tl-narrow' : '')} ref={scroller}>
      <header className="tl-head">
        <div>
          <h1 ref={h1} tabIndex={-1}><span className="tl-atlas">Colorado Springs passenger rail atlas</span><small>The full timeline · 1871–1971</small></h1>
        </div>
        <div className="tl-head-r">
        <nav className="views" aria-label="Views">
          <a href="#view=map" onClick={e => { e.preventDefault(); onMap(); }}>Map</a>
          <a href="#view=timeline" aria-current="page" onClick={e => e.preventDefault()}>Timeline</a>
        </nav>
        <StoriesButton />
        <AboutButton />
        </div>
      </header>
      <div className="tl-top">
        <div className="tl-search">
          <label htmlFor="tl-q">Search</label>
          <input id="tl-q" type="search" value={state.q} autoComplete="off" spellCheck={false}
            placeholder={narrow ? 'Street, line, year…' : 'A street, a line, a company, a year…'}
            aria-describedby="tl-count" onChange={e => onState({ q: e.target.value, id: null }, true)} />
          {narrow && <button ref={sheetBtn} className="tl-fbtn" aria-haspopup="dialog" aria-expanded={sheet} onClick={() => setSheet(true)}>Filters{nf ? ` · ${nf}` : ''}</button>}
          <div id="tl-count" className="tl-count">{summary}</div>
        </div>
        {!narrow && chips}
        <Overview counts={counts} from={from} to={to} lines={data.lines} items={hit} narrow={narrow}
          onRange={setRange} onJump={jump} selLines={filters.line}
          onLine={l => { const s = new Set(filters.line); s.has(l) ? s.delete(l) : s.add(l); setFilters({ ...filters, line: s }); }} />
      </div>
      <div className={'tl-body' + (pane ? ' tl-body-pane' : '')}>
      <main className="tl-list" aria-label="Items by year">
        {!rows.length && <p className="tl-none">No items match. Try fewer words, another spelling, or clear the filters.</p>}
        {rows.map(r => {
          if (!('stretch' in r)) return yearBlock(r.y, r.items);
          const key = r.stretch.join('-'), isOpen = open.has(key);
          const span = r.stretch[0] === r.stretch[1] ? `${r.stretch[0]}` : `${r.stretch[0]}–${r.stretch[1]}`;
          const why = r.stretch[0] >= GAP[0] && r.stretch[1] <= GAP[1] ? 'Few local sources survive for these years.' : 'Few items are recorded for these years.';
          if (!isOpen) return (
            <div key={key} className="tl-thin" data-stretch={key}>
              <div><span className="tl-thin-y">{span}</span> <span>{r.n} item{r.n === 1 ? '' : 's'}. {why}</span>
                {r.years.flatMap(x => storiesIn(x.y)).map(s => <span key={s.id} className="tl-thin-story"> Guided story: <a href={storyHref(s.id)} data-story={s.id}>{s.title}</a>.</span>)}</div>
              <button className="tl-btn" aria-label={`Show the ${r.n} items, ${span}`} onClick={() => { setOpen(o => new Set(o).add(key)); want.current = `year:${r.years[0].y}`;
                // the clicked button is replaced: focus goes to the stretch's "Fold these years" (third visual review, B11)
                requestAnimationFrame(() => document.querySelector<HTMLElement>(`#tl [data-stretch="${key}"] button`)?.focus({ preventScroll: true })); }}>Show the {r.n} items</button>
            </div>
          );
          return (
            <Fragment key={key}>
              <div className="tl-thin tl-thin-open" data-stretch={key}>
                <div><span className="tl-thin-y">{span}</span> <span>{why}</span></div>
                <button className="tl-btn" onClick={() => setOpen(o => { const n = new Set(o); n.delete(key); return n; })}>Fold these years</button>
              </div>
              {r.years.map(x => yearBlock(x.y, x.items))}
            </Fragment>
          );
        })}
        {/* the timeline's footer (GOAL-5 A4): the open-data downloads; inside the list, so it scrolls with it on a phone */}
        <footer className="tl-foot">
          <OpenData headingId="tl-data" as="h2" />
          <p className="meta"><button type="button" className="lnk" onClick={openAbout}>About this atlas</button>: sources, licences and how it was made.</p>
        </footer>
      </main>
      {pane && <TimelineMap view={view} item={top} />}
      </div>
      <div className="sr-only" role="status" aria-live="polite" id="tl-live">{said}</div>
      {narrow && sheet && (
        <Sheet onClose={() => {
          setSheet(false); sheetBtn.current?.focus();
          // WebKit now and then leaves the focus on the page when the sheet's focused button is removed: put it back
          requestAnimationFrame(() => { if (!document.activeElement || document.activeElement === document.body) sheetBtn.current?.focus(); });
        }} n={shown.length}>{chips}</Sheet>
      )}
    </div>
  );
}

function Sheet({ children, onClose, n }: { children: ReactNode; onClose: () => void; n: number }) {
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    box.current?.querySelector<HTMLElement>('button')?.focus();
    const k = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && !document.querySelector('.tl-menu-pop')) { e.preventDefault(); onClose(); }
      if (e.key === 'Tab' && box.current) {   // keep focus inside the dialog
        const f = [...box.current.querySelectorAll<HTMLElement>('button, input, [tabindex="0"]')].filter(x => x.offsetParent);
        if (!f.length) return;
        if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
      }
    };
    window.addEventListener('keydown', k); return () => window.removeEventListener('keydown', k);
  }, [onClose]);
  return (
    <div className="tl-sheet-back" onClick={e => { if (e.target === e.currentTarget) onClose(); }}>
      <div className="tl-sheet" role="dialog" aria-modal="true" aria-labelledby="tl-sheet-h" ref={box}>
        <h2 id="tl-sheet-h">Filters</h2>
        {children}
        <button className="tl-btn tl-sheet-done" onClick={onClose}>Show {n} item{n === 1 ? '' : 's'}</button>
      </div>
    </div>
  );
}

function ItemRow({ it, view, mark, hl, eager }: { it: TItem; view: View; mark: (s: string) => ReactNode; hl: boolean; eager: boolean }) {
  const e = it.kind === 'event' ? view.events[it.id] : null;
  const goLine = (id: string) => { location.hash = it.map.replace(/&sel=[^&]*/, '') + `&sel=${id}`; };
  return (
    <article className={'tl-item' + (hl ? ' tl-hit' : '')} id={domId(it.id)} data-item={it.id} data-kind={it.kind} tabIndex={-1}>
      <div className="tl-date">{it.dateText}<span className="tl-prec">{it.precision}{e?.dateNote ? ` · ${e.dateNote}` : ''}</span></div>
      <div className="tl-main">
        {e ? <EventItem e={e} view={view} sel={null} onLink={goLine} mark={mark} head="h3" /> : (
          <div className="ev">
            <h3 className="ev-h"><span className="ev-hl">{mark(it.headline)}</span> <span className="ev-tag">{it.tag}</span></h3>
            {it.where && <div className="meta ev-where"><span className="lbl">Where:</span> <span className="ev-where-t">{mark(it.where)}</span></div>}
            {it.body && <p className="ev-body">{mark(it.body)}</p>}
            {it.stated && <div className="meta">Date as stated: {it.stated}</div>}
            <div className="meta ev-src">{it.kind === 'photo' ? 'From' : 'Source'}: {mark(it.source || 'not recorded')}</div>
            {it.kind === 'photo' && <div className="meta ev-src">{it.credit ? <>Credit: {mark(it.credit)} · </> : null}Rights: {it.rights || 'not recorded'}</div>}
          </div>
        )}
        <div className="tl-acts">
          {it.kind === 'timetable' || it.kind === 'route' ? <a href={it.go}>{it.goLabel}</a> : null}
          <a href={it.map} data-go="map">{it.mapLabel ?? 'Show on the map'}</a>
        </div>
        {!e && <div className="meta tl-corr"><CorrectionLink item={{ id: it.id, name: it.headline || it.id, link: deepLink([['date', it.t != null ? monthParam(it.t) : null], ['view', 'timeline'], ['id', it.id]]),
            date: it.dateText + (it.precision ? ' (' + it.precision + ')' : ''), source: [it.source, it.credit].filter(Boolean).join(' · ') }} /></div>}
      </div>
      {it.img && (
        <a className="tl-pic" href={it.full ?? it.img} target="_blank" rel="noopener" aria-label={`Open the picture: ${it.headline}`}>
          <img src={it.img} alt="" loading={eager ? 'eager' : 'lazy'} decoding="async" width={168} height={126} />
        </a>
      )}
    </article>
  );
}
