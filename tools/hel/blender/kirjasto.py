"""The National Library (C. L. Engel, 1840) across the street from the Cathedral: yellow walls behind Corinthian pillars, columns along its middle, a lantern of glass over
the round hall, the rotunda of 1906 behind. Heights off the laser scan, the outline off the map, the fronts off street photographs.
    <Blender python> tools/hel/blender/kirjasto.py"""
import math

from hel import GRANITE, M, WHITE, Kit, Site, dim, steps
from palace import palace, pillar, portico, storey

S = Site('kirjasto', (276.0, 9853.0), 13.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 0.0, f)
YEL, ROOF, EAVE, BASE, ENT = 0xecc983, 0x9aa7a0, 29.9, 15.6, 2.3
S.house(1239, 276, 9853, hide=True, r=60, reach=45)
F0 = storey(15.6, 15.7, 15.9); F1 = storey(16.1, 17.7, 21.3, 1.55, string=(0.3, 0.14), case=0.16, panes=(3, 5), depth=0.3); F2 = storey(22.7, 23.3, 25.5, 1.5, string=(0.36, 0.18), case=0.12, panes=(3, 3), depth=0.3); FL = [F0, F1, F2]
NO = {0: tuple(range(12))}; P = dict(skip=NO, pil='corinthian', pw=1.05, m=0.5)
# to the street: three bays, seven between eight columns, three bays
A, B = (293.05, 9876.75), (292.05, 9830.05); L = 46.7; s0, s1 = 12.6, 34.1
Q, at, n = palace(S, k, f, A, B, BASE, EAVE, YEL, [(0, s0, 0, 3, P), (s0, s1, 0.7, 7, dict(skip=NO, m=0.6)), (s1, L, 0, 3, P)], FL, seed=5, ent=ENT, out=0.8, roofed=ROOF, door=0x6b5a48, gran=GRANITE)
t = portico(S, k, f, at, n, s0, s1, 0.7, 2.3, BASE + 0.05, EAVE - ENT, 8, 0.6, gable=0, ent=ENT, roof=ROOF, inset=0.8, back=1.0, rail=False, out=0.8)
h = (s1 - s0) / 2; low = min(M.ground(*at(s, 3.4)) for s in (s0, 23, s1)); t.box('granite', -h, h, 0.4, 2.4, low - 0.6, BASE + 0.05, GRANITE, 'b'); steps(S, k, at(23.35 - 5.2, 2.4), at(23.35 + 5.2, 2.4), 1.9, low - 0.03, BASE + 0.05, dim(GRANITE, 1.05), rise=0.17)
t.box('wood', -1.0, 1.0, 0.72, 1.02, BASE, 20.4, 0x5f4c3a, 'b'); t.box('plaster', -1.45, 1.45, 0.72, 1.0, 20.4, 20.9, WHITE, ''); t.box('plaster', -h + 0.6, h - 0.6, -1.4, 1.3, EAVE, EAVE + 1.5, dim(YEL, 0.98), 'b'); t.box('plaster', -h + 0.4, h - 0.4, -1.5, 1.5, EAVE + 1.5, EAVE + 1.75, WHITE, '')
# its two ends, and the back beside the rotunda
C, D, E_ = (292.05, 9830.05), (262.4, 9830.65), (262.45, 9839.2); C2, D2, E2 = (263.2, 9877.3), (293.05, 9876.75), (263.05, 9868.9)
palace(S, k, f, C, D, BASE, EAVE, YEL, [(0, 29.6, 0, 7, P)], FL, seed=6, ent=ENT, out=0.8, roofed=ROOF); palace(S, k, f, C2, D2, BASE - 0.6, EAVE, YEL, [(0, 29.8, 0, 7, P)], FL, seed=7, ent=ENT, out=0.8, roofed=ROOF)
palace(S, k, f, D, E_, BASE, EAVE, YEL, [(0, 8.5, 0, 2, dict(skip=NO))], FL, seed=8, ent=ENT, out=0.5, roofed=ROOF); palace(S, k, f, E2, C2, BASE - 0.6, EAVE, YEL, [(0, 8.4, 0, 2, dict(skip=NO))], FL, seed=9, ent=ENT, out=0.5, roofed=ROOF)
# (the corners: a white pillar round each, on its own granite)
for x, z, sx, sz in ((*A, 1, 1), (*B, 1, -1), (*D, -1, -1), (*C2, -1, 1)):
    u, v = x - S.o[0], z - S.o[1]; q = lambda a, w: tuple(sorted((a - w * 0.62, a + w * 0.2))); g = M.ground(x + sx, z + sz)
    T.box('plaster', *q(u, sx), *q(v, sz), BASE + 0.02, EAVE - ENT + 0.02, WHITE, 'bt'); q = lambda a, w: tuple(sorted((a - w * 0.7, a + w * 0.28))); T.box('granite', *q(u, sx), *q(v, sz), g - 0.7, BASE + 0.03, dim(GRANITE, 0.96), 'b')
# the rotunda: a half round of tall windows under a low roof
c = (263.2 - S.o[0], 9853.8 - S.o[1]); R, N = 14.9, 18; TOPR = 29.3
for i in range(N):
    a, b = (math.radians(90 + 180 * (i + e) / N) for e in (0, 1)); p, q = ((c[0] + R * math.cos(w), c[1] + R * math.sin(w)) for w in (a, b)); g = min(M.ground(S.o[0] + w[0], S.o[1] + w[1]) for w in (p, q)); W = T.front(q, p, TOPR, g - 0.7, YEL, proud=0.0, yg=lambda s, g=g: g, foot=0.9, seed=40 + i)
    W.zone(g - 1, 15.4, GRANITE, 'ashlar'); W.win(W.L / 2, 1.35, 17.4, 20.8, panes=(2, 4), depth=0.3, frame=0xf1eee6, sill=WHITE, case=0.12, cc=WHITE); W.win(W.L / 2, 1.35, 22.6, 26.0, panes=(2, 4), depth=0.3, frame=0xf1eee6, sill=WHITE, head='round', rise=0.67)
    W.mould(0, W.L, 21.6, [(0.0, 0), (0.1, 0.06), (0.16, 0.24), (0.0, 0.32)], WHITE); W.mould(0, W.L, TOPR - 1.1, [(0.0, 0), (0.12, 0.1), (0.2, 0.5), (0.6, 0.8), (0.6, 1.1), (0.0, 1.15)], WHITE); W.done(ends='')
T.lathe('plaster', *c, [(R + 0.55, TOPR + 0.05), (9.5, 30.9), (4.6, 33.4), (0.02, 33.5)], ROOF, 36, False); T.lathe('glass', *c, [(4.4, 33.45), (3.0, 34.4), (0.02, 35.0)], 0x8fa6ae, 18, False)
# the roof: four slopes of tin to the round hall's drum and its lantern
r0 = [(262.4, 9830.6), (292.1, 9830.0), (293.1, 9876.8), (263.2, 9877.3)]; r1 = [(272.5, 9841.5), (280.5, 9841.3), (280.8, 9866.0), (272.8, 9866.2)]; X = lambda p: (p[0] - S.o[0], p[1] - S.o[1])
for i in range(4):
    a, b, u, v = r0[i], r0[(i + 1) % 4], r1[i], r1[(i + 1) % 4]; o = [(0, -1), (1, 0), (0, 1), (-1, 0)][i]; m = max(2, round(math.dist(a, b) / 7)); mix = lambda p, q, w: (p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w); run = 11 if i % 2 == 0 else 11.5
    for j in range(m):
        for e in range(2):
            z = lambda w, h_: (*X(mix(mix(a, b, w), mix(u, v, w), h_)), EAVE + 0.2 + 2.7 * h_); T.face('plaster', [z(j / m, e / 2), z((j + 1) / m, e / 2), z((j + 1) / m, e / 2 + 0.5), z(j / m, e / 2 + 0.5)], dim(ROOF, 0.96 + 0.07 * ((j * 3 + e * 5) % 4) / 3), (o[0] * 2.7, o[1] * 2.7, run))
T.face('plaster', [(*X(p), EAVE + 2.9) for p in r1], ROOF, (0, 0, 1))
d = X((276.4, 9852.2)); T.lathe('plaster', *d, [(6.4, 32.4), (6.4, 36.6), (6.9, 36.8), (6.9, 37.2), (6.0, 37.3)], YEL, 28, False); T.lathe('glass', *d, [(6.2, 37.2), (3.6, 38.9), (0.02, 40.0)], 0x9db4ba, 20, False)
for i in range(14):
    a = 2 * math.pi * i / 14; c_, s_ = math.cos(a), math.sin(a); w = lambda x, o, y: (d[0] + c_ * (6.33 + o) - s_ * x, d[1] + s_ * (6.33 + o) + c_ * x, y); T.face('glass', [w(-0.75, 0.05, 33.4), w(0.75, 0.05, 33.4), w(0.75, 0.05, 35.9), w(-0.75, 0.05, 35.9)], 0x55636d, (c_, s_, 0)); T.bar('paint', (d[0] + 6.2 * c_, d[1] + 6.2 * s_, 37.25), (d[0] + 0.1 * c_, d[1] + 0.1 * s_, 40.05), 0.09, 0.08, WHITE)
ring = [D, C, (292.4, 9842.6), (295.4, 9842.6), (295.8, 9864.1), (293.0, 9864.1), D2, C2, E2, *[(263.2 + R * math.cos(math.radians(w)), 9853.8 + R * math.sin(math.radians(w))) for w in range(90, 271, 20)], E_, D]
S.wall(*ring, top=26.0, both=True); S.clear(*[p for q in ring[:-1] for p in [q]])
k.shade(2.0, 26, 0.7, others=[f]); f.shade(0.7, 14, 0.6, others=[k])
S.save({'main': k, 'fine': f})
