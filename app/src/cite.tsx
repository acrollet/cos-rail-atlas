import { useId, useState } from 'react';

/* "Cite this" (GOAL-5 A4): on every event, segment and place, a plain-text citation with the item's deep link (on
 * SITE_URL, as the correction links use) and the date it was read. The text is shown in place, selectable, with a copy
 * button; nothing is sent anywhere. */

export const ATLAS_NAME = 'Colorado Springs Passenger Rail Atlas, 1871–1971';
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
/** "14 December 2026" (the reader's local date). */
export const accessDate = (d = new Date()) => `${d.getDate()} ${MONTHS[d.getMonth()]} ${d.getFullYear()}`;

export interface CiteItem { id: string; name: string; kind: 'event' | 'segment' | 'place'; link: string; date?: string | null }

/** The citation as plain text: "<name>" (<kind>, <date>). Colorado Springs Passenger Rail Atlas, 1871–1971. Record <id>.
 *  <link> (accessed <date>). */
export function citationText(it: CiteItem, now = new Date()): string {
  const name = it.name.replace(/\s+/g, ' ').trim().replace(/[.\s]+$/, '');
  const what = [it.kind === 'segment' ? 'track segment' : it.kind, it.date].filter(Boolean).join(', ');
  return `"${name}" (${what}). ${ATLAS_NAME}. Record ${it.id}. ${it.link} (accessed ${accessDate(now)}).`;
}

export function CiteThis({ item }: { item: CiteItem }) {
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState<string | null>(null);
  const id = useId();
  const text = citationText(item);
  const copy = async () => {
    try { await navigator.clipboard.writeText(text); setCopied('Copied'); }
    catch {
      // no clipboard access (an insecure page, or refused): select the text so the reader can copy it
      const el = document.getElementById(id + 't');
      const r = document.createRange(); if (el) { r.selectNodeContents(el); const s = getSelection(); s?.removeAllRanges(); s?.addRange(r); }
      setCopied('Selected: press Ctrl+C or ⌘C to copy');
    }
  };
  return (
    <span className="cite" data-item={item.id}>
      <button type="button" className="lnk cite-b" aria-expanded={open} aria-controls={id} onClick={() => { setOpen(o => !o); setCopied(null); }}>Cite this</button>
      {open && (
        <span className="cite-box" id={id} role="group" aria-label={`Citation for ${item.name}`}>
          <span className="cite-t" id={id + 't'}>{text}</span>{' '}
          <button type="button" className="lnk cite-copy" onClick={copy}>Copy</button>
          <span className="cite-said" role="status" aria-live="polite">{copied ?? ''}</span>
        </span>
      )}
    </span>
  );
}
