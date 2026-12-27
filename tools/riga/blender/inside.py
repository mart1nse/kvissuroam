"""What the insides of Riga's landmarks are made of (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible
to drive into. try to locate the exact door locations and if possible floor plan etc"): Tartu's kit for halls one drives into (tools/tartu/blender/halls.py:
floors, walls and doors a car meets, the light worked out into the corners) with what an old house wants beside it: walls pierced by arches and coloured
windows, vaults on ribs, pillars, pews, an organ. A recipe <name>in.py stands in the frame of the landmark's own recipe (u, v the same), so a door is where the
front has it; it writes public/data/riga/bake/<name>in.bin with the lit doorways in <name>.bin, and src/world/riga/<name>plan.json.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/<name>in.py"""
import math
import os
import sys

os.environ['CITY'] = 'riga'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tartu', 'blender'))
from halls import *                                                     # noqa: E402,F401,F403
import halls                                                            # noqa: E402
import parts                                                            # noqa: E402
from shapely.geometry import Polygon, box                               # noqa: E402

CREAM, CHALK, BRICK, BRICKL, STONE, STONED, WOODD, WOODL, GILT, RUG = 0xf0e6d4, 0xf6f1e8, 0xb9684a, 0xc98468, 0xd3cabb, 0xa79d90, 0x6b4a3a, 0xa67a55, 0xd8b050, 0xa8505c
GLASSES = ((0x8fb2e6, 0xe88a9a, 0xf0cf7a, 0x9ad1b8, 0xb79ae0), (0x7fa6dd, 0xf0b36a, 0xc9d8f2, 0xe58fb0, 0x8fc7c0), (0xa99be6, 0xf3d08a, 0x86bfe0, 0xef9f8a, 0xc6e0b4))
WAYS = []


def start(name, C, deg, out, floor, ceil, top, sun=300):
    """name: the files'; C, deg: the landmark's own frame (hel.py's `turn`); out: the outline inside its walls (u, v)."""
    a = math.radians(deg); begin(name, C, (C[0] + math.cos(a), C[1] + math.sin(a)), out, floor, ceil, ceil - 0.4, top, sun, 'riga')


def line(a, b, out): return Line(a, b, out)


# ---------------------------------------------------------------- walls with holes in them
def pts(s, w, y0, sp, rise, n=6):
    """An opening's outline from its left foot over its arch to its right foot: w wide, upright to sp, `rise` high over that (more than half its width: pointed)."""
    h = w / 2
    if rise <= 0.01: return [(s - h, y0), (s - h, sp), (s + h, sp), (s + h, y0)]
    if rise > h * 1.02: R = (h * h + rise * rise) / (2 * h); c = h - R; a = math.acos((R - h) / R); half = [(c + R * math.cos(a * i / n), R * math.sin(a * i / n)) for i in range(n + 1)]
    else: half = [(h * math.cos(math.pi / 2 * i / n), rise * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    return [(s - h, y0), *[(s - x, sp + y) for x, y in half], *[(s + x, sp + y) for x, y in half[-2::-1]], (s + h, y0)]


def plate(k, l, poly, part, col, size=2.0, o=0.0):
    """An upright wall over an outline (s, y), in squares small enough for its light."""
    for g in getattr(poly, 'geoms', [poly]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.02: continue
        a0, b0, a1, b1 = g.bounds; n, m = max(1, round((a1 - a0) / size)), max(1, round((b1 - b0) / size))
        for i in range(n):
            for j in range(m):
                c = g.intersection(box(a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * j / m, a0 + (a1 - a0) * (i + 1) / n, b0 + (b1 - b0) * (j + 1) / m))
                for r in getattr(c, 'geoms', [c]):
                    if r.geom_type != 'Polygon' or r.area < 0.004: continue
                    for q in convexes(r):
                        q = [l.P(s, o, y) for s, y in q]; C = col(i, j) if callable(col) else col
                        for e in range(1, len(q) - 1, 2): k.face(part, [q[0], q[e], q[e + 1]] + ([q[e + 2]] if e + 2 < len(q) else []), C, l.N)


def reveal(k, l, P, o0, o1, part, col, foot=False):
    """The depth of an opening: its two sides and the underside of its arch, looking into it."""
    P = list(P) + ([P[0]] if foot else []); cx, cy = (min(p[0] for p in P) + max(p[0] for p in P)) / 2, min(p[1] for p in P) + 0.4 * (max(p[1] for p in P) - min(p[1] for p in P))
    for (a, ya), (b, yb) in zip(P, P[1:]):
        L = math.hypot(b - a, yb - ya)
        if L < 0.01: continue
        n = max(1, round(L / 2.5)); d = ((yb - ya) / L, -(b - a) / L); m = ((a + b) / 2, (ya + yb) / 2); w = 1 if d[0] * (cx - m[0]) + d[1] * (cy - m[1]) > 0 else -1; N = (l.d[0] * d[0] * w, l.d[1] * d[0] * w, d[1] * w)
        for i in range(n):
            s0, y0, s1, y1 = a + (b - a) * i / n, ya + (yb - ya) * i / n, a + (b - a) * (i + 1) / n, ya + (yb - ya) * (i + 1) / n; k.face(part, [l.P(s0, o0, y0), l.P(s1, o0, y1), l.P(s1, o1, y1), l.P(s0, o1, y0)], col, N)


def casing(k, l, P, w, o, part, col):
    """A band round an opening on the wall's face."""
    cx = (min(p[0] for p in P) + max(p[0] for p in P)) / 2; top = max(p[1] for p in P); h = max(p[0] for p in P) - cx; sp = min(p[1] for p in P[1:-1]); f = (h + w) / h; g = (top - sp + w) / max(0.01, top - sp); Q = [(cx + (s - cx) * f, sp + (y - sp) * g if y > sp + 1e-6 else y) for s, y in P]
    for a, b, c, d in zip(P, P[1:], Q[1:], Q): k.face(part, [l.P(a[0], o, a[1]), l.P(b[0], o, b[1]), l.P(c[0], o, c[1]), l.P(d[0], o, d[1])], col, l.N)
    for d, c in zip(Q, Q[1:]): k.face(part, [l.P(d[0], 0, d[1]), l.P(c[0], 0, c[1]), l.P(c[0], o, c[1]), l.P(d[0], o, d[1])], dim(col, 0.9), (l.d[0] * (d[0] + c[0] - 2 * cx), l.d[1] * (d[0] + c[0] - 2 * cx), 1.0))


def window(k, l, s, w, y0, y1, rise=None, deep=0.7, lights=3, pal=0, tone=1.0, part='lit render', col=CHALK, plain=False, power=2.0, case=None):
    """A tall window seen from inside: its glass shines by itself (coloured, or plain pale panes) and lets the low sun through. Returns the hole for `plate`."""
    rise = w * 0.8 if rise is None else rise; P = pts(s, w, y0, y1 - rise, rise, 5); hole = Polygon(P); reveal(k, l, P, 0.0, -deep, part, col, True); C = GLASSES[pal % 3]; rows = max(2, round((y1 - y0) / (w / lights * 1.5)))
    if case: casing(k, l, P, 0.28, 0.05, *case)
    for i in range(lights):
        for j in range(rows):
            q = hole.intersection(box(s - w / 2 + w * i / lights + 0.05, y0 + (y1 - y0) * j / rows + 0.04, s - w / 2 + w * (i + 1) / lights - 0.05, y0 + (y1 - y0) * (j + 1) / rows - 0.04))
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type != 'Polygon' or r.area < 0.01: continue
                c = mixed(0xf6e3c6, 0xd9dcf2, rnd.random()) if plain else mixed(C[(i * 2 + j * 3 + (j // 3)) % 5], 0xfff2e0, 0.12 + 0.3 * rnd.random()); c = dim(c, tone); e = [l.P(a, -deep + 0.02, y) for a, y in r.exterior.coords[:-1]]
                for n in range(1, len(e) - 1, 2): k.face('lamp', [e[0], e[n], e[n + 1]] + ([e[n + 2]] if n + 2 < len(e) else []), c, l.N, lit=True)
    m = max(1, round((y1 - y0) / 3.0))
    for j in range(m): H.lamps.append((*l.p(s, 0.5), y0 + (y1 - y0) * (j + 0.5) / m, power))
    return hole


# ---------------------------------------------------------------- vaults and what holds them
def arc_(t, rise, h):
    """How high a pointed arch of half width h stands at t (0 its middle, 1 its foot)."""
    if rise > h: R = (h * h + rise * rise) / (2 * h); return math.sqrt(max(0.0, R * R - (t * h + R - h) ** 2))
    return rise * math.sqrt(max(0.0, 1 - t * t))


def vault(k, u0, u1, v0, v1, spring, rise, col=CHALK, rib=BRICK, part='lit render', rpart='lit render', n=4, w=0.34, sides_='', star=False):
    """A bay's vault: four webs that meet on two ribs across it. sides_: which of its edges get a rib too (w e n s)."""
    hu, hv = (u1 - u0) / 2, (v1 - v0) / 2; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2; y = lambda t: spring + arc_(t, rise, min(hu, hv))
    for ax in (0, 1):
        for sg in (-1, 1):                                                  # (a web: its arch stands on the bay's side, level lines run in to the ribs)
            q = lambda a, b: (cu + sg * hu * a, cv + hv * b) if ax == 0 else (cu + hu * b, cv + sg * hv * a)
            for j in range(-n, n):
                t0, t1 = j / n, (j + 1) / n; m = max(1, round((1 - min(abs(t0), abs(t1))) * (hu if ax == 0 else hv) / 1.8))
                for i in range(m):
                    e = lambda t, i: abs(t) + (1 - abs(t)) * i / m; F = [(*q(e(t0, i), t0), y(abs(t0))), (*q(e(t1, i), t1), y(abs(t1))), (*q(e(t1, i + 1), t1), y(abs(t1))), (*q(e(t0, i + 1), t0), y(abs(t0)))]; F = [p for z, p in enumerate(F) if math.dist(p, F[z - 1]) > 0.01]; tm = (t0 + t1) / 2; dy = y(abs(t1)) - y(abs(t0)); N = (0, dy / ((hv if ax == 0 else hu) / n), -1) if ax == 0 else (dy / (hu / n), 0, -1)
                    if len(F) > 2: k.face(part, F, col, N)
    m = 2 * n; g = 0.08
    for a in (1, -1):
        P = [(cu + hu * t, cv + a * hv * t, y(abs(t)) - g) for t in [-1 + 2 * i / m for i in range(m + 1)]]
        for p, q in zip(P, P[1:]): k.bar(rpart, p, q, w * 0.8, w * 0.8, rib)
    for s, f in (('w', lambda t: (u0, cv + hv * t)), ('e', lambda t: (u1, cv + hv * t)), ('n', lambda t: (cu + hu * t, v0)), ('s', lambda t: (cu + hu * t, v1))):
        if s in sides_:
            P = [(*f(t), y(abs(t)) - g) for t in [-1 + 2 * i / m for i in range(m + 1)]]
            for p, q in zip(P, P[1:]): k.bar(rpart, p, q, w * 1.5, w * 1.5, rib)
    k.lathe('lit paint', cu, cv, [(0.02, spring + rise - 0.5), (0.4, spring + rise - 0.4), (0.4, spring + rise)], GILT, 8, cap=False)


def pier(k, u, v, h, y0, y1, part='lit brick', col=BRICK, arm=None, base=STONE, cap=STONE, shaft=True, solid=True):
    """A pillar: square, or a cross (arm: how wide its arms are), slim shafts in the corners, its foot and its head of pale stone."""
    f = y0; ys = [f + 0.9, f + 2.6, f + 5.0, (f + 5 + y1) / 2, y1] if y1 - f > 8 else [f + 0.9, (f + y1) / 2, y1]
    for hu, hv in (((h, arm), (arm, h)) if arm else ((h, h),)):
        for a, b in zip(ys, ys[1:]): k.box(part, u - hu, u + hu, v - hv, v + hv, a, b, col, 'bt')
        k.box('lit render', u - hu - 0.12, u + hu + 0.12, v - hv - 0.12, v + hv + 0.12, f, f + 0.9, base, 'b'); k.box('lit render', u - hu - 0.14, u + hu + 0.14, v - hv - 0.14, v + hv + 0.14, y1 - 0.5, y1, cap, '')
    if arm and shaft:
        for a in (-1, 1):
            for b in (-1, 1): k.lathe('lit render', u + a * (arm + 0.14), v + b * (arm + 0.14), [(0.17, f), (0.17, f + 3), (0.17, y1)], cap, 6, cap=False)
    if solid: post(u, v, h + 0.05, h + 0.05, y1)


def arcade_(k, l, thick, bounds, half, foot, spring, rise, top, part, col, holes=(), size=2.2, edge=None, both_=True, y0=None):
    """A wall on arches between two aisles: l its face to the nave, thick deep; bounds: the pillars' places along it, half: half a pillar's width."""
    P = [pts((a + b) / 2, b - a - 2 * half, foot, spring, rise) for a, b in zip(bounds, bounds[1:])]; W = box(bounds[0], spring if y0 is None else y0, bounds[-1], top)
    back = Line(l.p(0, -thick), l.p(l.L, -thick), l.I[:2]); cut = unary_union([Polygon(p) for p in P])
    plate(k, l, W.difference(cut).difference(unary_union(list(holes)) if holes else Polygon()), part, col, size)
    if both_: plate(k, back, W.intersection(box(-1e3, -1e3, 1e3, both_ if both_ is not True else top)).difference(cut), part, col, size)
    for p in P:
        A = [q for q in p if q[1] >= spring - 0.01]; reveal(k, l, A, 0.0, -thick, part, dim(col, 1.02))
        if edge:
            for L in (l, back) if both_ else (l,): casing(k, L, A, 0.34, 0.06, *edge)


# ---------------------------------------------------------------- what stands in a church
def pew(k, u, v0, v1, f, face=1, col=WOODL):
    """A bench across the nave; one looks the way of `face` (u) from it."""
    b = u - face * 0.24; k.box('lit wood', min(b, b - face * 0.06), max(b, b - face * 0.06), v0, v1, f + 0.12, f + 0.95, col, 'b'); k.box('lit wood', u - 0.2, u + 0.2, v0, v1, f + 0.42, f + 0.47, dim(col, 1.08), 'b')
    for v in (v0, v1 - 0.07): k.box('lit wood', u - 0.34, u + 0.3, v, v + 0.07, f, f + 1.05, dim(col, 0.88), 'b')
def pews(k, u0, u1, v0, v1, f, face=1, step=0.95, col=WOODL):
    n = int((u1 - u0) // step)
    for i in range(n + 1): pew(k, u0 + (u1 - u0) * i / n, v0, v1, f, face, col)
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 + 0.35, (v1 - v0) / 2 + 0.05, f + 1.1)


def chandelier(k, u, v, y, r, up, power=9.0, n=12):
    """A ring of brass with its candles, on a chain."""
    k.lathe('lit paint', u, v, [(0.05, y - 0.5), (0.26, y - 0.3), (0.12, y), (0.2, y + 0.4), (0.03, y + 0.8)], GILT, 8, cap=False); k.bar('lit paint', (u, v, y + 0.8), (u, v, up), 0.04, 0.04, 0x8a7a55)
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = (u + r * math.cos(a), v + r * math.sin(a)); q = (u + r * math.cos(b), v + r * math.sin(b)); k.bar('lit paint', (*p, y), (*q, y), 0.07, 0.09, GILT)
        if i % 3 == 0: k.bar('lit paint', (u, v, y + 0.3), (*p, y), 0.04, 0.04, GILT)
        k.lathe('lamp', *p, [(0.05, y + 0.04), (0.05, y + 0.3), (0.085, y + 0.36), (0.02, y + 0.56)], 0xffe6b0, 5)
    for a in (0.8, 2.9, 5.0): H.lamps.append((u + r * math.cos(a), v + r * math.sin(a), y + 0.3, power / 3))


def candle(k, u, v, f, h=1.5):
    k.lathe('lit paint', u, v, [(0.2, f), (0.05, f + 0.12), (0.04, f + h - 0.1), (0.12, f + h)], GILT, 7, cap=False); k.lathe('lamp', u, v, [(0.05, f + h), (0.05, f + h + 0.3), (0.07, f + h + 0.36), (0.01, f + h + 0.5)], 0xffe2a8, 5); H.lamps.append((u, v, f + h + 0.4, 0.5))


def altar(k, u, v, f, w=3.2, face=-1, back=None, col=0xf4efe6):
    """A stone table with its cloth on three steps, candles and a cross; back: the height of a tall carved altarpiece behind it."""
    for i in range(3): k.box('lit slabs', u - 1.6 + 0.35 * i, u + 1.6 - 0.35 * i, v - w / 2 - 1.3 + 0.35 * i, v + w / 2 + 1.3 - 0.35 * i, f + 0.16 * i, f + 0.16 * (i + 1), STONE, 'b')
    y = f + 0.48; k.box('lit render', u - 0.5, u + 0.5, v - w / 2, v + w / 2, y, y + 1.0, col, 'b'); k.box('lit paint', u - 0.56, u + 0.56, v - w / 2 - 0.08, v + w / 2 + 0.08, y + 0.94, y + 1.03, CHALK, ''); k.box('lit paint', u + face * 0.51 - 0.01, u + face * 0.51 + 0.01, v - 0.5, v + 0.5, y + 0.25, y + 0.94, RUG, '')
    for s in (-1, 1): candle(k, u, v + s * w * 0.38, y + 1.03, 0.45)
    x = u - face * 0.25; k.box('lit paint', x - 0.05, x + 0.05, v - 0.06, v + 0.06, y + 1.0, y + 2.3, GILT, ''); k.box('lit paint', x - 0.05, x + 0.05, v - 0.4, v + 0.4, y + 1.75, y + 1.87, GILT, ''); post(u, v, 1.65, w / 2 + 1.35, f + 1.6)
    if back:
        x = u - face * 1.5; k.box('lit wood', x - 0.3, x + 0.3, v - w * 0.7, v + w * 0.7, f, f + back * 0.62, WOODD, 'b'); k.box('lit wood', x - 0.28, x + 0.28, v - w * 0.42, v + w * 0.42, f + back * 0.62, f + back * 0.9, WOODD, 'b'); e = x + face * 0.31
        for a, b, y0, y1, c in ((-0.36, 0.36, 0.2, 0.58, 0xd8b7a0), (-0.62, -0.42, 0.22, 0.54, 0xb7bfd8), (0.42, 0.62, 0.22, 0.54, 0xcfc0de), (-0.3, 0.3, 0.65, 0.86, 0xe9d2a2)):
            k.box('lit paint', min(e, e + face * 0.05), max(e, e + face * 0.05), v + w * a, v + w * b, f + back * y0, f + back * y1, c, ''); [k.box('lit paint', min(e, e + face * 0.12), max(e, e + face * 0.12), v + w * z - 0.07, v + w * z + 0.07, f + back * y0 - 0.1, f + back * y1 + 0.1, GILT, '') for z in (a, b)]
        k.lathe('lit paint', x, v, [(0.3, f + back * 0.9), (0.12, f + back * 0.94), (0.2, f + back * 0.97), (0.02, f + back)], GILT, 8, cap=False)


def organ(k, l, s, w, y0, y1, deep=2.2, col=WOODD, towers=5):
    """An organ on its loft: round towers of pipes with flat fields between them, a carved case, gilt at the pipes' mouths."""
    n = towers * 2 - 1; W = w / (towers * 1.15 + (towers - 1) * 0.95); x = s - w / 2; h = y1 - y0
    l.block(k, 'lit wood', s - w / 2, s + w / 2, 0, deep * 0.7, y0, y0 + h * 0.16, col, 'ib'); l.sheet(k, 'lit wood', s - w / 2, s + w / 2, y0, y1 - h * 0.25, dim(col, 0.7), deep * 0.3)
    for i in range(n):
        t = i % 2 == 0; q = W * (1.15 if t else 0.95); c = x + q / 2; mid = 1 - abs(i - (n - 1) / 2) / ((n - 1) / 2 or 1); H_ = h * ((0.72 + 0.24 * mid) if t else (0.52 + 0.16 * mid)); y = y0 + h * 0.16; m = 7 if t else 6
        for j in range(m):
            z = (j - (m - 1) / 2) / (m / 2); o = deep * 0.7 + (0.42 * W * math.sqrt(max(0, 1 - z * z)) if t else -0.25); r = q / m * 0.44; p = l.p(c + z * q * 0.46, o); tip = y + (H_ - h * 0.16) * ((0.86 + 0.14 * (1 - abs(z))) if t else (0.8 + 0.2 * abs(z)))
            k.lathe('lit paint', *p, [(0.05, y), (r, y + 0.5), (r, y + 1.4), (r, tip)], 0xe2e2e6, 6, cap=False); l.block(k, 'lit paint', c + z * q * 0.46 - r * 0.6, c + z * q * 0.46 + r * 0.6, o + r * 0.8, o + r + 0.02, y + 0.55, y + 0.7, GILT, 'i')
        for a in (x, x + q): l.block(k, 'lit wood', a - 0.09, a + 0.09, deep * 0.3, deep * 0.7 + (0.18 if t else 0), y, y0 + H_ + 0.1, col, 'ib')
        l.block(k, 'lit wood', x - 0.05, x + q + 0.05, deep * 0.3, deep * 0.7 + (0.5 * W if t else 0.05), y0 + H_, y0 + H_ + 0.35, col, 'i'); l.block(k, 'lit paint', x - 0.08, x + q + 0.08, deep * 0.3, deep * 0.7 + (0.54 * W if t else 0.08), y0 + H_ + 0.35, y0 + H_ + 0.45, GILT, 'i')
        if t: k.lathe('lit paint', *l.p(c, deep * 0.6), [(0.32, y0 + H_ + 0.45), (0.14, y0 + H_ + 0.8), (0.24, y0 + H_ + 1.1), (0.02, y0 + H_ + 1.5)], GILT, 7, cap=False)
        x += q


def loft(k, a, b, v0, v1, y, face, rail=WOODL, under=WOODL):
    """A gallery's floor from u a to b, with the panelled rail on the side it looks to (face: 1 to b's side)."""
    k.box('lit boards', a, b, v0, v1, y - 0.4, y, under, ''); e = b if face > 0 else a; k.box('lit wood', e - 0.1, e + 0.1, v0, v1, y, y + 1.1, rail, 'b'); n = max(1, round((v1 - v0) / 1.3))
    for i in range(n): p, q = v0 + (v1 - v0) * i / n + 0.12, v0 + (v1 - v0) * (i + 1) / n - 0.12; k.box('lit paint', min(e + face * 0.1, e + face * 0.14), max(e + face * 0.1, e + face * 0.14), p, q, y + 0.2, y + 0.9, 0xe6d3ae, '')
    k.box('lit paint', e - 0.16, e + 0.16, v0, v1, y + 1.1, y + 1.18, GILT, '')


def rug(k, u0, u1, v0, v1, f, col=RUG, edge=GILT):
    """A runner on the floor, a hand's breadth of gilt along its edges."""
    tiles(k, 'lit render', box(u0, v0, u1, v1), f + 0.02, 1.8, col, 1)
    for a, b in ((v0 - 0.12, v0), (v1, v1 + 0.12)): tiles(k, 'lit render', box(u0, a, u1, b), f + 0.02, 4.0, edge, 1)


# ---------------------------------------------------------------- doors
def way(name, a, w, deep, far=2.4, head=4.0, spring=None, rise=0.0, col=CREAM, part='lit render', g=None, floor=None, leaf=None, tone=0xe6b98a, out=1.4, seen=None):
    """A door through a thick wall: at the point `a` (u, v) of the outline, w wide; `deep` metres of wall to its outer face, then `far` of a ramp down to the ground. The passage's floor,
    sides and arch, the outer face beside it for a car, the map's own wall taken away there, and the lit sheet that stands for the hall from afar. seen: how much of that depth is drawn here (the front's own portal draws the rest)."""
    l = front(*a); s = l.at(*a); k = kit('in'); y = H.floor if floor is None else floor
    if g is None: g = min(land(*l.p(s + q, deep + far)) for q in (-w / 2, 0, w / 2))
    D = door(name, a, w, far, y + head, line=l, g=g); D['deep'] = deep; s = D['s']; print(f'way {name}: ground {g:.2f}, floor {y:.2f}, {100 * (y - g) / far:.0f} %')
    X = Line(l.p(0, deep), l.p(l.L, deep), l.n); p = [l.p(s - w / 2 - 0.05, -0.05), l.p(s + w / 2 + 0.05, -0.05), l.p(s + w / 2 + 0.05, deep), l.p(s - w / 2 - 0.05, deep)]
    with level(y, y + head): hall(p, None, ceil=None)
    P = pts(s, w, y, y + (spring if spring else head), rise); e = deep if seen is None else seen; reveal(k, l, P, 0.0, e, part, col); q = [l.p(s - w / 2, 0), l.p(s + w / 2, 0), l.p(s + w / 2, deep), l.p(s - w / 2, deep)]; tiles(k, 'lit slabs', Polygon(q), y, 1.2, STONE, 1)
    for e in (-1, 1): wall(l.p(s + e * w / 2, 0), l.p(s + e * w / 2, deep), (l.d[0] * -e, l.d[1] * -e), y + head); wall(X.p(s + e * w / 2), X.p(s + e * (w / 2 + out)), l.n, y + head)
    f = [X.P(s - w / 2, 0, y), X.P(s + w / 2, 0, y), X.P(s + w / 2, far, g - 0.02), X.P(s - w / 2, far, g - 0.02)]; kit('shell').face('stone', f, STONED, (0, 0, 1)) if y - g > 0.04 else None
    for e in (-1, 1): kit('shell').face('stone', [X.P(s + e * w / 2, 0, y), X.P(s + e * w / 2, far, g - 0.02), X.P(s + e * w / 2, far, g - 0.4), X.P(s + e * w / 2, 0, g - 0.4)], dim(STONED, 0.9), (l.d[0] * e, l.d[1] * e, 0)) if y - g > 0.04 else None
    hole = Polygon(P); far_ = kit('far')                                      # (from afar the hall is this: a warm dusk in the doorway)
    for t in convexes(hole): k_ = [l.P(a_, 0.05, y_) for a_, y_ in t]; [far_.face('lit render', [k_[0], k_[n], k_[n + 1]] + ([k_[n + 2]] if n + 2 < len(k_) else []), lambda u, v, z: mixed(dim(tone, 0.55), tone, min(1, (z - y) / head)), l.N) for n in range(1, len(k_) - 1, 2)]
    WAYS.append(Polygon([l.p(s - w / 2 - 0.8, -0.5), l.p(s + w / 2 + 0.8, -0.5), l.p(s + w / 2 + 0.8, deep + far * 0.5), l.p(s - w / 2 - 0.8, deep + far * 0.5)]))
    return hole


_plan = halls.plan
def plan_(zones, free):
    for d in H.doors: d['line'] = d['line'].shifted(d.get('deep', 0.0))       # (a ramp begins at the wall's outer face, the opening in the hall's own walls is at the inner one)
    _plan(zones, free)
halls.plan = plan_


def done(zones=None, power=1.3, grow=0.8):
    """The end of a recipe: the map's walls are taken away inside the outline (and in the doorways), no further: past that they stand as they did. And the map's ground is lowered there wherever it stands over the floor (the market halls had up to 0.7 m of the square in them)."""
    H.dig = H.dig or [(H.poly.buffer(1.5 if H.name.startswith('tirgus') else 0.7, join_style=2), H.floor - 0.25)]
    H.hide = H.hide or H.poly.buffer(0.3, join_style=2); finish(H.floor, zones, True, power, unary_union([H.poly.buffer(grow, join_style=2), *WAYS]))


# ---------------------------------------------------------------- whole rooms
def swept(k, poly, spring, rise, col=CHALK, part='lit render', size=1.3, reach=None):
    """A vault over a room of any shape: it rises from every wall as a barrel does, highest where the walls are farthest."""
    edge = poly.exterior if not poly.interiors else unary_union([poly.exterior, *poly.interiors]); reach = reach or max(edge.distance(Point(u, v)) for u in np.arange(poly.bounds[0], poly.bounds[2], 0.7) for v in np.arange(poly.bounds[1], poly.bounds[3], 0.7) if poly.contains(Point(u, v)))
    tiles(k, part, poly, lambda u, v: spring + rise * math.sqrt(max(0.0, 1 - (1 - min(1.0, edge.distance(Point(u, v)) / reach)) ** 2)), size, col, -1)


def fan(k, ring_, mid, spring, rise, col=CHALK, rib=BRICK, w=0.3, n=5, arch=True):
    """The vault over a polygon's end: a rib from each corner up to one boss (mid: u, v), a web over each side."""
    y = lambda t: spring + arc_(t, rise, 4.0); P = lambda p, t: (mid[0] + (p[0] - mid[0]) * t, mid[1] + (p[1] - mid[1]) * t, y(t))
    for a, b in zip(ring_, ring_[1:]):
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; F = [P(a, t0), P(a, t1), P(b, t1), P(b, t0)] if i else [P(a, 0), P(a, t1), P(b, t1)]; k.face('lit render', F, col, (mid[0] - (a[0] + b[0]) / 2, mid[1] - (a[1] + b[1]) / 2, -4 / (0.3 + t0)))
    for a in ring_:
        for i in range(n): p, q = P(a, i / n), P(a, (i + 1) / n); k.bar('lit render', (*p[:2], p[2] - 0.08), (*q[:2], q[2] - 0.08), w, w, rib)
    k.lathe('lit paint', *mid, [(0.02, spring + rise - 0.5), (0.45, spring + rise - 0.4), (0.45, spring + rise)], GILT, 8, cap=False)


def cells(size, cols):
    """A floor of large stones in two or three shades, laid as a chequer."""
    return lambda i, j: dim(cols[(i + j) % len(cols)], 0.95 + 0.1 * rnd.random())


def epitaph(k, l, s, y, w, h, pal=0):
    """A carved memorial of painted wood on a wall: its picture, two little columns, a gable, gilt on the edges."""
    c = (0xc7b6d6, 0xb9cbe0, 0xe2c6b4)[pal % 3]; l.block(k, 'lit wood', s - w / 2, s + w / 2, 0, 0.16, y, y + h * 0.75, WOODD, 'i'); l.block(k, 'lit paint', s - w * 0.32, s + w * 0.32, 0.16, 0.2, y + h * 0.1, y + h * 0.65, c, 'i')
    for e in (-0.42, 0.42): l.block(k, 'lit paint', s + w * e - 0.06, s + w * e + 0.06, 0.16, 0.28, y + 0.05, y + h * 0.7, GILT, 'i')
    l.block(k, 'lit paint', s - w * 0.56, s + w * 0.56, 0, 0.32, y + h * 0.72, y + h * 0.77, GILT, 'i'); l.block(k, 'lit wood', s - w * 0.3, s + w * 0.3, 0, 0.16, y + h * 0.77, y + h * 0.93, WOODD, 'i'); l.block(k, 'lit paint', s - w * 0.12, s + w * 0.12, 0, 0.2, y + h * 0.93, y + h, GILT, 'i'); l.block(k, 'lit wood', s - w * 0.36, s + w * 0.36, 0, 0.2, y - h * 0.08, y, WOODD, 'i')


def walls_(k, wins, y1, part='lit render', col=CHALK, size=2.0, base=None, deep=0.7, holes=(), pal=0, y0=None, case=None):
    """The outline's own walls from inside, with windows (u, v, w, y0, y1[, more of `window`'s figures]) and the doorways' holes [((u, v), hole)]; base: (height, part, colour) of a dado."""
    cut = {}
    for a, h in holes: l = front(*a); cut.setdefault(id(l), []).append(h)
    for i, (u, v, w, a, b, *more) in enumerate(wins):
        l = front(u, v); K_ = dict(more[0]) if more else {}; K_.setdefault('pal', pal + i); K_.setdefault('deep', deep); r = Line(l.b, l.a, (-l.n[0], -l.n[1])); cut.setdefault(id(l), []).append(('in', window(k, r, r.at(u, v), w, a, b, case=case, **K_)))
    from shapely.affinity import affine_transform
    for l in H.G:
        r = Line(l.b, l.a, (-l.n[0], -l.n[1])); f = H.floor if y0 is None else y0; W = box(0, f, l.L, y1(l) if callable(y1) else y1)
        for h in cut.get(id(l), []): W = W.difference(h[1] if isinstance(h, tuple) else affine_transform(h, [-1, 0, 0, 1, l.L, 0]))
        if base: b = box(-1, f - 1, l.L + 1, f + base[0]); plate(k, r, W.intersection(b), base[1], base[2], size); W = W.difference(b)
        plate(k, r, W, part, col, size)


def over(k, l, half, spring, rise, h, top, col=CHALK, part='lit render', n=8, deep=1.5):
    """The wall over a lower bay's vault, where a higher one stands beside it: from that vault's edge (half wide, `rise` high over spring, h as in `arc_`) up to top."""
    m = l.L / 2; P = [(m + half * t, spring + arc_(abs(t), rise, h) - 0.15) for t in [-1 + 2 * i / n for i in range(n + 1)]]; plate(k, l, Polygon([*P, (l.L, spring), (l.L, top), (0, top), (0, spring)]).buffer(0), part, col, 3.0); reveal(k, l, P, 0, -deep, part, col)
