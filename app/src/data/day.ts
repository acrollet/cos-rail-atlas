// "A day at the depot": the trains of one printed timetable on a 24-hour clock. Only depot times are used. Nothing is
// placed between depots: the timetables give no times for the stations between, and those stations are not placed on
// the drawn lines, so any position between depots would be invented.
import type { Service } from './types';
import { timetableT } from './derive';

export const DAY_MIN = 24 * 60;
/** 'No. 5 Scenic Limited' (moved here from panel/DayPanel.tsx so the main chunk does not load the Day code; GOAL-4 D4) */
export const trainLabel = (tr: DayTrain) => `No. ${tr.sv.train}${tr.sv.name ? ' ' + tr.sv.name : ''}`;

/** Minutes after midnight of a printed clock time ("10:40 AM", "9:05 PM", "12:00 N"); null if a.m./p.m. is not printed
 *  or the time cannot be read (no time is guessed). 12 AM is midnight, 12 PM and 12 N are noon. */
export function parseClock(s: string | null | undefined): number | null {
  const m = /^\s*(\d{1,2}):(\d{2})\s*(A|P|N|M)\.?\s*M?\.?\s*$/i.exec(s || '');
  if (!m) return null;
  const h = Number(m[1]), mi = Number(m[2]), k = m[3].toUpperCase();
  if (h < 1 || h > 12 || mi > 59) return null;
  if (k === 'N') return h === 12 ? 12 * 60 + mi : null;            // noon
  if (k === 'M') return h === 12 ? mi : null;                       // midnight
  return ((h % 12) + (k === 'P' ? 12 : 0)) * 60 + mi;
}

/** A clock minute in the timetables' own style: 10:40 AM. */
export function fmtClock(m: number): string {
  const h = Math.floor(m / 60), mi = m % 60;
  return `${h % 12 || 12}:${String(mi).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`;
}
/** HHMM, 24-hour, for the link. */
export const hhmm = (m: number) => String(Math.floor(m / 60)).padStart(2, '0') + String(m % 60).padStart(2, '0');
export function readHHMM(s: string | null): number | null {
  const m = /^(\d{2})(\d{2})$/.exec(s ?? '');
  if (!m || Number(m[1]) > 23 || Number(m[2]) > 59) return null;
  return Number(m[1]) * 60 + Number(m[2]);
}

export interface DayTrain { sv: Service; arr: number | null; dep: number | null; overnight: boolean }
export interface DayTable {
  name: string; url: string | null; t: number; cites: string[];
  trains: DayTrain[];          // with at least one readable printed time at the depot
  untimed: Service[];          // listed in the timetable with no readable time at the depot
  others: string[];            // other timetables in the collection
}

/** The timetable nearest to month t (the depot board's rule), with each train's printed depot times on the clock. */
export function dayTable(services: Service[], t: number): DayTable | null {
  const tables = new Map<string, Service[]>();
  for (const sv of services) (tables.get(sv.timetable) ?? tables.set(sv.timetable, []).get(sv.timetable)!).push(sv);
  if (!tables.size) return null;
  const tt = timetableT;
  const list = [...tables.values()];
  const near = list.reduce((a, b) => (Math.abs(tt(b) - t) < Math.abs(tt(a) - t) ? b : a));
  const trains: DayTrain[] = [], untimed: Service[] = [];
  for (const sv of near) {
    const arr = parseClock(sv.arr), dep = parseClock(sv.dep);
    if (arr == null && dep == null) { untimed.push(sv); continue; }
    // a train that arrives before midnight and leaves after it stands over midnight, as printed
    trains.push({ sv, arr, dep, overnight: arr != null && dep != null && dep < arr });
  }
  return { name: near[0].timetable, url: near[0].timetable_url, t: tt(near), cites: [...new Set(near.map(s => s.cite))],
    trains, untimed, others: list.filter(x => x !== near).map(x => x[0].timetable) };
}

export type Act = 'arrives' | 'stands' | 'departs' | 'arrives and departs';
/** What a train is doing at its depot at minute m, from its printed times only; standing needs both times printed. */
export function actAt(tr: DayTrain, m: number): Act | null {
  if (tr.arr === m && tr.dep === m) return 'arrives and departs';
  if (tr.arr === m) return 'arrives';
  if (tr.dep === m) return 'departs';
  if (tr.arr != null && tr.dep != null) {
    if (tr.overnight ? m > tr.arr || m < tr.dep : m > tr.arr && m < tr.dep) return 'stands';
  }
  return null;
}

/** Every printed minute in the table, sorted (for "next" and "previous" and the reduced-motion steps). */
export function printedMinutes(d: DayTable): number[] {
  return [...new Set(d.trains.flatMap(x => [x.arr, x.dep]).filter((x): x is number => x != null))].sort((a, b) => a - b);
}
export function nextPrinted(d: DayTable, m: number, dir: 1 | -1): number | null {
  const ms = printedMinutes(d);
  if (!ms.length) return null;
  if (dir > 0) return ms.find(x => x > m) ?? ms[0];
  return [...ms].reverse().find(x => x < m) ?? ms[ms.length - 1];
}

export interface DepotNow { place: string | null; station: string; trains: { tr: DayTrain; act: Act }[] }
/** Depots with a train arriving, standing or departing at minute m, in the order of the timetable. */
export function depotsAt(d: DayTable, m: number): DepotNow[] {
  const out = new Map<string, DepotNow>();
  for (const tr of d.trains) {
    const act = actAt(tr, m);
    if (!act) continue;
    const k = tr.sv.place ?? 'station:' + tr.sv.station;
    (out.get(k) ?? out.set(k, { place: tr.sv.place, station: tr.sv.station, trains: [] }).get(k)!).trains.push({ tr, act });
  }
  return [...out.values()];
}
