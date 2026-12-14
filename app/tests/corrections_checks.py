"""Report-a-correction links and licence notices (owner request 2026-12-14; served-media rights audit 2026-12-14).
Called from tests/parity.py: run(b, base, port, atlas, dist, check, errors)."""
from nav import open_at   # GOAL-5 A3: a full load without reload() (tests/nav.py)
import os, json, re
from urllib.parse import urlsplit, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_NEW = 'https://github.com/acrollet/cos-rail-atlas/issues/new'
MAX = 6000


def site_url():
    j = json.load(open(os.path.join(HERE, '..', 'site.json'))) if os.path.exists(os.path.join(HERE, '..', 'site.json')) else {}
    u = (os.environ.get('SITE_URL') or j.get('SITE_URL') or '').strip()
    return (u if u.endswith('/') else u + '/') if u else ''


def link_ok(href, site):
    """The correction link points at the repository's new-issue form with template=correction.yml, carries an absolute deep
    link on SITE_URL (never a GPS point), a title of at most 120 characters, and is under MAX characters in all."""
    if not href: return False, 'no link'
    u = urlsplit(href); q = parse_qs(u.query)
    base = f'{u.scheme}://{u.netloc}{u.path}'
    link = (q.get('link') or [''])[0]; title = (q.get('title') or [''])[0]
    probs = []
    if base != REPO_NEW: probs.append('base ' + base)
    if q.get('template') != ['correction.yml']: probs.append(f"template {q.get('template')}")
    if not (q.get('item_id') or [''])[0]: probs.append('no item_id')
    if not link.startswith('https://') or (site and not link.startswith(site)) or '#' not in link: probs.append('link ' + link[:80])
    if re.search(r'(^|[#&])pt=', link): probs.append('link carries a point')
    if not title.startswith('Correction: ') or len(title) > 120: probs.append('title ' + title[:60])
    if len(href) >= MAX: probs.append(f'{len(href)} chars')
    return not probs, '; '.join(probs) or f'{len(href)} chars, link {link[:70]}'


ATTRS = """(sel) => { const a = document.querySelector(sel); if (!a) return null; const r = a.getBoundingClientRect();
  return { href: a.href, target: a.target, rel: a.rel, text: a.textContent.trim(), h: r.height, w: r.width, tag: a.tagName }; }"""


def _one(pg, sel, site):
    a = pg.evaluate(ATTRS, sel)
    if not a: return False, f'no {sel}'
    ok, det = link_ok(a['href'], site)
    form = a['tag'] == 'A' and a['target'] == '_blank' and 'noopener' in a['rel'] and a['text'] == 'Report a correction' and a['h'] >= 24
    return ok and form, f"{det}; target {a['target']} rel {a['rel']} height {a['h']:.0f}"


def run(b, base, port, atlas, dist, check, errors):
    site = site_url()
    seg = next((k for k, s in atlas['segments'].items() if s.get('geometry')), next(iter(atlas['segments'])))
    pl = next(iter(atlas['places']))
    pg = b.new_page(viewport={'width': 1440, 'height': 900}); pg.on('pageerror', lambda e: errors.append('corrections: ' + str(e)))
    res = {}
    # an event item (the Events tab of the map)
    pg.goto(base + '#date=1907-07-01&view=map'); pg.wait_for_selector('#side .ev a.corr', timeout=30000)
    res['event item'] = _one(pg, '#side .ev a.corr', site)
    # a segment's evidence panel
    open_at(pg, base + f'#date=1907-07-01&view=map&sel={seg}'); pg.wait_for_selector('#side .sel-corr a.corr', timeout=30000)
    res['segment panel'] = _one(pg, '#side .sel-corr a.corr', site)
    href = pg.evaluate("() => document.querySelector('#side .sel-corr a.corr').href")
    res['segment link names the segment'] = (parse_qs(urlsplit(href).query).get('item_id') == [seg] and f'sel={seg}' in parse_qs(urlsplit(href).query)['link'][0], href[:160])
    # a place's evidence panel
    open_at(pg, base + f'#date=1907-07-01&view=map&sel={pl}'); pg.wait_for_selector('#side .sel-corr a.corr', timeout=30000)
    res['place panel'] = _one(pg, '#side .sel-corr a.corr', site)
    # the About dialog
    open_at(pg, base + '#about'); pg.wait_for_selector('.about a.corr', timeout=30000)
    res['About dialog'] = _one(pg, '.about a.corr', site)
    lic = pg.evaluate("() => [...document.querySelectorAll('#about-lic a')].map(a => a.getAttribute('href'))")
    res['About links the licences'] = (any('THIRD-PARTY-NOTICES' in (h or '') for h in lic) and any('OFL-' in (h or '') for h in lic), str(lic))
    # a timeline item (an event in the full timeline)
    open_at(pg, base + '#date=1903-10-01&view=timeline&from=1903&to=1903'); pg.wait_for_selector('#tl .tl-item a.corr', timeout=30000)
    res['timeline item'] = _one(pg, '#tl .tl-item a.corr', site)
    # phone: 44 px target
    ph = b.new_page(viewport={'width': 390, 'height': 844}); ph.on('pageerror', lambda e: errors.append('corrections phone: ' + str(e)))
    ph.goto(base + f'#date=1907-07-01&view=map&sel={seg}'); ph.wait_for_selector('#side .sel-corr a.corr', state='attached', timeout=30000)
    h = ph.evaluate("() => { const a = document.querySelector('#side .sel-corr a.corr'); a.scrollIntoView(); return a.getBoundingClientRect().height; }")
    res['phone target 44 px'] = (h >= 44, f'{h:.0f} px'); ph.close()
    # keyboard: the link takes focus and shows a focus ring
    open_at(pg, base + f'#date=1907-07-01&view=map&sel={seg}'); pg.wait_for_selector('#side .sel-corr a.corr', timeout=30000)
    pg.focus('#side .sel-corr a.corr'); pg.keyboard.press('Shift+Tab'); pg.keyboard.press('Tab')
    fr = pg.evaluate("() => { const a = document.activeElement; return a && a.classList.contains('corr') ? getComputedStyle(a).outlineStyle + ' ' + getComputedStyle(a).outlineWidth : null; }")
    res['keyboard focus ring'] = (bool(fr) and fr.startswith('solid') and not fr.endswith(' 0px'), str(fr))
    pg.close()
    bad = {k: v[1] for k, v in res.items() if not v[0]}
    check('CORRECTIONS: "Report a correction" on an event item, segment and place panels, the timeline and the About dialog: '
          f'{REPO_NEW}?template=correction.yml, absolute deep link on SITE_URL, under {MAX} characters, new tab with noopener, '
          '24 px target (44 px on a phone), keyboard focus ring', not bad, str(bad) if bad else '; '.join(f'{k}: {v[1][:60]}' for k, v in list(res.items())[:3]))
    # the Leaflet page: an event's correction link and the About dialog's
    lf = b.new_page(viewport={'width': 1440, 'height': 900})
    lf.route(lambda u: not u.startswith(f'http://127.0.0.1:{port}'), lambda r: r.abort())
    lf.goto(f'http://127.0.0.1:{port}/atlas-leaflet.html?nofallback#y=1907&m=7'); lf.wait_for_timeout(800)
    ev = lf.evaluate("() => { const a = document.querySelector('#side .ev a.corr'); return a ? a.href : null; }")
    ab = lf.evaluate("() => { const a = document.querySelector('#about a.corr'); return a ? a.href : null; }")
    lf.close()
    e1, e2 = link_ok(ev, site), link_ok(ab, site)
    check('CORRECTIONS: the simpler map (Leaflet) has the same links on its events and in its About dialog', e1[0] and e2[0], f'event: {e1[1]}; about: {e2[1]}')

    # licences served with the site (dist/licenses)
    L = os.path.join(dist, 'licenses')
    need = {'OFL-League-Gothic.txt': 'SIL OPEN FONT LICENSE Version 1.1', 'OFL-News-Cycle.txt': 'SIL OPEN FONT LICENSE Version 1.1',
            'Leaflet-LICENSE.txt': 'Agafonkin', 'MapLibre-GL-LICENSE.txt': 'BSD', 'three.js-LICENSE.txt': 'MIT', 'React-LICENSE.txt': 'MIT'}
    miss = [f for f, s in need.items() if not os.path.exists(os.path.join(L, f)) or s.lower() not in open(os.path.join(L, f), encoding='utf-8').read().lower()]
    tp = os.path.join(L, 'THIRD-PARTY-NOTICES.txt')
    tpt = open(tp, encoding='utf-8').read() if os.path.exists(tp) else ''
    tmiss = [n for n in ('React', 'three.js', 'MapLibre GL JS', 'Leaflet', 'League Gothic', 'News Cycle') if n not in tpt]
    ofl = open(os.path.join(L, 'OFL-News-Cycle.txt'), encoding='utf-8').read() if os.path.exists(os.path.join(L, 'OFL-News-Cycle.txt')) else ''
    check('LICENCES: dist/licenses holds the fonts\' SIL OFL 1.1 texts (League Gothic, News Cycle with its Reserved Font Name), '
          'the Leaflet, MapLibre GL, three.js and React licences, and THIRD-PARTY-NOTICES.txt with all of them',
          not miss and not tmiss and 'Reserved Font Name' in ofl, f'missing {miss}; notices missing {tmiss}')

    # served-media rights audit: no served photo or clipping without a source, credit and rights
    media = atlas.get('media', {})
    def is_served(m):
        aid = m['id'].split(':', 1)[-1]
        return bool((m.get('path') and os.path.exists(os.path.join(dist, m['path'])))
                    or any(os.path.exists(os.path.join(dist, 'media', d, aid + x)) for d in ('photos', 'thumbs') for x in ('.jpg', '.webp', '.png')))
    served = [m for m in media.values() if is_served(m)]
    title = lambda m: m.get('source') and (atlas['sources'].get(m['source']) or {}).get('title')
    # a photo's "From:" line is its source's title (src/data/timeline.ts); a clipping is shown under its event, with a credit
    nosrc = [m['id'] for m in served if not (title(m) if m.get('area') != 'clippings' else (m.get('credit') or title(m)))]
    norights = [m['id'] for m in served if not (m.get('pd_basis') or m.get('rights'))]
    check('RIGHTS: every served photo and clipping has a source or credit (no "From: not recorded") and a rights basis',
          served and not nosrc and not norights, f'{len(served)} served; no source/credit {nosrc[:6]}; no rights {norights[:6]}')
