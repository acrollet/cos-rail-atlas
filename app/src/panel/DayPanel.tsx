import { useState, type ReactNode } from 'react';
import type { View } from '../data/load';
import { DAY_MIN, depotsAt, fmtClock, nextPrinted, printedMinutes, trainLabel, type Act, type DayTable, type DayTrain } from '../data/day';
import { vehiclesAt, kindWord, type DayScene, type VKind } from '../data/dayscene';

const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const ACT_WORD: Record<Act, string> = { arrives: 'arrives', stands: 'standing', departs: 'departs', 'arrives and departs': 'arrives and departs' };
const SPEEDS = [1, 5, 15];
const reduced = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;

const printed = (tr: DayTrain) => [tr.sv.arr ? `arr ${tr.sv.arr}` : '', tr.sv.dep ? `dep ${tr.sv.dep}` : ''].filter(Boolean).join(', ');
const whither = (tr: DayTrain) => [tr.sv.direction, tr.sv.destination && !tr.sv.direction.includes(tr.sv.destination) ? `to ${tr.sv.destination}` : ''].filter(Boolean).join(' ');
const isEv = (b: string) => /^(evidenced|derived)/i.test(b);

/** A small drawing of each kind of vehicle, as on the map, for the legend. */
export function VehicleIcon({ kind, color = '#a8321d' }: { kind: VKind; color?: string }) {
  const ink = '#231f1c';
  return (
    <svg className="veh-ico" width="34" height="12" viewBox="0 0 34 12" aria-hidden="true">
      {kind === 'streetcar' && <><rect x="8" y="2.5" width="20" height="7" rx="2" fill={color} stroke={ink} strokeWidth="1.2" /><line x1="15" y1="6" x2="4" y2="4.6" stroke={ink} strokeWidth="1.2" /><circle cx="4" cy="4.6" r="1.4" fill={ink} /></>}
      {kind === 'steam' && <><circle cx="4" cy="4" r="2.6" fill="rgba(90,84,80,.35)" /><rect x="1" y="2.5" width="14" height="7" rx="1" fill="#24467a" stroke={ink} /><rect x="16" y="2.5" width="6" height="7" fill="#3a2e29" /><rect x="23" y="2.5" width="10" height="7" rx="1" fill={ink} stroke="#fff6f0" /></>}
      {kind === 'motor' && <rect x="6" y="2.5" width="22" height="7" rx="3.5" fill="#7a5146" stroke={ink} strokeWidth="1.2" />}
      {kind === 'cog' && <><rect x="5" y="2.5" width="10" height="7" fill={ink} /><rect x="16" y="2.5" width="13" height="7" rx="1.5" fill="#9e1c24" stroke={ink} /></>}
      {kind === 'incline' && <><line x1="4" y1="6" x2="13" y2="6" stroke={ink} /><rect x="13" y="2" width="9" height="8" rx="1.5" fill="#5b3a30" stroke={ink} /></>}
    </svg>
  );
}

/** The map's key for the day view: which marks are illustrative and what each vehicle looks like; while a vehicle is
 *  followed, how to stop. Shown whenever vehicles are drawn. */
export function DayLegend({ scene, follow, onStop }: { scene: DayScene; follow: string | null; onStop: () => void }) {
  const kinds = [...new Set(scene.runs.map(r => r.kind))] as VKind[];
  const trains = scene.runs.some(r => r.svc && r.path.len > 0);
  const routeCols = [...new Set(scene.runs.filter(r => r.kind === 'streetcar').map(r => r.color))];
  if (!kinds.length) return null;
  return (
    <div id="day-legend" className="day-legend">
      {scene.illustrativeStreetcars && <p id="leg-illus"><b>Streetcar positions are illustrative:</b> <span className="leg-long">routes are from {scene.snapshot?.source ?? 'the route snapshot'}; {scene.streetcarTiming === 'all' ? 'departure times are from the printed timetable (see below), and positions between the ends are assumed.' : scene.streetcarTiming === 'some' ? 'timing is printed for some routes and assumed for the rest (see below).' : 'timing is assumed.'}</span><span className="leg-short">{scene.streetcarTiming === 'all' ? 'times printed, positions assumed.' : scene.streetcarTiming === 'some' ? 'timing partly assumed.' : 'timing is assumed.'}</span></p>}
      {trains && <p id="leg-trains" className="leg-long"><b>Trains</b> are at their depot at the printed minute; between the depot and the edge of the map they run at an assumed speed.</p>}
      <ul className="leg-kinds">{kinds.map(k => k === 'streetcar'
        // streetcars are drawn in their route's colour (as in the Routes view), so the key shows those colours
        ? <li key={k} id="leg-streetcar"><VehicleIcon kind={k} color={routeCols[0]} /><span>{kindWord[k]}<span className="leg-long">, in its route's colour</span><span className="leg-short"> (route colour)</span></span>
            <span className="leg-cols" aria-hidden="true">{routeCols.map(c => <span key={c} className="leg-dot" style={{ background: c }} />)}</span></li>
        : <li key={k}><VehicleIcon kind={k} />{kindWord[k]}</li>)}</ul>
      {follow && <p className="leg-follow">Following <b>{follow}</b> <button type="button" className="b" id="day-legend-stop" onClick={onStop}>Stop following (Esc)</button></p>}
    </div>
  );
}

interface Props {
  view: View; t: number; d: DayTable | null; clock: number; playing: boolean; said: string;
  onClock: (m: number) => void; onPlay: () => void; onLink: (id: string) => void; tabs: ReactNode;
  scene: DayScene | null; speed: number; onSpeed: (s: number) => void; follow: string | null; onFollow: (id: string | null) => void;
}

/** A day at the depot: the trains of the nearest timetable, at their depots at the printed minutes and on their lines in
 *  between, and illustrative streetcars on the routes of the nearest route snapshot. */
export function DayPanel({ view, t, d, clock, playing, said, onClock, onPlay, onLink, tabs, scene, speed, onSpeed, follow, onFollow }: Props) {
  const y = Math.floor(t / 12);
  const [pick, setPick] = useState('');
  if (!d || !d.trains.length) return (
    <aside id="side" aria-label="Details"><h2>{y}</h2>{tabs}<div role="tabpanel" id="tabpanel" aria-labelledby="tab-day">
      <p className="meta">No timetable with printed depot times is in the collection.</p></div></aside>
  );
  const now = depotsAt(d, clock);
  const gap = Math.round(Math.abs(d.t - t) / 12);
  const nx = nextPrinted(d, clock, 1), pv = nextPrinted(d, clock, -1);
  const placed = (id: string | null) => !!id && view.places[id]?.lat != null && view.places[id]?.lon != null;
  const all = printedMinutes(d).map(m => ({ m, rows: d.trains.flatMap(tr => (tr.arr === m || tr.dep === m) ? [{ tr, act: (tr.arr === m && tr.dep === m ? 'arrives and departs' : tr.arr === m ? 'arrives' : 'departs') as Act }] : []) }));
  const unplaced = [...new Set(d.trains.filter(tr => !placed(tr.sv.place)).map(tr => tr.sv.station))];
  // what can be followed now: each train on the map, and a car on each streetcar route (the first one under way)
  const onMap = scene ? vehiclesAt(scene, clock) : [];
  const choices: { id: string; label: string }[] = [];
  for (const v of onMap) if (v.svc && v.path.len > 0) choices.push({ id: v.id, label: `${kindWord[v.kind]} ${v.label}` });
  const seen = new Set<string>();
  for (const v of onMap) if (!v.svc && !seen.has(v.group) && !v.resting) { seen.add(v.group); choices.push({ id: v.id, label: `A car on ${v.label.replace(/, car leaving.*$/, '')}` }); }
  const chosen = choices.find(c => c.id === pick)?.id ?? choices[0]?.id ?? '';
  const followed = follow && scene ? scene.runs.find(r => r.id === follow) : null;
  const sc = scene?.routes.filter(r => r.runKm > 0) ?? [];
  const rm = reduced();
  return (
    <aside id="side" aria-label="Details">
      <h2>A day at the depot</h2>{tabs}
      <div role="tabpanel" id="tabpanel" aria-labelledby="tab-day">
        <div className="day-clock">
          <div id="day-time" aria-hidden="true">{fmtClock(clock)}</div>
          <button className="b" id="day-play" aria-pressed={playing} onClick={onPlay}>{playing ? 'Pause the day' : 'Play the day'}</button>
        </div>
        <div className="day-speed" role="group" aria-label="Play speed">
          <span className="meta" aria-hidden="true">Speed</span>
          {SPEEDS.map(s => <button key={s} type="button" className="b" id={`day-speed-${s}`} aria-pressed={speed === s} onClick={() => onSpeed(s)}>{s} min/s<span className="sr-only"> (clock minutes a second)</span></button>)}
        </div>
        {rm && <p className="meta" id="day-rm">Reduced motion is on: play steps from one printed time to the next, and vehicles are shown where they stand at each step.</p>}
        <input id="day-clock" type="range" min={0} max={DAY_MIN - 1} step={1} value={clock}
          aria-label="Clock (minute steps; Page Up and Page Down move an hour)" aria-valuetext={fmtClock(clock)}
          onChange={e => onClock(Number(e.target.value))}
          onKeyDown={e => { if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); onClock((clock + (e.key === 'PageUp' ? 60 : -60) + DAY_MIN) % DAY_MIN); } }} />
        <div className="day-nav">
          <button className="b" id="day-prev" disabled={pv == null} onClick={() => pv != null && onClock(pv)}><span className="dn">Earlier</span> {pv != null ? fmtClock(pv) : ''}<span className="sr-only">, previous printed time</span></button>
          <button className="b" id="day-next" disabled={nx == null} onClick={() => nx != null && onClock(nx)}><span className="dn">Later</span> {nx != null ? fmtClock(nx) : ''}<span className="sr-only">, next printed time</span></button>
        </div>
        <div id="day-live" className="sr-only" role="status" aria-live="polite">{said}</div>
        <p className="note" id="day-note">
          <b>Printed depot times are exact:</b> each train is at its depot at the minute the timetable prints. Away from the
          depot it runs on its own line, in its printed direction, at an assumed speed: the timetables give no times between
          depots, so those positions are illustrative.{' '}
          {sc.length
            ? <><b>Streetcars are illustrative.</b> Their routes are from {scene?.snapshot?.source ?? 'the route snapshot'}; no streetcar schedule is known, so the headway, speed and hours are assumed except where a source is cited below.</>
            : <>No streetcars are shown: no streetcar route snapshot is in service within ten years of this date.</>}
        </p>
        <p className="meta" id="day-source">Timetable nearest to {MO[t % 12]} {y}: <b>{d.url ? <a href={d.url} target="_blank" rel="noopener">{d.name}</a> : d.name}</b>{gap ? `, ${gap} year${gap > 1 ? 's' : ''} from the slider date` : ''}. Times as printed, a.m. and p.m. as printed.</p>
        {gap > 10 && <p className="note" id="day-gap"><b>No timetable within ten years of {y}.</b> The trains run to the nearest dated timetable in the collection, {d.name}, {gap} years away; they are not the trains of {y}. The rule is the same for every date: the nearest timetable, never one made up between two.</p>}
        <div className="day-follow">
          {followed
            ? <><p className="meta">Following <b>{followed.label}</b>. The map keeps it in view; dragging the map or Esc also stops.</p>
                <button type="button" className="b" id="day-unfollow" onClick={() => onFollow(null)}>Stop following</button></>
            : <><label htmlFor="day-follow-pick" className="meta">Follow a vehicle</label>
                <div className="day-follow-row">
                  <select id="day-follow-pick" value={chosen} onChange={e => setPick(e.target.value)} disabled={!choices.length}>
                    {choices.length ? choices.map(c => <option key={c.id} value={c.id}>{c.label}</option>) : <option value="">None on the map at {fmtClock(clock)}</option>}
                  </select>
                  <button type="button" className="b" id="day-follow" disabled={!chosen} onClick={() => chosen && onFollow(chosen)}>Follow</button>
                </div></>}
        </div>
        <h3>At {fmtClock(clock)}</h3>
        <div id="day-now">
          {now.length ? now.map(dp => {
            const p = dp.place ? view.places[dp.place] : null;
            return (
              <div className="ev day-depot" key={dp.place ?? dp.station} data-place={dp.place ?? ''}>
                <b>{p ? <button className="lnk" onClick={() => onLink(p.id)}>{p.name}</button> : dp.station}</b>
                {!placed(dp.place) && <span className="meta"> · position not known, so not marked on the map</span>}
                <ul className="day-trains">{dp.trains.map(({ tr, act }) => (
                  <li key={tr.sv.id} data-train={tr.sv.id} data-act={act}>
                    <span className={`act act-${act.split(' ')[0]}`}>{ACT_WORD[act]}</span> <b>{trainLabel(tr)}</b>, {tr.sv.operator_name}: {whither(tr)}
                    <div className="meta">Printed: {printed(tr)}{tr.overnight ? ' (over midnight)' : ''}{tr.sv.days ? ` · ${tr.sv.days}` : ''} · {tr.sv.cite}{tr.sv.note ? ` · ${tr.sv.note}` : ''}{tr.sv.placeNote ? ` · printed at “${tr.sv.station}”: ${tr.sv.placeNote}` : ''}</div>
                  </li>))}
                </ul>
              </div>
            );
          }) : <p className="meta">No train is at a depot at this minute{nx != null ? <>. Next printed time: <button className="lnk" onClick={() => onClock(nx)}>{fmtClock(nx)}</button></> : ''}.</p>}
        </div>
        {scene && (
          <section id="day-known" aria-labelledby="day-known-h">
            <h3 id="day-known-h">What is known, what is assumed</h3>
            <p className="meta"><b>Known:</b> the printed depot times of {d.name}; {scene.trains.length ? `the line and direction of ${scene.trains.length} train${scene.trains.length > 1 ? 's' : ''} (from the timetable's printed origin and destination and the track model)` : 'no train line'}{sc.length ? `; the streetcar routes as operated (${scene.snapshot?.label ?? ''}: ${scene.snapshot?.source ?? ''})` : ''}{[...sc, ...scene.extras].some(r => r.params.some(p => isEv(p.basis))) ? '; the figures marked "source" below' : ''}.</p>
            <p className="meta"><b>Assumed:</b> every figure marked "assumed" below. Each vehicle's popup on the map lists what about it is evidenced and what is assumed.</p>
            <table className="board-t day-params"><thead><tr><th scope="col">Figure</th><th scope="col">Value</th><th scope="col">Basis</th></tr></thead>
              <tbody>
                {scene.trainParams.map(p => <tr key={'tr' + p.label}><td>Trains: {p.label}</td><td>{p.value}</td><td><span className={isEv(p.basis) ? 'ev-b' : 'as-b'}>{isEv(p.basis) ? 'source' : 'assumed'}</span> {p.basis.replace(/^(assumed|evidenced|derived):?\s*/i, '')}</td></tr>)}
                {[...sc, ...scene.extras].flatMap(r => r.params.map(p => <tr key={r.id + p.label} data-route={r.id}><td>{r.name}: {p.label}</td><td>{p.value}</td><td><span className={isEv(p.basis) ? 'ev-b' : 'as-b'}>{isEv(p.basis) ? 'source' : 'assumed'}</span> {p.basis.replace(/^(assumed|evidenced|derived):?\s*/i, '')}</td></tr>))}
              </tbody></table>
            {sc.some(r => r.pieces > 1) && <p className="meta" id="day-gaps">Where a route's track does not join in the model, cars run only on its longest joined part: {sc.filter(r => r.pieces > 1).map(r => `${r.name}, ${r.runKm.toFixed(1)} of ${r.routeKm.toFixed(1)} km`).join('; ')}.</p>}
            {scene.depotOnly.length > 0 && <p className="meta" id="day-depot-only">Shown at the depot only, not moved on a line: {scene.depotOnly.map(x => `${x.label} (${x.why})`).join('; ')}.</p>}
            <p className="meta" id="day-sun">Daylight on the map: sunrise {fmtClock(scene.sun.rise)}, sunset {fmtClock(scene.sun.set)}; {scene.sun.basis}.</p>
          </section>
        )}
        <details id="day-all">
          <summary>All printed times in this timetable ({all.length})</summary>
          <table className="board-t"><tbody>{all.map(({ m, rows }) => rows.map(({ tr, act }, i) => (
            <tr key={tr.sv.id + m}>{i === 0 && <td rowSpan={rows.length}><button className="lnk" onClick={() => onClock(m)}>{fmtClock(m)}</button></td>}
              <td style={{ textAlign: 'left' }}>{trainLabel(tr)} {act}, {tr.sv.station}</td><td style={{ textAlign: 'left' }}>{tr.sv.operator_name}</td></tr>
          )))}</tbody></table>
        </details>
        {unplaced.length > 0 && <p className="meta">Listed without a map mark (no position known): {unplaced.join('; ')}.</p>}
        {d.untimed.length > 0 && <p className="meta">Not on the clock (no time printed at the depot): {d.untimed.map(sv => `${sv.operator_name} ${sv.train}: ${sv.note || sv.direction}`).join('; ')}.</p>}
        <p className="meta">Source tables: {d.cites.join('; ')}.</p>
        {d.others.length > 0 && <p className="meta">Other timetables: {d.others.join('; ')}. Move the date slider nearer their dates to play them.</p>}
      </div>
    </aside>
  );
}
