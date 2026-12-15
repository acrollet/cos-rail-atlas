#!/usr/bin/env python3
"""GOAL-5 B1/B3: guided stories, checked in the browser on a built site (dist).
Per story: every step renders without a page error (heading and text as in atlas.json); the app's view state matches
the step (date, view, selection or Day mark, map framing, Day clock, ridden route, timeline); every cited id resolves
(an event or source shows its record in the card, a segment, place or route opens its evidence panel, whose back button
returns to the step); a keyboard walk (arrow keys) from the first step to the last and back; a deep link to a middle
step restores it; "Leave the story" returns to the map at the same date; the phone layout (390 x 844) shows the card in
the bottom sheet with 44 px controls and no sideways scrolling. Once: the entry points (header "Stories" dialog, the
opening view's links, a card per story in the timeline), and reduced motion (the map jumps instead of easing).
Usage: python3 tests/story_checks.py [dist]   (ATLAS_BROWSER=webkit runs it in WebKit)"""
import functools, http.server, json, math, os, socketserver, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from nav import open_at
DIST = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'dist'))
A = json.load(open(os.path.join(DIST, 'data', 'atlas.json'), encoding='utf-8'))
STORIES = sorted(A['stories'].values(), key=lambda s: s['steps'][0]['date'])
results = []
def check(n, ok, d=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + n + (f' ({d})' if d else ''), flush=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=DIST)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
slug = lambda sid: sid.split(':', 1)[1]
month = lambda d: int(d[:4]) * 12 + int(d[5:7]) - 1
hhmm = lambda s: int(s[:2]) * 60 + int(s[2:]) if s else None
def name_of(i):
    for k in ('segments', 'places', 'routes'):
        if i in A[k]: return A[k][i].get('name') or A[k][i].get('line_name')
    return None
STATE = "() => window.__atlasState"
def card_at(pg, sid, i, timeout=30000):
    pg.wait_for_selector(f'.story[data-story="{sid}"][data-step="{i + 1}"]', timeout=timeout)

def state_problems(pg, s, i, phone=False):
    """What in the app's state does not match step i of story s ([] when all match)."""
    st = s['steps'][i]; v = st['view']; bad = []
    # the step has been applied (the state read below is from the render after it), and the link written
    try: pg.wait_for_function("a => window.__atlasState && window.__atlasState.applied === a", arg=f"{s['id']}#{i}", timeout=15000)
    except Exception: bad.append('step not applied')
    want_h = f"#date={st['date'][:7]}-01&view=story&story={slug(s['id'])}&step={i + 1}"
    try: pg.wait_for_function("h => location.hash === h", arg=want_h, timeout=5000)
    except Exception: pass
    # the map settles first (an easing move ends; reduced motion: none)
    try: pg.wait_for_function("() => !window.__atlasMap || !window.__atlasMap.isMoving()", timeout=10000)
    except Exception: bad.append('map still moving')
    S = pg.evaluate(STATE)
    if S['story'] != {'id': s['id'], 'step': i}: bad.append(f"story {S['story']}")
    if S['t'] != month(st['date']): bad.append(f"date {S['t']} != {month(st['date'])}")
    h = pg.evaluate('location.hash')
    if h != want_h: bad.append(f'hash {h}')
    want_tab = {'day': 'day', 'ride': 'ride', 'routes': 'routes'}.get(v, 'events')
    if S['tab'] != want_tab: bad.append(f"tab {S['tab']}")
    if S['tlOpen'] != (v == 'timeline'): bad.append(f"timeline open {S['tlOpen']}")
    if v in ('map', 'routes') and S['sel'] != st.get('sel'): bad.append(f"sel {S['sel']} != {st.get('sel')}")
    if v == 'day':
        if S['sel'] is not None or S['mark'] != st.get('sel'): bad.append(f"day mark {S['mark']} sel {S['sel']}")
        if S['clock'] != hhmm(st.get('t')): bad.append(f"clock {S['clock']} != {hhmm(st.get('t'))}")
        try: pg.wait_for_function("() => window.__atlasState.dayScene && document.querySelector('#day-canvas')", timeout=20000)
        except Exception: bad.append('no Day scene')
    if v == 'ride':
        if S['rideRoute'] != st.get('route'): bad.append(f"ride {S['rideRoute']}")
        try: pg.wait_for_function("r => JSON.stringify(window.__atlasMap.getFilter('routes')).includes(r)", arg=st['route'], timeout=10000)
        except Exception: bad.append('route not drawn')
    if v == 'timeline':
        try: pg.wait_for_selector('#tl .tl-item', timeout=30000); pg.wait_for_selector('#story-float', timeout=5000)
        except Exception: bad.append('timeline or its story card not shown')
    if st.get('at') and v != 'timeline':
        lon, lat, z = st['at']
        # the position the app reports (the centre of the part of the map not under the phone sheet)
        try: pg.wait_for_function("([lon, lat]) => { const m = window.__atlasMap; return m && !m.isMoving(); }", arg=[lon, lat], timeout=10000)
        except Exception: pass
        if not phone:
            c = pg.evaluate("() => { const m = window.__atlasMap, c = m.getCenter(); return [c.lng, c.lat, m.getZoom()]; }")
            dm = math.hypot((c[0] - lon) * 111320 * math.cos(math.radians(lat)), (c[1] - lat) * 110540)
            # a centre the map's bounds (the topo box) do not allow is moved inside them: then the view touches an edge
            clamped = pg.evaluate("() => { const m = window.__atlasMap, b = m.getBounds(), x = m.getMaxBounds(); if (!x) return false; const e = 1e-4;"
                                  " return b.getWest() <= x.getWest() + e || b.getEast() >= x.getEast() - e || b.getSouth() <= x.getSouth() + e || b.getNorth() >= x.getNorth() - e; }")
            if (dm > 25 and not clamped) or abs(c[2] - z) > 0.05: bad.append(f'map at {c} not {st["at"]} ({dm:.0f} m)')
    # the card shows the step's heading and text
    hd = pg.locator('.story #story-h').inner_text().strip(); tx = pg.locator('.story .story-text').inner_text().strip()
    if hd != st['heading'].strip(): bad.append(f'heading {hd!r}')
    if ' '.join(tx.split()) != ' '.join(st['text'].split()): bad.append('text differs')
    return bad

def cite_problems(pg, s, i):
    """Each cited id: in the card, and resolving to its record or its evidence panel (and back to the step)."""
    st = s['steps'][i]; bad = []; panels = 0
    ids = pg.eval_on_selector_all('.story .story-cites li[data-cite]', 'ls => ls.map(l => l.dataset.cite)')
    if ids != st['cites']: bad.append(f'cites shown {ids}')
    for c in st['cites']:
        li = pg.locator(f'.story .story-cites li[data-cite="{c}"]')
        btn = li.locator(':scope > button.lnk')
        nm = name_of(c)
        if nm is not None:
            btn.click()
            try:
                pg.wait_for_function("n => { const h = document.querySelector('#side #sel-h'); return h && h.textContent.includes(n); }", arg=nm, timeout=10000)
                if 'the story' not in pg.locator('#side #back').inner_text(): bad.append(f'{c}: back button {pg.locator("#side #back").inner_text()!r}')
                pg.click('#side #back'); card_at(pg, s['id'], i, 15000); panels += 1
            except Exception as e:
                bad.append(f'{c}: panel ({str(e)[:60]})')
                try: pg.click('#side #back', timeout=2000); card_at(pg, s['id'], i, 10000)
                except Exception: pass
        else:
            btn.click()
            sel = f'.story .story-cites li[data-cite="{c}"] .story-ev ' + (f'[data-event="{c}"]' if c.startswith('evt:') else f'[data-source="{c}"]')
            try:
                pg.wait_for_selector(sel, timeout=5000)
                body = pg.locator(sel).inner_text()
                if c.startswith('evt:') and 'Source' not in body: bad.append(f'{c}: no source line')
                if c.startswith('src:') and A['sources'][c]['title'][:20] not in body: bad.append(f'{c}: no title')
                btn.click(); pg.wait_for_selector(sel, state='detached', timeout=5000)
            except Exception as e:
                bad.append(f'{c}: record ({str(e)[:60]})')
    return bad, panels

with sync_playwright() as p:
    wk = os.environ.get('ATLAS_BROWSER') == 'webkit'
    launch = (lambda: p.webkit.launch()) if wk else (lambda: p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']))
    b = launch()
    errors = []
    def ctx_page(phone=False, motion='reduce'):
        ctx = b.new_context(viewport={'width': 390, 'height': 844} if phone else {'width': 1400, 'height': 900}, reduced_motion=motion,
                            **({'has_touch': True, **({} if wk else {'is_mobile': True, 'device_scale_factor': 2})} if phone else {}))
        pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
        return ctx, pg
    def go(pg, h):
        open_at(pg, BASE + h)
        pg.wait_for_function("() => window.__atlasState && window.__atlasMap", timeout=60000)

    ctx, pg = ctx_page()
    for s in STORIES:
        sid, n = s['id'], len(s['steps'])
        e0 = len(errors)
        go(pg, f'#view=story&story={slug(sid)}&step=1'); card_at(pg, sid, 0, 60000)
        # every step: renders, its state, its cites; moving on with the Next button
        sp, cp, npanels = {}, {}, 0
        for i in range(n):
            if i: pg.click('.story #story-next'); card_at(pg, sid, i)
            bad = state_problems(pg, s, i)
            if bad: sp[i + 1] = bad
            cb, k = cite_problems(pg, s, i); npanels += k
            if cb: cp[i + 1] = cb
        check(f'{sid}: all {n} steps render with the view state of the step (date, view, selection or Day mark, framing, clock, route, timeline)',
              not sp and len(errors) == e0, json.dumps(sp)[:400] + (f' errors: {errors[e0:][:2]}' if len(errors) > e0 else ''))
        ncites = sum(len(x['cites']) for x in s['steps'])
        check(f'{sid}: all {ncites} cited ids resolve (records shown in the card; {npanels} lines, places or routes open their evidence panel and return)',
              not cp, json.dumps(cp)[:400])
        # keyboard: the arrow keys walk from the first step to the last and back
        go(pg, f'#view=story&story={slug(sid)}&step=1'); card_at(pg, sid, 0, 60000)
        pg.locator('.story .story-title').focus()
        walk = []
        for i in range(1, n):
            pg.keyboard.press('ArrowRight')
            try: card_at(pg, sid, i, 10000); walk.append(i + 1)
            except Exception: break
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
        stay_last = pg.locator('.story').get_attribute('data-step') == str(n)
        back = []
        for i in range(n - 2, -1, -1):
            pg.keyboard.press('ArrowLeft')
            try: card_at(pg, sid, i, 10000); back.append(i + 1)
            except Exception: break
        try: pg.wait_for_function("() => location.hash.endsWith('&step=1')", timeout=5000)
        except Exception: pass
        hs = pg.evaluate('location.hash')
        check(f'{sid}: keyboard walk (arrow keys) from step 1 to {n} and back', walk == list(range(2, n + 1)) and back == list(range(n - 1, 0, -1)) and stay_last
              and hs.endswith(f'step=1'), f'forward {walk}, back {back}, {hs}')
        # a deep link to a middle step restores it
        mid = n // 2
        go(pg, f'#view=story&story={slug(sid)}&step={mid + 1}'); card_at(pg, sid, mid, 60000)
        bad = state_problems(pg, s, mid)
        check(f'{sid}: a deep link to step {mid + 1} restores it', not bad, '; '.join(bad))
        # Leave the story: the map at the same date
        t0 = pg.evaluate(STATE)['t']
        pg.click('.story #story-leave')
        try:
            pg.wait_for_function("() => /view=map/.test(location.hash) && !document.querySelector('.story') && document.querySelector('#side [role=tablist]')", timeout=10000)
            S = pg.evaluate(STATE); h = pg.evaluate('location.hash')
            ok = S['t'] == t0 and S['story'] is None and not S['tlOpen'] and f"date={t0 // 12}-{t0 % 12 + 1:02d}-01" in h
        except Exception as e:
            ok, h = False, str(e)[:80]
        check(f'{sid}: "Leave the story" returns to the map at the same date', ok, h)

    # ---- entry points ----
    go(pg, '#date=1907-07-01&view=map'); pg.wait_for_selector('#side [role=tablist]', timeout=60000)
    links = pg.eval_on_selector_all('#story-links a[data-story]', 'as => as.map(a => [a.dataset.story, a.getAttribute("href")])')
    check('entry: the opening view lists every story', [x[0] for x in links] == [s['id'] for s in STORIES]
          and all(h == f'#view=story&story={slug(i)}&step=1' for i, h in links), str(links))
    pg.click('header .stories-b'); pg.wait_for_selector('.stories-dlg', timeout=5000)
    dl = pg.eval_on_selector_all('.stories-dlg li[data-story]', 'ls => ls.map(l => l.dataset.story)')
    foc = pg.evaluate("() => document.activeElement && document.activeElement.id")
    pg.keyboard.press('Escape'); pg.wait_for_selector('.stories-dlg', state='detached', timeout=5000)
    try:
        pg.wait_for_function("() => document.activeElement && document.activeElement.classList.contains('stories-b')", timeout=2000)
        back_focus = True
    except Exception:
        back_focus = False
    pg.click('header .stories-b'); pg.wait_for_selector('.stories-dlg', timeout=5000)
    pg.click(f'.stories-dlg li[data-story="{STORIES[1]["id"]}"] a')
    try: card_at(pg, STORIES[1]['id'], 0, 20000); entered = not pg.locator('.stories-dlg').count()
    except Exception: entered = False
    check('entry: the header "Stories" control opens a dialog of every story (focus in, Escape closes, focus back) and a link starts the story',
          dl == [s['id'] for s in STORIES] and foc == 'stories-h' and back_focus and entered, f'{dl} focus {foc} back {back_focus} entered {entered}')
    # Back (browser history) leaves a story entered from a link
    pg.go_back()
    try: pg.wait_for_function("() => !document.querySelector('.story') && /view=map/.test(location.hash)", timeout=10000); hb = True
    except Exception: hb = False
    check('entry: Back after entering a story returns to the view before it', hb, pg.evaluate('location.hash'))
    go(pg, '#date=1903-07-01&view=timeline'); pg.wait_for_selector('#tl .tl-item', timeout=60000)
    tl = pg.eval_on_selector_all('#tl [data-story]', 'es => [...new Set(es.map(e => e.dataset.story))]')
    hb2 = pg.locator('#tl .tl-head .stories-b').count()
    # a story card is in the year of the story's first step, and its link starts the story
    sid0 = STORIES[0]['id']; y0 = STORIES[0]['steps'][0]['date'][:4]
    go(pg, f'#date={y0}-07-01&view=timeline&id=year:{y0}'); pg.wait_for_selector(f'#tl .tl-story[data-story="{sid0}"]', timeout=60000)
    in_year = pg.evaluate("([sid, y]) => { const c = document.querySelector(`#tl .tl-story[data-story='${sid}']`); const sec = c && c.closest('section'); return sec && sec.querySelector('h2').dataset.year === y; }", [sid0, y0])
    pg.click(f'#tl .tl-story[data-story="{sid0}"] a[data-go=story]')
    try: card_at(pg, sid0, 0, 20000); tgo = True
    except Exception: tgo = False
    check('entry: the timeline shows a card for every story at its first date (header "Stories" control too); the card starts the story',
          sorted(tl) == sorted(s['id'] for s in STORIES) and hb2 == 1 and in_year and tgo, f'{tl} header {hb2} in year {in_year} go {tgo}')
    ctx.close()

    # ---- phone layout ----
    ctx, pg = ctx_page(phone=True)
    pb = {}
    for s in STORIES:
        n = len(s['steps']); mid = n // 2
        go(pg, f'#view=story&story={slug(s["id"])}&step={mid + 1}'); card_at(pg, s['id'], mid, 60000)
        bad = state_problems(pg, s, mid, phone=True)
        lay = pg.evaluate("""() => { const c = document.querySelector('.story'), r = c.getBoundingClientRect();
          const small = [...c.querySelectorAll('#story-prev, #story-next, #story-leave, .story-cites button.lnk')].filter(b => b.offsetParent && b.getBoundingClientRect().height < 43.5).map(b => b.id || b.textContent.slice(0, 20));
          return { inSheet: !!c.closest('#sheet') || c.id === 'story-float', left: r.left, right: r.right, sw: document.scrollingElement.scrollWidth, vw: innerWidth,
                   bar: !!c.querySelector('.story-bar') && getComputedStyle(c.querySelector('.story-bar')).display !== 'none', small }; }""")
        if not lay['inSheet'] or lay['left'] < -1 or lay['right'] > lay['vw'] + 1 or lay['sw'] > lay['vw'] or not lay['bar'] or lay['small']: bad.append(json.dumps(lay))
        pg.tap('.story #story-next') if mid < n - 1 else pg.tap('.story #story-prev')
        try: card_at(pg, s['id'], mid + 1 if mid < n - 1 else mid - 1, 15000)
        except Exception: bad.append('next by tap')
        if bad: pb[s['id']] = bad
    # the timeline step on a phone: the card floats at the bottom, inside the screen
    lc = [s for s in STORIES if any(x['view'] == 'timeline' for x in s['steps'])]
    for s in lc:
        i = next(k for k, x in enumerate(s['steps']) if x['view'] == 'timeline')
        go(pg, f'#view=story&story={slug(s["id"])}&step={i + 1}'); card_at(pg, s['id'], i, 60000)
        r = pg.evaluate("() => { const r = document.querySelector('#story-float').getBoundingClientRect(); return [r.left, r.right, r.bottom, innerWidth, innerHeight, r.height]; }")
        if r[0] < -1 or r[1] > r[3] + 1 or r[2] > r[4] + 1 or r[5] > r[4] * 0.5: pb[s['id'] + ' timeline'] = r
    check('phone (390 x 844): each story opens at a middle step in the bottom sheet, 44 px controls, progress bar, no sideways scrolling; Next by tap',
          not pb, json.dumps(pb)[:400])
    ctx.close()

    # ---- reduced motion: jump, not ease ----
    s = next(x for x in STORIES if sum(1 for st in x['steps'] if st['view'] == 'map' and st.get('at')) >= 2)
    i = next(k for k in range(1, len(s['steps'])) if s['steps'][k]['view'] == 'map' and s['steps'][k].get('at') and s['steps'][k - 1].get('at') and s['steps'][k - 1]['at'] != s['steps'][k]['at'])
    moving = {}
    for motion in ('reduce', 'no-preference'):
        ctx, pg = ctx_page(motion=motion)
        go(pg, f'#view=story&story={slug(s["id"])}&step={i}'); card_at(pg, s['id'], i - 1, 60000)
        pg.wait_for_function("() => window.__atlasMap.loaded() && !window.__atlasMap.isMoving()", timeout=30000)
        pg.evaluate("() => { window.__mv = false; window.__atlasMap.on('move', () => { if (window.__atlasMap.isEasing()) window.__mv = true; }); }")
        pg.click('.story #story-next'); card_at(pg, s['id'], i)
        pg.wait_for_timeout(1500)
        moving[motion] = pg.evaluate('window.__mv')
        ctx.close()
    check('reduced motion: a step change jumps the map (no easing); without it the map eases', moving == {'reduce': False, 'no-preference': True}, str(moving))
    b.close()
srv.shutdown()
print(f'{sum(results)} of {len(results)} story checks passed')
sys.exit(0 if all(results) else 1)
