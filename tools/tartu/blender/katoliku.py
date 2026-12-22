"""The Catholic church at Veski 3 in Blender, for the page with TOOME_PREVIEW alone (?city=tartu&fin=1), set down by
src/world/tartu/landmarks.js (Martin, 22 Dec 2026: "review all the elements that have been created by hand earlier, and use
blender to convert these ... start with the toomemägi lap").

    /path/to/python-with-bpy tools/tartu/blender/katoliku.py [--samples 48] [--only spire]

Measured: every height and the plan from the Land Board's low laser flight of 2024 (sheet 474658: eaves 12.1 m over the
ground, ridge 20.65, the tower's walls 25.3, its cross 49.8), what stands where from its slanted air photos of 2022 and 2024
and street photographs from Veski of 2017 and 2018. The front to the corner, which none of those shows near, after Martin's
street views as src/world/katoliku2.js describes them.

Frame: a from the tower's front along the ridge, b across it to the right (to Veski); in the kit's (u, v) that is u = b,
v = -a, so a front is seen from the street before it. y 0 at world 29.0.
"""
import math

import street as S
from street import pipe, shade, turned

from landmarks import PIECES, Face, bar_on, mix, mould, pierced, quad, rnd

BR, BRD, PLINTH, CREAM = 0xb87560, 0x985c4a, 0x9c958e, 0xd8c594
METAL, ROOF, BOARD, GOLD = 0xc3cbd3, 0xa9b4be, 0x84473a, 0xd9b45c
HT, HN = 2.95, 5.95                                              # half the tower's and the nave's width
T1, A0, A1, EV, RG = 5.9, 4.9, 26.4, 12.1, 20.65                 # the tower's back, the nave's front and where the apse begins, eaves, ridge
SL = (RG - EV) / (HN + 0.45)                                     # (the roof's fall a metre)
P = lambda a, b: (b, -a)
GROUND = [(-16, 0.3), (0, 0.28), (10, -0.03), (20, -0.27), (34, -0.48)]


# ------------------------------------------------------------------ gothic kit
def lance(c, y, r, t=0.0, n=5):
    """A pointed arch's outline, left to right: each side drawn round the other's foot; t further out, round the same middles."""
    R = 2 * r + t; m = math.acos(r / R)
    L = [(c + r - R * math.cos(m * i / n), y + R * math.sin(m * i / n)) for i in range(n + 1)]
    return L + [(2 * c - x, q) for x, q in reversed(L[:-1])]


tip = lambda r, t=0.0: math.sqrt((2 * r + t) ** 2 - r * r)


def hoop(k, f, c, lo, sp, r, t0, t1, d0, d1, col, to='brick', n=5, inside=False, outside=True):
    """A band round a pointed opening, from t0 to t1 past its half width r, its face at d1; its outer side down to d0, and
    its inner one if asked."""
    A = [(c - r - t0, lo), *lance(c, sp, r, t0, n), (c + r + t0, lo)]; B = [(c - r - t1, lo), *lance(c, sp, r, t1, n), (c + r + t1, lo)]
    for (p, q), (g, h) in zip(zip(A, A[1:]), zip(B, B[1:])):
        f.quad(k, to, [(p[0], d1, p[1]), (q[0], d1, q[1]), (h[0], d1, h[1]), (g[0], d1, g[1])], col)
        m = ((g[0] + h[0]) / 2 - c, 0, max(0.0, (g[1] + h[1]) / 2 - sp))
        if outside: f.quad(k, to, [(g[0], d0, g[1]), (h[0], d0, h[1]), (h[0], d1, h[1]), (g[0], d1, g[1])], shade(col, 0.95), m)
        if inside: f.quad(k, to, [(p[0], d0, p[1]), (q[0], d0, q[1]), (q[0], d1, q[1]), (p[0], d1, p[1])], shade(col, 0.93), (-m[0], 0, -m[2]))


def side_of(k, f, c, lo, sp, r, t, d0, d1, col, to='brick', n=5):
    """An opening's own depth, all round it."""
    A = [(c - r - t, lo), *lance(c, sp, r, t, n), (c + r + t, lo)]
    for p, q in zip(A, A[1:]): f.quad(k, to, [(p[0], d0, p[1]), (q[0], d0, q[1]), (q[0], d1, q[1]), (p[0], d1, p[1])], shade(col, 0.93), (c - (p[0] + q[0]) / 2, 0, -max(0.0, (p[1] + q[1]) / 2 - sp)))


def filled(k, f, c, lo, sp, r, t, d, to, col, n=5):
    """A pointed opening's face: its straight part and its head."""
    f.rect(k, to, c - r - t, c + r + t, lo, sp, d, col)
    k.parts[to].append(('quads', [[f.at(x, d, y) for x, y in lance(c, sp, r, t, n)]], col, f.out(0, 1, 0)))


def disc(k, f, c, y, r, d, to, col, n=12): k.parts[to].append(('quads', [[f.at(c + r * math.cos(2 * math.pi * i / n), d, y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]], col, f.out(0, 1, 0)))


def wheel(k, f, c, y, r0, r1, d0, d1, col, to='wall', n=12, inside=True):
    """A flat ring on a wall."""
    p = lambda r, i, d: (c + r * math.cos(2 * math.pi * i / n), d, y + r * math.sin(2 * math.pi * i / n))
    for i in range(n):
        o = (math.cos(2 * math.pi * (i + .5) / n), 0, math.sin(2 * math.pi * (i + .5) / n))
        f.quad(k, to, [p(r0, i, d1), p(r1, i, d1), p(r1, i + 1, d1), p(r0, i + 1, d1)], col)
        if inside: f.quad(k, to, [p(r0, i, d0), p(r0, i + 1, d0), p(r0, i + 1, d1), p(r0, i, d1)], shade(col, 0.92), (-o[0], 0, -o[2]))
        else: f.quad(k, to, [p(r1, i, d0), p(r1, i + 1, d0), p(r1, i + 1, d1), p(r1, i, d1)], shade(col, 0.95), o)


STAIN = (0x6d5b8e, 0x8a5566, 0xb58a63, 0x55688f, 0x7e6a94, 0xa87a5c, 0x5e7d8c, 0x94606a)


def stained(k, f, a, b, ys, d, seed, lit):
    """Leaded lights: panes of quiet colours, lit from inside or mirroring the evening."""
    for j, (c, e) in enumerate(zip(ys, ys[1:])):
        for i in (0, 1):
            m = a + (b - a) * i / 2
            q = STAIN[int(rnd(seed, i, j, round(a, 1)) * len(STAIN))]
            f.rect(k, 'lit' if lit else 'glass', m, m + (b - a) / 2, c, e, d, shade(mix(q, 0xf0c08c, 0.66), 0.78 + 0.27 * rnd(seed, i, j)) if lit else shade(mix(q, 0x39435f, 0.62), 0.8 + 0.3 * rnd(seed, i, j)))


def sill(k, f, s0, s1, y, g, d, out=0.12):
    """A window's sloping sill of sheet metal and its nose."""
    f.quad(k, 'wall', [(s0, d + out, y - 0.14), (s1, d + out, y - 0.14), (s1, g, y + 0.02), (s0, g, y + 0.02)], METAL, (0, 0.4, 1))
    f.rect(k, 'wall', s0, s1, y - 0.2, y - 0.14, d + out, shade(METAL, 0.9))
    f.quad(k, 'wall', [(s0, d, y - 0.2), (s1, d, y - 0.2), (s1, d + out, y - 0.2), (s0, d + out, y - 0.2)], BRD, (0, 0, -1))


def big_window(k, f, c, lo, sp, r, seed, lit):
    """A nave window: two brick orders stepping in, two lancets under a rose, frames of cream stone, leaded lights."""
    g = -0.36
    hoop(k, f, c, lo - 0.1, sp, r, 0.0, 0.26, 0.0, 0.035, shade(BRD, 1.05), outside=True)
    side_of(k, f, c, lo, sp, r, 0.0, -0.17, 0.035, BR); hoop(k, f, c, lo, sp, r, -0.15, 0.0, -0.17, -0.17, BRD, outside=False); side_of(k, f, c, lo, sp, r, -0.15, g, -0.17, BR)
    sill(k, f, c - r - 0.28, c + r + 0.28, lo, g, 0.0)
    ri = r - 0.15; h, ry, rr = (ri - 0.1) / 2, sp + 0.8, 0.5
    # the brick between the lights, and what shows in the corners round the rose
    filled(k, f, c, lo, sp, r, -0.15, g, 'brick', shade(BRD, 0.8))
    for x in (c - 0.1 - h, c + 0.1 + h):
        s2 = sp - 0.42; n = 5; ys = [lo + (s2 - lo) * j / n for j in range(n + 1)]
        stained(k, f, x - h, x + h, ys, g + 0.02, (seed, x > c), lit)
        k.parts['lit' if lit else 'glass'].append(('quads', [[f.at(p, g + 0.02, q) for p, q in lance(x, s2, h, 0, 4)]], shade(0xd9a878, 0.95) if lit else 0x45496a, f.out(0, 1, 0)))
        hoop(k, f, x, lo, s2, h, -0.065, 0.0, g + 0.02, g + 0.1, CREAM, 'wall', 4, inside=True, outside=False)
        hoop(k, f, x, lo, s2, h, 0.0, 0.095, g + 0.02, g + 0.12, BRD, 'brick', 4, outside=False)
        f.rect(k, 'wall', x - 0.014, x + 0.014, lo, s2 + h * 0.9, g + 0.06, CREAM)
        for y in ys[1:-1]: f.rect(k, 'wall', x - h + 0.05, x + h - 0.05, y - 0.02, y + 0.02, g + 0.062, CREAM)
    disc(k, f, c, ry, rr, g + 0.03, 'lit' if lit else 'glass', 0xc98f78 if lit else 0x4d4a6b)
    wheel(k, f, c, ry, rr - 0.07, rr, g + 0.03, g + 0.12, CREAM); wheel(k, f, c, ry, rr, rr + 0.1, g, g + 0.14, BRD, 'brick', inside=False)
    for i in range(6):
        t = math.pi * i / 3 + math.pi / 6; q = (math.cos(t), math.sin(t)); e = (-q[1] * 0.022, q[0] * 0.022)
        f.quad(k, 'wall', [(c + q[0] * a + e[0] * s, g + 0.08, ry + q[1] * a + e[1] * s) for a, s in ((0.1, -1), (rr - 0.05, -1), (rr - 0.05, 1), (0.1, 1))], CREAM)
    wheel(k, f, c, ry, 0.07, 0.13, g + 0.03, g + 0.085, CREAM, n=8, inside=False)


def lancet(k, f, c, lo, sp, r, seed, lit=False, louvre=False, deep=0.24, rows=4):
    """A narrow pointed window in a brick reveal, or a sound opening with its boards."""
    g = -deep
    hoop(k, f, c, lo - 0.1, sp, r, 0.0, 0.17, 0.0, 0.03, shade(BRD, 1.05), n=4)
    side_of(k, f, c, lo, sp, r, 0.0, g, 0.03, BR, n=4)
    sill(k, f, c - r - 0.12, c + r + 0.12, lo, g, 0.0, 0.08)
    if louvre:
        filled(k, f, c, lo, sp, r, 0.0, g, 'wall', 0x241f22, 4)
        top = sp + tip(r); n = round((top - lo) / 0.32)
        for i in range(n):
            y = lo + 0.05 + (top - lo) * i / n
            w = r if y < sp else max(0.0, math.sqrt(max(0.0, 4 * r * r - (y + 0.12 - sp) ** 2)) - r)
            if w < 0.09: continue
            f.quad(k, 'wall', [(c - w, -0.08, y), (c + w, -0.08, y), (c + w, g + 0.02, y + 0.2), (c - w, g + 0.02, y + 0.2)], shade(0x6a5148, 0.88 + 0.22 * rnd(seed, i)), (0, 1, 1))
        return
    stained(k, f, c - r, c + r, [lo + (sp - lo) * j / rows for j in range(rows + 1)], g, seed, lit)
    k.parts['lit' if lit else 'glass'].append(('quads', [[f.at(p, g, q) for p, q in lance(c, sp, r, 0, 4)]], 0xd9a878 if lit else 0x45496a, f.out(0, 1, 0)))
    hoop(k, f, c, lo, sp, r, -0.06, 0.0, g, g + 0.07, CREAM, 'wall', 4, inside=True, outside=False)
    f.rect(k, 'wall', c - 0.012, c + 0.012, lo, sp + tip(r) - 0.08, g + 0.035, CREAM)
    for j in range(1, rows + 1): y = lo + (sp - lo) * j / rows; f.rect(k, 'wall', c - r + 0.04, c + r - 0.04, y - 0.018, y + 0.018, g + 0.037, CREAM)


def buttress(k, f, c, w, y0, prof):
    """A stepped buttress on a wall: prof (depth, the height it goes to, the height its metal weathering ends at against
    what stands behind it)."""
    yb = y0
    for i, (d, yt, yc) in enumerate(prof):
        dn = prof[i + 1][0] if i + 1 < len(prof) else 0.0
        t = 0.93 + 0.12 * rnd('bt', round(c, 1), i, f.p[0])
        ys = [yb, yt] if yt - yb < 2.6 else [yb, yb + 0.5, (yb + yt) / 2, yt - 0.4, yt]
        for a, b in zip(ys, ys[1:]):
            f.rect(k, 'brick', c - w / 2, c + w / 2, a, b, d, shade(BR, t))
            for e in (-1, 1): f.quad(k, 'brick', [(c + e * w / 2, 0, a), (c + e * w / 2, d, a), (c + e * w / 2, d, b), (c + e * w / 2, 0, b)], shade(BR, t * 0.98), (e, 0, 0))
        for e in (-1, 1): f.quad(k, 'brick', [(c + e * w / 2, 0, yt), (c + e * w / 2, d, yt), (c + e * w / 2, dn, yc), (c + e * w / 2, 0, yc)], shade(BR, t * 0.98), (e, 0, 0))
        h, o = w / 2 + 0.06, 0.09
        f.quad(k, 'wall', [(c - h, d + o, yt - 0.03), (c + h, d + o, yt - 0.03), (c + h, dn, yc + 0.03), (c - h, dn, yc + 0.03)], shade(METAL, 0.97 + 0.08 * rnd('bc', c, i)), (0, yc - yt, d - dn + 0.1))
        f.rect(k, 'wall', c - h, c + h, yt - 0.1, yt - 0.03, d + o, shade(METAL, 0.85))
        for e in (-1, 1): f.quad(k, 'wall', [(c + e * h, d + o, yt - 0.1), (c + e * h, d + o, yt - 0.03), (c + e * h, dn, yc + 0.03), (c + e * h, dn, yc - 0.06)], shade(METAL, 0.85), (e, 0, 0))
        yb = yc if dn else yt


def frieze(k, f, s0, s1, y0, y1, pitch=0.42):
    """The corbel table under the eaves: a row of little brackets carrying a band, the wall between them in their shade."""
    m = y0 + (y1 - y0) * 0.5
    f.rect(k, 'brick', s0, s1, y0, m, 0.006, shade(BRD, 0.72))
    n = max(1, round((s1 - s0) / pitch))
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n; w = 0.085
        f.rect(k, 'brick', s - w, s + w, y0 + 0.08, m, 0.12, BR); f.quad(k, 'brick', [(s - w, 0, y0), (s + w, 0, y0), (s + w, 0.12, y0 + 0.08), (s - w, 0.12, y0 + 0.08)], shade(BR, 0.8), (0, 0.5, -1))
        for e in (-1, 1): f.quad(k, 'brick', [(s + e * w, 0, y0), (s + e * w, 0.12, y0 + 0.08), (s + e * w, 0.12, m), (s + e * w, 0, m)], shade(BR, 0.9), (e, 0, 0))
    f.quad(k, 'brick', [(s0, 0, m), (s1, 0, m), (s1, 0.14, m), (s0, 0.14, m)], shade(BR, 0.78), (0, 0, -1))
    f.rect(k, 'brick', s0, s1, m, y1, 0.14, BR)
    n = max(1, round((s1 - s0) / 0.2))
    for i in range(0, n, 2): f.rect(k, 'brick', s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, m + (y1 - m) * 0.35, m + (y1 - m) * 0.65, 0.145, shade(BRD, 0.75))      # (the row of bricks set on edge in it)


def ledge(k, path, y, closed=False, out=0.12, h=0.26):
    """A string course with a sloping metal top that ends at y against the wall."""
    mould(k, path, [(0, y - h - 0.14), (out * 0.6, y - h - 0.08), (out, y - h), (out, y - h + 0.06)], BRD, closed, 'brick')
    mould(k, path, [(out + 0.035, y - h + 0.02), (out + 0.035, y - h + 0.08), (0, y)], METAL, closed)


def foot(k, path, closed=False):
    """The plinth of cut stone and its bevelled head."""
    mould(k, path, [(0.12, -1.4), (0.12, 0.2), (0.12, 0.62), (0, 0.74)], PLINTH, closed, 'stone', 1.6, 0.16)


def boxed(u0, u1, v0, v1, y0, y1):
    """A block that only throws shade while the corners' shade is baked (`k.floor`)."""
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return [[(*c[i], y0), (*c[(i + 1) % 4], y0), (*c[(i + 1) % 4], y1), (*c[i], y1)] for i in range(4)] + [[(*q, y1) for q in c]]


def ground():
    return [[(-30, -a, g), (30, -a, g), (30, -b, h), (-30, -b, h)] for (a, g), (b, h) in zip(GROUND, GROUND[1:])]


def cross(k, x, v, y, h, col, w=0.05):
    """A cross that looks to the front, its arms' ends a little broader."""
    f = Face((x - 1, v), (x + 1, v)); t = h * 0.3
    for s0, s1, a, b in ((1 - w, 1 + w, y, y + h), (1 - t, 1 + t, y + h * 0.6 - w, y + h * 0.6 + w), *((1 + e * t - w * 1.6, 1 + e * t + w * 1.6, y + h * 0.6 - w * 2, y + h * 0.6 + w * 2) for e in (-1, 1)), (1 - w * 2, 1 + w * 2, y + h - w * 2, y + h + w)):
        for e in (-1, 1): quad(k, 'wall', [f.at(s0, e * w, a), f.at(s1, e * w, a), f.at(s1, e * w, b), f.at(s0, e * w, b)], col, f.out(0, e, 0))
        for s, e in ((s0, -1), (s1, 1)): quad(k, 'wall', [f.at(s, -w, a), f.at(s, w, a), f.at(s, w, b), f.at(s, -w, b)], shade(col, 0.85), f.out(e, 0, 0))
        for q, e in ((a, -1), (b, 1)): quad(k, 'wall', [f.at(s0, -w, q), f.at(s1, -w, q), f.at(s1, w, q), f.at(s0, w, q)], shade(col, 0.95), (0, 0, e))


# ------------------------------------------------------------------ the tower
def square(h): return [P(T1 / 2 - h, -h), P(T1 / 2 - h, h), P(T1 / 2 + h, h), P(T1 / 2 + h, -h)]
def sides(h): q = square(h); return [Face(q[i], q[(i + 1) % 4]) for i in range(4)]        # front, right (to Veski), back, left


TBUT = [(1.55, 4.2, 4.5), (1.22, 11.5, 12.1), (0.86, 15.8, 16.4), (0.5, 20.6, 21.1), (0.34, 23.2, 23.7)]


def ch_tower(k):
    """The tower's three storeys between their stepped corner buttresses, the portal under its gable, and the stair's
    many-sided turret in the corner to the nave."""
    k.at, k.low = (0.0, 12.0, -T1 / 2), -0.9
    k.floor = ground() + boxed(-HN, HN, -A1, -A0 - 0.05, -1, EV + 1.2) + boxed(-3.4, 3.4, -20, -A0 - 0.05, EV, 17.4)
    F = sides(HT); f, c = F[0], HT
    # its faces: a storey at a time
    for i, f in enumerate(F):
        low = 12.1 if i == 2 else -1.0
        if i == 0:
            pierced(k, f, 0, f.len, -1.0, 4.4, 0, BR, [(c, 0.35, 2.75, 1.5)], more=(0.8,), tone=0.09, seed='tw0', to='brick', trim=0.26, head=lance)
            w = [(c - 0.62, 7.75, 9.9, 0.36), (c + 0.62, 7.75, 9.9, 0.36)]
        else: w = [(c - 0.7, 6.4, 9.2, 0.36)] if i == 3 else []
        if i in (1, 3): pierced(k, f, 0, f.len, -1.0, 4.4, 0, BR, [], more=(0.8,), tone=0.09, seed=('tw1', i), to='brick')
        if i != 2:
            pierced(k, f, 0, f.len, 4.4, 12.1, 0, BR, w, more=(7.0, 9.6), tone=0.09, seed=('tw2', i), to='brick', trim=0.17, pad=0.16, head=lance)
            for j, q in enumerate(w): lancet(k, f, *q, ('tl', i, j), lit=True)
        # the middle storey, its round window in rings of brick
        pierced(k, f, 0, f.len, 12.1, 16.4, 0, BR, [], more=(13.2, 15.2), tone=0.09, seed=('tw3', i), to='brick')
        if i != 2:
            y = 14.15
            wheel(k, f, c, y, 0.86, 1.12, 0, 0.05, shade(BRD, 1.05), 'brick', 16, False); wheel(k, f, c, y, 0.7, 0.88, 0.0, 0.04, BR, 'brick', 16)
            disc(k, f, c, y, 0.72, 0.012, 'glass', 0x4a4a68, 16); wheel(k, f, c, y, 0.6, 0.71, 0.012, 0.045, CREAM, n=16)
            for j in range(6):
                t = math.pi * j / 3; q = (math.cos(t), math.sin(t)); e = (-q[1] * 0.026, q[0] * 0.026)
                f.quad(k, 'wall', [(c + q[0] * a + e[0] * s, 0.03, y + q[1] * a + e[1] * s) for a, s in ((0.12, -1), (0.62, -1), (0.62, 1), (0.12, 1))], CREAM)
            wheel(k, f, c, y, 0.09, 0.16, 0.012, 0.035, CREAM, n=8, inside=False)
        # the bell storey: a pair of tall sound openings a side
        w = [(c - 0.78, 17.5, 21.0, 0.46), (c + 0.78, 17.5, 21.0, 0.46)]
        pierced(k, f, 0, f.len, 16.4, 23.7, 0, BR, w, more=(17.0, 19.4), tone=0.09, seed=('tw4', i), to='brick', trim=0.17, pad=0.16, head=lance)
        for j, q in enumerate(w): lancet(k, f, *q, ('tb', i, j), louvre=True, deep=0.34)
        f.rect(k, 'brick', 0, f.len, 23.7, 25.1, 0.0, BR); frieze(k, f, 0.0, f.len, 23.75, 24.75)
        # corner buttresses, two at each corner; the back pair's from the nave's roof up
        for s in (0.46, f.len - 0.46):
            back = i == 2 or (i == 1 and s > 3) or (i == 3 and s < 3)
            if not back: buttress(k, f, s, 0.86, -1.0, TBUT)
            elif i != 2: buttress(k, f, s, 0.86, 14.2, TBUT[2:])
            else: buttress(k, f, s, 0.86, 16.0, TBUT[3:])
    q = square(HT)
    foot(k, [P(A0, -HT), q[0], q[1], P(2.1, HT)])
    ledge(k, [P(A0, -HT), q[0], P(0, -2.05)], 4.5); ledge(k, [P(0, 2.05), q[1], P(2.1, HT)], 4.5); ledge(k, [P(A0, -HT), q[0], q[1], P(2.1, HT)], 12.25); ledge(k, q, 16.55, True)
    mould(k, q, [(0.14, 24.75), (0.2, 24.8), (0.2, 24.95), (0.27, 25.0), (0.27, 25.12)], shade(BR, 0.95), True, 'brick')
    # the portal: three orders stepping in to the oak door, its light over it, under a steep gable with a metal coping
    f = F[0]; lo, sp = -0.2, 2.75
    hoop(k, f, c, lo, sp, 1.5, 0.0, 0.24, 0, 0.05, shade(BRD, 1.05)); t = 0.0
    for d0, d1 in ((-0.2, 0.05), (-0.4, -0.2), (-0.6, -0.4)):
        side_of(k, f, c, lo, sp, 1.5, t, d0, d1, BR); hoop(k, f, c, lo, sp, 1.5, t - 0.22, t, d0, d0, (BRD, BR, BRD)[round(-t / 0.22)], outside=False); t -= 0.22
    side_of(k, f, c, lo, sp, 1.5, t, -0.72, -0.6, BRD)
    w = 1.5 + t; oak = 0x6b4330
    f.rect(k, 'wall', c - w, c + w, lo, sp + 0.08, -0.72, shade(oak, 0.7))
    for e in (-1, 1):
        for j, (y0, y1) in enumerate(((0.42, 1.15), (1.27, 2.0), (2.12, 2.68))):
            s0, s1 = sorted((c + e * 0.07, c + e * (w - 0.08))); f.block(k, 'wall', s0, s1, -0.72, -0.66, y0, y1, shade(oak, 0.95 + 0.12 * rnd('od', e, j)), 0.03)
        for y in (0.8, 2.35):
            s0, s1 = sorted((c + e * 0.1, c + e * (w - 0.1))); f.rect(k, 'wall', s0, s1, y - 0.03, y + 0.03, -0.652, 0x2c2a2e)
        pipe(k, [f.at(c + e * 0.13, -0.66, 1.42), f.at(c + e * 0.13, -0.6, 1.45), f.at(c + e * 0.13, -0.6, 1.72), f.at(c + e * 0.13, -0.66, 1.75)], 0.016, 5, 0xb99a58, 'wall')
    k.parts['lit'].append(('quads', [[f.at(x, -0.7, y) for x, y in lance(c, sp + 0.1, 1.5, t)]], 0xe2ad78, f.out(0, 1, 0)))
    hoop(k, f, c, sp + 0.08, sp + 0.1, 1.5, t - 0.07, t, -0.7, -0.64, CREAM, 'wall', inside=True, outside=False); bar_on(k, f, c - w, c + w, sp + 0.04, sp + 0.13, -0.72, -0.62, CREAM)
    for x in (-0.28, 0.0, 0.28): f.rect(k, 'wall', c + x - 0.018, c + x + 0.018, sp + 0.1, sp + 0.1 + math.sqrt(max(0, (3.0 + t) ** 2 - (1.5 + abs(x)) ** 2)) - 0.05, -0.655, CREAM)
    G, GY, HW, D = [(c - 2.0, 3.55), (c, 7.3), (c + 2.0, 3.55)], 7.3, 2.0, 0.42
    A = lance(c, sp, 1.5, 0.24); edge = lambda x: GY - abs(x - c) * (GY - 3.55) / HW                           # (its face, from the arch up to its slopes)
    pts = [p for p in A if p[1] > 3.0]
    for p, r in zip(A, A[1:]):
        y0, y1 = max(p[1], 3.2), max(r[1], 3.2)
        if min(edge(p[0]), edge(r[0])) > 3.2: f.quad(k, 'brick', [(p[0], D, y0), (r[0], D, y1), (r[0], D, max(edge(r[0]), y1)), (p[0], D, max(edge(p[0]), y0))], shade(BR, 0.97))
    for p, r in zip(A, A[1:]): f.quad(k, 'brick', [(p[0], 0.0, p[1]), (r[0], 0.0, r[1]), (r[0], D, r[1]), (p[0], D, p[1])], shade(BR, 0.85), (c - (p[0] + r[0]) / 2, 0, -1))
    for e in (-1, 1):
        x0, x1 = c + e * HW, c + e * (1.5 + 0.24)
        f.quad(k, 'brick', [(x0, D, 0.0), (x1, D, 0.0), (x1, D, 3.2), (x0, D, 3.55)], BR); f.quad(k, 'brick', [(x0, 0, 0.0), (x0, D, 0.0), (x0, D, 3.55), (x0, 0, 3.55)], BR, (e, 0, 0)); f.quad(k, 'brick', [(x1, 0, 0.0), (x1, D, 0.0), (x1, D, 3.2), (x1, 0, 3.2)], shade(BR, 0.9), (-e, 0, 0))
        f.quad(k, 'brick', [(x0, D, 3.55), (x1, D, 3.2), (x1, D, edge(x1)), (x0, D, 3.55)][:3], BR)
        L = math.hypot(HW, GY - 3.55); n = (e * (GY - 3.55) / L, HW / L); o = 0.13
        a, b = (x0 + e * 0.12, 3.55 - 0.22), (c, GY); a2, b2 = (a[0] + n[0] * o, a[1] + n[1] * o), (c, GY + o / n[1])
        f.quad(k, 'wall', [(a[0], D + 0.07, a[1]), (b[0], D + 0.07, b[1]), (b2[0], D + 0.07, b2[1]), (a2[0], D + 0.07, a2[1])], shade(METAL, 0.92))
        f.quad(k, 'wall', [(a2[0], -0.02, a2[1]), (b2[0], -0.02, b2[1]), (b2[0], D + 0.07, b2[1]), (a2[0], D + 0.07, a2[1])], METAL, (n[0], 0, n[1]))
        f.quad(k, 'wall', [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], D + 0.07, b[1]), (a[0], D + 0.07, a[1])], shade(METAL, 0.7), (-n[0], 0, -n[1]))
    wheel(k, f, c, 6.05, 0.2, 0.32, D, D + 0.04, BRD, 'brick', 10, False); disc(k, f, c, 6.05, 0.21, D + 0.004, 'brick', shade(BRD, 0.55), 10)
    cross(k, 0, D - 0.12, 7.42, 0.62, shade(PLINTH, 1.25), 0.04)
    for i in range(2): f.block(k, 'stone', c - 1.75, c + 1.75, -0.7, 0.55 - 0.32 * i, -0.3 + 0.0 * i, 0.12 + 0.13 * i, shade(PLINTH, 1.05), 0.02)
    # the stair turret in the corner to the nave: three faces, a narrow window in each under the frieze, a many-sided cap
    pts = [P(2.1, HT), P(2.1, 4.35), P(3.35, 6.05), P(A0 + 0.1, 6.05)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        f = Face(p, q); m = f.len / 2; r = 0.3 if i == 1 else 0.2
        w = [(m, 8.75, 10.05, r)] + ([(m, 5.5, 6.5, 0.24)] if i == 1 else [])
        pierced(k, f, 0, f.len, -1.0, 8.4, 0, BR, w[1:], more=(0.8, 4.4), tone=0.09, seed=('tt', i), to='brick', trim=0.17, pad=0.05, head=lance)
        pierced(k, f, 0, f.len, 8.4, 11.05, 0, BR, w[:1], tone=0.09, seed=('tu', i), to='brick', trim=0.17, pad=0.05, head=lance)
        for j, v in enumerate(w): lancet(k, f, *v, ('ts', i, j), lit=j == 0, deep=0.2, rows=3)
        f.rect(k, 'brick', 0, f.len, 11.05, 12.0, 0, BR); frieze(k, f, 0, f.len, 11.05, 11.9)
    foot(k, pts); ledge(k, pts, 4.5); mould(k, pts, [(0, 8.22), (0.07, 8.28), (0.07, 8.36), (0, 8.42)], BRD, False, 'brick')
    mould(k, pts, [(0.14, 11.9), (0.32, 11.95), (0.32, 12.03)], shade(METAL, 0.9))
    top = (3.5, -(A0 + 0.05), 17.0); O = [P(1.78, HT), P(1.78, 4.5), P(3.2, 6.37), P(A0 + 0.1, 6.37)]
    for i, (p, q) in enumerate(zip(O, O[1:])):
        for j in range(2):
            a, b = (p[0] + (q[0] - p[0]) * j / 2, p[1] + (q[1] - p[1]) * j / 2), (p[0] + (q[0] - p[0]) * (j + 1) / 2, p[1] + (q[1] - p[1]) * (j + 1) / 2)
            at = lambda z, t: (z[0] + (top[0] - z[0]) * t, z[1] + (top[1] - z[1]) * t, 12.02 + (top[2] - 12.02) * t)
            o = (a[0] + b[0] - 2 * top[0], a[1] + b[1] - 2 * top[1], 2.0); col = shade(METAL, 0.9 + 0.14 * rnd('tc', i, j))
            quad(k, 'wall', [at(a, 0), at(b, 0), at(b, .5), at(a, .5)], col, o); k.parts['wall'].append(('quads', [[at(a, .5), at(b, .5), at(a, 1)]], shade(col, 1.03), o))
    for z in O[1:3]: pipe(k, [(z[0], z[1], 12.09), (z[0] + (top[0] - z[0]) * .97, z[1] + (top[1] - z[1]) * .97, 16.94)], 0.04, 5, shade(METAL, 1.05), 'wall')


def ch_spire(k):
    """The eight-sided spire in sheet metal with its collar, a gabled dormer on each side, four thin pinnacles, ball and cross."""
    m = T1 / 2
    k.at, k.low = (0.0, 37.5, -m), -99.0
    k.floor = [[(-3.2, -m - 3.2, 25.12), (3.2, -m - 3.2, 25.12), (3.2, -m + 3.2, 25.12), (-3.2, -m + 3.2, 25.12)]]
    mould(k, square(HT), [(0.27, 25.1), (0.36, 25.14), (0.36, 25.22), (-0.5, 25.7)], METAL, True)
    O = lambda r: [(r / math.cos(math.pi / 8) * math.sin(math.pi * (2 * i - 1) / 8), -m + r / math.cos(math.pi / 8) * math.cos(math.pi * (2 * i - 1) / 8)) for i in range(8)]
    R = lambda y: 2.86 - (y - 25.3) * 0.111 if y < 41.8 else 0.92 - (y - 41.9) * 0.165                # (its half width over the faces)
    Y = [25.3, 26.6, 28.0, 29.5, 31.2, 33.0, 34.9, 36.8, 38.7, 40.4, 41.7]
    for j, (y0, y1) in enumerate(zip(Y, Y[1:])):
        A, B = O(R(y0)), O(R(y1))
        for i in range(8):
            q = (i + 1) % 8; o = (A[i][0] + A[q][0], A[i][1] + A[q][1] + 2 * m, 0.4); h = lambda U, W, t: (U[0] + (W[0] - U[0]) * t, U[1] + (W[1] - U[1]) * t)
            for t0, t1 in ((0, .5), (.5, 1)): quad(k, 'wall', [(*h(A[i], A[q], t0), y0), (*h(A[i], A[q], t1), y0), (*h(B[i], B[q], t1), y1), (*h(B[i], B[q], t0), y1)], shade(METAL, 0.86 + 0.2 * rnd('sp', i, j, t0)), o)
    mould(k, O(R(41.7)), [(0, 41.55), (0.12, 41.62), (0.16, 41.75), (0.1, 41.95), (-0.12, 42.05)], shade(METAL, 1.12), True)
    A, B, C = O(R(42.0)), O(0.42), O(0.05)
    for i in range(8):
        q = (i + 1) % 8; o = (A[i][0] + A[q][0], A[i][1] + A[q][1] + 2 * m, 0.3); c = shade(METAL, 0.9 + 0.15 * rnd('sq', i))
        quad(k, 'wall', [(*A[i], 42.0), (*A[q], 42.0), (*B[q], 45.0), (*B[i], 45.0)], c, o); quad(k, 'wall', [(*B[i], 45.0), (*B[q], 45.0), (*C[q], 47.3), (*C[i], 47.3)], shade(c, 1.04), o)
    for y in [(a + b) / 2 for a, b in zip(Y[1:], Y[2:])]: mould(k, O(R(y)), [(0.0, y - 0.03), (0.025, y - 0.015), (0.025, y + 0.015), (0, y + 0.03)], shade(METAL, 1.08), True)
    turned(k, [(0.06, 47.2), (0.11, 47.3), (0.05, 47.42)], 8, GOLD, 0, -m, to='wall')
    turned(k, [(0.0001, 47.38), (0.14, 47.43), (0.22, 47.55), (0.24, 47.66), (0.2, 47.8), (0.11, 47.88), (0.0001, 47.91)], 10, GOLD, 0, -m, to='lit')
    cross(k, 0, -m, 47.85, 1.95, GOLD, 0.05)
    # a dormer on each face: a brick gable with two sound openings under a steep hood of sheet metal
    for i, f in enumerate(sides(2.95)):
        c, w, e0, t0 = f.len / 2, 0.78, 27.5, 30.1
        f.rect(k, 'brick', c - w, c + w, 25.4, e0, 0.0, BOARD); k.parts['brick'].append(('quads', [[f.at(c - w, 0, e0), f.at(c + w, 0, e0), f.at(c, 0, t0)]], shade(BOARD, 1.05), f.out(0, 1, 0)))
        for x in (c - 0.36, c + 0.36):
            f.rect(k, 'wall', x - 0.27, x + 0.27, 25.9, 27.55, 0.012, 0x241f22)
            for j in range(5): y = 25.95 + 0.32 * j; f.quad(k, 'wall', [(x - 0.26, 0.07, y), (x + 0.26, 0.07, y), (x + 0.26, 0.015, y + 0.2), (x - 0.26, 0.015, y + 0.2)], shade(0x7d625a, 0.9 + 0.2 * rnd('dl', i, j)), (0, 1, 1))
        in_ = lambda y: (R(y) - 2.95) - 0.05
        for e in (-1, 1):
            f.quad(k, 'wall', [(c + e * w, 0.0, 25.4), (c + e * w, in_(25.4) - 0.1, 25.4), (c + e * w, in_(e0) - 0.1, e0), (c + e * w, 0.0, e0)], shade(METAL, 0.85), (e, 0, 0))
            a, b = (c + e * (w + 0.12), e0 - 0.3), (c, t0 + 0.12); n = (e * (t0 - e0), 0, w)
            f.quad(k, 'wall', [(a[0], 0.16, a[1]), (b[0], 0.16, b[1]), (b[0], in_(t0) - 0.1, b[1]), (a[0], in_(e0) - 0.1, a[1])], shade(METAL, 0.98), n)
            f.quad(k, 'wall', [(a[0], 0.16, a[1]), (b[0], 0.16, b[1]), (b[0], 0.16, b[1] - 0.3), (a[0] - e * 0.12, 0.16, a[1])], shade(METAL, 0.88))
            f.quad(k, 'wall', [(a[0] - e * 0.12, 0.0, a[1]), (b[0], 0.0, b[1] - 0.3), (b[0], 0.16, b[1] - 0.3), (a[0] - e * 0.12, 0.16, a[1])], shade(METAL, 0.6), (-n[0], 0, -n[2]))
    # the pinnacles on the corners, spreading to the roof's foot
    PIN = ((0.72, 25.2), (0.44, 26.7), (0.24, 29.4), (0.02, 32.2))
    for su in (-1, 1):
        for sv in (-1, 1):
            u, v = su * 2.62, -m + sv * 2.62
            q = lambda h: [(u - h, v + h), (u + h, v + h), (u + h, v - h), (u - h, v - h)]
            for (h0, y0), (h1, y1) in zip(PIN, PIN[1:]):
                A, B = q(h0), q(h1)
                for i in range(4): j = (i + 1) % 4; quad(k, 'wall', [(*A[i], y0), (*A[j], y0), (*B[j], y1), (*B[i], y1)], shade(METAL, 0.9 + 0.16 * rnd('pn', su, sv, i, y0)), (A[i][0] + A[j][0] - 2 * u, A[i][1] + A[j][1] - 2 * v, 0.1))
            turned(k, [(0.02, 32.1), (0.07, 32.2), (0.0001, 32.32)], 6, shade(METAL, 1.1), u, v, to='wall')


# ------------------------------------------------------------------ the nave
NBUT = [(1.2, 4.2, 4.5), (1.08, 7.95, 8.55), (0.68, 8.6, 9.7), (0.42, 10.75, 11.25)]
BAYS = [5.4, 10.6, 15.7, 20.9]
APSE = [(A1, HN), (29.95, 4.95), (31.95, 1.95)]                  # (its corners on the right, (a, b); the left are their mirror)


def sheets(k, L, R, n, seed, col=ROOF, ts=(0, .33, .66, 1)):
    """A slope of the roof in sheets that run from its eave to its ridge: L and R its left and right edge, foot to head."""
    m = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
    e1, e2 = [b - a for a, b in zip(L[0], R[0])], [b - a for a, b in zip(L[0], L[1])]
    if math.hypot(*e1) < 1e-6: e1 = [b - a for a, b in zip(L[1], R[1])]
    o = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]); o = o if o[2] > 0 else tuple(-x for x in o)
    for i in range(n):
        a, b = (m(L[0], R[0], i / n), m(L[1], R[1], i / n)), (m(L[0], R[0], (i + 1) / n), m(L[1], R[1], (i + 1) / n))
        c = shade(col, 0.91 + 0.17 * rnd(seed, i))
        for t0, t1 in zip(ts, ts[1:]):
            q = [m(*a, t0), m(*b, t0), m(*b, t1), m(*a, t1)]
            if math.dist(q[2], q[3]) < 1e-4: q = q[:3]
            k.parts['wall'].append(('quads', [q], shade(c, 0.97 + 0.06 * t0), o))


def ch_nave(k):
    """Three bays of tall windows between stepped buttresses a side, the bay behind the porches, the long steep roof."""
    k.at, k.low = (0.0, 10.0, -15.6), -1.2
    k.floor = ground() + boxed(-HT, HT, -T1, 0, -1, 25) + [q for e in (-1, 1) for q in boxed(*sorted((e * HN, e * 10.4)), -26.4, -20.6, -1, 4.5)]
    for e in (1, -1):
        f = Face(P(A0, HN), P(A1, HN)) if e > 0 else Face(P(A1, -HN), P(A0, -HN))
        at = lambda a: a - A0 if e > 0 else A1 - a
        W = [(at(a), 4.6, 8.15, 1.02) for a in (8.0, 13.15, 18.3)]
        lo, hi = sorted((at(20.9), at(A1)))
        s0, s1 = (0, lo) if e > 0 else (hi, f.len)
        pierced(k, f, s0, s1, -1.4, 11.1, 0, BR, W, more=(0.8, 2.4, 6.2, 10.4), tone=0.1, seed=('nv', e), to='brick', trim=0.26, pad=0.22, head=lance)
        pierced(k, f, lo, hi, 3.6, 11.1, 0, BR, [], more=(6.0, 8.6), tone=0.1, seed=('nw', e), to='brick')
        for i, w in enumerate(W): big_window(k, f, *w, ('nwin', e, i), lit=rnd('nl', e, i) < 0.7)
        c = at(23.65); hoop(k, f, c, 8.2, 8.3, 1.5, 0.0, 0.24, 0, 0.05, BRD); hoop(k, f, c, 8.2, 8.2, 0.62, 0.0, 0.17, 0, 0.04, BRD); filled(k, f, c, 8.2, 8.2, 0.62, 0.0, 0.006, 'brick', shade(BRD, 0.85))       # the blind arch over the porch
        for s in [at(a) for a in BAYS]: buttress(k, f, s, 0.8, -1.4, NBUT)
        f.rect(k, 'brick', 0, f.len, 11.1, EV, 0, BR); frieze(k, f, 0, f.len, 11.12, 11.98)
        # the ledge along the sills and a thin toothed course where the arches spring, between the buttresses
        B = sorted(at(a) for a in BAYS); foot(k, [f.at(s0, 0, 0)[:2], f.at(s1, 0, 0)[:2]])
        for a, b in zip([0.0, *B], [*B, f.len]):
            a, b = a + 0.4 * (a > 0), b - 0.4 * (b < f.len)
            if b - a < 0.3: continue
            if not lo - 0.6 < (a + b) / 2 < hi + 0.6: ledge(k, [f.at(a, 0, 0)[:2], f.at(b, 0, 0)[:2]], 4.52)
            w = next((q for q in W if a < q[0] < b), None)
            for g, h in ([(a, w[0] - 1.3), (w[0] + 1.3, b)] if w else [(a, b)]):
                f.rect(k, 'brick', g, h, 8.5, 8.6, 0.06, BR); n = max(1, round((h - g) / 0.17))
                for i in range(0, n, 2): f.rect(k, 'brick', g + (h - g) * i / n, g + (h - g) * (i + 1) / n, 8.4, 8.5, 0.05, shade(BRD, 0.8))
        # its eave, gutter and rain pipes
        q = [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]]
        mould(k, q, [(0.14, 11.96), (0.4, 12.0), (0.5, 12.0), (0.53, 12.12), (0.47, 12.12), (0.45, 12.05)], shade(METAL, 0.95))
        for a in (11.25, 20.2):
            s = at(a); pipe(k, [f.at(s, d, y) for d, y in ((0.46, 12.0), (0.42, 11.75), (0.1, 11.0), (0.1, 4.8), (0.26, 4.4), (0.26, 0.1))], 0.055, 6, shade(METAL, 0.72), 'wall')
        # the slope to this side, and its row of small three-cornered dormers
        E = lambda a: (e * (HN + 0.5), -a, EV); H = lambda a: (0.0, -a, RG)
        sheets(k, (E(A0 - 0.1), H(A0 - 0.1)), (E(A1), H(A1)), 34, ('nr', e))
        for a in (7.9, 12.1, 16.3, 20.5, 24.3):
            y0, y1, b0, w = 14.75, 16.15, 4.5, 0.58
            b1 = (RG - y1) / SL; r = lambda a_, b_, y: (e * b_, -a_, y)
            k.parts['brick'].append(('quads', [[r(a - w, b0, y0 - 0.1), r(a + w, b0, y0 - 0.1), r(a, b0, y1)]], BOARD, (e, 0, 0)))
            for g in (-1, 1):
                k.parts['wall'].append(('quads', [[r(a + g * (w + 0.1), b0 + 0.14, y0 - 0.22), r(a, b0 + 0.14, y1 + 0.1), r(a, b1, y1 + 0.1), r(a + g * (w + 0.1), b0 - 0.2, y0 - 0.2)]], shade(ROOF, 1.05), (0, -g * (y1 - y0), w)))
                k.parts['wall'].append(('quads', [[r(a + g * (w + 0.1), b0 + 0.14, y0 - 0.22), r(a, b0 + 0.14, y1 + 0.1), r(a, b0 + 0.14, y1 - 0.06), r(a + g * w * 0.92, b0 + 0.14, y0 - 0.22)]], shade(METAL, 1.05), (e, 0, 0)))
    # the front either side of the tower, rising with the roof behind a coped parapet
    for e in (1, -1):
        f = Face(P(A0, -HN), P(A0, -HT)) if e < 0 else Face(P(A0, HT), P(A0, HN))
        y = lambda b: EV + 0.45 + (HN - abs(b)) * SL
        inner, outer = (f.len, 0) if e < 0 else (0, f.len)
        if e < 0:
            w = (1.55, 5.2, 8.6, 0.5)
            pierced(k, f, 0, f.len, -1.4, 11.1, 0, BR, [w], more=(0.8, 4.4), tone=0.1, seed='nf', to='brick', trim=0.17, pad=0.2, head=lance); lancet(k, f, *w, 'nf', lit=True, rows=6)
            foot(k, [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]]); ledge(k, [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]], 4.52)
            buttress(k, f, 0.42, 0.8, -1.4, NBUT); frieze(k, f, 0, f.len, 11.12, 11.98); f.rect(k, 'brick', 0, f.len, 11.1, EV, 0, BR)
        f.quad(k, 'brick', [(outer, 0, EV), (inner, 0, EV), (inner, 0, y(HT)), (outer, 0, y(HN))], shade(BR, 1.0))
        L = (e * (HN + 0.42), y(HN + 0.42)), (e * HT, y(HT)); n = (e * SL, 1.0); l = math.hypot(*n); n = (n[0] / l * 0.12, n[1] / l * 0.12)
        for v0, v1, o in ((-A0 - 0.4, -A0 + 0.1, None),):
            (u0, z0), (u1, z1) = L
            quad(k, 'wall', [(u0 + n[0], v0, z0 + n[1]), (u1 + n[0], v0, z1 + n[1]), (u1 + n[0], v1, z1 + n[1]), (u0 + n[0], v1, z0 + n[1])], METAL, (n[0], 0, n[1]))
            quad(k, 'wall', [(u0, v1, z0), (u1, v1, z1), (u1 + n[0], v1, z1 + n[1]), (u0 + n[0], v1, z0 + n[1])], shade(METAL, 0.9), (0, 1, 0))
            quad(k, 'brick', [(u0, v0, z0), (u1, v0, z1), (u1, v0, z1 - 0.7), (u0, v0, z0 - 0.7)], shade(BR, 0.95), (0, -1, 0))
            quad(k, 'wall', [(u0, v0, z0), (u0, v1, z0), (u0 + n[0], v1, z0 + n[1]), (u0 + n[0], v0, z0 + n[1])], shade(METAL, 0.9), (e, 0, 0))
        quad(k, 'brick', [(e * HN, -A0, EV - 1), (e * HN, -A0 - 0.4, EV - 1), (e * HN, -A0 - 0.4, y(HN)), (e * HN, -A0, y(HN))], BR, (e, 0, 0))
    pipe(k, [(0, -T1 + 0.2, RG + 0.1), (0, -A1, RG + 0.1)], 0.09, 6, shade(METAL, 0.95), 'wall')


def ch_apse(k):
    """The five-sided end: a window a side between buttresses, the roof's fan of slopes, a gilt cross where the ridge ends."""
    k.at, k.low = (0.0, 10.0, -28.0), -1.3
    k.floor = ground() + boxed(-HN, HN, -A1, -10, -1, EV) + [q for e in (-1, 1) for q in boxed(*sorted((e * HN, e * 10.4)), -26.4, -20.6, -1, 4.5)]
    q = [P(a, b) for a, b in APSE] + [P(a, -b) for a, b in reversed(APSE)]
    for i, (p, r) in enumerate(zip(q, q[1:])):
        f = Face(p, r); c = f.len / 2
        w = (c, 4.6, 8.15, 1.02 if i != 4 and i != 0 else 1.02)
        pierced(k, f, 0, f.len, -1.5, 11.1, 0, BR, [w], more=(0.8, 2.4, 6.2, 10.4), tone=0.1, seed=('ap', i), to='brick', trim=0.26, pad=0.12, head=lance)
        big_window(k, f, *w, ('aw', i), lit=i != 3)
        f.rect(k, 'brick', 0, f.len, 11.1, EV, 0, BR); frieze(k, f, 0, f.len, 11.12, 11.98)
        for g, h in ((0.0, c - 1.3), (c + 1.3, f.len)): f.rect(k, 'brick', g, h, 8.4, 8.6, 0.05, shade(BRD, 0.95))
    foot(k, q); ledge(k, q, 4.52)
    mould(k, q, [(0.14, 11.96), (0.4, 12.0), (0.5, 12.0), (0.53, 12.12), (0.47, 12.12), (0.45, 12.05)], shade(METAL, 0.95))
    # a buttress on each corner, square to the bend
    for i in range(1, 5):
        a, b, c = q[i - 1], q[i], q[i + 1]
        n0, n1 = Face(a, b).n, Face(b, c).n; n = (n0[0] + n1[0], n0[1] + n1[1]); l = math.hypot(*n); n = (n[0] / l, n[1] / l); t = (n[1], -n[0])
        g = Face((b[0] - t[0] - n[0] * 0.12, b[1] - t[1] - n[1] * 0.12), (b[0] + t[0] - n[0] * 0.12, b[1] + t[1] - n[1] * 0.12)); buttress(k, g, 1.0, 0.8, -1.5, [(d + 0.12, y, z) for d, y, z in NBUT])
    # the roof
    M = []
    for i in range(6):                                        # (its eaves, half a metre out all round)
        a, b, c = q[max(0, i - 1)], q[i], q[min(5, i + 1)]
        n0, n1 = (Face(a, b).n if i else (1.0, 0.0)), (Face(b, c).n if i < 5 else (-1.0, 0.0)); w = 1 + n0[0] * n1[0] + n0[1] * n1[1]
        M.append((b[0] + (n0[0] + n1[0]) / w * 0.5, b[1] + (n0[1] + n1[1]) / w * 0.5, EV))
    M[0], M[5] = (HN + 0.5, -A1, EV), (-HN - 0.5, -A1, EV); top = (0.0, -A1, RG)
    for i, (p, r) in enumerate(zip(M, M[1:])): sheets(k, (p, top), (r, top), max(4, round(math.dist(p, r) / 0.62)), ('ar', i))
    for p in M[1:5]: pipe(k, [(p[0], p[1], EV + 0.06), (top[0], top[1], RG + 0.06)], 0.045, 5, shade(METAL, 1.0), 'wall')
    for i in (1, 3):                                          # two more of the small dormers
        p, r = M[i], M[i + 1]; g = lambda s, t, y=0.0: tuple(x + (z - x) * t for x, z in zip([a + (b - a) * s for a, b in zip(p, r)], top))
        L = math.dist(p, r); w = 0.5 / L; z = g(.5, .34); o = Face((p[0], p[1]), (r[0], r[1])).n; up = g(.5, .5)
        A, B, T = g(.5 - w * 1.5, .31), g(.5 + w * 1.5, .31), (z[0] + o[0] * 0.15, z[1] + o[1] * 0.15, z[2] + 1.15)
        k.parts['brick'].append(('quads', [[A, B, T]], BOARD, (*o, 0)))
        for s, C in ((-1, A), (1, B)): k.parts['wall'].append(('quads', [[C, T, up]], shade(ROOF, 1.05), (o[1] * -s, o[0] * s, 1.0)))
    turned(k, [(0.22, RG - 0.1), (0.2, RG + 0.15), (0.08, RG + 0.3), (0.06, RG + 0.45)], 8, METAL, 0, -A1, to='wall'); cross(k, 0, -A1, RG + 0.4, 1.15, GOLD, 0.045)


def ch_porches(k):
    """The two low gabled annexes by the choir, one a side: a blind arch and a trefoil in the gable, a coped parapet, a cross."""
    k.at, k.low = (0.0, 4.0, -23.5), -1.2
    k.floor = ground() + boxed(-HN, HN, -40, -10, -1, EV)
    a0, a1, EY, RY = 20.6, 26.4, 4.45, 8.6
    for e, B in ((1, 10.35), (-1, 10.75)):
        f = Face(P(a0, B), P(a1, B)) if e > 0 else Face(P(a1, -B), P(a0, -B)); c = f.len / 2
        top = lambda s: RY + 0.4 - abs(s - c) * (RY + 0.4 - EY - 0.35) / c
        # the gable: a wall to the eaves, then its slopes; the arch in it filled with brick, set back
        pierced(k, f, 0, f.len, -1.3, EY + 0.35, 0, BR, [(c, 0.95, 2.7, 0.92)], more=(0.8,), tone=0.1, seed=('po', e), to='brick', trim=0.2, pad=0.3, head=lance)
        for s0, s1 in ((0, c * .5), (c * .5, c), (c, c * 1.5), (c * 1.5, 2 * c)): f.quad(k, 'brick', [(s0, 0, EY + 0.35), (s1, 0, EY + 0.35), (s1, 0, top(s1)), (s0, 0, top(s0))][:4] if top(s0) - EY > 0.4 and top(s1) - EY > 0.4 else ([(s0, 0, EY + 0.35), (s1, 0, EY + 0.35), (s1, 0, top(s1))] if s0 == 0 else [(s0, 0, EY + 0.35), (s1, 0, EY + 0.35), (s0, 0, top(s0))]), shade(BR, 0.97 + 0.06 * rnd('pg', s0)))
        hoop(k, f, c, 0.85, 2.7, 0.92, 0.0, 0.2, 0, 0.05, BRD); side_of(k, f, c, 0.95, 2.7, 0.92, 0, -0.14, 0.05, BR); hoop(k, f, c, 0.95, 2.7, 0.92, -0.16, 0, -0.14, -0.14, BRD, outside=False); side_of(k, f, c, 0.95, 2.7, 0.92, -0.16, -0.24, -0.14, BR)
        filled(k, f, c, 0.95, 2.7, 0.92, -0.16, -0.24, 'brick', shade(BR, 1.02)); sill(k, f, c - 1.1, c + 1.1, 0.95, -0.24, 0.0, 0.08)
        for j in range(3): t = math.pi / 2 + 2 * math.pi * j / 3; x, y = c + 0.17 * math.cos(t), 6.35 + 0.17 * math.sin(t); wheel(k, f, x, y, 0.12, 0.2, 0, 0.03, BRD, 'brick', 9, False); disc(k, f, x, y, 0.125, 0.008, 'brick', shade(BRD, 0.55), 9)
        for g in (-1, 1):                                     # the parapet's coping, and a low buttress at each corner
            a, b = (c + g * (c + 0.12), EY + 0.2), (c, RY + 0.4); n = (g * (b[1] - a[1]), c + 0.12); l = math.hypot(*n); n = (n[0] / l * 0.11, n[1] / l * 0.11)
            a2, b2 = (a[0] + n[0], a[1] + n[1]), (c, b[1] + 0.11 / (n[1] / 0.11))
            f.quad(k, 'wall', [(a[0], 0.08, a[1]), (b[0], 0.08, b[1]), (b2[0], 0.08, b2[1]), (a2[0], 0.08, a2[1])], shade(METAL, 0.95))
            f.quad(k, 'wall', [(a2[0], -0.36, a2[1]), (b2[0], -0.36, b2[1]), (b2[0], 0.08, b2[1]), (a2[0], 0.08, a2[1])], METAL, (n[0], 0, n[1])); f.quad(k, 'brick', [(a[0], -0.33, a[1] - 0.5), (b[0], -0.33, b[1] - 0.5), (b[0], -0.33, b[1]), (a[0], -0.33, a[1])], shade(BR, 0.95), (0, -1, 0))
            f.quad(k, 'wall', [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0.08, b[1]), (a[0], 0.08, a[1])], shade(METAL, 0.7), (-n[0], 0, -n[1]))
            buttress(k, f, c + g * (c - 0.36), 0.62, -1.3, [(0.62, 2.5, 3.0), (0.3, 3.7, 4.15)])
        x, v, _ = f.at(c, -0.14, 0); k_cross = Face(f.p, f.at(f.len, 0, 0)[:2])
        for s0, s1, y0, y1 in ((c - 0.05, c + 0.05, RY + 0.45, RY + 1.2), (c - 0.24, c + 0.24, RY + 0.85, RY + 0.95)): k_cross.block(k, 'wall', s0, s1, -0.2, -0.1, y0, y1, 0xe4e0da, 0.01); k_cross.rect(k, 'wall', s0, s1, y0, y1, -0.2, 0xcfcbc6)
        # its two side walls with their small lancets, and the slopes
        for g in (-1, 1):
            a = a0 if g < 0 else a1; p, q = P(a, e * HN), P(a, e * B)
            h = Face(p, q); h = h if (h.n[1] > 0) == (g < 0) else Face(q, p)
            W = [(h.len / 2 + x, 1.7, 2.75, 0.22) for x in (-0.95, 0, 0.95)]
            pierced(k, h, 0, h.len, -1.3, EY, 0, BR, W, more=(0.8,), tone=0.1, seed=('ps', e, g), to='brick', trim=0.17, pad=0.1, head=lance)
            for j, w in enumerate(W): lancet(k, h, *w, ('pl', e, g, j), lit=j != 1, deep=0.18, rows=3)
            mould(k, [h.at(0, 0, 0)[:2], h.at(h.len, 0, 0)[:2]], [(0, EY - 0.3), (0.1, EY - 0.2), (0.1, EY - 0.08), (0.3, EY - 0.06), (0.4, EY - 0.02), (0.42, EY + 0.1)], shade(METAL, 0.9)); foot(k, [h.at(0, 0, 0)[:2], h.at(h.len, 0, 0)[:2]])
            m = (a0 + a1) / 2; E = lambda b: (e * b, -(a + g * 0.36), EY); R = lambda b: (e * b, -m, RY)
            sheets(k, (E(HN), R(HN)), (E(B - 0.3), R(B - 0.3)), 7, ('pr', e, g))
        foot(k, [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]])
        pipe(k, [(e * HN, -(a0 + a1) / 2, RY + 0.08), (e * (B - 0.2), -(a0 + a1) / 2, RY + 0.08)], 0.07, 6, METAL, 'wall')


FILES = {'katoliku': [(n, [n], fn, PIECES) for n, fn in (('tower', ch_tower), ('spire', ch_spire), ('nave', ch_nave), ('apse', ch_apse), ('porches', ch_porches))]}

if __name__ == '__main__':
    for name, units in FILES.items(): S.main(units, f'lm-{name}')
