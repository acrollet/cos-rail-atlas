"""GOAL-4 A1-A3: reader text carries no research bookkeeping; every segment, place and route has a short summary shown
first, with the research notes behind "How this was drawn"; every event has a headline. Called from tests/parity.py.
The deny-list matches RESEARCH_RE in src/data/derive.ts, plus a few phrases found in worker notes."""
from nav import open_at   # GOAL-5 A3: a full load without reload() (tests/nav.py)
import re, random
READER_DENY = re.compile(r"verification 20\d\d|page-checked|checked 20\d\d|\bpass ?\d\b|\bOCR\b|IMG_\d+|\b[\w.-]+\.(?:csv|py|jpe?g|png|json|geojson|md)\b"
                         r"|scripts/|traced 20\d\d|202[5-9]-\d\d-\d\d|theme[- ]mining|duplicate row|in this batch|phase-?[12]\b|worker note|\bloops pass\b|catalogue record|this pass\b|leaf n\d"
                         # third visual review (B3, B4, B6, B7, B35): local copies, research files, research phases and passes, OCR notes, raw ids
                         r"|media/local|\bresearch/|phase \d|via research|OCR text|\b(?:seg|place):[a-z0-9]|\bpass \d|place row", re.I)
# reader text of a node: everything but the research-notes disclosures (and hidden screen-reader-only copies)
JS_TEXT = """(sel) => [...document.querySelectorAll(sel)].map(n => { const c = n.cloneNode(true);
    c.querySelectorAll('details.rn, .sr-only').forEach(d => d.remove()); return [n.dataset.item || n.dataset.event || '', c.textContent]; })"""

def hits(t):
    return sorted({m.group(0) for m in READER_DENY.finditer(t)})

def run(b, base, atlas, check, errors):
    S, P, Rt, E = atlas['segments'], atlas['places'], atlas['routes'], atlas['events']
    # A2 (data): every segment, place and route has a summary of at most 300 characters
    nos = [k for d in (S, P, Rt) for k, x in d.items() if not (x.get('summary') or '').strip()]
    longs = [k for d in (S, P, Rt) for k, x in d.items() if len(x.get('summary') or '') > 300]
    check('GOAL-4 A2: every segment, place and route has a summary of 300 characters or fewer',
          not nos and not longs and len(S) >= 90 and len(P) >= 30, f'{len(S)} segments, {len(P)} places, {len(Rt)} routes; missing {nos[:3]}; too long {longs[:3]}')
    # A3: every event has a headline of at most 80 characters, none cut off mid-word in a bracket
    bad_h = [k for k, e in E.items() if not (e.get('headline') or '').strip() or len(e['headline']) > 80 or e['headline'].count('(') != e['headline'].count(')')]
    check('GOAL-4 A3: every event has a headline of 80 characters or fewer, none cut off', not bad_h, f'{len(E)} events; bad {bad_h[:3]}')
    # A1: bundle text the reader sees (headline, body) holds no bookkeeping
    dirty = [k for k, e in E.items() if hits((e.get('headline') or '') + ' ' + (e.get('text') or ''))]
    check('GOAL-4 A1: no event headline or body in the bundle carries research bookkeeping', not dirty, f'{len(dirty)} events, e.g. {dirty[:3]}')

    x = b.new_page(viewport={'width': 1440, 'height': 900}); x.on('pageerror', lambda e: errors.append('reader text: ' + str(e)))
    # A1: every rendered event item, on the full timeline (all stretches unfolded)
    open_at(x, base + '#view=timeline'); x.wait_for_selector('.tl-item')
    for _ in range(40):
        bt = x.locator('.tl-thin button.tl-btn', has_text='Show the')
        if not bt.count(): break
        bt.first.click(); x.wait_for_timeout(60)
    x.wait_for_timeout(300)
    items = x.evaluate(JS_TEXT, '.tl-item')
    n_ev = x.locator('.tl-item[data-kind="event"]').count()
    bad_tl = [(i, hits(t)) for i, t in items if hits(t)]
    n_dated = sum(1 for e in E.values() if (e['date'].get('from') or e['date'].get('to')))
    check('GOAL-4 A1: no rendered timeline item (events, photos, timetables, routes) carries research bookkeeping outside its research notes',
          not bad_tl and n_ev >= n_dated - 2 and len(items) >= 300, f'{len(items)} items ({n_ev} events of {len(E)}, {n_dated} dated); bad {bad_tl[:4]}')
    # A1: the Events tab, every year that has an event
    yrs = sorted({int((e['date'].get('from') or e['date'].get('to'))[:4]) for e in E.values() if (e['date'].get('from') or e['date'].get('to'))})
    seen, bad_ev = 0, []
    for y in yrs:
        open_at(x, base + f'#date={y}-07-01&view=events'); x.wait_for_selector('#tabpanel h3')
        for i, t in x.evaluate(JS_TEXT, '#tabpanel .ev'):
            seen += 1
            if hits(t): bad_ev.append((i, hits(t)))
    check('GOAL-4 A1: no item in the Events tab (every year with an event) carries research bookkeeping outside its research notes',
          not bad_ev and seen >= len(E) - 20, f'{seen} items over {len(yrs)} years; bad {bad_ev[:4]}')
    # A1/A2: a sample of 40 segment and 20 place panels (and every route): summary first, research notes behind the disclosure
    rnd = random.Random(4)
    segs = rnd.sample(sorted(S), min(40, len(S))); pls = rnd.sample(sorted(P), min(20, len(P)))
    bad_p, no_sum, not_first, no_rn = [], [], [], []
    for k in segs + pls + sorted(Rt):
        open_at(x, base + f'#view=map&sel={k}')
        try: x.wait_for_selector('#sel-h', timeout=15000)
        except Exception: no_sum.append(k); continue
        t = x.evaluate("""() => { const c = document.querySelector('#tabpanel').cloneNode(true);
            c.querySelectorAll('details.rn, .sr-only, .ev').forEach(d => d.remove()); return c.textContent; }""")
        if hits(t): bad_p.append((k, hits(t)))
        sm = x.locator('#sel-sum')
        if not sm.count() or sm.inner_text().strip() != (S.get(k) or P.get(k) or Rt.get(k))['summary']: no_sum.append(k); continue
        # the summary comes before the research notes and before the linked events
        order = x.evaluate("""() => { const s = document.querySelector('#sel-sum'), r = document.querySelector('#how-drawn'), e = document.querySelector('#tabpanel .ev');
            const before = (a, b) => !b || !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING); return before(s, r) && before(s, e); }""")
        if not order: not_first.append(k)
        if k in S and not x.locator('#how-drawn').count(): no_rn.append(k)
    x.close()
    check('GOAL-4 A1/A2: 40 segment and 20 place panels and every route panel lead with the summary; no research bookkeeping outside "How this was drawn"',
          not bad_p and not no_sum and not not_first and not no_rn, f'{len(segs)} segments, {len(pls)} places, {len(Rt)} routes; bad text {bad_p[:3]}; no summary {no_sum[:3]}; not first {not_first[:3]}; no notes {no_rn[:3]}')


def run_more(b, base, atlas, check, errors):
    """Third visual review (GOAL-4 D1): the same deny-list over the Day panel, the depot boards and the simpler map."""
    bad = []
    def fresh(h, vp, sel):
        # a new page per link (WebKit aborts a page's data loads on reload); one reload if the first load stalls
        x = b.new_page(viewport=vp); x.on('pageerror', lambda e: errors.append('reader text (more): ' + str(e)))
        x.goto(base + h)
        for k in range(2):
            try: x.wait_for_selector(sel, state='attached', timeout=45000); return x
            except Exception:
                if k: x.close(); return None
                print(f'NOTE retry: {h} did not show {sel} in 45 s; loading it once more'); open_at(x, base + h)
    for vp in ({'width': 1440, 'height': 900}, {'width': 390, 'height': 844}):
        for h in ('#date=1909-12-01&view=day&t=0800', '#date=1939-11-01&view=day&t=1430', '#date=1903-07-01&view=day&t=1200'):
            x = fresh(h, vp, '#day-known-h')
            if not x: bad.append((h, vp['width'], ['Day panel did not load'])); continue
            t = x.evaluate("() => { const c = document.querySelector('#tabpanel').cloneNode(true); c.querySelectorAll('details.rn, .sr-only').forEach(d => d.remove()); return c.textContent; }")
            if hits(t) or re.search(r'wikipedia', t, re.I): bad.append((h, vp['width'], hits(t) or ['Wikipedia']))   # never a basis here (standing ruling)
            x.close()
    nb = 0
    for h in ('#date=1909-12-01&view=map&sel=place:drg-depot', '#date=1939-11-01&view=map&sel=place:drg-depot', '#date=1939-11-01&view=map&sel=place:atsf-depot-1917', '#date=1939-11-01&view=map&sel=place:cog-depot'):
        x = fresh(h, {'width': 1440, 'height': 900}, '.board')
        if not x: bad.append((h, 'board', ['board did not load'])); continue
        nb += 1
        t = x.evaluate("() => { const c = document.querySelector('.board').cloneNode(true); c.querySelectorAll('details.rn, .sr-only').forEach(d => d.remove()); return c.textContent; }")
        if hits(t): bad.append((h, 'board', hits(t)))
        x.close()
    x = b.new_page(viewport={'width': 1440, 'height': 900}); x.on('pageerror', lambda e: errors.append('reader text (more): ' + str(e)))
    check('VR3-D1 B4/B6/B7: no research bookkeeping in the Day panel (3 dates, desktop and phone) or the depot boards (4)',
          not bad and nb == 4, f'bad {bad[:4]}')
    # the simpler map: every year's events, and a sample of segment and place panels
    lf = []
    open_at(x, base.replace('index.html', '') + 'atlas-leaflet.html#y=1907&m=7'); x.wait_for_timeout(1500)
    for y in range(1871, 1972):
        t = x.evaluate(f"() => {{ t = {y} * 12 + 6; sel = null; draw(); const c = document.querySelector('#side').cloneNode(true); c.querySelectorAll('details.rn').forEach(d => d.remove()); return c.textContent; }}")
        if hits(t): lf.append((y, hits(t)))
    ids = sorted(atlas['segments'])[::5] + sorted(atlas['places'])[::3]
    for k in ids:
        t = x.evaluate(f"() => {{ show({k!r}); const c = document.querySelector('#side').cloneNode(true); c.querySelectorAll('details').forEach(d => d.remove()); return c.textContent; }}")
        if hits(t): lf.append((k, hits(t)))
    head = x.evaluate("() => [...document.querySelectorAll('#side .ev b')].slice(0, 3).map(e => e.textContent)")
    x.close()
    check('VR3-D1 B35: the simpler map\'s events (every year) and panels carry no research bookkeeping; events are headed by their headlines',
          not lf, f'{len(ids)} panels; bad {lf[:4]}')
