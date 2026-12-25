"""Where Riga's bridges are and how high they stand over the ground, for the tools that lay, plant and paint what is under them.

    import under; U = under.Under(); u = U.look(x0, z0, n, r)     -> None where no bridge is, else a raster of n x n cells of r metres:
        u.und     under a bridge's slab (not a dam: a deck with `wall`, src/world/riga/damwall.js, which stands on the ground)
        u.dam     under a street on a dam
        u.top     the height of the lowest deck over the cell, u.clear that less the ground (99 where there is none)
        u.deep    metres in from the bridges' edge (two carriageways a hand's breadth apart are one bridge)

The decks are the game's own (public/data/riga/vectors.json), as src/world/decks.js draws them. What stood in the net before tools/riga/ends.py drew them out is shorter.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
import shapely
import shapely.ops
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import ground as U  # noqa: E402

SLAB = 0.7                                                  # (src/world/decks.js: the slab over land)
LOW = 0.8                                                   # a deck this near the ground lies on it: nothing to see below


def sides(P, W, out=0.0):
    """The deck's two edges, station by station."""
    a, b = P[np.maximum(np.arange(len(P)) - 1, 0)], P[np.minimum(np.arange(len(P)) + 1, len(P) - 1)]
    d = b - a
    n = np.c_[-d[:, 1], d[:, 0]] / np.maximum(np.hypot(*d.T), 1e-9)[:, None]
    return P + n * (W + out)[:, None], P - n * (W + out)[:, None]


class Deck:
    def __init__(self, i, d):
        p = np.array([q[:2] for q in d['pts']], float)
        h = np.array([np.mean(q[2:]) for q in d['pts']], float)
        w = np.array(d.get('ws') or [d['hw']] * len(p), float)
        # (stations no further apart than 6 m: a slope's height changes along a piece)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        t = np.unique(np.r_[s, np.linspace(0, s[-1], max(2, int(s[-1] / 6) + 1))])
        self.P = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
        self.H, self.W = np.interp(t, s, h), np.interp(t, s, w)
        self.i, self.d, self.wall, self.water, self.name = i, d, bool(d.get('wall')), bool(d.get('w')), d.get('n') or ''
        self.L, self.R = sides(self.P, self.W)
        self.g = shapely.make_valid(shapely.Polygon(np.r_[self.L, self.R[::-1]]))


def railway():
    """The railway's own bridges (rails.json `b`, drawn by src/world/hel/rails.js: a track's slab of 2.3 m to each side), as decks."""
    f = os.path.join(C.OUT, 'rails.json')
    if not os.path.exists(f):
        return []
    R, out = json.load(open(f)), []
    for i, a, b, _, _, *y in R['b']:
        t = R['t'][i]
        p = np.cumsum(np.array(t[1:], float).reshape(-1, 2), axis=0) / 10
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        q = np.unique(np.r_[a / 10, s[(s > a / 10) & (s < b / 10)], b / 10, np.linspace(a / 10, b / 10, len(y))])
        h = np.interp(q, np.linspace(a / 10, b / 10, len(y)), np.array(y, float) / 100)
        out.append(dict(pts=[[float(np.interp(k, s, p[:, 0])), float(np.interp(k, s, p[:, 1])), float(v)] for k, v in zip(q, h)], hw=2.3 if t[0] & 15 < 4 else 1.9, n='the railway'))
    return out


class Under:
    def __init__(self, ground=None, rails=True):
        v = json.load(open(os.path.join(C.OUT, 'vectors.json')))
        self.decks = [Deck(i, d) for i, d in enumerate(v['decks'] + (railway() if rails else [])) if len(d['pts']) > 1]
        self.tree = shapely.STRtree([d.g for d in self.decks])
        self.G = ground or U.Ground(np.load(f'{U.WORK}/ground.npy', mmap_mode='r'))

    def at(self, shape):
        return [self.decks[i] for i in np.sort(self.tree.query(shape, predicate='intersects'))]

    def whole(self):
        """Each deck with those that lie against it at the same height: many a bridge is two or three decks side by side, and a deck's own edge may be the middle of a lane."""
        out = []
        for d in self.decks:
            g = [d.g]
            for i in self.tree.query(d.g, predicate='dwithin', distance=0.9):
                e = self.decks[i]
                if e is d:
                    continue
                a, _ = shapely.shortest_line(d.g, e.g).coords if not d.g.intersects(e.g) else [shapely.intersection(d.g, e.g).representative_point().coords[0]] * 2
                if abs(d.H[np.argmin(np.hypot(*(d.P - a).T))] - e.H[np.argmin(np.hypot(*(e.P - a).T))]) < 1.2:
                    g.append(e.g)
            out.append(d.g if len(g) == 1 else shapely.union_all([q.buffer(0.5, join_style='mitre') for q in g]).buffer(-0.5, join_style='mitre'))
        return out

    def squares(self, track=False):
        """The map squares with a bridge or a dam in them (not the race track's own five)."""
        own = {'12_-3', '12_-2', '13_-3', '13_-2', '13_-1'}
        q = {(sx, sz) for d in self.decks for sx in range(math.floor((d.g.bounds[0] - 2 - C.G0) / C.S), math.floor((d.g.bounds[2] + 2 - C.G0) / C.S) + 1)
             for sz in range(math.floor((d.g.bounds[1] - 2 - C.G0) / C.S), math.floor((d.g.bounds[3] + 2 - C.G0) / C.S) + 1) if C.box(sx, sz, 2).intersects(d.g)}
        return sorted(k for k in q & set(C.squares()) if track or f'{k[0]}_{k[1]}' not in own)

    def tails(self):
        """A bridge reaches some metres past what OpenStreetMap calls it: the last bit of the street that goes up onto it would be painted on the ground under
        its end. Those bits (a road's end that lies under the very bridge it goes onto): (its line, its width) and as shapes. After ends.py.
        Once `underdecks.py roads` has made pieces of their own of them (e 1, end 1) they are told by that."""
        if hasattr(self, '_tails'):
            return self._tails
        R = [r for r in json.load(open(os.path.join(C.OUT, 'vectors.json')))['roads'] if len(r['pts']) > 1]
        up = [r['pts'][k][:2] for r in R if r.get('e') for k in (0, -1)]
        self.lines, self._tails, self.of = [], [], []
        L, own = [shapely.LineString([p[:2] for p in r['pts']]) for r in R], {}
        for k, r in enumerate(R):
            if r.get('end'):
                own[k] = L[k]
                self.lines.append((L[k], r['w']))
                self.of.append((r['pts'], 0))
        ends, done, i = shapely.STRtree([shapely.Point(r['pts'][k][:2]) for r in R for k in (0, -1)]), set(), 0
        while i < len(up):                                    # (a short piece that lies on the bridge whole hands on to the next)
            for j in ends.query(shapely.Point(up[i]), predicate='dwithin', distance=1.2):
                k, way = j // 2, 1 if j % 2 == 0 else -1
                if R[k].get('e') or (k, way) in done:
                    continue
                done.add((k, way))
                g, s, last = L[k], 0.0, 0.0
                while s < min(g.length + 0.5, 40):
                    q = g.interpolate(s if way > 0 else g.length - s)
                    o = self.over(q.x, q.y)
                    if o and o[0] - o[1] >= 1.2:
                        last = min(s, g.length)
                    elif s - last > 2.5:                       # (a small hole where two decks meet is not the bridge's end)
                        break
                    s += 0.5
                if last >= 1:
                    l = shapely.ops.substring(g, 0, last) if way > 0 else shapely.ops.substring(g, g.length - last, g.length)
                    own[k] = l if k not in own else shapely.union_all([own[k], l])
                    self.lines.append((l, R[k]['w']))
                    self.of.append((R[k]['pts'], way))
                    if last > g.length - 0.6:
                        up.append(R[k]['pts'][-1 if way > 0 else 0][:2])
            i += 1
        # (a street that goes through below keeps its tarmac)
        self.below = low = [shapely.difference(L[k], own[k].buffer(0.1)) if k in own else L[k] for k in range(len(R))]
        self.R, self.btree = R, shapely.STRtree(low)
        tree = self.btree
        for l, w in self.lines:
            g, off = shapely.intersection(l.buffer(w / 2 + 3.5, cap_style='flat'), shapely.union_all([d.g for d in self.at(l) if not d.wall])), []
            for k in tree.query(g, predicate='intersects'):
                if R[k].get('e'):
                    continue
                part = shapely.intersection(low[k], g)
                q = part.interpolate(0.5, normalized=True) if part.geom_type == 'LineString' and part.length > 0.5 else part.representative_point() if part.length > 0.5 else None
                o = q and self.over(q.x, q.y)
                if o and o[0] - o[1] > 2.2:
                    off.append(shapely.intersection(L[k], g.buffer(8)).buffer(R[k]['w'] / 2 + 1.5, cap_style='flat'))
            self._tails.append(shapely.difference(g, shapely.union_all(off)) if off else g)
        return self._tails

    def bare(self, least=1.5, side=4.5):
        """Where a carriageway in street.pkl is the bridge's own: street.py follows the tarmac in the air photo, and the photo has the bridge there. Under the spans, more
        than `side` m from any street below. For its carriageways ('drive') alone: a car park under a bridge is OpenStreetMap's."""
        if not hasattr(self, '_bare'):
            self.tails()
            q = []
            for d in self.decks:
                if d.wall:
                    continue
                ok = d.H - np.max([self.G.at(p) for p in (d.P, d.L, d.R)], axis=0) >= least
                q += [shapely.make_valid(shapely.Polygon([d.L[k], d.L[k + 1], d.R[k + 1], d.R[k]])) for k in range(len(d.P) - 1) if ok[k] and ok[k + 1]]
            self._bare = []
            for g in shapely.get_parts(shapely.union_all(q).buffer(0.05)):
                k = [i for i in self.btree.query(g, predicate='dwithin', distance=20) if not self.R[i].get('e') and not self.R[i].get('end')]
                self._bare += [p for p in shapely.get_parts(shapely.difference(g, shapely.union_all([self.below[i].buffer(self.R[i]['w'] / 2 + side) for i in k]))) if p.area > 4]
        return self._bare

    def feet(self, out=6.0, into=3.0):
        """Where a street goes on and off a bridge or a dam at the ground's own height: (the ground `out` m before to `into` m past the deck's end over its width, the end's direction).
        street.py's carriageway stops there, so its edge lies across the lanes: no kerb."""
        q = []
        for d in self.decks:
            for a, b in ((0, 1), (-1, -2)):
                if d.W[a] < 2 or abs(d.H[a] - float(np.ravel(self.G.at(d.P[a]))[0])) > 0.6:
                    continue
                v = (d.P[b] - d.P[a]) / max(float(np.hypot(*(d.P[b] - d.P[a]))), 1e-6)
                q.append((shapely.Polygon([d.L[a] - v * out, d.R[a] - v * out, d.R[a] + v * into, d.L[a] + v * into]), v))
        return q

    def low(self, least=2.2):
        """Where no street goes on below: the dams whole, and of the spans the pieces less than `least` m over the ground. As decks: pts, hw."""
        out = []
        for d in self.decks:
            C_ = (d.P, d.L, d.R)
            g = np.max([self.G.at(q) for q in C_], axis=0)
            shut = np.ones(len(d.P), bool) if d.wall else d.H - g < least
            for k in range(len(d.P) - 1):
                if shut[k] or shut[k + 1]:
                    out.append(dict(pts=[[round(float(v), 2) for v in d.P[k + j]] for j in (0, 1)], hw=round(float(max(d.W[k], d.W[k + 1])), 2)))
        self.tails()
        return out + [dict(pts=[list(p) for p in l.coords], hw=w / 2 + 3.5) for l, w in self.lines]

    def over(self, x, z):
        """The lowest bridge (no dam) over a point: (its height there, the ground's, the deck, metres in from its edge) or None."""
        p, best = shapely.Point(x, z), None
        for i in self.tree.query(p, predicate='within'):
            d = self.decks[i]
            if d.wall:
                continue
            j = min(max(int(np.argmin(np.hypot(*(d.P - (x, z)).T))), 1), len(d.P) - 1)
            a, b = d.P[j - 1], d.P[j]
            t = np.clip(((x, z) - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1)
            h = d.H[j - 1] + (d.H[j] - d.H[j - 1]) * t
            if best is None or h < best[0]:
                best = h, d
        return best and (float(best[0]), float(self.G.at((x, z))[0]), best[1], float(shapely.boundary(best[1].g).distance(p)))

    def look(self, x0, z0, n, r, out=0.0):
        """The raster (see the top); `out` metres more to every side."""
        near = self.at(shapely.box(x0 - out, z0 - out, x0 + n * r + out, z0 + n * r + out))
        if not near:
            return None
        u = type('UnderLook', (), {})()
        u.near = near
        top = np.full((n, n), 1e4, 'float32')
        dam = np.zeros((n, n), 'uint8')
        for d in near:
            L, R = sides(d.P, d.W, out)
            for k in range(len(d.P) - 1):
                q = np.array([L[k], L[k + 1], R[k + 1], R[k]])
                c = np.round(((q - (x0, z0)) / r - 0.5) * 256).astype('int64')
                lo, hi = np.maximum(c.min(0) // 256 - 1, 0), np.minimum(c.max(0) // 256 + 2, n)
                if (hi <= lo).any():
                    continue
                m = np.zeros((hi[1] - lo[1], hi[0] - lo[0]), 'uint8')
                cv2.fillConvexPoly(m, cv2.convexHull((c - lo * 256).astype('int32')), 1, cv2.LINE_8, 8)
                s = slice(lo[1], hi[1]), slice(lo[0], hi[0])
                if d.wall:
                    dam[s] |= m
                else:
                    top[s] = np.where((m > 0) & (top[s] > (d.H[k] + d.H[k + 1]) / 2), (d.H[k] + d.H[k + 1]) / 2, top[s])
        u.dam, u.top = dam > 0, top
        u.und = top < 9e3
        y, x = np.nonzero(u.und)
        u.clear = np.full((n, n), 99, 'float32')
        u.clear[y, x] = top[y, x] - self.G.at(np.c_[x0 + (x + 0.5) * r, z0 + (y + 0.5) * r])
        # (two carriageways with a gap of up to 1.6 m between them: the light does not come down there)
        k = max(1, int(round(0.8 / r))) * 2 + 1
        whole = cv2.morphologyEx((u.und | u.dam).astype('uint8'), cv2.MORPH_CLOSE, np.ones((k, k), 'uint8'))
        u.deep = (distance_transform_edt(whole) * r).astype('float32')
        return u
