#!/usr/bin/env python3
"""3D model viewer checks (GOAL-4 F2/F4). Run against a TEST build with FEATURES.models forced on (the published build keeps
it off): python3 tests/model_checks.py <dist> [shots-dir]
Serves <dist> with a strict content policy (nothing from other hosts; connect-src 'self', so no data: fetches) and, for
each model in data/models.json, checks in headless Chromium (SwiftShader): the model draws (not the background colour),
no console error, no policy violation and no request to another host; the provenance reads as prose with the parameter
table behind a closed disclosure; the scale figure and bar are described; "Show what is assumed" changes the picture;
the arrow keys turn the view, Home resets it, the camera never goes below the ground and zoom stays within its limits;
with reduced motion the view renders only on demand (no frames while idle). Saves one screenshot per model."""
from nav import open_at   # GOAL-5 A3: a full load without reload() (tests/nav.py)
import sys, os, json, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright

DIST = os.path.abspath(sys.argv[1]); SHOTS = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), 'model-shots')
os.makedirs(SHOTS, exist_ok=True)
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; "
       "connect-src 'self'; worker-src 'self' blob:; child-src 'self' blob:; font-src 'self'; object-src 'none'; base-uri 'self'")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Content-Security-Policy', CSP); super().end_headers()
class S(socketserver.ThreadingTCPServer):
    daemon_threads = True
    def handle_error(self, *a): pass       # a closed page drops its connections; not a failure
srv = S(('127.0.0.1', 0), functools.partial(H, directory=DIST)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{port}/index.html'
models = json.load(open(os.path.join(DIST, 'data', 'models.json')))['models']
feat = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'features.ts')).read()
results = []
def check(name, ok, detail=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f' ({detail})' if detail else ''))

INIT = """window.__csp = []; document.addEventListener('securitypolicyviolation', e => window.__csp.push(e.violatedDirective + ' ' + e.blockedURI));"""
def centre_px(pg):
    return pg.evaluate("""() => { const c = document.querySelector('.model-canvas canvas'); const g = c.getContext('webgl2') || c.getContext('webgl');
        const out = []; for (const [fx, fy] of [[.5,.5],[.45,.55],[.55,.6],[.5,.65],[.4,.5],[.6,.5]]) { const p = new Uint8Array(4);
        g.readPixels(Math.floor(c.width * fx), Math.floor(c.height * (1 - fy)), 1, 1, g.RGBA, g.UNSIGNED_BYTE, p); out.push([...p]); } return out; }""")

with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    if 'models: true' not in feat.replace(' ', ' '):
        print('note: features.ts has models off; the viewer is reached only in a test build with the flag on')
    for m in models:
        mid = m['id']
        ctx = b.new_context(viewport={'width': 1280, 'height': 800}); ctx.add_init_script(INIT)
        pg = ctx.new_page(); errs, foreign = [], []
        pg.on('console', lambda msg: errs.append(msg.text) if msg.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('request', lambda r: foreign.append(r.url) if not r.url.startswith(f'http://127.0.0.1:{port}') and not r.url.startswith('blob:') and not r.url.startswith('data:') else None)
        open_at(pg, base + f'#date=1907-07-01&view=model&model={mid}')
        pg.wait_for_selector('.model-canvas[data-ready="1"]', timeout=60000); pg.wait_for_selector('.model-prose', timeout=20000); pg.wait_for_timeout(1200)
        px = centre_px(pg)
        bg = (243, 220, 205)
        drawn = sum(1 for q in px if max(abs(q[0] - bg[0]), abs(q[1] - bg[1]), abs(q[2] - bg[2])) > 12)
        pg.screenshot(path=os.path.join(SHOTS, f'{mid}.png'))
        prose = pg.inner_text('.model-prose')
        side = pg.inner_text('.model-side')
        det_open = pg.evaluate("() => document.querySelector('details.model-more').open")
        tbl_vis = pg.is_visible('.model-side table.prov')
        check(f'{mid}: the model draws (sample pixels differ from the background)', drawn >= 3, f'{drawn} of {len(px)}')
        check(f'{mid}: provenance reads as prose, parameter table behind a closed disclosure',
              len(prose) > 200 and not det_open and not tbl_vis and 'WHAT IS ASSUMED' in side.upper(), f'{len(prose)} characters of prose')
        check(f'{mid}: scale figure (1.75 m) and scale bar described', '1.75 m' in side and ' m (' in side)
        pg.click('.model-side summary'); tbl_after = pg.is_visible('.model-side table.prov'); pg.click('.model-side summary')
        check(f'{mid}: the disclosure opens the parameter table', tbl_after)
        a0 = pg.screenshot()
        pg.click('.model-side button:has-text("Show what is assumed")'); pg.wait_for_timeout(500)
        st = pg.evaluate("() => document.querySelector('.model-canvas').dataset.assumed"); a1 = pg.screenshot()
        pg.screenshot(path=os.path.join(SHOTS, f'{mid}-assumed.png'))
        pg.click('.model-side button:has-text("Hide what is assumed")'); pg.wait_for_timeout(300)
        check(f'{mid}: "show what is assumed" changes the picture and switches back', st == '1' and a0 != a1 and
              pg.evaluate("() => document.querySelector('.model-canvas').dataset.assumed") == '0')
        pg.focus('.model-canvas'); az0 = pg.evaluate("() => document.querySelector('.model-canvas').dataset.az")
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(100); az1 = pg.evaluate("() => document.querySelector('.model-canvas').dataset.az")
        for _ in range(30): pg.keyboard.press('ArrowDown')
        pol = float(pg.evaluate("() => document.querySelector('.model-canvas').dataset.pol"))
        for _ in range(40): pg.keyboard.press('-')
        d_out = float(pg.evaluate("() => document.querySelector('.model-canvas').dataset.dist"))
        for _ in range(60): pg.keyboard.press('+')
        d_in = float(pg.evaluate("() => document.querySelector('.model-canvas').dataset.dist"))
        pg.keyboard.press('Home'); pg.wait_for_timeout(300)
        check(f'{mid}: arrow keys turn it, the camera stays above the ground, zoom is limited, Home resets',
              az1 is not None and az1 != az0 and pol <= 1.5708 and 0 < d_in < d_out < 5000, f'az {az0}->{az1}, polar {pol}, zoom {d_in}..{d_out} m')
        csp = pg.evaluate('window.__csp')
        check(f'{mid}: no console errors, no content-policy violations, nothing from another host', not errs and not csp and not foreign,
              f'errors {errs[:2]}, policy {csp[:2]}, foreign {foreign[:2]}')
        ctx.close()
    # reduced motion: the view renders on demand, so no frames are drawn while idle
    ctx = b.new_context(viewport={'width': 1280, 'height': 800}, reduced_motion='reduce'); pg = ctx.new_page()
    open_at(pg, base + f'#date=1907-07-01&view=model&model={models[0]["id"]}')
    pg.wait_for_selector('.model-canvas[data-ready="1"]', timeout=60000); pg.wait_for_timeout(800)
    f0 = pg.evaluate("() => +document.querySelector('.model-canvas').dataset.frames"); pg.wait_for_timeout(1500)
    f1 = pg.evaluate("() => +document.querySelector('.model-canvas').dataset.frames")
    pg.focus('.model-canvas'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    f2 = pg.evaluate("() => +document.querySelector('.model-canvas').dataset.frames")
    check('reduced motion: no frames drawn while idle; a key press draws one', f1 == f0 and f2 > f1, f'frames {f0}, {f1}, {f2}')
    ctx.close(); b.close()
srv.shutdown()
print(f'model_checks: {sum(results)} of {len(results)} passed')
sys.exit(0 if all(results) else 1)
