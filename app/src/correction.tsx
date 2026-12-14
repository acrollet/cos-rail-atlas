// "Report a correction" (owner request 2026-12-14): every event item, evidence panel (segment, place, route, photo), timeline
// item and the About dialog link to a prefilled GitHub issue form (.github/ISSUE_TEMPLATE/correction.yml). The query
// parameter names are the form's field ids. The link carries only the item: its id, its deep link on SITE_URL, the date
// shown and the cited source; never anything from the reader's position (field mode's point or GPS).
// SITE_URL and CORRECTIONS_URL come from app/site.json (or the environment) through vite.config.ts, as the preview tags do.

declare const __SITE_URL__: string;
declare const __CORRECTIONS_URL__: string;

export const SITE_URL: string = typeof __SITE_URL__ === 'string' ? __SITE_URL__ : '';
export const CORRECTIONS_URL: string = typeof __CORRECTIONS_URL__ === 'string' ? __CORRECTIONS_URL__ : '';

/** The longest correction link (GitHub and some browsers refuse very long addresses). */
export const MAX_URL = 6000;
/** The longest issue title. */
export const MAX_TITLE = 120;

/** The atlas's public address (SITE_URL), else this page's address without its hash: deep links are always absolute. */
export function siteBase(): string {
  if (SITE_URL) return SITE_URL;
  if (typeof location === 'undefined') return '';
  return location.origin + location.pathname;
}

/** An absolute deep link: SITE_URL followed by a hash built from the given parameters (no position, no GPS). */
export function deepLink(params: [string, string | number | null | undefined][]): string {
  const e = (x: string) => encodeURIComponent(x).replace(/%3A/gi, ':').replace(/%2C/gi, ',');
  const h = params.filter(([, v]) => v != null && v !== '').map(([k, v]) => `${k}=${e(String(v))}`).join('&');
  return siteBase() + (h ? '#' + h : '');
}
/** The "date=" value for a month index (year*12 + month - 1). */
export const monthParam = (t: number) => `${Math.floor(t / 12)}-${String((t % 12) + 1).padStart(2, '0')}-01`;

export interface CorrectionItem { id: string; name: string; link: string; date?: string | null; source?: string | null }

const clip = (s: string, n: number) => (s.length <= n ? s : s.slice(0, Math.max(0, n - 1)).trimEnd() + '…');

/** The prefilled new-issue address for one item; under MAX_URL characters (the source text is trimmed to fit). */
export function correctionUrl(it: CorrectionItem): string {
  const base = CORRECTIONS_URL || 'https://github.com/acrollet/cos-rail-atlas/issues/new';
  const title = clip('Correction: ' + (it.name || it.id).replace(/\s+/g, ' ').trim(), MAX_TITLE);
  const build = (src: string) => {
    const q: [string, string][] = [['template', 'correction.yml'], ['title', title], ['item_id', it.id], ['link', it.link]];
    if (it.date) q.push(['date', it.date]);
    if (src) q.push(['source', src]);
    return base + (base.includes('?') ? '&' : '?') + q.map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&');
  };
  let src = (it.source ?? '').replace(/\s+/g, ' ').trim();
  let u = build(src);
  while (u.length >= MAX_URL && src) {
    // trim by the overshoot in encoded characters (at most 9 per source character), then check again
    const over = u.length - MAX_URL + 1;
    src = src.length <= 8 ? '' : clip(src, Math.max(0, src.length - Math.max(8, Math.ceil(over / 3))));
    u = build(src);
  }
  return u;
}

/** The link itself: an ordinary link that opens the issue form in a new tab. */
export function CorrectionLink({ item, className = '' }: { item: CorrectionItem; className?: string }) {
  return (
    <a className={('corr ' + className).trim()} href={correctionUrl(item)} target="_blank" rel="noopener"
      aria-label={`Report a correction: ${item.name} (opens GitHub in a new tab)`} data-item={item.id}>
      Report a correction
    </a>
  );
}
