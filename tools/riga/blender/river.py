"""What stands and floats along Riga's river and canal, made in Blender, as units for copies: u along the way, v to its right, y up. Shapes and colours after street
photographs of 2016 to 2025 and the air photo (for looking at only). tools/riga/river.py says where each stands, src/world/riga/river.js sets them down.

    /tmp/bv/bin/python tools/riga/blender/river.py [river | ships]     (10 s; writes public/data/riga/bake/river.bin and ships.bin)

  bay        the parapet of 11. novembra krastmala: a granite block and the cast iron panel with its five round rosettes, on a granite foot; BAY m long, v = 0 the water's edge
  block      the wall of polished granite slabs at the ends of a flight of steps, 6 m long
  steps      a flight of granite steps down to the water between two such walls, y = 0 the promenade; what a car meets of it is in tools/riga/river.py
  arch pier oldpier   the railway bridge over the Daugava: one of its five steel arches (nought on the rails' tops), a stone pier, a pier of the older bridge
  vansu      Vanšu tilts' pylon with its cables; dienvidu  a pylon of Dienvidu tilts;  candelabrum  one of the four granite ones of Akmens tilts
  cruiser1 cruiser2 canalboat steamer yacht motorboat barge pontoon ferry   y = 0 the water
and `<name>far` where a simpler form stands past some metres.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from riga import IRON, WHITE, Kit, Turn, dim, parts  # noqa: E402
from boats import hull, house, letters, liner, patch, rail, rings  # noqa: E402

BAY, SPAN, DEEP, WIDE = 4.85, 87.2, 5.4, 18.4          # (tools/riga/river.py has the same figures)
GRANITE, ROSE, CAST = 0xb9b1a8, 0xb09a90, 0x4a4142
STEEL, STEEL2, MASON = 0xc3c8cc, 0xa9b0b6, 0x8d8580


# ---------------------------------------------------------------- the embankment
def post(k, u0, u1, y1, top=True):
    k.box('stone', u0, u1, -0.62, -0.1, 0.2, y1 - 0.06, GRANITE, 'bt')
    k.box('stone', u0 + 0.03, u1 - 0.03, -0.59, -0.13, y1 - 0.06, y1, dim(GRANITE, 1.05), 'b')


def panel(k, u0, u1, v=-0.36):
    """The iron between two blocks: rails, uprights, and in each of its five fields a rosette held by four bows."""
    n, y0, y1 = 5, 0.27, 0.98
    k.bar('paint', (u0, v, y1), (u1, v, y1), 0.09, 0.06, CAST, 'az')
    k.bar('paint', (u0, v, y1 - 0.13), (u1, v, y1 - 0.13), 0.04, 0.03, CAST, 'az')
    k.bar('paint', (u0, v, y0), (u1, v, y0), 0.06, 0.05, CAST, 'az')
    w = (u1 - u0) / n
    ym = (y0 + y1 - 0.13) / 2 - 0.01
    for i in range(n + 1):
        u = u0 + w * i
        k.bar('paint', (u, v, y0), (u, v, y1), 0.055, 0.045, CAST, 'az')
    for i in range(n):
        c = u0 + w * (i + 0.5)
        ring(k, c, ym, v, 0.155, 0.115, 12)
        for j in range(4):
            a = math.pi * j / 4
            p, q = (c + math.cos(a) * 0.12, ym + math.sin(a) * 0.12), (c - math.cos(a) * 0.12, ym - math.sin(a) * 0.12)
            flat(k, [p, q], v, 0.026)
        for o in (-1, 1):
            # (a bow from the upper corner by the rosette's side to the lower one, and one over and one under it)
            flat(k, [(c + o * w * 0.5, y1 - 0.15), (c + o * w * 0.3, ym + 0.2), (c + o * 0.17, ym), (c + o * w * 0.3, ym - 0.2), (c + o * w * 0.5, y0 + 0.02)], v, 0.03)
            flat(k, [(c - w * 0.44, ym + o * 0.29), (c - w * 0.2, ym + o * 0.2), (c, ym + o * 0.165), (c + w * 0.2, ym + o * 0.2), (c + w * 0.44, ym + o * 0.29)], v, 0.026)


def ring(k, c, y, v, r1, r0, n):
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        q = [(c + math.cos(e) * r, y + math.sin(e) * r) for e, r in ((a, r0), (b, r0), (b, r1), (a, r1))]
        for o in (-1, 1):
            k.face('paint', [(u, v + o * 0.02, t) for u, t in q], CAST, (0, o, 0))


def flat(k, pts, v, w):
    """A bow of flat iron seen from both sides along points (u, y)."""
    side = []
    for i, p in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        side.append((-(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2))
    for p, q, s, t in zip(pts, pts[1:], side, side[1:]):
        for o in (-1, 1):
            k.face('paint', [(p[0] + s[0], v + o * 0.012, p[1] + s[1]), (q[0] + t[0], v + o * 0.012, q[1] + t[1]), (q[0] - t[0], v + o * 0.012, q[1] - t[1]), (p[0] - s[0], v + o * 0.012, p[1] - s[1])], CAST, (0, o, 0))


def bay(fine=True):
    k = Kit(0.0)
    h, w = BAY / 2, 0.45
    k.box('stone', -h, h, -0.66, 0.0, -0.02, 0.2, ROSE, 'b' if fine else 'be')
    post(k, -h, -h + w, 1.06); post(k, h - w, h, 1.06)
    if fine:
        panel(k, -h + w, h - w)
        k.shade(0.8, 24, 0.55)
    else:
        a, b, v = -h + w, h - w, -0.36
        for y, t in ((0.98, 0.09), (0.29, 0.07)):
            k.face('paint', [(a, v, y - t), (b, v, y - t), (b, v, y), (a, v, y)], CAST, (0, -1, 0)); k.face('paint', [(a, v, y - t), (b, v, y - t), (b, v, y), (a, v, y)], CAST, (0, 1, 0))
        n = 5
        for i in range(n):
            c, q = a + (b - a) * (i + 0.5) / n, (b - a) / n / 2
            for o in (-1, 1):
                for s in (-1, 1): k.face('paint', [(c - q * s, v, 0.28), (c - q * s + 0.05, v, 0.28), (c + q * s + 0.05, v, 0.9), (c + q * s, v, 0.9)], CAST, (0, o, 0))
                k.face('paint', [(c - 0.13, v, 0.5), (c + 0.13, v, 0.5), (c + 0.13, v, 0.72), (c - 0.13, v, 0.72)], CAST, (0, o, 0))
    return k


def slabs_wall(k, u0, u1, v0, v1, y0, y1, along='u', cap=True):
    """A wall of polished slabs with a cap: its long sides in slabs of some 1.3 m, grey and rose."""
    a, b = (u0, u1) if along == 'u' else (v0, v1)
    n = max(1, round((b - a) / 1.3))
    for i in range(n):
        p, q = a + (b - a) * i / n + 0.012, a + (b - a) * (i + 1) / n - 0.012
        c = dim(ROSE if (i * 7) % 5 in (1, 3) else GRANITE, 0.95 + 0.04 * ((i * 3) % 4))
        for o in (0, 1):
            f = [(p, y0), (q, y0), (q, y1), (p, y1)]
            if along == 'u': k.face('stone', [(s, (v0, v1)[o], y) for s, y in f], c, (0, 2 * o - 1, 0))
            else: k.face('stone', [((u0, u1)[o], s, y) for s, y in f], c, (2 * o - 1, 0, 0))
    e = 0.0
    k.box('stone', u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, y0, y1, dim(GRANITE, 0.72), 'bt')
    if cap: k.box('stone', u0 - 0.05 + e, u1 + 0.05 - e, v0 - 0.05, v1 + 0.05, y1, y1 + 0.14, dim(GRANITE, 1.04), 'b')


def block():
    k = Kit(0.0)
    slabs_wall(k, -3.0, 3.0, -0.62, -0.06, -0.05, 0.98)
    k.shade(0.9, 20, 0.5)
    return k


def steps():
    """WIDE m along the water, DEEP m deep: ten steps of 0.16 from the promenade (y = 0) to a landing 0.8 m over the water, its walls and an apron of slabs round it."""
    k = Kit(0.0)
    h, t, low, n = WIDE / 2, 0.62, -1.6, 10
    run = (DEEP - 1.3) / n
    for i in range(n):
        v0, y = -DEEP + run * i, -0.16 * (i + 1)
        c = dim(GRANITE, 0.96 + 0.03 * (i % 3))
        k.face('stone', [(-h + t, v0, y), (h - t, v0, y), (h - t, v0 + run + 0.03, y), (-h + t, v0 + run + 0.03, y)], c, (0, 0, 1))
        k.face('stone', [(-h + t, v0, y), (h - t, v0, y), (h - t, v0, y + 0.16), (-h + t, v0, y + 0.16)], dim(c, 0.8), (0, 1, 0))
    k.face('stone', [(-h + t, -1.3, low), (h - t, -1.3, low), (h - t, 0.05, low), (-h + t, 0.05, low)], dim(ROSE, 0.95), (0, 0, 1))
    k.face('stone', [(-h, 0.05, low - 2.2), (h, 0.05, low - 2.2), (h, 0.05, low), (-h, 0.05, low)], dim(GRANITE, 0.55), (0, 1, 0))
    for o in (-1, 1):
        a, b = sorted((o * h, o * (h - t)))
        k.box('stone', a, b, -DEEP - 0.3, 0.05, low - 2.2, 0.0, dim(GRANITE, 0.8), 'bt')
        slabs_wall(k, a, b, -DEEP - 0.3, 0.05, 0.0, 0.98, 'v')
        p, q = sorted((o * h, o * (h + 2.2)))
        k.box('slabs', p, q, -DEEP - 2.2, -0.04, -0.5, 0.05, 0xb5aea8, 'b')
    k.box('slabs', -h, h, -DEEP - 2.2, -DEEP, -0.4, 0.05, 0xb5aea8, 'b')
    k.shade(1.2, 20, 0.5)
    return k


# ---------------------------------------------------------------- the railway bridge
def arch():
    k = Kit(0.0)
    U, n = SPAN / 2, 16
    up = lambda u: 7.4 + 8.4 * (1 - (u / U) ** 2)
    lo = lambda u: 0.4 + 12.9 * (1 - (u / U) ** 2)
    X = [-U + 0.5 + (SPAN - 1.0) * i / n for i in range(n + 1)]
    for g in (-1, 1):
        v = g * 5.1
        for i, (a, b) in enumerate(zip(X, X[1:])):
            k.bar('metal', (a, v, up(a)), (b, v, up(b)), 0.46, 0.5, STEEL, 'az')
            k.bar('metal', (a, v, lo(a)), (b, v, lo(b)), 0.46, 0.5, STEEL, 'az')
            p, q = ((a, up(a)), (b, lo(b))) if i < n / 2 else ((b, up(b)), (a, lo(a)))
            k.bar('metal', (p[0], v, p[1]), (q[0], v, q[1]), 0.26, 0.26, STEEL2, 'az')
        for i, a in enumerate(X):
            k.bar('metal', (a, v, lo(a) if 0 < i < n else -0.6), (a, v, up(a)), 0.3 if 0 < i < n else 0.6, 0.3 if 0 < i < n else 0.6, STEEL if i in (0, n) else STEEL2, 'az')
            if 0 < i < n and lo(a) > 2.2: k.bar('metal', (a, v, -0.4), (a, v, lo(a)), 0.18, 0.26, STEEL2, 'az')
        # (the tie along the deck, with its flanges)
        k.box('metal', -U, U, v - 0.14, v + 0.14, -1.7, -0.3, STEEL, 'be')
        for y in (-1.75, -0.32): k.box('metal', -U, U, v - 0.36, v + 0.36, y, y + 0.07, dim(STEEL, 1.05), 'e')
        for i in range(2 * n): u = -U + SPAN * (i + 0.5) / (2 * n); k.box('metal', u - 0.04, u + 0.04, v + g * 0.14 if g > 0 else v - 0.34, v + 0.34 if g > 0 else v - 0.14, -1.68, -0.32, STEEL2, 'bt')
        # (its walk's railing outside the truss)
        w = v + g * 1.25
        k.box('metal', -U, U, min(v, w), max(v, w), -0.5, -0.42, STEEL2, 'e')
        for y in (0.15, 0.62): k.bar('metal', (-U, w, y), (U, w, y), 0.05, 0.05, STEEL, 'az')
        for i in range(n * 2): u = -U + SPAN * (i + 0.5) / (2 * n); k.bar('metal', (u, w, -0.45), (u, w, 0.64), 0.06, 0.06, STEEL, 'az')
    for i, a in enumerate(X):
        k.bar('metal', (a, -5.1, up(a)), (a, 5.1, up(a)), 0.3, 0.34, STEEL, 'az')
        if i in (0, n): k.bar('metal', (a, -5.1, 6.1), (a, 5.1, 6.1), 0.3, 0.3, STEEL, 'az')
        if i < n:
            b = X[i + 1]
            for g in (-1, 1): k.bar('metal', (a, -5.1 * g, up(a)), (b, 5.1 * g, up(b)), 0.16, 0.16, STEEL2, 'az')
    for i in range(n): u = -U + SPAN * (i + 0.5) / n; k.box('metal', u - 0.15, u + 0.15, -5.0, 5.0, -1.5, -0.95, dim(STEEL2, 0.8), 'tn')
    return k


def stone_pier(L, W, y0, y1, nose, cap=0.35, batter=0.07, rows=6, tone=MASON):
    """A pier of dressed stone, L across the river's way, W thick at its top, its two ends drawn out to a cutwater `nose` m long."""
    k = Kit(0.0)
    def out(y):
        e = 1 + 0.0 * y; w = W / 2 + (y1 - y) * batter / 2; l = L / 2 + (y1 - y) * batter / 2
        return [(w * e, -l), (w * 0.62, -l - nose * 0.62), (0, -l - nose), (-w * 0.62, -l - nose * 0.62), (-w, -l), (-w, l), (-w * 0.62, l + nose * 0.62), (0, l + nose), (w * 0.62, l + nose * 0.62), (w, l)]
    ys = [y0 + (y1 - cap - y0) * i / rows for i in range(rows + 1)]
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        A, B = out(a), out(b)
        for i in range(len(A)):
            m = (i + 1) % len(A); o = (A[i][0] + A[m][0], (A[i][1] + A[m][1]) - (0 if abs(A[i][1] + A[m][1]) < 1 else math.copysign(L, A[i][1])), 0.0)
            o = o if abs(o[0]) + abs(o[1]) > 1e-3 else (A[i][0], 0, 0)
            k.face('ashlar', [(*A[i], a), (*A[m], a), (*B[m], b), (*B[i], b)], dim(tone, (0.62 if a < 0.6 else 1.0) * (0.96 + 0.05 * ((i + j) % 2))), o)
    T = [(u * 1.1, v * 1.02) for u, v in out(y1)]
    for i in range(len(T)): m = (i + 1) % len(T); k.face('stone', [(*T[i], y1 - cap), (*T[m], y1 - cap), (*T[m], y1), (*T[i], y1)], dim(tone, 1.12), (T[i][0] + T[m][0] or 0.01, (T[i][1] + T[m][1]) * 0.2, 0))
    k.face('stone', [(*p, y1) for p in T], dim(tone, 1.08), (0, 0, 1))
    return k


def pier():
    k = stone_pier(13.0, 4.2, -2.6, 7.9, 3.4)
    for u in (-1.2, 1.2):
        for v in (-5.1, 5.1): k.box('metal', u - 0.4, u + 0.4, v - 0.5, v + 0.5, 7.9, 8.4, 0x5b5f64, 'b')
    return k


def oldpier():
    k = stone_pier(12.0, 5.0, -2.6, 5.4, 3.0, tone=0x6f6a66)
    for i in range(5): k.box('stone', -1.6 + (i % 3), -0.7 + (i % 3), -5.0 + 2.2 * i, -3.6 + 2.2 * i, 5.4, 5.9 + 0.2 * (i % 2), 0x77716c, 'b')
    return k


# ---------------------------------------------------------------- two bridges' own
GROWN = 2.8
DECK = [(-140, 9.9), (-105, 10.8), (-60, 11.9), (-20, 12.5), (0, 12.75), (45, 13.2), (87, 13.5), (140, 13.54), (193, 13.34), (246, 12.92), (278, 12.6)]


def vansu():
    """Vanšu tilts' pylon and its stays: two concrete legs beside the roadways, drawn together 65 m up into a twin column of 109 m, and one plane of cables down
    into the median. y = 0 the water; u = 0 the pylon, u to the Old Town. The roadway itself is the map's own deck."""
    k, C, C2 = Kit(0.0), 0xc3c0ba, 0xb3b1ac
    lean = lambda y: 14.2 - (y - 12.75) * (14.2 - 1.55) / (65 - 12.75)
    for s in (-1, 1):
        k.box('stone', -5.2, 5.2, s * lean(0) - 4.4, s * lean(0) + 4.4, -3.5, 1.9, 0xa7a39c, 'b')
        k.box('stone', -4.9, 4.9, s * lean(0) - 4.1, s * lean(0) + 4.1, 1.9, 2.3, C2, 'b')
        for y0, y1 in ((2.3, 24.0), (24.0, 45.0), (45.0, 65.0)):      # (three lengths: the shade runs along each)
            a, b = lean(y0), lean(y1)
            h0, h1, u0, u1 = 1.35 - y0 * 0.003, 1.35 - y1 * 0.003, 2.15 - y0 * 0.004, 2.15 - y1 * 0.004
            P = lambda y, v, h, u: [(-u, s * v - h, y), (u, s * v - h, y), (u, s * v + h, y), (-u, s * v + h, y)]
            lo, hi = P(y0, a, h0, u0), P(y1, b, h1, u1)
            for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
                j = (i + 1) % 4
                k.face('stone', [lo[i], lo[j], hi[j], hi[i]], C, n)
        # the column's half on this side
        k.box('stone', -1.85, 1.85, s * 1.55 - 0.95, s * 1.55 + 0.95, 65.0, 88.0, C, 'bt')
        k.box('stone', -1.75, 1.75, s * 1.5 - 0.88, s * 1.5 + 0.88, 88.0, 109.0, C, 'b')
    k.box('stone', -1.9, 1.9, -2.5, 2.5, 63.4, 66.2, C2, '')
    for y in range(72, 109, 6): k.box('stone', -1.5, 1.5, -0.7, 0.7, y, y + 1.1, C2, 'ns')
    k.box('stone', -1.9, 1.9, -2.45, 2.45, 108.6, 109.4, C2, '')
    k.box('lamp', -0.25, 0.25, -0.25, 0.25, 109.4, 110.0, 0xf06a5a, 'b', lit=True)
    us, ys = [p[0] for p in DECK], [p[1] for p in DECK]
    road = lambda u: next(y0 + (y1 - y0) * (u - u0) / (u1 - u0) for u0, u1, y0, y1 in zip(us, us[1:], ys, ys[1:]) if u0 <= u <= u1)
    for i in range(8):
        y = 70.0 + 34.0 * i / 7
        for u in (45 + 30 * i, -(34 + 13 * i)):
            k.tube('metal', [(0.0, 0.0, y), (u * 0.5, 0.0, (y + road(u)) / 2 - abs(u) * 0.004), (u, 0.0, road(u) - 0.3)], 0.15, 0x6f6660, 4)
            k.box('paint', u - 0.7, u + 0.7, -0.3, 0.3, road(u) - 0.2, road(u) + 0.75, 0x8b8782, 'b')
    for f in k.f: f.p = [tuple(q / GROWN for q in p) for p in f.p]          # (a file's figures reach 109 m from the middle: src/world/riga/river.js sets it down this many times as big)
    return k


def dienvidu():
    """One of Dienvidu tilts' six pylons: a wall across the median that widens to its top, and eight stays down to the middle of the road on each side, all in
    one orange. y = 0 the roadway, u along it."""
    k, O, O2 = Kit(0.0), 0xd8714f, 0xc7623f
    half = [(0.0, 1.25), (3.0, 1.2), (6.5, 1.5), (10.0, 2.0), (13.0, 2.45)]
    for (y0, a), (y1, b) in zip(half, half[1:]):
        t0, t1 = 1.15 - y0 * 0.03, 1.15 - y1 * 0.03
        lo = [(-t0, -a, y0), (t0, -a, y0), (t0, a, y0), (-t0, a, y0)]
        hi = [(-t1, -b, y1), (t1, -b, y1), (t1, b, y1), (-t1, b, y1)]
        for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
            j = (i + 1) % 4
            k.face('paint', [lo[i], lo[j], hi[j], hi[i]], O, n)
    k.box('paint', -0.9, 0.9, -2.5, 2.5, 13.0, 13.25, O2, 'b')
    k.box('stone', -31.5, 31.5, -0.55, 0.55, 0.0, 0.42, 0xb7b1a8, 'b')
    for i in range(8):
        v = -2.1 + 0.6 * i
        for s in (-1, 1):
            u = s * (11.0 + 2.8 * i)
            k.tube('paint', [(s * 0.5, v, 13.35), (u, v * 0.16, 0.4)], 0.13, O, 4)
        k.tube('paint', [(-0.75, v, 13.3), (0.75, v, 13.3)], 0.2, O2, 5)
    return k


def candelabrum():
    """One of the four of Akmens tilts: a granite needle on three steps and its bronze crown of eight lamps. y = 0 the pavement."""
    k, G, B = Kit(0.0), 0xb3a89c, 0x54605c
    for r, y0, y1 in ((1.75, -4.5, 0.55), (1.45, 0.55, 1.0), (1.2, 1.0, 3.0), (1.32, 3.0, 3.3)): k.lathe('stone', 0, 0, [(r, y0), (r, y1)], G, 8)
    k.lathe('stone', 0, 0, [(0.92, 3.3), (0.74, 8.7), (0.8, 8.75), (0.8, 9.0), (0.45, 9.35), (0.4, 9.9)], G, 8)
    k.lathe('metal', 0, 0, [(0.42, 9.9), (0.5, 10.2), (0.2, 10.5), (0.16, 12.6)], B, 7)
    for i in range(8):
        a = math.pi * i / 4
        c, s = math.cos(a), math.sin(a)
        k.tube('metal', [(0.15 * c, 0.15 * s, 10.7), (0.95 * c, 0.95 * s, 10.45), (1.35 * c, 1.35 * s, 11.1)], 0.07, B, 4)
        k.lathe('lamp', 1.35 * c, 1.35 * s, [(0.1, 11.15), (0.22, 11.4), (0.17, 11.7), (0.04, 11.82)], 0xffefcc, 6)
    k.lathe('lamp', 0, 0, [(0.12, 12.6), (0.27, 12.9), (0.2, 13.3), (0.05, 13.45)], 0xffefcc, 6)
    for f in k.f: f.p = [(p[0] * 0.86, p[1] * 0.7, p[2] * 0.86) for p in f.p]          # (9.4 m over the pavement on the laser scan)
    return k


# ---------------------------------------------------------------- afloat
def pair():
    k, f = Kit(0.0), Kit(0.0)
    return k, f, Turn(k, (0, 0), 0.0, f)


def together(k, f):
    k.f += f.f
    return k


def cruiser(L, W, stripe, seats, roof=None, low=None):
    """A river boat for two hundred: a white hull, a long saloon behind glass, the open deck over it, half under an awning, the wheelhouse forward."""
    k, f, t = pair()
    hull(t, L, W, 1.55, WHITE, [(0.16, low or 0x7a3a34), (0.62, WHITE), (0.8, stripe)], bow=0.24, rake=1.4, sheer=0.75, deck=0xa88f74)
    house(t, -L * 0.44, L * 0.24, W * 0.86, 1.5, 3.85, WHITE, front=0.6, win=(2.2, 3.4), w=None, gap=1.7, nose=1.0, over=0.25)
    house(t, L * 0.08, L * 0.19, W * 0.46, 3.95, 6.1, WHITE, front=0.6, back=0.2, win=(4.9, 5.75), w=None, gap=0.9)
    h = W * 0.43
    rail(t, [(L * 0.07, -h), (-L * 0.44, -h), (-L * 0.44, h), (L * 0.07, h)], 3.95, 1.0, col=0xe4e6e8)
    for i in range(int(L * 0.44 / 1.5)):
        u = -L * 0.41 + 1.5 * i
        for g in (-1, 1): f.box('wood', u - 0.22, u + 0.22, *sorted((g * 0.4, g * (h - 0.35))), 4.3, 4.38, seats, ''); f.box('wood', u - 0.27, u - 0.2, *sorted((g * 0.4, g * (h - 0.35))), 4.38, 4.86, seats, '')
    if roof:
        a, b = -L * 0.42, -L * 0.1
        t.box('paint', a, b, -h, h, 6.15, 6.25, roof, '')
        for i in range(4):
            for g in (-1, 1): f.bar('metal', (a + (b - a) * i / 3, g * (h - 0.1), 3.95), (a + (b - a) * i / 3, g * (h - 0.1), 6.15), 0.06, 0.06, 0xdfe2e4, 'az')
    t.tube('metal', [(L * 0.12, 0, 6.1), (L * 0.1, 0, 8.4)], 0.05, 0xd8dadb, 5)
    rings(t, L, W * 0.43 + 0.06, 2.0, 3)
    k.shade(1.6, 16, 0.5, others=[f])
    return together(k, f)


def canalboat(fine=True):
    """The canal's launches: a varnished wooden hull, low glass all round, a pale roof on thin posts."""
    k, f, t = pair()
    L, W, wood = 9.6, 2.5, 0x8a5236
    hull(t, L, W, 0.78, wood, [(0.2, 0x3b2c28), (0.86, wood)], bow=0.36, rake=0.7, sheer=0.4, deck=0xb98a5e, n=7 if fine else 3)
    h = W * 0.42
    for g in (-1, 1): t.box('wood', -L * 0.4, L * 0.16, *sorted((g * h, g * (h - 0.09))), 0.7, 1.12, wood, 'b')
    t.box('paint', -L * 0.4, L * 0.17, -h - 0.08, h + 0.08, 2.02, 2.1, 0xefe9dc, '')
    if fine:
        for i in range(6):
            u = -L * 0.39 + L * 0.55 * i / 5
            for g in (-1, 1): f.bar('wood', (u, g * (h - 0.05), 1.1), (u, g * (h - 0.05), 2.03), 0.05, 0.05, wood, 'az')
            if i < 5: f.box('wood', u + 0.2, u + 0.6, -h + 0.25, h - 0.25, 0.8, 0.88, 0xb98a5e, '')
        f.face('glass', [(L * 0.17, -h, 1.12), (L * 0.17, h, 1.12), (L * 0.14, h * 0.96, 2.0), (L * 0.14, -h * 0.96, 2.0)], 0x55616b, (1, 0, 0.2))
        f.lathe('paint', L * 0.1, 0.0, [(0.0, 1.18), (0.2, 1.2), (0.2, 1.26), (0.0, 1.28)], 0x4a3a34, 8)
        k.shade(1.0, 16, 0.5, others=[f])
    return together(k, f)


def steamer():
    """The old ship by the bridge of cables, a restaurant now: a dark hull, two white decks, a funnel, two masts."""
    k, f, t = pair()
    L, W = 34.0, 6.8
    hull(t, L, W, 2.5, 0x2e3a49, [(0.16, 0x7c352f), (0.86, 0x2e3a49)], bow=0.3, rake=2.0, sheer=1.2, deck=0xa88f74)
    house(t, -L * 0.36, L * 0.2, W * 0.78, 2.45, 4.8, WHITE, front=0.3, win=(3.2, 4.1), gap=1.5, w=0.75, nose=0.8, roof=0xb9a184)
    house(t, -L * 0.14, L * 0.14, W * 0.56, 4.9, 7.0, 0xc89a6a, front=0.4, back=0.2, win=(5.7, 6.5), w=None, gap=1.1, roof=WHITE, part='wood')
    t.lathe('paint', -L * 0.2, 0.0, [(0.75, 4.9), (0.72, 8.6), (0.8, 8.7), (0.8, 9.1), (0.0, 9.1)], 0xd8b05a, 14)
    for u, h in ((L * 0.3, 11.0), (-L * 0.34, 9.5)): t.tube('wood', [(u, 0, 2.4), (u - 0.3, 0, h)], 0.1, 0xb48a5c, 6)
    q = W * 0.4
    rail(t, [(L * 0.16, -q), (-L * 0.36, -q), (-L * 0.36, q), (L * 0.16, q)], 4.9, 1.0)
    rings(t, L, W * 0.39 + 0.06, 3.0, 3)
    k.shade(1.6, 16, 0.5, others=[f])
    return together(k, f)


def yacht(fine=True):
    k, f, t = pair()
    L, W = 9.8, 3.1
    hull(t, L, W, 1.15, WHITE, [(0.14, 0x3f5f86), (0.7, WHITE), (0.8, 0x3f6a9c)], bow=0.5, rake=1.1, sheer=0.25, deck=0xdcd6c8, stern=0.72, n=6 if fine else 3, part='paint', under=0.15)
    house(t, -0.9, 2.5, W * 0.56, 1.1, 1.62, 0xf2f0ea, front=0.9, back=0.1, win=(1.24, 1.48) if fine else None, gap=1.1, w=0.7, over=0.0, part='paint')
    t.tube('metal', [(0.9, 0, 1.6), (0.9, 0, 13.4)], 0.075, 0xe2e4e6, 5 if fine else 3)
    t.bar('paint', (0.8, 0, 2.3), (-3.9, 0, 2.2), 0.24, 0.3, 0x35507a)
    if fine:
        for a, b in (((0.9, 0, 13.3), (4.9, 0, 1.5)), ((0.9, 0, 13.3), (-4.8, 0, 1.2)), ((0.9, 0, 9.2), (0.7, 1.45, 1.2)), ((0.9, 0, 9.2), (0.7, -1.45, 1.2))): f.bar('metal', a, b, 0.02, 0.02, 0xc9cdd2, 'az')
        f.bar('metal', (0.9, -1.0, 8.2), (0.9, 1.0, 8.2), 0.05, 0.05, 0xe2e4e6)
        rail(t, [(-4.6, -1.2), (-4.6, 1.2)], 1.15, 0.7, every=1.2)
        k.shade(1.0, 16, 0.45, others=[f])
    return together(k, f)


def motorboat(fine=True):
    k, f, t = pair()
    L, W = 7.4, 2.6
    hull(t, L, W, 0.95, WHITE, [(0.16, 0x4a4c55), (0.55, WHITE), (0.72, 0x46546c)], bow=0.45, rake=0.9, sheer=0.3, deck=0xe4dfd2, stern=0.92, n=6 if fine else 3, part='paint', under=0.15)
    house(t, -0.5, 1.9, W * 0.66, 0.92, 2.05, 0xf2f0ea, front=0.8, back=0.0, win=(1.25, 1.85) if fine else None, w=None, gap=1.0, over=0.05, part='paint')
    if fine:
        t.box('wood', -3.0, -2.5, -0.95, 0.95, 0.92, 1.3, 0xd9cdb8, 'b'); t.box('paint', -L / 2 - 0.35, -L / 2 + 0.05, -0.22, 0.22, 0.1, 1.35, 0x33363c, '')
        k.shade(1.0, 16, 0.45, others=[f])
    return together(k, f)


def barge():
    """A floating house along the AB dam: a black steel hull, two storeys of dark boards and glass."""
    k, f, t = pair()
    L, W = 32.0, 8.4
    t.box('metal', -L / 2, L / 2, -W / 2, W / 2, -0.4, 1.0, 0x3a3d43, 'b')
    house(t, -L * 0.46, L * 0.42, W * 0.84, 1.0, 4.0, 0x8a6a52, win=(1.7, 3.3), gap=2.4, w=1.7, roof=0x6f6a66, part='boards', over=0.3)
    house(t, -L * 0.3, L * 0.18, W * 0.7, 4.1, 6.9, 0xd8d2c6, win=(4.8, 6.3), gap=2.2, w=1.6, roof=0x6f6a66, part='boards', over=0.35)
    rail(t, [(L * 0.42, -W * 0.42), (L * 0.2, -W * 0.42)], 4.1, 1.0, col=0x4a4c52); rail(t, [(L * 0.42, W * 0.42), (L * 0.2, W * 0.42), ], 4.1, 1.0, col=0x4a4c52)
    k.shade(1.4, 16, 0.5, others=[f])
    return together(k, f)


def pontoon():
    """Twelve metres of floating pier."""
    k = Kit(0.0)
    k.box('wood', -6.0, 6.0, -1.2, 1.2, 0.42, 0.52, 0xb0a08c, 'b')
    k.box('concrete', -5.9, 5.9, -1.1, 1.1, -0.3, 0.42, 0x7d7c7c, 'bt')
    for u in (-5.2, 5.2): k.tube('metal', [(u, -1.32, -0.5), (u, -1.32, 2.3)], 0.11, 0x8f959b, 6)
    for u in (-2.0, 2.0): k.box('paint', u - 0.1, u + 0.1, 0.9, 1.1, 0.52, 1.35, 0xe8e6e0, 'b')
    return k


def ferry():
    """The ship to Stockholm at the ferry terminal: 171 m by 27.6, white, a blue foot and blue letters."""
    k, f, t = pair()
    L, W = 171.0, 27.6
    row, wide = (2.7, 1.15, 1.0, 1.0), (4.8, 3.6, 1.6, 0.65)
    blue, navy = 0x3f7fb8, 0x1f3f74
    spec = dict(hull=10.4, bands=[(0.07, 0x7c2d2f), (0.24, navy), (0.3, 0x79b4dc)], deck=0x6f8f9c, rake=8.0, bow=0.21, nose=3.2,
                decks=[(-85.5, 58, 10.4, 2.8, row, 1.0), (-85.5, 56, 13.2, 2.9, wide, 1.0), (-84, 54, 16.1, 2.8, row, 1.0), (-80, 52, 18.9, 2.8, row, 0.93), (-77, 50, 21.7, 2.7, row, 0.93)], bridge=(51.5, 24.5),
                funnels=[dict(u=-44, L=14, W=8.6, y0=24.4, y1=37.5, col=navy, band=(0.3, 0.72, WHITE))], boats=((-54, -32, -10, 12), 19.2), houses=[(-74, -54, 24.4, 27.4, 16, WHITE), (-30, 22, 24.4, 27.4, 15, WHITE)])
    liner(t, L, W, spec)
    patch(t, [(-84, 3.6), (-70, 3.6), (-63.5, 10.2), (-77.5, 10.2)], W / 2, blue); patch(t, [(-68, 3.6), (-62, 3.6), (-55.5, 10.2), (-61.5, 10.2)], W / 2, 0x79b4dc)
    letters(t, 'DZINTARS', 20, 4.4, W / 2, 3.4, navy, 0.14, 1.1)
    k.shade(2.4, 12, 0.5, others=[f])
    return together(k, f)


def main():
    want = sys.argv[1:] or ['river', 'ships']
    parts.hold(0.7)
    if 'river' in want:
        parts.write('river', dict(bay=bay(), bayfar=bay(False), block=block(), steps=steps(), arch=arch(), pier=pier(), oldpier=oldpier(), vansu=vansu(), dienvidu=dienvidu(), candelabrum=candelabrum(), pontoon=pontoon(), canalboat=canalboat(), canalboatfar=canalboat(False),
                                  yacht=yacht(), yachtfar=yacht(False), motorboat=motorboat(), motorboatfar=motorboat(False)))
    if 'ships' in want:
        parts.write('ships', dict(cruiser1=cruiser(38.0, 6.6, 0x4f86b4, 0x46759c, roof=0xe9e6de), cruiser2=cruiser(36.0, 6.2, 0x9a4a44, 0x8f4a40, low=0x5a2f2c), steamer=steamer(), barge=barge(), ferry=ferry()))


if __name__ == '__main__':
    main()
