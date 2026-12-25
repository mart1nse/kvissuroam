"""The car park of the shopping mall at Latgales iela 257 (24 Dec 2026). In the autumn of 2019 the city's tuned cars met on it once a week, from ten at night to one in the morning; the
first evening had 40 of them, the last ones over 900, and judges went round and wrote down a TOP 50. Here is one such night: two rows look at one another over an aisle with
tubes of light under their sills and strings of bulbs overhead, some stand tail first, their boots a wall of loudspeakers, a van is nothing but loudspeakers; at the head of the aisle a
portal of lattice, the judges' table with its cups and the board of the best, and past the other end the circles those left who could not wait.
Made up: every word and the names on the board, the portal, which cars, where on the car park it was. When the laser flew over, the mall was a building site with heaps of rubble up to
seven metres high where the cars park now; `flatten` takes them away here (the three round the mall).
    <Blender python> tools/riga/blender/cars_akropole.py"""
from carkit import *

L = Life('cars_akropole', (4778.0, 3010.0), 'riga', 8.1); R = L.r
flatten(L, [(4738, 2978), (4750, 2974), (4760, 2978), (4772, 2980), (4780, 2990), (4796, 2996), (4804, 3004), (4804, 3026), (4826, 3026), (4846, 3046), (4848, 3062), (4838, 3070), (4812, 3078), (4792, 3068), (4778, 3048), (4768, 3034), (4756, 3014), (4742, 3000), (4738, 2990)],
        [(4654, 2846), (4660, 2836), (4668, 2824), (4682, 2824), (4692, 2832), (4700, 2842), (4708, 2852), (4710, 2864), (4702, 2872), (4680, 2878), (4662, 2880), (4656, 2862)],
        [(4606, 3168), (4622, 3156), (4648, 3156), (4660, 3168), (4672, 3182), (4676, 3200), (4668, 3212), (4654, 3224), (4642, 3224), (4628, 3214), (4618, 3204), (4606, 3192)])
G = grid(L, 4778.0, 3010.0, 53.7); D = G.deg; g = lambda *p: [G(*q) for q in p]                 # (u down the car park to the south-east, v to the mall)
AX = 6.0                                                           # (the aisle's middle)

# ---- two rows over the aisle: what stands there, the light under it, nose to the aisle (or its tail, a wall of loudspeakers in its boot)
NEON = (PINK, CYAN, VIOLET, LIME, 0x6f9bff, AMBER)
ROWS = ((-1, ('evo6 ~b9bcc0', 'e30 #1a1b1e*', 'r32 ~54585f', 'lada #a8201a', 'impreza blue', 'w201 black*', 'rx7 #c9ccd0', 'audi200 silver', 'e36 #5a2f94', 'saab900 #0b0c0e*', 'gt3rs shark')),
        (1, ('golf2 #b01217', 'v940 #14233f*', 'civic #f2b90f', '', '', 'hiace #2f5f95*', 'mustang #0c0c0e', 'volvo240 ~8f979c', 'e30 ~2e3b57*', 'f31 black', 'cgt silver')))
for s, cars in ROWS:
    for i, c in enumerate(cars):
        if not c: continue
        u, v = -20.0 + i * 3.9, AX + s * 7.6; back = c.endswith('*'); n = NEON[(i * 5 + (s > 0) * 3) % 6]; look = D + (0 if s < 0 else 180); L.car(*G(u, v), look + (180 if back else 0) + R.uniform(-1.5, 1.5), c.rstrip('*')); L.under(*G(u, v), look - 180, n, 0.42)
        if back: loud(L, *G(u, v - s * 2.65), look, 2, 1.25, 0.72, ring=n); L.cooler(*G(u + 1.5, v - s * 1.2), look + 20, n if n != LIME else 0x5f9fc0)
soundvan(L, *G(-20.0 + 3.5 * 3.9, AX + 7.4), D + 180, 0x6f5aa8, 'BASS')
L.lights([(*G(-24 + i * 9.6, AX + (11.6 if i % 2 else -11.6)), 5.6) for i in range(6)], h=5.6, sag=0.9, step=1.05, cols=(WARM, 0xffc9dc, 0xc9f0f2), glow=0)
for u, v, d, c in ((-10.6, -4.4, 190, 0x5f9ea8), (-11.6, -4.9, 160, 0xe58f9e), (8.6, 15.8, 10, 0x8f7fc0), (9.6, 16.2, 335, 0xd9a24a)): L.chair(*G(u, v), D + d, c)
L.boombox(*G(-11.1, -3.2), D + 180); L.reel(*G(9.0, 17.6), 0.45, 0.55)

# ---- the car park's own lines: the bays of the two rows, of those behind them, the way round; its lamps; where the trolleys stand
for s in (-1, 1):
    for i in range(12): stripe(L, G(-21.95 + i * 3.9, AX + s * 5.0), G(-21.95 + i * 3.9, AX + s * 10.1))
    u0 = -21.95 if s < 0 else -11.55; n = round((20.95 - u0) / 2.6)
    for i in range(n + 1): stripe(L, G(u0 + i * 2.6, AX + s * 10.1), G(u0 + i * 2.6, AX + s * 15.2))
    stripe(L, G(-21.95, AX + s * 10.1), G(20.95, AX + s * 10.1), step=6)
for u, s in ((-25.5, 1), (25.0, -1)):
    a = [(0, -0.13), (1.7, -0.13), (1.7, -0.45), (3.0, 0), (1.7, 0.45), (1.7, 0.13), (0, 0.13)]; q = [G(u + s * x, AX + s * 1.6 + y) for x, y in a]; L.f.face('line', [(x - L.o[0], z - L.o[1], M.ground(x, z) + 0.022) for x, z in q], 0xeceaf2, (0, 0, 1))
for u, s in ((-7.1, -1), (13.7, -1), (4.6, 1)): L.flood(*G(u, AX + s * 10.1), D + (180 if s < 0 else 0), 9.0, 2, 0xfff0d2, 8.0, 0.032)
for u, c, n in ((-13.0, 'volga #111214', VIOLET), (-2.6, 'raf977 #3f6f9e', AMBER), (10.4, 'kupla #7fa6c2', PINK)): L.car(*G(u, AX - 12.7), D + R.uniform(-2, 2), c, neon=n)
T = L.T(*G(17.0, AX + 12.6), D); y = L.gy(T); K = T.small(); hold(0.5)
for u in (-1.6, 1.6): [T.bar('metal', (u, v, y - 0.1), (u, v, y + 2.2), 0.06, 0.06, 0x6f7f8c) for v in (-2.3, 2.3)]; K.bar('metal', (u, -2.3, y + 0.8), (u, 2.3, y + 0.8), 0.04, 0.04, 0x8c98a4)
T.box('milk', -1.75, 1.75, -2.45, 2.45, y + 2.2, y + 2.24, 0xd9e6ec, ''); T.box('metal', -1.75, 1.75, 2.4, 2.46, y + 1.95, y + 2.32, 0x4a3f78, ''); L.word(T.small(), 0, 2.47, y + 2.05, 'RATIŅI', 0.17, WHITE, keep=0.4)          # ('trolleys')
for c, m in ((-0.8, 7), (0.85, 5)):
    for i in range(m):
        v = -1.9 + i * 0.42; hold(0.3); K.box('metal', c - 0.26, c + 0.26, v - 0.42, v + 0.36, y + 0.62, y + 0.65, 0xa9b0b8, ''); [K.bar('metal', (c + e, v - 0.42, y + 0.98), (c + e, v + 0.4, y + 0.92), 0.02, 0.02, 0xb9c0c8) for e in (-0.27, 0.27)]; K.bar('paint', (c - 0.28, v - 0.46, y + 1.0), (c + 0.28, v - 0.46, y + 1.0), 0.04, 0.04, 0xe58f9e if c < 0 else 0x5f9ea8); [K.bar('metal', (c + e, v + 0.3, y + 0.62), (c + e, v + 0.3, y + 0.05), 0.03, 0.03, 0x8c98a4) for e in (-0.22, 0.22)]
hold(1.0); L.solid(T, -1.7, 1.7, -2.4, 2.4, y + 2.2)

# ---- the head of the aisle: a portal, the judges, the board of the best fifty
T, h = truss(L, *G(-29.0, AX), D - 90, 12.0, 5.2); K = T.small(); hold(0.6)
for s in (0, 180):
    t = L.T(*G(-29.0, AX), D - 90 + s); t.box('metal', -2.75, 2.75, 0.2, 0.26, h - 1.05, h + 1.05, 0x2a2540, ''); L.neon(t, 0, 0.27, h + 0.08, 'NAKTS', 0.78, PINK, halo=0.12); L.neon(t, 0, 0.27, h - 0.82, 'TIKŠANĀS', 0.66, CYAN, halo=0.1)
    for i in (-4, -2, 2, 4): hold(0.2); t.small().box('lamp', i * 1.25 - 0.16, i * 1.25 + 0.16, 0.05, 0.3, h - (0.37 if abs(i) == 4 else 1.23), h - (0.17 if abs(i) == 4 else 1.05), (PINK, CYAN, AMBER, VIOLET)[i % 4], '', True)
hold(1.0)
for i, c in enumerate((PINK, CYAN, AMBER)): L.pool(*G(-29 + 1.6, AX - 3 + 3 * i), 2.4, c, 0.11)
B = G(-31.5, -5.6); T = L.T(*B, D + 28); y = L.gy(T); hold(0.6)                       # (the board, on two legs)
for s in (-1, 1): T.box('metal', s * 1.5 - 0.05, s * 1.5 + 0.05, -0.1, 0.0, y - 0.2, y + 3.9, 0x55565e); L.post(T, s * 1.5, 0, 0.15, 3.5)
T.box('metal', -1.75, 1.75, -0.02, 0.06, y + 0.75, y + 4.05, 0x272238, ''); hold(1.0); L.neon(T, 0, 0.07, y + 3.38, 'TOP 50', 0.44, AMBER, halo=0.12)
for i, (n, w) in enumerate((('1', 'ZIBENS'), ('2', 'MĒNESS'), ('3', 'KOMĒTA'), ('4', 'AVENE'), ('5', 'PŪCE'), ('6', 'VĒTRA'), ('7', 'SAMTS'), ('8', 'LĀCIS'))):          # (lightning, moon, comet, raspberry, owl, storm, velvet, bear)
    e = y + 2.98 - i * 0.29; c = (0xffd36b, 0xe4e7ea, 0xf0a878)[i] if i < 3 else 0xb9b3d6; F = T.small(); L.word(F, -1.3, 0.075, e, n, 0.17, c, 'lamp', lit=True, keep=0.3); L.word(F, -0.1, 0.075, e, w, 0.17, c, 'lamp', lit=True, keep=0.3); L.word(F, 1.3, 0.075, e, ('9,9', '9,8', '9,6', '9,5', '9,3', '9,1', '9,0', '8,8')[i], 0.15, 0x9fd8dc, 'lamp', lit=True, keep=0.3)
L.tube(T, [(-1.7, 0.09, y + 0.8), (1.7, 0.09, y + 0.8), (1.7, 0.09, y + 4.0), (-1.7, 0.09, y + 4.0), (-1.7, 0.09, y + 0.8)], VIOLET)
x, z = L.xz(T, 0.1, 2.0); t, q = table(L, x, z, D + 28, 2.3, 0.8, 0x4a3f78); F = t.small(); cup(F, -0.75, 0, q, 0.42); cup(F, -0.3, 0.05, q, 0.34, 0xd3d8de); cup(F, 0.1, 0, q, 0.3, 0xc98f5f); hold(0.4); [F.box('paint', 0.5 + i * 0.26, 0.7 + i * 0.26, -0.2, 0.1, q, q + 0.02, WHITE, 'b') for i in range(2)]; hold(1.0)
[L.chair(*L.xz(T, e, 0.95), D + 28, c) for e, c in ((-0.7, 0xe58f9e), (0.1, 0x5f9ea8), (0.9, 0xd9a24a))]; L.word(L.T(x, z, D + 28).small(), 0, 0.39, y + 0.33, 'TIESNEŠI', 0.24, 0xffe2b0)

# ---- to eat: a trailer under its own light, tables
L.trailer(*G(-25.0, 21.8), D + 166, 'KEBABS', 0xf0a48c, 0xfdf3ea, AMBER); [L.picnic(*G(u, v), D + d) for u, v, d in ((-20.5, 18.4, 15), (-17.0, 21.6, 70))]; L.rubbish(*G(-28.8, 19.9)); L.aframe(*G(-22.2, 18.9), D + 150, [('KAFIJA', 0.17, 0xffd9a0), ('TĒJA', 0.15, 0xc9f0f2)])

# ---- past the aisle's end: the circles, two who are still at it, a few cones round them
for u, v, r, n, s in ((37, 3, 5.4, 2.2, 0.4), (38.5, 4.5, 4.0, 2.6, 2.4), (47, -8, 4.8, 1.7, 1.0), (50, 12, 5.0, 1.8, 3.0), (36, 5, 7.4, 1.2, 4.4)): L.donut(*G(u, v), r, n, s, dark=0.36)
L.burn(G(-12, AX - 0.8), G(9, AX - 0.4), 0.3); L.burn(G(12, AX + 1.0), G(29, AX + 0.4), -0.5); L.burn(G(24, 1), G(31, 0), 1.0, dark=0.45)
L.car(*G(41.8, 7.6), D + 128, 'e30 #b3262a', neon=RED); L.car(*G(33.6, -1.0), D - 62, 'm3 white', neon=0x6f9bff)
L.cones([G(41 + 15.5 * math.cos(t), 3 + 14.0 * math.sin(t)) for t in (TAU * i / 14 for i in range(14)) if math.cos(t) > -0.75])
L.pylon(*G(-34.5, 15.8), D - 62, 4.8, 2.3, 0x322b52, [('22:00', 0.52, CYAN, 'neon'), ('01:00', 0.52, PINK, 'neon'), ('BEZ TROKŠŅA', 0.2, CREAM, True)], edge=AMBER)          # ('without noise': the mall asked for it)

weed(L); L.done()
