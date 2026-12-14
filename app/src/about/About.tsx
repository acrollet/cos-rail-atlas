import { useEffect, useRef, useState } from 'react';
import { CORRECTIONS_URL, CorrectionLink, siteBase } from '../correction';
import { OpenDataLine } from '../opendata';

/* "About and disclaimer" (owner request 2026-12-13 20:52): a control in the header of every view opens this dialog;
 * the link #about opens it too. The text is the owner's, verbatim (the "Free to reuse" licence paragraph was added at the owner's request, 2026-12-13, and worded after the served-media rights audit, 2026-12-14); each paragraph's first sentence is set as its heading.
 * Dialog behaviour: focus moves in, Tab stays inside, Escape closes, focus returns to the control that opened it. */

const EVT = 'atlas:about';
/** The project's repository (the corrections address without /issues/new). */
const REPO = (CORRECTIONS_URL || 'https://github.com/acrollet/cos-rail-atlas/issues/new').replace(/\/issues\/new.*$/, '');
/** Open the dialog from anywhere (the header, the timeline, the 3D viewer). */
export const openAbout = () => window.dispatchEvent(new Event(EVT));
/** Whether a link names #about (alone or with other state: #date=…&view=timeline&about). */
export const linkAsksAbout = (h: string) => /(^#|&)about(=[^&]*)?(&|$)/.test(h);
const AT_LOAD = typeof location !== 'undefined' && linkAsksAbout(location.hash);

export function AboutButton({ className = '' }: { className?: string }) {
  return (
    <button type="button" className={('about-b ' + className).trim()} aria-haspopup="dialog" aria-label="About and disclaimer" onClick={openAbout}>
      About<span className="about-long"> and disclaimer</span>
    </button>
  );
}

export function AboutHost() {
  const [open, setOpen] = useState(AT_LOAD);
  const opener = useRef<HTMLElement | null>(null);
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const on = () => {
      const a = document.activeElement;
      opener.current = a instanceof HTMLElement && a !== document.body ? a : null;
      setOpen(true);
    };
    const hc = () => { if (linkAsksAbout(location.hash)) on(); };
    window.addEventListener(EVT, on); window.addEventListener('hashchange', hc);
    return () => { window.removeEventListener(EVT, on); window.removeEventListener('hashchange', hc); };
  }, []);
  useEffect(() => {
    if (!open) return;
    box.current?.querySelector<HTMLElement>('h2')?.focus();
    // capture phase on window, so another dialog underneath (the 3D viewer) does not also take Escape or Tab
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
  const close = () => {
    setOpen(false);
    const o = opener.current; opener.current = null;
    // back to the control that opened it; after a link (#about), to the visible About control
    const back = o && document.contains(o) && o.offsetParent ? o
      : [...document.querySelectorAll<HTMLElement>('.about-b')].find(b => b.offsetParent && getComputedStyle(b).visibility !== 'hidden');
    setTimeout(() => back?.focus(), 0);
  };
  if (!open) return null;
  return (
    <div className="about-back" onMouseDown={e => { if (e.target === e.currentTarget) close(); }}>
      <div className="about" role="dialog" aria-modal="true" aria-labelledby="about-h" aria-describedby="about-p1" ref={box}>
        <h2 id="about-h" tabIndex={-1}>About this atlas</h2>
        <h3>Made with AI.</h3>
        <p id="about-p1">This atlas was researched, written and built with the help of AI (Anthropic's Claude), working under a person's direction. AI gathered and read the sources, drafted the event summaries and headlines, traced lines from historical maps and wrote the app's code. Both people and AI make mistakes.</p>
        <h3>Accuracy is strived for but not guaranteed.</h3>
        <p>Every line, date and figure is tied to a cited source and says how it was checked, but sources disagree, old maps are imprecise, and some positions, dates and timings are estimated or assumed, as marked (the moving streetcars in the Day view are illustrative). Check the cited sources before relying on anything here.</p>
        <h3>For education and entertainment only.</h3>
        <p>This atlas is not intended for any other purpose, including navigation, surveying, property or legal questions, engineering, or decisions about historic sites.</p>
        <h3>Free to reuse.</h3>
        <p>The atlas data, including its lines, dates, places and event summaries, is dedicated to the public domain (<a href="https://creativecommons.org/publicdomain/zero/1.0/" target="_blank" rel="noopener">CC0</a>), as are the 3D model definitions; quotations from other sources in the data are not part of that dedication. The research notes behind it and the images made for this project are licensed <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>. The project's own code is MIT-licensed; third-party code and fonts keep their own licences, listed below. The historical maps, photographs and clippings shown here are in the public domain in the United States. Quotations from copyrighted sources belong to their owners.</p>
        <p className="about-lic" id="about-lic">Licences: <a href={REPO + '#licences'} target="_blank" rel="noopener">this project's licences</a> · <a href="licenses/THIRD-PARTY-NOTICES.txt" target="_blank" rel="noopener">third-party notices</a> (all texts in one file): fonts League Gothic (<a href="licenses/OFL-League-Gothic.txt" target="_blank" rel="noopener">SIL OFL 1.1</a>) and News Cycle (<a href="licenses/OFL-News-Cycle.txt" target="_blank" rel="noopener">SIL OFL 1.1</a>); <a href="licenses/React-LICENSE.txt" target="_blank" rel="noopener">React</a> and <a href="licenses/three.js-LICENSE.txt" target="_blank" rel="noopener">three.js</a> (MIT); <a href="licenses/MapLibre-GL-LICENSE.txt" target="_blank" rel="noopener">MapLibre GL</a> (BSD-3-Clause); <a href="licenses/Leaflet-LICENSE.txt" target="_blank" rel="noopener">Leaflet</a> (BSD-2-Clause).</p>
        <OpenDataLine />
        <p className="about-corr">Found a mistake? Corrections are welcome as GitHub issues; please point to a source, ideally with its date and page. <CorrectionLink item={{ id: 'about', name: 'Colorado Springs Passenger Rail Atlas', link: siteBase() + '#about' }} /></p>
        <button type="button" className="b about-close" onClick={close}>Close</button>
      </div>
    </div>
  );
}
