"""Rõngu's houses Martin asked for in detail (23 Dec 2026: "ill add some houses / parts of rõngu which are important to be with good
detail. mainly vahe tn 8 in these pics", then "a few streetview pics too from rõngu. detaisl these parts, use of course blender as
previously"), each measured on the laser flight of 2022 and the slanted air photographs, its fronts after the street's own
photographs. Set down by src/world/rongu/marks.js, a file each:

    /path/to/python-with-bpy tools/rongu/blender/places.py [--file vahe] [--samples 48] [--only house]
"""
import math
import sys

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, unit                    # noqa: E402
from street import poly                                           # noqa: E402


def box4(s0, s1, r0, r1): return Face((s0, r1), (s1, r1)), Face((s1, r1), (s1, r0)), Face((s1, r0), (s0, r0)), Face((s0, r0), (s0, r1))      # (front, right, back, left)


def tuft(k, s, r, y, h, col, n=7, seed=0, w=0.03, wide=0.5, flower=None):
    """A pot plant: leaves that bend out from its middle."""
    for i in range(n):
        a = 2 * math.pi * (i + rnd(seed, i)) / n; R, H = h * wide * (0.6 + 0.6 * rnd(seed, i, 1)), h * (0.7 + 0.4 * rnd(seed, i, 2)); c, d = math.cos(a), math.sin(a); g = shade(col, 0.85 + 0.35 * rnd(seed, i, 3))
        p = [(s + c * R * t, r + d * R * t, y + H * (1.6 * t - 0.9 * t * t) / 0.72) for t in (0, 0.45, 0.8, 1)]; ws = (0.5, 1, 0.7, 0.05)
        for (a0, w0), (a1, w1) in zip(zip(p, ws), zip(p[1:], ws[1:])):
            q = [(a0[0] - d * w * w0, a0[1] + c * w * w0, a0[2]), (a0[0] + d * w * w0, a0[1] - c * w * w0, a0[2]), (a1[0] + d * w * w1, a1[1] - c * w * w1, a1[2]), (a1[0] - d * w * w1, a1[1] + c * w * w1, a1[2])]
            for o in (1, -1): quad(k, 'trim', q, g, (c * 0.3 * o, d * 0.3 * o, o))
        if flower is not None and i % 2: x = p[3]; k.box('trim', x[0] - 0.03, x[0] + 0.03, x[1] - 0.03, x[1] + 0.03, x[2] - 0.02, x[2] + 0.05, flower)


def halfround(k, s, r, R, y0, y1, col, n=12, to='wall'):
    P = [(s - R * math.cos(math.pi * i / n), r + R * math.sin(math.pi * i / n)) for i in range(n + 1)]
    poly(k, [(*p, y1) for p in P], col, (0, 0, 1), to)
    for p, q in zip(P, P[1:]): quad(k, to, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], shade(col, 0.9), ((p[0] + q[0]) / 2 - s, (p[1] + q[1]) / 2 - r, 0))


# ================================================================== Vahe tn 8: the cream house with its two terraces, the red barn, the long shed,
# the gate and what stands in the garden. y 0 of the file at world 38.3.
CREAM, PLINTH, GREEN, SMOKE = 0xd9c9aa, 0x2f2c2f, 0x4d665f, 0x93806c
V = Ground('vahe', (-8160.0, 13728.0), (0.8825, -0.4704), 38.3)
HOUSE = At(V, (-8176.29, 13728.82), (0.8825, -0.4704), 38.27)


def terrace(k, path, y, wallside, t=0.33, out=0.0):
    """A flat roof with its white edge: path (s, r) of its open sides as seen from outside, left to right; wallside: the corners back at the wall."""
    P = [*path, *wallside]; poly(k, [(*p, y) for p in P], 0xa39c96, (0, 0, 1), 'wall'); poly(k, [(*p, y - t) for p in P], WHITED, (0, 0, -1), 'wall')
    for a, b in zip(path, path[1:]):
        f = Face(a, b); f.rect(k, 'wall', 0, f.len, y - t, y - 0.11, 0, WHITE); f.block(k, 'wall', -0.025, f.len + 0.025, 0, 0.025, y - 0.11, y + 0.02, shade(WHITE, 1.02), 0.005, flat=False)
        f.rect(k, 'trim', 0, f.len, y - 0.125, y - 0.11, 0.004, shade(WHITE, 0.6))


def vahe8(k):
    pebble = slabs(CREAM, 2.4, 2.75, 'v8', 0.016, 0.012, 0.86, old=0xcfbd9b, amt=0.5, ring=0.3); foot = slabs(PLINTH, 9, 9, 'v8f', 0.02, old=0x3d393a); yf, hi, up = 0.44, 2.9, 3.2
    base = lambda f, s0, s1: (wall(k, f, s0, s1, [(-1.0, yf, foot)], d=-0.03), f.block(k, 'wall', s0 - 0.05, s1 + 0.05, -0.03, 0.05, yf, yf + 0.045, WHITE, 0.008))
    H = lambda r: 5.97 + 0.3049 * r if r < 3.05 else 6.9 - 0.299 * (r - 3.05)
    # the west annex: narrow windows, a glazed door and a window down to the floor to the west; two more to the garden
    west, south = Face((0, 0), (0, 7.33)), Face((0, 7.33), (3.3, 7.33)); a = [(2.2, 2.85, 1.16, 2.58), (3.12, 3.77, 1.16, 2.58), (4.28, 5.2, 0.5, 2.62), (5.52, 6.55, 0.5, 2.66)]; b = [(0.43, 1.3, 0.5, 2.62), (1.95, 2.78, 0.5, 2.62)]
    wall(k, west, 0, 7.33, [(yf, hi, pebble)], a); wall(k, south, 0, 3.3, [(yf, hi, pebble)], b); base(west, 0, 7.33); base(south, 0, 3.3)
    for i, h in enumerate(a[:2]): win(k, west, h, WHITE, WHITE, 0.085, 0.1, seed=('w', i), sill=WHITE, blind=0.1)
    for f, h, s in ((west, a[2], 1), (west, a[3], 2), (south, b[0], 3), (south, b[1], 4)): win(k, f, h, WHITE, WHITE, 0.085, 0.1, seed=('f', s), edge=0.11, blind=0.07 if s != 1 else 0.0, foot=False)
    for f, s in ((west, 5.07), (south, 2.66)): f.block(k, 'trim', s - 0.015, s + 0.015, -0.055, -0.02, 1.45, 1.62, 0xd0ccc8, 0.004); f.block(k, 'trim', s - 0.11, s + 0.01, -0.02, 0.0, 1.55, 1.575, 0xd0ccc8, 0.004)
    # the two storeys behind it
    side, gab, east, back = Face((3.3, 7.33), (13.39, 7.33)), Face((3.3, 0), (3.3, 7.33)), Face((13.39, 7.33), (13.39, 0)), Face((13.39, 0), (0, 0)); eh = top(lambda s: H(7.33 - s) - 0.1, 4.28)
    u = [(1.0, 2.08, 3.92, 5.12), (5.6, 6.5, 3.3, 5.32)]; low = (1.0, 2.0, 1.15, 2.35)
    wall(k, side, 0, 4.2, [(yf, 5.55, pebble)], [u[0], low]); wall(k, side, 4.2, 10.09, [(up - 0.2, 5.55, pebble)], [u[1]]); base(side, 0, 4.2)
    win(k, side, u[0], WHITE, WHITE, 0.08, 0.1, (0.62,), seed='u0', sill=WHITE); win(k, side, low, WHITE, WHITE, 0.08, 0.1, 2, seed='u1', sill=WHITE, blind=0.35); win(k, side, u[1], WHITE, WHITE, 0.08, 0.1, seed='u2', edge=0.11, foot=False)
    g = [(1.35, 2.3, 3.3, 5.3), (4.7, 5.7, 3.95, 5.1)]; wall(k, gab, 0, 7.33, [(up - 0.1, 6.95, pebble)], g, top(lambda s: H(s) - 0.1, 3.05))
    win(k, gab, g[0], WHITE, WHITE, 0.08, 0.1, seed='g0', edge=0.11, foot=False); win(k, gab, g[1], WHITE, WHITE, 0.08, 0.1, 2, seed='g1', sill=WHITE)
    e = [(2.7, 3.9, 3.95, 5.15), (2.9, 4.1, 1.2, 2.4)]; wall(k, east, 0, 7.33, [(yf, 6.95, pebble)], e, eh); base(east, 0, 7.33)
    for i, h in enumerate(e): win(k, east, h, WHITE, WHITE, 0.08, 0.1, 2, seed=('e', i), sill=WHITE)
    n = [(1.2, 2.2, 4.0, 5.1), (6.2, 7.2, 4.0, 5.1), (1.6, 2.5, 1.3, 2.3), (5.4, 6.3, 1.3, 2.3), (11.2, 12.0, 1.3, 2.3)]
    wall(k, back, 0, 10.09, [(yf, 5.87, pebble)], n[:4]); wall(k, back, 10.09, 13.39, [(yf, hi, pebble)], n[4:]); base(back, 0, 13.39)
    for i, h in enumerate(n): win(k, back, h, WHITE, WHITE, 0.08, 0.1, 2, seed=('n', i), sill=WHITE)
    gable(k, 3.3, 13.39, 0, 7.33, 5.97, 5.62, 3.05, 6.9, 'folds', over=0.38, eave=0.55, thick=0.1, trim=0xece8e2, verge=0.2, ridge=GREEN, seed='v8r', gutter=0xece8e2, col=GREEN, old=0x5d746c, amt=0.5, tone=0.05)
    for w, (x0, x1) in ((-1, (2.88, 2.96)), (1, (13.73, 13.81))):                                          # (the sheet folded over the gable's boards)
        for r0, r1 in ((-0.55, 3.05), (3.05, 7.88)): beam(k, 'wall', ((x0 + x1) / 2, r0, H(r0) + 0.015), ((x0 + x1) / 2, r1, H(r1) + 0.015), 0.1, 0.03, shade(GREEN, 0.9))
    turned(k, [(0.15, 6.3), (0.15, 7.75), (0.2, 7.75), (0.2, 7.82), (0.0001, 7.9)], 10, 0x3a383c, 8.6, 4.45, to='wall')
    # its two terraces
    wt = [(3.3, -0.55), (-0.55, -0.55), (-0.55, 7.72), (3.42, 7.72)]; terrace(k, wt, up, [(3.42, 7.3), (3.3, 7.3)]); glassrail(k, [(3.3, -0.47), (-0.47, -0.47), (-0.47, 7.64), (3.34, 7.64)], up, 0.95, glass=SMOKE)
    k.box('wall', -0.02, 0.18, 7.33, 7.68, 2.66, 2.88, WHITE)
    trough(k, (-0.62, -0.5, 3.0), (-0.62, 7.7, 3.0), 0xece8e2); spout(k, -0.62, 7.2, 3.0, 0.15, 0xece8e2, (-0.09, 6.98), (-1, 0)); spout(k, 3.66, 7.97, 5.4, 3.25, 0xece8e2, (3.55, 7.4), foot=False)
    for i in range(34):                                                                                                                        # (the string of lights under it)
        s = 0.1 + 3.2 * i / 33; h = 0.06 + 0.2 * rnd('ice', i); south.rect(k, 'lit', s - 0.007, s + 0.007, 2.86 - h, 2.86, 0.3, 0xe9e2da)
    # the entrance and the terrace over it
    ew, es, ee = Face((7.5, 7.33), (7.5, 10.02)), Face((7.5, 10.02), (13.39, 10.02)), Face((13.39, 10.02), (13.39, 7.33)); wh, dr, wn = (0.75, 1.6, 1.0, 2.2), (1.35, 2.33, 0.46, 2.5), (3.85, 4.95, 1.1, 2.25)
    wall(k, ew, 0, 2.69, [(yf, hi, pebble)], [wh]); wall(k, es, 0, 5.89, [(yf, hi, pebble)], [dr, wn]); wall(k, ee, 0, 2.69, [(yf, hi, pebble)])
    base(ew, 0, 2.69); base(es, 0, 1.3); base(es, 2.38, 5.89); base(ee, 0, 2.69)
    win(k, ew, wh, WHITE, WHITE, 0.085, 0.1, seed='ew', sill=WHITE, blind=0.18); win(k, es, wn, WHITE, WHITE, 0.085, 0.1, 2, seed='es', sill=WHITE, blind=0.3)
    door(k, es, dr, 0xe6e2dc, WHITE, 0.1, 0.08, 'v8d', style='plain', to='wall')
    c = [(1.84 + 0.17 * math.cos(2 * math.pi * i / 16), 1.62 + 0.33 * math.sin(2 * math.pi * i / 16)) for i in range(16)]; es.quad(k, 'wall', [(1.84 + (s - 1.84) * 1.16, -0.054, 1.62 + (y - 1.62) * 1.1) for s, y in c], 0xcfcac4); es.quad(k, 'glass', [(s, -0.05, y) for s, y in c], [mix(0x6b3350, 0xa0607c, 0.5 + 0.5 * math.sin(i * 2.1)) for i in range(16)])
    et = [(7.32, 7.33), (7.32, 10.22), (13.57, 10.22), (13.57, 7.33)]; terrace(k, et, up, [])
    glassrail(k, [(7.4, 7.36), (7.4, 10.12), (13.49, 10.12), (13.49, 7.36)], up, 0.95, glass=SMOKE)
    trough(k, (7.35, 10.29, 3.0), (13.54, 10.29, 3.0), 0xece8e2); spout(k, 7.5, 10.29, 3.0, 0.2, 0xece8e2, (7.6, 10.09), (-0.4, 1)); trough(k, (13.64, 7.4, 3.0), (13.64, 10.2, 3.0), 0xece8e2)
    f = [(10.04 + 1.02 * i / 6, 2.74 - 0.34 * (i / 6) ** 1.8) for i in range(7)]                                 # (the clear canopy on its three scrolls)
    for (r0, y0), (r1, y1) in zip(f, f[1:]):
        for o in (1, -1): quad(k, 'clear', [(8.35, r0, y0), (10.55, r0, y0), (10.55, r1, y1), (8.35, r1, y1)], 0xc9cdd0, (0, 0.3 * o, o))
    for s in (8.4, 9.45, 10.5):
        beam(k, 'trim', (s, 10.03, 2.32), (s, 10.03, 2.75), 0.03, 0.0, 0x8a8b92); tube(k, [(s, 10.05, 2.3), (s, 10.1, 2.52), (s, 10.35, 2.63), (s, 10.8, 2.5), (s, 11.03, 2.39)], 0.02, 0x9a9ba2, 5)
        tube(k, [(s, 10.06, 2.3), (s, 10.2, 2.26), (s, 10.3, 2.36), (s, 10.22, 2.45), (s, 10.14, 2.4)], 0.016, 0x9a9ba2, 5)
        k.box('trim', s - 0.012, s + 0.012, 10.03, 10.07, 2.24, 2.74, 0x8a8b92)
    halfround(k, 9.4, 10.0, 1.62, -0.6, 0.1, 0x9b8f86); halfround(k, 9.4, 10.0, 1.28, 0.0, 0.27, 0xa89a8e); k.box('wall', 8.8, 9.9, 10.0, 10.35, 0.27, 0.45, 0xa89a8e); k.box('wall', 8.95, 9.75, 10.4, 10.95, 0.27, 0.285, 0x4b4346)
    for i, (s, r, h, c, p, w) in enumerate(((8.42, 10.25, 0.17, 0xa9634e, 0x7a8d5c, 0.4), (8.3, 10.55, 0.15, 0xb06d56, 0x86985e, 0.35), (8.5, 10.8, 0.17, 0xa25c48, 0x6d8353, 0.4), (10.35, 10.45, 0.3, 0x49614f, 0x5f8a50, 0.75))):
        pot(k, s, r, 0.27, h, c, rr=0.1 + h * 0.2); tuft(k, s, r, 0.27 + h * 0.8, w, p, 9 if i == 3 else 7, i, 0.035 if i < 3 else 0.07, 0.7, 0xf0c544 if i == 3 else (0xd9748a if i == 1 else None))
    k.box('trim', 11.35, 11.6, 10.2, 10.45, 0.0, 0.42, 0x3f5fae)
    # what stands at its foot: the planter clad in black, the tub under the pipe, the vents, the crate
    k.box('wall', -1.15, 0.0, -1.0, -0.06, -0.4, 0.5, 0x322f33); k.box('wall', -1.2, 0.02, -1.05, -0.04, 0.5, 0.55, WHITE)
    for a_, b_, c_, d_ in ((-1.0, -0.25, 7.3, 7.36), (-1.0, -0.25, 7.8, 7.86), (-1.0, -0.94, 7.3, 7.86), (-0.31, -0.25, 7.3, 7.86)): k.box('wall', a_, b_, c_, d_, -0.1, 0.16, 0xe0e2e0)
    k.box('wall', -0.96, -0.3, 7.34, 7.82, -0.1, 0.05, 0x9aa7ac); k.box('trim', -0.75, -0.02, 4.6, 5.7, -0.1, 0.2, 0x39363b)
    west.block(k, 'trim', 6.98, 7.2, 0, 0.05, 0.62, 0.84, 0xe6e2dc, 0.04); west.rect(k, 'trim', 7.03, 7.15, 0.67, 0.79, 0.052, 0x3a383c); west.block(k, 'trim', 0.1, 0.24, 0, 0.04, 0.62, 0.76, 0xe6e2dc, 0.03)
    for f_, s, y in ((es, 0.95, 2.45), (south, 3.1, 2.72)): f_.block(k, 'trim', s - 0.05, s + 0.05, 0, 0.1, y, y + 0.14, 0xe9e2d6, 0.02)
    k.box('wall', 5.6, 7.7, 6.85, 7.05, 0.5, 2.85, shade(CREAM, 0.6))                  # (inside, behind the corner by the door: a shadow begins a hand's breadth off what throws it, and the sun drew a yellow stripe down that corner)
    k.parts['render'], k.parts['wall'] = k.parts['wall'], []                       # (Martin, 24 Dec 2026: "reduce a bit pf the patchiness/dirtyness")


BARNRED, BARNOLD, SILI, ETER = 0x6a2529, 0x4d2226, 0xd8d2ca, 0x7f7c80
BARN = At(V, (-8189.64, 13724.77), (0.6969, -0.7172), 38.6)
ROOFS = dict(col=ETER, old=0x625e67, amt=0.75, tone=0.12)


def redbarn(k):
    red, bricks = upright(BARNRED, BARNOLD, 'barn', 0.13, 0.2), plaster(SILI, 0xb8aea6, 'barnb', 0.6, 0.6, 'brick'); front, right, back, left = box4(0, 19.23, 0, 7.4); lo, hi = -1.0, 2.52
    # the lower end, all boards; the tall part of white brick with boards over it
    wl = (3.05, 4.4, 1.5, 2.34); dl = (5.35, 6.42, 0.0, 2.12)
    A = [(7.2, 8.65, -0.2, 2.2), (8.98, 10.22, 1.42, 2.36), (10.5, 11.4, -0.15, 2.05), (13.1, 15.5, -0.2, 2.35), (16.6, 17.75, 1.35, 2.2)]; B = [(8.65, 9.62, 2.78, 3.82), (14.2, 15.2, 2.78, 3.82)]
    wall(k, front, 0, 6.5, [(lo, 3.14, red)], [wl, dl]); wall(k, front, 6.5, 19.23, [(lo, hi, bricks)], A); wall(k, front, 6.5, 19.26, [(hi, 4.2, red)], B, d=0.03)
    front.rect(k, 'wood', 6.5, 19.23, hi - 0.02, hi, 0.03, BARNOLD); front.block(k, 'wood', 6.44, 6.56, 0, 0.05, hi, 4.2, WHITED, 0.006)
    win(k, front, wl, WHITE, WHITE, 0.1, 0.08, seed='bl'); front.rect(k, 'wall', wl[0] + 0.07, wl[1] - 0.07, wl[2] + 0.07, wl[2] + 0.35, -0.07, 0xcfc9c0)
    door(k, front, dl, 0x6c2a2d, None, seed='bd', deep=0.04, handle=0); front.block(k, 'trim', 5.42, 5.5, -0.02, 0.01, 1.2, 1.26, 0x55555a)
    for i, h in enumerate((A[0], A[2])): door(k, front, h, 0x5c2529, None, seed=('bd', i), deep=0.1, handle=0)
    door(k, front, A[3], 0x5c2529, None, seed='bg', deep=0.1, handle=0, leaves=2); win(k, front, A[4], WHITE, None, 0.1, 0.12, 2, seed='bw', sill=0xb4aca4)
    T.hollow(k, front, *A[1], 0, 0.1, SILI)                                                                                           # (a window of glass blocks)
    for i in range(6):
        for j in range(5):
            a, b = 8.98 + 1.24 * i / 6, 1.42 + 0.94 * j / 5; front.block(k, 'glass', a + 0.012, a + 1.24 / 6 - 0.012, -0.09, -0.045, b + 0.012, b + 0.94 / 5 - 0.012, mix(0x55667c, 0x8ea1b0, rnd('gb', i, j)), 0.02, flat=True)
    front.rect(k, 'wall', *A[1], -0.088, 0xa9a49e)
    for i, h in enumerate(B): win(k, front, h, WHITE, WHITE, 0.1, 0.07, seed=('bu', i), d=0.03, pane=(lambda a, b: ('glass', 0x2c4f9c, 0x39569a)) if i == 0 else None)
    H = lambda r: 4.28 + 0.4054 * r if r < 3.7 else 5.78 - 0.4 * (r - 3.7); G = lambda r: 3.2 + 0.4108 * r if r < 3.7 else 4.72 - 0.3973 * (r - 3.7)
    wall(k, right, 0, 7.4, [(lo, hi, bricks)], [(2.6, 4.8, -0.2, 2.2)]); wall(k, right, -0.03, 7.4, [(hi, 5.8, red)], [(3.2, 4.2, 3.3, 4.2)], top(lambda s: H(7.4 - s) - 0.08, 3.7), 0.03); door(k, right, (2.6, 4.8, -0.2, 2.2), 0x5c2529, None, seed='br', leaves=2, handle=0); win(k, right, (3.2, 4.2, 3.3, 4.2), WHITE, WHITE, 0.09, 0.07, 2, seed='brw', d=0.03)
    wall(k, left, 0, 7.4, [(lo, 4.8, red)], [(2.9, 4.3, 0.0, 2.1)], top(lambda s: G(s) - 0.08, 3.7)); door(k, left, (2.9, 4.3, 0.0, 2.1), 0x64282b, None, seed='bl2', leaves=2, handle=0, deep=0.04)
    wall(k, back, 0, 12.73, [(lo, 4.2, upright(0x7a6259, 0x5b4c49, 'barnback', 0.15, 0.24))]); wall(k, back, 12.73, 19.23, [(lo, 3.12, upright(0x7a6259, 0x5b4c49, 'barnback2', 0.15, 0.24))])
    step = Face((6.52, 0), (6.52, 7.4)); wall(k, step, 0, 7.4, [(3.0, 5.8, red)], (), top(lambda s: H(s) - 0.08, 3.7))
    gable(k, 0, 6.5, 0, 7.4, 3.2, 3.25, 3.7, 4.72, 'eternit', over=0.3, eave=0.5, trim=0xdcd7d0, seed='bl', ends=(True, False), ov=(0.3, 0.02), **ROOFS)
    gable(k, 6.5, 19.23, 0, 7.4, 4.28, 4.3, 3.7, 5.78, 'eternit', over=0.3, eave=0.5, trim=0xdcd7d0, seed='bh', **ROOFS)
    chimney(k, 13.0, 4.4, 0.5, 0.5, 5.2, 6.55, 0xb9b0a8)
    # the low sheds behind, under a brown and then a grey roof
    old = upright(0x85776c, 0x62554f, 'lean', 0.16, 0.26); n = Face((21.3, -3.95), (-4.0, -3.95)); f = lambda s: 2.0 if s > 17.3 else 2.62
    wall(k, n, 0, 17.3, [(-0.8, 2.6, old)], [(2.0, 3.0, -0.1, 1.8), (8.0, 9.9, -0.1, 1.95), (13, 14, -0.1, 1.8)]); wall(k, n, 17.3, 25.3, [(-0.8, 1.98, old)])
    for i, h in enumerate(((2.0, 3.0, -0.1, 1.8), (8.0, 9.9, -0.1, 1.95), (13, 14, -0.1, 1.8))): door(k, n, h, 0x6f625a, None, seed=('ln', i), deep=0.04, handle=0, leaves=2 if i == 1 else 1)
    wall(k, Face((21.3, -0.95), (21.3, -3.95)), 0, 3.0, [(-0.8, 2.65, old)], (), lambda s: 2.13 + 0.2 * s - 0.1); wall(k, Face((-4.0, -3.95), (-4.0, -0.95)), 0, 3.0, [(-0.8, 2.1, old)], (), lambda s: 2.02 - 0.16 * s)
    wall(k, Face((-4.0, -0.95), (0, -0.95)), 0, 4.0, [(-0.8, 1.5, old)])
    shed(k, [(4.0, -0.75, 1.46), (-4.2, -0.75, 1.46), (-4.2, -4.25, 2.2), (4.0, -4.25, 2.2)], 'eternit', 0.08, 0x8a7468, seed='l1', col=0x8b6f62, old=0x5f4b46, amt=0.9); shed(k, [(12.6, -0.75, 1.98), (4.0, -0.75, 1.98), (4.0, -4.25, 2.78), (12.6, -4.25, 2.78)], 'eternit', 0.08, 0x8a7468, seed='l2', col=0x8b6f62, old=0x5f4b46, amt=0.9)
    shed(k, [(21.5, -0.75, 2.0), (12.6, -0.75, 2.0), (12.6, -4.25, 2.8), (21.5, -4.25, 2.8)], 'eternit', 0.08, 0x9a948f, seed='l3', **ROOFS)
    # what leans on the barn: a crate, bricks in a pile, a shelf
    k.box('trim', 9.1, 9.9, 7.5, 8.0, -0.4, 0.45, 0x737983); k.box('brick', 8.35, 8.95, 7.5, 7.85, -0.4, 0.1, 0x8d5a4e); k.box('wood', 3.1, 3.75, 7.48, 7.8, -0.4, 0.55, 0xc5b190); k.box('wood', 3.14, 3.71, 7.8, 7.805, 0.02, 0.24, 0x5a4a3e); k.box('wood', 3.14, 3.71, 7.8, 7.805, 0.28, 0.5, 0x5a4a3e)


SHED = At(V, (-8151.86, 13728.75), (0.7192, 0.6949), 38.42)


def longshed(k):
    front, right, back, left = box4(0, 16.05, 0, 7.2); old = upright(0x8b8078, 0x5f5651, 'shed', 0.17, 0.3); green = plaster(0xb9cbb0, 0x94a48f, 'shg', 0.8, 0.5); conc = plaster(0xb0aaa3, 0x8d8782, 'shc', 0.7, 0.2); H = lambda r: 4.0 + 0.139 * r
    b = [(3.2, 4.4, 2.4, 3.1), (10.4, 11.6, 2.4, 3.1)]; wall(k, back, 0, 16.05, [(-0.9, 0.35, conc), (0.35, 4.0, old)], b)
    for i, h in enumerate(b): win(k, back, h, 0xb9b2a9, 0x9a9088, 0.08, 0.06, 2, seed=('sb', i))
    a = [(2.0, 2.95, -0.1, 2.0), (4.3, 5.7, 1.05, 1.95), (7.6, 9.0, 1.05, 1.95), (11.2, 12.6, 1.05, 1.95)]; wall(k, front, 0, 16.05, [(-0.9, 2.3, green)], a); wall(k, front, -0.04, 16.09, [(2.3, 5.0, old)], d=0.05); front.rect(k, 'wood', 0, 16.05, 2.28, 2.3, 0.05, 0x5f5651)
    door(k, front, a[0], 0x7f7067, 0xa49a90, 0.08, seed='sd')
    for i, h in enumerate(a[1:]): win(k, front, h, 0xe4e0da, 0x9fb096, 0.07, 0.1, 3, seed=('sf', i), sill=0xb0aaa3)
    d = [(0.55, 3.05, -0.1, 2.35), (3.95, 6.45, -0.1, 2.35)]; wall(k, left, 0, 7.2, [(-0.9, 2.5, conc)], d); wall(k, left, -0.02, 7.25, [(2.5, 5.2, old)], (), lambda s: H(s), 0.04)
    for i, h in enumerate(d): door(k, left, h, 0x77675d, 0x9a8c80, 0.1, seed=('sg', i), leaves=2, handle=0)
    wall(k, right, 0, 7.2, [(-0.9, 0.35, conc), (0.35, 5.2, old)], [(4.4, 5.4, 0.0, 2.0)], lambda s: H(7.2 - s)); door(k, right, (4.4, 5.4, 0.0, 2.0), 0x77675d, 0x9a8c80, 0.08, seed='sr')
    shed(k, [(16.4, -0.4, 4.08), (-0.4, -0.4, 4.08), (-0.4, 7.65, 5.2), (16.4, 7.65, 5.2)], 'eternit', 0.1, 0x9b928a, seed='shr', col=0xa09aa2, old=0x8fa07f, amt=0.9, tone=0.1)
    k.box('wall', 2.35, 2.85, 3.3, 3.8, 4.3, 5.65, 0x403d41); k.box('wall', 2.28, 2.92, 3.23, 3.87, 5.65, 5.74, 0x2f2d31)


GATE = At(V, (-8121.9, 13765.6), (0.76, -0.65), 37.75)


def gate(k):
    """The gate to Vahe tn: two leaves of silver pipe with rounded corners, a row of rings along the top and green panels crossed by bars; the drive's posts green."""
    silver, green, dark = 0xb9bcc0, 0x7fa38a, 0x54705e; f = Face((0, 0), (3.9, 0)); g = k.ground
    for s in (-0.08, 3.98): q = f.at(s, 0, 0); post(k, 'wall', q[0], q[1], g(q[0], q[1]) - 0.4, 1.55, 0.1, dark); k.box('wall', q[0] - 0.06, q[0] + 0.06, -0.06, 0.06, 1.55, 1.57, shade(dark, 0.8))
    for a, b in ((0.05, 1.92), (1.98, 3.85)):
        y0, y1, c = 0.12, 1.42, 0.2; P = lambda s, y: (s, 0, y); m = (a + b) / 2
        path = [P(a, y0), P(a, y1 - c), P(a + c * 0.3, y1 - c * 0.3), P(a + c, y1), P(b - c, y1), P(b - c * 0.3, y1 - c * 0.3), P(b, y1 - c), P(b, y0), P(a, y0)]; tube(k, path, 0.024, silver, 6, 'wall'); tube(k, [P(a, 1.17), P(b, 1.17)], 0.017, silver, 5)
        for i in range(9):
            x = a + 0.14 + (b - a - 0.28) * i / 8; tube(k, [(x + 0.085 * math.cos(math.pi * j / 4), 0, 1.285 + 0.085 * math.sin(math.pi * j / 4)) for j in range(9)], 0.008, silver, 4)
        for o in (1, -1): quad(k, 'wall', [P(a + 0.03, y0 + 0.04), P(b - 0.03, y0 + 0.04), P(b - 0.03, 1.14), P(a + 0.03, 1.14)], green if o > 0 else shade(green, 0.92), (0, o, 0))
        for i in range(4):
            y = 0.2 + 0.27 * i
            for r in (0.014, -0.014): beam(k, 'trim', (a + 0.03, r, y), (m, r, y + 0.2), 0.012, 0.022, silver, False); beam(k, 'trim', (m, r, y + 0.2), (b - 0.03, r, y), 0.012, 0.022, silver, False)
    k.box('trim', 1.86, 2.04, 0.02, 0.06, 0.7, 0.85, 0x6d6f74)


def spot(at):
    """The unit's own (s, r) of a place in the world."""
    return lambda x, z: (lambda d: (d[0] * at.t[0] + d[1] * at.t[1], d[0] * at.n[0] + d[1] * at.n[1]))((x - at.O[0], z - at.O[1]))


def canopy(k):
    """The red canopy over a long table between the house and the big maple."""
    g, W = k.ground, spot(CANOPY)
    # the canopy, 6.4 by 2.8 m, its cloth hanging over the rim
    A, B, C, D = [W(*p) for p in ((-8179.5, 13737.3), (-8176.5, 13743.3), (-8173.9, 13741.9), (-8176.9, 13735.9))]; y = g(*A); red = 0xb63349
    P = lambda x, z: tuple((a + (b - a) * x) * (1 - z) + (d + (c - d) * x) * z for a, b, c, d in zip(A, B, C, D))
    for i in range(4):
        for j in (0, 1): p = P(i / 3, j); post(k, 'trim', *p, y - 0.3, y + 2.15, 0.045, 0xd8d6d4)
    for i in range(6):
        for z0, z1, o in ((0, 0.5, -1), (0.5, 1, 1)):
            h = lambda x, z: y + (2.62 if z == 0.5 else 2.15) - 0.06 * math.sin(math.pi * 3 * x) ** 2; X = [(*P(a, z), h(a, z)) for a, z in ((i / 6, z0), ((i + 1) / 6, z0), ((i + 1) / 6, z1), (i / 6, z1))]; n = [b - a for a, b in zip(X[0], X[3])]
            for w in (1, -1): quad(k, 'wall', X, shade(red, 1.0 + 0.05 * (i % 2) if w > 0 else 0.7), (-n[0] * 0.3 * w, -n[1] * 0.3 * w, w) if o < 0 else (n[0] * 0.3 * w, n[1] * 0.3 * w, w))
        for z in (0, 1):
            X = [(*P(i / 6, z), y + 1.93), (*P((i + 1) / 6, z), y + 1.93), (*P((i + 1) / 6, z), y + 2.15), (*P(i / 6, z), y + 2.15)]; d = [a - b for a, b in zip(P(0.5, z), P(0.5, 0.5))]
            for w in (1, -1): quad(k, 'wall', X, shade(red, 0.92 if w > 0 else 0.7), (d[0] * w, d[1] * w, 0))
    c = P(0.5, 0.5); t = [b - a for a, b in zip(P(0, 0.5), P(1, 0.5))]; l = math.hypot(*t); t = [x / l for x in t]; R = lambda a, b: (c[0] + t[0] * a - t[1] * b, c[1] + t[1] * a + t[0] * b)
    L = lambda a, b, h: (*R(a, b), y + h)
    for b, h, w in ((0, 0.72, 0.36), (0.7, 0.42, 0.14), (-0.7, 0.42, 0.14)):                                                                       # (a long table and its benches)
        for i in range(3): beam(k, 'wood', L(-1.5, b + (i - 1) * w * 0.62, h), L(1.5, b + (i - 1) * w * 0.62, h), w * 0.55, 0.035, shade(0xa98a6c, 0.92 + 0.08 * i))
        for a in (-1.2, 1.2): beam(k, 'wood', L(a, b - w * 0.7, h - 0.05), L(a, b + w * 0.7, h - 0.05), 0.06, 0.05, 0x7d634d); q = R(a, b); post(k, 'wood', *q, y - 0.1, y + h - 0.05, 0.08, 0x7d634d)


def garden(k):
    """What stands in the garden: the slide, the swing, loungers, the pond, frames and beds, tables, an arch for the creeper."""
    g, W = k.ground, spot(GARDEN)
    # the slide
    p, q = W(-8155.1, 13759.2), W(-8153.4, 13761.1); y = g(*p); d = math.dist(p, q); e = [(b - a) / d for a, b in zip(p, q)]; X = lambda a, b, h: (p[0] + e[0] * a - e[1] * b, p[1] + e[1] * a + e[0] * b, y + h)
    prof = [(0.35, 1.18), (0.6, 1.1), (1.3, 0.62), (2.0, 0.24), (2.5, 0.16)]
    for (a0, h0), (a1, h1) in zip(prof, prof[1:]):
        for w in (1, -1): quad(k, 'wall', [X(a0, -0.2, h0), X(a1, -0.2, h1), X(a1, 0.2, h1), X(a0, 0.2, h0)], shade(0xc53a3e, 1 if w > 0 else 0.7), (e[0] * 0.4 * w, e[1] * 0.4 * w, w))
        for b in (-0.2, 0.2):
            for w in (1, -1): quad(k, 'wall', [X(a0, b, h0), X(a1, b, h1), X(a1, b, h1 + 0.13), X(a0, b, h0 + 0.13)], 0xcf4a48, (-e[1] * w, e[0] * w, 0))
    for b in (-0.21, 0.21): tube(k, [X(-0.25, b, -0.05), X(0.2, b, 1.2), X(0.35, b, 1.65)], 0.025, 0x4a68b4, 6, 'wall')
    for i in range(4): tube(k, [X(-0.18 + 0.1 * i, -0.21, 0.2 + 0.27 * i), X(-0.18 + 0.1 * i, 0.21, 0.2 + 0.27 * i)], 0.022, 0xe0b742, 5, 'wall')
    # the swing: two A's and a beam
    p, q = W(-8152.4, 13766.2), W(-8155.2, 13762.4); y = min(g(*p), g(*q)); d = math.dist(p, q); e = [(b - a) / d for a, b in zip(p, q)]; X = lambda a, b, h: (p[0] + e[0] * a - e[1] * b, p[1] + e[1] * a + e[0] * b, y + h)
    tube(k, [X(0, 0, 2.15), X(d, 0, 2.15)], 0.035, 0x8d9aa2, 7, 'wall')
    for a in (0, d):
        for b in (-0.75, 0.75): tube(k, [X(a, 0, 2.15), X(a, b, -0.1)], 0.028, 0x8d9aa2, 6, 'wall')
    for a in (d * 0.3, d * 0.68):
        for b in (-0.2, 0.2): tube(k, [X(a + b, 0, 2.13), X(a + b, 0.03, 0.5)], 0.007, 0x6a6a70, 4)
        beam(k, 'wall', X(a - 0.22, 0.03, 0.47), X(a + 0.22, 0.03, 0.47), 0.16, 0.025, 0x3e6fb0)
    # two loungers: white hoops with dark cloth
    p, q = W(-8151.6, 13751.4), W(-8150.2, 13753.4); y = g(*p); d = math.dist(p, q); e = [(b - a) / d for a, b in zip(p, q)]
    for o in (0, 0.95):
        X = lambda a, b, h: (p[0] + e[0] * a - e[1] * (b + o), p[1] + e[1] * a + e[0] * (b + o), y + h); prof = [(0.0, 0.92), (0.2, 0.8), (0.62, 0.42), (0.95, 0.3), (1.25, 0.4), (1.6, 0.38), (1.95, 0.16)]
        for (a0, h0), (a1, h1) in zip(prof, prof[1:]):
            for w in (1, -1): quad(k, 'wall', [X(a0, -0.27, h0), X(a1, -0.27, h1), X(a1, 0.27, h1), X(a0, 0.27, h0)], shade(0x3b3c42, 1 if w > 0 else 0.8), (0, 0, w))
        for b in (-0.3, 0.3): tube(k, [X(a, b, h) for a, h in prof], 0.018, 0xe6e4e0, 5, 'wall'); tube(k, [X(0.25, b, 0.02), X(0.5, b, 0.34), X(1.0, b, 0.62), X(1.5, b, 0.45), X(1.9, b, 0.03)], 0.016, 0xe6e4e0, 5, 'wall')
        for a in (0.28, 1.9): tube(k, [X(a, -0.3, 0.03), X(a, 0.3, 0.03)], 0.016, 0xe6e4e0, 5, 'wall')
    # the pond in its ring of stones, and the big stone by the loungers
    c = W(-8156.2, 13754.6); y = g(*c); ring = [(c[0] + 1.15 * math.cos(a) * (1 + 0.12 * math.sin(3 * a)), c[1] + 0.85 * math.sin(a)) for a in [2 * math.pi * i / 14 for i in range(14)]]
    poly(k, [(*p, y + 0.05) for p in ring], 0x2f4650, (0, 0, 1), 'glass')
    for i, p in enumerate(ring): stone(k, p, y, 0.17 + 0.1 * rnd('pond', i), ('pond', i), mix(0x9a9088, 0xb9a79c, rnd('pc', i)))
    stone(k, W(-8152.4, 13750.6), y - 0.1, 0.62, 'big', 0xa8958c, 0.9)
    frames(k, W, GARDEN, ((-8161.8, 13761.9, 0.76, -0.65, 2.0, 1.1, 0.35, True, 0xa39a90), (-8159.4, 13764.2, 0.76, -0.65, 1.6, 1.0, 0.3, True, 0xa39a90), (-8161.7, 13749.4, 0.72, 0.69, 1.4, 0.8, 0.5, False, 0xb6cc62)))
    # a bistro table with two chairs under the arch the creeper has
    o = W(-8153.6, 13748.4); y = g(*o); turned(k, [(0.32, y + 0.7), (0.32, y + 0.72), (0.0001, y + 0.725)], 14, 0x6d6460, *o, to='wall')
    for i in range(3): a = 2 * math.pi * i / 3; tube(k, [(o[0] + 0.04 * math.cos(a), o[1] + 0.04 * math.sin(a), y + 0.7), (o[0] + 0.27 * math.cos(a), o[1] + 0.27 * math.sin(a), y)], 0.011, 0x544c4a, 4)
    for w in (-1, 1):
        x = (o[0] + 0.72 * w, o[1] + 0.2 * w)
        for i in range(5): beam(k, 'wood', (x[0] - 0.18, x[1] - 0.17 + 0.085 * i, y + 0.44), (x[0] + 0.18, x[1] - 0.17 + 0.085 * i, y + 0.44), 0.06, 0.015, 0x8a7566)
        for s, r in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)): tube(k, [(x[0] + s, x[1] + r, y), (x[0] + s, x[1] + r, y + (0.85 if s * w > 0 else 0.44))], 0.009, 0x544c4a, 4)
        for h in (0.66, 0.78): beam(k, 'wood', (x[0] + 0.18 * w, x[1] - 0.18, y + h), (x[0] + 0.18 * w, x[1] + 0.18, y + h), 0.012, 0.06, 0x8a7566)
    # stepping stones from the house down the lawn
    for i in range(7): c = W(-8163.4 + 1.05 * i, 13741.6 + 0.85 * i); y = g(*c); poly(k, [(c[0] + 0.24 * math.cos(a) * (0.85 + 0.3 * rnd('st', i, j)), c[1] + 0.24 * math.sin(a) * (0.85 + 0.3 * rnd('st', i, j)), y + 0.035) for j, a in enumerate([2 * math.pi * j / 7 for j in range(7)])], mix(0xa9a29b, 0x938b85, rnd('sc', i)), (0, 0, 1), 'wall')


def frames(k, W, at, L):
    """Frames with glass lids (lid), beds of planks (None) and a box (False): x, z, the way it lies, its length, width and height."""
    g = k.ground
    for x, z, tx, tz, a, b, h, lid, col in L:
        o = W(x, z); y = g(*o); e = (tx * at.t[0] + tz * at.t[1], tx * at.n[0] + tz * at.n[1]); X = lambda s, r, h_: (o[0] + e[0] * s - e[1] * r, o[1] + e[1] * s + e[0] * r, y + h_)
        for s0, r0, s1, r1 in ((-a / 2, b / 2, a / 2, b / 2), (a / 2, b / 2, a / 2, -b / 2), (a / 2, -b / 2, -a / 2, -b / 2), (-a / 2, -b / 2, -a / 2, b / 2)): beam(k, 'wood' if lid is not False else 'wall', X(s0, r0, -0.15), X(s1, r1, -0.15), 0.05, h + 0.15, col)
        inner = 0x5b483e if lid is None else 0x6f8a93 if lid else 0xc3d66f; quad(k, 'glass' if lid else 'wall', [X(-a / 2, -b / 2, h - (0.03 if lid is None else -0.02)), X(a / 2, -b / 2, h - (0.03 if lid is None else -0.02)), X(a / 2, b / 2, h - (0.03 if lid is None else -0.02)), X(-a / 2, b / 2, h - (0.03 if lid is None else -0.02))], inner, (0, 0, 1))
        if lid:
            for i in range(4): beam(k, 'trim', X(-a / 2 + a * i / 3, -b / 2, h + 0.02), X(-a / 2 + a * i / 3, b / 2, h + 0.02), 0.04, 0.025, 0xd8d4cc)


def beds(k): frames(k, spot(BEDS), BEDS, [(x, z, 0.76, -0.65, 3.4, 1.2, 0.3, None, 0x8d7a68) for x, z in ((-8144.0, 13768.5), (-8139.6, 13764.7), (-8142.3, 13770.5), (-8137.9, 13766.7))])


def stone(k, c, y, R, seed, col, flat=0.7, to='wall'):
    """A field stone, half in the ground."""
    n, m = 8, 4; v = []; f = []
    for j in range(m + 1):
        a = math.pi / 2 * j / m - 0.25 * (j == 0)
        for i in range(n): b = 2 * math.pi * i / n; w = R * (0.84 + 0.3 * rnd(seed, i, j)); v.append((c[0] + w * math.cos(a) * math.cos(b), c[1] + w * math.cos(a) * math.sin(b), y - 0.05 + R * flat * max(-0.2, math.sin(a)) * (0.9 + 0.2 * rnd(seed, j))))
    for j in range(m):
        for i in range(n):
            q = [v[j * n + i], v[j * n + (i + 1) % n], v[(j + 1) * n + (i + 1) % n], v[(j + 1) * n + i]]; o = (sum(p[0] for p in q) / 4 - c[0], sum(p[1] for p in q) / 4 - c[1], sum(p[2] for p in q) / 4 - y + 0.05)
            if j == m - 1: q = q[:3]
            quad(k, to, q, shade(col, 0.86 + 0.24 * rnd(seed, i, j, 'c')), o)


GARDEN = At(V, (-8156, 13756), (0.8825, -0.4704), 38.3)
CANOPY = At(V, (-8176.7, 13739.6), (0.8825, -0.4704), 38.3)
BEDS = At(V, (-8141, 13767.6), (0.76, -0.65), 38.2)
FENCE = At(V, (-8147.9, 13729.3), (-8.6, -6.6), 38.6)


def boards(k): fence(k, [(-1.6, 0), (12.2, 0)], k.ground, 1.55, 0x83786e, 'level', 'vf', 2.3, 0x5c524c, board=0.15, gap=0.05, over=0.04)


FOOTING = At(V, (-8131, 13707), (0.7027, 0.7115), 38.3)
SPRUCE = At(V, (-8169.85, 13735.6), (0.8825, -0.4704), 38.3)
CLOUDS = ((-0.75, 0.1, 0.95), (0.62, 0.35, 0.8), (-0.2, -0.55, 1.18), (0.35, -0.15, 1.5), (-0.4, 0.45, 1.42), (0.02, 0.05, 1.86))       # (src/world/rongu/gardens.js plants a clump on each)


def footing(k):
    """The white foundation of a house not built yet, at the corner of the mown field: walls as low as a knee, one across the middle."""
    W = spot(FOOTING); P = [W(*p) for p in ((-8134.07, 13699.76), (-8126.31, 13707.62), (-8131.77, 13713.02), (-8135.26, 13709.49), (-8135.41, 13707.51), (-8138.62, 13704.26))]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0: P.reverse()
    top, w, n, col = max(k.ground(*p) for p in P) + 0.42, 0.3, len(P), 0xd9d5cd
    lay = slabs(col, 1.25, 0.24, 'ft', 0.05, 0.006, 0.86, old=0xb9b1a4, off=0.4)
    for i in range(n):
        a, b, c = P[i], P[(i + 1) % n], P[(i + 2) % n]; f = Face(a, b); bend = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]); e = f.len + (w if bend > 0 else -w)
        f.block(k, 'wall', 0, e, -w, -0.004, -0.5, top, col, 0.012); lay(k, f, 0, min(e, f.len), top - 0.62, top - 0.014, [], None, 0.0)
    a, b = [tuple((p + q) / 2 for p, q in zip(P[i], P[j])) for i, j in ((0, 1), (3, 4))]; Face(a, b).block(k, 'wall', 0.25, Face(a, b).len - 0.25, -w / 2, w / 2, -0.5, top - 0.004, shade(col, 0.97), 0.012)


def stems(k):
    """The garden spruce cut in clouds: bare bent stems from one foot, a clump's twigs at the end of each."""
    W = lambda x, z: spot(SPRUCE)(-8169.85 + x, 13735.6 + z); y = k.ground(0, 0); bark = 0x7a5f4e
    tube(k, [(0, 0, y - 0.2), (0.05, 0.03, y + 0.35), (-0.04, 0.05, y + 0.85), (0.03, 0.0, y + 1.75)], 0.055, bark, 7, 'wood')
    for i, (x, z, h) in enumerate(CLOUDS[:-1]):
        s, r = W(x, z); y0 = y + 0.18 + 0.13 * i; m = 0.55
        tube(k, [(0, 0.02, y0), (s * 0.35, r * 0.35, y0 + (h - y0 + y) * 0.2), (s * 0.8, r * 0.8, y0 + (h - y0 + y) * m), (s, r, y + h)], 0.03, shade(bark, 0.9 + 0.05 * i), 6, 'wood')


VAHE = [unit('house', HOUSE, vahe8, (6.7, 5, 0), (-3, 17, -3, 14)), unit('barn', BARN, redbarn, (9, 2, 0), (-6, 24, -7, 12)), unit('shed', SHED, longshed, (8, 3.6, 0), (-3, 19, -4, 11)), unit('gate', GATE, gate, (2, 0, 0), (-2, 6, -3, 3)),
        unit('boards', FENCE, boards, (5.3, 0, 0), (-3, 14, -2, 2)), unit('garden', GARDEN, garden, (0, 0, 0), (-14, 14, -14, 14)), unit('canopy', CANOPY, canopy, (0, 0, 0), (-6, 6, -6, 6)),
        unit('beds', BEDS, beds, (0, 0, 0), (-8, 8, -5, 5)), unit('footing', FOOTING, footing, (0, 0, 0), (-8, 8, -8, 8)), unit('stems', SPRUCE, stems, (0, 0, 0), (-2, 2, -2, 2))]


# ================================================================== Põllu tn 9: the cream house with the brown dormer, its garage and the dark fence
L = Ground('vahe', (-8200.0, 13690.0), (-0.6821, 0.7312), 39.0)
P9, P9G, P9F = At(L, (-8198.94, 13697.44), (-0.6821, 0.7312), 38.84), At(L, (-8198.75, 13681.05), (0.7043, 0.7099), 39.31), At(L, (-8194.6, 13674.8), (-0.707, 0.707), 39.2)
RUSTY = dict(col=0x7b6460, old=0x9a4f42, amt=0.55, tone=0.12)


def pollu9(k):
    ruf, foot = plaster(0xd3c5a8, 0xa99882, 'p9', 0.7, 0.8), plaster(0x9b938d, 0x7b7470, 'p9f', 0.7, 0.3); s0, S, R = 2.05, 11.41, 9.36; brown = lap(0x7d5647, 0x5e4038, 'p9d', 0.13, 0.12)
    H = lambda r: 3.75 + 1.171 * r if r < 4.78 else 9.35 - 1.2227 * (r - 4.78); front, right, back, left = Face((s0, R), (S, R)), Face((S, R), (S, 0)), Face((S, 0), (s0, 0)), Face((s0, 0), (s0, R)); lo = -0.8
    a = [(0.6, 1.1, 1.05, 2.45), (2.85, 4.2, 1.05, 2.4), (6.3, 7.5, 1.05, 2.4)]
    wall(k, front, 0, S - s0, [(lo, 0.35, foot), (0.35, 3.62, ruf)], a)
    for i, (h, u) in enumerate(zip(a, (1, 3, 2))): win(k, front, h, WHITE, 0xddd6c8, 0.11, 0.12, u, seed=('p9', i), sill=0xb9b2a8, blind=0.0 if i else 0.2)
    g = [(5.0, 6.25, 4.6, 5.8), (2.1, 3.35, 1.05, 2.35), (7.0, 7.9, 1.05, 2.35)]; wall(k, right, 0, R, [(lo, 0.35, foot), (0.35, 9.3, ruf)], g, top(lambda s: H(R - s) - 0.1, R - 4.78))
    for i, h in enumerate(g): win(k, right, h, WHITE, 0xddd6c8, 0.1, 0.12, 2, seed=('p9g', i), sill=0xb9b2a8)
    e = [(3.3, 4.5, 4.6, 5.8), (1.4, 2.5, 1.05, 2.35)]; wall(k, left, 0, R, [(lo, 0.35, foot), (0.35, 9.3, ruf)], e, top(lambda s: H(s) - 0.1, 4.78))
    for i, h in enumerate(e): win(k, left, h, WHITE, 0xddd6c8, 0.1, 0.12, 2, seed=('p9l', i), sill=0xb9b2a8)
    b = [(1.4, 2.6, 1.05, 2.35), (4.6, 5.8, 1.05, 2.35), (7.2, 8.1, 1.3, 2.2)]; wall(k, back, 0, S - s0, [(lo, 0.35, foot), (0.35, 3.62, ruf)], b)
    for i, h in enumerate(b): win(k, back, h, WHITE, 0xddd6c8, 0.1, 0.12, 2, seed=('p9b', i), sill=0xb9b2a8)
    # the roof, dark to the street and rusty at the back
    x0, x1, y = s0 - 0.35, S + 0.4, H; R0, R1 = -0.45, R + 0.4
    slope(k, [(x0, R1, y(R1)), (x1, R1, y(R1)), (x1, 4.78, 9.35), (x0, 4.78, 9.35)], 'eternit', (0, 1.22, 1), 'p9r', 0x575054, 0x6d625f, 0.12); slope(k, [(x1, R0, y(R0)), (x0, R0, y(R0)), (x0, 4.78, 9.35), (x1, 4.78, 9.35)], 'eternit', (0, -1.17, 1), 'p9q', **RUSTY)
    eaves(k, x0, x1, R0, R1, 4.78, y, s0, S, 0, R, 0xc9c0b2, ridge=0x55494a)
    chimney(k, 6.9, 5.25, 0.62, 0.5, 8.4, 10.25, 0xa3604e, 0x8d8580)
    # the dormer
    d0, d1, rf = 4.95, 8.45, 8.35; f = Face((d0, rf), (d1, rf)); top_ = lambda r: 6.42 + 0.3 * (8.95 - r); w = (0.75, 2.75, 4.9, 6.1)
    wall(k, f, 0, d1 - d0, [(4.6, 6.5, brown)], [w]); win(k, f, w, WHITE, 0x6a463b, 0.09, 0.08, 3, seed='p9dw', sill=0x6a463b)
    for fc, way in ((Face((d0, 5.9), (d0, rf)), 0), (Face((d1, rf), (d1, 5.9)), 1)):
        r_ = (lambda s: 5.9 + s) if not way else (lambda s: rf - s); P = [(s, H(r_(s)) - 0.05) for s in (0, fc.len)]; Q = [(fc.len, top_(r_(fc.len)) - 0.1), (0, top_(r_(0)) - 0.1)]
        fc.quad(k, 'wood', [(s, 0, yy) for s, yy in P + Q], [0x68463b, 0x7d5647, 0x7d5647, 0x68463b])
    shed(k, [(d0 - 0.3, 8.95, top_(8.95)), (d1 + 0.3, 8.95, top_(8.95)), (d1 + 0.3, 5.85, top_(5.85)), (d0 - 0.3, 5.85, top_(5.85))], 'eternit', 0.1, 0x5d4138, seed='p9dr', col=0x575054, old=0x6d625f, sides=(1, 1, 0, 1))
    # the porch at its corner, under a hipped roof
    pf, pl = Face((-0.15, R - 0.05), (s0, R - 0.05)), Face((-0.15, 5.6), (-0.15, R - 0.05)); pw = (1.2, 1.75, 1.0, 2.2); pd = (0.55, 1.45, 0.05, 2.1)
    wall(k, pf, 0, pf.len, [(lo, 0.35, foot), (0.35, 2.6, ruf)], [pd]); wall(k, pl, 0, pl.len, [(lo, 0.35, foot), (0.35, 2.6, ruf)], [pw]); wall(k, Face((s0, 5.6), (-0.15, 5.6)), 0, 2.2, [(lo, 0.35, foot), (0.35, 2.6, ruf)])
    door(k, pf, pd, 0x7b4f3f, 0xddd6c8, 0.08, seed='p9door', style='panel', glass=(0.2, 0.8, 0.55, 0.9)); win(k, pl, pw, WHITE, 0xddd6c8, 0.09, 0.1, seed='p9pw', sill=0xb9b2a8); k.box('wall', 0.3, 1.4, R - 0.05, R + 0.75, -0.3, 0.05, 0xa29b94)
    c = [(-0.5, R + 0.3, 2.55), (-0.5, 5.25, 2.55), (s0, 5.25, 2.55), (s0, R + 0.3, 2.55)]; t0, t1 = (s0, 6.5, 3.35), (s0, R - 1.0, 3.35)
    for P_, o in (((c[0], c[3], t1, t1), (0, 1, 1.5)), ((c[1], c[0], t1, t0), (-1, 0, 1.5)), ((c[2], c[1], t0, t0), (0, -1, 1.5))): slope(k, list(P_), 'eternit', o, 'p9p', waves=0, **RUSTY)
    for p, q, o in ((c[0], c[3], (0, 1, 0)), (c[1], c[0], (-1, 0, 0)), (c[2], c[1], (0, -1, 0))): quad(k, 'wall', [(p[0], p[1], 2.42), (q[0], q[1], 2.42), (q[0], q[1], 2.57), (p[0], p[1], 2.57)], 0x7f6558, o)
    quad(k, 'wall', [(x, r, 2.43) for x, r, _ in c], 0xb5aa9c, (0, 0, -1)); pf.rect(k, 'trim', 1.62, 1.86, 1.75, 1.95, 0.01, 0x3e5fae)
    # the dish on the gable, the pipe at the corner
    q = right.at(3.4, 0.28, 6.55); beam(k, 'trim', right.at(3.4, 0, 6.5), q, 0.03, 0.03, 0x8d8b90); dish(k, q, (0.6, 0.62, 0.4), 0.36)
    trough(k, (x0 + 0.05, R1 + 0.06, y(R1) - 0.04), (x1 - 0.05, R1 + 0.06, y(R1) - 0.04), 0x9c9694); spout(k, x1 - 0.2, R1 + 0.06, y(R1) - 0.04, 0.1, 0x9c9694, (S - 0.1, R + 0.07), (0, 1))


def eaves(k, a, b, R0, R1, rm, y, s0, s1, r0, r1, col, t=0.1, ridge=None, verge=0.16, ends=(1, 1)):
    """The boards round a gable roof laid with two slopes of its own: its edges, what is seen from under it, the ridge."""
    un = shade(col, 0.8)
    for r, q, w in ((R0, r0, -1), (R1, r1, 1)): quad(k, 'wall', [(a, r, y(r) - t), (b, r, y(r) - t), (b, q, y(q) - t), (a, q, y(q) - t)], un, (0, 0, -1)); quad(k, 'wall', [(a, r, y(r) - t - 0.05), (b, r, y(r) - t - 0.05), (b, r, y(r)), (a, r, y(r))], col, (0, w, 0))
    for s, w, wl, on in ((a, -1, s0, ends[0]), (b, 1, s1, ends[1])):
        if not on: continue
        for p, q in ((R0, rm), (rm, R1)):
            quad(k, 'wall', [(s, p, y(p) - verge), (s, q, y(q) - verge), (s, q, y(q) + 0.01), (s, p, y(p) + 0.01)], col, (w, 0, 0)); quad(k, 'wall', [(s, p, y(p) - t), (s, q, y(q) - t), (wl, q, y(q) - t), (wl, p, y(p) - t)], un, (0, 0, -1)); quad(k, 'wall', [(s - 0.04 * w, p, y(p) - verge), (s - 0.04 * w, q, y(q) - verge), (s, q, y(q) - verge), (s, p, y(p) - verge)], un, (0, 0, -1))
    if ridge is not None:
        for w, r in ((-1, rm - 0.17), (1, rm + 0.17)): m = abs(y(rm) - y(r)); quad(k, 'wall', [(a, rm, y(rm) + 0.055), (b, rm, y(rm) + 0.055), (b, r, y(r) + 0.045), (a, r, y(r) + 0.045)], shade(ridge, 1.0 if w > 0 else 0.92), (0, w * m, 0.17))


def dish(k, c, way, R, col=0xd9d7d2):
    """A satellite dish at c looking the way given."""
    l = math.sqrt(sum(x * x for x in way)); w = [x / l for x in way]; a = (-w[1], w[0], 0.0); m = math.hypot(*a[:2]); a = tuple(x / m for x in a); b = (w[1] * a[2] - w[2] * a[1], w[2] * a[0] - w[0] * a[2], w[0] * a[1] - w[1] * a[0])
    P = lambda q, h, i: tuple(c[j] + w[j] * h + (a[j] * math.cos(2 * math.pi * i / 12) + b[j] * math.sin(2 * math.pi * i / 12)) * q for j in range(3))
    for (q0, h0), (q1, h1) in (((0, 0.05), (R * 0.6, 0.08)), ((R * 0.6, 0.08), (R, 0.16))):
        for i in range(12):
            X = [P(q0, h0, i), P(q0, h0, i + 1), P(q1, h1, i + 1), P(q1, h1, i)] if q0 else [P(0, h0, i), P(q1, h1, i + 1), P(q1, h1, i)]
            for o in (1, -1): quad(k, 'trim', X, shade(col, 1 if o > 0 else 0.8), tuple(x * o for x in w))
    tube(k, [P(R * 0.9, 0.12, 9), tuple(c[j] + w[j] * 0.45 for j in range(3))], 0.012, 0x7b7a80, 4)


def garage9(k):
    front, right, back, left = box4(0, 14.43, 0, 4.82); H = lambda r: 2.76 + 0.236 * r; low, up_ = plaster(0xc6c1b9, 0x9b958e, 'g9', 0.8, 0.5), upright(0xb8b2a8, 0x8c857c, 'g9u', 0.18, 0.2)
    a = [(1.0, 3.6, 0.0, 2.1), (4.6, 5.5, 0.0, 2.0), (7.0, 8.3, 1.1, 1.9), (9.4, 11.9, 0.0, 2.1)]; wall(k, front, 0, 14.43, [(-0.8, 2.2, low), (2.2, 3.85, up_)], a)
    for i in (0, 1, 3): door(k, front, a[i], 0x7a3a30, 0x9c9289, 0.08, seed=('g9', i), leaves=1 if i == 1 else 2, handle=0)
    win(k, front, a[2], 0x7a3a30, None, deep=0.1, us=2, seed='g9w', sill=0xa8a29a)
    w = (1.6, 3.3, 1.15, 1.85); wall(k, left, 0, 4.82, [(-0.8, 2.05, low)], [w]); wall(k, left, -0.02, 4.86, [(2.05, 4.0, up_)], (), lambda s: H(s) - 0.05, 0.03); win(k, left, w, 0xb9b3aa, 0x8f3f36, 0.09, 0.1, 2, seed='g9l')
    wall(k, right, 0, 4.82, [(-0.8, 2.05, low), (2.05, 4.0, up_)], (), lambda s: H(4.82 - s) - 0.05); b = [(3.0, 4.0, 1.4, 2.0), (9.5, 10.5, 1.4, 2.0)]; wall(k, back, 0, 14.43, [(-0.8, 2.7, low)], b)
    for i, h in enumerate(b): win(k, back, h, 0xb9b3aa, None, deep=0.1, us=2, seed=('g9b', i))
    shed(k, [(14.6, -0.55, 2.68), (-0.45, -0.55, 2.68), (-0.45, 5.3, 4.06), (14.6, 5.3, 4.06)], 'eternit', 0.1, 0x9b948b, seed='g9r', col=0x8c898b, old=0x77806f, amt=0.8); chimney(k, 11.6, 2.4, 0.4, 0.4, 3.2, 4.55, 0xa3604e, 0x8d8580)
    # the lower end to the field, whitewashed under a rusty roof
    f2, r2, b2 = Face((14.43, 4.6), (17.4, 4.6)), Face((17.4, 4.6), (17.4, 0.2)), Face((17.4, 0.2), (14.43, 0.2)); wh = plaster(0xcfd3d6, 0xa4a8aa, 'g9e', 0.7, 0.6)
    for f_, h in ((f2, 2.25), (r2, 2.35), (b2, 2.25)): wall(k, f_, 0, f_.len, [(-0.7, h, wh)], (), (lambda s: 2.32 - 0.05 * s) if f_ is r2 else None)
    shed(k, [(17.75, 4.95, 2.12), (17.75, -0.2, 2.12), (14.4, -0.2, 2.5), (14.4, 4.95, 2.5)], 'eternit', 0.08, 0x8b6a5c, seed='g9e', col=0x8a6656, old=0x6a4a42, amt=0.8)


DARK = 0x3d4550


def fence9(k):
    """The fence of broad dark boards to the street, its gate of narrow ones, boxes of yellow flowers on it; the post box at the hedge's far corner."""
    g = k.ground; y = lambda s: g(s, 0)
    fence(k, [(0, 0), (6.6, 0)], g, 1.36, DARK, 'level', 'f9a', 2.2, 0x343b45, 'wall', board=0.16, gap=0.045, over=0.0); fence(k, [(12.4, 0), (14.9, 0)], g, 1.36, DARK, 'level', 'f9b', 2.5, 0x343b45, 'wall', board=0.16, gap=0.045, over=0.0)
    fence(k, [(6.6, 0), (11.3, 0)], g, 1.4, shade(DARK, 1.1), 'level', 'f9c', 2.35, 0x343b45, 'wall', board=0.085, gap=0.03, over=0.0); fence(k, [(11.38, 0), (12.32, 0)], g, 1.4, shade(DARK, 1.1), 'level', 'f9d', 1.0, 0x343b45, 'wall', board=0.085, gap=0.03, over=0.0)
    f = Face((0, 0), (15, 0)); f.block(k, 'trim', 11.6, 11.85, 0.03, 0.06, y(11.7) + 1.0, y(11.7) + 1.2, 0xe2dfd8, 0.004); f.block(k, 'trim', 11.36, 11.62, 0.03, 0.12, y(11.7) + 0.55, y(11.7) + 0.92, 0x35302f, 0.01)
    for s in (1.4, 6.1, 13.6):
        h = y(s) + 1.1; k.box('wood', s - 0.42, s + 0.42, 0.03, 0.22, h, h + 0.2, 0x5a5250)
        for i in range(7): tuft(k, s - 0.36 + 0.12 * i, 0.125, h + 0.18, 0.2, 0x7e9152, 5, ('box', s, i), 0.02, 0.6, 0xe9bd3a)
    # the post box and the stone at the corner of the garden
    W = spot(P9F); p = W(-8228.9, 13708.9); h = g(*p); post(k, 'wood', *p, h - 0.3, h + 0.85, 0.08, 0x7a4b3b); k.box('wall', p[0] - 0.2, p[0] + 0.2, p[1] - 0.13, p[1] + 0.13, h + 0.8, h + 1.3, 0x8a4a36); k.box('wall', p[0] - 0.24, p[0] + 0.24, p[1] - 0.17, p[1] + 0.17, h + 1.3, h + 1.33, 0x6f3b2c); k.box('trim', p[0] - 0.14, p[0] + 0.14, p[1] + 0.13, p[1] + 0.135, h + 1.18, h + 1.21, 0xd8cfc2)


def corner9(k):
    g, W = k.ground, spot(P9C); c = W(-8231.2, 13705.8); stone(k, c, g(*c), 0.55, 'p9', 0xa8a09a, 0.6)
    # the little greenhouse in the garden behind, white frames
    p = W(-8189.0, 13713.6); y = g(*p); f = 0xdcdad6
    for s in (-1.4, -0.7, 0, 0.7, 1.4):
        for r in (-1, 1): tube(k, [(p[0] + s, p[1] + r, y - 0.1), (p[0] + s, p[1] + r, y + 1.35), (p[0] + s, p[1], y + 2.0)], 0.022, f, 4, 'wall')
    for r, h in ((-1, 0.05), (1, 0.05), (-1, 1.35), (1, 1.35), (0, 2.0)): tube(k, [(p[0] - 1.4, p[1] + r, y + h), (p[0] + 1.4, p[1] + r, y + h)], 0.022, f, 4, 'wall')
    for r in (-1, 1):
        quad(k, 'clear', [(p[0] - 1.4, p[1] + r, y), (p[0] + 1.4, p[1] + r, y), (p[0] + 1.4, p[1] + r, y + 1.35), (p[0] - 1.4, p[1] + r, y + 1.35)], 0xc3d0d2, (0, r, 0)); quad(k, 'clear', [(p[0] - 1.4, p[1] + r, y + 1.35), (p[0] + 1.4, p[1] + r, y + 1.35), (p[0] + 1.4, p[1], y + 2.0), (p[0] - 1.4, p[1], y + 2.0)], 0xcdd8da, (0, r, 1))
    for s in (-1.4, 1.4): poly(k, [(p[0] + s, p[1] - 1, y), (p[0] + s, p[1] + 1, y), (p[0] + s, p[1] + 1, y + 1.35), (p[0] + s, p[1], y + 2), (p[0] + s, p[1] - 1, y + 1.35)], 0xc3d0d2, (s, 0, 0), 'clear')


P9C = At(L, (-8210, 13710), (-0.6821, 0.7312), 39.0)
POLLU9 = [unit('house', P9, pollu9, (6, 5, 0), (-3, 14, -3, 13)), unit('garage', P9G, garage9, (8, 2.4, 0), (-3, 20, -3, 8)), unit('fence', P9F, fence9, (7, 0, 0), (-2, 17, -2, 2)), unit('corner', P9C, corner9, (0, 0, 0), (-10, 24, -12, 20))]


# ================================================================== the old timber house at the corner of Pargi and Kooli (Pargi tn 7a) with its barn, and the substation across
O = Ground('pargi7', (-8250.0, 13555.0), (0.5135, 0.8581), 44.0)
TIMBER, TIMOLD = 0xb4ada6, 0x857c76
P7, P7B, SUB = At(O, (-8228.24, 13546.08), (0.5135, 0.8581), 43.86), At(O, (-8212.7, 13535.1), (0.5306, 0.8476), 43.13), At(O, (-8290.82, 13569.41), (0.7647, -0.6444), 44.38)
OLDROOF = dict(col=0x8f8885, old=0x966e60, amt=0.5, tone=0.14)


def worn_win(k, f, h, seed, us=2, col=0xa7a09a, broken=(), cas=None, casw=0.09, sill=True):
    """An old window: grey frames, here and there a pane gone or a board in its place."""
    win(k, f, h, col, cas if cas is not None else 0x8d847e, casw, 0.07, us, seed=(seed, 'w'), sill=0x857c76 if sill else None, foot=False,
        pane=lambda i, j: ('wall', 0x16131a, None) if (i, j) in broken else ('glass', 0x3a4558, 0x5b6c80))


def timber7(k):
    log, up_ = lap(TIMBER, TIMOLD, 'p7', 0.15, 0.24, lean=0.018), upright(0xb9b2a7, 0x90867b, 'p7g', 0.16, 0.22); front, right, back, left = box4(0, 12.19, 0, 9.08); lo = -0.4; st = plaster(0x8f8882, 0x6d6763, 'p7s', 0.8, 0.2, 'stone')
    H = lambda r: 3.17 + 0.955 * r if r < 4.7 else 7.66 - 0.905 * (r - 4.7)
    a = [(0.95, 1.95, 1.05, 2.4), (3.85, 4.85, 1.0, 2.4), (6.75, 7.75, 0.95, 2.4), (9.75, 10.9, 0.95, 2.42)]
    wall(k, front, 0, 12.19, [(-0.9, 0.2, st), (0.2, 3.6, log)], a)
    for i, h in enumerate(a): worn_win(k, front, h, ('p7', i), 2, broken=(((0, 0),) if i == 1 else ()), sill=i in (0,)); front.block(k, 'wood', h[0] - 0.2, h[1] + 0.2, 0, 0.05, h[3] + 0.09, h[3] + 0.19, 0x8d847e, 0.006)
    front.rect(k, 'wall', a[2][0] + 0.06, a[2][1] - 0.06, 1.0, 1.75, -0.055, 0xcfcac4)                                       # (a sheet of white board behind the third)
    g = [(1.7, 2.6, 1.0, 2.35), (5.9, 6.8, 1.0, 2.35)]; gh = lambda s: H(s) - 0.1
    wall(k, left, 0, 9.08, [(-0.9, 0.2, st), (0.2, 3.35, log)], g, top(gh, 4.7)); wall(k, left, 0, 9.08, [(3.35, 7.6, up_)], [(4.0, 4.9, 3.6, 5.6)], top(gh, 4.7), 0.03); left.block(k, 'wood', 0, 9.08, 0.02, 0.09, 3.28, 3.38, 0x7f766c, 0.01)
    for i, h in enumerate(g): worn_win(k, left, h, ('p7l', i))
    door(k, left, (4.0, 4.9, 3.6, 5.6), 0xb0a89e, None, seed='p7hatch', deep=0.03, handle=0, d=0.03)
    g2 = [(2.2, 3.1, 1.0, 2.35), (6.2, 7.1, 1.0, 2.35), (4.2, 5.0, 4.5, 5.5)]; wall(k, right, 0, 9.08, [(-0.9, 0.2, st), (0.2, 3.35, log), (3.35, 7.6, up_)], g2, top(lambda s: H(9.08 - s) - 0.1, 4.38))
    for i, h in enumerate(g2): worn_win(k, right, h, ('p7r', i), broken=((1, 0),) if i == 2 else ())
    b = [(2.0, 3.0, 1.0, 2.35), (5.2, 6.15, 0.2, 2.2), (8.3, 9.3, 1.0, 2.35)]; wall(k, back, 0, 12.19, [(-0.9, 0.2, st), (0.2, 3.05, log)], b); worn_win(k, back, b[0], 'p7b0'); worn_win(k, back, b[2], 'p7b1'); door(k, back, b[1], 0x857a70, 0x8d847e, seed='p7bd', handle=0)
    for f_, s in ((front, 0.0), (front, 12.09), (left, 0.0), (left, 8.98), (right, 0.0), (right, 8.98), (back, 0.0), (back, 12.09)): f_.block(k, 'wood', s, s + 0.1, 0, 0.035, 0.15, 3.0, 0x8b827b, 0.004)
    x0, x1, R0, R1 = -0.35, 12.55, -0.45, 9.55
    slope(k, [(x0, R1, H(R1)), (x1, R1, H(R1)), (x1, 4.7, 7.66), (x0, 4.7, 7.66)], 'eternit', (0, 0.9, 1), 'p7a', **OLDROOF); slope(k, [(x1, R0, H(R0)), (x0, R0, H(R0)), (x0, 4.7, 7.66), (x1, 4.7, 7.66)], 'eternit', (0, -0.95, 1), 'p7c', **OLDROOF); eaves(k, x0, x1, R0, R1, 4.7, H, 0, 12.19, 0, 9.08, 0x857c74, t=0.12, ridge=0x7a7070)
    # the wide dormer to the road, two windows of three lights in it
    d0, d1, rf = 2.85, 8.35, 8.3; f = Face((d0, rf), (d1, rf)); T_ = lambda r: 6.24 + 0.355 * (8.95 - r); w = [(0.4, 2.15, 4.75, 6.05), (3.15, 4.95, 4.75, 6.05)]; dw = upright(0xbeb7b1, 0x988f89, 'p7d', 0.14, 0.18)
    wall(k, f, 0, d1 - d0, [(4.3, 6.4, dw)], w); f.block(k, 'wood', -0.03, d1 - d0 + 0.03, 0, 0.05, 4.42, 4.52, 0x9b928b, 0.006)
    for i, h in enumerate(w): worn_win(k, f, h, ('p7d', i), 3, 0xbab4ae, ((0, 0),) if i == 0 else ())
    for fc, r_ in ((Face((d0, 5.55), (d0, rf)), lambda s: 5.55 + s), (Face((d1, rf), (d1, 5.55)), lambda s: rf - s)):
        n = 9
        for i in range(n):
            s0_, s1_ = fc.len * i / n, fc.len * (i + 1) / n; fc.quad(k, 'wood', [(s0_, 0, H(r_(s0_)) - 0.05), (s1_, 0, H(r_(s1_)) - 0.05), (s1_, 0, T_(r_(s1_)) - 0.1), (s0_, 0, T_(r_(s0_)) - 0.1)], mix(0x9f978f, 0x7d746e, rnd('p7c', i)))
    shed(k, [(d0 - 0.45, 8.95, T_(8.95)), (d1 + 0.45, 8.95, T_(8.95)), (d1 + 0.45, 5.45, T_(5.45)), (d0 - 0.45, 5.45, T_(5.45))], 'eternit', 0.1, 0x857c74, seed='p7dr', sides=(1, 1, 0, 1), **OLDROOF)


def barn7(k):
    old = upright(0xb8b1aa, 0x8c837d, 'b7', 0.16, 0.22); front, right, back, left = box4(0, 10.27, 0, 10.44); H = lambda r: 2.78 + 0.335 * r if r < 3.4 else 3.92 + 1.02 * (r - 3.4) if r < 6.9 else 7.49 - 0.9 * (r - 6.9); lo = -0.9
    a = [(1.4, 3.6, 1.2, 2.1), (6.3, 8.6, 0.6, 2.7)]; wall(k, front, 0, 10.27, [(lo, 4.25, old)], a); worn_win(k, front, a[0], 'b7a', 3, 0xb5aea8, ((0, 0),)); door(k, front, a[1], 0xb3aca3, None, seed='b7d', leaves=2, handle=0, deep=0.03)
    gh = top(lambda s: H(s) - 0.1, 3.4, 6.9); wall(k, left, 0, 10.44, [(lo, 7.45, old)], [(6.3, 7.4, 4.3, 5.9), (7.6, 9.6, 0.5, 2.7), (4.2, 5.2, 0.9, 2.6)], gh)
    door(k, left, (6.3, 7.4, 4.3, 5.9), 0xa9a198, None, seed='b7h', deep=0.03, handle=0); door(k, left, (7.6, 9.6, 0.5, 2.7), 0xb3aca3, None, seed='b7g', leaves=2, handle=0, deep=0.03); door(k, left, (4.2, 5.2, 0.9, 2.6), 0xa9a198, None, seed='b7i', handle=0, deep=0.03)
    wall(k, right, 0, 10.44, [(lo, 7.45, old)], (), top(lambda s: H(10.44 - s) - 0.1, 3.54, 7.04)); wall(k, back, 0, 10.27, [(lo, 2.7, old)], [(3.0, 5.4, 0.3, 2.4)]); door(k, back, (3.0, 5.4, 0.3, 2.4), 0xa9a198, None, seed='b7b', leaves=2, handle=0, deep=0.03)
    x0, x1, R1 = -0.3, 10.6, 10.85; kw = dict(OLDROOF); tar = dict(col=0x44464c, old=0x5a5c62, amt=0.6, tone=0.1); rust = dict(col=0xa0685a, old=0x8a8480, amt=0.8, tone=0.1)
    for i, (p, q, m, c) in enumerate(((x0, 0.9, 'eternit', kw), (0.9, 2.15, 'felt', tar), (2.15, x1, 'eternit', kw))): slope(k, [(p, R1, H(R1)), (q, R1, H(R1)), (q, 6.9, 7.49), (p, 6.9, 7.49)], m, (0, 0.9, 1), ('b7r', i), **c)
    for i, (p, q, m, c) in enumerate(((x1, 6.4, 'eternit', kw), (6.4, 5.2, 'felt', tar), (5.2, x0, 'eternit', kw))): slope(k, [(p, 3.4, 3.92), (q, 3.4, 3.92), (q, 6.9, 7.49), (p, 6.9, 7.49)], m, (0, -1.02, 1), ('b7s', i), **c)
    slope(k, [(x1, -0.4, H(-0.4)), (x0, -0.4, H(-0.4)), (x0, 3.42, 3.94), (x1, 3.42, 3.94)], 'eternit', (0, -0.335, 1), 'b7t', **rust)
    un, ed = 0x6c645e, 0x857c74
    for s, w, wl in ((x0, -1, 0), (x1, 1, 10.27)):
        for p, q in ((-0.4, 3.4), (3.4, 6.9), (6.9, R1)): quad(k, 'wall', [(s, p, H(p) - 0.15), (s, q, H(q) - 0.15), (s, q, H(q) + 0.01), (s, p, H(p) + 0.01)], ed, (w, 0, 0)); quad(k, 'wall', [(s, p, H(p) - 0.1), (s, q, H(q) - 0.1), (wl, q, H(q) - 0.1), (wl, p, H(p) - 0.1)], un, (0, 0, -1))
    for r, q, w in ((R1, 10.44, 1), (-0.4, 0, -1)): quad(k, 'wall', [(x0, r, H(r) - 0.13), (x1, r, H(r) - 0.13), (x1, r, H(r)), (x0, r, H(r))], ed, (0, w, 0)); quad(k, 'wall', [(x0, r, H(r) - 0.1), (x1, r, H(r) - 0.1), (x1, q, H(q) - 0.1), (x0, q, H(q) - 0.1)], un, (0, 0, -1))
    # its dormer: three dark lights under a roof patched with tar and rusty sheet
    d0, d1, rf = 2.4, 8.5, 10.1; f = Face((d0, rf), (d1, rf)); T_ = lambda r: 6.02 + 0.4 * (10.55 - r); w = [(0.35, 2.6, 4.7, 5.85), (3.4, 5.6, 4.7, 5.85)]; wall(k, f, 0, d1 - d0, [(4.2, 6.1, old)], w)
    for i, h in enumerate(w): worn_win(k, f, h, ('b7w', i), 3, 0x8f8780, ((0, 0), (1, 0)) if i == 0 else ((2, 0),))
    for fc, r_ in ((Face((d0, 7.75), (d0, rf)), lambda s: 7.75 + s), (Face((d1, rf), (d1, 7.75)), lambda s: rf - s)): fc.quad(k, 'wood', [(s, 0, y) for s, y in ((0, H(r_(0)) - 0.05), (fc.len, H(r_(fc.len)) - 0.05), (fc.len, T_(r_(fc.len)) - 0.1), (0, T_(r_(0)) - 0.1))], 0x8a817a)
    e = [d0 - 0.35, d0 + 1.0, d0 + 2.6, d0 + 3.9, d1 + 0.35]
    for i, (p, q) in enumerate(zip(e, e[1:])): shed(k, [(p, 10.55, T_(10.55)), (q, 10.55, T_(10.55)), (q, 7.7, T_(7.7)), (p, 7.7, T_(7.7))], ('eternit', 'eternit', 'felt', 'eternit')[i], 0.09, ed, seed=('b7e', i), sides=(1, i == 3, 0, i == 0), **(kw, rust, tar, kw)[i])
    pt = k.ground(1.2, 11.6); post(k, 'wood', 1.2, 11.6, pt - 0.3, pt + 1.1, 0.12, 0xbab5ae)


def tower(k):
    """The substation: a tower of yellow brick with one side plastered grey, a flat roof, insulators under it."""
    front, right, back, left = box4(0, 4.9, 0, 4.25); yel, gr = plaster(0xd6a262, 0xb07f4c, 'sub', 0.7, 0.8, 'brick'), plaster(0xaaa39c, 0x8a837d, 'subg', 0.8, 0.8); a = (1.6, 2.9, 0.1, 2.3); v = [(2.0, 2.9, 5.6, 6.1)]
    wall(k, front, 0, 4.9, [(-0.7, 7.5, yel)], [a, v[0]]); wall(k, left, 0, 4.25, [(-0.7, 7.5, yel)], v); wall(k, right, 0, 4.25, [(-0.7, 7.5, gr)], [(0.8, 1.9, 0.1, 2.2)]); wall(k, back, 0, 4.9, [(-0.7, 7.5, yel)], v)
    door(k, front, a, 0x8b8f94, None, seed='sub', leaves=2, style='plain', to='wall'); door(k, right, (0.8, 1.9, 0.1, 2.2), 0x8b8f94, None, seed='subd', style='plain', to='wall')
    for f_ in (front, left, back):
        T.hollow(k, f_, *v[0], 0, 0.15, 0xb88b56); f_.rect(k, 'wall', *v[0], -0.15, 0x37343a)
        for i in range(5): f_.block(k, 'trim', v[0][0], v[0][1], -0.12, -0.05, v[0][2] + 0.1 * i, v[0][2] + 0.1 * i + 0.03, 0x8d8a88, 0.006)
    k.box('wall', -0.35, 5.25, -0.35, 4.6, 7.5, 7.72, 0xaaa49e); k.box('wall', -0.3, 5.2, -0.3, 4.55, 7.72, 7.78, 0x6d686a)
    front.block(k, 'trim', 3.3, 3.8, 0.0, 0.03, 1.4, 1.8, 0xe0b437, 0.004); right.rect(k, 'trim', 2.6, 2.95, 1.3, 1.65, 0.01, 0xe0b437)
    for f_, y in ((left, 6.7), (right, 6.7)):
        f_.block(k, 'trim', 0.6, 3.6, 0.05, 0.13, y, y + 0.1, 0x6a6a70, 0.005)
        for i in range(4): q = f_.at(0.8 + 0.85 * i, 0.09, 0); turned(k, [(0.03, y + 0.1), (0.055, y + 0.16), (0.03, y + 0.2), (0.055, y + 0.26), (0.0001, y + 0.32)], 7, 0xc9c4bf, q[0], q[1], to='trim')
        for s in (0.9, 3.3): q = f_.at(s, 0.03, 0); k.box('trim', q[0] - 0.03, q[0] + 0.03, q[1] - 0.03, q[1] + 0.03, y - 0.3, y + 0.05, 0x6a6a70)
    for r in (0.6, 0.95, 1.3): tube(k, [right.at(3.0 + r * 0.4, 0.05, -0.3), right.at(3.0 + r * 0.4, 0.05, 6.7)], 0.03, 0xc3bfb9, 5)
    q = right.at(4.9, 0.6, 0); y = k.ground(q[0], q[1]); k.box('wall', q[0] - 0.4, q[0] + 0.4, q[1] - 0.6, q[1] + 0.6, y - 0.1, y + 1.35, 0x9aa09c); k.box('wall', q[0] - 0.45, q[0] + 0.45, q[1] - 0.65, q[1] + 0.65, y + 1.35, y + 1.42, 0x858b88)


def rail7(k):
    """What is left of an old rail fence on the way in to it."""
    g = k.ground
    for i in range(3):
        a, b = (2.4 * i, 0.12 * (i % 2)), (2.4 * i + 2.3, 0.12 * ((i + 1) % 2)); ya, yb = g(*a), g(*b); post(k, 'wood', *a, ya - 0.3, ya + 1.15 - 0.1 * i, 0.11, 0x8f867e)
        for h in ((0.95, 0.5) if i < 2 else (0.35,)): tube(k, [(*a, ya + h), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (ya + yb) / 2 + h - 0.04), (*b, yb + h - 0.1 * (i == 1))], 0.045, 0x9a9189, 6, 'wood')


RAIL = At(O, (-8238.5, 13535.5), (0.6, -0.8), 44.2)
PARGI7 = [unit('house', P7, timber7, (6, 4.5, 0), (-3, 15, -3, 12)), unit('barn', P7B, barn7, (5, 5, 0), (-3, 13, -3, 14)), unit('tower', SUB, tower, (2.5, 2, 0), (-3, 8, -3, 7)), unit('rails', RAIL, rail7, (3, 0, 0), (-2, 9, -2, 2))]


FILES = {'vahe': VAHE, 'pollu9': POLLU9, 'pargi7': PARGI7}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
