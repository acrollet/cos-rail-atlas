import { useEffect, useRef, useState } from 'react';
import type { View } from '../data/load';
import { rawAtlas } from '../data/load';
import type { Story, StoryStep } from '../data/types';
import { EventItem } from '../panel/EventItem';
import { storySlug } from '../hash';
import { fmtClock, readHHMM } from '../data/day';

/* Guided stories (GOAL-5 B1). A story is an ordered list of steps (atlas/stories/*.json, checked by build_atlas.py);
 * each step sets the date and the view (map, Ride, Day, Timeline, Routes) with its selection, framing and Day clock,
 * and shows a short text with the records it rests on. The link is #view=story&story=<id>&step=<n>. */

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
/** The month index (year*12 + month - 1) a step's date sets the slider to (the app's dates go by month). */
export const stepMonth = (d: string) => { const m = /^(\d{4})-(\d{2})/.exec(d); return m ? Number(m[1]) * 12 + Number(m[2]) - 1 : 1907 * 12 + 6; };
const monthWords = (d: string) => { const t = stepMonth(d); return `${MONTHS[t % 12]} ${Math.floor(t / 12)}`; };
export const storyHref = (id: string, step = 0) => `#view=story&story=${storySlug(id)}&step=${step + 1}`;
/** Every story, in the order of its first step. */
export const allStories = (): Story[] => Object.values(rawAtlas?.stories ?? {}).sort((a, b) => (a.steps[0]?.date ?? '').localeCompare(b.steps[0]?.date ?? ''));
const years = (s: Story) => { const a = s.date_from.slice(0, 4), b = s.date_to.slice(0, 4); return a === b ? a : `${a}–${b}`; };
const VIEW_WORDS: Record<string, string> = { map: 'the time map', ride: 'Ride the line', day: 'A day at the depot', timeline: 'the full timeline', routes: 'Routes as operated' };

/** What a cited id is, in words, and whether it opens a panel (segment, place, route) or shows its record here. */
export function citeInfo(view: View, id: string): { kind: string; label: string; panel: boolean } {
  const A = rawAtlas;
  if (view.events[id]) { const e = view.events[id]; return { kind: 'Event', label: `${e.dateText}: ${e.headline || id}`, panel: false }; }
  if (A?.sources[id]) return { kind: 'Source', label: A.sources[id].title || id, panel: false };
  if (view.segs[id]) return { kind: 'Line', label: view.segs[id].name, panel: true };
  if (view.places[id]) return { kind: 'Place', label: view.places[id].name, panel: true };
  if (view.routes[id]) return { kind: 'Route', label: view.routes[id].name, panel: true };
  if (A?.media[id]) return { kind: 'Picture', label: A.media[id].title || id, panel: false };
  if (A?.series[id]) return { kind: 'Figures', label: A.series[id].name || id, panel: false };
  if (A?.vehicles[id]) return { kind: 'Car group', label: A.vehicles[id].type || id, panel: false };
  return { kind: 'Record', label: id, panel: false };
}

function SourceRecord({ id }: { id: string }) {
  const A = rawAtlas;
  const s = A?.sources[id], m = A?.media[id], sr = A?.series[id], v = A?.vehicles[id];
  if (s) {
    const d = s.date as unknown as { from?: string; to?: string } | string | null;
    const dt = typeof d === 'string' ? d : d ? [d.from, d.to].filter(Boolean).filter((x, i, a) => a.indexOf(x) === i).join('–') : '';
    return (
      <div className="story-src" data-source={id}>
        <p className="ev-h">{s.title}</p>
        <p className="meta">{[s.holder, dt && `dated ${dt}`, s.type].filter(Boolean).join(' · ')}</p>
        {s.url && <p className="meta"><a href={s.url} target="_blank" rel="noopener">Open the source</a> (another site)</p>}
        {s.rights && <p className="meta">Rights: {s.rights}</p>}
      </div>
    );
  }
  if (m) return <div className="story-src" data-source={id}><p className="ev-h">{m.title}</p><p className="meta">{[m.credit, m.pd_basis && `Public domain: ${m.pd_basis}`].filter(Boolean).join(' · ')}</p></div>;
  if (sr) return <div className="story-src" data-source={id}><p className="ev-h">{sr.name}</p><p className="meta">{sr.points.length} figures, each with its source (Data tab).</p></div>;
  if (v) return <div className="story-src" data-source={id}><p className="ev-h">{v.type}</p><p className="meta">{[v.serial_numbers, v.builder, v.built].filter(Boolean).join(' · ')}</p></div>;
  return <p className="meta">No record found for {id}.</p>;
}

/** The story card: progress, previous and next, the step's text, what it rests on, and "Leave the story". */
export function StoryCard({ view, story, step, onStep, onLeave, onOpen, onLink, float = false, focusKey }: {
  view: View; story: Story; step: number; onStep: (i: number) => void; onLeave: () => void;
  /** open the evidence panel of a segment, place or route */
  onOpen: (id: string) => void; onLink: (id: string) => void; float?: boolean;
  /** changes when the story is entered: the card's heading takes focus then */
  focusKey: number;
}) {
  const st: StoryStep = story.steps[step];
  const n = story.steps.length;
  const [open, setOpen] = useState<Set<string>>(new Set());
  useEffect(() => setOpen(new Set()), [story.id, step]);
  const h = useRef<HTMLHeadingElement>(null);
  useEffect(() => { if (focusKey) h.current?.focus({ preventScroll: true }); }, [focusKey]);
  // the card scrolls back to its top on each step (the phone sheet is short)
  const box = useRef<HTMLElement>(null);
  useEffect(() => { if (box.current) box.current.scrollTop = 0; }, [story.id, step]);
  const toggle = (id: string) => setOpen(o => { const x = new Set(o); x.has(id) ? x.delete(id) : x.add(id); return x; });
  return (
    <aside id={float ? 'story-float' : 'side'} className={'story' + (float ? ' story-float' : '')} aria-label="Guided story" ref={box} data-story={story.id} data-step={step + 1}>
      <p className="story-kick">Guided story · <span id="story-progress">Step {step + 1} of {n}</span></p>
      <h2 className="story-title" ref={h} tabIndex={-1}>{story.title}</h2>
      <nav className="story-nav" aria-label="Story steps">
        {/* aria-disabled, not disabled: the button keeps the focus at the first and last step */}
        <button type="button" className="b" id="story-prev" aria-disabled={step === 0} onClick={() => { if (step > 0) onStep(step - 1); }} aria-label="Previous step">← Previous</button>
        <div className="story-bar" role="progressbar" aria-label="Story progress" aria-valuemin={1} aria-valuemax={n} aria-valuenow={step + 1} aria-valuetext={`Step ${step + 1} of ${n}`}><i style={{ width: `${((step + 1) / n) * 100}%` }} /></div>
        <ol className="story-dots">
          {story.steps.map((x, i) => (
            <li key={i}><button type="button" className={i === step ? 'on' : i < step ? 'done' : ''} aria-current={i === step ? 'step' : undefined}
              aria-label={`Step ${i + 1}: ${x.heading}`} title={`Step ${i + 1}: ${x.heading}`} onClick={() => onStep(i)} /></li>
          ))}
        </ol>
        <button type="button" className="b" id="story-next" aria-disabled={step === n - 1} onClick={() => { if (step < n - 1) onStep(step + 1); }} aria-label="Next step">Next →</button>
      </nav>
      <div className="story-step" key={`${story.id}-${step}`}>
        <h3 id="story-h">{st.heading}</h3>
        <p className="story-when">{monthWords(st.date)} · {VIEW_WORDS[st.view] ?? st.view}{st.view === 'day' && readHHMM(st.t) != null ? `, clock at ${fmtClock(readHHMM(st.t) as number)}` : ''}</p>
        <p className="story-text">{st.text}</p>
      </div>
      <section className="story-cites" aria-labelledby="story-cites-h">
        <h4 id="story-cites-h">What this step rests on</h4>
        <ul>
          {st.cites.map(id => {
            const c = citeInfo(view, id), on = open.has(id);
            return (
              <li key={id} data-cite={id}>
                <span className="story-ck">{c.kind}</span>{' '}
                {c.panel
                  ? <button type="button" className="lnk" onClick={() => onOpen(id)} title="Open its panel, with its sources and events">{c.label}</button>
                  : <button type="button" className="lnk" aria-expanded={on} aria-controls={`cite-${id.replace(/[^\w-]/g, '-')}`} onClick={() => toggle(id)}>{c.label}</button>}
                {!c.panel && on && (
                  <div className="story-ev" id={`cite-${id.replace(/[^\w-]/g, '-')}`}>
                    {view.events[id] ? <EventItem e={view.events[id]} view={view} sel={null} onLink={onLink} /> : <SourceRecord id={id} />}
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      </section>
      <p className="meta story-keys">Keys: → next step, ← previous step (when the map or a text field does not have the focus).</p>
      <button type="button" className="b story-leave" id="story-leave" onClick={onLeave}>Leave the story</button>
      <div className="sr-only" role="status" aria-live="polite">{`Step ${step + 1} of ${n}: ${st.heading}`}</div>
    </aside>
  );
}

/* ---- entry points ---- */
const EVT = 'atlas:stories';
export const openStories = () => window.dispatchEvent(new Event(EVT));

/** The header's "Stories" control (map and timeline): opens the list of stories. */
export function StoriesButton() {
  if (!allStories().length) return null;
  return <button type="button" className="stories-b" aria-haspopup="dialog" onClick={openStories}>Stories</button>;
}

/** The list of stories, as a dialog (focus moves in, Tab stays inside, Escape closes, focus returns). */
export function StoriesHost() {
  const [open, setOpen] = useState(false);
  const opener = useRef<HTMLElement | null>(null);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const on = () => { const a = document.activeElement; opener.current = a instanceof HTMLElement && a !== document.body ? a : null; setOpen(true); };
    window.addEventListener(EVT, on); return () => window.removeEventListener(EVT, on);
  }, []);
  const close = (back = true) => {
    setOpen(false);
    const o = opener.current; opener.current = null;
    if (back) {
      const target = o && document.contains(o) && o.offsetParent ? o
        : [...document.querySelectorAll<HTMLElement>('.stories-b')].find(b => b.offsetParent && getComputedStyle(b).visibility !== 'hidden');
      target?.focus();
    }
  };
  useEffect(() => {
    if (!open) return;
    box.current?.querySelector<HTMLElement>('h2')?.focus();
    const k = (e: KeyboardEvent) => {
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); return; }
      if (e.key !== 'Tab' || !box.current) return;
      e.stopPropagation();
      const f = [...box.current.querySelectorAll<HTMLElement>('button, a[href]')];
      const first = f[0], last = f[f.length - 1];
      if (!box.current.contains(document.activeElement)) { e.preventDefault(); first?.focus(); }
      else if (e.shiftKey && (document.activeElement === first || document.activeElement === box.current.querySelector('h2'))) { e.preventDefault(); last?.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first?.focus(); }
    };
    window.addEventListener('keydown', k, true);
    return () => window.removeEventListener('keydown', k, true);
  }, [open]);
  if (!open) return null;
  return (
    <div className="about-back" onMouseDown={e => { if (e.target === e.currentTarget) { e.preventDefault(); close(); } }}>
      <div className="about stories-dlg" role="dialog" aria-modal="true" aria-labelledby="stories-h" ref={box}>
        <h2 id="stories-h" tabIndex={-1}>Guided stories</h2>
        <p>Short walks through the atlas. Each step sets the date and the map, and shows the records its text rests on.</p>
        <ul className="stories-list">
          {allStories().map(s => (
            <li key={s.id} data-story={s.id}>
              <a href={storyHref(s.id)} onClick={() => close(false)}>{s.title}</a>
              <p className="meta">{s.dek} <span className="story-n">{years(s)} · {s.steps.length} steps</span></p>
            </li>
          ))}
        </ul>
        <button type="button" className="b about-close" onClick={() => close()}>Close</button>
      </div>
    </div>
  );
}

/** The opening view's line of story links (the Events tab). */
export function StoryLinks() {
  const ss = allStories();
  if (!ss.length) return null;
  return (
    <p className="story-links" id="story-links"><b>Guided stories:</b>{' '}
      {ss.map((s, i) => <span key={s.id}><a href={storyHref(s.id)} data-story={s.id}>{s.title}</a>{i < ss.length - 1 ? ' · ' : ''}</span>)}
    </p>
  );
}

/** A story's card in the full timeline, at its first step's date. */
export function TimelineStoryCard({ s }: { s: Story }) {
  return (
    <article className="tl-item tl-story" data-story={s.id} id={'tl-' + s.id.replace(/[^A-Za-z0-9_-]+/g, '-')}>
      <div className="tl-date">{monthWords(s.steps[0].date)}<span className="tl-prec">guided story</span></div>
      <div className="tl-main">
        <div className="ev">
          <h3 className="ev-h"><span className="ev-hl">{s.title}</span> <span className="ev-tag">Story</span></h3>
          <p className="ev-body">{s.dek}</p>
          <div className="meta">{years(s)} · {s.steps.length} steps</div>
        </div>
        <div className="tl-acts"><a href={storyHref(s.id)} data-go="story">Follow the story</a></div>
      </div>
    </article>
  );
}
