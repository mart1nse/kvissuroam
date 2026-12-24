"""The Ateneum on Kaivokatu, across Rautatientori (Theodor Höijer, 1887): its long north front with the corner pavilions, the round arches in rows on brick, the
middle with its red granite columns, three busts, pairs of women in stone beside the great window and the gable; its two side streets. Outline off the map, heights
off the laser scan (foot 2.2 m, the wings' cornice 21.9, the ridge 25.7), the rest off street photographs.
    <Blender python> tools/hel/blender/ateneum.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import IRON, Kit, M, Site, dim, steps  # noqa: E402
from palace import palace, storey  # noqa: E402
from parts import hold  # noqa: E402
from street import near as twin, sign  # noqa: E402

S = Site('ateneum', (-74.5, 9866.0), 3.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, S.o, 0.0, f); F = T.small()
STONE, TRIM, BRICK, BROWN, FOOT, RED, ROOF, FRAME, DOOR = 0xd9c69c, 0xe2d2ab, 0xa8705a, 0x8a5a4c, 0x9b8f82, 0x7a5350, 0x474a4e, 0x5c4335, 0x5d3b2a
BASE, EAVE, P0 = 3.35, 21.9, 0.3
A, B = (-35.7, 9852.5), (-113.0, 9854.0); C0, C1, PC = 32.1, 45.0, 2.5
F0 = storey(BASE, 4.75, 8.0, 1.7, arch=True, rise=0.42, stone=True, case=0.0, panes=(2, 3), depth=0.34)
F1 = storey(9.5, 10.75, 14.0, 1.5, arch=True, case=0.26, string=(0.55, 0.34), apron=TRIM, field=[(13.0, 14.75, BRICK)], cp=0.1)
F2 = storey(15.75, 16.75, 19.4, 1.45, arch=True, case=0.24, string=(0.42, 0.24), apron=BRICK, field=[(18.45, 19.95, BRICK)], cp=0.1)
FL = [F0, F1, F2]; PAV = dict(m=1.5, w={0: 1.75, 1: 1.85, 2: 1.8}, quoins=True); ONE = dict(m=0.5, w={1: 1.75, 2: 1.7})
O = dict(gran=FOOT, trim=TRIM, roofed=ROOF, frame=FRAME, ent=1.75, out=0.75, sill=TRIM, door=DOOR)
T0, at, n = palace(S, k, f, A, B, BASE, EAVE, STONE, [(0, 8.4, 0.5, 1, dict(PAV, doors={0: ('arc', 1.75, 8.1, 3.0)})), (8.4, 28.2, 0.0, 6), (28.2, C0, 1.5, 1, ONE), (C1, 48.9, 1.5, 1, ONE), (48.9, 68.7, 0.0, 6), (68.7, 77.3, 0.5, 1, dict(PAV, doors={0: ('arc', 1.75, 8.1, 3.0)}))], FL, seed=3, pipes=(8.7, 27.9, 49.2, 68.4), **O)
SIDE = dict(O); FS = [F0, dict(F1, field=()), dict(F2, field=())]
_, aw, _n = palace(S, k, f, (-112.9, 9853.4), (-111.1, 9903.5), BASE, EAVE, STONE, [(0, 8.4, 0.35, 2, dict(quoins=True)), (8.4, 41.6, 0.0, 10), (41.6, 50.1, 0.35, 2, dict(quoins=True))], FS, seed=5, pipes=(8.7, 41.3), **SIDE)
palace(S, k, f, (-34.8, 9902.1), (-35.6, 9852.0), BASE, EAVE, STONE, [(0, 8.4, 0.35, 2, dict(quoins=True)), (8.4, 41.7, 0.0, 10), (41.7, 50.1, 0.35, 2, dict(quoins=True))], FS, seed=7, pipes=(8.7, 41.4), **SIDE)
for x0, z0, x1, z1 in ((-63.9, 9851.4, -67.8, 9851.4), (-67.8, 9851.0, -80.7, 9851.0), (-80.7, 9851.6, -84.4, 9851.6)): S.off((x0, z0), (x1, z1), 22.4)       # (the map's middle stands out from that line)
E0 = {i: P0 + p for i, p in ((0, 0.5), (1, 0.0), (2, 1.5), (3, 1.5), (4, 0.0), (5, 0.5))}; SECS = [(0, 8.4), (8.4, 28.2), (28.2, C0), (C1, 48.9), (48.9, 68.7), (68.7, 77.3)]


# ---- between the storeys: ribs and roses in brown under the first floor, small columns between the arches, blocks and brick under the eave
def dress(Q, L, xs, big=False):
    q = twin(F, Q); m = max(2, round(L / 0.72)); w = L / m
    for i in range(m):
        s = w * (i + 0.5)
        if i % 2: q.box('plaster', s - 0.2, s + 0.2, 0, 0.05, 8.55, 9.0, BROWN, 'b')
        else: q.box('plaster', s - 0.13, s + 0.13, 0, 0.07, 8.62, 8.93, dim(BROWN, 1.1), 'b')
    m = max(2, round(L / 1.1)); w = L / m
    for i in range(m): q.box('plaster', w * i + 0.18, w * (i + 1) - 0.18, 0, 0.04, EAVE - 1.18, EAVE - 0.78, BRICK, 'b')
    for s in xs:
        for y0, y1, r in ((10.75, 13.1, 0.15), (16.75, 18.5, 0.13)):
            Q.box('plaster', s - r, s + r, 0, 0.2, y0, y1 - 0.24, TRIM, 'bt'); q.box('plaster', s - r - 0.09, s + r + 0.09, 0, 0.3, y1 - 0.24, y1 + 0.02, TRIM, 'b'); q.box('plaster', s - r - 0.07, s + r + 0.07, 0, 0.27, y0 - 0.05, y0 + 0.2, TRIM, 'b')


for Q, (s0, s1) in zip(T0.fronts, SECS):
    W = s1 - s0; bays = 6 if W > 15 else 1; dress(Q, W, [W * i / 6 for i in range(1, 6)] + [0.24, W - 0.24] if bays == 6 else [W / 2 - 1.5, W / 2 + 1.5] if W > 6 else [0.3, W - 0.3])
    if 6 < W < 15:                                                                  # (a corner pavilion: brown fields beside its windows)
        for y0, y1 in ((10.6, 14.9), (16.7, 19.9)):
            for g in (-1, 1): Q.box('plaster', W / 2 + g * 2.45 - 0.36, W / 2 + g * 2.45 + 0.36, 0, 0.03, y0, y1, BRICK, 'b')


# ---- a gable on a front: its field with a relief, its round stone on top, the roof behind it
def crown(s, half, e, y0, h, back, relief=0, ball=0.5):
    deg = math.degrees(math.atan2(-n[0], n[1])); t = S.turn(k, at(s, 0), deg, f); t.gable(-half, half, e, y0, y0 + h, TRIM, p=0.7, t=0.5, back=0.3, field=BRICK if relief else STONE, roof=ROOF)
    for g in (-1, 1): t.face('metal', [(0, -back, y0 + h + 0.42), (0, e + 0.2, y0 + h + 0.42), (g * (half + 0.7), e + 0.2, y0 + 0.22), (g * (half + 0.7), -back, y0 + 0.22)], ROOF, (g * h, 0, half)); t.face('plaster', [(g * half, -back, y0 - 0.3), (g * half, e, y0 - 0.3), (g * half, e, y0 + 0.3), (g * half, -back, y0 + 0.3)], STONE, (g, 0, 0))
    t.box('plaster', -ball * 0.8, ball * 0.8, e - 0.2, e + 0.6, y0 + h + 0.3, y0 + h + 0.75, TRIM, 'b'); t.lathe('plaster', 0, e + 0.2, [(ball * 0.5, y0 + h + 0.7), (ball, y0 + h + 0.7 + ball * 0.8), (ball * 0.75, y0 + h + 0.7 + ball * 1.5), (0, y0 + h + 0.7 + ball * 1.8)], TRIM, 12)
    for i in range(relief): u = (i - (relief - 1) / 2) * half * 1.5 / relief; H = (h - 0.75) * (1 - abs(u) / half) * 0.95; t.small().figure(u, e + 0.03, y0 + 0.16, max(0.6, H), TRIM, seed=i)
    return t


crown(4.2, 4.0, P0 + 0.55, EAVE, 1.35, 5.0, ball=0.42); crown(73.0, 4.1, P0 + 0.55, EAVE, 1.35, 5.0, ball=0.42)
t = crown((C0 + C1) / 2, 6.45, P0 + PC, 22.35, 3.0, 9.0, relief=9, ball=0.62); H = P0 + PC
for g in (-1, 1): t.box('plaster', g * 6.75 - 0.35, g * 6.75 + 0.35, H - 0.1, H + 0.6, 22.6, 23.3, TRIM, 'b'); t.lathe('plaster', g * 6.75, H + 0.25, [(0.18, 23.3), (0.36, 23.65), (0.12, 24.2), (0, 24.5)], TRIM, 8)
t.tube('metal', [(0, H - 1.2, 25.4), (0, H - 1.2, 34.5)], 0.09, 0xe9e7e0, 6)

# ---- the middle
L = C1 - C0; X = L / 2; yg = lambda s: M.ground(*at(C0 + s, H + 3.2)); g0 = yg(X); Q = T.front(S.uv(at(C0)), S.uv(at(C1)), 20.5, g0 - 0.8, STONE, part='plaster', proud=H, yg=yg, foot=0.9, seed=11); q = twin(F, Q); FLOOR = 3.55; N = Q.dirs()[0]
Q.zone(g0 - 1, BASE, FOOT, 'ashlar'); Q.zone(BASE, 9.0, STONE, 'ashlar'); Q.mould(0, L, BASE, [(0.0, -0.14), (0.1, -0.1), (0.1, 0.02), (0.0, 0.1)], dim(FOOT, 1.05), 'stone')
Q.cut(X, 6.4, FLOOR, 8.35, depth=1.5, reveal=TRIM)                                    # (the porch: two red columns, two at its sides, three doors with their lights)
Q.quad('plaster', [(X - 3.2, -1.5, FLOOR), (X + 3.2, -1.5, FLOOR), (X + 3.2, -1.5, 8.35), (X - 3.2, -1.5, 8.35)], dim(TRIM, 0.86), N)
for i in (-1, 0, 1):
    s = X + 2.12 * i; Q.box('wood', s - 0.82, s + 0.82, -1.5, -1.42, FLOOR, 6.75, DOOR, 'b'); Q.quad('glass', [(s - 0.76, -1.44, 7.0), (s + 0.76, -1.44, 7.0), (s + 0.76, -1.44, 8.0), (s - 0.76, -1.44, 8.0)], 0x5d6470, N); Q.box('plaster', s - 0.95, s + 0.95, -1.5, -1.36, 6.75, 7.0, TRIM, 'b')
    for g in (-1, 1): Q.quad('glass', [(s + g * 0.4 - 0.26, -1.4, 4.9), (s + g * 0.4 + 0.26, -1.4, 4.9), (s + g * 0.4 + 0.26, -1.4, 6.3), (s + g * 0.4 - 0.26, -1.4, 6.3)], 0x6b665f, N); q.box('wood', s + g * 0.4 - 0.27, s + g * 0.4 + 0.27, -1.43, -1.38, 3.85, 4.6, dim(DOOR, 1.25), 'b')
    q.box('wood', s - 0.02, s + 0.02, -1.42, -1.37, FLOOR, 6.75, dim(DOOR, 0.6), 'b'); q.box('lamp', s - 0.08, s + 0.08, -0.8, -0.64, 7.95, 8.3, 0xffd9a0, '', True)
for g in (-1, 1): u, v = S.uv(at(C0 + X + g * 1.08, H - 0.35)); T.column(u, v, FLOOR, 8.35, 0.34, RED, 'doric', 14, 'stone'); Q.box('stone', X + g * 2.98 - 0.24, X + g * 2.98 + 0.24, -0.6, 0.06, FLOOR, 8.35, RED, 'bt')
wins = [(X + 2.12 * i) for i in (-1, 0, 1)]
for s in wins: Q.win(s, 1.35, 10.35, 12.35, panes=(2, 2), frame=FRAME, depth=0.3, case=0.0, sill=TRIM)
Q.win(X, 6.0, 16.45, 20.0, panes=(8, 3), head='seg', rise=0.95, frame=0x4c4540, depth=0.45, case=0.34, cc=TRIM, cp=0.14, sill=TRIM, bar=0.07, mull=0.07, curtain=False)
Q.zone(9.6, 15.2, dim(STONE, 1.02), 'plaster', X - 3.3, X + 3.3)
Q.done(ends='lr', cap=False)
Q.mould(0, L, 9.0, [(0.0, 0), (0.12, 0.05), (0.16, 0.3), (0.42, 0.38), (0.42, 0.55), (0.0, 0.62)], TRIM); Q.mould(0, L, 15.3, [(0.0, 0), (0.1, 0.05), (0.14, 0.25), (0.34, 0.32), (0.34, 0.48), (0.0, 0.55)], TRIM)
m = 18
for i in range(m): s = L * (i + 0.5) / m; q.box('plaster', s - (0.2 if i % 2 else 0.13), s + (0.2 if i % 2 else 0.13), 0, 0.06, 8.5, 8.95, BROWN, 'b')
for s in (X - 3.18, X - 1.06, X + 1.06, X + 3.18): Q.box('plaster', s - 0.17, s + 0.17, 0, 0.08, 9.65, 15.25, BRICK, 'bt'); [q.box('plaster', s - 0.1, s + 0.1, 0.08, 0.14, 9.9 + 0.62 * i, 10.3 + 0.62 * i, dim(BROWN, 1.05 if i % 2 else 0.9), 'b') for i in range(9)]
for i, s in enumerate(wins):                                                       # (over each window a round hollow with a painter's or a builder's head in it)
    for g in (-1, 1): c = S.uv(at(C0 + s + g * 0.82, H + 0.1)); F.lathe('plaster', *c, [(0.11, 10.3), (0.1, 12.2), (0.17, 12.4)], TRIM, 8)
    Q.box('plaster', s - 0.9, s + 0.9, 0, 0.24, 12.42, 12.72, TRIM, 'b'); R = lambda a, r, o: (s + r * math.cos(a), o, 13.9 + r * math.sin(a)); K = 20
    for j in range(K):
        a, b = 2 * math.pi * j / K, 2 * math.pi * (j + 1) / K; Q.quad('plaster', [R(a, 0.0, 0.03), R(a, 0.72, 0.03), R(b, 0.72, 0.03)], dim(BROWN, 0.62), N); Q.quad('plaster', [R(a, 0.72, 0.17), R(a, 0.92, 0.14), R(b, 0.92, 0.14), R(b, 0.72, 0.17)], TRIM, N); q.quad('plaster', [R(a, 0.92, 0.0), R(a, 0.92, 0.14), R(b, 0.92, 0.14), R(b, 0.92, 0.0)], TRIM, (0, 0, 1 if math.sin(a) >= 0 else -1)); q.quad('plaster', [R(a, 0.72, 0.03), R(a, 0.72, 0.17), R(b, 0.72, 0.17), R(b, 0.72, 0.03)], dim(TRIM, 0.8), (0, 0, -1 if math.sin(a) >= 0 else 1))
    u, v = S.uv(at(C0 + s, H + 0.2)); T.lathe('plaster', u, v, [(0.16, 13.02), (0.3, 13.14), (0.34, 13.36), (0.12, 13.56), (0.13, 13.66), (0.22, 13.86), (0.21, 14.1), (0.12, 14.3), (0, 14.36)], 0xe9dfc8, 10); q.box('plaster', s - 0.42, s + 0.42, 0.05, 0.38, 12.8, 13.05, 0xc9a24a, '')
for g in (-1, 1):                                                                  # (the pairs of women on their pedestals, and what they carry)
    c = X + g * 4.85; Q.box('plaster', c - 1.35, c + 1.35, 0, 0.75, 15.85, 16.6, TRIM, 'b'); Q.box('plaster', c - 1.45, c + 1.45, 0, 0.85, 16.5, 16.68, TRIM, ''); Q.box('plaster', c - 1.4, c + 1.4, 0, 0.8, 19.75, 20.3, TRIM, ''); Q.box('plaster', c - 1.25, c + 1.25, 0, 0.05, 16.68, 19.75, BRICK, 'bt')
    for e in (-0.68, 0.68): u, v = S.uv(at(C0 + c + e, H + 0.42)); T.figure(u, v, 16.68, 2.75, 0xe9e2d0, turn=180 + 8 * e, seed=int(e > 0) + 2 * (g > 0)); Q.box('plaster', c + e - 0.32, c + e + 0.32, 0.1, 0.74, 19.4, 19.76, TRIM, '')
path = [S.uv(at(C0, H - 1.6)), S.uv(at(C0, H + 0.12)), S.uv(at(C1, H + 0.12)), S.uv(at(C1, H - 1.6))]
T.entablature(path[::-1] if False else path, 20.3, 22.4, TRIM, p=0.75, closed=False, frieze=BRICK)
T.box('plaster', *(lambda a, b: (min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])))(S.uv(at(C0, H + 0.1)), S.uv(at(C1, H - 1.6))), 20.2, 22.35, STONE, 'b')
for i in (-1, 0, 1): s = X + 2.12 * i; q.tube('metal', [q.P(s, 0.3, 9.7), q.P(s, 2.6, 14.6)], 0.045, 0xe4e4e2, 6) if hasattr(q, 'tube') else F.tube('metal', [(*S.uv(at(C0 + s, H + 0.35)), 9.65), (*S.uv(at(C0 + s, H + 2.5)), 14.7)], 0.05, 0xe4e4e2, 6)
# its steps of granite down to the street
c0, c1 = at(C0 + X - 3.6, H + 0.02), at(C0 + X + 3.6, H + 0.02); steps(S, k, c0, c1, 2.7, g0, FLOOR, 0xa39489, crest=0.0)
# a board with the shows of the day beside them
u, v = S.uv(at(C1 + 0.4, H + 1.6)); gb = M.ground(*at(C1 + 0.4, H + 1.6)); T.box('paint', u - 0.55, u + 0.55, v - 0.12, v + 0.12, gb - 0.2, gb + 2.6, 0x2b2c30, 'b'); T.box('lamp', u - 0.47, u + 0.47, v - 0.14, v - 0.12, gb + 0.95, gb + 2.48, 0x7f9bd6, 's', True); S.post(*at(C1 + 0.4, H + 1.6), 0.5, gb + 2.6)


# ---- the big cloths on the wings, each a painting's corner and the museum's name (no real picture)
def cloth(s0, s1, y0, y1, sky, far, land, water, text, tone):
    o = P0 + 0.55; L_ = s1 - s0; hold(0.45); G = T.front(S.uv(at(s0)), S.uv(at(s1)), y1, y0, 0xffffff, proud=o); g = twin(F, G); w = L_ * 0.68; h = y1 - y0
    G.box('paint', 0, L_, -0.05, -0.01, y0, y1, dim(tone, 0.9), ''); Z = lambda u, v_: (w * u, 0.0, y0 + h * v_)
    G.quad('paint', [(0, 0, y0), (L_, 0, y0), (L_, 0, y1), (0, 0, y1)], tone, N); z = 0.004
    def patch(P, c): nonlocal z; z += 0.004; [G.quad('paint', [(w * a[0], z, y0 + h * a[1]) for a in (P[0], P[i], P[i + 1])], c, N) for i in range(1, len(P) - 1)]
    patch([(0, 0), (1, 0), (1, 1), (0, 1)], sky); patch([(0, 0.62), (1, 0.7), (1, 0.86), (0.72, 0.8), (0.4, 0.9), (0.2, 0.78), (0, 0.84)], dim(sky, 1.12)); patch([(0, 0), (1, 0), (1, 0.6), (0.8, 0.66), (0.55, 0.57), (0.3, 0.64), (0, 0.54)], far); patch([(0, 0), (1, 0), (1, 0.45), (0, 0.42)], water); patch([(0, 0), (0.62, 0), (0.4, 0.2), (0.16, 0.34), (0, 0.38)], land); patch([(0.7, 0), (1, 0), (1, 0.3), (0.86, 0.22)], dim(land, 0.8))
    for i, x in enumerate((0.08, 0.13, 0.2)): patch([(x, 0.3), (x + 0.012, 0.3), (x + 0.01, 0.95 - 0.07 * i), (x + 0.002, 0.95 - 0.07 * i)], 0x5d4a40); patch([(x - 0.05, 0.62), (x + 0.06, 0.58), (x + 0.05, 0.8), (x + 0.0, 0.92 - 0.07 * i), (x - 0.04, 0.78)], dim(land, 0.7 + 0.12 * i))
    hold(1.0); H_ = 0x4a4656 if sum((tone >> i) & 255 for i in (0, 8, 16)) > 380 else 0xf3efe6
    for i, line in enumerate(text): sign(g, w + (L_ - w) * 0.5, y1 - 1.3 - 0.75 * i, line, min(0.5, 4.2 / max(len(t_) for t_ in text)), H_, 0.012, part='paint', o=0.012)
    sign(g, w + (L_ - w) * 0.5, y0 + 0.5, 'ATENEUM', 0.34, H_, 0.012, part='paint', o=0.012)


cloth(12.0, 23.6, 11.3, 16.4, 0xc6d3e6, 0x9fb0c9, 0x8f9a63, 0xa9c4d6, ['VALO', 'LJUSET', 'LIGHT'], 0xe9e6de); cloth(53.4, 65.4, 11.3, 16.4, 0xe9c9b4, 0xb79bb4, 0x7c6f86, 0xd9b8b6, ['KESÄYÖ', 'SOMMARNATT', 'SUMMER NIGHT'], 0xb9c6e2)
k.shade(2.2, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
