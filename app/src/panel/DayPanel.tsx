import type { ReactNode } from 'react';
import type { View } from '../data/load';
import { DAY_MIN, depotsAt, fmtClock, nextPrinted, printedMinutes, type Act, type DayTable, type DayTrain } from '../data/day';

const MO = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const ACT_WORD: Record<Act, string> = { arrives: 'arrives', stands: 'standing', departs: 'departs', 'arrives and departs': 'arrives and departs' };

export const trainLabel = (tr: DayTrain) => `No. ${tr.sv.train}${tr.sv.name ? ' ' + tr.sv.name : ''}`;
const printed = (tr: DayTrain) => [tr.sv.arr ? `arr ${tr.sv.arr}` : '', tr.sv.dep ? `dep ${tr.sv.dep}` : ''].filter(Boolean).join(', ');
const whither = (tr: DayTrain) => [tr.sv.direction, tr.sv.destination && !tr.sv.direction.includes(tr.sv.destination) ? `to ${tr.sv.destination}` : ''].filter(Boolean).join(' ');

interface Props {
  view: View; t: number; d: DayTable | null; clock: number; playing: boolean; said: string;
  onClock: (m: number) => void; onPlay: () => void; onLink: (id: string) => void; tabs: ReactNode;
}

/** A day at the depot: the trains of the nearest timetable at their depots, minute by minute. */
export function DayPanel({ view, t, d, clock, playing, said, onClock, onPlay, onLink, tabs }: Props) {
  const y = Math.floor(t / 12);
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
  return (
    <aside id="side" aria-label="Details">
      <h2>A day at the depot</h2>{tabs}
      <div role="tabpanel" id="tabpanel" aria-labelledby="tab-day">
        <div className="day-clock">
          <div id="day-time" aria-hidden="true">{fmtClock(clock)}</div>
          <button className="b" id="day-play" aria-pressed={playing} onClick={onPlay}>{playing ? 'Pause the day' : 'Play the day'}</button>
        </div>
        <input id="day-clock" type="range" min={0} max={DAY_MIN - 1} step={1} value={clock}
          aria-label="Clock (minute steps; Page Up and Page Down move an hour)" aria-valuetext={fmtClock(clock)}
          onChange={e => onClock(Number(e.target.value))}
          onKeyDown={e => { if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); onClock((clock + (e.key === 'PageUp' ? 60 : -60) + DAY_MIN) % DAY_MIN); } }} />
        <div className="day-nav">
          <button className="b" id="day-prev" disabled={pv == null} onClick={() => pv != null && onClock(pv)}><span className="dn">Earlier</span> {pv != null ? fmtClock(pv) : ''}<span className="sr-only">, previous printed time</span></button>
          <button className="b" id="day-next" disabled={nx == null} onClick={() => nx != null && onClock(nx)}><span className="dn">Later</span> {nx != null ? fmtClock(nx) : ''}<span className="sr-only">, next printed time</span></button>
        </div>
        <div id="day-live" className="sr-only" role="status" aria-live="polite">{said}</div>
        <p className="note" id="day-note"><b>Only depot times are shown.</b> Trains appear at a depot when the timetable prints a time there: arriving, departing, and standing between the two when both are printed. They are not moved along the lines: the timetables give no times for the stations between, and those stations are not placed on the drawn lines, so any position between depots would be invented. Streetcars are not shown; no streetcar schedules have been found.</p>
        <p className="meta" id="day-source">Timetable nearest to {MO[t % 12]} {y}: <b>{d.url ? <a href={d.url} target="_blank" rel="noopener">{d.name}</a> : d.name}</b>{gap ? `, ${gap} year${gap > 1 ? 's' : ''} from the slider date` : ''}. Times as printed, a.m. and p.m. as printed.</p>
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
                    <div className="meta">Printed: {printed(tr)}{tr.overnight ? ' (over midnight)' : ''}{tr.sv.days ? ` · ${tr.sv.days}` : ''} · {tr.sv.cite}{tr.sv.note ? ` · ${tr.sv.note}` : ''}</div>
                  </li>))}
                </ul>
              </div>
            );
          }) : <p className="meta">No train is at a depot at this minute{nx != null ? <>. Next printed time: <button className="lnk" onClick={() => onClock(nx)}>{fmtClock(nx)}</button></> : ''}.</p>}
        </div>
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
