// 3D model viewer: orbit controls, the model's provenance beside it, assumed parts drawn in a neutral grey.
import { AboutButton } from '../about/About';
import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

interface Param { name: string; value: string | number | (number | string | (number | string)[])[]; unit?: string; source: string; page?: string; confidence: string }
interface Provenance {
  subject: string; title: string; units: string; origin: string; orientation: string;
  parameters: Param[]; assumed: { feature: string; why: string }[]; sources: { id: string; title: string; rights: string; url?: string }[];
}

/** A parameter value as text (visual review 2, B3): lists are separated, pairs are bracketed, sizes read "32 × 12". */
export function fmtParam(name: string, v: Param['value']): string {
  const num = (x: unknown) => String(x);
  if (!Array.isArray(v)) return String(v);
  if (v.some(Array.isArray)) return v.map(x => (Array.isArray(x) ? `(${x.map(num).join(', ')})` : num(x))).join('; ');
  return v.map(num).join(/size|dims?$/i.test(name) ? ' × ' : ', ');
}

export function ModelViewer({ models, id, onPick, onClose }: { models: { id: string; title: string }[]; id: string; onPick: (id: string) => void; onClose: () => void }) {
  const box = useRef<HTMLDivElement>(null);
  const dlg = useRef<HTMLDivElement>(null);
  const closeBtn = useRef<HTMLButtonElement>(null);
  // keyboard orbit: arrow keys turn the camera round the model, + and - zoom (set by the effect below)
  const orbit = useRef<((dAz: number, dPol: number, k: number) => void) | null>(null);

  // dialog behaviour: focus moves in on open and back to the opener on close; Escape closes; Tab stays inside
  const closeRef = useRef(onClose); closeRef.current = onClose;
  useEffect(() => {
    const opener = document.activeElement as HTMLElement | null;
    closeBtn.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') { e.preventDefault(); closeRef.current(); return; }
      if (e.key !== 'Tab' || !dlg.current) return;
      const f = [...dlg.current.querySelectorAll<HTMLElement>('button, select, a[href], [tabindex="0"]')].filter(x => !x.hasAttribute('disabled'));
      if (!f.length) return;
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    };
    document.addEventListener('keydown', onKey);
    return () => { document.removeEventListener('keydown', onKey); if (opener && document.contains(opener)) opener.focus(); };
  }, []);
  const [prov, setProv] = useState<Provenance | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    setProv(null); setErr(null);
    fetch(`media/models/${id}.provenance.json`).then(r => r.json()).then(setProv).catch(e => setErr(String(e)));
    const el = box.current as HTMLDivElement;
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    } catch {
      setErr('this browser did not start WebGL, which the 3D view needs; the provenance is listed here');
      return;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(el.clientWidth, el.clientHeight);
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#f5d6c6');
    scene.add(new THREE.HemisphereLight('#ffffff', '#8a8070', 1.6));
    const sun = new THREE.DirectionalLight('#ffffff', 1.4); sun.position.set(-50, 70, 40); scene.add(sun);
    const camera = new THREE.PerspectiveCamera(40, el.clientWidth / el.clientHeight, 0.1, 5000);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    let raf = 0, alive = true;
    // The .gltf.json embeds its buffer as a base64 data: URI. Some hosts' content policy refuses to fetch data: URIs,
    // so decode it here and hand GLTFLoader a binary GLB in memory instead.
    fetch(`media/models/${id}.gltf.json`).then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); }).then(gltf => {
      const toGlb = (j: any): ArrayBuffer => {
        const uri: string = j.buffers[0].uri;
        const bin = Uint8Array.from(atob(uri.slice(uri.indexOf(',') + 1)), ch => ch.charCodeAt(0));
        const json = { ...j, buffers: [{ byteLength: bin.length }] };
        const jb = new TextEncoder().encode(JSON.stringify(json));
        const jl = Math.ceil(jb.length / 4) * 4, bl = Math.ceil(bin.length / 4) * 4;
        const out = new Uint8Array(12 + 8 + jl + 8 + bl), dv = new DataView(out.buffer);
        dv.setUint32(0, 0x46546c67, true); dv.setUint32(4, 2, true); dv.setUint32(8, out.length, true);
        dv.setUint32(12, jl, true); dv.setUint32(16, 0x4e4f534a, true); out.fill(0x20, 20, 20 + jl); out.set(jb, 20);
        dv.setUint32(20 + jl, bl, true); dv.setUint32(24 + jl, 0x004e4942, true); out.set(bin, 28 + jl);
        return out.buffer;
      };
      return new Promise<any>((res, rej) => new GLTFLoader().parse(toGlb(gltf), '', res, rej));
    }).then((g: any) => {
      if (!alive) return;
      scene.add(g.scene);
      const b = new THREE.Box3().setFromObject(g.scene), size = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3());
      const r = Math.max(size.x, size.y, size.z);
      camera.position.set(c.x - r * 1.05, c.y + r * 0.45, c.z + r * 0.95); // from the -x end: the street front of a building
      controls.target.copy(c); controls.update();
      const grid = new THREE.GridHelper(Math.ceil(r * 1.4), Math.ceil(r * 1.4), '#c98d76', '#e6ad95'); grid.position.set(c.x, b.min.y, c.z); scene.add(grid);
    }).catch(e => setErr(String(e)));
    orbit.current = (dAz, dPol, k) => {
      const off = camera.position.clone().sub(controls.target);
      const sph = new THREE.Spherical().setFromVector3(off);
      sph.theta += dAz; sph.phi = Math.max(0.1, Math.min(Math.PI / 2 - 0.02, sph.phi + dPol)); sph.radius *= k;
      camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(sph));
      camera.lookAt(controls.target);
      el.dataset.az = sph.theta.toFixed(3);
    };
    const tick = () => { controls.update(); renderer.render(scene, camera); raf = requestAnimationFrame(tick); };
    tick();
    const onResize = () => { renderer.setSize(el.clientWidth, el.clientHeight); camera.aspect = el.clientWidth / el.clientHeight; camera.updateProjectionMatrix(); };
    window.addEventListener('resize', onResize);
    return () => { orbit.current = null; alive = false; cancelAnimationFrame(raf); window.removeEventListener('resize', onResize); controls.dispose(); renderer.dispose(); el.removeChild(renderer.domElement); };
  }, [id]);

  return (
    <div className="modal" role="dialog" aria-modal="true" aria-label="3D reconstruction" ref={dlg}>
      <div className="modal-body">
        <div className="model-canvas" ref={box} tabIndex={0} role="img" aria-roledescription="3D view"
          aria-label={`3D model of ${prov?.title ?? id}. Drag, or use the arrow keys, to turn it; scroll, or press plus and minus, to zoom.`}
          onKeyDown={e => {
            const k = { ArrowLeft: [-0.15, 0, 1], ArrowRight: [0.15, 0, 1], ArrowUp: [0, -0.1, 1], ArrowDown: [0, 0.1, 1], '+': [0, 0, 0.85], '=': [0, 0, 0.85], '-': [0, 0, 1.18] }[e.key];
            if (k && orbit.current) { e.preventDefault(); orbit.current(k[0], k[1], k[2]); }
          }} />
        <div className="model-side">
          <div className="model-top">
            <select aria-label="Model" value={id} onChange={e => onPick(e.target.value)}>
              {models.map(m => <option key={m.id} value={m.id}>{m.title}</option>)}
            </select>
            <AboutButton className="b" />
            <button className="b" ref={closeBtn} onClick={onClose}>Close</button>
          </div>
          {err && <p className="meta">Could not load: {err}</p>}
          {prov && (
            <>
              <h2>{prov.title}</h2>
              <p className="meta">A reconstruction built by script from the parameters below. Units: {prov.units}. {prov.origin} {prov.orientation}</p>
              <p className="meta"><span className="swatch ev-sw" /> from a cited source <span className="swatch as-sw" /> assumed (plain massing)</p>
              <h3>Parameters</h3>
              <table className="prov"><tbody>
                {prov.parameters.map(p => (
                  <tr key={p.name}><td>{p.name}</td><td className="pv">{fmtParam(p.name, p.value)}{p.unit ? ' ' + p.unit : ''}</td><td>{p.source}{p.page ? ', ' + p.page : ''} <span className={`tag ${p.confidence}`}>{p.confidence}</span></td></tr>
                ))}
              </tbody></table>
              <h3>Assumed</h3>
              <ul className="meta">{prov.assumed.map(a => <li key={a.feature}><b>{a.feature}</b>: {a.why}</li>)}</ul>
              <h3>Sources</h3>
              <ul className="meta">{prov.sources.map(s => <li key={s.id}>{s.url ? <a href={s.url} target="_blank" rel="noopener">{s.title}</a> : s.title} ({s.rights})</li>)}</ul>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
