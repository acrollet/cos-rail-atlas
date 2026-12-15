#!/usr/bin/env python3
"""GOAL-4 D5: the parity suite in Playwright WebKit (Safari's engine), including the history-write counts (Safari throws
past 100 history writes in 10 s). Runs tests/parity.py with ATLAS_BROWSER=webkit and tests/a11y_axe.py and tests/story_checks.py (GOAL-5 B3) likewise.
A failure listed in KNOWN (with its reason) is reported but does not fail the run; any other failure does.
Usage: python3 tests/webkit_checks.py [dist]"""
import os, sys, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist'))
# check-name prefix -> why it fails in headless WebKit on Linux and not in Safari (or what is left to fix)
KNOWN = {
}
env = dict(os.environ, ATLAS_BROWSER='webkit')
out = ''
for t in ('parity.py', 'a11y_axe.py', 'story_checks.py'):
    r = subprocess.run([sys.executable, os.path.join(HERE, t), DIST], env=env, capture_output=True, text=True, timeout=3600)
    out += r.stdout
    tail = [l for l in r.stdout.splitlines() if 'checks passed' in l]
    print(f'{t}: exit {r.returncode}; ' + (tail[-1] if tail else 'no summary line'))
    if r.returncode != 0 and not any(l.startswith('FAIL ') for l in r.stdout.splitlines()):
        out += f'\nFAIL {t} stopped before its summary: ' + ' '.join(r.stderr.strip().splitlines()[-3:])
fails = [l[5:] for l in out.splitlines() if l.startswith('FAIL ')]
passes = sum(1 for l in out.splitlines() if l.startswith('PASS '))
listed = [f for f in fails if any(f.startswith(k) for k in KNOWN)]
new = [f for f in fails if f not in listed]
# retries taken by the tests' own fallbacks, and the page-error line, so a run that passed by retrying shows it (GOAL-5 A3)
for l in out.splitlines():
    if l.startswith('NOTE ') or 'no page errors' in l: print(l[:300])
for f in listed: print('KNOWN', f[:160], '--', next(v for k, v in KNOWN.items() if f.startswith(k)))
for f in new: print('FAIL', f[:300])
print(f'WebKit: {passes} passed, {len(listed)} known failures listed, {len(new)} other failures')
sys.exit(1 if new else 0)
