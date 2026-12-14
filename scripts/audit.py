#!/usr/bin/env python3
"""Audit the source collection: manifest vs. disk, duplicates, rights consistency, catalog validity.
Writes catalog/audit-report.md and exits non-zero if hard errors are found.
Usage: python3 scripts/audit.py [--hash]   (--hash re-checks sha256 of every file; slow)"""
import json, os, sys, hashlib, collections, glob, csv
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; os.chdir(ROOT)
sys.path.insert(0, str(ROOT / 'scripts'))
from fetch_assets import COMMIT_BASES
HASH = '--hash' in sys.argv
# A clean checkout (CI, scripts/deploy.sh's worktree) has no media/local: it is git-ignored and never published. There a
# missing media/local file is expected; it is counted in a note instead of failing the audit. Any other error still fails.
NO_LOCAL = not os.path.isdir('media/local')
local_missing = []
M = [json.loads(l) for l in open('assets/manifest.jsonl')]
err, warn, info = [], [], []
ids = collections.Counter(r['asset_id'] for r in M)
for k, v in ids.items():
    if v > 1: err.append(f'duplicate asset_id {k} x{v}')
urls = collections.defaultdict(list)
for r in M:
    u = r.get('download_url') or r.get('source_page_url')
    # a crop or text layer made from another asset (derived_from) keeps its parent's URL as provenance; not a duplicate
    if u and not r.get('fetch_skip') and not r.get('derived_from'): urls[u].append(r['asset_id'])
for u, v in urls.items():
    if len(v) > 1: warn.append(f'same URL in {len(v)} assets: {v[:4]} {u[:90]}')
shas = collections.defaultdict(list)
status = collections.Counter(); seen_paths = set()
for r in M:
    a = r['asset_id']; lp = r.get('local_path'); mp = r.get('master_path')
    if r.get('fetch_skip'): status['skipped'] += 1; continue
    if not r.get('sha256'):
        status['failed' if r.get('error') else 'pending'] += 1
        (warn if r.get('error') else info).append(f'not downloaded: {a} ({(r.get("error") or "pending")[:60]})'); continue
    status['downloaded'] += 1
    if not lp or not os.path.exists(lp):
        if NO_LOCAL and lp and lp.startswith('media/local/'): local_missing.append(a)
        else: err.append(f'missing file for {a}: {lp}')
        continue
    seen_paths.add(lp)
    if mp:
        seen_paths.add(mp)
        if not os.path.exists(mp): warn.append(f'master missing for {a}: {mp}')
    public = lp.startswith('media/public/')
    eligible = r.get('pd_basis') in COMMIT_BASES and r.get('pd_evidence') and not r.get('keep_local')
    if public and not eligible: err.append(f'public file without eligible PD basis: {a}')
    if eligible and not public and not mp and lp.startswith('media/local/') and not r.get('keep_local'):
        warn.append(f'PD-eligible asset stored local without keep_local: {a}')
    shas[r['sha256']].append(a)
    if HASH and not mp:
        h = hashlib.sha256(open(lp, 'rb').read()).hexdigest()
        if h != r['sha256']: err.append(f'sha mismatch {a}')
for s, v in shas.items():
    if len(v) > 1: warn.append(f'identical content in {v}')
orph = []
for base in ('media/public', 'media/local'):
    for p in glob.glob(base + '/**/*', recursive=True):
        if os.path.isfile(p) and '/idx/' not in p and '/work/' not in p and '/field-' not in p and '/newspapers/gazette-' not in p and '/georef/' not in p and '/newspapers/pagecheck/' not in p and '/maps/geotiff/' not in p and '/gis/tl_' not in p and not p.endswith(('.part', '.DS_Store')) and p not in seen_paths:
            orph.append(p)
for p in orph: (err if p.startswith('media/public') else warn).append(f'orphan file not in manifest: {p}')
# catalog
cat_ids = collections.Counter(); bad = 0
for f in sorted(glob.glob('catalog/[0-9]*-*.jsonl')):
    for i, l in enumerate(open(f), 1):
        if not l.strip(): continue
        try: r = json.loads(l)
        except Exception: err.append(f'invalid JSON {f}:{i}'); bad += 1; continue
        cat_ids[r.get('id')] += 1
        if not r.get('url') and not r.get('title'): warn.append(f'catalog record with no url/title {f}:{i}')
for k, v in cat_ids.items():
    if v > 1: warn.append(f'duplicate catalog id {k} x{v}')
# data
rows = list(csv.DictReader(open('research/data/all-series.csv')))
nosrc = [r for r in rows if not (r.get('source_url') or '').strip()]
if nosrc:
    warn.append(f'{len(nosrc)} data values without source_url')
    pg = [r for r in nosrc if (r.get('source_page_or_table') or '').strip()]
    info.append(f'the {len(nosrc)} data values without source_url: {len(pg)} cite a printed page instead (no URL exists for a book page, '
                f'e.g. Cafky & Haney 1983 read on the owner\'s photographs); {len(nosrc) - len(pg)} cite nothing')
if local_missing:
    info.append(f'media/local is absent (a clean checkout): {len(local_missing)} downloaded assets kept only under media/local '
                f'were not checked; run the audit in the working copy that has media/local to check them')
public_bytes = sum(os.path.getsize(p) for p in glob.glob('media/public/**/*', recursive=True) if os.path.isfile(p))
rep = ['# Collection audit', '', f'- assets in manifest: {len(M)} ({dict(status)})',
       f'- public media: {public_bytes/1e6:.0f} MB', f'- catalog records: {sum(cat_ids.values())}', f'- data values: {len(rows)}',
       f'- errors: {len(err)}; warnings: {len(warn)}; notes: {len(info)}', '', '## Errors', *[f'- {e}' for e in err],
       '', '## Warnings', *[f'- {w}' for w in warn], '', '## Notes', *[f'- {i}' for i in info]]
open('catalog/audit-report.md', 'w').write('\n'.join(rep) + '\n')
print('\n'.join(rep[:8])); print('errors:', *err[:20], sep='\n  ')
sys.exit(1 if err else 0)
