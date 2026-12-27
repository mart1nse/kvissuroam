"""The terrace behind Elva 35b and the barrel sauna beside it (Martin, 27 Dec 2026: "add a terrace behind it, it is roughly one meter high with a couch and
table. use blender for everything ... to the blue round add a tünnisaun which is steaming"), after his own drawing over the garden and photographs of the
terrace, none of which are in the repository. Units of elva35b.py, in its frames: s along Elva, v into the garden, heights as on the map. The man who is
finishing it is a person of his own (tools/heroes, src/world/elvabuilder.js, which knows where his boards lie: WORK).
"""
import math

import homes
from homes import S, beam, mix, quad, rnd, shade, tube, turned

BASE = 38.7
Y = lambda h: h - BASE
TOP = 39.42                                                          # the boards, level with the garden door's sill
EDGE, SIDE, HOUSE, WING, CORNER = 24.3, -8.0, 19.62, -0.32, 1.3      # its front edge, its end beyond the house, the walls it lies against; the round corner
WORK = (-1.9, 23.85)                                                 # (s, v) from here to the wing's end the last boards are still missing
STAIN, BEAM, GRAPHITE, CUSHION, ROPE, SAGE, STONE, TEAK = 0x604338, 0xb08d68, 0x34363c, 0xe6e1d6, 0xaaa69c, 0x8c9c7c, 0x8e8d8b, 0x8a5a40
STEEL = 0xb4b8bd


class Spot:
    """A thing's own frame: x to its right, z the way it faces, y up from what it stands on. turn 0 faces the garden, a quarter (pi / 2) the lane."""
    def __init__(o, k, s, v, turn=0.0, h=TOP): o.k, o.s, o.v, o.c, o.d, o.h = k, s, v, math.cos(turn), math.sin(turn), Y(h)
    def P(o, x, z, y): return (-(o.s + x * o.c + z * o.d), -(o.v - x * o.d + z * o.c), o.h + y)
    def N(o, x, z, y): return (-(x * o.c + z * o.d), -(-x * o.d + z * o.c), y)

    def quad(o, to, P, col, n): quad(o.k, to, [o.P(*p) for p in P], col, o.N(*n))

    def box(o, to, x0, x1, z0, z1, y0, y1, col, foot=False, tones=(1.0, 0.94, 0.97, 0.9)):
        a, b, c, d = (x0, z0), (x1, z0), (x1, z1), (x0, z1); t = tones
        o.quad(to, [(*p, y1) for p in (a, b, c, d)], shade(col, t[0]), (0, 0, 1))
        for p, q, n, w in ((a, b, (0, -1, 0), t[3]), (b, c, (1, 0, 0), t[1]), (c, d, (0, 1, 0), t[2]), (d, a, (-1, 0, 0), t[1])): o.quad(to, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], shade(col, w), n)
        if foot: o.quad(to, [(*p, y0) for p in (a, b, c, d)], shade(col, 0.75), (0, 0, -1))

    def pipe(o, path, r, col, n=6, to='trim'): tube(o.k, [o.P(*p) for p in path], r, col, n, to)
    def round(o, x, z, prof, col, n=8, to='trim'): p = o.P(x, z, 0); turned(o.k, [(r, o.h + y) for r, y in prof], n, col, p[0], p[1], to=to)

    def lump(o, to, mid, half, col, e=0.42, n=(12, 6), tilt=0.0):
        """A cushion: a box blown round, tilted back by `tilt`."""
        f = lambda c, p: math.copysign(abs(c) ** p, c); V, F, O = [], [], []; a, b = math.cos(tilt), math.sin(tilt)
        for j in range(n[1] + 1):
            ph = math.pi * (j / n[1] - 0.5)
            for i in range(n[0]):
                th = 2 * math.pi * (i + 0.5) / n[0]; x, z, y = f(math.cos(ph), e) * f(math.cos(th), e) * half[0], f(math.cos(ph), e) * f(math.sin(th), e) * half[1], f(math.sin(ph), 0.6) * half[2]
                V.append(o.P(mid[0] + x, mid[1] + z * a - y * b, mid[2] + z * b + y * a))
        m = o.P(*mid)
        for j in range(n[1]):
            for i in range(n[0]): q = (j * n[0] + i, j * n[0] + (i + 1) % n[0], (j + 1) * n[0] + (i + 1) % n[0], (j + 1) * n[0] + i); F.append(q); O.append(tuple(sum(V[x][c] for x in q) / 4 - m[c] for c in range(3)))
        o.k.parts[to].append(('smooth', S.weld(V, F, O), col))


# ------------------------------------------------------------------ the deck
def end_of(v):
    """How far the deck reaches past the house at v: straight, then round the corner."""
    t = v - (EDGE - CORNER)
    return SIDE if t <= 0 else SIDE + CORNER - math.sqrt(max(0.0, CORNER ** 2 - t * t))


def rim():
    """Its outer edge as a line, from the wing's end round the corner to the house."""
    return [(WING, EDGE), (WORK[0], EDGE)] + [(s, EDGE) for s in (-3.4, -5.0)] + [(SIDE + CORNER - CORNER * math.sin(a), EDGE - CORNER + CORNER * math.cos(a)) for a in (math.pi / 2 * i / 7 for i in range(8))] + [(SIDE, 21.4), (SIDE, HOUSE)]


def deck(k):
    n, y = 31, Y(TOP); w = (EDGE - HOUSE) / n; sheet = lambda pts, h, col, up: quad(k, 'wall', [(-s, -v, h) for s, v in pts], col, (0, 0, up))
    # the boards along the house, each a shade of its own, butted where the joists are; nothing but dark between them
    for j in range(n):
        v0, v1 = HOUSE + w * j + 0.003, HOUSE + w * (j + 1) - 0.004; e = [end_of(v0), end_of(v1)]
        if v0 < 19.7: e = [SIDE, SIDE]
        last = WORK[0] - 0.02 if v0 > WORK[1] - 0.01 else WING
        if j >= n - 2 and j == n - 1: last -= 0.5                     # (the very last row one joist shorter still)
        cut = SIDE + 0.5 * (2 + (j * 7) % 5) + 1.0; cuts = [c for c in (cut, cut + 3.0) if e[0] + 0.4 < c < last - 0.4]
        ends = [None, *cuts, last]
        for i, (p, q) in enumerate(zip(ends, ends[1:])):
            col = mix(shade(STAIN, 0.82 + 0.36 * rnd('dk', j, i)), 0x7d5a4c, 0.35 * rnd('dkw', i, j)); a = (e[0] + 0.0, e[1] + 0.0) if p is None else (p + 0.003, p + 0.003); b = q - 0.003
            m = max(1, round((b - a[0]) / 1.1))
            for t in range(m):
                u0, u1 = t / m, (t + 1) / m; L = [(a[0] + (b - a[0]) * u0, v0), (a[0] + (b - a[0]) * u1, v0), (a[1] + (b - a[1]) * u1, v1), (a[1] + (b - a[1]) * u0, v1)]
                quad(k, 'wood', [(-s, -v, y) for s, v in L], col, (0, 0, 1))
            for c in (a[0] + 0.06, b - 0.06):                         # (two screws at each end)
                for v in (v0 + 0.03, v1 - 0.03):
                    if c > end_of(v) + 0.03: quad(k, 'trim', [(-c + x * 0.007, -v + z * 0.007, y + 0.002) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0x2d2220, (0, 0, 1))
    out = [p for p in rim() if p[1] < EDGE or p[0] <= WORK[0]]
    for h, col, up in ((y - 0.02, 0x2a1e1c, 1), (y - 0.03, 0x3a2b26, -1)):
        sheet([(SIDE + 0.02, HOUSE), (WING, HOUSE), (WING, 22.9), (SIDE + 0.02, 22.9)], h, col, up)
        sheet([(SIDE + 0.1, 22.9), (WING, 22.9), (WING, WORK[1] - 0.02), (SIDE + 0.25, WORK[1] - 0.45)], h, col, up)
        sheet([(SIDE + 0.25, WORK[1] - 0.45), (WORK[0], WORK[1] - 0.02), (WORK[0], EDGE - 0.02), (SIDE + CORNER, EDGE - 0.02)], h, col, up)
    # round its edge a fascia, and laid boards under it down to the grass; open where the man still works
    for p, q in zip(out, out[1:]):
        L = math.hypot(q[0] - p[0], q[1] - p[1]); nx, nz = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        if nx * (p[0] + 4) + nz * (p[1] - 22) < 0: nx, nz = -nx, -nz
        for part, h0, h1, d, tone in (('wood', -0.185, -0.004, 0.03, 0.95), *(('wood', -0.2 - 0.135 * (i + 1) + 0.022, -0.2 - 0.135 * i, 0.0, 0.8 + 0.1 * (i % 2)) for i in range(8))):
            g = min(k.ground(-p[0], -p[1]), k.ground(-q[0], -q[1])) - 0.1
            if y + h1 < g: continue
            A, B = [(-(c[0] + nx * d), -(c[1] + nz * d)) for c in (p, q)]; m = max(1, round(L / 1.2))
            for t in range(m):
                C = [tuple(A[i] + (B[i] - A[i]) * u for i in (0, 1)) for u in (t / m, (t + 1) / m)]; col = shade(STAIN, tone * (0.92 + 0.16 * rnd('sk', p[0], h0, t)))
                quad(k, part, [(*C[0], y + h0), (*C[1], y + h0), (*C[1], y + h1), (*C[0], y + h1)], col, (-nx, -nz, 0))
                if d: quad(k, 'wood', [(*C[0], y + h1), (*C[1], y + h1), (C[1][0] + nx * d, C[1][1] + nz * d, y + h1), (C[0][0] + nx * d, C[0][1] + nz * d, y + h1)], shade(col, 1.08), (0, 0, 1))
        A, B = [(-(c[0] - nx * 0.05), -(c[1] - nz * 0.05)) for c in (p, q)]; quad(k, 'wall', [(*A, y - 1.35), (*B, y - 1.35), (*B, y - 0.03), (*A, y - 0.03)], 0x241b1a, (-nx, -nz, 0))
    # the bare frame there: joists, the beam on its posts, their concrete feet, and the deck's own dark behind
    b = lambda p, q, h0, h1, w_, c: beam(k, 'wood', (-p[0], -p[1], y + h0), (-q[0], -q[1], y + h0), w_, h1 - h0, c)
    for i, s in enumerate((-1.92, -1.42, -0.92, -0.4)): b((s, 22.6), (s, EDGE - 0.05), -0.17, -0.022, 0.05, shade(BEAM, 0.9 + 0.2 * rnd('jo', i)))
    b((WORK[0] - 0.05, EDGE - 0.03), (WING, EDGE - 0.03), -0.17, -0.022, 0.05, shade(BEAM, 1.05)); b((WORK[0] - 0.3, 23.98), (WING, 23.98), -0.32, -0.17, 0.1, shade(BEAM, 0.92))
    for s in (-1.8, -0.5):
        g = k.ground(-s, -23.98); k.box('wood', -s - 0.05, -s + 0.05, -24.03, -23.93, g + 0.05, y - 0.32, shade(BEAM, 0.88)); k.box('wall', -s - 0.12, -s + 0.12, -24.1, -23.86, g - 0.2, g + 0.09, 0xa8a49e)
    for i in range(6): quad(k, 'wall', [(-(-1.95), -23.0, y - 1.3 + 0.2 * i), (-WING, -23.0, y - 1.3 + 0.2 * i), (-WING, -23.0, y - 1.1 + 0.2 * i), (-(-1.95), -23.0, y - 1.1 + 0.2 * i)], shade(0x3a302c, 0.5 + 0.06 * i), (0, -1, 0))
    # five steps down to the grass
    s0, s1 = -3.35, -2.05; g = k.ground(2.7, -25.4); m = 5; rise = (y - g) / m
    for i in range(1, m):
        h, v = y - rise * i, EDGE + 0.03 + 0.28 * (i - 1)
        for j in range(2): a = v + 0.145 * j; quad(k, 'wood', [(-s0, -a, h), (-s1, -a, h), (-s1, -a - 0.138, h), (-s0, -a - 0.138, h)], shade(STAIN, 0.9 + 0.25 * rnd('st', i, j)), (0, 0, 1))
        v += 0.283; quad(k, 'wood', [(-s0, -v, h - 0.035), (-s1, -v, h - 0.035), (-s1, -v, h), (-s0, -v, h)], shade(STAIN, 1.02), (0, -1, 0)); quad(k, 'wall', [(-s0, -v + 0.03, h - rise), (-s1, -v + 0.03, h - rise), (-s1, -v + 0.03, h - 0.035), (-s0, -v + 0.03, h - 0.035)], 0x2f2321, (0, -1, 0))
    for s in (s0 - 0.03, s1 + 0.03): beam(k, 'wood', (-s, -EDGE - 0.02, y - rise - 0.2), (-s, -EDGE - 0.02 - 0.28 * (m - 1), g - 0.05), 0.05, 0.26, shade(STAIN, 0.9))


# ------------------------------------------------------------------ what stands on it
def lounge(k, s, v, turn, w, backs):
    """A seat of dark tube, its arms wound with light rope, thick pale cushions."""
    o = Spot(k, s, v, turn); h = w / 2
    for x in (-h, h):
        o.pipe([(x, 0.4, 0.0), (x, 0.4, 0.5), (x, 0.36, 0.585), (x, 0.28, 0.61), (x, -0.28, 0.6), (x, -0.36, 0.57), (x, -0.4, 0.48), (x, -0.42, 0.0)], 0.019, GRAPHITE)
        q = [(x, 0.24 - 0.48 * i / 15, 0.61 - 0.01 * i / 15) for i in range(16)]; tube(k, [o.P(*p) for p in q], [0.0285 if i % 2 else 0.0245 for i in range(16)], ROPE, 6, 'trim')
        o.pipe([(x, 0.4, 0.2), (x, -0.41, 0.18)], 0.016, GRAPHITE)
    for z, y in ((0.4, 0.2), (-0.41, 0.18), (-0.4, 0.5)): o.pipe([(-h, z, y), (h, z, y)], 0.016, GRAPHITE)
    for i in range(3): o.pipe([(-h + w * (i + 1) / 4, -0.41, 0.18), (-h + w * (i + 1) / 4, -0.4, 0.5)], 0.01, GRAPHITE, 4)
    n = max(1, backs - 1); u = (w - 0.06) / n
    for i in range(n): o.lump('render', (-h + 0.03 + u * (i + 0.5), 0.02, 0.31), (u / 2 - 0.004, 0.42, 0.095), shade(CUSHION, 0.99 + 0.03 * rnd('cu', i, s)), 0.3, (16, 7))
    u = (w - 0.08) / backs
    for i in range(backs): o.lump('render', (-h + 0.04 + u * (i + 0.5), -0.29, 0.61), (u / 2 - 0.005, 0.1, 0.235), shade(CUSHION, 1.0 + 0.04 * rnd('cb', i, s)), 0.42, (14, 7), 0.22)
    return o


def sage(k, s, v, turn, col=SAGE):
    """A garden chair of bent tube, its seat and back one run of slats."""
    o = Spot(k, s, v, turn); w = 0.27
    for x in (-1, 1): o.pipe([(x * w, 0.25, 0), (x * w, 0.24, 0.62), (x * w * 0.99, 0.19, 0.665), (x * w, -0.1, 0.68), (x * w * 0.93, -0.24, 0.72)], 0.0125, col); o.pipe([(x * w * 0.95, -0.29, 0), (x * w * 0.9, -0.2, 0.42), (x * w * 0.9, -0.27, 0.78)], 0.0125, col)
    o.pipe([(-w * 0.9, -0.27, 0.78), (-w * 0.55, -0.3, 0.81), (w * 0.55, -0.3, 0.81), (w * 0.9, -0.27, 0.78)], 0.0125, col); o.pipe([(-w, 0.21, 0.435), (w, 0.21, 0.435)], 0.011, col); o.pipe([(-w * 0.9, -0.2, 0.42), (w * 0.9, -0.2, 0.42)], 0.011, col)
    line = ((0.23, 0.42), (0.2, 0.452), (-0.13, 0.436), (-0.19, 0.47), (-0.295, 0.805))
    for i in range(9):
        x = -0.222 + 0.0555 * i; c = shade(col, 0.96 + 0.1 * rnd('sg', i, s))
        for (z0, y0), (z1, y1) in zip(line, line[1:]):
            n = (0, -(y1 - y0), z1 - z0) if z1 > z0 else (0, y1 - y0, z0 - z1)
            for d, t in ((0, 1.0), (-0.008, 0.8)): o.quad('trim', [(x - 0.017, z0, y0 + d), (x + 0.017, z0, y0 + d), (x + 0.017, z1, y1 + d), (x - 0.017, z1, y1 + d)], shade(c, t), n if d == 0 else tuple(-q for q in n))


def oval(k, s, v):
    """The long oval table of dark teak, laid for a summer lunch."""
    o = Spot(k, s, v); A, B, H, e = 0.98, 0.53, 0.75, 2.6; w = lambda z: A * max(0.0, 1 - (abs(z) / B) ** e) ** (1 / e)
    m = 9; q = 0.045
    for j in range(m):
        z0, z1 = -B + 2 * B * j / m, -B + 2 * B * (j + 1) / m - 0.005; c = shade(TEAK, 0.88 + 0.26 * rnd('ov', j)); a, b = w(z0), w(z1)
        if min(a, b) == 0: a, b = max(a, w(z0 * 0.93)), max(b, w(z1 * 0.93))
        o.quad('wood', [(-a, z0, H), (a, z0, H), (b, z1, H), (-b, z1, H)], c, (0, 0, 1))
    R = [(w(B * math.sin(t)) * (1 if math.cos(t) > 0 else -1), B * math.sin(t)) for t in (2 * math.pi * i / 28 for i in range(28))]
    for p, r in zip(R, R[1:] + R[:1]): o.quad('wood', [(*p, H - q), (*r, H - q), (*r, H), (*p, H)], shade(TEAK, 0.85), (p[0] + r[0], (p[1] + r[1]) * 3, 0))
    o.quad('wall', [(-0.8, -0.4, H - q), (0.8, -0.4, H - q), (0.8, 0.4, H - q), (-0.8, 0.4, H - q)], shade(TEAK, 0.5), (0, 0, -1))
    for x in (-0.62, 0.62):
        for z in (-0.3, 0.3): o.pipe([(x * 1.06, z * 1.08, 0), (x, z, H - q)], 0.036, shade(TEAK, 0.92), 4, 'wood')
        o.box('wood', x - 0.03, x + 0.03, -0.3, 0.3, 0.28, 0.35, shade(TEAK, 0.9), True); o.box('wood', x - 0.02, x + 0.02, -0.36, 0.36, H - 0.12, H - q, shade(TEAK, 0.8))
    o.box('wood', -0.62, 0.62, -0.035, 0.035, 0.29, 0.34, shade(TEAK, 0.95), True)
    PLATE, y = 0xf4f1ea, H
    for i in range(5): o.round(-0.72, -0.12, [(0.001, y + 0.008 * i), (0.1, y + 0.004 + 0.008 * i), (0.125, y + 0.014 + 0.008 * i)], shade(PLATE, 0.92 + 0.1 * (i % 2)), 12)
    for x, z, c in ((-0.35, 0.36, 0xc94b3f), (0.28, 0.33, 0x8fb070), (0.05, -0.02, 0x55507e), (0.62, 0.12, 0xe3bd5a), (-0.2, -0.3, 0xd98b4a), (0.42, -0.28, 0xb9cf8a)):          # (bowls of berries, salad, fruit)
        o.round(x, z, [(0.045, y), (0.085, y + 0.05), (0.092, y + 0.052), (0.083, y + 0.048)], PLATE, 10); o.lump('trim', (x, z, y + 0.045), (0.078, 0.078, 0.028), c, 1.0, (8, 4))
    for x, z in ((-0.5, 0.12), (-0.08, 0.38), (0.5, 0.36), (0.75, -0.2), (0.14, -0.38), (-0.52, -0.36)): o.round(x, z, [(0.026, y), (0.033, y + 0.1), (0.03, y + 0.1), (0.024, y + 0.02)], 0xd2dadc, 8)
    for x, z, c, h in ((-0.1, 0.16, 0x33402f, 0.3), (0.3, 0.06, 0xb9493f, 0.24), (0.38, 0.02, 0xc4d0ce, 0.28)): o.round(x, z, [(0.036, y), (0.037, y + h * 0.6), (0.013, y + h * 0.78), (0.013, y + h), (0.001, y + h)], c, 8)
    o.box('trim', -0.62, -0.34, -0.1, 0.06, y, y + 0.018, 0xb98d63); o.lump('trim', (-0.48, -0.02, y + 0.05), (0.11, 0.05, 0.04), 0xc78f55, 0.8, (8, 4))          # (bread on its board)


def furniture(k):
    # the couch under the window, the low stone table before it, two armchairs across from it
    c = lounge(k, -5.75, 20.16, 0.0, 2.25, 3); lounge(k, -7.0, 22.35, math.pi * 0.72, 0.86, 1); lounge(k, -5.35, 23.1, math.pi * 1.04, 0.86, 1)
    c.lump('render', (-0.78, 0.0, 0.5), (0.2, 0.09, 0.16), 0x8c9c7c, 0.5, (10, 6), 0.5); c.box('trim', 0.62, 0.98, -0.1, 0.42, 0.405, 0.425, 0x6f87a0); c.box('trim', 0.66, 0.94, 0.42, 0.435, 0.2, 0.42, 0x66809a)      # (a cushion, a blanket hung over the edge)
    t = Spot(k, -5.75, 21.55); t.box('stone', -0.7, 0.7, -0.42, 0.42, 0.33, 0.352, STONE, True)
    for x in (-0.66, 0.66):
        for z in (-0.38, 0.38): t.box('trim', x - 0.025, x + 0.025, z - 0.025, z + 0.025, 0, 0.33, GRAPHITE)
    t.box('trim', -0.68, 0.68, -0.4, -0.37, 0.29, 0.33, GRAPHITE); t.box('trim', -0.68, 0.68, 0.37, 0.4, 0.29, 0.33, GRAPHITE)
    t.box('trim', -0.5, -0.24, -0.12, 0.08, 0.352, 0.366, 0xc9694f); t.box('trim', -0.47, -0.25, -0.1, 0.06, 0.366, 0.378, 0xf0ebdf)
    for x, z in ((0.1, 0.16), (0.36, -0.12)): t.round(x, z, [(0.028, 0.352), (0.036, 0.43), (0.032, 0.43), (0.022, 0.37)], 0xefe9dc, 9)
    t.box('trim', 0.44, 0.56, 0.08, 0.2, 0.352, 0.366, 0x3a3636); t.box('lit', 0.465, 0.535, 0.105, 0.175, 0.366, 0.5, 0xffd998); t.box('trim', 0.45, 0.55, 0.09, 0.19, 0.5, 0.515, 0x3a3636)      # (a lantern)
    # the long table before the wall, chairs round it, a child's one, drinks in a tub
    oval(k, -3.2, 21.35)
    for s, v, a in ((-3.75, 20.42, 0.06), (-2.75, 20.4, -0.1), (-2.5, 22.4, math.pi - 0.35), (-3.75, 22.3, math.pi + 0.12), (-4.62, 21.3, math.pi / 2 + 0.1)): sage(k, s, v, a)
    o = Spot(k, -1.78, 21.4, -math.pi / 2 - 0.2); CREAM = 0xd8c6a4
    for x in (-0.13, 0.13): o.pipe([(x * 1.15, 0.16, 0), (x, 0.12, 0.34)], 0.014, CREAM); o.pipe([(x * 1.15, -0.18, 0), (x, -0.13, 0.36), (x * 0.95, -0.19, 0.62)], 0.014, CREAM)
    o.lump('trim', (0, 0, 0.345), (0.17, 0.16, 0.014), 0x8f918f, 0.5, (10, 4)); o.box('trim', -0.14, 0.14, -0.195, -0.18, 0.47, 0.63, CREAM, True)
    o = Spot(k, -4.75, 22.75); o.round(0, 0, [(0.13, 0), (0.17, 0.2), (0.185, 0.205), (0.16, 0.19)], STEEL, 14); o.round(0, 0, [(0.16, 0.16), (0.001, 0.165)], 0xdfe7ea, 12)
    for i in range(6): a = i * 1.05; o.round(0.09 * math.cos(a), 0.09 * math.sin(a), [(0.03, 0.1), (0.03, 0.22), (0.012, 0.28), (0.012, 0.33), (0.001, 0.33)], (0x3f5a3c, 0x6b4a2c)[i % 2], 7)


def work(k):
    """What the man has round him: trestles with the last boards, a saw on them, his box of screws, level, cup and drill's case."""
    o = Spot(k, -0.92, 21.95, math.pi / 2); P = 0xc79f6f                                   # (x along the boards)
    for x in (-0.55, 0.55):
        o.box('wood', x - 0.04, x + 0.04, -0.33, 0.33, 0.6, 0.66, P, True)
        for z in (-1, 1):
            for q in (-1, 1): o.pipe([(x + q * 0.17, z * 0.34, 0), (x, z * 0.26, 0.63)], 0.022, shade(P, 0.9), 4, 'wood')
        o.box('wood', x - 0.09, x + 0.09, -0.29, -0.265, 0.25, 0.31, shade(P, 0.95), True); o.box('wood', x - 0.09, x + 0.09, 0.265, 0.29, 0.25, 0.31, shade(P, 0.95), True)
    for i in range(3): o.box('wood', -0.95 + 0.06 * i, 0.93 - 0.05 * (i % 2), -0.26 + 0.158 * i, -0.115 + 0.158 * i, 0.66, 0.688, shade(STAIN, 0.95 + 0.12 * i), True)
    o.box('wood', -0.85, 0.7, -0.2, -0.06, 0.689, 0.716, shade(STAIN, 1.1), True)
    o.quad('trim', [(0.1, 0.0, 0.692), (0.55, 0.02, 0.692), (0.55, 0.11, 0.692), (0.1, 0.06, 0.692)], 0xc9ced2, (0, 0, 1)); o.box('trim', 0.55, 0.68, 0.0, 0.13, 0.689, 0.712, 0xd08a3f)          # (a hand saw)
    o = Spot(k, -1.75, 23.05, 0.3); o.box('trim', -0.17, 0.17, -0.11, 0.11, 0, 0.015, 0x3f6f73); [o.box('trim', *q, 0.015, 0.075, 0x3f6f73) for q in ((-0.17, 0.17, -0.11, -0.1), (-0.17, 0.17, 0.1, 0.11), (-0.17, -0.16, -0.1, 0.1), (0.16, 0.17, -0.1, 0.1), (-0.005, 0.005, -0.1, 0.1))]
    o.lump('trim', (-0.085, 0, 0.03), (0.07, 0.09, 0.022), 0x9a8f7c, 0.6, (10, 4)); o.lump('trim', (0.085, 0, 0.028), (0.07, 0.09, 0.018), 0xb5b9bb, 0.6, (10, 4))
    o = Spot(k, -2.35, 23.62, 0.05); o.box('trim', -0.3, 0.3, -0.025, 0.025, 0, 0.055, 0xe0b54a); o.box('trim', -0.03, 0.03, -0.018, 0.018, 0.055, 0.058, 0xb7d68a)
    o = Spot(k, -2.05, 22.72, 0.0); o.round(0, 0, [(0.036, 0), (0.042, 0.095), (0.037, 0.095), (0.034, 0.075), (0.001, 0.075)], 0x7f98a0, 10)
    o = Spot(k, -0.62, 23.1, -0.4); o.box('trim', -0.2, 0.2, -0.14, 0.14, 0, 0.1, 0x3a4c50); o.box('trim', -0.05, 0.05, 0.14, 0.17, 0.04, 0.065, 0x202629)
    for i in range(9): o = Spot(k, -1.3 + 0.5 * rnd('sd', i), 22.3 + 0.6 * rnd('se', i), i); o.quad('trim', [(-0.05, -0.02, 0.003), (0.05, -0.03, 0.003), (0.04, 0.03, 0.003), (-0.03, 0.04, 0.003)], 0xc9a679, (0, 0, 1))          # (sawdust under the trestles)


# ------------------------------------------------------------------ the barrel sauna
SAUNA, WAY, LONG, RAD = (-2.08, 26.98), math.radians(76), 1.1, 1.0          # its middle, the way its door looks (0 the garden, a quarter the lane), half its length, its radius
FLUE = -0.62                                                             # (its chimney, along the barrel)


def sauna(k):
    g = min(k.ground(-SAUNA[0] + a, -SAUNA[1] + b) for a in (-0.9, 0.9) for b in (-0.9, 0.9)); hi = k.ground(-SAUNA[0], -SAUNA[1])
    o = Spot(k, *SAUNA, WAY, BASE + hi); C = RAD + 0.16; PINE_, n = 0xc18f60, 32; wall = LONG - 0.42                              # (y of its axis; z along it, the door's end the greater)
    at = lambda i, r, z: (r * math.sin(2 * math.pi * i / n), z, C + r * math.cos(2 * math.pi * i / n)); N = lambda i: (math.sin(2 * math.pi * i / n), 0, math.cos(2 * math.pi * i / n))
    Z = (-LONG, -0.72, -0.05, 0.62, LONG)
    for i in range(n):
        c = mix(shade(PINE_, 0.84 + 0.3 * rnd('sa', i)), 0x8f7a66, 0.25 * rnd('sg', i)); g_ = 0.06
        for z0, z1 in zip(Z, Z[1:]): o.quad('board', [at(i + g_, RAD, z0), at(i + 1 - g_, RAD, z0), at(i + 1 - g_, RAD, z1), at(i + g_, RAD, z1)], c, N(i + 0.5))
        o.quad('wall', [at(i - g_, RAD - 0.004, -LONG), at(i + g_, RAD - 0.004, -LONG), at(i + g_, RAD - 0.004, LONG), at(i - g_, RAD - 0.004, LONG)], 0x3d2c22, N(i))
        o.quad('board', [at(i, RAD - 0.045, wall), at(i + 1, RAD - 0.045, wall), at(i + 1, RAD - 0.045, LONG), at(i, RAD - 0.045, LONG)], shade(c, 0.86), tuple(-q for q in N(i + 0.5)))      # (its inside, over the little porch)
        o.quad('board', [at(i, RAD - 0.045, -LONG), at(i + 1, RAD - 0.045, -LONG), at(i + 1, RAD - 0.045, -LONG + 0.09), at(i, RAD - 0.045, -LONG + 0.09)], shade(c, 0.8), tuple(-q for q in N(i + 0.5)))
        for z, d in ((LONG, 1), (-LONG, -1)): o.quad('wood', [at(i, RAD - 0.045, z), at(i + 1, RAD - 0.045, z), at(i + 1, RAD, z), at(i, RAD, z)], shade(c, 1.12), (0, d, 0))
    for z in (-0.86, -0.05, 0.86):                                          # steel hoops with their bolts
        for i in range(n):
            for r, z0, z1, m in ((RAD + 0.007, z - 0.025, z + 0.025, None),): o.quad('wall', [at(i, r, z0), at(i + 1, r, z0), at(i + 1, r, z1), at(i, r, z1)], shade(0x8f959b, 0.95 + 0.1 * (i % 2)), N(i + 0.5))
        o.box('trim', RAD + 0.0, RAD + 0.045, z - 0.03, z + 0.03, C - 0.05, C + 0.05, 0x777d83, True)
    # a coat of dark shingles over its top
    m = 11; a0, a1 = -5.6, 5.6
    for i in range(m):
        p, q = a0 + (a1 - a0) * i / m, a0 + (a1 - a0) * (i + 1) / m; up = 1 if (p + q) / 2 < 0 else -1
        for j in range(8):
            z0, z1 = -LONG - 0.03 + (2 * LONG + 0.06) * j / 8, -LONG - 0.03 + (2 * LONG + 0.06) * (j + 1) / 8; r0, r1 = (RAD + 0.034, RAD + 0.02) if up > 0 else (RAD + 0.02, RAD + 0.034)
            o.quad('render', [at(p, r0, z0), at(q, r1, z0), at(q, r1, z1), at(p, r0, z1)], shade(0x4b4a4e, 0.82 + 0.36 * rnd('sh', i, j)), N((p + q) / 2))
        e = p if up > 0 else q; o.quad('render', [at(e, RAD + 0.018, -LONG - 0.03), at(e, RAD + 0.018, LONG + 0.03), at(e, RAD + 0.034, LONG + 0.03), at(e, RAD + 0.034, -LONG - 0.03)], 0x2e2d31, N(e - up * 1.5))      # (each row's thick lower edge)
        for z, d in ((-LONG - 0.03, -1), (LONG + 0.03, 1)): o.quad('wall', [at(p, RAD - 0.0, z), at(q, RAD - 0.0, z), at(q, RAD + 0.034, z), at(p, RAD + 0.034, z)], 0x3a393c, (0, d, 0)); o.quad('wall', [at(p, RAD, z - d * 0.03), at(q, RAD, z - d * 0.03), at(q, RAD, z), at(p, RAD, z)], 0x2c2b2e, tuple(-x for x in N((p + q) / 2)))
    for p in (a0, a1): o.quad('wall', [at(p, RAD, -LONG), at(p, RAD, LONG), at(p, RAD + 0.034, LONG), at(p, RAD + 0.034, -LONG)], 0x3a393c, (math.copysign(1, p), 0, -0.6))
    # its two ends: upright boards in the round, the door with its tall pane, a round window at the back
    r = RAD - 0.045; D = (-0.33, 0.33, C - 0.76, C + 0.72); G = (-0.21, 0.21, C - 0.5, C + 0.6)
    top = lambda x: C + math.sqrt(max(0.0, r * r - x * x)); low = lambda x: C - math.sqrt(max(0.0, r * r - x * x)); m = 16
    for i in range(m):
        x0, x1 = -r + 2 * r * i / m, -r + 2 * r * (i + 1) / m; c = shade(0xcb9a69, 0.86 + 0.26 * rnd('fr', i)); xm = (x0 + x1) / 2
        for y0, y1, z in (((low(x0), low(x1)), (top(x0), top(x1)), wall),) if abs(xm) > 0.34 else (((D[3],) * 2, (top(x0), top(x1)), wall), ((low(x0), low(x1)), (D[2],) * 2, wall)):
            o.quad('board', [(x0, z, y0[0]), (x1 - 0.006, z, y0[1]), (x1 - 0.006, z, y1[1]), (x0, z, y1[0])], c, (0, 1, 0)); o.quad('trim', [(x1 - 0.007, z + 0.002, y0[1]), (x1, z + 0.002, y0[1]), (x1, z + 0.002, y1[1]), (x1 - 0.007, z + 0.002, y1[1])], 0x553a28, (0, 1, 0))
        z = -LONG + 0.09; w = 0.24; mid = C + 0.22; hole = abs(xm) < w
        for y0, y1 in (((low(x0), low(x1)), (top(x0), top(x1))),) if not hole else (((mid + w * 0.96,) * 2, (top(x0), top(x1))), ((low(x0), low(x1)), (mid - w * 0.96,) * 2)): o.quad('board', [(x0, z, y0[0]), (x1 - 0.006, z, y0[1]), (x1 - 0.006, z, y1[1]), (x0, z, y1[0])], c, (0, -1, 0))
    q = [(math.cos(2 * math.pi * i / 20), math.sin(2 * math.pi * i / 20)) for i in range(20)]
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        w, z = 0.215, -LONG + 0.09; o.quad('board', [(a * w, z - 0.03, mid + b * w), (c * w, z - 0.03, mid + d * w), (c * 0.36, z - 0.03, mid + d * 0.36), (a * 0.36, z - 0.03, mid + b * 0.36)], 0x8a5f3f, (0, -1, 0)); o.quad('lit', [(0, z - 0.01, mid), (a * w, z - 0.01, mid + b * w), (c * w, z - 0.01, mid + d * w)], [0xffd08a, 0xe89a55, 0xe89a55], (0, -1, 0))
    LEAF = 0x9a6a45; f = wall + 0.02
    for x0, x1, y0, y1 in ((D[0], G[0], D[2], D[3]), (G[1], D[1], D[2], D[3]), (G[0], G[1], D[2], G[2]), (G[0], G[1], G[3], D[3])): o.quad('board', [(x0, f, y0), (x1, f, y0), (x1, f, y1), (x0, f, y1)], LEAF, (0, 1, 0))
    for x0, x1, y0, y1 in ((D[0] - 0.07, D[0], D[2], D[3] + 0.07), (D[1], D[1] + 0.07, D[2], D[3] + 0.07), (D[0], D[1], D[3], D[3] + 0.07)): o.box('board', x0, x1, wall, wall + 0.05, y0, y1, shade(0xb98556, 0.95), True)
    o.box('trim', 0.25, 0.285, f, f + 0.05, C - 0.12, C + 0.2, 0x6b4a34, True); [o.box('trim', D[0] - 0.02, D[0] + 0.1, f, f + 0.012, y, y + 0.05, 0x3c3a3c) for y in (C - 0.6, C + 0.5)]
    o.quad('pane', [(G[0], f - 0.004, G[2]), (G[1], f - 0.004, G[2]), (G[1], f - 0.004, G[3]), (G[0], f - 0.004, G[3])], 0xb9a08c, (0, 1, 0))
    # through it: benches along both sides, the stove with its stones and its fire, a warm lamp
    B0 = -LONG + 0.12; glow = lambda c, p: shade(c, 0.45 + 0.75 / (1 + 1.6 * math.dist(p, (0.15, -0.3, C + 0.55))))
    def th(P, c, n_): o.quad('things', P, [glow(c, p) for p in P], n_)
    I = ((0.74, C - 0.62), (0.93, C), (0.62, C + 0.7))                      # (the room in the round: half its width at the floor, the seats, the ceiling)
    for (a, y0), (b_, y1) in zip(I, I[1:]): th([(-a, B0, y0), (a, B0, y0), (b_, B0, y1), (-b_, B0, y1)], 0xf0b273, (0, 1, 0))
    for a, y, c, up in ((*I[0], 0xa87449, 1), (*I[2], 0xe0a468, -1)): th([(-a, B0, y), (a, B0, y), (a, wall, y), (-a, wall, y)], c, (0, 0, up))
    for d in (-1, 1):
        for (a, y0), (b_, y1) in zip(I, I[1:]): th([(d * a, B0, y0), (d * a, wall, y0), (d * b_, wall, y1), (d * b_, B0, y1)], 0xd99a5f, (-d, 0, 0))
        th([(d * 0.9, B0, C - 0.18), (d * 0.36, B0, C - 0.18), (d * 0.36, wall, C - 0.18), (d * 0.9, wall, C - 0.18)], 0xffc98d, (0, 0, 1)); th([(d * 0.36, B0, C - 0.26), (d * 0.36, wall, C - 0.26), (d * 0.36, wall, C - 0.18), (d * 0.36, B0, C - 0.18)], 0xd59a62, (-d, 0, 0))
    s0 = B0 + 0.05; th([(-0.2, s0 + 0.4, C - 0.6), (0.2, s0 + 0.4, C - 0.6), (0.2, s0 + 0.4, C - 0.02), (-0.2, s0 + 0.4, C - 0.02)], 0x4a4448, (0, 1, 0)); o.quad('lit', [(-0.12, s0 + 0.404, C - 0.45), (0.12, s0 + 0.404, C - 0.45), (0.12, s0 + 0.404, C - 0.22), (-0.12, s0 + 0.404, C - 0.22)], [0xffc05a, 0xffb04a, 0xf0702c, 0xf0702c], (0, 1, 0))
    for i in range(9): x, y = -0.16 + 0.04 * i + 0.01 * rnd(i), C - 0.02 + 0.07 * rnd('ss', i); th([(x - 0.045, s0 + 0.41, y - 0.03), (x + 0.045, s0 + 0.41, y - 0.03), (x + 0.03, s0 + 0.41, y + 0.05), (x - 0.03, s0 + 0.41, y + 0.05)], 0x8d8488, (0, 1, 0))
    o.box('lit', -0.4, -0.28, B0 + 0.01, B0 + 0.07, C + 0.4, C + 0.56, 0xffe0a6)
    # the porch in its mouth: slatted seats, a lantern, a step; the cradles under it; the flue
    for i in range(5): o.quad('wood', [(-0.52 + 0.21 * i, wall + 0.04, C - 0.8), (-0.32 + 0.21 * i, wall + 0.04, C - 0.8), (-0.32 + 0.21 * i, LONG - 0.02, C - 0.8), (-0.52 + 0.21 * i, LONG - 0.02, C - 0.8)], shade(0xb98a5e, 0.9 + 0.2 * rnd('po', i)), (0, 0, 1))
    for d in (-1, 1): o.box('wood', min(d * 0.52, d * 0.88), max(d * 0.52, d * 0.88), wall + 0.06, LONG - 0.03, C - 0.42, C - 0.38, 0xc79867, True)
    o.box('trim', -0.52, -0.42, wall + 0.02, wall + 0.12, C + 0.42, C + 0.45, 0x35343a); o.box('lit', -0.505, -0.435, wall + 0.035, wall + 0.105, C + 0.28, C + 0.42, 0xffe0a6)
    base = g - hi - 0.1
    for z in (-0.86, 0.0, 0.86):
        L = [(-0.78, base), (0.78, base), (0.78, 0.36)] + [(x, C - math.sqrt(RAD * RAD - x * x) + 0.004) for x in (0.6, 0.35, 0.0, -0.35, -0.6)] + [(-0.78, 0.36)]
        for d in (-1, 1):
            for i in range(1, len(L) - 1): o.quad('wood', [(p[0], z + d * 0.045, p[1]) for p in (L[0], L[i], L[i + 1])], 0x8a6a4c, (0, d, 0))
        for d in (-1, 1): o.quad('wood', [(d * 0.78, z - 0.045, base), (d * 0.78, z + 0.045, base), (d * 0.78, z + 0.045, 0.36), (d * 0.78, z - 0.045, 0.36)], 0x7d5f44, (d, 0, 0))
    for i, (h, z) in enumerate(((0.3, 0.3), (0.15, 0.58))):
        for j in range(2): o.box('wood', -0.36, 0.36, LONG + z - 0.27 + 0.14 * j, LONG + z - 0.135 + 0.14 * j, h - 0.035, h, shade(0xb98a5e, 0.92 + 0.15 * j), True)
        for x in (-0.33, 0.33): o.box('wood', x - 0.025, x + 0.025, LONG + z - 0.25, LONG + z - 0.02, -0.12, h - 0.035, 0x94704f)
    F, y1 = (0.0, FLUE), C + RAD; o.round(*F, [(0.15, y1 - 0.06), (0.15, y1 + 0.05), (0.085, y1 + 0.09)], 0x55585d, 12, 'wall'); o.round(*F, [(0.075, y1), (0.075, y1 + 0.42), (0.082, y1 + 0.42), (0.082, y1 + 0.46), (0.075, y1 + 0.46), (0.075, y1 + 0.86)], STEEL, 12, 'wall')
    o.round(*F, [(0.073, y1 + 0.86), (0.001, y1 + 0.84)], 0x1f1d1f, 10); o.round(*F, [(0.15, y1 + 0.95), (0.001, y1 + 1.03)], shade(STEEL, 0.95), 12, 'wall'); [o.pipe([(0.07 * math.cos(a), FLUE + 0.07 * math.sin(a), y1 + 0.84), (0.1 * math.cos(a), FLUE + 0.1 * math.sin(a), y1 + 0.96)], 0.008, 0x8b9096, 4) for a in (0.5, 2.6, 4.7)]
    # wood stacked in its lee, a bucket with its ladle, a towel, a birch whisk by the door
    w = Spot(k, SAUNA[0] - 0.3, SAUNA[1] - 1.24, WAY + math.pi / 2, BASE + hi)
    for j in range(4):
        for i in range(8 - (j == 3) * 2): x = -0.52 + 0.145 * i + 0.07 * (j % 2); q = 0.066; c = shade(0xc9a078, 0.8 + 0.4 * rnd('wd', i, j)); ring = [(x + q * math.cos(a), 0.05 + 0.125 * j + q * math.sin(a)) for a in (0.4 + math.pi * 2 * t / 6 for t in range(6))]; [w.quad('trim', [(p[0], e, p[1]) for p in ring], c, (0, d, 0)) for e, d in ((-0.17, -1), (0.17, 1))]; [w.quad('trim', [(p[0], -0.17, p[1]), (r_[0], -0.17, r_[1]), (r_[0], 0.17, r_[1]), (p[0], 0.17, p[1])], shade(0x8b7766, 0.85 + 0.2 * rnd(i, j)), (p[0] + r_[0] - 2 * x, 0, p[1] + r_[1] - 2 * (0.05 + 0.125 * j))) for p, r_ in zip(ring, ring[1:] + ring[:1]) if p[1] + r_[1] > 2 * (0.02 + 0.125 * j)]
    o.round(0.62, LONG + 0.32, [(0.12, -0.02), (0.15, 0.24), (0.135, 0.24), (0.13, 0.17), (0.001, 0.17)], 0xb98654, 12); [o.round(0.62, LONG + 0.32, [(r_, y), (r_ + 0.001, y + 0.02)], 0x4b4a4e, 12) for r_, y in ((0.129, 0.03), (0.146, 0.17))]; o.pipe([(0.6, LONG + 0.3, 0.12), (0.8, LONG + 0.42, 0.4)], 0.011, 0xc79867, 5)
    o.box('trim', 0.48, 0.66, wall + 0.012, wall + 0.03, C - 0.12, C + 0.32, 0xd9cdb8, True); o.box('trim', 0.48, 0.66, wall + 0.012, wall + 0.032, C - 0.07, C - 0.03, 0x8c9c7c)
    for i in range(16): a, x = 0.5 * (rnd('vh', i) - 0.5), -0.62 + 0.1 * (rnd('vi', i) - 0.5); y = C - 0.02 - 0.26 * rnd('vj', i); o.quad('trim', [(x, wall + 0.05, y + 0.07), (x + 0.05 + a * 0.1, wall + 0.075, y), (x, wall + 0.06, y - 0.07), (x - 0.05 + a * 0.1, wall + 0.045, y)], shade(0x7d9a5f, 0.8 + 0.4 * rnd('vk', i)), (0, 1, 0.2))


UNITS = lambda at: [homes.unit('terrass', at, deck, (4.1, -22.4, 0.3), (-1, 10, -28, -18)), homes.unit('laud', at, lambda k: (furniture(k), work(k)), (4.1, -21.6, 1.0), (-1, 10, -27, -18)), homes.unit('saun', at, sauna, (-SAUNA[0], -SAUNA[1], 1.0), (-2, 6, -31, -23))]
