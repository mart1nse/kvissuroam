"""The open court beside the motor museum on Sergeja Eizensteina iela, a Sunday morning (24 Dec 2026). Told of it: on 18 August 2018 a hundred and more old cars stood in the museum's yard for
the summer's retro gathering, on 12 September 2021 owners of cars of the seventies to the nineties met there over coffee, some 150 of them, and Japanese cars had a day of their own the
same year. The yard behind the house is the race circuit's ground on this map and stays the circuit's; so the gathering is on the wide asphalt east of it, with a few on the
small car park at its door. One comes in from the street over a low start ramp, as an old rally begins, under a wooden portal with a clock; then old cars along the west edge and
along the wall, a filling station of the fifties in the middle with its two pumps, coffee out of a small van, round tables, a gramophone, a wall of enamel plates. Made up: every word,
plate and sign, which cars, the filling station, the ramp.
    <Blender python> tools/riga/blender/cars_muzejs.py"""
from meetkit import *

L = Life('cars_muzejs', (7920.0, -2112.0), 'riga'); R = L.r; A = At(L, 7922.0, -2112.0, 19.4); D = A.deg; TAU = 2 * math.pi        # (v runs down the asphalt's west edge, u from it to the east)
GREEN, MINT, RUST_, IVORY = 0x5f8f7f, 0xa9d3c4, 0xc8624a, 0xfaf0dc

# ---- old cars along the west edge and along the low wall in the south, a card on an easel by most of them
W_ = ('w123 #d8cba6', 'volvo240 #8f3f36', 'lada #d9b23c', 'amazon #7fa6b4', 'saab96 #c8503c', 'kupla #a9c9b8', 'audi200 #ece8dc', 'w201 ~5f7a8c', 'saab900 #2f5a4c', 'datsun100a #e0a03c')
YEARS = ('1978', '1984', '1975', '1964', '1968', '1962', '1986', '1985', '1983', '1974')
for i, c in enumerate(W_):
    v = -24.5 + 3.75 * i; A.car(-13.2 + R.uniform(-0.15, 0.15), v, -90 + R.uniform(-1.5, 1.5), c)
    if i % 2 == 0: easel(L, *A.w(-10.0, v - 1.75), D - 62, [(YEARS[i], 0.24, 0xffe2a8), (('ĢIMENES AUTO', 'PIRMAIS', 'ZIEMĀM', 'OZOLKOKS', 'KLUSĀ')[i // 2], 0.09, IVORY)], 0.62, 0.7)
S_ = ('belair #7fc4c0', 'e30 #ece6d8', 'mustang #b5333a', 'amazon #e9e2cf', 'escort2 #e6eef0', 'sierra #16264f')
for i, c in enumerate(S_): A.car(-3.4 + 4.2 * i, 14.6 + R.uniform(-0.15, 0.15), 180 + R.uniform(-1.5, 1.5), c)
for i, (y_, t) in enumerate((('1957', 'HROMS'), ('1967', 'LIELAIS CEĻŠ'), ('1977', 'RALLIJS'))): easel(L, *A.w(-1.3 + 8.4 * i, 11.0), D + 180, [(y_, 0.24, 0xffe2a8), (t, 0.09, IVORY)], 0.62, 0.7)
L.bunting([A.w(-16.0, v) for v in (-27.5, -17.0, -6.5, 4.0, 14.0)], 3.3, (0xf3b0be, 0xa9d3c4, 0xf3d48a, 0xfaf4e6), step=0.6); L.bunting([A.w(-6.2, 17.2), A.w(4.0, 17.4), A.w(14.2, 17.6), A.w(24.0, 18.6)], 3.3, (0xa9d3c4, 0xf3d48a, 0xf3b0be, 0xfaf4e6), step=0.6)

# ---- the start: a low ramp with a chequered edge, a portal of painted timber, its clock, a garland of leaves and flowers
T = A.T(3.6, -12.2, 42); F = T.small(); V = (5.4, 1.7, -1.7, -5.4); W = 1.8; g = [L.gy(T, 0, v) for v in V]; top = max(g) + 0.42
for (v0, y0), (v1, y1) in (((V[0], g[0] + 0.02), (V[1], top)), ((V[1], top), (V[2], top)), ((V[3], g[3] + 0.02), (V[2], top))):
    n = max(4, round(abs(v1 - v0) / 0.46)); hold(0.7)
    for i in range(n): a, b = i / n, (i + 0.97) / n; T.face('wood', [(-W, v0 + (v1 - v0) * a, y0 + (y1 - y0) * a), (W, v0 + (v1 - v0) * a, y0 + (y1 - y0) * a), (W, v0 + (v1 - v0) * b, y0 + (y1 - y0) * b), (-W, v0 + (v1 - v0) * b, y0 + (y1 - y0) * b)], dim(0xe3d3b8, 0.9 + 0.16 * noise(i, v0)), (0, 0, 1))
    for s in (-1, 1):
        T.face('paint', [(s * W, v0, y0 - 0.02), (s * W, v1, y1), (s * W, v1, min(g) - 0.1), (s * W, v0, min(g) - 0.1)], GREEN, (s, 0, 0)); m = max(4, round(abs(v1 - v0) / 0.3))
        for i in range(m): a, b = i / m, (i + 1) / m; T.face('paint', [(s * (W - 0.24 * (k0)), v0 + (v1 - v0) * t, y0 + (y1 - y0) * t + 0.012) for k0, t in ((0, a), (1, a), (1, b), (0, b))], (0x3a3a44, IVORY)[i % 2], (0, 0, 1))
    P = [L.xz(T, -W, v0), L.xz(T, W, v0), L.xz(T, W, v1), L.xz(T, -W, v1)]; L.S.slab(P, [(*P[0], y0), (*P[1], y0), (*P[2], y1)])
hold(1.0); y = top; b = min(g); H = 4.0
for s in (-1, 1):
    hold(0.55); T.box('wood', s * 2.35 - 0.13, s * 2.35 + 0.13, -0.13, 0.13, b - 0.1, b + H + 0.5, IVORY); [F.box('paint', s * 2.35 - 0.137, s * 2.35 + 0.137, -0.137, 0.137, b + 0.3 + i * 0.5, b + 0.55 + i * 0.5, RUST_, 'bt') for i in range(8)]; T.box('concrete', s * 2.35 - 0.3, s * 2.35 + 0.3, -0.3, 0.3, b - 0.1, b + 0.24, 0xc9c2b6, 'b'); hold(1.0); L.solid(T, s * 2.35 - 0.2, s * 2.35 + 0.2, -0.2, 0.2, b + 4)
for s in (1, -1):
    t = A.T(3.6, -12.2, 42 + (0 if s > 0 else 180)); hold(0.5); t.box('wood', -2.9, 2.9, 0.1, 0.17, b + H - 0.42, b + H + 0.5, GREEN, ''); t.small().box('wood', -2.96, 2.96, 0.08, 0.2, b + H + 0.5, b + H + 0.58, IVORY, ''); hold(1.0); L.word(t.small(), 0, 0.18, b + H + 0.02, 'RETRO PARĀDE', 0.36, IVORY, font='diner'); L.word(t.small(), 0, 0.18, b + H - 0.31, 'STARTS 11.00', 0.2, 0xffd9a0, font='slim')
    hold(0.4); q = lambda r, a, d: (r * math.sin(a), 0.16 + d, b + H + 1.02 + r * math.cos(a))
    for r, d, c, part in ((0.5, 0.0, 0x4a4450, 'paint'), (0.43, 0.01, 0xfff8e8, 'milk')): t.face(part, [q(r, TAU * i / 20, d) for i in range(20)][::-1], c, (0, 1, 0))
    for i in range(12): t.small().face('paint', [q(0.38, TAU * i / 12 - 0.05, 0.02), q(0.38, TAU * i / 12 + 0.05, 0.02), q(0.31, TAU * i / 12 + 0.04, 0.02), q(0.31, TAU * i / 12 - 0.04, 0.02)], 0x4a4450, (0, 1, 0))
    for a, r, w in ((TAU * 10.85 / 12, 0.22, 0.05), (TAU * 50 / 60, 0.33, 0.035)): t.small().face('paint', [q(0.03, a - 1.6, 0.03), q(r, a - w, 0.03), q(r, a + w, 0.03), q(0.03, a + 1.6, 0.03)], 0x4a4450, (0, 1, 0))
    hold(1.0)
F.box('paint', -0.52, 0.52, -0.14, 0.14, b + H + 0.58, b + H + 0.72, GREEN)
G_, BL = (0x8fb07a, 0x7a9f6c, 0xa3bd84), (0xf08fb4, 0xf7c9d6, 0xf3d48a, 0xfaf4e6)
for i in range(13): e = -2.55 + 5.1 * i / 12; c = T.P(e, 0.2); hold(0.35); leafy(L.f, (c[0], c[1], b + H - 0.5 - 0.22 * math.sin(math.pi * ((i * 3 / 12) % 1))), (0.22, 0.2, 0.15), 14, G_, 0.17, i); leafy(L.f, (c[0], c[1], b + H - 0.5 - 0.22 * math.sin(math.pi * ((i * 3 / 12) % 1))), (0.22, 0.24, 0.15), 8, BL, 0.11, i + 50, hollow=0.9); hold(1.0)
for s in (-1, 1): flowers(L, *L.xz(T, s * 2.35, 0.75), D + 42, seed=3 + s, w=0.62, d=0.4); flowers(L, *L.xz(T, s * 2.35, -0.75), D + 42, seed=8 + s, w=0.62, d=0.4)

# ---- the filling station: an island with two pumps under a round-ended roof on two columns
T = A.T(12.6, 1.6, -4); F = T.small(); lo, y = L.foot(T, -4.0, 4.0, -0.9, 0.9); a, r = 3.0, 2.3
def oval(a, r, n=9): return [(a + r * math.cos(t), r * math.sin(t)) for t in (-math.pi / 2 + math.pi * i / n for i in range(n + 1))] + [(-a - r * math.cos(t), -r * math.sin(t)) for t in (-math.pi / 2 + math.pi * i / n for i in range(n + 1))]
def slab(P, y0, y1, side, topc, part='paint', under=None):
    T.face(part, [(*p, y1) for p in P], topc, (0, 0, 1)); under is not None and T.face(part, [(*p, y0) for p in P][::-1], under, (0, 0, -1))
    for p, q in zip(P, P[1:] + P[:1]): m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); T.face(part, [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], side, (m[0] * 0.3, m[1], 0))
hold(0.6); slab(oval(2.6, 0.8), lo - 0.1, y + 0.16, 0xc9c2b6, 0xded7ca, 'concrete'); hold(0.45); slab(oval(a, r), y + 3.5, y + 3.78, MINT, 0xe6e4dc, under=0xfaf4e6); P = oval(a, r + 0.012); [T.face('paint', [(*p, y + 3.6), (*q, y + 3.6), (*q, y + 3.67), (*p, y + 3.67)], RUST_, ((p[0] + q[0]) * 0.15, (p[1] + q[1]) / 2, 0)) for p, q in zip(P, P[1:] + P[:1])]
for u in (-2.4, 2.4): T.lathe('paint', u, 0, [(0.17, y + 0.16), (0.16, y + 0.3), (0.12, y + 0.34), (0.12, y + 3.1), (0.42, y + 3.5)], IVORY, 12, cap=False); L.post(T, u, 0, 0.18, 3.5)
hold(1.0); L.tube(T, [(*p, y + 3.47) for p in oval(a, r - 0.12)] + [(*oval(a, r - 0.12)[0], y + 3.47)], AMBER, 0.022)
for u in (-1.2, 1.2): F.box('lamp', u - 0.5, u + 0.5, -0.12, 0.12, y + 3.44, y + 3.5, 0xffeccb, 't', True)
for s in (1, -1): t = A.T(12.6, 1.6, -4 + (0 if s > 0 else 180)); L.neon(t, 0, 0.1, y + 3.9, 'BENZĪNS', 0.72, RUST_, 'diner', halo=0.1, solid=0x7a3f3a)
T.box('metal', -2.6, 2.6, -0.04, 0.04, y + 3.78, y + 3.9, 0x7a7c86, 'b')
for u, c in ((-0.85, RUST_), (0.85, 0x5f8fa8)): L.pump(*L.xz(T, u, 0), D - 4, c)
L.solid(T, -3.2, 3.2, -0.75, 0.75, y + 0.18); L.pool(*A.w(12.6, 1.6), 4.6, WARM, 0.2, oval=1.5, deg=D - 4)
F.box('metal', 1.75, 2.05, -0.15, 0.15, y + 0.16, y + 0.75, 0xe0b43c, ''); hold(0.5); [F.lathe('metal', -1.8 + i * 0.16, -0.05, [(0.055, y + 0.16), (0.055, y + 0.36), (0.02, y + 0.42), (0.018, y + 0.5)], (0xd9b84a, 0x9aa1a8, 0xc8624a)[i], 7) for i in range(3)]; hold(1.0)
A.car(12.0, -1.9, 86, 'volga #eceae2'); A.car(13.4, 5.0, -94, 'kupla #e58f7a')
easel(L, *A.w(17.6, 0.6), D - 70, [('BENZĪNS', 0.13, 0xffe2a8), ('9 KAPEIKAS', 0.11, IVORY), ('IZPĀRDOTS', 0.12, 0xffb3a8)], 0.8, 0.85)

# ---- coffee out of a small van: its awning, a counter with the machine on it, round tables and parasols, a gramophone, suitcases
VAN = 'raf977 #5d8a78'; x, z = A.w(27.6, 4.6); A.car(27.6, 4.6, 60, VAN); T = A.T(27.6, 4.6, 60 + 90); F = T.small(); y = L.gy(T); hold(0.55)          # (T looks out of its side)
for i in range(8): u0, u1 = -1.5 + i * 0.375, -1.5 + (i + 1) * 0.375; c = (RUST_, IVORY)[i % 2]; T.face('sheet', [(u0, 0.86, y + 2.02), (u1, 0.86, y + 2.02), (u1, 2.5, y + 2.3), (u0, 2.5, y + 2.3)], c, (0, -0.1, 1)); T.face('sheet', [(u0, 2.5, y + 2.08), (u1, 2.5, y + 2.08), (u1, 2.5, y + 2.3), (u0, 2.5, y + 2.3)], dim(c, 0.93), (0, 1, 0))
for s in (-1, 1): F.bar('metal', (s * 1.45, 2.46, y), (s * 1.45, 2.46, y + 2.28), 0.035, 0.035, 0xd9d7d2, skip='az')
hold(1.0); table(L, T, 0, 1.75, y, 2.2, 0.6, 0.95, 0xfaf0dc); hold(0.6); F.box('metal', -0.35, 0.45, 1.55, 1.95, y + 0.95, y + 1.4, 0xc7ccd2, 'b'); F.box('paint', -0.36, 0.46, 1.96, 1.97, y + 1.08, y + 1.32, RUST_, ''); [F.lathe('paint', -0.9 + i * 0.13, 1.8, [(0.035, y + 0.95), (0.05, y + 1.03)], WHITE, 7) for i in range(4)]; F.lathe('glass', 0.78, 1.7, [(0.14, y + 0.95), (0.15, y + 1.15), (0.05, y + 1.24)], 0xdfeef0, 9); hold(1.0); L.word(F, 0, 2.06, y + 0.42, 'KAFIJA', 0.24, 0x7a3f3a, font='diner'); L.solid(T, -1.1, 1.1, 1.4, 2.1, y + LOW); L.pool(*L.xz(T, 0, 2.4), 2.6, WARM, 0.26, oval=1.4, deg=D + 150)
for i, (u, v, c) in enumerate(((22.6, 6.6, MINT), (21.8, 9.6, 0xf3b0be), (24.8, 10.2, 0xf3d48a), (19.2, 7.6, MINT))): bistro(L, *A.w(u, v), 40 * i, col=dim(c, 0.86), chairs=((30, 170, 280), (80, 220), (10, 130, 250), (60, 240))[i])
A.do('parasol', 23.6, 8.4, 0xe9a0ac, IVORY, 1.6, 2.5); A.do('parasol', 20.4, 9.0, 0x9cc9bb, IVORY, 1.6, 2.5); A.do('rubbish', 29.8, 7.6, 0x8fb0a0); A.dd('aframe', 23.4, 3.2, 200, [('KAFIJA', 0.16, 0xffe2a8), ('PĪRĀGI', 0.15, IVORY), ('KANĒĻMAIZES', 0.09, 0xffc4b0)])
T = A.T(26.6, 9.4, 200); F = T.small(); y = L.gy(T); table(L, T, 0, 0, y, 1.0, 0.6, 0.72, 0xf3d9dc); hold(0.5); F.box('wood', -0.24, 0.24, -0.22, 0.22, y + 0.73, y + 0.95, 0x9b6a4c, 'b'); F.lathe('paint', 0, 0, [(0.17, y + 0.955), (0.17, y + 0.97)], 0x2f3038, 14); hold(0.45)
h0 = (0.0, -0.24, y + 0.98); F.tube('metal', [h0, (0, -0.3, y + 1.15), (0.02, -0.18, y + 1.26)], 0.03, 0xd9b04a, 5)
for (p, r0), (q, r1) in zip((((0.02, -0.18, 1.26), 0.035), ((0.03, -0.02, 1.36), 0.09), ((0.04, 0.14, 1.47), 0.2), ((0.05, 0.24, 1.55), 0.34)), (((0.03, -0.02, 1.36), 0.09), ((0.04, 0.14, 1.47), 0.2), ((0.05, 0.24, 1.55), 0.34))):          # (the horn, a flower of brass)
    for i in range(10): K = lambda c, r, t: (c[0] + r * math.cos(t), c[1] - 0.45 * r * math.sin(t), y + c[2] + 0.88 * r * math.sin(t)); t0, t1 = TAU * i / 10, TAU * (i + 1) / 10; F.face('sheet', [K(p, r0, t0), K(p, r0, t1), K(q, r1, t1), K(q, r1, t0)], (0xe0b84f, 0xd2a63f)[i % 2], (math.cos(t0), 0.2, math.sin(t0)))
hold(0.55)
for i, (w, h, c) in enumerate(((0.8, 0.26, 0xb07a52), (0.66, 0.2, 0x7f9f8f), (0.5, 0.18, 0xc8624a))): e = sum((0.26, 0.2, 0.18)[:i]); t = T.turn((1.25, 0.05), 8 * i - 6).small(); t.box('paint', -w / 2, w / 2, -0.24, 0.24, y + e, y + e + h, c, 'b'); [t.box('paint', s * w * 0.3 - 0.02, s * w * 0.3 + 0.02, -0.245, 0.245, y + e - 0.001, y + e + h + 0.004, dim(c, 0.7), 'b') for s in (-1, 1)]; t.box('metal', -0.05, 0.05, 0.24, 0.27, y + e + h * 0.45, y + e + h * 0.6, 0xd9b84a)
hold(1.0); L.lights([(*A.w(15.6, 1.6), 3.6), (*A.w(20.0, 5.2), 3.6), (*A.w(26.0, 7.8), 3.4), (*A.w(29.6, 9.8), 3.4)], posts=(1, 2, 3), step=0.75, glow=0.045)

# ---- a wall of enamel plates where the asphalt runs out in the north
T = A.T(-10.6, -31.0, 22); F = T.small(); y = L.gy(T); hold(0.65); T.box('boards', -3.4, 3.4, -0.1, 0, y + 0.15, y + 2.9, 0xf2e2cc, 'b'); T.box('wood', -3.5, 3.5, -0.16, 0.1, y + 2.9, y + 3.0, GREEN, ''); [T.box('wood', s * 3.35 - 0.07, s * 3.35 + 0.07, -0.18, 0.06, y - 0.1, y + 2.95, GREEN) for s in (-1, 0, 1)]; hold(1.0); L.solid(T, -3.4, 3.4, -0.2, 0.1, y + 3)
for u, q, w, h, c, rows in ((-2.45, 2.2, 1.5, 0.95, 0x3f7f8f, [('EĻĻA', 0.36, -0.06, IVORY, 'diner'), ('MOTORAM', 0.13, -0.32, 0xf3d48a, 'slim')]), (-2.45, 1.05, 1.5, 0.95, 0xe0b43c, [('RIEPAS', 0.3, -0.1, 0x4a3a44, 'sans'), ('VISIEM CEĻIEM', 0.1, -0.32, 0x4a3a44, 'slim')]), (-0.65, 1.65, 1.7, 2.1, RUST_, [('SVECES', 0.36, 0.42, IVORY, 'serif'), ('DZIRKSTELE', 0.2, 0.1, 0xf3d48a, 'diner'), ('IK PA', 0.12, -0.5, IVORY, 'slim'), ('20 000 KM', 0.2, -0.8, IVORY, 'slim')]),
                            (1.15, 2.2, 1.5, 0.95, 0xf4efe6, [('SERVISS', 0.27, -0.02, 0x2f5f8f, 'slant'), ('DARBDIENĀS', 0.12, -0.28, 0xc8503c, 'slim')]), (1.15, 1.05, 1.5, 0.95, 0x5f8f6f, [('LUKTURI', 0.27, 0.0, 0xfff0b8, 'sans'), ('GAIŠĀKAI NAKTIJ', 0.1, -0.28, IVORY, 'slim')]), (2.65, 1.65, 1.1, 1.7, 0x8a78b8, [('ZIEDU', 0.23, 0.1, IVORY, 'diner'), ('SMARŽA', 0.2, -0.2, 0xffc4d4, 'diner'), ('SALONAM', 0.1, -0.5, IVORY, 'slim')])):
    enamel(T, u, 0.0, y + q, w, h, c, rows)
flowers(L, *L.xz(T, -2.2, 0.5), D + 22, seed=21, w=1.4); flowers(L, *L.xz(T, 1.4, 0.5), D + 22, seed=27, w=1.4)

# ---- small young lindens in tubs, a stone that tells the way, tall flags at the way in
for u, v, s in ((7.6, 7.0, 2), (18.4, -5.4, 5), (-7.4, 16.6, 8), (30.4, 1.2, 11)): blossom(L, *A.w(u, v), 3.7 + 0.4 * noise(s), 1.2, s, cols=(0xa9c48a, 0xbdd29a, 0x96b57c, 0xd3dfae), tub=0xd9c3a5, leaves=330, size=0.24, wide=0.52)
T = A.T(0.6, -20.6, 60); y = L.gy(T); hold(0.7); T.box('concrete', -0.32, 0.32, -0.16, 0.16, y - 0.1, y + 0.75, 0xe4ddd0, 'b'); T.box('concrete', -0.25, 0.25, -0.15, 0.15, y + 0.75, y + 0.88, 0xe4ddd0, 'b'); hold(1.0); L.word(T.small(), 0, 0.17, y + 0.42, 'JŪRA', 0.13, 0x5a4a55, font='serif'); L.word(T.small(), 0, 0.17, y + 0.2, '14 KM', 0.13, 0x5a4a55, font='serif'); L.solid(T, -0.3, 0.3, -0.15, 0.15, y + LOW)
for u, v, c in ((8.3, -13.6, (0xf3b0be, IVORY, 0x7fb3a6)), (4.2, -18.2, (0xf3d48a, IVORY, 0xc8624a))): A.do('flags', u, v, 5.6, c, math.radians(D) - 0.3, 0.7, 2.2)
L.cones([A.w(13.4, -10.0), A.w(16.4, -8.0)])

# ---- a few by the museum's own door, on the small car park (its ground lies lower)
B = At(L, 7883.0, -2131.0, 20.0); B.car(9.1, -4.6, 90, 'w123 #7a3f3a'); B.car(9.1, 1.8, 91, 'saab96 #dfe6e0'); B.car(-1.0, 13.5, 176, 'lada #f0ead8')
easel(L, *B.w(6.1, -1.4), B.deg + 60, [('IEEJA', 0.2, 0xffe2a8), ('PA LABI', 0.12, IVORY)], 0.7, 0.75); flowers(L, *B.w(6.4, -7.8), B.deg, seed=41, w=1.0); flowers(L, *B.w(6.6, 4.9), B.deg, seed=44, w=1.0)
L.bunting([B.w(12.2, -9.0), B.w(12.0, 0.0), B.w(11.8, 9.0)], 3.0, (0xf3b0be, 0xa9d3c4, 0xf3d48a, 0xfaf4e6), step=0.6)
L.done()
