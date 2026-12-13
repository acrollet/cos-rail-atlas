import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { loadView, type View } from './data/load';
import { T0, T1, yearOf, hasMonthlyEvents, nearestSnapshot, type Scope } from './data/derive';
import { MapView, legacyHash, type Base, type MapPos } from './map/MapView';
import { Panel, type Tab } from './panel/Panel';
const ModelViewer = lazy(() => import('./models/ModelViewer').then(m => ({ default: m.ModelViewer })));
import { readHash, writeHash } from './hash';

const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

export function App() {
  const init = useMemo(() => readHash(location.hash), []);
  const [view, setView] = useState<View | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [t, setT] = useState(init.t ?? 1907 * 12 + 6);
  const [base, setBase] = useState<Base>(init.base ?? 'roads');
  const [sel, setSel] = useState<string | null>(init.sel ?? null);
  const [tab, setTab] = useState<Tab>(init.view === 'data' ? 'data' : init.view === 'routes' || init.view === 'schematic' ? 'routes' : 'events');
  const [routeMode, setRouteMode] = useState<'map' | 'schematic'>(init.view === 'schematic' ? 'schematic' : 'map');
  const [scope, setScope] = useState<'all' | Scope>('all');
  const [fitKey, setFitKey] = useState(init.sel && !init.at ? 1 : 0);
  const [pos, setPos] = useState<MapPos | null>(init.at ?? null);
  const [model, setModel] = useState<string | null>(init.view === 'model' ? init.model ?? null : null);
  const [playing, setPlaying] = useState(false);
  const [sheetOpen, setSheetOpen] = useState(false);
  const [jump, setJump] = useState<MapPos | null>(null);
  const timer = useRef<number | null>(null);

  useEffect(() => { loadView().then(setView).catch(e => setErr(String(e))); }, []);

  // a deep link that selects a line or place not in service at its date moves the date into its life, as a click on
  // a link does; otherwise the panel would describe something the map does not draw
  useEffect(() => {
    if (!view || !init.sel) return;
    const o = view.segs[init.sel] ?? view.places[init.sel];
    if (o) setT(x => (x < o.a || x > o.b ? Math.min(Math.max(o.a, T0), T1) : x));
  }, [view, init.sel]);

  // a link followed inside the page (hashchange) re-applies the state it names
  useEffect(() => {
    const on = () => {
      const h = readHash(location.hash);
      if (h.t != null) setT(h.t);
      if (h.base) setBase(h.base);
      setSel(h.sel ?? null);
      setTab(h.view === 'data' ? 'data' : h.view === 'routes' || h.view === 'schematic' ? 'routes' : 'events');
      if (h.view === 'schematic' || h.view === 'routes') setRouteMode(h.view === 'schematic' ? 'schematic' : 'map');
      setModel(h.view === 'model' ? h.model ?? null : null);
      if (h.at) { setPos(h.at); setJump(h.at); } else if (h.sel) setFitKey(k => k + 1);
    };
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);

  useEffect(() => {
    const v = model ? 'model' : tab === 'data' && !sel ? 'data' : tab === 'routes' ? (routeMode === 'schematic' ? 'schematic' : 'routes') : 'map';
    const h = writeHash({ t, view: v, at: pos, sel, base, model });
    if (location.hash !== h) history.replaceState(null, '', h);
  }, [t, tab, pos, sel, base, model, routeMode]);

  useEffect(() => {
    if (!playing) return;
    timer.current = window.setInterval(() => {
      setSel(null);
      setT(x => { if (x + 3 > T1) { setPlaying(false); return T1; } return x + 3; });
    }, 180);
    return () => { if (timer.current) clearInterval(timer.current); };
  }, [playing]);

  const select = useCallback((id: string, fit = false) => {
    if (!view) return;
    if (view.routes[id]) { setSel(id); if (fit) setFitKey(k => k + 1); return; }
    const o = view.segs[id] ?? view.places[id];
    if (!o) return;
    setSel(id);
    setT(x => (x < o.a || x > o.b ? Math.min(Math.max(o.a, T0), T1) : x));
    if (fit) setFitKey(k => k + 1);
  }, [view]);

  if (err) return <p className="meta" style={{ padding: 20 }}>Could not load the atlas data: {err}</p>;
  if (!view) return <p className="meta" style={{ padding: 20 }}>Loading the atlas…</p>;

  function nearestSnapshotOf(m: number) { return nearestSnapshot(view as View, m)?.snapshot ?? null; }
  const y = yearOf(t);
  const label = (hasMonthlyEvents(view, y) ? MO[t % 12] + ' ' : '') + y;
  return (
    <div id="app">
      <header>
        <h1>Passenger rail in Colorado Springs, 1871–1971</h1>
        <button className="b" id="play" aria-pressed={playing} title="Play through time" onClick={() => setPlaying(p => !p)}>{playing ? '❚❚ Pause' : '▶ Play'}</button>
        <div id="yr" aria-live="polite">{label}</div>
        <input id="sl" type="range" min={T0} max={T1} step={1} value={t} aria-label="Date (month steps; Page Up and Page Down move a year)"
          onChange={e => setT(Number(e.target.value))}
          onKeyDown={e => { if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); setT(x => Math.max(T0, Math.min(T1, x + (e.key === 'PageUp' ? 12 : -12)))); } }} />
        <div className="ctl">
          <label>Base <select id="base" aria-label="Base layer" value={base} onChange={e => setBase(e.target.value as Base)}>
            <option value="roads">Modern streets</option><option value="topo">USGS topo (nearest edition)</option><option value="sanborn">Sanborn 1907 sheets</option>
          </select></label>
          <span className="leg"><i />streetcar</span><span className="leg"><i className="s" />steam, cog, incline</span>
          <span className="leg"><i className="d" />low confidence</span><span className="leg" title="Modern streets appear from the year their subdivision plat was recorded (City of Colorado Springs records). A plat is a street on paper, not always built yet. Dashed grey streets have no plat date and show in every year."><i className="r" />street (from plat year)</span><span className="leg" title="The line continues, but its route here is not known or not drawn; hover the marker for the reason"><i className="o" />line not drawn beyond</span><span>● place</span><span style={{ color: '#b07a12' }}>● photo</span>
        </div>
      </header>
      <MapView view={view} t={t} base={base} sel={sel} fitKey={fitKey} initialPos={init.at ?? null} jump={jump}
        onSelect={id => select(id)} onMove={setPos} onModel={setModel}
        routesSnap={tab === 'routes' ? (sel && view.routes[sel] ? view.routes[sel].snapshot : nearestSnapshotOf(t)) : null}
        onFail={() => { if (new URLSearchParams(location.search).get('nofallback') === null) setTimeout(() => location.replace('atlas-leaflet.html' + legacyHash()), 1200); }} />
      <div id="sheet" className={sheetOpen ? 'open' : ''}>
      <button id="sheet-handle" aria-expanded={sheetOpen} onClick={() => setSheetOpen(o => !o)}>{sheetOpen ? 'Show more map' : 'Show more of the panel'}</button>
      <Panel view={view} t={t} sel={sel} tab={tab} scope={scope}
        onTab={x => { setTab(x); setSel(null); }} onScope={setScope}
        onLink={id => select(id, true)} onBack={() => setSel(null)} onModel={setModel}
        routeMode={routeMode} onRouteMode={setRouteMode} />
      </div>
      {model && <Suspense fallback={<div className="modal"><p className="meta">Loading the 3D viewer…</p></div>}><ModelViewer models={view.models} id={model} onPick={setModel} onClose={() => setModel(null)} /></Suspense>}
    </div>
  );
}
