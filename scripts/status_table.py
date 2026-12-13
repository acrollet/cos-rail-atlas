#!/usr/bin/env python3
"""Rewrite the GOAL-2 check table at the top of docs/STATUS.md from docs/goal2-checks.csv.
The table sits between the markers <!-- goal2-table --> and <!-- /goal2-table -->."""
import csv, os
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
rows = list(csv.DictReader(open('docs/goal2-checks.csv')))
open_n = sum(r['state'] == 'open' for r in rows)
lines = ['<!-- goal2-table -->', '## Current state: GOAL-2 checks', '',
         f'Brief: [GOAL-2.md](GOAL-2.md). {sum(r["state"]=="met" for r in rows)} met, '
         f'{sum(r["state"]=="blocked" for r in rows)} blocked, {open_n} open.', '',
         '| Check | State | Evidence or reason | Unblock with |', '|---|---|---|---|']
for r in rows:
    lines.append(f"| {r['check']} | {r['state']} | {r['evidence']} | {r['unblock']} |")
import subprocess
lines += ['', '### Headline numbers', '']
if os.path.exists('atlas/dist/report.md'):
    keep = ('segments:', 'segments with', 'places:', 'events:', 'events linked', 'claims:', 'media:')
    for l in open('atlas/dist/report.md').read().split('\n## ')[0].splitlines():
        if l.startswith('- ') and l[2:].startswith(keep):
            lines.append(l)
out = subprocess.run(['python3', 'scripts/check_model.py'], capture_output=True, text=True).stdout
lines += ['', 'Length checks (scripts/check_model.py, run by every rebuild):', '']
lines += ['- ' + l.split(None, 1)[1] for l in out.splitlines() if l.startswith(('ok ', 'FAIL'))]
if os.path.exists('docs/goal2-caveats.md'):
    lines += ['', '### Open caveats', '', open('docs/goal2-caveats.md').read().strip()]
lines += ['', '<!-- /goal2-table -->']
block = '\n'.join(lines)
s = open('docs/STATUS.md').read()
a, b = '<!-- goal2-table -->', '<!-- /goal2-table -->'
if a in s:
    s = s[:s.index(a)] + block + s[s.index(b) + len(b):]
else:
    i = s.index('\n', s.index('# ')) + 1
    s = s[:i] + '\n' + block + '\n' + s[i:]
open('docs/STATUS.md', 'w').write(s)
print(f'table: {len(rows)} checks, {open_n} open')
