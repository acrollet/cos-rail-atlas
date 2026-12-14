#!/usr/bin/env python3
"""Make the link preview card (GOAL-4 D7): app/public/preview-card.jpg, 1200 x 630, under 300 KB.
Usage (cloud workspace, Playwright with Chromium): python3 scripts/build_preview_card.py <built app dist> [out.jpg] [year]
Draws the card from the app itself: the built atlas is served, opened on the map at a well-filled year (1909 by default,
the streetcar network near its fullest) on the modern-streets base, everything but the map hidden, and the title set over it
in the app's own bundled League Gothic on the transfer-slip ground. Only the app's own drawing goes into the card (no
photographs; the map's photo pins are hidden). Then build the app again so dist carries the new card."""
import sys, os, io, functools, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
from PIL import Image

DIST = os.path.abspath(sys.argv[1])
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', 'app', 'public', 'preview-card.jpg')
YEAR = int(sys.argv[3]) if len(sys.argv) > 3 else 1909
W, H, MAX = 1200, 630, 300_000
CSS = """
#app > header, #sheet, .strip, .maplibregl-ctrl, .vp-list, #vp-list, .photo-list, .day-legend { display: none !important; }
#app { display: block !important; } #map { position: fixed !important; inset: 0 !important; width: 1200px !important; height: 630px !important; }
#card-title { position: fixed; left: 30px; bottom: 30px; z-index: 50; background: var(--stock); border: 3px solid var(--ink); padding: 14px 22px 16px;
  box-shadow: 8px 8px 0 rgba(35,31,28,.85); max-width: 560px; }
#card-title h1 { font: 400 64px/0.92 var(--gothic); letter-spacing: .01em; text-transform: uppercase; margin: 0; color: var(--ink); }
#card-title p { font: 400 20px/1.25 var(--news); margin: 10px 0 0; color: var(--ink); }
#card-serial { position: fixed; right: 30px; top: 30px; z-index: 50; font: 400 64px/1 var(--gothic); color: var(--red);
  background: var(--stock); border: 3px solid var(--ink); padding: 6px 16px 4px; }
"""

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def main():
    srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=DIST))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}/index.html#date={YEAR}-07-01&view=map&layer=roads'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
        pg.goto(url); pg.wait_for_function("() => window.__atlasMap && window.__atlasMap.loaded() && window.__atlasMap.getLayer('seg-solid')", timeout=60000)
        pg.add_style_tag(content=CSS)
        pg.evaluate("""(y) => { const t = document.createElement('div'); t.id = 'card-title';
            t.innerHTML = '<h1>Colorado Springs Passenger Rail Atlas</h1><p>Streetcars, steam railroads, the cog railway and the inclines, <span style="white-space:nowrap">1871\\u20131971</span>: every line traced to its sources.</p>';
            document.body.appendChild(t); const s = document.createElement('div'); s.id = 'card-serial'; s.textContent = 'N\\u00ba ' + y; document.body.appendChild(s);
            const m = window.__atlasMap; m.resize(); for (const l of ['photos', 'sight-line', 'sight-cam']) if (m.getLayer(l)) m.setLayoutProperty(l, 'visibility', 'none');
            m.jumpTo({center: [-104.888, 38.826], zoom: 11.75}); }""", YEAR)
        pg.evaluate("() => document.fonts.ready")
        pg.wait_for_function("() => document.fonts.check('64px \"League Gothic\"')", timeout=20000)
        pg.evaluate("() => new Promise(r => { const m = window.__atlasMap; m.once('idle', () => r()); m.triggerRepaint(); })")
        pg.wait_for_timeout(800)
        png = pg.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H})
        b.close()
    srv.shutdown()
    im = Image.open(io.BytesIO(png)).convert('RGB')
    assert im.size == (W, H), im.size
    for q in (88, 84, 80, 76, 72, 66):
        im.save(OUT, 'JPEG', quality=q, optimize=True, progressive=True)
        if os.path.getsize(OUT) <= MAX: break
    print(OUT, im.size, os.path.getsize(OUT), 'bytes, quality', q)

if __name__ == '__main__':
    main()
