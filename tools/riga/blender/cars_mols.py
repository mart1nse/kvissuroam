"""The open car park of the shopping centre on Krasta iela 46, by the river (24 Dec 2026). Two things are told of it. In April the motorcyclists open their season here: in 2017 and
2018 some thousands of them came, and new and rebuilt machines were shown. And at the end of August 2025 an open-air car show stood on it, with a fenced drift course where two
cars with V8 engines slid door to door, radio-controlled cars of a fifth of the true size, an agility course of cones, a jury's tent and some 25 new cars.
Here both are on at once: the pen of plastic barriers with its burnt circles is open on its river side for whoever wants to try it, the show cars stand along its upper side under tall
flags, the motorcycles face them over the aisle, and one drives in from Krasta iela through a blown-up arch. Made up: every word, the course's shape, which cars, the size of it all
(a tenth of the real days). The little trees that stand in the pen's place and in the middle of the aisle on the map are left out while it stands.
    <Blender python> tools/riga/blender/cars_mols.py"""
from carkit import *

L = Life('cars_mols', (2784.0, 1908.0), 'riga'); R = L.r; G = grid(L, 2782.0, 1908.0, 24.6); D = G.deg
g = lambda *p: [G(*q) for q in p]

# ---- the drift pen: barriers, open on its river side, the marks in it, tyres where a bend is cut, two cars at rest door to door
U0, U1, V0, V1 = -22.0, 38.0, 3.0, 38.5
pen(L, g((U1, 15), (U1, V0 + 3), (U1 - 3, V0), (U0 + 3, V0), (U0, V0 + 3), (U0, V1 - 3), (U0 + 3, V1), (U1 - 3, V1), (U1, V1 - 3), (U1, 26)))
L.S.clear(G(U0 - 2, V0 - 2), G(U1 + 2, V0 - 2), G(U1 + 2, V1 + 2), G(U0 - 2, V1 + 2)); L.S.clear(G(-20, -19.6), G(34, -19.6), G(34, -13.4), G(-20, -13.4))          # (and four in the middle of the show cars' aisle)
for u, v, r, n, s in ((-9, 20, 7.2, 1.7, 0.2), (-7.5, 21.5, 5.2, 2.2, 2.0), (22, 20.5, 7.6, 1.8, 3.1), (23.5, 19, 5.0, 2.3, 1.0), (7, 28, 4.2, 1.6, 4.0), (6, 12, 4.4, 1.4, 5.2)): L.donut(*G(u, v), r, n, s, dark=0.4 + 0.1 * noise(u, v))
for c, k in ((0, 0.42), (1.1, 0.5), (-1.3, 0.56)):                    # (the eight they drive: round one heap of tyres, over the middle, round the other)
    for e in (0.0, 1.45): L.skid([G(7.2 + (17.5 + c + e * math.cos(t)) * math.sin(t), 20.5 + (11.2 + c * 0.7 + e) * math.sin(t) * math.cos(t) * 1.25) for t in (TAU * i / 72 for i in range(73))], w=0.24, dark=k)
L.burn(G(43, 20.5), G(28, 20.0), 0.8); L.burn(G(41, 18), G(26, 13), -1.5, dark=0.5)
for u, v in ((-9, 20.4), (22.5, 20)):                                 # (two heaps of tyres to go round, painted white and pink at the top)
    for i in range(5): a = TAU * i / 5; heap(L, *G(u + 0.62 * math.cos(a), v + 0.62 * math.sin(a)), 3 if i % 2 else 4, top=(WHITE, 0xf07fae)[i % 2])
    x, z = G(u, v); L.flags(x, z, 4.6, (AMBER, WHITE, PINK), 0.4 + math.radians(D), 0.6, 1.9)
for u, v in ((U0 + 1.6, V0 + 1.6), (U0 + 1.6, V1 - 1.6), (U1 - 1.6, V1 - 1.6), (U1 - 1.6, V0 + 1.6)):
    for a, b in ((0, 0), (0.7 if u < 0 else -0.7, 0), (0, 0.7 if v < 20 else -0.7)): heap(L, *G(u + a, v + b), 4, top=0xf2c53d)
L.cones(g((U1 + 0.6, 14.4), (U1 + 0.6, 26.6), (U1 + 2.4, 13.6), (U1 + 2.4, 27.4), (7, 15.2), (7, 25.8), (-19, 14), (-19, 27)))
L.car(*G(-14.2, 12.4), D - 128, 'm3 white'); L.car(*G(-10.6, 9.6), D - 118, 'e30 ~2e3b57')
for a, b, t in (((-14, V0 - 0.02), (-7.4, V0 - 0.02), 'DRIFTA LAUKUMS'), ((24, V0 - 0.02), (30.4, V0 - 0.02), 'LENĶIS UN DŪMI')):          # (cloth over the barriers, read from the show's side)
    p, q = G(*b), G(*a); T = L.T(*at(p, q, 0.5), D + 180); y = L.gy(T); hold(0.4); T.box('sheet', -3.3, 3.3, -0.05, 0.28, y + 0.1, y + 0.86, 0x7d62b8 if a[0] < 0 else 0x3f8f98, 'b'); L.word(T.small(), 0, 0.3, y + 0.28, t, 0.42, 0xfff3dc); hold(1.0)

# ---- the jury over the pen's upper side, its loudspeakers
x, z = G(8, -1.0); L.gazebo(x, z, D, 3.0, 0xf08fb4, 0xf7d9e4); T, y = table(L, *G(8, 0.0), D, 2.3); F = T.small()
for i, (q, c) in enumerate((('9,5', PINK), ('10', CYAN), ('8,7', AMBER))): e = (i - 1) * 0.72; hold(0.4); F.box('paint', e - 0.24, e + 0.24, 0.2, 0.24, y, y + 0.42, WHITE, 'b'); L.word(F, e, 0.246, y + 0.1, q, 0.24, dim(c, 0.62), keep=0.4); hold(1.0)
b = L.T(*G(8, -1), D); L.word(b.small(), 0, 1.53, L.gy(b) + 2.2, 'ŽŪRIJA', 0.17, 0x6a2f5c); [L.chair(*G(8 + e, -0.85), D, c) for e, c in ((-0.75, 0x5f9ea8), (0, 0xe58f9e), (0.75, 0x8f7fc0))]
L.speakers(*G(4.6, 0.4), D, 2); L.speakers(*G(11.4, 0.4), D, 2)

# ---- the show cars, their noses to the aisle, tall flags between them
CARS = ('modely white', 'gt3rs python', 'bz4x blue', 'evo6 #c80d14', 'enyaq silver', 'f40', 'merce white', 'r32 ~3a3e44', 'mercglc grey', 'impreza blue', 'model3 red', 'cgt silver')
CARS = tuple(c if ' ' in c else f'{c} bmwred' for c in CARS)
L.row(G(-22, -11), G(38, -11), 4.9, D + 180, CARS, 1.2)
for i in range(13): L.flags(*G(-22 + i * 4.9, -7.4), 5.4, ((PINK, WHITE, VIOLET), (CYAN, WHITE, 0x5b86d0), (AMBER, WHITE, PINK))[i % 3], math.radians(D) + 0.25, 0.62, 2.6)
L.lights([(*G(-22 + i * 19.6, -7.4), 4.6) for i in range(4)], sag=0.8, posts=False, step=1.5, glow=0)
for u, n, c in ((-28.5, 'VEIDO PATS', 0x9fd6cf), (41.6, 'JAUNUMI', 0xf5c98a)):          # (a dealer's tent at each end: 'make it yourself', 'what is new')
    x, z = G(u, -10); L.gazebo(x, z, D + 180, 3.0, c, dim(c, 0.85)); T = L.T(x, z, D + 180); y = L.gy(T); L.word(T.small(), 0, 1.53, y + 2.2, n, 0.16, 0x3b3550); t, q = table(L, *G(u, -10.7), D + 180, 1.8, 0.6, WHITE); [toycar(L, *G(u + e, -10.7), D + 100, k, q, 0.5) for e, k in ((-0.5, PINK), (0.1, 0x5b86d0), (0.6, AMBER))]

# ---- the way in from Krasta iela: the arch over the aisle, a sign by it
arch(L, *G(47.5, -16.5), D - 90, 8.6, 4.8, 0.5, 0xf07fae, 0xfdf3ea, 'SEZONA ATKLĀTA')
L.pylon(*G(42.5, -23.5), D - 90, 5.2, 2.7, 0x40365e, [('AUTO', 0.62, PINK, 'neon'), ('SVĒTKI', 0.52, CYAN, 'neon'), ('IEEJA BRĪVA', 0.25, CREAM, True)], edge=AMBER)

# ---- the motorcycles over the aisle, in two rows on their stands, under little flags
K, C = ('naked', 'sport', 'tour', 'cruiser', 'naked', 'cruiser', 'sport'), (0xb3262a, 0x2f6f9f, 0xe8e4da, 0x2f3a36, 0xd98a2b, 0x5a3f8c, 0x1f7f78, 0x8f3f46, 0xe0c04a)
for j, (v, d) in enumerate(((-23.6, 90), (-26.9, 90))):
    for i in range(13): e = R.uniform(-0.12, 0.12); bike(L, *G(-30 + i * 1.75 + j * 0.5 + e, v), D + d + R.uniform(-5, 5), C[(i * 4 + j * 5) % 9], K[(i * 3 + j * 2) % 7], lite=True); L.S.post(*G(-30 + i * 1.75 + j * 0.5 + e, v), 0.55, M.ground(*G(-30, v)) + 1.1)
for x, z, c in ((-1.6, -24.2, 0x6f2f7f), (1.8, -25.6, 0xc05a2a)): L.reel(*G(x, z - 1.9), 0.4, 0.5); L.bike(*G(x, z), D + 62, c, long=0.35); L.S.post(*G(x, z), 0.6, M.ground(*G(x, z)) + 1.1)
L.bunting([G(-32, -21.4), G(-20, -21.4), G(-8, -21.4), G(4, -21.4)], 3.4); L.banner(G(-24, -29.4), G(-14, -29.4), 2.0, 'SĀKAM RIPOT', 0.6, 0xfdf3ea, 0x8a3f86)
L.aframe(*G(4.6, -22.4), D, [('KAFIJA', 0.17, 0xffd9a0), ('PAR BRĪVU', 0.12, WHITE)])

# ---- something to eat at the mall's end
L.trailer(*G(-35.5, -14.5), D - 62, 'BURGERI', 0xf3b6a4, 0xfdf3ea, PINK); [L.picnic(*G(u, v), D + d) for u, v, d in ((-30.5, -18.2, 20), (-33.8, -21.6, 75))]; L.parasol(*G(-29.4, -21.5), 0xe58f9e); L.rubbish(*G(-37.6, -18.4))

# ---- the little cars' own circuit: a yellow hose laid on the tarmac, four of them on it
u0, v0 = -31.0, -39.0
for k in (0.0, 1.9): L.k.tube('paint', [(*L.S.uv(q), M.ground(*q) + 0.05) for q in (G(u0 + (5.8 - k) * math.cos(t) * (1 + 0.16 * math.cos(3 * t)), v0 + (3.9 - k * 0.8) * math.sin(t)) for t in (TAU * i / 40 for i in range(41)))], 0.06, 0xf2c53d, 5)
for t, c in ((0.5, PINK), (0.95, 0x3f8fd0), (2.9, AMBER), (4.3, 0x7a4fb0)): x, z = G(u0 + 4.9 * math.cos(t) * (1 + 0.16 * math.cos(3 * t)), v0 + 3.15 * math.sin(t)); toycar(L, x, z, D + math.degrees(t) + 92 + 14 * math.sin(3 * t), c)
L.gazebo(*G(u0 - 8.4, v0 + 0.5), D - 90, 2.6, 0xa9d5e6); T, y = table(L, *G(u0 - 7.4, v0 + 0.5), D - 90, 1.8, 0.6, 0xf5e3b8); toycar(L, *G(u0 - 7.4, v0 + 0.2), D - 90, LIME, y); L.aframe(*G(u0 - 6.2, v0 + 3.2), D, [('MAZIE', 0.2, 0xffd36b), ('1:5', 0.24, PINK)])

# ---- the cones' course beside it: out through them and back round the last
L.cones([G(-17 + i * 4.6, -36.5 + (0.0 if i % 2 else 0.5)) for i in range(8)] + g((-21.5, -33.4), (-21.5, -39.6), (19.5, -35.0), (19.5, -38.0), (17.6, -33.4), (17.6, -39.4)))
L.banner(G(-22.6, -40.6), G(-22.6, -32.4), 4.4, 'VEIKLĪBA', 0.6, 0xf9e2a8, 0x3f5f9c)
L.skid([G(-17 + i * 0.6, -36.4 + 2.0 * math.sin((i * 0.6 + 2.3) * math.pi / 4.6)) for i in range(56)], 0.2, 0.62)

# ---- the drift cars' camp outside the open side: a trailer with the spare one on it, wheels, a jack
q = L.flatbed(*G(46.0, 32.0), D - 90, 5.2); L.car(*G(46.0, 32.0), D, 'ae86 white', q); [heap(L, *G(43.4 + (i % 2) * 0.68, 35.0 + (i // 2) * 0.68), 4 - i % 2) for i in range(4)]; L.jack(*G(43.0, 31.5), D + 40); L.drums(*G(49.2, 33.0), D + 90, 2)
L.gazebo(*G(46.0, 9.0), D - 90, 3.0, 0x8fb7e0, 0x6f8fc0); L.engine(*G(45.4, 9.6), D + 200); T = L.T(*G(46, 9), D - 90); L.cabinet(T, -0.9, -1.0, L.gy(T)); L.wheel(T.small(), 1.0, -1.1, L.gy(T) + 0.31, turn=0.4)

weed(L); L.done()
