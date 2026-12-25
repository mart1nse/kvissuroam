"""Every street goes through: over each of Riga's bridges, along its dams and under them, with nothing across it (ends.py calls mend(); `python3 -I tools/riga/through.py` says what is left).

The bridges' decks are cut from the scan's own widths (ends.py side_by_side), so where two carriageways, a ramp and a dam meet there were seams a hand wide, a railing or
a dam's wall that ran across the next roadway, and a pier of the upper street in the lower one. Here each street (work/links.pkl) that touches a bridge is gone along metre by metre,
40 m further at both ends, and what it lies on is chosen for the whole way at once: the ground or one of the decks there, with as little up and down as can be (way()). Then
along that way: a hole gets a plate as wide as the street, a step between two decks is eased out, railings and dams' parapets across the street go, and so do piers in it.
"""
import os
import pickle
import sys

import numpy as np
import shapely

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

REACH, STEP = 40.0, 1.0
UP = 1.5                                                   # (src/world/data.js: a car is on the highest deck less than this over its wheels)


def ribbons(D):
    import ends
    return [ends.ribbon(d) for d in D]


class Tops:
    """What lies over a point: every deck there, as src/world/data.js onDeck answers."""

    def __init__(self, D, foot=False):
        self.D = D
        self.use = [k for k, d in enumerate(D) if foot or not d.get('foot')]
        self.S = [ribbons([D[k]])[0].buffer(1.2) for k in self.use]
        self.T = shapely.STRtree(self.S)

    def at(self, p):
        """For the points p (n, 2): a list a point of (height, deck, piece, across, half width, how far along the piece)."""
        out = [[] for _ in range(len(p))]
        if not len(p):
            return out
        for t in self.T.query(shapely.LineString(p) if len(p) > 1 else shapely.Point(p[0]), predicate='intersects'):
            k = self.use[t]
            d = self.D[k]
            P, Y, W = d['P'], d['Y'], d['W']
            A, B, E = P[:-1], P[1:], P[1:] - P[:-1]
            l2 = np.maximum((E * E).sum(1), 1e-9)
            l = np.sqrt(l2)
            q = p[:, None] - A[None]
            u = (q * E).sum(2) / l2
            v = (q[..., 1] * E[:, 0] - q[..., 0] * E[:, 1]) / l
            wedge = np.where(l2 < 156, 2.5 / l, 0.2)
            c = np.clip(u, 0, 1)
            w = W[:-1] + (W[1:] - W[:-1]) * c
            ok = (u >= -wedge) & (u <= 1 + wedge) & (np.abs(v) <= w)
            if not ok.any():
                continue
            ok[:, 0] &= u[:, 0] >= -0.15
            ok[:, -1] &= u[:, -1] <= 1.15
            if len(E) > 1:
                ok[:, :-1] &= ~((u[:, :-1] > 1) & (((p[:, None] - B[None, :-1]) * E[None, 1:]).sum(2) >= 0))
                ok[:, 1:] &= ~((u[:, 1:] < 0) & ((q[:, 1:] * E[None, :-1]).sum(2) <= 0))
            y = Y[:-1] + (Y[1:] - Y[:-1]) * c
            last = -1, 0.0
            for m, i in zip(*np.nonzero(ok)):
                h = float(y[m, i])
                if last[0] == m and abs(h - last[1]) < 2.0:                             # (a ramp that goes round over itself has two)
                    continue
                last = m, h
                out[m].append((h, k, int(i), float(v[m, i]), float(w[m, i]), float(c[m, i])))
        return out


def way(p, G, tops, lvl):
    """What a street lies on at each of its points: (heights, which deck or -1; -2 where there is nothing for it), the way with the least up and down."""
    n = len(p)
    g = G.at(p)
    cand, cost0 = [], []
    lat = [{q[1]: q[3] for q in ts} for ts in tops]
    straight = lambda k, i: any(0 <= j < n and k in lat[j] and abs(lat[j][k] - lat[i][k]) < 2.4 and k in lat[(i + j) // 2] for j in (i - 7, i + 7))
    for i in range(n):
        c = [(float(g[i]), -1, 0, 0.0, 0.0, 0.0)] + sorted(tops[i])
        c = [q for q in c if not any(0.02 < r[0] - q[0] < UP for r in c)]    # (a car is lifted onto what is less than that over it)
        L = lvl[i]
        k = []
        for q in c:
            if q[1] < 0:                                   # (the ground: not for a street on a bridge, unless there is none)
                k.append(0.0 if L is None or L <= 0 else (1.2 if len(c) > 1 else 0.3))
            else:
                dam = tops_dam(q)
                k.append((3.0 if L < 0 else 0.0 if L > 0 or dam else 0.02 if straight(q[1], i) else 0.12) if L is not None else 0.0 if dam else 0.02)
        cand.append(c), cost0.append(np.array(k))
    BACK, K = 14, max(len(c) for c in cand)
    H, B, P = np.full((n, K), 1e6), np.full((n, K), 1e9), np.full((n, K), 1e9)
    for i, c in enumerate(cand):
        H[i, :len(c)], P[i, :len(c)] = [q[0] for q in c], cost0[i]
    came = np.zeros((n, K, 2), int) - 1
    B[0] = P[0]
    gap = np.arange(BACK, 0, -1)[:, None]
    for i in range(1, n):                                  # (from any of the 14 metres behind: a hole costs its length, a step four for each metre)
        a = max(0, i - BACK)
        e = gap[a - i:]
        c = B[a:i, :, None] + 4.0 * np.maximum(0, np.abs(H[a:i, :, None] - H[i][None, None]) - (0.11 * e + 0.04)[..., None]) + 0.45 * (e - 1)[..., None]
        c = c.reshape(-1, K)
        m = c.argmin(0)
        B[i] = c[m, np.arange(K)] + P[i]
        came[i, :, 0], came[i, :, 1] = a + m // K, m % K
    out = [None] * n
    i, k = n - 1, int(B[-1].argmin())
    while i >= 0:
        out[i] = cand[i][k]
        i, k = came[i, k]
    has = [i for i in range(n) if out[i] is not None]
    Y = np.interp(np.arange(n), has, [out[i][0] for i in has])
    return Y, out, float(B[-1].min())


DAMS, KEPT = set(), {}


def tops_dam(q):
    return q[1] in DAMS


def streets(D, G, links=None):
    """[(link, points a metre apart, level at each: its own, None past its ends)] of every street that touches a bridge."""
    import common as C
    import ends
    links = links or pickle.load(open(C.work('links.pkl'), 'rb'))
    use = [i for i, q in enumerate(links) if not q['foot'] and len(q['pts']) > 1]
    L = [shapely.LineString(np.asarray(links[i]['pts'])[:, :2]) for i in use]
    T = shapely.STRtree(L)
    S = shapely.STRtree([r.buffer(1.0) for r in ribbons([d for d in D if not d.get('foot')])])
    H, up = shapely.STRtree([shapely.Point(np.asarray(links[i]['pts'])[e, :2]) for i in use for e in (0, -1)]), [links[i]['lvl'] for i in use for e in (0, -1)]
    decks = Tops(D)

    def free(q, P, e):
        """Whether to go on past this end: not where a bridge goes on in another street, nor where it ends up in the air."""
        if q['lvl'] < 1:
            return True
        if sum(up[j] > 0 for j in H.query(shapely.Point(P[e]).buffer(0.3), predicate='intersects')) > 1:
            return False
        top = [t[0] for t in decks.at((P[e] + (P[1 if e == 0 else -2] - P[e]) * min(1, 1.5 / max(np.hypot(*(P[1 if e == 0 else -2] - P[e])), 0.1)))[None])[0]]
        return not top or min(abs(t - float(G.at(P[e][None])[0])) for t in top) < 2.6 or any(abs(t - h[0]) < 1 for t in top for h in decks.at((P[e] + (P[e] - P[1 if e == 0 else -2]) / max(np.hypot(*(P[e] - P[1 if e == 0 else -2])), 0.1) * 3)[None])[0])
    out = []
    for i, g in zip(use, L):
        if not len(S.query(g, predicate='intersects')) or g.length < 1.5:
            continue
        P = shapely.get_coordinates(g)
        a, b = [ends.onward(P, e, L, T, REACH)[1:] if free(links[i], P, e) else P[:0] for e in (0, -1)]
        Q = np.r_[a[::-1], P, b]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        keep = np.r_[True, np.diff(s) > 1e-6]
        Q, s = Q[keep], s[keep]
        s0 = float(np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[a[::-1], P[:1]], axis=0).T))][-1]) if len(a) else 0.0
        t = np.linspace(0, s[-1], max(4, int(round(s[-1] / STEP))) + 1)
        p = np.c_[np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])]
        lvl = [links[i]['lvl'] if s0 - 0.01 <= v <= s0 + g.length + 0.01 else None for v in t]
        out.append((i, p, lvl))
    return links, out


def smooth(k, L, G, T):
    """[(link, points, width, level, heights, what it lies on)] of every street, on the decks as they are now."""
    links, lines = L
    g = [G.at(p) for _, p, _ in lines]
    out = []
    for (i, p, lvl), h in zip(lines, g):
        tops = T.at(p)
        if any(tops):
            key = i, hash(repr(tops)), tuple(sorted(DAMS & {q[1] for t in tops for q in t}))
            if KEPT.get(i, (0,))[0] != key:
                KEPT[i] = key, way(p, G, tops, lvl)
            Y, on, _ = KEPT[i][1]
            out.append(dict(i=i, p=p, w=float(links[i]['w']), lvl=lvl, Y=Y, on=on, tops=tops, g=h, name=f"{links[i]['name']} {links[i]['lvl']}", at=k))
    return out


def along(d):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
    t = np.gradient(d['P'], axis=0)
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    return s, np.c_[-t[:, 1], t[:, 0]]


def level(D, roads, G, least=0.12):
    """Where a street goes from one deck onto another that is higher or lower there: the smaller of the two eased to the other's height, over 22 m for each metre."""
    size = [2 * float(np.hypot(*np.diff(d['P'], axis=0).T) @ d['W'][1:]) for d in D]
    want = {}
    for r in roads:
        last = None
        for m, q in enumerate(r['on']):
            if q is None:
                continue
            if last is not None and q[1] != last[1][1] and m - last[0] < 13:
                a, b = last[1], q
                far = 0.05 * (m - last[0])                 # (what a slope would do in between)
                dy = b[0] - a[0]
                if abs(dy) > least + far and abs(dy) < 2.4:
                    if a[1] >= 0 and b[1] >= 0:
                        k, x, v = (b[1], b, -dy) if size[b[1]] < size[a[1]] else (a[1], a, dy)
                    else:                                  # (an end over its street: the deck's end down or up to the ground)
                        k, x, v = (a[1], a, dy) if a[1] >= 0 else (b[1], b, -dy)
                    s = np.r_[0, np.cumsum(np.hypot(*np.diff(D[k]['P'], axis=0).T))]
                    at = s[x[2]] + (s[x[2] + 1] - s[x[2]]) * x[5]
                    if x[1] == k and (min(a[1], b[1]) >= 0 or min(at, s[-1] - at) < 8):
                        want.setdefault(k, []).append((at, v))
            last = m, q
    n = 0
    for k, w in want.items():
        d = D[k]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
        add = np.zeros(len(s))
        for at, v in w:
            soft = max(16.0, abs(v) * 22)
            e = v * np.clip(1 - np.abs(s - at) / soft, 0, 1)
            add = np.where(np.abs(e) > np.abs(add), e, add)
        d['Y'] = d['Y'] + add
        n += 1
    return n


def under(tops, g, y):
    """The height a car of height y stands on there, and the deck (None: the ground)."""
    best = (g, None)
    for t in tops:
        if best[0] < t[0] < y + UP or (best[1] is None and best[0] >= y + UP and t[0] < y + UP):
            best = t[0], t
    return best


def plates(D, roads, G, T, least=0.15):
    """A street's holes between two decks (or a deck and the ground) closed: a piece as wide as the street. And a seam beside its middle that a lane runs along."""
    new, done = [], []

    def put(p, y, w, n, wall):
        c = shapely.LineString(p).buffer(w * 0.7)
        for g, q in done:
            if g.intersection(c).area > 0.75 * min(g.area, c.area) and abs(np.median(y) - q) < 0.8:
                return
        done.append((c, float(np.median(y))))
        new.append(dict(P=p, Y=y - 0.02, W=np.full(len(p), w), rs=np.full(len(p), 3), foot=False, cut=[True, True], plate=1,
                        q={'k': 1, 'land': 1, 'n': n, 'b': 'girder', **({'wall': 1} if wall else {})}))
    for r in roads:
        p, Y, on = r['p'], r['Y'], r['on']
        e = np.flatnonzero(np.diff(np.r_[0, np.array([q is None for q in on]).astype(int), 0]))
        for a, b in zip(e[::2], e[1::2]):
            i = np.arange(a, b)
            if a < 1 or b >= len(p) or not any(r['lvl'][m] is not None for m in range(max(0, a - 1), min(len(p), b + 1))):
                continue
            deep = max(abs(Y[m] - under(r['tops'][m], r['g'][m], Y[m])[0]) for m in i)
            if deep < least or on[a - 1][1] < 0 and on[b][1] < 0 or abs(Y[b] - Y[a - 1]) > 0.16 * (b - a + 2):
                continue
            j = np.arange(max(0, a - 3), min(len(p), b + 3))
            dam = all(q[1] < 0 or D[q[1]]['q'].get('wall') for q in (on[a - 1], on[b])) or deep < 1.6
            put(p[j], Y[j], np.clip(r['w'] / 2 + 0.3, 2.2, 6), r['name'].rsplit(' ', 1)[0], dam)
        # (beside the middle: a hole with a deck again right behind it)
        t = np.gradient(p, axis=0)
        n = np.c_[-t[:, 1], t[:, 0]] / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        half = max(0.0, r['w'] / 2 - 1.4)
        deck = np.array([q is not None and q[1] >= 0 for q in on])
        for sg in (1, -1):
            for o in np.arange(0.8, half + 0.1, 0.8):
                q = p + n * sg * o
                got, g = T.at(q), G.at(q)
                h = np.array([under(got[m], g[m], Y[m])[0] for m in range(len(p))])
                bad = deck & (h < Y - 0.35)
                if not bad.any():
                    continue
                back = np.zeros(len(p), bool)
                for more in (0.8, 1.6, 2.4):
                    q2 = q + n * sg * more
                    got2, g2 = T.at(q2), G.at(q2)
                    back |= np.array([abs(under(got2[m], g2[m], Y[m])[0] - Y[m]) < 0.35 for m in range(len(p))])
                bad &= back
                f = np.flatnonzero(np.diff(np.r_[0, bad.astype(int), 0]))
                for a, b in zip(f[::2], f[1::2]):
                    if b - a < 2 or not any(r['lvl'][m] is not None for m in range(a, b)):
                        continue
                    j = np.arange(max(0, a - 2), min(len(p), b + 2))
                    put(q[j] + n[j] * sg * 0.6, Y[j], 1.7, r['name'].rsplit(' ', 1)[0], bool(D[on[a][1]]['q'].get('wall')))
    T = Tops(D + new)
    for k, d in enumerate(new):
        railed(d, len(D) + k, T, G)
    return new


def railed(d, k, T, G):
    """A piece's own railings: where nothing lies beside it."""
    s, n = along(d)
    for bit, sg in ((1, 1), (2, -1)):
        for out in (0.5, 1.4):
            q = d['P'] + n * (sg * (d['W'] + out))[:, None]
            got, g = [[t for t in ts if t[1] != k] for ts in T.at(q)], G.at(q)
            on = np.array([abs(under(got[m], g[m], d['Y'][m])[0] - d['Y'][m]) < 0.8 for m in range(len(q))])
            d['rs'] = np.where(on, d['rs'] & ~bit, d['rs'])


def clear(D, roads, G, T):
    """Railings and parapets that stand across a street, or in it, off; where a street runs along a bridge's edge the bridge is that much wider."""
    off, wide = {}, {}
    for r in roads:
        p, Y, on = r['p'], r['Y'], r['on']
        t = np.gradient(p, axis=0)
        n = np.c_[-t[:, 1], t[:, 0]] / np.maximum(np.hypot(*t.T), 1e-9)[:, None]
        half = max(0.0, r['w'] / 2 - 1.3)
        here = [{q[1] for q in r['tops'][m] if abs(q[0] - Y[m]) < 0.7} for m in range(len(p))]
        for o in sorted({0.0, 1.0, -1.0, min(half, 1.9), -min(half, 1.9)}):
            q = p + n * o
            got, g = T.at(q), G.at(q)
            for m in range(len(p)):
                if r['lvl'][m] is None and not any(r['lvl'][max(0, m - 25):m + 26]):
                    pass
                h, c = under(got[m], g[m], Y[m])
                if c is None:
                    continue
                y, k, i, lat, hw, f = c
                d = D[k]
                bit = 1 if lat > 0 else 2
                need = abs(lat) + 1.25 - hw
                if need <= 0 or not (int(d['rs'][i]) & int(d['rs'][i + 1]) & bit):
                    continue
                a, b = max(0, m - 9), min(len(p), m + 10)
                leaves = any(k not in here[j] for j in range(a, b))
                if leaves:
                    off.setdefault(k, set()).update({(i, bit), (i + 1, bit)})
                elif need < 1.6:
                    s = wide.setdefault((k, bit), np.zeros(len(d['P'])))
                    s[i], s[i + 1] = max(s[i], need), max(s[i + 1], need)
    for (k, bit), need in wide.items():
        d = D[k]
        s, n = along(d)
        e = np.zeros(len(s))
        for i in np.flatnonzero(need):
            e = np.maximum(e, need[i] * np.clip(1 - np.maximum(0, np.abs(s - s[i]) - 2) / 14, 0, 1))
        d['P'] = d['P'] + n * (e / 2 * (1 if bit == 1 else -1))[:, None]
        d['W'] = d['W'] + e / 2
    for k, w in off.items():
        rs = np.array(D[k]['rs'])
        for i, bit in w:
            rs[i] &= ~bit
        D[k]['rs'] = rs
    return sum(len(v) for v in off.values()), len(wide)


def opened(D, roads, G):
    """A dam that a street runs through under is a bridge there."""
    cut = {}
    for r in roads:
        for m, y in enumerate(r['Y']):
            if r['lvl'][m] is None and not any(v is not None for v in r['lvl'][max(0, m - 20):m + 21]):
                continue
            for q in r['tops'][m]:
                if D[q[1]]['q'].get('wall') and q[0] > y + UP + 0.4:
                    s = np.r_[0, np.cumsum(np.hypot(*np.diff(D[q[1]]['P'], axis=0).T))]
                    at = s[q[2]] + (s[q[2] + 1] - s[q[2]]) * q[5]
                    u = np.gradient(r['p'], axis=0)[m]
                    v = D[q[1]]['P'][q[2] + 1] - D[q[1]]['P'][q[2]]
                    c = abs(float(u @ v)) / max(1e-9, np.hypot(*u) * np.hypot(*v))
                    cut.setdefault(q[1], []).append((at, r['w'] / 2 / max(0.35, max(0.0, 1 - c * c) ** 0.5) + 1.2))
    out = []
    for k, d in enumerate(D):
        if k not in cut:
            out.append(d)
            continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(d['P'], axis=0).T))]
        t = np.unique(np.round(np.r_[s, *[np.clip([a - w, a + w], 0, s[-1]) for a, w in cut[k]]], 2))
        t = t[np.r_[True, np.diff(t) > 0.6]]
        t[-1] = s[-1]
        i = np.clip(np.searchsorted(s, t, side='right') - 1, 0, len(s) - 2)
        d = {**d, 'P': np.c_[np.interp(t, s, d['P'][:, 0]), np.interp(t, s, d['P'][:, 1])], 'Y': np.interp(t, s, d['Y']), 'W': np.interp(t, s, d['W']), 'rs': d['rs'][i] & d['rs'][i + 1]}
        mid = (t[1:] + t[:-1]) / 2
        free = np.array([any(abs(v - a) < w for a, w in cut[k]) for v in mid])
        e = [0, *(np.flatnonzero(np.diff(free.astype(int))) + 1).tolist(), len(t) - 1]
        for a, b in zip(e, e[1:]):
            q = {n: v for n, v in d['q'].items() if n != 'wall'} if free[a] else d['q']
            rs = d['rs'][a:b + 1]
            was = d.get('cut') or [False, False]
            out.append({**d, **{n: d[n][a:b + 1] for n in ('P', 'Y', 'W')}, 'rs': rs, 'q': q, 'cut': [a > 0 or was[0], b < len(t) - 1 or was[1]]})
    return out, len(cut)


# pieces nobody measured right: ([x, z, height or heights from left to right] along it, half width, what it is, a box (x0, z0, x1, z1) whose other pieces it takes the place of)
# (Ziepniekkalna iela's ramp leaves a climbing bridge at its side, and the piece between that and the ground was as steep as a stair: up with the bridge to where a car's wheels are off it, over a round crest and down at 7 %)
BY_HAND = [([(2115.1, 5606.0, 11.9), (2115.5, 5608.6, 12.14), (2115.7, 5611.0, 12.31), (2115.95, 5614.0, 12.42), (2116.2, 5617.0, 12.38), (2116.4, 5620.0, 12.22), (2116.45, 5624.0, 11.92),
             (2116.1, 5628.0, 11.6), (2115.1, 5632.0, 11.3), (2114.0, 5635.5, 11.07)], 2.8, {'land': 1, 'wall': 1}, None),
           # (the forecourt by Eksporta iela, level over the brook's mouth with a railing to the water: the scan had it as a hole, 1 to 7 m down between two pieces)
           ([(-66.0, -673.4, 4.33, 4.33, 4.33), (-66.0, -669.0, 4.32, 4.32, 4.31), (-66.1, -660.0, 4.36, 4.37, 4.38), (-66.3, -655.0, 4.36, 4.43, 4.47), (-66.4, -650.0, 4.28, 4.45, 4.51),
             (-66.5, -646.5, 4.02, 4.22, 4.46), (-66.5, -645.0, 4.0, 4.15, 4.46)], 4.2, {'w': 1}, (-72, -676, -56, -643))]


def by_hand(D, G):
    """Those pieces in place of the ones plates() laid there."""
    for pts, w, what, off in BY_HAND:
        P = np.array(pts, float)
        way = shapely.LineString(P[:, :2]).buffer(3)
        D = [d for d in D if not (d.get('plate') and shapely.contains_xy(way, *d['P'].T).mean() > 0.6) and not (off and shapely.contains_xy(shapely.box(*off), *d['P'].T).all())]
        D.append(dict(P=P[:, :2], Y=P[:, 2 + (P.shape[1] - 2) // 2].copy(), W=np.full(len(P), w), rs=np.full(len(P), 3), foot=False, cut=[True, True], plate=1, q={'k': 1, 'n': '', 'b': 'girder', **what}))
        railed(D[-1], len(D) - 1, Tops(D), G)
    return D


def mend(D, G, say=print):
    """D: the decks of ends.py, cut side by side. Back come the decks and the streets' ways (for the piers)."""
    global DAMS
    import ends
    D = [ends.dense(d, 3.0) if len(d['P']) > 1 else d for d in D]
    L = streets(D, G)
    dams = lambda: {k for k, d in enumerate(D) if d['q'].get('wall')}
    did = []
    for turn in range(4):
        DAMS = dams()
        a = level(D, smooth(turn, L, G, Tops(D)), G)
        did.append(a)
    DAMS = dams()
    D, n = opened(D, smooth(4, L, G, Tops(D)), G)
    for turn in range(2):
        DAMS = dams()
        T = Tops(D)
        new = plates(D, smooth(5, L, G, T), G, T)
        did.append(len(new))
        D += new
    D = by_hand(D, G)
    DAMS = dams()
    rails = []
    for turn in range(2):
        T = Tops(D)
        roads = smooth(6, L, G, T)
        rails.append(clear(D, roads, G, T))
    T = Tops(D)
    roads = smooth(7, L, G, T)
    say('through:', did[:4], 'decks eased to another they are driven on from,', n, 'dams opened over a street,', did[4:], 'pieces laid in holes,', rails, 'stations without a railing across a street and edges moved out')
    return [ends.spare(d) for d in D], roads


def main():
    import json
    import common as C
    import ground as U
    f = os.environ.get('V') or f'{C.OUT}/vectors.json'
    D = [dict(P=np.array([p[:2] for p in d['pts']]), Y=np.array([p[2] for p in d['pts']]), W=np.array(d.get('ws') or [d['hw']] * len(d['pts'])), rs=np.array(d['rs']), q=d, foot=max(d.get('ws') or [d['hw']]) < 1.6, pr=d.get('pr') or []) for d in json.load(open(f))['decks']]
    G = U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r'))
    look(D, G)


def faults(D, G, L=None):
    """What is left: [(what, how much, where, whose)]."""
    global DAMS
    DAMS = {k for k, d in enumerate(D) if d['q'].get('wall')}
    links, L = L or streets(D, G)
    T = Tops(D)
    rows = []
    for i, p, lvl in L:
        tops = T.at(p)
        if not any(tops):
            continue
        Y, on, cost = way(p, G, tops, lvl)
        own = np.array([v is not None for v in lvl])
        g = G.at(p)
        q = links[i]
        what = f"{q['type']} {q['name']} {q['lvl']}"
        for m in np.flatnonzero(own):
            here = [g[m]] + [t[0] for t in tops[m]]
            under_ = [h for h in here if h < Y[m] + UP]
            s = max(under_) if under_ else -99
            if on[m] is None:
                rows.append(('hole', abs(s - Y[m]), p[m], what))
            elif s - Y[m] > 0.25:
                rows.append(('over', s - Y[m], p[m], what))
            if m and abs(Y[m] - Y[m - 1]) > 0.3:
                rows.append(('step', abs(Y[m] - Y[m - 1]), p[m], what))
            low = min([h for h in here if h > Y[m] + UP], default=99) - Y[m]
            if low < 2.7:
                rows.append(('low', low, p[m], what))
    seen = []
    for k, v, p, w in rows:
        c = next((c for c in seen if c[0] == k and np.hypot(*(c[2] - p)) < 12), None)
        if c:
            c[1] = max(c[1], v)
            c[4] += 1
        else:
            seen.append([k, v, p, w, 1])
    return seen, len(L)


def look(D, G, say=print):
    seen, n = faults(D, G)
    for c in sorted(seen, key=lambda c: (c[0], -c[1])):
        say(f'{c[0]} {c[1]:.2f} at ({c[2][0]:.0f}, {c[2][1]:.0f}) x{c[4]} {c[3]}')
    say(n, 'streets,', len(seen), 'places')


if __name__ == '__main__':
    main()
