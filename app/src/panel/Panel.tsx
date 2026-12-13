import type { View } from '../data/load';
import { yearOf, type EventView, type ChartView, type Scope } from '../data/derive';

export type Tab = 'events' | 'data';
const CHECK: Record<string, string> = { page: 'checked on page', ocr: 'quote in OCR', none: 'unchecked' };

function EventCard({ e, view, sel, onLink }: { e: EventView; view: View; sel: string | null; onLink: (id: string) => void }) {
  const links = [...e.segments, ...e.places].filter(x => x !== sel && (view.segs[x] || view.places[x]));
  return (
    <div className="ev" data-event={e.id}>
      <b>{e.dateRaw || 'undated'}</b> · {e.verb} <span className={`tag ${e.confidence}`}>{e.confidence}</span>
      <span className={`tag ${e.checked}`}>{CHECK[e.checked] ?? e.checked}</span>
      <div className="meta">{e.line}{e.where ? ' — ' + e.where : ''}</div>
      <p>{e.text}</p>
      <div className="meta">
        Source: {e.url ? <a href={e.url} target="_blank" rel="noopener">{e.cite || e.url}</a> : e.cite}
        {e.rights ? ` · rights: ${e.rights}` : ''}
      </div>
      {e.clip && (
        <details>
          <summary>Page clipping (public domain)</summary>
          <img loading="lazy" src={e.clip} alt={`Clipping from ${e.cite}`} />
        </details>
      )}
      {links.map((x, i) => (
        <span key={x}>{i ? ' · ' : ''}<button className="lnk" onClick={() => onLink(x)}>{(view.segs[x] || view.places[x]).name}</button></span>
      ))}
    </div>
  );
}

export function Chart({ c, y }: { c: ChartView; y: number }) {
  const xs = c.points.map(p => p[0]), vs = c.points.map(p => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), v0 = Math.min(0, ...vs), v1 = Math.max(...vs);
  const W = 360, H = 70;
  const px = (x: number) => 8 + ((x - x0) / (x1 - x0 || 1)) * (W - 16);
  const py = (v: number) => H - 6 - ((v - v0) / (v1 - v0 || 1)) * (H - 14);
  const path = c.points.map((p, i) => (i ? 'L' : 'M') + px(p[0]).toFixed(1) + ' ' + py(p[1]).toFixed(1)).join(' ');
  const near = c.points.reduce((a, b) => (Math.abs(b[0] - y) < Math.abs(a[0] - y) ? b : a));
  const inRange = y >= x0 && y <= x1;
  return (
    <div className="chart" data-chart={c.id}>
      <div className="t">{c.title}</div>
      <svg viewBox={`0 0 ${W} ${H + 12}`} role="img" aria-label={`${c.title}, ${x0} to ${x1}; nearest value to ${y}: ${near[1].toLocaleString()} in ${near[0]}`}>
        {v0 < 0 && <line x1={8} x2={W - 8} y1={py(0)} y2={py(0)} stroke="#bbb" strokeDasharray="3 3" />}
        <path d={path} fill="none" stroke="#1d6b4f" strokeWidth={2} />
        {c.points.map(p => <circle key={p[0]} cx={px(p[0])} cy={py(p[1])} r={2.4} fill="#1d6b4f" />)}
        {inRange && <line x1={px(y)} x2={px(y)} y1={2} y2={H} stroke="#a8321d" strokeWidth={1.5} />}
        <text x={8} y={H + 11} fontSize={10} fill="#6b655a">{x0}</text>
        <text x={W - 8} y={H + 11} fontSize={10} fill="#6b655a" textAnchor="end">{x1}</text>
      </svg>
      <div className="meta">{inRange ? <>Nearest to {y}: <b>{near[1].toLocaleString()}</b> ({near[0]})</> : `No data near ${y}`}</div>
      <details>
        <summary>Data table and sources</summary>
        <table>
          <thead><tr><th>Year</th><th>Value</th><th style={{ textAlign: 'left' }}>Source</th></tr></thead>
          <tbody>{c.points.map(p => <tr key={p[0]}><td>{p[0]}</td><td>{p[1].toLocaleString()}</td><td style={{ textAlign: 'left' }}>{p[2]}</td></tr>)}</tbody>
        </table>
      </details>
    </div>
  );
}

interface Props {
  view: View; t: number; sel: string | null; tab: Tab; scope: 'all' | Scope;
  onTab: (t: Tab) => void; onScope: (s: 'all' | Scope) => void; onLink: (id: string) => void; onBack: () => void;
  onModel: (id: string) => void;
}

export function Panel({ view, t, sel, tab, scope, onTab, onScope, onLink, onBack, onModel }: Props) {
  const y = yearOf(t);
  if (sel && (view.segs[sel] || view.places[sel])) {
    const s = view.segs[sel], p = view.places[sel];
    const ids = view.eventsBy[sel] ?? [];
    const modelId = view.models.find(m => m.subjects.includes(sel))?.id;
    return (
      <aside id="side" aria-live="polite">
        {s ? (
          <>
            <h2>{s.name}</h2>
            <p className="meta">{s.mode === 'streetcar' ? 'Streetcar' : s.mode[0].toUpperCase() + s.mode.slice(1)} segment · in use {s.fromRaw || '?'} to {s.toRaw || '?'} · <span className={`tag ${s.confidence}`}>{s.confidence}</span></p>
            {s.operators.length > 0 && <p className="meta">Operator: {s.operators.join('; ')}</p>}
            <p className="meta">Basis: {s.sources}</p>
            {s.notes && <p className="meta">{s.notes}</p>}
            <p className="meta">Geometry: {s.geometrySource}</p>
            {s.basis && <p className="meta">Check status: {s.basis}</p>}
          </>
        ) : (
          <>
            <h2>{p.name}</h2>
            <p className="meta">{p.type} · {p.location}</p>
            <p className="meta">Position: {p.positionConfidence || 'not located'}</p>
            <p className="meta">Basis: {p.source}</p>
            {p.operators.length > 0 && (
              <>
                <h3>Railroads using it</h3>
                {p.operators.map((o, i) => <p className="meta" key={i}><b>{o.name}</b> {o.from || '?'} to {o.to || '?'} · {o.source}</p>)}
              </>
            )}
          </>
        )}
        {modelId && <p><button className="b" onClick={() => onModel(modelId)}>View 3D reconstruction</button></p>}
        <p><button className="lnk" id="back" onClick={onBack}>← Back to {y}</button></p>
        <h3>Linked events ({ids.length})</h3>
        {ids.length ? ids.map(id => <EventCard key={id} e={view.events[id]} view={view} sel={sel} onLink={onLink} />) : <p className="meta">No events linked yet.</p>}
      </aside>
    );
  }
  const tabs = (
    <div className="tabs" role="tablist">
      <button className="b" role="tab" aria-selected={tab === 'events'} onClick={() => onTab('events')}>Events</button>
      <button className="b" role="tab" aria-selected={tab === 'data'} onClick={() => onTab('data')}>Data</button>
      {view.models.length > 0 && <button className="b" onClick={() => onModel(view.models[0].id)}>3D models</button>}
    </div>
  );
  if (tab === 'data') {
    return (
      <aside id="side" aria-live="polite">
        <h2>{y}</h2>{tabs}
        <p className="meta">The red line marks {y}. Each chart has a table with its sources.</p>
        {view.charts.map(c => <Chart key={c.id} c={c} y={y} />)}
        <h3>Rolling stock (roster)</h3>
        <p className="meta">Car groups from the Cafky &amp; Haney equipment roster (p.75; facts only). A 3D reconstruction is offered only where the sources give its dimensions and views.</p>
        <table className="roster">
          <thead><tr><th>Nos.</th><th style={{ textAlign: 'left' }}>Type</th><th>Built</th><th style={{ textAlign: 'left' }}>Builder</th><th>Length</th><th /></tr></thead>
          <tbody>{view.vehicles.map(v => {
            const m = view.models.find(x => x.subjects.includes(v.id));
            return <tr key={v.id} data-vehicle={v.id}><td>{v.numbers || '—'} ({v.count})</td><td style={{ textAlign: 'left' }}>{v.type}</td><td>{v.built}</td><td style={{ textAlign: 'left' }}>{v.builder}</td><td>{v.length}</td>
              <td>{m && <button className="lnk" onClick={() => onModel(m.id)}>3D</button>}</td></tr>;
          })}</tbody>
        </table>
      </aside>
    );
  }
  const ids = Object.values(view.events)
    .filter(e => e.t0 != null && yearOf(e.t0) === y && (scope === 'all' || e.scope === scope))
    .sort((a, b) => (a.t0 as number) - (b.t0 as number));
  return (
    <aside id="side" aria-live="polite">
      <h2>{y}</h2>{tabs}
      <p className="meta">Click a line or a place to see the evidence behind it. Red lines are streetcars, blue are steam, cog and incline lines; dashed lines are low confidence. Track follows modern street centrelines or old grades and is approximate.</p>
      <label className="meta">Show <select id="scope" value={scope} onChange={e => onScope(e.target.value as 'all' | Scope)}>
        <option value="all">all events</option><option value="streetcar">streetcar</option>
        <option value="steam">steam and other railways</option><option value="system">system-wide (fares, finance, people)</option>
      </select></label>
      <h3>Events dated {y} ({ids.length})</h3>
      {ids.length ? ids.map(e => <EventCard key={e.id} e={e} view={view} sel={sel} onLink={onLink} />) : <p className="meta">None recorded for this filter.</p>}
    </aside>
  );
}
