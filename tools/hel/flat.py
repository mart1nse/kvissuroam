#!/usr/bin/env python3
"""The bridges that are none: taken out, and the ends of real ones that run on along the ground cut off, the street laid there instead.

    HEL_SRC=... python3 -W ignore tools/hel/flat.py        (a minute; after vectors.py and crown.py; a second run finds nothing)

The road registers call many a street a bridge that lies on the ground: a deck of a bridge since pulled down (the old Hakaniemi bridge's
ramps across today's junction), a lid over a cellar, a stretch on piles. Each stood in the game as a slab a hand over the street with a
railing down both its sides, across whatever crossed there. A deck over dry land that nowhere stands CLEAR metres over the terrain model
goes: the ground under it takes the model's own height along it, level from side to side; its street is a street again (links.pkl, and
`e` in vectors.json). A deck's end that lies within LOW of the ground for more than LONG metres is cut there, and the ground raised to it.

Then, for the squares it prints: bake.py --streets, cover.py, furniture.py, green.py, pave.py, and rails.py for the whole map.
"""
import json
import os
import pickle
import sys

import numpy as np
import shapely
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import crown  # noqa: E402
import ground as U  # noqa: E402

CLEAR, LOW, VOID, LONG, KEEP = 0.9, 0.35, 1.3, 10.0, 4.0
OTHERS = {(2, 14), (3, 13), (3, 14), (4, 13), (1, -12), (0, -12), (0, -13), (1, -13)}       # (the circuits' squares have their own ground)
smooth = crown.smooth


def at(a, p):
    """A grid's value at points, between its nodes."""
    p = np.asarray(p, float)
    r, c = ((p[:, 1] - U.Z0) / 2).clip(0, U.NZ - 1.001), ((p[:, 0] - U.X0) / 2).clip(0, U.NX - 1.001)
    i, j = r.astype(int), c.astype(int)
    f, g = r - i, c - j
    return (a[i, j] * (1 - g) + a[i, j + 1] * g) * (1 - f) + (a[i + 1, j] * (1 - g) + a[i + 1, j + 1] * g) * f


class Deck:
    def __init__(self, d):
        self.d, P = d, np.asarray([q[:3] for q in d['pts']], float)
        self.line = shapely.LineString(P[:, :2])
        self.hw = float(np.max(d.get('ws') or d['hw']))
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        self.s = np.linspace(0, s[-1], max(2, round(s[-1])) + 1)
        self.p = np.c_[np.interp(self.s, s, P[:, 0]), np.interp(self.s, s, P[:, 1])]
        self.y = np.interp(self.s, s, P[:, 2])
        t = np.gradient(self.p, axis=0)
        t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
        self.n = np.c_[-t[:, 1], t[:, 0]]

    def across(self, a, k=5, f=0.8):
        return np.array([at(a, self.p + self.n * o) for o in np.linspace(-self.hw * f, self.hw * f, k)])


def lay(h, wet, p, y, hw, touched, ends=(True, True)):
    """The ground along a line at its height, level across, eased into what lies beside it; not past an end that is a deck's."""
    g = shapely.LineString(p)
    x0, z0, x1, z1 = g.buffer(hw + 5).bounds
    c0, c1, r0, r1 = int((x0 - U.X0) // 2), int((x1 - U.X0) // 2) + 2, int((z0 - U.Z0) // 2), int((z1 - U.Z0) // 2) + 2
    X, Z = np.meshgrid(U.X0 + 2.0 * np.arange(c0, c1), U.Z0 + 2.0 * np.arange(r0, r1))
    q = shapely.points(X, Z)
    s, d = shapely.line_locate_point(g, q), shapely.distance(g, q)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    k = smooth(1 - (d - hw - 0.4) / 2.6) * ~wet[r0:r1, c0:c1]
    for e, open_ in zip((0, -1), ends):
        if not open_:                                     # (under the deck that goes on from here it stays as it was)
            u = p[e] - p[1 if e == 0 else -2]
            u /= np.hypot(*u)
            k = k * (((X - p[e][0]) * u[0] + (Z - p[e][1]) * u[1]) < 1.0)
    a = h[r0:r1, c0:c1]
    f = np.interp(s, L, y) - a
    k = k * np.where(d > hw + 0.4, smooth(1 - (np.abs(f) - 0.5) / 0.7), 1)      # (what lies much higher or lower beside it is a wall's top or foot)
    new = a + f * k
    touched[r0:r1, c0:c1] |= np.abs(new - a) > 0.004
    h[r0:r1, c0:c1] = new


def cut(d, s0, s1):
    """A deck of vectors.json from s0 to s1 along itself."""
    P = np.asarray(d['pts'], float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
    k = np.unique(np.r_[s0, s[(s > s0 + 0.5) & (s < s1 - 0.5)], s1])
    out = {**d, 'pts': [[round(float(np.interp(v, s, P[:, i])), 2) for i in range(P.shape[1])] for v in k], 'rs': [d['rs'][0]] * len(k)}
    if 'ws' in d:
        out['ws'] = [round(float(np.interp(v, s, d['ws'])), 2) for v in k]
    return out


def streets(on, links, v):
    """The links and the painted roads that lie on what is no bridge any more (`on`) are streets: how many of each."""
    n = 0
    for r in links:
        if r['lvl'] >= 1 and len(r['pts']) > 1 and on(shapely.LineString(r['pts'][:, :2]), 0.6):
            r['lvl'], n = 0, n + 1
    left = shapely.STRtree([shapely.LineString([p[:2] for p in d['pts']]) for d in v['decks']])
    m = 0
    for q in v['roads']:
        if q.get('e') == 1:
            g = shapely.LineString(q['pts'])
            if on(g, 0.6) and not any(left.geometries[i].buffer(3).intersection(g).length > 0.3 * g.length for i in left.query(g.buffer(3))):
                del q['e']
                m += 1
    return n, m


def main():
    f = f'{C.OUT}/vectors.json'
    v = json.load(open(f))
    net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
    links = pickle.load(open(f'{U.WORK}/links.pkl', 'rb'))
    h, wet, raw = np.load(f'{U.WORK}/ground.npy').astype(float), np.load(f'{U.WORK}/wet.npy') > 0, U.dem()
    touched = np.zeros(h.shape, bool)
    out, gone, short = [], [], []
    for d in v['decks']:
        D = Deck(d)
        k = {tuple(q) for q in ((D.p - C.G0) // C.S).astype(int)}
        if k & OTHERS or d['n'] in crown.NAMES or d['n'] == 'Korkeasaaren silta':
            out.append(d)
            continue
        dry = at(wet, D.p) < 0.5
        U7 = D.across(raw, 7, 0.95)
        under = np.median(U7, 0)
        rise, void = D.y - under, D.y - U7 > VOID                          # (an edge of it over a drop: a terrace or a bridge's own end, not a street)
        if dry.mean() > 0.98 and rise.max() < CLEAR and void.mean() < 0.04:
            y = ndimage.gaussian_filter1d(under, 3.0, mode='nearest')
            for e, w in ((0, D.s), (-1, D.s[-1] - D.s)):                     # (from the street's own height at either end)
                t = D.p[e] - D.p[1 if e == 0 else -2]
                g = float(np.median(at(h, D.p[e] + t / np.hypot(*t) * 3.0 + D.n[e] * np.linspace(-0.6, 0.6, 5)[:, None] * D.hw)))
                y = y + (g - y[e]) * smooth(1 - w / 14) * (abs(g - y[e]) < 1.2)
            lay(h, wet, D.p, y, D.hw, touched)
            gone.append(D)
            continue
        ends = [0.0, float(D.s[-1])]
        for e in (0, 1):
            low = dry & (rise < LOW) & ~void.any(0)
            low = low if e == 0 else low[::-1]
            n = len(low) if low.all() else int(np.argmin(low))
            if n > LONG and D.s[-1] - n > 8:
                ends[e] = n - KEEP if e == 0 else D.s[-1] - (n - KEEP)
        if ends == [0.0, D.s[-1]] or ends[1] - ends[0] < 6:
            out.append(d)
            continue
        for e, m in ((0, D.s <= ends[0] + 0.5), (1, D.s >= ends[1] - 0.5)):
            if m.sum() > 4:
                lay(h, wet, D.p[m], np.maximum(D.y[m] - 0.02, under[m] - 0.3), D.hw, touched, (e == 0, e == 1))
        out.append(cut(d, *ends))
        short.append((D, ends))
    print(len(gone), 'flat on the ground,', round(sum(D.s[-1] for D in gone)), 'm;', len(short), 'cut short by', round(sum(e[0] + D.s[-1] - e[1] for D, e in short)), 'm;', len(out), 'left')
    if '--look' in sys.argv:
        for D, e in short:
            print(D.d['n'], [round(q) for q in D.p[len(D.p) // 2]], 'of', round(D.s[-1]), [round(q) for q in e])
        return
    # no ground laid beside them comes up through the decks that are left
    for d in out:
        D = Deck(d)
        x0, z0, x1, z1 = D.line.buffer(D.hw).bounds
        c0, c1, r0, r1 = int((x0 - U.X0) // 2), int((x1 - U.X0) // 2) + 2, int((z0 - U.Z0) // 2), int((z1 - U.Z0) // 2) + 2
        t = touched[r0:r1, c0:c1]
        if t.any():
            i, j = np.nonzero(t)
            q = shapely.points(U.X0 + 2.0 * (c0 + j), U.Z0 + 2.0 * (r0 + i))
            m = (shapely.distance(D.line, q) < D.hw - 0.2) & (shapely.line_locate_point(D.line, q) > 0.5) & (shapely.line_locate_point(D.line, q) < D.s[-1] - 0.5)
            i, j, q = i[m] + r0, j[m] + c0, q[m]
            h[i, j] = np.minimum(h[i, j], np.interp(shapely.line_locate_point(D.line, q), D.s, D.y) - 0.08)
    # the same in the lists the other tools read
    feet = [D.line.buffer(D.hw + 0.5, cap_style='flat') for D in gone]
    for D, e in short:
        for a, b in ((0, e[0]), (e[1], D.s[-1])):
            if b - a > 1:
                feet.append(shapely.ops.substring(D.line, a, b).buffer(D.hw + 0.5, cap_style='flat'))
    tree = shapely.STRtree(feet)
    on = lambda g, share: any(g.intersection(feet[i]).length > share * g.length for i in tree.query(g))
    keep = []
    for o in net['decks']:
        g = shapely.LineString(np.asarray(o['pts'])[:, :2])
        if on(g, 0.9):
            continue
        for D, e in short:
            if g.hausdorff_distance(D.line) < 0.6:
                s = np.r_[0, np.cumsum(np.hypot(*np.diff(o['pts'][:, :2], axis=0).T))]
                m = (s >= e[0] - 0.1) & (s <= e[1] + 0.1)
                o = {**o, 'pts': o['pts'][m], 'hw': o['hw'][m], 't': o['t'][m], 'len': float(e[1] - e[0])}
                break
        keep.append(o)
    print('of', len(net['decks']), 'in net.pkl', len(keep), 'left')
    net['decks'] = keep
    v['decks'] = out
    n, m = streets(on, links, v)
    print(n, 'links and', m, 'painted roads are streets again')
    done = []
    for sx, sz in C.squares():
        i0, j0 = (C.G0 + sz * C.S - U.Z0) // 2, (C.G0 + sx * C.S - U.X0) // 2
        t = touched[i0:i0 + 321, j0:j0 + 321]
        if t.any():
            done.append((f'{sx}_{sz}', crown.square(sx, sz, (i0, i0 + 321, j0, j0 + 321), h[i0:i0 + 321, j0:j0 + 321], t)))
    np.save(f'{U.WORK}/ground.npy', h.astype('float32'))
    json.dump(v, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    pickle.dump(net, open(f'{U.WORK}/net.pkl', 'wb'))
    pickle.dump(links, open(f'{U.WORK}/links.pkl', 'wb'))
    sq = {q for q, _ in done} | {f'{sx}_{sz}' for sx, sz in C.squares() if len(tree.query(C.box(sx, sz, 2), predicate='intersects'))}
    print(len(done), 'squares with new ground, moved at most', max(q[1] for q in done) if done else 0)
    print(' '.join(sorted(sq)))
    open(f'{U.WORK}/flat.txt', 'w').write(' '.join(sorted(sq)))


if __name__ == '__main__':
    main()
