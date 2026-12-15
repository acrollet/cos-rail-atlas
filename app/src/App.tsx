import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { loadView, rawAtlas, type View } from './data/load';
import { T0, T1, yearOf, hasMonthlyEvents, nearestSnapshot, eraKey, viewAt, type Scope } from './data/derive';
import { MapView, legacyHash, nearestTopo, topoEdition, type Base, type MapPos, type MapJump } from './map/MapView';

/** Decade cells of the punch strip (the timeline), 1871 to 1971. */
const DECADES = [1870, 1880, 1890, 1900, 1910, 1920, 1930, 1940, 1950, 1960, 1970];
import { Panel, type Tab } from './panel/Panel';
/** A code-split chunk, tried again after a failed load (a dropped connection, or a reload while it loads, seen in WebKit:
 *  "Importing a module script failed"); without this a failed chunk stops the whole view (GOAL-5 A3). */
const retryImport = <T,>(get: () => Promise<T>, tries = 2, wait = 800): Promise<T> =>
  get().catch(e => (tries > 0 ? new Promise<T>((ok, no) => window.setTimeout(() => retryImport(get, tries - 1, wait * 2).then(ok, no), wait)) : Promise.reject(e)));
const ModelViewer = lazy(() => retryImport(() => import('./models/ModelViewer')).then(m => ({ default: m.ModelViewer })));
import { readHash, writeHash, setHash, pushHash, cancelHash, type ViewName, type StoryLink } from './hash';
import { StoryCard, StoriesButton, StoriesHost, stepMonth } from './story/Story';
import type { Story } from './data/types';
import { rideSteps, distM } from './data/geo';
import type { Here } from './panel/RideField';
import { ViewpointCard, ViewpointList } from './map/Viewpoint';
import { DAY_MIN, dayTable, depotsAt, fmtClock, nextPrinted, printedMinutes, readHHMM, trainLabel } from './data/day';
import type { DayMark } from './map/MapView';
import type { DayKit } from './data/dayKit';
// ---- full timeline (view=timeline) ----
import type { TlLink } from './hash';
import './timeline/nav.css';
const Timeline = lazy(() => retryImport(() => import('./timeline/Timeline')).then(m => ({ default: m.Timeline })));
const TL0: TlLink = { q: '', from: null, to: null, f: '', id: null };
// ---- end full timeline ----
import { AboutButton, AboutHost, linkAsksAbout } from './about/About';
import { FEATURES } from './features';

/** The user's motion preference, read when used (it can change while the page is open). */
export const reducedMotion = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
const tabOf = (v?: ViewName): Tab => (v === 'data' ? 'data' : v === 'routes' || v === 'schematic' ? 'routes' : v === 'ride' ? 'ride' : v === 'field' ? 'field' : v === 'day' ? 'day' : 'events');

/** A date moved into a line's or place's life: to the nearer end, not always to its first month (visual review 2, B9). */
export const intoLife = (x: number, o: { a: number; b: number }) =>
  x < o.a ? Math.min(Math.max(o.a, T0), T1) : x > o.b ? Math.min(Math.max(o.b, T0), T1) : x;
const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

/** A photo's camera position outside the atlas's map box, in words (distance and direction from downtown Colorado
 *  Springs, Tejon and Pikes Peak); null when it is inside (third visual review, A8). */
function outsideWords(view: View, p: { lat: number; lon: number; confidence: string }): string | null {
  const bx = view.layers.box;
  if (!bx || (p.lon >= bx[0][0] && p.lon <= bx[1][0] && p.lat >= bx[0][1] && p.lat <= bx[1][1])) return null;
  const c: [number, number] = [-104.8235, 38.83381];
  const km = distM(c, [p.lon, p.lat]) / 1000;
  const dx = (p.lon - c[0]) * Math.cos((c[1] * Math.PI) / 180), dy = p.lat - c[1];
  const brg = ((Math.atan2(dx, dy) * 180) / Math.PI + 360) % 360;
  const dir = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][Math.round(brg / 45) % 8];
  return `about ${Math.round(km)} km ${dir} of downtown Colorado Springs`;
}

export function App() {
  const init = useMemo(() => readHash(location.hash), []);
  const [view, setView] = useState<View | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [t, setT] = useState(init.t ?? 1907 * 12 + 6);
  const [base, setBase] = useState<Base>(init.base ?? 'roads');
  const rideInit = init.view === 'ride' && init.sel?.startsWith('rt:') ? init.sel : null;
  // a photo named in the link (sel=media:...) opens its viewpoint once the data is loaded (third visual review, B32)
  const vpInit = init.sel?.startsWith('media:') ? init.sel : null;
  const [sel, setSel] = useState<string | null>(rideInit || vpInit ? null : init.sel ?? null);
  const [tab, setTab] = useState<Tab>(tabOf(init.view));
  const [rideRoute, setRideRoute] = useState<string | null>(rideInit);
  const [rideStep, setRideStep] = useState((init.step ?? 1) - 1);
  const gpsFixes = useRef<[number, number][]>([]);   // every GPS fix taken in this page (never written anywhere)
  const [here, setHere0] = useState<Here | null>(init.view === 'field' && init.pt ? { lat: init.pt[0], lon: init.pt[1], source: 'link' } : null);
  const [picking, setPicking] = useState(false);
  const setHere = useCallback((h: Here | null) => { if (h?.source === 'gps') gpsFixes.current.push([h.lat, h.lon]); setHere0(h); }, []);
  const [said, setSaid] = useState('');
  const [routeMode, setRouteMode] = useState<'map' | 'schematic'>(init.view === 'schematic' ? 'schematic' : 'map');
  const [scope, setScope] = useState<'all' | Scope>('all');
  const [fitKey, setFitKey] = useState(init.sel && !init.at ? 1 : 0);
  const [pos, setPos] = useState<MapPos | null>(init.at ?? null);
  // with the 3D models switched off (features.ts), view=model opens the time map at the link's date
  const [model, setModel] = useState<string | null>(FEATURES.models && init.view === 'model' ? init.model ?? null : null);
  const [playing, setPlaying] = useState(false);
  const [sheetOpen, setSheetOpen] = useState(false);
  const [jump, setJump] = useState<MapJump | null>(null);
  const [vp, setVp] = useState<string | null>(null);   // photo viewpoint: the photo whose camera position the map stands at
  const vpOpener = useRef<HTMLElement | null>(null);
  const [vpAsk, setVpAsk] = useState<string | null>(vpInit);   // a photo named in a link, opened once the data is loaded
  // the date and map position before a viewpoint opened, restored when it is left (third visual review, A9)
  const vpBack = useRef<{ t: number; pos: MapPos | null } | null>(null);
  const tNow = useRef(t), posNow = useRef<MapPos | null>(pos);
  tNow.current = t; posNow.current = pos;
  // a short notice over the map (a followed vehicle that left the map, A2)
  const [mapNote, setMapNote] = useState<string | null>(null);
  const timer = useRef<number | null>(null);
  // a day at the depot: the clock (minutes after midnight; null = the first printed time), its play state and live text
  const [clock, setClock] = useState<number | null>(init.clock ?? null);
  const [dayPlaying, setDayPlaying] = useState(false);
  const played = useRef(false);
  const lastHash = useRef<{ t: number; pos: unknown; clock: unknown; rest: string } | null>(null);
  const [daySaid, setDaySaid] = useState('');
  const day = useMemo(() => (view ? dayTable(view.allServices, t) : null), [view, t]);
  // GOAL-5 C3: segment geometry as at the slider date (an era geometry traced on a Sanborn sheet), for Day and Ride
  const ek = view ? eraKey(view, t) : '';
  const vt = useMemo(() => (view ? viewAt(view, t) : null), [view, ek]);
  const ck = clock ?? (day ? printedMinutes(day)[0] ?? 0 : 0);
  const ckRef = useRef(ck); ckRef.current = ck;
  // selection history (owner feedback 2026-12-13 21:11): the current selection, and whether the next link write pushes
  const selRef = useRef(sel); selRef.current = sel;
  const pushSel = useRef(false);
  // a click on the header's Map or Timeline link makes its own history entry, so Back returns to the view before (B31)
  const pushNav = useRef(false);
  const clearSel = useCallback(() => {
    setSel(null);
    requestAnimationFrame(() => (document.querySelector('#side [role=tab][aria-selected=true]') as HTMLElement | null)?.focus());
  }, []);
  // full timeline: open or not, and its state (search, years, filters, item) as written in the link
  const [tlOpen, setTlOpen] = useState(init.view === 'timeline');
  const [tl, setTl] = useState<TlLink>(init.tl ?? TL0);
  const onTl = useCallback((s: Partial<TlLink>) => setTl(x => ({ ...x, ...s })), []);
  // a guided story (GOAL-5 B1): the story and step the link names. peek: a cited line, place or route opened from the
  // story shows its own panel (with "Back to the story"); storyMark: the step's place or line marked on the map in the
  // Day view (whose moving scene needs no selection); storyFocus: bumped when a story is entered (its card takes focus)
  const [story, setStory] = useState<StoryLink | null>(init.story ?? null);
  const [peek, setPeek] = useState(false);
  const [storyMark, setStoryMark] = useState<string | null>(null);
  const [storyFocus, setStoryFocus] = useState(init.story ? 1 : 0);
  const [storyApplied, setStoryApplied] = useState('');   // the step last applied (for the tests' state reads)
  const storyRef = useRef(story); storyRef.current = story;

  useEffect(() => { loadView().then(setView).catch(e => setErr(String(e))); }, []);

  // a deep link that selects a line or place not in service at its date moves the date into its life, as a click on
  // a link does; otherwise the panel would describe something the map does not draw
  useEffect(() => {
    if (!view || !init.sel || rideInit) return;
    const o = view.segs[init.sel] ?? view.places[init.sel];
    if (o) setT(x => intoLife(x, o));
  }, [view, init.sel]);

  // a link followed inside the page (hashchange) re-applies the state it names
  useEffect(() => {
    const on = () => {
      if (linkAsksAbout(location.hash) && !/(^#|&)(date|view|y)=/.test(location.hash)) return;   // #about alone: the dialog opens over the current view
      cancelHash();
      const h = readHash(location.hash);
      if (h.story) {
        const was = storyRef.current;
        if (!was || was.id !== h.story.id) setStoryFocus(k => k + 1);
        setStory(h.story);
        return;
      }
      setStory(null); setPeek(false); setStoryMark(null);
      if (h.t != null) setT(h.t);
      if (h.base) setBase(h.base);
      const rr = h.view === 'ride' && h.sel?.startsWith('rt:') ? h.sel : null;
      const mv = h.sel?.startsWith('media:') ? h.sel : null;
      setSel(rr || mv ? null : h.sel ?? null);
      if (mv) setVpAsk(mv);
      setTab(tabOf(h.view));
      if (rr) { setRideRoute(rr); setRideStep((h.step ?? 1) - 1); }
      if (h.view === 'field' && h.pt) setHere({ lat: h.pt[0], lon: h.pt[1], source: 'link' });
      if (h.view === 'schematic' || h.view === 'routes') setRouteMode(h.view === 'schematic' ? 'schematic' : 'map');
      setModel(FEATURES.models && h.view === 'model' ? h.model ?? null : null);
      if (h.clock != null) setClock(h.clock);
      setTlOpen(h.view === 'timeline'); if (h.view === 'timeline') setTl(h.tl ?? TL0);
      if (h.at) { setPos(h.at); setJump(h.at); } else if (h.sel && !rr) setFitKey(k => k + 1);
    };
    window.addEventListener('hashchange', on);
    // Back over an entry made by pushHash (a selection) fires popstate; the state it names is applied the same way
    window.addEventListener('popstate', on);
    return () => { window.removeEventListener('hashchange', on); window.removeEventListener('popstate', on); };
  }, []);

  useEffect(() => {
    const v: ViewName = tlOpen ? 'timeline' : model ? 'model' : tab === 'data' && !sel ? 'data' : tab === 'routes' ? (routeMode === 'schematic' ? 'schematic' : 'routes')
      : tab === 'ride' && !sel ? 'ride' : tab === 'field' && !sel ? 'field' : tab === 'day' && !sel ? 'day' : 'map';
    // privacy (visual review 2, B2): a GPS position is never written into the link. The map centres on the fix, and
    // its centre would otherwise go out as at=, so no at= is written while the map centre is within 2 km of any fix
    // taken in this page (pt= is never written for a GPS point either).
    const nearFix = !!pos && gpsFixes.current.some(g => distM([g[1], g[0]], [pos.lon, pos.lat]) < 2000);
    const sk = story && view && rawAtlas?.stories?.[story.id] ? story : null;
    const h = writeHash({ t, view: v, at: nearFix || tlOpen ? null : pos, sel: v === 'ride' ? rideRoute : sel, base, model, step: rideRoute ? rideStep + 1 : null,
      pt: here && here.source !== 'gps' ? [here.lat, here.lon] : null, clock: v === 'day' ? (clock ?? (day ? ck : null)) : null, tl: tlOpen ? tl : null, story: sk });
    // owner bug report 2026-12-13 (Safari SecurityError): while the year or the day plays, the date and the clock are not
    // written on every tick; they are written once play stops. Slider, clock and map moves are written once they settle.
    if (playing || dayPlaying) { played.current = true; return; }
    // the timeline's search text and year range are continuous (typing, dragging): written once they settle
    const prev = lastHash.current; lastHash.current = { t, pos, clock, rest: [tab, sel, base, model, routeMode, rideRoute, rideStep, here, !!day, tlOpen, tl.f, tl.id].map(x => JSON.stringify(x ?? null)).join('|') };
    const continuous = !!prev && prev.rest === lastHash.current.rest && !played.current;
    played.current = false;
    // a selection opened by a click from no selection gets its own history entry, so Back undoes it
    if (pushSel.current && sel) { pushSel.current = false; pushHash(h); }
    else if (pushNav.current) { pushNav.current = false; pushHash(h); }
    else setHash(h, continuous);
  }, [t, tab, pos, sel, base, model, routeMode, rideRoute, rideStep, here, clock, day, ck, playing, dayPlaying, tlOpen, tl, story, view]);

  // a day at the depot plays continuously at the chosen speed (clock minutes a second), drawn every frame from a
  // fractional clock; the whole minute goes into state (and the link once play stops). With reduced motion it steps from
  // one printed time to the next instead, and nothing moves between steps. Play pauses while the tab is hidden.
  useEffect(() => { if (tab !== 'day' || sel) setDayPlaying(false); }, [tab, sel]);
  const [daySpeed, setDaySpeed] = useState(5);
  const clockF = useRef(ck);
  if (Math.floor(clockF.current) !== ck) clockF.current = ck;
  useEffect(() => {
    if (!dayPlaying || !day) return;
    if (reducedMotion()) {
      const id = window.setInterval(() => {
        const c = ckRef.current, n = nextPrinted(day, c, 1);
        if (n == null || n <= c || n >= DAY_MIN) { setDayPlaying(false); return; }
        clockF.current = n; setClock(n);
      }, 2000);
      return () => clearInterval(id);
    }
    let raf = 0, last = performance.now(), live = true;
    const tick = (now: number) => {
      if (!live) return;
      if (document.hidden) { raf = 0; return; }
      const dt = Math.min(250, Math.max(0, now - last)); last = now;
      let c = clockF.current + daySpeed * dt / 1000;
      if (c >= DAY_MIN - 1) { c = DAY_MIN - 1; clockF.current = c; setClock(c); setDayPlaying(false); return; }
      clockF.current = c;
      if (Math.floor(c) !== ckRef.current) { ckRef.current = Math.floor(c); setClock(Math.floor(c)); }
      raf = requestAnimationFrame(tick);
    };
    const vis = () => { if (!document.hidden && live && !raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };
    document.addEventListener('visibilitychange', vis);
    raf = requestAnimationFrame(tick);
    return () => { live = false; cancelAnimationFrame(raf); document.removeEventListener('visibilitychange', vis); };
  }, [dayPlaying, day, daySpeed]);
  // the moving scene: streetcars of the nearest route snapshot (illustrative) and the trains of the nearest timetable
  // the Day code is a separate chunk, fetched the first time the Day view opens (GOAL-4 D4)
  const [kit, setKit] = useState<DayKit | null>(null);
  useEffect(() => {
    if (tab !== 'day' || kit) return;
    // a failed chunk load (a dropped connection, or a reload while it loads; seen in WebKit) is tried again (retryImport)
    retryImport(() => import('./data/dayKit')).then(setKit).catch(() => { /* the panel keeps saying it is loading */ });
  }, [tab, kit]);
  const dayScene = useMemo(() => (kit && vt && day && tab === 'day' && !sel ? kit.buildScene(vt, t, day, vt.dayParams) : null), [kit, vt, t, day, tab, sel]);
  useEffect(() => { (window as unknown as { __atlasDayScene: unknown }).__atlasDayScene = dayScene; }, [dayScene]);
  const [follow, setFollow] = useState<string | null>(null);
  const onFollow = useCallback((id: string | null, why?: string) => {
    setFollow(prev => {
      if (id && dayScene) {
        const r = dayScene.runs.find(x => x.id === id);
        if (r && kit) setDaySaid(`Following ${kit.kindWord[r.kind].toLowerCase()} ${r.label}. Press Escape or Stop following to leave.`);
        setMapNote(null);
      } else if (prev) {
        setDaySaid(why === 'gone' ? 'The followed vehicle has left the map; following stopped.' : 'Stopped following.');
        // a vehicle that runs off the map ends following with a visible notice; the map goes back to where it was (A2)
        if (why === 'gone') {
          const r = dayScene?.runs.find(x => x.id === prev);
          setMapNote(`${r && kit ? `${kit.kindWord[r.kind]} ${r.label}` : 'The followed vehicle'} has run off the edge of the map, so following stopped. The map is back where it was before following.`);
        }
      }
      return id;
    });
  }, [dayScene, kit]);
  useEffect(() => { if (!dayScene) { setFollow(null); setMapNote(null); } }, [dayScene]);
  useEffect(() => {
    if (!follow) return;
    const k = (e: KeyboardEvent) => { if (e.key === 'Escape') { e.preventDefault(); onFollow(null); } };
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [follow, onFollow]);
  // the clock, for screen readers: while playing only when a train arrives or departs; when stopped, once it settles
  useEffect(() => {
    if (tab !== 'day' || !day) return;
    const now = depotsAt(day, ck);
    const say = (stands: boolean) => now.flatMap(dp => dp.trains.filter(x => stands || x.act !== 'stands').map(x => `${trainLabel(x.tr)} ${x.act === 'stands' ? 'standing' : x.act}, ${dp.station}`));
    if (dayPlaying) { const m = say(false); if (m.length) setDaySaid(`${fmtClock(ck)}: ${m.join('; ')}`); return; }
    const id = window.setTimeout(() => { const m = say(true); setDaySaid(`Clock ${fmtClock(ck)}. ${m.length ? m.join('; ') : 'No train at a depot.'}`); }, 600);
    return () => clearTimeout(id);
  }, [ck, dayPlaying, tab, day]);
  // Escape clears a selection, unless a dialog, the viewpoint card, the timeline or follow mode has it
  useEffect(() => {
    if (!sel) return;
    const k = (e: KeyboardEvent) => {
      if (e.key !== 'Escape' || e.defaultPrevented || follow || vp || model || tlOpen || document.querySelector('[role=dialog], .about-back')) return;
      e.preventDefault(); clearSel();
    };
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [sel, follow, vp, model, tlOpen, clearSel]);
  const dayMarks = useMemo<DayMark[] | null>(() => {
    if (!view || !day || tab !== 'day' || sel) return null;
    return depotsAt(day, ck).flatMap(dp => {
      const p = dp.place ? view.places[dp.place] : null;
      if (!p || p.lat == null || p.lon == null) return [];
      const kinds = [...new Set(dp.trains.map(x => (x.act === 'arrives and departs' ? 'departs' : x.act)))];
      return [{ id: p.id, lon: p.lon, lat: p.lat, name: p.name, kind: kinds.length === 1 ? kinds[0] : 'mixed',
        label: dp.trains.map(x => `No. ${x.tr.sv.train} ${x.act === 'stands' ? 'standing' : x.act === 'arrives' ? 'arr' : x.act === 'departs' ? 'dep' : 'arr/dep'}`).join(' · ') } as DayMark];
    });
  }, [view, day, tab, sel, ck]);


  // the date, for screen readers: announced once the slider settles (and not on every step while playing)
  useEffect(() => {
    if (playing) return;
    const id = window.setTimeout(() => setSaid(`Date: ${MO[t % 12]} ${Math.floor(t / 12)}`), 600);
    return () => clearTimeout(id);
  }, [t, playing]);

  useEffect(() => {
    if (!playing) return;
    // with reduced motion the map changes a year at a time, slowly, instead of a quarter at a time several times a second
    const [step, ms] = reducedMotion() ? [12, 1500] : [3, 180];
    timer.current = window.setInterval(() => {
      setSel(null);
      setT(x => { if (x + step > T1) { setPlaying(false); return T1; } return x + step; });
    }, ms);
    return () => { if (timer.current) clearInterval(timer.current); };
  }, [playing]);

  const select = useCallback((id: string, fit = false) => {
    if (!view) return;
    if (storyRef.current) { setPeek(true); setTlOpen(false); }   // in a story: the record's own panel, with a way back
    if (!selRef.current) pushSel.current = true;
    if (view.routes[id]) { setSel(id); if (fit) setFitKey(k => k + 1); return; }
    const o = view.segs[id] ?? view.places[id];
    if (!o) return;
    setSel(id);
    setT(x => intoLife(x, o));
    if (fit) setFitKey(k => k + 1);
  }, [view]);

  const chooseRide = useCallback((id: string) => {
    if (!view?.routes[id]) return;
    setRideRoute(id); setRideStep(0); setSel(null);
    setT(view.routes[id].snap);           // ride on the date of the route's source, so the route and its track are drawn
  }, [view]);
  const rideSeg = useMemo(() => {
    if (!vt || tab !== 'ride' || sel || !rideRoute) return null;
    const st = rideSteps(vt, rideRoute);
    return st[Math.max(0, Math.min(rideStep, st.length - 1))]?.seg ?? null;
  }, [vt, tab, sel, rideRoute, rideStep]);
  // a ride deep link draws the route on its source date unless the link names another date
  useEffect(() => { if (view && rideInit && init.t == null && view.routes[rideInit]) setT(view.routes[rideInit].snap); }, [view, rideInit, init.t]);

  const openVp = useCallback((id: string) => {
    const p = view?.photos.find(x => x.id === id);
    if (!p) return;
    vpOpener.current = document.activeElement instanceof HTMLElement && document.activeElement !== document.body ? document.activeElement : null;
    setPlaying(false);
    if (!vpBack.current) vpBack.current = { t: tNow.current, pos: posNow.current };
    // move the date into the photograph's years so its pin is drawn
    setT(x => (x < p.a * 12 || x > p.b * 12 + 11 ? Math.min(Math.max((p.a + 5) * 12 + 6, T0), T1) : x));
    setVp(id);
  }, [view]);
  const closeVp = useCallback(() => {
    setVp(null);
    // back to the date and the map position from before the viewpoint (third visual review, A9)
    const b = vpBack.current; vpBack.current = null;
    if (b) { setT(b.t); if (b.pos) setJump({ ...b.pos }); }
    const o = vpOpener.current; vpOpener.current = null;
    if (o && document.contains(o) && o.offsetParent) o.focus(); else (document.querySelector('#vp-list summary') as HTMLElement | null)?.focus();
  }, []);

  // a photo named in the link opens its viewpoint (B32); one without a camera position leaves the map at the link's date
  useEffect(() => { if (view && vpAsk) { if (view.photos.some(p => p.id === vpAsk)) openVp(vpAsk); setVpAsk(null); } }, [view, vpAsk, openVp]);
  // a ride link's step past the last step is written back as the last step (third visual review, A17)
  useEffect(() => {
    if (!view || !rideRoute) return;
    const n = rideSteps(view, rideRoute).length;
    if (n && rideStep > n - 1) setRideStep(n - 1);
  }, [view, rideRoute, rideStep]);
  // ---- guided stories (GOAL-5 B1) ----
  const S: Story | null = view && story ? rawAtlas?.stories?.[story.id] ?? null : null;
  const stepI = S && story ? Math.max(0, Math.min(story.step, S.steps.length - 1)) : 0;
  /** Set the views to a step: date, view, selection, framing, Day clock, ridden route. */
  const applyStep = useCallback((s: Story, i: number) => {
    const st = s.steps[i];
    setStoryApplied(`${s.id}#${i}`);
    setPlaying(false); setDayPlaying(false); setVp(null); vpBack.current = null; setPeek(false); setModel(null); setFollow(null);
    setT(Math.max(T0, Math.min(T1, stepMonth(st.date))));
    setTlOpen(st.view === 'timeline');
    if (st.view === 'timeline') setTl({ ...TL0, id: `year:${st.date.slice(0, 4)}` });
    setTab(st.view === 'day' ? 'day' : st.view === 'ride' ? 'ride' : st.view === 'routes' ? 'routes' : 'events');
    if (st.view === 'routes') setRouteMode('map');
    if (st.view === 'ride' && st.route) { setRideRoute(st.route); setRideStep(0); }
    const own = st.view === 'day' || st.view === 'ride' || st.view === 'timeline' ? null : st.sel;
    setSel(own);
    setStoryMark(st.view === 'day' ? st.sel : null);
    if (st.view === 'day') setClock(readHHMM(st.t) ?? null);
    // the map eases to the step's framing; with reduced motion it jumps (MapView)
    if (st.at) { const p = { lon: st.at[0], lat: st.at[1], zoom: st.at[2] }; setPos(p); setJump({ ...p, ms: 900 }); }
    else if (own) setFitKey(k => k + 1);
  }, []);
  useEffect(() => {
    if (!view || !story) return;
    const s = rawAtlas?.stories?.[story.id];
    if (!s || !s.steps.length) { setStory(null); return; }   // an unknown story: the map at the link's date
    const i = Math.max(0, Math.min(story.step, s.steps.length - 1));
    if (i !== story.step) { setStory({ id: story.id, step: i }); return; }
    applyStep(s, i);
  }, [view, story?.id, story?.step, applyStep]);
  const goStep = useCallback((i: number) => { const s = storyRef.current; if (s) setStory({ id: s.id, step: i }); }, []);
  /** Back from a cited record's panel to the step as the story set it. */
  const storyBack = useCallback(() => {
    const s = storyRef.current, x = s ? rawAtlas?.stories?.[s.id] : null;
    if (!s || !x) return;
    applyStep(x, Math.max(0, Math.min(s.step, x.steps.length - 1)));
    requestAnimationFrame(() => (document.querySelector('.story .story-title') as HTMLElement | null)?.focus());
  }, [applyStep]);
  /** "Leave the story": the map at the same date, in a history entry of its own. */
  const leaveStory = useCallback(() => {
    pushNav.current = true;
    setStory(null); setPeek(false); setStoryMark(null); setTlOpen(false); setTab('events'); setSel(null);
    requestAnimationFrame(() => (document.querySelector('#side h2') as HTMLElement | null)?.focus());
  }, []);
  // next and previous by keyboard: the arrow keys, unless a control that uses them has the focus (the map, the
  // slider, text fields, tabs, menus) or a dialog is open
  useEffect(() => {
    if (!S) return;
    const k = (e: KeyboardEvent) => {
      if ((e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (document.querySelector('[role=dialog], .about-back')) return;
      const el = e.target instanceof HTMLElement ? e.target : null;
      if (el && el.closest('input, textarea, select, [contenteditable=true], [role=slider], [role=tab], [role=tablist], [role=menu], [role=listbox], .maplibregl-canvas-container, .tl-hist')) return;
      const i = stepI + (e.key === 'ArrowRight' ? 1 : -1);
      if (i < 0 || i >= S.steps.length) return;
      e.preventDefault(); goStep(i);
    };
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [S, stepI, goStep]);
  // a story link opens at its step's framing (the map is built at that position, not fitted to the network first)
  const storyInitPos = useMemo<MapPos | null>(() => {
    if (!view || !init.story) return null;
    const s = rawAtlas?.stories?.[init.story.id], st = s?.steps[Math.min(init.story.step, s.steps.length - 1)];
    return st?.at ? { lon: st.at[0], lat: st.at[1], zoom: st.at[2] } : null;
  }, [view]);
  const storyFloat = !!S && S.steps[stepI].view === 'timeline' && tlOpen;

  // GOAL-5 A5: a document title per view (the browser tab, history and screen readers name the view and the date)
  useEffect(() => {
    if (!view) return;
    if (S && !peek) { document.title = `${S.title}, step ${stepI + 1} of ${S.steps.length}: ${S.steps[stepI].heading} · Colorado Springs Passenger Rail Atlas`; return; }
    const when = `${MO[t % 12]} ${yearOf(t)}`;
    const named = sel ? (view.segs[sel]?.name ?? view.places[sel]?.name ?? view.routes[sel]?.name ?? null) : null;
    const part = tlOpen ? 'Timeline, 1871–1971'
      : named ? `${named}, ${when}`
      : tab === 'data' ? `Data and charts, ${yearOf(t)}`
      : tab === 'routes' ? `Routes as operated, ${when}`
      : tab === 'ride' ? 'Ride the line' + (rideRoute && view.routes[rideRoute] ? `: ${view.routes[rideRoute].name}` : '')
      : tab === 'field' ? 'What ran here'
      : tab === 'day' ? `A day at the depot, ${when}`
      : `Map, ${when}`;
    document.title = `${part} · Colorado Springs Passenger Rail Atlas`;
  }, [view, t, sel, tab, tlOpen, rideRoute, S, stepI, peek]);
  // the app's view state, read by the browser tests (tests/story_checks.py checks each story step against it)
  useEffect(() => {
    (window as unknown as { __atlasState: unknown }).__atlasState = { t, tab, sel, mark: storyMark, tlOpen, base, clock: tab === 'day' ? ck : null,
      rideRoute: tab === 'ride' ? rideRoute : null, story: S ? { id: S.id, step: stepI } : null, applied: storyApplied, peek, dayScene: !!dayScene };
  });
  if (err) return <p className="meta" style={{ padding: 20 }}>Could not load the atlas data: {err}</p>;
  if (!view) return <p className="meta" style={{ padding: 20 }}>Loading the atlas…</p>;

  function nearestSnapshotOf(m: number) { return nearestSnapshot(view as View, m)?.snapshot ?? null; }
  const y = yearOf(t);
  // visual review 2, A16: in Routes and Ride the map draws route colours, so the header legend says so
  const routeColours = (tab === 'routes' && !!(sel && view.routes[sel] ? sel : nearestSnapshotOf(t))) || (tab === 'ride' && !!rideRoute && !sel);
  const label = (hasMonthlyEvents(view, y) ? MO[t % 12] + ' ' : '') + y;
  const goodOn = sel ? (view.segs[sel]?.name ?? view.places[sel]?.name ?? view.routes[sel]?.name ?? null) : null;
  return (<>
    {tlOpen && <Suspense fallback={<div id="tl" className="tl"><p className="meta" style={{ padding: 20 }} role="status">Loading the timeline…</p></div>}>
      <Timeline view={view} state={tl} onState={onTl} keepFocus={!!S} mapPane={!storyFloat} onMap={() => {
        // back to the map in a history entry of its own; focus goes to the header's Map link, not the page (B11, B31)
        pushNav.current = true; setTlOpen(false);
        requestAnimationFrame(() => (document.querySelector('#app nav.views a[aria-current]') as HTMLElement | null)?.focus());
      }} /></Suspense>}
    {storyFloat && S && <StoryCard view={view} story={S} step={stepI} onStep={goStep} onLeave={leaveStory} onOpen={id => select(id, true)} onLink={id => select(id, true)} float focusKey={storyFocus} />}
    <AboutHost />
    <StoriesHost />
    <div id="app" className={[sheetOpen ? 'sheet-open' : '', vp ? 'vp-open' : ''].join(' ').trim() || undefined}
      style={tlOpen ? { visibility: 'hidden' } : undefined} aria-hidden={tlOpen || undefined}>
      <header>
        <div className="band">
          <div className="band-title">
            <h1>Colorado Springs passenger rail atlas<small>Streetcars, steam, cog and incline · 1871–1971</small></h1>
            <div className="band-links">
              <nav className="views" aria-label="Views"><a href="#view=map" aria-current="page" onClick={e => e.preventDefault()}>Map</a><a href="#view=timeline" onClick={e => {
                // the timeline opens at the map's year, in its own history entry (third visual review, B31)
                // (from a story, the timeline is a view of its own: the story is left)
                e.preventDefault(); pushNav.current = true; if (storyRef.current) { setStory(null); setPeek(false); setStoryMark(null); }
                setTl(x => ({ ...x, id: `year:${y}` })); setTlOpen(true); }}>Timeline</a></nav>
              <StoriesButton />
              <AboutButton />
            </div>
          </div>
          <div className="ctl">
            <label>Base <select id="base" aria-label="Base layer" value={base} onChange={e => setBase(e.target.value as Base)}>
              <option value="roads">Modern streets</option><option value="topo">{view.layers.topo.length ? `USGS topo ${topoEdition(nearestTopo(view, t))} (nearest edition)` : 'USGS topo (nearest edition)'}</option><option value="sanborn">Sanborn 1907 sheets</option>
            </select></label>
            {routeColours
              ? <span className="leg" id="leg-routes"><i className="rt" />lines in route colours (key in the panel); other track faded</span>
              : <><span className="leg"><i />streetcar</span><span className="leg"><i className="s" />steam</span><span className="leg"><i className="cog" />cog, incline</span></>}
            <span className="leg"><i className="d" />low confidence</span>{base === 'sanborn' && view.layers.sanborn_track?.features.length ? <span className="leg" id="leg-sanborn-track" title="Track as drawn on the Sanborn sheets (railroad yards, spurs, the car-house lead): dated only by the sheet's edition, so shown on the Sanborn base and not on the time map; hover a track for its sheet"><i className="st" />Sanborn track</span> : null}<span className="leg" title="Modern streets appear from the year their subdivision plat was recorded (City of Colorado Springs records). A plat is a street on paper, not always built yet. Dashed streets have no plat date and show in every year."><i className="r" />street (from plat year)</span><span className="leg" title="The line continues, but its route here is not known or not drawn; hover the marker for the reason"><i className="o" />line not drawn beyond</span><span className="leg"><i className="pl" />place</span><span className="leg"><i className="ph" />photo</span>
          </div>
          <div className="serial">
            <div id="yr" aria-hidden="true">{label}</div>
            {goodOn && <div id="good" title={goodOn}>Good on <b>{goodOn}</b></div>}
          </div>
        </div>
        <div id="date-live" className="sr-only" role="status" aria-live="polite">{said}</div>
      </header>
      <MapView view={view} t={t} base={base} sel={sel ?? storyMark} fitKey={fitKey} initialPos={init.at ?? storyInitPos} jump={jump}
        onSelect={id => select(id)} onMove={setPos} onEmpty={sel ? clearSel : undefined}
        onModel={id => { if (FEATURES.models) setModel(id); else { const p = view.models.find(m => m.id === id)?.subjects.find(s => view.places[s]); if (p) select(p); } }}
        routesSnap={tab === 'routes' ? (sel && view.routes[sel] ? view.routes[sel].snapshot : nearestSnapshotOf(t)) : tab === 'ride' && rideRoute && !sel ? view.routes[rideRoute]?.snapshot ?? null : null}
        rideRoute={tab === 'ride' && !sel ? rideRoute : null} focusSeg={rideSeg}
        here={tab === 'field' && here ? [here.lon, here.lat] : null} picking={tab === 'field' && picking}
        onPick={(lat, lon) => { setHere({ lat, lon, source: 'map' }); setPicking(false); }}
        onFail={() => { if (new URLSearchParams(location.search).get('nofallback') === null) setTimeout(() => location.replace('atlas-leaflet.html' + legacyHash()), 1200); }}
        viewpoint={vp ? view.photos.find(p => p.id === vp) ?? null : null} onViewpoint={openVp} dayMarks={dayMarks}
        day={dayScene && kit ? { kit, scene: dayScene, clock: clockF, animate: dayPlaying && !reducedMotion(), minute: ck, follow, onFollow } : null}
        notes={mapNote ? <p className="map-note" id="follow-gone" role="status">{mapNote} <button type="button" className="lnk" onClick={() => setMapNote(null)}>Close this notice</button></p> : null}
        legend={dayScene && kit ? <kit.DayLegend scene={dayScene} follow={follow ? dayScene.runs.find(r => r.id === follow)?.label ?? null : null} onStop={() => onFollow(null)} /> : null}>
        <ViewpointList photos={view.photos} onPick={openVp} />
        {vp && view.photos.find(p => p.id === vp) && <ViewpointCard photo={view.photos.find(p => p.id === vp)!} onClose={closeVp} outside={outsideWords(view, view.photos.find(p => p.id === vp)!)} />}
      </MapView>
      <div id="sheet" className={sheetOpen ? 'open' : ''}>
      <button id="sheet-handle" aria-expanded={sheetOpen} aria-controls="side" onClick={() => setSheetOpen(o => !o)}>{sheetOpen ? 'Show more map' : 'Show more of the panel'}</button>
      {S && !peek && !storyFloat ? <StoryCard view={view} story={S} step={stepI} onStep={goStep} onLeave={leaveStory} onOpen={id => select(id, true)} onLink={id => select(id, true)} focusKey={storyFocus} /> :
      <Panel view={vt ?? view} t={t} sel={sel} tab={tab} scope={scope}
        onTab={x => { setTab(x); setSel(null); }} onScope={setScope}
        onLink={id => select(id, true)} onBack={S && peek ? storyBack : () => setSel(null)} backTo={S && peek ? 'the story' : undefined} onModel={setModel}
        routeMode={routeMode} onRouteMode={setRouteMode}
        ride={{ route: rideRoute, step: rideStep, onRoute: chooseRide, onStep: setRideStep }}
        field={{ here, picking, onPicking: setPicking, onHere: setHere }}
        day={{ d: day, clock: ck, playing: dayPlaying, said: daySaid, onClock: c => { clockF.current = c; setClock(c); },
          kit, scene: dayScene, speed: daySpeed, onSpeed: setDaySpeed, follow, onFollow,
          onPlay: () => {
            setPlaying(false);
            // at the end of the day (or, stepping, past the last printed time) play starts again from midnight
            if (!dayPlaying && day && (ck >= DAY_MIN - 1 || (reducedMotion() && ck >= Math.max(...printedMinutes(day))))) setClock(0);
            setDayPlaying(p => !p);
          } }} />}
      </div>
      <div className="punch">
        <button className="b" id="play" aria-pressed={playing} title="Play through time" onClick={() => setPlaying(p => !p)}>{playing ? 'Pause' : 'Play'}</button>
        <div className="strip">
          {DECADES.map(d => {
            const a = Math.max(d * 12, T0), b = Math.min(d * 12 + 119, T1);
            return <div key={d} className={'dec' + (y >= d && y < d + 10 ? ' on' : '')} aria-hidden="true"
              style={{ left: `${(a - T0) / (T1 - T0 + 1) * 100}%`, width: `${(b - a + 1) / (T1 - T0 + 1) * 100}%` }}><span className="dl">{d === 1870 ? <>'71<span className="full">–79</span></> : d === 1970 ? <span className="full">'70</span> : `${d}s`}</span>{d !== 1970 && <i />}</div>;
          })}
          <input id="sl" type="range" min={T0} max={T1} step={1} value={t} aria-label="Date (month steps; Page Up and Page Down move a year)"
            aria-valuetext={`${MO[t % 12]} ${y}`} onChange={e => setT(Number(e.target.value))}
            onKeyDown={e => { if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); setT(x => Math.max(T0, Math.min(T1, x + (e.key === 'PageUp' ? 12 : -12)))); } }} />
        </div>
      </div>
      {FEATURES.models && model && <Suspense fallback={<div className="modal"><p className="meta" role="status">Loading the 3D viewer…</p></div>}><ModelViewer models={view.models} id={model} onPick={setModel} onClose={() => setModel(null)} /></Suspense>}
    </div>
  </>);
}
