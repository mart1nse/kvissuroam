"""Pargi tn 15 in Rõngu, after Martin's street picture (23 Dec 2026: "detaisl these parts, use of course blender as previously"): a house of two
storeys in rough beige render, the balcony over the garage in under its roof, the tall stair window, and its garden's gate. Plan and heights off the
low laser flight, the front off the picture. Its fence, hedges and flowers are src/world/rongu/gardens.js's. Set down as centre.py's:

    /path/to/python-with-bpy tools/rongu/blender/pargi15.py [--samples 48]

s along the street front (to the right as one looks at it), r out from it to the street; 0 is 47 m, the garden's ground.
"""
import math

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, unit                    # noqa: E402
from places import stone                                          # noqa: E402
from centre import label                                          # noqa: E402
from viljandi import disc                                         # noqa: E402

G = Ground('pargi15', (-8324.5, 13447.5), (0.653, 0.757), 47.0)
P = At(G, (-8324.5, 13447.5), (0.653, 0.757), 47.0)
WALL, WALLO, PINK, RED, FR, DARKB, ZINC, SHEET, SHEETO, FOOT, LEAF = 0xcfb59e, 0xa8907d, 0xd9858a, 0xc05a54, 0x9d4f48, 0x7d6055, 0xa3a6ab, 0x8d8b8c, 0x6d6b6c, 0xa59a90, 0x4f8a6a
RA = lambda r: 8.0 - (0.185 * r if r > 0 else -0.333 * r)             # (the roofs' own heights: the left half, the right one, the low piece at the end)
RB = lambda r: 8.6 - (0.2027 * (r + 1.4) if r > -1.4 else -0.294 * (r + 1.4))
RC = lambda r: 7.93 - 0.24 * abs(r + 3.5)
A0, A1, AR0, AR1, B1, BR0, BR1, C1, CR1, REC = -8.2, -0.1, -4.0, 8.3, 6.6, -6.0, 5.5, 8.6, -1.0, 6.1
GUT = 0.62                                                            # (the garage's floor)


def house(k):
    skin = plaster(WALL, WALLO, 'p15', 0.8, 0.5, step=2.0); foot = plaster(FOOT, 0x7f766e, 'p15f', 0.7, 0.3); inside = plaster(shade(WALL, 0.94), WALLO, 'p15i', 0.6, 0.3, step=2.0); th = 0.13
    low = lambda f: min(P.ground(*f.at(f.len * i / 6, 0.2, 0)[:2]) for i in range(7)) - 0.35
    def side(f, roof, holes=(), kinks=(), lay=skin, y0=None, d=0.0):
        """A wall up to a roof, its foot darker."""
        g = low(f) if y0 is None else y0; h = top(lambda u: roof(f.at(u, 0, 0)[1]) - th, *kinks)
        if y0 is None: wall(k, f, 0, f.len, [(g, 0.72, foot)], [q for q in holes if q[2] < 0.72], d=0.02)
        wall(k, f, 0, f.len, [(g if y0 is not None else 0.72, 9.0, lay)], holes, lo=h); return f
    kink = lambda f, r: f.len * (r - f.at(0, 0, 0)[1]) / (f.at(f.len, 0, 0)[1] - f.at(0, 0, 0)[1])
    # the left half: its outer side, its back, the balcony in under the roof with the garage under it
    f = Face((A0, AR0), (A0, AR1)); H = [(1.6, 2.7, 1.5, 2.75), (5.2, 6.6, 4.1, 5.5), (1.4, 2.8, 4.1, 5.5), (5.6, 6.5, 1.7, 2.5)]; side(f, RA, H, [kink(f, 0.0)])
    for i, h in enumerate(H): win(k, f, h, 0xb06a5c, 0xb06a5c, 0.07, 0.11, 2 if h[1] - h[0] > 1.2 else 1, seed=('a', i), sill=ZINC)
    f = Face((A1, AR0), (A0, AR0)); H = [(4.9, 6.3, 4.0, 5.4), (5.1, 6.1, 1.5, 2.6)]; side(f, RA, H)
    for i, h in enumerate(H): win(k, f, h, 0xb06a5c, 0xb06a5c, 0.07, 0.11, 2, seed=('ab', i), sill=ZINC)
    L, R = A0 + 0.3, A1 - 0.8; g = low(Face((A0, AR1), (A1, AR1)))
    side(Face((A0, AR1), (L, AR1)), RA); side(Face((R, AR1), (A1, AR1)), RA); side(Face((L, AR1), (L, REC)), RA, lay=inside, y0=g); side(Face((R, REC), (R, AR1)), RA, lay=inside, y0=g); side(Face((A1, AR1), (A1, BR1 - 0.2)), RA)
    f = Face((L, REC), (R, REC)); H = [(0.95, 1.9, 3.55, 5.85), (2.25, 3.35, 3.55, 5.85), (3.75, 4.8, 3.55, 5.85), (5.05, 6.05, 3.55, 5.85)]; wall(k, f, 0, f.len, [(2.6, 7.0, inside)], H, lo=top(lambda u: RA(REC) - th))
    for i, h in enumerate(H): win(k, f, h, FR, FR, 0.08, 0.1, 1, seed=('bw', i), edge=0.08)
    f = Face((L, AR1 - 1.05), (R, AR1 - 1.05)); H = [(0.9, 3.5, GUT, 2.42), (3.95, 6.55, GUT, 2.42)]; wall(k, f, 0, f.len, [(g, 2.62, inside)], H)
    for i, h in enumerate(H): door(k, f, h, RED, shade(RED, 0.85), 0.09, 0.08, ('gd', i), style='planks', leaves=2)
    k.box('wall', L, R, REC, AR1 - 0.02, 2.6, 2.74, shade(WALL, 0.8)); f = Face((L, AR1), (R, AR1)); f.block(k, 'wall', 0, f.len, -0.1, 0.02, 2.58, 3.02, PINK, 0.01)
    for i in range(7): y = 3.1 + 0.172 * i; f.block(k, 'wall', 0, f.len, -0.03, 0.012, y, y + 0.115, shade(PINK, 0.94 + 0.1 * rnd('pr', i)), 0.004)
    for x in (0.03, f.len / 3, 2 * f.len / 3, f.len - 0.07): f.block(k, 'trim', x, x + 0.05, -0.09, -0.03, 2.9, 4.29, shade(PINK, 0.82), 0.0)
    quad(k, 'wall', [(L, REC, RA(REC) - 0.17), (R, REC, RA(REC) - 0.17), (R, AR1 + 0.5, RA(AR1 + 0.5) - 0.17), (L, AR1 + 0.5, RA(AR1 + 0.5) - 0.17)], DARKB, (0, 0, -1))
    for i in range(12): r = REC + 0.05 + 0.2 * i; k.box('trim', L, R, r, r + 0.012, RA(r) - 0.185, RA(r) - 0.17, shade(DARKB, 0.72))
    globe_ = f.at(3.55, -0.5, 2.6); tube(k, [globe_, (globe_[0], globe_[1], 2.42)], 0.015, 0x4a4648, 5); turned(k, [(0.0, 2.16), (0.07, 2.2), (0.09, 2.38), (0.03, 2.44)], 7, 0x5a5558, globe_[0], globe_[1], to='trim')
    # the right half: plain, the stair's window two storeys high, the insulators, the oval, the street's name and number
    f = Face((A1, BR1), (B1, BR1)); W = (1.0, 2.05, 1.16, 5.93); side(f, RB, [W]); win(k, f, W, FR, None, deep=0.1, us=1, ys=(0.32, 0.66), seed='tall', edge=0.075, bar=0.09, rev=shade(WALL, 0.8), sill=FR)
    x, y = 3.75, 5.75; f.block(k, 'trim', x - 0.3, x + 0.3, 0.02, 0.08, y - 0.28, y - 0.22, 0x6f4f47, 0.0); f.block(k, 'trim', x - 0.3, x + 0.3, 0.02, 0.08, y + 0.2, y + 0.26, 0x6f4f47, 0.0); [f.block(k, 'trim', x + a - 0.03, x + a + 0.03, 0.03, 0.09, y - 0.34, y + 0.32, 0x6f4f47, 0.0) for a in (-0.27, 0.27)]
    for a in (-0.27, 0.27):
        for b in (-0.36, 0.3): p = f.at(x + a, 0.14, 0); turned(k, [(0.0, y + b), (0.05, y + b + 0.02), (0.035, y + b + 0.08), (0.05, y + b + 0.12), (0.0, y + b + 0.15)], 7, 0xeae7e2, p[0], p[1], to='trim')
    disc(k, f, 5.55, 3.42, 0.14, 0.03, 0xf0eee9)
    f.block(k, 'trim', 5.3, 5.78, 0.0, 0.025, 2.98, 3.13, 0x3d4a86, 0.0); label(k, f, 'PARGI', 5.54, 3.01, 0.095, 0xf0eef4, d=0.03, depth=0.01, width=0.34, middle=True); f.block(k, 'trim', 5.43, 5.67, 0.0, 0.025, 2.76, 2.93, 0x3d4a86, 0.0); label(k, f, '15', 5.55, 2.79, 0.11, 0xf0eef4, d=0.03, depth=0.01, width=0.13, middle=True)
    f = Face((B1, BR1), (B1, BR0)); H = [(1.2, 2.6, 1.6, 2.9), (1.2, 2.6, 4.4, 5.8), (4.4, 5.3, 0.75, 2.8)]; side(f, RB, H, [kink(f, -1.4)])
    for i, h in enumerate(H[:2]): win(k, f, h, FR, FR, 0.07, 0.1, 2, seed=('be', i), sill=ZINC)
    door(k, f, H[2], 0x9d5a50, FR, 0.08, 0.08, 'bd', style='planks', glass=(0.25, 0.75, 0.6, 0.88)); f.block(k, 'wall', 3.9, 5.8, 0, 1.1, 0.2, 0.7, 0xb2aaa1, 0.02); f.block(k, 'wall', 3.7, 6.1, 0, 1.3, 3.0, 3.1, 0x8d8b8c, 0.01)
    for i in range(6): f.block(k, 'wall', 3.35, 3.4, 0.05, 1.5, 0.45 + 0.17 * i, 0.56 + 0.17 * i, shade(RED, 0.95), 0.003)                    # (a red slatted rail before the door)
    for r in (0.1, 1.45): f.block(k, 'trim', 3.32, 3.43, r - 0.04, r + 0.04, 0.0, 1.5, shade(RED, 0.8), 0.0)
    f = Face((B1, BR0), (A1, BR0)); H = [(0.8, 2.2, 4.4, 5.8), (3.6, 5.0, 4.4, 5.8), (0.9, 2.1, 1.6, 2.9), (3.7, 4.9, 1.6, 2.9)]; side(f, RB, H)
    for i, h in enumerate(H): win(k, f, h, FR, FR, 0.07, 0.1, 2, seed=('bb', i), sill=ZINC)
    side(Face((A1, BR0), (A1, AR0)), RB); side(Face((A1, BR1), (A1, AR0)), RB, kinks=[1e3], y0=6.2, lay=inside)                              # (what stands over the left half's roof)
    # the low piece at the end, the glazed porch behind
    for f, K_ in ((Face((B1, CR1), (C1, CR1)), []), (Face((C1, CR1), (C1, BR0)), [2.5]), (Face((C1, BR0), (B1, BR0)), [])): side(f, RC, [(1.6, 3.0, 4.2, 5.6)] if K_ else [], K_); K_ and win(k, f, (1.6, 3.0, 4.2, 5.6), FR, FR, 0.07, 0.1, 2, seed='ce', sill=ZINC)
    p0, p1, pr = -5.0, -0.5, -7.4; yr = lambda r: 5.8 + 0.06 * (r + 4.0)
    for f in (Face((p1, pr), (p0, pr)), Face((p0, pr), (p0, AR0)), Face((p1, AR0), (p1, pr))):
        H = [(0.3 + i * 1.35, 1.45 + i * 1.35, 1.2, 4.9) for i in range(int((f.len - 0.2) / 1.35))]; side(f, yr, H)
        for i, h in enumerate(H): win(k, f, h, 0xdcd8d0, None, deep=0.08, ys=(0.28, 0.62), seed=('po', i, f.len), edge=0.07)
    shed(k, [(p0 - 0.3, pr - 0.3, yr(pr - 0.3)), (p1 + 0.3, pr - 0.3, yr(pr - 0.3)), (p1 + 0.3, AR0, yr(AR0)), (p0 - 0.3, AR0, yr(AR0))], 'eternit', trim=0x8d8078, col=0xa9a5a4, old=0x8b8786, seed='pr')
    # the roofs, wavy sheets gone grey, boards under their edges
    kw = dict(thick=0.12, trim=0x7a5f55, under=0x86695c, verge=0.2, gutter=ZINC, col=SHEET, old=SHEETO, amt=0.8)
    gable(k, A0, A1, AR0, AR1, RA(AR0), RA(AR1), 0.0, 8.0, 'eternit', ov=(0.45, 0.12), eave=0.6, seed='ra', ends=(True, True), **kw); gable(k, A1, B1, BR0, BR1, RB(BR0), RB(BR1), -1.4, 8.6, 'eternit', ov=(0.1, 0.45), eave=0.55, seed='rb', **kw)
    gable(k, B1 + 0.3, C1, BR0, CR1, RC(BR0), RC(CR1), -3.5, 7.93, 'eternit', ov=(0.0, 0.4), eave=0.45, seed='rc', **kw)
    chimney(k, -1.6, -1.2, 0.75, 0.6, 7.2, 9.1, 0xb58a78, 0x8f8a84, 'brick')
    for s, r, y1, wallat, o in ((A0 - 0.3, AR1 + 0.6, RA(AR1 + 0.6), AR1, 1), (B1 + 0.33, BR1 + 0.6, RB(BR1 + 0.6), BR1, 1)):
        x = max(A0 + 0.08, min(B1 - 0.08, s)); tube(k, [(s, r, y1 - 0.08), (s, r, y1 - 0.22), (x, wallat + 0.09, y1 - 0.75), (x, wallat + 0.09, P.ground(x, wallat + 0.09) + 0.25), (x, wallat + 0.3, P.ground(x, wallat + 0.3) + 0.12)], 0.05, ZINC, 7)
    # the trellis along the right half's foot
    f = Face((A1, BR1), (B1, BR1))
    for i in range(7): x = 0.3 + i * 0.98; q = f.at(x, 0.22, 0); f.block(k, 'trim', x, x + 0.03, 0.2, 0.23, P.ground(q[0], q[1]) - 0.1, 1.85, 0x6f8f78, 0.0)
    for y in (0.9, 1.35, 1.8): f.block(k, 'trim', 0.2, 6.3, 0.19, 0.21, y, y + 0.025, 0x6f8f78, 0.0)


def yard(k):
    """The drive of red paving stones, the gate of two leaves in green pipes, the beds' rims of field stones."""
    g = k.ground
    for i in range(12):                                             # (rows of stones across the drive, three to a row's width of a car)
        r0, r1 = 14.25 - 0.62 * i, 14.25 - 0.62 * (i + 1) + 0.012
        for j in range(6): a = -8.75 + 1.02 * j + (0.5 if i % 2 else 0); b = min(a + 1.008, -2.6); a > -2.7 or quad(k, 'wall', [(s, r, g(s, r) + 0.035) for s, r in ((a, r1), (b, r1), (b, r0), (a, r0))], shade(0xc08a7c if (i * 7 + j * 3) % 5 else 0xb0a197, 0.92 + 0.14 * rnd('pv', i, j)), (0, 0, 1))
    a, m, b, r = -9.0, -6.35, -3.7, 13.3; W = 0x5aa07c
    for s in (a, b): post(k, 'trim', s, r, g(s, r) - 0.3, g(s, r) + 1.3, 0.08, W)
    for p, q in ((a + 0.08, m - 0.03), (m + 0.03, b - 0.08)):
        y = max(g(p, r), g(q, r)) + 0.12; c = 0.16
        for w, d in ((0.0, 0.024), (0.12, 0.014)):
            x0, x1, y0, y1 = p + w, q - w, y + w, y + 1.08 - w; Q = [(x0, r, y0), (x0, r, y1 - c), (x0 + c * 0.3, r, y1 - c * 0.3), (x0 + c, r, y1), (x1 - c, r, y1), (x1 - c * 0.3, r, y1 - c * 0.3), (x1, r, y1 - c), (x1, r, y0), (x0, r, y0)]; tube(k, Q, d, W, 6)
        for i in range(4):
            for yy in (y + 0.06, y + 1.02): x = p + (q - p) * (0.2 + 0.2 * i); tube(k, [(x + 0.05 * math.cos(math.radians(t)), r, yy + 0.05 * math.sin(math.radians(t))) for t in range(0, 361, 60)], 0.009, W, 4)
        for i in range(1, 24): x = p + 0.12 + (q - p - 0.24) * i / 24; k.box('trim', x - 0.004, x + 0.004, r - 0.004, r + 0.004, y + 0.13, y + 0.95, shade(W, 0.8))
        for i in range(1, 8): yy = y + 0.13 + 0.82 * i / 8; k.box('trim', p + 0.12, q - 0.12, r - 0.004, r + 0.004, yy - 0.004, yy + 0.004, shade(W, 0.8))
    beam(k, 'trim', (b, r - 0.05, g(b, r) + 1.15), (b + 2.7, r - 0.05, g(b + 2.7, r) + 0.05), 0.05, 0.05, W)
    # field stones: along the bed at the wall's foot, round the bed in the lawn
    n = 0
    for i in range(24): s = 0.5 + i * 0.27; rr = 7.35 + 0.12 * math.sin(i * 1.3); stone(k, (s, rr), g(s, rr), 0.13 + 0.06 * rnd('bs', i), ('bs', i), 0xb9aea3, 0.8)
    for i in range(26): t = 2 * math.pi * i / 26; s, rr = 5.0 + 1.75 * math.cos(t), 9.55 + 0.95 * math.sin(t); stone(k, (s, rr), g(s, rr), 0.12 + 0.06 * rnd('br', i), ('br', i), 0xb9aea3, 0.8)


UNITS = [unit('pargi15', P, house, (0.2, 0.7, 4.0), (-11, 11, -10, 11), low=-0.3), unit('aed15', P, yard, (-1.5, 10.5, 1.0), (-11, 9, 6, 16), low=-0.5)]

if __name__ == '__main__': S.main(UNITS, 'lm-pargi15')
