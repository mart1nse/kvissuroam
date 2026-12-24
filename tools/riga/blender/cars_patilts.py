"""Under the bridge: a night meet that nobody has told of, because it is invented (24 Dec 2026; Helsinki's is an old bomb shelter, cars_luola.py). Its place is real: the north tip of
Lucavsala, where Salu tilts comes ashore. Between the bank that carries the road and the river there are some 25 m of dry, nearly level paving under the deck, no street of the map's on it, one
pier of the bridge across its middle; the deck's underside is 5.7 to 7 m over the ground there, more than the five a van or a lift wants. One comes by the park's ways from the island's west side
and can leave along the beach on the east.
Two cars stand nose to nose before the pier, whose foot somebody has walled up and painted from end to end, tubes of light up its edges; on it hangs a sheet with a car sliding on it, drawn in light, a sofa and a rug before it;
over the way somebody plays records between loudspeakers, drums burn; on the paving west of the deck two rows of cars look at one another under strings of bulbs, on its east side a lift
stands under the edge of the deck with one up on it, tyres and tools round it.
Made up: all of that and every word. The way through, 4 m wide between the pier's side and the bank, is free from end to end.
    <Blender python> tools/riga/blender/cars_patilts.py"""
from carkit import *

L = Life('cars_patilts', (1074.0, 2348.0), 'riga'); R = L.r; G = grid(L, 1062.5, 2364.6, 41.2); D = G.deg          # (u along the bank to the south-east, -v out along the bridge to the river)
g = lambda *p: [G(*q) for q in p]; PV, PH, PW = -28.2, 9.25, 0.74            # (the bridge's own pier: its middle's v, half its length; the wall built here takes in the foot of its five columns)

# ---- the pier: painted, tubes of light at its edges and over the paint
a, b = G(-PH, PV + PW - 0.02), G(PH, PV + PW - 0.02); y0 = max(M.ground(*a), M.ground(*b)); L.mural(a, b, 4.3, 'patilts', low=0.05); T = L.T(*G(0, PV), D); T.box('concrete', -PH - 0.02, PH + 0.02, -PW, PW, y0 - 0.8, y0 + 4.5, 0xc4bfc4, 'b'); L.solid(T, -PH, PH, -PW, PW, y0 + 4.5); T = L.T(*G(0, PV + PW - 0.02), D)
L.tube(T, [(-PH + 0.1, 0.12, y0 + 4.42), (PH - 0.1, 0.12, y0 + 4.42)], VIOLET, 0.03)
for u, c in ((-PH + 0.06, PINK), (0.55, CYAN), (PH - 0.06, PINK)): L.tube(T, [(u, 0.14, y0 + 0.15), (u, 0.14, y0 + 4.3)], c, 0.035); L.halo(T, u, 0.1, y0 + 2.3, 1.0, 2.8, c, 0.16)
for u, c in ((-6.8, PINK), (-2.4, CYAN), (5.0, VIOLET)): L.pool(*G(u, PV + 2.6), 3.4, c, 0.17, oval=1.3, deg=D)
for i, u in enumerate((-7.4, -2.6, 2.2, 7.0)):               # (tubes hung under the deck, across the way)
    Q = L.T(*G(u, -23), D); L.tube(Q, [(0, -4.3, 7.35), (1.2, 4.6, 7.35)], (PINK, VIOLET, CYAN, PINK)[i], 0.035); [Q.small().bar('metal', (e, v, 7.36), (e, v, 8.6), 0.015, 0.015, 0x55565e, skip='az') for e, v in ((0.05, -3.9), (1.15, 4.2))]
a, b = G(PH, PV - PW + 0.02), G(-PH, PV - PW + 0.02); L.mural(a, b, 2.6, 'upe', y=max(M.ground(*a), M.ground(*b)))

# ---- two nose to nose before it, two more on its river side
for (u, c, n, e), v in (((-6.95, 'r32 ~54585f', PINK, -90), PV + 2.0), ((-2.25, 'evo6 #e9e9e4', CYAN, 90), PV + 2.0), ((-5.6, 'audi200 #2b2c34', AMBER, -90), PV - 2.6), ((-0.9, 'e30 #7d1f2a', VIOLET, 90), PV - 2.6)): L.car(*G(u, v), D + e, c, neon=n)
L.reel(*G(2.4, PV - 2.4), 0.45, 0.5); L.barrel(*G(5.2, PV - 3.0), 0x6f7a72); [L.chair(*G(u, PV + v), D + d, c) for u, v, d, c in ((4.0, -2.2, 200, 0x5f9ea8), (6.4, -2.2, 150, 0xe58f9e))]

# ---- the sheet with a car sliding on it, drawn in light; the sofa, the rug, the lamp that throws it
T = L.T(*G(5.0, PV + PW + 0.15), D); y = y0 + 0.75; hold(0.4); T.box('sheet', -2.75, 2.75, 0.0, 0.03, y, y + 3.0, 0xe9e6f2, ''); T.box('metal', -2.85, 2.85, -0.03, 0.05, y + 3.0, y + 3.07, 0x55565e, ''); [T.small().bar('metal', (e, 0.02, y + 3.05), (e, 0.02, y + 3.7), 0.02, 0.02, 0x8c929a, skip='az') for e in (-2.6, 2.6)]; hold(1.0)
Q = T.small(); s, c = math.sin(math.radians(9)), math.cos(math.radians(9)); C = lambda u, e: (0.35 + (u - 0.5) * 3.2 * c - e * 3.2 * 0.36 * s, 0.06, y + 0.78 + (u - 0.5) * 3.2 * s + e * 3.2 * 0.36 * c)
arch_ = lambda m: [C(m - 0.1 * math.cos(t), 0.2 + 0.26 * math.sin(t)) for t in (math.pi * i / 6 for i in range(7))]
L.tube(T, [C(*p) for p in ((0, 0.2), (0.0, 0.52), (0.24, 0.58), (0.36, 0.88), (0.68, 0.88), (0.8, 0.6), (1, 0.55), (1, 0.2))], 0xb04a9a, 0.024); L.tube(T, [C(0, 0.2), *arch_(0.2), *arch_(0.8), C(1, 0.2)], 0xb04a9a, 0.024)
for m in (0.2, 0.8): L.tube(T, [C(m - 0.075 * math.cos(t), 0.17 + 0.19 * math.sin(t)) for t in (TAU * i / 10 for i in range(11))], 0x3f9fb0, 0.02)
for i, (e, q, r) in enumerate(((1.95, 0.55, 0.24), (2.25, 0.78, 0.3), (1.85, 1.0, 0.2), (2.35, 1.25, 0.22))): L.tube(T, [(e + r * math.cos(t), 0.06, y + q + r * 0.8 * math.sin(t)) for t in (TAU * j / 9 for j in range(8))], 0x8f86d8, 0.016)          # (its smoke)
L.tube(T, [(-2.4, 0.06, y + 0.32), (-0.6, 0.06, y + 0.42), (1.5, 0.06, y + 0.5), (2.5, 0.06, y + 0.4)], 0xd9853f, 0.018); L.word(T, -1.45, 0.05, y + 2.3, 'SLĪDE', 0.42, 0x6a4a9c, keep=0.4); L.halo(T, 0, 0.05, y + 1.5, 3.4, 2.0, 0xe9e0ff, 0.2)
rug(L, *G(5.0, PV + 3.3), D, 3.2, 1.9, 0x7a3f86, 0xe9d3a4, 0x3f7f98); sofa(L, *G(5.0, PV + 4.7), D + 180, 0xb0567a, 2.1); sofa(L, *G(7.55, PV + 3.5), D + 118, 0x4f7f78, 0.95); L.pallets(*G(5.0, PV + 3.35), D, 2, 0.9, 0.6); F = L.T(*G(5.0, PV + 3.35), D + 180).small(); hold(0.3); q = M.ground(*G(5.0, PV + 3.35)) + 0.29; F.box('paint', -0.17, 0.17, -0.14, 0.14, q, q + 0.13, 0x35363d, 'b'); F.lathe('lamp', 0.07, 0.15, [(0.035, q + 0.04), (0.035, q + 0.09)], 0xf4eeff, 8); hold(1.0)
L.boombox(*G(3.2, PV + 4.6), D + 170); L.cooler(*G(6.6, PV + 5.0), D + 190)

# ---- over the way: records, loudspeakers, fires, crates
# (the bank begins there and the ground rises: they stand on a stage of planks, as high as the ground at its back)
SU, SV = -6.1, -16.75; T = L.T(*G(SU, SV), D + 180); lie = M.ground; top = max(lie(*L.xz(T, u / 4, v / 4)) for u in range(-15, 16) for v in range(-3, 4)) + 0.08; low = min(lie(*L.xz(T, u, v)) for u in (-4, 0, 4) for v in (-0.9, 0.9)) - 0.3
T.box('wood', -4.0, 4.0, -0.9, 0.9, top - 0.09, top, 0xa98a68, ''); T.box('sheet', -3.95, 3.95, -0.85, 0.85, low, top - 0.09, 0x352f55, 'bt'); L.tube(T, [(-3.98, 0.93, top - 0.03), (3.98, 0.93, top - 0.03)], PINK); L.solid(T, -4.0, 4.0, -0.9, 0.9, top); M.ground = lambda x, z: top
z = lambda u: G(u, -16.6)
T, y = table(L, *z(SU), D + 180, 2.2, 0.75, 0x4a4275); F = T.small(); hold(0.4)
for e in (-0.62, 0.62): F.box('paint', e - 0.23, e + 0.23, -0.2, 0.2, y, y + 0.08, 0x2b2c34, 'b'); F.lathe('paint', e - 0.03, 0, [(0.165, y + 0.085), (0.165, y + 0.1)], 0x17171c, 16); F.lathe('lamp', e - 0.03, 0, [(0.05, y + 0.104), (0.0, y + 0.105)], PINK if e < 0 else CYAN, 8, cap=False); F.bar('metal', (e + 0.17, -0.14, y + 0.13), (e + 0.06, 0.06, y + 0.12), 0.015, 0.015, 0xd6d8dc)
F.box('paint', -0.24, 0.24, -0.2, 0.2, y, y + 0.07, 0x4a4560, 'b'); [F.box('lamp', -0.17 + i * 0.1, -0.12 + i * 0.1, 0.05, 0.09, y + 0.07, y + 0.085, (LIME, AMBER, PINK, CYAN)[i], 'b', True) for i in range(4)]; hold(1.0); L.neon(T, 0, 0.39, top + 0.22, 'TUMSA', 0.38, VIOLET, halo=0.16)          # ('dark')
for u, n in ((-2.2, 3), (-3.2, 2), (2.2, 3), (3.2, 2)): L.speakers(*z(SU + u), D + 180, n, (0x2f3038, 0x4a3f78)[n % 2])
M.ground = lie
for u, v in ((3.4, -16.4), (9.7, -14.4), (-11.4, -17.6)): L.barrel(*G(u, v), (0x7a6a62, 0x6f7a72, 0x8a6a58)[int(abs(u)) % 3])
for u, v, d, n, c in ((5.4, -16.2, 172, 3, 0xe58f9e), (7.3, -15.9, 190, 3, 0xd9a24a), (1.0, -17.0, 176, 2, 0x5f9ea8)): L.pallets(*G(u, v), D + d, n, cushion=c)

# ---- the way in from the west: a portal, its word
T, h = truss(L, *G(-13.4, -20.4), D - 90, 9.4, 4.9)
for s, w, c in ((180, 'PATILTS', PINK), (0, 'LABRĪT', AMBER)): t = L.T(*G(-13.4, -20.4), D - 90 + s); t.box('metal', -2.6, 2.6, 0.2, 0.25, h - 0.5, h + 0.62, 0x2a2540, ''); L.neon(t, 0, 0.26, h - 0.26, w, 0.7, c, halo=0.14)          # ('under the bridge'; who leaves reads 'good morning')
for e, c in ((-2.4, PINK), (2.4, CYAN)): L.pool(*G(-14.6, -20.4 + e), 2.6, c, 0.2)

# ---- the paving west of the deck: two rows over the way, light under them
for v, look, cars in ((-26.2, 0, ('delta #b80f14', 'w201 black', 'mustang ~3f4f8a', 'golf #1a1b1e')), (-13.9, 180, ('ae86 white', 'volvo240 #1a1b1e', 'accord ~8a1420'))):
    for i, c in enumerate(cars):
        c = c.replace('golf', 'saab900'); u = -17.4 - 3.3 * i - (1.2 if look else 0); L.car(*G(u, v), D + look + R.uniform(-2, 2), c, neon=(CYAN, PINK, VIOLET, AMBER, LIME)[(i * 2 + (look > 0)) % 5])
L.lights([(*G(-16 - i * 6.4, -23.2 if i % 2 else -17.2), 4.6) for i in range(3)], h=4.6, sag=0.6, step=0.9, cols=(WARM, 0xffc9dc, 0xc9f0f2), glow=0)
L.donut(*G(-33.0, -21.0), 3.3, 2.2, 0.6); L.donut(*G(-32.0, -20.0), 4.6, 1.5, 2.6, dark=0.5); L.burn(G(-29.0, -19.4), G(-17.0, -19.8), 0.4); [L.tyres(*G(-28.6 + 0.7 * i, -26.0), 4 - i) for i in range(2)]

# ---- under the deck's eastern edge: the lift, what goes with it
T = L.T(*G(14.6, -20.6), D); y = L.gy(T) + 0.02; hold(0.6); T.box('concrete', -2.3, 2.3, -3.0, 3.0, y - 0.5, y + 0.02, 0xa09c96, 'b'); hold(1.0); L.lift(T, 0, 0, y + 0.02, 1.7, 0xd9853f, 2.95, 3.4); L.car(*G(14.6, -20.6), D + 180, 'm3 ~2f6f9f', 1.72); L.pool3(T, 0, 0, y + 0.04, 1.9, 2.6, 0xfff0d2, 0.3)
W = L.T(*G(18.6, -21.0), D - 90); L.cabinet(W, -1.4, 0.0, L.gy(W, -1.4, 0)); L.drums(*G(19.0, -19.5), D + 80, 2); L.engine(*G(18.0, -23.0), D + 40); heap(L, *G(11.4, -24.0), 5, top=PINK); heap(L, *G(11.5, -23.2), 4); heap(L, *G(12.2, -24.3), 3, top=CYAN); L.jack(*G(17.3, -19.9), D + 70); generator(L, *G(10.9, -21.9), D + 80)
for s in (-1, 1): F = L.T(*G(14.6 + s * 2.1, -24.2), D - s * 14).small(); q = L.gy(F); hold(0.3); [F.bar('metal', (0, 0, q + 1.5), (0.4 * math.cos(m), 0.4 * math.sin(m), q), 0.025, 0.025, 0x55565e, skip='az') for m in (0.5, 2.6, 4.7)]; F.box('lamp', -0.24, 0.24, 0.02, 0.06, q + 1.45, q + 1.75, 0xfff0d2, '', True); hold(1.0); L.pool(*G(14.6 + s * 1.9, -22.4), 2.2, 0xfff0d2, 0.22)
L.car(*G(22.4, -23.4), D + 148, 'e30 white', neon=CYAN); L.car(*G(26.0, -21.4), D + 160, 'saab900 ~2e3b57'); L.trailer(*G(23.5, -31.0), D + 12, 'PĪRĀGI', 0x9fd0c4, 0xfdf3ea, PINK); L.picnic(*G(18.4, -28.6), D + 30); L.aframe(*G(20.4, -29.9), D + 14, [('TĒJA', 0.18, 0xffd9a0), ('MEDUS', 0.14, WHITE)])

weed(L); L.done()
