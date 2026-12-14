"""Third visual review (GOAL-4 D1, 2026-12-14): one parity check per fixed finding that a browser can test.

Findings: media/local/work/vr3/A/findings.md (A1-A18) and media/local/work/vr3/B/findings.md (B1-B36); the fixes and the
items decided by the overnight run are listed in docs/VISUAL-REVIEW.md, "Third review (2026-12-14)".
Run from tests/parity.py (run(b, base, atlas, check, errors)) or alone: python3 tests/vr3_checks.py dist
"""
from nav import open_at   # GOAL-5 A3: a full load without reload() (tests/nav.py)
import json, os, re, sys

D = {'width': 1440, 'height': 900}
P = {'width': 390, 'height': 844}
ISO = re.compile(r'\b1[89]\d\d-\d\d(?:-\d\d)?\b')


def run(b, base, atlas, check, errors):
    root = base.rsplit('/', 1)[0] + '/'

    def page(h, vp=D, wait='#side', mobile=False):
        x = b.new_page(viewport=vp, is_mobile=mobile, has_touch=mobile)
        x.on('pageerror', lambda e: errors.append('vr3: ' + str(e)))
        # a fresh page per link (no reload: WebKit aborts the first page's data loads on a reload); one retry on a slow load
        x.goto(base + h)
        for k in range(2):
            try:
                if wait: x.wait_for_selector(wait, state='attached', timeout=45000)
                if '#tl' not in (wait or '') and '.tl' not in (wait or ''): x.wait_for_function('() => window.__atlasMap && window.__atlasMap.loaded()', timeout=45000)
                break
            except Exception:
                if k: raise
                print(f'NOTE retry: {h} did not show {wait} in 45 s; loading it once more'); open_at(x, base + h)
        return x

    # ---- data (B2): a span of years written "1890-1898" is a range in the bundle ----
    spans = [e for e in atlas['events'].values() if re.fullmatch(r'\d{4}\s*-\s*\d{4}', (e['date'].get('raw') or '').strip())]
    okd = all(e['date']['precision'] == 'range' and e['date']['to'][:4] == e['date']['raw'].strip()[-4:] for e in spans)
    check('VR3-D1 B2 (data): year spans such as "1890-1898" are read as ranges, not as a year and a month', okd and len(spans) >= 10,
          f'{len(spans)} spans; {[(e["id"], e["date"]) for e in spans if e["date"]["precision"] != "range"][:2]}')

    # ---- B2 (app): the date reads "1919 to 1925" and the event is listed in each year of the span ----
    x = page('#date=1922-07-01&view=map')
    ev = x.evaluate("() => { const e = document.querySelector('#tabpanel .ev[data-event=\"evt:620fda08\"]'); return e ? e.querySelector('.ev-date').textContent : null; }")
    garbled = x.evaluate("() => [...document.querySelectorAll('.ev-date')].map(e => e.textContent).filter(t => /\\b\\d{6}\\b/.test(t))")
    x.close()
    check('VR3-D1 B2 (app): "1919-1925" reads "1919 to 1925" and is listed in 1922; no six-digit dates', ev is not None and '1919 to 1925' in ev and not garbled, f'{ev}; {garbled[:2]}')

    # ---- B1: the timeline's line-life bars are on the axis's scale ----
    x = page('#view=timeline', wait='.tl-lines')
    r = x.evaluate("""() => { const ax = document.querySelector('.tl-axis').getBoundingClientRect(), hs = document.querySelector('.tl-hist').getBoundingClientRect();
        const out = {}; for (const li of document.querySelectorAll('.tl-lines li')) { const n = li.querySelector('.tl-line-n'), t = li.querySelector('.tl-line-t'), i = li.querySelector('.tl-line-t i');
          if (!n || !i) continue; const tr = t.getBoundingClientRect(), ir = i.getBoundingClientRect(); out[n.firstChild.textContent] = [tr.left, tr.width, ir.left, ir.right]; }
        return { ax: [ax.left, ax.width], hs: [hs.left, hs.width], lines: out }; }""")
    lines = {l['name']: l for l in []}
    yearAt = lambda px: 1871 + (px - r['ax'][0]) / r['ax'][1] * 101
    cog = r['lines'].get('Pikes Peak cog railway')
    ok1 = abs(r['ax'][0] - r['hs'][0]) < 1 and cog and abs(cog[0] - r['ax'][0]) < 2 and abs(cog[1] - r['ax'][1]) < 2 and abs(yearAt(cog[2]) - 1891) < 1.5
    x.close()
    check('VR3-D1 B1: line-life bars, histogram and year axis share one scale (the cog railway starts at 1891 on the axis)', bool(ok1),
          f'axis {r["ax"]}, hist {r["hs"]}, cog {cog and round(yearAt(cog[2]), 1)}')

    # ---- B5: the Day panel's known/assumed table does not overprint (desktop and phone) ----
    res = []
    for vp, mob in ((D, False), (P, True)):
        x = page('#date=1909-12-01&view=day&t=0800', vp=vp, wait='#day-known-h', mobile=mob)
        res.append(x.evaluate("""() => { const cells = [...document.querySelectorAll('.day-params td')]; return [cells.length,
            cells.filter(c => c.scrollWidth > c.clientWidth + 1).length,
            cells.filter(c => { const r = c.getBoundingClientRect(); return [...c.querySelectorAll('*')].some(k => k.getBoundingClientRect().right > r.right + 1); }).length]; }"""))
        x.close()
    check('VR3-D1 B5: the Day "known, assumed" table wraps inside its cells at 1440 and 390 px (no overprint)', all(c > 6 and o == 0 and k == 0 for c, o, k in res), f'{res}')

    # ---- A1: the Day legend sits above the credit bar (desktop), also while following ----
    a1 = []
    for h in ('#date=1939-07-01&view=day&t=1200', '#date=1903-07-01&view=day&t=1200', '#date=1925-07-01&view=day&t=1200'):
        x = page(h, wait='#day-legend')
        x.wait_for_timeout(500)
        a1.append(x.evaluate("""() => { const l = document.querySelector('#day-legend').getBoundingClientRect(), a = document.querySelector('.maplibregl-ctrl-bottom-right').getBoundingClientRect();
            return [Math.round(l.bottom), Math.round(a.top)]; }"""))
        x.close()
    check('VR3-D1 A1: the Day legend (vehicle key, Stop following) is above the credit bar, not under it (1903, 1925, 1939)', all(lb <= at for lb, at in a1), f'{a1}')

    # ---- A2: a followed vehicle that runs off the map: visible notice, map back where it was ----
    x = page('#date=1909-07-01&view=day&t=1200', wait='#day-follow-pick')
    x.wait_for_timeout(800)
    z0 = x.evaluate('() => window.__atlasMap.getZoom()')
    opts = x.evaluate("() => [...document.querySelectorAll('#day-follow-pick option')].map(o => [o.value, o.textContent])")
    tr = next((v for v, t in opts if re.search(r'train', t, re.I)), opts[0][0] if opts else '')
    x.select_option('#day-follow-pick', tr); x.click('#day-follow'); x.wait_for_timeout(1200)
    zf = x.evaluate('() => window.__atlasMap.getZoom()')
    x.evaluate("() => { location.hash = location.hash.replace(/t=\\d{4}/, 't=2359'); }"); x.wait_for_timeout(2500)
    note = x.locator('#follow-gone')
    a2 = [round(z0, 2), round(zf, 2), round(x.evaluate('() => window.__atlasMap.getZoom()'), 2), note.count() and note.is_visible(), note.inner_text()[:60] if note.count() else '']
    x.close()
    check('VR3-D1 A2: a followed train that runs off the map ends following with a visible notice and the map goes back', bool(a2[3]) and a2[1] >= 14.4 and abs(a2[2] - a2[0]) < 0.3, f'{a2}')

    # ---- A3: the topo edition is named in the base control, the credit and a note over the map ----
    x = page('#date=1871-07-01&view=map&layer=topo')
    x.wait_for_timeout(600)
    a3 = x.evaluate("""() => [document.querySelector('#base option[value=topo]').textContent, document.querySelector('.maplibregl-ctrl-attrib').textContent,
        (document.querySelector('#topo-note') || {}).textContent || '']""")
    x.goto(base + '#date=1931-07-01&view=map&layer=topo'); x.wait_for_timeout(1500)
    a3b = x.evaluate("() => [document.querySelector('#base option[value=topo]').textContent, (document.querySelector('#topo-note') || {}).textContent || '']")
    x.close()
    check('VR3-D1 A3: the topo edition and year show in the base control, the credit and over the map; dates before it say "map printed in"',
          '1893' in a3[0] and '1893' in a3[1] and 'Map printed in 1893; lines drawn are for Jul 1871' in a3[2] and 'Map printed in 1893' in a3[1] and '1942' in a3b[0] and '1942' in a3b[1],
          f'{a3[0]} | {a3[2]} | {a3b}')

    # ---- A4: the blank strip west of 105° W is named while in view ----
    x = page('#date=1909-07-01&view=map&layer=topo&at=38.84,-105.03,13')
    x.wait_for_timeout(800)
    g1 = x.locator('#topo-gap').count()
    x.goto(base + '#date=1909-07-01&view=map&layer=topo&at=38.834,-104.82,15'); x.wait_for_timeout(1500); g2 = x.locator('#topo-gap').count()
    x.goto(base + '#date=1893-07-01&view=map&layer=topo&at=38.84,-105.03,13'); x.wait_for_timeout(1500); g3 = x.locator('#topo-gap').count()
    x.close()
    check('VR3-D1 A4: "No 1909 sheet covers" shows over the blank strip west of 105° W, not downtown and not on the 1893-94 edition', g1 == 1 and g2 == 0 and g3 == 0, f'{g1} {g2} {g3}')

    # ---- A5/A6: 1939 schematic: no route drawn on exactly another route's points; no pre-1917 Santa Fe depot ----
    x = page('#date=1939-11-01&view=schematic', wait='.schem svg')
    sv = x.evaluate("""() => ({ lines: [...document.querySelectorAll('.schem polyline')].map(p => [p.dataset.route, p.getAttribute('points')]),
        labels: [...document.querySelectorAll('.schem text')].map(t => t.dataset.label || t.textContent) })""")
    x.close()
    by = {}
    for rid, pts in sv['lines']: by.setdefault(pts, set()).add(rid)
    hidden = [k for k, v in by.items() if len(v) > 1]
    check('VR3-D1 A5/A6: 1939 schematic: no route hidden under another (Santa Fe beside the D&RGW to Pueblo); no "Union Depot" of before 1917',
          not hidden and not any('Union Depot' in t for t in sv['labels']) and 'Santa Fe depot' in sv['labels'], f'hidden {hidden[:2]}; labels {sv["labels"]}')

    # ---- A15: 1925 schematic: every terminal named, labels not crossing route lines where avoidable ----
    x = page('#date=1925-07-01&view=schematic', wait='.schem svg')
    lab = x.evaluate("() => [...document.querySelectorAll('.schem text')].map(t => t.dataset.label || t.textContent)")
    drop = x.evaluate("() => document.querySelector('.schem').dataset.dropped")
    x.close()
    check('VR3-D1 A15: 1925 schematic names the north terminals (Route 2 end); at most one name left to the list below it (was two)', 'Route 2 end' in lab and int(drop) <= 1, f'{lab}; dropped {drop}')

    # ---- A8: a viewpoint outside the map box says so; the map does not fly ----
    x = page('#date=1885-07-01&view=map')
    c0 = x.evaluate('() => window.__atlasMap.getCenter()')
    x.click('#vp-list summary'); x.click('#vp-list button[data-photo="media:pd-images-a0019"]'); x.wait_for_timeout(2500)
    o = x.locator('#vp-outside'); a8 = [o.count() and o.inner_text()[:80], x.evaluate('() => window.__atlasMap.getCenter()')]
    x.close()
    check('VR3-D1 A8: the Palmer Lake view says it is outside the map area, with where it is in words; the map stays', bool(a8[0]) and 'km north' in a8[0]
          and abs(a8[1]['lat'] - c0['lat']) < 1e-3, f'{a8}')

    # ---- A9: leaving a viewpoint goes back to the date and map position from before ----
    x = page('#date=1907-07-01&view=map&at=38.83400,-104.82000,14.00')
    x.click('#vp-list summary'); x.click('#vp-list button[data-photo="media:pd-images-a0003"]'); x.wait_for_timeout(2600)
    x.keyboard.press('Escape'); x.wait_for_timeout(1200)
    a9 = x.evaluate("() => [document.querySelector('#yr').textContent, window.__atlasMap.getZoom(), window.__atlasMap.getCenter().lat, window.__atlasMap.getPitch()]")
    x.close()
    check('VR3-D1 A9: leaving a viewpoint restores the date and the map position (level map)', '1907' in a9[0] and abs(a9[1] - 14) < 0.05 and abs(a9[2] - 38.834) < 0.002 and a9[3] < 1, f'{a9}')

    # ---- A14: the phone opening view keeps the network right of the zoom buttons ----
    x = page('#date=1911-07-01&view=map', vp=P, mobile=True)
    x.wait_for_timeout(800)
    a14 = x.evaluate("""() => { const m = window.__atlasMap, h = window.__atlasHome, c = m.getContainer().getBoundingClientRect();
        const tl = m.getContainer().querySelector('.maplibregl-ctrl-top-left').getBoundingClientRect(); return [m.project(h[0]).x, tl.right - c.left]; }""")
    x.close()
    check('VR3-D1 A14: on the phone the opening view starts right of the zoom buttons (Manitou end visible)', a14[0] >= a14[1], f'{a14}')

    # ---- A17: a ride link past the last step is written back as the last step ----
    x = page('#date=1903-10-01&view=ride&sel=rt:1903-canon&step=99')
    x.wait_for_timeout(1500)
    a17 = [x.evaluate('() => location.hash'), x.inner_text('#side')]
    x.close()
    m = re.search(r'step=(\d+)', a17[0]); n = re.search(r'(\d+) / (\d+)', a17[1])
    check('VR3-D1 A17: step=99 is written back as the last step', bool(m and n) and m.group(1) == n.group(2), f'{a17[0]}; {n and n.group(0)}')

    # ---- B9, B10: focus rings on text-style buttons and the phone sheet handle ----
    x = page('#date=1909-07-01&view=map')
    x.keyboard.press('Tab')
    b9 = x.evaluate("() => { const e = document.querySelector('#tabpanel button.lnk'); e.focus(); const s = getComputedStyle(e); return [e.matches(':focus-visible'), s.outlineStyle, s.outlineWidth]; }")
    x.close()
    x = page('#date=1909-07-01&view=map', vp=P, mobile=True)
    x.keyboard.press('Tab')
    b10 = x.evaluate("() => { const e = document.querySelector('#sheet-handle'); e.focus(); const s = getComputedStyle(e); return [e.matches(':focus-visible'), s.outlineStyle, s.outlineWidth]; }")
    x.close()
    check('VR3-D1 B9/B10: text-style buttons and the phone sheet handle draw a focus ring', b9[1] != 'none' and b10[1] != 'none' and b9[2] != '0px' and b10[2] != '0px', f'{b9} {b10}')

    # ---- B11: focus after "Show the N items" and after the Timeline's "Map" link; B12: About from a timeline link ----
    x = page('#view=timeline', wait='.tl-thin')
    x.locator('.tl-thin button.tl-btn', has_text='Show the').first.click(); x.wait_for_timeout(400)
    f1 = x.evaluate("() => [document.activeElement.tagName, document.activeElement.textContent]")
    x.click('#tl .views a[href="#view=map"]'); x.wait_for_timeout(600)
    f2 = x.evaluate("() => [document.activeElement.tagName, document.activeElement.textContent]")
    x.close()
    x = page('#view=timeline&about', wait='.about h2, [role=dialog]')
    x.wait_for_timeout(600)
    f3 = x.evaluate("() => !!document.activeElement.closest('[role=dialog], .about')")
    x.close()
    check('VR3-D1 B11/B12: focus stays on the page (Fold button; the Map link) and goes into the About dialog over the timeline',
          f1 == ['BUTTON', 'Fold these years'] and f2[0] == 'A' and f2[1] == 'Map' and f3, f'{f1} {f2} {f3}')

    # ---- B13, B14, B15: boards and the depot panel ----
    x = page('#date=1939-11-01&view=map&sel=place:atsf-depot-1917', wait='.board')
    b13 = x.inner_text('.board'); x.close()
    x = page('#date=1939-11-01&view=map&sel=place:drg-depot', wait='.board')
    b14 = x.inner_text('.board'); side = x.inner_text('#tabpanel'); x.close()
    check('VR3-D1 B13: the Nov 1939 board at Nov 1939 is not "1 year from the slider date"', 'from the slider date' not in b13, b13[:100])
    check('VR3-D1 B14: the Rock Island trains on the Rio Grande depot board are marked as an inference', 'probably the joint D&RG depot' in b14 and 'inferred' in b14, b14[-200:])
    check('VR3-D1 B15: "Railroads using it" never ends a period with "to ?"', 'to ?' not in side and 'no end date recorded' in side, '')

    # ---- B16, B17, B36: place estimate box; dates in words; split segments told apart ----
    x = page('#date=1900-07-01&view=map&sel=place:bijou-viaduct', wait='#place-dates')
    b16 = [x.inner_text('#place-dates'), x.inner_text('#place-est') if x.locator('#place-est').count() else '']
    x.close()
    x = page('#date=1900-07-01&view=map&sel=seg:west-1', wait='#sel-h')
    w1 = [x.inner_text('#tabpanel .meta >> nth=1'), x.inner_text('#sel-where') if x.locator('#sel-where').count() else '']
    open_at(x, base + '#date=1900-07-01&view=map&sel=seg:west-1b'); x.wait_for_selector('#sel-where'); w2 = x.inner_text('#sel-where')
    x.close()
    check('VR3-D1 B16: an estimated place date reads "between ... and ..." (no "about between") and no "No source dates"', 'about between' not in b16[0] and 'No source dates' not in b16[1] and bool(b16[1]), f'{b16}')
    check('VR3-D1 B17/B36: segment dates in words, and the streets tell apart the two parts of a split line', not ISO.search(w1[0]) and w1[1] and w2 and w1[1] != w2, f'{w1} / {w2}')

    # ---- B19, B20, B25: separators, time cells, plural ----
    x = page('#date=1903-07-01&view=map')
    # every "·" separator: none may be the first thing on a line of its list (it would sit at the list's left edge)
    b19 = x.evaluate("""() => { let n = 0; for (const box of document.querySelectorAll('#tabpanel .ev-links')) { const L = box.getBoundingClientRect().left;
        const w = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); let t; while ((t = w.nextNode())) { const i = t.data.indexOf('·'); if (i < 0) continue;
          const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + 1); const q = r.getBoundingClientRect(); if (q.width && q.left - L < 12) n++; } } return n; }""")
    x.close()
    x = page('#date=1939-07-01&view=map&sel=rt:1939-crip')
    b20 = x.evaluate("() => [...document.querySelectorAll('#tabpanel td.tm')].filter(td => { const r = document.createRange(); r.selectNodeContents(td); return new Set([...r.getClientRects()].map(q => Math.round(q.top))).size > 1; }).length")
    nb20 = x.locator('#tabpanel td.tm').count()
    x.close()
    x = page('#date=1939-11-01&view=routes')
    b25 = x.inner_text('#tabpanel'); x.close()
    check('VR3-D1 B19/B20/B25: no "·" starts a wrapped link line; train times on one line; no "1 segments" or trailing ";" in sources',
          b19 == 0 and nb20 > 0 and b20 == 0 and '1 segments' not in b25 and not re.search(r';\s*\n', b25), f'{b19} {nb20}/{b20}')

    # ---- B21: a deep-linked timeline item does not shift its content ----
    x = page('#view=timeline&id=snap:1925-06-06', wait='.tl-hit')
    x.wait_for_timeout(500)
    b21 = x.evaluate("""() => { const h = document.querySelector('.tl-hit'), n = h.nextElementSibling && h.nextElementSibling.matches('.tl-item') ? h.nextElementSibling : h.previousElementSibling;
        return [h.querySelector('.tl-date').getBoundingClientRect().left, n ? n.querySelector('.tl-date').getBoundingClientRect().left : null]; }""")
    x.close()
    check('VR3-D1 B21: the highlighted timeline item lines up with the items around it', b21[1] is not None and abs(b21[0] - b21[1]) < 1, f'{b21}')

    # ---- B22, B23: event bodies start with prose; no empty brackets in sources ----
    x = page('#view=timeline', wait='.tl-item')
    for _ in range(40):
        bt = x.locator('.tl-thin button.tl-btn', has_text='Show the')
        if not bt.count(): break
        bt.first.click(); x.wait_for_timeout(60)
    b22 = x.evaluate("() => [...document.querySelectorAll('.ev-body')].map(p => p.textContent).filter(t => /^(text|lines?|notes?|quote)\\s*:/i.test(t)).length")
    b23 = x.evaluate("() => [...document.querySelectorAll('.ev-src')].map(p => p.textContent).filter(t => /\\(\\s*\\)/.test(t)).length")
    b8 = x.evaluate("() => document.body.textContent.includes('tnvck')")
    x.close()
    check('VR3-D1 B8/B22/B23: no garbled OCR quote, no field label at the start of a body, no empty brackets in a source', b22 == 0 and b23 == 0 and not b8, f'{b22} {b23} {b8}')

    # ---- B26: the operating-income chart labels its zero line ----
    x = page('#date=1921-07-01&view=data', wait='.chart')
    b26 = x.evaluate("() => { const c = document.querySelector('.chart[data-chart=\"ser:streetcar_operating_income\"]'); return c ? [...c.querySelectorAll('.ytick text')].map(t => t.textContent) : null; }")
    x.close()
    check('VR3-D1 B26: a chart that goes below zero labels its zero line', b26 is not None and '0' in b26, f'{b26}')

    # ---- B28: the phone header keeps its height across months ----
    hh = []
    for h in ('#date=1909-12-01&view=day', '#date=1903-07-01&view=map', '#date=1939-07-01&view=map'):
        x = page(h, vp=P, mobile=True); hh.append(x.evaluate("() => Math.round(document.querySelector('header').getBoundingClientRect().height)")); x.close()
    check('VR3-D1 B28: the phone header has the same height for "Dec 1909", "Jul 1903" and "1939"', len(set(hh)) == 1, f'{hh}')

    # ---- B31: header Map / Timeline links make history entries; Back returns to the view before ----
    x = page('#date=1925-07-01&view=routes')
    x.wait_for_timeout(600)
    n0 = x.evaluate('() => history.length')
    x.click('header nav.views a[href="#view=timeline"]'); x.wait_for_selector('#tl .tl-item', timeout=30000); x.wait_for_timeout(500)
    hv = x.evaluate('() => location.hash')
    x.click('#tl .views a[href="#view=map"]'); x.wait_for_timeout(700)
    n1 = x.evaluate('() => history.length')
    x.go_back(); x.wait_for_timeout(1200)
    back = x.evaluate("() => [location.hash, !!document.querySelector('#tl')]")
    x.close()
    check('VR3-D1 B31: Timeline opens at the map\'s year; Map and Timeline links each make one history entry; Back returns to the timeline',
          'year:1925' in hv and n1 - n0 == 2 and 'view=timeline' in back[0] and back[1], f'{hv}; {n0}->{n1}; {back}')

    # ---- B32: a sel=media: link opens that photo's viewpoint ----
    x = page('#date=1892-07-01&view=map&sel=media:pd-images-a0003')
    x.wait_for_timeout(1500)
    b32 = [x.locator('#vp[data-photo="media:pd-images-a0003"]').count(), x.evaluate('() => location.hash')]
    x.close()
    check('VR3-D1 B32: a link to a photo (sel=media:...) opens its viewpoint', b32[0] == 1, f'{b32}')

    # ---- B33, B34: page metadata; the simpler map is served whole from this site ----
    dist = os.environ.get('ATLAS_DIST') or ''
    idx = open(os.path.join(dist, 'index.html')).read() if dist and os.path.exists(os.path.join(dist, 'index.html')) else ''
    lf = open(os.path.join(dist, 'atlas-leaflet.html')).read() if dist and os.path.exists(os.path.join(dist, 'atlas-leaflet.html')) else ''
    check('VR3-D1 B33/B34: no page text offers the hidden 3D models; atlas-leaflet.html loads Leaflet from vendor/leaflet, no CDN',
          bool(idx) and '3D' not in idx and bool(lf) and 'cdnjs' not in lf and 'vendor/leaflet/leaflet.js' in lf and '3D models' not in lf
          and os.path.exists(os.path.join(dist, 'vendor', 'leaflet', 'leaflet.js')), f'dist {dist!r}')


if __name__ == '__main__':
    import functools, http.server, socketserver, threading
    from playwright.sync_api import sync_playwright
    dist = os.path.abspath(sys.argv[1]); os.environ['ATLAS_DIST'] = dist
    only = sys.argv[2] if len(sys.argv) > 2 else None

    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=dist)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
    atlas = json.load(open(os.path.join(dist, 'data', 'atlas.json')))
    res, errs = [], []
    def check(n, ok, d=''):
        res.append(ok); print('PASS' if ok else 'FAIL', n, '' if ok else d)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        run(b, base, atlas, check, errs)
        b.close()
    print(f'{sum(res)} of {len(res)} passed; page errors {errs[:3]}')
    sys.exit(0 if all(res) and not errs else 1)
