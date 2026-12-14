import { useEffect, useRef } from 'react';
import { readerClean, type PhotoView } from '../data/derive';
import { compass } from '../data/geo';
import { CorrectionLink, deepLink, monthParam } from '../correction';

/** The photograph beside the map while the map stands at its camera position (photo viewpoints, docs/PLAN.md). */
export function ViewpointCard({ photo, onClose, outside = null }: { photo: PhotoView; onClose: () => void; outside?: string | null }) {
  const close = useRef<HTMLButtonElement>(null);
  useEffect(() => { close.current?.focus(); }, [photo.id]);
  useEffect(() => {
    const k = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', k);
    return () => document.removeEventListener('keydown', k);
  }, [onClose]);
  const b = photo.bearing;
  const phone = typeof matchMedia === 'function' && matchMedia('(max-width: 860px)').matches;
  return (
    <aside id="vp" role="region" aria-labelledby="vp-h" data-photo={photo.id} data-bearing={b ?? ''}>
      <div className="vp-top">
        <h2 id="vp-h">{b != null ? 'View from here' : 'Camera position'}</h2>
        <button ref={close} className="b" id="vp-close" onClick={onClose}>Leave this view <span className="meta">(Esc)</span></button>
      </div>
      <img src={photo.url} alt={photo.name} />
      <p><b>{photo.name}</b></p>
      <p className="meta vp-corr"><CorrectionLink item={{ id: photo.id, name: photo.name,
        link: deepLink([['date', monthParam((photo.a + 5) * 12 + 6)], ['view', 'map'], ['sel', photo.id]]),
        date: `${photo.a + 5}–${photo.b - 5}`.replace(/^(\d+)–\1$/, '$1'), source: [photo.sourceTitle, photo.sourceUrl].filter(Boolean).join(' ') }} /></p>
      {/* a camera beyond the map box: the map does not fly to a blank edge (third visual review, A8) */}
      {outside && <p className="note" id="vp-outside"><b>This view is outside the atlas's map area.</b> It was taken {outside}; camera position: {readerClean(photo.confidence)}. The map stays where it was.</p>}
      {outside ? null : b != null
        ? <p className="meta" id="vp-dir">Looking {Math.round(b)}° ({compass(b)}), the direction the caption supports; the dashed line on the map runs along it. The photograph's width of view is not drawn.</p>
        : <p className="meta" id="vp-dir"><b>Direction of view not known.</b> The map shows the camera position only, north up and untilted.</p>}
      <details className="vp-more" open={!phone}>
        <summary>Camera position and sources</summary>
        <p className="meta">Camera position: {photo.confidence}. Basis: {readerClean(photo.basis)}.</p>
        <p className="meta" id="vp-rights">Rights: {photo.rights ?? 'not recorded'}{photo.credit ? ` · credit: ${photo.credit}` : ''}{photo.holder ? ` · held by ${photo.holder}` : ''}.{' '}
          Source: {photo.sourceUrl ? <a href={photo.sourceUrl} target="_blank" rel="noopener">{photo.sourceTitle || photo.sourceUrl}</a> : photo.sourceTitle ?? 'not recorded'}.</p>
        {!outside && <p className="meta">The map shows the lines and today's streets, not the landscape. No then-and-now comparison: no modern photograph from this spot is publishable.</p>}
      </details>
    </aside>
  );
}

/** A keyboard path to every photo viewpoint (the map pins themselves are not focusable). */
export function ViewpointList({ photos, onPick }: { photos: PhotoView[]; onPick: (id: string) => void }) {
  const det = useRef<HTMLDetailsElement>(null);
  const list = [...photos].sort((p, q) => Number(q.bearing != null) - Number(p.bearing != null) || p.name.localeCompare(q.name));
  return (
    <details id="vp-list" ref={det}>
      <summary>Photo viewpoints ({photos.length})</summary>
      <ul>
        {list.map(p => (
          <li key={p.id}>
            <button className="lnk" data-photo={p.id} onClick={() => { if (det.current) det.current.open = false; onPick(p.id); }}>{p.name}</button>
            <span className="meta"> {p.bearing != null ? `· view from here, ${Math.round(p.bearing)}°` : '· camera position only; direction not known'}</span>
          </li>
        ))}
      </ul>
    </details>
  );
}
