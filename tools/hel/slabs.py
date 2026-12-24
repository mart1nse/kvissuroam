#!/usr/bin/env python3
"""A bridge as one slab, where the registers have it as several side by side.

    HEL_SRC=... python3 -W ignore tools/hel/slabs.py        (half a minute; after flat.py; a second run finds nothing)

Each carriageway and each path of a bridge came with a deck of its own, as wide as could be told for it: Hakaniemensilta was four ragged
strips with the sea between them. OpenStreetMap has the outline of 550 bridges (man_made=bridge): the decks that run the same way inside
one, at the same height, become one deck along the longest of them, from edge to edge of the outline and of what it takes the place of.
What a strip had past the outline's end, on the ground, is street again. No tree is left that stood up through a bridge.
`fw` in vectors.json is how much of its width lies outside the carriageways, on the left and on the right: the footways that
src/world/decks.js paves. An end that hung out over the water goes on until all its width is ashore. A single deck's width is evened.
"""
import gzip
import json
import os
import pickle
import struct
import sys

import numpy as np
import shapely
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import crown  # noqa: E402
import ground as U  # noqa: E402
import osm  # noqa: E402
import vectors  # noqa: E402
from flat import OTHERS, at, lay, streets  # noqa: E402

LEVEL, SEA = 0.75, 3.5                                    # decks further apart in height than this are two bridges, one over the other (over water a path's height was a guess)
smooth = crown.smooth


class Strip:
    def __init__(self, d):
        self.d, P = d, np.asarray(d['pts'], float)
        self.line = shapely.LineString(P[:, :2])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]
        self.s, self.y, self.hw = s, P[:, 2], np.asarray(d['hw'], float)
        u = P[-1, :2] - P[0, :2]
        self.u = u / max(np.hypot(*u), 1e-6)
        self.foot = shapely.union_all([shapely.LineString(P[i:i + 2, :2]).buffer(self.hw[i:i + 2].mean(), cap_style='flat') for i in range(len(P) - 1) if s[i + 1] > s[i]]).buffer(0.6).buffer(-0.6)

    def height(self, p):
        return np.interp(shapely.line_locate_point(self.line, shapely.points(p)), self.s, self.y)


def across(g, p, n, reach=45.0):
    """How far a shape goes to the left and to the right of each point (the piece of it that the point stands in or lies nearest)."""
    o = np.full((len(p), 2), np.nan)
    for i, (q, v) in enumerate(zip(p, n)):
        e = [np.sort((shapely.get_coordinates(k)[[0, -1]] - q) @ v) for k in shapely.get_parts(shapely.LineString([q - v * reach, q + v * reach]).intersection(g)) if k.length > 0.5]
        if e:
            o[i] = min(e, key=lambda r: max(r[0], -r[1], 0))
    return o


def fill(a):
    i = np.arange(len(a))
    k = np.isfinite(a)
    return np.interp(i, i[k], a[k]) if k.any() else a


def even(a, k=9):
    """A width without its notches and spikes."""
    k = min(k, len(a) // 2 * 2 - 1)
    a = ndimage.median_filter(a, k, mode='nearest') if k > 2 else a
    return ndimage.gaussian_filter1d(a, 1.5, mode='nearest')


def n_(P, i):
    u = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
    return np.array([-u[1], u[0]]) / np.hypot(*u)


def slab(outline, S, roads, h, wet):
    """One deck in the place of several strips."""
    M = max(S, key=lambda q: q.line.length * (1 if q.d['foot'] else 3))
    body = shapely.union_all([outline.intersection(shapely.union_all([q.foot for q in S]).buffer(8)), *[q.foot for q in S]]).buffer(1.6, join_style='mitre').buffer(-1.6, join_style='mitre')
    # the middle line: the longest strip's, on past its ends as far as the others go
    P = np.asarray(M.d['pts'], float)[:, :2]
    s = np.arange(0, M.line.length + 1e-6, 2.0)
    P = shapely.get_coordinates(shapely.line_interpolate_point(M.line, s))
    P = crown.even(P, 2.0) if len(P) > 6 else P
    for last in (False, True):
        e, b = (P[-1], P[-min(4, len(P))]) if last else (P[0], P[min(3, len(P) - 1)])
        u = (e - b) / np.hypot(*(e - b))
        far = max(float(((shapely.get_coordinates(q.line) - e) @ u).max()) for q in S)
        far = min(far, 30.0)
        if far > 1:
            more = e + u * np.arange(2.0, far + 0.1, 2.0)[:, None]
            P = np.r_[P, more] if last else np.r_[more[::-1], P]
    for turn in range(2):                                 # (twice: from the longest strip's line to the slab's own middle)
        t = crown.tangents(P)
        n = np.c_[-t[:, 1], t[:, 0]]
        o = across(body, P, n)
        o = np.c_[fill(o[:, 0]), fill(o[:, 1])]
        w = o[:, 1] - o[:, 0]
        thin = [0, 0]                                     # (its last metres are as wide as the slab is, whatever ends there first)
        for e, order in enumerate((range(len(P)), range(len(P) - 1, -1, -1))):
            order = list(order)[:len(P) // 3]
            thin[e] = next((j for j, i in enumerate(order) if w[i] > 0.93 * np.median(w)), 0)
            if thin[e]:
                o[order[:thin[e]]] = o[order[thin[e]]]
        o = np.c_[even(o[:, 0]), even(o[:, 1])]
        P = P + n * o.mean(1)[:, None] * (1 if turn == 0 else 0)
        P = crown.even(P, 1.5) if turn == 0 and len(P) > 6 else P
    hw = np.maximum((o[:, 1] - o[:, 0]) / 2, 1.0)
    # its height: the carriageways' where there are any
    Y, W = [], []
    for q in S:
        d = shapely.distance(q.line, shapely.points(P))
        Y.append(q.height(P))
        W.append((0.05 if q.d['foot'] and not all(r.d['foot'] for r in S) else 1.0) * q.hw.mean() / (1 + (d / 6) ** 2) * np.where(d > 25, 1e-3, 1))
    y = (np.array(Y) * W).sum(0) / np.sum(W, 0)
    y = ndimage.gaussian_filter1d(y, 1.5, mode='nearest')
    # the strips ended here and there: where such an end lies on the ground there is no bridge
    full, dry = float(np.median(hw)), lambda i: at(wet, P[i] + n_(P, i) * np.linspace(-full, full, 9)[:, None]).max() < 0.4
    cuts = []
    for e, order in enumerate((range(len(P)), range(len(P) - 1, -1, -1))):
        c, order = 0, list(order)[:len(P) // 3]
        while c < thin[e] and dry(order[c + 1]) and np.abs(at(h, P[order[c + 1]] + n_(P, order[c + 1]) * np.linspace(-0.9, 0.9, 7)[:, None] * full) - y[order[c + 1]]).max() < 0.5:
            c += 1
        cuts.append(c)
    k = slice(cuts[0], len(P) - cuts[1])
    P, y, hw = P[k], y[k], hw[k]
    # where the strips go on past the outline over land that they hardly leave, they are the street before the bridge
    tails, on = [], shapely.contains_xy(shapely.buffer(outline, 1.5), P[:, 0], P[:, 1])
    if on.any():
        a, b = int(np.argmax(on)), len(on) - 1 - int(np.argmax(on[::-1]))
        g = at(h, P)
        for last, i in ((True, np.arange(b + 1, len(P))), (False, np.arange(0, a))):
            if len(i) > 2 and at(wet, P[i]).max() < 0.4 and (y[i] - g[i]).max() < 1.8:
                e = np.r_[b, i] if last else np.r_[i, a]
                w = across(shapely.union_all([q.foot for q in S]), P[e], np.array([n_(P, k) for k in e]))
                w = np.median(np.nan_to_num(np.maximum(-w[:, 0], w[:, 1]), nan=full))
                s = np.r_[0, np.cumsum(np.hypot(*np.diff(P[e], axis=0).T))]
                s = s if last else s[-1] - s              # (from the bridge's height down to the ground's own, 6 in a hundred at most)
                k = smooth(1 - s / max(12.0, 25 * abs(y[b if last else a] - g[b if last else a])))
                tails.append((P[e], g[e] + (y[b if last else a] - g[b if last else a]) * k, min(full, float(w)), last))
                if last:
                    P, y, hw = P[:b + 1], y[:b + 1], hw[:b + 1]
                else:
                    P, y, hw = P[a:], y[a:], hw[a:]
    # an end over the water goes on ashore
    grown = [0.0, 0.0]
    for last in (True, False):
        if last:
            P, y, hw = P[::-1], y[::-1], hw[::-1]
        u = (P[0] - P[min(3, len(P) - 1)])
        u = u / np.hypot(*u)
        m = np.array([-u[1], u[0]])

        def open_(on, w):
            q = P[0] + u * on + m * np.linspace(-w, w, 9)[:, None]
            return at(wet, q).max() > 0.4 or at(h, q).min() < y[0] - 1.2
        if at(wet, P[0] + m * np.linspace(-hw[0], hw[0], 9)[:, None]).max() > 0.4:
            on = next((v for v in np.arange(1.0, 19.0) if not open_(v, hw[0])), None)
            if on is not None:
                k = max(1, round((on + 1) / 2))
                g = np.linspace(0, on + 1, k + 1)[1:]
                end = float(np.median(at(h, P[0] + u * (on + 4) + m * np.linspace(-3, 3, 5)[:, None])))
                end = end if abs(end - y[0]) < 0.8 else float(y[0])
                y = np.r_[(y[0] + (end - y[0]) * smooth(g / (on + 1)))[::-1], y]
                P, hw = np.r_[(P[0] + u * g[:, None])[::-1], P], np.r_[np.full(k, hw[0]), hw]
                grown[0 if last else 1] = float(on + 1)
        if last:
            P, y, hw = P[::-1], y[::-1], hw[::-1]
            grown = grown[::-1]
    d = crown.deck(M.d['name'] if M.d['name'] and M.d['name'] != 'silta' else next((q.d['name'] for q in S if q.d['name'] and q.d['name'] != 'silta'), M.d['name']), P, y, hw)
    d['tails'] = tails
    d.update(foot=all(q.d['foot'] for q in S), wet=any(q.d['wet'] for q in S))
    # the footways outside its carriageways
    near = [r for r in roads if r.intersection(body).length > 0.5 * min(r.length, M.line.length)]
    if near and not d['foot']:
        t = d['t']
        lo, hi = [], []
        for i, (q, v) in enumerate(zip(P, np.c_[-t[:, 1], t[:, 0]])):
            g = shapely.LineString([q - v * hw[i], q + v * hw[i]]).intersection(shapely.union_all(near))
            if g.length > 2:
                c = (shapely.get_coordinates(g) - q) @ v
                lo.append(c.min() + hw[i])
                hi.append(hw[i] - c.max())
        if len(lo) > 0.6 * len(P):
            w = [float(np.percentile(hi, 25)) - 0.35, float(np.percentile(lo, 25)) - 0.35]       # (left of its way, right of it)
            d['fw'] = [0 if v < 1.1 else round(v, 1) if v < 6.5 else 3.5 for v in w]      # (more than that: a carriageway the list lacks)
            if not any(d['fw']):
                del d['fw']
    return d, grown


def main():
    look = '--look' in sys.argv
    net = pickle.load(open(f'{U.WORK}/net.pkl', 'rb'))
    links = pickle.load(open(f'{U.WORK}/links.pkl', 'rb'))
    h, wet = np.load(f'{U.WORK}/ground.npy').astype(float), np.load(f'{U.WORK}/wet.npy') > 0
    f = f'{C.OUT}/vectors.json'
    v = json.load(open(f))
    skip = lambda d: d['name'] in crown.NAMES or d['name'] == 'Korkeasaaren silta' or {tuple(q) for q in ((np.asarray(d['pts'])[:, :2] - C.G0) // C.S).astype(int)} & OTHERS
    # (one that this tool made is a whole slab already)
    S = [Strip(d) for d in net['decks'] if not skip(d) and not d.get('one')]
    tree = shapely.STRtree([q.line for q in S])
    cars = [shapely.LineString(r['pts'][:, :2]).buffer((r.get('w') or 4) / 2, cap_style='flat') for r in links if r['lvl'] >= 1 and not r['foot'] and len(r['pts']) > 1]
    ct = shapely.STRtree(cars)
    used, new = set(), []
    outlines = [shapely.Polygon(np.asarray(p, float)[:, :2]).buffer(0) for p, t in osm.read()['w'] if t.get('man_made') == 'bridge' and len(p) > 3]
    for P in sorted(outlines, key=lambda g: -g.area):
        k = [int(i) for i in tree.query(P, predicate='intersects') if int(i) not in used and S[i].line.intersection(P).length > 0.6 * S[i].line.length]
        while len(k) > 1:
            m = max(k, key=lambda i: S[i].line.length * S[i].hw.mean())
            same = [m]
            for i in k:
                if i == m or abs(S[i].u @ S[m].u) < 0.94:
                    continue
                c = shapely.get_coordinates(S[i].line)
                q = shapely.points(c)
                e = shapely.line_locate_point(S[m].line, q)
                k2 = (e > 0.5) & (e < S[m].line.length - 0.5)
                if k2.any() and np.median(np.abs(S[i].height(c) - np.interp(e, S[m].s, S[m].y))[k2]) < (SEA if S[i].d['wet'] and S[m].d['wet'] else LEVEL):
                    same.append(i)
            if len(same) > 1:
                g = [S[i] for i in same]
                d, on = slab(P, g, [cars[i] for i in ct.query(P, predicate='intersects')], h, wet)
                e = [shapely.LineString(d['pts'][:, :2] + np.c_[-d['t'][:, 1], d['t'][:, 0]] * d['hw'][:, None] * q) for q in (-1, 1)]
                if not all(q.is_simple for q in e) or e[0].intersects(e[1]) or d['hw'].max() > 2.2 * d['hw'].min():      # (a bend sharper than it is wide; two that part)
                    k = [i for i in k if i not in same]
                    continue
                d['one'] = True
                new.append((d, g, on))
                used |= set(same)
            k = [i for i in k if i not in same]
    print(len(new), 'slabs in the place of', len(used), 'strips')
    if look:
        for d, g, on in new:
            print(d['name'], [round(q) for q in d['pts'][len(d['pts']) // 2, :2]], 'of', len(g), 'long', round(shapely.LineString(d['pts'][:, :2]).length), 'half', round(float(np.median(d['hw'])), 1), 'from', round(float(d['hw'].min()), 1), 'to', round(float(d['hw'].max()), 1), 'fw', d.get('fw'), 'on', on, 'tails', [(round(shapely.LineString(q[0]).length), round(q[2], 1)) for q in d['tails']])
    gone = {id(S[i].d) for i in used}
    out = [(d, None) for d, _, _ in new]
    n = 0
    for q in S:                                           # a single one's width: without its notches
        if id(q.d) in gone or len(q.hw) < 7 or np.ptp(q.hw) < 1.5 or q.d.get('evened'):
            continue
        w = even(q.hw, 11)
        if np.abs(w - q.hw).max() > 0.4:
            q.d['hw'], q.d['evened'], n = w, True, n + 1
            out.append((q.d, q))
    print(n, 'others evened')
    pickle.dump([(d, [q.d for q in g]) for d, g, _ in new], open(f'{U.WORK}/slabs.pkl', 'wb'))       # (what was, and what is: for a picture of them)
    if look:
        return
    changed = {id(d) for d, q in out if q is not None}
    lines = [(shapely.LineString([p[:2] for p in d['pts']]), d) for d in v['decks']]
    vt = shapely.STRtree([g for g, _ in lines])

    def of(q):
        """The same deck in vectors.json."""
        k = [i for i in vt.query(q.line.buffer(1)) if (lines[i][1]['n'] if lines[i][1]['n'] != 'silta' else None) == (q.d['name'] if q.d['name'] and q.d['name'] != 'silta' else None)]
        k = min(k, key=lambda i: lines[i][0].hausdorff_distance(q.line), default=None)
        if k is not None and lines[k][0].hausdorff_distance(q.line) < 5:             # (flat.py cut the two lists' ends at their own points)
            return id(lines[k][1])
        print('not found in vectors.json:', q.d['name'], q.line.coords[0])
    away = {of(q) for i, q in enumerate(S) if i in used or id(q.d) in changed}
    net['decks'] = [d for d in net['decks'] if id(d) not in gone] + [d for d, _, _ in new]
    more = vectors.decks({'decks': [d for d, _ in out]})
    v['decks'] = [d for d in v['decks'] if id(d) not in away] + more
    # the ground under and before their ends, as crown.py has it for its own
    touched = np.zeros(h.shape, bool)
    feet = []
    for d, g, on in new:
        for p, y, w, last in d.pop('tails'):
            lay(h, wet, p, y - 0.02, w, touched, (not last, last))
            feet.append(shapely.LineString(p).buffer(w + 0.5, cap_style='flat'))
        ground(d, h, wet, touched)
    ft = shapely.STRtree(feet)
    print(len(feet), 'ends laid as streets;', streets(lambda g, share: any(g.intersection(feet[i]).length > share * g.length for i in ft.query(g)), links, v), 'links and painted roads on them')
    pickle.dump(links, open(f'{U.WORK}/links.pkl', 'wb'))
    json.dump(v, open(f, 'w'), ensure_ascii=False, separators=(',', ':'))
    pickle.dump(net, open(f'{U.WORK}/net.pkl', 'wb'))
    sq = set()
    for sx, sz in C.squares():
        i0, j0 = (C.G0 + sz * C.S - U.Z0) // 2, (C.G0 + sx * C.S - U.X0) // 2
        t = touched[i0:i0 + 321, j0:j0 + 321]
        if t.any() and (sx, sz) not in OTHERS:
            crown.square(sx, sz, (i0, i0 + 321, j0, j0 + 321), h[i0:i0 + 321, j0:j0 + 321], t)
            sq.add(f'{sx}_{sz}')
        if any(shapely.box(*C.box(sx, sz, 2).bounds).intersects(shapely.LineString(d['pts'][:, :2]).buffer(20)) for d, _ in out):
            sq.add(f'{sx}_{sz}')
    np.save(f'{U.WORK}/ground.npy', h.astype('float32'))
    sq |= felled(v['decks'])
    print(len(sq), 'squares:', ' '.join(sorted(sq)))
    open(f'{U.WORK}/slabs.txt', 'w').write(' '.join(sorted(sq)))


def felled(decks):
    """No tree stands up through a bridge: out of the squares' own lists; the squares it changed."""
    box, y = [], []
    for d in decks:
        P, w = np.asarray([p[:3] for p in d['pts']]), d.get('ws') or [d['hw']] * len(d['pts'])
        for i in range(len(P) - 1):
            box.append(shapely.LineString(P[i:i + 2, :2]).buffer((w[i] + w[i + 1]) / 2 - 0.2, cap_style='flat'))
            y.append((P[i, 2] + P[i + 1, 2]) / 2)
    tree, y, done, n = shapely.STRtree(box), np.array(y), set(), 0
    for sx, sz in set(C.squares()) - OTHERS:
        f = f'{C.OUT}/sec/{sx}_{sz}.kvs'
        if not os.path.exists(f) or not len(tree.query(C.box(sx, sz))):
            continue
        b = bytearray(gzip.open(f).read())
        nt = struct.unpack_from('<I', b, 20)[0]
        t = np.frombuffer(bytes(b[len(b) - nt * 24:]), '<f4').reshape(-1, 6)
        i, j = tree.query(shapely.points(t[:, 0], t[:, 2]), predicate='intersects')
        k = np.unique(i[(t[i, 1] < y[j] + 0.3) & (t[i, 1] + t[i, 3] > y[j] - 0.3)])
        if len(k):
            struct.pack_into('<I', b, 20, nt - len(k))
            b[len(b) - nt * 24:] = np.delete(t, k, 0).tobytes()
            open(f, 'wb').write(gzip.compress(bytes(b), 6, mtime=0))
            done.add(f'{sx}_{sz}')
            n += len(k)
    print(n, 'trees that stood up through a bridge felled')
    return done


def ground(d, h, wet, touched):
    """No ground comes up through a new slab, and past each of its ends the street begins at its height."""
    P, y, hw, t = d['pts'][:, :2], d['pts'][:, 2], d['hw'], d['t']
    L = shapely.LineString(P)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    x0, z0, x1, z1 = L.buffer(float(hw.max()) + 12).bounds
    c0, c1, r0, r1 = int((x0 - U.X0) // 2), int((x1 - U.X0) // 2) + 2, int((z0 - U.Z0) // 2), int((z1 - U.Z0) // 2) + 2
    X, Z = np.meshgrid(U.X0 + 2.0 * np.arange(c0, c1), U.Z0 + 2.0 * np.arange(r0, r1))
    q = shapely.points(X, Z)
    e, o = shapely.line_locate_point(L, q), shapely.distance(L, q)
    a = h[r0:r1, c0:c1].copy()
    new = np.where((e > 1.0) & (e < s[-1] - 1.0) & (o < np.interp(e, s, hw) - 0.3), np.minimum(a, np.interp(e, s, y) - 0.12), a)
    for i, sign in ((0, -1), (-1, 1)):
        u, w = t[i] * sign, hw[i]
        f = (X - P[i][0]) * u[0] + (Z - P[i][1]) * u[1]
        g = np.abs((Z - P[i][1]) * u[0] - (X - P[i][0]) * u[1])
        gap = y[i] - 0.02 - a
        k = smooth(1 - (f - 1) / 8) * (f > -1.0) * smooth(1 - (g - w) / 3) * ~wet[r0:r1, c0:c1] * smooth(1 - (np.abs(gap) - 0.5) / 0.5)
        new = np.where(f > -1.0, a + gap * k, new)
    touched[r0:r1, c0:c1] |= np.abs(new - a) > 0.004
    h[r0:r1, c0:c1] = new


if __name__ == '__main__':
    main()
