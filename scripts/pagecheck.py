#!/usr/bin/env python3
"""Find a phrase in an Internet Archive newspaper PDF's text layer and crop that spot of the page scan
for a human (or the lead model) to read. Usage:
  python3 scripts/pagecheck.py <ia-id> "<key words>" [out.jpg] [--wide]
Downloads the PDF to media/local/newspapers/pagecheck/ if it is not already cached anywhere under
media/local/newspapers/. Matching is fuzzy: the window of words with the most key-word hits wins.
Prints the page number, hit score and crop file. The crop is the evidence; the OCR only finds it."""
import sys, os, re, glob, subprocess, html, difflib
ia, phrase = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else f'media/local/work/verify/pc-{ia[-10:]}.jpg'
wide = '--wide' in sys.argv
hits = glob.glob(f'media/local/newspapers/**/{ia}.pdf', recursive=True)
if hits: pdf = hits[0]
else:
    os.makedirs('media/local/newspapers/pagecheck', exist_ok=True); pdf = f'media/local/newspapers/pagecheck/{ia}.pdf'
    subprocess.run(['curl', '-sL', '--max-time', '150', '-o', pdf, f'https://archive.org/download/{ia}/{ia}.pdf'], check=True)
keys = [k for k in re.findall(r'[a-z0-9]+', phrase.lower()) if len(k) > 2]
xml = subprocess.run(['pdftotext', '-bbox', pdf, '-'], capture_output=True, text=True).stdout
best = (0, None)
for pi, page in enumerate(re.split(r'<page ', xml)[1:], 1):
    pw, ph = [float(x) for x in re.search(r'width="([\d.]+)" height="([\d.]+)"', page).groups()]
    words = [(float(a), float(b), float(c), float(d), html.unescape(w).lower()) for a, b, c, d, w in
             re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<', page)]
    n = max(len(keys) * 4, 25)
    for i in range(0, max(1, len(words) - n), 5):
        win = words[i:i + n]; toks = {re.sub(r'[^a-z0-9]', '', w[4]) for w in win}
        s = sum(1 for k in set(keys) if k in toks or (len(k) > 4 and difflib.get_close_matches(k, toks, 1, 0.72)))
        if s > best[0]: best = (s, (pi, pw, ph, win))
if not best[1]: sys.exit('no match')
s, (pi, pw, ph, win) = best
xs = [w[0] for w in win] + [w[2] for w in win]; ys = [w[1] for w in win] + [w[3] for w in win]
cx, cy = sorted(xs)[len(xs) // 2], sorted(ys)[len(ys) // 2]
hw, hh = (330, 330) if wide else (200, 240)
x0, y0 = max(0, cx - hw), max(0, cy - hh); x1, y1 = min(pw, cx + hw), min(ph, cy + hh)
dpi = 160; k = dpi / 72
subprocess.run(['pdftoppm', '-f', str(pi), '-l', str(pi), '-r', str(dpi), '-x', str(int(x0 * k)), '-y', str(int(y0 * k)),
                '-W', str(int((x1 - x0) * k)), '-H', str(int((y1 - y0) * k)), '-jpeg', '-singlefile', pdf, out[:-4]], check=True)
print(f'{ia} page {pi} score {s}/{len(set(keys))} -> {out}')
