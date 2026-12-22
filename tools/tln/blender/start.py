"""The kiosk shelter by the Pirita laps' start (Martin, 22 Dec 2026: "then the spawn area"), as street photos of 2025 and the
Land Board's air photos show it: a long thin roof with a green sheet-metal edge on four stone pillars, the snack kiosk
under its north end, benches under it, and at its other end the tall curved wall of thin limestone slabs.

    /path/to/python-with-bpy tools/tln/blender/start.py        (writes public/data/tln/bake/start.bin; a minute)

In the shelter's own frame (src/world/tln/velodroom.js: u metres along its middle line from SH0 to SH1, v to the west, where
the road and the start are), y over its ground. Where the game's plain walls stood its walls stand: what stops a car is
velodroom.js's own.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from parts import Kit, dim, mixed, write

SH0, SH1, ARC, AR = (-951.5, 26.0), (-942.8, 49.0), (-936.5, 49.5), 6.0
L = math.hypot(SH1[0] - SH0[0], SH1[1] - SH0[1]); DX, DZ = (SH1[0] - SH0[0]) / L, (SH1[1] - SH0[1]) / L
uv = lambda x, z: ((x - SH0[0]) * DX + (z - SH0[1]) * DZ, -(x - SH0[0]) * DZ + (z - SH0[1]) * DX)       # (v: a quarter turn on from u)
LIME, LIME_OLD, CAP, MOSS, GREEN = 0xc9c2b4, 0xa39d8f, 0x8f8b82, 0x8b9470, 0x6f9c80
CONC, FELT, WOOD, WHITE = 0xaeaaa2, 0x85837f, 0x9a6b45, 0xe6e4de
TOP = 2.65                                                    # (the walls' height under the roof)


def wavy(a, b): return 0.5 + 0.5 * math.sin(a * 1.31 + b * 0.77) * math.sin(a * 0.43 - b * 1.19 + 0.8)


def stone(top, foot=0.0):
    def c(u, v, y):
        q = mixed(LIME, LIME_OLD, 0.75 * wavy(u * 0.9 + y, v * 0.9 + 2)); q = mixed(q, MOSS, 0.4 * wavy(u + 9, v * 0.8 - y) * (1 if top - y < 0.5 else 0.2))
        return dim(q, 0.72 + 0.28 * min(1, max(0, (y - foot) / 0.9)))
    return c


def wall(k, a, b, out, y0, y1, holes=(), part='drystone', s0=0.0):
    """A stone wall's face from a to b, in pieces of a metre or so, left open at holes [(from, to, y0, y1)...] along it."""
    l = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    ss = sorted({0.0, l, *[l * i / max(1, round(l / 1.1)) for i in range(1, max(1, round(l / 1.1)))], *[x for h in holes for x in h[:2]]})
    ys = sorted({y0, y1, *[y for y in (0.25, 0.95, 1.8) if y0 < y < y1], *[x for h in holes for x in h[2:]]})
    for i in range(len(ss) - 1):
        for j in range(len(ys) - 1):
            if ss[i + 1] - ss[i] < 1e-3 or ys[j + 1] - ys[j] < 1e-3: continue
            sm, ym = (ss[i] + ss[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(h[0] < sm < h[1] and h[2] < ym < h[3] for h in holes): continue
            P = lambda s, y: (a[0] + d[0] * s, a[1] + d[1] * s, y)
            k.face(part, [P(ss[i], ys[j]), P(ss[i + 1], ys[j]), P(ss[i + 1], ys[j + 1]), P(ss[i], ys[j + 1])], stone(y1), (*out, 0),
                   uv=[(s0 + ss[i], ys[j]), (s0 + ss[i + 1], ys[j]), (s0 + ss[i + 1], ys[j + 1]), (s0 + ss[i], ys[j + 1])])


def block(k, u0, u1, v0, v1, y0, y1, holes=(), top=False):
    wall(k, (u0, v1), (u1, v1), (0, 1), y0, y1, holes); wall(k, (u1, v0), (u0, v0), (0, -1), y0, y1, s0=3.1)
    wall(k, (u0, v0), (u0, v1), (-1, 0), y0, y1, s0=1.3); wall(k, (u1, v1), (u1, v0), (1, 0), y0, y1, s0=5.2)
    if top: k.face('concrete', [(u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)], CAP, (0, 0, 1))


def shelter():
    k = Kit(seed=5); Y = -0.4
    # the kiosk: its window open on the road's side, a counter, the shutter half rolled up, light and shelves inside
    W0, W1, S0, S1 = 2.75, 6.1, 1.0, 2.2
    block(k, 0, 8.6, -1.55, 1.55, Y, TOP, holes=[(W0, W1, S0, S1)])
    B = 0.35                                                  # (how deep the room shows: its back wall at v 0.35)
    k.face('lamp', [(W0, B, S0), (W1, B, S0), (W1, B, S1), (W0, B, S1)], lambda u, v, y: 0xe6c595 if y > 1.6 else 0xb98f63, (0, 1, 0), lit=True)       # (the light inside falls on it)
    for u, o in ((W0, 1), (W1, -1)): k.face('plaster', [(u, B, S0), (u, 1.55, S0), (u, 1.55, S1), (u, B, S1)], 0xcfc3ae, (o, 0, 0))
    k.face('plaster', [(W0, B, S1), (W1, B, S1), (W1, 1.55, S1), (W0, 1.55, S1)], 0xa89c88, (0, 0, -1))
    k.face('lamp', [(W0 + 0.5, 0.7, S1 - 0.01), (W1 - 0.5, 0.7, S1 - 0.01), (W1 - 0.5, 0.82, S1 - 0.01), (W0 + 0.5, 0.82, S1 - 0.01)], 0xffe9bd, (0, 0, -1), lit=True)
    k.face('wood', [(W0, B, S0 + 0.02), (W1, B, S0 + 0.02), (W1, 1.55, S0 + 0.02), (W0, 1.55, S0 + 0.02)], 0xb9966e, (0, 0, 1))
    for y in (1.42, 1.78):
        k.box('wood', W0 + 0.1, W1 - 0.1, B, B + 0.16, y, y + 0.025, 0xb08a62)
        u = W0 + 0.2
        while u < W1 - 0.25:                                   # (bottles, cups and boxes on the shelves)
            c = k.rnd.choice((0xc46f5e, 0xd9b45c, 0x6f94b8, 0x7fae88, 0xe4e2da, 0xa9785a)); h, w = k.rnd.uniform(0.12, 0.24), k.rnd.uniform(0.05, 0.11)
            if k.rnd.random() < 0.8: k.box('plaster', u, u + w, B + 0.03, B + 0.12, y + 0.025, y + 0.025 + h, c)
            u += w + k.rnd.uniform(0.015, 0.09)
    k.box('metal', 4.9, 5.35, B + 0.2, B + 0.55, S0 + 0.02, S0 + 0.42, 0x8d9196)                                # (the coffee machine, the till)
    k.box('metal', 3.1, 3.4, 0.9, 1.15, S0 + 0.02, S0 + 0.24, 0x3b4046)
    k.box('metal', W0 - 0.12, W1 + 0.12, 1.45, 1.92, S0 - 0.05, S0 + 0.01, 0xbfc2c4, skip='')                # the counter
    for u in (W0 + 0.2, (W0 + W1) / 2, W1 - 0.2): k.bar('metal', (u, 1.56, S0 - 0.35), (u, 1.86, S0 - 0.06), 0.035, 0.035, 0x7d8286, 'az')
    n = 7                                                      # the shutter's slats, rolled half way up, its box over them
    for i in range(n):
        y = S1 - 0.055 * i; k.face('metal', [(W0, 1.47, y - 0.055), (W1, 1.47, y - 0.055), (W1, 1.5, y - 0.01), (W0, 1.5, y - 0.01)], 0xdcdad4, (0, 1, 0.2)); k.face('metal', [(W0, 1.5, y - 0.01), (W1, 1.5, y - 0.01), (W1, 1.47, y), (W0, 1.47, y)], 0x9d9b95, (0, 0.6, 1))
    for u in (W0, W1): k.box('metal', u - 0.05, u + 0.05, 1.48, 1.6, S0 - 0.02, S1 + 0.05, 0xc9c8c2)
    k.box('metal', W0 - 0.05, W1 + 0.05, 1.5, 1.64, S1, S1 + 0.07, 0xc9c8c2, skip='')
    # its door in the wall away from the road
    k.box('metal', 6.9, 7.85, -1.6, -1.55, -0.1, 2.02, 0x7f8f88); k.box('metal', 6.82, 7.93, -1.58, -1.55, -0.1, 2.1, 0xd2d1cb); k.box('metal', 7.65, 7.72, -1.66, -1.6, 0.95, 1.02, 0x4b5057, skip='')
    # the end wall; the low wall past the kiosk with its cap
    block(k, 22.05, 24.55, -1.55, 1.55, Y, TOP)
    block(k, -2.8, 0.0, 1.13, 1.57, Y, 0.96); u = -2.86
    while u < -0.05: w = min(-0.0 - u, k.rnd.uniform(0.5, 0.8)); k.box('drystone', u + 0.006, u + w - 0.006, 1.06, 1.64, 0.96, 1.04 + k.rnd.uniform(-0.01, 0.012), dim(CAP, k.rnd.uniform(1.1, 1.3)), skip=''); u += w
    # the pillars of the same stone, each on a foot
    for u in (9.3, 13.1, 16.9, 20.4): block(k, u - 0.3, u + 0.3, 0.6, 1.4, Y, TOP); k.box('concrete', u - 0.38, u + 0.38, 0.52, 1.48, Y, 0.07, CONC)
    # the roof: a slab on beams that falls a little to the road, its green edge, the felt with its seams, a gutter pipe
    U0, U1, V0, V1 = -0.55, 25.1, -1.95, 2.0; und = lambda v: TOP + 0.13 - 0.03 * (v - V0); T = 0.2
    k.face('concrete', [(U0, V0, und(V0)), (U1, V0, und(V0)), (U1, V1, und(V1)), (U0, V1, und(V1))], lambda u, v, y: dim(0xb9b5ab, 0.9 + 0.1 * wavy(u, v)), (0, 0, -1))
    m = 13
    for i in range(m):
        a, b = U0 + (U1 - U0) * i / m, U0 + (U1 - U0) * (i + 1) / m
        k.face('concrete', [(a, V0, und(V0) + T), (b, V0, und(V0) + T), (b, V1, und(V1) + T), (a, V1, und(V1) + T)], lambda u, v, y: dim(FELT, 0.9 + 0.2 * wavy(u * 1.7, v * 1.3)), (0, 0, 1))
        if i: k.bar('concrete', (a, V0, und(V0) + T + 0.006), (a, V1, und(V1) + T + 0.006), 0.09, 0.012, dim(FELT, 0.82), 'az')
    u = 8.9
    while u < 22: k.bar('wood', (u, V0 + 0.05, und(V0) - 0.07), (u, V1 - 0.05, und(V1) - 0.07), 0.1, 0.16, 0xa58a68); u += 1.31
    for v in (0.72, 1.28): k.bar('wood', (8.6, v, und(v) - 0.2), (22.05, v, und(v) - 0.2), 0.12, 0.14, 0x94775a, 'az')
    for a, b in (((U0, V0), (U1, V0)), ((U1, V0), (U1, V1)), ((U1, V1), (U0, V1)), ((U0, V1), (U0, V0))):
        o = (1, 0) if a[0] == b[0] == U1 else (-1, 0) if a[0] == b[0] else (0, 1) if a[1] == V1 else (0, -1); e = 0.05
        lo, hi = (lambda v: und(v) - 0.09), (lambda v: und(v) + T + 0.07); q = lambda p, d: (p[0] + o[0] * d, p[1] + o[1] * d)
        n = 1 if a[0] == b[0] else 10
        for i in range(n):
            p0, p1 = [tuple(a[j] + (b[j] - a[j]) * t for j in (0, 1)) for t in (i / n, (i + 1) / n)]; g = dim(GREEN, k.rnd.uniform(0.94, 1.05))
            k.face('metal', [(*q(p0, e), lo(p0[1])), (*q(p1, e), lo(p1[1])), (*q(p1, e), hi(p1[1])), (*q(p0, e), hi(p0[1]))], g, (*o, 0))
            k.face('metal', [(*q(p0, e), hi(p0[1])), (*q(p1, e), hi(p1[1])), (*q(p1, -0.22), hi(p1[1]) - 0.05), (*q(p0, -0.22), hi(p0[1]) - 0.05)], dim(g, 1.06), (0, 0, 1))
            k.face('metal', [(*q(p0, e), lo(p0[1])), (*q(p1, e), lo(p1[1])), (*q(p1, 0), lo(p1[1]) + 0.05), (*q(p0, 0), lo(p0[1]) + 0.05)], dim(g, 0.6), (0, 0, -1))
    k.tube('metal', [(22.0, 1.9, und(1.9) - 0.05), (22.0, 1.66, TOP - 0.2), (22.0, 1.63, 0.1), (22.0, 1.75, 0.02)], 0.045, dim(GREEN, 0.95), 8)
    # benches of two planks between the pillars, on the side away from the road
    for a, b in ((9.8, 12.6), (13.6, 16.4), (17.4, 19.9)):
        for v in (-1.12, -0.95): k.box('wood', a, b, v - 0.075, v + 0.075, 0.42, 0.465, dim(WOOD, k.rnd.uniform(0.94, 1.08)), skip='')
        for u in (a + 0.3, b - 0.3): k.box('concrete', u - 0.09, u + 0.09, -1.2, -0.86, -0.1, 0.42, CONC)
    # the sign's box on the roof (its faces are the game's own pictures), on two legs
    k.box('metal', 3.78, 5.42, 0.38, 0.832, TOP + 0.43, TOP + 1.47, 0xd9894a, skip='')
    for u in (4.1, 5.1): k.box('metal', u - 0.03, u + 0.03, 0.55, 0.61, TOP + 0.2, TOP + 0.45, 0x6c7075)
    k.shade(1.8, 40, 0.82, ground=0.0)
    return k


def curved():
    """The tall wall from the shelter's end round towards the road: thin slabs laid in long courses, a dark cap."""
    k = Kit(seed=9); n, H, Y, w = 18, 2.2, -0.4, 0.25; al = 0.0
    at = lambda t, r: uv(ARC[0] + r * math.cos(math.pi - t * math.pi / 2), ARC[1] + r * math.sin(math.pi - t * math.pi / 2))
    hi = lambda t: H - 0.1 * t
    ys = [Y, 0.2, 0.9, 1.6]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; m = (t0 + t1) / 2; c = uv(*ARC); p = at(m, AR); o = (p[0] - c[0], p[1] - c[1]); l = math.hypot(*o); o = (o[0] / l, o[1] / l)
        for r, s in ((AR + w, 1), (AR - w, -1)):
            a, b = at(t0, r), at(t1, r); q = math.hypot(b[0] - a[0], b[1] - a[1]) if s > 0 else q
            for j in range(4):
                y0, y1 = (ys[j],) * 2, ((ys[j + 1],) * 2 if j < 3 else (hi(t0), hi(t1)))
                k.face('drystone', [(*a, y0[0]), (*b, y0[1]), (*b, y1[1]), (*a, y1[0])], stone(H), (o[0] * s, o[1] * s, 0), uv=[(al, y0[0]), (al + q, y0[1]), (al + q, y1[1]), (al, y1[0])])
        al += q
        A, B, C, D = at(t0 + 0.002, AR + w + 0.05), at(t1 - 0.002, AR + w + 0.05), at(t1 - 0.002, AR - w - 0.05), at(t0 + 0.002, AR - w - 0.05); h = 0.075 + k.rnd.uniform(-0.008, 0.012); col = mixed(dim(CAP, k.rnd.uniform(0.9, 1.1)), MOSS, k.rnd.uniform(0, 0.3))
        Y0, Y1 = hi(t0), hi(t1)
        k.face('concrete', [(*A, Y0 + h), (*B, Y1 + h), (*C, Y1 + h), (*D, Y0 + h)], col, (0, 0, 1))
        for P, Q, s in ((A, B, 1), (D, C, -1)): k.face('concrete', [(*P, Y0 - 0.01), (*Q, Y1 - 0.01), (*Q, Y1 + h), (*P, Y0 + h)], dim(col, 0.9), (o[0] * s, o[1] * s, 0))
        T = (B[0] - A[0], B[1] - A[1], 0)
        k.face('concrete', [(*B, Y1), (*C, Y1), (*C, Y1 + h), (*B, Y1 + h)], dim(col, 0.6), T); k.face('concrete', [(*A, Y0), (*D, Y0), (*D, Y0 + h), (*A, Y0 + h)], dim(col, 0.6), tuple(-x for x in T))
    # its two ends
    for t, s in ((0, -1), (1, 1)):
        a, b = at(t, AR + w), at(t, AR - w); e = 1e-2; q0, q1 = at(t, AR), at(t - s * e, AR); T = (q0[0] - q1[0], q0[1] - q1[1], 0)
        k.face('drystone', [(*a, Y), (*b, Y), (*b, hi(t)), (*a, hi(t))], stone(H), T)
    return k.shade(1.4, 32, 0.8, ground=0.0)


if __name__ == '__main__':
    write('start', dict(shelter=shelter(), curved=curved()))
