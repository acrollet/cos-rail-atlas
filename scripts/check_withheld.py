#!/usr/bin/env python3
"""Guard against re-publishing what the 2026-12-14 history rewrite withheld (GOAL-5 A2, second CI job).

Fails (exit 1) if any of these reappears in the tracked tree:
  1. a withheld file: any tracked path under media/local/ (git-ignored; catches `git add -f`), any tracked file named
     like a withheld asset, or any tracked file whose sha256 equals a withheld file's (scripts/withheld-guard.json:
     the seven 1910 D&RG employee-timetable images now kept only in media/local/withheld/);
  2. a removed search snippet: each Internet Archive full-text hit that carried a "snippets_removed" marker
     (post-1930 or undated works; pinned by id in withheld-guard.json) must keep the marker and an empty
     highlight text, and its block in the excerpts file may hold only the removal note.
The guard file holds ids and hashes only, never the withheld text or images.
With --history it also checks every commit reachable from any ref: no blob equal to a withheld file (git blob id) and
no path under media/local/ or named like a withheld asset (CI checks out the full history for this).
Usage: python3 scripts/check_withheld.py [--history] [--write-guard]
  --write-guard  (re)write scripts/withheld-guard.json from the current tree (the lead only, after a deliberate change)."""
import hashlib, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
GUARD = 'scripts/withheld-guard.json'
FTS = 'research/harvest/ia-fts/csi.json'
EXCERPTS = 'research/harvest/ia-fts/csi-excerpts.txt'
MARK = 'snippets_removed'


def manifest():
    return [json.loads(l) for l in open('assets/manifest.jsonl', encoding='utf-8') if l.strip()]


if '--write-guard' in sys.argv:
    old = {f['asset_id']: f for f in json.load(open(GUARD))['files']} if os.path.exists(GUARD) else {}
    blob = lambda p, a: (subprocess.run(['git', 'hash-object', p], capture_output=True, text=True).stdout.strip()
                         if os.path.exists(p) else old.get(a, {}).get('git_blob'))
    files = [{'asset_id': r['asset_id'], 'name': os.path.basename(r['local_path']), 'sha256': r['sha256'],
              'git_blob': blob(r['local_path'], r['asset_id'])}
             for r in manifest() if (r.get('local_path') or '').startswith('media/local/withheld/') and r.get('sha256')]
    hits = sorted({h['id'] for h in json.load(open(FTS, encoding='utf-8'))['hits'] if MARK in h})
    json.dump({'note': 'Withheld at the 2026-12-14 history rewrite; checked by scripts/check_withheld.py. Ids and hashes only.',
               'files': files, 'snippet_hits': {FTS: hits}}, open(GUARD, 'w'), indent=1)
    print(f'wrote {GUARD}: {len(files)} files, {len(hits)} snippet-free hits')
    sys.exit(0)

G = json.load(open(GUARD, encoding='utf-8'))
bad = []
tracked = subprocess.run(['git', 'ls-files', '-z'], capture_output=True, check=True).stdout.decode().split('\0')
tracked = [t for t in tracked if t]
names = {f['name']: f['asset_id'] for f in G['files']}
shas = {f['sha256']: f['asset_id'] for f in G['files']}
for t in tracked:
    if t.startswith('media/local/'): bad.append(f'{t}: media/local is never committed')
    if os.path.basename(t) in names: bad.append(f'{t}: named like withheld asset {names[os.path.basename(t)]}')
# hash only the files that could be one of the withheld images (same size class: images and PDFs under media/, assets/)
n_hashed = 0
for t in tracked:
    if t.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.tif', '.tiff', '.pdf')) and os.path.isfile(t):
        h = hashlib.sha256(open(t, 'rb').read()).hexdigest(); n_hashed += 1
        if h in shas: bad.append(f'{t}: same content as withheld asset {shas[h]}')
n_hits = 0
for path, ids in G['snippet_hits'].items():
    want = set(ids)
    hits = {h['id']: h for h in json.load(open(path, encoding='utf-8'))['hits'] if h['id'] in want}
    for i in sorted(want):
        h = hits.get(i)
        if h is None: continue   # a hit dropped from the harvest is fine
        n_hits += 1
        if MARK not in h: bad.append(f'{path}: hit {i} lost its "{MARK}" marker')
        txt = (h.get('highlight') or {}).get('text') or []
        if any(str(x).strip() for x in txt): bad.append(f'{path}: hit {i} has snippet text again ({len(txt)} snippets)')
        extra = [k for k in h if k not in ('id', 'title', 'year', 'date', 'collection', 'highlight', MARK)]
        if extra: bad.append(f'{path}: hit {i} has new fields {extra}')
    if os.path.exists(EXCERPTS):
        # a block for a pinned hit may hold only the removal note, "(excerpts removed before public release: ...)"
        for blk in re.split(r'^### ', open(EXCERPTS, encoding='utf-8').read(), flags=re.M)[1:]:
            i, _, body = blk.partition('\n')
            body = [l for l in body.splitlines() if l.strip() and l.strip() != '---']
            if i.strip() in want and not (len(body) == 1 and body[0].startswith('(excerpts removed before public release')):
                bad.append(f'{EXCERPTS}: excerpt text again for {i.strip()}')
n_obj = 0
if '--history' in sys.argv:
    blobs = {f['git_blob']: f['asset_id'] for f in G['files'] if f.get('git_blob')}
    out = subprocess.run(['git', 'rev-list', '--objects', '--all'], capture_output=True, check=True).stdout.decode(errors='replace')
    for line in out.splitlines():
        n_obj += 1
        oid, _, path = line.partition(' ')
        if oid in blobs: bad.append(f'history: blob {oid} ({path or "no path"}) is withheld asset {blobs[oid]}')
        if path.startswith('media/local/'): bad.append(f'history: {path} under media/local was committed')
        if os.path.basename(path) in names: bad.append(f'history: {path} named like withheld asset {names[os.path.basename(path)]}')
for b in bad: print('FAIL', b)
print(f'withheld guard: {len(tracked)} tracked files, {n_hashed} media files hashed against {len(shas)} withheld images, '
      f'{n_hits} snippet-free hits checked' + (f'; {n_obj} objects in history checked' if n_obj else '') + f'; {len(bad)} problem(s)')
sys.exit(1 if bad else 0)
