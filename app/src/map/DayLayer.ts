// The Day view's vehicles, drawn on one canvas over the map (one draw call per frame for dozens of vehicles, no DOM per
// vehicle), and the night shading under them. Each vehicle follows the drawn line and points along it.
import type { Map as MLMap } from 'maplibre-gl';
import { pointAt, vehiclesAt, darkness, type DayScene, type VehicleNow, type VKind } from '../data/dayscene';
import type { LonLat } from '../data/geo';

const INK = '#231f1c', STOCK = '#fff6f0', LAMP = '#ffd36b';
interface Hit { v: VehicleNow; x: number; y: number }

export class DayLayer {
  readonly canvas: HTMLCanvasElement;
  readonly shade: HTMLDivElement;
  private ctx: CanvasRenderingContext2D;
  private scene: DayScene | null = null;
  private hits: Hit[] = [];
  private dark = -1;
  vehicles: VehicleNow[] = [];
  /** frames drawn (tests read it to tell continuous animation from steps) */
  frames = 0;
  constructor(private map: MLMap) {
    const host = map.getCanvasContainer(), mc = map.getCanvas();
    this.shade = document.createElement('div'); this.shade.id = 'day-shade'; this.shade.setAttribute('aria-hidden', 'true');
    this.canvas = document.createElement('canvas'); this.canvas.id = 'day-canvas'; this.canvas.setAttribute('aria-hidden', 'true');
    host.insertBefore(this.canvas, mc.nextSibling); host.insertBefore(this.shade, this.canvas);
    this.ctx = this.canvas.getContext('2d') as CanvasRenderingContext2D;
    this.resize();
    map.on('resize', this.resize);
  }
  resize = () => {
    const c = this.map.getContainer(), dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = c.clientWidth, h = c.clientHeight;
    if (this.canvas.width !== Math.round(w * dpr) || this.canvas.height !== Math.round(h * dpr)) {
      this.canvas.width = Math.round(w * dpr); this.canvas.height = Math.round(h * dpr);
      this.canvas.style.width = w + 'px'; this.canvas.style.height = h + 'px';
    }
  };
  /** the drawing scale of the last frame (1 = a 17 px streetcar) */
  scale = 1;
  setScene(sc: DayScene | null) { this.scene = sc; }
  destroy() {
    this.map.off('resize', this.resize);
    this.canvas.remove(); this.shade.remove();
  }
  /** The vehicle under a screen point (within 16 px), nearest first. */
  hit(x: number, y: number): VehicleNow | null {
    let best: Hit | null = null, bd = 16 * 16;
    for (const h of this.hits) { const d = (h.x - x) ** 2 + (h.y - y) ** 2; if (d < bd) { bd = d; best = h; } }
    return best?.v ?? null;
  }
  find(id: string) { return this.vehicles.find(v => v.id === id) ?? null; }
  screenOf(v: VehicleNow) { return this.map.project([v.lon, v.lat]); }

  draw(clock: number) {
    const sc = this.scene, ctx = this.ctx, m = this.map;
    this.frames++;
    const dpr = this.canvas.width / Math.max(1, this.canvas.clientWidth || 1);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    if (!sc) { this.vehicles = []; this.hits = []; this.setDark(0); return; }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const dark = darkness(sc, ((clock % 1440) + 1440) % 1440);
    this.setDark(dark);
    const night = dark > 0.12;
    // size floor (GOAL-4 D3): at the opening zoom a streetcar is about 20 px long, so it reads against the lines
    const z = m.getZoom(), k = Math.max(1.2, Math.min(1.7, 0.95 + (z - 12.5) * 0.3)); this.scale = k;
    const mpp = 40075016.686 * Math.cos(m.getCenter().lat * Math.PI / 180) / (512 * 2 ** z);
    const vs = vehiclesAt(sc, clock);
    this.vehicles = vs; this.hits = [];
    const W = this.canvas.clientWidth, H = this.canvas.clientHeight;
    // streetcars first, trains over them
    const order: VKind[] = ['incline', 'streetcar', 'cog', 'motor', 'steam'];
    vs.sort((a, b) => order.indexOf(a.kind) - order.indexOf(b.kind));
    for (const v of vs) {
      const p = m.project([v.lon, v.lat]);
      if (p.x < -60 || p.y < -60 || p.x > W + 60 || p.y > H + 60) continue;
      // heading over the chord from just behind to just ahead: through a rounded corner it turns with the arc
      const q = m.project(v.ahead as [number, number]), pb = m.project(v.behind as [number, number]);
      let ang = Math.atan2(q.y - pb.y, q.x - pb.x);
      if (!Number.isFinite(ang) || (q.x === pb.x && q.y === pb.y)) ang = 0;
      // cars in opposite directions keep to their own side of the line
      const side = v.kind === 'streetcar' ? 3.2 * k : 0;
      const ox = -Math.sin(ang) * side, oy = Math.cos(ang) * side;
      const x = p.x + ox, y = p.y + oy;
      this.hits.push({ v, x, y });
      if (v.kind === 'steam' || v.kind === 'cog') this.train(v, x, y, ang, k, mpp, clock, night);
      else this.car(v.kind, v.color, x, y, ang, k, night, v.resting);
    }
  }
  private setDark(a: number) {
    if (Math.abs(a - this.dark) < 0.004) return;
    this.dark = a;
    this.shade.style.opacity = a.toFixed(3);
    this.shade.dataset.night = a > 0 ? '1' : '0';
  }
  /** A single car: streetcar (with trolley pole), motor car or incline car. */
  private car(kind: VKind, color: string, x: number, y: number, ang: number, k: number, night: boolean, resting: boolean) {
    const ctx = this.ctx;
    const L = (kind === 'incline' ? 9 : kind === 'motor' ? 20 : 17) * k, Wd = (kind === 'incline' ? 8 : 7) * k;
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    if (night && !resting) this.lamp(L / 2, 0, 26 * k);
    // a light edge round the body, so a car reads against the ink lines it runs on (GOAL-4 D3)
    ctx.strokeStyle = 'rgba(255,246,240,.95)'; ctx.lineWidth = 4;
    this.rrect(-L / 2, -Wd / 2, L, Wd, kind === 'motor' ? Wd / 2 : 2 * k); ctx.stroke();
    // body
    ctx.fillStyle = kind === 'motor' ? '#7a5146' : color;
    ctx.strokeStyle = INK; ctx.lineWidth = 1.4;
    this.rrect(-L / 2, -Wd / 2, L, Wd, kind === 'motor' ? Wd / 2 : 2 * k);
    ctx.fill(); ctx.stroke();
    // roof line and windows
    ctx.fillStyle = night ? LAMP : 'rgba(255,246,240,.85)';
    const nw = kind === 'incline' ? 1 : 4, ww = (L - 6 * k) / nw;
    for (let i = 0; i < nw; i++) ctx.fillRect(-L / 2 + 3 * k + i * ww + ww * 0.15, -Wd / 2 + 1.3 * k, ww * 0.7, 1.6 * k);
    for (let i = 0; i < nw; i++) ctx.fillRect(-L / 2 + 3 * k + i * ww + ww * 0.15, Wd / 2 - 2.9 * k, ww * 0.7, 1.6 * k);
    if (kind === 'streetcar') {
      // trolley pole, trailing back from the roof to the wire, and its wheel
      ctx.strokeStyle = INK; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(-L * 0.15, 0); ctx.lineTo(-L * 0.78, -1.2 * k); ctx.stroke();
      ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(-L * 0.78, -1.2 * k, 1.3 * k, 0, Math.PI * 2); ctx.fill();
    }
    if (kind === 'incline') { ctx.strokeStyle = INK; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(-L / 2, 0); ctx.lineTo(-L * 1.1, 0); ctx.stroke(); }
    // headlight
    ctx.fillStyle = night ? '#fff3c0' : '#e8e2d0'; ctx.beginPath(); ctx.arc(L / 2 - 1.2 * k, 0, 1.3 * k, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  /** A locomotive and its train, each car placed on the line behind the one before; a light smoke puff over a moving steam engine. */
  private train(v: VehicleNow, x: number, y: number, ang: number, k: number, mpp: number, clock: number, night: boolean) {
    const ctx = this.ctx, m = this.map;
    const cog = v.kind === 'cog';
    const cars = cog ? 1 : 4, gap = 2 * k;
    const locoL = (cog ? 11 : 15) * k, carL = (cog ? 13 : 16) * k, Wd = 7 * k;
    const shift: [number, number] = [x - m.project([v.lon, v.lat]).x, y - m.project([v.lon, v.lat]).y];
    const place = (dist: number): { x: number; y: number; a: number } => {
      const s = v.s - v.dir * dist * mpp;
      const a = pointAt(v.path, s), b = pointAt(v.path, s + v.dir * 4);
      const pa = m.project(a as [number, number]), pb = m.project(b as [number, number]);
      let an = Math.atan2(pb.y - pa.y, pb.x - pa.x);
      if (!Number.isFinite(an) || (pa.x === pb.x && pa.y === pb.y)) an = ang;
      return { x: pa.x + shift[0], y: pa.y + shift[1], a: an };
    };
    // cog trains: the engine pushes from below (the car leads uphill); drawn as engine plus one car
    const parts: { len: number; body: string; kind: 'loco' | 'tender' | 'car' }[] = cog
      ? [{ len: carL, body: v.color, kind: 'car' }, { len: locoL, body: INK, kind: 'loco' }]
      : [{ len: locoL, body: INK, kind: 'loco' }, { len: 8 * k, body: '#3a2e29', kind: 'tender' }, ...Array.from({ length: cars }, () => ({ len: carL, body: v.color, kind: 'car' as const }))];
    // smoke first, so the train sits over it
    if (!cog) {
      const lead = place(locoL * 0.3);
      {
        const ph = (clock * (v.resting ? 3 : 8)) % 1;
        for (let i = 0; i < 4; i++) {
          const f = (i + ph) / 4;
          const r = (2.2 + f * 5) * k, back = f * 14 * k;
          ctx.fillStyle = `rgba(${night ? '200,200,210' : '90,84,80'},${(0.38 * (1 - f)).toFixed(3)})`;
          ctx.beginPath();
          ctx.arc(lead.x - Math.cos(lead.a) * back - Math.sin(lead.a) * f * 3 * k, lead.y - Math.sin(lead.a) * back - f * 6 * k, r, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }
    let d = 0;
    parts.forEach((pt, i) => {
      const c = place(d + pt.len / 2);
      ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(c.a);
      if (i === 0 && night && !v.resting) this.lamp(pt.len / 2, 0, 34 * k);
      ctx.fillStyle = pt.body; ctx.strokeStyle = pt.kind === 'loco' ? STOCK : INK; ctx.lineWidth = 1.2;
      this.rrect(-pt.len / 2, -Wd / 2, pt.len, Wd, pt.kind === 'car' ? 1.6 * k : 1);
      ctx.fill(); ctx.stroke();
      if (pt.kind === 'loco') {
        // boiler front and stack
        ctx.fillStyle = '#5a524c'; ctx.beginPath(); ctx.arc(pt.len / 2 - 2 * k, 0, 2.4 * k, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = night ? '#fff3c0' : '#e8e2d0'; ctx.beginPath(); ctx.arc(pt.len / 2, 0, 1.3 * k, 0, Math.PI * 2); ctx.fill();
      } else if (pt.kind === 'car') {
        ctx.fillStyle = night ? LAMP : 'rgba(255,246,240,.8)';
        for (let j = 0; j < 5; j++) { const wx = -pt.len / 2 + 2 * k + j * (pt.len - 4 * k) / 5; ctx.fillRect(wx + 0.4 * k, -Wd / 2 + 1.2 * k, (pt.len - 4 * k) / 5 - 0.8 * k, 1.5 * k); ctx.fillRect(wx + 0.4 * k, Wd / 2 - 2.7 * k, (pt.len - 4 * k) / 5 - 0.8 * k, 1.5 * k); }
      }
      ctx.restore();
      d += pt.len + gap;
    });
  }
  private lamp(x: number, y: number, r: number) {
    const ctx = this.ctx;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, 'rgba(255,226,140,.55)'); g.addColorStop(1, 'rgba(255,226,140,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x, y); ctx.arc(x, y, r, -0.42, 0.42); ctx.closePath(); ctx.fill();
  }
  private rrect(x: number, y: number, w: number, h: number, r: number) {
    const ctx = this.ctx; r = Math.min(r, h / 2, w / 2);
    ctx.beginPath(); ctx.moveTo(x + r, y); ctx.lineTo(x + w - r, y); ctx.quadraticCurveTo(x + w, y, x + w, y + r); ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h); ctx.lineTo(x + r, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - r); ctx.lineTo(x, y + r); ctx.quadraticCurveTo(x, y, x + r, y); ctx.closePath();
  }
}
export type { LonLat };
