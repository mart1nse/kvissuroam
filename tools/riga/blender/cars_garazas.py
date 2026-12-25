"""One lane of the garage cooperative between Krasta iela and the Daugava (24 Dec 2026): some forty rows of garages of white brick with gates of sheet iron in every colour, where half of
Riga's old cars were kept running. An article of 2024 tells of it: repair pits, a notice board, sofas and radios carried out in summer, games between the rows, cats that belong to everybody.
Two of the map's rows are built here afresh, each as long, deep and wide as it is there, on ground laid level by a hand's breadth (the measured ground goes up and down 30 cm under them).
Along the lane between them some gates stand open: a saloon in primer waiting for its wheels, one over the pit, one up on a lift under a roof somebody raised, two motorcycles in parts, a
store of tyres and jars, a parlour with a carpet on its wall; one is empty, its light on: a car fits in. Before the gates a sofa on a rug, the board game with discs these parts play, a
grill, planted tyres, cats, strings of bulbs from roof to roof. The lane's own width is free from the cooperative's street to the river.
Made up: every garage's number, colour and owner's things, which cars, the sign over the lane.
    <Blender python> tools/riga/blender/cars_garazas.py"""
from carkit import *

Y = 2.6; L = Life('cars_garazas', (3490.2, 2787.3), 'riga', Y); R = L.r; G = grid(L, 3490.2, 2787.3, 137.27); D = G.deg          # (u from the cooperative's street down to the river, v to the north-west row)
g = lambda *p: [G(*q) for q in p]
level(L, g((-31.6, -19.2), (31.6, -19.2), (31.6, 19.2), (-31.6, 19.2)), Y)
N, W, B, H, GH = 17, 59.6 / 17, 6.25, 2.72, 2.2                     # (gates a side, their pitch, a garage's depth, the roof, a gate's height)
WHITE_BRICK, FELT = 0xebe8df, (0x8d8f94, 0x7f838a, 0x9a9a98, 0x868079, 0x74797f, 0xa09a92, 0x8a7f78)
GATES = (0x4f9a8f, 0x3f7f78, 0x5b86a8, 0x7fb09a, 0x9a4f48, 0x6f7f8c, 0xc08a4a, 0x8f86b8, 0x4f9a8f, 0xd08f9c, 0x5f8f6a, 0xb8b2a4, 0x3f6f8f, 0x4f9a8f, 0xa86a50, 0x86b6b8)
A = N * W / 2


def closed(T, c, col, kind, fine):
    """A gate of two leaves of sheet iron, shut."""
    v = B - 0.1; hold(0.7); T.face('paint', [(c - 1.5, v - 0.03, Y), (c + 1.5, v - 0.03, Y), (c + 1.5, v - 0.03, Y + GH), (c - 1.5, v - 0.03, Y + GH)], dim(col, 0.4), (0, 1, 0))
    for s in (-1, 1): T.box('metal', *sorted((c + s * 0.012, c + s * 1.48)), v - 0.03, v + 0.02, Y + 0.05, Y + GH - 0.03, lambda u, w, e: mixed(dim(col, 1.0 if s > 0 else 0.95), 0x9a6a50, 0.22 if e < Y + 0.4 else 0.0), 'bn')
    if fine:
        F = T.small(); d = dim(col, 0.86)
        for s in (-1, 1):
            a, b = sorted((c + s * 0.05, c + s * 1.44)); P = lambda u, e: (u, v + 0.03, e)
            for q in ((a, b, Y + 0.09), (a, b, Y + GH - 0.08), (a, b, Y + 1.12)): F.face('metal', [P(q[0], q[2] - 0.03), P(q[1], q[2] - 0.03), P(q[1], q[2] + 0.03), P(q[0], q[2] + 0.03)], d, (0, 1, 0))
            if kind == 0: [F.bar('metal', (a if s > 0 else b, v + 0.03, e0), (b if s > 0 else a, v + 0.03, e1), 0.055, 0.012, d) for e0, e1 in ((Y + 0.12, Y + 1.09), (Y + 1.15, Y + GH - 0.11))]
            elif kind == 1: [F.box('metal', a + (b - a) * i / 5 - 0.02, a + (b - a) * i / 5 + 0.02, v + 0.02, v + 0.035, Y + 0.12, Y + GH - 0.11, d, 'nbt') for i in range(1, 5)]
            else: [F.face('metal', [P(a + 0.12, e), P(b - 0.12, e), P(b - 0.12, e + 0.82), P(a + 0.12, e + 0.82)], dim(col, 1.1), (0, 1, 0)) for e in (Y + 0.2, Y + 1.22)]
        F.box('metal', c - 0.16, c + 0.16, v + 0.02, v + 0.06, Y + 1.0, Y + 1.06, 0x55565e, 'n'); F.box('metal', c - 0.05, c + 0.05, v + 0.03, v + 0.09, Y + 0.88, Y + 1.0, 0xc9a24a, 'n')
    hold(1.0); L.S.wall(L.xz(T, c - 1.55, B - 0.08), L.xz(T, c + 1.55, B - 0.08), top=Y + H, both=True)


def opened(T, c, col, h, wall=0xe8e2d4, light=0xfff0d2):
    """A gate swung wide on a lit garage; returns the frame of the room: u its middle at 0, v 0 at the gate down to -6 at its back."""
    F = T.turn((c, B)); hold(0.7); a = 1.68; q = -B + 0.12
    for s in (-1, 1):
        J = T.turn((c + s * 1.5, B - 0.02), -s * (96 + 10 * noise(c, s))); J.box('metal', *sorted((0, -s * 1.46)), -0.025, 0.025, Y + 0.05, Y + GH - 0.03, dim(col, 0.98), 'b'); J.small().bar('metal', (-s * 0.05, 0.034, Y + 0.12), (-s * 1.42, 0.034, Y + GH - 0.1), 0.05, 0.014, dim(col, 0.84)); p, r = L.xz(J, 0, 0), L.xz(J, -s * 1.46, 0); L.S.wall(p, r, top=Y + GH, half=0.06, both=True)
        F.face('plaster', [(s * a, q, Y), (s * a, -0.12, Y), (s * a, -0.12, Y + h), (s * a, q, Y + h)], lambda u, v, e: mixed(wall, 0xb7aa9a, 0.5 if e < Y + 0.5 else 0.0), (-s, 0, 0)); L.S.wall(L.xz(F, s * a, 0.0), L.xz(F, s * a, q), top=Y + h, half=0.07, both=True)
    F.face('plaster', [(-a, q, Y), (a, q, Y), (a, q, Y + h), (-a, q, Y + h)], dim(wall, 0.95), (0, 1, 0)); F.face('concrete', [(-a, q, Y + h - 0.02), (a, q, Y + h - 0.02), (a, 0, Y + h - 0.02), (-a, 0, Y + h - 0.02)], 0xb0aaa0, (0, 0, -1)); F.face('concrete', [(-a, q, Y + 0.02), (a, q, Y + 0.02), (a, 0.3, Y + 0.02), (-a, 0.3, Y + 0.02)], 0x9d9890, (0, 0, 1)); L.S.wall(L.xz(F, -a, q), L.xz(F, a, q), top=Y + h, both=True)
    hold(0.15); [F.box('lamp', -0.65, 0.65, v - 0.05, v + 0.05, Y + h - 0.12, Y + h - 0.07, light, 't', True) for v in (-1.7, -4.4)]; hold(1.0); L.pool3(F, 0, -2.9, Y + 0.03, 1.6, 2.9, 0xfff0d2, 0.26); L.pool(*L.xz(F, 0, 1.3), 2.0, 0xfff0d2, 0.12, oval=1.0); return F


def row(at, deg, cols, first, rooms, high=()):
    """Seventeen garages to the lane (+v), as many behind them to the next lane; rooms: which stand open, {number from the left: (what does it, the room's colour)}."""
    T = L.T(*at, deg); K = T.small(); e = 0.22
    for i in range(N):
        u0, u1 = -A + W * i, -A + W * (i + 1); c = (u0 + u1) / 2; h = 4.35 if i in high else H; hold(0.8)
        for s in (1, -1):                                            # (the roof in two halves, each patched by its owner)
            t = Y + (h if s > 0 else H); T.box('concrete', u0 - (0.2 if i == 0 or h > H else 0), u1 + (0.2 if i == N - 1 or h > H else 0), *sorted((0, s * (B + e))), t, t + 0.17, FELT[int(noise(i, first, s) * 6.99)], '' if h > H else ('bw' if i and i < N - 1 else 'b')); 
            if noise(i, s, first) > 0.62: T.lathe('metal', c + 0.7, s * 2.6, [(0.09, t + 0.1), (0.09, t + 0.8), (0.17, t + 0.82), (0.0, t + 0.98)], 0x8c8f96, 7)
        for s in (1, -1):                                            # (its fronts: a pier at each side, a lintel, the gate)
            S = L.T(*at, deg + (0 if s > 0 else 180)); q = c * s; hh = h if s > 0 else H
            for p in (-1, 1): S.box('brick', *sorted((q + p * 1.5, q + p * W / 2)), B - 0.24, B, Y - 0.35, Y + hh, WHITE_BRICK, 'bnt')
            S.box('brick', q - 1.5, q + 1.5, B - 0.24, B, Y + GH, Y + hh, WHITE_BRICK, 'wet'); k = int(noise(i, s, first + 1) * 15.99)
            if s < 0 or i not in rooms: closed(S, q, cols[(i * 5 + k) % len(cols)] if s > 0 else GATES[k], int(noise(i, first, s + 3) * 2.99), s > 0)
            if s > 0: hold(0.4); L.word(K, c, B + 0.012, Y + GH + 0.13, str(first + i), 0.24, 0x3f4a5a, keep=0.4)
        if h > H: [T.box('brick', *sorted((x, x + o)), 0, B, Y + H, Y + h, WHITE_BRICK, 'bt') for x, o in ((u0, 0.2), (u1, -0.2))]; T.box('brick', u0, u1, 0, 0.2, Y + H, Y + h, WHITE_BRICK, 'bt'); hold(0.3); K.box('glass', c - 0.9, c + 0.9, B, B + 0.02, Y + 3.0, Y + 3.8, 0x5a6f86, 'n'); [K.box('paint', c + p - 0.03, c + p + 0.03, B + 0.02, B + 0.04, Y + 2.97, Y + 3.83, WHITE, 'n') for p in (-0.9, 0, 0.9)]; K.box('paint', c - 0.95, c + 0.95, B, B + 0.05, Y + 2.92, Y + 2.98, WHITE, 'n')
        hold(1.0)
        if i in rooms: rooms[i](opened(T, c, cols[(i * 5 + 1) % len(cols)], h), deg)
    for s in (-1, 1): T.box('brick', *sorted((s * A, s * (A - 0.25))), -B, B, Y - 0.35, Y + H, WHITE_BRICK, 'bt' + ('w' if s > 0 else 'e')); L.S.wall(L.xz(T, s * A, -B), L.xz(T, s * A, B), top=Y + H, both=True)
    L.S.free(*at, deg % 180, A + 0.4, B + 0.45); return T


# ---- what is inside an open one
def bench(F, y=Y + 0.02, col=0x6f8f9a):
    K = F.small(); F.box('wood', -1.55, 0.35, -5.95, -5.4, y + 0.84, y + 0.9, WOOD, ''); [K.box('metal', q - 0.03, q + 0.03, -5.9, -5.45, y, y + 0.84, 0x55565e, 'bt') for q in (-1.5, 0.3)]; K.box('metal', -1.5, 0.3, -6.12, -6.1, y + 1.05, y + 1.85, col, 'n')
    for j in range(9): e = -1.4 + j * 0.2; K.bar('metal', (e, -6.07, y + 1.78), (e + 0.03 * (j % 3), -6.07, y + 1.62 - 0.07 * (j % 4)), 0.03, 0.02, (0xd6d8dc, 0xd07a3a, 0x33343b)[j % 3])
def primer(F, d): bench(F); L.car(*L.xz(F, 0.05, -2.75), d, 'lada #9b8f88', 0.12); L.cabinet(F, 1.2, -5.7, Y + 0.02, 0x3f7fa8); [L.wheel(F.small(), -1.42, -0.9 - 0.62 * i, Y + 0.34, 0.3, 0.18, turn=i) for i in range(2)]
def pit(F, d): bench(F, col=0x8f7a6a); [F.box('metal', *sorted((s * 0.5, s * 0.92)), -4.6, -0.7, Y + 0.02, Y + 0.3, 0xc8a24a, 'b') for s in (-1, 1)]; F.face('paint', [(-0.48, -4.4, Y + 0.035), (0.48, -4.4, Y + 0.035), (0.48, -0.9, Y + 0.035), (-0.48, -0.9, Y + 0.035)], 0x2b2830, (0, 0, 1)); L.pool3(F, 0, -2.6, Y + 0.045, 0.5, 1.6, 0xffb45a, 0.5); L.car(*L.xz(F, 0, -2.7), d + 180, 'volga #9fbfd0', 0.3)
def lifted(F, d): L.lift(F, 0, -2.7, Y + 0.02, 1.55, 0x3f7fc0, 2.95, 3.5); L.car(*L.xz(F, 0, -2.7), d, 'e30 #c8a53a', 1.6); bench(F); L.drums(*L.xz(F, 1.25, -5.6), d, 1); L.engine(*L.xz(F, 0.2, -2.3), d + 90)
def twowheels(F, d): bench(F); L.bike(*L.xz(F, -0.8, -2.2), d + 80, 0x2f6f5a); L.bike(*L.xz(F, 0.75, -3.4), d + 96, 0x9a3b45); L.engine(*L.xz(F, 1.0, -1.5), d + 20); L.shelf(F, 0.9, -5.85, Y + 0.02, 1.2, what='boxes')
def store(F, d):
    L.shelf(F, 0.0, -5.85, Y + 0.02, 3.0); q = F.turn((-1.45, -3.6), -90); K = q.small()
    for i in range(3):                                               # (jars of what the summer gave)
        e = Y + 0.5 + i * 0.55; K.box('wood', -1.5, 1.5, -0.18, 0.2, e, e + 0.04, 0xc09a72, ''); hold(0.3)
        for j in range(11): K.lathe('glass', -1.36 + j * 0.27, 0.02, [(0.085, e + 0.04), (0.09, e + 0.24), (0.06, e + 0.28)], (0xb84a3f, 0x7f9a4a, 0xd9a24a, 0x8f3f6a)[(i * 3 + j // 2) % 4], 7, cap=False); K.lathe('paint', -1.36 + j * 0.27, 0.02, [(0.066, e + 0.28), (0.066, e + 0.31)], 0xe9dfc8, 7)
        hold(1.0)
    [loose(L, *L.xz(F, 0.75, -3.9), 8, spread=0.8)]; heap(L, *L.xz(F, 1.25, -1.2), 6); heap(L, *L.xz(F, 1.25, -1.9), 5); L.moped(*L.xz(F, -0.55, -1.5), d + 78, 0xc87f4a)
def parlour(F, d):
    q = F.turn((0, -6.08)); K = q.small(); hold(0.4); P = lambda u, e: (u, 0.02, e)
    for w0, w1, c, o in ((1.3, 0.95, 0x9a3b45, 0.0), (1.18, 0.83, 0xe9d3a4, 0.006), (1.1, 0.75, 0x9a3b45, 0.012)): K.face('paint', [(-w0, 0.02 + o, Y + 1.45 - w1 * 0.8), (w0, 0.02 + o, Y + 1.45 - w1 * 0.8), (w0, 0.02 + o, Y + 1.45 + w1 * 0.8), (-w0, 0.02 + o, Y + 1.45 + w1 * 0.8)], c, (0, 1, 0))
    for i in (-1, 0, 1): [K.face('paint', [(i * 0.68 + r * math.cos(TAU * j / 8) * (1 if j % 2 else 0.62), 0.04 + o, Y + 1.45 + r * math.sin(TAU * j / 8) * (1 if j % 2 else 0.62)) for j in range(8)], c, (0, 1, 0)) for r, c, o in ((0.36, 0x3f5f7a, 0.0), (0.22, 0xe9d3a4, 0.006))]
    hold(1.0); sofa(L, *L.xz(F, 0, -5.4), d, 0x4f7f78, 2.1); rug(L, *L.xz(F, 0, -3.3), d, 2.6, 3.0, 0x7a4f8a, 0xe9d3a4, 0x3f7f78, up=0.045); sofa(L, *L.xz(F, -1.15, -3.5), d - 90, 0xb8894a, 0.95); L.reel(*L.xz(F, 0.1, -3.7), 0.4, 0.46); L.boombox(*L.xz(F, 0.1, -3.7), d, Y + 0.48); K = F.small(); hold(0.3); K.lathe('metal', 1.3, -5.6, [(0.12, Y + 0.02), (0.015, Y + 0.06), (0.012, Y + 1.4)], 0xc9a24a, 7); K.lathe('lamp', 1.3, -5.6, [(0.2, Y + 1.36), (0.12, Y + 1.62)], 0xffc98a, 9, cap=False); hold(1.0)
def empty(F, d): K = F.small(); L.neon(F.turn((0, -6.1)), 0, 0, Y + 1.35, 'BRĪVS', 0.55, CYAN, halo=0.2); L.shelf(F, 1.05, -5.85, Y + 0.02, 1.1, what='boxes')          # ('free')


C2 = row(G(0, -5.92 - B), D, GATES[2:] + GATES[:2], 118, {2: empty, 5: primer, 8: lifted, 11: twowheels, 14: parlour}, high=(8,))          # (the south-east row, its fronts in the evening sun; 0 is by the cooperative's street)
C1 = row(G(0, 5.92 + B), D + 180, GATES, 135, {1: parlour if False else store, 7: pit})          # (the north-west row; 0 is by the river)

# ---- over the way in from the cooperative's street: its sign
for s in (-1, 1): T = L.T(*G(-30.4, s * 5.7), D - 90); hold(0.6); T.box('metal', -0.09, 0.09, -0.09, 0.09, Y - 0.3, Y + 5.3, 0x4a5a6a); L.post(T, 0, 0, 0.16, 5)
for s in (0, 180):
    T = L.T(*G(-30.4, 0), D - 90 + s); hold(0.6)
    if not s: [T.bar('metal', (-5.7, 0, Y + e), (5.7, 0, Y + e), 0.08, 0.08, 0x4a5a6a) for e in (4.0, 5.2)]; [T.small().bar('metal', (-5.7 + i * 1.14, 0, Y + 4.0 + 1.2 * (i % 2)), (-5.7 + (i + 1) * 1.14, 0, Y + 5.2 - 1.2 * (i % 2)), 0.04, 0.04, 0x5f7080) for i in range(10)]
    hold(1.0); T.box('metal', -2.35, 2.35, 0.02, 0.07, Y + 4.06, Y + 5.14, 0x2a2540, ''); L.neon(T, 0, 0.1, Y + 4.24, 'GARĀŽAS', 0.78, PINK if not s else AMBER, halo=0.12)
x, z = G(-28.6, -4.7); T = L.T(x, z, D - 62); hold(0.5)              # (the board everybody pins things to: for sale, wanted, found: a cat)
for s in (-1, 1): T.box('wood', s * 1.0 - 0.05, s * 1.0 + 0.05, -0.05, 0.05, Y - 0.2, Y + 2.1, 0x8a6a50)
T.box('wood', -1.1, 1.1, -0.04, 0.04, Y + 0.85, Y + 1.95, 0xb99a78, ''); T.box('metal', -1.25, 1.25, -0.2, 0.25, Y + 2.1, Y + 2.15, 0x4f7f78, ''); F = T.small(); L.word(F, 0, 0.05, Y + 1.72, 'SLUDINĀJUMI', 0.15, 0x4a3b35, keep=0.4)
for i, (w, u, e, c) in enumerate((('PĒRKU', -0.76, 1.3, 0xfdf6e0), ('RIEPAS', -0.22, 1.42, 0xf9dfe6), ('MAINU', 0.32, 1.28, 0xdff0ee), ('KAĶIS', 0.8, 1.38, 0xfff3b8), ('NOVUSS', -0.5, 0.92, 0xe6e0f4), ('PALDIES', 0.5, 0.94, 0xfdf6e0))): hold(0.4); F.box('paint', u - 0.22, u + 0.22, 0.04, 0.048, Y + e, Y + e + 0.3, c, 'n'); L.word(F, u, 0.053, Y + e + 0.15, w, 0.085, 0x4a4f6a, keep=0.4)          # (buying, tyres, will swap, a cat, novuss, thanks)
hold(1.0); L.solid(T, -1.1, 1.1, -0.1, 0.1, Y + 2)

# ---- the lane's north-west side: the sofa on its rug, the game, the grill
rug(L, *G(-3.0, 3.95), D, 3.4, 2.3); T, y = sofa(L, *G(-3.0, 5.2), D + 180, 0x7a4f8a, 2.1); cat(L, *G(-2.45, 5.15), D - 80, 0xd98a4a, Y + 0.52); sofa(L, *G(-5.6, 4.2), D - 118, 0x5f8f86, 0.95); L.reel(*G(-3.2, 3.6), 0.45, 0.5); L.boombox(*G(-3.2, 3.6), D + 175, Y + 0.52)
T = L.T(*G(-0.9, 5.3), D); F = T.small(); hold(0.3); F.lathe('metal', 0, 0, [(0.16, Y), (0.02, Y + 0.05), (0.015, Y + 1.5)], 0xc9a24a, 8); F.lathe('lamp', 0, 0, [(0.25, Y + 1.46), (0.14, Y + 1.78)], 0xffc98a, 10, cap=False); hold(1.0); L.pool(*G(-0.9, 4.9), 2.6, WARM, 0.16)
novuss(L, *G(3.4, 3.9), D + 14); [L.chair(*G(u, v), D + d, c) for u, v, d, c in ((4.9, 4.7, 130, 0xd9a24a), (2.1, 5.0, 210, 0x5f9ea8))]
L.grill(*G(12.6, 4.7)); L.picnic(*G(10.0, 4.1), D + 4); L.cooler(*G(8.0, 5.2), D + 184, 0xd9584f); L.chair(*G(13.9, 4.3), D + 140, 0xe58f9e); L.pallets(*G(15.6, 5.1), D, 4)
L.car(*G(-21.0, 4.55), D - 90, 'saab96 #c9b28a'); L.car(*G(-14.2, 4.6), D - 91.5, 'w123 #d9d3bf'); L.car(*G(18.9, 4.4), D + 90, 'raf977 #5d8a78')
F = L.T(*G(6.3, 5.55), D).small(); hold(0.4); [F.lathe('paint', e, 0, [(0.07, Y), (0.1, Y + 0.05), (0.085, Y + 0.05), (0.06, Y + 0.02)], c, 9) for e, c in ((0, 0x5b86d0), (0.3, 0xe58f9e), (0.62, WHITE))]; hold(1.0); cat(L, *G(6.3, 5.15), D + 80, 0x3a3a42); cat(L, *G(7.1, 5.3), D + 150, 0xcfc8bc)          # (their bowls)

# ---- its south-east side, in the sun: cars before shut gates, a motorcycle, planted tyres
L.car(*G(-16.2, -4.55), D + 91, 'e30 ~2e3b57'); L.car(*G(4.9, -4.6), D + 89, 'volvo240 #7d8f5f'); L.car(*G(15.4, -4.55), D - 90, 'lada #c8453e')
L.bike(*G(9.6, -4.2), D + 24, 0xd9a24a); L.jack(*G(-9.0, -4.2), D + 40); L.tyres(*G(-7.6, -5.3), 4); L.tyres(*G(-6.9, -5.2), 3); L.drums(*G(-25.0, -5.4), D, 3); L.moped(*G(25.0, -5.0), D + 8, 0x5fa8a0); L.engine(*G(1.0, -4.9), D + 30); L.rubbish(*G(28.6, -5.2))
for u, v, c in ((-28.9, 5.2, WHITE), (29.4, 5.3, 0xf0b8c8), (-12.0, -5.4, 0xf2c53d), (11.6, -5.4, WHITE), (22.15, 5.5, 0x9fd0d4), (7.4, -5.4, 0xf0b8c8)): planter(L, *G(u, v), c)
cat(L, *G(-17.2, -6.0), D + 90, 0xd98a4a, Y + H + 0.17); cat(L, *G(18.0, 6.05), D - 80, 0x55555e, Y + H + 0.17)          # (two on the roofs' edges)

# ---- bulbs from roof to roof
P = [G(-25.5 + i * 7.3, -6.2 if i % 2 else 6.2) for i in range(8)]; hold(0.6)
for p in P: T = L.T(*p, D); T.box('metal', -0.03, 0.03, -0.03, 0.03, Y + H, Y + 4.3, 0x8c8f96, 'b')
hold(1.0); L.lights([(*p, 4.25) for p in P], sag=0.65, posts=False, step=0.95, cols=(WARM, WARM, 0xffc9dc), glow=0); [L.pool(*G(-21.8 + i * 7.3, 0), 3.8, WARM, 0.045, oval=1.4, deg=D) for i in range(7)]

L.mural(G(-A - 0.02, 6.2), G(-A - 0.02, 18.2), 2.5, 'garaza', y=Y, proud=0.05, low=0.0)          # (the end wall by the street, painted)
# the rows on either side of these two are the map's own: gates on the walls that look this way
for v, turn, k in ((30.44, 180, 3), (-38.34, 0, 8)):
    T = L.T(*G(0, v), D + turn); hold(0.7)
    for i in range(N):
        c = -A + W * (i + 0.5); q = L.gy(T, c, 0.4); col = GATES[int(noise(i, k) * 15.99)]; T.face('paint', [(c - 1.5, 0.05, q), (c + 1.5, 0.05, q), (c + 1.5, 0.05, q + GH), (c - 1.5, 0.05, q + GH)], col, (0, 1, 0)); T.box('concrete', c - 1.62, c + 1.62, 0.0, 0.09, q + GH, q + GH + 0.14, 0xb9b4ab, 'bn'); T.small().face('paint', [(c - 0.02, 0.06, q), (c + 0.02, 0.06, q), (c + 0.02, 0.06, q + GH), (c - 0.02, 0.06, q + GH)], dim(col, 0.55), (0, 1, 0))
hold(1.0)
L.S.house(244, 3482.0, 2778.4, hide=True, r=40, reach=32); L.S.house(250, 3498.5, 2796.2, hide=True, r=40, reach=32)          # (the map's own two rows, built anew above)
weed(L); L.done()
