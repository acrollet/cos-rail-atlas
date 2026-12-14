#!/bin/sh
# Check a deployed copy of the atlas (docs/GOAL-5.md A6; docs/HOW-TO-RUN.md section 4).
# Usage: sh scripts/check_live.sh <url> [--dist <dir>]
#   <url>         the site's address, e.g. https://cos-rail-atlas.rollett.org/
#   --dist <dir>  a local build of the same commit (app/dist); every fetched file is then compared with it by sha256,
#                 and the files to fetch are taken from it (every data file, ten media files spread over the folder)
# Fetches the home page, every hashed asset it names, preview-card.jpg, the data files, ten media files, the site
# basics (robots.txt, sitemap.xml, the 404 page for a missing path) and the open-data downloads. Prints one line per
# file (ok, MISS = not fetched or wrong status, DIFF = differs from --dist) and exits non-zero on any MISS or DIFF.
# Needs curl and python3 (standard library only).
set -e
[ $# -ge 1 ] || { sed -n '2,10p' "$0"; exit 2; }
URL="$1"; shift
DIST=""
while [ $# -gt 0 ]; do case "$1" in --dist) DIST="$2"; shift 2;; *) echo "unknown option $1"; exit 2;; esac; done
[ -z "$DIST" ] || [ -f "$DIST/index.html" ] || { echo "--dist $DIST: no index.html there"; exit 2; }
command -v curl >/dev/null || { echo "check_live.sh needs curl"; exit 2; }
exec python3 - "$URL" "$DIST" <<'PY'
import hashlib, json, os, re, subprocess, sys, tempfile, urllib.parse
url, dist = sys.argv[1], sys.argv[2]
if not url.endswith('/'): url += '/'
tmp = tempfile.mkdtemp(prefix='check-live-')
rows, bad = [], 0

def fetch(rel, want=200):
    """GET url+rel into a temp file; returns (status, path or None)."""
    out = os.path.join(tmp, re.sub(r'[^A-Za-z0-9._-]', '_', rel) or 'index')
    r = subprocess.run(['curl', '-sS', '-L', '--max-time', '60', '-o', out, '-w', '%{http_code}', url + urllib.parse.quote(rel, safe='/:')],
                       capture_output=True, text=True)
    code = int(r.stdout.strip() or 0) if r.stdout.strip().isdigit() else 0
    return code, (out if os.path.exists(out) else None), r.stderr.strip()

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def check(rel, group, want=200, compare=True):
    global bad
    code, p, err = fetch(rel)
    size = os.path.getsize(p) if p else 0
    if code != want:
        bad += 1; rows.append(f'MISS {group:8} {rel} (HTTP {code or "none"}{", " + err[:80] if err else ""})'); return None
    if dist and compare:
        lp = os.path.join(dist, rel or 'index.html')
        if not os.path.isfile(lp):
            bad += 1; rows.append(f'DIFF {group:8} {rel} (served, {size} bytes; not in --dist)'); return p
        if sha(lp) != sha(p):
            bad += 1; rows.append(f'DIFF {group:8} {rel} (served {size} bytes, sha256 {sha(p)[:12]}; --dist {os.path.getsize(lp)} bytes, {sha(lp)[:12]})'); return p
    rows.append(f'ok   {group:8} {rel} ({size} bytes)')
    return p

home = check('', 'home')
html = open(home, encoding='utf-8', errors='replace').read() if home else ''
named = sorted(set(re.findall(r'(?:src|href)="\.?/?(assets/[^"]+)"', html)))
if home and not named:
    bad += 1; rows.append('MISS assets   (the home page names no assets/ files)')
if dist:
    local = sorted(set(re.findall(r'(?:src|href)="\.?/?(assets/[^"]+)"', open(os.path.join(dist, 'index.html'), encoding='utf-8').read())))
    for a in sorted(set(local) - set(named)): bad += 1; rows.append(f'DIFF assets   {a} (named by --dist index.html, not by the served page)')
# every hashed asset the page names, and the chunks they import (code-split views), found in the served JS
seen = set()
queue = list(named)
while queue:
    a = queue.pop(0)
    if a in seen: continue
    seen.add(a)
    p = check(a, 'assets')
    if p and a.endswith(('.js', '.css')):
        txt = open(p, encoding='utf-8', errors='replace').read()
        for m in re.findall(r'["\'`(]\./([A-Za-z0-9_.-]+\.(?:js|css|woff2|png|svg))["\'`)]', txt):
            queue.append('assets/' + m)
check('preview-card.jpg', 'card')

# data files: everything under --dist/data (open data included), else the files the app loads
if dist:
    data = sorted(os.path.relpath(os.path.join(r, f), dist) for r, _, fs in os.walk(os.path.join(dist, 'data')) for f in fs)
else:
    data = [f'data/{f}.json' for f in ('atlas', 'layers', 'roads', 'models', 'schematic', 'labels', 'ends', 'day-params', 'photos', 'draw')]
    data += [f'data/open/{f}' for f in ('README.txt', 'lines.geojson', 'places.geojson', 'events.csv', 'routes.csv', 'sources.csv')]
for d in data: check(d, 'data')

# ten media files: spread over the --dist media folder, else the first ten photos the served photos.json lists
if dist:
    media = sorted(os.path.relpath(os.path.join(r, f), dist) for r, _, fs in os.walk(os.path.join(dist, 'media')) for f in fs)
    media = [media[i * len(media) // 10] for i in range(10)] if len(media) >= 10 else media
else:
    media = []
    code, p, _ = fetch('data/photos.json')
    if code == 200:
        ph = json.load(open(p))
        for k in sorted(ph)[:5]: media += [ph[k]['thumb'], ph[k]['full']]
for m in media: check(m, 'media')
if len(media) < 10: bad += 1; rows.append(f'MISS media    (only {len(media)} media files to check)')

# site basics (GOAL-5 A5): robots.txt, sitemap.xml, and a 404 status for a missing path
# robots.txt: Cloudflare's managed robots.txt (content signals) may be put in front of the site's own, so the served file
# need only contain every line of the built one
rp = check('robots.txt', 'basics', compare=False)
if rp and dist and os.path.exists(os.path.join(dist, 'robots.txt')):
    served = set(l.strip() for l in open(rp, encoding='utf-8', errors='replace'))
    lost = [l.strip() for l in open(os.path.join(dist, 'robots.txt'), encoding='utf-8') if l.strip() and l.strip() not in served]
    if lost: bad += 1; rows.append(f'DIFF basics   robots.txt (served without: {"; ".join(lost)[:120]})')
check('sitemap.xml', 'basics')
code, p, _ = fetch('no-such-page-' + hashlib.sha1(url.encode()).hexdigest()[:8])
body = open(p, encoding='utf-8', errors='replace').read() if p else ''
if code == 404 and (not dist or not os.path.exists(os.path.join(dist, '404.html')) or body == open(os.path.join(dist, '404.html'), encoding='utf-8').read()):
    rows.append(f'ok   basics   (a missing path answers 404{" with the 404 page of --dist" if dist else ""})')
else:
    bad += 1; rows.append(f'MISS basics   (a missing path answers HTTP {code}{"; not the 404 page of --dist" if code == 404 else ""})')
if home:
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    if canon and canon.group(1) == url: rows.append(f'ok   basics   (canonical link {canon.group(1)})')
    else: bad += 1; rows.append(f'MISS basics   (canonical link {canon.group(1) if canon else "absent"}; expected {url})')
    if 'claude:search' in html: bad += 1; rows.append('MISS basics   (the stale claude:search meta is still in the home page)')

print('\n'.join(rows))
n = sum(1 for r in rows if r.startswith('ok'))
print(f'check_live: {url}{" against " + dist if dist else ""}: {n} ok, {bad} problem(s) ({sum(r.startswith("MISS") for r in rows)} missing, {sum(r.startswith("DIFF") for r in rows)} different)')
sys.exit(1 if bad else 0)
PY
