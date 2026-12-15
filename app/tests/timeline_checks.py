"""Parity checks for the full timeline (view=timeline), run from tests/parity.py: run(b, base, port, atlas, check, errors).
Search (Broadmoor, Canon/Cañon, typed years), filters and the histogram, the brush by keyboard, thin stretches, deep links,
Show on the map, the phone layout, the hash writes while typing, and no outside requests."""
from nav import open_at   # GOAL-5 A3: a full load without reload() (tests/nav.py)
import re, unicodedata, json

HC = "window.__hc = []; for (const k of ['replaceState', 'pushState']) { const f = history[k].bind(history); history[k] = (...a) => { window.__hc.push(performance.now()); return f(...a); }; }"
fold = lambda s: unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().lower().replace("'", '')

def run(b, base, port, atlas, check, errors):
    def page(h, vp=None, hc=False, wait='#tl .tl-year, #tl .tl-thin, #tl .tl-none'):
        x = b.new_page(viewport=vp or {'width': 1440, 'height': 900})
        x.on('pageerror', lambda e: errors.append('timeline: ' + str(e)))
        x.on('request', lambda r: (not r.url.startswith(f'http://127.0.0.1:{port}') and not r.url.startswith(('data:', 'blob:'))) and errors.append('timeline external request: ' + r.url))
        if hc: x.add_init_script(HC)
        x.goto(base + h); x.wait_for_selector(wait, timeout=30000); x.wait_for_timeout(300)
        return x
    shown = lambda x: x.evaluate("() => [...document.querySelectorAll('#tl .tl-item')].map(e => e.dataset.item)")
    years = lambda x: x.evaluate("() => [...document.querySelectorAll('#tl .tl-year')].map(e => +e.dataset.year)")
    brush = lambda x: x.evaluate("() => [+document.querySelector('.tl-ha').getAttribute('aria-valuenow'), +document.querySelector('.tl-hb').getAttribute('aria-valuenow')]")
    hist = lambda x: x.evaluate("() => [...document.querySelectorAll('.tl-tbl tbody tr')].reduce((s, r) => s + +r.cells[1].textContent, 0)")
    ev = atlas['events']

    # header nav and the Events tab link
    x = page('#date=1907-07-01&view=map', wait='#side h2')
    x.wait_for_selector('.band .views a:nth-child(2)')
    x.click('.band .views a:nth-child(2)'); x.wait_for_selector('#tl .tl-year, #tl .tl-thin'); x.wait_for_timeout(700)
    h1 = x.evaluate("() => location.hash"); vis = x.evaluate("() => getComputedStyle(document.getElementById('app')).visibility")
    x.click('#tl .views a:first-child'); x.wait_for_timeout(700)
    back = x.evaluate("() => [!!document.getElementById('tl'), getComputedStyle(document.getElementById('app')).visibility, location.hash]")
    x.click('.ev-tl a'); x.wait_for_selector('#tl .tl-year'); x.wait_for_timeout(800)
    top07 = x.evaluate("() => { const h = document.querySelector('#tl [data-year=\"1907\"]'); return h ? Math.round(h.getBoundingClientRect().top) : null; }")
    check('TIMELINE: header nav opens the full timeline (view=timeline, map hidden) and Map returns; the Events tab link opens it at the year',
          'view=timeline' in h1 and vis == 'hidden' and not back[0] and back[1] == 'visible' and 'view=map' in back[2] and top07 is not None and 0 <= top07 < 200,
          f'{h1[:40]} {vis}; back {back}; 1907 header at {top07}px')
    x.close()

    # the default list: every kind present, counts from the data, thin stretches folded
    x = page('#view=timeline')
    kinds = x.evaluate("() => { const c = {}; for (const e of document.querySelectorAll('#tl .tl-item')) c[e.dataset.kind] = (c[e.dataset.kind] || 0) + 1; return c; }")
    tts = {s['timetable'] for s in atlas['services']}; snaps = {r['snapshot'] for r in atlas['routes'].values()}
    total = x.evaluate("() => +document.getElementById('tl-count').textContent.match(/^(\\d+)/)[1]")
    # dated photos: positioned ones and (GOAL-4 D2) those listed in data/photos.json (place named in the title)
    try:
        import urllib.request; _thumbs = json.loads(urllib.request.urlopen(base.rsplit('/', 1)[0] + '/data/photos.json').read())
    except Exception: _thumbs = {}
    pubs = [m for m in atlas['media'].values() if m['publishable'] and m['path'] and m['area'] != 'clippings' and not m['event'] and (m.get('camera') or m['id'] in _thumbs) and re.search(r'\.(jpe?g|png|webp)$', m['path'], re.I) and (m['date'].get('from') or m['date'].get('to'))]
    want = len(ev) + len(pubs) + len(tts) + len(snaps)
    check('TIMELINE: all items listed (events, dated photos, one per timetable, one per route snapshot); the count matches the data',
          total == want and hist(x) + sum(1 for e in ev.values() if not (e['date'].get('from') or e['date'].get('to'))) == want, f'{total} shown of {want}; kinds rendered {kinds}')
    x.close(); x = page('#view=timeline&f=off:event')   # narrowed: nothing folds
    tt = x.evaluate("() => [...document.querySelectorAll('#tl [data-kind=timetable]')].map(e => [e.querySelector('.ev-hl').textContent, e.querySelector('.tl-acts a').getAttribute('href')])")
    n09 = sum(1 for s in atlas['services'] if '1909' in s['timetable'] and re.search(r'\d', s['train']) and 'manitou' not in s['station'].lower())
    rt = x.evaluate("() => [...document.querySelectorAll('#tl [data-kind=route] .tl-acts a')].map(a => a.getAttribute('href'))")
    missing = x.evaluate("() => Promise.all([...document.querySelectorAll('#tl .tl-pic img')].map(i => fetch(i.getAttribute('src'), {method: 'HEAD'}).then(r => r.ok ? null : i.getAttribute('src')))).then(a => [a.length, a.filter(Boolean)])")
    check('TIMELINE: every photo thumbnail listed is in the build (no missing files)', missing[0] > 0 and not missing[1], f'{missing[0]} photos; missing {missing[1][:3]}')
    check('TIMELINE: timetable items give the trains at Colorado Springs from the data and open the Day view; route items open Routes at their date',
          len(tt) == len(tts) and any(f'{n09} trains' in h for h, _ in tt if 'D&RG' in h) and all('view=day' in g for _, g in tt) and len(rt) >= len(snaps) and all('view=routes' in g or 'view=map' in g for g in rt),
          f'{tt}; routes {rt[:3]}')
    x.close(); x = page('#view=timeline')
    thin = x.evaluate("() => [...document.querySelectorAll('#tl .tl-thin')].map(e => [e.dataset.stretch, e.textContent])")
    gap = [t for t in thin if t[0].startswith('19') and 1916 <= int(t[0][:4]) and int(t[0][5:]) <= 1932]
    ok_fold = False; detail = f'{thin}'
    if gap:
        k = gap[0][0]; a, z = map(int, k.split('-')); n = int(re.search(r'(\d+) items?\.', gap[0][1]).group(1))
        x.click(f'[data-stretch="{k}"] button'); x.wait_for_timeout(500)
        ys = [y for y in years(x) if a <= y <= z]
        cnt = x.evaluate(f"() => [...document.querySelectorAll('#tl .tl-year')].filter(h => +h.dataset.year >= {a} && +h.dataset.year <= {z}).reduce((s, h) => s + h.parentElement.querySelectorAll('.tl-item').length, 0)")
        x.click(f'[data-stretch="{k}"] button'); x.wait_for_timeout(300)
        refold = not [y for y in years(x) if a <= y <= z]
        ok_fold = 'Few local sources survive' in gap[0][1] and len(ys) >= 2 and cnt == n and refold
        detail = f'{k}: {n} items; expanded years {ys} with {cnt} items; folded again {refold}'
    check('TIMELINE: thin stretches (e.g. 1920–1924) fold into one row "N items. Few local sources survive"; Show expands them, Fold folds again', ok_fold, detail)
    lazy = x.evaluate("() => [document.querySelectorAll('#tl .tl-pic img[loading=lazy]').length, document.querySelectorAll('#tl .tl-pic img').length]")
    check('TIMELINE: photo thumbnails load lazily (all but the first years)', lazy[0] > 0 and lazy[0] >= lazy[1] - 12, f'{lazy}')

    # filters change the histogram; a menu works from the keyboard
    h0 = hist(x)
    x.click('.tl-chips button:has-text("Steam and cog")'); x.wait_for_timeout(400)
    h1n = hist(x); steam_left = x.evaluate("() => document.querySelectorAll('#tl [data-kind=timetable]').length")
    x.click('.tl-chips button:has-text("Steam and cog")'); x.wait_for_timeout(300)
    x.focus('.tl-menu-b:has-text("Type")'); x.keyboard.press('Enter'); x.wait_for_timeout(200)
    in_menu = x.evaluate("() => document.activeElement.type === 'checkbox'")
    x.keyboard.press('Space'); x.wait_for_timeout(300); x.keyboard.press('ArrowDown'); x.keyboard.press('Space'); x.wait_for_timeout(300)
    x.keyboard.press('Escape'); x.wait_for_timeout(200)
    after = x.evaluate("() => [document.activeElement.classList.contains('tl-menu-b'), !!document.querySelector('.tl-menu-pop'), document.querySelector('.tl-menu-b').textContent]")
    h2n = hist(x)
    tgt = x.evaluate("() => [...document.querySelectorAll('.tl-chip, .tl-menu-b')].map(b => b.getBoundingClientRect().height)")
    check('TIMELINE: filters change the histogram (steam off, two types chosen by keyboard); the menu opens, ticks and closes by keyboard; chips are 44 px',
          h1n < h0 and steam_left == 0 and in_menu and after[0] and not after[1] and '2 chosen' in after[2] and 0 < h2n < h0 and min(tgt) >= 44,
          f'histogram {h0} -> steam off {h1n} -> 2 types {h2n}; menu {in_menu} {after}; min chip {min(tgt)}')
    x.close()

    # search: Broadmoor, Canon -> Cañon, a typed year and a range
    x = page('#view=timeline&q=Broadmoor')
    ids = set(shown(x))
    exp = {k for k, e in ev.items() if 'broadmoor' in (e.get('headline', '') + ' ' + e['where']).lower()}
    marks = x.evaluate("() => [...document.querySelectorAll('#tl mark')].map(m => m.textContent.toLowerCase())")
    nomark = x.evaluate("() => [...document.querySelectorAll('#tl .tl-item')].filter(e => !e.querySelector('mark')).length")
    check('TIMELINE search: "Broadmoor" lists every event whose headline or where names it, and marks the match with <mark>',
          exp and exp <= ids and marks and all(m == 'broadmoor' for m in marks) and not x.query_selector('#tl .tl-thin'), f'{len(ids)} items, {len(exp)} expected all in: {exp <= ids}; {len(marks)} marks; {nomark} items match in source text only')
    x.fill('#tl-q', 'Canon')
    try: x.wait_for_function("() => [...document.querySelectorAll('#tl mark')].some(m => m.textContent.toLowerCase() === 'cañon')", timeout=5000)
    except Exception: pass
    cm = x.evaluate("() => [...document.querySelectorAll('#tl mark')].map(m => m.textContent)")
    check('TIMELINE search: "Canon" finds "Cañon" (accents folded; Canyon too)', any(m.lower() == 'cañon' for m in cm), f'{len(shown(x))} items; marks {sorted(set(cm))[:6]}')
    x.fill('#tl-q', 'pikes peak')
    try: x.wait_for_function("() => [...document.querySelectorAll('#tl mark')].some(m => /pike['’]s/i.test(m.textContent))", timeout=5000)
    except Exception: pass
    pm = x.evaluate("() => [...document.querySelectorAll('#tl mark')].map(m => m.textContent)")
    check("TIMELINE search: \"pikes peak\" finds \"Pike's Peak\" (period spelling)", any("Pike's" in m or 'Pike’s' in m for m in pm), f'{sorted(set(pm))[:6]}')
    x.fill('#tl-q', '1906')
    try: x.wait_for_function("() => { const hs = [...document.querySelectorAll('#tl h2')].map(h => h.dataset.year); return hs.length === 1 && hs[0] === '1906'; }", timeout=5000)
    except Exception: pass
    r1, y1 = brush(x), years(x)
    x.fill('#tl-q', '1900–1910')
    try: x.wait_for_function("() => { const hs = [...document.querySelectorAll('#tl h2')].map(h => Number(h.dataset.year)); return hs.length > 3 && Math.min(...hs) >= 1900 && Math.max(...hs) <= 1910; }", timeout=5000)
    except Exception: pass
    r2, y2 = brush(x), years(x)
    check('TIMELINE search: "1906" sets the year range to 1906 and "1900–1910" to 1900–1910 (no text match)',
          r1 == [1906, 1906] and y1 == [1906] and r2 == [1900, 1910] and y2 and min(y2) >= 1900 and max(y2) <= 1910 and len(y2) > 3, f'{r1} {y1}; {r2} {y2[:3]}..')
    x.close()

    # the brush by keyboard, then the hash
    x = page('#view=timeline', hc=True)
    x.focus('.tl-ha'); [x.keyboard.press('PageUp') for _ in range(3)]; x.keyboard.press('ArrowRight')
    x.focus('.tl-hb'); [x.keyboard.press('PageDown') for _ in range(5)]
    x.wait_for_timeout(900)
    r, ys, hh = brush(x), years(x), x.evaluate("() => location.hash")
    check('TIMELINE: the year brush moves by keyboard (Page Up/Down 10 years, arrows 1) and the list and the link follow',
          r == [1902, 1921] and ys and min(ys) >= 1902 and max(ys) <= 1921 and 'from=1902' in hh and 'to=1921' in hh, f'{r}; years {ys[:2]}..{ys[-1:]}; {hh}')
    # a drag on the strip
    bb = x.evaluate("() => { const r = document.querySelector('.tl-hist').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    px = lambda y: bb[0] + (y - 1871 + 0.5) / 101 * bb[2]
    x.mouse.move(px(1930), bb[1] + bb[3] / 2); x.mouse.down(); x.mouse.move(px(1935), bb[1] + bb[3] / 2, steps=5); x.mouse.move(px(1940), bb[1] + bb[3] / 2, steps=5); x.mouse.up(); x.wait_for_timeout(300)
    rd = brush(x)
    check('TIMELINE: dragging on the strip chooses a year range', rd == [1930, 1940], f'{rd}')
    # typing: the link is written through the debounced helper
    x.evaluate("() => { window.__hc = []; }")
    x.click('#tl-q'); x.keyboard.type('Broadmoor Cheyenne Mountain Manitou', delay=35); x.wait_for_timeout(1200)
    n, hq = x.evaluate("() => window.__hc.length"), x.evaluate("() => location.hash")
    check('TIMELINE: typing 35 characters writes the link a few times at most (debounced), and the search ends up in it', n <= 4 and 'q=Broadmoor+Cheyenne+Mountain+Manitou' in hq, f'{n} writes; {hq}')
    live = x.evaluate("() => document.getElementById('tl-live').textContent")
    check('TIMELINE: the result count is said in a polite live region', bool(re.match(r'\d+ items?', live)) and x.evaluate("() => document.getElementById('tl-live').getAttribute('aria-live')") == 'polite', live)
    x.close()

    # deep link: q, from, to and id restored; the item scrolled to and marked
    cand = sorted((e['date']['from'], k) for k, e in ev.items() if (e['date'].get('from') or '')[:4] in ('1902', '1903', '1906') and 'tejon' in (e.get('headline', '') + e['where']).lower())
    tid = cand[-1][1] if cand else next(iter(ev))
    x = page(f'#view=timeline&q=Tejon&from=1900&to=1912&id={tid}')
    x.wait_for_timeout(600)
    st = x.evaluate(f"""() => {{ const e = document.querySelector('[data-item="{tid}"]'); const r = e && e.getBoundingClientRect();
        return [document.getElementById('tl-q').value, e ? e.classList.contains('tl-hit') : false, r ? Math.round(r.top) : null, r ? Math.round(r.bottom) : null, innerHeight]; }}""")
    check('TIMELINE: a deep link restores q, from, to and id (the item is scrolled into view and marked)',
          st[0] == 'Tejon' and brush(x) == [1900, 1912] and st[1] and st[2] is not None and st[2] < st[4] and st[3] > 0, f'{tid}: {st}; brush {brush(x)}')
    # show on the map
    sel = x.evaluate(f"""() => document.querySelector('[data-item="{tid}"] .tl-acts a[data-go=map]').getAttribute('href')""")
    x.click(f'[data-item="{tid}"] .tl-acts a[data-go=map]'); x.wait_for_timeout(1500)
    m = x.evaluate("() => [location.hash, !!document.getElementById('tl'), document.getElementById('yr').textContent, getComputedStyle(document.getElementById('app')).visibility]")
    yr = (ev[tid]['date']['from'] or '')[:4]
    sid = re.search(r'sel=([^&]+)', sel)
    check('TIMELINE: "Show on the map" opens the time map at the item\'s date with its line selected; Back returns to the timeline',
          not m[1] and m[3] == 'visible' and 'view=map' in m[0] and yr in m[2] and (not sid or f'sel={sid.group(1)}' in m[0]), f'{sel} -> {m}')
    x.go_back(); x.wait_for_timeout(1200)
    bk = x.evaluate("() => [!!document.getElementById('tl'), document.getElementById('tl-q') && document.getElementById('tl-q').value, location.hash]")
    check('TIMELINE: Back from the map returns to the timeline with its search', bk[0] and bk[1] == 'Tejon', f'{bk}')
    x.close()

    # phone: no sideways scroll, 44 px targets, the Filters sheet
    x = page('#view=timeline&q=Broadmoor', vp={'width': 390, 'height': 844})
    sw = x.evaluate("() => [document.documentElement.scrollWidth, document.querySelector('#tl').scrollWidth, document.querySelector('.tl-list').scrollWidth, document.querySelector('.tl-list').clientWidth]")
    small = x.evaluate("""() => [...document.querySelectorAll('#tl .tl-top button, #tl .tl-top input, #tl .views a, #tl .tl-acts a, #tl .tl-thin button, #tl .tl-h')]
        .filter(e => e.offsetParent).map(e => [e.className || e.tagName, Math.round(e.getBoundingClientRect().height), Math.round(e.getBoundingClientRect().width)]).filter(r => r[1] < 44 || r[2] < 44)""")
    fb = x.evaluate("() => document.querySelector('.tl-fbtn') && document.querySelector('.tl-fbtn').textContent")
    # the sheet takes focus in the same effect that starts listening for Escape: wait for that, not a fixed time
    x.click('.tl-fbtn'); x.wait_for_function("() => { const d = document.querySelector('.tl-sheet[role=dialog]'); return !!d && d.contains(document.activeElement); }", timeout=5000)
    dlg = x.evaluate("() => { const d = document.querySelector('.tl-sheet[role=dialog]'); return d ? [d.contains(document.activeElement), Math.round(d.getBoundingClientRect().bottom), [...d.querySelectorAll('button')].map(b => b.getBoundingClientRect().height).filter(h => h < 44).length] : null; }")
    x.keyboard.press('Escape')
    # wait for the app's state, not a fixed time (GOAL-5 A3: 200 ms was too short on a loaded machine)
    GONE = "() => !document.querySelector('.tl-sheet') && document.activeElement.classList.contains('tl-fbtn')"
    try: x.wait_for_function(GONE, timeout=5000)
    except Exception: pass
    gone = x.evaluate(GONE)
    check('TIMELINE phone (390 × 844): no horizontal scroll, 44 px targets, "Filters" opens a bottom sheet (focus inside, Escape closes)',
          sw[0] <= 390 and sw[1] <= 390 and sw[2] <= sw[3] and not small and fb and fb.startswith('Filters') and dlg and dlg[0] and dlg[1] <= 844 and dlg[2] == 0 and gone,
          f'scroll widths {sw}; small {small[:4]}; button {fb}; sheet {dlg}; closed {gone}')
    x.close()

ABOUT_H = ['About this atlas', 'Made with AI.', 'Accuracy is strived for but not guaranteed.', 'For education and entertainment only.']

def run_about(b, base, port, check, errors, models_on=True):
    """Owner request 2026-12-13 20:52: an About and disclaimer control on every view opens an accessible dialog; #about too."""
    res = {}
    for name, h, vp in [('map', '#date=1907-07-01&view=map', None), ('map phone', '#date=1907-07-01&view=map', {'width': 390, 'height': 844}),
                        ('timeline', '#date=1907-07-01&view=timeline', None), ('timeline phone', '#view=timeline', {'width': 390, 'height': 844}),
                        ('day', '#date=1909-12-01&view=day&t=0900', None), ('day phone', '#date=1909-12-01&view=day&t=0900', {'width': 390, 'height': 844})] + ([('model', None, None)] if models_on else []):
        x = b.new_page(viewport=vp or {'width': 1440, 'height': 900})
        x.on('pageerror', lambda e: errors.append('about: ' + str(e)))
        if h is None:
            x.goto(base + '#date=1907-07-01&view=map'); x.wait_for_selector('#side h2')
            mid = x.evaluate("() => fetch('data/models.json').then(r => r.json()).then(j => (j.models || [])[0]?.id)")
            open_at(x, base + f'#date=1907-07-01&view=model&model={mid}'); x.wait_for_selector('.modal .about-b', timeout=30000)
        else:
            x.goto(base + h); x.wait_for_selector('#side h2, #tl .tl-year, #tl .tl-thin', timeout=30000)
        x.wait_for_timeout(600)
        btn = '.modal .about-b' if h is None else ('#tl .about-b' if 'timeline' in name else '.band .about-b')
        x.focus(btn); x.keyboard.press('Enter'); x.wait_for_timeout(300)
        d = x.evaluate("""() => { const d = document.querySelector('[role=dialog][aria-labelledby=about-h]');
            return d ? { heads: [...d.querySelectorAll('h2, h3')].map(e => e.textContent), modal: d.getAttribute('aria-modal'), inside: d.contains(document.activeElement),
              label: document.getElementById(d.getAttribute('aria-labelledby')).textContent } : null; }""")
        x.keyboard.press('Tab'); x.keyboard.press('Tab'); x.keyboard.press('Tab')
        trapped = x.evaluate("() => { const d = document.querySelector('[role=dialog][aria-labelledby=about-h]'); return !!d && d.contains(document.activeElement); }")
        x.keyboard.press('Escape'); x.wait_for_timeout(300)
        after = x.evaluate(f"() => [!document.querySelector('[aria-labelledby=about-h]'), document.activeElement === document.querySelector('{btn}'), !!document.querySelector('.modal')]")
        # the "Free to reuse." paragraph was added at the owner's request (commit 3fc3bdc); the app dialog carries it
        res[name] = bool(d and d['heads'] in (ABOUT_H, ABOUT_H + ['Free to reuse.']) and d['modal'] == 'true' and d['inside'] and trapped and after[0] and after[1] and (h is not None or after[2]))
        if not res[name]: res[name] = f'{d} trapped {trapped} after {after}'
        x.close()
    check(f'ABOUT: the About and disclaimer control opens the dialog (aria-modal, labelled, the three headings verbatim) on map, timeline, day{' and model' if models_on else ''} views, desktop and phone; Tab stays inside; Escape closes and returns focus (and leaves the 3D viewer open)',
          all(v is True for v in res.values()), f'{res}')
    x = b.new_page(viewport={'width': 1440, 'height': 900}); x.goto(base + '#about'); x.wait_for_selector('[role=dialog][aria-labelledby=about-h]', timeout=30000)
    ok1 = x.evaluate("() => document.activeElement.closest('[role=dialog]') !== null")
    x.keyboard.press('Escape'); x.wait_for_timeout(300)
    ok2 = x.evaluate("() => !document.querySelector('[aria-labelledby=about-h]') && document.activeElement.classList.contains('about-b')")
    open_at(x, base + '#date=1903-10-01&view=timeline&q=Manitou&about'); x.wait_for_selector('[role=dialog][aria-labelledby=about-h]', timeout=30000)
    x.wait_for_selector('#tl-q', timeout=30000)
    ok3 = x.evaluate("() => !!document.getElementById('tl') && document.getElementById('tl-q').value === 'Manitou'"); x.close()
    check('ABOUT: the link #about opens the dialog (alone, or with a view: #…&view=timeline&about); Escape returns focus to the About control', ok1 and ok2 and ok3, f'{ok1} {ok2} {ok3}')
    x = b.new_page(viewport={'width': 1440, 'height': 900})
    x.route(lambda u: not u.startswith(f'http://127.0.0.1:{port}'), lambda r: r.abort())
    x.goto(f'http://127.0.0.1:{port}/atlas-leaflet.html?nofallback#y=1907&m=7'); x.wait_for_timeout(800)
    lf = x.evaluate("() => { const b = document.getElementById('about-b'), d = document.getElementById('about'); if (!b || !d) return null; b.click(); return [d.open, [...d.querySelectorAll('h2, h3')].map(e => e.textContent)]; }")
    x.close()
    check('ABOUT: the Leaflet fallback page has the About and disclaimer control and the same text', bool(lf and lf[0] and lf[1] == ABOUT_H + ['Free to reuse.']), f'{lf}')

def run_models_off(b, base, port, check, errors):
    """3D models switched off (src/features.ts): no entry point, view=model falls back to the map, the viewer is never loaded."""
    x = b.new_page(viewport={'width': 1440, 'height': 900}); reqs = []
    x.on('pageerror', lambda e: errors.append('models off: ' + str(e))); x.on('request', lambda r: reqs.append(r.url))
    x.add_init_script(HC)
    x.goto(base + '#date=1910-07-01&view=model&model=csi-power-house-1902&sel=place:csi-power-house-1902'); x.wait_for_selector('#side h2', timeout=30000); x.wait_for_timeout(2500)
    st = x.evaluate("""() => [location.hash, !!document.querySelector('.modal'), document.getElementById('yr').textContent, document.querySelector('#side').innerText.includes('View 3D reconstruction'),
        [...document.querySelectorAll('button')].filter(b => /3D models|^3D$/.test(b.textContent.trim())).length, window.__hc.length]""")
    open_at(x, base + '#date=1910-07-01&view=data'); x.wait_for_selector('.roster', timeout=30000); x.wait_for_timeout(300)
    roster3d = x.evaluate("() => document.querySelectorAll('.roster button').length")
    chunk = [u for u in reqs if 'ModelViewer' in u or '/three' in u.lower()]
    x.close()
    check('MODELS OFF: no 3D models button, no "View 3D reconstruction", no roster 3D links; view=model opens the map at its date with the place kept; no ModelViewer chunk requested; no hash write loop',
          'view=map' in st[0] and 'model=' not in st[0] and 'sel=place:csi-power-house-1902' in st[0] and not st[1] and '1910' in st[2] and not st[3] and st[4] == 0 and roster3d == 0 and not chunk and st[5] <= 3,
          f'{st}; roster buttons {roster3d}; chunks {chunk[:2]}')

def run_credit(b, base, port, check, errors):
    """The map's credit box (the "i" button) keeps all its text inside its border, and nothing covers it while open."""
    res = {}
    for name, h, vp in [('map', '#date=1907-07-01&view=map', None), ('day', '#date=1909-12-01&view=day&t=0900', None),
                        ('map phone', '#date=1907-07-01&view=map', {'width': 390, 'height': 844}), ('day phone', '#date=1909-12-01&view=day&t=0900', {'width': 390, 'height': 844})]:
        x = b.new_page(viewport=vp or {'width': 1400, 'height': 900})
        x.on('pageerror', lambda e: errors.append('credit: ' + str(e)))
        x.goto(base + h); x.wait_for_selector('.maplibregl-ctrl-attrib', timeout=30000); x.wait_for_timeout(1500)
        x.evaluate("() => { if (!document.querySelector('.maplibregl-compact-show')) document.querySelector('.maplibregl-ctrl-attrib-button').click(); }"); x.wait_for_timeout(300)
        r = x.evaluate("""() => { const a = document.querySelector('.maplibregl-ctrl-attrib'), i = a.querySelector('.maplibregl-ctrl-attrib-inner');
            const box = a.getBoundingClientRect(), rg = document.createRange(); rg.selectNodeContents(i);
            const rs = [...rg.getClientRects()].filter(q => q.width > 0);
            const scroll = a.scrollHeight > a.clientHeight + 1 && getComputedStyle(a).overflowY === 'auto';
            const out = rs.filter(q => q.bottom > box.bottom + 0.5 || q.top < box.top - 0.5 || q.left < box.left - 0.5 || q.right > box.right + 0.5).length;
            const covered = rs.filter(q => { const e = document.elementFromPoint(q.left + Math.min(20, q.width / 2), (q.top + q.bottom) / 2); return e && !a.contains(e); }).length;
            return { lines: rs.length, out, scroll, covered, shown: a.classList.contains('maplibregl-compact-show') }; }""")
        res[name] = r if not (r['shown'] and r['lines'] and (r['out'] == 0 or r['scroll']) and (r['covered'] == 0 or r['scroll'])) else True
        x.close()
    check('CREDIT: the map credit box keeps every line of its text inside its border (or scrolls), uncovered, on the map and Day views, desktop and phone',
          all(v is True for v in res.values()), f'{res}')

def run_selection(b, base, port, check, errors):
    """Owner feedback 2026-12-13 21:11: a selection shows below the tabs; Back to <tab>, Close, Escape and the browser's
    Back each clear it (no sel= in the link) and return to the tab that was open."""
    PICK = """(lbl) => { const row = [...document.querySelectorAll('#tabpanel .ev-links')].find(r => (r.querySelector('.lbl') || {}).textContent === lbl);
        const btn = row && row.querySelector('button.lnk:not(.more)'); if (btn) btn.click(); return !!btn; }"""
    STATE = """() => { const tl = document.querySelector('#side [role=tablist]'), bk = document.getElementById('back'), x = document.querySelector('#side .sel-x');
        return { tabs: !!tl && tl.offsetParent !== null && tl.getBoundingClientRect().height > 0, back: bk ? bk.textContent : null, backH: bk ? Math.round(bk.getBoundingClientRect().height) : 0,
          close: x ? x.getAttribute('aria-label') : null, hash: location.hash, focus: document.activeElement && document.activeElement.id, selH: !!document.getElementById('sel-h') }; }"""
    res = {}
    for dev, vp in [('desktop', {'width': 1400, 'height': 900}), ('phone', {'width': 390, 'height': 844})]:
        x = b.new_page(viewport=vp); x.on('pageerror', lambda e: errors.append('selection: ' + str(e)))
        x.goto(base + '#date=1902-07-01&view=map'); x.wait_for_selector('#side [role=tablist]', timeout=30000); x.wait_for_timeout(1200)
        if dev == 'phone': x.click('#sheet-handle'); x.wait_for_timeout(400)
        out = []
        for lbl in ('On the map:', 'Places:'):
            for how in ('button', 'close', 'escape', 'history'):
                if not x.evaluate(PICK, lbl): out.append(f'{lbl} no link'); break
                x.wait_for_timeout(900); s1 = x.evaluate(STATE)
                if how == 'button': x.click('#back')
                elif how == 'close': x.click('#side .sel-x')
                elif how == 'escape': x.keyboard.press('Escape')
                else: x.evaluate("() => history.back()")
                x.wait_for_timeout(900); s2 = x.evaluate(STATE)
                ok = (s1['tabs'] and s1['selH'] and s1['back'] == '← Back to Events' and s1['backH'] >= 44 and s1['close'] == 'Close selection' and 'sel=' in s1['hash']
                      and not s2['selH'] and s2['tabs'] and 'sel=' not in s2['hash'] and ('view=map' in s2['hash'] or 'view=' not in s2['hash']) and (how == 'history' or s2['focus'] == 'tab-events'))
                if not ok: out.append(f'{lbl} {how}: {s1} -> {s2}')
        # from the Routes tab: the back button names Routes and returns there
        open_at(x, base + '#date=1925-06-01&view=routes'); x.wait_for_selector('#side [role=tablist]', timeout=30000); x.wait_for_timeout(1200)
        if dev == 'phone': x.click('#sheet-handle'); x.wait_for_timeout(400)
        picked = x.evaluate("() => { const b = document.querySelector('#tabpanel [data-route] button.lnk, #tabpanel button.lnk'); if (b) b.click(); return b ? b.textContent : null; }")
        x.wait_for_timeout(900); s1 = x.evaluate(STATE); x.click('#back'); x.wait_for_timeout(900); s2 = x.evaluate(STATE)
        if not (picked and s1['back'] == '← Back to Routes' and s1['tabs'] and 'view=routes' in s2['hash'] and 'sel=' not in s2['hash'] and s2['focus'] == 'tab-routes'):
            out.append(f'routes: {picked} {s1} -> {s2}')
        res[dev] = out or True
        x.close()
    check('SELECTION: with a line or place selected the tabs stay; "← Back to <tab>" (44 px), Close (×), Escape and the browser Back each clear sel= and return to the tab (desktop and phone)',
          all(v is True for v in res.values()), f'{res}')
