"""The ground before a wall that stands under a bridge (tools/hel/thunder/README.md, step 5; ground.py calls it at its end).

The terrain model has Itäväylä's fill beside the course as a hill: from the walk up to the bridge's own height within 4 m, over what is an upright
wall with a walk before it (street photographs of 2024 and 2025). The heights stand 2 m apart, so the hill's foot came out in front of the wall and the
wall stood in it to its middle. Here the walk goes on level to the wall and one step of the heights behind it, where the wall hides the rest.

And where a bridge leaves its fill the model has the bridge's own height to its first node and the street's after it, teeth 6 m high under the beam's end
(Junatie, station 760: a cone of rubble in life). There the cone is worked out: from the fill's edge down at an even slope.

And two streets at their bridges' ends off the course (25 Dec 2026, from the audit of the city's bridges): Junatie went 1.6 m down into a dig of 2021 and
came out 0.9 m over a deck whose end the flight of 2008 had read too low (ROADS); by Itäväylä's west end the fill stood up to 0.13 m through the decks (DECKS).

And the footbridge over the course at station 645 keeps the height it was measured at (SPANS): the city's round of footbridges (mend.py) knows today's street
under it alone, and had it 1.2 m over the course's left edge, across the cars. `mend` on a bridge says to that tool that its heights are set.

  python3 tools/hel/thunder/foot.py        (a second run changes nothing)
"""
import gzip
import json
import os

import numpy as np

HEL = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'hel'))
S, G0, RES = 640, -800, 2.0
# each: the square, a point of the course's edge, the way along the wall, the way out to it, from and to along it, m from the edge at which the
# walk's height is read, the wall's m from the edge, the walk's rise a metre
FEET = [((4, 13), (1809.6, 8015.2), (0.293, -0.956), (-0.956, -0.293), -26.2, 13.0, 2.0, 5.5, 0.03)]

# each: the square, the deck's end on the fill, the way along the deck off it, half the fill's width there, its height at the edge, how much the slope falls a metre
CONES = [((3, 13), (1432.7, 7862.7), (0.918, 0.396), 5.6, 10.9, 0.75)]


# each: the square, a bridge's end and the height it is to have there, how far (m) the deck's own heights are eased to it, where the street is right again and
# its height there, half the street's width
ROADS = [((3, 13), (1553.8, 7937.9), 10.56, 22.0, (1579.4, 7952.3), 10.38, 5.2)]

# each: the square and the ends of the bridges that no ground may stand through within 24 m
DECKS = [((4, 13), [(1790.2, 8008.9), (1784.6, 8020.3), (1784.6, 8026.6)])]

# each: a bridge over the course, its middle's points (x, z) and their heights, from its stair over the course to its other end
SPANS = [[(1346.09, 8098.19, 2.45), (1347.8, 8099.24, 2.92), (1349.56, 8100.08, 3.21), (1351.56, 8100.13, 3.51), (1352.67, 8101.32, 3.8), (1352.68, 8102.89, 4.09),
          (1347.37, 8105.68, 5.02), (1345.32, 8105.41, 5.34), (1335.48, 8098.57, 7.26), (1332.17, 8096.33, 7.83), (1330.54, 8095.17, 8.03), (1328.91, 8094.01, 8.14),
          (1327.28, 8092.86, 8.16), (1325.63, 8091.73, 8.07), (1323.97, 8090.61, 7.82), (1322.32, 8089.49, 7.35), (1320.67, 8088.36, 6.65), (1319.04, 8087.21, 5.79),
          (1317.41, 8086.05, 4.86), (1315.78, 8084.89, 3.89), (1314.13, 8083.77, 2.79)]]


def nodes(sx, sz, n):
    return np.meshgrid(G0 + sx * S + np.arange(n) * RES, G0 + sz * S + np.arange(n) * RES)


def cone(X, Z, at, e, half, top, fall):
    """(metres along the deck past its end, the slope's height) at points."""
    a, b = X - at[0], Z - at[1]
    d = a * e[0] + b * e[1]
    out = np.hypot(np.maximum(d, 0), np.maximum(np.abs(b * e[0] - a * e[1]) - half, 0))
    return d, out, top - fall * out


def chain(d, X, Z):
    """(metres along a deck's middle, metres off it, its half width, its height) at points, -1 m along it past its ends."""
    P = np.array([[p[0], p[1], (p[2] + p[-1]) / 2] for p in d['pts']])
    w = np.array(d.get('ws') or [d['hw']] * len(P), float)
    best, out, at = np.full(X.shape, np.inf), [np.zeros(X.shape) for _ in range(4)], 0.0
    for i in range(len(P) - 1):
        e = P[i + 1, :2] - P[i, :2]
        l = np.hypot(*e)
        t = ((X - P[i, 0]) * e[0] + (Z - P[i, 1]) * e[1]) / (l * l)
        past = (i == 0) & (t < 0) | (i == len(P) - 2) & (t > 1)
        t = np.clip(t, 0, 1)
        off = np.hypot(X - P[i, 0] - e[0] * t, Z - P[i, 1] - e[1] * t)
        near = off < best
        best = np.where(near, off, best)
        for o, v in zip(out, (np.where(past, -1, at + l * t), off, w[i] + (w[i + 1] - w[i]) * t, P[i, 2] + (P[i + 1, 2] - P[i, 2]) * t)):
            o[near] = v[near]
        at += l
    return out


def ending(decks, p):
    """The bridge that ends at a point, its points counted from there."""
    d = min(decks, key=lambda d: min(np.hypot(d['pts'][e][0] - p[0], d['pts'][e][1] - p[1]) for e in (0, -1)))
    turned = np.hypot(d['pts'][0][0] - p[0], d['pts'][0][1] - p[1]) > np.hypot(d['pts'][-1][0] - p[0], d['pts'][-1][1] - p[1])
    return d, {**d, 'pts': d['pts'][::-1], 'ws': d['ws'][::-1] if d.get('ws') else None} if turned else d


def clear(d, X, Z, H):
    """The ground kept under a bridge's first 24 m: 3 cm at its end, 0.3 m from 5 m on; beside its edge only what stood just through it."""
    s, off, w, y = chain(d, X, Z)
    lim = y - 0.03 - 0.27 * np.clip(s / 5, 0, 1)
    return np.where((s > 0.05) & (s < 24) & (H > lim) & ((off < w) | (off < w + 0.9) & (H < lim + 0.9)), lim, H)


def write():
    m = json.load(open(f'{HEL}/meta.json'))['height']
    q, off, n = m['scale'], m['offset'], m['n']

    def save(f, r, H):
        r[32:32 + n * n * 2] = np.clip(np.round((H - off) / q), 0, 65535).astype('<u2').tobytes()
        with open(f, 'wb') as g:
            g.write(gzip.compress(bytes(r), 6, mtime=0))

    for (sx, sz), *c in CONES:
        f = f'{HEL}/sec/{sx}_{sz}.kvs'
        r = bytearray(gzip.open(f).read())
        H = np.frombuffer(bytes(r), '<u2', n * n, 32).reshape(n, n) * q + off
        d, out, y = cone(*nodes(sx, sz, n), *c)
        # past the fill's end the cone itself down to the street, beside its last 5 m nothing over it
        low = float(np.median(H[(out > 11) & (out < 14) & (d > 0)]))
        new = np.where((d > -1) & (out > 0.05) & (y > low), y, np.where((d > -6) & (out > 0.05) & (out < 10), np.minimum(H, y + 0.4), H))
        print(f'{sx}_{sz}: {int((np.abs(H - new) > 0.02).sum())} heights of the cone, {(new - H).min():.2f} to {(new - H).max():.2f} m')
        save(f, r, new)
    for (sx, sz), at, e, o, s0, s1, t0, t1, rise in FEET:
        f = f'{HEL}/sec/{sx}_{sz}.kvs'
        r = bytearray(gzip.open(f).read())
        H = np.frombuffer(bytes(r), '<u2', n * n, 32).reshape(n, n) * q + off
        X, Z = nodes(sx, sz, n)
        a, b = X - at[0], Z - at[1]
        s, t = a * e[0] + b * e[1], a * o[0] + b * o[1]
        in_ = (s > s0) & (s < s1) & (t > t0 + 0.3) & (t < t1 + 2.1)
        # (the walk's height t0 metres from the edge, beside each node: between the four heights round that point)
        px, pz = (X - o[0] * (t - t0) - G0 - sx * S) / RES, (Z - o[1] * (t - t0) - G0 - sz * S) / RES
        i, j = np.clip(px.astype(int), 0, n - 2), np.clip(pz.astype(int), 0, n - 2)
        u, v = px - i, pz - j
        walk = (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v
        new = np.where(in_, np.minimum(H, walk + rise * (t - t0)), H)
        print(f'{sx}_{sz}: {int((H - new > 0.02).sum())} heights before the wall come down, most {(H - new).max():.2f} m')
        save(f, r, new)

    v = json.load(open(f'{HEL}/vectors.json'))
    moved = 0
    for (sx, sz), p, y0, ease, b, y1, hw in ROADS:
        d, on = ending(v['decks'], p)
        at = np.r_[0, np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(on['pts'], on['pts'][1:])])]
        i = int(np.searchsorted(at, ease))
        for s, c in zip(at[:i], on['pts']):                # (the deck: a straight line from its end to its own height `ease` metres on)
            y = round(y0 + (on['pts'][i][2] - y0) * s / at[i], 2)
            moved += abs(c[2] - y) > 0.005
            c[2:] = [y] * len(c[2:])
        f = f'{HEL}/sec/{sx}_{sz}.kvs'
        r = bytearray(gzip.open(f).read())
        H = np.frombuffer(bytes(r), '<u2', n * n, 32).reshape(n, n) * q + off
        X, Z = nodes(sx, sz, n)
        l = np.hypot(b[0] - p[0], b[1] - p[1])
        e = ((b[0] - p[0]) / l, (b[1] - p[1]) / l)
        s, t = (X - p[0]) * e[0] + (Z - p[1]) * e[1], np.abs((Z - p[1]) * e[0] - (X - p[0]) * e[1])
        y = y0 + (y1 - y0) * s / l                        # (as wide as the street level, beside it a steep bank: a street goes by at its foot)
        new = np.where((s > -0.2) & (s < l) & (t < hw + 3.2), np.where(t <= hw, y, np.maximum(H, y - 1.5 * (t - hw))), H)
        print(f'{sx}_{sz}: {int((np.abs(new - H) > 0.02).sum())} heights of a street at its bridge, {(new - H).min():.2f} to {(new - H).max():.2f} m')
        save(f, r, clear(on, X, Z, new))
    for (sx, sz), ends in DECKS:
        f = f'{HEL}/sec/{sx}_{sz}.kvs'
        r = bytearray(gzip.open(f).read())
        H = np.frombuffer(bytes(r), '<u2', n * n, 32).reshape(n, n) * q + off
        new = H
        for p in ends:
            new = clear(ending(v['decks'], p)[1], *nodes(sx, sz, n), new)
        print(f'{sx}_{sz}: {int((H - new > 0.02).sum())} heights that stood through a bridge')
        save(f, r, new)
    for P in SPANS:
        d, _ = ending(v['decks'], P[0])
        was = json.dumps(d)
        # (and no points between these: the bridge's own words hang on its longest straight piece, thunder_things.py)
        own = [min(range(len(d['pts'])), key=lambda i: np.hypot(d['pts'][i][0] - x, d['pts'][i][1] - z)) for x, z, _ in P]
        for k in ('pts', 'rs', 'ws'):
            if d.get(k):
                d[k] = [d[k][i] for i in own if i < len(d[k])]
        for c, (x, z, y) in zip(d['pts'], P):
            c[:] = [x, z] + [y] * (len(c) - 2)
        d['mend'] = 1
        moved += json.dumps(d) != was
    if moved:
        json.dump(v, open(f'{HEL}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(moved, 'heights of decks or whole bridges moved')


if __name__ == '__main__':
    write()
