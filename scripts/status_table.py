#!/usr/bin/env python3
"""Rewrite the GOAL-3 section at the top of docs/STATUS.md from docs/goal3-checks.csv.

The GOAL-3 section sits between <!-- goal3-table --> and <!-- /goal3-table --> and is
regenerated on every run (check table, headline numbers, open caveats from
docs/goal3-caveats.md). The GOAL-2 section (<!-- goal2-table --> ... <!-- /goal2-table -->)
is kept below it as a record of that run and is not regenerated."""
import csv, json, os, subprocess
os.chdir(os.path.join(os.path.dirname(__file__), '..'))

rows = list(csv.DictReader(open('docs/goal3-checks.csv')))
n = {s: sum(r['state'] == s for r in rows) for s in ('met', 'blocked', 'open')}
lines = ['<!-- goal3-table -->', '## Current state: GOAL-3 checks', '',
         f"Brief: [GOAL-3.md](GOAL-3.md). {n['met']} met, {n['blocked']} blocked, {n['open']} open.", '',
         '| Check | State | Evidence or reason | Unblock with |', '|---|---|---|---|']
for r in rows:
    cell = lambda s: (s or '').replace('|', '/').replace('\n', ' ')
    lines.append(f"| {cell(r['check'])} | {r['state']} | {cell(r['evidence'])} | {cell(r['unblock'])} |")

lines += ['', '### Headline numbers', '']
if os.path.exists('atlas/dist/report.md'):
    keep = ('segments:', 'segments with', 'places:', 'events:', 'events linked', 'claims:', 'media:',
            'routes as operated', 'services:')
    for l in open('atlas/dist/report.md').read().split('\n## ')[0].splitlines():
        if l.startswith('- ') and l[2:].startswith(keep):
            lines.append(l)
# GOAL-3 additions: positioned photos, street base, labels, models
try:
    A = json.load(open('atlas/dist/atlas.json'))
    inside = [m for m in A['media'].values() if m.get('camera') and m.get('publishable')
              and -104.935 < m['camera']['lon'] < -104.745 and 38.775 < m['camera']['lat'] < 38.895]
    lines.append(f'- positioned public-domain photos inside the map area: {len(inside)}')
except Exception:
    pass
pub = 'app/public/data'
try:
    L = json.load(open(f'{pub}/labels.json'))
    lines.append(f"- street labels: {len(L)} ({sum(1 for f in L if f.get('alt'))} with a historic name)")
    M = json.load(open(f'{pub}/models.json'))['models']
    lines.append(f'- 3D models: {len(M)}')
    lines.append(f"- georeferenced Sanborn 1907 sheets: {len(json.load(open(f'{pub}/layers.json'))['sanborn'])}")
except Exception as e:
    lines.append(f'- (app data not built: {type(e).__name__})')

out = subprocess.run(['python3', 'scripts/check_model.py'], capture_output=True, text=True).stdout
lines += ['', 'Length and geometry checks (scripts/check_model.py, run by every rebuild):', '']
lines += ['- ' + l.split(None, 1)[1] for l in out.splitlines() if l.startswith(('ok ', 'FAIL'))]
if os.path.exists('docs/goal3-caveats.md'):
    lines += ['', '### Open caveats', '', open('docs/goal3-caveats.md').read().strip()]
lines += ['', '<!-- /goal3-table -->']
block = '\n'.join(lines)

s = open('docs/STATUS.md').read()
a, b = '<!-- goal3-table -->', '<!-- /goal3-table -->'
if a in s:
    s = s[:s.index(a)] + block + s[s.index(b) + len(b):]
else:
    g = '<!-- goal2-table -->'
    i = s.index(g) if g in s else s.index('\n', s.index('# ')) + 1
    s = s[:i] + block + '\n\n' + s[i:]
# the GOAL-2 section is a record of that run
s = s.replace('## Current state: GOAL-2 checks',
              '## GOAL-2 checks (run of 2026-12-12/13; kept as a record)\n\n'
              '*Numbers in this section are as at the end of GOAL-2 or the last regeneration before GOAL-3; '
              'the GOAL-3 section above is current.*')
open('docs/STATUS.md', 'w').write(s)
print(f"table: {len(rows)} checks, {n['open']} open")

# GOAL-4 section (added 2026-12-13): written above the GOAL-3 section when docs/goal4-checks.csv exists
if os.path.exists('docs/goal4-checks.csv'):
    r4 = list(csv.DictReader(open('docs/goal4-checks.csv')))
    n4 = {s: sum(r['state'] == s for r in r4) for s in ('met', 'blocked', 'open')}
    g4 = ['<!-- goal4-table -->', '## Current state: GOAL-4 checks', '',
          f"Brief: [GOAL-4.md](GOAL-4.md). {n4['met']} met, {n4['blocked']} blocked, {n4['open']} open.", '',
          '| Check | State | Evidence or reason | Unblock with |', '|---|---|---|---|']
    for r in r4:
        c = lambda s: (s or '').replace('|', '/').replace('\n', ' ')
        g4.append(f"| {c(r['check'])} | {r['state']} | {c(r['evidence'])} | {c(r['unblock'])} |")
    g4.append('<!-- /goal4-table -->')
    st = open('docs/STATUS.md').read()
    if '<!-- goal4-table -->' in st:
        a = st.index('<!-- goal4-table -->'); b = st.index('<!-- /goal4-table -->') + len('<!-- /goal4-table -->')
        st = st[:a] + '\n'.join(g4) + st[b:]
    else:
        i = st.index('<!-- goal3-table -->')
        st = st[:i] + '\n'.join(g4) + '\n\n' + st[i:]
    open('docs/STATUS.md', 'w').write(st)

# GOAL-5 section (added 2026-12-14): written above the GOAL-4 section when docs/goal5-checks.csv exists
if os.path.exists('docs/goal5-checks.csv'):
    r5 = list(csv.DictReader(open('docs/goal5-checks.csv')))
    n5 = {s: sum(r['state'] == s for r in r5) for s in ('met', 'blocked', 'open')}
    g5 = ['<!-- goal5-table -->', '## Current state: GOAL-5 checks', '',
          f"Brief: [GOAL-5.md](GOAL-5.md). {n5['met']} met, {n5['blocked']} blocked, {n5['open']} open.", '',
          '| Check | State | Evidence or reason | Unblock with |', '|---|---|---|---|']
    for r in r5:
        c = lambda s: (s or '').replace('|', '/').replace('\n', ' ')
        g5.append(f"| {c(r['check'])} | {r['state']} | {c(r['evidence'])} | {c(r['unblock'])} |")
    g5.append('<!-- /goal5-table -->')
    st = open('docs/STATUS.md').read()
    if '<!-- goal5-table -->' in st:
        a = st.index('<!-- goal5-table -->'); b = st.index('<!-- /goal5-table -->') + len('<!-- /goal5-table -->')
        st = st[:a] + '\n'.join(g5) + st[b:]
    else:
        i = st.index('<!-- goal4-table -->') if '<!-- goal4-table -->' in st else st.index('<!-- goal3-table -->')
        st = st[:i] + '\n'.join(g5) + '\n\n' + st[i:]
    open('docs/STATUS.md', 'w').write(st)
