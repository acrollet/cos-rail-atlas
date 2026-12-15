import { Fragment, useState, type ReactNode } from 'react';
/** Optional text marker (the full timeline wraps search matches in <mark>); identity elsewhere. */
type Mark = (s: string) => ReactNode;
const plain: Mark = s => s;
import type { View } from '../data/load';
import { rightsShort, type EventView } from '../data/derive';
import { CorrectionLink, deepLink, monthParam } from '../correction';
import { CiteThis } from '../cite';

/* One event item for every list of events (Events tab, evidence panel, Ride): owner feedback 2026-12-13.
 * Date set apart and read as words; a plain headline with the subject first; a small type tag in words; "Where:" on one
 * line; the reader's text without research bookkeeping; one quiet source line with check status and confidence in
 * words; rights as a short phrase with the reason behind a toggle; linked lines and places labelled and de-duplicated. */

const CUT = 420;
export function EventText({ text, cut = CUT, mark = plain }: { text: string; cut?: number; mark?: Mark }) {
  const [all, setAll] = useState(false);
  if (text.length <= cut || all) return <p className="ev-body">{mark(text)}</p>;
  const sp = text.lastIndexOf(' ', cut);
  const head = text.slice(0, sp > cut * 0.7 ? sp : cut).replace(/[\s,;:.(|-]+$/, '');
  return <p className="ev-body">{mark(head)}… <button className="lnk more ev-more" aria-label="more: show the whole text" aria-expanded={false} onClick={() => setAll(true)}>more</button></p>;
}

/** The check status in words. How and when the check was made is research bookkeeping (GOAL-4 A1): it sits in the
 *  item's "Research notes" disclosure, not on the source line. */
export function checkWords(e: EventView): string {
  if (e.checked === 'page') return 'read on the page';
  if (e.checked === 'ocr') return 'quote found in the scanned text, not yet read on the page';
  if (e.checked === 'secondary') return 'secondary source only';
  if (e.checked === 'unreachable') return 'source could not be reached';
  return 'not yet checked against the page';
}
/** How the check was made, in the research notes. */
export function checkDetail(e: EventView): string {
  const how = e.checkedHow ? (e.checked === 'secondary' ? 'rests on ' + e.checkedHow : e.checkedHow) : '';
  return [how, e.checkedOn && 'checked ' + e.checkedOn].filter(Boolean).join('; ');
}

/** GOAL-4 A1/A2: research notes (check details, basis, geometry, worker notes) behind a disclosure the reader can open.
 *  Its text is outside the reader's text, so the parity deny-list skips it. */
export function ResearchNotes({ label, id, className = '', children }: { label: string; id?: string; className?: string; children: ReactNode }) {
  return (
    <details className={`rn ${className}`} id={id}>
      <summary>{label} <span className="rn-tag">(research notes)</span></summary>
      <div className="rn-body">{children}</div>
    </details>
  );
}

function Where({ text, mark = plain }: { text: string; mark?: Mark }) {
  const [open, setOpen] = useState(false);
  const long = text.length > 60;
  return (
    <div className={`meta ev-where${open ? ' open' : ''}`}>
      <span className="lbl">Where:</span> <span className="ev-where-t">{mark(text)}</span>
      {long && <button className="lnk more" aria-expanded={open} onClick={() => setOpen(o => !o)}>{open ? 'less' : 'all'}</button>}
    </div>
  );
}

/** Link labels: one per entity, and where two segments share a name, the streets that tell them apart. */
export function linkLabels(ids: string[], view: View): { id: string; label: string }[] {
  const uniq = [...new Set(ids)].filter(x => view.segs[x] || view.places[x]);
  const name = (x: string) => (view.segs[x] || view.places[x]).name;
  const count = new Map<string, number>();
  for (const x of uniq) count.set(name(x), (count.get(name(x)) ?? 0) + 1);
  // the street alone where it tells the group apart ("Tejon trunk (N Tejon St)"), else the street and its ends
  const street = (x: string) => (view.segs[x]?.where || '').split(' from ')[0];
  const seen = new Map<string, number>();
  return uniq.map(x => {
    const n = name(x);
    if ((count.get(n) ?? 0) < 2) return { id: x, label: n };
    const grp = uniq.filter(y => name(y) === n), st = street(x);
    const k = (seen.get(n) ?? 0) + 1; seen.set(n, k);
    const tell = st && grp.filter(y => street(y) === st).length === 1 ? st : view.segs[x]?.where || `part ${k}`;
    return { id: x, label: `${n} (${tell})` };
  });
}

function LinkRow({ label, items, onLink }: { label: string; items: { id: string; label: string }[]; onLink: (id: string) => void }) {
  const [all, setAll] = useState(false);
  if (!items.length) return null;
  const shown = all ? items : items.slice(0, 4);
  return (
    <div className="meta ev-links"><span className="lbl">{label}</span>{' '}
      {/* the separator ends the item before it, in one unbreakable span, so a wrapped list never starts a line with "·" (B19) */}
      {shown.map((x, i) => <Fragment key={x.id}><span><button className="lnk" onClick={() => onLink(x.id)}>{x.label}</button>{i < shown.length - 1 || items.length > 4 ? '\u00a0·' : ''}</span>{' '}</Fragment>)}
      {items.length > 4 && <><button className="lnk more" aria-expanded={all} onClick={() => setAll(a => !a)}>{all ? 'fewer' : `+${items.length - 4} more`}</button></>}
    </div>
  );
}

/** What a correction report for an event carries: its id, its place in the full timeline, the date shown, the source. */
export function eventCorrection(e: EventView) {
  return {
    id: e.id, name: e.headline || e.id,
    link: deepLink([['date', e.t0 != null ? monthParam(e.t0) : null], ['view', 'timeline'], ['id', e.id]]),
    date: e.dateText + (e.dateNote ? ' (' + e.dateNote + ')' : ''),
    source: [e.cite, e.url].filter(Boolean).join(' '),
  };
}

export function EventItem({ e, view, sel, onLink, cut, as = 'div', mark = plain, head }: { e: EventView; view: View; sel: string | null; onLink?: (id: string) => void; cut?: number; as?: 'div' | 'li'; mark?: Mark; head?: 'h3' }) {
  const segs = linkLabels(e.segments.filter(x => x !== sel && view.segs[x]), view);
  const places = linkLabels(e.places.filter(x => x !== sel && view.places[x]), view);
  const rs = rightsShort(e.rights);
  const Tag = as, H = head ?? 'div';
  return (
    <Tag className="ev" data-event={e.id}>
      <div className="ev-date">{e.dateText}{e.dateNote && <span className="ev-dnote"> · {e.dateNote}</span>}</div>
      <H className="ev-h"><span className="ev-hl">{mark(e.headline)}</span> <span className="ev-tag">{e.tag}</span></H>
      {e.where && <Where text={e.where} mark={mark} />}
      {e.body && <EventText text={e.body} cut={cut} mark={mark} />}
      <div className="meta ev-src">
        Source: {e.url ? <a href={e.url} target="_blank" rel="noopener">{e.cite || e.url}</a> : e.cite || 'not recorded'}
        {' · '}<span className="ev-check" data-checked={e.checked || 'none'}>{checkWords(e)}</span>{' · '}confidence {e.confidence}
      </div>
      <div className="meta ev-corr"><CorrectionLink item={eventCorrection(e)} />{' · '}<CiteThis item={{ ...eventCorrection(e), kind: 'event' }} /></div>
      {(e.checkedHow || e.checkedOn || e.researchNote) && (
        <ResearchNotes label="How this was checked" className="ev-rn">
          {checkDetail(e) && <p className="meta">Check: {checkDetail(e)}</p>}
          {e.researchNote && <p className="meta">{e.researchNote}</p>}
        </ResearchNotes>
      )}
      {rs && <details className="meta ev-rights"><summary>Rights: {rs}</summary>{e.rights}</details>}
      {e.clip && (
        <details>
          <summary>Page clipping (public domain)</summary>
          <img loading="lazy" src={e.clip} alt={`Clipping from ${e.cite}`} />
        </details>
      )}
      {onLink && <LinkRow label="On the map:" items={segs} onLink={onLink} />}
      {onLink && <LinkRow label="Places:" items={places} onLink={onLink} />}
    </Tag>
  );
}
