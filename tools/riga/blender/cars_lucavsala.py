"""The end of Lucavsalas iela, where the island's bus turns (24 Dec 2026). The road stops being a street here among meadows, no house is near, and what is told of it is of the spring of 2026:
at night cars slid round on it without anybody's leave until their tyres smoked, and people came to look on; the island's own field for concerts lies just north.
It stands as on the morning after such a night: rings burnt into the tarmac where the bus goes round, one over another, heaps of worn tyres in the grass, three of the cars at the
edge with wheels and jacks about them, two trailers they came on, a light mast with its generator, crowd barriers along the other side with chairs and cool boxes behind them, a container
in the grass painted by whoever came, blocks of concrete somebody has begun to set out so that it ends.
Made up: every word, which cars, the container, the mast. The road itself is left free from edge to edge but for the cars at its kerb.
    <Blender python> tools/riga/blender/cars_lucavsala.py"""
from carkit import *

L = Life('cars_lucavsala', (1108.0, 2768.0), 'riga'); R = L.r; G = grid(L, 1105.0, 2765.5, 50.0); D = G.deg          # (u along the road to its end at the junction, v to the meadow in the west)
g = lambda *p: [G(*q) for q in p]

# ---- what the tyres left: the big ring where the bus turns, others down the road, the ways between them
for u, v, r, n, s, k in ((19, 0.5, 6.2, 2.6, 0.3, 0.34), (20, -0.6, 4.6, 2.2, 2.1, 0.4), (18, 1.6, 7.2, 1.4, 4.0, 0.46), (3, 0.4, 3.0, 2.4, 1.0, 0.4), (-20, 0.3, 2.9, 1.8, 2.6, 0.44), (31, -5.0, 4.4, 1.7, 5.1, 0.42), (-38, 0.0, 3.0, 1.4, 0.4, 0.5)): L.donut(*G(u, v), r, n, s, dark=k)
for k in (0.0, 1.4): L.skid([G(-34 + i * 1.1, (1.8 + k * 0.3) * math.sin((i * 1.1) / 7.2) + k - 0.7) for i in range(42)], 0.22, 0.4)          # (from one edge to the other all the way down)
L.burn(G(-46, -1.4), G(-31, -1.8), 0.5); L.burn(G(12, -2.0), G(-6, -2.6), -0.6, dark=0.46); L.burn(G(44, -11), G(27, -2), 1.6)
bigword(L, *G(-28.5, 0.2), D - 90, 'LĒNĀM', 1.7, 0xe88fb0, 0.4)                      # ('slowly', as a joke, for whoever comes in from the street)

# ---- the cars at the edge, their wheels, their trailers
for u, c, n in ((-9.5, 'e30 #55585e', None), (-15.6, 'e36d #ef5a1e', VIOLET), (8.6, 'volvo240 white', PINK)): L.car(*G(u, 3.9), D + (90 if u > 0 else -90) + R.uniform(-4, 4), c, neon=n)
L.jack(*G(-12.5, 3.2), D + 20); L.car(*G(-3.4, 6.2), D - 58, 'w201 ~8f979c'); [heap(L, *G(-12.6 + i * 0.72, 5.5), 3 - i % 2, top=(None, 0xf0c23e)[i % 2]) for i in range(2)]; T = L.T(*G(-6.6, 5.6), D); [L.wheel(T.small(), 0.75 * i, 0.1 * (i % 2), L.gy(T) + 0.31, turn=i) for i in range(2)]
q = L.flatbed(*G(-24.0, 6.4), D + 180, 5.2); L.car(*G(-24.0, 6.4), D + 90, 's14d #f3f1ec', q); L.flatbed(*G(-33.0, 6.5), D + 183, 4.8, 0x9fb4c4); T = L.T(*G(-33.0, 6.5), D); [L.wheel(T.small(), -1.4 + 0.7 * i, 0.8, L.gy(T) + 0.92, turn=i, spokes=(5, 6, 4)[i % 3]) for i in range(4)]
L.car(*G(-40.4, 4.4), D - 90, 'hiace white'); L.drums(*G(-1.0, 8.2), D + 15, 2); L.engine(*G(-19.0, 6.6), D + 160)

# ---- worn tyres in heaps on the meadow's edge
for u, v, n, s in ((1.8, 7.6, 14, 1.35), (4.8, 8.2, 11, 1.15), (3.2, 9.8, 9, 1.0), (10.4, 9.6, 8, 0.95)): loose(L, *G(u, v), n, spread=s)
for u, v, n, c in ((0.0, 6.6, 4, PINK), (6.9, 6.9, 5, None), (7.6, 7.5, 3, CYAN)): heap(L, *G(u, v), n, top=c)

# ---- the lookers-on's side: barriers, what they left behind them, the mast, its generator, the loudspeakers
crowd(L, G(-22, -5.9), G(9.4, -5.9)); L.banner(G(-0.4, -6.0), G(5.4, -6.0), 1.05, 'DŪMI UN GUMIJA', 0.34, 0x7a3f86, 0xfdf3ea, posts=False, sag=0.0)
L.flood(*G(-1.5, -7.6), D, 8.4, 3, 0xfff0d2, 9.5, 0.045); generator(L, *G(-3.4, -7.9), D + 12); L.speakers(*G(-20.2, -7.0), D, 2); L.speakers(*G(6.0, -7.0), D, 2, 0x4a3f78)
for u, v, d, c in ((-14.6, -7.2, 8, 0x5f9ea8), (-13.7, -7.4, -10, 0xe58f9e), (-6.6, -7.2, 14, 0xd9a24a), (2.6, -7.3, -12, 0x8f7fc0), (3.5, -7.1, 6, 0x5f9ea8)): L.chair(*G(u, v), D + d, c)
L.cooler(*G(-12.7, -7.3), D + 8); L.cooler(*G(1.6, -7.2), D - 12, 0xd9584f); L.boombox(*G(-15.6, -7.1), D + 10); L.reel(*G(-9.4, -7.5), 0.45, 0.5); L.rubbish(*G(8.4, -7.3)); L.rubbish(*G(-23.2, -6.9), 0xd98a5a)
L.barrel(*G(-10.6, -13.6)); L.barrel(*G(9.4, -13.4), 0x6f7a72); [L.pallets(*G(u, v), D + d, n, cushion=c) for u, v, d, n, c in ((-12.4, -14.8, 25, 3, 0xe58f9e), (-8.8, -15.0, -20, 3, 0x5f9ea8), (11.2, -14.6, -35, 2, 0xd9a24a))]
L.box(*G(-17.0, -12.75), D - 8, 0x7d62b8, words='sala', neon=PINK); T = L.T(*G(-17.0, -12.75), D - 8); L.neon(T, 0, 1.3, L.gy(T) + 2.78, 'SLĪDE', 0.62, CYAN, halo=0.14); [L.tube(T, [(e, 1.27, L.gy(T) + 2.6), (e, 1.27, L.gy(T) + 2.8)], CYAN) for e in (-0.9, 0.9)]
L.car(*G(-2.2, -14.4), D - 101, 'audi200 ~7d1f2a'); L.car(*G(3.6, -15.2), D + 82, 'lada #d9d2b8')          # (clear of the way behind them)

L.car(*G(14.6, 5.0), D + 58, 'e30 #f2c53d', neon=AMBER)          # (one still at it, halfway round the big ring)
L.car(1131.8, 2773.0, D - 94, 'raf977 #5d8a78'); L.car(*G(-47.6, 4.7), D - 93, 'saab900 #14233f')

# ---- blocks of concrete by the junction, set out so far on the grass alone
for u, v, d, w, c in ((12.4, 11.2, -28, 'STOP', PINK), (15.1, 12.5, -20, 'NĒ', CYAN), (18.0, 13.3, -12, 'JĀ', AMBER)): block(L, *G(u, v), D + d, w, ink=dim(c, 0.8))
L.cones(g((27.0, 9.0), (24.6, 9.8), (10.6, -6.4), (12.0, -5.6), (-24.0, -5.6), (-25.4, -5.0)))

weed(L); L.done()
