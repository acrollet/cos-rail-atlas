#!/usr/bin/env python3
"""Append a page-check note to track events by id, in every research/track-events/*.csv that holds them.
Usage: python3 scripts/mark_checked.py evt:xxxxxxxx "note" [evt:yyyyyyyy "note" ...]
The note is prefixed with 'page-checked YYYY-MM-DD:'; in all-track-events.csv the checked/checked_how/checked_on columns are set too (build_atlas.py reads those).
Ids are recomputed the way build_atlas.py does, so this never edits the id-bearing fields."""
import csv, glob, hashlib, sys, datetime
def eid(r): return 'evt:' + hashlib.sha1('|'.join(r.get(k, '') or '' for k in ('line', 'segment_streets', 'event', 'date', 'source_page_or_table')).encode()).hexdigest()[:8]
pairs = dict(zip(sys.argv[1::2], sys.argv[2::2])); today = datetime.date.today().isoformat(); hit = set()
for f in glob.glob('research/track-events/*.csv'):
    rows = list(csv.DictReader(open(f)))
    if not rows: continue
    F = list(rows[0].keys()); ch = False
    for r in rows:
        k = eid(r)
        if k in pairs and 'page-checked' not in (r.get('notes') or ''):
            r['notes'] = ((r['notes'] + '; ') if r['notes'] else '') + f'page-checked {today}: {pairs[k]}'; ch = True; hit.add(k)
            if 'checked' in F: r.update({'checked': 'page', 'checked_how': pairs[k], 'checked_on': today})  # explicit columns in all-track-events.csv
    if ch:
        w = csv.DictWriter(open(f, 'w', newline=''), fieldnames=F); w.writeheader(); w.writerows(rows)
print('marked', len(hit), 'of', len(pairs), 'missing:', sorted(set(pairs) - hit))
