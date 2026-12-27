"""The terrace behind Elva 35b and the hot tub beside it (Martin, 27 Dec 2026: "add a terrace behind it, it is roughly one meter high with a couch and
table. use blender for everything ... to the blue round add a tünnisaun which is steaming", then "cut the end of the terrace off", at the house's own corner, and
"actually it is also known as kümblustünn ... please change it to this", with a picture of a round tub of upright staves, its stove outside), after his own drawing over the garden and photographs of the
terrace, none of which are in the repository. Units of elva35b.py, in its frames: s along Elva, v into the garden, heights as on the map. The man who is
finishing it is a person of his own (tools/heroes, src/world/elvabuilder.js, which knows where his boards lie: WORK).
"""
import math

import homes
from homes import S, beam, mix, quad, rnd, shade, tube, turned

BASE = 38.7
Y = lambda h: h - BASE
TOP = 39.42                                                          # the boards, level with the garden door's sill
EDGE, SIDE, HOUSE, WING = 24.3, -6.97, 19.62, -0.32                    # its front edge, its end (level with the house's own), the walls it lies against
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
def rim():
    """Its outer edge as a line, from the wing's end round the corner to the house."""
    return [(WING, EDGE), (WORK[0], EDGE), (-3.4, EDGE), (-5.0, EDGE), (SIDE, EDGE), (SIDE, 21.9), (SIDE, HOUSE)]


def deck(k):
    n, y = 31, Y(TOP); w = (EDGE - HOUSE) / n; sheet = lambda pts, h, col, up: quad(k, 'wall', [(-s, -v, h) for s, v in pts], col, (0, 0, up))
    # the boards along the house, each a shade of its own, butted where the joists are; nothing but dark between them
    for j in range(n):
        v0, v1 = HOUSE + w * j + 0.003, HOUSE + w * (j + 1) - 0.004
        last = WORK[0] - 0.02 if v0 > WORK[1] - 0.01 else WING
        if j >= n - 2 and j == n - 1: last -= 0.5                     # (the very last row one joist shorter still)
        cut = SIDE + 0.5 * (2 + (j * 7) % 5) + 1.0; cuts = [c for c in (cut, cut + 3.0) if SIDE + 0.4 < c < last - 0.4]
        ends = [None, *cuts, last]
        for i, (p, q) in enumerate(zip(ends, ends[1:])):
            col = mix(shade(STAIN, 0.82 + 0.36 * rnd('dk', j, i)), 0x7d5a4c, 0.35 * rnd('dkw', i, j)); a = SIDE if p is None else p + 0.003; b = q - 0.003
            m = max(1, round((b - a) / 1.1))
            for t in range(m):
                u0, u1 = t / m, (t + 1) / m; c0, c1 = a + (b - a) * u0, a + (b - a) * u1; L = [(c0, v0), (c1, v0), (c1, v1), (c0, v1)]
                quad(k, 'wood', [(-s, -v, y) for s, v in L], col, (0, 0, 1))
            for c in (a + 0.06, b - 0.06):                            # (two screws at each end)
                for v in (v0 + 0.03, v1 - 0.03): quad(k, 'trim', [(-c + x * 0.007, -v + z * 0.007, y + 0.002) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0x2d2220, (0, 0, 1))
    out = [p for p in rim() if p[1] < EDGE or p[0] <= WORK[0]]
    for h, col, up in ((y - 0.02, 0x2a1e1c, 1), (y - 0.03, 0x3a2b26, -1)):
        sheet([(SIDE + 0.02, HOUSE), (WING, HOUSE), (WING, 22.9), (SIDE + 0.02, 22.9)], h, col, up)
        sheet([(SIDE + 0.02, 22.9), (WING, 22.9), (WING, WORK[1] - 0.02), (SIDE + 0.02, WORK[1] - 0.02)], h, col, up)
        sheet([(SIDE + 0.02, WORK[1] - 0.02), (WORK[0], WORK[1] - 0.02), (WORK[0], EDGE - 0.02), (SIDE + 0.02, EDGE - 0.02)], h, col, up)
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
    c = lounge(k, -5.62, 20.16, 0.0, 2.25, 3); lounge(k, -6.3, 23.2, math.pi * 0.9, 0.86, 1); lounge(k, -5.12, 23.3, math.pi * 1.07, 0.86, 1)
    c.lump('render', (-0.78, 0.0, 0.5), (0.2, 0.09, 0.16), 0x8c9c7c, 0.5, (10, 6), 0.5); c.box('trim', 0.62, 0.98, -0.1, 0.42, 0.405, 0.425, 0x6f87a0); c.box('trim', 0.66, 0.94, 0.42, 0.435, 0.2, 0.42, 0x66809a)      # (a cushion, a blanket hung over the edge)
    t = Spot(k, -5.68, 21.6); t.box('stone', -0.7, 0.7, -0.42, 0.42, 0.33, 0.352, STONE, True)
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
    o = Spot(k, -4.2, 23.75); o.round(0, 0, [(0.13, 0), (0.17, 0.2), (0.185, 0.205), (0.16, 0.19)], STEEL, 14); o.round(0, 0, [(0.16, 0.16), (0.001, 0.165)], 0xdfe7ea, 12)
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


# ------------------------------------------------------------------ the hot tub
TUB, RAD, TALL = (-2.1, 26.8), 0.95, 1.0                                # its middle, its radius and height over the boards it stands on
STOVE = -0.35                                                           # the way from its middle to its stove (0 the garden, a quarter the lane)
PAD, LIFT = ((-3.25, 1.2, 25.72, 27.75), (-3.25, -0.72, 27.75, 28.42)), 0.13          # those boards, in two pieces round the swing, and how high they lie


def folding(o, seat=0xb9824e):
    """A folding garden chair of oiled wood with arms, its legs crossed."""
    c = lambda i: shade(seat, 0.9 + 0.2 * rnd('fc', i, o.s))
    for x in (-0.25, 0.25):
        d = 1 if x > 0 else -1
        for i, path in enumerate(([(x, 0.26, 0.0), (x, -0.2, 0.45), (x, -0.42, 1.0)], [(x - d * 0.035, -0.3, 0.0), (x - d * 0.035, 0.22, 0.44)], [(x, 0.2, 0.42), (x, 0.24, 0.66)])): o.pipe(path, 0.02, c(i), 4, 'wood')
        o.box('wood', x - 0.032, x + 0.032, -0.32, 0.29, 0.655, 0.68, c(4), True); o.pipe([(x - d * 0.02, -0.22, 0.425), (x - d * 0.02, 0.25, 0.44)], 0.018, c(5), 4, 'wood')
    for i in range(8): z = -0.2 + 0.058 * i; o.box('wood', -0.23, 0.23, z, z + 0.045, 0.44, 0.458, c(10 + i), True)
    for i in range(7):                                                    # (the back's slats, leaning as its posts do)
        y = 0.53 + 0.066 * i; z = -0.2 - 0.4 * (y - 0.45); P = [(-0.24, z, y), (0.24, z, y), (0.24, z - 0.02, y + 0.05), (-0.24, z - 0.02, y + 0.05)]
        o.quad('wood', [(p[0], p[1] + 0.012, p[2]) for p in P], c(20 + i), (0, 1, 0.4)); o.quad('wood', [(p[0], p[1] - 0.012, p[2]) for p in P], shade(c(20 + i), 0.9), (0, -1, -0.4)); o.quad('wood', [(-0.24, z - 0.032, y + 0.05), (0.24, z - 0.032, y + 0.05), (0.24, z - 0.008, y + 0.05), (-0.24, z - 0.008, y + 0.05)], c(30 + i), (0, 0, 1))
    o.pipe([(-0.25, 0.26, 0.05), (0.25, 0.26, 0.05)], 0.014, c(40), 4, 'wood'); o.pipe([(-0.25, -0.3, 0.05), (0.25, -0.3, 0.05)], 0.014, c(41), 4, 'wood')


def towel(o, x0, x1, low, col=0xf0eee9):
    """A towel hung over the chair's back, falling in soft folds behind it."""
    n = 10; line = [(-0.3, 0.72), (-0.385, 0.985), (-0.42, 1.03), (-0.462, 1.01), (-0.47, 0.8), (-0.475, low)]
    F = lambda i, j: 0.014 * math.sin(i * 1.9 + 0.6) * min(1.0, j / 3)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        for j, ((z0, y0), (z1, y1)) in enumerate(zip(line, line[1:])):
            q = [(a, z0 - F(i, j), y0), (b, z0 - F(i + 1, j), y0), (b, z1 - F(i + 1, j + 1), y1), (a, z1 - F(i, j + 1), y1)]
            c = shade(col, 0.94 + 0.08 * math.cos(i * 1.9)); o.quad('render', q, c, (0, -1, 0.1) if j > 2 else (0, 0.6, 1)); o.quad('render', q, shade(c, 0.82), (0, 1, -0.1) if j > 2 else (0, -0.6, -1))


def tub(k):
    hi = max(k.ground(-s, -v) for a, b, c, d in PAD for s in (a, (a + b) / 2, b) for v in (c, d)); low = min(k.ground(-s, -v) for a, b, c, d in PAD for s in (a, b) for v in (c, d))
    print(f'  the tub stands on {hi + BASE + LIFT:.2f}')
    # a low floor of the terrace's own boards under it
    y = hi + LIFT; n = 0
    for a, b, c, d in PAD:
        m = round((d - c) / 0.147)
        for j in range(m):
            v0, v1 = c + (d - c) * j / m + 0.003, c + (d - c) * (j + 1) / m - 0.004; e = [a, a + 0.9 + 0.55 * ((j * 3) % 4), b] if b - a > 3 else [a, b]; n += 1
            for i, (p, q) in enumerate(zip(e, e[1:])):
                t = max(1, round((q - p) / 0.9)); col = mix(shade(STAIN, 0.84 + 0.34 * rnd('tp', n, i)), 0x7d5a4c, 0.35 * rnd('tw', i, n))
                for u in range(t): x0, x1 = p + (q - p) * u / t + (0.003 if u == 0 else 0), p + (q - p) * (u + 1) / t - (0.003 if u == t - 1 else 0); quad(k, 'wood', [(-x0, -v0, y), (-x1, -v0, y), (-x1, -v1, y), (-x0, -v1, y)], col, (0, 0, 1))
        quad(k, 'wall', [(-a, -c, y - 0.02), (-b, -c, y - 0.02), (-b, -d, y - 0.02), (-a, -d, y - 0.02)], 0x2a1e1c, (0, 0, 1))
    (a, b, c, d), (_, e, _, f) = PAD; ring = [(a, c), (b, c), (b, d), (e, d), (e, f), (a, f)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        nx, nz = (0, -1 if p[1] == c else 1) if p[1] == q[1] else (1 if p[0] > a else -1, 0); m = max(1, round(math.dist(p, q) / 1.1))
        for t in range(m): P, Q = [tuple(p[i] + (q[i] - p[i]) * u for i in (0, 1)) for u in (t / m, (t + 1) / m)]; quad(k, 'wood', [(-P[0], -P[1], low - 0.12), (-Q[0], -Q[1], low - 0.12), (-Q[0], -Q[1], y + 0.001), (-P[0], -P[1], y + 0.001)], shade(STAIN, 0.86 + 0.14 * rnd('ts', t, p[0])), (-nx, -nz, 0))
    o = Spot(k, *TUB, 0.0, BASE + y); N = lambda a: (math.sin(a), math.cos(a), 0); at = lambda a, r, h: (r * math.sin(a), r * math.cos(a), h); turn = 2 * math.pi
    gleam = lambda a, i=0: 0.8 + 0.34 * abs(math.cos(1.5 * a + 0.4)) ** 3 + 0.05 * rnd('gl', i)          # (steel's own light and dark, as it bends away)
    # its staves of heat-treated pine, upright, each its own brown, with their knots
    n = 44
    for i in range(n):
        a0, a1 = turn * i / n, turn * (i + 1) / n; am = (a0 + a1) / 2; g = 0.035 * (a1 - a0); c = mix(shade(0xb87c46, 0.78 + 0.42 * rnd('sv', i)), 0x8a5328, 0.45 * rnd('sw', i) ** 2)
        for h0, h1, w in ((0.012, 0.3, 0.9), (0.3, 0.68, 1.0), (0.68, TALL - 0.03, 1.03)): o.quad('board', [at(a0 + g, RAD, h0), at(a1 - g, RAD, h0), at(a1 - g, RAD, h1), at(a0 + g, RAD, h1)], shade(c, w), N(am))
        o.quad('wall', [at(a0 - g, RAD - 0.004, 0), at(a0 + g, RAD - 0.004, 0), at(a0 + g, RAD - 0.004, TALL - 0.03), at(a0 - g, RAD - 0.004, TALL - 0.03)], 0x3a2417, N(a0))
        for j in range(3):
            if rnd('kn', i, j) < 0.45: continue
            b, h, r = am + (rnd('ka', i, j) - 0.5) * 0.07, 0.2 + 0.24 * j + 0.2 * rnd('kh', i, j), 0.009 + 0.009 * rnd('kr', i, j)
            for s_, e_, t_ in ((1.75, 0.0015, 0.78), (1.0, 0.0025, 0.42)): o.quad('trim', [at(b + x * r * s_, RAD + e_, h + z * r * 1.35 * s_) for x, z in ((-1, 0), (-0.6, -0.9), (0.6, -0.9), (1, 0))], shade(c, t_), N(b)); o.quad('trim', [at(b + x * r * s_, RAD + e_, h + z * r * 1.35 * s_) for x, z in ((-1, 0), (1, 0), (0.6, 0.9), (-0.6, 0.9))], shade(c, t_), N(b))
    for h in (0.075, 0.855):                                                # two broad hoops of steel, each with its lock
        for i in range(n):
            a0, a1 = turn * i / n, turn * (i + 1) / n; c = shade(STEEL, gleam((a0 + a1) / 2, i))
            o.quad('wall', [at(a0, RAD + 0.006, h), at(a1, RAD + 0.006, h), at(a1, RAD + 0.006, h + 0.055), at(a0, RAD + 0.006, h + 0.055)], c, N((a0 + a1) / 2)); o.quad('trim', [at(a0, RAD, h + 0.055), at(a1, RAD, h + 0.055), at(a1, RAD + 0.006, h + 0.055), at(a0, RAD + 0.006, h + 0.055)], shade(c, 1.1), (0, 0, 1))
        for x in (-0.022, 0.022): o.pipe([at(-1.5 + x, RAD + 0.02, h + 0.014), at(-1.5 + x, RAD + 0.02, h + 0.041)], 0.009, 0x7d8388, 6)
        o.pipe([at(-1.53, RAD + 0.02, h + 0.028), at(-1.47, RAD + 0.02, h + 0.028)], 0.006, 0x8b9196, 5)
    # the dark shell it is lined with, its thick round lip lying on the staves; the water, still moving
    o.round(0, 0, [(RAD - 0.005, TALL - 0.055), (RAD + 0.03, TALL - 0.05), (RAD + 0.043, TALL - 0.025), (RAD + 0.04, TALL + 0.015), (RAD + 0.015, TALL + 0.035), (RAD - 0.05, TALL + 0.036), (RAD - 0.078, TALL + 0.018), (RAD - 0.088, TALL - 0.02), (RAD - 0.1, TALL - 0.24)], 0x3b3c40, 44, 'wall')
    R, W, m = RAD - 0.09, TALL - 0.115, 34; wave = lambda x, z: 0.5 * math.sin(17 * x + 5 * z + 2 * math.sin(4 * z)) + 0.35 * math.sin(23 * z - 9 * x + 1.7 * math.sin(6 * x)) + 0.3 * math.sin(31 * (x * 0.6 + z * 0.8) + 3 * math.sin(3 * x - 2 * z))
    def water(x, z):
        r = math.hypot(x, z); q = r / R; f = min(1.0, R / r) if r else 1.0; w = wave(x, z); s_ = max(0.0, min(1.0, (w - 0.15) / 0.6)); b = max(0.0, min(1.0, (w - 0.62) / 0.35))
        c = mix(mix(0x1c2c35, 0x33505a, 0.5 + 0.4 * w), 0x9d86b4, 0.62 * s_ * s_ * (3 - 2 * s_)); return (x * f, z * f, W), shade(mix(c, 0xf3cdd2, 0.75 * b), 1 - 0.35 * max(0.0, min(1.0, q)) ** 6)
    s_ = 2 * R / m
    for i in range(m):
        for j in range(m):
            q = [(-R + s_ * (i + x), -R + s_ * (j + z)) for x, z in ((0, 0), (1, 0), (1, 1), (0, 1))]
            if min(math.hypot(*p) for p in q) >= R: continue
            V = [water(*p) for p in q]; o.quad('things', [v[0] for v in V], [v[1] for v in V], (0, 0, 1))
    # a sheet of steel between the staves and the fire, riveted at its edges
    p0, p1 = STOVE - 0.62, STOVE + 0.24
    for i in range(12):
        a0, a1 = p0 + (p1 - p0) * i / 12, p0 + (p1 - p0) * (i + 1) / 12
        for h0, h1, w in ((0.03, 0.45, 0.94), (0.45, 0.83, 1.05)): o.quad('wall', [at(a0, RAD + 0.011, h0), at(a1, RAD + 0.011, h0), at(a1, RAD + 0.011, h1), at(a0, RAD + 0.011, h1)], shade(0xb9bec1, w * gleam((a0 + a1) * 1.6, i)), N((a0 + a1) / 2))
    for a in (p0 + 0.02, p1 - 0.02):
        for i in range(6): h = 0.07 + 0.144 * i; o.quad('trim', [at(a + x * 0.008, RAD + 0.014, h + z * 0.008) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0x6f757a, N(a))
    for a, d in ((p0, -1), (p1, 1)): o.quad('trim', [at(a, RAD, 0.03), at(a, RAD + 0.011, 0.03), at(a, RAD + 0.011, 0.83), at(a, RAD, 0.83)], 0x868c90, (d * math.cos(a), -d * math.sin(a), 0))
    # the stove outside: a black box, its corners cut, a door with a fire behind its slots, two knobs, the tap with its red lever
    st = Spot(k, TUB[0] + math.sin(STOVE) * RAD, TUB[1] + math.cos(STOVE) * RAD, STOVE, BASE + y); IRON, D = 0x2b2a2d, 0.3; h0, h1 = 0.05, 0.6
    E = [(-0.2, h0), (0.2, h0), (0.2, h1 - 0.09), (0.12, h1), (-0.12, h1), (-0.2, h1 - 0.09)]
    for z, d in ((D, 1),):
        for i in range(1, 5): st.quad('wall', [(p[0], z, p[1]) for p in (E[0], E[i], E[i + 1])], IRON, (0, d, 0))
    for (a, h), (b, g) in zip(E, E[1:] + E[:1]): st.quad('wall', [(a, 0.0, h), (b, 0.0, g), (b, D, g), (a, D, h)], shade(IRON, 1.25 if h > 0.4 and g > 0.4 else 0.92), (g - h, 0, a - b))
    st.box('trim', -0.145, 0.145, D, D + 0.022, 0.2, 0.5, 0x37363a, True); st.box('trim', -0.118, 0.118, D + 0.022, D + 0.03, 0.227, 0.473, 0x2a292c, True)
    for i in range(5): x = -0.08 + 0.04 * i; st.quad('lit', [(x - 0.009, D + 0.032, 0.36), (x + 0.009, D + 0.032, 0.36), (x + 0.009, D + 0.032, 0.42), (x - 0.009, D + 0.032, 0.42)], [0xff8a32, 0xff8a32, 0xffc266, 0xffc266], (0, 1, 0))
    st.box('trim', -0.12, 0.12, D, D + 0.016, 0.085, 0.165, 0x333236, True); [st.quad('trim', [(x - 0.007, D + 0.018, 0.097), (x + 0.007, D + 0.018, 0.097), (x + 0.007, D + 0.018, 0.153), (x - 0.007, D + 0.018, 0.153)], 0x111012, (0, 1, 0)) for x in (-0.09, -0.06, -0.03, 0.0, 0.03, 0.06, 0.09)]
    for x, h in ((-0.12, 0.33), (-0.085, 0.125)): st.pipe([(x, D + 0.015, h), (x, D + 0.06, h)], 0.009, 0x8d9296, 6); st.lump('trim', (x, D + 0.075, h), (0.026, 0.02, 0.026), 0xd0d4d6, 1.0, (8, 5))
    st.pipe([(0.17, D - 0.02, 0.12), (0.17, D + 0.1, 0.12), (0.17, D + 0.13, 0.1), (0.17, D + 0.13, 0.06)], 0.014, 0xc2c7ca, 7); st.box('trim', 0.155, 0.185, D + 0.03, D + 0.075, 0.1, 0.142, 0xa9aeb2, True); st.box('trim', 0.163, 0.177, D + 0.046, D + 0.058, 0.14, 0.255, 0xc23a34)
    for x in (-0.16, 0.16): st.box('trim', x - 0.02, x + 0.02, D - 0.05, D - 0.01, 0.0, h0, 0x232225)
    # its flue: a bent neck, a guard of punched steel as far as a hand may reach, the plain pipe, a hood of bent sheet
    steel = lambda path, r, m=12: [st.quad('wall', [(cx0 + r * math.cos(u0), cz0 + r * math.sin(u0), q0), (cx0 + r * math.cos(u1), cz0 + r * math.sin(u1), q0), (cx1 + r * math.cos(u1), cz1 + r * math.sin(u1), q1), (cx1 + r * math.cos(u0), cz1 + r * math.sin(u0), q1)], shade(STEEL, 0.72 + 0.42 * abs(math.cos(1.0 * (u0 + u1) / 2 + 0.7)) ** 2), (math.cos((u0 + u1) / 2), math.sin((u0 + u1) / 2), 0)) for (cx0, cz0, q0), (cx1, cz1, q1) in zip(path, path[1:]) for u0, u1 in ((turn * i / m, turn * (i + 1) / m) for i in range(m))]
    Z = 0.25; F0, F1, TOPP = 0.76, 1.5, 2.3
    st.pipe([(0, 0.13, h1 - 0.02), (0, 0.15, h1 + 0.05), (0, 0.22, h1 + 0.12), (0, Z, h1 + 0.2)], 0.068, 0xaeb3b7, 12, 'wall'); st.round(0, 0.13, [(0.09, h1), (0.09, h1 + 0.02), (0.068, h1 + 0.025)], 0x3a393c, 12)
    steel([(0, Z, F1 - 0.01), (0, Z, 1.9), (0, Z, TOPP)], 0.065); steel([(0, Z, 1.86), (0, Z, 1.91)], 0.069); G = 0.108; m = 20
    steel([(0, Z, F0), (0, Z, 1.13), (0, Z, F1)], G, m)
    for h, up in ((F0, -1), (F1, 1)): st.round(0, Z, [(G + 0.004, h - 0.012), (G + 0.004, h + 0.012)], 0xc6cbce, m); st.quad('trim', [(-0.06, Z - 0.06, h), (0.06, Z - 0.06, h), (0.06, Z + 0.06, h), (-0.06, Z + 0.06, h)], 0x3a3b3d, (0, 0, up))
    for i in range(m):
        u, v = turn * i / m, turn * (i + 1) / m; st.quad('trim', [(G * math.cos(u), Z + G * math.sin(u), F1), (G * math.cos(v), Z + G * math.sin(v), F1), (0.065 * math.cos(v), Z + 0.065 * math.sin(v), F1), (0.065 * math.cos(u), Z + 0.065 * math.sin(u), F1)], 0x77797c, (0, 0, 1))
        for j in range(17):
            b = u + (0.5 if j % 2 else 0.0) * turn / m; h = F0 + 0.045 + 0.0405 * j; w, z = 0.0115 / G, 0.0125
            c = shade(0x3b3a3e, 0.8 + 0.5 * rnd('ho', i, j)); hole = [(math.cos(b + x * w) * (G + 0.0035), Z + math.sin(b + x * w) * (G + 0.0035), h + q * z) for x, q in ((-1, 0.4), (-1, -0.4), (-0.4, -1), (0.4, -1), (1, -0.4), (1, 0.4), (0.4, 1), (-0.4, 1))]
            for q in ((0, 1, 4, 5), (1, 2, 3, 4), (5, 6, 7, 0)): st.quad('trim', [hole[x] for x in q], c, (math.cos(b), math.sin(b), 0))
    st.quad('trim', [(0.055 * x, Z + 0.055 * z, TOPP - 0.01) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0x1b1a1c, (0, 0, 1))
    for i in range(9):
        u, v = [math.pi * (0.0 + 1.0 * t / 9) for t in (i, i + 1)]; P = [(0.1 * math.cos(w), 0.02 + 0.1 * math.sin(w)) for w in (u, v)]; N_ = (math.cos((u + v) / 2), 0, math.sin((u + v) / 2))
        for r_, s_ in ((1.0, 1), (0.97, -1)): st.quad('wall', [(P[0][0] * r_, Z - 0.085, TOPP + P[0][1] * r_), (P[1][0] * r_, Z - 0.085, TOPP + P[1][1] * r_), (P[1][0] * r_, Z + 0.085, TOPP + P[1][1] * r_), (P[0][0] * r_, Z + 0.085, TOPP + P[0][1] * r_)], shade(STEEL, (0.82 + 0.3 * math.sin((u + v) / 2)) * (1 if s_ > 0 else 0.6)), tuple(s_ * q for q in N_))
    for x in (-0.095, 0.095): st.box('trim', min(x, x * 0.66), max(x, x * 0.66), Z - 0.012, Z + 0.012, TOPP - 0.05, TOPP + 0.03, 0x8f9599, True)
    # two steps up to it, two folding chairs with towels, the wood for the evening, a thermometer that floats
    w = Spot(k, TUB[0] + math.sin(1.45) * (RAD + 0.02), TUB[1] + math.cos(1.45) * (RAD + 0.02), 1.45, BASE + y); PINE_ = 0xa8713f
    for i, (z, h) in enumerate(((0.36, 0.26), (0.04, 0.52))):
        for j in range(2): w.box('wood', -0.3, 0.3, z + 0.14 * j, z + 0.14 * j + 0.13, h - 0.03, h, shade(PINE_, 0.95 + 0.2 * rnd('ws', i, j)), True)
        for x in (-0.28, 0.255): w.box('wood', x, x + 0.028, z + 0.01, z + 0.26, 0.0, h - 0.03, shade(PINE_, 0.88))
    for s, v, a, t in ((0.42, 26.2, -math.pi / 2 + 0.2, 1), (0.42, 27.12, -math.pi / 2 - 0.2, 0)):
        c = Spot(k, s, v, a, BASE + y); folding(c)
        if t: towel(c, -0.2, 0.17, 0.36); c.lump('render', (0.02, -0.41, 1.045), (0.12, 0.075, 0.022), 0xe3e2de, 0.5, (10, 4))
        else: c.box('render', -0.15, 0.14, -0.12, 0.12, 0.459, 0.5, 0x8fa0a8); c.box('render', -0.13, 0.13, -0.11, 0.11, 0.5, 0.535, 0xefece4)
    w = Spot(k, -2.95, 28.12, 0.1, BASE + y)
    for j in range(3):
        for i in range(4 - j):
            x, q = -0.13 + 0.125 * i + 0.0625 * j, 0.06; h = 0.058 + 0.106 * j; c = shade(0xcfa67c, 0.8 + 0.35 * rnd('lg', i, j)); ring = [(x + q * math.cos(a), h + q * math.sin(a)) for a in (0.4 + turn * t / 6 for t in range(6))]
            for z, d in ((-0.17, -1), (0.17, 1)): w.quad('trim', [(ring[t][0], z, ring[t][1]) for t in (0, 1, 2, 3)], c, (0, d, 0)); w.quad('trim', [(ring[t][0], z, ring[t][1]) for t in (3, 4, 5, 0)], c, (0, d, 0))
            for p, r_ in zip(ring, ring[1:] + ring[:1]): w.quad('trim', [(p[0], -0.17, p[1]), (r_[0], -0.17, r_[1]), (r_[0], 0.17, r_[1]), (p[0], 0.17, p[1])], shade(0x8b7766, 0.85 + 0.2 * rnd(i, j)), (p[0] + r_[0] - 2 * x, 0, p[1] + r_[1] - 2 * h))
    o.round(0.35, -0.42, [(0.03, W), (0.034, W + 0.02), (0.012, W + 0.035), (0.012, W + 0.08), (0.001, W + 0.085)], 0xd9a24a, 8)


UNITS = lambda at: [homes.unit('terrass', at, deck, (4.1, -22.4, 0.3), (-1, 10, -28, -18)), homes.unit('laud', at, lambda k: (furniture(k), work(k)), (4.1, -21.6, 1.0), (-1, 10, -27, -18)), homes.unit('tynn', at, tub, (1.0, -27.0, 1.0), (-2, 6, -31, -23))]
