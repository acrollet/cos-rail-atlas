#!/usr/bin/env python3
"""Publish page-check crops of Colorado Springs Gazette pages (published before 1931, public domain in the US)
as media/public/clippings/<date>-<event>.jpg and list them in assets/candidates/130-gazette-clippings.jsonl.
Input: CLIPS below (event id, issue date, page, crop file in media/local/work/verify/).
Crops are downsized to at most 1000 px wide (JPEG q72). Rerun after adding rows; then run merge_candidates."""
import json, hashlib, os
from PIL import Image
CLIPS = [  # event id, issue date, page, crop
    ('evt:2011760b', '1901-12-29', 1, 'v1901-12-29.jpg'), ('evt:415e3225', '1890-11-01', None, 'v1890-11-01.jpg'),
    ('evt:51f184a7', '1909-12-05', 5, 'pc-1909-12-05.jpg'), ('evt:768acca0', '1910-03-04', 1, 'pc-1910-03-04.jpg'),
    ('evt:7bed4b7d', '1910-03-09', 7, 'pc-1910-03-09.jpg'), ('evt:7bbf4040', '1906-02-25', 5, 'pc-1906-02-25.jpg'),
    ('evt:1143120d', '1911-01-25', 5, 'pc3-1143120d.jpg'), ('evt:544222f3', '1911-05-27', 5, 'pc2-544222f3.jpg'),
    ('evt:c6d3343d', '1913-03-15', 6, 'pc3-c6d3343d.jpg'), ('evt:94c0887c', '1903-01-01', 63, 'pc2-94c0887c.jpg'), ('evt:62b97e54', '1902-03-16', 4, 'pc-62b97e54.jpg'), ('evt:55f4cefe', '1892-01-01', 6, 'pc-55f4cefe.jpg'), ('evt:17570286', '1892-01-01', 15, 'pc-1892-01-01-lines.jpg'), ('evt:e086cf59', '1894-10-23', 8, 'pc-e086cf59.jpg'),
] + [(f'evt:{e}', d, p, f'pc-{e}.jpg') for e, d, p in [
    ('d1cdec3c', '1902-03-03', 5), ('55ff1f9c', '1903-01-08', 9), ('5affe25e', '1905-08-02', 5), ('4fc38f9d', '1906-05-20', 7),
    ('da7258b6', '1906-05-21', 6), ('1b60c8a0', '1906-08-06', 5), ('2b5e18ee', '1908-07-01', 6), ('73c43520', '1909-02-21', 7),
    ('392423a4', '1909-02-04', 4), ('1f168046', '1909-02-10', 5), ('6abd6fbf', '1910-06-22', 2), ('b1d704d1', '1910-06-26', 9),
    ('f8961ced', '1910-08-22', 2), ('8406d807', '1910-09-09', 2), ('1ac500ac', '1910-10-16', 4), ('cfcad3c3', '1911-02-22', 5),
    ('1df43958', '1911-02-24', 2), ('c502fef8', '1911-06-28', 4), ('aa53225a', '1911-07-09', 5), ('8f950e15', '1911-07-27', 3),
    ('47586a50', '1890-05-18', 1), ('3faa718c', '1890-07-13', 10), ('64678039', '1890-08-05', 1), ('8774be9b', '1895-09-03', 5),
    ('585a918e', '1901-03-21', 3), ('eb421ead', '1902-12-16', 2), ('5ddf3b32', '1902-12-20', 9), ('554c976d', '1909-04-06', 3),
    ('0e9a346c', '1910-06-07', 1)]]
os.makedirs('media/public/clippings', exist_ok=True)
out = []
for eid, d, page, src in CLIPS:
    ia = f'colorado-springs-gazette-{d}'; dst = f'media/public/clippings/{d}-{eid[4:]}.jpg'
    im = Image.open(f'media/local/work/verify/{src}').convert('L')
    if im.width > 1000: im = im.resize((1000, round(im.height * 1000 / im.width)))
    im.save(dst, quality=72, optimize=False)
    b = open(dst, 'rb').read()
    out.append({'asset_id': f'clip-{d}-{eid[4:]}', 'catalog_id': None, 'title': f'Colorado Springs Gazette {d}' + (f', p.{page}' if page else '') + ' (clipping)',
        'area': 'clippings', 'source_page_url': f'https://archive.org/details/{ia}', 'download_url': f'https://archive.org/download/{ia}/{ia}.pdf#page={page or 0}&event={eid}',
        'format': 'jpg', 'holder': 'Internet Archive (NewspaperArchive scan)', 'creator': 'Colorado Springs Gazette', 'date_created': d, 'published': True,
        'first_publication_year': int(d[:4]), 'rights_statement': None, 'rights_url': None, 'credit_line': f'Colorado Springs Gazette, {d}, via Internet Archive',
        'pd_basis': 'published-before-1931', 'pd_evidence': f'Newspaper issue published {d} in the United States, before 1931.',
        'notes': 'Crop of the page scan made to page-check the linked event; produced with scripts/pagecheck.py.', 'event_id': eid, 'page': page,
        'local_path': dst, 'committed': True, 'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b), 'content_type': 'image/jpeg', 'derived_from': 'page scan crop'})
with open('assets/candidates/130-gazette-clippings.jsonl', 'w') as f:
    for r in out: f.write(json.dumps(r) + '\n')
print(len(out), 'clippings;', round(sum(r['bytes'] for r in out) / 1e6, 1), 'MB')
