"""The goods yard behind hall 7 of the exhibition centre in Pasila (24 Dec 2026): at the Easter car show of 2024, and in 2025 on more ground still, the drift teams
had a part of this hall for their cars and gear, talks on a small stage among them. Here it is the evening of building up, outside the hall's back door: a door of
hanging strips with the light of the hall behind it, an arch of worn back tyres round it, the drift hall's name and a car going sideways in tube light over it; a
black carpet out to two cars at full lock under a truss with spots, the third half way in; a race lorry with its ramp down, a small lorry of tyres being emptied by
a fork lift, a hydraulic handbrake and a long-armed knuckle on plinths, a stripped engine, a stage with two bucket seats and a screen, flight cases and cable
drums, the hall's number half painted from a lift, and those who still wait for their turn along the car park's round wall, one of whom has been once round
the yard already. The hall's glass front is the map's plain wall in the game.
    <Blender python> tools/hel/blender/cars_halli7.py"""
import math
from lorry import lorry, trailer
from carlife import GLOW
from tunerlife import COOL, CYAN, DARK, Life, M, PINK, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, noise

L = Life('cars_halli7', (-312.0, 6032.0)); OUT = 168.5; H = L.T(-303.0, 6058.2, OUT); h0 = L.gy(H, 0, 0.6)      # (the hall's frame: its wall is v 0, v metres out to the north, u to the west)
CREAM = 0xf2e8d5
at = lambda u, v: L.xz(H, u, v); look = lambda dx, dz: math.degrees(math.atan2(-dx, dz)); X = H.small()


# ================================================================ shapes the toolbox lacks
def lay(T, pts, col, up=0.045, part='paint', step=1.4):
    """Something thin on the ground: a quadrilateral of (u, v) corners cut in squares that follow it."""
    (a, b, c, d) = pts; n, m = max(1, round(math.dist(a, b) / step)), max(1, round(math.dist(b, c) / step)); P = lambda s, t: tuple((a[e] * (1 - s) + b[e] * s) * (1 - t) + (d[e] * (1 - s) + c[e] * s) * t for e in (0, 1)); F = T.small()
    for i in range(n):
        for j in range(m): F.face(part, [(u, v, L.gy(T, u, v) + up) for u, v in (P(i / n, j / m), P((i + 1) / n, j / m), P((i + 1) / n, (j + 1) / m), P(i / n, (j + 1) / m))], col, (0, 0, 1))


def glim(T, u, v, ru, rv, col, k, up=0.035, n=14):
    """A lamp's light on the ground, following it."""
    c = [(((col >> s) & 255) / 255) ** 2.2 * k * GLOW for s in (16, 8, 0)]
    def P(t, i): q = 2 * math.pi * i / n; e = (u + ru * t * math.cos(q), v + rv * t * math.sin(q)); return (*T.P(*e), L.gy(T, *e) + up)
    for (t0, k0), (t1, k1) in zip(((0, 1), (0.35, 0.9), (0.7, 0.45)), ((0.35, 0.9), (0.7, 0.45), (1, 0))):
        for i in range(n): m = [tuple(g * e for g in c) for e in (k0, k0, k1, k1)]; q = [P(t0, i), P(t0, i + 1), P(t1, i + 1), P(t1, i)]; L.raw('glow', q[t0 == 0:], m[t0 == 0:])


def roll(F, u, v, y, r, w, col=RUBBER, rim=0xc9ccd2, n=10):
    """A small plain wheel, its axle along v."""
    q = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]; hold(0.6)
    for a, b in zip(q, q[1:] + q[:1]): F.face('paint', [(u + a[0] * r, v - w / 2, y + a[1] * r), (u + b[0] * r, v - w / 2, y + b[1] * r), (u + b[0] * r, v + w / 2, y + b[1] * r), (u + a[0] * r, v + w / 2, y + a[1] * r)], col, (a[0] + b[0], 0, a[1] + b[1]))
    for s in (-1, 1): F.face('paint', [(u + a[0] * r, v + s * w / 2, y + a[1] * r) for a in q], col, (0, s, 0)); F.face('metal', [(u + a[0] * r * 0.58, v + s * (w / 2 + 0.006), y + a[1] * r * 0.58) for a in q[::2]], rim, (0, s, 0))
    hold(1.0)


def upright(F, u, y, v, r=0.31, w=0.26, turn=0.0):
    """A worn tyre stood on edge, seen in its face."""
    n = 10; c = dim(0x2b2b30, 0.85 + 0.5 * noise(u, y)); q = [(math.cos(turn + 2 * math.pi * i / n), math.sin(turn + 2 * math.pi * i / n)) for i in range(n)]; hold(0.55); P = lambda a, e, o: (u + a[0] * e, v + o, y + a[1] * e)
    for a, b in zip(q, q[1:] + q[:1]):
        m = (a[0] + b[0], a[1] + b[1]); F.face('paint', [P(a, r, 0), P(b, r, 0), P(b, r * 0.97, w), P(a, r * 0.97, w)], dim(c, 1.25), (m[0], 0, m[1])); F.face('paint', [P(a, r * 0.97, w), P(b, r * 0.97, w), P(b, r * 0.6, w - 0.02), P(a, r * 0.6, w - 0.02)], c, (0, 1, 0)); F.face('paint', [P(a, r * 0.6, w - 0.02), P(b, r * 0.6, w - 0.02), P(b, r * 0.6, 0.04), P(a, r * 0.6, 0.04)], 0x17171b, (-m[0], 0, -m[1]))
    hold(1.0)


def tyres(x, z, n=4, top=None, y=None, solid=True):
    """Worn tyres in a stack."""
    T = L.T(x, z, 40 * noise(x, z)); y = L.gy(T) if y is None else y; hold(0.6)
    for i in range(n): c = top if top and i == n - 1 else dim(0x2b2b30, 0.85 + 0.5 * noise(i, x)); q = y + 0.2 * i; T.lathe('paint', 0.05 * (noise(i, x, 1) - 0.5), 0.05 * (noise(i, z, 2) - 0.5), [(0.25, q), (0.31, q + 0.05), (0.31, q + 0.15), (0.25, q + 0.2)] + ([(0.17, q + 0.19), (0.17, q + 0.1)] if i == n - 1 else []), c, 9, cap=False)
    T.small().lathe('paint', 0, 0, [(0.18, y + 0.2 * n - 0.1), (0.0, y + 0.2 * n - 0.1)], 0x141418, 7, cap=False); hold(1.0)
    if solid: L.S.post(x, z, 0.31, y + 0.2 * n)


def case(x, z, deg, w=1.2, d=0.6, h=0.75, col=0x35323f, y=None, open_=False):
    """A flight case: dark boards, bright edges and ball corners, on castors; open: its lid up, foam and tools in it."""
    T = L.T(x, z, deg); F = T.small(); g = L.gy(T); q = g + 0.12 if y is None else y; a, b = w / 2, d / 2; hold(0.65); T.box('paint', -a, a, -b, b, q, q + h, lambda u, v, e: dim(col, 0.92 + 0.14 * noise(int(u * 7), int(e * 7), 3)), '' if y is None else 'b')
    for s in (-1, 1):
        for r in (-1, 1): F.box('metal', *sorted((s * a, s * (a - 0.035))), *sorted((r * (b + 0.006), r * (b - 0.035))), q, q + h + 0.006, 0xc7ccd2, 'b')
        F.box('metal', -a, a, *sorted((s * (b + 0.006), s * (b - 0.03))), q + h - 0.03, q + h + 0.006, 0xc7ccd2, ''); F.box('metal', -a, a, *sorted((s * (b + 0.006), s * (b - 0.01))), q + h * 0.68, q + h * 0.68 + 0.035, 0xc7ccd2, 'n' if s < 0 else 's'); F.box('metal', -0.1, 0.1, *sorted((s * (b + 0.004), s * (b + 0.012))), q + h * 0.36, q + h * 0.5, 0x8d939b, 'n' if s < 0 else 's')
        if y is None: [F.box('paint', s * (a - 0.12) - 0.04, s * (a - 0.12) + 0.04, r * (b - 0.1) - 0.02, r * (b - 0.1) + 0.02, g, g + 0.12, DARK, 'tb') for r in (-1, 1)]
    if open_: T.box('paint', -a, a, -b - 0.06, -b, q + h, q + h + 0.5, col, 'b'); F.face('paint', [(-a + 0.05, -b + 0.05, q + h + 0.008), (a - 0.05, -b + 0.05, q + h + 0.008), (a - 0.05, b - 0.05, q + h + 0.008), (-a + 0.05, b - 0.05, q + h + 0.008)], 0x55526a, (0, 0, 1)); [F.bar('metal', (-a + 0.15 + i * 0.16, -b + 0.12, q + h + 0.03), (-a + 0.15 + i * 0.16, b - 0.14 - 0.05 * (i % 3), q + h + 0.03), 0.04, 0.03, (STEEL, 0xc8566a, 0x5a86a8)[i % 3]) for i in range(int((w - 0.3) / 0.16) + 1)]
    hold(1.0)
    if y is None: L.solid(T, -a, a, -b, b, q + h)
    return T, q + h


def slab(T, prof, v0, v1, part, col, skip=()):
    """A side's outline (u, y) drawn out across from v0 to v1; skip: edges left out."""
    n = len(prof); cu, cy = sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n
    for i in range(n):
        if i in skip: continue
        a, b = prof[i], prof[(i + 1) % n]; o = (b[1] - a[1], a[0] - b[0]); o = o if o[0] * ((a[0] + b[0]) / 2 - cu) + o[1] * ((a[1] + b[1]) / 2 - cy) > 0 else (-o[0], -o[1]); T.face(part, [(a[0], v0, a[1]), (b[0], v0, b[1]), (b[0], v1, b[1]), (a[0], v1, a[1])], col, (o[0], 0, o[1]))
    for v, s in ((v0, -1), (v1, 1)): T.face(part, [(p[0], v, p[1]) for p in prof], col, (0, s, 0))


# ================================================================ the hall's back door: strips with the light of the hall behind them, an arch of tyres round it, its name over it
hold(0.8); D0, D1 = 2.55, 4.15
for s in (-1, 1): H.box('metal', *sorted((s * D0, s * (D0 + 0.22))), 0.02, 0.24, h0 - 0.3, h0 + D1 + 0.2, 0x4b4560, 'b')
H.box('metal', -D0 - 0.22, D0 + 0.22, 0.02, 0.5, h0 + D1, h0 + D1 + 0.42, 0x4b4560, ''); hold(0.12)
glow = lambda u, v, e: mixed(mixed(0xffe2b0, 0xff9fbe, min(1, max(0, (e - h0) / 2.6))), 0x8a6ad0, min(1, max(0, (e - h0 - 2.2) / 2.0)) * 0.75)
H.face('lamp', [(-D0, 0.05, h0 - 0.1), (D0, 0.05, h0 - 0.1), (D0, 0.05, h0 + D1), (-D0, 0.05, h0 + D1)], 0x5a3a6a, (0, 1, 0), True)
for i in range(17):                                                # (the strips hang to the ground; three are pushed aside where somebody went through)
    u = -D0 + 0.15 + i * 0.3; sway = {10: 0.14, 11: 0.42, 12: 0.2}.get(i, 0.03 * noise(i, 4)); k = 0.72 + 0.28 * noise(i, 9); c = lambda u, v, e, k=k: dim(glow(u, v, e), k)
    for e0, e1 in ((0.02, 1.4), (1.4, 2.8), (2.8, D1)): f = lambda e: 0.1 + 0.03 * (i % 2) + sway * (1 - e / D1) ** 2; X.face('lamp', [(u - 0.145 - f(e0) * 0.35 * (sway > 0.1), f(e0), h0 + e0), (u + 0.145 - f(e0) * 0.35 * (sway > 0.1), f(e0), h0 + e0), (u + 0.145, f(e1), h0 + e1), (u - 0.145, f(e1), h0 + e1)], c, (0, 1, 0), True)
hold(1.0); glim(H, 0, 3.0, 4.6, 3.6, 0xffb98a, 0.26, 0.09); L.solid(H, -D0 - 0.9, D0 + 0.9, 0.0, 0.42, h0 + 4)
for r, n0 in ((3.05, 15), (3.62, 18)):                 # (two rings of them on two pairs of columns)
    for i in range(n0 + 1): a = math.pi * i / n0; upright(X, r * math.cos(a), h0 + 1.95 + r * math.sin(a), 0.26, turn=a)
    for s in (-1, 1): [upright(X, s * r, h0 + 0.31 + 0.545 * j, 0.26, turn=j * 0.7) for j in range(3)]
hold(0.7); H.box('metal', -5.5, 5.5, 0.16, 0.34, h0 + 7.5, h0 + 9.6, 0x241f2e, ''); [H.box('metal', u - 0.06, u + 0.06, 0.0, 0.16, h0 + 7.7, h0 + 9.4, 0x5a5b64, 's') for u in (-4.2, -1.4, 1.4, 4.2)]; hold(1.0)
L.neon(H, 0, 0.35, h0 + 7.92, 'DRIFTIHALLI', 1.28, PINK, r=0.05, halo=0.04, solid=0x4a2440); [L.tube(H, [(-5.4, 0.37, h0 + e), (5.4, 0.37, h0 + e)], CYAN, 0.026) for e in (7.6, 9.5)]
hold(0.7); H.box('metal', -2.9, 3.3, 0.16, 0.3, h0 + 9.6, h0 + 11.25, 0x241f2e, 'b'); hold(1.0)
CARL = [(3.0, 0.32), (2.96, 0.62), (2.1, 0.78), (1.55, 1.24), (0.45, 1.26), (-0.05, 0.9), (-0.72, 0.86), (-0.86, 0.34)]; car = lambda u, e: (u, 0.33, h0 + 9.72 + e + 0.055 * (u - 1.0))          # (a car hung out, its tail low, and its smoke)
wh = lambda c, r, n=12, a0=0.0, a1=6.284: [car(c + r * math.cos(a0 + (a1 - a0) * i / n), 0.3 + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]; L.tube(H, [car(*p) for p in CARL], CYAN, 0.032); L.tube(H, [car(-0.86, 0.34), *wh(-0.14, 0.34, 6, 3.14, 0.0), *wh(2.2, 0.34, 6, 3.14, 0.0), car(3.0, 0.32)], CYAN, 0.032); [L.tube(H, wh(c, 0.23), PINK, 0.03) for c in (-0.14, 2.2)]
for j in range(3): L.tube(H, [(-0.75 - 0.36 * i, 0.33, h0 + 9.8 + 0.17 * j + (0.09 + 0.035 * i) * math.sin(i * 1.7 + j * 0.8) + 0.1 * i * (0.3 + 0.5 * j)) for i in range(6 - (j == 2))], (0xffd9ec, 0xffb3d4, 0xd9b3ff)[j], 0.026)
L.S.house(1052, -350, 6120, 0xd3d5da, r=260, reach=260); L.S.houses[-1]['style'] = 2          # (the map took the great hall for flats with balconies by its height)
L.word(H, -8.2, 0.03, h0 + 5.4, '7', 5.0, 0x5d4a94, keep=0.7)
for u in (-5.4, 5.4): hold(0.5); H.box('metal', u - 0.22, u + 0.22, 0.0, 0.34, h0 + 5.0, h0 + 5.16, DARK, 's'); hold(0.15); X.box('lamp', u - 0.17, u + 0.17, 0.06, 0.3, h0 + 4.97, h0 + 5.0, 0xffe6c4, 't', True); hold(1.0); glim(H, u, 1.6, 2.4, 1.6, 0xffe0b8, 0.1)
J = L.T(*at(-8.0, 1.95), OUT + 2); j = J.small(); y = L.gy(J); OR = 0xe8935c; hold(0.7); J.box('paint', -1.15, 1.15, -0.5, 0.5, y + 0.22, y + 0.62, OR, ''); [roll(j, u, v, y + 0.2, 0.2, 0.14) for u in (-0.85, 0.85) for v in (-0.5, 0.5)]          # (the lift the hall's number is being painted from)
for i in range(4):
    for v in (-0.4, 0.4): e = y + 0.66 + 1.05 * i; j.bar('metal', (-0.95, v, e), (0.95, v, e + 1.05), 0.05, 0.1, dim(OR, 0.9), skip='az'); j.bar('metal', (0.95, v * 0.88, e), (-0.95, v * 0.88, e + 1.05), 0.05, 0.1, dim(OR, 0.75), skip='az')
q = y + 4.9; J.box('metal', -1.2, 1.2, -0.55, 0.55, q, q + 0.1, 0x5a5b64, ''); [j.box('metal', *sorted((s * 1.18, s * 1.14)), *sorted((r * 0.53, r * 0.49)), q + 0.1, q + 1.15, OR, 'bt') for s in (-1, 1) for r in (-1, 1)]; [(j.box('metal', -1.18, 1.18, *sorted((r * 0.53, r * 0.49)), q + e, q + e + 0.05, OR, ''), j.box('metal', *sorted((r * 1.18, r * 1.14)), -0.5, 0.5, q + e, q + e + 0.05, OR, '')) for e in (0.6, 1.12) for r in (-1, 1)]
j.lathe('paint', -0.7, 0.1, [(0.13, q + 0.1), (0.14, q + 0.36), (0.12, q + 0.36), (0.12, q + 0.32), (0, q + 0.32)], CREAM, 9, cap=False); j.lathe('paint', -0.7, 0.1, [(0.115, q + 0.335), (0, q + 0.335)], 0x8d79b4, 9, cap=False); j.bar('wood', (0.35, 0.3, q + 0.12), (0.75, -0.5, q + 1.9), 0.03, 0.03, WOOD); j.bar('paint', (0.62, -0.53, q + 1.93), (0.9, -0.53, q + 1.93), 0.09, 0.09, 0x8d79b4); hold(1.0); L.solid(J, -1.2, 1.2, -0.6, 0.6, y + 5)

# ================================================================ the black carpet and the truss with its spots
CAR = 0x312e3b; lay(H, [(-2.0, 0.45), (2.0, 0.45), (2.0, 9.0), (-2.0, 9.0)], CAR); lay(H, [(-5.6, 9.0), (5.6, 9.0), (5.6, 18.4), (-5.6, 18.4)], CAR, step=0.8); lay(H, [(-2.0, 18.4), (2.0, 18.4), (2.0, 24.2), (-2.0, 24.2)], CAR)
for a, b in (((-1.86, 0.5), (-1.86, 9.0)), ((1.86, 0.5), (1.86, 9.0)), ((-1.86, 18.4), (-1.86, 24.0)), ((1.86, 18.4), (1.86, 24.0)), ((-5.46, 9.12), (-5.46, 18.28)), ((5.46, 9.12), (5.46, 18.28)), ((-5.46, 18.28), (-1.9, 18.28)), ((1.9, 18.28), (5.46, 18.28)), ((-5.46, 9.12), (-1.9, 9.12)), ((1.9, 9.12), (5.46, 9.12))):       # (its edge taped down)
    w = 0.035; q = [(a[0] - w, a[1]), (a[0] + w, a[1]), (b[0] + w, b[1]), (b[0] - w, b[1])] if a[0] == b[0] else [(a[0], a[1] - w), (b[0], a[1] - w), (b[0], a[1] + w), (a[0], a[1] + w)]; lay(H, q, 0xe9a3c4, 0.07, step=0.8)
RU, V0, V1 = 5.15, 9.5, 17.9; ry = max(L.gy(H, u, v) for u in (-RU, RU) for v in (V0, V1)) + 3.95
for u in (-RU, RU):
    for v in (V0, V1): y = L.gy(H, u, v); L.truss(H, (u, v, y), (u, v, ry), 0.3, every=0.95); H.box('metal', u - 0.45, u + 0.45, v - 0.45, v + 0.45, y - 0.04, y + 0.11, STEEL, 'b'); L.post(H, u, v, 0.3, 4.4)
    L.truss(H, (u, V0, ry), (u, V1, ry), 0.3, every=0.95)
for v in (V0, V1): L.truss(H, (-RU, v, ry), (RU, v, ry), 0.3, every=0.95)
def spot(u, v, tu, tv, col):
    """A stage lamp under the truss, looking at (tu, tv) on the carpet, and its light there."""
    hold(0.5); d = (tu - u, tv - v, -3.7); l = math.sqrt(sum(e * e for e in d)); d = [e / l for e in d]; p = (u, v, ry - 0.4); e = lambda t: tuple(p[i] + d[i] * t for i in range(3)); X.bar('metal', (u, v, ry - 0.15), p, 0.04, 0.2, STEEL, skip='az'); X.bar('paint', e(-0.2), e(0.2), 0.26, 0.26, DARK); hold(0.1); X.bar('lamp', e(0.2), e(0.215), 0.21, 0.21, mixed(col, 0xffffff, 0.45)); hold(1.0)
    glim(H, tu, tv, 2.1, 2.1, col, 0.2, 0.09)
for u, v, tu, tv, c in ((-3.6, V1, -2.6, 14.4, 0xffe2c0), (-1.4, V1, -2.4, 12.6, 0xffb3cf), (1.4, V1, 2.4, 12.6, 0xb8e6ff), (3.6, V1, 2.6, 14.4, 0xffe2c0), (-3.4, V0, -2.8, 11.6, 0xb8a4ff), (0, V0, 0, 11.4, 0xffe2c0), (3.4, V0, 2.8, 11.6, 0xb8a4ff)): spot(u, v, tu, tv, c)
q = L.gy(H, 0, 16.4); hold(0.6); H.box('metal', -1.7, 1.7, 16.2, 16.5, q, q + 0.62, 0x241f2e, 'b'); hold(1.0); L.word(X, 0, 16.51, q + 0.15, 'TÄYSI LUKKO', 0.32, 0xffd9ec, 'lamp', font='slant', lit=True, keep=0.2); L.solid(H, -1.7, 1.7, 16.2, 16.5, q + 0.62)
L.car(*at(-2.75, 13.5), OUT + 27, 's14d #f3f1ec', lift=0.04); L.car(*at(2.75, 13.3), OUT - 27, 'e36d #18a06a', lift=0.04); L.car(*at(0.25, 5.9), OUT + 7, 'rx7d #f2b41c', lift=0.04)

# ================================================================ the race lorry with its ramp down, one car still in it, its awning out over the team's bench
A, y = lorry(L, *at(24.0, 6.3), look(-0.98, 0.1997), 'SIVULUISU', 0x4f86a0, 0xf2c4b0, CYAN); U0, U1, W, Y0, Y1 = -13.6, -1.1, 1.24, 1.05, 3.95; trailer(L, A, y, U0, U1, 1.15); F = A.small()
skin = lambda u, v, e: mixed(0xf4efe6, 0x4f86a0, min(1, max(0, (u + 11.0) / 9)) * 0.85); hold(0.6)
for s in (-1, 1): A.face('paint', [(U0, s * W, y + Y0), (U1, s * W, y + Y0), (U1, s * W, y + Y1), (U0, s * W, y + Y1)], skin, (0, s, 0)); A.face('sheet', [(U0, s * (W - 0.05), y + Y0), (U0 + 6.5, s * (W - 0.05), y + Y0), (U0 + 6.5, s * (W - 0.05), y + Y1 - 0.05), (U0, s * (W - 0.05), y + Y1 - 0.05)], 0xe9e6ef, (0, -s, 0)); A.box('metal', U0 - 0.02, U0 + 0.06, *sorted((s * W, s * (W - 0.09))), y + Y0 - 0.05, y + Y1, 0xc7ccd2, '')
A.face('paint', [(U0, -W, y + Y1), (U1, -W, y + Y1), (U1, W, y + Y1), (U0, W, y + Y1)], 0xeae6e2, (0, 0, 1)); A.face('paint', [(U1, -W, y + Y0), (U1, W, y + Y0), (U1, W, y + Y1), (U1, -W, y + Y1)], 0x4f86a0, (1, 0, 0)); A.face('sheet', [(U0, -W, y + Y1 - 0.05), (U0 + 6.5, -W, y + Y1 - 0.05), (U0 + 6.5, W, y + Y1 - 0.05), (U0, W, y + Y1 - 0.05)], 0xd9d6e4, (0, 0, -1)); A.face('boards', [(U0, -W, y + Y0 + 0.02), (U0 + 6.5, -W, y + Y0 + 0.02), (U0 + 6.5, W, y + Y0 + 0.02), (U0, W, y + Y0 + 0.02)], 0x8a7762, (0, 0, 1)); A.face('sheet', [(U0 + 6.5, -W, y + Y0), (U0 + 6.5, W, y + Y0), (U0 + 6.5, W, y + Y1), (U0 + 6.5, -W, y + Y1)], 0x5a4a86, (-1, 0, 0)); A.box('metal', U0 - 0.02, U0 + 0.06, -W, W, y + Y1 - 0.1, y + Y1, 0xc7ccd2, '')
hold(0.15); [F.box('lamp', U0 + 0.3, U0 + 6.2, s * 0.7 - 0.03, s * 0.7 + 0.03, y + Y1 - 0.09, y + Y1 - 0.06, 0xf3f7ff, 't', True) for s in (-1, 1)]; hold(0.6)
g1 = L.gy(A, U0 - 4.3, 0) + 0.03                                    # (the ramp: the box's own back wall let down)
A.face('boards', [(U0, -W + 0.06, y + Y0), (U0, W - 0.06, y + Y0), (U0 - 4.3, W - 0.06, g1), (U0 - 4.3, -W + 0.06, g1)], 0x9a8a74, (-0.2, 0, 1)); [A.bar('metal', (U0, s * (W - 0.05), y + Y0 - 0.04), (U0 - 4.3, s * (W - 0.05), g1 + 0.01), 0.07, 0.12, 0xc7ccd2, skip='') for s in (-1, 1)]; [F.bar('metal', (U0 - 0.5 - i * 0.62, -W + 0.1, y + Y0 + 0.015 - (y + Y0 - g1) * (0.5 + i * 0.62) / 4.3), (U0 - 0.5 - i * 0.62, W - 0.1, y + Y0 + 0.015 - (y + Y0 - g1) * (0.5 + i * 0.62) / 4.3), 0.05, 0.02, 0xc7ccd2) for i in range(6)]; [F.bar('metal', (U0, s * (W - 0.02), y + 3.1), (U0 - 2.4, s * (W - 0.02), y + Y0 - (y + Y0 - g1) * 2.4 / 4.3), 0.02, 0.02, STEEL, skip='az') for s in (-1, 1)]
hold(1.0); L.solid(A, U0, U1, -W, W, y + Y1); L.solid(A, U0 - 4.0, U0, -W, W, y + Y0 * 0.5); L.car(*L.xz(A, U0 + 2.9, 0), look(0.98, -0.1997), 'v940d #1d3a6e', lift=round(y + Y0 + 0.02 - M.ground(*L.xz(A, U0 + 2.9, 0)), 2))
N = A.turn((-6.4, W + 0.012), 0); n = N.small()                    # (its long side to the yard: slashes of pastel and the team's word)
for i, c in enumerate((0xf0a0bd, 0xf2c48a, 0x9fd0c2, 0xb9a4e0)): e = 0.2 + i * 0.62; N.face('paint', [(e - 1.1, 0, y + Y0 + 0.06), (e - 0.65, 0, y + Y0 + 0.06), (e + 1.15, 0, y + Y1 - 0.06), (e + 0.7, 0, y + Y1 - 0.06)], c, (0, 1, 0))
L.word(N, -4.0, 0.012, y + 2.15, 'SIVULUISU', 1.0, 0x4a3a78, font='slant', keep=0.6); L.word(n, -4.3, 0.012, y + 1.5, 'KAASU POHJAAN', 0.3, 0x5a7f96, font='slant', keep=0.4)
aw0, aw1, ao = -6.9, -1.4, 3.1; hold(0.6); ay = y + 3.35; A.face('sheet', [(aw0, W, ay), (aw1, W, ay), (aw1, W + ao, ay - 0.75), (aw0, W + ao, ay - 0.75)], 0xe9a3c4, (0, 0.2, 1)); A.face('sheet', [(aw0, W + ao, ay - 0.75), (aw1, W + ao, ay - 0.75), (aw1, W + ao, ay - 1.02), (aw0, W + ao, ay - 1.02)], 0xf4efe6, (0, 1, 0))
for u in (aw0 + 0.05, aw1 - 0.05): q = L.gy(A, u, W + ao); A.box('metal', u - 0.03, u + 0.03, W + ao - 0.06, W + ao, q, ay - 0.76, 0xd9d7d2, 'b'); L.post(A, u, W + ao - 0.03, 0.08, 2.2); F.bar('metal', (u, W, ay - 0.02), (u, W + ao, ay - 0.77), 0.04, 0.04, 0xd9d7d2)
hold(1.0); L.tube(A, [(aw0, W + ao + 0.02, ay - 1.05), (aw1, W + ao + 0.02, ay - 1.05)], PINK); glim(A, (aw0 + aw1) / 2, W + 1.9, 3.6, 2.0, 0xffc4d8, 0.3); q = L.gy(A, -4, 3)

q = L.gy(A, -4, 2); L.cabinet(A, -6.2, W + 0.5, q, 0xc8566a); L.cabinet(A, -5.4, W + 0.5, q, 0x5a86a8); L.parts(*L.xz(A, -2.9, W + 2.3), OUT + 6, 0x3d3a55); L.rims(*L.xz(A, -3.6, W + 0.6), OUT, 4, 0xe7c25a); L.chair(*L.xz(A, -5.9, W + 2.2), OUT + 24, 0x5f9ea8); L.chair(*L.xz(A, -5.0, W + 2.4), OUT - 18, 0xb86f86); L.jack(*L.xz(A, -4.6, W + 1.2), OUT + 70)


# ================================================================ the small lorry of tyres at the other side, its tail lift down, a fork lift with the next pallet
B = L.T(*at(-15.6, 5.6), OUT + 180); b = B.small(); y = max(L.gy(B, u) for u in (-3, 3)); BL, PK = 0xe9dcc4, 0xd99bb0      # (u to the east, its nose; v to the hall, so -v is the yard's side)
hold(0.8); B.box('paint', -4.2, 1.6, -1.2, 1.2, y + 0.98, y + 3.5, lambda u, v, e: PK if e < y + 1.5 else BL, 'w'); slab(B, [(1.75, y + 0.5), (3.55, y + 0.5), (3.6, y + 1.45), (3.2, y + 2.6), (1.75, y + 2.7)], -1.1, 1.1, 'paint', PK); B.box('metal', -4.2, 3.0, -0.45, 0.45, y + 0.6, y + 0.98, 0x4a4c57, 't'); hold(1.0)
b.face('glass', [(3.615, -0.95, y + 1.5), (3.615, 0.95, y + 1.5), (3.225, 0.9, y + 2.5), (3.225, -0.9, y + 2.5)], 0x39434e, (0.9, 0, 0.35)); [b.face('glass', [(2.15, s * 1.11, y + 1.5), (3.4, s * 1.11, y + 1.5), (3.05, s * 1.11, y + 2.4), (2.15, s * 1.11, y + 2.4)], 0x39434e, (0, s, 0)) for s in (-1, 1)]; b.box('metal', 3.5, 3.7, -1.1, 1.1, y + 0.42, y + 0.72, 0x4a4c57, ''); hold(0.2); [b.box('lamp', 3.7, 3.72, *sorted((s * 0.65, s * 1.0)), y + 0.52, y + 0.66, 0xfff0d2, 'w', True) for s in (-1, 1)]; hold(1.0)
[roll(b, u, s * 0.98, y + 0.44, 0.44, 0.3, rim=0xd6d8dc) for u in (-2.6, 2.6) for s in (-1, 1)]
hold(0.7); B.face('sheet', [(-4.19, -1.12, y + 1.02), (-4.19, 1.12, y + 1.02), (-4.19, 1.12, y + 3.42), (-4.19, -1.12, y + 3.42)], 0x2f2b3a, (-1, 0, 0)); g = L.gy(B, -5.0) + 0.02; B.box('metal', -5.75, -4.2, -1.1, 1.1, g, g + 0.07, 0x8d939b, ''); [b.bar('metal', (-4.2, s * 0.7, y + 0.8), (-4.9, s * 0.7, g + 0.07), 0.07, 0.07, 0x5a5b64) for s in (-1, 1)]; hold(0.15); b.box('lamp', -4.24, -4.2, -0.9, 0.9, y + 3.3, y + 3.36, 0xf3f7ff, 'e', True); hold(1.0)
for i in range(4): [upright(L.T(*L.xz(B, -4.2, 0), OUT + 90).small(), v, y + 1.33 + 0.56 * i, -0.02, turn=v + i) for v in (-0.84, -0.28, 0.28, 0.84)]                    # (tyres on their edges up to its roof)
R_ = B.turn((-1.3, -1.212), 180); L.word(R_, 0, 0.0, y + 2.1, 'RENKAITA', 0.72, 0x7a4a6e, font='slant', keep=0.6); L.solid(B, -5.7, 3.7, -1.2, 1.2, y + 3.4); glim(B, -5.6, 0, 2.0, 1.7, COOL, 0.2)
def pallet(T, u, v, y, n=4):
    """Tyres four to a layer on a pallet."""
    P = T.turn((u, v), 0); p = P.small(); hold(0.6); [P.box('wood', -0.6, 0.6, e - 0.07, e + 0.07, y + 0.1, y + 0.13, WOOD, '') for e in (-0.5, -0.17, 0.17, 0.5)]; [p.box('wood', e - 0.05, e + 0.05, -0.5, 0.5, y, y + 0.1, dim(WOOD, 0.8), 'b') for e in (-0.5, 0, 0.5)]; hold(1.0)
    for a, c in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)): x, z = L.xz(P, a, c); tyres(x, z, n, y=y + 0.13, solid=False)
K = L.T(*at(-6.6, 7.4), OUT - 90 + 8); k = K.small(); y = L.gy(K); YL = 0xf0b64a                       # (it looks at the lift: +v its forks' way)
hold(0.7); slab(K.turn((0, 0), 90), [(-1.25, y + 0.28), (0.55, y + 0.2), (0.55, y + 0.6), (-0.1, y + 0.72), (-0.35, y + 1.05), (-1.15, y + 1.1), (-1.32, y + 0.8)], -0.5, 0.5, 'paint', YL); K.box('paint', -0.52, 0.52, -1.42, -1.1, y + 0.3, y + 0.98, 0x3f3b4c, ''); K.box('paint', -0.24, 0.24, -0.62, -0.18, y + 1.1, y + 1.2, DARK, 'b'); K.box('paint', -0.24, 0.24, -0.72, -0.62, y + 1.15, y + 1.62, DARK, '')
for s in (-1, 1): k.bar('metal', (s * 0.46, -1.0, y + 1.05), (s * 0.44, -0.75, y + 2.1), 0.05, 0.05, DARK); k.bar('metal', (s * 0.46, 0.4, y + 0.6), (s * 0.44, 0.12, y + 2.1), 0.05, 0.05, DARK); K.box('metal', *sorted((s * 0.3, s * 0.4)), 0.62, 0.74, y + 0.1, y + 2.25, 0x5a5b64, ''); K.box('metal', *sorted((s * 0.2, s * 0.32)), 0.78, 1.95, y + 0.42, y + 0.46, 0x8d939b, ''); k.box('metal', *sorted((s * 0.2, s * 0.32)), 0.74, 0.8, y + 0.42, y + 1.15, 0x8d939b, '')
for i in range(5): k.box('metal', -0.46, 0.46, -0.72 + i * 0.2, -0.66 + i * 0.2, y + 2.08, y + 2.13, DARK, '')
k.box('metal', -0.4, 0.4, 0.62, 0.72, y + 2.2, y + 2.28, 0x5a5b64, ''); k.bar('metal', (0, 0.2, y + 0.75), (0, 0.05, y + 1.35), 0.04, 0.04, DARK); k.lathe('lamp', 0.3, -0.7, [(0.05, y + 2.13), (0.05, y + 2.23), (0, y + 2.26)], 0xffa63c, 7); hold(1.0); G = K.turn((0, 0), 90)
[roll(G.small(), u, s * 0.5, y + r, r, 0.2, rim=YL) for u, r in ((0.3, 0.3), (-0.95, 0.24)) for s in (-1, 1)]; pallet(K, 0, 1.42, y + 0.36, 4); L.solid(K, -0.6, 0.6, -1.45, 2.05, y + 1.4)
for u, v, n in ((-9.4, 10.2, 5), (-11.0, 10.4, 3)): P = L.T(*at(u, v), OUT + 6 * noise(u)); pallet(P, 0, 0, L.gy(P), n); L.solid(P, -0.62, 0.62, -0.62, 0.62, L.gy(P) + 0.2 * n)

# ================================================================ what is to stand in the hall and cannot stop being looked at: a handbrake, a knuckle, an engine
def plinth(u, v, deg, text, col=0x4a4066, w=1.1, h=0.78):
    T = L.T(*at(u, v), OUT + deg); y = L.gy(T); a = w / 2; hold(0.65); T.box('paint', -a, a, -0.4, 0.4, y - 0.05, y + h, lambda u, v, e: mixed(col, 0x1f1b2b, min(1, max(0, (y + 0.5 - e) / 0.5))), 'b'); T.box('paint', -a - 0.03, a + 0.03, -0.43, 0.43, y + h, y + h + 0.05, CREAM, ''); hold(1.0); L.tube(T, [(-a, 0.44, y + h - 0.03), (a, 0.44, y + h - 0.03)], PINK); L.word(T.small(), 0, 0.41, y + h - 0.36, text, 0.17, WHITE, font='slant', keep=0.5); L.solid(T, -a, a, -0.4, 0.4, y + h + 0.5); glim(T, 0, 1.0, 1.8, 1.1, 0xffc4d8, 0.12); return T, T.small(), y + h + 0.05
T, F, q = plinth(7.4, 16.4, -14, 'KÄSIJARRU')                       # (the hydraulic handbrake: a foot, a cylinder with its pot, a lever as long as an arm)
F.box('metal', -0.34, 0.3, -0.07, 0.07, q, q + 0.03, STEEL, 'b'); [F.box('metal', -0.02, 0.12, *sorted((s * 0.05, s * 0.075)), q + 0.03, q + 0.26, 0x8d939b, 'b') for s in (-1, 1)]; F.bar('metal', (0.05, 0, q + 0.1), (0.16, 0, q + 0.66), 0.035, 0.05, 0xd6d8dc); F.bar('paint', (0.16, 0, q + 0.64), (0.215, 0, q + 0.9), 0.065, 0.065, 0xf08ab0); F.bar('metal', (-0.3, 0, q + 0.13), (0.0, 0, q + 0.15), 0.07, 0.07, 0xc8453e); F.lathe('milk', -0.22, 0, [(0.05, q + 0.17), (0.05, q + 0.28)], 0xf2e2a8, 9); F.lathe('paint', -0.22, 0, [(0.055, q + 0.28), (0.055, q + 0.31)], DARK, 9); F.tube('paint', [(-0.3, 0, q + 0.13), (-0.42, 0.03, q + 0.12), (-0.48, 0.16, q + 0.03), (-0.36, 0.26, q + 0.02), (-0.1, 0.28, q + 0.02)], 0.012, 0x3f6f9a, 5)
T, F, q = plinth(9.7, 13.9, -20, 'KULMA 65')                        # (the knuckle: hub and disc turned as far as it goes, two arms far longer than the car's own)
K2 = T.turn((0.18, 0), 65); f = K2.small(); y = q + 0.36
for r0, r1, v, c in ((0.0, 0.07, 0.1, 0xd6d8dc), (0.07, 0.19, 0.045, 0xb9bdc3)):
    n = 14; A2 = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    for a, b in zip(A2, A2[1:] + A2[:1]): f.face('metal', [p for p in ((a[0] * r0, v, y + a[1] * r0), (a[0] * r1, v, y + a[1] * r1), (b[0] * r1, v, y + b[1] * r1), (b[0] * r0, v, y + b[1] * r0))][(0 if r0 else 1):], c, (0, 1, 0)); f.face('metal', [(a[0] * r1, v - 0.03, y + a[1] * r1), (b[0] * r1, v - 0.03, y + b[1] * r1), (b[0] * r1, v, y + b[1] * r1), (a[0] * r1, v, y + a[1] * r1)], dim(c, 0.85), (a[0] + b[0], 0, a[1] + b[1])); f.face('metal', [(a[0] * r1, v - 0.03, y + a[1] * r1), (b[0] * r1, v - 0.03, y + b[1] * r1), (0, v - 0.03, y)], dim(c, 0.7), (0, -1, 0))
f.box('metal', -0.06, 0.06, -0.06, 0.02, y - 0.2, y + 0.24, 0x4b4d57, ''); f.box('paint', 0.1, 0.2, -0.05, 0.12, y - 0.02, y + 0.16, 0xf08ab0, ''); f.bar('metal', (-0.04, -0.03, y - 0.06), (-0.2, -0.3, y - 0.08), 0.06, 0.05, 0x4b4d57)
F.bar('metal', (0.14, -0.05, q + 0.14), (-0.5, -0.12, q + 0.08), 0.06, 0.05, 0xe0b04a); F.bar('metal', (0.12, -0.06, q + 0.16), (-0.46, 0.22, q + 0.07), 0.045, 0.045, 0xe0b04a); [F.lathe('metal', u, v, [(0.05, q), (0.05, q + 0.12)], STEEL, 8) for u, v in ((-0.5, -0.12), (-0.46, 0.22))]; F.lathe('metal', 0.18, 0, [(0.09, q), (0.08, q + 0.03), (0.025, q + 0.05), (0.025, q + 0.18)], 0x8d939b, 8)
L.engine(*at(-7.6, 15.4), OUT + 24, 0xb3a9a0); L.engine(*at(7.0, 19.6), OUT - 30, 0x9aa1a8); L.rims(*at(-7.0, 13.4), OUT + 30, 4, 0x9fd8d2)

# ================================================================ the small stage: two bucket seats turned to each other, a screen with two cars' lines round one bend
S0 = L.T(*at(-13.4, 17.4), OUT - 34); y = L.gy(S0); s_ = S0.small(); t = y + 0.42; hold(0.7); S0.box('boards', -2.7, 2.7, -1.5, 1.5, t - 0.06, t, 0x5a5470, ''); S0.box('sheet', -2.66, 2.66, -1.46, 1.46, y - 0.1, t - 0.06, 0x2a2436, 'bt'); hold(1.0); L.solid(S0, -2.7, 2.7, -1.5, 1.5, t); L.tube(S0, [(-2.7, 1.52, t - 0.03), (2.7, 1.52, t - 0.03)], VIOLET, 0.02); s_.box('wood', 2.75, 3.25, 0.2, 1.1, y, y + 0.2, WOOD, 'b')
hold(0.6); S0.box('paint', -1.75, 1.75, -1.3, -1.2, t + 0.75, t + 2.7, 0x1d1a27, ''); [S0.box('metal', u - 0.04, u + 0.04, -1.34, -1.26, t, t + 2.75, 0x5a5b64, '') for u in (-1.5, 1.5)]; hold(0.15); s_.face('lamp', [(-1.68, -1.19, t + 0.82), (1.68, -1.19, t + 0.82), (1.68, -1.19, t + 2.63), (-1.68, -1.19, t + 2.63)], lambda u, v, e: mixed(0x3a3566, 0x7a4a7e, (e - t - 0.8) / 1.9), (0, 1, 0), True); hold(1.0)
for o, c in ((0.0, 0xffc2dc), (0.16, 0xb8f2ff)):
    P = [(-1.45 + 0.1 * o, 0.25 + o), (-0.9, 0.95 + o), (-0.35, 1.3 + o * 0.8), (0.2, 1.2 + o * 0.4), (0.5, 0.85 - o * 0.2), (0.75, 0.5 - o * 0.5), (1.1, 0.42 - o), (1.5, 0.7 - o)]
    for a, b in zip(P, P[1:]): hold(0.1); s_.bar('lamp', (a[0], -1.18, t + 0.86 + a[1]), (b[0], -1.18, t + 0.86 + b[1]), 0.008, 0.05, c, skip='az'); hold(1.0)
for u, v, d, c in ((-0.95, 0.05, -36, 0xd9527a), (0.95, 0.05, 36, 0x4f7fa8)):                                        # (racing seats on a pair of rails)
    Q = S0.turn((u, v), d); r = Q.small(); hold(0.6); r.box('metal', -0.2, 0.2, -0.24, 0.24, t, t + 0.16, 0x33343b, 'b'); Q.box('paint', -0.24, 0.24, -0.24, 0.3, t + 0.16, t + 0.3, c, ''); [Q.box('paint', *sorted((s * 0.24, s * 0.31)), -0.26, 0.24, t + 0.16, t + 0.46, dim(c, 0.8), 'b') for s in (-1, 1)]; hold(1.0)
    B2 = [(0.25, 0.3, -0.2), (0.27, 0.72, -0.3), (0.31, 0.95, -0.36), (0.15, 1.02, -0.38), (0.14, 1.24, -0.43)]
    for (w0, e0, v0), (w1, e1, v1) in zip(B2, B2[1:]): r.face('paint', [(-w0, v0, t + e0), (w0, v0, t + e0), (w1, v1, t + e1), (-w1, v1, t + e1)], c, (0, 1, 0.2)); r.face('paint', [(-w0, v0 - 0.09, t + e0), (w0, v0 - 0.09, t + e0), (w1, v1 - 0.09, t + e1), (-w1, v1 - 0.09, t + e1)], 0x26252b, (0, -1, 0)); [r.face('paint', [(s * w0, v0, t + e0), (s * w0, v0 - 0.09, t + e0), (s * w1, v1 - 0.09, t + e1), (s * w1, v1, t + e1)], dim(c, 0.75), (s, 0, 0)) for s in (-1, 1)]
    [r.face('paint', [(s * 0.07 - 0.025, -0.165 + 0.0, t + 0.31), (s * 0.07 + 0.025, -0.165, t + 0.31), (s * 0.07 + 0.025, -0.325, t + 0.97), (s * 0.07 - 0.025, -0.325, t + 0.97)], CREAM, (0, 1, 0.2)) for s in (-1, 1)]
s_.lathe('paint', 0, 0.25, [(0.2, t), (0.2, t + 0.03), (0.03, t + 0.05), (0.03, t + 0.45), (0.26, t + 0.47), (0.26, t + 0.5), (0, t + 0.5)], 0xe9e4d8, 10, cap=False); s_.lathe('paint', 0.05, 0.25, [(0.11, t + 0.5), (0.14, t + 0.58), (0.13, t + 0.68), (0.07, t + 0.76), (0, t + 0.78)], 0x9fd0c2, 10, cap=False); s_.box('glass', -0.04, 0.14, 0.36, 0.39, t + 0.58, t + 0.67, 0x26252b, '')
for u, v in ((-0.35, 0.75), (0.4, 0.8)): s_.lathe('metal', u, v, [(0.13, t), (0.13, t + 0.02), (0.012, t + 0.03), (0.012, t + 1.25)], DARK, 7); s_.bar('metal', (u, v, t + 1.25), (u * 1.5, v - 0.2, t + 1.32), 0.04, 0.04, 0x55565e)
L.speakers(*L.xz(S0, -3.3, 0.6), OUT - 20, 2); L.pool3(S0, 0, 0.3, t + 0.03, 2.6, 1.4, 0xd9b3ff, 0.2); L.halo(S0, 0, -1.36, t + 1.7, 2.6, 1.6, VIOLET, 0.08)
for i, (u, v, d) in enumerate(((-1.7, 4.2, 176), (-0.8, 4.1, 183), (0.1, 4.3, 178), (1.1, 4.1, 190), (-1.2, 5.3, 170), (0.8, 5.4, 186))): L.chair(*L.xz(S0, u, v), OUT - 34 + d, (0x5f9ea8, 0xb86f86)[i % 2])

# ================================================================ the boxes everything came in
for u, v, d, w, h, c, o in ((-7.2, 11.6, 8, 1.2, 0.8, 0x35323f, True), (6.9, 10.9, -12, 1.4, 0.75, 0x4a3550, False), (7.9, 9.3, 80, 1.1, 0.95, 0x35323f, False), (-9.8, 13.0, 40, 1.0, 0.7, 0x2f4a52, False), (-16.6, 14.2, -20, 1.4, 0.8, 0x35323f, False)):
    T, q = case(*at(u, v), OUT + d, w, 0.62, h, c, open_=o)
    if u in (6.9, -16.6): case(*at(u + 0.1, v), OUT + d + 5, 0.9, 0.55, 0.45, 0x5a4a86, y=q)
L.reel(*at(6.3, 8.0), 0.5, 0.62); L.reel(*at(-6.4, 18.2), 0.42, 0.5); cable = lambda P: X.tube('paint', [(u, v, L.gy(H, u, v) + 0.045) for u, v in P], 0.016, 0x1f1e25, 4)
cable([(-6.4, 18.0), (-6.9, 17.0), (-6.2, 16.0), (-5.7, 14.4), (-5.85, 12.0), (-5.6, 9.9)]); cable([(6.3, 8.2), (5.9, 8.9), (5.75, 10.4), (6.0, 13.0), (5.8, 15.6), (5.7, 17.6)]); cable([(-6.5, 18.4), (-8.0, 19.4), (-9.6, 19.0), (-11.0, 18.0)])
T = L.T(*at(-4.6, 2.2), OUT + 4); y = L.gy(T); f = T.small(); hold(0.6); T.box('boards', -0.9, 0.9, -0.35, 0.35, y + 0.72, y + 0.76, 0xd2ab7a, ''); [f.box('metal', s * 0.8 - 0.02, s * 0.8 + 0.02, r * 0.28 - 0.02, r * 0.28 + 0.02, y, y + 0.72, STEEL, 'bt') for s in (-1, 1) for r in (-1, 1)]; f.lathe('metal', -0.55, 0, [(0.09, y + 0.76), (0.1, y + 0.98), (0.06, y + 1.06), (0.0, y + 1.08)], 0xc8566a, 9); [f.lathe('paint', -0.3 + 0.11 * i, 0.1 * (i % 2), [(0.035, y + 0.76), (0.04, y + 0.86)], WHITE, 7) for i in range(3)]; f.box('paint', 0.1, 0.7, -0.22, 0.2, y + 0.762, y + 0.768, 0xdfe6ef, 'b'); hold(1.0); L.solid(T, -0.9, 0.9, -0.35, 0.35, y + 0.76)      # (coffee, the plan of the hall)
L.lights([at(-6.2, 20.4), at(-10.6, 24.4), at(-17.6, 23.0)], h=3.4, cols=(WARM, 0xffd0a0))

# ================================================================ across the way: a low trailer still loaded with girders, the light tower, those who wait for their turn along the round wall
T = L.T(-299.2, 6018.7, 166.1); L.flatbed(-299.2, 6018.7, 166.1, 9.0); y = L.gy(T) + 0.62
for v, e in ((-0.55, 0), (0, 0), (0.55, 0), (-0.28, 0.42)): L.truss(T, (-3.6 + 0.3 * (v > 0), v, y + 0.24 + e), (3.0 + 0.3 * (v > 0), v, y + 0.24 + e), 0.36, every=1.1)
L.flood(-314.6, 6009.6, look(0.55, 0.83), 7.5, 3, 0xffe6c4, 11, 0.045); T = L.T(-315.4, 6010.6, 35); y = L.gy(T); hold(0.7); T.box('paint', -0.9, 0.9, -0.5, 0.5, y + 0.25, y + 1.25, 0xe9c25a, ''); T.small().box('metal', -0.7, -0.1, 0.5, 0.51, y + 0.4, y + 1.0, 0x55565e, 'n'); T.small().box('metal', -0.9, 0.9, -0.5, 0.5, y + 1.25, y + 1.29, 0x55565e, ''); [roll(T.small(), 0.2, s * 0.62, y + 0.27, 0.27, 0.16) for s in (-1, 1)]; hold(1.0); L.solid(T, -0.95, 0.95, -0.6, 0.6, y + 1.3)
def rubber(P, o, w=0.23, dark=0.5):
    """One tyre's mark o metres to the right of the line P (x, z), thin at both its ends."""
    n = len(P); s = 0.0; prev = None
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); s += math.dist(p, P[i - 1]) if i else 3.0; f = 1 - (1 - dark) * min(1, i / 7, (n - 1 - i) / 9); f = (f, f, f * 1.03); row = [(*L.S.uv(q), M.ground(*q) + 0.03) for q in ((p[0] - d[1] * (o + e), p[1] + d[0] * (o + e)) for e in (-w / 2, w / 2))]
        if prev: L.raw('skid', [prev[0][0], prev[0][1], row[1], row[0]], [prev[2], prev[2], f, f], [(0, prev[1]), (1, prev[1]), (1, s), (0, s)])
        prev = (row, s, f)
P = [(-336.0 + 1.1 * i, 6029.2 + 0.013 * i * i) for i in range(11)]; P += [(-324.0 + 0.9 * q + (5.5 - 0.9 * q) * math.sin(6.283 * q), 6025.0 + (5.5 - 0.9 * q) * math.cos(6.283 * q)) for q in (i / 46 for i in range(1, 47))]; e = P[-1]; P += [(e[0] + i, e[1] + 0.022 * i * i) for i in range(1, 13)]
for o in (-0.66, 0.66): rubber(P, o)                                  # (one of them could not wait for tomorrow: in from the wall, once round, and off to the carpet)
L.rubbish(-306.4, 6006.6); L.pallets(-307.6, 6007.4, 30, 5); L.drums(-305.2, 6005.4, 10, 2)
for x, z, d, c in ((-342.6, 6010.6, 324, 'r32 ~3a3e44'), (-339.6, 6008.6, 322, 'golf2 #0f4d38'), (-333.7, 6003.6, 317, 's2 #c4c8cc'), (-331.2, 6001.4, 314, 'civic #f2b90f'), (-325.0, 5995.0, 316, 'sierra #16264f'), (-322.4, 5992.4, 306, 'golf2 #40359a')): L.car(x, z, d + 6 * (noise(x, 2) - 0.5), c)
L.car(-352.4, 6015.6, look(-0.87, 0.5), 'hiace #8a1f1c')
L.chair(-336.7, 6005.2, 300, 0xc9a24d); L.chair(-337.6, 6006.4, 340, 0x5f9ea8); L.cooler(-336.3, 6006.5, 20); L.boombox(-328.2, 5997.6, 315); L.under(-331.2, 6001.4, 314 - 180, CYAN, 0.45)

L.done()
