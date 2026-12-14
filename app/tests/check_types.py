#!/usr/bin/env python3
"""Check a built atlas bundle against the field names in src/data/types.ts (docs/DATA-MODEL.md, GOAL-2 F4).
Usage: python3 tests/check_types.py [path/to/atlas.json]. Exits non-zero if an entity carries a key the types
do not declare, or lacks a required (non-optional) one."""
import json, re, sys, os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, '..', 'src', 'data', 'types.ts')).read()
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'public', 'data', 'atlas.json')
A = json.load(open(path))

def fields(name):
    i = src.index('{', src.index('export interface ' + name + ' ')) + 1
    depth, j, top = 1, i, []
    while depth:                      # keep only the interface's own level, not nested object types
        c = src[j]
        if c == '{': depth += 1
        elif c == '}': depth -= 1
        elif depth == 1: top.append(c)
        if c in '{}' and depth == 1 and c == '}': top.append(' ')
        j += 1
    body = ''.join(top)
    req, opt = set(), set()
    for m in re.finditer(r'(?:^|[;\n{]|\s)(\w+)(\?)?:', body):
        (opt if m.group(2) else req).add(m.group(1))
    return req, opt

KINDS = {'sources': 'Source', 'media': 'Media', 'segments': 'Segment', 'operators': 'Operator', 'places': 'Place', 'events': 'AtlasEvent', 'series': 'Series', 'vehicles': 'Vehicle', 'routes': 'Route', 'stories': 'Story'}
bad = []
top_req, _ = fields('Atlas')
if set(A) != top_req:
    bad.append(f'top level: bundle has {sorted(set(A) - top_req)} extra, {sorted(top_req - set(A))} missing')
for kind, iface in KINDS.items():
    req, opt = fields(iface)
    for k, v in A[kind].items():
        keys = set(v)
        if keys - req - opt or req - keys:
            bad.append(f'{kind} {k}: extra {sorted(keys - req - opt)}, missing {sorted(req - keys)}')
            break
req, opt = fields('Service')
for c in A['services']:
    if set(c) - req - opt or req - set(c):
        bad.append(f'services: extra {sorted(set(c) - req - opt)}, missing {sorted(req - set(c))}'); break
req, opt = fields('Claim')
for c in A['claims'][:50]:
    if set(c) - req - opt or req - set(c):
        bad.append(f'claims: extra {sorted(set(c) - req - opt)}, missing {sorted(req - set(c))}'); break
# check status: one of the values CheckStatus declares (page, ocr, secondary, unreachable, none)
_cs = set(re.findall(r"'(\w+)'", re.search(r'export type CheckStatus = ([^;]+);', src).group(1)))
_badcs = sorted({str(e.get('checked')) for e in A['events'].values() if e.get('checked') not in _cs})
if _badcs: bad.append(f'events: checked values not in CheckStatus {sorted(_cs)}: {_badcs}')
# visual review 2, A5: estimated place dates carry a flag per end and a basis; every place has both ends
for k, p in A['places'].items():
    est = p.get('date_estimated')
    if not isinstance(est, list) or set(est) - {'from', 'to'}:
        bad.append(f'places {k}: date_estimated must be a list of "from"/"to", got {est!r}')
    elif est and not str(p.get('date_basis') or '').strip():
        bad.append(f'places {k}: estimated dates without a date_basis')
    for end in ('valid_from', 'valid_to'):
        if (p.get(end) or {}).get('precision') in (None, 'unknown'):
            bad.append(f'places {k}: no {end} (give a best guess and mark it date_estimated)')
# owner feedback 2026-12-13: every event has a plain headline of at most 80 characters
for k, e in A['events'].items():
    h = e.get('headline')
    if not isinstance(h, str) or not h.strip() or len(h) > 80:
        bad.append(f'events {k}: headline missing or over 80 characters ({h!r})'); break
for b in bad: print('FAIL', b)
print(f'check_types: {len(bad)} problem(s) in {path}')
sys.exit(1 if bad else 0)
