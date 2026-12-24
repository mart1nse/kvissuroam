"""The blasted rock behind Vantaa's kart track, made in Blender: the granite face along its north-east side and the boulders on the slopes.

    /path/to/python-with-bpy tools/hel/vantaa/blender/rocks.py        # half a minute; after ../ground.py (it stands on the map's own ground)

-> public/data/hel/bake/vantaarocks.bin: the face in pieces of some 25 m (`face0` ... and `facefar0` ..., a quarter of the triangles), each in a
frame of its own whose place is in src/world/hel/vantaarocks.json, and five boulders set down as copies by the list there.
What it looks like (pink and grey granite in blocks, dark seams where water runs, thin earth on the ledges, loose rubble at its south end) is
Martin's onboard video of September 2026; how high and how steep it stands is the National Land Survey's height model.
"""
import gzip
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'rpl', 'blender'))
import bpy                                                        # noqa: E402,F401  (first: bmesh comes with it)
import bmesh                                                      # noqa: E402
import numpy as np                                                # noqa: E402
from tracks import Kit, dim, mixed, parts, shaded, write          # noqa: E402

parts.OUT = os.path.join(ROOT, 'public', 'data', 'hel', 'bake')
parts.hold(0.45)
R = random.Random(7)
HEL = os.path.join(ROOT, 'public', 'data', 'hel')
# the foot of the face (local metres east and north), from the north; and the slopes of rubble, with how many boulders lie on each
FOOT = [(50, 520), (56, 507.5), (70, 492.5), (80, 476), (92.5, 466), (105, 454), (117.5, 441), (127.5, 430), (137.5, 415), (147.5, 402.5), (157.5, 392.5), (166, 384), (173, 376.5), (180, 370.5)]
SCREE = [([(172, 384), (182, 371), (196, 353), (206, 341), (217, 338), (222, 344), (207, 364), (190, 384), (180, 391)], 250), ([(219, 336), (223, 322), (224, 303), (214, 288), (221, 282), (232, 300), (234, 322), (227, 338)], 130),
         ([(133, 428), (143, 414), (152, 403), (165, 391), (171, 394), (158, 408), (147, 421), (139, 432)], 60), ([(100, 463), (112, 451), (124, 440), (129, 446), (117, 458), (106, 470)], 40)]
PINK, GREY, OCHRE, DARK, MOSS, EARTH = 0xd3b3a4, 0xc6bdb2, 0xd6bf9f, 0x857b73, 0x8f9156, 0xa8987a

SQ = {}
for sx in (1, 2):
    for sz in (-13, -12):
        r = gzip.open(f'{HEL}/sec/{sx}_{sz}.kvs').read(); SQ[sx, sz] = np.frombuffer(r, '<u2', 321 * 321, 32).reshape(321, 321) * 0.01 - 100


def ground(e, n):
    x, z = e, -8000 - n; sx, sz = math.floor((x + 800) / 640), math.floor((z + 800) / 640); g = SQ[sx, sz]
    a, b = (x + 800 - sx * 640) / 2, (z + 800 - sz * 640) / 2; i, j = min(int(a), 319), min(int(b), 319); a -= i; b -= j
    return float((g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b)


class Cells:
    """blocks: each place belongs to the nearest of a jittered lattice's points; how far from the seam it is, and that block's own figures"""
    def __init__(self, w, h, seed): self.w, self.h, self.seed = w, h, seed

    def __call__(self, s, y):
        i0, j0 = math.floor(s / self.w), math.floor(y / self.h); best = []
        for i in (i0 - 1, i0, i0 + 1):
            for j in (j0 - 1, j0, j0 + 1):
                q = random.Random((i * 73856093) ^ (j * 19349663) ^ self.seed); u, v = (i + q.uniform(0.12, 0.88)) * self.w, (j + q.uniform(0.12, 0.88) + 0.5 * (i % 2)) * self.h
                best.append((max(abs(s - u) / self.w, 0) ** 2 + (abs(y - v) / self.h) ** 2, u, v, [q.uniform(-1, 1) for _ in range(5)]))
        best.sort(key=lambda t: t[0])
        return math.sqrt(best[1][0]) - math.sqrt(best[0][0]), best[0][1:], best[1][1:]


big, small_ = Cells(3.4, 2.0, 11), Cells(1.25, 0.85, 5)
P = np.array(FOOT, float)
for _ in range(3):                                                # (its corners rounded)
    Q = [P[0]]
    for a, b in zip(P, P[1:]): Q += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
    P = np.array(Q + [P[-1]])
LEN = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; TOTAL = LEN[-1]
at = lambda s: (float(np.interp(s, LEN, P[:, 0])), float(np.interp(s, LEN, P[:, 1])))


def way(s):
    a, b = at(max(0, s - 2)), at(min(TOTAL, s + 2)); l = math.hypot(b[0] - a[0], b[1] - a[1]); return (b[0] - a[0]) / l, (b[1] - a[1]) / l


def measure():
    """at each metre of the foot: the ground's level there, how far in the steep part ends and how high it is there"""
    S = np.arange(0, TOTAL + 1, 1.0); out = []
    for s in S:
        e, n = at(s); t = way(s); h = (-t[1], t[0]) if ground(e - t[1] * 8, n + t[0] * 8) > ground(e + t[1] * 8, n - t[0] * 8) else (t[1], -t[0])
        y = [ground(e + h[0] * d, n + h[1] * d) for d in np.arange(-2, 14.1, 0.5)]
        end = next((k for k in range(7, len(y) - 3) if y[k + 3] - y[k] < 0.75 * 1.5), len(y) - 4)
        out.append((min(y[:4]), -2 + end * 0.5, y[end], h[0], h[1]))
    A = np.array(out); k = np.ones(7) / 7
    for c in range(5): A[:, c] = np.convolve(np.pad(A[:, c], 3, mode='edge'), k, 'valid')
    return S, A


S, A = measure()
fig = lambda s: [float(np.interp(s, S, A[:, c])) for c in range(5)]
print('the face: %.0f m long, %.1f to %.1f m high' % (TOTAL, (A[:, 2] - A[:, 0]).min(), (A[:, 2] - A[:, 0]).max()))


SLOPE = {}


def before(s, y):
    """how far into the slope the map's own ground reaches height y (it is points two metres apart, drawn straight between: a corner of it stood out of the rock)"""
    k = round(s, 1)
    if k not in SLOPE:
        (e, n), (_, _, _, hx, hn) = at(s), fig(s); D = np.arange(-2.5, 14.1, 0.25)
        SLOPE[k] = D, np.maximum.accumulate([max(ground(e + hx * d + a, n + hn * d + b) for a, b in ((0, 0), (0.7, 0), (-0.7, 0), (0, 0.7), (0, -0.7))) for d in D])
    D, G = SLOPE[k]; return float(np.interp(y, G + np.arange(len(G)) * 1e-6, D))


def point(s, t):
    """on the face: t 0 to 1 up it, 1 to 1.5 over its top and back into the slope. (e, n, y), and its colour"""
    y0, d1, y1, hx, hn = fig(s); H = y1 - y0; fade = min(1.0, s / 6, (TOTAL - s) / 9)
    up = min(t, 1.0); y = y0 - 0.35 + (H + 0.35) * up; d = -0.5 + (0.5 * d1 + 0.2) * up ** 1.25
    c0, (u0, v0, q0), (u9, v9, q9) = big(s, y); c1, (_, _, q1), _ = small_(s + 0.3 * q0[0], y); k = 0.5 + 0.5 * min(1.0, c0 / 0.13)      # (a block goes over into its neighbour within half a metre)
    out = sum(w * (0.38 * q[0] + 0.2 * q[1] * (s - u) + 0.26 * q[2] * (y - v)) for w, u, v, q in ((k, u0, v0, q0), (1 - k, u9, v9, q9))) + 0.05 * q1[0] - 0.14 * max(0.0, 1 - c0 / 0.2)
    foot = min(1.0, up * H / 0.8)
    if t > 1: k = (t - 1) / 0.5; d += k * (d1 + 1.0 - d); out *= 1 - k; y = y1 - 0.12 + (ground(*[a + b * d for a, b in zip(at(s), (hx, hn))]) + 0.05 - y1 + 0.12) * k + 0.16 * q1[3] * (1 - k)
    d -= out * foot * fade
    if t <= 1: d = min(d, before(s, y) - 0.22)
    if fade < 1:                                                  # (it sinks into the slope at its ends)
        e, n = at(s); g = ground(e + hx * d, n + hn * d); y = min(y, g + (y - g) * fade - 0.4 * (1 - fade))
    e, n = at(s); tone = mixed(mixed(GREY, PINK, 0.5 + 0.5 * q0[3]), OCHRE, max(0, q0[4]) * 0.7)
    wet = max(0.0, math.sin(s * 0.9 + 2 * math.sin(s * 0.31)) - 0.55) * (0.6 + 0.4 * math.sin(y * 3 + s)); tone = mixed(tone, DARK, min(0.75, wet * 1.5 + 0.45 * max(0.0, 1 - c0 / 0.16)))
    tone = dim(tone, 0.94 + 0.1 * q1[2] + 0.05 * q1[4])
    if t > 1: tone = mixed(tone, mixed(EARTH, MOSS, 0.5 + 0.5 * q1[2]), min(1.0, (t - 1) * 3))
    return (e + hx * d, n + hn * d, y), tone


def crease(k, most=46):
    """light runs over an edge softer than `most` degrees; a sharper one stays an edge"""
    by, lim = {}, math.cos(math.radians(most)); key = lambda p: tuple(round(q, 3) for q in p)
    for f in k.f:
        a, b, c = (np.array(q) for q in f.p[:3]); w = float(np.linalg.norm(np.cross(b - a, c - a)))
        for p in f.p: by.setdefault(key(p), []).append((np.array(f.n), w))
    for f in k.f:
        me = np.array(f.n); f.smooth = [tuple(sum(n * w for n, w in by[key(p)] if n @ me > lim)) for p in f.p]
    return k


def pieces(ds, rows, over, name):
    kits, n = {}, max(1, round(TOTAL / 25)); L = TOTAL / n
    for i in range(n):
        m = max(2, round(L / ds)); mid = at((i + 0.5) * L); y = ground(*mid); k = Kit(); q = random.Random(40 + i)
        T = [j / rows for j in range(rows + 1)] + [1 + 0.5 * (j + 1) / over for j in range(over)]
        # (its corners off the lattice, but where two pieces meet)
        A_ = [[((i + a / m) * L + (q.uniform(-0.2, 0.2) * ds if 0 < a < m else 0), t + (q.uniform(-0.18, 0.18) / rows if 0 < a < m and 0 < t < 1 else 0)) for t in T] for a in range(m + 1)]
        G = [[point(*x) for x in row] for row in A_]
        loc = lambda p: (p[0] - mid[0], -(p[1] - mid[1]), p[2] - y); _, _, _, hx, hn = fig((i + 0.5) * L)
        rise = lambda x: (x[1] * 1.12 if x[1] <= 1 else 1.12 + (x[1] - 1) * 0.9) * (fig(x[0])[2] - fig(x[0])[0] + 0.35)          # (metres up the face, for the granite's picture)
        for a in range(m):
            for b in range(len(T) - 1):
                w = [(a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)]; c = [G[x][y_] for x, y_ in w]; pts = [loc(x[0]) for x in c]; uv = [(A_[x][y_][0], rise(A_[x][y_])) for x, y_ in w]
                for tri in ((0, 1, 2), (0, 2, 3)) if (a + b) % 2 else ((0, 1, 3), (1, 2, 3)):
                    n0 = len(k.f); k.face('granite', [pts[x] for x in tri], 0x808080, (-hx, hn, 0.5), uv=[uv[x] for x in tri])
                    if len(k.f) == n0: continue
                    f = k.f[-1]; tone = {tuple(round(v, 6) for v in (pts[x][0], pts[x][2] - k.y0, pts[x][1])): c[x][1] for x in tri}
                    f.c = [parts.soft(mixed(tone[tuple(round(v, 6) for v in p)], MOSS if (a * 7 + b) % 3 else EARTH, min(0.8, max(0.0, abs(f.n[1]) - 0.62) * 2.6))) for p in f.p]
        kits[f'{name}{i}'] = crease(shaded(k, 1.5, 0.65, ground=-50, rays=24, paint=False))
        PLACE[f'{name}{i}'] = [round(mid[0], 2), round(-8000 - mid[1], 2), round(y, 2)]
    return kits


def boulder(seed, cut=22, flat=0.72):
    """a broken stone about a metre across: the hull of points on a squashed ball, its faces plane"""
    q = random.Random(seed); bm = bmesh.new()
    for _ in range(cut):
        a, z = q.uniform(0, 2 * math.pi), q.uniform(-1, 1); r = math.sqrt(1 - z * z); p = [0.56 * r * math.cos(a) * q.uniform(0.8, 1.05), 0.44 * r * math.sin(a) * q.uniform(0.8, 1.05), 0.5 * flat * z]
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.dissolve_limit(bm, angle_limit=0.32, verts=list(bm.verts), edges=list(bm.edges)); bmesh.ops.triangulate(bm, faces=list(bm.faces))
    k = Kit(); base = mixed(GREY, PINK, q.random())
    for f in bm.faces: k.face('granite', [(v.co.x, v.co.y, v.co.z + 0.5 * flat) for v in f.verts], dim(base if f.normal.z < 0.7 else mixed(base, EARTH, 0.35), q.uniform(0.9, 1.08)), (f.normal.x, f.normal.y, f.normal.z))
    bm.free(); return crease(shaded(k, 0.9, 0.8, ground=0.1, rays=32, paint=False), 30)


def inside(p, ring):
    c = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c


def loose():
    """[x, z, turn, size, which, tone]: big ones first, none in another, none on the track's side of the tyre walls"""
    out, mid = [], np.array(json.load(open(os.path.join(ROOT, 'src', 'race', 'vantaa.json')))['pts'], float) * (1, -1) - (0, 8000)
    for ring, n in SCREE:
        e0, e1, n0, n1 = min(p[0] for p in ring), max(p[0] for p in ring), min(p[1] for p in ring), max(p[1] for p in ring); got, tries = 0, 0
        while got < n and tries < 9000:
            tries += 1; p = (R.uniform(e0, e1), R.uniform(n0, n1)); s = 0.45 + 1.5 * (1 - got / n) ** 2.4 * R.uniform(0.7, 1.1)
            if not inside(p, ring) or np.hypot(*(mid - p).T).min() < 8.6 + 0.5 * s or any((p[0] - q[0]) ** 2 + (p[1] + 8000 + q[1]) ** 2 < (0.42 * (s + q[3])) ** 2 for q in out): continue
            out.append([round(p[0], 2), round(-8000 - p[1], 2), round(R.uniform(0, 6.28), 2), round(s, 2), R.randrange(5), round(R.uniform(0.86, 1.12), 2)]); got += 1
    return out


PLACE = {}
K = {**pieces(0.62, 14, 4, 'face'), **pieces(1.5, 6, 2, 'facefar'), **{f'boulder{i}': boulder(20 + i) for i in range(5)}, **{f'boulderfar{i}': boulder(20 + i, 9) for i in range(2)}}
write('vantaarocks', K)
stones = loose()
json.dump(dict(face={k: v for k, v in PLACE.items() if 'far' not in k}, stones=stones), open(os.path.join(ROOT, 'src', 'world', 'hel', 'vantaarocks.json'), 'w'), separators=(',', ':'))
print(len(stones), 'boulders')
