// 3D model viewer (GOAL-4 F2): soft daylight with a ground shadow, a default camera per model, a 1.75 m scale figure and
// a scale bar, a "show what is assumed" toggle, orbit limits, keyboard control, reduced motion respected, level of detail;
// the provenance reads as prose, with the parameter table behind a disclosure. Assumed parts are drawn in a neutral grey.
// Nothing is fetched from another host and nothing is fetched as a data: URI (the model's buffer is decoded here).
import { AboutButton } from '../about/About';
import { ASSUMED_GREY } from '../map/MapView';
import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';

interface Param { name: string; value: string | number | (number | string | (number | string)[])[]; unit?: string; source: string; page?: string; confidence: string }
interface Part { id: string; name: string; material: string; params: string[]; assumed: string | null; context?: boolean; detail?: boolean }
interface View { azimuth_deg?: number; elevation_deg?: number; distance?: number; frame_exclude?: string[]; target_y_m?: number; note?: string }
interface Provenance {
  subject: string; title: string; summary?: string; units: string; origin: string; orientation: string; view?: View;
  parameters: Param[]; assumed: { feature: string; why: string }[]; sources: { id: string; title: string; rights: string; url?: string; reference_only?: boolean }[];
  parts?: Part[];
}

/** A parameter value as text (visual review 2, B3): lists are separated, pairs are bracketed, sizes read "32 × 12". */
export function fmtParam(name: string, v: Param['value']): string {
  const num = (x: unknown) => String(x);
  if (!Array.isArray(v)) return String(v);
  if (v.some(Array.isArray)) return v.map(x => (Array.isArray(x) ? `(${x.map(num).join(', ')})` : num(x))).join('; ');
  return v.map(num).join(/size|dims?$/i.test(name) ? ' × ' : ', ');
}

/** A round length for the scale bar, about a third of the model's size. */
export function barLength(r: number): number {
  const steps = [1, 2, 5, 10, 20, 50, 100];
  return steps.reduce((best, s) => (Math.abs(s - r / 3) < Math.abs(best - r / 3) ? s : best), 1);
}

const reduced = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
/** Assumed parts: one colour everywhere (GOAL-5 D2): the models' plain grey (models/src/common.py GREY, 184,184,184), the
 *  key's swatch (.as-sw) and the map's assumed heights; "Show what is assumed" keeps them in it and fades the rest. */
const ASSUMED_HI = new THREE.Color(ASSUMED_GREY);

/** The scale figure: a plain standing person 1.75 m tall (feet at y = 0), in slate so it is never read as part of the model. */
function scaleFigure(): THREE.Group {
  const g = new THREE.Group(); g.name = 'scale-figure';
  const m = new THREE.MeshStandardMaterial({ color: '#2f4a63', roughness: 0.8 });
  const add = (geo: THREE.BufferGeometry, x: number, y: number, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; g.add(o); };
  add(new THREE.BoxGeometry(0.13, 0.84, 0.16), -0.09, 0.42); add(new THREE.BoxGeometry(0.13, 0.84, 0.16), 0.09, 0.42);   // legs
  add(new THREE.BoxGeometry(0.42, 0.6, 0.22), 0, 1.14);                                                                  // body
  add(new THREE.BoxGeometry(0.1, 0.58, 0.12), -0.27, 1.13); add(new THREE.BoxGeometry(0.1, 0.58, 0.12), 0.27, 1.13);       // arms
  add(new THREE.SphereGeometry(0.11, 16, 12), 0, 1.64);                                                                  // head: top at 1.75 m
  return g;
}

/** The scale bar: L metres in five alternating segments on the ground, with its length written beside it (canvas; no fetch). */
function scaleBar(L: number): THREE.Group {
  const g = new THREE.Group(); g.name = 'scale-bar';
  const dark = new THREE.MeshBasicMaterial({ color: '#231f1c' }), light = new THREE.MeshBasicMaterial({ color: '#f7efe6' });
  const w = Math.max(0.12, L / 40);
  for (let i = 0; i < 5; i++) {
    const s = new THREE.Mesh(new THREE.BoxGeometry(L / 5, 0.04, w), i % 2 ? light : dark); s.position.set(L / 10 + (i * L) / 5, 0.03, 0); g.add(s);
  }
  const c = document.createElement('canvas'); c.width = 256; c.height = 64;
  const x = c.getContext('2d');
  if (x) { x.fillStyle = '#231f1c'; x.font = '600 34px system-ui, sans-serif'; x.textBaseline = 'middle'; x.fillText(`${L} m (${Math.round(L / 0.3048)} ft)`, 4, 32); }
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), depthTest: false, transparent: true }));
  sp.scale.set(L * 0.5, L * 0.125, 1); sp.position.set(L * 0.25, w + L * 0.08, 0); sp.renderOrder = 2; g.add(sp);
  return g;
}

export function ModelViewer({ models, id, onPick, onClose }: { models: { id: string; title: string }[]; id: string; onPick: (id: string) => void; onClose: () => void }) {
  const box = useRef<HTMLDivElement>(null);
  const dlg = useRef<HTMLDivElement>(null);
  const closeBtn = useRef<HTMLButtonElement>(null);
  // keyboard orbit: arrow keys turn the camera round the model, + and - zoom, Home resets (set by the effect below)
  const orbit = useRef<((dAz: number, dPol: number, k: number) => void) | null>(null);
  const reset = useRef<(() => void) | null>(null);
  const setAssumedView = useRef<((on: boolean) => void) | null>(null);
  const [showAssumed, setShowAssumed] = useState(false);

  // dialog behaviour: focus moves in on open and back to the opener on close; Escape closes; Tab stays inside
  const closeRef = useRef(onClose); closeRef.current = onClose;
  useEffect(() => {
    const opener = document.activeElement as HTMLElement | null;
    closeBtn.current?.focus();
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') { e.preventDefault(); closeRef.current(); return; }
      if (e.key !== 'Tab' || !dlg.current) return;
      const f = [...dlg.current.querySelectorAll<HTMLElement>('button, select, summary, a[href], [tabindex="0"]')].filter(x => !x.hasAttribute('disabled') && x.offsetParent !== null);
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
  const [scaleNote, setScaleNote] = useState<string>('');

  useEffect(() => { setAssumedView.current?.(showAssumed); }, [showAssumed]);

  useEffect(() => {
    setProv(null); setErr(null); setShowAssumed(false);
    const el = box.current as HTMLDivElement;
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    } catch {
      fetch(`media/models/${id}.provenance.json`).then(r => r.json()).then(setProv).catch(() => undefined);
      setErr('this browser did not start WebGL, which the 3D view needs; the provenance is listed here');
      return;
    }
    const still = reduced();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(el.clientWidth, el.clientHeight);
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#f3dccd');
    // soft daylight: sky and ground bounce, a low afternoon sun from the south-west that casts the shadow, and a weak fill
    scene.add(new THREE.HemisphereLight('#fff6ea', '#8c7b68', 1.15));
    const sun = new THREE.DirectionalLight('#fff1dc', 2.6); sun.castShadow = true; scene.add(sun); scene.add(sun.target);
    sun.shadow.mapSize.set(2048, 2048);              // before the first frame: the shadow map is created at this size
    const fill = new THREE.DirectionalLight('#dfe8f2', 0.45); scene.add(fill);
    const camera = new THREE.PerspectiveCamera(38, el.clientWidth / el.clientHeight, 0.1, 8000);
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = !still; controls.dampingFactor = 0.12;
    controls.maxPolarAngle = Math.PI / 2 - 0.04;                     // never below the ground
    let raf = 0, alive = true, dirty = true;
    const detail: THREE.Object3D[] = [];
    let frameR = 10; const frameC = new THREE.Vector3(); const bounds = new THREE.Box3();
    const swap: { mesh: THREE.Mesh; orig: THREE.Material | THREE.Material[]; assumed: boolean }[] = [];
    let home = () => undefined as void;

    const provP: Promise<Provenance> = fetch(`media/models/${id}.provenance.json`).then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); });
    provP.then(p => { if (alive) setProv(p); }).catch(e => setErr(String(e)));
    // The .gltf.json embeds its buffer as a base64 data: URI. A strict content policy refuses to fetch data: URIs,
    // so decode it here and hand GLTFLoader a binary GLB in memory instead.
    const gltfP = fetch(`media/models/${id}.gltf.json`).then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); }).then(gltf => {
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
    });
    Promise.all([gltfP, provP.catch(() => null)]).then(([g, p]) => {
      if (!alive) return;
      const parts = new Map<string, Part>((p?.parts ?? []).map(q => [q.id, q]));
      const view: View = p?.view ?? {};
      const excl = view.frame_exclude ?? [];
      const frame = new THREE.Box3();
      g.scene.updateMatrixWorld(true);
      g.scene.traverse((o: THREE.Object3D) => {
        const mesh = o as THREE.Mesh; if (!mesh.isMesh) return;
        let pid = mesh.name, q = parts.get(pid);
        if (!q && mesh.parent) { pid = mesh.parent.name; q = parts.get(pid); }
        mesh.castShadow = !q?.context; mesh.receiveShadow = true;
        mesh.userData.part = q ?? null;
        if (q?.detail) detail.push(mesh);
        swap.push({ mesh, orig: mesh.material, assumed: q?.assumed != null });
        const b = new THREE.Box3().setFromObject(mesh);
        if (!q?.context) { bounds.union(b); if (!excl.some(s => q?.name.includes(s))) frame.union(b); }
      });
      if (frame.isEmpty()) frame.copy(new THREE.Box3().setFromObject(g.scene));
      if (bounds.isEmpty()) bounds.copy(frame);
      scene.add(g.scene);
      const size = frame.getSize(new THREE.Vector3()); frame.getCenter(frameC);
      frameR = Math.max(size.x, size.y, size.z) / 2 + 0.5;
      if (view.target_y_m != null) frameC.y = view.target_y_m;          // e.g. half-way up the power-house stack
      const all = bounds.getSize(new THREE.Vector3()), R = all.length() / 2;
      // sun and shadow camera cover the whole model, the stack included
      const ctr = bounds.getCenter(new THREE.Vector3());
      // the sun stands over the camera's left shoulder, so the lit faces are the ones in view and the shadow falls behind
      const azv = THREE.MathUtils.degToRad(p?.view?.azimuth_deg ?? 225) + 0.9;
      sun.position.set(ctr.x + R * 1.3 * Math.cos(azv), ctr.y + R * 1.5, ctr.z - R * 1.3 * Math.sin(azv)); sun.target.position.copy(ctr);
      fill.position.set(ctr.x - R * Math.cos(azv), ctr.y + R * 0.5, ctr.z + R * Math.sin(azv));
      const sc = sun.shadow.camera as THREE.OrthographicCamera;
      sc.left = -R * 1.1; sc.right = R * 1.1; sc.top = R * 1.1; sc.bottom = -R * 1.1; sc.near = 0.1; sc.far = R * 5;
      sun.shadow.map?.dispose(); sun.shadow.map = null; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
      sc.updateProjectionMatrix();
      // a ground that only shows shadow, just under the model's own ground (if it has one)
      const gnd = new THREE.Mesh(new THREE.PlaneGeometry(R * 8, R * 8), new THREE.ShadowMaterial({ opacity: 0.22 }));
      gnd.rotation.x = -Math.PI / 2; gnd.position.set(ctr.x, -0.08, ctr.z); gnd.receiveShadow = true; scene.add(gnd);
      // default camera: the model's own view (azimuth in plan, measured from the model's +x towards its +y)
      const az = THREE.MathUtils.degToRad(view.azimuth_deg ?? 225), el2 = THREE.MathUtils.degToRad(view.elevation_deg ?? 18), k = view.distance ?? 1.2;
      const dist = frameR * 2.6 * k;
      home = () => {
        controls.target.copy(frameC);
        camera.position.set(frameC.x + dist * Math.cos(el2) * Math.cos(az), frameC.y + dist * Math.sin(el2), frameC.z - dist * Math.cos(el2) * Math.sin(az));
        camera.lookAt(frameC); controls.update(); dirty = true;
      };
      controls.minDistance = Math.max(2.5, frameR * 0.35); controls.maxDistance = Math.max(R * 3.5, dist * 1.6);
      camera.far = R * 20; camera.updateProjectionMatrix();
      home();
      // scale figure and bar on the ground (model z = 0), beside the model on the right-hand side of the first view, so
      // the figure stands clear of the model and of the camera
      const toCam = new THREE.Vector3(Math.cos(az), 0, -Math.sin(az)), right = new THREE.Vector3(-toCam.z, 0, toCam.x).negate();
      const corners = [[bounds.min.x, bounds.min.z], [bounds.min.x, bounds.max.z], [bounds.max.x, bounds.min.z], [bounds.max.x, bounds.max.z]]
        .map(([x, z]) => new THREE.Vector3(x + Math.sign(x - ctr.x) * 1.2, 0, z + Math.sign(z - ctr.z) * 1.2));
      const score = (v: THREE.Vector3) => v.clone().sub(ctr).setY(0).dot(right) + 0.35 * v.clone().sub(ctr).setY(0).dot(toCam);
      const spot = corners.reduce((a, c) => (score(c) > score(a) ? c : a));
      const fig = scaleFigure(); fig.position.copy(spot); fig.rotation.y = az - Math.PI / 2; scene.add(fig);
      const L = barLength(frameR * 2); const bar = scaleBar(L);
      // the bar runs along whichever plan axis is more across the line of sight, away from the model
      const alongX = Math.abs(toCam.x) < Math.abs(toCam.z);
      if (alongX) { const dir = Math.sign(spot.x - ctr.x) || 1; bar.position.set(dir > 0 ? spot.x + 0.6 : spot.x - 0.6 - L, 0, spot.z); }
      else { const dir = Math.sign(spot.z - ctr.z) || 1; bar.rotation.y = -Math.PI / 2 * dir; bar.position.set(spot.x, 0, spot.z + dir * 0.6); }
      scene.add(bar);
      setScaleNote(`The figure beside the model is a person 1.75 m (5 ft 9 in) tall; the bar is ${L} m (${Math.round(L / 0.3048)} ft).`);
      el.dataset.ready = '1';
      dirty = true;
    }).catch(e => setErr(String(e)));

    setAssumedView.current = (on: boolean) => {
      for (const s of swap) {
        if (!on) { s.mesh.material = s.orig; continue; }
        const base = (Array.isArray(s.orig) ? s.orig[0] : s.orig) as THREE.MeshStandardMaterial;
        if (s.assumed) s.mesh.material = new THREE.MeshStandardMaterial({ color: ASSUMED_HI, roughness: 0.9, side: THREE.DoubleSide, flatShading: true });
        else { const m = base.clone(); m.transparent = true; m.opacity = 0.28; m.depthWrite = false; s.mesh.material = m; }
      }
      el.dataset.assumed = on ? '1' : '0';
      el.dataset.assumedColour = ASSUMED_GREY;
      dirty = true;
    };
    reset.current = () => home();
    orbit.current = (dAz, dPol, k) => {
      const off = camera.position.clone().sub(controls.target);
      const sph = new THREE.Spherical().setFromVector3(off);
      sph.theta += dAz; sph.phi = Math.max(0.1, Math.min(controls.maxPolarAngle, sph.phi + dPol));
      sph.radius = Math.max(controls.minDistance, Math.min(controls.maxDistance, sph.radius * k));
      camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(sph));
      camera.lookAt(controls.target); controls.update();
      el.dataset.az = sph.theta.toFixed(3); el.dataset.pol = sph.phi.toFixed(3); el.dataset.dist = sph.radius.toFixed(1); dirty = true;
    };
    // panning stays near the model
    controls.addEventListener('change', () => {
      if (!bounds.isEmpty()) {
        const lim = bounds.clone().expandByScalar(frameR * 0.25), t = controls.target, c = t.clone().clamp(lim.min, lim.max);
        if (!c.equals(t)) { camera.position.add(c.clone().sub(t)); t.copy(c); }
      }
      dirty = true;
    });
    const tick = () => {
      if (controls.update()) dirty = true;
      if (dirty) {
        // level of detail: fine parts (muntins, dentils, vents) are drawn only when the camera is near
        const near = camera.position.distanceTo(controls.target) < frameR * 3.2;
        for (const d of detail) d.visible = near;
        renderer.render(scene, camera); dirty = false;
        el.dataset.frames = String((+(el.dataset.frames ?? 0)) + 1);
      }
      raf = requestAnimationFrame(tick);
    };
    tick();
    const onResize = () => { renderer.setSize(el.clientWidth, el.clientHeight); camera.aspect = el.clientWidth / el.clientHeight; camera.updateProjectionMatrix(); dirty = true; };
    window.addEventListener('resize', onResize);
    return () => {
      orbit.current = null; reset.current = null; setAssumedView.current = null; alive = false; cancelAnimationFrame(raf);
      window.removeEventListener('resize', onResize); controls.dispose(); renderer.dispose(); el.removeChild(renderer.domElement);
      delete el.dataset.ready;
    };
  }, [id]);

  const parts = prov?.parts ?? [];
  const nAssumed = parts.filter(p => p.assumed != null).length;
  const assumedParts = parts.filter(p => p.assumed != null);
  return (
    <div className="modal" role="dialog" aria-modal="true" aria-label="3D reconstruction" ref={dlg}>
      <div className="modal-body">
        <div className="model-canvas" ref={box} tabIndex={0} role="img" aria-roledescription="3D view"
          aria-label={`3D model of ${prov?.title ?? id}. Drag, or use the arrow keys, to turn it; scroll, or press plus and minus, to zoom; Home returns to the first view.`}
          onKeyDown={e => {
            if (e.key === 'Home') { e.preventDefault(); reset.current?.(); return; }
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
              {prov.summary && <p className="model-prose">{prov.summary}</p>}
              <p className="meta">
                A reconstruction built by script from {prov.parameters.length} cited measurements{parts.length ? `, in ${parts.length} parts, ${nAssumed} of them assumed` : ''}.
                {' '}<span className="swatch ev-sw" /> from a cited source <span className="swatch as-sw" /> assumed (plain grey)
              </p>
              {scaleNote && <p className="meta">{scaleNote}</p>}
              <p><button className="b" aria-pressed={showAssumed} onClick={() => setShowAssumed(s => !s)}>{showAssumed ? 'Hide what is assumed' : 'Show what is assumed'}</button></p>
              {showAssumed && <p className="meta" role="status">Assumed parts stay in plain grey, as in the key; everything else is faded.</p>}
              <h3>What is assumed</h3>
              <ul className="meta">{prov.assumed.map(a => <li key={a.feature}><b>{a.feature}</b>: {a.why}</li>)}</ul>
              {showAssumed && assumedParts.length > 0 && <p className="meta">Assumed parts drawn: {assumedParts.map(p => p.name.replace(/^assumed: /, '')).join('; ')}.</p>}
              <details className="model-more">
                <summary>Parameters, parts and sources</summary>
                <p className="meta">Units: {prov.units}. {prov.origin} {prov.orientation}</p>
                <table className="prov"><caption className="sr-only">Parameters</caption><tbody>
                  {prov.parameters.map(p => (
                    <tr key={p.name}><td>{p.name}</td><td className="pv">{fmtParam(p.name, p.value)}{p.unit ? ' ' + p.unit : ''}</td><td>{p.source}{p.page ? ', ' + p.page : ''} <span className={`tag ${p.confidence}`}>{p.confidence}</span></td></tr>
                  ))}
                </tbody></table>
                {parts.length > 0 && <>
                  <h3>Parts</h3>
                  <ul className="meta">{parts.map(q => <li key={q.id}>{q.name.replace(/^assumed: /, '')}{q.assumed != null ? ` (assumed: ${q.assumed})` : ` (from ${q.params.join(', ')})`}</li>)}</ul>
                </>}
                <h3>Sources</h3>
                <ul className="meta">{prov.sources.map(s => <li key={s.id}>{s.url && !s.reference_only ? <a href={s.url} target="_blank" rel="noopener">{s.title}</a> : s.title} ({s.rights})</li>)}</ul>
              </details>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
