"""The shore road round Kaivopuisto on a first Friday (24 Dec 2026): the cruisers of 1982 ended their evenings at this car park by the sea, and by 1985 its bays were
fought over. Here are the bays as they fill today, the old Americans among them; a coffee cart and folding chairs on the setts in the middle, a kiosk of ice cream with
a cone on its roof that the whole shore sees, a wooden boat for sale on its trestles; and the map's missing café beside the sea wall: the low house with its brown
roof, the white sail over its terrace and the glass pavilion with eight sides. A word to the drivers on a wheeled sign: slowly does it.
The café closed at the end of August 2026 to be built anew by spring 2027: it stands here as it did.
    <Blender python> tools/hel/blender/cars_kaivopuisto.py"""
import math

from carlife import AMBER, CREAM, CYAN, DARK, Life, M, PINK, STEEL, WARM, WHITE, dim, hold, mixed

O = (745.0, 11545.0); L = Life('cars_kaivopuisto', O); G = L.T(*O, 0)                          # (G: the map's own axes, u east and v south of O)
at = lambda x, z: (x - O[0], z - O[1])
BARK, BOARD, SLATE, GREEN, WAFER = 0x86705f, 0xe9dfca, 0xcdc6ba, 0x5f8f7c, 0xd9a566


# ---- shapes of its own
def rings(F, part, R, col, n=6):
    """A rounded body along u: R [(u, v, y, half width, half height)...]."""
    for a, b in zip(R, R[1:]):
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; q = lambda r, t: (r[0], r[1] + r[3] * math.cos(t), r[2] + r[4] * math.sin(t)); m = (t0 + t1) / 2
            F.face(part, [q(a, t0), q(a, t1), q(b, t1), q(b, t0)], col(m) if callable(col) else col, ((a[4] - b[4]) * (b[0] - a[0]) * 4, math.cos(m), math.sin(m)))


def gull(x, z, deg, y=None, peck=False):
    """A herring gull standing, its beak to +u; peck: its head down at something on the ground."""
    F = L.T(x, z, deg).small(); y = M.ground(x, z) if y is None else y; h = -0.2 if peck else 0.0; hold(0.4); back = lambda t: 0xa9b3bd if math.sin(t) > 0.3 else 0xf6f4ef
    rings(F, 'paint', [(-0.27, 0, y + 0.23, 0.02, 0.012), (-0.1, 0, y + 0.22, 0.07, 0.06), (0.05, 0, y + 0.23, 0.085, 0.08), (0.14, 0, y + 0.27 + h * 0.2, 0.06, 0.065)], back); rings(F, 'paint', [(0.14, 0, y + 0.27 + h * 0.2, 0.06, 0.065), (0.2, 0, y + 0.36 + h * 0.8, 0.04, 0.045), (0.25, 0, y + 0.38 + h, 0.038, 0.04), (0.285, 0, y + 0.37 + h, 0.015, 0.015)], 0xf6f4ef)
    F.bar('paint', (0.28, 0, y + 0.37 + h), (0.35, 0, y + 0.355 + h), 0.018, 0.022, 0xe9b640, 'a'); F.bar('paint', (-0.25, 0, y + 0.235), (-0.35, 0, y + 0.225), 0.05, 0.02, 0x2f3035, 'a')
    for s in (-1, 1): F.bar('paint', (0.0, s * 0.035, y), (0.0, s * 0.035, y + 0.17), 0.013, 0.013, 0xe0a47a, 'az')
    hold(1.0)


def graded(T, pts, f):
    """A face's shades by its own corners (a colour function is asked in the place's own frame, not in the turned one's)."""
    W = [(*T.P(p[0], p[1]), p[2]) for p in pts]; C = [f(*p) for p in pts]; return lambda *q: C[min(range(len(W)), key=lambda i: math.dist(W[i], q))]


def ledge(pts, top, t=0.34, col=SLATE):
    """A low wall of grey stone along points of the map, its cap a little proud; it stops a car from both sides."""
    for a, b in zip(pts, pts[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); T = L.T(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); n = max(1, round(l / 1.1))
        for i in range(-1, n):                                      # (its blocks in courses, every other one shifted half a block)
            for j in range(3):
                u0, u1 = max(0, l * (i + (0.5 if j % 2 else 0)) / n), min(l, l * (i + 1 + (0.5 if j % 2 else 0)) / n)
                if u1 - u0 > 0.02: h1 = top - 0.09 - 0.36 * j; T.box('stone', u0, u1, -t / 2 + 0.012 * (j % 2), t / 2 - 0.012 * (j % 2), h1 - 0.36 if j < 2 else min(L.gy(T, u0), L.gy(T, u1)) - 0.3, h1, dim(col, 0.84 + 0.3 * L.r.random()), 'bt' + ('' if u0 < 0.01 else 'w') + ('' if u1 > l - 0.01 else 'e'))
        T.box('stone', -t / 2 - 0.04, l + t / 2 + 0.04, -t / 2 - 0.05, t / 2 + 0.05, top - 0.09, top, 0xcfcac0, 'b')
    L.S.wall(*pts, top=top, both=True)


def house(T, u0, u1, d, y, eave, ridge, lit, glazed=False, chimney=()):
    """One roof of the café along u, its front at v 0, d deep: cream boards, a band of windows, a brown roof of sheet metal that reaches out over the terrace."""
    F = T.small(); lo = y - 1.0; h0, h1 = (y + 0.35, eave - 0.2) if glazed else (y + 0.95, eave - 0.3); hold(0.8); m = -d / 2
    T.box('boards', u0, u1, -d, -d + 0.1, lo, eave, BOARD, 'bts'); T.box('boards', u0, u1, -0.1, 0, lo, h0, BOARD, 'bn'); T.box('boards', u0, u1, -0.1, 0, h1, eave, BOARD, 'nt')
    for u, o in ((u0, -1), (u1, 1)):
        T.face('boards', [(u, -d, lo), (u, 0, lo), (u, 0, h0), (u, -d, h0)], BOARD, (o, 0, 0)); T.face('boards', [(u, -d, h1), (u, 0, h1), (u, 0, eave), (u, m, ridge), (u, -d, eave)], BOARD, (o, 0, 0))
        if glazed: T.face('lamp', [(u - o * 0.06, -d, h0), (u - o * 0.06, 0, h0), (u - o * 0.06, 0, h1), (u - o * 0.06, -d, h1)], lambda a, b, q: mixed(0xffe0ac, 0xc98a62, (q - h0) / (h1 - h0)), (o, 0, 0), True); [F.box('paint', u - 0.05, u + 0.05, q - 0.05, q + 0.05, h0, h1, 0x6a574c, 'bt') for q in (-d + 0.05, -d * 0.8, -d * 0.6, -d * 0.4, -d * 0.2, -0.05)]; F.box('paint', u - 0.04, u + 0.04, -d, 0, h0 + (h1 - h0) * 0.7, h0 + (h1 - h0) * 0.7 + 0.07, 0x6a574c, '')
        else: T.face('boards', [(u, -d, h0), (u, 0, h0), (u, 0, h1), (u, -d, h1)], BOARD, (o, 0, 0))
    n = round((u1 - u0) / 1.35); w = (u1 - u0) / n; hold(0.3)
    for i in range(n):                                              # (the windows, lamps on behind most of them)
        a, b = u0 + i * w + 0.05, u0 + (i + 1) * w - 0.05; on = i % 5 != 3 or glazed
        T.face('lamp' if on else 'glass', [(a, -0.06, h0), (b, -0.06, h0), (b, -0.06, h1), (a, -0.06, h1)], (lambda p, r, q: mixed(0xffdca4, 0xb9775c, (q - h0) / (h1 - h0) * 0.9)) if on else 0x4a5566, (0, 1, 0), on); F.lathe('lamp', (a + b) / 2, -0.03, [(0.14, h1 - 0.42), (0.1, h1 - 0.3), (0.015, h1 - 0.26), (0.012, h1)], 0xfff8e4, 7, cap=False) if on and i % 2 == 0 else None; c = 0x6a574c if glazed else WHITE; F.box('paint', a - 0.07 if glazed else a - 0.05, a, -0.08, 0.02, h0, h1, c, 'nbt'); F.box('paint', a, b, -0.03, 0.01, h0 + (h1 - h0) * 0.68, h0 + (h1 - h0) * 0.68 + 0.04, c, 'nwe')
    F.box('paint', u0, u1, -0.03, 0.06, h0 - 0.06, h0, WHITE, 'n'); hold(0.8); p = 0.55; e0 = eave - (ridge - eave) * p / (d / 2)
    for s, v in ((1, p), (-1, -d - p)): T.face('metal', [(u0 - 0.4, v, e0), (u1 + 0.4, v, e0), (u1 + 0.4, m, ridge + 0.02), (u0 - 0.4, m, ridge + 0.02)], BARK, (0, s, 1.4)); T.face('boards', [(u0 - 0.4, v, e0 - 0.05), (u1 + 0.4, v, e0 - 0.05), (u1 + 0.4, m, ridge - 0.03), (u0 - 0.4, m, ridge - 0.03)], mixed(BOARD, WARM, 0.5) if s > 0 else BOARD, (0, -s, -1.4)); T.box('paint', u0 - 0.4, u1 + 0.4, v - 0.03, v + 0.03, e0 - 0.16, e0 + 0.02, dim(BARK, 0.8), '')
    for u in (u0 - 0.4, u1 + 0.4):
        for v in (p, -d - p): T.bar('paint', (u, v, e0 - 0.06), (u, m, ridge - 0.05), 0.05, 0.18, dim(BARK, 0.8))
    n = round((u1 - u0) / 1.0)
    for i in range(n + 1): u = u0 - 0.35 + (u1 - u0 + 0.7) * i / n; [F.bar('metal', (u, v, e0 + 0.03), (u, m, ridge + 0.05), 0.03, 0.04, dim(BARK, 0.88), 'azb') for v in (p, -d - p)]
    for u in chimney: T.box('stone', u - 0.35, u + 0.35, m - 0.9, m - 0.3, ridge - 0.8, ridge + 0.75, 0xa58a7a, 'b'); T.box('metal', u - 0.4, u + 0.4, m - 0.95, m - 0.25, ridge + 0.75, ridge + 0.82, DARK, 'b')
    hold(1.0)


def sail(C, mid, rows=5, segs=8):
    """A tent of white cloth drawn tight between points (x, z, y) round its middle, its edges hollow as a sail's are, warm light under it."""
    P = [(*at(x, z), y) for x, z, y in C]; m = (*at(*mid[:2]), mid[2]); n = len(P); E = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        for j in range(segs):
            s = j / segs; bow = 0.62 * s * (1 - s); e = [a[k] + (b[k] - a[k]) * s for k in range(3)]; E.append((e[0] + (m[0] - e[0]) * bow, e[1] + (m[1] - e[1]) * bow, e[2] - 0.35 * s * (1 - s)))
    q = lambda i, t: (m[0] + (E[i % len(E)][0] - m[0]) * t, m[1] + (E[i % len(E)][1] - m[1]) * t, m[2] + (E[i % len(E)][2] - m[2]) * t ** 1.7); hold(0.35)
    for i in range(len(E)):
        for k in range(rows):
            t0, t1 = k / rows, (k + 1) / rows; Q = [q(i, t0), q(i, t1), q(i + 1, t1), q(i + 1, t0)][0 if k else 1:]; Q = Q if k else [q(0, 0), *Q[:2]]
            G.face('sheet', Q, lambda u, v, y: 0xf7f3ea, (0, 0, 1)); U = [(a, b, c - 0.09) for a, b, c in Q]; G.face('lamp', U, lambda u, v, y: mixed(0xfff0d6, 0xe6b9a6, min(1, math.hypot(u - m[0], v - m[1]) / 9.5) ** 1.4), (0, 0, -1), True)
    hold(1.0); G.small().tube('metal', [q(i, 1) for i in range(len(E) + 1)], 0.03, 0xd8d6d0, 5)


def table(x, z, y, deg, seats=3, cloth=0xf4f1ea, col=0xe9e6de):
    """A small round white table and its round chairs, one a little out from it, a candle burning."""
    T = L.T(x, z, deg); F = T.small(); hold(0.5); F.lathe('paint', 0, 0, [(0.2, y), (0.03, y + 0.05), (0.03, y + 0.7), (0.38, y + 0.7), (0.38, y + 0.735)], cloth, 10); hold(0.2); F.lathe('lamp', 0.08, 0.05, [(0.035, y + 0.735), (0.045, y + 0.83)], 0xffc98a, 6, cap=False); hold(0.5)
    for i in range(seats):
        a = 2 * math.pi * i / seats + 0.4; r = 0.72 + (0.3 if i == 1 else 0.0) * L.r.random(); u, v = r * math.cos(a), r * math.sin(a); F.lathe('paint', u, v, [(0.23, y + 0.42), (0.23, y + 0.47)], col, 8); w = [(u + 0.24 * math.cos(a + q), v + 0.24 * math.sin(a + q)) for q in (-1.15, -0.4, 0.4, 1.15)]
        for p, b in zip(w, w[1:]): F.face('paint', [(*p, y + 0.52), (*b, y + 0.52), (*b, y + 0.8), (*p, y + 0.8)], col, (math.cos(a), math.sin(a), 0)); F.face('paint', [(*p, y + 0.52), (*b, y + 0.52), (*b, y + 0.8), (*p, y + 0.8)], dim(col, 0.9), (-math.cos(a), -math.sin(a), 0))
        for p, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)): F.bar('metal', (u + p * 0.15, v + b * 0.15, y), (u + p * 0.14, v + b * 0.14, y + 0.43), 0.022, 0.022, 0xc9c6be, 'az')
    hold(1.0)


def cone(T, u, v, y, h=2.9):
    """An ice cream as tall as a door on a roof: the wafer with its criss-cross, three scoops, a cherry, a tube of light round each."""
    F = T.small(); w, r = h * 0.5, h * 0.17; hold(0.35); T.lathe('paint', u, v, [(0.05, y), (r * 1.02, y + w), (r * 1.12, y + w + 0.03), (r * 1.12, y + w + 0.12), (r * 0.9, y + w + 0.12)], WAFER, 14)
    for i in range(7):
        t = 2 * math.pi * i / 7
        for s in (-1, 1): F.tube('paint', [(u + (0.05 + (r * 1.02 - 0.05) * k / 4 + 0.008) * math.cos(t + s * k * 0.28), v + (0.05 + (r * 1.02 - 0.05) * k / 4 + 0.008) * math.sin(t + s * k * 0.28), y + w * k / 4) for k in range(5)], 0.014, 0xa8743f, 3)
    ball = lambda e, q, g, R, c: T.lathe('paint', u + e, v + g, [(R * math.cos(a), q + R * math.sin(a)) for a in (-1.0, -0.55, -0.1, 0.35, 0.8, 1.2, 1.5)], c, 12)
    q = y + w + r * 0.75; ball(-r * 0.62, q, 0.05, r * 0.82, 0xf6b9c8); ball(r * 0.62, q, 0.05, r * 0.82, 0xb9e3cf); ball(0, q + r * 1.05, 0, r * 0.82, 0xfaf0dc); ball(0.03, q + r * 2.0, 0, r * 0.22, 0xe0465a); hold(1.0)
    F.tube('paint', [(u + 0.03, v, q + r * 2.15), (u + 0.09, v, q + r * 2.45)], 0.012, 0x6a8a5a, 4); f = v + r * 0.98
    L.tube(T, [(u - r * 1.14, f, y + w + 0.06), (u, f - r * 0.9, y - 0.02), (u + r * 1.14, f, y + w + 0.06), (u - r * 1.14, f, y + w + 0.06)], AMBER, 0.026); P = [(u + (-r * 0.62 + r * 0.95 * math.cos(a)), f, q + r * 0.95 * math.sin(a)) for a in [math.radians(d) for d in range(215, 74, -20)]]; P2 = [(u + r * 0.98 * math.cos(a), f, q + r * 1.08 + r * 0.98 * math.sin(a)) for a in [math.radians(d) for d in range(170, 9, -20)]]; P3 = [(2 * u - p[0], p[1], p[2]) for p in P]
    L.tube(T, P, PINK, 0.026); L.tube(T, P2, 0xfff0c8, 0.026); L.tube(T, P3, CYAN, 0.026); L.halo(T, u, f - 0.1, y + h * 0.62, h * 0.9, h * 1.0, PINK, 0.09)


def cart(x, z, deg, name='KAHVI'):
    """A coffee cart on three wheels: the box with its machine and cups before the saddle, a striped cloth on four thin posts, the word in tube."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); hold(0.6); T.box('paint', -0.7, 0.7, -0.38, 0.38, y + 0.34, y + 1.0, 0x7fb3ad, 'b'); T.box('wood', -0.76, 0.76, -0.44, 0.5, y + 1.0, y + 1.05, 0xb58a62, ''); F.box('paint', -0.6, 0.6, 0.38, 0.39, y + 0.44, y + 0.9, CREAM, 'n'); L.word(F, -0.27, 0.402, y + 0.6, 'KAHVIA', 0.15, 0x8a3f55, font='sans', keep=0.4)
    for s in (-1, 1): L.wheel(F, 0.42, s * 0.44, y + 0.3, 0.3, 0.05, 0xd6d8dc, 9)
    F.bar('metal', (-0.7, -0.1, y + 0.5), (-1.45, -0.1, y + 0.45), 0.05, 0.05, 0x7a4a55); F.bar('metal', (-1.2, -0.1, y + 0.45), (-1.32, -0.1, y + 0.95), 0.04, 0.04, 0x7a4a55); F.box('paint', -1.46, -1.2, -0.19, -0.01, y + 0.95, y + 1.01, 0x5a3a2c, ''); L.wheel(F, -1.5, -0.1, y + 0.33, 0.33, 0.05, 0xd6d8dc, 9)
    F.box('metal', -0.62, -0.02, -0.3, 0.1, y + 1.05, y + 1.5, 0xc9ccd2, 'b'); F.box('paint', -0.6, -0.04, 0.1, 0.105, y + 1.36, y + 1.46, 0xa8323f, 'n'); [F.lathe('metal', e, 0.16, [(0.03, y + 1.24), (0.045, y + 1.3)], DARK, 6) for e in (-0.47, -0.18)]; F.box('metal', -0.6, -0.04, 0.02, 0.26, y + 1.05, y + 1.09, 0x8d939b, 'b')
    for i in range(5): F.lathe('paint', 0.14 + 0.1 * (i % 3), -0.14 + 0.12 * (i // 3), [(0.03, y + 1.05), (0.04, y + 1.05 + (0.34, 0.26, 0.4, 0.2, 0.3)[i])], 0xf4f0e6, 7)
    F.lathe('milk', 0.55, 0.2, [(0.1, y + 1.05), (0.1, y + 1.2), (0.03, y + 1.27)], 0xf2dcae, 9); n = 8
    for a in (-0.72, 0.72):
        for b in (-0.4, 0.46): F.bar('metal', (a, b, y + 1.0), (a, b, y + 2.15), 0.03, 0.03, 0xe7e3da, 'az')
    for i in range(n):
        e0, e1 = -0.9 + 1.8 * i / n, -0.9 + 1.8 * (i + 1) / n; c = 0xd98a9c if i % 2 else CREAM
        for v0, h0, v1, h1 in ((-0.6, 2.12, 0.02, 2.42), (0.02, 2.42, 0.68, 2.12)): T.face('sheet', [(e0, v0, y + h0), (e1, v0, y + h0), (e1, v1, y + h1), (e0, v1, y + h1)], c, (0, (v0 + v1) / 2, 1)); T.face('sheet', [(e0, v0, y + h0 - 0.02), (e1, v0, y + h0 - 0.02), (e1, v1, y + h1 - 0.02), (e0, v1, y + h1 - 0.02)], mixed(c, WARM, 0.5), (0, 0, -1))
        for v, o in ((0.68, 1), (-0.6, -1)): T.face('sheet', [(e0, v, y + 2.12), (e1, v, y + 2.12), (e1, v, y + 1.98), ((e0 + e1) / 2, v, y + 1.92), (e0, v, y + 1.98)], dim(c, 0.94), (0, o, 0))
    hold(1.0); F.bar('metal', (-0.7, 0.62, y + 2.4), (0.7, 0.62, y + 2.4), 0.03, 0.03, DARK); [F.bar('metal', (e, 0.62, y + 2.12), (e, 0.62, y + 2.42), 0.03, 0.03, DARK) for e in (-0.6, 0.6)]
    L.neon(T, 0, 0.64, y + 2.46, name, 0.42, AMBER, font='sans', r=0.02, halo=0.08, solid=mixed(AMBER, 0x4a2440, 0.3)); L.solid(T, -1.7, 0.8, -0.45, 0.55, y + 2.2); L.pool(*L.xz(T, 0, 1.3), 2.2, WARM, 0.35, oval=1.3, deg=deg)


def arrow(x, z, deg, rows):
    """An American roadside sign on its own two wheels: a white board of loose letters, an arrow of bulbs over it that points the way its left end looks."""
    T = L.T(x, z, deg); F = T.small(); y = L.gy(T); w, h = 1.55, 1.25; y0 = y + 0.95; hold(0.5)
    T.box('paint', -w, w, -0.13, 0.13, y0, y0 + h, 0xc4576a, ''); T.box('metal', -w - 0.1, w + 0.1, -0.07, 0.07, y + 0.4, y + 0.5, DARK, ''); [T.bar('metal', (e, 0, y + 0.45), (e, 0, y0), 0.08, 0.08, DARK, 'az') for e in (-1.1, 1.1)]; T.bar('metal', (w, 0, y + 0.45), (w + 1.0, 0, y + 0.42), 0.07, 0.07, DARK); F.bar('metal', (w + 0.95, 0, y + 0.42), (w + 0.95, 0, y - 0.02), 0.05, 0.05, STEEL, 'az')
    for s in (-1, 1): L.wheel(F, -0.1, s * 0.42, y + 0.3, 0.3, 0.17, 0xd6d8dc, 5); F.bar('metal', (-0.1, 0, y + 0.3), (-0.1, s * 0.4, y + 0.3), 0.05, 0.05, DARK); F.bar('metal', (s * 1.4, -0.3, y), (s * 1.4, 0.3, y), 0.08, 0.05, DARK); F.bar('metal', (s * 1.4, 0, y), (s * 1.4, 0, y + 0.42), 0.05, 0.05, DARK, 'az')
    up = [(-1.0, 1.05), (0.9, 1.05), (1.35, 0.55), (1.35, 0.1), (1.05, 0.1), (1.05, 0.42), (0.78, 0.75), (-1.0, 0.75), (-1.0, 0.45), (-1.75, 0.9), (-1.0, 1.35)]; Y = y0 + h
    for s in (1, -1):
        t = L.T(x, z, deg + (0 if s > 0 else 180)); f = t.small(); hold(0.3); t.face('milk', [(-w + 0.08, 0.135, y0 + 0.08), (w - 0.08, 0.135, y0 + 0.08), (w - 0.08, 0.135, y0 + h - 0.08), (-w + 0.08, 0.135, y0 + h - 0.08)], 0xfff4de, (0, 1, 0))
        for i, (word, e, c) in enumerate(rows): L.word(f, 0, 0.152, y0 + h - 0.2 - e - i * (e + 0.13), word, e, c, keep=0.5)
        for i in range(len(rows) + 1): f.box('paint', -w + 0.1, w - 0.1, 0.136, 0.145, y0 + h - 0.16 - i * (rows[0][1] + 0.13) - 0.015, y0 + h - 0.16 - i * (rows[0][1] + 0.13), 0xd9cdb8, 'nwe')
        A = [(s * a, 0.07, Y + b) for a, b in up]; hold(0.5); t.face('paint', [A[i] for i in (0, 1, 6, 7)], 0xf0c35a, (0, 1, 0)); t.face('paint', [A[i] for i in (1, 2, 5, 6)], 0xf0c35a, (0, 1, 0)); t.face('paint', [A[i] for i in (2, 3, 4, 5)], 0xf0c35a, (0, 1, 0)); t.face('paint', [A[i] for i in (8, 9, 10)], 0xf0c35a, (0, 1, 0)); Q = A + A[:1]; hold(0.2)
        for a, b in zip(Q, Q[1:]):
            l = math.dist(a, b); n = max(1, round(l / 0.17)); [f.lathe('lamp', a[0] + (b[0] - a[0]) * i / n, 0.1, [(0.0, a[2] + (b[2] - a[2]) * i / n - 0.035), (0.034, a[2] + (b[2] - a[2]) * i / n), (0.0, a[2] + (b[2] - a[2]) * i / n + 0.035)], 0xffe2a8 if i % 2 else 0xffb98a, 5, cap=False) for i in range(n)]
        hold(1.0); L.halo(t, 0, 0.08, Y + 0.7, 4.2, 2.0, AMBER, 0.07)
    for a, b in zip(up, up[1:] + up[:1]): T.face('paint', [(a[0], -0.07, Y + a[1]), (b[0], -0.07, Y + b[1]), (b[0], 0.07, Y + b[1]), (a[0], 0.07, Y + a[1])], 0xb08a3a, (a[1] - b[1], 0, b[0] - a[0]))
    [T.bar('metal', (e, 0, Y - 0.05), (e, 0, Y + 0.8), 0.06, 0.06, DARK, 'az') for e in (-0.8, 0.8)]; L.solid(T, -w, w, -0.45, 0.45, y0 + h); L.pool(x, z, 3.4, AMBER, 0.22)


def boat(x, z, deg, name, col=0x9a5f3a):
    """A clinker-built motor boat of the fifties on its trestles, bow to +u: varnished strakes, a white bottom, its cover rolled half back."""
    T = L.T(x, z, deg); F = T.small(); lo, y = L.foot(T, -2.6, 2.6, -0.9, 0.9); y += 0.72; hold(0.75); n = 9; s = [i / n for i in range(n + 1)]
    beam = lambda t: 0.98 * (1 - max(0, (t - 0.42) / 0.58) ** 2.1) * (0.82 + 0.18 * min(1, t / 0.35)); keel = lambda t: 0.0 + 0.5 * max(0, (t - 0.72) / 0.28) ** 2; sheer = lambda t: 0.95 + 0.42 * t ** 2.2; U = lambda t: -2.9 + 5.8 * t
    K = [(0.0, 0.0), (0.42, 0.1), (0.72, 0.28), (0.9, 0.52), (0.98, 0.76), (1.0, 1.0)]; cols = [0xe9e4d6, 0xe9e4d6, 0x6f9a86, col, dim(col, 1.12)]; p = lambda t, k, e: (U(t) + (0.35 * k[1] if t > 0.99 else 0), e * beam(t) * k[0], y + keel(t) + (sheer(t) - keel(t)) * k[1])
    for e in (-1, 1):
        for a, b in zip(s, s[1:]):
            for i, (k, g) in enumerate(zip(K, K[1:])):
                Q = [p(a, k, e), p(b, k, e), p(b, g, e), p(a, g, e)]; Q = Q if beam(b) > 1e-6 else [Q[0], Q[1], Q[2], Q[3]]; T.face('wood' if i > 2 else 'paint', Q, cols[i], (0.25 * t if (t := b) > 0.7 else 0, e, -0.9 + k[1] * 0.9)); T.face('wood', [(q[0], q[1] * 0.96, q[2] + 0.02) for q in Q], 0xc09060, (0, -e, 0.9 - k[1] * 0.8)) if i > 0 else None
        T.tube('wood', [p(t, K[-1], e) for t in s], 0.035, 0x7a4a2c, 5)
    T.face('wood', [p(0, k, 1) for k in K] + [p(0, k, -1) for k in reversed(K)][:-1], col, (-1, 0, 0)); T.tube('wood', [(U(1), 0, y + keel(1)), (U(1) + 0.36, 0, y + sheer(1) + 0.1)], 0.045, 0x7a4a2c, 5); T.box('wood', U(0.02), U(0.8), -0.03, 0.03, y - 0.09, y + 0.02, 0x7a4a2c, 't')
    for t in (0.2, 0.45): F.box('wood', U(t) - 0.14, U(t) + 0.14, -beam(t) * 0.92, beam(t) * 0.92, y + 0.6, y + 0.64, 0xc99a62, '')
    F.box('paint', U(0.28), U(0.38), -0.28, 0.28, y + 0.25, y + 0.62, 0x7f8f96, 'b'); m = 5; hold(0.5)                                                          # (the engine's box, and the cover over the bow half, a ridge down its middle)
    for i in range(m):
        a, b = 0.52 + 0.48 * i / m, 0.52 + 0.48 * (i + 1) / m
        for e in (-1, 1): g = lambda t, q: (U(t) + (0.34 if t > 0.99 else 0), e * (beam(t) + 0.05) * q, y + sheer(t) + 0.05 + 0.38 * (1 - q) * (1 - t * 0.7)); T.face('sheet', [g(a, 0), g(b, 0), g(b, 1), g(a, 1)], 0x9fc3bd if i % 2 else 0x97bbb5, (0.1, e * 0.5, 1)); T.face('sheet', [g(a, 1), g(b, 1), (*g(b, 1)[:2], g(b, 1)[2] - 0.24), (*g(a, 1)[:2], g(a, 1)[2] - 0.24)], 0x86aaa5, (0, e, 0))
    F.tube('sheet', [(U(0.5), -0.95, y + sheer(0.5) + 0.05), (U(0.5), 0, y + sheer(0.5) + 0.42), (U(0.5), 0.95, y + sheer(0.5) + 0.05)], 0.12, 0x86aaa5, 7); hold(1.0)
    for u in (-1.9, 1.3):                                           # (the trestles, a beam on splayed legs)
        T.box('wood', u - 0.07, u + 0.07, -1.05, 1.05, y - 0.19, y - 0.07, 0x9a8468, ''); [T.bar('wood', (u + q * 0.28, e * 0.95, L.gy(T, u + q * 0.28, e * 0.95) - 0.05), (u, e * 0.72, y - 0.1), 0.08, 0.08, 0x8a745a) for e in (-1, 1) for q in (-1, 1)]; [T.bar('wood', (u, e * 0.9, y - 0.08), (u, e * 0.62, y + 0.3), 0.07, 0.07, 0x8a745a) for e in (-1, 1)]
    t = T.turn((U(0), 0), 90); L.word(t.small(), 0, 0.02, y + 0.62, name, 0.17, 0xf0dcae, font='serif', keep=0.4)
    F.box('paint', 0.05, 1.15, 1.0, 1.03, y + 0.32, y + 0.74, 0xf6f1e4, ''); L.word(F, 0.6, 1.044, y + 0.45, 'MYYDÄÄN', 0.15, 0xa83a4a, keep=0.5); [F.bar('metal', (e, 1.01, y + 0.74), (e, 0.95, y + 1.08), 0.012, 0.012, DARK) for e in (0.2, 1.0)]
    L.solid(T, -2.9, 3.0, -0.95, 1.0, y + 1.2)


def cycles(x, z, deg, n, cols, step=0.72):
    """Bicycles in the stand on the setts, front wheel in: u along the stand."""
    T = L.T(x, z, deg); hold(0.5)
    for i in range(n):
        c = cols[i % len(cols)]
        u = (i - (n - 1) / 2) * step; t = T.turn((u, 0), 90 + L.r.uniform(-3, 3)); F = t.small(); y = L.gy(t); F.tube('metal', [(0.75, -0.13, y), (0.75, -0.13, y + 0.5), (0.75, 0.13, y + 0.5), (0.75, 0.13, y)], 0.016, STEEL, 4)
        if c is None: continue
        for q in (-0.52, 0.52): F.tube('paint', [(q + 0.32 * math.cos(math.pi * k / 6), 0, y + 0.34 + 0.32 * math.sin(math.pi * k / 6)) for k in range(13)], 0.017, DARK, 4); [F.bar('metal', (q + 0.31 * math.cos(a), 0, y + 0.34 + 0.31 * math.sin(a)), (q - 0.31 * math.cos(a), 0, y + 0.34 - 0.31 * math.sin(a)), 0.006, 0.006, 0xc9ccd2, 'az') for a in (0.2, 1.25, 2.3)]
        F.tube('paint', [(-0.52, 0, y + 0.34), (-0.05, 0, y + 0.32), (0.36, 0, y + 0.72), (-0.17, 0, y + 0.72), (-0.05, 0, y + 0.32)], 0.017, c, 4); F.tube('paint', [(-0.52, 0, y + 0.34), (-0.17, 0, y + 0.72), (-0.21, 0, y + 0.88)], 0.013, c, 4); F.tube('paint', [(0.52, 0, y + 0.34), (0.36, 0, y + 0.72), (0.33, 0, y + 0.95), (0.33, -0.22, y + 1.0)], 0.014, c, 4); F.bar('metal', (0.33, 0, y + 0.97), (0.26, 0.24, y + 1.0), 0.025, 0.025, DARK); F.box('paint', -0.33, -0.08, -0.07, 0.07, y + 0.88, y + 0.93, 0x4a3a34, '')
    hold(1.0)


# ---- the café by the sea wall
Y = 2.68; H = L.T(803.0, 11556.3, -14); hold(0.85)
house(H, -20.5, -10.8, 5.2, Y, Y + 2.5, Y + 3.95, True, glazed=True); house(H, -10.6, 4.9, 5.0, Y, Y + 2.35, Y + 3.5, True, chimney=(1.5,)); house(H, 5.1, 21.4, 6.3, Y, Y + 2.75, Y + 4.5, True, chimney=(10.0, 15.6))
L.solid(H, -20.6, 21.5, -6.3, 0.1, Y + 4)
E = [(783.2, 11561.3), (786.8, 11570.2), (796.8, 11579.0), (803.0, 11578.0), (806.0, 11574.8), (819.2, 11570.0), (822.4, 11562.0), (823.7, 11551.4)]; hold(0.8)
for a, b in zip(E[1:], E[2:]):                                      # (the terrace's floor of pale slabs)
    for i in range(3):
        p = lambda q, t: (E[0][0] + (q[0] - E[0][0]) * t, E[0][1] + (q[1] - E[0][1]) * t); G.face('stone', [(*at(*p(a, i / 3)), Y), (*at(*p(a, (i + 1) / 3)), Y), (*at(*p(b, (i + 1) / 3)), Y), (*at(*p(b, i / 3)), Y)][0 if i else 1:], 0xd6cfc4, (0, 0, 1))
hold(1.0); ledge(E[1:], Y + 0.42)
W = L.T(785.0, 11565.75, 0).turn((0, 0), math.degrees(math.atan2(8.9, 3.6))); l = 4.8                                                                            # (its open side to the park: two steps down, planters between them)
for i in range(2): W.box('stone', -l, l, 0.05 + 0.34 * i, 0.4 + 0.34 * i, 2.0, Y - 0.14 * i - 0.02, 0xc9c3b8, 'bn')
for u in (-3.9, -1.3, 1.3, 3.9):
    W.box('wood', u - 0.55, u + 0.55, -0.75, -0.3, Y, Y + 0.5, 0x7d6656, 'b'); W.box('stone', u - 0.5, u + 0.5, -0.7, -0.35, Y + 0.5, Y + 0.52, 0x5a4a42, 'b'); L.solid(W, u - 0.55, u + 0.55, -0.75, -0.3, Y + 0.7); f = W.small(); hold(0.5)
    for i in range(26):                                             # (lavender: thin stems, a head on each)
        a, b = u - 0.45 + 0.9 * L.r.random(), -0.67 + 0.3 * L.r.random(); q = 0.28 + 0.2 * L.r.random(); e, d = L.r.uniform(-0.1, 0.1), L.r.uniform(-0.08, 0.08); f.bar('paint', (a, b, Y + 0.5), (a + e, b + d, Y + 0.5 + q), 0.012, 0.012, 0x8fa588, 'az'); f.bar('paint', (a + e, b + d, Y + 0.5 + q), (a + e * 1.4, b + d * 1.4, Y + 0.62 + q), 0.03, 0.03, 0xa997cf if i % 3 else 0xc3b2e0)
    hold(1.0)
S = [(791.0, 11564.0, Y + 3.3), (797.2, 11559.4, Y + 4.7), (806.3, 11561.6, Y + 3.5), (804.6, 11573.0, Y + 4.3), (793.8, 11575.4, Y + 8.4)]; sail(S, (798.6, 11567.0, Y + 3.9))
for (x, z, y), (bx, bz) in zip(S[:4], ((790.2, 11563.5), (797.2, 11558.6), (806.9, 11560.9), (805.4, 11573.7))): u, v = at(x, z); p, q = at(bx, bz); G.tube('metal', [(p, q, Y), (u, v, y + 0.1)], 0.06, 0xe7e3da, 7); L.S.post(bx, bz, 0.15, Y + 2)
a, b = (*at(794.9, 11574.2), Y), (*at(793.7, 11575.6), Y + 8.7); F = G.small()                                                                                  # (the green mast of lattice at the sea side, leaning out, and its stays)
for i in range(3):
    t = 2 * math.pi * i / 3; o, r = (0.3 * math.cos(t), 0.3 * math.sin(t)), 2 * math.pi * (i + 1) / 3; c = lambda k, w: (a[0] + (b[0] - a[0]) * k + 0.3 * math.cos(w) * (1.15 - 0.9 * abs(2 * k - 1) ** 1.5), a[1] + (b[1] - a[1]) * k + 0.3 * math.sin(w) * (1.15 - 0.9 * abs(2 * k - 1) ** 1.5), a[2] + (b[2] - a[2]) * k)
    G.tube('metal', [c(k / 6, t) for k in range(7)], 0.045, GREEN, 5); [F.bar('metal', c(k / 9, t if k % 2 else r), c((k + 1) / 9, r if k % 2 else t), 0.04, 0.04, GREEN, 'az') for k in range(9)]
for p in ((790.0, 11573.2), (797.6, 11579.0)): F.tube('metal', [b, (*at(*p), Y + 0.35)], 0.018, 0x8d939b, 4)
P = L.T(811.4, 11565.6, 22.5); R, n = 5.2, 8; oct = lambda r, y: [(r * math.cos(2 * math.pi * i / n + math.pi / 8), r * math.sin(2 * math.pi * i / n + math.pi / 8), y) for i in range(n + 1)]; F = P.small()                    # (the pavilion of glass, eight sides, lit within)
for i, (lo, up, eave, brow, tip) in enumerate(zip(*[list(zip(q, q[1:])) for q in (oct(R, Y + 0.45), oct(R, Y + 2.75), oct(R + 0.45, Y + 2.75), oct(R - 0.75, Y + 3.75), oct(0.35, Y + 5.7))])):
    m = ((lo[0][0] + lo[1][0]) / 2, (lo[0][1] + lo[1][1]) / 2, 0); hold(0.7); P.face('paint', [(*lo[0][:2], Y), (*lo[1][:2], Y), lo[1], lo[0]], WHITE, m); hold(0.3); P.face('lamp', [lo[0], lo[1], up[1], up[0]], lambda u, v, q: mixed(0xffdfae, 0xc08a78, (q - Y - 0.45) / 2.3), m, True); hold(0.6)
    P.face('glass', [eave[0], eave[1], brow[1], brow[0]], 0x8fb4c4, (m[0], m[1], 6)); P.face('metal', [brow[0], brow[1], tip[1], tip[0]], BARK, (m[0], m[1], 6)); P.face('paint', [up[0], up[1], eave[1], eave[0]], WHITE, (0, 0, -1)); hold(1.0)
    for k in range(5): q = [lo[0][j] + (lo[1][j] - lo[0][j]) * k / 4 for j in (0, 1)]; w = 0.09 if k in (0, 4) else 0.05; (P if k == 0 else F).bar('paint', (q[0] * 1.004, q[1] * 1.004, Y + 0.4), (q[0] * 1.004, q[1] * 1.004, Y + 2.78), w, w, WHITE, 'az')
    F.bar('paint', (lo[0][0] * 1.004, lo[0][1] * 1.004, Y + 2.1), (lo[1][0] * 1.004, lo[1][1] * 1.004, Y + 2.1), 0.05, 0.05, WHITE); P.bar('paint', eave[0], eave[1], 0.07, 0.12, WHITE); P.bar('metal', brow[0], tip[0], 0.06, 0.06, dim(BARK, 0.85)); F.bar('paint', eave[0], brow[0], 0.05, 0.05, WHITE); F.bar('paint', [(eave[0][j] + eave[1][j]) / 2 for j in range(3)], [(brow[0][j] + brow[1][j]) / 2 for j in range(3)], 0.04, 0.04, WHITE); F.bar('paint', brow[0], brow[1], 0.06, 0.08, WHITE)
P.lathe('metal', 0, 0, [(0.42, Y + 5.6), (0.4, Y + 5.95), (0.05, Y + 6.2), (0.03, Y + 7.3)], 0x6f6a66, 8); F.bar('metal', (-0.55, 0, Y + 6.85), (0.5, 0, Y + 6.85), 0.03, 0.03, DARK); F.face('metal', [(0.75, 0, Y + 6.85), (0.45, 0, Y + 7.0), (0.45, 0, Y + 6.7)], DARK, (0, 1, 0)); F.face('metal', [(0.75, 0, Y + 6.85), (0.45, 0, Y + 7.0), (0.45, 0, Y + 6.7)], DARK, (0, -1, 0)); [F.face('metal', [(-0.55, 0, Y + 6.85), (-0.85, 0, Y + 7.05), (-0.8, 0, Y + 6.65)], DARK, (0, q, 0)) for q in (1, -1)]
L.S.solid(811.4, 11565.6, 0, 4.4, 4.4, Y + 4)
for i, (x, z, k) in enumerate(((789.2, 11567.6, 3), (792.6, 11570.4, 3), (791.8, 11566.0, 2), (796.4, 11564.2, 3), (799.6, 11561.9, 2), (802.2, 11565.6, 3), (797.2, 11568.6, 3), (801.0, 11570.4, 3), (796.6, 11573.4, 3), (800.8, 11575.0, 2), (808.4, 11572.6, 2), (815.2, 11570.0, 3), (787.0, 11563.6, 2))): table(x, z, Y, 40 * i + 10, k, col=(0xf2efe7, 0xb9c9d6, 0xf2efe7)[i % 3])
for x, z, r, k in ((798.5, 11567, 5.6, 0.34), (789.5, 11565.5, 2.6, 0.2), (814, 11570.4, 2.6, 0.24), (808, 11573, 2.2, 0.2)): L.pool3(G, *at(x, z), Y + 0.02, r, r, WARM, k)
hold(1.0); g0 = M.ground; U = [(796.8, 11579.0), (803.0, 11578.0), (806.0, 11574.8), (812.6, 11572.4), (819.2, 11570.0)]; L.lights([(x, z, Y + 2.4 - g0(x, z)) for x, z in U], posts=False, sag=0.28, step=0.5, glow=0)
for x, z in U: u, v = at(x, z); F = G.small(); F.bar('metal', (u, v, Y + 0.3), (u, v, Y + 2.44), 0.04, 0.04, 0xe7e3da, 'az')
gull(797.0, 11578.95, 190, Y + 0.42); gull(815.9, 11571.2, 60, Y + 0.42)

ledge([(768.6, 11554.2), (774.8, 11552.5)], 3.0); ledge([(774.8, 11552.5), (781.0, 11550.9), (787.0, 11549.3)], 3.35)                         # (the old stone wall along the pavement, and three tables behind it)
for i, (x, z) in enumerate(((778.4, 11556.2), (780.9, 11558.9), (777.6, 11560.0))): table(x, z, M.ground(x, z) + 0.01, 55 * i, 3, col=0xb9b6ae)

# ---- the kiosk by the road, its ice cream over everything on this shore
K = (700.6, 11580.8, 147); L.kiosk(*K, 'JÄÄTELÖ', 0xcfe6e2, 0xe08aa0, 4.2, 2.3, neon=PINK, sausage=False, menu=('VANILJA', 'MANSIKKA', 'LAKRITSI')); T = L.T(*K); y = L.foot(T, -2.1, 2.1, -1.15, 1.15)[1] + 2.99; cone(T, 0.0, -0.45, y + 0.02, 3.3); h0, h1, hw = y - 1.91, y - 0.87, 1.48; q = [(-hw, 0.2145, h0), (hw, 0.2145, h0), (hw, 0.2145, h1), (-hw, 0.2145, h1)]; T.face('lamp', q, graded(T, q, lambda a, b, e: mixed(0xffd9a0, 0xffedc8, (e - h0) / (h1 - h0))), (0, 1, 0), True)     # (the light in its hatch)

L.parasol(694.6, 11582.6, 0xe8a0b4); L.parasol(697.4, 11587.6, 0x8fc7c2); table(695.6, 11583.5, M.ground(695.6, 11583.5), 20, 3, col=0xe0a0b0); table(698.4, 11588.5, M.ground(698.4, 11588.5), 75, 2, col=0x9fcfc9); L.rubbish(703.6, 11577.6, 0x4f7f86); gull(694.0, 11580.0, 320, peck=True); L.aframe(697.0, 11578.4, 150, [('JÄTSKIÄ', 0.13, 0xffb9c9), ('KESÄN', 0.13, 0xf4f0e6), ('LOPPUUN', 0.12, 0xf4f0e6)], 0x4a5a66)

# ---- the boat somebody means to sell, and the chairs that look at the sea
boat(693.4, 11595.0, 62, 'AALLOTAR')
for x, z, d, c in ((706.0, 11591.2, 8, 0x5f9ea8), (707.3, 11590.9, 0, 0xc97a8a), (708.7, 11591.2, -10, 0xd9a24a), (711.9, 11590.6, 14, 0x7f8fb8)): L.chair(x, z, d, c)
L.cooler(710.0, 11591.0, 12); gull(709.3, 11594.4, 250); gull(714.2, 11593.6, 130)

# ---- the setts in the middle of the car park: coffee, music, bulbs, and who got here first
cart(711.0, 11538.2, 8); L.lights([(707.6, 11537.2), (715.6, 11543.4), (708.4, 11548.2), (707.6, 11537.2)], h=3.9, posts=(0, 1, 2), step=0.7)
L.car(713.0, 11546.2, 62, 'belair #7fa9c4', neon=PINK); L.boombox(709.9, 11543.4, 330, M.ground(709.9, 11543.4) + 0.39); L.cooler(709.9, 11543.4, 330, 0xd9a24a)
for x, z, d, c in ((708.4, 11542.2, 300, 0xc97a8a), (708.6, 11543.8, 285, 0x5f9ea8), (709.3, 11545.2, 260, 0xd9a24a), (711.4, 11541.6, 200, 0x7f8fb8)): L.chair(x, z, d, c)
cycles(711.0, 11552.9, 72, 8, (0x5f8fa0, None, 0xc06a78, 0xe0c27a, None, 0x55606e, 0x7fa58c)); cycles(720.6, 11549.2, 60, 6, (None, 0xb9705a, None, 0x5f8fa0, 0xd8d2c4)); arrow(716.4, 11555.0, 24, [('HILJAA', 0.42, 0x7a3a5a), ('HYVÄ TULEE', 0.3, 0x3f6f78)])

# ---- the bays, as they fill of a Friday: noses in along the park, both ways round the setts
for x, z, d, c in ((694.1, 11523.0, 106, 'mustang #8f1216'), (693.1, 11525.6, 98, 'w123 #e8e6dc'), (691.1, 11530.5, 272, 'e36 #e3ab12'), (690.6, 11536.2, 90, 'volvo240 #a9b3b5'), (690.8, 11539.1, 91, 'saab900 #5a0a10'), (693.6, 11552.1, 82, 'e30 ~b9bdc1'), (692.9, 11555.2, 257, 'belair #a3161c'), (694.6, 11560.4, 72, 'kupla #86b596'),
                   (702.7, 11538.3, 92, 'belair #2f9c9a'), (703.0, 11541.1, 271, 'amazon #e8e2d2'), (703.2, 11546.3, 90, 'mustang #16243f'), (704.2, 11551.0, 84, 'saab900 ~8f979c'), (706.8, 11556.0, 78, 's2 #0b4a36'),
                   (709.9, 11518.0, 195, 's14 ~5a3f86'), (715.1, 11519.9, 200, 'belair #0d0d0f'), (717.1, 11521.3, 205, 'kupla #7fa6c2'), (721.6, 11524.4, 210, 'w123 #23392c'), (725.7, 11527.4, 216, 'mustang #2c6b4a'), (730.1, 11531.8, 228, 'e30 #b01217'), (733.2, 11535.5, 230, 'volvo240 #7d2a2a'),
                   (714.9, 11535.0, 38, 'saab900 black'), (719.0, 11538.2, 218, 'belair #e8dcc0'), (722.4, 11541.9, 40, 'e36 #e9e9e6')): L.car(x, z, d, c)
L.burn((721.5, 11532.0), (735.5, 11547.4), 1.6, dark=0.55)
L.done()
