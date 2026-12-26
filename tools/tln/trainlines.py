"""Tallinn's orange trains as they drive: Riga's tool (tools/riga/lines.py, which says how) on Tallinn's three ways out of the main station: into public/data/tln/tramlines.json,
beside the trams.

    python3 -I tools/tln/rails.py railway            (first: the railway's tracks beside the trams')
    python3 -I tools/tln/platforms.py                (where they stop)
    python3 -I tools/tln/trainlines.py ways
    node tools/riga/lines-heights.mjs city=tln file=train
    python3 -I tools/tln/trainlines.py times
    node tools/riga/lines-test.mjs city=tln          (and lines-clear.mjs, tramlines.py clear,greens, as for the trams)

The main station is the end of every line, so a train comes in (one line of the file), stands at its platform, and goes out again the other way as a train of
another line that begins where it stands: that one's front is where the first one's tail was, `first` nodes from its beginning, at the very second the other is
gone. Both run every EVERY seconds, so each train that comes in is followed by its own way out for ever. The line to Rapla has one track for both ways past Liiva, so the
next one there comes when the last one out has left the map.
"""
import json
import math
import os
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from shapely.geometry import LineString, Point
from shapely.ops import substring

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import railframe as C  # noqa: E402

sys.modules['common'] = C
L = C.tool('riga', 'lines')
L.NAME = 'tramlines.json'
WAYS, HEIGHTS = C.work('train-ways.json'), C.work('train-heights.json')
# the relations in and out: to Paldiski, to Tartu and Narva, to Rapla
ROUTES = {'W': (9726752, 1405182), 'E': (9725783, 1405240), 'S': (17481772, 17481773)}
LONG, EVERY = 75.4, {'W': 480, 'E': 480, 'S': 2400}        # m; s from one train to the next on each
BUFFER = 9.0                                                # m from its front to the end of the track
STAND, FIRST = 26, 8                                        # s at a stop; at the platform once it is a train out
WAIT = (90, 330)                                            # (and how long it may stand before that)
L.LONG = (LONG, 32.0)
L.TRAIN = EVERY['W']
L.NEAR_CENTRAL = (-6260, 2660, 520)


def ways():
    """The lines as they are driven, a point a metre: train-ways.json."""
    import pickle
    rel = {r['id']: r for r in json.load(open(C.osm('routes')))['elements'] if r['type'] == 'relation'}
    for r in rel.values():                                # (a platform's outline without its role is no way to drive)
        r['members'] = [m for m in r['members'] if m['type'] != 'way' or m['geometry'][0] != m['geometry'][-1]]
    N = L.Net({L.MAIN, L.YARD})
    plats = [p['g'] for p in pickle.load(open(C.work('platforms.pkl'), 'rb'))]
    out = []
    for ref, (i, o) in ROUTES.items():
        (a, _), (b, _) = L.route(rel[i]), L.route(rel[o])
        ra, rb = L.lay(N, a), L.lay(N, b)
        a, b = max(ra, key=len), max(rb, key=len)
        print(ref, 'in', [len(r) for r in ra], N.P[a[0][0]].round().tolist(), '->', N.P[a[-1][0]].round().tolist(), '; out', [len(r) for r in rb], N.P[b[0][0]].round().tolist(), '->', N.P[b[-1][0]].round().tolist(), flush=True)
        # to the end of its track, and from there back out by the shortest way onto the other route's own
        k, d = a[-1]
        while (n := N.step(k, d)) is not None and len(a) < 40000:
            k = n
            a.append((k, d))
        end = (a[-1][0], -a[-1][1])
        for j in range(150, 3000, 50):
            on = N.between(end, b[j], j + 700)
            if on:
                break
        assert on, (ref, 'no way out of the station')
        print('   the way out joins its route after', j, 'm,', len(on), 'by the tracks; the end', N.P[end[0]].round(1).tolist())
        stops = []
        for way, places, closed in ((ref + ' in', a, False), (ref + ' out', on[:-1] + b[j:], False)):
            w = L.even(N, places, way, 0, closed, np.zeros((0, 2)))
            line = LineString(w['p'])
            st = [(-2838, 4457.65), (-2838, 4461.75)]           # (Ulemiste's)
            for g in plats:
                part = line.intersection(g.buffer(2.8))
                q = [line.project(Point(p)) for h in getattr(part, 'geoms', [part]) if h.length > 20 for p in (h.coords[0], h.coords[-1])]
                if q and max(q) - min(q) > 100 and Point(w['p'][-1 if way.endswith('in') else 0]).distance(g) > 300:
                    p = line.interpolate((min(q) + max(q)) / 2)
                    st.append((p.x, p.y))
            w['stops'] = [list(p) for p in st if line.distance(Point(p)) < 1.2]
            print('   ', way, 'stops', [[round(v) for v in p] for p in w['stops']])
            out.append(w)
    json.dump(out, open(WAYS, 'w'))


class Train(L.Line):
    """A line of trains with its end at the main station: `first` the node its front begins at, `last` how long it stands at its last one."""
    first, last = 0, 0

    def run(self):
        v = self.limit.copy()
        v[list(self.stops)] = 0
        v[:self.first + 1] = 0
        if self.last:
            v[-1] = 0
        k2 = 2 * L.ACC[0] * self.ds
        for i in range(self.first + 1, self.n):
            v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + k2)) if self.first or i > 1 else v[i]
        for i in range(self.n - 2, self.first, -1):
            v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + k2))
        self.v = np.round(v * 10).astype(int)
        self.v[(self.v == 0) & (v > 0)] = 1
        self.clock()

    def clock(self):
        v = self.v / 10
        dt = np.zeros(self.n - 1)
        f = self.first
        dt[f:] = 2 * self.ds / (v[f:-1] + v[f + 1:])
        for k, w in self.stops.items():
            dt[k] += w
        if f:
            dt[f] += FIRST
        self.t = np.r_[0, dt.cumsum()]

    def busy(self):
        k = int(math.ceil(LONG / self.ds))
        end = self.t[-1] + (self.last or 6)
        a = self.t[:self.n]
        tail = np.r_[self.t, np.full(k + 1, end)]
        rest = np.zeros(self.n)
        for q, w in [*self.stops.items(), *([(self.first, FIRST)] if self.first else [])]:
            rest[max(0, q - k)] = w
        return a, tail[np.arange(self.n) + k] + rest


def times():
    W, Q = json.load(open(WAYS)), json.load(open(HEIGHTS))
    lines = []
    for w, y, kind in zip(W, Q['y'], Q['kind']):
        p, y = np.array(w['p']), np.array(y)
        # (two squares of the map on the way to Rapla are empty, with no ground: over them as the ground goes on to both sides)
        off = maximum_filter1d((y < 1).astype(int), 13) > 0
        y = np.interp(np.arange(len(y)), np.flatnonzero(~off), y[~off]).tolist()
        s = np.r_[0, np.hypot(*np.diff(p, axis=0).T).cumsum()]
        ds = L.STEP[0]
        if w['line'].endswith(' in'):
            # (its last node is where its front stands: BUFFER m and up to a step from the end of the track)
            n = int((s[-1] - BUFFER) // ds)
            keep = s <= n * ds + 0.5
            front = n * ds
            here = np.array([np.interp(front, s, p[:, 0]), np.interp(front, s, p[:, 1])])
            w = dict(w, p=np.r_[p[keep], [here]].tolist() if s[keep][-1] < front - 1e-3 else p[keep].tolist())
            y, kind = (y[:keep.sum()] + [y[keep.sum() - 1]])[:len(w['p'])], (kind[:keep.sum()] + [kind[keep.sum() - 1]])[:len(w['p'])]
        else:
            # (its first node lies so that its front begins `first` nodes on, where the other's tail stands)
            line = LineString(p)
            f = math.ceil(LONG / ds)
            at = line.project(Point(lines[-1].p[-1])) - (f * ds - LONG)
            assert at >= 0, (w['line'], at)
            g = np.array(substring(line, at, line.length).coords)
            k = np.searchsorted(s, at)
            y, kind = y[max(0, k - 1):], kind[max(0, k - 1):]
            m = min(len(g), len(y))
            w = dict(w, p=g[:m].tolist())
            y, kind = y[:m], kind[:m]
        l = Train(w, y, kind)
        l.holds, l.every = [], EVERY[w['line'].split()[0]]
        for k in l.stops:
            l.stops[k] = STAND
        if w['line'].endswith(' in'):
            l.last = sum(WAIT) / 2
        else:
            l.first = f
            l.stops = {k: v for k, v in l.stops.items() if k > f + 40}
        l.run()
        lines.append(l)
        print(l.ref, f'{l.n * l.ds / 1000:.1f} km, {len(l.stops)} stops, {l.t[-1] / 60:.1f} min, {l.n * l.ds / l.t[-1] * 3.6:.0f} km/h; front begins', l.p[l.first].round(1).tolist(), 'ends', l.p[-1].round(1).tolist(), 'heights', l.y.min(), l.y.max(), flush=True)
    # how far the two trains that are one lie apart where they change places
    for a, b in zip(lines[::2], lines[1::2]):
        k = LONG / b.ds
        print(a.ref, 'and the way out: the fronts', round(float(np.hypot(*(a.p[-1] - np.array([np.interp(b.first - k, np.arange(b.n), b.p[:, 0]), np.interp(b.first - k, np.arange(b.n), b.p[:, 1])])))), 2), 'm from the other one\'s tail')
    P = [L.Part(l) for l in lines]
    n = len(P)
    F = {}
    for i in range(n):
        for j in range(i, n):
            # (one's every time is so many of the other's: what counts is the difference within the shorter)
            m = min(lines[i].every, lines[j].every)
            F[i, j] = L.forbidden(P[i], P[j], m, last=j == i + 1 and i % 2 == 0)
            F[j, i] = F[i, j][(-np.arange(m)) % m]
    print('differences free', [[f'{int((F[i, j] == 0).sum())}/{len(F[i, j])}' for j in range(n)] for i in range(n)])
    # each comes in at x, stands w seconds, goes out: no two on one place, and they come and go as evenly as can be
    rnd = np.random.default_rng(12)
    m = 400000
    each = np.array([l.every for l in lines[::2]])
    x, w = rnd.integers(0, each, (m, 3)), rnd.integers(*WAIT, (m, 3))
    x[:, 0] = 0
    at = np.empty((m, 6), int)
    for r in range(3):
        at[:, 2 * r] = x[:, r]
        at[:, 2 * r + 1] = (x[:, r] + np.ceil(lines[2 * r].t[-1]).astype(int) + w[:, r]) % each[r]
    bad = np.zeros(m)
    for i in range(6):
        for j in range(i + 1, 6):
            bad += F[i, j][(at[:, j] - at[:, i]) % len(F[i, j])]
    come = np.sort(np.stack([(at[:, 2 * r] + lines[2 * r].t[-1]) % each.min() for r in range(3)] + [at[:, 2 * r + 1] % each.min() for r in range(3)], 1), axis=1)
    gap = np.minimum(np.diff(come, axis=1).min(1), come[:, 0] + each.min() - come[:, -1])
    k = int(np.argmax(gap - 0.05 * np.abs(w - 200).sum(1) / 3 - 1000 * bad))
    print('places taken twice', bad[k], '; free choices', int((bad == 0).sum()), 'of', m, '; at least', round(float(gap[k])), 's between two that come or go; they stand', w[k].tolist(), 's')
    assert bad[k] == 0
    out = []
    for r in range(3):
        i, o = lines[2 * r], lines[2 * r + 1]
        i.at = float(at[k, 2 * r])
        out_at = i.at + float(i.t[-1]) + float(w[k, r])
        i.last = float(w[k, r])
        o.at = out_at % o.every
        out += [i, o]
    f = os.path.join(C.OUT, L.NAME)
    had = [d for d in json.load(open(f)) if d['tram']]
    L.save(out)
    mine = json.load(open(f))
    for l, d in zip(out, mine):
        d['ref'] = l.ref.split()[0]
        if l.last:
            d['stops'] += [l.n - 1, round(l.last, 2)]
        if l.first:
            d['first'] = l.first
            d['stops'] = [l.first, FIRST] + d['stops']
        d['at'] = round(l.at, 2)
        print(l.ref, math.ceil((l.t[-1] + l.last) / l.every), 'trains')
    open(f, 'w').write(json.dumps(had + mine, separators=(',', ':')) + '\n')
    print(L.NAME, len(had), 'trams\' lines and', len(mine), 'of trains,', os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__':
    for step in sys.argv[1].split(','):
        print('----', step, flush=True)
        {'ways': ways, 'times': times}[step]()
