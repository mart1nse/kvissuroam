#!/usr/bin/env python3
"""What lies under a bridge (Martin, 24 Dec 2026: "Do in the new cities the usual underpass and overpass audit. Aero photo painted
belo bridge etc.").

    python3 tools/hel/under.py [sx_sz ...]        (2 minutes; the last of the steps that write bm/ and cover/: after cover.py)

The registers and the photo know one level. Under a bridge the other tools leave a hole as wide as the bridge: no outline of the
street below, no median, no verge, the metres there tarmac as the bridge over them is, and the lower street's line wandering where it
had no edges to keep between. So the lower level is carried across from both sides here, over the finished files, which needs none of
the downloads:
  - each street that passes under goes on between its own two edges as they come in on one side and go out on the other;
  - a median or a verge goes on as grass for as far as light and rain come in (EDGE), then as the gravel that lies under bridges;
  - what is paved on both sides stays paved;
  - the lower streets' lines are drawn straight on from where they go in to where they come out.
Written: shapes in cover/<square>.bin with UNDER (8) in their kind, painted last and only under a bridge (src/world/roadtex.js); the
surfaces the wheels feel, as runs of the same file; the lines, and `land` on the bridges over water (their banks had the top's road
painted on them too), in vectors.json. It can be run again: what it wrote before is taken out first.
The road tracks' own ground (KEEP) is left alone.
"""
import gzip
import json
import math
import os
import struct
import sys

import cv2
import numpy as np
import shapely

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'hel')
S, G0, PX = 640, -800, 0.25
UNDER, PLAIN, LOOSE, LAWN, DRIVE = 8, 8, 9, 14, 13            # (8 + coverfile.js's kinds; LAWN, 8 + 6, and DRIVE, 8 + FLOOR, are the street's own colour and the lawns')
GRASS, PAVED, GRAVEL, DIRT, WATER, TAR = 0, 1, 2, 3, 4, 5
FINE = 0.17                                                   # m between the points a row is looked at in: no cell is missed
MARGIN, CLOSE = 2.0, 3.0
EDGE = 2.6                                                    # m that grass comes in under a bridge
KEEP = [shapely.box(-450, -8800, 550, -8000)]                 # Vantaa's kart track; the Thunder's course is read from keep.json
META = json.load(open(f'{OUT}/meta.json'))


# ------------------------------------------------------------------ the squares' files
class Square:
    def __init__(s, k):
        s.k, s.x0, s.z0 = k, G0 + k[0] * S, G0 + k[1] * S
        n = '%d_%d' % k
        f = f'{OUT}/sec/{n}.kvs'
        s.there = os.path.exists(f)
        if not s.there:
            return
        b = gzip.decompress(open(f, 'rb').read())
        nh = META['height']['n']
        s.H = np.frombuffer(b, '<u2', nh * nh, 32).reshape(nh, nh) * META['height']['scale'] + META['height']['offset']
        s.U0 = np.frombuffer(b, 'u1', S * S, 32 + nh * nh * 2).reshape(S, S)
        s.U = s.U0.copy()
        s.bm = json.load(open(f'{OUT}/bm/{n}.json')) if os.path.exists(f'{OUT}/bm/{n}.json') else {}
        s.shapes, s.new = [], []
        s.file = f'{OUT}/cover/{n}.bin'
        if os.path.exists(s.file):
            b = gzip.decompress(open(s.file, 'rb').read())
            nr, o = struct.unpack_from('<I', b, 0)[0], 4
            flat, at = s.U.ravel(), 0
            for skip, ln, v in np.frombuffer(b, np.dtype([('s', '<u2'), ('n', 'u1'), ('v', 'u1')]), nr, 4).tolist():
                at += skip
                flat[at:at + ln] = v
                at += ln
            o += nr * 4
            m = struct.unpack_from('<H', b, o)[0]
            o += 2
            for _ in range(m):
                kind, way, q = struct.unpack_from('<BBH', b, o)
                o += 4
                R = []
                for _ in range(q):
                    p = struct.unpack_from('<H', b, o)[0]
                    R.append(np.frombuffer(b, '<i2', p * 2, o + 2).reshape(-1, 2))
                    o += 2 + p * 4
                if kind < UNDER:
                    s.shapes.append((kind, way, R))

    def write(s):
        """The runs anew from what the metres are now against the square's own file, and the shapes."""
        u, u0 = s.U.ravel(), s.U0.ravel()
        d = np.flatnonzero(u != u0)
        runs, at = [], 0
        if len(d):
            cut = np.flatnonzero((np.diff(d) != 1) | (u[d[1:]] != u[d[:-1]])) + 1
            for part in np.split(d, cut):
                a, e, v = int(part[0]), int(part[-1]) + 1, int(u[part[0]])
                while a - at > 65535:
                    runs.append((65535, 0, 0))
                    at += 65535
                while a < e:
                    n = min(255, e - a)
                    runs.append((a - at, n, v))
                    a += n
                    at = a
        b = [struct.pack('<I', len(runs)), b''.join(struct.pack('<HBB', *r) for r in runs), struct.pack('<H', len(s.shapes) + len(s.new))]
        for kind, way, R in s.shapes + s.new:
            b.append(struct.pack('<BBH', kind, way, len(R)))
            for r in R:
                b.append(struct.pack('<H', len(r)) + np.asarray(r).astype('<i2').tobytes())
        z = gzip.compress(b''.join(b), 9, mtime=0)
        if not os.path.exists(s.file) or open(s.file, 'rb').read() != z:
            open(s.file, 'wb').write(z)
            return 1
        return 0


SQ = {}


def square(k):
    if k not in SQ:
        SQ[k] = Square(k)
    return SQ[k]


def around(x0, z0, x1, z1):
    r = lambda v: math.floor((v - G0) / S)
    for sx in range(r(x0), r(x1) + 1):
        for sz in range(r(z0), r(z1) + 1):
            q = square((sx, sz))
            if q.there:
                yield q


def ground(x, z):
    q = square((math.floor((x - G0) / S), math.floor((z - G0) / S)))
    return float(q.H[min(S // 2, round((z - q.z0) / 2)), min(S // 2, round((x - q.x0) / 2))]) if q.there else None


# ------------------------------------------------------------------ the bridges
def outline(d, more=0.5):
    P = np.asarray([p[:2] for p in d['pts']], float)
    t = np.array([P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)] for i in range(len(P))])
    t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]
    w = (np.asarray(d['ws'], float) if d.get('ws') else np.full(len(P), d['hw'])) + more
    n = np.c_[-t[:, 1], t[:, 0]] * w[:, None]
    return shapely.Polygon(np.r_[P + n, (P - n)[::-1]]).buffer(0)


def top(d, x, z):
    P = np.asarray([p[:2] for p in d['pts']], float)
    y = np.array([(p[2] + p[-1]) / 2 for p in d['pts']])
    a, e = P[:-1], np.diff(P, axis=0)
    t = np.clip((((x, z) - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1)
    j = int(np.argmin(np.hypot(*(a + e * t[:, None] - (x, z)).T)))
    return y[j] + (y[j + 1] - y[j]) * t[j]


def polys(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0.4]


# ------------------------------------------------------------------ one group of bridges
class Place:
    """The ground round a group of bridges, a cell of PX m each: what it is, and where the hole is."""

    def __init__(s, hole, decks):
        x0, z0, x1, z1 = hole.bounds
        s.x0, s.z0 = math.floor(x0) - 12, math.floor(z0) - 12
        s.w, s.h = int((math.ceil(x1) + 12 - s.x0) / PX), int((math.ceil(z1) + 12 - s.z0) / PX)
        s.hole, s.decks = hole, decks
        s.kind = np.full((s.h, s.w), 255, 'uint8')
        k = int(1 / PX)
        for q in around(s.x0, s.z0, s.x0 + s.w * PX, s.z0 + s.h * PX):
            a0, b0 = max(q.x0, s.x0), max(q.z0, s.z0)
            a1, b1 = min(q.x0 + S, s.x0 + s.w // k), min(q.z0 + S, s.z0 + s.h // k)
            u = q.U[int(b0 - q.z0):int(b1 - q.z0), int(a0 - q.x0):int(a1 - q.x0)]
            s.kind[int(b0 - s.z0) * k:int(b1 - s.z0) * k, int(a0 - s.x0) * k:int(a1 - s.x0) * k] = np.repeat(np.repeat(u, k, 0), k, 1)
        drive = np.zeros((s.h, s.w), 'uint8')
        for q in around(s.x0, s.z0, s.x0 + s.w * PX, s.z0 + s.h * PX):
            if q.bm.get('drive'):
                one = np.zeros_like(drive)
                s.fill(one, [np.asarray(r, float).reshape(-1, 2) / 10 + (q.x0, q.z0) for r in q.bm['drive']])
                drive |= one
        s.inside = np.zeros_like(drive)
        for p in polys(hole):
            s.fill(s.inside, [np.asarray(p.exterior.coords), *[np.asarray(r.coords) for r in p.interiors]])
        s.drive = drive & ~s.inside & 1
        s.sd = (cv2.distanceTransform(s.drive, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - s.drive, cv2.DIST_L2, 5)) * PX if s.drive.any() else np.full(drive.shape, -99, 'float32')
        s.near = np.full(drive.shape, 1e9, 'float32')
        s.cls = np.full(drive.shape, 255, 'uint8')            # what is carried in under the bridge, by the nearest way through

    def fill(s, im, rings, v=1):
        cv2.fillPoly(im, [np.round((np.asarray(r) - (s.x0, s.z0)) / PX * 16 - 8).astype(np.int32) for r in rings], v, shift=4)

    def across(s, c, d, reach, long=1e9):
        """The hole and what lies before it on both sides, seen along `d` through `c`: rows across, cells along."""
        n = np.array([-d[1], d[0]])
        half = math.hypot(s.w, s.h) * PX
        L = int(min(half, long / 2 + reach + 20) / FINE)
        U, V = np.arange(-L, L + 1) * FINE, np.arange(-int(reach / FINE), int(reach / FINE) + 1) * FINE
        X = c[0] + U[None] * d[0] + V[:, None] * n[0]
        Z = c[1] + U[None] * d[1] + V[:, None] * n[1]
        mx, mz = ((X - s.x0) / PX - 0.5).astype('float32'), ((Z - s.z0) / PX - 0.5).astype('float32')
        near = lambda im, out: cv2.remap(im, mx, mz, cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=out)
        return U, V, near(s.inside, 0) > 0, near(s.kind, 255), cv2.remap(s.sd, mx, mz, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=-99), mx, mz


def through(place, roads, log):
    """The ways through under the group: [(A, B, its pieces [(road, from, to)])], A and B 2 m outside. A street that is several lines
    end to end is one way; and the ends of those that stop under there, as strips as wide as the map has them."""
    P, stop = [], []
    for r in roads:
        ln = r['ln']
        cut = ln.intersection(place.hole)
        iv = sorted(tuple(sorted((ln.project(shapely.Point(g.coords[0])), ln.project(shapely.Point(g.coords[-1]))))) for g in getattr(cut, 'geoms', [cut]) if g.geom_type == 'LineString' and g.length > 0.3)
        got = []
        for a, b in iv:
            if got and a - got[-1][1] < 6:
                got[-1][1] = b
            else:
                got.append([a, b])
        for a, b in got:
            m = ln.interpolate((a + b) / 2)
            D = [d for d, sh in place.decks if sh.distance(m) < 0.6]
            g = ground(m.x, m.y)
            if g is None or D and min(top(d, m.x, m.y) for d in D) - g < 2.2:
                log['level'] += 1
                continue
            P.append({'r': r, 'a': a, 'b': b, 'in': a > 0.05, 'out': b < ln.length - 0.05})      # (does the line go on past the hole at its start, at its end)
    key = lambda c: (round(c[0], 1), round(c[1], 1))
    ends = {}
    for i, p in enumerate(P):
        for side, open_ in ((0, p['in']), (1, p['out'])):
            if not open_:
                c = p['r']['pts'][0 if side == 0 else -1]
                ends.setdefault(key(c), []).append((i, side))

    def heading(p, side):
        """The way a piece runs at one of its ends, outwards."""
        ln, L = p['r']['ln'], p['r']['ln'].length
        u, v = (np.array(ln.interpolate(t).coords[0]) for t in ((min(4.0, L), 0.0) if side == 0 else (max(0.0, L - 4.0), L)))
        return (v - u) / max(1e-6, math.dist(u, v))
    ways, used = [], set()
    for i, p in enumerate(P):
        if i in used or not (p['in'] or p['out']):
            continue
        chain, at, side = [(i, 0 if p['in'] else 1)], i, 1 if p['in'] else 0      # (piece, the end it is come into by)
        while not (P[at]['out'] if side == 1 else P[at]['in']):
            h = heading(P[at], side)
            best = None
            for j, e in ends.get(key(P[at]['r']['pts'][0 if side == 0 else -1]), ()):
                if j == at or any(j == q for q, _ in chain):
                    continue
                c = -float(h @ heading(P[j], e))
                if c > 0.6 and (best is None or c > best[0]):
                    best = (c, j, e)
            if best is None:
                break
            chain.append((best[1], best[2]))
            at, side = best[1], 1 - best[2]
        else:
            for j, _ in chain:
                used.add(j)
            f, e0 = P[chain[0][0]], chain[0][1]
            t = P[chain[-1][0]]
            A = f['r']['ln'].interpolate(max(0, f['a'] - MARGIN) if e0 == 0 else min(f['r']['ln'].length, f['b'] + MARGIN))
            B = t['r']['ln'].interpolate(min(t['r']['ln'].length, t['b'] + MARGIN) if side == 1 else max(0, t['a'] - MARGIN))
            ways.append((np.array(A.coords[0]), np.array(B.coords[0]), [(P[j]['r'], P[j]['a'], P[j]['b']) for j, _ in chain]))
    for i, p in enumerate(P):
        if i not in used:
            log['ends under'] += 1
            c = [p['r']['ln'].interpolate(t) for t in np.r_[np.arange(max(0, p['a'] - 1), p['b'], 1.0), min(p['b'] + 1, p['r']['ln'].length)]]
            stop.append(shapely.LineString(c).buffer(p['r']['w'] / 2, cap_style='flat'))
    return ways, stop


def carry(place, roads, log):
    """What lies under the group, into place.cls, by the nearest way through; the strips of what ends there; the lines to set right."""
    ways, strips = through(place, roads, log)
    fixes = []
    for A, B, pieces in ways:
        w, long = max(r['w'] for r, _, _ in pieces), sum(b - a for _, a, b in pieces)
        l = math.dist(A, B)
        if l < 2 or long > 1.35 * l:
            log['bends under'] += 1
            for r, a, b in pieces:
                strips.append(shapely.LineString([r['ln'].interpolate(t) for t in np.r_[np.arange(max(0, a - 1), b, 1.0), min(b + 1, r['ln'].length)]]).buffer(r['w'] / 2, cap_style='flat'))
            continue
        reach = max(14.0, min(40.0, w / 2 + 14))
        A0, B0, d = A, B, (B - A) / l
        # (the map's line can enter by one side of its lane and leave by the other: the way that brings the tarmac's edges together)
        got = sides(place, (A + B) / 2, d, l, reach)
        if got is None:
            continue
        V, sa, sb = got['V'], got['sa'], got['sb']
        k = np.abs(V) < min(reach, w / 2 + 9)
        on = lambda s_, dv: np.interp(V[k] + dv, V, np.clip(s_, -2.5, 2.5))
        best = max(((-np.abs(on(sa, -v / 2) - on(sb, v / 2)).mean() - 0.03 * abs(v), v) for v in np.arange(-7, 7.01, 0.25)))
        if not (sa[k] > 0).any() or not (sb[k] > 0).any():
            best = (0, 0.0)
            log['one side' if (sa[k] > 0).any() or (sb[k] > 0).any() else 'no edges'] += 1
        n = np.array([-d[1], d[0]])
        A, B = A - n * best[1] / 2, B + n * best[1] / 2
        l = math.dist(A, B)
        d = (B - A) / l
        got = sides(place, (A + B) / 2, d, l, reach) or got
        V, sa, sb = got['V'], got['sa'], got['sb']
        if not (sa > 0).any() and not (sb > 0).any():
            sa = sb = w / 2 - np.abs(V)
        elif not (sa[np.abs(V) < w / 2 + 3] > 0).any():
            sa = sb
        elif not (sb[np.abs(V) < w / 2 + 3] > 0).any():
            sb = sa
        log['streets'] += 1
        # its own middle, among the lanes beside it
        run = np.flatnonzero((sa + sb > 0) & (np.abs(V) < w / 2 + 6))
        mid = 0.0
        if len(run):
            q = min(np.split(run, np.flatnonzero(np.diff(run) > 1) + 1), key=lambda t: np.abs(V[t]).min())
            mid = float(np.clip(V[q].mean(), -5, 5))
        # (and always a lane of its own from one side to the other, where a junction right at the bridge leaves nothing to match)
        lane = []
        for s_ in (sa, sb):
            t = np.flatnonzero(s_ > 0)
            t = min(np.split(t, np.flatnonzero(np.diff(t) > 1) + 1), key=lambda t: np.abs(V[t]).min()) if len(t) else t
            if not len(t) or np.abs(V[t]).min() > 3 or (len(t) * FINE > w + 5):
                lane.append((0.0, w / 2))
            else:
                lane.append((float(V[t].mean()), min(w / 2, len(t) * FINE / 2)))
        n, h = np.array([-d[1], d[0]]), max(1.5, min(lane[0][1], lane[1][1]) - 0.2)
        strips.append(shapely.LineString([A + n * lane[0][0], B + n * lane[1][0]]).buffer(h, cap_style='flat'))
        fixes.append((pieces, A0, B0))
        idx = np.arange(len(got['U']))
        for v in np.flatnonzero(got['ok']):
            j = idx[got['ea'][v]:got['eb'][v] + 1]
            row(place, got['mx'][v, j], got['mz'][v, j], (j - got['ea'][v]) * FINE, (got['eb'][v] - j) * FINE, got['ka'][v], got['kb'][v], abs(V[v] - mid), sa[v], sb[v])
    # where no street passes: straight across each bridge
    for d, sh in place.decks:
        ln = shapely.LineString([p[:2] for p in d['pts']])
        for t in np.arange(0, ln.length, FINE):
            p, q = (np.array(ln.interpolate(v).coords[0]) for v in (max(0, t - 0.5), min(ln.length, t + 0.5)))
            e = (q - p) / max(1e-6, math.dist(p, q))
            c, n = np.array(ln.interpolate(t).coords[0]), np.array([-e[1], e[0]])
            U = np.arange(-int(60 / FINE), int(60 / FINE) + 1) * FINE
            mx, mz = (c[0] + U * n[0] - place.x0) / PX - 0.5, (c[1] + U * n[1] - place.z0) / PX - 0.5
            ix, iz = np.round(mx).astype(int), np.round(mz).astype(int)
            on = (ix >= 0) & (iz >= 0) & (ix < place.w) & (iz < place.h)
            h = np.zeros(len(U), bool)
            h[on] = place.inside[iz[on], ix[on]] > 0
            m0 = len(U) // 2
            if not h[m0]:
                continue
            a = m0 - np.argmax(~h[m0::-1]) + 1 if (~h[m0::-1]).any() else 0
            b = m0 + np.argmax(~h[m0:]) - 1 if (~h[m0:]).any() else len(U) - 1
            m = int(MARGIN / FINE)
            get = lambda i: place.kind[iz[i], ix[i]] if 0 <= i < len(U) and on[i] else 255
            j = np.arange(a, b + 1)
            row(place, mx[j], mz[j], (j - a) * FINE, (b - j) * FINE, get(a - m), get(b + m), 45.0)
    return strips, fixes


def sides(place, c, d, l, reach):
    """The hole seen along `d` through `c`, row by row: where each goes in and comes out, and what lies 2 m before that on both sides."""
    U, V, hole, kind, sd, mx, mz = place.across(c, d, reach, l)
    i0 = len(U) // 2
    ha, hb = i0 - int(l / 2 / FINE), i0 + int(l / 2 / FINE)
    ea, eb = np.full(len(V), -1), np.full(len(V), -1)
    for q in range(len(V)):
        h = np.flatnonzero(hole[q])
        if not len(h):
            continue
        best = max(np.split(h, np.flatnonzero(np.diff(h) > 6 / FINE) + 1), key=lambda t: min(t[-1], hb) - max(t[0], ha))
        if min(best[-1], hb) - max(best[0], ha) > 0:
            ea[q], eb[q] = best[0], best[-1]
    ok = ea >= 0
    if ok.sum() < 8:
        return None
    m, rows = int(MARGIN / FINE), np.arange(len(V))
    ia, ib = np.maximum(ea - m, 0), np.minimum(eb + m, len(U) - 1)
    sa, sb, ka, kb = sd[rows, ia], sd[rows, ib], kind[rows, ia], kind[rows, ib]
    sa, sb = np.where(ok, sa, -9), np.where(ok, sb, -9)
    return {'U': U, 'V': V, 'ok': ok, 'ea': ea, 'eb': eb, 'sa': sa, 'sb': sb, 'ka': even(ka), 'kb': even(kb), 'mx': mx, 'mz': mz}


def even(k, n=7):
    """The commonest of each row's neighbours: a metre's step in what lies outside is no stripe right through."""
    votes = np.stack([np.convolve(k == v, np.ones(2 * n + 1), 'same') for v in (GRASS, PAVED, GRAVEL, DIRT, WATER, 255)])
    return np.array([GRASS, PAVED, GRAVEL, DIRT, WATER, 255], 'uint8')[votes.argmax(0)]


RNG = np.random.default_rng(5)
RAG = cv2.resize(RNG.random((97, 97)).astype('float32'), (97 * 6, 97 * 6), interpolation=cv2.INTER_CUBIC)      # (the grass's end is no straight line)


def row(place, mx, mz, da, db, ka, kb, off, sa=-9.0, sb=-9.0):
    """One way through the hole: each cell is told by the nearer side."""
    ix, iz = np.round(mx).astype(int), np.round(mz).astype(int)
    on = (ix >= 0) & (iz >= 0) & (ix < place.w) & (iz < place.h)
    ix, iz, da, db = ix[on], iz[on], da[on], db[on]
    d = np.full(len(ix), off + 0.01, 'float32')
    t = d < place.near[iz, ix]
    if not t.any():
        return
    ix, iz, da, db = ix[t], iz[t], da[t], db[t]
    tar = max(-3.0, min(3.0, sa)) * (db + 0.1) + max(-3.0, min(3.0, sb)) * (da + 0.1) > 0
    if ka == 255 or ka == WATER:
        ka = kb if kb not in (255, WATER) else GRAVEL
    if kb == 255 or kb == WATER:
        kb = ka
    k, dn = np.where(da <= db, ka, kb), np.minimum(da, db)
    wide = da + db
    reach = EDGE + 2.2 * (RAG[iz % 582, ix % 582] - 0.5)
    k = np.where((k == GRASS) & (wide > 9) & (dn > reach), GRAVEL, k)
    k = np.where(k == DIRT, GRAVEL, k)
    k = np.where(tar, TAR, k)
    place.near[iz, ix] = d[t]
    place.cls[iz, ix] = k


def rings(mask, place, tidy=0.18):
    """The outlines of a mask's areas in metres."""
    m = cv2.morphologyEx(mask.astype('uint8'), cv2.MORPH_OPEN, np.ones((3, 3), 'uint8'))
    cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    P = []
    for i, c in enumerate(cs):
        if hi[0][i][3] >= 0 or len(c) < 8:
            continue
        holes, j = [], hi[0][i][2]
        while j >= 0:
            if len(cs[j]) >= 8:
                holes.append(cs[j][:, 0])
            j = hi[0][j][0]
        P.append(shapely.Polygon((c[:, 0] + 0.5) * PX + (place.x0, place.z0), [(h + 0.5) * PX + (place.x0, place.z0) for h in holes]).buffer(0))
    g = shapely.union_all(P) if P else shapely.Polygon()
    return shapely.simplify(g.buffer(PX / 2 + 0.3, 2).buffer(-0.3, 2), tidy) if not g.is_empty else g


def put(kind, g):
    """A shape into the squares it lies in."""
    if g.is_empty:
        return
    x0, z0, x1, z1 = g.bounds
    for q in around(x0, z0, x1, z1):
        p = polys(shapely.intersection(g, shapely.box(q.x0 - 2, q.z0 - 2, q.x0 + S + 2, q.z0 + S + 2)))
        R = [np.round((np.asarray(r.coords)[:-1] - (q.x0, q.z0)) * 10).astype(int) for a in p for r in (a.exterior, *a.interiors)]
        R = [r[np.r_[True, np.any(r[1:] != r[:-1], axis=1)]] for r in R]
        R = [r for r in R if len(r) > 2]
        if R:
            q.new.append((kind, 0, R))


def main():
    only = {tuple(int(v) for v in a.split('_')) for a in sys.argv[1:] if '_' in a}
    f = f'{OUT}/vectors.json'
    V = json.load(open(f))
    keep = KEEP + [shapely.Polygon(k['ring']).buffer(0) for k in json.load(open(os.path.join(ROOT, 'tools/hel/keep.json')))]
    decks = [(d, outline(d)) for d in V['decks'] if d['k'] == 1 and not d.get('wall')]
    shut = shapely.union_all([s.buffer(CLOSE, 2) for _, s in decks]).buffer(-CLOSE + 0.01, 2).union(shapely.union_all([s for _, s in decks]))
    groups = [g for g in polys(shut)]
    tree = shapely.STRtree([s for _, s in decks])
    R = [r for r in V['roads'] if len(r['pts']) > 1 and r['type'] != 'Rada' and r.get('e', 0) != 1]
    for r in R:
        r['ln'] = shapely.LineString([p[:2] for p in r['pts']])
    rt = shapely.STRtree([r['ln'] for r in R])
    log = dict.fromkeys(('streets', 'level', 'ends under', 'bends under', 'no edges', 'one side'), 0)
    moved, seen, area = [], 0, np.zeros(5)
    for g in groups:
        x0, z0, x1, z1 = g.bounds
        if only and not any((sx, sz) in only for sx in range(math.floor((x0 - G0) / S), math.floor((x1 - G0) / S) + 1) for sz in range(math.floor((z0 - G0) / S), math.floor((z1 - G0) / S) + 1)):
            continue
        mine = [decks[i] for i in tree.query(g, predicate='intersects')]
        P = Place(g, mine)
        strips, fixes = carry(P, [R[i] for i in rt.query(g, predicate='intersects')], log)
        moved += fixes
        road = np.zeros_like(P.inside)
        for s in strips:
            for p in polys(s):
                P.fill(road, [np.asarray(p.exterior.coords)])
        free = P.inside > 0
        wet = P.kind == WATER
        for k in keep:
            if k.intersects(g):
                m = np.zeros_like(P.inside)
                for p in polys(k):
                    P.fill(m, [np.asarray(p.exterior.coords)])
                free &= m == 0
        c5 = np.stack([cv2.blur((P.cls == v).astype('float32'), (5, 5)) for v in (GRASS, PAVED, GRAVEL, TAR)])       # (evened: no single cells)
        cls = np.where(P.cls == 255, 255, np.array([GRASS, PAVED, GRAVEL, TAR], 'uint8')[c5.argmax(0)])
        road = ((road > 0) | (cls == TAR)) & free
        cls = np.where(road, PAVED, cls)
        soft = free & ~wet
        place_ = lambda m: rings(m, P)
        put(PLAIN, rings(free, P, 0.1))
        for kind, m in ((LAWN, soft & (cls == GRASS)), (LOOSE, soft & (cls == GRAVEL)), (DRIVE, road)):
            if m.any():
                put(kind, place_(m))
        # the metres the wheels feel: by the cell's middle
        k = int(1 / PX)
        c1 = np.where(soft & (cls != 255), cls, 255)[k // 2::k, k // 2::k]
        for q in around(P.x0, P.z0, P.x0 + P.w * PX, P.z0 + P.h * PX):
            a0, b0, a1, b1 = max(q.x0, P.x0), max(q.z0, P.z0), min(q.x0 + S, P.x0 + P.w // k), min(q.z0 + S, P.z0 + P.h // k)
            t = c1[int(b0 - P.z0):int(b1 - P.z0), int(a0 - P.x0):int(a1 - P.x0)]
            u = q.U[int(b0 - q.z0):int(b1 - q.z0), int(a0 - q.x0):int(a1 - q.x0)]
            np.copyto(u, t, where=(t != 255) & (u != WATER))
            q.dirty = True
        for v in (GRASS, PAVED, GRAVEL):
            area[v] += (soft & (cls == v)).sum() * PX * PX
        area[4] += road.sum() * PX * PX
        seen += 1
    # the lower streets' lines, straight on under the bridge from where they go in to where they come out: the points between moved
    # onto that way (not one where a third street joins)
    n, met = 0, {}
    for r in V['roads']:
        for p in (r['pts'][0], r['pts'][-1]):
            met[tuple(p[:2])] = met.get(tuple(p[:2]), 0) + 1
    for pieces, A, B in moved:
        d = B - A
        L2 = float(d @ d)
        for r, a, b in pieces:
            cum = np.r_[0, np.cumsum([math.dist(p[:2], q[:2]) for p, q in zip(r['pts'], r['pts'][1:])])]
            for i, p in enumerate(r['pts']):
                if a - MARGIN < cum[i] < b + MARGIN and met.get(tuple(p[:2]), 0) < 3:
                    t = float((np.array(p[:2]) - A) @ d) / L2
                    q = A + d * min(1.0, max(0.0, t))
                    if math.dist(q, p[:2]) > 0.3:
                        r['new'] = r.get('new', {})
                        r['new'][i] = [round(v, 1) for v in q]
                        n += 1
    for r in R:
        for i, p in r.pop('new', {}).items():
            r['pts'][i] = p
    for r in R:
        del r['ln']
    lands = 0
    for d, s in decks:
        if d.get('w') and not d.get('land'):
            d['land'] = 1
            lands += 1
    out = json.dumps(V, separators=(',', ':'), ensure_ascii=False)
    if not only:
        open(f, 'w').write(out)
    w = sum(q.write() for q in SQ.values() if q.there and getattr(q, 'dirty', False))
    print(seen, 'groups of bridges;', log, '\n', n, 'points of lines set straight,', lands, 'bridges over water told to be over land too;', w, 'files; under them m2 of grass, paved, gravel, streets:', area[[0, 1, 2, 4]].round())


if __name__ == '__main__':
    main()
