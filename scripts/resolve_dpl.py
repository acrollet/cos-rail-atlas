#!/usr/bin/env python3
"""Slowly resolve Denver Public Library item pages (node ids) to image asset ids, title, date and rights.
Reads research/harvest/dpl-2026-12-12.json ("new" ids); appends to research/harvest/dpl-2026-12-12-resolved.jsonl.
One request every 6 seconds; stops at once on a human-verification page. Approved by the repo owner 2026-12-12."""
import json, re, time, subprocess, html, os
H = json.load(open('research/harvest/dpl-2026-12-12.json'))
outf = 'research/harvest/dpl-2026-12-12-resolved.jsonl'
done = {json.loads(l)['node'] for l in open(outf)} if os.path.exists(outf) else set()
t0 = time.time()
for n in H['new']:
    if n in done:
        continue
    if time.time() - t0 > 150:
        break
    p = subprocess.run(['curl', '-s', '--max-time', '20', f'https://digital.denverlibrary.org/nodes/view/{n}'], capture_output=True, text=True).stdout
    if 'Human Verification' in p[:3000] or 'confirm you are human' in p:
        print('BLOCKED at', n); break
    a = (re.search(r'assets/display/(\d+)-', p) or [None, None])[1]
    t = re.sub(r'<[^>]+>', '', html.unescape((re.search(r'<h1[^>]*>(.*?)</h1>', p, re.S) or [None, ''])[1])).strip()
    rights = (re.search(r'rightsstatements\.org/vocab/([A-Za-z-]+)/', p) or [None, None])[1]
    r = dict(node=n, asset=a, title=t, rights=rights)
    open(outf, 'a').write(json.dumps(r) + '\n'); print(n, a, rights, t[:60])
    time.sleep(6)
