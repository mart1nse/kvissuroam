"""Ruskeasuo, the burger hut at the tram terminus (24 Dec 2026). In the real world a hamburger place kept the tram drivers' old break hut by the terminus on Mannerheimintie, and
was for years where the evening's cars and motorcycles stopped at night; the city's map has no house there now, an open yard. Built from that story, not from a picture of it:
the hut in the trams' own green and cream with a round front, lit all night, its terrace a stage the cars park their noses against, TAIVAS (heaven) in tube on the roof under a
burger with wings and a halo, an old tram at the terrace's end as the dining room, TAIVAS on its blind; and on the back wall, in worn paint, what the hut was.
    <Blender python> tools/hel/blender/cars_taivas.py"""
import math
from contextlib import contextmanager

from carbikes import bike
from carlife import AMBER, CREAM, CYAN, DARK, LIME, Life, M, PINK, RED, STEEL, WARM, WHITE, WOOD, dim, hold, mixed

L = Life('cars_taivas', (-2405.5, 6152.0)); GREEN, IVORY, CHROME, ROSE = 0x2f7a5c, 0xf3e6c4, 0xd6dade, 0xe9b9b4
T = L.T(-2405.5, 6152.0, 90); F = T.small(); Y = 15.42                        # (u runs south, v west to the street; the ground heaves up by a metre right here, the terrace lies over it)
gy = lambda u, v: M.ground(-2405.5 - v, 6152.0 + u); W = lambda u, v: (-2405.5 - v, 6152.0 + u)


@contextmanager
def on(y):
    """What is set down meanwhile stands on a floor at y, not on the ground."""
    g = M.ground; M.ground = lambda x, z: y
    try: yield
    finally: M.ground = g


# ---- the terrace: boards on a skirt, steps cut into its front, a platform's length of it on along the tram
S0, S1 = -2.3, 0.8                                                             # (the steps, from u to u)
def boards(u0, u1, v0, v1, w=0.3):
    n = max(1, round((v1 - v0) / w))
    for i in range(n):
        a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; cut = u0 + (u1 - u0) * (0.3 + 0.4 * ((i * 7) % 5) / 5)
        for j, (p, q) in enumerate(((u0, cut), (cut, u1))): T.face('wood', [(p, a + 0.01, Y), (q, a + 0.01, Y), (q, b, Y), (p, b, Y)], dim(0xb59a80, 0.86 + 0.2 * ((i * 13 + j * 5) % 7) / 7), (0, 0, 1))
boards(-8.5, S0, -6.8, 5.5); boards(S1, 8.5, -6.8, 5.5); boards(S0, S1, -0.4, 3.6); boards(8.5, 20.6, 0.22, 3.2)
edge = [(-8.5, -6.8), (-8.5, 5.5), (S0, 5.5), (S0, 3.6), (S1, 3.6), (S1, 5.5), (8.5, 5.5), (8.5, 3.2), (20.6, 3.2), (20.6, 0.22), (8.5, 0.22), (8.5, -6.8), (-8.5, -6.8)]
for i, (a, b) in enumerate(zip(edge, edge[1:])):
    l = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (-d[1], d[0]); n = max(1, round(l / 2.2)); hold(0.6)
    if i == 3: continue
    for j in range(n):
        p, q = ((a[0] + d[0] * l * t, a[1] + d[1] * l * t) for t in (j / n, (j + 1) / n)); g0, g1 = min(gy(*p), Y - 0.3) - 0.2, min(gy(*q), Y - 0.3) - 0.2
        T.face('boards', [(*p, g0), (*q, g1), (*q, Y - 0.16), (*p, Y - 0.16)], lambda u, v, y: dim(GREEN, 0.78 if y < Y - 0.3 else 1.0), (*o, 0))
    T.face('wood', [(a[0], a[1], Y - 0.18), (b[0], b[1], Y - 0.18), (b[0] + o[0] * 0.03, b[1] + o[1] * 0.03, Y), (a[0] + o[0] * 0.03, a[1] + o[1] * 0.03, Y)], IVORY, (*o, 0.1)); hold(1.0)
L.S.slab([W(*p) for p in edge[:-1]], Y); L.S.wall(*[W(*p) for p in edge], top=Y + 0.9, both=True)
n = 7
for i in range(n):                                                             # (the steps)
    y0, y1, v0 = Y - (i + 1) * 0.175, Y - i * 0.175, 3.6 + i * 0.29
    T.face('wood', [(S0, v0, y0), (S1, v0, y0), (S1, v0, y1), (S0, v0, y1)], IVORY, (0, 1, 0)); T.face('wood', [(S0, v0, y0), (S1, v0, y0), (S1, v0 + 0.29, y0), (S0, v0 + 0.29, y0)], 0xb59a80, (0, 0, 1))
for s in (S0, S1): T.face('boards', [(s, 3.6, Y - 1.5), (s, 5.5, Y - 1.5), (s, 5.5, Y), (s, 3.6, Y)], GREEN, (1 if s == S0 else -1, 0, 0))
def rail(p, q, ends=True):
    l = math.hypot(q[0] - p[0], q[1] - p[1]); m = max(1, round(l / 1.9)); A = lambda t, y: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, y)
    for i in range(m + 1): F.bar('metal', A(i / m, Y), A(i / m, Y + 0.95), 0.045, 0.045, CHROME, skip='az')
    for h, r in ((0.95, 0.03), (0.5, 0.014), (0.24, 0.014)): F.bar('metal', A(0, Y + h), A(1, Y + h), r * 2, r * 2, CHROME, skip='az')
for p, q in (((-8.4, -2.6), (-8.4, 5.4)), ((-8.4, 5.4), (S0 - 0.05, 5.4)), ((S0 - 0.05, 5.4), (S0 - 0.05, 3.7)), ((S1 + 0.05, 3.7), (S1 + 0.05, 5.4)), ((S1 + 0.05, 5.4), (8.4, 5.4)), ((8.4, 5.4), (8.4, 3.1)), ((8.4, 3.1), (20.5, 3.1)), ((20.5, 3.1), (20.5, 0.4))): rail(p, q)
for p, q in (((-8.5, 5.56), (S0, 5.56)), ((S1, 5.56), (8.5, 5.56)), ((8.5, 3.26), (20.6, 3.26))): L.tube(T, [(*p, Y - 0.26), (*q, Y - 0.26)], CYAN, 0.02)
for u in (-6.4, -4.2, 2.6, 4.7, 6.8, 10.5, 13.4, 16.3, 19.2): L.pool(*W(u, (5.5 if u < 8 else 3.2) + 1.0), 1.7, CYAN, 0.16, 12, oval=1.5, deg=90)

# ---- the hut: a round front, green to the sills, a band of windows, cream over it, wide eaves with a tube at both their edges
def plan(o=0.0, r=1.35, u0=-6.4, u1=4.9, v0=-6.0, v1=0.0, n=5, back=0.0):
    """The hut's outline o metres out from its walls, from the back's north corner round the front to its south corner."""
    r += o; P = [(u0 - o, v0 - back)]; c = u0 - o + r, v1 + o - r; e = u1 + o - r, v1 + o - r
    P += [(c[0] - r * math.cos(math.pi / 2 * i / n), c[1] + r * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]; P += [(e[0] + r * math.sin(math.pi / 2 * i / n), e[1] + r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
    return P + [(u1 + o, v0 - back)]
def band(P, y0, y1, col, part='metal', out=1, P1=None, lit=False):
    for i, (a, b) in enumerate(zip(P, P[1:])): a1, b1 = (P1 or P)[i], (P1 or P)[i + 1]; T.face(part, [(*a, y0), (*b, y0), (*b1, y1), (*a1, y1)], col, (-(b[1] - a[1]) * out, (b[0] - a[0]) * out, 0.0 if not P1 else 0.01), lit)
P0 = plan(); sill, head, top = Y + 0.98, Y + 2.32, Y + 3.0; door = (-1.35, -0.15); hold(0.42)
front = [P0[0], (-6.4, -3.3), *P0[1:7], (-3.85, 0), (-2.6, 0), (door[0], 0), (door[1], 0), (1.1, 0), (2.35, 0), *P0[7:13], (4.9, -3.3), P0[13]]
D = front.index((door[0], 0))
for a, part in ((front[:D + 1], 'n'), (front[D + 1:], 's')):
    band(a, Y, Y + 0.14, DARK, 'concrete'); band(a, Y + 0.14, sill, lambda u, v, y: GREEN if y > Y + 0.4 else dim(GREEN, 0.86), 'paint')
band(front, head + 0.1, top, IVORY, 'paint'); hold(0.8)
S = plan(0.03); I = [i for i in range(len(front))]
def strip(P, y0, y1, d, col):                                                  # (a chrome strip proud of the wall)
    Q = [(p[0] + d * nx, p[1] + d * ny) for p, (nx, ny) in zip(P, norm(P))]; band(Q, y0, y1, col); band(P, y1, y1, col, P1=None); [T.face('metal', [(*a, y1), (*b, y1), (*b1, y1), (*a1, y1)], col, (0, 0, 1)) for a, b, a1, b1 in zip(P, P[1:], Q, Q[1:])]
def norm(P):
    N = [(-(b[1] - a[1]) / math.hypot(b[0] - a[0], b[1] - a[1]), (b[0] - a[0]) / math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(P, P[1:])]
    return [N[0], *[((p[0] + q[0]) / math.hypot(p[0] + q[0], p[1] + q[1]), (p[1] + q[1]) / math.hypot(p[0] + q[0], p[1] + q[1])) for p, q in zip(N, N[1:])], N[-1]]
for a in (front[:D + 1], front[D + 1:]): strip(a, sill - 0.05, sill + 0.03, 0.06, CHROME); strip(a, sill - 0.3, sill - 0.26, 0.03, IVORY); strip(a, sill - 0.2, sill - 0.16, 0.03, IVORY)
strip(front, head, head + 0.1, 0.05, CHROME)
for i in (0, len(front) - 2):                                                  # (closed walls behind the kitchen)
    a, b = front[i], front[i + 1]; band([a, b], sill, head + 0.1, IVORY, 'paint')
T.face('boards', [(-6.4, -6.0, Y), (4.9, -6.0, Y), (4.9, -6.0, top), (-6.4, -6.0, top)], dim(IVORY, 0.9), (0, -1, 0)); T.box('metal', 1.6, 2.6, -6.05, -6.0, Y, Y + 2.1, dim(GREEN, 0.8), 's')
for i in range(1, len(front) - 1):                                             # (the windows' posts)
    a = front[i]; T.bar('metal', (*a, sill), (*a, head), 0.05 if 2 < i < 7 or i > D + 4 else 0.07, 0.07, CHROME, skip='az')
for u in door: T.bar('metal', (u, 0, Y), (u, 0, head), 0.09, 0.1, CHROME, skip='az')
T.bar('metal', (door[0], 0, Y + 0.05), (door[1], 0, Y + 0.05), 0.12, 0.04, CHROME); T.turn((door[0], 0.02), -78).box('metal', 0.0, 1.1, -0.02, 0.02, Y + 0.08, head - 0.02, CREAM, '')     # (its door hooked open)
hold(0.25)
inner = plan(-0.05); lamp = lambda c, k=1.0: dim(c, k)
T.face('lamp', [(*p, head + 0.08) for p in (inner[0], inner[-1], (4.85, -1.3), (-6.35, -1.3))], 0xffe8c4, (0, 0, -1), True); T.face('lamp', [(*p, head + 0.08) for p in ((-6.35, -1.3), (4.85, -1.3), (3.6, -0.06), (-5.1, -0.06))], 0xffe8c4, (0, 0, -1), True)
for i in range(11):                                                            # (inside: a floor in squares, tiles behind the counter, its menu)
    for j in range(6): u0, v0 = -6.35 + i * 1.018, -4.3 + j * 0.72; T.face('lamp', [(u0, v0, Y + 0.01), (u0 + 1.018, v0, Y + 0.01), (u0 + 1.018, v0 + 0.72, Y + 0.01), (u0, v0 + 0.72, Y + 0.01)], 0xe9cda4 if (i + j) % 2 else 0x9a4a44, (0, 0, 1), True) if not (i in (0, 10) and j == 5) else None
wall = lambda u, v, y: mixed(0xffdca0, 0xd78a5a, min(1, max(0, (y - Y) / 2.4 - 0.1 + 0.3 * abs(u + 0.75) / 5.6)))
for a, b in ((-6.35, -3.0), (-3.0, 1.5), (1.5, 4.85)): T.face('lamp', [(a, -4.3, Y), (b, -4.3, Y), (b, -4.3, head + 0.08), (a, -4.3, head + 0.08)], wall, (0, 1, 0), True)
for s, u in ((1, -6.35), (-1, 4.85)): T.face('lamp', [(u, -4.3, Y), (u, -3.3, Y), (u, -3.3, head + 0.08), (u, -4.3, head + 0.08)], 0xd9955e, (s, 0, 0), True); T.face('lamp', [(u, -3.3, Y), (u, -1.3, Y), (u, -1.3, sill), (u, -3.3, sill)], 0xb86f55, (s, 0, 0), True)
T.face('lamp', [(-5.1, -0.05, Y), (door[0], -0.05, Y), (door[0], -0.05, sill), (-5.1, -0.05, sill)], 0xa65f4c, (0, -1, 0), True); T.face('lamp', [(door[1], -0.05, Y), (3.6, -0.05, Y), (3.6, -0.05, sill), (door[1], -0.05, sill)], 0xa65f4c, (0, -1, 0), True)
F.box('lamp', -4.6, 2.9, -3.1, -2.55, Y + 0.02, Y + 0.98, 0xc2524e, 'bn', True); F.box('lamp', -4.7, 3.0, -3.2, -2.45, Y + 0.98, Y + 1.04, 0xffe9c9, 'b', True); [F.box('lamp', -4.6, 2.9, -2.55, -2.545, Y + h, Y + h + 0.05, 0xf4dcb4, 'nwebt', True) for h in (0.25, 0.4, 0.55)]
for i in range(6): u = -4.1 + i * 1.28; F.lathe('lamp', u, -2.05, [(0.13, Y + 0.02), (0.03, Y + 0.06), (0.03, Y + 0.64)], 0xe9e4da, 5, cap=False); F.lathe('lamp', u, -2.05, [(0.19, Y + 0.64), (0.2, Y + 0.72)], 0xd0403f, 8)
for i, (t, c) in enumerate((('PURILAISET', 0xfff0d0), ('PIRTELÖ', 0xffd2dc), ('KAHVI', 0xd2f4f2))): u = -3.3 + i * 2.45; F.box('lamp', u - 1.05, u + 1.05, -4.29, -4.24, Y + 1.62, Y + 2.14, c, 'nb', True); L.word(F, u, -4.23, Y + 1.8, t, 0.2, 0x7c2f3e, 'lamp', lit=True, keep=0.3)
for u, w, h, c in ((-4.2, 0.6, 0.5, 0xc9ced4), (-3.3, 0.35, 0.62, 0xb9534a), (1.4, 1.1, 0.42, 0xe8d9b8), (2.5, 0.3, 0.3, 0xc9ced4)): F.box('lamp', u - w / 2, u + w / 2, -3.05, -2.75, Y + 1.04, Y + 1.04 + h, c, 'b', True)
for u in (-3.6, -1.6, 0.4, 2.4): F.bar('metal', (u, -2.3, head + 0.08), (u, -2.3, Y + 1.98), 0.02, 0.02, DARK, skip='az'); F.lathe('lamp', u, -2.3, [(0.17, Y + 1.78), (0.05, Y + 1.98)], 0xfff4d8, 7, cap=False)
for u in (-4.6, -2.75, 1.4, 3.1):                                              # (tables at the windows between red benches)
    F.box('lamp', u - 0.38, u + 0.38, -1.25, -0.2, Y + 0.72, Y + 0.76, 0xffe4bd, 'b', True); F.lathe('lamp', u + 0.1, -0.55, [(0.035, Y + 0.76), (0.035, Y + 0.93)], 0xe0483f, 5); F.lathe('lamp', u - 0.05, -0.5, [(0.035, Y + 0.76), (0.035, Y + 0.9)], 0xf0c63e, 5)
    for s in (-1, 1): F.box('lamp', u + s * 0.5 - 0.06 * (s < 0) , u + s * 0.5 + 0.06 * (s > 0), -1.25, -0.2, Y + 0.1, Y + 1.2, 0xc4454a, 'b', True)
hold(0.5)
Q = plan(0.95, back=0.3); Q1 = plan(1.0, back=0.35); y0, y1 = top, top + 0.44                # (the eaves)
def fan(P, y, col, up, part, lit=False):
    for i in range(len(P) // 2 - 1): j = len(P) - 1 - i; T.face(part, [(*P[i], y), (*P[i + 1], y), (*P[j - 1], y), (*P[j], y)], col, (0, 0, up), lit)
fan(Q, y0, lambda u, v, y: 0xf2c99a if v > -0.4 else 0xc99a82, -1, 'lamp', True); band(Q, y0, y0 + 0.08, CHROME, P1=Q1); band(Q1, y0 + 0.08, y1 - 0.06, IVORY, 'paint'); band(Q1, y1 - 0.06, y1, CHROME, P1=Q); fan(Q, y1, 0x7b7c84, 1, 'concrete')
T.face('metal', [(*Q[0], y0), (*Q[-1], y0), (*Q[-1], y1), (*Q[0], y1)], IVORY, (0, -1, 0)); hold(1.0)
for y in (y0 + 0.1, y1 - 0.08): L.tube(T, [(*p, y) for p in plan(1.05, back=0.3)], PINK, 0.022)
L.word(T, -4.0, 1.012, y0 + 0.14, 'HAMPURILAISET', 0.19, 0x2f6b53, keep=0.4); L.word(T, 2.6, 1.012, y0 + 0.14, 'AUKI LÄPI YÖN', 0.19, 0xb0406f, keep=0.4)
T.box('metal', 2.0, 3.2, -4.9, -3.8, y1, y1 + 0.9, 0x9aa1a8); T.lathe('metal', -4.4, -4.6, [(0.2, y1), (0.2, y1 + 1.3), (0.32, y1 + 1.32), (0.32, y1 + 1.5), (0.2, y1 + 1.52)], 0x8d939b, 9); L.solid(T, -6.4, 4.9, -6.0, 0.05, top)
for u in (-4.7, -2.6, 1.1, 3.2): L.pool3(T, u, 1.5, Y + 0.02, 1.7, 1.9, WARM, 0.3)
L.pool3(T, -0.75, 1.9, Y + 0.02, 1.4, 2.2, WARM, 0.42); L.pool3(T, -0.75, 1.0, Y + 0.025, 6.5, 2.4, PINK, 0.12, 16)

# ---- the sign over it: a burger with wings and a halo, TAIVAS under it
C, V, B = -0.75, 0.35, y1 + 0.5; hold(0.5)
for u in (-3.1, -1.3, 1.3, 3.1): T.bar('metal', (C + u, V - 0.25, y1), (C + u, V - 0.25, B + (1.6 if abs(u) > 2 else 3.1)), 0.08, 0.08, 0x55565e, skip='a'); F.bar('metal', (C + u, V - 0.25, B + 1.3), (C + u, V - 1.9, y1), 0.05, 0.05, 0x55565e, skip='az')
for h, w in ((0.05, 3.2), (1.52, 3.2), (3.0, 1.4)): F.bar('metal', (C - w, V - 0.25, B + h), (C + w, V - 0.25, B + h), 0.07, 0.07, 0x55565e)
hold(0.5); T.box('sheet', C - 3.15, C + 3.15, V - 0.2, V - 0.16, B + 0.08, B + 1.5, 0x39304a, ''); hold(1.0); L.neon(T, C, V, B + 0.12, 'TAIVAS', 1.35, PINK, font='slant', r=0.04, halo=0.09, solid=0x3d2340)
G = B + 1.98; tube = lambda P, c, r=0.03, dv=0.0: L.tube(T, [(C + a, V + dv, G + b) for a, b in P], c, r)
arc = lambda cx, cy, rx, ry, a0, a1, n: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def plate(P, c, dv=-0.05):                                                     # (painted sheet behind the tubes, so it is a burger by day too)
    m = (C + sum(p[0] for p in P) / len(P), G + sum(p[1] for p in P) / len(P))
    for s in (1, -1):
        for a, b in zip(P, P[1:] + P[:1]): T.face('paint', [(m[0], V + dv, m[1]), (C + a[0], V + dv, G + a[1]), (C + b[0], V + dv, G + b[1])], c if s > 0 else 0xa39fab, (0, s, 0))
hold(0.3); plate(arc(0, 0.6, 0.97, 0.88, 0, 180, 8), 0xb9722f); plate([(-1.08, 0.5), (1.08, 0.5), (1.02, 0.38), (-1.02, 0.38)], 0x5f8f3c); plate([(-0.98, 0.34), (0.98, 0.34), (0.98, 0.18), (-0.98, 0.18)], 0x6b3024); plate([(-0.95, 0.08), (0.95, 0.08), (0.78, -0.21), (-0.78, -0.21)], 0xb9722f)
for s in (-1, 1): plate([(s * a, b) for a, b in ((1.14, 0.62), (1.8, 1.38), (2.55, 1.7), (3.08, 1.7), (2.84, 1.05), (2.3, 0.46), (1.14, 0.0))], 0x9db6c6, -0.07)
hold(1.0); tube([*arc(0, 0.72, 0.98, 0.78, 0, 180, 12), *arc(-0.86, 0.68, 0.12, 0.1, 180, 270, 2), *arc(0.86, 0.68, 0.12, 0.1, 270, 360, 2)], AMBER, 0.034)
tube([(-1.08 + 0.18 * i, 0.46 + 0.07 * (-1) ** i) for i in range(13)], LIME); tube([(-0.95, 0.34), (0.95, 0.34), (1.0, 0.27), (0.95, 0.2), (-0.95, 0.2), (-1.0, 0.27), (-0.95, 0.34)], 0xff6a5a, 0.034)
tube([(-0.96, 0.08), (0.96, 0.08), (0.9, -0.14), (0.76, -0.22), (-0.76, -0.22), (-0.9, -0.14), (-0.96, 0.08)], AMBER, 0.034)
for a, b in ((-0.45, 1.14), (0.02, 1.26), (0.48, 1.12), (-0.2, 0.98), (0.3, 0.95)): tube([(a - 0.05, b - 0.02), (a + 0.05, b + 0.02)], 0xfff2d2, 0.026)
for s in (-1, 1):                                                              # (three feathers a wing)
    for i, (l, h, d) in enumerate(((1.95, 1.12, 0.0), (1.6, 0.74, 0.24), (1.2, 0.4, 0.46))): tube([(s * a, b) for a, b in ((1.14, 0.62 - d), (1.14 + l * 0.35, 0.72 + h * 0.62 - d), (1.14 + l * 0.72, 0.62 + h * 0.98 - d), (1.14 + l, 0.6 + h - d), (1.14 + l * 0.9, 0.42 + h * 0.62 - d), (1.14 + l * 0.6, 0.46 + h * 0.2 - d), (1.14, 0.52 - d * 1.02))], CYAN if i % 2 == 0 else 0xe6fbff, 0.028)
H = [(C + 0.72 * math.cos(2 * math.pi * i / 16), V + 0.5 * math.sin(2 * math.pi * i / 16), G + 1.95 + 0.2 * math.sin(2 * math.pi * i / 16) + 0.08 * math.cos(2 * math.pi * i / 16)) for i in range(17)]
L.tube(T, H, 0xffe27a, 0.05, 5); L.halo(T, C, V - 0.3, G + 0.6, 3.6, 1.9, 0xffc27a, 0.09, 14); L.halo(T, C, V - 0.6, G + 1.95, 1.2, 0.5, 0xffe27a, 0.13)

# ---- the tram at the terrace's end, no longer going anywhere: green and cream, its lamps lit, its blind set to TAIVAS
Z = T.turn((15.0, -1.02), 0); z = Z.small(); R0 = 14.72; l, w = 5.35, 1.08; r0, r1, r2, r3, r4 = R0 + 0.36, R0 + 0.72, R0 + 1.42, R0 + 2.36, R0 + 2.78
def oval(o=0.0, k=0.0): a, b = l + o, w + o; e = 0.62; return [(-a, -b + e), (-a + 0.18, -b + 0.24), (-a + e, -b), (a - e, -b), (a - 0.18, -b + 0.24), (a, -b + e), (a, b - e), (a - 0.18, b - 0.24), (a - e, b), (-a + e, b), (-a + 0.18, b - 0.24), (-a, b - e)]
def ring(y0, y1, col, part='paint', P0=None, P1=None, skip=(), lit=False):
    P0 = P0 or oval(); P1 = P1 or P0
    for i in range(12):
        if i in skip: continue
        a, b, c, d = P0[i], P0[(i + 1) % 12], P1[(i + 1) % 12], P1[i]; Z.face(part, [(*a, y0), (*b, y0), (*c, y1), (*d, y1)], col, ((b[1] - a[1]), -(b[0] - a[0]), 0.4 if P0 is not P1 else 0), lit)
hold(0.45); ring(r0, r1, dim(GREEN, 0.85)); ring(r1, r2, GREEN); ring(r2, r2 + 0.06, CHROME, 'metal', oval(0.02)); ring(r3, r4, 0xf0dca6); rf = [oval(0.03), oval(-0.1), oval(-0.42)]
for (a, ya), (b, yb) in zip(((rf[0], r4), (rf[1], r4 + 0.14)), ((rf[1], r4 + 0.14), (rf[2], r4 + 0.26))): ring(ya, yb, 0xb9b6ae, 'metal', a, b)
q = rf[2]; [Z.face('metal', [(*q[i], r4 + 0.26), (*q[i + 1], r4 + 0.26), (*q[10 - i], r4 + 0.26), (*q[11 - i], r4 + 0.26)], 0xb9b6ae, (0, 0, 1)) for i in range(5)]
hold(0.25)                                                                    # (the windows: lit rooms a hand deep, a lamp and a table's edge in each)
for s in (-1, 1):
    for i in range(7):
        a = -l + 0.62 + (2 * l - 1.24) * i / 7; b = a + (2 * l - 1.24) / 7; dr = s > 0 and i in (0, 6)
        Z.face('lamp', [(a + 0.06, s * (w - 0.22), r2 + 0.06), (b - 0.06, s * (w - 0.22), r2 + 0.06), (b - 0.06, s * (w - 0.22), r3), (a + 0.06, s * (w - 0.22), r3)], lambda u, v, y: 0xffe2ab if y > r2 + 0.5 else 0xb9683f, (0, s, 0), True) if not dr else Z.face('lamp', [(a + 0.1, s * (w - 0.3), r1), (b - 0.1, s * (w - 0.3), r1), (b - 0.1, s * (w - 0.3), r3), (a + 0.1, s * (w - 0.3), r3)], lambda u, v, y: 0xffe2ab if y > r1 + 0.6 else 0x9a5638, (0, s, 0), True)
        [z.box('lamp', e - 0.05, e + 0.05, s * (w - 0.2) - 0.03, s * (w - 0.2) + 0.03, r2 + 0.06, r2 + 0.4, 0x8a3c38, 'n' if s > 0 else 's', True) for e in (a + 0.3, b - 0.3) if not dr]
        hold(0.45); [Z.bar('paint', (e, s * (w - 0.03), r2), (e, s * (w - 0.03), r3), 0.1, 0.07, 0xf0dca6, skip='az') for e in ((a, b) if i == 6 else (a,))]; hold(0.25); z.box('lamp', (a + b) / 2 - 0.2, (a + b) / 2 + 0.2, s * (w - 0.18) - 0.02, s * (w - 0.18) + 0.02, r3 - 0.34, r3 - 0.2, 0xfff6e0, 'n' if s > 0 else 's', True)
for s in (-1, 1): Z.face('lamp', [(s * (l - 0.14), -0.5, r2 + 0.06), (s * (l - 0.14), 0.5, r2 + 0.06), (s * (l - 0.14), 0.5, r3), (s * (l - 0.14), -0.5, r3)], lambda u, v, y: 0xffdca0 if y > r2 + 0.5 else 0xa9603f, (s, 0, 0), True); [Z.bar('paint', (s * (l - 0.04), v, r2), (s * (l - 0.04), v, r3), 0.07, 0.09, 0xf0dca6, skip='az') for v in (-0.47, 0.47)]; [Z.face('metal', [(s * (l - 0.2), t * 0.84, r2), (s * (l - 0.64), t * 1.06, r2), (s * (l - 0.64), t * 1.06, r3), (s * (l - 0.2), t * 0.84, r3)], 0x39434e, (s, t, 0)) for t in (-1, 1)]
for s in (-1, 1):                                                              # (at both ends its lamp, its number and the blind)
    E = T.turn((15.0 + s * (l + 0.02), -1.02), -90 * s); e = E.small(); E.box('metal', -0.62, 0.62, -0.06, 0.05, r3 + 0.05, r3 + 0.38, 0x2c2d35, 'n'); L.word(e, 0.1, 0.056, r3 + 0.13, 'TAIVAS', 0.17, 0xffe9b8, 'lamp', lit=True, keep=0.2); L.word(e, -0.48, 0.056, r3 + 0.13, '10', 0.17, 0xffe9b8, 'lamp', lit=True, keep=0.2)
    hold(0.2); e.lathe('metal', 0, 0.02, [(0.16, r2 - 0.4), (0.16, r2 - 0.12)], CHROME, 10); e.face('lamp', [(0.13 * math.cos(math.pi * i / 5), 0.19, r2 - 0.26 + 0.13 * math.sin(math.pi * i / 5)) for i in range(10)], 0xfff3d0, (0, 1, 0), True); hold(0.45); E.box('metal', -0.8, 0.8, 0.0, 0.1, r0 - 0.02, r0 + 0.12, 0x55565e, '')
hold(1.0); Z.box('metal', -l + 0.5, l - 0.5, -w + 0.12, w - 0.12, R0 + 0.1, r0, 0x2f3036, 't'); [L.wheel(z, u, s * 0.5, R0 + 0.32, 0.32, 0.1, spokes=0) for u in (-2.6, -1.5, 1.5, 2.6) for s in (-1, 1)]
z.tube('metal', [(-0.6, 0, r4 + 0.26), (0.5, 0, r4 + 0.8), (-0.5, 0, r4 + 1.35)], 0.025, 0x55565e, 4); z.bar('metal', (-0.5, -0.7, r4 + 1.37), (-0.5, 0.7, r4 + 1.37), 0.05, 0.05, 0x55565e)                                    # (its pantograph half down)
for u in range(-6, 13): g = min(gy(15 + u * 0.75, -1.02), R0 - 0.1); Z.box('wood', u * 0.75 - 0.11, u * 0.75 + 0.11, -0.95, 0.95, g - 0.1, R0 - 0.1, 0x7d6a5c)
for s in (-1, 1): Z.box('metal', -5.2, 9.3, s * 0.5 - 0.035, s * 0.5 + 0.035, R0 - 0.1, R0, 0x9b8a80)
Z.box('wood', 9.2, 9.5, -0.95, 0.95, R0 + 0.35, R0 + 0.75, 0xc9584d); [Z.bar('metal', (9.45, s * 0.5, R0 + 0.5), (10.6, s * 0.5, R0 - 0.2), 0.1, 0.1, 0x55565e) for s in (-1, 1)]; [Z.bar('metal', (9.35, s * 0.5, R0 - 0.3), (9.35, s * 0.5, R0 + 0.4), 0.12, 0.12, 0x55565e) for s in (-1, 1)]; [Z.face('paint', [(9.505, a, R0 + 0.38), (9.505, a + 0.25, R0 + 0.38), (9.505, a + 0.5, R0 + 0.72), (9.505, a + 0.25, R0 + 0.72)], WHITE, (1, 0, 0)) for a in (-0.9, -0.25, 0.4)]
L.solid(T, 15 - l, 15 + l, -1.02 - w, -1.02 + w, r4); L.solid(T, 24.1, 25.6, -2.0, -0.05, R0 + 0.75)
for u in (11.2, 14.2, 17.2): L.pool3(T, u, 1.2, Y + 0.02, 1.6, 1.3, WARM, 0.26)
with on(Y):                                                                    # (the stop's sign, the bench under it, the clock no driver looks at)
    t = L.T(*W(19.3, 0.75), 90); t.lathe('metal', 0, 0, [(0.05, Y), (0.04, Y + 3.0)], 0x55565e, 7); t.box('paint', -0.3, 0.3, 0.05, 0.09, Y + 2.2, Y + 2.92, 0xf2cf57, ''); s = t.small(); s.box('paint', -0.2, 0.2, 0.09, 0.1, Y + 2.52, Y + 2.76, DARK, 'n'); [s.box('paint', -0.16 + i * 0.115, -0.07 + i * 0.115, 0.1, 0.106, Y + 2.62, Y + 2.72, 0xf2cf57, 'n') for i in range(3)]; s.bar('paint', (-0.08, 0.095, Y + 2.76), (0.06, 0.095, Y + 2.86), 0.015, 0.02, DARK); L.word(s, 0, 0.095, Y + 2.3, 'TAIVAS', 0.11, DARK, keep=0.3)

# ---- the terrace as they left it: tables with what was eaten, bulbs from the eaves to posts along its edge, the board at the steps
def meal(x, z, y, kind=0):
    f = L.T(x, z, 30 * kind).small(); hold(0.35); f.box('paint', -0.2, 0.2, -0.14, 0.14, y, y + 0.015, 0xb9483f, 'b')
    f.lathe('paint', -0.08, 0, [(0.05, y + 0.02), (0.062, y + 0.035)], 0xd9a05a, 7, cap=False); f.lathe('paint', -0.08, 0, [(0.066, y + 0.035), (0.066, y + 0.055)], 0x74402f if kind % 2 else 0x7fa04a, 7, cap=False); f.lathe('paint', -0.08, 0, [(0.062, y + 0.055), (0.05, y + 0.085), (0.0, y + 0.098)], 0xd9a05a, 7)
    f.lathe('paint', 0.1, 0.03, [(0.03, y + 0.015), (0.042, y + 0.14)], (0xf4efe4, 0xe58f9e, 0x8fc6cf)[kind % 3], 6); f.bar('paint', (0.1, 0.03, y + 0.14), (0.13, 0.04, y + 0.22), 0.012, 0.012, 0xd9423f, skip='a'); hold(1.0)
with on(Y):
    for i, (u, v, d) in enumerate(((-6.5, 3.4, 86), (-3.9, 3.0, 97), (3.1, 3.5, 84), (6.5, 2.7, 60))): L.picnic(*W(u, v), d); meal(*W(u - 0.3, v + 0.15), Y + 0.76, i); meal(*W(u + 0.35, v - 0.12), Y + 0.76, i + 4) if i != 1 else None
    for i, u in enumerate((11.6, 14.6, 17.4)):                                 # (a small round table and two stools at the tram's windows)
        a = T.turn((u, 1.7)); a.lathe('metal', 0, 0, [(0.24, Y), (0.03, Y + 0.05), (0.03, Y + 0.72)], CHROME, 6, cap=False); a.lathe('paint', 0, 0, [(0.36, Y + 0.72), (0.37, Y + 0.76)], ROSE if i % 2 else 0xa9d3cf, 10); L.S.post(*W(u, 1.7), 0.4, Y + 0.8)
        for s in (-1, 1): b = T.turn((u + s * 0.72, 1.7 + 0.12 * (i - 1))); b.lathe('metal', 0, 0, [(0.17, Y), (0.03, Y + 0.04), (0.03, Y + 0.44)], CHROME, 5, cap=False); hold(0.4); b.lathe('paint', 0, 0, [(0.18, Y + 0.44), (0.19, Y + 0.5)], 0xc2474a, 8); hold(1.0)
        if i != 1: meal(*W(u + 0.05, 1.7), Y + 0.76, i)
    e = 3.18; L.lights([(*W(-8.35, 5.3), 3.1), (*W(-4.4, 0.98), e), (*W(S0 - 0.15, 5.3), 3.1), (*W(S1 + 0.15, 5.3), 3.1), (*W(3.0, 0.98), e), (*W(8.35, 5.3), 3.1), (*W(9.7, 0.0), 2.05), (*W(14.6, 3.05), 3.0), (*W(20.5, 3.05), 3.0)], posts=[0, 2, 3, 5, 7, 8], glow=0, sag=0.4)
    L.rubbish(*W(1.7, 4.9), 0x5f7f86); L.boombox(*W(-6.3, 3.2), 110, Y + 0.76)
for u, v, r, k in ((-6.4, 3.3, 2.0, 0.24), (3.4, 3.4, 2.0, 0.24), (6.4, 3.0, 1.9, 0.2), (12.9, 1.8, 1.35, 0.2), (18.6, 1.8, 1.3, 0.2)): L.pool3(T, u, v, Y + 0.022, r, r, WARM, k)
L.aframe(*W(2.0, 6.9), 78, [('PÄIVÄN', 0.12, 0xf0c6cf), ('PURILAINEN', 0.08, 0xfff2d2), ('+ KAHVI', 0.12, 0xa9e0dc)])

# ---- the telephone box where the night's route was agreed
t = L.T(-2411.6, 6141.7, 180); f = t.small(); y = M.ground(-2411.6, 6141.7) + 0.06; hold(0.45); t.box('concrete', -0.52, 0.52, -0.52, 0.52, y - 0.3, y, 0xa8a39c); t.box('paint', -0.46, 0.46, -0.46, 0.46, y + 2.12, y + 2.42, 0xe08a3a, ''); t.box('paint', -0.46, 0.46, -0.46, -0.42, y, y + 2.12, 0xe08a3a, 'bt')
for a in (-0.44, 0.44): [f.box('metal', a - 0.03, a + 0.03, b - 0.03, b + 0.03, y, y + 2.12, 0xe08a3a, 'bt') for b in (-0.43, 0.43)]; f.box('metal', a - 0.012, a + 0.012, -0.42, 0.42, y + 0.1, y + 0.5, 0xe08a3a, 'bt')
hold(0.3); t.box('lamp', -0.4, 0.4, -0.4, 0.4, y + 2.08, y + 2.11, 0xfff2d8, 't', True); [L.word(t.turn((0, 0), d), 0, 0.465, y + 2.19, 'PUHELIN', 0.15, 0xfff6e2, 'lamp', lit=True, keep=0.2) for d in (0, 90, -90)]; f.box('metal', -0.17, 0.17, -0.42, -0.26, y + 0.95, y + 1.45, 0x8d939b, 'n'); f.bar('paint', (-0.1, -0.24, y + 1.38), (-0.1, -0.24, y + 1.14), 0.05, 0.06, DARK); f.box('paint', -0.3, 0.3, -0.42, -0.2, y + 0.84, y + 0.88, 0x4a4b52, ''); hold(1.0)
L.post(t, 0, 0, 0.5, 2.3); L.pool(-2411.6, 6141.3, 1.9, 0xfff0d0, 0.3)

# ---- the arrow by the street, its bulbs lit, pointing in
x, z = -2421.7, 6128.4; t = L.T(x, z, 0); f = t.small(); y = M.ground(x, z)
for u in (-0.45, 0.45): t.lathe('metal', u, 0, [(0.11, y - 0.3), (0.08, y + 7.0)], 0x5a5b64, 7); L.post(t, u, 0, 0.14, 5)
hold(0.4); t.box('paint', -1.45, 1.45, -0.14, 0.14, y + 4.3, y + 5.62, 0x3b4a5c, ''); N = 11
mid = [(-1.75, 5.1), (-1.72, 5.75), (-1.45, 6.3), (-0.95, 6.68), (-0.3, 6.84), (0.4, 6.74), (1.05, 6.42), (1.6, 5.95), (2.05, 5.4), (2.42, 4.82)]; wid = [0.12, 0.2, 0.25, 0.28, 0.3, 0.31, 0.32, 0.33, 0.34, 0.35]; I, O = [], []
for i, (p, k) in enumerate(zip(mid, wid)):
    a, b = mid[max(0, i - 1)], mid[min(len(mid) - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]); n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); I.append((p[0] + n[0] * k, p[1] + n[1] * k)); O.append((p[0] - n[0] * k, p[1] - n[1] * k))
d = (0.54, -0.842); tip = (mid[-1][0] + d[0] * 1.35, mid[-1][1] + d[1] * 1.35); h0, h1 = (mid[-1][0] - 0.842 * 0.82 - 0.05, mid[-1][1] - 0.54 * 0.82 + 0.05), (mid[-1][0] + 0.842 * 0.82, mid[-1][1] + 0.54 * 0.82); K = 0.12; Yp = lambda p, v: (p[0], v, y + p[1])
for s in (-1, 1):
    for i in range(len(mid) - 1): t.face('paint', [Yp(I[i], s * K), Yp(I[i + 1], s * K), Yp(O[i + 1], s * K), Yp(O[i], s * K)], 0xc83f55, (0, s, 0))
    t.face('paint', [Yp(tip, s * K), Yp(h0, s * K), Yp(h1, s * K)], 0xc83f55, (0, s, 0)); hold(0.2)
    loop = [*I, h0, tip, h1, *O[::-1], I[0]]; L.tube(t, [Yp(p, s * (K + 0.03)) for p in loop], AMBER, 0.022)
    for i, p in enumerate([*mid[1:], (mid[-1][0] + d[0] * 0.5, mid[-1][1] + d[1] * 0.5), (mid[-1][0] + d[0] * 0.95, mid[-1][1] + d[1] * 0.95), *[((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(mid[1:], mid[2:])]]):
        q = [(p[0] + 0.085 * a, s * (K + 0.012), y + p[1] + 0.085 * b) for a, b in ((1, 0), (0, 1), (-1, 0), (0, -1))]; [f.face('lamp', [q[j], q[(j + 1) % 4], (p[0], s * (K + 0.09), y + p[1])], 0xfff0c0, (0, s, 0), True) for j in range(4)]
    hold(0.4); g = L.T(x, z, 0 if s > 0 else 180); L.tube(g, [(-1.38, 0.17, y + 4.37), (1.38, 0.17, y + 4.37), (1.38, 0.17, y + 5.55), (-1.38, 0.17, y + 5.55), (-1.38, 0.17, y + 4.37)], CYAN); L.word(g.small(), 0, 0.15, y + 4.98, 'BURGERIT', 0.38, 0xfff2d8, 'lamp', lit=True, keep=0.2); L.word(g.small(), 0, 0.15, y + 4.56, 'KAHVIA YÖLLÄ', 0.2, 0xffb0c8, 'lamp', lit=True, keep=0.2)
for a, b in zip([*I, h0, tip, h1], [*I[1:], h0, tip, h1, O[-1]]): t.face('metal', [Yp(a, -K), Yp(b, -K), Yp(b, K), Yp(a, K)], IVORY, (b[1] - a[1], 0, a[0] - b[0]))
for a, b in zip(O, O[1:]): t.face('metal', [Yp(a, -K), Yp(b, -K), Yp(b, K), Yp(a, K)], IVORY, (-(b[1] - a[1]), 0, b[0] - a[0]))
hold(1.0); L.pool(x + 1.0, z, 3.6, AMBER, 0.2)

# ---- the back wall still says what the hut was: the drivers' break room, in worn paint
b = T.turn((0, -6.0), 180); hold(0.35); L.word(b, 1.3, 0.05, Y + 1.75, 'TAUKOTUPA', 0.62, 0xeadfc8, 'paint', keep=0.35); L.word(b, 1.3, 0.05, Y + 1.32, 'KULJETTAJILLE', 0.26, 0xd8b9a2, 'paint', keep=0.35); hold(1.0)
b.small().box('lamp', -3.75, -3.25, 0.02, 0.2, Y + 2.35, Y + 2.47, 0xffdf9c, '', True); L.halo(b, -3.5, 0.3, Y + 2.4, 0.9, 0.7, WARM, 0.4)

# ---- behind the kitchen and on the yard: crates, drums, the marks of leaving in a hurry
L.drums(-2396.9, 6158.0, 90, 2); L.pallets(-2397.2, 6146.4, 8, 6); L.rubbish(-2397.0, 6148.6)
L.burn((-2419.8, 6174), (-2418.9, 6151), 0.7); L.burn((-2392.0, 6141.0), (-2385.4, 6131.0), -1.2); L.donut(-2388.0, 6143.0, 4.0, 1.4, 1.0)
for i, (c, k) in enumerate(((0x8f3f46, 'cruiser'), (0x2f5f86, 'naked'), (0x33343b, 'cruiser'), (0xc9803a, 'tour'), (0xa8b0b6, 'naked'))): x = -2409.4 + i * 1.25 + (0.5 if i > 2 else 0); bike(L, x, 6142.35 + 0.12 * (i % 2), 90 + (i % 3 - 1) * 5, c, k)
L.solid(L.T(-2406.6, 6142.3, 0), -3.4, 3.2, -1.0, 1.0, M.ground(-2406.6, 6142.3) + 1.05)

# ---- who is in: noses to the terrace on both sides of the steps, three round the chairs on the yard, the kitchen's van at the back
L.car(-2414.2, 6145.0, 271, 'belair #2f9c9a'); L.car(-2414.1, 6148.1, 268.5, 'mustang #8f1216'); L.car(-2414.2, 6155.1, 270.5, 'w123 #23392c'); L.car(-2414.3, 6158.2, 272, 'e30 #e9e9e4')
L.car(-2411.9, 6162.3, 269, 'kupla #e4dfcf'); L.car(-2412.0, 6168.4, 271, 'volvo240 #14233f'); L.car(-2411.9, 6171.5, 268, 'amazon #9fb6c4')
L.car(-2408.2, 6130.8, 283, 'belair #0d0d0f'); L.car(-2400.9, 6126.9, 12, 'mustang #16243f'); L.car(-2396.2, 6132.6, 108, 'datsun100a #d8a13a'); L.car(-2391.3, 6126.6, 186, 'saab900 #5a0a10'); L.car(-2394.6, 6153.0, 180.5, 'hiace #c2ab7e')
for x, z, d, c in ((-2402.7, 6132.6, 150, 0x5f9ea8), (-2404.0, 6133.6, 205, 0xc97a8a), (-2400.5, 6133.7, 120, 0xd9a24a)): L.chair(x, z, d, c)
L.cooler(-2402.0, 6134.3, 20); L.reel(-2402.3, 6131.0, 0.42, 0.6); meal(-2402.3, 6131.0, M.ground(-2402.3, 6131.0) + 0.6, 2); L.pool(-2402.3, 6131.6, 2.6, WARM, 0.12)
L.S.clear((-2424.4, 6124.6), (-2382, 6124.6), (-2382, 6186), (-2424.4, 6186))
L.done()
