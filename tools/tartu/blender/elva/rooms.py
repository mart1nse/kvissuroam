"""Lit rooms behind clear panes: walls, floor and ceiling with what stands in them, each corner's colour worked out here from the room's own lamps
(the game draws them as they are: `lit` from afar too, `things`, the furniture, from near alone). Made for Elva 35b (Martin, 27 Dec 2026: "also make
the rooms glow (can be looked in)"); what stands in the rooms is made up.

A room is written in the street's frame: s along the street, v from it into the garden, y over the house's ground.
"""
import math

from homes import mix, quad, rnd, shade, turned                     # noqa: E402

WARM = (1.0, 0.885, 0.70)
RGB = lambda c: ((c >> 16 & 255) / 255, (c >> 8 & 255) / 255, (c & 255) / 255)
HEX = lambda c: sum(round(min(1.0, max(0.0, x)) * 255) << n for x, n in zip(c, (16, 8, 0)))
OAK, PINE, WALNUT, CREAM, BRASS, LEAF = 0xb98d62, 0xd3aa78, 0x77523f, 0xf1e6d3, 0xc7a25c, 0x6f9560
BOOKS = (0xb4594f, 0x4f6f8f, 0xd2b069, 0x6d8a63, 0x8a5a78, 0xe0d5c0, 0x3f4a5e, 0xc98a5a, 0x7f9aa8, 0xa94a5a)


def steps(a, b, marks=(), most=0.75):
    """a to b with a cut at every mark, no piece longer than `most`."""
    m = sorted({a, b, *(x for x in marks if a < x < b)}); out = [a]
    for p, q in zip(m, m[1:]):
        n = max(1, math.ceil((q - p) / most)); out += [p + (q - p) * i / n for i in range(1, n + 1)]
    return out


class Room:
    """outer: where the house's four outer walls stand (ne, lane, front, back), for the reveals of `holes` {side: [(from, to, y0, y1)]}."""
    def __init__(o, k, s0, s1, v0, v1, y0, y1, wall, lamps, floor=PINE, ceil=0xf4eee2, amb=0.34, holes=None, outer=(-7.2, 5.5, 9.85, 19.6), paper=0.0, dado=None, planks=True, skip=(), deep=0.13, seed=0):
        o.k, o.box, o.lamps, o.amb, o.y0, o.y1, o.seed, o.holes = k, (s0, s1, v0, v1), lamps, amb, y0, y1, seed, holes or {}
        o.face = {'front': (v0, (0, 1), 1, s0, s1, outer[2] + deep), 'back': (v1, (0, -1), 1, s0, s1, outer[3] - deep), 'ne': (s0, (1, 0), 0, v0, v1, outer[0] + deep), 'lane': (s1, (-1, 0), 0, v0, v1, outer[1] - deep)}
        for side, (at, n, along, a, b, out) in o.face.items():
            if side in skip: continue
            H = o.holes.get(side, ()); P = lambda t, y, d=0.0, at=at, n=n, along=along: (t, at + n[1] * d, y) if along else (at + n[0] * d, t, y)
            marks = [x for h in H for x in h[:2]] + ([a + paper * i for i in range(1, int((b - a) / paper) + 1)] if paper else [])
            T, Y = steps(a, b, marks), steps(y0, y1, [x for h in H for x in h[2:4]] + ([y0 + 0.95] if dado else []))
            for i, (p, q) in enumerate(zip(T, T[1:])):
                for u, w in zip(Y, Y[1:]):
                    if any(h[0] < (p + q) / 2 < h[1] and h[2] < (u + w) / 2 < h[3] for h in H): continue
                    c = dado if dado and (u + w) / 2 < y0 + 0.95 else wall
                    if paper: c = shade(c, 0.96 if int((p + q) / 2 / paper) % 2 else 1.03)
                    o.quad('lit', [P(p, u), P(q, u), P(q, w), P(p, w)], c, (*n, 0))
            for h in H:                                              # (the reveals, out to the window's frame)
                d = (out - at) * (n[1] if along else n[0])
                for (t0, e0), (t1, e1), m in (((h[0], h[2]), (h[0], h[3]), (1, 0)), ((h[1], h[2]), (h[1], h[3]), (-1, 0)), ((h[0], h[3]), (h[1], h[3]), (0, -1)), ((h[0], h[2]), (h[1], h[2]), (0, 1))):
                    o.quad('lit', [P(t0, e0), P(t1, e1), P(t1, e1, d), P(t0, e0, d)], 0xf3ece0, ((m[0], 0, m[1]) if along else (0, m[0], m[1])))
            if y0 is not None:
                G = [h for h in H if h[2] < y0 + 0.1]
                for p, q in zip(steps(a, b, [x for h in G for x in h[:2]], 9), steps(a, b, [x for h in G for x in h[:2]], 9)[1:]):
                    if not any(h[0] < (p + q) / 2 < h[1] for h in G): o.quad('things', [P(p, y0, 0.02), P(q, y0, 0.02), P(q, y0 + 0.11, 0.02), P(p, y0 + 0.11, 0.02)], 0xf1ebe0, (*n, 0))
                o.quad('things', [P(a, y1 - 0.09, 0.012), P(b, y1 - 0.09, 0.012), P(b, y1, 0.07), P(a, y1, 0.07)], 0xf6f0e6, (*n, -0.6))
        S, V = steps(s0, s1, (), 0.8), steps(v0, v1, (), 0.8)
        for i, (p, q) in enumerate(zip(S, S[1:])):
            for j, (u, w) in enumerate(zip(V, V[1:])):
                o.quad('lit', [(p, u, y1), (q, u, y1), (q, w, y1), (p, w, y1)], ceil, (0, 0, -1))
                o.quad('lit', [(p, u, y0), (q, u, y0), (q, w, y0), (p, w, y0)], floor, (0, 0, 1))
        if planks:
            n = round((v1 - v0) / 0.17); d = (v1 - v0) / n
            for i in range(n):
                x = s0 - 1.5 * rnd(seed, i)
                while x < s1:
                    e = x + 1.6 + 1.2 * rnd(seed, i, round(x, 1)); a, b = max(s0, x), min(s1, e); x = e
                    if b - a > 0.02: o.quad('things', [(a, v0 + d * i + 0.004, y0 + 0.006), (b, v0 + d * i + 0.004, y0 + 0.006), (b, v0 + d * (i + 1) - 0.004, y0 + 0.006), (a, v0 + d * (i + 1) - 0.004, y0 + 0.006)], shade(floor, 0.88 + 0.24 * rnd(seed, i, round(a, 1), 'p')), (0, 0, 1))

    def light(o, p, n, col):
        l = math.sqrt(sum(x * x for x in n)) or 1.0; g = 0.0
        for a, b, y, w in o.lamps:
            d = (a - p[0], b - p[1], y - p[2]); q = sum(x * x for x in d); g += w * max(0.0, 0.32 + 0.68 * sum(x * m for x, m in zip(d, n)) / (math.sqrt(q) * l + 1e-6)) / (0.7 + q)
        g = o.amb + 1.05 * (1 - math.exp(-g)); return HEX([c * g * w for c, w in zip(RGB(col), WARM)])

    def quad(o, to, P, col, n, own=False):
        """own: it shines by itself, its colour as it is."""
        c = list(col) if isinstance(col, (list, tuple)) else [col] * len(P)
        quad(o.k, to, [(-s, -v, y) for s, v, y in P], c if own else [o.light(p, n, q) for p, q in zip(P, c)], (-n[0], -n[1], n[2]))

    # ---- shapes
    def bx(o, s0, s1, v0, v1, y0, y1, col, to='things', own=False, under=False):
        s0, s1, v0, v1 = min(s0, s1), max(s0, s1), min(v0, v1), max(v0, v1)
        for P, n in (([(s0, v0, y0), (s1, v0, y0), (s1, v0, y1), (s0, v0, y1)], (0, -1, 0)), ([(s0, v1, y0), (s1, v1, y0), (s1, v1, y1), (s0, v1, y1)], (0, 1, 0)), ([(s0, v0, y0), (s0, v1, y0), (s0, v1, y1), (s0, v0, y1)], (-1, 0, 0)),
                     ([(s1, v0, y0), (s1, v1, y0), (s1, v1, y1), (s1, v0, y1)], (1, 0, 0)), ([(s0, v0, y1), (s1, v0, y1), (s1, v1, y1), (s0, v1, y1)], (0, 0, 1)), *((([(s0, v0, y0), (s1, v0, y0), (s1, v1, y0), (s0, v1, y0)], (0, 0, -1)),) if under else ())):
            o.quad(to, P, col, n, own)

    def round(o, s, v, prof, col, n=10, own=False, inside=False):
        """A turned thing: prof (radius, y) from its foot up."""
        for (r0, a), (r1, b) in zip(prof, prof[1:]):
            for i in range(n):
                t, u = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m = (t + u) / 2; dy, dr = b - a, r1 - r0; w = -1 if inside else 1
                P = [(s + r0 * math.cos(t), v + r0 * math.sin(t), a), (s + r0 * math.cos(u), v + r0 * math.sin(u), a), (s + r1 * math.cos(u), v + r1 * math.sin(u), b), (s + r1 * math.cos(t), v + r1 * math.sin(t), b)]
                P = [p for j, p in enumerate(P) if math.dist(p, P[j - 1]) > 1e-4]
                if len(P) > 2: o.quad('things', P, col, (math.cos(m) * dy * w, math.sin(m) * dy * w, -dr * w), own)

    def curtains(o, side, h, col=0xf6efe2, wide=0.34, long=False, far=0.09, rod=True, both=True, valance=0.0):
        """Light curtains drawn to the sides of the window h of a wall, seen from the street."""
        at, n, along, a, b, _ = o.face[side]; P = lambda t, y, d: (t, at + n[1] * d, y) if along else (at + n[0] * d, t, y)
        y0, y1 = (o.y0 + 0.04 if long else h[2] - 0.12), min(o.y1 - 0.06, h[3] + 0.14); w = (h[1] - h[0]) * wide; m = max(4, round(w / 0.055))
        for x0, x1 in ((h[0] - 0.12, h[0] + w), (h[1] + 0.12, h[1] - w)) if both else ((h[0] - 0.1, h[1] + 0.1),):
            q = m if both else max(8, round((x1 - x0) / 0.07))
            for i in range(q):
                p, r = x0 + (x1 - x0) * i / q, x0 + (x1 - x0) * (i + 1) / q; e = 0.035 * (i % 2); g = 0.035 - e; c = shade(col, 0.93 + 0.1 * (i % 2) + 0.05 * rnd(o.seed, side, i))
                Y = (y0, (y0 + y1) / 2, y1)
                for u, v in zip(Y, Y[1:]): o.sheer([P(p, u, far + e), P(r, u, far + g), P(r, v, far + g), P(p, v, far + e)], c, n)
        if valance:
            q = max(8, round((h[1] - h[0]) / 0.09))
            for i in range(q):
                p, r = h[0] + (h[1] - h[0]) * i / q, h[0] + (h[1] - h[0]) * (i + 1) / q; y = y1 - valance * (0.85 + 0.15 * math.cos(math.pi * 2 * i / q * 3)); o.sheer([P(p, y, far - 0.03), P(r, y, far - 0.03), P(r, y1, far - 0.03), P(p, y1, far - 0.03)], shade(col, 0.95 + 0.09 * (i % 2)), n)
        if rod: s, v = P(h[0] - 0.2, 0, far)[:2], P(h[1] + 0.2, 0, far)[:2]; o.bx(s[0] - 0.012, v[0] + 0.012, s[1] - 0.012, v[1] + 0.012, y1 - 0.01, y1 + 0.02, WALNUT)

    def sheer(o, P, col, n):
        """Thin cloth with the lamp behind it: as light as what falls on its back."""
        c = [o.light(p, (n[0], n[1], 0.25), col) for p in P]; quad(o.k, 'lit', [(-s, -v, y) for s, v, y in P], c, (n[0], n[1], 0)); quad(o.k, 'things', [(-s, -v, y) for s, v, y in P], c, (-n[0], -n[1], 0))

    # ---- lamps
    def pendant(o, s, v, y, col=0xf3d9a8, r=0.2, drop=None):
        """A lamp on its cord, y the foot of its shade."""
        o.bx(s - 0.006, s + 0.006, v - 0.006, v + 0.006, y + 0.2, o.y1, 0x5b4a42); o.round(s, v, [(0.05, o.y1 - 0.03), (0.05, o.y1)], 0xe8dfd0, 8)
        o.round(s, v, [(r, y), (r * 0.42, y + 0.2), (0.02, y + 0.22)], col, 12, True); o.round(s, v, [(r * 0.98, y), (r * 0.4, y + 0.19)], 0xfff0cf, 12, True, True); o.round(s, v, [(0.001, y - 0.01), (0.05, y + 0.03), (0.04, y + 0.09), (0.02, y + 0.13)], 0xfff8e6, 8, True)

    def globe(o, s, v, r=0.17):
        """A round milk-glass lamp under the ceiling."""
        y = o.y1 - 0.06; o.round(s, v, [(0.001, y - 1.35 * r), (r * 0.6, y - 1.2 * r), (r, y - 0.6 * r), (r * 0.8, y - 0.1 * r), (r * 0.45, y)], 0xffeccb, 12, True); o.round(s, v, [(r * 0.55, y - 0.01), (r * 0.55, o.y1)], BRASS, 10)

    def stand(o, s, v, y, h=1.5, r=0.19, col=0xf1cf97):
        """A lamp on a foot, on the floor or a table."""
        o.round(s, v, [(0.14 if h > 1 else 0.07, y), (0.13 if h > 1 else 0.06, y + 0.03), (0.012, y + 0.05), (0.012, y + h)], BRASS, 8); t = y + h; k = 0.62 if h > 1 else 0.7
        o.round(s, v, [(r, t - 0.12), (r * k, t + 0.14)], col, 12, True); o.round(s, v, [(r * 0.97, t - 0.12), (r * k * 0.97, t + 0.14)], 0xffefcc, 12, True, True)

    # ---- what stands along a wall. way: the side of the room it looks away from; x along it, z out from it
    def put(o, side, x, z=0.0):
        at, n, along, a, b, _ = o.face[side]
        def f(x0, x1, z0, z1, y0, y1, col, own=False, under=False):
            p, q = at + (n[1] if along else n[0]) * (z + z0), at + (n[1] if along else n[0]) * (z + z1)
            o.bx(*((x + x0, x + x1, p, q) if along else (p, q, x + x0, x + x1)), o.y0 + y0, o.y0 + y1, col, 'things', own, under)
        f.at = lambda a_, z_: ((x + a_, at + n[1] * (z + z_)) if along else (at + n[0] * (z + z_), x + a_)); return f

    def picture(o, side, x, y, w, h, kind=0, frame=WALNUT):
        """A framed picture, its middle x along the wall and y over the floor."""
        f = o.put(side, x); f(-w / 2 - 0.035, w / 2 + 0.035, 0, 0.025, y - h / 2 - 0.035, y + h / 2 + 0.035, frame); g = lambda a, b, c, d, col, z=0.028: f(-w / 2 + w * a, -w / 2 + w * b, 0.02, z, y - h / 2 + h * c, y - h / 2 + h * d, col)
        A = ((0xdfe6ea, 0x9db8c9, 0x8aa67a, 0xd6bb80), (0xf2dcc4, 0xe3a587, 0x7d6a80, 0x5a6d87), (0xf4efe4, 0xc8d6c2, 0x6f8f73, 0x41604f), (0xefe2ce, 0xd9c09a, 0xb0695a, 0x5b4a57))[kind % 4]
        g(0, 1, 0, 1, A[0]); g(0, 1, 0, 0.3, A[3], 0.03); g(0, 1, 0.28, 0.46, A[2], 0.03); g(0.1, 0.55, 0.44, 0.6, A[1], 0.032); g(0.62, 0.74, 0.62, 0.8, 0xf7e3b0, 0.032)

    def shelf(o, side, x, w=1.0, h=2.0, rows=6, d=0.28, col=WALNUT, full=0.92, y=0.0):
        """A bookcase full of books, a few things between them."""
        f = o.put(side, x); f(0, w, 0, 0.02, y, y + h, shade(col, 0.7)); [f(a, a + 0.03, 0, d, y, y + h, col, under=True) for a in (0, w - 0.03)]
        for i in range(rows + 1): f(0, w, 0, d, y + (h - 0.03) * i / rows, y + (h - 0.03) * i / rows + 0.03, col, under=True)
        for i in range(rows):
            p, b, t = 0.04, y + (h - 0.03) * i / rows + 0.03, h / rows - 0.06
            while p < w - 0.08:
                q = 0.02 + 0.03 * rnd(o.seed, side, i, round(p, 3)); r = rnd(o.seed, i, round(p, 2), 'b')
                if r > full:
                    if p + 0.16 < w - 0.05: f(p + 0.03, p + 0.13, 0.08, 0.2, b, b + t * 0.55, (0xd9b36a, 0x9fb8c0, 0xc97b62)[int(r * 991) % 3])
                    p += 0.17; continue
                f(p, min(w - 0.035, p + q), 0.05, 0.19 + 0.05 * rnd(r), b, b + t * (0.68 + 0.3 * rnd(r, 1)), shade(BOOKS[int(rnd(r, 2) * 10)], 0.9 + 0.3 * rnd(r, 3))); p += q + 0.002

    def wardrobe(o, side, x, w=1.6, h=2.05, d=0.55, col=CREAM, doors=3):
        f = o.put(side, x); f(0, w, 0, d, 0.05, h, shade(col, 0.9)); f(-0.03, w + 0.03, 0, d + 0.03, h, h + 0.06, col)
        for i in range(doors): a, b = w * i / doors + 0.012, w * (i + 1) / doors - 0.012; f(a, b, d, d + 0.018, 0.1, h - 0.03, col); f(a + 0.08, b - 0.08, d + 0.018, d + 0.026, 0.25, h * 0.55, shade(col, 1.04)); f(a + 0.08, b - 0.08, d + 0.018, d + 0.026, h * 0.6, h - 0.16, shade(col, 1.04)); f(b - 0.05, b - 0.03, d + 0.018, d + 0.045, h * 0.45, h * 0.55, BRASS)

    def bed(o, side, x, w=1.6, l=2.0, wood=OAK, cover=0x9fb3a6, second=0xe9ddc8):
        f = o.put(side, x); f(0, w, 0, 0.06, 0, 1.05, wood); f(0, w, 0.06, l, 0.12, 0.32, wood); f(0.03, w - 0.03, 0.06, l - 0.03, 0.32, 0.52, 0xf5f0e6); f(-0.02, w + 0.02, 0.62, l, 0.3, 0.58, cover); f(-0.025, w + 0.025, l * 0.72, l * 0.9, 0.31, 0.6, second)
        for i in range(2 if w > 1.2 else 1): f(0.1 + i * w * 0.48, 0.1 + i * w * 0.48 + min(0.62, w * 0.42), 0.1, 0.48, 0.52, 0.68, 0xfaf6ee)

    def sofa(o, side, x, w=2.1, z=0.05, col=0x8fa3a0, cush=(0xd9a05f, 0xe6d9c1, 0xb7685a)):
        f = o.put(side, x, z); f(0, w, 0.05, 0.92, 0.1, 0.36, col); f(0, w, 0, 0.26, 0.1, 0.86, shade(col, 0.95)); [f(a, a + 0.2, 0.02, 0.92, 0.1, 0.62, shade(col, 1.04)) for a in (0, w - 0.2)]; n = 3 if w > 1.8 else 2
        for i in range(n): a = 0.21 + (w - 0.42) * i / n; b = 0.21 + (w - 0.42) * (i + 1) / n; f(a + 0.01, b - 0.01, 0.22, 0.95, 0.36, 0.5, shade(col, 1.09)); f(a + 0.01, b - 0.01, 0.2, 0.36, 0.5, 0.88, shade(col, 1.06))
        for i, c in enumerate(cush): a = 0.26 + (w - 0.9) * (i / max(1, len(cush) - 1)); f(a, a + 0.38, 0.36, 0.48, 0.5, 0.84, c)

    def table(o, s, v, w, d, h=0.74, col=OAK, chairs=0, cloth=None):
        y = o.y0; o.bx(s - w / 2, s + w / 2, v - d / 2, v + d / 2, y + h - 0.035, y + h, col, under=True)
        for a in (-1, 1):
            for b in (-1, 1): o.bx(s + a * (w / 2 - 0.05) - 0.03, s + a * (w / 2 - 0.05) + 0.03, v + b * (d / 2 - 0.05) - 0.03, v + b * (d / 2 - 0.05) + 0.03, y, y + h - 0.035, shade(col, 0.9))
        if cloth: o.bx(s - w * 0.2, s + w * 0.2, v - d / 2 - 0.004, v + d / 2 + 0.004, y + h - 0.1, y + h + 0.004, cloth)
        for i in range(chairs):
            for b in (-1, 1): o.chair(s - w / 2 + w * (i + 0.5) / chairs, v + b * (d / 2 + 0.18), b, col)

    def chair(o, s, v, b, col=OAK, seat=0xc9b7a0):
        """A chair whose back stands on the side b of it, across v."""
        y = o.y0; o.bx(s - 0.21, s + 0.21, v - 0.2, v + 0.2, y + 0.42, y + 0.46, seat, under=True)
        for a in (-0.19, 0.19): o.bx(s + a - 0.018, s + a + 0.018, v - b * 0.18 - 0.018, v - b * 0.18 + 0.018, y, y + 0.42, shade(col, 0.92)); o.bx(s + a - 0.018, s + a + 0.018, v + b * 0.19 - 0.018, v + b * 0.19 + 0.018, y, y + 0.92, shade(col, 0.92))
        for h in (0.6, 0.72, 0.84): o.bx(s - 0.19, s + 0.19, v + b * 0.19 - 0.01, v + b * 0.19 + 0.01, y + h, y + h + 0.07, col)

    def rug(o, s0, s1, v0, v1, cols=(0xb0685c, 0xe3cfa8, 0x5f7488)):
        n = len(cols)
        for i, c in enumerate(cols): d = 0.13 * i; o.quad('things', [(s0 + d, v0 + d, o.y0 + 0.012 + 0.004 * i), (s1 - d, v0 + d, o.y0 + 0.012 + 0.004 * i), (s1 - d, v1 - d, o.y0 + 0.012 + 0.004 * i), (s0 + d, v1 - d, o.y0 + 0.012 + 0.004 * i)], c, (0, 0, 1))

    def plant(o, s, v, y, h=0.45, pot=0xc97f5f, n=13, r=0.09):
        """A house plant: a pot, long leaves bending out of it."""
        o.round(s, v, [(r * 0.7, y), (r, y + r * 1.7), (0.001, y + r * 1.6)], pot, 9); b = y + r * 1.6
        for i in range(n):
            t = 2.4 * i + rnd(o.seed, s, i); q = h * (0.65 + 0.4 * rnd(o.seed, i, v)); d = (math.cos(t), math.sin(t)); x = (-d[1], d[0]); w = 0.035 + 0.02 * rnd(i, s); a = 0.18 + 0.5 * rnd(i, v, 3); c = mix(LEAF, 0xa9c47e, rnd(i, s, 5) * 0.7)
            M, E = (s + d[0] * q * a * 0.5, v + d[1] * q * a * 0.5, b + q * 0.62), (s + d[0] * q * a * 1.15, v + d[1] * q * a * 1.15, b + q * (0.95 - 0.3 * a))
            for m in (1, -1):
                o.quad('things', [(s - x[0] * w * 0.3, v - x[1] * w * 0.3, b), (s + x[0] * w * 0.3, v + x[1] * w * 0.3, b), (M[0] + x[0] * w, M[1] + x[1] * w, M[2]), (M[0] - x[0] * w, M[1] - x[1] * w, M[2])], shade(c, 0.9), (d[0] * m, d[1] * m, 0.3 * m))
                o.quad('things', [(M[0] - x[0] * w, M[1] - x[1] * w, M[2]), (M[0] + x[0] * w, M[1] + x[1] * w, M[2]), E], c, (d[0] * m, d[1] * m, 0.6 * m))

    def kitchen(o, side, x, w, sink=0.3, hob=0.7, col=0xdfe5da, top_=OAK, upper=True, gap=()):
        """Cupboards along a wall with their worktop, tiles, a hob under its hood, a sink. gap: stretches (from, to) with no wall cupboard (a window)."""
        f = o.put(side, x); n = max(2, round(w / 0.6)); f(0, w, 0, 0.55, 0, 0.1, shade(col, 0.6)); f(0, w, 0, 0.57, 0.1, 0.86, shade(col, 0.85)); f(-0.01, w + 0.01, 0, 0.61, 0.86, 0.9, top_)
        for i in range(n): a, b = w * i / n + 0.008, w * (i + 1) / n - 0.008; f(a, b, 0.57, 0.588, 0.12, 0.84, col); f(a + 0.12, b - 0.12, 0.588, 0.605, 0.76, 0.775, 0x8d8a88)
        m = round(w / 0.15)
        for i in range(m):
            for j in range(4 if upper else 2): f(w * i / m + 0.004, w * (i + 1) / m - 0.004, 0, 0.01, 0.905 + 0.15 * j, 1.05 + 0.15 * j, shade(0xf2efe8, 0.94 + 0.1 * rnd(o.seed, i, j)))
        q = w * hob; f(q - 0.28, q + 0.28, 0.06, 0.54, 0.9, 0.908, 0x2f2d33); f(q - 0.27, q + 0.27, 0.575, 0.595, 0.16, 0.74, 0x3a383e); f(q - 0.2, q + 0.2, 0.595, 0.598, 0.28, 0.6, 0x6a4a38)
        q = w * sink; f(q - 0.25, q + 0.25, 0.1, 0.5, 0.895, 0.906, 0xb9bcc0); f(q - 0.012, q + 0.012, 0.09, 0.12, 0.9, 1.16, 0xc9ccd0); f(q - 0.012, q + 0.012, 0.09, 0.27, 1.14, 1.165, 0xc9ccd0)
        if upper:
            for i in range(n):
                a, b = w * i / n + 0.008, w * (i + 1) / n - 0.008; c = (a + b) / 2
                if any(p < b and q_ > a for p, q_ in gap): continue
                if abs(c - w * hob) < w / n / 2: f(c - 0.29, c + 0.29, 0, 0.45, 1.55, 1.66, 0xc3c6ca, under=True); f(c - 0.12, c + 0.12, 0, 0.26, 1.66, o.y1 - o.y0, 0xd2d5d8); continue
                f(a, b, 0, 0.32, 1.52, 2.2, shade(col, 0.88), under=True); f(a, b, 0.32, 0.338, 1.53, 2.19, col); f(a + 0.03, a + 0.045, 0.338, 0.355, 1.6, 1.75, 0x8d8a88)
        for i, c in enumerate((0xb4594f, 0xe6d3a8, 0x7f9aa8, 0x6d8a63)): f(w * 0.45 + 0.1 * i, w * 0.45 + 0.1 * i + 0.07, 0.08, 0.16, 0.9, 1.02 + 0.03 * (i % 3), c)

    def screen(o, side, x, y=0.75, w=1.1, col=0x9cc3e6):
        """A television that is on, on its low cupboard."""
        f = o.put(side, x); f(-w * 0.75, w * 0.75, 0, 0.4, 0, 0.45, 0xe8dcc8); [f(-w * 0.75 + w * 0.5 * i + 0.01, -w * 0.75 + w * 0.5 * (i + 1) - 0.01, 0.4, 0.415, 0.05, 0.42, 0xf3e9d8) for i in range(3)]; f(-0.2, 0.2, 0.1, 0.3, 0.45, 0.48, 0x2f2d33)
        f(-w / 2, w / 2, 0.16, 0.2, y - 0.2, y + 0.45, 0x2b2a30); g = lambda a, b, c, d, q: f(-w / 2 + w * a, -w / 2 + w * b, 0.19, 0.204, y - 0.2 + 0.65 * c, y - 0.2 + 0.65 * d, q, own=True)
        g(0.02, 0.98, 0.5, 0.97, col); g(0.02, 0.98, 0.03, 0.5, 0x6f9a72); g(0.02, 0.5, 0.45, 0.62, 0x5d7f86); g(0.55, 0.7, 0.2, 0.45, 0xe8c07a)

    def stove(o, side, x, w=0.95, h=None, col=0xf0ece4):
        """A tiled stove to the ceiling, a fire behind its little door."""
        f = o.put(side, x); h = h or o.y1 - o.y0 - 0.12; f(0, w, 0, 0.55, 0, h, shade(col, 0.8)); f(-0.04, w + 0.04, 0, 0.6, h, h + 0.07, col); f(-0.03, w + 0.03, 0, 0.58, 0, 0.12, shade(col, 0.9)); n, m = 4, round((h - 0.14) / 0.24)
        for j in range(m):
            for i in range(n):
                if j in (1, 2) and i in (1, 2): continue
                y0, y1 = 0.13 + (h - 0.14) * j / m, 0.13 + (h - 0.14) * (j + 1) / m; f(w * i / n + 0.006, w * (i + 1) / n - 0.006, 0.55, 0.562, y0 + 0.006, y1 - 0.006, shade(col, 0.95 + 0.08 * rnd(o.seed, i, j)))
        y0, y1 = 0.13 + (h - 0.14) / m, 0.13 + (h - 0.14) * 3 / m; f(w * 0.26, w * 0.74, 0.55, 0.575, y0, y1, 0x3a3336); f(w * 0.33, w * 0.67, 0.57, 0.58, y0 + 0.08, y1 - 0.08, 0xf09a4a, own=True); f(w * 0.4, w * 0.6, 0.57, 0.583, y0 + 0.08, y0 + 0.2, 0xffd98a, own=True)

    def desk(o, side, x, w=1.3, col=PINE):
        f = o.put(side, x); f(0, w, 0, 0.6, 0.71, 0.745, col, under=True); f(0, 0.4, 0.02, 0.56, 0, 0.71, shade(col, 0.95)); [f(0.02, 0.38, 0.56, 0.575, 0.06 + 0.21 * i, 0.25 + 0.21 * i, shade(col, 1.05)) for i in range(3)]; f(w - 0.05, w, 0.02, 0.56, 0, 0.71, shade(col, 0.95))
        f(w * 0.45, w * 0.85, 0.12, 0.14, 0.86, 1.14, 0x2f2d33); f(w * 0.46, w * 0.84, 0.14, 0.144, 0.875, 1.125, 0xb9d3e4, own=True); f(w * 0.62, w * 0.68, 0.1, 0.16, 0.745, 0.88, 0x2f2d33); f(w * 0.5, w * 0.8, 0.3, 0.42, 0.745, 0.76, 0x55535a); [f(0.05 + 0.05 * i, 0.09 + 0.05 * i, 0.05, 0.22, 0.745, 0.95 + 0.03 * (i % 2), BOOKS[i]) for i in range(6)]
