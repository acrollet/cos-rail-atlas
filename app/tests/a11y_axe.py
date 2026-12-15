#!/usr/bin/env python3
"""GOAL-4 D6: accessibility re-check. axe-core (a dev dependency, read from node_modules and injected by the test; the app
never fetches it) on six views with reduced motion on: the map, a selection panel, the full timeline, the About dialog, the
Day view controls and the phone layout. Passes when axe reports no serious or critical violation (WCAG 2.0-2.2 A and AA
rules). Keyboard-only flows: Escape closes About and returns focus; Back from a selection returns focus to the tab list;
the Day play button works with Space and, with reduced motion, says play steps between printed times; the timeline search
is reached and used by keyboard.
Usage: python3 tests/a11y_axe.py [dist]   (ATLAS_BROWSER=webkit runs it in WebKit)"""
from nav import open_at   # GOAL-5 A3: a full load without reload() (tests/nav.py)
import sys, os, json, functools, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist'))
AXE = os.path.join(HERE, '..', 'node_modules', 'axe-core', 'axe.min.js')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=DIST)); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
READY = "() => window.__atlasMap && window.__atlasMap.loaded() && document.querySelector('#side h2, .tl-head, .about')"
VIEWS = [('map 1907', '#date=1907-07-01&view=map', None, None),
         ('selection panel (segment)', '#date=1925-06-01&view=map&sel=seg:cheyenne-1', None, '#back'),
         ('full timeline', '#date=1903-07-01&view=timeline', None, '.tl-pic, .tl-year, article'),
         ('About dialog', '#date=1907-07-01&view=map&about', None, '.about'),
         ('Day view controls', '#date=1909-12-01&view=day&t=1157', None, '#day-play'),
         ('phone map and sheet (390 x 844)', '#date=1907-07-01&view=map', {'width': 390, 'height': 844}, None),
         # GOAL-5 B1: a guided story's card (a step's cited event opened), its timeline step, and its list dialog
         ('story card (map step)', '#view=story&story=stratton-1901-02&step=4', None, '.story #story-h'),
         ('story card over the timeline', '#view=story&story=last-cars-1932&step=1', None, '#story-float #story-h'),
         ('phone story card (390 x 844)', '#view=story&story=day-1903&step=2', {'width': 390, 'height': 844}, '.story #story-h')]
results = []
def check(n, ok, d=''): results.append(ok); print(('PASS ' if ok else 'FAIL ') + n + (f' ({d})' if d else ''))
with sync_playwright() as p:
    wk = os.environ.get('ATLAS_BROWSER') == 'webkit'
    b = p.webkit.launch() if wk else p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    outside = []
    for name, h, vp, sel in VIEWS:
        mob = bool(vp)
        c = b.new_context(viewport=vp or {'width': 1440, 'height': 900}, reduced_motion='reduce', is_mobile=mob and not wk, has_touch=mob)
        pg = c.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('request', lambda r: outside.append(r.url) if not r.url.startswith(('http://127.0.0.1', 'data:', 'blob:')) else None)
        pg.goto(base + h); pg.wait_for_selector(sel or '#side h2', timeout=30000); pg.wait_for_timeout(1200)
        pg.add_script_tag(path=AXE)
        r = pg.evaluate("""() => axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']}, resultTypes: ['violations']})
            .then(r => r.violations.map(v => ({id: v.id, impact: v.impact, n: v.nodes.length, t: v.nodes.slice(0, 2).map(x => x.target.join(' '))})))""")
        bad = [v for v in r if v['impact'] in ('serious', 'critical')]
        check(f'D6 axe: {name}: no serious or critical violation', not bad and not errs, f"{len(r)} violations in all ({', '.join(v['id'] + ':' + str(v['impact']) for v in r) or 'none'}); serious/critical {bad[:3]}; errors {errs[:2]}")
        c.close()
    # keyboard-only flows, reduced motion
    c = b.new_context(viewport={'width': 1440, 'height': 900}, reduced_motion='reduce'); pg = c.new_page()
    pg.goto(base + '#date=1907-07-01&view=map&about'); pg.wait_for_selector('.about'); pg.wait_for_timeout(400)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    ab = pg.evaluate("() => [!!document.querySelector('.about'), document.activeElement && document.activeElement.className]")
    open_at(pg, base + '#date=1925-06-01&view=map&sel=seg:cheyenne-1'); pg.wait_for_selector('#back'); pg.wait_for_timeout(500)
    pg.focus('#back'); pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    bk = pg.evaluate("() => [document.querySelector('#back') ? 'still selected' : 'cleared', document.activeElement && document.activeElement.getAttribute('role'), location.hash.includes('sel=')]")
    open_at(pg, base + '#date=1909-12-01&view=day&t=1150'); pg.wait_for_selector('#day-play'); pg.wait_for_timeout(500)
    pg.focus('#day-play'); pg.keyboard.press('Space'); pg.wait_for_timeout(500)
    dy = pg.evaluate("() => [document.getElementById('day-play').getAttribute('aria-pressed'), !!document.getElementById('day-rm')]")
    pg.keyboard.press('Space')
    open_at(pg, base + '#date=1903-07-01&view=timeline'); pg.wait_for_selector('article', timeout=30000); pg.wait_for_timeout(500)
    found = None
    for _ in range(25):
        pg.keyboard.press('Tab')
        a = pg.evaluate("() => { const e = document.activeElement; return e ? [e.tagName, e.getAttribute('type'), e.id] : null; }")
        if a and a[0] == 'INPUT' and a[1] in ('search', 'text'): found = a; break
    if found:
        pg.keyboard.type('Broadmoor'); pg.wait_for_timeout(800)
    tl = pg.evaluate("() => document.querySelectorAll('article').length")
    c.close(); b.close()
check('D6 keyboard: Escape closes About and returns focus to its control', ab[0] is False and 'about-b' in (ab[1] or ''), str(ab))
check('D6 keyboard: Back from a selection (Enter) clears it and puts focus on the tab list', bk[0] == 'cleared' and bk[1] == 'tab' and not bk[2], str(bk))
check('D6 keyboard + reduced motion: Day play toggles with Space and says it steps between printed times', dy == ['true', True], str(dy))
check('D6 keyboard: the timeline search is reached by Tab and filters as typed', bool(found) and tl > 0, f'{found}, {tl} items for Broadmoor')
check('D6: no outside requests (axe-core is injected from node_modules by the test, never fetched by the app)', not outside, str(outside[:3]))
srv.shutdown()
print(f'{sum(results)} of {len(results)} accessibility checks passed'); sys.exit(0 if all(results) else 1)
