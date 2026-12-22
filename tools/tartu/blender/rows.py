"""What runs along Tartu's streets in bays, made in Blender: the garden walls of field stones, the steel guard rail, the
garden fences (Martin, 22 Dec 2026: "you can now cover the visual side of the hand built stuff also in toomemägi lap. for
instance the emajõe inside turn barrier to kroonuaia. if the shape stays the same then just remake them in blender to look
good"). Where each stands, how high it is and what a car meets there stay the game's own; src/world/tartu/rows.js lays
these along it.

    /path/to/python-with-bpy tools/tartu/blender/rows.py [--samples 48] [--only garden0] (some units: a file in /tmp to look at)

The shapes, the baked contact shade and the file are street.py's own (see its head); this one writes public/data/tartu/
bake/rows.bin. Frame: u along the bay from 0 to its length L, y up from the ground, +v to the street (the right hand of the
way the bay runs). A wall's bays meet anywhere in any order: the stones round every bay's ends are the same ones. `far` is a wall's
simple form, the same colours in cells of half a metre, a centimetre inside the fine one, whose shadow it casts too. A fence's far form is the
flat picture the game had. White pieces get their colour from the game.
"""
import math
import random

import street as S
from street import bar, pipe, poly, shade, turned

W = 0xffffff
LENGTH = {}                                       # a unit's length, for the head of the file


def quad(k, to, pts, col, out): k.parts[to].append(('quads', [pts], col, out))


def mix(a, b, t): return sum(round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) << s for s in (16, 8, 0))


def rnd(*key): return random.Random(repr(key)).random()


# ------------------------------------------------------------------ field stones
# measured on street photographs of the botanical garden's wall (Mapillary, March 2024), a tone lighter for the game's evening
STONES = [0x9b9793, 0x8e8c8c, 0x828186, 0xa39b93, 0x98908a, 0xa89c91, 0x8b8581, 0xa0918a, 0xab9689, 0x87847f, 0x949297, 0xa09b95, 0x7b7a80, 0xa58a80, 0xaea190, 0x9a9da0, 0x8a8f8a]
MORTAR = 0xd2cabd
SEAM = 0.62                                       # m from a bay's end in which its stones are every bay's


def scatter(seed, L, y0, y1, size):
    """Stones as (u, y, r), size(y, q) their radius: thrown big ones first, never closer than their sizes, the ones near the
    bay's ends the same in every bay (seeded alike and thrown first), u wrapping round at L."""
    out = []
    def hit(u, y, r):
        for a, b, s in out:
            d = abs(u - a); d = min(d, L - d)
            if d * d + (y - b) ** 2 < ((r + s) * 0.86) ** 2: return True
        return False
    for zone in ('seam', seed):
        R = random.Random(repr((zone, 'stones')))
        for step in range(14):
            q = 1 - step / 13
            for _ in range(int(170 * L / 6 * (1 + step * 0.35))):
                u, y = R.random() * L, y0 + (y1 - y0) * R.random()
                if zone == 'seam':
                    u = (R.random() * 2 - 1) * SEAM % L
                elif min(u, L - u) < SEAM: continue
                r = size(y, q, R.random())
                if r and not hit(u, y, r): out.append((u, y, r))
    return out


def cells(stones, L, y0, y1, gap):
    """Each stone's outline: what lies nearer to it than to its neighbours (weighed by their sizes), less half the joint."""
    for i, (u, y, r) in enumerate(stones):
        ring = [(math.cos(2 * math.pi * j / 14) * r * 1.42, math.sin(2 * math.pi * j / 14) * r * 1.42) for j in range(14)]
        for j, (a, b, s) in enumerate(stones):
            if i == j: continue
            for w in (-L, 0, L):
                dx, dy = a + w - u, b - y; d = math.hypot(dx, dy)
                if d > (r + s) * 2.2 or d < 1e-6: continue
                g = (d * d + r * r - s * s) / (2 * d) - gap / 2                                  # (the line both are as far from)
                ring = clip(ring, dx / d, dy / d, g)
        ring = clip(ring, 0, 1, y1 - y - gap / 2); ring = clip(ring, 0, -1, y - y0 - gap / 2)
        ring = simple(ring)
        ring = [(a * f, b * f) for i, (a, b) in enumerate(ring) for f in (0.86 + 0.14 * rnd('rim', round(u, 2), round(y, 2), i),)]      # (no two alike)
        if len(ring) >= 4: yield u, y, r, ring


def clip(ring, nx, ny, g):
    out = []
    for i, p in enumerate(ring):
        q = ring[(i + 1) % len(ring)]
        a, b = p[0] * nx + p[1] * ny - g, q[0] * nx + q[1] * ny - g
        if a <= 0: out.append(p)
        if (a < 0) != (b < 0) and a != b: t = a / (a - b); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out


def simple(ring, short=0.055, most=8):
    """Corners closer than `short` made one, then the flattest left out till `most` are left."""
    ring = list(ring)
    while len(ring) > 4:
        n = len(ring)
        k, d = min(((i, math.dist(ring[i], ring[(i + 1) % n])) for i in range(n)), key=lambda t: t[1])
        if d >= short: break
        p, q = ring[k], ring[(k + 1) % n]
        ring[k] = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); del ring[(k + 1) % n]
    while len(ring) > most:
        n = len(ring)
        def bend(i):
            a, b, c = ring[i - 1], ring[i], ring[(i + 1) % n]
            return abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]))
        del ring[min(range(n), key=bend)]
    return ring


def stone(k, u, y, r, ring, v, col, seed, proud):
    """One field stone in a wall's face: a rim in the mortar, a rounded shoulder, a slightly domed face."""
    n = len(ring); f = lambda *q: rnd(seed, round(u, 3), round(y, 3), *q)
    d = proud * (0.75 + 0.6 * f('d'))
    cx, cy = sum(p[0] for p in ring) / n, sum(p[1] for p in ring) / n
    tilt = ((f('tx') - 0.5) * 0.10, (f('ty') - 0.35) * 0.10)
    if r < 0.085:                                 # (a small one between the others: a low point)
        V = [(u + p[0], v - 0.006, y + p[1]) for p in ring] + [(u + cx, v + d * 0.7, y + cy)]
        k.parts['stone'].append(('smooth', (V, [(j, (j + 1) % n, n) for j in range(n)], [(0, 1, 0)] * n), col)); return
    s = 0.7 + 0.08 * f('s')
    V = [(u + p[0], v - 0.008, y + p[1]) for p in ring]
    V += [(u + cx + (p[0] - cx) * s, v + d * (0.72 + 0.2 * f('i', j)) + tilt[0] * (p[0] - cx) + tilt[1] * (p[1] - cy), y + cy + (p[1] - cy) * s) for j, p in enumerate(ring)]
    V.append((u + cx, v + d * 1.06, y + cy))
    F = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    O = [((ring[j][0] + ring[(j + 1) % n][0]) / 2 - cx, 0.7 * r, (ring[j][1] + ring[(j + 1) % n][1]) / 2 - cy) for j in range(n)]
    F += [(n + j, n + (j + 1) % n, 2 * n) for j in range(n)]; O += [(0, 1, 0)] * n
    k.parts['stone'].append(('smooth', (V, F, O), col))


def tiles(k, L, T, y, h, col=0xa3695a, over=0.09, pitch=0.21, to='brick'):
    """A garden wall's roof: small clay tiles down both sides from y at the eaves to y + h, ridge tiles over them."""
    n = round(L / pitch); w = L / n; E = T / 2 + over
    for side in (1, -1):
        for i in range(n):
            c = shade(col, 0.86 + 0.26 * rnd('tile', i % 7, i, side)); m = 6 if side > 0 else 3
            P = lambda j, t: (i * w + w * j / m, side * (0.05 + (E - 0.05) * t), y + h * (1 - t) - 0.012 + 0.034 * math.sin(math.pi * j / m) ** 0.8 * (1 if j not in (0, m) else 0))
            V = [P(j, t) for t in (0, 1) for j in range(m + 1)] + [(P(j, 1)[0], P(j, 1)[1] - side * 0.004, P(j, 1)[2] - 0.022) for j in range(m + 1)]
            q = m + 1
            k.parts[to].append(('smooth', (V[:2 * q], [(j, j + 1, q + j + 1, q + j) for j in range(m)], [(0, side * h, E)] * m), c))
            k.parts[to].append(('quads', [[V[q + j], V[q + j + 1], V[2 * q + j + 1], V[2 * q + j]] for j in range(m)], shade(c, 0.8), (0, side, 0)))
        quad(k, to, [(0, side * T / 2, y - 0.03), (L, side * T / 2, y - 0.03), (L, side * E, y - 0.02), (0, side * E, y - 0.02)], shade(col, 0.55), (0, 0, -1))
        quad(k, to, [(0, side * (E - 0.05), y - 0.03), (L, side * (E - 0.05), y - 0.03), (L, side * (E - 0.06), y + 0.05), (0, side * (E - 0.06), y + 0.05)], shade(MORTAR, 0.62), (0, side, 0))      # (the bedding under them)
    n = round(L / 0.4)
    for i in range(n):
        a, b, c = L * i / n, L * (i + 1) / n, shade(col, 0.84 + 0.2 * rnd('ridge', i)); m = 6
        ring = [(math.cos(math.pi * j / m) * 0.085, y + h - 0.03 + math.sin(math.pi * j / m) * 0.075) for j in range(m + 1)]
        V = [(a, v * 1.0, yy) for v, yy in ring] + [(b, v * 0.9, yy - 0.006) for v, yy in ring]
        k.parts[to].append(('smooth', (V, [(j, j + 1, m + 2 + j, m + 1 + j) for j in range(m)], [(0, ring[j][0] + ring[j + 1][0], 0.05) for j in range(m)]), c))
        for j in range(1, m): quad(k, to, [(a, ring[0][0], ring[0][1]), (a, *ring[j]), (a, *ring[j + 1])], shade(c, 0.7), (-1, 0, 0))


def coping(k, L, T, y, h, col, over=0.05, pitch=0.12):
    """Bricks laid across a low wall's top."""
    n = round(L / pitch); w = L / n; E = T / 2 + over
    for i in range(n):
        bar(k, i * w + 0.005, (i + 1) * w - 0.005, -E, E, y, y + h * (0.94 + 0.08 * rnd('cope', i)), shade(col, 0.84 + 0.28 * rnd('copec', i)), 0.012, 'brick', along='v')
    k.box('brick', 0, L, -E + 0.012, E - 0.012, y - 0.01, y + h * 0.82, shade(MORTAR, 0.9))


def wall(k, seed, L, H, T, kind):
    """A bay of the botanical garden's wall, H to under its coping, T thick. kind: 'emajoe' boulders in much mortar, over them
    thin courses under what is left of a pale render, green and dark at the foot; 'kroon' boulders to the top; 'low' the same, low."""
    v = T / 2 - 0.02
    def size(y, q, f):
        t = y / H
        if kind == 'emajoe':
            if t > 0.62: return (0.05 + 0.055 * q) if f < 0.75 - 0.9 * (t - 0.62) else 0
            return 0.055 + 0.165 * q if q < 0.8 or f < 0.55 else 0
        return 0.055 + 0.15 * q if q < 0.8 or f < 0.6 else 0
    many = scatter(seed, L, -0.12, H - 0.02, size)
    def ground(u, y):
        """The mortar's tone there: green and dark at the foot, pale render high up on Emajõe."""
        t, n = y / H, rnd('m', round((u % L) * 2), round(y * 2.4), seed if SEAM < u < L - SEAM else 's')
        c = mix(MORTAR, 0xb3a999, n * 0.7)
        if kind == 'emajoe' and t > 0.55: c = mix(c, 0xe2d8cc, min(1, (t - 0.55) / 0.25) * (0.5 + 0.5 * n))
        damp = max(0.0, 1 - y / (0.75 if kind == 'emajoe' else 0.4))
        return shade(mix(c, 0x7d8468, damp * 0.6), (1 - 0.3 * damp) * (0.78 if y > H - 0.01 else 0.94))      # (the shade under the tiles and at the foot by hand: most of its corners lie under a stone)
    nu, ys = round(L / 0.5), [-0.5, 0.0, 0.3, 0.7, 1.15, 1.6, H - 0.12, H] if H > 1.5 else [-0.5, 0.0, 0.3, 0.6, H]
    for i in range(nu):
        a, b = L * i / nu, L * (i + 1) / nu
        for c, d in zip(ys, ys[1:]):
            quad(k, 'mortar', [(a, v, c), (b, v, c), (b, v, d), (a, v, d)], [ground(a, c), ground(b, c), ground(b, d), ground(a, d)], (0, 1, 0))
            if i % 2 == 0: quad(k, 'stone', [(a, -v, c), (min(L, a + 2 * L / nu), -v, c), (min(L, a + 2 * L / nu), -v, d), (a, -v, d)], shade(ground(a, c), 0.88), (0, -1, 0))
    here = []
    for u, y, r, ring in cells(many, L, -0.2, H, 0.05 if kind == 'emajoe' else 0.042):
        own = 's' if min(u, L - u) < SEAM + 0.001 else seed
        f = lambda q: rnd(own, round(u, 2), round(y, 2), q)
        c = STONES[int(f('c') * len(STONES))]
        if kind == 'emajoe':
            if y / H > 0.62: c = mix(c, 0xcfc4b6, 0.55 + 0.25 * f('p'))
            c = mix(c, 0x6d7358, max(0.0, 1 - y / 0.95) * 0.55 * (0.5 + 0.5 * f('g')))
        c = shade(c, 0.88 + 0.26 * f('k'))
        proud = 0.018 if kind == 'emajoe' and y / H > 0.62 else 0.03 + 0.10 * r
        stone(k, u, y, r, ring, v, c, own, proud)
        here.append((u, y, r * r, c))
    cap = None
    if kind == 'low': coping(k, L, T, H, 0.13, 0xa87262); cap = (H, 0.13, T / 2 + 0.05, 0x9c6a58)
    else: tiles(k, L, T, H, 0.17); cap = (H, 0.17, T / 2 + 0.09, 0x99614f)
    # the far form: the stones' colours round each corner of its cells
    def blend(u, y):
        got = [(c, q / (0.06 + min(abs(u - a), L - abs(u - a)) ** 2 + (y - b) ** 2)) for a, b, q, c in here if min(abs(u - a), L - abs(u - a)) < 0.7 and abs(y - b) < 0.6]
        if not got or y < 0: return shade(ground(u, y), 0.92)
        w = sum(q for _, q in got); m = 0
        for s in (16, 8, 0): m |= round(sum(((x >> s) & 255) * q for x, q in got) / w) << s
        return shade(mix(ground(u, y), m, 0.5), 1.02)
    for i in range(nu):
        a, b = L * i / nu, L * (i + 1) / nu
        for c, d in zip(ys, ys[1:]): quad(k, 'far', [(a, v - 0.012, c), (b, v - 0.012, c), (b, v - 0.012, d), (a, v - 0.012, d)], [blend(a, c), blend(b, c), blend(b, d), blend(a, d)], (0, 1, 0))
    quad(k, 'far', [(0, -v, -0.5), (L, -v, -0.5), (L, -v, H), (0, -v, H)], shade(MORTAR, 0.8), (0, -1, 0))
    y, h, E, c = cap
    if kind == 'low': k.box('far', 0, L, -E + 0.01, E - 0.01, y, y + h - 0.015, c)
    else:
        for side in (1, -1):
            for i in range(4): quad(k, 'far', [(L * i / 4, 0, y + h - 0.02), (L * (i + 1) / 4, 0, y + h - 0.02), (L * (i + 1) / 4, side * E, y - 0.035), (L * i / 4, side * E, y - 0.035)], shade(c, 0.95 + 0.1 * rnd('f', i)), (0, side * h, E))
        quad(k, 'far', [(0, -E, y - 0.045), (L, -E, y - 0.045), (L, E, y - 0.045), (0, E, y - 0.045)], shade(c, 0.6), (0, 0, -1))


def stub(k, H, T, kind):
    """Where a wall turns: a short pier of the same stones between two bays."""
    v = T / 2 + 0.012; L = 0.56
    for side in (1, -1):
        j, y = 0, -0.4
        while y < H - 0.02:
            h = min(H - y, 0.24 + 0.14 * rnd(kind, 'stub', j)); w = L * (0.35 + 0.3 * rnd(kind, 'stubw', j))
            for a, b in ((-L / 2, -L / 2 + w), (-L / 2 + w, L / 2)):
                c = shade(STONES[int(rnd(kind, j, a) * len(STONES))], 0.95 + 0.15 * rnd(kind, j, a, 1))
                if kind == 'emajoe' and y / H > 0.6: c = mix(c, 0xd5cabd, 0.6)
                ring = [(a + 0.02, y + 0.02), (b - 0.02, y + 0.02), (b - 0.02, y + h - 0.02), (a + 0.02, y + h - 0.02)]; mx, my = (a + b) / 2, y + h / 2
                if side > 0: stone(k, mx, my, 0.12, [(p - mx, q - my) for p, q in ring], v - 0.03, c, 'stub', 0.035)
            y += h; j += 1
        quad(k, 'stone', [(-L / 2, side * (v - 0.03), -0.5), (L / 2, side * (v - 0.03), -0.5), (L / 2, side * (v - 0.03), H), (-L / 2, side * (v - 0.03), H)], MORTAR, (0, side, 0))
    if kind == 'low': k.box('brick', -L / 2, L / 2, -T / 2 - 0.052, T / 2 + 0.052, H - 0.005, H + 0.134, 0x9c6a58)
    else:
        E = T / 2 + 0.092
        for side in (1, -1):
            quad(k, 'brick', [(-L / 2, 0, H + 0.198), (L / 2, 0, H + 0.198), (L / 2, side * E, H + 0.008), (-L / 2, side * E, H + 0.008)], 0x9f6655, (0, side * 0.17, E))
            quad(k, 'brick', [(-L / 2, side * E, H + 0.008), (L / 2, side * E, H + 0.008), (L / 2, side * E, H - 0.02), (-L / 2, side * E, H - 0.02)], 0x7f5042, (0, side, 0))
    k.box('far', -L / 2, L / 2, -v, v, -0.5, H + 0.08, shade(MORTAR, 0.8))


# ------------------------------------------------------------------ the steel guard rail (its middle 0.52 m up, 0.31 broad, as the game's barrier)
GALV, GALVD = 0xb4bac2, 0x989ea8


def beam_outline(half=0.155, d=0.083):
    """The W of a guard rail: (y, v), v 0 its back, from its lower lip up."""
    return [(-half, 0.018), (-half + 0.012, 0.0), (-half + 0.026, 0.004), (-0.105, d - 0.012), (-0.092, d), (-0.062, d), (-0.049, d - 0.012), (-0.012, 0.006), (0.0, 0.0),
            (0.012, 0.006), (0.049, d - 0.012), (0.062, d), (0.092, d), (0.105, d - 0.012), (half - 0.026, 0.004), (half - 0.012, 0.0), (half, 0.018)]


def sheet_of(k, rows, col, out, thick=0.004):
    """A bent plate through outlines of as many points each: its street side and its back."""
    n = len(rows[0])
    V = [p for r in rows for p in r]
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(rows) - 1) for i in range(n - 1)]
    k.parts['metal'].append(('smooth', (V, F, [out(f, V, 1) for f in F]), col))
    B = [(u, v - thick, y) for u, v, y in V]
    k.parts['metal'].append(('smooth', (B, F, [out(f, V, -1) for f in F]), shade(col, 0.78)))


def beam(k):
    """A metre of the rail; its joints, bolts and post are pieces of their own."""
    O = beam_outline()
    # (dirt along its lower edge and in the hollow)
    col = [shade(GALV, f) for f in (0.7, 0.74, 0.8, 0.95, 1.0, 1.0, 0.94, 0.84, 0.8, 0.86, 0.98, 1.04, 1.04, 1.0, 0.96, 0.94, 0.9)]
    n = len(O)
    for i in range(n - 1):
        (y0, v0), (y1, v1) = O[i], O[i + 1]; out = (0, y1 - y0, v0 - v1)
        for a, b in ((0, 0.5), (0.5, 1)):
            q = [(a, v0 + 0.035, 0.52 + y0), (b, v0 + 0.035, 0.52 + y0), (b, v1 + 0.035, 0.52 + y1), (a, v1 + 0.035, 0.52 + y1)]
            quad(k, 'metal', q, [col[i], col[i], col[i + 1], col[i + 1]], out)
            quad(k, 'metal', [(u, v - 0.004, y) for u, v, y in q], shade(GALVD, 0.82), tuple(-x for x in out))


def beam_joint(k):
    """Where two lengths of rail overlap: the upper plate's edge and eight bolts. At u = 0."""
    O = beam_outline()
    for i in range(len(O) - 1):
        (y0, v0), (y1, v1) = O[i], O[i + 1]; out = (0, y1 - y0, v0 - v1)
        quad(k, 'metal', [(-0.16, v0 + 0.040, 0.52 + y0), (0.16, v0 + 0.040, 0.52 + y0), (0.16, v1 + 0.040, 0.52 + y1), (-0.16, v1 + 0.040, 0.52 + y1)], shade(GALV, 0.93), out)
    for u in (-0.11, 0.11):
        for y in (-0.125, -0.03, 0.03, 0.125):
            v = 0.052 if abs(y) < 0.05 else 0.05
            turned(k, [(0.014, v), (0.014, v + 0.008), (0.009, v + 0.014), (0.0001, v + 0.015)], 6, 0x8b9099, u, 0.52 + y, to='metal', axis='v')
    k.parts['metal'].append(('quads', [[(s * 0.16, 0.036 + a[1], 0.52 + a[0]), (s * 0.16, 0.042 + a[1], 0.52 + a[0]), (s * 0.16, 0.042 + b[1], 0.52 + b[0]), (s * 0.16, 0.036 + b[1], 0.52 + b[0])] for s in (-1, 1) for a, b in zip(O, O[1:])], 0x6d727c, None))


def beam_post(k):
    """A post of folded steel with its spacer and bolt, at u = 0, behind the rail."""
    t, w, d, y1 = 0.005, 0.05, 0.05, 0.655
    for u0, u1, v0, v1 in ((-w, w, -d - 0.02, -d - 0.02 + t), (-w, -w + t, -d - 0.02, d - 0.03), (w - t, w, -d - 0.02, d - 0.03), (-w, -w + 0.022, d - 0.03 - t, d - 0.03), (w - 0.022, w, d - 0.03 - t, d - 0.03)):
        k.box('metal', u0, u1, v0, v1, -0.4, y1, shade(GALVD, 0.98))
    bar(k, -0.036, 0.036, 0.02, 0.05, 0.40, 0.63, GALVD, 0.006, 'metal', along='y')
    turned(k, [(0.022, 0.046), (0.022, 0.05), (0.013, 0.051), (0.013, 0.06), (0.0001, 0.062)], 8, 0x8b9099, 0.0, 0.52, to='metal', axis='v')
    # (soil and grass worn off where it goes into the pavement)
    turned(k, [(0.11, -0.01), (0.09, 0.012), (0.055, 0.016)], 8, 0x77706a, 0.0, -0.02, to='metal')


def beam_end(k):
    """The rail's end, a rounded fishtail plate past u = 0."""
    O = beam_outline(); m = 5; rows = []
    for j in range(m + 1):
        t = j / m; f = math.sin(t * math.pi / 2)
        rows.append([(0.34 * t - 0.10 * abs(y) / 0.155 * f, 0.041 + v * (1 - 0.55 * t) - 0.075 * f * f, 0.52 + y * (1 - 0.16 * f)) for y, v in O])
    def out(f, V, s):
        a, b, c = (V[f[0]], V[f[1]], V[f[3]])
        e, g = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        n = (e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0])
        z = 1 if n[1] > 0 or (abs(n[1]) < 1e-9 and n[0] > 0) else -1
        return tuple(x * z * s for x in n)
    sheet_of(k, rows, GALV, out)
    for y in (-0.125, 0.125): turned(k, [(0.014, 0.05), (0.014, 0.058), (0.0001, 0.064)], 6, 0x8b9099, 0.05, 0.52 + y, to='metal', axis='v')


# ------------------------------------------------------------------ garden fences (their boards, heights and colours as the game's own pictures had them)
def slat(k, u0, u1, v0, v1, y0, y1, col, tip=0.0, to='wood', top=None):
    """An upright board: tip its point's height, or top a list of (share of its width, how far under y1)."""
    prof = [(u0, y0), (u1, y0)] + ([(u1, y1 - tip), ((u0 + u1) / 2, y1), (u0, y1 - tip)] if tip else [(u0 + (u1 - u0) * s, y1 - d) for s, d in reversed(top)] if top else [(u1, y1), (u0, y1)])
    ym = y0 + 0.25 * (y1 - y0) if y1 - y0 > 0.8 else None
    for v, o in ((v1, 1), (v0, -1)):
        poly(k, [(u, v, y) for u, y in prof], col if o > 0 else shade(col, 0.94), (0, o, 0), to)
    n = len(prof)
    for i in range(1, n):
        a, b = prof[i], prof[(i + 1) % n]; o = (b[1] - a[1], 0, a[0] - b[0])
        quad(k, to, [(a[0], v0, a[1]), (a[0], v1, a[1]), (b[0], v1, b[1]), (b[0], v0, b[1])], shade(col, 0.88), o)


def rail_(k, L, y0, y1, v0, v1, col, to='wood'): bar(k, 0, L, v0, v1, y0, y1, col, 0.006, to)


def spread(L, pitch): n = max(1, round(L / pitch)); return [L * i / n for i in range(n)], L / n


def footing(k, L, h, t, col, to='wall'):
    """A low concrete base under a fence, its top edges eased, joints and stains."""
    bar(k, 0, L, -t / 2, t / 2, -0.35, h, col, 0.02, to)
    for v, o in ((t / 2 + 0.002, 1), (-t / 2 - 0.002, -1)): quad(k, to, [(0, v, 0), (0.012, v, 0), (0.012, v, h - 0.03), (0, v, h - 0.03)], shade(col, 0.62), (0, o, 0))


def fence(k, L, H, pitch, w, col, rails, rail=None, tip=0.0, y0=0.06, base=0.0, basec=0xa19f9b, post=0.09, postc=None, postv=-0.06, top=None, tones=3, wave=None, rt=0.035, proud=0.022):
    """Boards on two rails between posts."""
    if base: footing(k, L, base, 0.2, basec); y0 = base + 0.05
    at, w2 = spread(L, pitch)
    for i, u in enumerate(at):
        c = shade(col, 0.93 + 0.12 * ((i * 7) % 5) / 4 if tones else 1.0)
        a = u + (w2 - w) / 2; y1 = wave(a + w / 2) if wave else H
        slat(k, a, a + w, 0.0, proud, y0, y1, c, tip, top=top)
    for y in rails: rail_(k, L, y - 0.035, y + 0.035, -rt, 0.0, rail or shade(col, 0.92))
    if post:
        pc = postc if postc is not None else shade(col, 0.86); h = (min(H, wave(0)) if wave else H) - tip + 0.02
        bar(k, -post / 2, post / 2, postv - post / 2, postv + post / 2, -0.3 + base * 0.6, h, pc, 0.01, 'wood', along='y')


def bars(k, L, H, pitch, r, col, rails, y0=0.0, spikes=False, square=True, rt=0.012, rh=0.02):
    """Upright iron bars through flat rails."""
    at, w = spread(L, pitch)
    for u in at:
        c = u + w / 2
        if square:
            for v, o in ((r, 1), (-r, -1)): quad(k, 'metal', [(c - r, v, y0), (c + r, v, y0), (c + r, v, H), (c - r, v, H)], col, (0, o, 0))
            for q, o in ((c + r, 1), (c - r, -1)): quad(k, 'metal', [(q, -r, y0), (q, r, y0), (q, r, H), (q, -r, H)], shade(col, 0.9), (o, 0, 0))
            if not spikes: quad(k, 'metal', [(c - r, -r, H), (c + r, -r, H), (c + r, r, H), (c - r, r, H)], col, (0, 0, 1))
        if spikes: turned(k, [(r, H), (r * 2.1, H + 0.02), (r * 1.7, H + 0.04), (0.0001, H + 0.09)], 4, col, c, 0.0, math.pi / 4, 'metal')
    for y in rails: bar(k, 0, L, -rt, rt, y - rh, y + rh, col, 0.003, 'metal')


def hoop(k, cu, cy, r, t, col, n=14):
    """A flat iron ring standing in the fence's plane."""
    P = lambda rr, v, i: (cu + rr * math.cos(2 * math.pi * i / n), v, cy + rr * math.sin(2 * math.pi * i / n))
    for i in range(n):
        m = 2 * math.pi * (i + 0.5) / n
        for v, o in ((0.007, 1), (-0.007, -1)): quad(k, 'metal', [P(r - t, v, i), P(r, v, i), P(r, v, i + 1), P(r - t, v, i + 1)], col, (0, o, 0))
        for rr, o in ((r, 1), (r - t, -1)): quad(k, 'metal', [P(rr, -0.007, i), P(rr, 0.007, i), P(rr, 0.007, i + 1), P(rr, -0.007, i + 1)], shade(col, 0.88), (o * math.cos(m), 0, o * math.sin(m)))


def white_base(k): fence(k, 2.0, 1.36, 0.125, 0.075, 0xf0efea, (0.68, 1.2), base=0.45, basec=0x9d9b97, tip=0.0)


def white_rail(k):
    footing(k, 2.0, 0.4, 0.22, 0xa5a39f)
    fence(k, 2.0, 1.14, 0.11, 0.06, 0xf0efea, (0.5,), y0=0.44, post=0)
    bar(k, 0, 2.0, -0.05, 0.045, 1.12, 1.25, 0xf4f3ef, 0.012, 'wood')


def iron(k):
    L = 2.4; col = 0x76837b
    bar(k, 0, L, -0.16, 0.16, -0.35, 0.35, 0x9d9591, 0.03, 'stone')
    bars(k, L, 1.58, 0.1, 0.0115, col, (0.52, 0.95, 1.21, 1.42), y0=0.35, spikes=True)
    for i in range(8): hoop(k, 0.15 + 0.3 * i, 1.08, 0.115, 0.02, col)


def cream(k): fence(k, 2.0, 1.3, 0.125, 0.08, 0xeae3cd, (0.28, 1.03), 0xdad3b9, tip=0.06)
def green(k): fence(k, 1.5, 1.15, 0.12, 0.07, 0xe0e8d8, (0.33, 0.93), 0xccd6c5, tip=0.05, post=0.07, postc=0xc4ceba, postv=-0.05); bar(k, 0, 1.5, -0.03, 0.03, 0.0, 0.11, 0x8e9a8c, 0.01, 'wood')
def dark(k): bars(k, 2.0, 1.3, 0.12, 0.014, 0x40322d, (0.175, 1.225)); bar(k, -0.03, 0.03, -0.03, 0.03, -0.3, 1.38, 0x40322d, 0.006, 'metal', along='y')
def wave(k): fence(k, 2.4, 1.7, 0.15, 0.128, 0xcfbc88, (0.35, 1.1), top=[(0, 0.04), (0.5, 0.0), (1, 0.04)], wave=lambda u: 1.49 + 0.22 * math.cos(u / 2.4 * 2 * math.pi), post=0.1)
def green_board(k): fence(k, 2.0, 1.34, 0.14, 0.12, 0x859471, (0.3, 1.0), post=0.1); bar(k, 0, 2.0, -0.01, 0.05, 1.33, 1.4, 0x6e7e62, 0.01, 'wood')


def holes(k):
    fence(k, 2.4, 1.22, 0.15, 0.132, 0xca9a47, (0.3, 0.72), post=0.1)
    bar(k, 0, 2.4, -0.012, 0.04, 1.2, 1.3, 0xb08038, 0.01, 'wood')
    for i in range(4):                                          # (the round holes: a dark disc in a turned ring)
        c = 0.3 + 0.6 * i
        for r0, r1, v, col in ((0, 0.085, 0.0235, 0x4d3a24), (0.085, 0.1, 0.026, 0xa87a34)):
            for j in range(12):
                A = [(c + r * math.cos(2 * math.pi * q / 12), v, 0.95 + r * math.sin(2 * math.pi * q / 12)) for r, q in ((r0, j), (r1, j), (r1, j + 1), (r0, j + 1))]
                quad(k, 'wood', A if r0 else [A[0], A[1], A[2]], col, (0, 1, 0))


def board(k): fence(k, 2.0, 1.5, 0.14, 0.12, 0xc4a87b, (0.35, 1.15), post=0.1)
def grey(k): fence(k, 2.0, 1.25, 0.13, 0.08, 0xc6cabd, (0.28, 0.98), 0xb0b6a8, tip=0.05)
def solid(k): fence(k, 2.0, 1.79, 0.125, 0.119, 0xe1d7bd, (0.35, 1.45), post=0.1, tones=2); bar(k, 0, 2.0, -0.02, 0.055, 1.78, 1.85, 0xd4c9ac, 0.012, 'wood')


def black(k):
    footing(k, 2.2, 0.4, 0.24, 0xded8d1)
    bars(k, 2.2, 1.22, 0.11, 0.0115, 0x2b2b30, (0.52, 1.14), y0=0.4, spikes=False)
    for i in range(10): turned(k, [(0.0001, -0.012), (0.032, -0.01), (0.032, 0.01), (0.0001, 0.012)], 8, 0x2b2b30, 0.055 + 0.22 * i, 0.95, to='metal', axis='v')


def low_rail(k): bars(k, 2.0, 0.86, 0.14, 0.0115, 0x2e2e33, (0.175,)); bar(k, 0, 2.0, -0.022, 0.022, 0.85, 0.9, 0x2e2e33, 0.008, 'metal'); bar(k, -0.025, 0.025, -0.025, 0.025, -0.3, 0.86, 0x2e2e33, 0.005, 'metal', along='y')


# (Lai and Kroonuaia: heights the game's own, 1 m and a little here, their colours too where they are white)
def lai_rail(k): bars(k, 2.0, 0.96, 0.12, 0.0115, 0x2a2b30, (0.075,)); bar(k, 0, 2.0, -0.024, 0.024, 0.93, 0.99, 0x2a2b30, 0.01, 'metal')
def lai_boards(k): fence(k, 2.0, 1.8, 0.14, 0.13, 0x807464, (0.35, 1.4), post=0.11, postc=0x6f6458, top=[(0, 0.015), (0.5, 0), (1, 0.03)])
def lai_picket(k): fence(k, 1.6, 0.89, 0.13, 0.08, 0xa9a7a2, (0.205, 0.635), 0x8f8d88, tip=0.06, y0=0.04, post=0.07, postc=0x7f7d78, postv=-0.055)
def pickets(k): fence(k, 1.2, 1.0, 0.125, 0.086, W, (0.22, 0.78), 0xeeeeee, tip=0.03, y0=0.03, post=0)
def boards(k): fence(k, 1.2, 0.97, 0.125, 0.117, W, (0.2, 0.75), 0xe8e8e8, y0=0.02, post=0); bar(k, 0, 1.2, -0.008, 0.034, 0.96, 1.0, 0xe4e4e4, 0.006, 'wood')
def irons(k): bars(k, 1.2, 1.0, 0.125, 0.013, W, (0.12, 0.9))


# ------------------------------------------------------------------ Lai's garden walls (street photographs of March 2024)
BRICKS = [0xa8604c, 0xb06a54, 0x9c5848, 0xb87862, 0x94564a, 0xa66a58, 0xb58670]


def brick(k, u0, u1, y0, y1, v0, v1, seed, to='brick', side=1):
    """A brick's face standing out of its joint: the face and its four sides."""
    c = shade(BRICKS[int(rnd(seed, 'b') * len(BRICKS))], 0.86 + 0.24 * rnd(seed, 's')); e = 0.006
    A, B = [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], [(u0 + e, y0 + e), (u1 - e, y0 + e), (u1 - e, y1 - e), (u0 + e, y1 - e)]
    quad(k, to, [(u, v1 * side, y) for u, y in B], c, (0, side, 0))
    for i in (0, 2, 3) if v1 - v0 < 0.02 else (0, 1, 2, 3):
        j = (i + 1) % 4; m = ((A[i][0] + A[j][0]) / 2 - (u0 + u1) / 2, side * 0.6 * (u1 - u0) * 0.1, (A[i][1] + A[j][1]) / 2 - (y0 + y1) / 2)
        quad(k, to, [(A[i][0], v0 * side, A[i][1]), (A[j][0], v0 * side, A[j][1]), (B[j][0], v1 * side, B[j][1]), (B[i][0], v1 * side, B[i][1])], shade(c, 0.8), m)


def courses(k, u0, u1, y0, y1, v, seed, within=None, w=0.25, h=0.075, proud=0.01, bond=True):
    """Courses of bricks in running bond over a plane at v: within(y) -> the ends of a course under an arch."""
    n = round((y1 - y0) / h)
    for r in range(n):
        y = y0 + (y1 - y0) * r / n; e = y + (y1 - y0) / n - 0.012; u = u0 - (w / 2 if bond and r % 2 else 0)
        g0, g1 = within(e) if within else (u0, u1)
        while u < u1 - 0.03:
            a, b = max(u0, g0, u), min(u1, g1, u + w - 0.012); u += w
            if b - a < 0.04: continue
            brick(k, a, b, y, e, v, v + proud, (seed, r, round(u, 2)))


def pier(k, u, W, D, H, seed, cap=0x8d9096):
    """A brick pier W wide and D deep up to H with a sheet-metal pyramid on it; its back plain."""
    v = D / 2
    k.box('brick', u - W / 2 + 0.008, u + W / 2 - 0.008, -v, v - 0.01, -0.4, H, shade(MORTAR, 0.82))
    courses(k, u - W / 2, u + W / 2, 0.02, H, v - 0.01, (seed, 'f'))
    for s in (-1, 1):                                          # (its two flanks: header courses standing out a little)
        for r in range(round(H / 0.15)):
            y = r * 0.15 + 0.02; q = u + s * (W / 2 - 0.008)
            c = shade(BRICKS[int(rnd(seed, r, s) * len(BRICKS))], 0.8 + 0.15 * rnd(seed, r, s, 1))
            quad(k, 'brick', [(q + s * 0.008, -v, y), (q + s * 0.008, v - 0.01, y), (q + s * 0.008, v - 0.01, y + 0.138), (q + s * 0.008, -v, y + 0.138)], c, (s, 0, 0))
    E, F = W / 2 + 0.07, D / 2 + 0.07
    bar(k, u - E, u + E, -F, F, H, H + 0.07, cap, 0.012, 'brick')
    T = [(u - E + 0.03, -F + 0.03), (u + E - 0.03, -F + 0.03), (u + E - 0.03, F - 0.03), (u - E + 0.03, F - 0.03)]
    for i in range(4):
        a, b = T[i], T[(i + 1) % 4]; k.parts['brick'].append(('quads', [[(a[0], a[1], H + 0.07), (b[0], b[1], H + 0.07), (u, 0, H + 0.26)]], shade(cap, 1.06 - 0.04 * i), ((a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2, 0.4)))


def arches(k, seed, L=4.0, H=2.0, T=0.3):
    """A bay of the old garden wall on Lai: field stones and bricks thrown in together, a blind brick arch in each panel, a
    brick pier before it (at u = 0), a grey metal roof."""
    v = T / 2; c0, r0, r1, spring, foot = 2.25, 0.86, 1.06, 0.86, 0.32
    def arch(u, y, r): return abs(u - c0) < r and (y < spring or (u - c0) ** 2 + (y - spring) ** 2 < r * r)
    many = scatter(seed, L, -0.12, H - 0.02, lambda y, q, f: 0.05 + 0.12 * q if q < 0.75 or f < 0.5 else 0)
    ys = [-0.4, 0.0, 0.25, 0.6, 1.0, 1.5, H]
    ground = lambda u, y: shade(mix(0xb9aa9a, 0x7f7f6a, 0.5 * max(0.0, 1 - max(0, y) / 0.5)), 0.84 + 0.1 * rnd(seed, round(u * 2), round(y * 3)))
    for i in range(8):
        a, b = L * i / 8, L * (i + 1) / 8
        for c, d in zip(ys, ys[1:]): quad(k, 'mortar', [(a, v, c), (b, v, c), (b, v, d), (a, v, d)], [ground(a, c), ground(b, c), ground(b, d), ground(a, d)], (0, 1, 0))
    here = []
    for u, y, r, ring in cells(many, L, -0.2, H, 0.03):
        if any(arch(u + a * 0.7, y + b * 0.7, r1 + 0.02) and y + b * 0.7 > foot - 0.05 for a, b in ring + [(0, 0)]) or min(u, L - u) < 0.2: continue
        f = lambda q: rnd(seed, round(u, 2), round(y, 2), q)
        if r < 0.1 and f('br') < 0.75:                       # (a brick laid in to fill between two stones)
            brick(k, u - 0.11, u + 0.11, y - 0.033, y + 0.033, v, v + 0.014, (seed, u, y)); here.append((u, y, r * r, 0xa8604c)); continue
        c = shade(STONES[int(f('c') * len(STONES))], 0.76 + 0.24 * f('k')); stone(k, u, y, r, ring, v, c, seed, 0.03 + 0.08 * r); here.append((u, y, r * r, c))
    # the arch: a ring of bricks on edge standing out, its filling of plain courses lying a little deeper in shade
    n = 15
    for i in range(n):
        a, b = math.pi * (i + 0.06) / n, math.pi * (i + 0.94) / n
        P = [(c0 - r * math.cos(t), v + 0.032, spring + r * math.sin(t)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))]
        c = shade(BRICKS[int(rnd(seed, 'v', i) * len(BRICKS))], 0.9 + 0.2 * rnd(seed, 'w', i))
        quad(k, 'brick', P, c, (0, 1, 0))
        for p, q in ((0, 1), (1, 2), (2, 3), (3, 0)):
            m = ((P[p][0] + P[q][0]) / 2 - sum(x[0] for x in P) / 4, 0, (P[p][2] + P[q][2]) / 2 - sum(x[2] for x in P) / 4)
            quad(k, 'brick', [(P[p][0], v, P[p][2]), (P[q][0], v, P[q][2]), P[q], P[p]], shade(c, 0.76), m)
    for s in (-1, 1): courses(k, min(c0 + s * r0, c0 + s * r1), max(c0 + s * r0, c0 + s * r1), foot, spring, v, (seed, 'j', s), w=0.213, proud=0.03, bond=False)
    courses(k, c0 - r0, c0 + r0, foot, spring + r0, v, (seed, 'in'), within=lambda y: (c0 - math.sqrt(max(0, (r0 - 0.01) ** 2 - max(0, y - spring) ** 2)), c0 + math.sqrt(max(0, (r0 - 0.01) ** 2 - max(0, y - spring) ** 2))), proud=0.008)
    # its back, and the grey sheet roof with its folds
    quad(k, 'mortar', [(0, -v, -0.4), (L, -v, -0.4), (L, -v, H), (0, -v, H)], 0x9d7a6a, (0, -1, 0))
    roof(k, L, T, H, 0x8d9096)
    pier(k, 0.0, 0.5, 0.5, 2.2, seed)
    blind(k, L, v, ys, here, ground, 0.3, 0.12, 0x8d9096, H)
    k.box('far', -0.25, 0.25, -0.25, 0.25, -0.4, 2.3, 0xa06452)


def arch_end(k):
    pier(k, 0.0, 0.5, 0.5, 2.2, 'end'); k.box('far', -0.25, 0.25, -0.25, 0.25, -0.4, 2.3, 0xa06452)


def roof(k, L, T, H, col, h=0.12, over=0.07):
    E = T / 2 + over
    for s in (1, -1):
        quad(k, 'brick', [(0, 0, H + h), (L, 0, H + h), (L, s * E, H + 0.05), (0, s * E, H + 0.05)], shade(col, 1.0 if s > 0 else 0.9), (0, s * 0.3, 1))
        quad(k, 'brick', [(0, s * E, H - 0.01), (L, s * E, H - 0.01), (L, s * E, H + 0.05), (0, s * E, H + 0.05)], shade(col, 0.82), (0, s, 0))
        for i in range(round(L)): bar(k, i + 0.49, i + 0.51, min(0, s * E), max(0, s * E), H + 0.05, H + 0.075, shade(col, 0.95), 0.004, 'brick', along='v')
    quad(k, 'brick', [(0, -E, H - 0.01), (L, -E, H - 0.01), (L, E, H - 0.01), (0, E, H - 0.01)], shade(col, 0.6), (0, 0, -1))


def blind(k, L, v, ys, here, ground, over, h, cap, H):
    """The far form of a wall from the colours of what is laid in it (as wall() has it)."""
    def blend(u, y):
        got = [(c, q / (0.06 + min(abs(u - a), L - abs(u - a)) ** 2 + (y - b) ** 2)) for a, b, q, c in here if min(abs(u - a), L - abs(u - a)) < 0.7 and abs(y - b) < 0.6]
        if not got: return shade(ground(u, y), 0.95)
        w = sum(q for _, q in got); m = 0
        for s in (16, 8, 0): m |= round(sum(((x >> s) & 255) * q for x, q in got) / w) << s
        return mix(ground(u, y), m, 0.55)
    n = round(L / 0.5)
    for i in range(n):
        a, b = L * i / n, L * (i + 1) / n
        for c, d in zip(ys, ys[1:]): quad(k, 'far', [(a, v - 0.012, c), (b, v - 0.012, c), (b, v - 0.012, d), (a, v - 0.012, d)], [blend(a, c), blend(b, c), blend(b, d), blend(a, d)], (0, 1, 0))
    quad(k, 'far', [(0, -v, -0.4), (L, -v, -0.4), (L, -v, H), (0, -v, H)], ground(0.5, 1.0), (0, -1, 0))
    k.box('far', 0, L, -v - over * 0.25, v + over * 0.25, H, H + h - 0.02, cap)


def render(k, seed, L, H, T, base, stain, foot, band, foot_h=0.42):
    """A rendered garden wall: old lime wash worn in clouds (its colours on a grid of corners), its foot flaked off to the stones, a
    paler band under the tiles."""
    v = T / 2; nu, ys = round(L / 0.25), [-0.4, 0.0, 0.2, foot_h, foot_h + 0.06, 0.8, 1.1, 1.45, 1.75, H - 0.26, H - 0.22, H]
    def cloud(u, y, f):                                       # (a smooth noise that goes round at the bay's end)
        g = lambda a, b: rnd('cl', f, int(a) % max(1, round(L * f)), int(b), seed if 0 < int(a) % max(1, round(L * f)) else 's')
        a, b = u * f, y * f + 9; i, j = math.floor(a), math.floor(b); p, q = a - i, b - j; p, q = p * p * (3 - 2 * p), q * q * (3 - 2 * q)
        return (g(i, j) * (1 - p) + g(i + 1, j) * p) * (1 - q) + (g(i, j + 1) * (1 - p) + g(i + 1, j + 1) * p) * q
    def tone(u, y):
        n = 0.6 * cloud(u, y, 0.75) + 0.4 * cloud(u, y, 2)
        if y > H - 0.24: return shade(mix(band, stain, 0.35 * n), 0.96)
        if y < foot_h + 0.03: return shade(mix(foot, 0x7d7a6c, 0.75 * cloud(u, y, 2) * (1.2 - y)), 0.92)
        c = mix(base, stain, max(0.0, min(1.0, (n - 0.45) * 2.2)))
        return shade(c, 0.93 + 0.12 * cloud(u, y, 2))
    lip = lambda i: 0.05 * (cloud(L * i / nu, 3.0, 4) - 0.5) + 0.03 * (cloud(L * i / nu, 5.0, 1) - 0.5)
    def at(i, y): return (y + lip(i) * 2.4) if y in (foot_h, foot_h + 0.06) else y
    def deep(y): return v - 0.02 if y <= foot_h else v
    for i in range(nu):
        a, b = L * i / nu, L * (i + 1) / nu
        for c, d in zip(ys, ys[1:]):
            q = [(a, deep(c), at(i, c)), (b, deep(c), at(i + 1, c)), (b, deep(d), at(i + 1, d)), (a, deep(d), at(i, d))]
            quad(k, 'mortar' if d <= foot_h else 'wall', q, [tone(a, c), tone(b, c), tone(b, d), tone(a, d)], (0, 1, 0))
            if i % 2 == 0 and i + 2 <= nu: quad(k, 'far', [(a, v - 0.012, c), (L * (i + 2) / nu, v - 0.012, c), (L * (i + 2) / nu, v - 0.012, d), (a, v - 0.012, d)], [tone(a, c), tone(L * (i + 2) / nu, c), tone(L * (i + 2) / nu, d), tone(a, d)], (0, 1, 0))
    for j in range(round(L * 2.2)):                           # (the stones the render has come off)
        u, y, r = L * rnd(seed, 'fu', j), 0.05 + 0.26 * rnd(seed, 'fy', j), 0.05 + 0.05 * rnd(seed, 'fr', j)
        if min(u, L - u) < 0.12: continue
        ring = [(math.cos(2 * math.pi * q / 7) * r * (0.9 + 0.3 * rnd(seed, j, q)) * 1.25, math.sin(2 * math.pi * q / 7) * r * (0.8 + 0.2 * rnd(seed, j, q))) for q in range(7)]
        stone(k, u, y, 0.09, ring, v - 0.02, mix(STONES[int(rnd(seed, 'fc', j) * len(STONES))], foot, 0.4), seed, 0.022)
    for p in ('wall', 'far'): quad(k, p, [(0, -v, -0.4), (L, -v, -0.4), (L, -v, H), (0, -v, H)], shade(base, 0.86), (0, -1, 0))


def salmon(k, seed):
    render(k, seed, 4.0, 2.3, 0.3, 0xe4bca8, 0xc8a294, 0xd2ccc0, 0xe4ddd2); tiles(k, 4.0, 0.3, 2.3, 0.12, over=0.06)
    k.box('far', 0, 4.0, -0.2, 0.2, 2.28, 2.36, 0x99614f)


def white_wall(k):
    render(k, 'w', 4.0, 2.2, 0.3, 0xece7de, 0xd2cabd, 0xbdb7ac, 0xf0ece4, 0.3); tiles(k, 4.0, 0.3, 2.2, 0.12, over=0.06)
    k.box('far', 0, 4.0, -0.2, 0.2, 2.18, 2.26, 0x99614f)


def post_cap(k, to, u, w, h, col, cap, r=0.05):
    """A rendered post with a stepped pyramid cap; worn at its foot."""
    e = w / 2
    bar(k, u - e, u + e, -e, e, -0.3, h, col, 0.02, to, along='y')
    bar(k, u - e - 0.012, u + e + 0.012, -e - 0.012, e + 0.012, -0.3, 0.16, shade(col, 0.84), 0.015, to)
    bar(k, u - e - r, u + e + r, -e - r, e + r, h, h + 0.07, cap, 0.02, to)
    T = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; q = e + r - 0.02
    for i in range(4):
        a, b = T[i], T[(i + 1) % 4]; k.parts[to].append(('quads', [[(u + a[0] * q, a[1] * q, h + 0.07), (u + b[0] * q, b[1] * q, h + 0.07), (u, 0, h + 0.17)]], shade(cap, 0.98), (a[0] + b[0], a[1] + b[1], 2)))


def lai_green(k):
    """The green slats between white rendered posts on Lai's right side (a post at u = 0)."""
    fence(k, 2.0, 1.12, 0.098, 0.062, 0x9fb795, (0.3, 0.95), 0x8fa786, y0=0.1, post=0)
    post_cap(k, 'wall', 0.0, 0.26, 1.2, 0xeeeae2, 0xdad5cb)


def lai_green_end(k): post_cap(k, 'wall', 0.0, 0.26, 1.2, 0xeeeae2, 0xdad5cb); far_post(k, 0.26, 1.2, 0xeeeae2, 0xdad5cb)
def far_post(k, w, h, col, cap, r=0.05):
    k.box('far', -w / 2, w / 2, -w / 2, w / 2, -0.3, h, col); k.box('far', -w / 2 - r, w / 2 + r, -w / 2 - r, w / 2 + r, h, h + 0.12, cap)


# (Veski's: brick piers by the iron gate, granite ones on the white rail, white rendered ones between black bars, slim posts of the low rail)
def pier_brick(k): pier(k, 0.0, 0.55, 0.55, 1.95, 'pb', 0x8a8a86); far_post(k, 0.55, 1.95, 0x8c5646, 0x8a8a86, 0.07)
def pier_white(k): post_cap(k, 'wall', 0.0, 0.45, 1.38, 0xece8e2, 0xe0dcd6, 0.05); far_post(k, 0.45, 1.38, 0xece8e2, 0xe0dcd6)
def pier_post(k): post_cap(k, 'wall', 0.0, 0.22, 0.95, 0xe8e6e0, 0xd8d6d0, 0.03); far_post(k, 0.22, 0.95, 0xe8e6e0, 0xd8d6d0, 0.03)
def pier_stone(k):
    y, e = -0.3, 0.225
    for i, h in enumerate((0.62, 0.36, 0.4, 0.37)):
        c = shade((0xaaa49d, 0x9d9994, 0xb2a99f, 0xa29d98)[i], 0.94 + 0.1 * rnd('ps', i)); g = 0.006 * (i % 2)
        bar(k, -e + g, e - g, -e + g, e - g, y + 0.006, y + h - 0.006, c, 0.022, 'stone'); y += h
    k.box('mortar', -e + 0.02, e - 0.02, -e + 0.02, e - 0.02, -0.3, y, 0x6f6a64)
    bar(k, -0.28, 0.28, -0.28, 0.28, y, y + 0.1, 0x827d77, 0.025, 'stone')
    T = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        a, b = T[i], T[(i + 1) % 4]; k.parts['stone'].append(('quads', [[(a[0] * 0.26, a[1] * 0.26, y + 0.1), (b[0] * 0.26, b[1] * 0.26, y + 0.1), (0, 0, y + 0.22)]], 0x8a857f, (a[0] + b[0], a[1] + b[1], 2)))
    far_post(k, 0.45, y, 0x928d87, 0x827d77)


def plinth_rail(k):
    """The railing round Uus Teater: black bars with points on a dressed stone foot (its posts are a unit of their own)."""
    for i in range(2): bar(k, i + 0.006, i + 0.994, -0.175, 0.175, -0.3, 0.4, shade(0x97918a, 0.96 + 0.08 * i), 0.018, 'stone')
    bar(k, 0, 2.0, -0.2, 0.2, 0.4, 0.46, 0xa8a29a, 0.015, 'stone')
    bars(k, 2.0, 1.5, 0.125, 0.012, 0x2a2b30, (0.6, 1.36), y0=0.46, spikes=True, rt=0.018)
    for i in range(16): hoop(k, 0.0625 + i * 0.125, 1.27, 0.05, 0.012, 0x2a2b30, 8)


def stone_post(k):
    k.box('stone', -0.29, 0.29, -0.29, 0.29, -0.3, 0.42, 0xb9b3a7)
    for y in (0.42, 0.82, 1.22): bar(k, -0.25, 0.25, -0.25, 0.25, y + 0.006, y + 0.394, shade(0xc6c0b4, 0.95 + 0.08 * rnd('sp', y)), 0.02, 'stone')
    bar(k, -0.31, 0.31, -0.31, 0.31, 1.62, 1.7, 0xcac4b8, 0.02, 'stone'); bar(k, -0.27, 0.27, -0.27, 0.27, 1.7, 1.76, 0xc2bcb0, 0.02, 'stone')
    turned(k, [(0.1, 1.76), (0.1, 1.8), (0.06, 1.83), (0.13, 1.93), (0.13, 1.98), (0.07, 2.05), (0.0001, 2.08)], 12, 0xbcb6aa, 0.0, 0.0, to='stone')
    far_post(k, 0.5, 1.62, 0xc4beb2, 0xc6c0b4, 0.06); k.box('far', -0.12, 0.12, -0.12, 0.12, 1.74, 2.05, 0xbcb6aa)


# (Baeri: iron bars on a concrete foot, weathered boards; heights of a metre, stretched by the game)
def baer_iron(k): footing(k, 2.0, 0.33, 0.2, 0x8f8b85); bars(k, 2.0, 1.22, 0.125, 0.0125, 0x26252c, (0.42, 1.1), y0=0.33)
def baer_boards(k): fence(k, 2.4, 1.85, 0.15, 0.142, 0x92847a, (0.35, 1.5), post=0.11, y0=0.0, top=[(0, 0.02), (0.6, 0), (1, 0.035)], postc=0x776b62)
def kat_picket(k): fence(k, 2.0, 1.18, 0.125, 0.088, 0xeee6c4, (0.24, 0.95), 0xdcd3ae, tip=0.05, y0=0.05, post=0)
def kat_board(k): fence(k, 2.0, 1.45, 0.14, 0.132, 0xc4843e, (0.3, 1.15), post=0.1, y0=0.03)


# (the small islands before Kroonuaia's zebras: a rubber refuge bolted down in five yellow and black pieces, white studs round its rim)
def isle(k, a=1.258, c=0.74, h=0.135):
    def piece(to, u0, u1, levels, n, col):
        rings = []
        for q, y in levels:
            A, C = a - q, c - q; t0, t1 = math.acos(max(-1.0, u0 / A)), math.acos(min(1.0, u1 / A)); us = [A * math.cos(t0 + (t1 - t0) * i / (n - 1)) for i in range(n)]
            half = [(u, C * math.sqrt(max(0.0, 1 - (u / A) ** 2))) for u in us]
            rings.append([(u, v, y) for u, v in half] + [(u, -v, y) for u, v in reversed(half)])
        m, mid, up = 2 * n, (max(u0, -a) + min(u1, a)) / 2, len(rings) - 1
        for r in range(up):
            for i in range(m):
                j = (i + 1) % m; p = [rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]]
                o = ((p[0][0] + p[1][0]) / 2 - mid, (p[0][1] + p[1][1]) / 2, 0.02 if r else 0.0)
                k.parts[to].append(('quads', [p], shade(col, 0.8) if r == 0 else col, o))
        t = rings[up]
        k.parts[to].append(('quads', [[t[i], t[i + 1], t[m - 2 - i], t[m - 1 - i]] for i in range(n - 1)], shade(col, 1.04), (0, 0, 1)))
    cuts = [-2, -0.755, -0.252, 0.252, 0.755, 2]
    for i in range(5):
        col = 0xe3b63c if i % 2 == 0 else 0x2f2e33
        piece('wall', cuts[i] + 0.006, cuts[i + 1] - 0.006, [(0.0, -0.06), (0.0, 0.022), (0.012, 0.034), (0.09, h - 0.018), (0.12, h - 0.004), (0.15, h)], 9, col)
        piece('far', cuts[i], cuts[i + 1], [(0.0, -0.06), (0.0, 0.03), (0.12, h - 0.006)], 5, col)
    for i in range(12):
        w = 2 * math.pi * (i + 0.5) / 12; u, v = (a - 0.052) * math.cos(w), (c - 0.052) * math.sin(w)
        turned(k, [(0.028, 0.07), (0.028, 0.092), (0.018, 0.1), (0.0001, 0.102)], 8, 0xf4f2ee, u, v, to='wall')
    turned(k, [(0.12, h - 0.01), (0.12, h + 0.012), (0.105, h + 0.018), (0.055, h + 0.02), (0.05, h + 0.09), (0.036, h + 0.095)], 14, 0x6d7078, 0.0, 0.0, to='wall')


WALLP, POSTP, FENCEP, STEEL = ('stone', 'mortar', 'brick', 'wall', 'far'), ('stone', 'mortar', 'brick', 'wall', 'far'), ('wood', 'metal', 'wall', 'stone'), ('metal',)
E, K = (2.10, 0.62), (2.10, 0.62)
UNITS = [
    *[(f'garden{i}', 6.0, lambda k, i=i: wall(k, f'e{i}', 6.0, *E, 'emajoe'), WALLP) for i in range(3)], ('gardenstub', 0, lambda k: stub(k, *E, 'emajoe'), WALLP),
    *[(f'kroon{i}', 6.0, lambda k, i=i: wall(k, f'k{i}', 6.0, *K, 'kroon'), WALLP) for i in range(3)], ('kroonstub', 0, lambda k: stub(k, *K, 'kroon'), WALLP),
    ('low0', 3.0, lambda k: wall(k, 'l0', 3.0, 0.95, 0.45, 'low'), WALLP), ('lowstub', 0, lambda k: stub(k, 0.95, 0.45, 'low'), WALLP),
    ('beam', 1.0, beam, STEEL), ('beamjoint', 0, beam_joint, STEEL), ('beampost', 0, beam_post, STEEL), ('beamend', 0, beam_end, STEEL),
    *[(f'arch{i}', 4.0, lambda k, i=i: arches(k, f'a{i}'), WALLP) for i in range(2)], ('archend', 0, arch_end, WALLP),
    *[(f'salmon{i}', 4.0, lambda k, i=i: salmon(k, f's{i}'), WALLP) for i in range(3)], ('whiteWall', 4.0, white_wall, WALLP),
    ('whiteBase', 2.0, white_base, FENCEP), ('whiteRail', 2.0, white_rail, FENCEP), ('iron', 2.4, iron, FENCEP), ('cream', 2.0, cream, FENCEP), ('green', 1.5, green, FENCEP),
    ('dark', 2.0, dark, FENCEP), ('wave', 2.4, wave, FENCEP), ('greenBoard', 2.0, green_board, FENCEP), ('holes', 2.4, holes, FENCEP), ('board', 2.0, board, FENCEP),
    ('grey', 2.0, grey, FENCEP), ('solid', 2.0, solid, FENCEP), ('black', 2.2, black, FENCEP), ('rail', 2.0, low_rail, FENCEP),
    ('laiRail', 2.0, lai_rail, FENCEP), ('laiGreen', 2.0, lai_green, FENCEP), ('laiGreenEnd', 0, lai_green_end, POSTP), ('plinthRail', 2.0, plinth_rail, FENCEP), ('stonePost', 0, stone_post, POSTP), ('pierBrick', 0, pier_brick, POSTP), ('pierStone', 0, pier_stone, POSTP), ('pierWhite', 0, pier_white, POSTP), ('pierPost', 0, pier_post, POSTP), ('laiBoards', 2.0, lai_boards, FENCEP), ('laiPicket', 1.6, lai_picket, FENCEP),
    ('baerIron', 2.0, baer_iron, FENCEP), ('baerBoards', 2.4, baer_boards, FENCEP), ('katPicket', 2.0, kat_picket, FENCEP), ('katBoard', 2.0, kat_board, FENCEP),
    ('pickets', 1.2, pickets, FENCEP), ('boards', 1.2, boards, FENCEP), ('irons', 1.2, irons, FENCEP), ('isle', 0, isle, POSTP),
]

if __name__ == '__main__':
    S.main([(name, L, fn, pieces) for name, L, fn, pieces in UNITS], 'rows')      # (a unit's `kinds` in the file: its length)
