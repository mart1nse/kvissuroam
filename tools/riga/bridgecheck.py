"""The bridges and the waters looked over in the map's own files, without the game: what a car would meet at each of the bridges' ends.

    python3 -I tools/riga/bridgecheck.py [n]        (a minute; after street.py and ground.py; n: how many of the worst to list, 25)

Every deck of vectors.json is driven down its middle and two metres to each side of it, from 25 m before one end to 25 m past the other, as the game answers for
a wheel (src/world/data.js groundAt: the highest deck less than 1.1 m over the car, else the ground of ground.npy, which bake.py cuts into the squares).
Said: steps of over 5 cm that the street's own slope does not explain, holes, edges high over the ground without a railing, a deck that nothing leads to.
Then the big waters: that they are in the list, at their level, and that the ground under them lies lower. `node tools/hel/marks-test.mjs` (CITY=riga,
tools/riga/drives/bridges.json, which this writes: ten of the biggest and ten small ones) drives over some of them in the game itself.
"""
import json
import os
import pickle
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402
import osm  # noqa: E402

UNDER = 1.1
G = U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r'))
NET = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
import vectors  # noqa: E402
V = vectors.V
if 'plain' in sys.argv:                               # (plain: the net's own, before ends.py)
    D, FOOT = V.decks(NET), [d['foot'] for d in NET['decks']]
else:                                                 # (what the game drives on; laying them anew here gave other bridges than those, and another foot.json)
    D, FOOT = json.load(open(C.OUT + '/vectors.json'))['decks'], json.load(open(C.work('foot.json')))
    assert len(D) == len(FOOT), 'ends.py write first'
    D, FOOT = [{**d, 'cut': f[1:]} for d, f in zip(D, FOOT)], [f[0] for f in FOOT]
for d in D:
    d['P'] = np.array([p[:2] for p in d['pts']], float)
    d['Y'] = np.array([p[2:] for p in d['pts']], float)
    d['W'] = np.array(d.get('ws') or [d['hw']] * len(d['P']), float)
    d['box'] = (*(d['P'].min(0) - d['W'].max() - 2), *(d['P'].max(0) + d['W'].max() + 2))
TREE = shapely.STRtree([shapely.box(*d['box']) for d in D])


def over(d, x, z, under=1e9):
    """How high deck d is over a point, or None (data.js onDeck, Riga's way)."""
    P, W, Y = d['P'], d['W'], d['Y']
    a, e = P[:-1], P[1:] - P[:-1]
    l2 = np.maximum((e * e).sum(1), 1e-9)
    t = ((x - a[:, 0]) * e[:, 0] + (z - a[:, 1]) * e[:, 1]) / l2
    l = np.sqrt(l2)
    lat = (x - a[:, 0]) * -e[:, 1] / l + (z - a[:, 1]) * e[:, 0] / l
    tc = np.clip(t, 0, 1)
    hw = W[:-1] + (W[1:] - W[:-1]) * tc
    n = len(e)
    i = np.arange(n)
    wedge = np.where(l2 < 156, 2.5 / l, 0.2)
    lo, hi = np.where(i > 0, -wedge, -0.15), np.where(i < n - 1, 1 + wedge, 1.15)
    on = np.r_[(x - P[1:-1, 0]) * e[1:, 0] + (z - P[1:-1, 1]) * e[1:, 1] >= 0, False] & (t > 1)       # (the next piece's own)
    on |= np.r_[False, (x - P[1:-1, 0]) * e[:-1, 0] + (z - P[1:-1, 1]) * e[:-1, 1] <= 0] & (t < 0)       # (not past the piece before it: before the bridge)
    m = Y.shape[1] - 1
    for k in np.flatnonzero((np.abs(lat) <= hw) & (t >= lo) & (t <= hi) & ~on):
        h = _high(Y, k, m, hw, lat, tc)
        if h < under:
            return h
    return None


def _high(Y, k, m, hw, lat, tc):
    f = min(m - 1e-6, (hw[k] - lat[k]) / (2 * hw[k]) * m)
    j, u = int(f), f - int(f)
    ya, yb = Y[k, j] + (Y[k, j + 1] - Y[k, j]) * u, Y[k + 1, j] + (Y[k + 1, j + 1] - Y[k + 1, j]) * u
    return ya + (yb - ya) * tc[k]


def stand(x, z, y):
    """What a car at height y stands on there, and the deck's number (-1 the ground)."""
    best, who = float(G.at(np.array([[x, z]]))[0]), -1
    for k in TREE.query(shapely.Point(x, z)):
        h = over(D[k], x, z, y + UNDER)
        if h is not None and h > best:
            best, who = h, int(k)
    return best, who


def drive(k, side):
    d = D[k]
    g = shapely.LineString(d['P'])
    if g.length < 1.5:
        return []
    a, b = d.get('cut') or (False, False)                 # (where a strip beside another deck ends, only the deck beside it goes on)
    s = np.arange(0.5 if a else -25, g.length + (-0.5 if b else 25), 0.25)
    if len(s) < 4:
        return []
    e0, e1 = d['P'][0] - d['P'][1], d['P'][-1] - d['P'][-2]
    e0, e1 = e0 / np.hypot(*e0), e1 / np.hypot(*e1)
    mid = shapely.get_coordinates(shapely.line_interpolate_point(g, np.clip(s, 0, g.length)))
    p = mid + np.outer(np.maximum(-s, 0), e0) + np.outer(np.maximum(s - g.length, 0), e1)
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    p = p + np.c_[-t[:, 1], t[:, 0]] * side
    # (from the bridge's middle out to both sides: that a car is up on it is given)
    c = len(s) // 2
    y = np.zeros(len(s))
    who = np.zeros(len(s), int)
    y0 = over(d, *p[c])
    if y0 is None:
        return []
    y[c], who[c] = y0, k
    for way in (1, -1):
        i = c + way
        while 0 <= i < len(s):
            y[i], who[i] = stand(*p[i], y[i - way])
            i += way
    dy = np.diff(y)
    out = []
    for i in np.flatnonzero(np.abs(dy) > 0.03):
        around = np.r_[dy[max(0, i - 6):max(0, i - 1)], dy[i + 2:i + 7]]
        step = dy[i] - (np.median(around) if len(around) else 0)
        if abs(step) > 0.05:
            out.append((float(step), float(s[i]), float(g.length), *np.round(p[i], 1).tolist(), int(who[i]), int(who[i + 1])))
    return out


def rails():
    """Edges of a deck over 1.2 m up with no railing and no other deck beside them, in metres."""
    bad = []
    for k, d in enumerate(D):
        rs, n = d.get('rs'), len(d['P'])
        if d.get('tube'):
            continue
        if not rs:
            bad.append((k, 'no list of railings', 0))
            continue
        t = np.gradient(d['P'], axis=0) if n > 1 else np.zeros((n, 2))
        t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        for bit, w, col in ((1, 1, 0), (2, -1, -1)):
            p = d['P'] + np.c_[-t[:, 1], t[:, 0]] * (d['W'] + 0.8)[:, None] * w
            m = 0.0
            for i in range(n - 1):
                if rs[i] & rs[i + 1] & bit:
                    continue
                q = (p[i] + p[i + 1]) / 2
                y = (d['Y'][i, col] + d['Y'][i + 1, col]) / 2
                if y - stand(*q, y)[0] > 1.2:
                    m += float(np.hypot(*(d['P'][i + 1] - d['P'][i])))
            if m > 4:
                bad.append((k, 'left' if bit == 1 else 'right', round(m)))
    return bad


def waters():
    polys = [(w['level'], shapely.make_valid(shapely.Polygon(p['outer'], p.get('holes') or p.get('inner') or []))) for w in V.waters(NET) for p in w['polys']]
    T = shapely.STRtree([g for _, g in polys])
    O = osm.read()
    land = shapely.union_all([shapely.box(C.G0 + i * C.S, C.G0 + j * C.S, C.G0 + (i + 1) * C.S, C.G0 + (j + 1) * C.S) for i, j in C.squares()])
    seen = {}
    for g, t in [(shapely.make_valid(shapely.Polygon(p)), t) for p, t, _ in O['w'] if len(p) > 3] + [(shapely.make_valid(shapely.MultiPolygon([shapely.Polygon(r) for r in q[0] if len(r) > 3]) if not isinstance(q[0], shapely.Geometry) else q[0]), q[2]) for q in O['r'] if q[0]]:
        if (t.get('natural') == 'water' or 'water' in t) and g.area > 3000:
            g = g.intersection(land)
            if g.area > 3000:
                seen.setdefault(t.get('name') or t.get('water') or '?', []).append(g)
    big = sorted(((shapely.union_all(l), n) for n, l in seen.items() if n not in ('pond', '?', 'reservoir', 'basin')), key=lambda q: -q[0].area)[:26]
    print('the waters of OpenStreetMap: how much of each is water here, its levels, the bed')
    for g, n in big:
        i = T.query(g, predicate='intersects')
        got = shapely.area(shapely.intersection([polys[k][1] for k in i], g)) if len(i) else np.zeros(0)
        lv = sorted({round(polys[k][0], 2) for k, a in zip(i, got) if a > 0.02 * g.area})
        c = g.representative_point()
        print(f'  {n}: {g.area / 1e4:.1f} ha, {100 * got.sum() / g.area:.0f} %, level {lv}, at ({c.x:.0f}, {c.y:.0f}) the ground is {float(G.at(np.array([[c.x, c.y]]))[0]):.1f}')
    n = bad = 0
    where = []
    for l, g in polys:
        g = g.intersection(land)
        if g.area < 400:
            continue
        g = g.buffer(-3)
        b = g.bounds
        if g.is_empty:
            continue
        xx, zz = np.meshgrid(np.arange(b[0], b[2] + 1, 25.0), np.arange(b[1], b[3] + 1, 25.0))
        p = np.c_[xx.ravel(), zz.ravel()]
        p = p[shapely.contains_xy(g, p[:, 0], p[:, 1])]
        if not len(p):
            continue
        o = G.at(p) > l - 0.05
        n += len(p)
        bad += int(o.sum())
        if o.any():
            where.append((int(o.sum()), len(p), round(l, 2), *map(int, p[o][0])))
    print(len(polys), 'polygons;', bad, 'of', n, 'points of water have the ground over them (points, of, level, x, z):', sorted(where, reverse=True)[:8])


def name(d):
    return (d.get('n') or 'silta').replace('silta', 'a bridge') + f" {shapely.LineString(d['P']).length:.0f} m at ({d['P'][len(d['P']) // 2][0]:.0f}, {d['P'][len(d['P']) // 2][1]:.0f})"


def drives():
    """Ten of the biggest and ten small ones, a line each way of it for marks-test.mjs."""
    inside = shapely.Polygon(json.load(open(C.OUT + '/meta.json'))['boundary']).buffer(-80)      # (past the city's outline the game puts a car back)
    L = [(shapely.LineString(d['P']).length, k) for k, d in enumerate(D) if d['hw'] > 2.2 and not d.get('tube') and inside.contains(shapely.LineString(d['P']))]
    L.sort(reverse=True)
    S = [q for q in pickle.load(open(C.work('links.pkl'), 'rb')) if not q.get('foot') and len(q['pts']) > 1]
    ways = shapely.STRtree([shapely.LineString(q['pts']) for q in S])
    small = [q for q in L if 14 < q[0] < 60]
    out = []
    for kind, l in (('big', L[:10]), ('small', small[::max(1, len(small) // 10)][:10])):
        for long, k in l:
            d = D[k]
            g = shapely.LineString(d['P'])
            a, b = g.interpolate(min(6, long * 0.2)), g.interpolate(long - min(6, long * 0.2))
            # (off its end and on for 12 m, both ways: a straight line, so from 60 m before the end at most)
            for tag, end, ref, inn in (('off its end', d['P'][-1], d['P'][-2], g.interpolate(max(0, long - 45))), ('off its start', d['P'][0], d['P'][1], g.interpolate(min(long, 45)))):
                u = np.array(end) - ref
                u /= np.hypot(*u)
                t = np.array(end) + u * 12
                # (a wide one down its right half: masts stand in the middle of it; a bent one not at all where the straight line would leave it)
                line = shapely.LineString([(inn.x, inn.y), end])
                lo, hi = sorted((g.project(inn), g.project(shapely.Point(end))))
                if any(line.distance(shapely.Point(q)) > d['hw'] - 1.4 for q in np.asarray(d['P']) if lo <= g.project(shapely.Point(q)) <= hi):
                    continue
                way = np.array([t[0] - inn.x, t[1] - inn.y])
                side = np.array([-way[1], way[0]]) / np.hypot(*way) * (d['hw'] * 0.5 if d['hw'] > 7 else 0)
                # (the half that goes on as a street: past Dienvidu tilts the right half of a one-way carriageway is the planted middle)
                half = next((h for h in (1, 0, -1) if any(shapely.LineString(S[j]['pts']).distance(shapely.Point(t + side * h)) < S[j]['w'] / 2 - 1.3 for j in ways.query(shapely.Point(t + side * h).buffer(12)))), 1)
                inn, t = shapely.Point(inn.x + side[0] * half, inn.y + side[1] * half), t + side * half
                y = float(over(d, inn.x, inn.y) or 0)
                out.append([f"{kind}: {name(d)}, {tag}", round(inn.x, 1), round(inn.y, 1), round(float(t[0]), 1), round(float(t[1]), 1), {'over': 1, 'at': round(y + 0.05, 2), 'smooth': 1}])
    os.makedirs(os.path.join(C.HERE if hasattr(C, 'HERE') else os.path.dirname(os.path.abspath(__file__)), 'drives'), exist_ok=True)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drives', 'bridges.json')
    open(f, 'w').write('[\n' + ',\n'.join(json.dumps(q, ensure_ascii=False) for q in out) + '\n]\n')
    print(len(out), 'drives written')


def main():
    n = next((int(a) for a in sys.argv[1:] if a.isdigit()), 25)
    for kind, want in (('streets\' bridges', False), ('footbridges', True)):
        air, step, clean, some = [], [], 0, 0
        for k, d in enumerate(D):
            if FOOT[k] != want or d.get('tube'):       # (what lies over a street in a tunnel ends over its mouths: tubes.py)
                continue
            some += 1
            w = [q for side in (0, 2, -2) if d['hw'] > abs(side) + 0.8 for q in drive(k, side) if -4 < q[1] < q[2] + 4 and k in q[5:]]
            clean += not w
            if w:
                q = max(w, key=lambda q: abs(q[0]))
                (air if abs(q[0]) > 0.5 else step).append((abs(q[0]), k, q, len(w)))
        air.sort(reverse=True), step.sort(reverse=True)
        print(some, kind + ':', clean, 'without a step of over 5 cm at their ends or on them;', len(step), 'with one of up to half a metre,', len(air), 'that end in the air or pass through another')
        for l, what in ((air, 'in the air'), (step, 'a step')):
            for s, k, (h, at, long, x, z, a, b), m in l[:n]:
                print(f'  {what} {h:+.2f} m, {at:.0f} m along {name(D[k])}, at ({x}, {z}), from {"the ground" if a < 0 else "deck %d" % a} to {"the ground" if b < 0 else "deck %d" % b}')
    r = rails()
    print(len(r), 'sides of bridges stand over 1.2 m up for 4 m and more without a railing:')
    for k, w, m in sorted(r, key=lambda q: -q[2])[:n]:
        print(f'  {m} m on the {w} of {name(D[k])}, half width {D[k]["hw"]}')
    waters()
    drives()


if __name__ == '__main__':
    main()
