import { useEffect, useId, useRef, useState, type KeyboardEvent } from 'react';

/** A filter chip that opens a list of checkboxes (several may be chosen). Keyboard: Enter or Space opens, arrows move,
 *  Space ticks, Escape closes and returns focus to the chip. Rows are at least 44 px tall. */
export function MultiMenu({ label, options, value, onChange, note }: {
  label: string; options: { v: string; label: string }[]; value: Set<string>; onChange: (v: Set<string>) => void; note?: string;
}) {
  const [open, setOpen] = useState(false);
  const btn = useRef<HTMLButtonElement>(null), pop = useRef<HTMLDivElement>(null);
  const id = useId();
  useEffect(() => {
    if (!open) return;
    pop.current?.querySelector<HTMLInputElement>('input')?.focus();
    const out = (e: MouseEvent) => { if (!pop.current?.contains(e.target as Node) && !btn.current?.contains(e.target as Node)) setOpen(false); };
    document.addEventListener('mousedown', out);
    return () => document.removeEventListener('mousedown', out);
  }, [open]);
  const close = () => { setOpen(false); btn.current?.focus(); };
  const key = (e: KeyboardEvent<HTMLDivElement>) => {
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); return; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp' || e.key === 'Home' || e.key === 'End') {
      const xs = [...(pop.current?.querySelectorAll<HTMLElement>('input, button') ?? [])];
      const i = xs.indexOf(document.activeElement as HTMLElement);
      const n = e.key === 'Home' ? 0 : e.key === 'End' ? xs.length - 1 : (i + (e.key === 'ArrowDown' ? 1 : -1) + xs.length) % xs.length;
      e.preventDefault(); xs[n]?.focus();
    }
  };
  const flip = (v: string) => { const s = new Set(value); s.has(v) ? s.delete(v) : s.add(v); onChange(s); };
  const shown = value.size === 0 ? 'any' : value.size === 1 ? options.find(o => o.v === [...value][0])?.label ?? '1' : `${value.size} chosen`;
  return (
    <div className="tl-menu">
      <button ref={btn} className="tl-chip tl-menu-b" aria-expanded={open} aria-controls={id} aria-pressed={value.size > 0}
        onClick={() => setOpen(o => !o)}>{label}: <span className="tl-menu-v">{shown}</span> <span aria-hidden="true">▾</span></button>
      {open && (
        <div className="tl-menu-pop" id={id} role="group" aria-label={`${label} filter`} ref={pop} onKeyDown={key}>
          {note && <p className="meta tl-menu-note">{note}</p>}
          <ul>
            {options.map(o => (
              <li key={o.v}><label><input type="checkbox" checked={value.has(o.v)} onChange={() => flip(o.v)} /> <span>{o.label}</span></label></li>
            ))}
          </ul>
          <div className="tl-menu-foot">
            <button className="tl-btn" onClick={() => onChange(new Set())} disabled={!value.size}>Any {label.toLowerCase()}</button>
            <button className="tl-btn" onClick={close}>Done</button>
          </div>
        </div>
      )}
    </div>
  );
}
