#!/usr/bin/env python3
"""Run only the GOAL-4 checks of tests/goal4_checks.py (the full suite runs them from tests/parity.py).
Usage: python3 tests/run_goal4.py [dist] [check ...]   checks: topo_tiles (default: all)"""
import sys, os, functools, threading, http.server, socketserver
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import goal4_checks as G
DIST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'dist'); names = sys.argv[2:]; G._DIST[0] = DIST
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=DIST)); threading.Thread(target=s.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{s.server_address[1]}/index.html'; res = []; errors = []
def check(n, ok, d=''): res.append(ok); print(('PASS ' if ok else 'FAIL ') + n + (f' ({d})' if d else ''))
with sync_playwright() as p:
    b = p.webkit.launch() if os.environ.get('ATLAS_BROWSER') == 'webkit' else p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for n in names or G.ALL:
        getattr(G, 'run_' + n)(b, base, check, errors)
    check('no page errors', not errors, '; '.join(errors[:3]))
    b.close()
print(f'{sum(res)} of {len(res)} passed'); sys.exit(0 if all(res) else 1)
