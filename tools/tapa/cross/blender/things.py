"""What stands round Tapa's autocross track, made in Blender (Martin, 23 Dec 2026: "recreate the 2023 autokross tapa etapp track, its
layout, the look and feel of the whole track with all the details ... and modeled in blender ... add all the grass, gravel, tires,
tapes, buildings etc etc. do not add people"). Only a page with ?fin=1 has them (TAPA in src/city.js, src/world/tln/tapacross.js).

    /path/to/python-with-bpy tools/tapa/cross/blender/things.py [things] [paddock]      # half a minute each

-> public/data/tln/bake/tapacross.bin (small things, set down as copies by the game) and tapapaddock.bin (the paddock on the grass by
the concrete slab, set down here on the map's own ground, with src/race/tapapaddock.json: the boxes a car meets).
Looked up in his three videos and the slanted air photo of May 2023; none of them is in the repository. No people, no real names.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
WHAT = [a for a in sys.argv[1:] if not a.startswith('-')] or ['things', 'paddock']; sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.join(ROOT, 'tools', 'rpl', 'blender'))
import tracks as T                                                # noqa: E402  (Rapla's paddock: its helpers and Ahvenisto's units)
from tracks import LF, M, Kit, Vector, dim, hull, letters, life, mixed, parts, put, rbox, shaded, write      # noqa: E402

M.SEC = os.path.join(ROOT, 'public', 'data', 'tln', 'sec'); parts.OUT = os.path.join(ROOT, 'public', 'data', 'tln', 'bake')
for c in ('_sq', '_cache', 'cache'):
    if isinstance(getattr(M, c, None), dict): getattr(M, c).clear()
parts.hold(0.45)                                                  # (the trucks are painted loud: held to the game's pastels by under a half)
R = random.Random(77)
WHITE, BLACK, STEEL, RED, WOOD = 0xe9eae7, 0x2a2b31, 0x9aa1a8, 0xc4423a, 0xa58a6c
CLAY, SAND, STONE = 0x9a8c6c, 0xe2d3b6, 0xe0dacb


# ---------------------------------------------------------------- tyres
def ringface(k, a, b, c, d, out, col):
    k.face('paint', [a, b, c, d], col, out)


def tyre(r, w, n, lug, rim=0.56, seed=1, fill=CLAY, deep=0.55, rub=0x41444c):
    """A lorry's or a tractor's tyre lying flat, its foot at y 0: its tread cut in lugs (every other slice stands lower), dust on
    its shoulders, earth and dry leaves lying in its middle to `deep` of its width. Smooth it is not: an old cut-up one."""
    k = Kit(); q = random.Random(seed); m = 2 * n; dust = 0x9c968a
    # (radius share, height share, how dusty)
    prof = [(rim + 0.05, 0.03, 0.15), (0.86, 0.0, 0.1), (1.0, 0.13, 0.35), (1.0, 0.87, 0.3), (0.93, 0.985, 0.62), (0.76, 1.0, 0.5), (rim + 0.03, 0.93, 0.3), (rim, 0.84, 0.1), (rim + 0.12, deep, 0.05)]
    P = []
    for i in range(m):
        t = 2 * math.pi * i / m; low = (i // 1) % 2; row = []
        for j, (s, h, _) in enumerate(prof):
            s2 = s - (lug if low and j in (2, 3) else lug * 0.4 if low and j == 4 else 0)
            row.append((r * s2 * math.cos(t), r * s2 * math.sin(t), w * h))
        P.append(row)
    tone = [q.uniform(-0.12, 0.12) for _ in range(m)]
    for i in range(m):
        a, b = P[i], P[(i + 1) % m]; t = 2 * math.pi * (i + 0.5) / m
        for j in range(len(prof) - 1):
            (s0, h0, d0), (s1, h1, d1) = prof[j], prof[j + 1]
            nr, nh = (h1 - h0) * w, -(s1 - s0) * r
            c = mixed(dim(rub, 0.8 if (i % 2 and j in (2,)) else 1), dust, max(0, min(1, (d0 + d1) / 2 + tone[i])))
            if j < 3: k.face('paint', [a[j], b[j], b[j + 1], a[j + 1]], c, (nr * math.cos(t), nr * math.sin(t), nh)); continue
            l = math.hypot(nr, nh) or 1; no = lambda t: (nr / l * math.cos(t), nr / l * math.sin(t), nh / l); t0, t1 = 2 * math.pi * i / m, 2 * math.pi * (i + 1) / m      # (the wall round, not in slices)
            k._smooth('paint', [a[j], b[j], b[j + 1], a[j + 1]], [no(t0), no(t1), no(t1), no(t0)], [parts.soft(c)] * 4)
        if fill: k.face('paint', [a[-1], b[-1], (0, 0, w * (deep + 0.1))], mixed(fill, 0x5f5a3c, 0.35 + tone[i]), (0, 0, 1))
        else: k.face('paint', [a[-1], b[-1], (0, 0, w * 0.1)], 0x1c1c20, (0, 0, 1))
    return k.shade(reach=r * 0.9, rays=30, strength=0.72, ground=-0.02)


def tyrefar(r, w, n=9):
    k = Kit(); rub, dust = 0x41444c, 0x9c968a
    prof = [(1.0, 0.0, 0.2), (1.0, 0.85, 0.3), (0.85, 1.0, 0.55), (0.6, 0.95, 0.3)]
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; t = (t0 + t1) / 2; f = lambda s, h, a: (r * s * math.cos(a), r * s * math.sin(a), w * h)
        for (s0, h0, d0), (s1, h1, d1) in zip(prof, prof[1:]):
            k.face('paint', [f(s0, h0, t0), f(s0, h0, t1), f(s1, h1, t1), f(s1, h1, t0)], mixed(rub, dust, (d0 + d1) / 2), ((h1 - h0) * w * math.cos(t), (h1 - h0) * w * math.sin(t), (s0 - s1) * r))
        k.face('paint', [f(0.6, 0.95, t0), f(0.6, 0.95, t1), (0, 0, w * 0.55)], mixed(CLAY, 0x33363c, 0.5), (0, 0, 1))
    return k


# ---------------------------------------------------------------- sand and stones
def heap(seed, r, h):
    """A heap of the pit's pale sand and limestone rubble, rain-cut down its sides, stones on it and rolled to its foot."""
    from mathutils import noise
    k = Kit(); q = random.Random(seed); off = Vector((seed * 2.7, seed * 1.3, 0)); n, m = 20, 6
    def at(i, j):
        t = 2 * math.pi * i / n; s = j / m; lob = 1 + 0.22 * noise.noise(Vector((math.cos(t) * 1.3, math.sin(t) * 1.3, 0)) + off)
        d = r * lob * s; y = h * (1 - s ** 1.7) * (1 + 0.1 * noise.noise(Vector((d * math.cos(t), d * math.sin(t), 3)) * 2.2 + off)) + (0.05 * h * noise.noise(Vector((d * math.cos(t) * 3, d * math.sin(t) * 3, 9)) + off))
        return (d * math.cos(t), d * math.sin(t) * 0.82, y - 0.12 * (s > 0.99))
    def nor(i, j):
        a, b, c, d = at(i - 1, max(1, j)), at(i + 1, max(1, j)), at(i, max(0, j - 1)), at(i, min(m, j + 1)); e, f = [b[x] - a[x] for x in range(3)], [d[x] - c[x] for x in range(3)]
        if j == 0: return (0, 0, 1)
        q = (e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]); l = math.sqrt(sum(x * x for x in q)) or 1; l = l if q[2] > 0 else -l; return tuple(x / l for x in q)
    def tone(p): g = noise.noise(Vector((p[0] * 1.6, p[1] * 1.6, 5)) + off) + 0.5 * noise.noise(Vector((p[0] * 5, p[1] * 5, 2)) + off); return parts.soft(dim(mixed(SAND, 0xc6b594, max(0, min(1, 0.4 + g))), 0.98 + 0.12 * g))
    for i in range(n):
        for j in range(m):
            I = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; I = [I[0], I[2], I[3]] if j == 0 else I; Q = [at(*x) for x in I]
            k._smooth('paint', Q, [nor(*x) for x in I], [tone(x) for x in Q])
    for i in range(16):
        t, s = q.uniform(0, 6.28), q.uniform(0.25, 1.12); d = r * s; y = max(0, h * (1 - min(1, s) ** 1.7)); u, v = d * math.cos(t), d * math.sin(t) * 0.82
        block(k, u, v, y - 0.04, q.uniform(0.07, 0.24), q)
    return k.shade(reach=1.0, rays=26, strength=0.6, ground=-0.02)


def block(k, u, v, y, r, q, col=None):
    """A lump of limestone, cut square by its layers: a box pushed out of true."""
    a = q.uniform(0, 3.14); h = r * q.uniform(0.6, 1.1); L, W = r * q.uniform(0.9, 1.4), r * q.uniform(0.7, 1.0); col = col or q.choice((0xe4dfd2, 0xd9d2c2, 0xece7db, 0xcfc6b2))
    j = lambda s: s * q.uniform(0.78, 1.12); c, s = math.cos(a), math.sin(a)
    lo = [(j(x * L), j(z * W), 0) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hi = [(p[0] * q.uniform(0.7, 0.98), p[1] * q.uniform(0.7, 0.98), h * q.uniform(0.82, 1.1)) for p in lo]
    G = lambda p: (u + c * p[0] - s * p[1], v + s * p[0] + c * p[1], y + p[2])
    for i in range(4):
        b = (i + 1) % 4; o = ((lo[i][0] + lo[b][0]) / 2, (lo[i][1] + lo[b][1]) / 2); l = math.hypot(*o) or 1; o = (o[0] / l, o[1] / l)
        k.face('paint', [G(lo[i]), G(lo[b]), G(hi[b]), G(hi[i])], dim(col, q.uniform(0.82, 0.98)), (c * o[0] - s * o[1], s * o[0] + c * o[1], 0.15))
    k.face('paint', [G(p) for p in hi], dim(col, 1.03), (0, 0, 1))


def blocks(seed, n, spread, r0, r1):
    k = Kit(); q = random.Random(seed)
    for i in range(n): t, d = q.uniform(0, 6.28), spread * q.random() ** 0.6; block(k, d * math.cos(t), d * math.sin(t), -0.05, q.uniform(r0, r1), q)
    return k.shade(reach=0.7, rays=24, strength=0.6, ground=-0.02)


# ---------------------------------------------------------------- signs, posts and barriers
def board(k, w, h, y, face, lines, t=0.02, back=0xb9b2a4, frame=None):
    """A board standing across v, read from both sides: lines [(text, its foot, its height, colour)]."""
    k.box('paint', -w / 2, w / 2, -t, t, y, y + h, face, skip='')
    if frame:
        for u0, u1, y0, y1 in ((-w / 2, w / 2, y, y + 0.05), (-w / 2, w / 2, y + h - 0.05, y + h), (-w / 2, -w / 2 + 0.05, y, y + h), (w / 2 - 0.05, w / 2, y, y + h)): k.box('paint', u0, u1, -t - 0.008, t + 0.008, y0, y1, frame, skip='')
    for tx, y0, hh, c in lines:
        for s in (1, -1): letters(k, tx, 0, y0, hh, c, lambda a, b, s=s: (s * a, s * (t + 0.004), b), (0, s, 0), part='paint', wide=w * 0.86)


def finis():
    """The FINIS board: a white panel twice as high as wide on two posts, its letters one under another."""
    k = Kit()
    for s in (-1, 1): k.box('paint', s * 0.42 - 0.035, s * 0.42 + 0.035, -0.035, 0.035, -0.3, 2.6, WOOD, skip='')
    k.box('paint', -0.4, 0.4, -0.022, 0.022, 0.55, 2.62, 0xeceae4, skip='')
    for i, ch in enumerate('FINIS'):
        for s in (1, -1): letters(k, ch, 0, 2.23 - i * 0.4, 0.33, BLACK, lambda a, b, s=s: (s * a, s * 0.027, b), (0, s, 0), part='paint', wide=0.5)
    for i in range(8):
        for j in range(2): k.box('paint', -0.4 + 0.1 * i, -0.3 + 0.1 * i, -0.027, 0.027, 0.4 + 0.075 * j, 0.475 + 0.075 * j, BLACK if (i + j) % 2 else 0xeceae4, skip='')
    return shaded(k, 0.8, 0.6)


def flagstand():
    """What the starter stands on: a platform of planks let into the big tyre, two steps, a rail, three flags rolled up in a pipe."""
    k = Kit()
    for i in range(7): k.box('paint', -0.6, 0.6, -0.6 + i * 0.172, -0.45 + i * 0.172, 0.62, 0.665, dim(0xb09a7c, R.uniform(0.85, 1.08)), skip='')
    for a in (-0.5, 0.5):
        for b in (-0.5, 0.5): k.box('paint', a - 0.045, a + 0.045, b - 0.045, b + 0.045, 0.1, 0.62, 0x8d775c, skip='')
    for a in (-0.56, 0.56): k.box('paint', a - 0.03, a + 0.03, 0.52, 0.58, 0.6, 1.66, 0x8d775c, skip='')
    k.box('paint', -0.6, 0.6, 0.52, 0.58, 1.6, 1.68, 0xb09a7c, skip=''); k.box('paint', -0.58, 0.58, 0.535, 0.565, 1.1, 1.18, 0xb09a7c, skip='')
    k.tube('paint', [(0.62, 0.45, 0.62), (0.62, 0.45, 1.5)], 0.055, 0x8a9198, 8)
    for (a, b), c in zip(((0.0, 0.0), (0.03, 0.03), (-0.03, 0.02)), (0xeceae4, 0xd8b84c, 0xc4423a)):
        k.tube('paint', [(0.62 + a, 0.45 + b, 0.9), (0.62 + a * 5, 0.45 + b * 5, 2.35)], 0.012, 0x6d5a45, 5); k.tube('paint', [(0.62 + a * 2.6, 0.45 + b * 2.6, 1.55), (0.62 + a * 4.8, 0.45 + b * 4.8, 2.3)], 0.045, c, 7)
    return shaded(k, 1.0, 0.65)


def lapboard(txt):
    k = Kit(); k.box('paint', -0.035, 0.035, -0.05, -0.02, -0.3, 1.9, WOOD, skip=''); board(k, 0.62, 0.52, 1.42, 0x26272c, [(txt, 1.5, 0.34, 0xf0efe9)], 0.014, frame=0x3a3b42)
    return shaded(k, 0.7, 0.6)


def aframe(txt, face, ink):
    """A pavement board, its two leaves leaning on each other."""
    k = Kit(); W, H, D = 0.35, 1.05, 0.26
    for s in (1, -1):
        f = lambda a, b, o=0.0: (a, s * (D * (1 - b / H) + o), b)
        for a0, a1, b0, b1, c, o in ((-W, W, 0.08, H, 0x4a4c54, 0.0), (-W + 0.05, W - 0.05, 0.14, H - 0.06, face, 0.006)):
            k.face('paint', [f(a0, b0, o), f(a1, b0, o), f(a1, b1, o), f(a0, b1, o)], c, (0, s, 0.25))
        k.face('paint', [f(-W, 0.08, -0.02), f(W, 0.08, -0.02), f(W, H, -0.02), f(-W, H, -0.02)], 0x33353c, (0, -s, -0.25))
        for a in (-W + 0.02, W - 0.02): k.tube('paint', [f(a, 0), f(a, H)], 0.016, 0x4a4c54, 5)
        letters(k, txt, 0, 0.62, 0.17, ink, lambda a, b, s=s: (s * a, s * (D * (1 - b / H) + 0.012), b), (0, s, 0.25), part='paint', wide=0.52)
        for y0, w in ((0.46, 0.2), (0.36, 0.16)): k.face('paint', [f(-w, y0, 0.011), f(w, y0, 0.011), f(w, y0 + 0.035, 0.011), f(-w, y0 + 0.035, 0.011)], ink, (0, s, 0.25))
    return shaded(k, 0.6, 0.6)


def banner(txt, w, h, face, ink):
    """An advert's banner without an advertiser: cloth between two posts, its ropes, wind-creased."""
    k = Kit(); n = 10
    for s in (-1, 1): k.tube('paint', [(s * (w / 2 + 0.12), 0, -0.3), (s * (w / 2 + 0.12), 0, h + 0.5)], 0.03, WOOD, 6)
    f = lambda i: 0.04 * math.sin(i * 1.7) * math.sin(math.pi * i / n)
    for i in range(n):
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        for s in (1, -1): k.face('paint', [(a, f(i) + s * 0.004, 0.36), (b, f(i + 1) + s * 0.004, 0.36), (b, f(i + 1) + s * 0.004, 0.36 + h), (a, f(i) + s * 0.004, 0.36 + h)], dim(face, 0.94 + 0.1 * (i % 2)), (0, s, 0))
    at = lambda u: f((u + w / 2) / w * n)
    for s in (1, -1): letters(k, txt, 0, 0.36 + h * 0.3, h * 0.42, ink, lambda a, b, s=s: (s * a, at(s * a) + s * 0.03, b), (0, s, 0), part='paint', wide=w * 0.84)
    for s in (-1, 1):
        for y in (0.4, 0.32 + h): k.tube('paint', [(s * w / 2, 0, y), (s * (w / 2 + 0.12), 0, y + 0.02)], 0.008, 0xd8d4ca, 4)
    return shaded(k, 0.7, 0.5)


def stake():
    """A stake cut from an alder, its bark on, the tape's knot round it."""
    k = Kit(); k.tube('paint', [(0, 0, -0.25), (0.01, 0, 0.5), (-0.01, 0.01, 1.12)], [0.026, 0.022, 0.017], 0x7f6b55, 6) if False else None
    k.lathe('paint', 0, 0, [(0.026, -0.25), (0.024, 0.4), (0.019, 1.1), (0.001, 1.12)], 0x86735c, 6)
    k.lathe('paint', 0, 0, [(0.027, 0.86), (0.03, 0.9), (0.027, 0.95)], 0xd9d2cc, 6, cap=False)
    return k


def marker():
    """A white post of the course's edge, 1.1 m, a red band under its top."""
    k = Kit(); k.lathe('paint', 0, 0, [(0.045, -0.2), (0.045, 0.72)], 0xe6e4de, 8, cap=False); k.lathe('paint', 0, 0, [(0.046, 0.72), (0.046, 0.92)], RED, 8, cap=False); k.lathe('paint', 0, 0, [(0.045, 0.92), (0.045, 1.08), (0.03, 1.1)], 0xe6e4de, 8)
    return k.shade(reach=0.5, rays=20, strength=0.5, ground=0.0)


def barrier():
    """A plastic barrier, 1.2 m, faded by the sun (its colour is the copy's), clay thrown up its foot."""
    k = Kit(); life(k, LF.plastic, parts.PAINT)
    k = shaded(k, 0.7, 0.6)
    for f in k.f: f.c = [tuple(c[i] * (0.62 + 0.38 * min(1, max(0, p[1]) / 0.3)) for i in range(3)) for p, c in zip(f.p, f.c)]
    return k


def pipe():
    """A length of black drain, 5 m, left over from the pond's outlet, its bell at one end."""
    k = Kit(); n = 12; r = 0.2
    def ring(u, q): return [(u, q * math.cos(6.2832 * i / n), r + q * math.sin(6.2832 * i / n)) for i in range(n)]
    S = [(-2.5, r * 0.98), (2.2, r * 0.98), (2.24, r * 1.14), (2.5, r * 1.14)]
    for (a, ra), (b, rb) in zip(S, S[1:]):
        A, B = ring(a, ra), ring(b, rb)
        for i in range(n): j = (i + 1) % n; t = 6.2832 * (i + 0.5) / n; k.face('paint', [A[i], A[j], B[j], B[i]], dim(0x3a3b41, 1.0 + 0.5 * max(0, math.sin(t))), (0, math.cos(t), math.sin(t)))
    for u, q, s in ((-2.5, r * 0.98, -1), (2.5, r * 1.14, 1)): k.face('paint', ring(u, q * 0.86), 0x131318, (s, 0, 0))
    return shaded(k, 0.6, 0.6)


def drum():
    """The big yellow steel cylinder lying by the top bend: 3.4 m long, 1.5 across, rusty at its rims, three hoops."""
    k = Kit(); n, r, L = 22, 0.75, 1.7; Y = 0xe6c250
    S = [(-L, r), (-L + 0.07, r + 0.03), (-L + 0.14, r), (-0.62, r), (-0.58, r + 0.022), (-0.5, r + 0.022), (-0.46, r), (0.46, r), (0.5, r + 0.022), (0.58, r + 0.022), (0.62, r), (L - 0.14, r), (L - 0.07, r + 0.03), (L, r)]
    ring = lambda u, q: [(u, q * math.cos(6.2832 * i / n), r - 0.06 + q * math.sin(6.2832 * i / n)) for i in range(n)]
    q0 = random.Random(5)
    for (a, ra), (b, rb) in zip(S, S[1:]):
        A, B = ring(a, ra), ring(b, rb); rust = 0.3 if abs(a) > 1.5 or abs(b) > 1.5 else 0.12
        for i in range(n): j = (i + 1) % n; t = 6.2832 * (i + 0.5) / n; k.face('paint', [A[i], A[j], B[j], B[i]], mixed(Y, 0x9a7050, min(1, rust * q0.uniform(0.6, 1.4) + 0.25 * max(0, -math.sin(t)))), (0, math.cos(t), math.sin(t)))
    for s in (-1, 1):
        A, B, C = ring(s * L, r), ring(s * L, r * 0.86), ring(s * (L - 0.7), r * 0.86)
        for i in range(n): j = (i + 1) % n; t = 6.2832 * (i + 0.5) / n; k.face('paint', [A[i], A[j], B[j], B[i]], 0x9a6a40, (s, 0, 0)); k.face('paint', [B[i], B[j], C[j], C[i]], 0x4a3a32, (0, -math.cos(t), -math.sin(t)))
        k.face('paint', C, 0x1a181b, (s, 0, 0))
    return shaded(k, 1.0, 0.7)


# ---------------------------------------------------------------- the race trucks: a soviet lorry's cab on a bare frame, in a cage
def slab(k, prof, u0, u1, col, tuck=None, kind='wall'):
    """An outline (v, y) drawn from u0 to u1, its outer (u1) side drawn in by tuck a point."""
    n = len(prof); s = 1 if u1 > u0 else -1; tuck = tuck or [0] * n
    A = [(u0, v, y) for v, y in prof]; B = [(u1 - s * tuck[i], v, y) for i, (v, y) in enumerate(prof)]
    k.poly(kind, [[A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]] for i in range(n)] + [A[::-1], B], col)


def gaz(k, old=False):
    """A: the cab's paint, B: the cage's. old: the round-nosed one of the fifties (the blue truck of the videos), else the sixties' square one."""
    A, B = LF.A, LF.B2; MUD = 0x6f6350
    fv, rv, r = 1.72, -1.9, 0.47                                    # (the axles, the wheels)
    for s in (-1, 1):
        k.box('wall', s * 0.36, s * 0.46, -2.95, 2.55, 0.74, 0.92, 0x4c463f)
        k.box('wall', s * 1.0, s * 1.09, -2.95, -0.9, 0.98, 1.1, 0xdedbd2)      # (the bed's frame, its beams painted white)
        for v in (fv, rv):
            o = 1.06 if v > 0 else 1.1; LF.wheel(k, s * o, v, r, 0.27, 0xb8b4aa if v > 0 else 0x8d8a84)
            for q, c in ((r, LF.RUBBER), (r * 0.6, 0x5a554c)): k.poly('wall' if q == r else 'slats', [[(s * (o - 0.27 - (0.004 if q < r else 0)), v + q * math.cos(6.2832 * i / 12), r + q * math.sin(6.2832 * i / 12)) for i in range(12)]], c, (-s, 0, 0))
        slab(k, [(rv + 0.62 * math.cos(math.pi * (0.12 + 0.76 * i / 6)), r + 0.05 + 0.62 * math.sin(math.pi * (0.12 + 0.76 * i / 6))) for i in range(7)] + [(rv + 0.58 * math.cos(math.pi * (0.88 - 0.76 * i / 6)), r + 0.05 + 0.58 * math.sin(math.pi * (0.88 - 0.76 * i / 6))) for i in range(7)], s * 0.82, s * 1.14, 0x4a4b50, kind='slats')
    for v in (-2.9, -2.1, -1.2, -0.95): k.box('wall', -1.09, 1.09, v - 0.045, v + 0.045, 0.98, 1.08, 0xdedbd2)
    for v in (-2.6, -0.3, 1.2): k.box('wall', -0.4, 0.4, v - 0.05, v + 0.05, 0.76, 0.88, 0x4c463f)
    k.box('slats', -1.0, 1.0, -2.86, -2.14, 1.075, 1.085, 0x9a958a); k.box('wall', -0.34, 0.34, -1.85, -1.3, 0.98, 1.3, 0x6a6f74)     # (a tread plate, the tank)
    LF.tube(k, [(-0.95, rv, r), (0.95, rv, r)], 0.075, 8, 0x4c463f); LF.lathe(k, 'wall', 0, rv, [(0.05, 0.24), (0.2, 0.34), (0.24, 0.5), (0.16, 0.68), (0.02, 0.72)], 10, 0x4c463f); LF.tube(k, [(-0.95, fv, r), (0.95, fv, r)], 0.06, 6, 0x4c463f)
    LF.tube(k, [(0, rv, 0.5), (0, 0.6, 0.72)], 0.05, 6, 0x5a544b)
    # the cab
    cab = [(0.92, 0.88), (0.98, 1.44), (0.62, 2.02), (0.4, 2.14), (-0.5, 2.16), (-0.66, 2.05), (-0.72, 1.5), (-0.7, 0.88)] if not old else [(0.86, 0.88), (0.92, 1.46), (0.62, 1.98), (0.36, 2.13), (-0.42, 2.15), (-0.64, 2.0), (-0.72, 1.5), (-0.7, 0.88)]
    w = 1.96 if not old else 1.74; tk = [0.0, 0.0, 0.13, 0.24, 0.26, 0.16, 0.0, 0.0]
    LF.side(k, cab, w, A, tk)
    LF.pane(k, [(-w / 2 + 0.1, 0.985 if not old else 0.925, 1.5), (w / 2 - 0.1, 0.985 if not old else 0.925, 1.5), (w / 2 - 0.2, 0.67, 1.98), (-w / 2 + 0.2, 0.67, 1.98)], (0, 1, 0.8))
    if old: k.box('slats', -0.02, 0.02, 0.66, 0.95, 1.48, 1.99, A)
    LF.pane(k, [(-0.55, -0.725, 1.55), (0.55, -0.725, 1.55), (0.5, -0.685, 1.92), (-0.5, -0.685, 1.92)], (0, -1, 0.1))
    for s in (-1, 1):
        x = lambda y: s * (w / 2 + 0.006 - max(0, y - 1.46) * 0.23)
        LF.pane(k, [(x(1.5), 0.78, 1.5), (x(1.94), 0.5, 1.94), (x(1.94), -0.42, 1.94), (x(1.5), -0.5, 1.5)], (s, 0, 0.2))
        for v in (0.8, -0.52): k.box('slats', x(1) - 0.004, x(1) + 0.004, v - 0.01, v + 0.01, 0.94, 1.46, 0x3b3d44)
        k.box('slats', x(1), x(1) + s * 0.03, -0.44, -0.3, 1.36, 1.4, STEEL); k.box('slats', s * w / 2 - 0.02 * s, s * (w / 2 + 0.05), -0.55, 0.75, 0.8, 0.88, MUD)
        k.poly('slats', [[(x(1) + s * 0.008, -0.3, 0.95), (x(1) + s * 0.008, 0.3, 0.95), (x(1) + s * 0.008, 0.3, 1.42), (x(1) + s * 0.008, -0.3, 1.42)]], 0xf0efe9, (s, 0, 0))
    # the nose
    if old:
        LF.side(k, [(2.42, 0.86), (2.5, 1.2), (2.4, 1.46), (2.1, 1.55), (0.85, 1.6), (0.85, 0.86)], 0.98, A, [0.14, 0.12, 0.2, 0.24, 0.12, 0.0])
        for i in range(7): u = -0.27 + i * 0.09; k.box('slats', u - 0.018, u + 0.018, 2.44, 2.51, 0.92, 1.34, 0xd4d2cb)
        for s in (-1, 1):
            f = [(2.45, 0.7), (2.42, 0.98), (2.1, 1.12), (1.5, 1.1), (1.0, 0.86), (0.7, 0.8), (0.7, 0.72), (1.02, 0.74)] + [(fv + 0.54 * math.cos(math.pi * (0.85 - 0.72 * i / 6)), r + 0.03 + 0.54 * math.sin(math.pi * (0.85 - 0.72 * i / 6))) for i in range(7)]
            slab(k, f, s * 0.46, s * 1.06, A, [0.06, 0.1, 0.12, 0.12, 0.08, 0.02, 0, 0] + [0.02] * 7)
            LF.lathe(k, 'wall', s * 0.62, 2.28, [(0.02, 1.0), (0.1, 1.04), (0.13, 1.16), (0.1, 1.28), (0.02, 1.32)], 10, A); disc(k, s * 0.62, 2.4, 1.16, 0.105, 0xf1ecd8)
    else:
        LF.side(k, [(2.4, 0.86), (2.46, 1.34), (2.36, 1.5), (0.95, 1.56), (0.95, 0.86)], 1.24, A, [0.02, 0.02, 0.12, 0.1, 0.0])
        for s in (-1, 1):
            f = [(2.44, 0.72), (2.48, 1.2), (2.36, 1.34), (1.05, 1.36), (0.88, 1.28), (0.84, 0.72), (1.12, 0.72)] + [(fv + 0.56 * math.cos(math.pi * (0.86 - 0.74 * i / 6)), r + 0.03 + 0.56 * math.sin(math.pi * (0.86 - 0.74 * i / 6))) for i in range(7)]
            slab(k, f, s * 0.6, s * 1.06, A, [0.04, 0.03, 0.09, 0.08, 0.03, 0, 0] + [0.0] * 7)
            disc(k, s * 0.8, 2.495, 1.05, 0.125, 0xf1ecd8); disc(k, s * 0.8, 2.49, 1.05, 0.15, 0xc9c7c0)
        k.box('slats', -0.6, 0.6, 2.44, 2.47, 0.82, 1.24, 0xe4e2da)
        for i in range(6): y = 0.86 + i * 0.062; k.box('slats', -0.54, 0.54, 2.465, 2.476, y, y + 0.034, 0x26272c)
    LF.tube(k, [(-1.02, 2.5, 0.62), (-0.9, 2.66, 0.64), (0.9, 2.66, 0.64), (1.02, 2.5, 0.62)], 0.055, 7, B); LF.tube(k, [(-0.7, 2.62, 0.62), (-0.7, 2.62, 0.9), (0.7, 2.62, 0.9), (0.7, 2.62, 0.62)], 0.035, 6, B)
    # the cage: a hoop before the screen, one behind the cab, the roof's cross, the long stays down to the frame's end
    U, Y = w / 2 + 0.13, 2.34
    hoop = lambda v, y0, lean: LF.tube(k, [(-U, v, y0), (-U, v + lean, Y - 0.16), (-U + 0.14, v + lean * 1.05, Y), (U - 0.14, v + lean * 1.05, Y), (U, v + lean, Y - 0.16), (U, v, y0)], 0.042, 7, B)
    hoop(1.06, 0.86, -0.42); hoop(-0.82, 0.92, 0.06)
    for s in (-1, 1):
        for u in (U - 0.12, 0.0) if s > 0 else (-U + 0.12,): LF.tube(k, [(u, 0.62, Y), (u, -0.76, Y)], 0.036, 6, B)
        LF.tube(k, [(s * (U - 0.1), -0.78, Y - 0.04), (s * 0.96, -2.86, 1.1)], 0.04, 7, B); LF.tube(k, [(s * (U - 0.1), -0.78, Y - 0.1), (-s * 0.72, -2.1, 1.1)], 0.032, 6, B)
        LF.tube(k, [(s * U, 0.98, 1.24), (s * U, -0.82, 1.24)], 0.036, 6, B); LF.tube(k, [(s * U, -0.8, 1.9), (s * U, 0.9, 1.24)], 0.03, 6, B)
        LF.tube(k, [(s * (U - 0.1), 0.62, Y), (-s * (U - 0.1), -0.76, Y)], 0.028, 5, B)
        k.box('slats', s * 0.72, s * 0.92, -2.99, -2.95, 0.98, 1.08, 0xb23a30)
    LF.tube(k, [(-U + 0.1, -0.79, 1.3), (U - 0.1, -0.79, 2.25)], 0.03, 6, B)
    k.box('wall', -0.27, 0.27, -0.03, 0.0, Y + 0.05, Y + 0.52, 0xf0efe9); k.box('wall', -0.02, 0.02, -0.05, 0.02, Y - 0.02, Y + 0.06, STEEL)
    LF.tube(k, [(0.52, -0.62, 0.85), (0.98, -1.1, 0.82), (1.12, -1.35, 0.8)], 0.045, 6, 0x5c4c42)      # (the exhaust out to the side)


def disc(k, u, v, y, r, col, n=14): k.poly('slats', [[(u + r * math.cos(6.2832 * i / n), v, y + r * math.sin(6.2832 * i / n)) for i in range(n)]], col, (0, 1, 0))


def truck(body, cage, no, old=False):
    k = Kit(); life(k, gaz, body, cage, old=old); w = 1.96 if not old else 1.74; X = w / 2 + 0.02
    letters(k, no, 0, 1.03, 0.31, BLACK, lambda a, b: (X, -a, b), (1, 0, 0), part='paint', wide=0.5); letters(k, no, 0, 1.03, 0.31, BLACK, lambda a, b: (-X, a, b), (-1, 0, 0), part='paint', wide=0.5)
    letters(k, no, 0, 2.46, 0.32, BLACK, lambda a, b: (a, 0.006, b), (0, 1, 0), part='paint', wide=0.44); letters(k, no, 0, 2.46, 0.32, BLACK, lambda a, b: (-a, -0.036, b), (0, -1, 0), part='paint', wide=0.44)
    k = shaded(k, 1.4, 0.72)
    q = random.Random(int(no) * 7)                                 # (the clay it drove through: up its foot, thinner higher)
    for f in k.f:
        if f.part == 'glass': continue
        f.c = [tuple(c[i] * (1 - d) + m * d * 0.8 for i, m in enumerate((0.30, 0.20, 0.11))) for p, c in zip(f.p, f.c) for d in [max(0.04, 0.62 - 0.55 * p[1]) * q.uniform(0.75, 1.1)]]
    return k


# ---------------------------------------------------------------- the cars of 2023 on the grass (kinds of car, no make)
def suv(k, long=0.0, high=0.0):
    A = LF.A; L = 2.2 + long / 2; H = 1.66 + high; w = 1.82
    low = [(L, 0.36), (L + 0.05, 0.62), (L - 0.05, 0.86), (L - 0.95, 1.02), (-L + 0.1, 1.06), (-L, 0.9), (-L - 0.04, 0.5), (-L + 0.06, 0.36)]
    LF.side(k, low, w, A, [0.12, 0.05, 0.08, 0.06, 0.05, 0.05, 0.05, 0.1])
    top = [(L - 1.02, 1.0), (L - 1.72, H - 0.08), (L - 2.0, H), (-L + 0.55, H - 0.02), (-L + 0.32, H - 0.1), (-L + 0.06, 1.04)]
    LF.side(k, top, w - 0.08, A, [0.02, 0.2, 0.24, 0.24, 0.2, 0.02])
    f = lambda t, i, j: tuple(a + (b - a) * t for a, b in zip(top[i], top[j]))
    LF.pane(k, [(-0.76, *[c + d for c, d in zip(f(0.08, 0, 1), (0.012, 0.008))]), (0.76, *[c + d for c, d in zip(f(0.08, 0, 1), (0.012, 0.008))]), (0.62, *[c + d for c, d in zip(f(0.94, 0, 1), (0.012, 0.008))]), (-0.62, *[c + d for c, d in zip(f(0.94, 0, 1), (0.012, 0.008))])], (0, 1, 1))
    LF.pane(k, [(-0.72, -L + 0.06, 1.12), (0.72, -L + 0.06, 1.12), (0.62, -L + 0.3, H - 0.14), (-0.62, -L + 0.3, H - 0.14)], (0, -1, 0.4))
    for s in (-1, 1):
        x = lambda y: s * (w / 2 - 0.028 - max(0, y - 1.02) / (H - 1.1) * 0.19)
        for v0, v1, a0, a1 in ((L - 1.24, L - 1.8, L - 2.32, L - 2.32), (L - 2.4, L - 2.4, -L + 0.98, -L + 1.05), (-L + 0.9, -L + 0.97, -L + 0.32, -L + 0.46)):
            LF.pane(k, [(x(1.08), v0, 1.08), (x(H - 0.14), v1, H - 0.14), (x(H - 0.14), a1, H - 0.14), (x(1.08), a0, 1.08)], (s, 0, 0.2))
        for v in (L - 0.86, -L + 0.84):
            n = 12; k.poly('slats', [[(s * (w / 2 + 0.002), v + 0.4 * math.cos(math.pi * i / n), 0.33 + 0.4 * math.sin(math.pi * i / n)) for i in range(n + 1)]], 0x202126, (s, 0, 0)); LF.wheel(k, s * (w / 2 + 0.012), v, 0.34, 0.22, 0xb6b9be)
        k.box('slats', s * (w / 2 - 0.03), s * (w / 2 + 0.006), -L + 0.05, L - 0.05, 0.34, 0.46, 0x35363c)
        k.box('wall', s * (w / 2 + 0.0), s * (w / 2 + 0.17), L - 1.42, L - 1.32, 1.02, 1.16, A); LF.tube(k, [(s * 0.62, L - 1.95, H + 0.03), (s * 0.62, -L + 0.6, H + 0.02)], 0.018, 5, 0x3a3c42)
        k.box('slats', s * 0.5, s * 0.84, L - 0.02, L + 0.045, 0.68, 0.8, 0xf1ecdc); k.box('slats', s * 0.62, s * 0.86, -L - 0.03, -L + 0.02, 0.72, 1.0, 0xa8362f)
    k.box('slats', -0.46, 0.46, L + 0.02, L + 0.06, 0.52, 0.72, 0x26272c); k.box('slats', -0.26, 0.26, L + 0.055, L + 0.068, 0.44, 0.55, 0xeceae4); k.box('slats', -0.26, 0.26, -L - 0.055, -L - 0.035, 0.62, 0.73, 0xeceae4)


def things():
    K = {}
    K['tyre'] = tyre(0.5, 0.28, 16, 0.05); K['tyrelow'] = tyre(0.5, 0.28, 9, 0.05, seed=4); K['tyrefar'] = tyrefar(0.5, 0.28)
    K['big'] = tyre(0.86, 0.5, 17, 0.075, rim=0.6, seed=3, deep=0.4); K['bigfar'] = tyrefar(0.86, 0.5, 11)
    K['heap1'], K['heap2'], K['heap3'] = heap(1, 1.7, 0.6), heap(2, 2.3, 0.85), heap(3, 1.35, 0.42)
    K['blocks1'], K['blocks2'] = blocks(1, 9, 0.9, 0.08, 0.26), blocks(2, 14, 1.4, 0.06, 0.2)
    K['slabstone'] = blocks(5, 1, 0.01, 0.62, 0.62)
    K['stake'], K['marker'], K['barrier'] = stake(), marker(), barrier()
    K['finis'], K['flagstand'] = finis(), flagstand()
    for t in ('3', '2', '1'): K[f'lap{t}'] = lapboard(t)
    K['start'] = aframe('START', 0xe8c95a, BLACK); K['tapa'] = aframe('TAPA', 0xeceae4, 0x3c4f7c)
    K['banner1'] = banner('AUTOKROSS', 4.2, 0.9, 0xb8473d, 0xf0efe9); K['banner2'] = banner('LINNARING', 4.2, 0.9, 0x2f3346, 0xe59ac0); K['banner3'] = banner('TAPA', 2.6, 0.9, 0xeceae4, 0x3c4f7c)
    K['feather'] = T.feather(); K['pipe'], K['drum'] = pipe(), drum()
    write('tapacross', K)


# ---------------------------------------------------------------- the paddock: the slab with the race trucks, the teams on the grass
OX, OY, OZ = 13620.0, 48.0, 3480.0
COURSE = [q for q in json.load(open(os.path.join(ROOT, 'src', 'race', 'tapacross.json')))['pts']]
SOLID = []


def solid(x, z, yaw, hx, hz, kind):
    c, s = math.cos(yaw), math.sin(yaw)
    for u in (-hx, 0, hx):
        for v in (-hz, 0, hz): d = min(math.hypot(x + c * u + s * v - q[0], z - s * u + c * v - q[1]) for q in COURSE); assert d > 14, (kind, x, z, 'is only', round(d, 1), 'm from the course')
    SOLID.append([round(x, 2), round(z, 2), round(yaw, 4), round(hx, 2), round(hz, 2), kind])


def slabs():
    """The old concrete floor, 28 by 9 m, in plates that have sunk each its own way, grass seams between them, one corner gone."""
    k = Kit(); q = random.Random(9); yaw = 0.245; cx, cz = 13607.0, 3460.6; c, s = math.cos(yaw), math.sin(yaw); at = lambda u, v: (cx + c * u + s * v, cz - s * u + c * v)
    for i in range(6):
        for j in range(2):
            u0, u1, v0, v1 = -14 + i * 4.67 + 0.03, -14 + (i + 1) * 4.67 - 0.03, -4.4 + j * 4.4 + 0.03, -4.4 + (j + 1) * 4.4 - 0.03
            C = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            if (i, j) == (5, 0): C = [(u0, v0), (u1 - 2.1, v0), (u1 - 1.5, v0 + 1.2), (u1 - 0.3, v0 + 1.9), (u1, v0 + 2.6), (u1, v1), (u0, v1)]
            if (i, j) == (0, 1): C = [(u0, v0), (u1, v0), (u1, v1), (u0 + 1.4, v1), (u0 + 0.9, v1 - 0.9), (u0, v1 - 1.5)]
            P = []
            for u, v in C: x, z = at(u, v); P.append((x - OX, z - OZ, T.ground(x, z) - OY + 0.05 + q.uniform(-0.012, 0.02)))
            col = q.choice((0xc9c4b8, 0xd2cdc1, 0xbfb9ad, 0xc6c0b0)); n = len(P)
            for a in range(1, n - 1): k.face('concrete', [P[0], P[a], P[a + 1]], col, (0, 0, 1))
            for a in range(n): A, B = P[a], P[(a + 1) % n]; k.face('concrete', [A, B, (B[0], B[1], B[2] - 0.3), (A[0], A[1], A[2] - 0.3)], dim(col, 0.72), ((A[0] + B[0]) / 2 - sum(p[0] for p in P) / n, (A[1] + B[1]) / 2 - sum(p[1] for p in P) / n, 0))
    return k, at, yaw


def paddock():
    T.OX, T.OY, T.OZ = OX, OY, OZ; T.ground = M.ground
    k, at, yaw = slabs(); small = Kit()
    def set_(u, x, z, t, box=None, kind='', dst=None, y=None, done=False):
        put(k if dst is None else dst, u if done else shaded(u), x, z, t, y)
        if box: solid(x, z, t, *box, kind)
    # ---- the race trucks in a row on the slab, noses out to the grass
    for u, dv, body, cage, no, old in ((-11.6, 0.2, 0x6cc85a, 0xecebe5, '27', False), (-8.0, -0.1, 0x3f69b4, 0xecebe5, '9', True), (-4.3, 0.25, 0xe3e2dc, 0x3f9a6c, '16', False), (-0.6, 0.0, 0x34353c, 0x3c3d44, '77', False), (3.2, 0.3, 0x58a99f, 0x58a99f, '4', False), (7.1, -0.2, 0xd9853f, 0xecebe5, '31', True)):
        x, z = at(u, dv); t = yaw + R.uniform(-0.05, 0.05); g = M.ground(x, z) + 0.06; set_(truck(body, cage, no, old), x, z, t, (1.15, 2.9), 'race truck', y=g, done=True)
    # ---- one up on blocks beside its team's van, its near front wheel off
    # ---- the teams: vans, tents, trailers along a lane of trodden grass
    def lettered(w, y, h, x, text, ink):
        for s in (-1, 1): letters(w, text, 0, y, h, ink, lambda a, b, s=s: (s * (x - max(0, b - 1.1) * 0.115 + 0.012), -0.9 - s * a, b), (s, 0, 0), 0.0, 'paint', 2.9)
    floor = lambda u, a, b, c=0x6f6d64: u.box('paint', -a, a, -b, b, 0.0, 0.02, c)
    u = Kit(); life(u, LF.van, 0xe6e4de); lettered(u, 1.36, 0.4, 0.99, 'TAPA', 0x3c4f7c); set_(u, 13600.4, 3477.6, 0.08, (1.05, 2.8), 'van')
    u = Kit(); life(u, LF.tent6, 0x7fae72); floor(u, 2.95, 1.45); life(u, LF.kitpile, at=(1.6, -0.9, 0.0), y=0.02); life(u, LF.table, at=(-1.7, -0.9, 0.0), y=0.02); life(u, LF.chair, 0x7fae72, at=(-0.6, 0.5, 2.7), y=0.02); life(u, LF.chair, 0x4a6f9c, at=(0.4, 0.8, 3.5), y=0.02); set_(u, 13606.4, 3477.0, 0.05, (3.0, 1.5), 'tent')
    u = Kit(); life(u, LF.flattrailer, WHITE); set_(u, 13613.4, 3476.8, -0.06, (1.35, 2.3), 'trailer')
    u = Kit(); life(u, LF.van, 0x5e7396); set_(u, 13619.0, 3477.4, 0.1, (1.05, 2.8), 'van')
    u = Kit(); life(u, LF.tent3, 0x5e7396); floor(u, 1.45, 1.45); life(u, LF.kitpile, at=(-0.2, -0.8, 0.0), y=0.02); set_(u, 13623.4, 3477.6, 0.1, (1.5, 1.5), 'tent')
    u = Kit(); life(u, LF.boxtrailer, 0xe9e7e0); [letters(u, 'AUTOKROSS', 0, 1.2, 0.42, 0xb8473d, lambda a, b, s=s: (s * 1.112, 0.2 - s * a, b), (s, 0, 0), 0.0, 'paint', 3.6) for s in (-1, 1)]; set_(u, 13629.8, 3477.0, 0.0, (1.2, 2.8), 'trailer')
    # ---- across the lane: motorhomes, a car trailer, the stall
    u = Kit(); life(u, LF.camper, 0x8fa9c4); set_(u, 13602.2, 3497.6, math.pi - 0.06, (1.15, 3.25), 'camper')
    u = Kit(); life(u, LF.tent3, 0xe9e2d2); life(u, LF.table, at=(0, 0, 0.3)); [life(u, LF.chair, c, at=(a, b, t)) for a, b, t, c in ((-0.9, 0.7, 2.6, 0x4a6f9c), (0.8, 0.8, 3.6, 0xb8473d), (1.0, -0.7, 5.2, 0x4a6f9c))]; set_(u, 13606.4, 3496.4, 0.1, (1.5, 1.5), 'tent')
    u = Kit(); life(u, LF.van, 0xb8493f); set_(u, 13612.0, 3498.0, math.pi + 0.05, (1.05, 2.8), 'van')
    u = Kit(); life(u, LF.tent6, 0x35363d); floor(u, 2.95, 1.45); life(u, LF.kitpile, at=(-1.9, -0.9, 0.0), y=0.02); life(u, LF.tyresloose, at=(1.4, -0.4, 0.4), y=0.02); set_(u, 13617.8, 3497.2, math.pi, (3.0, 1.5), 'tent')
    u = Kit(); life(u, LF.flattrailer, WHITE); set_(u, 13625.2, 3498.4, math.pi - 0.1, (1.35, 2.3), 'trailer')
    u = Kit(); life(u, LF.stall); letters(u, 'GRILL', 0, 2.475, 0.12, 0xffe3ae, lambda a, b: (a, 1.06, b), (0, 1, 0), 0.0, 'lamp'); set_(u, 13634.6, 3498.0, math.pi, (2.25, 1.1), 'stall')
    for x, z, t in ((13632.8, 3493.8, 0.2), (13637.0, 3493.4, 1.3)): u = Kit(); T.bench(u); life(u, LF.table, at=(0, 0.75, 0)); T.join(u, T.benched(), 0, 1.5, math.pi); set_(u, x, z, t, (1.15, 1.0), 'table')
    # ---- the timing and stewards' container, white, a red banner along it, an awning before its door; the toilets by the wood
    u = T.container(0xe4e3dd); b = Kit(); hull(b, [(-2.4, 0.0), (2.4, 0.0), (2.4, 0.03), (-2.4, 0.03)], 1.55, 2.3, 0xb8473d, 0.004, 'paint'); letters(b, 'AUTOKROSS', 0, 1.74, 0.36, 0xf0efe9, lambda a, c: (a, 0.045, c), (0, 1, 0), 0.0, 'paint', 4.2); T.join(u, shaded(b, 0.4, 0.2), 0.0, 1.245, 0.0); set_(u, 13641.0, 3477.4, 0.05, (3.05, 1.25), 'container', done=True)
    u = Kit(); life(u, LF.tent3, 0xe9e7e0); life(u, LF.table, at=(0, 0.3, 0.0)); life(u, LF.chair, 0x35363d, at=(-0.4, -0.6, 0.1)); life(u, LF.chair, 0x35363d, at=(0.5, -0.6, -0.1)); set_(u, 13641.0, 3480.6, 0.05, (1.5, 1.5), 'tent')
    for i in (0, 1, 2): u = Kit(); life(u, LF.toilet); set_(u, 13650.6 + i * 1.35, 3478.6 + i * 0.1, 0.05, (0.6, 0.6), 'toilet')
    u = Kit(); life(u, LF.mast, part='wood'); set_(u, 13646.6, 3479.4, 0.3, (0.14, 0.14), 'mast')
    # ---- the cars that brought everyone: a loose row on the grass toward the road
    for x, z, t, c, long, high in ((13644.6, 3498.6, 0.1, 0xb9bdc2, 0.2, 0.06), (13648.0, 3498.2, 0.04, 0xeceae5, 0.0, 0.0), (13651.4, 3498.8, 0.12, 0x33405e, 0.1, -0.14), (13654.7, 3498.3, 0.0, 0x8d3a35, 0.0, -0.16), (13658.2, 3498.9, 0.07, 0x4a4d55, 0.3, 0.08), (13661.6, 3498.2, 0.1, 0x6f8f86, -0.1, -0.1),
                                   (13646.4, 3509.0, math.pi, 0xd8d6cf, 0.25, -0.18), (13649.9, 3508.6, math.pi - 0.1, 0x77869a, 0.0, 0.04), (13653.4, 3509.2, math.pi + 0.06, 0x2f3036, 0.1, 0.0), (13657.0, 3508.8, math.pi, 0xc2a269, -0.1, -0.12)):
        u = Kit(); life(u, suv, c, long=long, high=high); set_(u, x, z, t, (0.95, 2.25 + long / 2), 'car')
    # ---- small: tyres stacked by the trucks, drums, a jack's plank, cones of old tyres marking the lane
    q = random.Random(4)
    for u, v in ((-13.4, 3.4), (-6.2, 3.7), (5.2, 3.6), (9.8, 2.4), (11.6, -1.0)):
        x, z = at(u, v); K = Kit(); n = q.choice((2, 3, 4))
        for i in range(n): T.join(K, tyrefar(0.47, 0.26, 14), q.uniform(-0.04, 0.04), q.uniform(-0.04, 0.04), q.uniform(0, 3), i * 0.255)
        set_(K, x, z, 0.0, dst=small)
    for u, v, c in ((11.0, 1.6, 0x4a6f9c), (11.7, 2.1, 0xb8473d), (-13.2, -2.6, 0x4a6f9c)): x, z = at(u, v); K = Kit(); life(K, LF.barrel, c, 0x55565c); set_(K, x, z, 0.3, dst=small)
    write('tapapaddock', dict(paddock=k, small=small))
    json.dump(dict(at=[OX, OY, OZ], solids=SOLID), open(os.path.join(ROOT, 'src', 'race', 'tapapaddock.json'), 'w'), separators=(',', ':')); print(len(SOLID), 'solids')


if __name__ == '__main__':
    if 'things' in WHAT: things()
    if 'paddock' in WHAT: paddock()
