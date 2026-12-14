import { useMemo, useRef, useState, type KeyboardEvent, type PointerEvent } from 'react';
import { Y0, Y1, type LineLife, type TItem } from '../data/timeline';

/* The overview strip: items per year (after the filters, before the year range) with a year-range brush that can be
 * dragged or set from the keyboard (two sliders), and under it each line's life as a thin bar in its route colour
 * (faded where an end date is not exact); a click on a line filters to it, a click on a year jumps to it. */
const N = Y1 - Y0 + 1;
const pct = (y: number) => `${((y - Y0) / N) * 100}%`;
const TICKS = [1871, 1880, 1890, 1900, 1910, 1920, 1930, 1940, 1950, 1960, 1971];
const SHOW_LINES = 10;

export function Overview({ counts, from, to, lines, items, narrow, onRange, onJump, selLines, onLine }: {
  counts: number[]; from: number; to: number; lines: LineLife[]; items: TItem[]; narrow: boolean;
  onRange: (a: number, b: number) => void; onJump: (y: number) => void; selLines: Set<string>; onLine: (name: string) => void;
}) {
  const max = Math.max(1, ...counts);
  const box = useRef<HTMLDivElement>(null);
  const drag = useRef<{ mode: 'a' | 'b' | 'move' | 'new'; x0: number; y0: number; a: number; b: number; moved: boolean; id: number } | null>(null);
  const yearAt = (clientX: number) => {
    const r = box.current!.getBoundingClientRect();
    return Math.max(Y0, Math.min(Y1, Y0 + Math.floor(((clientX - r.left) / r.width) * N)));
  };
  const down = (e: PointerEvent<HTMLDivElement>) => {
    if (e.button !== 0) return;
    const t = e.target as HTMLElement, y = yearAt(e.clientX);
    const mode = t.dataset.h === 'a' ? 'a' : t.dataset.h === 'b' ? 'b' : t.closest('.tl-brush') && !(from === Y0 && to === Y1) ? 'move' : 'new';
    drag.current = { mode, x0: e.clientX, y0: y, a: from, b: to, moved: false, id: e.pointerId };
    box.current!.setPointerCapture(e.pointerId);
    if (mode === 'a' || mode === 'b') (t as HTMLElement).focus();
  };
  const move = (e: PointerEvent<HTMLDivElement>) => {
    const d = drag.current; if (!d || d.id !== e.pointerId) return;
    if (!d.moved && Math.abs(e.clientX - d.x0) < 4) return;
    d.moved = true;
    const y = yearAt(e.clientX);
    if (d.mode === 'a') onRange(Math.min(y, d.b), d.b);
    else if (d.mode === 'b') onRange(d.a, Math.max(y, d.a));
    else if (d.mode === 'move') { const w = d.b - d.a, a = Math.max(Y0, Math.min(Y1 - w, d.a + y - d.y0)); onRange(a, a + w); }
    else onRange(Math.min(d.y0, y), Math.max(d.y0, y));
  };
  const up = (e: PointerEvent<HTMLDivElement>) => {
    const d = drag.current; if (!d || d.id !== e.pointerId) return;
    drag.current = null;
    if (!d.moved && (d.mode === 'new' || d.mode === 'move')) onJump(yearAt(e.clientX));
  };
  const key = (which: 'a' | 'b') => (e: KeyboardEvent<HTMLDivElement>) => {
    const v = which === 'a' ? from : to;
    const step: Record<string, number> = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1, PageDown: -10, PageUp: 10 };
    let n: number | null = e.key in step ? v + step[e.key] : e.key === 'Home' ? (which === 'a' ? Y0 : from) : e.key === 'End' ? (which === 'a' ? to : Y1) : null;
    if (n == null) return;
    e.preventDefault();
    n = which === 'a' ? Math.max(Y0, Math.min(to, n)) : Math.min(Y1, Math.max(from, n));
    which === 'a' ? onRange(n, to) : onRange(from, n);
  };

  // per line, the matching items that name it; the strip shows the busiest lines (and any chosen), in order of opening
  const per = useMemo(() => { const m = new Map<string, number>(); for (const it of items) for (const l of it.lines) m.set(l, (m.get(l) ?? 0) + 1); return m; }, [items]);
  const [allLines, setAllLines] = useState(false);
  const top = useMemo(() => {
    const busiest = new Set([...lines].sort((a, b) => (per.get(b.name) ?? 0) - (per.get(a.name) ?? 0) || a.a - b.a).slice(0, SHOW_LINES).map(l => l.name));
    return lines.filter(l => allLines || busiest.has(l.name) || selLines.has(l.name));
  }, [lines, per, allLines, selLines]);

  const range = from === to ? `${from}` : `${from}–${to}`;
  const peak = counts.indexOf(max);
  return (
    // with the line bars shown, the histogram and the year axis start where the bars' track starts, so a bar reads on the
    // axis above it (third visual review, B1); the chosen years are marked across the bars too
    <section className={'tl-ov' + (narrow ? '' : ' has-lines')} aria-labelledby="tl-ov-h">
      <div className="tl-ov-head">
        <h2 id="tl-ov-h" className="tl-ov-t">{narrow ? 'Items per year' : 'Items per year (your filters) · drag to choose years'}</h2>
        <span className="tl-ov-r">Showing {range}</span>
      </div>
      <div className="tl-hist" ref={box} onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={() => { drag.current = null; }}
        aria-describedby="tl-hist-d">
        <p id="tl-hist-d" className="sr-only">Bars give the number of matching items in each year from {Y0} to {Y1}; the most, {counts[peak]}, in {Y0 + peak}. Use the two year sliders to choose the years shown.</p>
        <div className="tl-bars" aria-hidden="true">
          {counts.map((c, i) => <div key={i} className={'tl-bar' + (Y0 + i >= from && Y0 + i <= to ? ' in' : '')} data-y={Y0 + i} title={`${Y0 + i}: ${c} item${c === 1 ? '' : 's'}`}
            style={{ height: c ? `${Math.max(8, (c / max) * 100)}%` : '1px' }} />)}
        </div>
        <div className={'tl-brush' + (from === Y0 && to === Y1 ? ' full' : '')} style={{ left: pct(from), width: `${((to - from + 1) / N) * 100}%` }}>
          <div className="tl-h tl-ha" data-h="a" role="slider" tabIndex={0} aria-label="First year shown" aria-valuemin={Y0} aria-valuemax={to} aria-valuenow={from} onKeyDown={key('a')} />
          <div className="tl-h tl-hb" data-h="b" role="slider" tabIndex={0} aria-label="Last year shown" aria-valuemin={from} aria-valuemax={Y1} aria-valuenow={to} onKeyDown={key('b')} />
        </div>
      </div>
      <div className="tl-axis" aria-hidden="true">{(narrow ? [1871, 1900, 1930, 1971] : TICKS).map(y => <span key={y} style={{ left: `calc(${pct(y)} + ${50 / N}%)` }}>{y}</span>)}</div>
      {!narrow && (
        <div className="tl-lines">
          <h3 className="sr-only">Each line's years in service; choose one to show only its items</h3>
          <ul>
            {!(from === Y0 && to === Y1) && <li className="tl-lines-brush" aria-hidden="true" style={{ left: `calc(var(--tl-label) + (100% - var(--tl-label)) * ${(from - Y0) / N})`, width: `calc((100% - var(--tl-label)) * ${(to - from + 1) / N})` }} />}
            {top.map(l => {
              const fa = l.fuzzyA, fb = l.fuzzyB;
              const mask = fa || fb ? `linear-gradient(90deg, ${fa ? 'rgba(0,0,0,.25), #000 24px' : '#000, #000'}, ${fb ? '#000 calc(100% - 24px), rgba(0,0,0,.25)' : '#000'})` : undefined;
              const a = Math.floor(l.a / 12), b = Math.floor(l.b / 12);
              const life = `${fa ? 'about ' : ''}${a} to ${fb ? 'about ' : ''}${b}`;
              return (
                <li key={l.name}>
                  <button className="tl-line" aria-pressed={selLines.has(l.name)} onClick={() => onLine(l.name)} title={`${l.name}, ${life}: show only its items`}>
                    <span className="tl-line-n">{l.name}<span className="sr-only">, {life}{per.get(l.name) ? `, ${per.get(l.name)} items` : ''}</span></span>
                    <span className="tl-line-t" aria-hidden="true"><i style={{ left: `${((l.a - Y0 * 12) / (N * 12)) * 100}%`, width: `${((l.b - l.a + 1) / (N * 12)) * 100}%`, background: l.color, WebkitMaskImage: mask, maskImage: mask }} /></span>
                  </button>
                </li>
              );
            })}
          </ul>
          {lines.length > SHOW_LINES && <button className="lnk tl-more" aria-expanded={allLines} onClick={() => setAllLines(x => !x)}>{allLines ? 'Show the busiest lines only' : `Show all ${lines.length} lines`}</button>}
          <span className="tl-key meta">Faded ends: the opening or closing date is not exact.</span>
        </div>
      )}
      <details className="tl-tbl">
        <summary>Items per year, as a table</summary>
        <table><caption className="sr-only">Matching items per year</caption>
          <thead><tr><th scope="col">Year</th><th scope="col">Items</th></tr></thead>
          <tbody>{counts.map((c, i) => c ? <tr key={i}><td>{Y0 + i}</td><td>{c}</td></tr> : null)}</tbody>
        </table>
      </details>
    </section>
  );
}
