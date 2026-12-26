"""Riga's trams and trains as they drive: which tracks each line runs over, and a timetable in which no two meet on one track.

    python3 -I tools/riga/lines.py fetch         (a minute; OpenStreetMap's routes into RIGA_SRC/osm/routes.json, ODbL, never in the repository)
    python3 -I tools/riga/lines.py ways          (some 40 s; after rails.py: RIGA_SRC/work/lines-ways.json; pip install numpy scipy pyproj)
    python3 -I tools/riga/lines.py apart, ways, gaps, ways       (once after rails.py: two tracks far enough apart for two trams, and no gap in any)
    node tools/riga/lines-heights.mjs            (20 s: the height of every track there, from the map a car drives on)
    python3 -I tools/riga/lines.py times         (a minute: public/data/riga/lines.json)
    python3 -I tools/riga/lines.py clear         (at once; again after platforms.py: what stands still on those tracks out of platforms.json)
    node tools/riga/lines-test.mjs               (half a minute: no two within reach of one another in any second of the round)

A line's way is OpenStreetMap's, laid onto the tracks as they are drawn (rails.json), so a wheel is on its rail; at each end it goes on round the loop by the tracks
that are there, and is one closed round. Where that leaves the map (Milgravis, Kengarags) nothing of it is seen. All rounds take a whole number of
HEADWAY seconds, so the whole net repeats itself every HEADWAY s, and where a tram is follows from the clock alone: src/world/lines.js.
"""
import glob
import heapq
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

URL = 'https://overpass.private.coffee/api/interpreter'
ROUTES, WAYS, HEIGHTS = os.path.join(C.SRC, 'osm', 'routes.json'), C.work('lines-ways.json'), C.work('lines-heights.json')
# a tram line: its two relations, there and back (24 Dec 2026's net, without the short runs to a depot)
TRAMS = {1: (11321265, 11321267), 5: (11321691, 11321692), 7: (11321944, 11321945), 8: (19082685, 19082686), 10: (11322061, 11322062), 11: (11322565, 11322566),
         14: (19063202, 19063310)}
# a train: in from one side, through Riga Central, out to the other (its way in, its way out)
TRAINS = {'jelgava-ogre': (11336328, 11492148), 'ogre-jelgava': (11492279, 11336323), 'tukums-skulte': (11332350, 11497603), 'skulte-tukums': (11497784, 11327349)}
MAIN, YARD, DECK = 1, 2, 16
ROUND = 400                                     # (m a line's round at its end may be long)
NAME = 'lines.json'                             # (what it writes; Tallinn's says otherwise: tools/tln/tramlines.py)


def fetch():
    q = '[out:json][timeout:180];rel["type"="route"]["route"~"^(tram|train)$"](56.85,23.90,57.09,24.35);out geom;'
    os.makedirs(os.path.dirname(ROUTES), exist_ok=True)
    r = urllib.request.Request(URL, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'map-build/1.0'})
    b = urllib.request.urlopen(r, timeout=300).read()
    assert len(json.loads(b)['elements']) > 40
    open(ROUTES, 'wb').write(b)


class Net:
    """The drawn tracks, a point every metre; a place on them is a point and which way it is gone (+1 as the track is listed, -1 against it)."""

    def __init__(self, kinds):
        from scipy.spatial import cKDTree
        R = json.load(open(os.path.join(C.OUT, 'rails.json')))
        P, U, S, I, self.first, self.count, self.kind, self.long = [], [], [], [], {}, {}, {}, {}
        n = 0
        for i, t in enumerate(R['t']):
            if (t[0] & 15) not in kinds:
                continue
            a = np.array(t[1:], float).reshape(-1, 2).cumsum(0) / 10
            s = np.r_[0, np.hypot(*np.diff(a, axis=0).T).cumsum()]
            if s[-1] < 1:
                continue
            m = max(2, int(round(s[-1])) + 1)
            q = np.linspace(0, s[-1], m)
            p = np.c_[np.interp(q, s, a[:, 0]), np.interp(q, s, a[:, 1])]
            u = np.gradient(p, axis=0)
            P.append(p), U.append(u / np.hypot(*u.T)[:, None]), S.append(q), I.append(np.full(m, i))
            self.first[i], self.count[i], self.kind[i], self.long[i] = n, m, t[0], s[-1]
            n += m
        self.P, self.U, self.S, self.I = np.concatenate(P), np.concatenate(U), np.concatenate(S), np.concatenate(I)
        self.tree = cKDTree(self.P)
        self.over = {}

    def step(self, k, d):
        """The next point along the same track, or None at its end."""
        i, q = self.I[k], k + d
        return q if self.first[i] <= q < self.first[i] + self.count[i] else None

    def switch(self, k):
        """The points of other tracks one may go over to here: as near as a switch's own play, and going the same way (or the opposite: the sign says)."""
        l = self.over.get(k)
        if l is None:
            l = []
            for q in self.tree.query_ball_point(self.P[k], 0.75):
                if self.I[q] == self.I[k]:
                    continue
                c = float(self.U[k] @ self.U[q])
                if abs(c) > 0.97:
                    l.append((q, 1 if c > 0 else -1, float(np.hypot(*(self.P[q] - self.P[k])))))
            self.over[k] = l
        return l

    def between(self, a, b, far=6000, turn=None):
        """The shortest way from one place to another without turning back, as a list of places."""
        best, seen, q = {a: 0.0}, {}, [(0.0, a, None)]
        while q:
            c, s, was = heapq.heappop(q)
            if s in seen:
                continue
            seen[s] = was
            if s == b:
                out = [s]
                while seen[out[-1]] is not None:
                    out.append(seen[out[-1]])
                return out[::-1]
            if c > far:
                return None
            k, d = s
            go = [((n, d), 1.0)] if (n := self.step(k, d)) is not None else []
            go += [((n, d * e), 0.6 + 12 * o) for n, e, o in self.switch(k)]
            if self.step(k, d) is None:                   # (a track that ends 2 to 4 m before the next one begins)
                for n in self.tree.query_ball_point(self.P[k], 4.0):
                    v, u = self.P[n] - self.P[k], self.U[k] * d
                    if v @ u > 0.97 * np.hypot(*v) > 0 and abs(self.U[n] @ u) > 0.97:
                        go.append(((n, 1 if self.U[n] @ u > 0 else -1), 3 * float(np.hypot(*v))))
            for t, w in go:
                if c + w < best.get(t, 1e9):
                    best[t] = c + w
                    heapq.heappush(q, (c + w, t, s))
        return None


def xz(lon, lat):
    from pyproj import Transformer
    global TO
    TO = globals().get('TO') or Transformer.from_crs(4326, C.EPSG, always_xy=True)
    e, n = TO.transform(lon, lat)
    return np.asarray(e) - C.E0, C.N0 - np.asarray(n)


def route(rel):
    """A route's own line, its ways put end to end as they are gone, a point every metre."""
    W = [np.stack(xz([p['lon'] for p in m['geometry'] if p], [p['lat'] for p in m['geometry'] if p]), 1) for m in rel['members'] if m['type'] == 'way' and 'platform' not in m['role']]
    far = lambda p, w: min(np.hypot(*(w[0] - p)), np.hypot(*(w[-1] - p)))
    line = [W[0] if len(W) == 1 or far(W[0][-1], W[1]) <= far(W[0][0], W[1]) else W[0][::-1]]
    for w in W[1:]:
        e = line[-1][-1]
        a, b = np.hypot(*(w[0] - e)), np.hypot(*(w[-1] - e))
        assert min(a, b) < 1, ('a gap in', rel['tags'].get('name'), e)
        line.append(w if a <= b else w[::-1])
    p = np.concatenate(line)
    p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 1e-3]]
    s = np.r_[0, np.hypot(*np.diff(p, axis=0).T).cumsum()]
    q = np.arange(0, s[-1], 1.0)
    stops = np.array([xz(m['lon'], m['lat']) for m in rel['members'] if m['type'] == 'node' and 'stop' in m['role']])
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], stops


def lay(N, line, reach=2.4):
    """A route's line laid onto the drawn tracks: at each metre the track it is on, by the least sum of how far off it lies and of the jumps from
    one track to another. A list of runs of places, one for each stretch that is on the map."""
    U = np.gradient(line, axis=0)
    U /= np.maximum(np.hypot(*U.T), 1e-9)[:, None]
    near = N.tree.query_ball_point(line, reach + 0.6)
    runs, cols, gap = [], [], 0

    def close():
        if len(cols) > 20:
            k = min(cols[-1], key=lambda s: cols[-1][s][0])
            out = [k]
            for c in reversed(cols[1:]):
                out.append(c[out[-1]][1])
            runs.append(out[::-1])
        cols.clear()
    for i, l in enumerate(near):
        c = {}
        for q in l:
            v = line[i] - N.P[q]
            co = float(U[i] @ N.U[q])
            if abs(co) < 0.8 or abs(float(v @ N.U[q])) > 0.72:
                continue
            o = abs(float(v[0] * N.U[q][1] - v[1] * N.U[q][0]))
            if o <= reach:
                c[(q, 1 if co > 0 else -1)] = o * o + 0.5 * (1 - abs(co))
        if not c:                                         # (a corner of the map's, rounded off on the drawn track: a few metres without one)
            gap += 1
            if gap > 12:
                close()
            continue
        if not cols:
            gap = 0
            cols.append({s: (e, None) for s, e in c.items()})
            continue
        was, col = cols[-1], {}
        for s, e in c.items():
            best, who = 1e18, None
            for t, (w, _) in was.items():
                if t[1] == s[1] and N.I[t[0]] == N.I[s[0]]:
                    j = 0 if 0 <= (s[0] - t[0]) * s[1] <= 3 + 2 * gap else 50
                else:
                    v = N.P[s[0]] - N.P[t[0]] - N.U[t[0]] * t[1] * (1 + gap)
                    j = 4 + 30 * abs(float(v[0] * N.U[t[0]][1] - v[1] * N.U[t[0]][0])) + 4 * abs(float(v @ N.U[t[0]]))
                if w + j < best:
                    best, who = w + j, t
            col[s] = (best + e, who)
        cols.append(col)
        gap = 0
    close()
    return runs


def drawn(N, places):
    """Places as a line, evened over a metre or two where it goes from one track to the next, a point every metre."""
    k = np.array([s[0] for s in places])
    p = N.P[k]
    keep = np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 0.3]
    p, k = p[keep], k[keep]
    s = np.r_[0, np.hypot(*np.diff(p, axis=0).T).cumsum()]
    q = np.arange(0, s[-1], 1.0)
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])], k[np.clip(np.searchsorted(s, q), 0, len(k) - 1)]


def smooth(p, r, closed=False):
    w = np.exp(-0.5 * (np.arange(-3 * math.ceil(r), 3 * math.ceil(r) + 1) / r) ** 2)
    w /= w.sum()
    m = len(w) // 2
    pad = np.concatenate([p[-m:], p, p[:m]]) if closed else np.concatenate([2 * p[0] - p[m:0:-1], p, 2 * p[-1] - p[-2:-m - 2:-1]])
    return np.stack([np.convolve(pad[:, k], w, 'valid') for k in range(p.shape[1])], 1)


def ways():
    rel = {r['id']: r for r in json.load(open(ROUTES))['elements'] if r['type'] == 'relation'}
    out = []
    t0 = time.time()
    N = Net({4, 5, 6, 7, 8, MAIN})
    for ref, ids in TRAMS.items():
        parts, stops = [], []
        for i in ids:
            line, st = route(rel[i])
            parts.append(lay(N, line))
            stops.append(st)
        # one round: there, round the loop, back, round the loop; where a run ends off the map the round is open there
        pieces = parts[0] + parts[1]
        joined, cur = [], list(pieces[0])
        for nxt in pieces[1:] + [None]:
            to = nxt if nxt is not None else (joined[0] if joined else cur)
            a = cur[-1]
            # (the way there may run on over the first metres of the way back: once is enough)
            lap = [j for j in range(min(300, len(to))) if to[j][1] == a[1] and N.I[to[j][0]] == N.I[a[0]] and 0 <= (to[j][0] - a[0]) * a[1] <= 3]
            if lap:
                to = to[lap[0]:]
                if nxt is not None:
                    nxt = to
                else:
                    joined[:1] = [to] if joined else []
                    cur = cur if joined else to
            b = to[0]
            d = float(np.hypot(*(N.P[a[0]] - N.P[b[0]])))
            loop = N.between(a, b, ROUND) if d < 260 else None
            print(ref, 'ends', N.P[a[0]].round(1), 'goes on', N.P[b[0]].round(1), f'{d:.0f} m apart, round', None if loop is None else len(loop), flush=True)
            if nxt is None:
                joined.append(cur + (loop[1:-1] if loop else []))
                closed = loop is not None
            elif loop:
                cur += loop[1:-1] + list(nxt)
            else:
                joined.append(cur)
                cur = list(nxt)
        if len(joined) > 1 and closed:      # (the round's first piece goes on from its last)
            joined = [joined[-1] + joined[0]] + joined[1:-1]
            closed = False
        for places in joined:
            out.append(even(N, places, ref, 1, closed and len(joined) == 1, np.concatenate(stops)))
    N = Net({MAIN, YARD}) if TRAINS else None
    for ref, (i, o) in TRAINS.items():
        (a, sa), (b, sb) = route(rel[i]), route(rel[o])
        a, b = max(lay(N, a), key=len), max(lay(N, b), key=len)
        # (in to its platform, and from there the shortest way onto the other route's own track, past the station's switches)
        # (a route that ends on a track without a way on: over to another platform's before the station)
        for back, j in ((back, j) for back in (1, 400, 1000, 1400) for j in range(200, 2400, 200)):
            on = N.between(a[-back], b[j], j + back + 700)
            if on:
                a = a[:len(a) - back + 1]
                break
        print(ref, 'from', N.P[a[-1][0]].round(), 'and on its way out after', j, 'm', on and len(on), flush=True)
        out.append(even(N, a + on[1:-1] + b[j:], ref, 0, False, np.concatenate([sa, sb[1:]])))
    json.dump(out, open(WAYS, 'w'))


def even(N, places, ref, tram, closed, stops):
    """A line's places as it is driven: evened, and once more where two drawn tracks do not quite meet."""
    p, k = drawn(N, places)
    q = smooth(p, 1.6, closed)

    def bends(q):
        u = np.gradient(smooth(q, 2.0, closed), axis=0)
        return np.abs(np.gradient(np.unwrap(np.arctan2(u[:, 1], u[:, 0]))))
    wide, hard = smooth(p, 5.0, closed), 1 / (12.5 if tram else 90)
    w = (bends(q) > hard).astype(float)
    if w.any():
        w = np.minimum(1, smooth(np.maximum.reduce([np.roll(w, j) for j in range(-8, 9)])[:, None], 3.0, closed))
        q = q * (1 - w) + wide * w
    b, off = bends(q), np.hypot(*(q - p).T)
    print('   ', ref, len(q), 'm; furthest off the drawn track', round(float(off.max()), 2), 'm at', q[off.argmax()].round().tolist(), 'tightest bend', round(float(1 / b[5:-5].max()), 1), 'm at', q[5 + b[5:-5].argmax()].round().tolist(), flush=True)
    return dict(line=ref, tram=tram, closed=closed, p=q.round(3).tolist(), track=N.I[k].tolist(), at=N.S[k].round(2).tolist(), stops=stops.round(2).tolist())


# ---- the drawn tracks themselves
BESIDE = 2.95                                   # m between two tracks' middles where trams pass one another


def drawn_points(t, step=0.4):
    a = np.array(t[1:], float).reshape(-1, 2).cumsum(0) / 10
    s = np.r_[0, np.hypot(*np.diff(a, axis=0).T).cumsum()]
    q = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1))
    return np.c_[np.interp(q, s, a[:, 0]), np.interp(q, s, a[:, 1])]


def apart():
    """OpenStreetMap has many a street's two tracks 1.5 to 2.6 m from one another, where a tram is 2.5 m wide: the tracks the lines go over are moved to
    BESIDE m, each by a half, their wires with them. Run after `ways`; then `ways` again."""
    from scipy.spatial import cKDTree
    f = os.path.join(C.OUT, 'rails.json')
    R = json.load(open(f))
    used = cKDTree(np.concatenate([np.array(w['p']) for w in json.load(open(WAYS)) if w['tram']]))
    T = {}
    for i, t in enumerate(R['t']):
        a = np.array(t[1:], float).reshape(-1, 2).cumsum(0) / 10
        s = np.r_[0, np.hypot(*np.diff(a, axis=0).T).cumsum()]
        if 4 <= (t[0] & 15) <= 8 and s[-1] > 2 and (used.query(a)[0] < 0.7).mean() > 0.5:
            m = max(2, int(round(s[-1] / 2)) + 1)
            q = np.linspace(0, s[-1], m)
            T[i] = [np.c_[np.interp(q, s, a[:, 0]), np.interp(q, s, a[:, 1])], np.zeros((m, 2)), s, a, q]
    ids = np.concatenate([np.full(len(t[0]), i) for i, t in T.items()])
    edge = np.concatenate([np.minimum(t[4], t[4][-1] - t[4]) for t in T.values()])
    P0 = np.concatenate([t[0] for t in T.values()])
    cut = np.cumsum([0] + [len(t[0]) for t in T.values()])
    P = P0.copy()
    for turn in range(6):
        U = np.concatenate([np.gradient(P[a:b], axis=0) for a, b in zip(cut, cut[1:])])
        U /= np.maximum(np.hypot(*U.T), 1e-9)[:, None]
        pr = cKDTree(P).query_pairs(BESIDE + 1.3, output_type='ndarray')
        i, j = pr.T
        v = P[j] - P[i]
        c = (U[i] * U[j]).sum(1)
        n = np.c_[-U[i][:, 1], U[i][:, 0]]
        o, l = (v * n).sum(1), np.abs((v * U[i]).sum(1))
        side = (ids[i] != ids[j]) & (np.abs(c) > 0.96) & (l < 1.3) & ~((edge[i] < 2.5) & (edge[j] < 2.5) & (np.abs(o) < 0.8))
        # (a branch lies on its track before it leaves it: no two tracks within 16 m of such a place are moved, and less up to 30)
        near = np.full(len(P), 99.0)
        ij = np.r_[i[side], j[side]]
        np.minimum.at(near, ij, np.abs(np.r_[o[side], o[side]]))
        joins = P0[near < 0.75] if not turn else joins
        w = np.clip((cKDTree(joins).query(P0)[0] - 16) / 14, 0, 1) if len(joins) else np.ones(len(P))
        D = np.zeros_like(P)
        few = side & (np.abs(o) < BESIDE - 0.02) & (np.abs(o) >= 0.75)
        by = (np.sign(o) * (BESIDE - np.abs(o)) / 2)[few, None] * n[few]
        k = np.zeros(len(P))
        for q, g in ((i[few], -by), (j[few], by)):
            np.add.at(D, q, g)
            np.add.at(k, q, 1)
        D /= np.maximum(k, 1)[:, None]
        D *= w[:, None]
        # evened along the street, over the ends of the pieces: the mean of what lies within some 12 m and goes the same way
        tree = cKDTree(P0)
        E = np.zeros_like(D)
        for q, l in enumerate(tree.query_ball_point(P0, 14.0)):
            l = np.array(l)
            u = (P0[l] - P0[q])
            ok = (np.abs(u @ np.array([-U[q][1], U[q][0]])) < 0.75) & (np.abs(U[l] @ U[q]) > 0.9)
            g = np.exp(-0.5 * (np.hypot(*u[ok].T) / 6) ** 2)
            E[q] = (D[l[ok]] * g[:, None]).sum(0) / g.sum()
        P += E
        print(turn, 'pairs too near', int(few.sum()), 'moved at most', round(float(np.hypot(*(P - P0).T).max()), 2), flush=True)
    far = np.hypot(*(P - P0).T)
    for (i, t), a, b in zip(T.items(), cut, cut[1:]):
        if far[a:b].max() < 0.04:
            continue
        # (its own corners moved, and a corner more every 6 m where it is moved by different amounts)
        s, old, q = t[2], t[3], t[4]
        d = P[a:b] - P0[a:b]
        at = np.unique(np.r_[s, [q[k] for k in range(0, len(q), 3)]])
        at = at[np.r_[True, np.diff(at) > 0.7]]
        g = np.c_[np.interp(at, s, old[:, 0]) + np.interp(at, q, d[:, 0]), np.interp(at, s, old[:, 1]) + np.interp(at, q, d[:, 1])]
        g = np.round(g * 10).astype(int)
        R['t'][i] = [R['t'][i][0]] + np.diff(np.r_[np.zeros((1, 2), int), g], axis=0).ravel().tolist()
    tree = cKDTree(P0)

    def move(x, z):
        d, k = tree.query((x / 10, z / 10))
        return (P[k] - P0[k]) * 10 if d < 1.6 else np.zeros(2)
    for w in R['s']:
        a, b = move(w[0], w[1]), move(w[0] + w[3], w[1] + w[4])
        x, z = round(w[0] + a[0]), round(w[1] + a[1])
        w[3], w[4] = round(w[0] + w[3] + b[0]) - x, round(w[1] + w[4] + b[1]) - z
        w[0], w[1] = x, z
    print('tracks moved', int(sum(far[a:b].max() >= 0.04 for a, b in zip(cut, cut[1:]))), 'of', len(T), '; m moved by over 0.1 m', int((far > 0.1).sum() * 2))
    open(f, 'w').write(json.dumps(R, separators=(',', ':')) + '\n')


def gaps():
    """Where a line goes over a gap between two drawn pieces of track: a piece more, as the line runs there. After `apart` and `ways`; then `ways` again."""
    from scipy.spatial import cKDTree
    f = os.path.join(C.OUT, 'rails.json')
    R = json.load(open(f))
    lines = json.load(open(WAYS))
    have = cKDTree(np.concatenate([drawn_points(t) for t in R['t']]))
    for w in lines:
        p = np.array(w['p'])
        off = have.query(p)[0] > 0.45
        for r in np.split(np.flatnonzero(off), np.flatnonzero(np.diff(np.flatnonzero(off)) > 4) + 1):
            if len(r) == 0:
                continue
            a, b = max(0, r[0] - 3), min(len(p) - 1, r[-1] + 3)
            g = np.round(p[a:b + 1] * 10).astype(int)
            kind = R['t'][w['track'][a]][0]
            print('a gap closed on line', w['line'], p[r[0]].round().tolist(), b - a, 'm')
            R['t'].append([kind] + np.diff(np.r_[np.zeros((1, 2), int), g], axis=0).ravel().tolist())
            have = cKDTree(np.r_[have.data, p[a:b + 1]])
    open(f, 'w').write(json.dumps(R, separators=(',', ':')) + '\n')


# ---- the timetable
HEADWAY, STEP = 240, (4.0, 4.0)                 # s; m from one node to the next (a train's line, a tram's)
LONG = (108.0, 32.0)                            # how long a train and a tram are
ACC, PULL = (0.55, 0.95), (0.7, 0.8)            # m/s2: speeding up and braking, and to the side in a bend
STREET, OWN, RAIL, CENTRAL = 9.6, 12.4, 18.5, 9.0       # m/s: in a street, on a track of its own (grass, ballast), a train, a train by Riga Central
NEAR_CENTRAL = (1430, 560, 650)                 # (where that is, and how far round it)
STAND, REST = (26, 17), 24                      # s at a stop, and at least this long at the end of a line
EVERY = 7                                       # a tram may be held at every so many stops
TRAIN, BRIDGE = 480, (300.0, 1200.0)            # s from one train to the next on each route; out on the railway bridge
CLEAR = 5.0                                     # s between one tram's tail and the next one's front at any point both go over


def lower(y, steep, closed):
    """No rail climbs steeper than that: what stands up out of the way (the foot of a bank the map has laid over the track) is cut off."""
    y = y.copy()
    n = len(y)
    for _ in range(2 if closed else 1):
        for i in range(0 if closed else 1, n):
            y[i] = min(y[i], y[i - 1] + steep)
        for i in range(n - 1 if closed else n - 2, -1, -1):
            y[i] = min(y[i], y[(i + 1) % n] + steep)
    return y


class Line:
    def __init__(self, w, y, kind):
        self.ref, self.tram, self.closed = w['line'], w['tram'], w['closed']
        p, y = np.array(w['p']), np.array(y, float)
        ds, t = STEP[self.tram], self.tram
        m = 5                                   # (a metre of bank or bridge joint at another height: out)
        y = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(y, m, 'edge'), 2 * m + 1), axis=1)
        y = lower(y, 0.075 if t else 0.03, self.closed)
        y = smooth(y[:, None], 3.0 if t else 6.0, self.closed)[:, 0]
        s = np.r_[0, np.hypot(*np.diff(np.r_[p, p[:1]] if self.closed else p, axis=0).T).cumsum()]
        n = int(round(s[-1] / ds)) if self.closed else int(s[-1] // ds) + 1
        self.ds = s[-1] / n if self.closed else ds
        q = np.arange(n) * self.ds
        c = (lambda a: np.r_[a, a[:1]]) if self.closed else (lambda a: a)
        self.p = np.round(np.c_[np.interp(q, s, c(p[:, 0])), np.interp(q, s, c(p[:, 1]))], 2)
        self.y = np.round(np.interp(q, s, c(y)), 2)
        self.n = n
        kind = np.array(kind)[np.minimum((q / s[-1] * len(kind)).astype(int), len(kind) - 1)] & 15
        # how fast it may go: by what the track lies in, and by its bends
        u = np.gradient(smooth(self.p, 1.0 if t else 3.0, self.closed), axis=0)
        bend = np.abs(np.gradient(np.unwrap(np.arctan2(u[:, 1], u[:, 0])))) / self.ds
        v = np.where(np.isin(kind, (4, 5)), STREET, OWN) if t else np.full(n, RAIL)
        if not t:
            v[np.hypot(self.p[:, 0] - NEAR_CENTRAL[0], self.p[:, 1] - NEAR_CENTRAL[1]) < NEAR_CENTRAL[2]] = CENTRAL
        v = np.minimum(v, np.sqrt(PULL[t] / np.maximum(bend, 1e-5)))
        self.limit = np.minimum.reduce([np.roll(v, j) if self.closed else np.r_[np.full(max(0, j), v[0]), v[max(0, -j):n - max(0, j)], np.full(max(0, -j), v[-1])] for j in range(-1, int(LONG[t] / 2 / self.ds) + 1)])
        # its stops, each at the node its front stands at
        self.stops = {}
        for a in w['stops']:
            d = np.hypot(*(self.p - a).T)
            for k in np.flatnonzero(d < (2.0 if t else 3.0) + self.ds / 2):
                if d[k] > d[max(0, k - 5):k + 6].min() + 1e-9 or abs(self.off(a, k)) > (1.5 if t else 2.6):
                    continue
                k = int(k + (13 if t else LONG[0] / 2) / self.ds)
                k = k % n if self.closed else k
                if 2 < k < n - 3 and not any(min(abs(k - o), n - abs(k - o) if self.closed else n) * self.ds < (60 if t else 300) for o in self.stops):
                    self.stops[k] = STAND[t]
        self.ends = []

    def off(self, a, k):
        i, j = max(0, k - 1), min(self.n - 1, k + 1)
        u = (self.p[j] - self.p[i]) / np.hypot(*(self.p[j] - self.p[i]))
        v = np.asarray(a) - self.p[k]
        return float(v[0] * u[1] - v[1] * u[0])

    def end(self, at):
        """The stop nearest an end of the line: where it rests."""
        k = min(self.stops, key=lambda k: np.hypot(*(self.p[k] - at)))
        self.ends.append(k)
        self.stops[k] = REST

    def run(self):
        """Its speed at each node in tenths of a metre a second, and the second it comes to each (a stop's: when it halts there)."""
        v = self.limit.copy()
        v[list(self.stops)] = 0
        if not self.closed and not self.tram:
            v[0] = min(v[0], RAIL)
        k2 = 2 * ACC[self.tram] * self.ds
        for _ in range(2 if self.closed else 1):
            for i in range(0 if self.closed else 1, self.n):
                v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + k2))
            for i in range(self.n - 1 if self.closed else self.n - 2, -1, -1):
                v[i] = min(v[i], math.sqrt(v[(i + 1) % self.n] ** 2 + k2))
        self.v = np.round(v * 10).astype(int)
        self.v[(self.v == 0) & (v > 0)] = 1
        self.clock()

    def clock(self):
        v = self.v / 10
        nxt = np.roll(v, -1) if self.closed else v[1:]
        dt = 2 * self.ds / (v[:len(nxt)] + nxt)
        for k, w in self.stops.items():
            dt[k] += w
        self.t = np.r_[0, dt.cumsum()]                      # (a closed round has one more: the whole of it)

    def busy(self):
        """For each node: from the second the front comes to it until the tail has left it."""
        k = int(math.ceil(LONG[self.tram] / self.ds))
        T = self.t[-1]
        a = self.t[:self.n]
        tail = np.r_[self.t[:-1], self.t[:-1] + T] if self.closed else np.r_[self.t, np.full(k + 1, T + 6)]
        rest = np.zeros(self.n)
        for q, w in self.stops.items():                     # (a front that rests k nodes on: the tail is still there until it goes)
            rest[(q - k) % self.n if self.closed else max(0, q - k)] = w
        return a, tail[np.arange(self.n) + k] + rest


class Part:
    """A line between two rests: its nodes in order, when a tram that set out at 0 comes to each and when its tail has left it."""

    def __init__(self, l, a=None, b=None):
        self.l = l
        ta, la = l.busy()
        k = np.arange(l.n) if a is None and b is None else np.arange(0 if a is None else a, (l.n if b is None else b + (l.n if a is not None and b <= a else 0)) + (b is not None))
        T = l.t[-1]
        out = 0.0 if a is None else l.t[a] + l.stops[a]
        lap = (k // l.n) * T
        k = k % l.n
        self.k, self.P = k, l.p[k]
        self.a, self.z = ta[k] + lap - out, la[k] + lap - out
        self.long = (l.t[b] + (T if a is not None and b <= a else 0) + l.stops[b] if b is not None else T) - out         # (to the end of its rest)
        self.rest = b
        if a is not None:                               # (it set out from there: taken from then on)
            self.a[0] = 0.0


def halves(P):
    """A part's nodes with the middles between them: two tracks that cross at right angles can have their nodes 2.8 m apart."""
    m = np.repeat(P, 2, axis=0)[:-1].astype(float)
    m[1::2] = (P[:-1] + P[1:]) / 2
    return m


def forbidden(A, B, g, last=False, first=False, clear=CLEAR):
    """How many of the places two parts share are taken at once, for each difference of their starts (B's less A's) in whole seconds of the round g.
    last: B goes on from A's rest (what they share there is one tram), first: the other way about."""
    from scipy.spatial import cKDTree
    out = np.zeros(g)
    P = cKDTree(halves(A.P)).query_ball_tree(cKDTree(halves(B.P)), 2.45)
    I = np.repeat(np.arange(len(P)), [len(l) for l in P])
    if not len(I):
        return out
    J = np.concatenate([np.asarray(l, int) for l in P if l])
    I, J = np.unique(np.c_[I, J] // 2, axis=0).T
    ok = np.ones(len(I), bool)
    if A is B:
        ok &= I < J - 60 / A.l.ds                       # (a part with itself: only where it comes by a second time)
    if last:
        ok &= (I < len(A.P) - 40) | (J > 40)
    if first:
        ok &= (J < len(B.P) - 40) | (I > 40)
    I, J = I[ok], J[ok]
    lo, hi = np.ceil(A.a[I] - B.z[J] - clear).astype(int), np.floor(A.z[I] - B.a[J] + clear).astype(int)
    for u, w in zip(lo, hi):
        if w - u >= g:
            out += 1
        else:
            out[np.arange(u, w + 1) % g] += 1
    return out


def cut(L):
    """The lines in parts, from one rest to the next: at their ends, and at a stop every EVERY stops, where a tram may be held a little."""
    parts, joins = [], []                               # (joins: the part that comes to a rest, the one that goes on from it, the longest it may be held)
    for l in L:
        n, at = len(parts), sorted(l.stops)
        hold = set(l.ends) | set(l.holds)
        far = 0
        for k in at:
            far = 0 if k in hold else far + 1
            if far == EVERY and not any(0 < (e - k) % l.n * l.ds < 700 for e in l.ends):
                hold.add(k)
                far = 0
        hold = sorted(hold)
        if l.closed:
            parts += [Part(l, a, b) for a, b in zip(hold, hold[1:] + hold[:1])]
            joins += [(n + i, n + (i + 1) % len(hold)) for i in range(len(hold))]
        else:
            parts += [Part(l, a, b) for a, b in zip([None] + hold, hold + [None])]
            joins += [(n + i, n + i + 1) for i in range(len(hold))]
    return parts, joins


def taken(parts, joins, M):
    m = len(parts)
    F = np.zeros((m, m, M), np.float32)
    for i in range(m):
        for j in range(i, m):
            g = math.gcd(parts[i].l.every, parts[j].l.every)
            f = np.tile(forbidden(parts[i], parts[j], g, (i, j) in joins, (j, i) in joins), M // g)
            F[i, j] = f
            if i != j:
                F[j, i] = f[(-np.arange(M)) % M]
    return F


def resting(parts, joins):
    """What else goes by where a tram rests: (which rest, which part, from and to when in that part's own time, the rest it has there itself or -1)."""
    from scipy.spatial import cKDTree
    out = []
    for r, (a, b) in enumerate(joins):
        l, e = parts[a].l, parts[a].rest
        k = int(math.ceil(LONG[l.tram] / l.ds))
        tree = cKDTree(halves(l.p[[(e - q) % l.n for q in range(k + 1)]]))
        for i, q in enumerate(parts):
            near = np.unique(np.flatnonzero(tree.query(halves(q.P))[0] < 2.45) // 2)
            near = near[(near > k + 2) if i == b else (near < len(q.P) - k - 3) if i == a else slice(None)]
            for run in np.split(near, np.flatnonzero(np.diff(near) > 30) + 1) if len(near) else []:
                own = next((g for g, (c, _) in enumerate(joins) if c == i), -1)
                if own >= 0 and run[-1] < len(q.P) - k - 3:
                    own = -1
                out.append((r, i, float(q.a[run].min()), float(q.z[run].max()), own))
    return out


def fit(a):
    """When each part sets out, so that nothing is taken twice: a walk through the choices that keeps what is better."""
    F, joins, spans, long, most, every, M, seed, steps, start = a
    rnd = np.random.default_rng(seed)
    m, A, B = len(long), np.array([a for a, _ in joins]), np.array([b for _, b in joins])
    R, I, U, V, O = (np.array(q) for q in zip(*spans))
    L, all_ = np.ceil(long).astype(int), np.arange(m)
    HA, G = every[A], np.gcd(every[A[R]], every[I])

    def rests(x):
        ex = (x[B] - x[A] - L[A]) % HA
        c = 0.03 * ex.sum() + 4.0 * np.maximum(0, ex - most).sum()
        on = np.where(O >= 0, ex[O], 0)
        d = (x[I] + U - CLEAR - x[A[R]] - L[A[R]]) % G          # (the other comes so long after the tram could have left)
        return c + 30.0 * ((d < ex[R]) | (d > G - (V + on - U + 2 * CLEAR))).sum()

    def one(x, q):
        f = F[q, all_, (x - x[q]) % M]
        return f.sum() - f[q]
    # (begin with no holds at all: each part goes on from the one before it)
    x = rnd.integers(0, M, m)
    for a, b in list(joins) * 2:
        x[b] = (x[a] + L[a]) % M
    hot = 10 if min(start) < 0 else (0.5, 2, 4, 6)[seed % 4]
    x = np.where(np.array(start) < 0, x, start)             # (or go on from what an earlier search found)
    c, best = sum(one(x, q) for q in range(m)) / 2 + rests(x), (1e9, None)
    for s in range(steps):
        heat = hot * (1 - s / steps) ** 2 + 0.02
        y, q = x.copy(), rnd.integers(m)
        if rnd.random() < 0.5:
            y[q] = (y[q] + rnd.integers(-9, 10)) % M
            d = c - one(x, q) + one(y, q) - rests(x) + rests(y)
        else:                                           # (all that follows with it, up to some part)
            g, k, by = [q], q, int(rnd.integers(-40, 41) * rnd.choice((1, 1, 5)))
            for _ in range(rnd.integers(1, 12)):
                n = np.flatnonzero(A == k)
                if not len(n) or B[n[0]] in g:
                    break
                k = B[n[0]]
                g.append(k)
            y[g] = (y[g] + by) % M
            d = c - sum(one(x, k) for k in g) + sum(one(y, k) for k in g) - rests(x) + rests(y)     # (pairs within the group are as they were: counted twice on both sides)
        if d < c or rnd.random() < math.exp((c - d) / heat):
            x, c = y, d
            if c < best[0]:
                best = (float(c), x.copy())
    return best


ENDS = {1: [(8621, -4271), (-5482, -1600)], 5: [(-1844, -1478)], 7: [(83, -796)], 8: [(-3179, -674)], 10: [(1004, 799), (2567, 4111)], 11: [(83, -796), (3871, -6154)],
        14: [(-1844, -1478)]}                   # where a line rests and goes back
# line 10 has one track for both ways from Bauskas iela on, with three places to pass: it waits there for the one that comes, and runs half as often
PASS = {10: [((1509, 4018), 1140), ((793, 4047), 1990), ((290, 3744), 2580), ((289, 3744), 14113), ((866, 4089), 14720), ((1581, 3983), 15577)]}      # (and how far along its round)
EVERYS = {10: 2 * HEADWAY}
STEPS = 120000
LAST = os.path.join(os.path.dirname(WAYS), 'lines-last.json')


def lines():
    W, Q = json.load(open(WAYS)), json.load(open(HEIGHTS))
    L = [Line(w, y, k) for w, y, k in zip(W, Q['y'], Q['kind'])]
    for l in L:
        l.every = EVERYS.get(l.ref, HEADWAY)
        for e in ENDS.get(l.ref, []):
            l.end(np.array(e, float))
        l.holds = []
        for e, along in PASS.get(l.ref, []):
            # (the stop there, or a halt before the two tracks become one)
            near = np.where(np.abs(np.arange(l.n) * l.ds - along) < 60, np.hypot(*(l.p - e).T), 1e9)
            k = int(near.argmin())
            assert near[k] < 20, (l.ref, e)
            k = min((o for o in l.stops if 0 <= (k - o) * l.ds < 45), default=k)
            l.stops[k] = min(l.stops.get(k, 5), 8)              # (short: two trams meet here to the second)
            l.holds.append(k)
        l.run()
    return L


def times():
    L = lines()
    for l in L:
        print(l.ref, f'{l.n * l.ds / 1000:.1f} km, {len(l.stops)} stops, {l.t[-1] / 60:.1f} min, {l.n * l.ds / l.t[-1] * 3.6:.0f} km/h', 'rests at', [l.p[k].round().tolist() for k in l.ends + l.holds], flush=True)
    t0 = time.time()
    trams = [l for l in L if l.tram]
    M = math.lcm(*(l.every for l in trams))
    parts, joins = cut(trams)
    F, spans = taken(parts, joins, M), resting(parts, joins)
    most = np.array([parts[a].l.every - 75 if parts[a].rest in parts[a].l.ends else 170 if parts[a].rest in parts[a].l.holds else 40 for a, _ in joins])
    print(len(parts), 'parts; pairs no difference helps:', [(parts[i].l.ref, i, parts[j].l.ref, j, float(F[i, j].min())) for i in range(len(parts)) for j in range(i, len(parts)) if F[i, j].min() > 0], f'{time.time() - t0:.0f} s', flush=True)
    last = json.load(open(LAST)) if os.path.exists(LAST) else []
    start = last if len(last) == len(parts) and '--anew' not in sys.argv else [-1] * len(parts)
    from multiprocessing import Pool
    with Pool(4) as pool:
        if min(start) < 0 and any(p.l.every > HEADWAY for p in parts):      # line 10 by itself first: hardly any choice there
            own = [i for i, p in enumerate(parts) if p.l.every > HEADWAY]
            j10 = [r for r, (a, _) in enumerate(joins) if a in own]
            sp = [(j10.index(r), own.index(i), u, v, j10.index(o) if o >= 0 else -1) for r, i, u, v, o in spans if r in j10 and i in own]
            alone = pool.map(fit, [(F[np.ix_(own, own)] * 2, [(own.index(a), own.index(b)) for a, b in joins if a in own], sp, np.array([parts[i].long for i in own]), most[j10],
                                    np.array([parts[i].l.every for i in own]), M, seed, 40000, [-1] * len(own)) for seed in range(4)])
            c, x = min(alone, key=lambda g: g[0])
            print('line 10 alone', round(c, 1), flush=True)
            for i, v in zip(own, x):
                start[i] = int(v)
        got = pool.map(fit, [(F * (2 if min(start) < 0 else 8), joins, spans, np.array([p.long for p in parts]), most, np.array([p.l.every for p in parts]), M, seed, STEPS, start) for seed in range(4)])
    print([round(c, 1) for c, _ in got], f'{time.time() - t0:.0f} s', flush=True)
    c, x = min(got, key=lambda g: g[0])
    json.dump(x.tolist(), open(LAST, 'w'))
    say = lambda i: f'{parts[i].l.ref}.{i} {parts[i].P[0].round().astype(int).tolist()}->{parts[i].P[-1].round().astype(int).tolist()}'
    for i in range(len(parts)):
        for j in range(i, len(parts)):
            f = F[i, j, (x[j] - x[i]) % M]
            if f:
                print('  both at once', f, 'places; differences free', int((F[i, j] == 0).sum()), say(i), '|', say(j))
    ex = [int((x[b] - x[a] - math.ceil(parts[a].long)) % parts[a].l.every) for a, b in joins]
    print('held', [(parts[a].l.ref, e) for (a, _), e in zip(joins, ex)])
    for r, i, u, v, o in spans:
        a, _ = joins[r]
        g, on = math.gcd(parts[a].l.every, parts[i].l.every), ex[o] if o >= 0 else 0
        d = (x[i] + u - CLEAR - x[a] - math.ceil(parts[a].long)) % g
        if d < ex[r] or d > g - (v + on - u + 2 * CLEAR):
            print('  in the way at rest', say(a), 'held', ex[r], 'and', say(i), 'comes', round(d), 'after, for', round(v - u + on))


    # (a last place where the one is gone 2 s before the other comes, not CLEAR, will do)
    left = [(i, j) for i in range(len(parts)) for j in range(i, len(parts)) if F[i, j, (x[j] - x[i]) % M]]
    left = [(i, j) for i, j in left if forbidden(parts[i], parts[j], g := math.gcd(parts[i].l.every, parts[j].l.every), (i, j) in joins, (j, i) in joins, 2.0)[(x[j] - x[i]) % g]]
    if left:
        sys.exit('not yet: run it once more (it goes on from here), or --anew')
    # what each tram is held at the end of a part, to the hundredth: its line's round is then a whole number of its headways
    for a, b in joins:
        l = parts[a].l
        l.stops[parts[a].rest] += round((x[b] - x[a] - parts[a].long) % l.every, 2)
    out = []
    for l in trams:
        l.clock()
        first = next(i for i, p in enumerate(parts) if p.l is l)
        k = next((a for a, b in joins if b == first), None)
        # (when one of its trams is at the first node: the first part sets out from the rest before it, or is the first node's own)
        l.at = (x[first] - (l.t[parts[k].rest] + l.stops[parts[k].rest] if k is not None else 0)) % l.every
        out.append(l)
        turns = l.t[-1] / l.every
        assert not l.closed or abs(turns - round(turns)) < 0.01, (l.ref, turns)
        print(l.ref, f'{l.t[-1] / 60:.1f} min, {round(turns) if l.closed else math.ceil(turns)} trams')
    rest = [l for l in L if not l.tram]
    save(out + (trains(rest) if rest else []))


def trains(L):
    """Each route has a train every TRAIN seconds; when is picked so that no two are on one place and the bridge has them as evenly as can be."""
    P = [Part(l) for l in L]
    for l in L:
        l.every = TRAIN
    F = [[forbidden(a, b, TRAIN) for b in P] for a in P]
    print('trains: differences free', [[int((f == 0).sum()) for f in r] for r in F])
    on = [float(l.t[np.hypot(*(l.p - BRIDGE).T).argmin()]) for l in L]     # when each is out on the bridge
    q = np.arange(0, TRAIN, 5)
    a, b, c = np.meshgrid(q, q, q, indexing='ij')
    x = [np.zeros_like(a), a, b, c]
    bad = sum(F[i][j][(x[j] - x[i]) % TRAIN] for i in range(4) for j in range(i + 1, 4))
    t = np.sort(np.stack([(x[i] + on[i]) % TRAIN for i in range(4)]), axis=0)
    gap = np.minimum.reduce([t[1] - t[0], t[2] - t[1], t[3] - t[2], t[0] + TRAIN - t[3]])
    best = np.unravel_index(np.argmax(gap - 1000 * bad), gap.shape)
    print('trains: places taken twice', float(bad[best]), 'and at least', round(float(gap[best])), 's between two on the bridge')
    assert bad[best] == 0
    for i, l in enumerate(L):
        l.at = int(x[i][best])
        print(l.ref, f'{l.t[-1] / 60:.1f} min, {math.ceil(l.t[-1] / TRAIN)} trains')
    return L


def save(L):
    """lines.json: a line's nodes ds m apart as whole centimetres (x and z: the first, the first step, then how each step differs from the one before; y: the steps),
    its speed at each in tenths of a metre a second, its stops (node, seconds), when one of its trams is at the first node, and what drives there."""
    out = []
    for l in L:
        g, y = np.round(l.p * 100).astype(int), np.round(l.y * 100).astype(int)
        d = np.diff(np.diff(np.r_[np.zeros((2, 2), int), g], axis=0), axis=0)
        out.append({'ref': str(l.ref), 'tram': int(l.tram), 'closed': int(l.closed), 'every': l.every, 'at': round(float(l.at), 2), 'ds': round(l.ds, 6), 'p': d.ravel().tolist(),
                    'y': np.diff(np.r_[0, y]).tolist(), 'v': l.v.tolist(), 'stops': [v for k in sorted(l.stops) for v in (int(k), round(float(l.stops[k]), 2))]})
    f = os.path.join(C.OUT, NAME)
    open(f, 'w').write(json.dumps(out, separators=(',', ':')) + '\n')
    print(NAME, os.path.getsize(f) // 1024, 'KB')


def clear():
    """No tram, train or bus stands where one drives: those on the tracks of lines.json go out of platforms.json, with what a car meets of them. And no lamp, bin or
    post a tram would drive through: each such goes out of its square's list (bm/<square>.json); what hangs over the street stays."""
    from scipy.spatial import cKDTree
    f = os.path.join(C.OUT, 'platforms.json')
    D = json.load(open(f))
    on = cKDTree(np.vstack([np.array(l['p'], float).reshape(-1, 2).cumsum(0).cumsum(0) / 100 for l in json.load(open(os.path.join(C.OUT, NAME)))]))
    HALF = (14.1, 13.0, 9.8, 9.8, 15.7, 7.0, 9.0, 6.0, 6.0, 7.3, 6.95)                      # (platforms.py's kinds, half as long as they are)

    def free(w):
        a, u = -w[3] / 1000, np.linspace(-HALF[w[4]], HALF[w[4]], 13)
        return on.query(np.c_[w[0] / 10 + math.cos(a) * u, w[1] / 10 - math.sin(a) * u])[0].min() > 3.2
    keep = [w for w in D['w'] if free(w)]
    print(len(D['w']) - len(keep), 'of', len(D['w']), 'standing on the tracks where trams and trains drive: gone')
    if len(keep) < len(D['w']):
        D['w'] = keep
        open(f, 'w').write(json.dumps(D, separators=(',', ':')) + '\n')
    HUNG, gone = 68, 0
    for f in sorted(glob.glob(os.path.join(C.OUT, 'bm', '*.json'))):
        v = json.load(open(f))
        a = v.get('lamps') or []
        if not a:
            continue
        d = on.query(np.array(a, float).reshape(-1, 5)[:, 1:3])[0]
        out = [i for i in range(len(d)) if d[i] < 1.75 and a[5 * i] != HUNG]
        if out:
            gone += len(out)
            v['lamps'] = [x for i in range(len(d)) if i not in out for x in a[5 * i:5 * i + 5]]
            open(f, 'w').write(json.dumps(v, separators=(',', ':')))
    print(gone, 'lamps, bins and posts in the way of one: gone')


if __name__ == '__main__':
    {'clear': clear, 'fetch': fetch, 'ways': ways, 'apart': apart, 'gaps': gaps, 'times': times}[sys.argv[1]]()
