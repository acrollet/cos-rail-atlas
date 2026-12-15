#!/usr/bin/env python3
"""Compile repo data into atlas/dist/atlas.json. See docs/DATA-MODEL.md."""
import csv, json, re, hashlib, os, sys, calendar, collections, glob
R = os.path.join(os.path.dirname(__file__), '..'); os.chdir(R)
MON = {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}
errors, notes = [], []

def last(y, m): return calendar.monthrange(y, m)[1]
def parse_date(raw):
    """Return {from,to,precision,raw}. Bounds are inclusive ISO dates or None."""
    s = (raw or '').strip(); d = {'from': None, 'to': None, 'precision': 'unknown', 'raw': s}
    if not s: return d
    t = s.lower()
    by = t.startswith('by '); circa = bool(re.match(r'^(c\.|ca\.?|circa|about)\s*', t)) or '(c.' in t
    # (?!\d): a year range "1890-1898" is two years, not 1890 with month "18" (third visual review, B2)
    iso = re.findall(r'(\d{4})(?:-(\d{2})(?!\d))?(?:-(\d{2})(?!\d))?', t)
    iso = [(int(y), int(m) if m and 1 <= int(m) <= 12 else None, int(dd) if dd and m and 1 <= int(m) <= 12 and 1 <= int(dd) <= 31 else None) for y, m, dd in iso if 1860 <= int(y) <= 1980]
    if not iso: return d
    def lo(x): y, m, dd = x; return f"{y:04d}-{m or 1:02d}-{dd or 1:02d}"
    def hi(x):
        y, m, dd = x; m2 = m or 12; return f"{y:04d}-{m2:02d}-{min(dd or 31, last(y, m2)):02d}"
    a, b = iso[0], iso[-1]
    if len(iso) > 1 and ('/' in t or ' to ' in t or '–' in t or re.search(r'\d-\d{4}', t)):
        d.update({'from': lo(a), 'to': hi(b), 'precision': 'range'})
    else:
        d.update({'from': lo(a), 'to': hi(a), 'precision': 'day' if a[2] else 'month' if a[1] else 'year'})
    if by: d['from'] = None; d['precision'] = 'by'
    if circa: d['precision'] = 'circa'
    return d

CONF = {'h': 'high', 'high': 'high', 'm': 'medium', 'medium': 'medium', 'l': 'low', 'low': 'low', 'h/m': 'medium', 'm/h': 'medium', 'l/m': 'low'}
def conf(c): return CONF.get((c or '').strip().lower(), 'low')
def rows(p): return list(csv.DictReader(open(p, encoding='utf-8'))) if os.path.exists(p) else []

# sources
PD = ('us-federal-gov-work', 'published-before-1931', 'cc0', 'public-domain-mark', 'loc-no-known-restrictions')
sources = {}
for l in open('catalog/all-sources.jsonl'):
    r = json.loads(l); sid = 'src:' + r['id']
    sources[sid] = {'id': sid, 'title': r.get('title'), 'url': r.get('url'), 'holder': r.get('holder'), 'type': r.get('type'),
                    'rights': r.get('rights'), 'date': {'from': r.get('date_start'), 'to': r.get('date_end')}}
# media
media = {}
for l in open('assets/manifest.jsonl'):
    r = json.loads(l)
    if not r.get('local_path'): continue
    pub = bool(r.get('committed')) and (r.get('pd_basis') in PD)
    mid = 'media:' + r['asset_id']
    media[mid] = {'id': mid, 'source': 'src:' + r['catalog_id'] if r.get('catalog_id') else None, 'title': r.get('title'), 'area': r.get('area'),
                  'path': (r.get('derivative') or r.get('local_path')) if pub else None, 'publishable': pub, 'pd_basis': r.get('pd_basis'),
                  'credit': r.get('credit_line'), 'date': parse_date(str(r.get('date_created') or '')), 'camera': None,
                  'event': r.get('event_id'), 'page': r.get('page')}
cams = {r['asset_id']: r for r in rows('assets/camera-positions.csv')}
for mid, m in media.items():
    c = cams.get(mid[6:])
    if c: m['camera'] = {'lat': float(c['lat']), 'lon': float(c['lon']), 'bearing': float(c['bearing_deg']) if c['bearing_deg'] else None, 'confidence': c['position_confidence'], 'basis': c['basis']}
# segments
segments = {}
feats = json.load(open('gis/streetcar-segments.geojson'))['features'] + json.load(open('gis/steam-segments.geojson'))['features']
for f in feats:
    p = f['properties']; sid = 'seg:' + p['id']
    segments[sid] = {'id': sid, 'line_name': p['line'], 'mode': p.get('mode') or 'streetcar', 'operators': (p.get('operators') or '').split(';') if p.get('operators') else [], 'status': 'built', 'tracks': int(p['tracks']) if p.get('tracks') else None, 'tracks_from': parse_date(p.get('tracks_from')), 'scope': p.get('scope') or 'street',
                     'valid_from': parse_date(p.get('valid_from')), 'valid_to': parse_date(p.get('valid_to')), 'confidence': conf(p.get('confidence')),
                     'sources_text': p.get('sources'), 'geometry_source': p.get('geometry_source'), 'notes': p.get('notes'), 'basis': p.get('basis'), 'geometry': f['geometry']}
    # GOAL-5 C3: a geometry for part of the segment's life (a track traced on a Sanborn sheet of that date), kept as stored
    # in gis/*-segments.geojson; the app draws it, and moves Day trains and Ride along it, while the date is in its era
    if p.get('era_geometries'):
        segments[sid]['era_geometries'] = [{'from': e['from'], 'to': e['to'], 'geometry': e['geometry'], 'tracks': e.get('tracks'),
                                            'source': e.get('source') or '', 'trace': e.get('trace') or ''} for e in p['era_geometries']]
        for e in segments[sid]['era_geometries']:
            if not re.match(r'^\d{4}(-\d{2})?$', str(e['from'])) or not re.match(r'^\d{4}(-\d{2})?$', str(e['to'])) or str(e['from']) > str(e['to']) or not e['source']:
                errors.append(f"{sid}: era geometry needs from/to as YYYY or YYYY-MM (from <= to) and a source: {e['from']}..{e['to']}")
            if (e['geometry'] or {}).get('type') not in ('LineString', 'MultiLineString'): errors.append(f'{sid}: era geometry is not a line')
    # owner feedback 2026-12-13 (event items): what tells same-named segments apart, from the segment's own streets
    _st = lambda v: (v or '').split('|')[0].strip()
    segments[sid]['where'] = (f"{_st(p.get('street'))} from {_st(p.get('from_street'))} to {_st(p.get('to_street'))}" if p.get('street') and p.get('from_street') and p.get('to_street')
                              else _st(p.get('street')) or (f"{p.get('path_from')} to {p.get('path_to')}" if p.get('path_from') and p.get('path_to') else ''))
# operators, places
operators = {r['id']: {**r, 'valid_from': parse_date(r['valid_from']), 'valid_to': parse_date(r['valid_to'])} for r in rows('atlas/entities/operators.csv')}
# streetcar segments carry no operator column: the city system's operator follows from the date (csm, csrt, css, csi);
# ruxton-1 is the Manitou Electric's line
if 'seg:ruxton-1' in segments: segments['seg:ruxton-1']['operators'] = ['op:merc']
for sid, sg in segments.items():
    if sg['mode'] != 'streetcar' or sg['operators']: continue
    a = (sg['valid_from'].get('from') or sg['valid_from'].get('to') or '1887')[:10]; b = (sg['valid_to'].get('to') or '1932-04-30')[:10]
    for oid in ('op:csm', 'op:csrt', 'op:css', 'op:csi'):
        o = operators[oid]; oa = o['valid_from'].get('from') or '1800'; ob = o['valid_to'].get('to') or '2000'
        if a <= ob and oa <= b: sg['operators'].append(oid)
places = {}
for r in rows('atlas/entities/places.csv'):
    r['lat'] = float(r['lat']) if r['lat'] else None; r['lon'] = float(r['lon']) if r['lon'] else None
    r['valid_from'] = parse_date(r['valid_from']); r['valid_to'] = parse_date(r['valid_to']); places[r['id']] = r
    # visual review 2, A5: a date with no dated source is a best guess, flagged per end (from/to) with its basis
    est = [x for x in (r.get('date_estimated') or '').split(';') if x]
    if set(est) - {'from', 'to'}: errors.append(f"place {r['id']}: date_estimated must be from, to or from;to, not {r['date_estimated']!r}")
    if est and not (r.get('date_basis') or '').strip(): errors.append(f"place {r['id']}: estimated dates need a date_basis")
    for end in ('valid_from', 'valid_to'):
        if r[end]['precision'] == 'unknown': errors.append(f"place {r['id']}: no {end}; give a best guess with date_estimated and date_basis")
    r['date_estimated'] = est; r['date_basis'] = (r.get('date_basis') or '').strip()
# events
CHECKED = ('page', 'ocr', 'secondary', 'none', 'unreachable')  # all-track-events.csv `checked` column (docs/DATA-MODEL.md)
url2src = {s['url']: k for k, s in sources.items() if s.get('url')}
events = {}; unparsed = []
for r in rows('research/track-events/all-track-events.csv'):
    h = hashlib.sha1('|'.join([r.get('line',''), r.get('segment_streets',''), r.get('event',''), r.get('date',''), r.get('source_page_or_table','')]).encode()).hexdigest()[:8]
    eid = 'evt:' + h
    d = parse_date(r.get('date'))
    if d['precision'] == 'unknown': unparsed.append((eid, r.get('date')))
    n = (r.get('notes') or '') + ' ' + (r.get('source_page_or_table') or '')
    # check status: explicit columns (verification run 2026-12-13); the old notes rule is only a fallback for rows without a value
    checked = (r.get('checked') or '').strip()
    if not checked: checked = 'page' if re.search(r'\bchecked\b', n) else 'ocr' if 'quote in OCR: yes' in n else 'none'
    if checked not in CHECKED: errors.append(f"event {r.get('line')} {r.get('date')}: unknown checked value {checked!r} (use {', '.join(CHECKED)})")
    if eid in events: notes.append(f'duplicate event {eid}: {r.get("line")} {r.get("date")}'); continue
    events[eid] = {'id': eid, 'date': d, 'line_name': r.get('line'), 'where': r.get('segment_streets'), 'verb': r.get('event'), 'confidence': conf(r.get('confidence')),
                   'checked': checked, 'checkedHow': (r.get('checked_how') or '').strip() or None, 'checkedOn': (r.get('checked_on') or '').strip() or None, 'source_url': r.get('source_url') or None, 'source': url2src.get(r.get('source_url')), 'cite': r.get('source_page_or_table'),
                   'text': r.get('notes'), 'origin_file': r.get('file'), 'segments': [], 'places': [],
                   # owner feedback 2026-12-13: a plain-sentence headline, subject first, from the event's own fields only
                   'headline': (r.get('headline') or '').strip(),
                   # GOAL-4 A1: research bookkeeping kept off the reader's text (shown only under "Research notes")
                   'research_note': (r.get('research_note') or '').strip() or None}
    if not events[eid]['headline'] or len(events[eid]['headline']) > 80: errors.append(f"event {eid}: headline missing or over 80 characters")
for r in rows('atlas/links/event-segment.csv'):
    if r['event_id'] not in events or r['segment_id'] not in segments: errors.append(f'bad link {r}'); continue
    events[r['event_id']]['segments'].append({'id': r['segment_id'], 'role': r['role']})
for r in rows('atlas/links/event-place.csv'):
    if r['event_id'] not in events or r['place_id'] not in places: errors.append(f'bad link {r}'); continue
    events[r['event_id']]['places'].append({'id': r['place_id'], 'role': r['role']})
for r in rows('atlas/links/event-scope.csv'):  # system-wide / steam-other / unresolved
    if r['event_id'] not in events: errors.append(f'bad scope {r}'); continue
    events[r['event_id']]['scope'] = r['scope']; events[r['event_id']]['scope_note'] = r['why']
for r in rows('atlas/links/operator-place.csv'):
    if r['operator_id'] not in operators or r['place_id'] not in places: errors.append(f'bad operator-place {r}'); continue
    places[r['place_id']].setdefault('operators', []).append({'id': r['operator_id'], 'from': r['valid_from'], 'to': r['valid_to'], 'source': r['source'], 'note': r['note']})
# series
series = collections.OrderedDict()
for r in rows('research/data/all-series.csv'):
    key = 'ser:' + re.sub(r'[^a-z0-9]+', '_', r['series'].lower()).strip('_')[:60]
    s = series.setdefault(key, {'id': key, 'name': r['series'], 'unit': r['unit'], 'points': []})
    try: v = float(str(r['value']).replace(',', ''))
    except ValueError: v = r['value']
    s['points'].append({'place': r['place'], 'year': r['year'], 'value': v, 'unit': r['unit'], 'source_url': r['source_url'] or None, 'cite': r['source_page_or_table'], 'note': r['notes']})
# services (timetables)
services = []
TT = {r['file']: r for r in rows('atlas/entities/timetables.csv')}
for p in sorted(glob.glob('research/timetables/*.csv')):
    tt = TT.get(os.path.basename(p)[:-4])
    if not tt: errors.append(f"timetable {p} has no row in atlas/entities/timetables.csv")
    for i, r in enumerate(rows(p)):
        services.append({'id': f"svc:{os.path.basename(p)[:7]}-{i:02d}", 'operator_name': r['railroad'], 'train': r['train'], 'name': r['name'], 'direction': r['direction'],
                         'station': r['cos_station'], 'arr': r['cos_arr'] or None, 'dep': r['cos_dep'] or None, 'origin': r['origin'], 'origin_time': r['origin_time'],
                         'destination': r['destination'], 'dest_time': r['dest_time'], 'days': r['days'], 'effective': parse_date(r['table_date']), 'cite': ', '.join(x for x in (r['og_table'], 'p.' + r['og_page'] if r['og_page'] else '', r['photo']) if x), 'note': r['notes'], 'place': None,
                         'timetable': tt['title'] if tt else os.path.basename(p), 'timetable_url': (tt or {}).get('source_url') or None})
# the depot each service used (atlas/links/station-place.csv: timetable station name -> place, by date)
SP = rows('atlas/links/station-place.csv')
for sv in services:
    d = sv['effective']['from'] or sv['effective']['to'] or ''
    for r in SP:
        if r['station'] == sv['station'] and (not r['from'] or r['from'] <= d) and (not r['to'] or d <= r['to']):
            sv['place'] = r['place']
    if sv['place'] and sv['place'] not in places: errors.append(f"station-place: unknown place {sv['place']}")
claims = rows('atlas/claims.csv')
for c in claims:
    if not any(c['subject'] in d for d in (segments, places, operators, events)): errors.append(f"claim subject unknown: {c['subject']}")

# building footprints traced on georeferenced Sanborn sheets (GOAL-3 A5)
if os.path.exists('atlas/entities/place-footprints.geojson'):
    for ft in json.load(open('atlas/entities/place-footprints.geojson'))['features']:
        pid = ft['properties']['place']
        if pid not in places: errors.append(f"place-footprints: unknown place {pid}"); continue
        places[pid]['footprint'] = {'coordinates': ft['geometry']['coordinates'][0], 'source': ft['properties']['sheet'], 'label': ft['properties']['label'], 'note': ft['properties']['note']}
vehicles = {r['id']: r for r in rows('atlas/entities/vehicles.csv')}

# routes as operated (docs/GOAL-3.md C1): atlas/entities/routes.csv, linked to segments in atlas/links/service-segment.csv
svc_ids = {s['id'] for s in services}
routes = {}
for r in rows('atlas/entities/routes.csv'):
    rt = {k: (v or None) for k, v in r.items()}
    rt['services'] = [x for x in (r['services'] or '').split(';') if x]
    for x in rt['services']:
        if x not in svc_ids: errors.append(f"route {r['id']}: unknown service {x}")
    rt['segments'] = []
    routes[r['id']] = rt
for r in rows('atlas/links/service-segment.csv'):
    if r['route_id'] not in routes: errors.append(f"service-segment: unknown route {r['route_id']}"); continue
    if r['segment_id'] not in segments: errors.append(f"service-segment: unknown segment {r['segment_id']}"); continue
    routes[r['route_id']]['segments'].append({'id': r['segment_id'], 'source': r['source'], 'note': r['note'] or None})
# GOAL-4 A2: a plain-language summary (<= 300 characters, facts from the entity's own record) for every segment, place
# and route, shown first in its panel (atlas/entities/summaries.csv: id, summary, basis_short)
SUMMARY_MAX = 300
_sm = {r['id']: r for r in rows('atlas/entities/summaries.csv')}
for kind, coll in (('segment', segments), ('place', places), ('route', routes)):
    for k, x in coll.items():
        r = _sm.get(k)
        if not r or not (r.get('summary') or '').strip(): errors.append(f"{kind} {k}: no summary in atlas/entities/summaries.csv"); continue
        if len(r['summary'].strip()) > SUMMARY_MAX: errors.append(f"{kind} {k}: summary is {len(r['summary'].strip())} characters (limit {SUMMARY_MAX})")
        x['summary'] = r['summary'].strip(); x['basis_short'] = (r.get('basis_short') or '').strip() or None
for k in _sm:
    if k not in segments and k not in places and k not in routes: errors.append(f"summaries.csv: unknown id {k}")
# guided stories (GOAL-5 B2; docs/DATA-MODEL.md "Stories"): atlas/stories/<slug>.json, each step resting on cited records
STORY_VIEWS = ('map', 'ride', 'day', 'timeline', 'routes')
known_ids = set(sources) | set(media) | set(segments) | set(operators) | set(places) | set(events) | set(series) | set(routes) | set(vehicles) | {x['id'] for x in services}
def _iso(d): return isinstance(d, str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', d))
def _alive(ent, day):
    a = ent['valid_from']['from'] or ent['valid_from']['to']; b = ent['valid_to']['to'] or ent['valid_to']['from']
    return (not a or a <= day) and (not b or day <= b)
stories = {}
for p in sorted(glob.glob('atlas/stories/*.json')):
    name = os.path.basename(p)
    try: st = json.load(open(p, encoding='utf-8'))
    except ValueError as x: errors.append(f"story {name}: not valid JSON ({x})"); continue
    sid = st.get('id') or ''
    if sid != 'story:' + name[:-5]: errors.append(f"story {name}: id must be story:{name[:-5]}, not {sid!r}")
    for k in ('title', 'dek'):
        if not (st.get(k) or '').strip(): errors.append(f"{sid}: no {k}")
    if len(st.get('dek') or '') > 140: errors.append(f"{sid}: dek is {len(st['dek'])} characters (limit 140)")
    d0, d1 = st.get('date_from'), st.get('date_to')
    if not (_iso(d0) and _iso(d1) and d0 <= d1): errors.append(f"{sid}: date_from/date_to must be YYYY-MM-DD with date_from <= date_to"); continue
    steps = st.get('steps') or []
    if not 6 <= len(steps) <= 10: errors.append(f"{sid}: {len(steps)} steps (6 to 10 expected)")
    for i, x in enumerate(steps, 1):
        w = f"{sid} step {i}"
        if not _iso(x.get('date')) or not d0 <= x['date'] <= d1: errors.append(f"{w}: date {x.get('date')!r} outside {d0}..{d1}")
        if x.get('view') not in STORY_VIEWS: errors.append(f"{w}: view {x.get('view')!r} not one of {', '.join(STORY_VIEWS)}")
        if not (x.get('heading') or '').strip() or len(x['heading']) > 60: errors.append(f"{w}: heading missing or over 60 characters")
        n = len((x.get('text') or '').split())
        if not n or n > 90: errors.append(f"{w}: text has {n} words (1 to 90)")
        cites = x.get('cites') or []
        if not cites: errors.append(f"{w}: no cites")
        for c in cites:
            if c not in known_ids: errors.append(f"{w}: cites unknown id {c}")
        sel = x.get('sel')
        if sel is not None:
            if sel not in known_ids: errors.append(f"{w}: sel {sel} unknown")
            elif _iso(x.get('date')) and (sel in segments or sel in places) and not _alive((segments.get(sel) or places.get(sel)), x['date']): errors.append(f"{w}: sel {sel} does not exist on {x['date']}")
        if x.get('route') is not None and x['route'] not in routes: errors.append(f"{w}: route {x['route']} unknown")
        if x.get('view') == 'ride' and not x.get('route'): errors.append(f"{w}: a ride step needs a route")
        if x.get('t') is not None and not (isinstance(x['t'], str) and re.fullmatch(r'([01]\d|2[0-3])[0-5]\d', x['t'])): errors.append(f"{w}: t must be HHMM or null")
        at = x.get('at')
        if at is not None and not (isinstance(at, list) and len(at) == 3 and all(isinstance(v, (int, float)) for v in at)): errors.append(f"{w}: at must be [lon, lat, zoom] or null")
    stories[sid] = st
atlas = {'schema_version': 1, 'vehicles': vehicles, 'sources': sources, 'media': media, 'segments': segments, 'operators': operators, 'places': places,
         'events': events, 'series': series, 'services': services, 'routes': routes, 'claims': claims, 'stories': stories}
os.makedirs('atlas/dist', exist_ok=True)
json.dump(atlas, open('atlas/dist/atlas.json', 'w'), separators=(',', ':'))
ev = list(events.values())
rep = ["# Atlas build report (generated)", "",
       f"- sources: {len(sources)}", f"- media: {len(media)} ({sum(m['publishable'] for m in media.values())} publishable)",
       f"- segments: {len(segments)} ({sum(1 for x in segments.values() if x['mode'] == 'streetcar')} streetcar, {sum(1 for x in segments.values() if x['mode'] != 'streetcar')} steam/cog/incline)",
       f"- operators without a segment: {', '.join(o for o in operators if not any(o in x['operators'] for x in segments.values())) or 'none'}", f"- segments with a page-checked event or a basis note: {sum(1 for k, x in segments.items() if x.get('basis') or any(ev['checked'] == 'page' and any(sg['id'] == k for sg in ev['segments']) for ev in events.values()))} of {len(segments)}", f"- operators: {len(operators)}", f"- vehicle groups: {len(vehicles)} ({sum(int(v['count']) for v in vehicles.values() if v['count'].isdigit())} units)", f"- places: {len(places)} ({sum(1 for p in places.values() if p['lat'] is None)} without coordinates; {sum(1 for p in places.values() if p['date_estimated'])} with estimated dates)",
       f"- events: {len(ev)} (high {sum(e['confidence']=='high' for e in ev)}, medium {sum(e['confidence']=='medium' for e in ev)}, low {sum(e['confidence']=='low' for e in ev)}; "
       f"page-checked {sum(e['checked']=='page' for e in ev)}, quote in OCR {sum(e['checked']=='ocr' for e in ev)}, secondary only {sum(e['checked']=='secondary' for e in ev)}, unreachable {sum(e['checked']=='unreachable' for e in ev)}, not checked {sum(e['checked']=='none' for e in ev)})",
       f"- events linked to a segment or place: {sum(1 for e in ev if e['segments'] or e['places'])} of {len(ev)}",
       f"- events linked or scoped (system-wide / steam-other): {sum(1 for e in ev if e['segments'] or e['places'] or e.get('scope') in ('system-wide','steam-other'))} of {len(ev)}; unresolved: {sum(1 for e in ev if e.get('scope')=='unresolved' and not (e['segments'] or e['places']))}",
       f"- events with a catalogued source: {sum(1 for e in ev if e['source'])} of {len(ev)}",
       f"- series: {len(series)} ({sum(len(s['points']) for s in series.values())} points)", f"- services: {len(services)}", f"- routes as operated: {len(routes)} ({len({r['snapshot'] for r in routes.values()})} snapshots; {sum(len(r['segments']) for r in routes.values())} segment links)", f"- claims: {len(claims)}", f"- stories: {len(stories)} ({sum(len(x.get('steps') or []) for x in stories.values())} steps)",
       f"- bundle: {os.path.getsize('atlas/dist/atlas.json')//1024} KB", "",
       "## Events by decade"] + [f"- {k}s: {v}" for k, v in sorted(collections.Counter((e['date']['from'] or e['date']['to'] or '????')[:3] + '0' for e in ev).items())] + \
      ["", "## Unparsed dates"] + [f"- {a}: {b!r}" for a, b in unparsed] + ["", "## Errors"] + [f"- {e}" for e in errors] + ["", "## Notes"] + [f"- {n}" for n in notes]
open('atlas/dist/report.md', 'w').write('\n'.join(rep) + '\n')
print('\n'.join(rep[2:14])); print('unparsed dates:', len(unparsed), '| errors:', len(errors), '| notes:', len(notes))
sys.exit(1 if errors else 0)
