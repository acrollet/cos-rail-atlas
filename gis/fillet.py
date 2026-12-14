#!/usr/bin/env python3
"""Round the corners of the drawn track (owner request 2026-12-13: "can we add radius to the sharp turns?").

A DRAWING step only. The research geometry (gis/segments.csv, gis/*.geojson, atlas/dist/atlas.json) is not changed and
every length figure (check_model, the panel's distances) still comes from it. scripts/build_app_data.py calls
fillet_segments() on the copy written to app/public/data/atlas.json, and on the Leaflet fallback's copy.

Rules (radii and their basis in gis/draw-params.json):
- streetcar: every interior vertex that turns more than turn_min_deg is replaced by a circular arc tangent to both legs;
  so is the corner between exactly two streetcar segments in service at the same time that meet end to end. The
  tangent length is clamped to max_leg_fraction of the shorter leg, and the radius of a segment's corners is reduced
  where needed so its drawn length stays within max_length_change of the research length.
- junctions of three or more segment ends: where two of them run on straight (a through line), each turning branch is
  rounded onto the through line in the direction a route takes (or the smaller turn). The through line keeps its shape;
  its joint moves along it to the arc's end so the joined ends still share one coordinate. Only one branch per junction
  is rounded (branches leaving the same way, tracks of different dates on one street, count as one); a crossing is left
  square and listed.
- two streetcar ends that nearly meet (within snap_m, each alone at its point, in service together) are joined where
  their end legs cross before rounding (a line traced to the far carriageway of a divided avenue); listed with the join.
- a closed ring (first coordinate = last, not shared with any other segment end) is rounded all round and stays closed.
- steam, cog and incline lines: only artefact corners sharper than other_turn_min_deg, with the larger radius.
Every joined end keeps a shared coordinate. Returns the new geometries and a report (counts and the corner list)."""
import json, math
from pyproj import Transformer

_fwd = Transformer.from_crs('EPSG:4326', 'EPSG:32613', always_xy=True).transform
_inv = Transformer.from_crs('EPSG:32613', 'EPSG:4326', always_xy=True).transform


def _life(s):
    a = (s.get('valid_from') or {}); b = (s.get('valid_to') or {})
    return (a.get('from') or a.get('to') or '1871-01-01', b.get('to') or b.get('from') or '9999-12-31')


def _overlap(a, b):
    return a[0] <= b[1] and b[0] <= a[1]


def _unit(v):
    L = math.hypot(*v)
    return (v[0] / L, v[1] / L) if L else (0.0, 0.0)


def _turn(u1, u2):
    """Turn in degrees from heading u1 to heading u2 (0 = straight on), and its sign (+ left)."""
    c = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1]))
    s = u1[0] * u2[1] - u1[1] * u2[0]
    return math.degrees(math.acos(c)), (1 if s >= 0 else -1)


def arc(V, u1, u2, t, step_deg, even=False):
    """Points of the arc that replaces corner V (metres) between incoming heading u1 and outgoing heading u2, with
    tangent length t: from V - u1*t to V + u2*t inclusive. even=True gives an odd point count (a middle point)."""
    th, sg = _turn(u1, u2)
    a = math.radians(th)
    if a < 1e-6 or t <= 0:
        return [V]
    R = t / math.tan(a / 2)
    T1 = (V[0] - u1[0] * t, V[1] - u1[1] * t)
    n1 = (-u1[1] * sg, u1[0] * sg)                    # normal towards the centre
    C = (T1[0] + n1[0] * R, T1[1] + n1[1] * R)
    n = max(1, math.ceil(th / step_deg))
    if even and n % 2: n += 1
    r0 = (T1[0] - C[0], T1[1] - C[1])
    out = []
    for k in range(n + 1):
        f = sg * a * k / n
        out.append((C[0] + r0[0] * math.cos(f) - r0[1] * math.sin(f), C[1] + r0[0] * math.sin(f) + r0[1] * math.cos(f)))
    out[-1] = (V[0] + u2[0] * t, V[1] + u2[1] * t)
    return out


def _dp(m, tol):
    """Indices of the vertices Douglas-Peucker keeps at tol metres (the ends always)."""
    keep = {0, len(m) - 1}
    st = [(0, len(m) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        A, B = m[a], m[b]; L = math.dist(A, B)
        best, bi = -1.0, None
        for i in range(a + 1, b):
            p = m[i]
            d = abs((B[0] - A[0]) * (A[1] - p[1]) - (A[0] - p[0]) * (B[1] - A[1])) / L if L else math.dist(A, p)
            if d > best: best, bi = d, i
        if best > tol: keep.add(bi); st += [(a, bi), (bi, b)]
    return sorted(keep)


def _merge_runs(m, c, tmin, leg):
    """Replace each run of consecutive interior vertices that turn the same way, joined by legs shorter than leg metres
    and turning more than tmin in all, by one vertex where the legs before and after the run meet."""
    n = len(m)
    if n < 4: return m, c
    th = [0.0] * n
    for i in range(1, n - 1):
        u1 = _unit((m[i][0] - m[i - 1][0], m[i][1] - m[i - 1][1])); u2 = _unit((m[i + 1][0] - m[i][0], m[i + 1][1] - m[i][1]))
        a, sg = _turn(u1, u2); th[i] = a * sg
    om, oc, i = [m[0]], [c[0]], 1
    while i < n - 1:
        j = i
        while (j + 1 < n - 1 and abs(th[i]) > 2 and abs(th[j + 1]) > 2 and (th[j + 1] > 0) == (th[i] > 0)
               and math.dist(m[j], m[j + 1]) < leg):
            j += 1
        if j > i and abs(sum(th[i:j + 1])) > tmin:
            a0, a1, b0, b1 = m[i - 1], m[i], m[j], m[j + 1]
            d1 = (a1[0] - a0[0], a1[1] - a0[1]); d2 = (b1[0] - b0[0], b1[1] - b0[1])
            den = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(den) > 1e-9:
                tt = ((b0[0] - a0[0]) * d2[1] - (b0[1] - a0[1]) * d2[0]) / den
                X = (a0[0] + d1[0] * tt, a0[1] + d1[1] * tt)
                if tt > 0 and math.dist(X, a1) < 25 and math.dist(X, b0) < 25:
                    ll = _inv(*X)
                    om.append(X); oc.append((round(ll[0], 6), round(ll[1], 6))); i = j + 1; continue
        om.append(m[i]); oc.append(c[i]); i += 1
    om.append(m[-1]); oc.append(c[-1])
    return om, oc


def _len(ps):
    return sum(math.dist(ps[i - 1], ps[i]) for i in range(1, len(ps)))


def fillet_segments(segments, routes, params):
    """segments: {id: segment dict with 'mode', 'geometry' (LineString), valid_from/to}; routes: {id: {'segments': [...]}}.
    Returns ({id: LineString geometry}, report)."""
    P = params
    R_sc, R_ot = P['streetcar_curve_radius_m'], P['other_curve_radius_m']
    TMIN, OMIN = P['turn_min_deg'], P['other_turn_min_deg']
    STEP, FR, DL = P['arc_step_deg'], P['max_leg_fraction'], P['max_length_change']
    THRU = P['through_max_deg']

    ids = [k for k, s in segments.items() if s.get('geometry') and s['geometry']['type'] == 'LineString'
           and len(s['geometry']['coordinates']) >= 2]
    LL = {k: [tuple(c[:2]) for c in segments[k]['geometry']['coordinates']] for k in ids}
    M = {k: [_fwd(*c) for c in LL[k]] for k in ids}
    life = {k: _life(segments[k]) for k in ids}
    sc = {k for k in ids if segments[k].get('mode') == 'streetcar'}
    research_len = {k: _len(M[k]) for k in ids}     # before any merging
    merged = 0
    for k in ids:         # a corner traced as several close vertices is one corner: merge it before rounding
        if not (LL[k][0] == LL[k][-1]):       # drop vertices that sit on a straight line (within simplify_m)
            ix = _dp(M[k], P.get('simplify_m', 0.5)); M[k] = [M[k][i] for i in ix]; LL[k] = [LL[k][i] for i in ix]
        m, c = _merge_runs(M[k], LL[k], TMIN if k in sc else OMIN, P.get('merge_leg_m', 8))
        merged += len(M[k]) - len(m)
        M[k], LL[k] = m, c
    route_sets = [set(x['id'] if isinstance(x, dict) else x for x in (r.get('segments') or r.get('segs') or [])) for r in routes.values()]

    # two streetcar ends that nearly meet (within snap_m), each alone at its coordinate, in service together: a traced
    # line that stops short of, or runs past, the other street's centreline (a divided avenue, say). For drawing they
    # are joined where their end legs cross, so the corner can be rounded.
    snapped = {}
    alone = {}
    for k in sc:
        for e in (0, -1): alone.setdefault(LL[k][e], []).append((k, e))
    loose = [(v[0][0], v[0][1], xy) for xy, v in alone.items() if len(v) == 1]
    others = {xy for k in ids if k not in sc for xy in (LL[k][0], LL[k][-1])}
    used = set()
    for i in range(len(loose)):
        for j in range(i + 1, len(loose)):
            (ka, ea, pa), (kb, eb, pb) = loose[i], loose[j]
            if ka == kb or (ka, ea) in used or (kb, eb) in used or pa in others or pb in others: continue
            if not _overlap(life[ka], life[kb]): continue
            A_, B_ = M[ka][ea], M[kb][eb]
            if math.dist(A_, B_) > P.get('snap_m', 25): continue
            a0 = M[ka][1 if ea == 0 else -2]; b0 = M[kb][1 if eb == 0 else -2]
            d1 = (A_[0] - a0[0], A_[1] - a0[1]); d2 = (B_[0] - b0[0], B_[1] - b0[1])
            den = d1[0] * d2[1] - d1[1] * d2[0]
            X = None
            if abs(den) > 1e-9 * math.hypot(*d1) * math.hypot(*d2) * 1e3:
                ta = ((b0[0] - a0[0]) * d2[1] - (b0[1] - a0[1]) * d2[0]) / den
                tb = ((b0[0] - a0[0]) * d1[1] - (b0[1] - a0[1]) * d1[0]) / den
                Xc = (a0[0] + d1[0] * ta, a0[1] + d1[1] * ta)
                if ta > 0.05 and tb > 0.05 and math.dist(Xc, A_) <= P.get('snap_m', 25) and math.dist(Xc, B_) <= P.get('snap_m', 25):
                    X = Xc
            if X is None: X = ((A_[0] + B_[0]) / 2, (A_[1] + B_[1]) / 2)
            ll = _inv(*X); ll = (round(ll[0], 6), round(ll[1], 6))
            for k, e, p in ((ka, ea, A_), (kb, eb, B_)):
                M[k][e] = X; LL[k][e] = ll
                snapped[k] = snapped.get(k, 0) + math.dist(p, X)
            used |= {(ka, ea), (kb, eb)}

    # segment ends, grouped by shared coordinate (exactly equal, as written in the research geometry)
    nodes = {}
    for k in ids:
        c = LL[k]
        closed = c[0] == c[-1] and len(c) > 3
        nodes.setdefault(c[0], []).append((k, 0))
        nodes.setdefault(c[-1], []).append((k, 1))
    def away(k, e):
        """Unit heading leaving the node along segment k from its end e, and the first leg's length."""
        m = M[k]
        a, b = (m[0], m[1]) if e == 0 else (m[-1], m[-2])
        return _unit((b[0] - a[0], b[1] - a[1])), math.dist(a, b)

    rings = {k for k in sc if LL[k][0] == LL[k][-1] and len(LL[k]) > 3 and len(nodes[LL[k][0]]) == 2}
    report = {'merged_vertices': 0, 'interior': 0, 'pair': 0, 'branch': 0, 'ring_closure': 0, 'other': 0, 'clamped': [], 'skipped': [],
              'radius_reduced': []}
    scale = {k: 1.0 for k in ids}          # radius multiplier per segment (lowered where the length budget is exceeded)

    def build():
        # per segment: start points, interior replacements, end points (metres); lon/lat kept for untouched vertices
        out = {}
        start = {k: None for k in ids}; end = {k: None for k in ids}
        corners = []
        rep = {'interior': 0, 'pair': 0, 'branch': 0, 'other': 0, 'rings': len(rings), 'clamped': [], 'skipped': []}
        # ---- junctions (streetcar only) ----
        for xy, E in nodes.items():
            E0 = E
            E = [x for x in E if x[0] in sc and x[0] not in rings]
            if len(E) < 2: continue
            if len(E) != len(E0):
                rep['skipped'].append(('crossing or mixed junction', [k for k, _ in E], xy)); continue
            if len(E) == 2:
                (k1, e1), (k2, e2) = E
                if k1 == k2 or not _overlap(life[k1], life[k2]): continue
                a1, L1 = away(k1, e1); a2, L2 = away(k2, e2)
                u1 = (-a1[0], -a1[1]); th, _ = _turn(u1, a2)
                if th <= TMIN or th > P.get('max_turn_deg', 150): continue      # a line that doubles back is left alone
                R = R_sc * min(scale[k1], scale[k2])
                t = R * math.tan(math.radians(th) / 2)
                tmax = FR * min(L1, L2)
                if t > tmax: rep['clamped'].append((k1, k2, round(th), round(tmax / math.tan(math.radians(th) / 2), 1))); t = tmax
                V = M[k1][0] if e1 == 0 else M[k1][-1]
                pts = arc(V, u1, a2, t, STEP, even=True)
                mid = len(pts) // 2
                first, second = pts[:mid + 1], pts[mid:]          # k1 → node → k2 order
                mid_ll = _inv(*pts[mid])
                # k1: the half arc from its tangent point to the middle, in k1's own order
                h1 = first if e1 == 1 else first[::-1]
                h2 = second if e2 == 0 else second[::-1]
                (end if e1 == 1 else start)[k1] = ('pts', h1, mid_ll)
                (end if e2 == 1 else start)[k2] = ('pts', h2, mid_ll)
                rep['pair'] += 1; corners.append(('pair', k1, k2, th, _inv(*V), t / math.tan(math.radians(th) / 2)))
                continue
            # three or more: a through pair, and branches rounded onto it
            best = None
            for i in range(len(E)):
                for j in range(i + 1, len(E)):
                    ki, ei = E[i]; kj, ej = E[j]
                    if ki == kj or not _overlap(life[ki], life[kj]): continue
                    ai, _ = away(ki, ei); aj, _ = away(kj, ej)
                    th, _ = _turn((-ai[0], -ai[1]), aj)
                    if th < THRU and (best is None or th < best[0]): best = (th, i, j)
            if not best:
                rep['skipped'].append(('no through line', [k for k, _ in E], _inv(*M[E[0][0]][0 if E[0][1] == 0 else -1])))
                continue
            _, i, j = best
            # every other end runs on along one side of the through line (an older or newer track on the same street),
            # or is a branch; one branch can be rounded, more (a crossing) are left square
            a0, _ = away(*E[i]); a1, _ = away(*E[j])
            sides, branches = [[E[i]], [E[j]]], []
            for n_, x in enumerate(E):
                if n_ in (i, j): continue
                ax, _ = away(*x)
                if _turn(a0, ax)[0] < P.get('align_deg', 6): sides[0].append(x)
                elif _turn(a1, ax)[0] < P.get('align_deg', 6): sides[1].append(x)
                else: branches.append(x)
            # branches that leave the same way (two tracks on one street, of different dates) are one branch
            if not branches: continue
            ab0, _ = away(*branches[0])
            if any(_turn(ab0, away(*x)[0])[0] >= P.get('align_deg', 6) for x in branches[1:]):
                rep['skipped'].append(('crossing', [k for k, _ in E], xy)); continue
            kb, eb = branches[0]
            ab, _ = away(kb, eb); ub = (-ab[0], -ab[1])
            Lb = min(away(k, e)[1] for k, e in branches)
            opts = []
            for n in (0, 1):
                kt, et = sides[n][0]
                at, Lt = away(kt, et)
                th, _ = _turn(ub, at)
                shared = any(kb in rs and any(k in rs for k, _ in sides[n]) for rs in route_sets)
                opts.append((not shared, th, n, at))
            opts.sort(key=lambda o: (o[0], o[1]))
            _, th, n, at = opts[0]
            if th <= TMIN: continue
            near_, far_ = sides[n], sides[1 - n]
            allk = [k for k, _ in branches + near_ + far_]
            R = R_sc * min(scale[k] for k in allk)
            t = R * math.tan(math.radians(th) / 2)
            tmax = min([FR * Lb] + [FR * away(k, e)[1] for k, e in near_] + [DL * 0.75 * research_len[k] for k, _ in branches + near_ + far_])
            if t > tmax: rep['clamped'].append((kb, near_[0][0], round(th), round(tmax / math.tan(math.radians(th) / 2), 1))); t = tmax
            V = M[kb][0] if eb == 0 else M[kb][-1]
            pts = arc(V, ub, at, t, STEP)
            P_ll = _inv(*pts[-1])
            for kx, ex in branches: (end if ex == 1 else start)[kx] = ('pts', pts if ex == 1 else pts[::-1], P_ll)
            # the through line keeps its shape: its ends towards the branch now start at P, the others run on to P
            for kt, et in near_: (end if et == 1 else start)[kt] = ('move', [pts[-1]], P_ll)
            for ko, eo in far_: (end if eo == 1 else start)[ko] = ('ext', [V, pts[-1]] if eo == 1 else [pts[-1], V], P_ll)
            rep['branch'] += 1; corners.append(('branch', kb, near_[0][0], th, _inv(*V), t / math.tan(math.radians(th) / 2)))
        # ---- interior vertices ----
        for k in ids:
            m = M[k]; c = LL[k]; is_sc = k in sc
            tmin = TMIN if is_sc else OMIN
            R0 = (R_sc if is_sc else R_ot) * scale[k]
            ring = k in rings
            # a closed ring: start it in the middle of its longest leg, so the closure is not a corner
            if ring:
                n0 = len(m) - 1
                i0 = max(range(n0), key=lambda i: math.dist(m[i], m[i + 1]))
                midp = ((m[i0][0] + m[i0 + 1][0]) / 2, (m[i0][1] + m[i0 + 1][1]) / 2)
                cyc = [midp] + m[i0 + 1:n0] + m[:i0 + 1] + [midp]
                cyc_ll = [None] + c[i0 + 1:n0] + c[:i0 + 1] + [None]
                m, c = cyc, cyc_ll
            pts_ll = []
            n = len(m)
            for i in range(n):
                if i == 0 or i == n - 1:
                    pts_ll.append(('v', m[i], c[i])); continue
                u1 = _unit((m[i][0] - m[i - 1][0], m[i][1] - m[i - 1][1])); u2 = _unit((m[i + 1][0] - m[i][0], m[i + 1][1] - m[i][1]))
                th, _ = _turn(u1, u2)
                if th <= tmin:
                    pts_ll.append(('v', m[i], c[i])); continue
                L1, L2 = math.dist(m[i - 1], m[i]), math.dist(m[i], m[i + 1])
                # a leg ending at a segment end shared with a junction rounding gives up to FR of itself there too
                t = R0 * math.tan(math.radians(th) / 2)
                tmax = FR * min(L1, L2)
                if t > tmax:
                    rep['clamped'].append((k, None, round(th), round(tmax / math.tan(math.radians(th) / 2), 1))); t = tmax
                for q in arc(m[i], u1, u2, t, STEP):
                    pts_ll.append(('n', q, None))
                rep['interior' if is_sc else 'other'] += 1
                corners.append(('interior' if is_sc else 'other', k, None, th, c[i] or _inv(*m[i]), t / math.tan(math.radians(th) / 2)))
            # assemble, with the junction replacements at the ends (rings have none)
            seq = []
            s0, s1 = start[k], end[k]
            if s0 is None: seq.append(pts_ll[0])
            elif s0[0] == 'pts': seq += [('n', s0[1][0], s0[2])] + [('n', q, None) for q in s0[1][1:]]
            elif s0[0] == 'move': seq.append(('n', s0[1][0], s0[2]))
            elif s0[0] == 'ext': seq += [('n', s0[1][0], s0[2]), pts_ll[0]]
            seq += pts_ll[1:-1]
            if s1 is None: seq.append(pts_ll[-1])
            elif s1[0] == 'pts':
                hp = s1[1]
                seq += [('n', q, None) for q in hp[:-1]] + [('n', hp[-1], s1[2])]
            elif s1[0] == 'move': seq.append(('n', s1[1][0], s1[2]))
            elif s1[0] == 'ext': seq += [pts_ll[-1], ('n', s1[1][1], s1[2])]
            coords = []
            for kind, q, ll in seq:
                if ll is None: ll = _inv(*q); kind = 'n'
                ll = (round(ll[0], 6), round(ll[1], 6)) if kind == 'n' else ll
                if coords and coords[-1] == list(ll): continue
                coords.append(list(ll))
            if ring:
                coords[-1] = list(coords[0])
            out[k] = coords
        return out, rep, corners

    # the length budget: lower the radius of a segment's corners until its drawn length is within DL of the research
    for _ in range(30):
        out, rep, corners = build()
        bad = [k for k in ids if abs(_len([_fwd(*c) for c in out[k]]) - research_len[k]) > DL * 0.95 * research_len[k] + snapped.get(k, 0)]
        if not bad: break
        for k in bad: scale[k] *= 0.85
    rep['merged_vertices'] = merged
    rep['snapped'] = {k: round(v, 1) for k, v in sorted(snapped.items())}
    rep['radius_reduced'] = sorted(k for k in ids if scale[k] < 1)
    rep['corners'] = [{'kind': a, 'seg': b, 'other': c, 'turn_deg': round(d, 1), 'at': [round(e[0], 6), round(e[1], 6)], 'radius_m': round(r, 1)}
                      for a, b, c, d, e, r in corners]
    geoms = {k: {'type': 'LineString', 'coordinates': out[k]} for k in ids}
    return geoms, rep


def check(segments, drawn, params, report):
    """The drawing checks (also run by app/tests/parity.py on the built data): returns a list of failures.
    (a) no streetcar line turns more than turn_min_deg within 5 m, except at listed corners (clamped, skipped junctions);
    (b) segment ends that shared a coordinate before still share one; (c) drawn length within max_length_change."""
    bad = []
    ex = []
    for c in report.get('clamped', []): ex.append(c)
    # listed exceptions: junctions left square, and corners drawn tighter than the nominal radius (short legs, length budget)
    skip_pts = [tuple(s[2]) for s in report.get('skipped', [])]
    skip_pts += [tuple(c['at']) for c in report.get('corners', []) if c['radius_m'] < params['streetcar_curve_radius_m'] * 0.95]
    TM, DL = params['turn_min_deg'], params['max_length_change']
    ends0 = {}
    for k, s in segments.items():
        if k not in drawn: continue
        c = s['geometry']['coordinates']
        ends0.setdefault(tuple(c[0]), []).append((k, 0)); ends0.setdefault(tuple(c[-1]), []).append((k, 1))
    for xy, E in ends0.items():
        if len(E) < 2: continue
        got = {tuple(drawn[k]['coordinates'][0 if e == 0 else -1]) for k, e in E}
        if len(got) != 1: bad.append(f'(b) ends at {xy} no longer share a coordinate: {E}')
    for k, g in drawn.items():
        m0 = [_fwd(*c) for c in segments[k]['geometry']['coordinates']]; m1 = [_fwd(*c) for c in g['coordinates']]
        L0, L1 = _len(m0), _len(m1)
        if L0 and abs(L1 - L0) > DL * L0 + report.get('snapped', {}).get(k, 0): bad.append(f'(c) {k}: drawn {L1:.0f} m vs research {L0:.0f} m')
        if segments[k].get('mode') != 'streetcar': continue
        # (a) the turn accumulated over any stretch shorter than 5 m
        tv = [0.0] + [_turn(_unit((m1[j][0] - m1[j - 1][0], m1[j][1] - m1[j - 1][1])), _unit((m1[j + 1][0] - m1[j][0], m1[j + 1][1] - m1[j][1])))[0] for j in range(1, len(m1) - 1)] + [0.0]
        # path length between the middles of the legs either side of vertices i..j
        for i in range(1, len(m1) - 1):
            acc, run = 0.0, 0.0
            for j in range(i, len(m1) - 1):
                run = (math.dist(m1[i - 1], m1[i]) / 2 + sum(math.dist(m1[q], m1[q + 1]) for q in range(i, j))
                       + math.dist(m1[j], m1[j + 1]) / 2)
                if run >= 5 and j > i: break
                acc += tv[j]
                if acc > TM + 0.5:
                    ll = g['coordinates'][i]
                    if not any(math.dist(_fwd(*ll), _fwd(*p)) < 30 for p in skip_pts):
                        bad.append(f'(a) {k}: turns {acc:.0f} deg within {run:.1f} m at {ll}')
                    break
            if bad and bad[-1].startswith(f'(a) {k}:'): break
    return bad
