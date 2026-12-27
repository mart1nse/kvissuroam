"""The Gunpowder Cellar on Toomemägi in Tartu (Püssirohukelder, Lossi 28), open to drive through: in from its yard by any of the three doorways in the great brick
front, round the floor under the vault and out by another (Martin, 27 Dec 2026, of five more of Tartu's sights: "Let's do them! Find inside pics too, use whatever
resource needed"). The hill over it stays the map's own: H.hill, src/world/tartu/hillhall.js.
Known: where the front stands, its two leaning buttresses and the hill round it (the Land Board's laser flight); the front with its doors, hood, canopy, fence and
wall ties, and the inside (photographs of the house itself, pyss.ee): one pointed brick vault along the front, 10 to 11 m high, timber galleries round all four
sides, the bar under the western one, the stair beside it, the stage by the wall in the hill, red floor tiles, lanterns on chains. Begun 1768, finished 1778.
Guessed: how thick the walls are, how long and wide the vault is, what the eastern end has under its gallery. The doorways are wider than in life, or no car would pass.
u: along the front from west to east; v: into the hill (under 0: the yard).
Run: /tmp/bv/bin/python tools/tartu/blender/pyssihall.py"""
from naves import *
from inside import jambs

parts.hold(0.45)
FL, GAL, TOPF, W = 14.4, 17.45, 27.5, 31.5                                  # (the floor, the galleries', the front's top and its length)
U0, U1, V0, V1, SPRING, RISE = 2.8, 28.2, 2.0, 14.6, 17.5, 7.2               # (the vault: its ends, the inner faces of its long walls, where it springs and how high it goes)
GU0, GU1, GV0, GV1 = 7.4, 24.4, 5.0, 11.3                                   # (the galleries' edges)
begin('pyssihall', (1203.5, 2959.5), (1235.0, 2956.98), [(U0, 0), (U1, 0), (U1, V1), (U0, V1)], FL, 24.2, 17.3, 24.6)
H.hill = dict(y=FL, lip=27.62, u0=3.2, u1=27.4, b0=-0.3, b1=W + 0.3, out=6.0, lean=[24.55, 4.7])
H.base = [([(U0, 0), (U1, 0), (U1, GV0), (U0, GV0)], FL, 17.3), ([(U0, GV1), (U1, GV1), (U1, V1), (U0, V1)], FL, 17.3), ([(U0, GV0), (GU0, GV0), (GU0, GV1), (U0, GV1)], FL, 17.3), ([(GU1, GV0), (U1, GV0), (U1, GV1), (GU1, GV1)], FL, 17.3), ([(U0, 0), (U1, 0), (U1, V1), (U0, V1)], FL, 23.6)]
DOORS = [door(n, (u, 0), w, 2.4, g=FL + 0.04) for n, u, w in (('the west doorway', 7.0, 3.2), ('the middle doorway', 15.9, 3.4), ('the east doorway', 24.5, 3.2))]
BRICK, PALEB, WORN, STONE, SHEET, TIMBER, IRON, SIGN = 0xcf7a4c, 0xe2b79c, 0xb9653f, 0xc9bba6, 0x55565c, 0x5b4b42, 0x3a3638, 0xe0c67e
RED, OLD, WOOD, RAILC, DARK, BLUE = 0xb0563f, 0xc07a56, 0x8a6446, 0xb98a5c, 0x4a382e, 0x3f5fae
s, fine, k = kit('shell'), kit('fine'), kit('in')
F = Line((0, 0), (W, 0), (0, -1))                                            # (the whole front; the plan's own line runs between the vault's ends)
shapes = [arch(d['line'].p(d['s'])[0], d['w'], FL, 16.35, 0.85, 10) for d in DOORS]


def noise(a, b, seed=0.0): return 0.5 + 0.25 * (math.sin(a * 0.9 + 1.7 * math.sin(b * 0.7 + seed) + seed) + math.sin(b * 1.3 + 2.1 * math.sin(a * 0.45 + seed * 2)))
def weather(u, v, y):
    """The front's brick: orange, darker where the water runs, pale with salt over its middle."""
    n, t = noise(u * 1.1, y * 1.6), (y - FL) / (TOPF - FL); c = mixed(BRICK, WORN, 0.45 * noise(u * 1.7, y * 0.9, 2.0)); return mixed(c, PALEB, max(0.0, min(0.85, (n - 0.5) * 2.4 * (1 - abs(t - 0.66) * 1.7) + (0.3 if t > 0.93 else 0))))


# ---------------------------------------------------------------- the front: brick on a stone foot, three doorways, two windows, the hoist's niche under its hood
niche, wl, wr = arch(16.7, 1.75, 18.75, 20.55, 0.75, 10), arch(24.6, 1.7, 18.0, 19.0, 0.4, 8), arch(6.4, 1.15, 17.9, 18.85, 0.35, 8)
wallf = unary_union([sheet(0, W, FL - 1.6, TOPF)]).difference(unary_union([*shapes, niche, wl, wr])); face(s, 'brick', F, wallf, 1.15, weather)
for q, w in ((niche, 0.34), (wl, 0.3), (wr, 0.26), *((q, 0.36) for q in shapes)):       # (a rim of bricks on end round each)
    b = q.bounds; r = q.buffer(w, join_style=1).intersection(sheet(0, W, b[1] + (b[3] - b[1]) * 0.62, 99)).difference(q); face(s, 'brick', F, r, 1.2, dim(BRICK, 0.9), 0.035)
for a, b in ((4.2, shapes[0].bounds[0]), (shapes[0].bounds[2], shapes[1].bounds[0]), (shapes[1].bounds[2], shapes[2].bounds[0]), (shapes[2].bounds[2], 26.5)): F.block(s, 'stone', a, b, 0, 0.09, FL - 0.3, FL + 0.38, STONE, 'ib')
F.block(s, 'stone', -0.1, W + 0.1, -0.9, 0.22, TOPF, TOPF + 0.24, STONE, ''); F.block(s, 'metal', -0.15, W + 0.15, -0.9, 0.34, TOPF + 0.24, TOPF + 0.3, SHEET, 'b')
F.block(s, 'stone', -0.05, W + 0.05, 0, 0.1, TOPF - 0.2, TOPF, dim(STONE, 0.9), 'it')
for x, e in ((0, (-1, 0)), (W, (1, 0))): l = Line((x, 0), (x, 4.2), e); face(s, 'brick', l, sheet(0, 4.2, FL + 2, TOPF), 1.4, weather); l.block(s, 'stone', 0.5, 4.2, -0.5, 0.05, TOPF, TOPF + 0.24, STONE, 'ib')      # (its two ends go on into the hill)
reveal(s, F, niche, 0, 0.9, 0xcfc4b4, 'plaster'); face(s, 'paint', F, niche, 1.0, 0x5f5752, -0.9); s.lathe('wood', *F.p(16.55, -0.42), [(0.27, 18.76), (0.36, 19.1), (0.36, 19.3), (0.27, 19.65), (0.0, 19.65)], WOOD, 12)      # (a barrel stands in the niche)
for y in (18.95, 19.45): s.lathe('metal', *F.p(16.55, -0.42), [(0.345, y - 0.03), (0.345, y + 0.03)], IRON, 12, cap=False)
for q, c in ((wl, 0x6b5a48), (wr, 0x5d5f63)):                                # (shutters, one of the left window's folded back against the wall)
    reveal(s, F, q, 0, 0.3, dim(BRICK, 0.85), 'brick'); face(s, 'wood', F, q, 2.0, c, -0.22); b = q.bounds
    for y in np.arange(b[1] + 0.12, b[3] - 0.1, 0.16): F.block(fine, 'wood', b[0] + 0.1, b[2] - 0.1, -0.22, -0.18, y, y + 0.05, dim(c, 0.72), 'iazb')
F.block(s, 'wood', 22.72, 23.7, 0.02, 0.08, 18.0, 19.35, 0x6e5f4c, 'i')
for r, (y, n, h) in enumerate(((25.2, 9, 0.9), (22.9, 9, 1.35), (21.3, 7, 1.0))):    # (the ends of the vault's ties)
    for i in range(n):
        x = 5.8 + (W - 11.2) * (i + (0.5 if r == 1 else 0.2)) / n
        if not (r == 2 and 14.4 < x < 19.2) and not (r == 1 and 15.3 < x < 18.1): F.block(fine, 'metal', x - 0.035, x + 0.035, 0, 0.07, y - h / 2, y + h / 2, IRON, 'i'); F.block(fine, 'metal', x - 0.06, x + 0.06, 0.06, 0.1, y - 0.06, y + 0.06, IRON, 'i')

# the little roof over the niche, on two beams, with its rope and lantern
hu, hy, hw, ho = 16.7, 21.75, 1.75, 1.9
for e in (-1, 1):
    a, b = (hu + e * (hw + 0.25), hy - 0.15), (hu, hy + 1.75); n = (e * 1.75, 1.75 * 1.05)
    for d, c, m in ((0.0, 0x4e4a49, 1), (-0.1, TIMBER, -1)): s.face('metal' if m > 0 else 'wood', [F.P(a[0], 0, a[1] + d), F.P(b[0], 0, b[1] + d), F.P(b[0], ho, b[1] + d), F.P(a[0], ho, a[1] + d)], c, (n[0] * m, 0, n[1] * m))
    s.bar('wood', F.P(a[0], ho, a[1] - 0.08), F.P(b[0], ho, b[1] - 0.08), 0.07, 0.2, TIMBER); F.block(s, 'wood', hu + e * 1.2 - 0.09, hu + e * 1.2 + 0.09, 0, ho - 0.1, hy - 0.05, hy + 0.17, TIMBER, 'i')
s.face('wood', [F.P(hu - hw, ho - 0.12, hy + 0.17), F.P(hu + hw, ho - 0.12, hy + 0.17), F.P(hu, ho - 0.12, hy + 1.65)], dim(TIMBER, 1.25), F.N); F.block(s, 'wood', hu - hw, hu + hw, ho - 0.3, ho - 0.1, hy, hy + 0.17, TIMBER, '')


def lamp(kk, p, y, size=0.2, lit_=True, part='metal'):
    """A lantern: a glass box between an iron foot and an iron hat, y its middle."""
    u, v = p; kk.box('lamp', u - size, u + size, v - size, v + size, y - size * 1.4, y + size * 1.2, 0xffe2ae, 'tb', lit_); kk.lathe(part, u, v, [(size * 1.75, y + size * 1.2), (size * 0.5, y + size * 2.1), (0.02, y + size * 2.2)], IRON, 4); kk.box(part, u - size * 1.2, u + size * 1.2, v - size * 1.2, v + size * 1.2, y - size * 1.65, y - size * 1.4, IRON)
    for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): kk.bar(part, (u + a * size, v + b * size, y - size * 1.5), (u + a * size, v + b * size, y + size * 1.3), 0.035, 0.035, IRON, 'az')


for x, y, o in ((18.7, 21.15, 1.55), (13.6, 18.35, 0.75), (19.6, 18.6, 0.75)):
    lamp(s, F.p(x, o), y); s.bar('metal', F.P(x, 0, y + 0.75), F.P(x, o, y + 0.75), 0.05, 0.05, IRON); s.bar('metal', F.P(x, o, y + 0.4), F.P(x, o, y + 0.75), 0.03, 0.03, IRON, 'az')
s.bar('metal', F.P(14.9, 1.2, 17.2), F.P(15.6, 1.2, 21.7), 0.025, 0.025, IRON, 'az')
board(s, F, 15.9, 17.42, 'PÜSSIROHUKELDER', 0.27, SIGN, 0x4a3a2c, 0.03, 0.2, 0.07, 'paint', lit=False, w=3.3, tall=0.46)

# the lean-to along the front's eastern half: seamed sheet on timber posts with braces
C0, C1, CO, CY = 17.95, 26.75, 4.3, 17.95
s.face('metal', [F.P(C0, 0, CY + 0.75), F.P(C1, 0, CY + 0.75), F.P(C1, CO + 0.3, CY - 0.1), F.P(C0, CO + 0.3, CY - 0.1)], SHEET, (0, -0.2, 1)); s.face('wood', [F.P(C0, 0, CY + 0.62), F.P(C1, 0, CY + 0.62), F.P(C1, CO + 0.3, CY - 0.2), F.P(C0, CO + 0.3, CY - 0.2)], TIMBER, (0, 0.2, -1))
F.block(s, 'metal', C0, C1, CO + 0.24, CO + 0.3, CY - 0.22, CY - 0.08, dim(SHEET, 0.8), 'i')
for x in np.arange(C0, C1 + 0.01, (C1 - C0) / 14): s.bar('metal', F.P(x, 0.02, CY + 0.77), F.P(x, CO + 0.3, CY - 0.08), 0.05, 0.07, dim(SHEET, 0.85), 'azb')
F.block(s, 'wood', C0 + 0.1, C1 - 0.1, CO - 0.45, CO - 0.23, CY - 0.45, CY - 0.17, TIMBER, '')
for x in (C0 + 0.4, 22.3, C1 - 0.35):
    F.block(s, 'wood', x - 0.12, x + 0.12, CO - 0.46, CO - 0.22, FL, CY - 0.45, TIMBER, 'b'); post(*F.p(x, CO - 0.34), 0.14, 0.14, CY - 0.3)
    s.bar('wood', F.P(x, CO - 0.34, CY - 0.3), F.P(x, 0, CY - 0.3), 0.16, 0.2, TIMBER)
    for e in (-1, 1):
        if C0 + 0.3 < x + e * 0.8 < C1 - 0.2: s.bar('wood', F.P(x, CO - 0.34, CY - 1.35), F.P(x + e * 0.85, CO - 0.34, CY - 0.4), 0.11, 0.14, TIMBER)
F.block(s, 'wood', 19.3, 20.7, 0.05, 0.16, FL + 0.95, FL + 2.45, SIGN, 'i'); F.block(s, 'paint', 19.42, 20.58, 0.16, 0.18, FL + 1.1, FL + 2.25, 0xf1ece0, 'i')      # (the board with what is on)
for i, c in enumerate((0xb0563f, 0x47536b, 0xd9b45c, 0x6f8a6a)): F.block(fine, 'paint', 19.52 + 0.27 * i, 19.74 + 0.27 * i, 0.18, 0.19, FL + 1.6 - 0.3 * (i % 2), FL + 2.1 - 0.3 * (i % 2), c, 'i')

# the two buttresses, brick under dark seamed sheet that leans from high up the wall to the yard
BY, BO = 24.55, 4.7
for u0, u1 in ((0.0, 4.2), (26.7, W)):
    s.face('metal', [F.P(u0 - 0.12, 0.03, BY + 0.06), F.P(u1 + 0.12, 0.03, BY + 0.06), F.P(u1 + 0.12, BO + 0.1, FL), F.P(u0 - 0.12, BO + 0.1, FL)], SHEET, (0, -0.9, 0.42))
    for i in range(1, 8): x = u0 + (u1 - u0) * i / 8; s.bar('metal', F.P(x, 0.08, BY + 0.06), F.P(x, BO + 0.15, FL), 0.05, 0.06, dim(SHEET, 0.85), 'azb')
    for x, e in ((u0, (-1, 0)), (u1, (1, 0))):
        l = Line((x, 0), (x, -BO), e); face(s, 'brick', l, Polygon([(0, FL - 0.4), (BO, FL - 0.4), (BO, FL), (0, BY)]), 1.3, lambda u, v, y: mixed(BRICK, WORN, 0.3 + 0.5 * noise(v * 1.5, y))); both((x, 0), (x, -BO + 0.4), e, 24.5)
        s.bar('metal', F.P(x + e[0] * 0.09, 0.05, BY), F.P(x + e[0] * 0.09, BO + 0.1, FL), 0.12, 0.14, dim(SHEET, 0.8))
    both((u0, -BO + 0.4), (u1, -BO + 0.4), (0, -1), 24.5)

# the wall of boulders that goes on from the eastern one along the drive, its sloping cap
WU, WV0, WV1 = 31.6, -4.4, -17.5; l = Line((WU, WV0), (WU, WV1), (-1, 0)); cap = lambda q: 19.6 - 3.9 * min(1.0, q / 9.5)
for out_, o in (((-1, 0), 0.0),):
    y = 13.6
    while y < 19.4:
        x = -0.2 * rnd.random(); h = 0.5 + 0.12 * rnd.random()
        while x < l.L:
            w = 0.55 + 0.45 * rnd.random(); a, b = max(0.0, x), min(l.L, x + w)
            if y < cap((a + b) / 2): c = (0xa58f88, 0x9a9695, 0xb39c90, 0x8c8a90, 0xb2a79a)[int(rnd.random() * 5)]; d = 0.05 + 0.1 * rnd.random(); l.block(s, 'stone', a + 0.03, b - 0.03, -0.3, d, y + 0.03, min(y + h - 0.02, cap(b) - 0.16), c, 'ib')
            x += w
        y += h
for a in np.arange(0, l.L - 0.01, l.L / 6): b = a + l.L / 6; l.block(s, 'stone', a, b, -0.8, 0.0, 13.4, min(cap(a), cap(b)) - 0.02, 0xb8ada0, 'b'); s.face('stone', [l.P(a, 0.28, cap(a)), l.P(b, 0.28, cap(b)), l.P(b, -0.95, cap(b)), l.P(a, -0.95, cap(a))], 0x8b8f86, (0, 0, 1)); s.face('stone', [l.P(a, 0.28, cap(a)), l.P(b, 0.28, cap(b)), l.P(b, 0.28, cap(b) - 0.14), l.P(a, 0.28, cap(a) - 0.14)], 0x777a74, l.N)
both((WU, WV0), (WU, WV1), (-1, 0), 19.0); wall((WU, WV1), (WU + 0.9, WV1), (0, -1), 16.5); l = Line((WU, WV1), (WU + 0.95, WV1), (0, -1)); l.block(s, 'stone', 0, l.L, -0.1, 0.02, 13.4, 15.68, 0xa58f88, 'ib')

# the iron fence on top, above the grass
q = Line((-0.4, 2.6), (W + 0.4, 2.6), (0, -1)); base = lambda x: max(27.6, 0.35 * land(x, 2.6) + 0.65 * 27.62)
for x in np.arange(0, q.L + 0.01, q.L / 12): q.block(s, 'metal', x - 0.04, x + 0.04, -0.04, 0.04, 27.3, base(x) + 1.15, IRON, 'b')
for x in np.arange(0, q.L - 0.1, q.L / 12):
    b = x + q.L / 12
    for h in (0.2, 1.05): s.bar('metal', q.P(x, 0, base(x) + h), q.P(b, 0, base(b) + h), 0.04, 0.05, IRON, 'az')
    for i in range(1, 16): c = x + (b - x) * i / 16; fine.bar('metal', q.P(c, 0, base(c) + 0.2), q.P(c, 0, base(c) + 1.1), 0.022, 0.022, IRON, 'azb')
both((-0.4, 2.6), (W + 0.4, 2.6), (0, -1), 29.0, 26.5)


# ---------------------------------------------------------------- the yard: the curved timber pergola with its tables, the round hut with a roof of old boards
def gy(u, v): return land(u, v) - 0.05
def walk(P, step):
    out, d = [], 0.0
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        while d < L: out.append((lerp(a, b, d / L), ((b[0] - a[0]) / L, (b[1] - a[1]) / L))); d += step
        d -= L
    return out
lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
P = [(4.2, -8.5), (5.2, -12.5), (7.0, -16.5), (10.2, -20.0), (14.2, -22.6), (19.0, -24.3)]; W_ = walk(P, 3.05); rows = [[], []]
for (u, v), d in W_:
    n = (-d[1], d[0])
    for j, e in enumerate((-1.45, 1.45)):
        p = (u + n[0] * e, v + n[1] * e); g = gy(*p); rows[j].append((p, d)); s.box('wood', p[0] - 0.09, p[0] + 0.09, p[1] - 0.09, p[1] + 0.09, g, 17.0, 0x7d7a76, 'b'); post(*p, 0.12, 0.12, 17.0)
        for f in (-1, 1): s.bar('wood', (p[0], p[1], 16.2), (p[0] + d[0] * 0.65 * f, p[1] + d[1] * 0.65 * f, 16.95), 0.08, 0.1, 0x7d7a76)
    a, b = (u - n[0] * 1.9, v - n[1] * 1.9), (u + n[0] * 1.9, v + n[1] * 1.9)
    for f in (-0.14, 0.14): s.bar('wood', (a[0] + d[0] * f, a[1] + d[1] * f, 17.24), (b[0] + d[0] * f, b[1] + d[1] * f, 17.24), 0.07, 0.18, 0x8a8681)
for R in rows:
    for (a, _), (b, _) in zip(R, R[1:]): s.bar('wood', (*a, 17.06), (*b, 17.06), 0.1, 0.2, 0x7d7a76)
for (a, d), (b, _) in zip(W_, W_[1:]):                                       # (a long table and two benches in each bay)
    m, g = lerp(a, b, 0.5), None; g = gy(*m) + 0.05; n = (-d[1], d[0]); l = Line((m[0] - d[0] * 0.95, m[1] - d[1] * 0.95), (m[0] + d[0] * 0.95, m[1] + d[1] * 0.95), n)
    l.block(fine, 'wood', 0, 1.9, -0.36, 0.36, g + 0.7, g + 0.76, 0xa58a68, ''); post(*m, 0.95, 0.75, g + 0.8, d)
    for x in (0.2, 1.6): l.block(fine, 'wood', x, x + 0.1, -0.3, 0.3, g, g + 0.7, 0x6d6157, 'tb')
    for e in (-0.72, 0.72): l.block(fine, 'wood', 0, 1.9, e - 0.14, e + 0.14, g + 0.4, g + 0.45, 0x8f7a60, ''); [l.block(fine, 'wood', x, x + 0.08, e - 0.1, e + 0.1, g, g + 0.4, 0x6d6157, 'tb') for x in (0.25, 1.57)]
hu, hv, hr = 27.2, -22.6, 2.6; hg = gy(hu, hv); n = 8
for i in range(n):
    a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p, q = [(hu + hr * math.cos(t), hv + hr * math.sin(t)) for t in (a, b)]; o0, o1 = [(hu + (hr + 0.7) * math.cos(t), hv + (hr + 0.7) * math.sin(t)) for t in (a, b)]; c = (a + b) / 2
    s.box('wood', p[0] - 0.1, p[0] + 0.1, p[1] - 0.1, p[1] + 0.1, hg, hg + 2.35, TIMBER, 'b'); post(*p, 0.12, 0.12, hg + 2.3); s.bar('wood', (*p, hg + 2.35), (*q, hg + 2.35), 0.12, 0.2, TIMBER)
    s.face('wood', [(*o0, hg + 2.15), (*o1, hg + 2.15), (hu, hv, hg + 4.1)], mixed(0x6f665c, 0x7f8560, 0.2 + 0.6 * rnd.random()), (math.cos(c), math.sin(c), 1.4)); s.face('wood', [(*o0, hg + 2.05), (*o1, hg + 2.05), (hu, hv, hg + 4.0)], TIMBER, (-math.cos(c), -math.sin(c), -1.4)); s.bar('wood', (*o0, hg + 2.12), (hu, hv, hg + 4.08), 0.1, 0.1, 0x5f5850)
    if i % 2 == 0: l = Line(p, q, (-math.cos(c), -math.sin(c))); l.block(s, 'wood', 0.1, l.L - 0.1, -0.03, 0.03, hg + 0.1, hg + 0.95, WOOD, 'b'); both(p, q, l.n, hg + 1.2)
fine.lathe('wood', hu, hv, [(0.1, hg), (0.1, hg + 0.72), (0.62, hg + 0.72), (0.62, hg + 0.78), (0.0, hg + 0.78)], 0x8f7a60, 10); post(hu, hv, 0.6, 0.6, hg + 1)
for u, v in ((9.9, -0.6), (12.6, -0.6), (19.0, -0.6)):                        # (barrels of flowers between the doors)
    s.lathe('wood', u, v, [(0.3, FL), (0.4, FL + 0.35), (0.34, FL + 0.7), (0.3, FL + 0.62), (0.0, FL + 0.62)], WOOD, 10); post(u, v, 0.35, 0.35, FL + 0.9)
    for i in range(22): t, r = i * 2.4, 0.34 * math.sqrt(rnd.random()); y = FL + 0.7 + 0.25 * rnd.random(); fine.box('paint', u + r * math.cos(t) - 0.06, u + r * math.cos(t) + 0.06, v + r * math.sin(t) - 0.06, v + r * math.sin(t) + 0.06, y, y + 0.1, (0xc96a7c, 0x6f8f5c, 0xe3b1b8, 0x7f9c66)[i % 4])

# ---------------------------------------------------------------- the vault: its walls, its two ends, the brick over them
def old(u, v, y):
    """The vault's own old brick (its picture's colours, src/world/tilelist.js), redder here, sooty there."""
    return mixed(mixed(0xffe4d6, 0xe2d2c8, noise(u * 2.3, y * 2.1 + v * 1.7, 1.0)), 0xb8a89e, max(0.0, min(0.6, (noise((u + v) * 1.4, y * 1.5 + v, 4.0) - 0.5) * 1.7)))
FLOORT = lambda i, j: mixed(0xffffff, 0xc4b4b0, 0.9 if (i * 13 + j * 7) % 11 == 0 else 0.35 * (((i * 7 + j * 5) % 4) / 3))
hall(H.poly, 'lit quarry', FLOORT, None, size=0.95)
NL = Line((U0, V0), (U1, V0), (0, 1)); SL = Line((U0, V1), (U1, V1), (0, -1)); EW = Line((U0, V0), (U0, V1), (1, 0)); EE = Line((U1, V0), (U1, V1), (-1, 0)); HALF = (V1 - V0) / 2; MID = (V0 + V1) / 2
mine = [arch(NL.at(d['line'].p(d['s'])[0], V0), d['w'], FL, 16.35, 0.85, 10) for d in DOORS]
face(k, 'lit oldbrick', NL, sheet(0, NL.L, FL, SPRING).difference(unary_union(mine)), 1.5, old); face(k, 'lit oldbrick', SL, sheet(0, SL.L, FL, SPRING), 1.6, old)
for d, q in zip(DOORS, shapes):
    c = d['line'].at(q.centroid.x, 0); g = arch(c, d['w'], FL, 16.35, 0.85, 10); gate(d, g, 0x3d3634, 2.0, 0xf0e2da, side='lit oldbrick', leaves='flat', glow=(0x5a3a2c, 0xb0744a, 0x9a6a48)); jambs(NL, NL.at(q.bounds[0], V0), NL.at(q.bounds[2], V0), -2.0, 0, 24.5); reveal(s, F, q, 0, 0.5, dim(BRICK, 0.8), 'brick', foot=False)
X = [NL.L, *[v for q in mine[::-1] for v in (q.bounds[2], q.bounds[0])], 0.0]
for b, a in zip(X[::2], X[1::2]): wall(NL.p(a), NL.p(b), (0, 1), 24.5)
wall(SL.a, SL.b, (0, -1), 24.5); wall(EW.a, EW.b, (1, 0), 24.5); wall(EE.a, EE.b, (-1, 0), 24.5)
prof = lambda t: (-HALF * math.cos(math.pi * t), SPRING + RISE * (1 - abs(2 * t - 1) ** 1.75))
n, m = 18, 16
for i in range(m):
    u0, u1 = U0 + (U1 - U0) * i / m, U0 + (U1 - U0) * (i + 1) / m
    for j in range(n): (o0, y0), (o1, y1) = prof(j / n), prof((j + 1) / n); k.face('lit oldbrick', [(u0, MID + o0, y0), (u1, MID + o0, y0), (u1, MID + o1, y1), (u0, MID + o1, y1)], old, (0, -(o0 + o1) / 2 / HALF, -1.0 if abs(o0 + o1) < HALF else -0.35))
under = Polygon([(0, FL), *[(HALF + prof(j / n)[0], prof(j / n)[1]) for j in range(n + 1)], (2 * HALF, FL)]); inside_ = under.buffer(-0.02)
doorw, nichew = sheet(6.0, 7.0, GAL, GAL + 2.0), arch(HALF, 0.95, 22.05, 23.1, 0.47, 8); wine, low = arch(HALF, 1.7, GAL + 0.5, GAL + 1.9, 0.6, 8), arch(HALF, 2.6, FL, 15.9, 0.8, 10)
face(k, 'lit oldbrick', EW, under.difference(unary_union([doorw, nichew])), 1.5, old); face(k, 'lit oldbrick', EE, under.difference(unary_union([wine, low])), 1.5, old)
face(k, 'lit wood', EW, doorw, 1.2, 0x3c332f, -0.12); reveal(k, EW, doorw, 0, 0.12, 0xf0e2da, 'lit oldbrick'); reveal(k, EW, nichew, 0, 0.6, 0xd8cfc0); face(k, 'lit render', EW, nichew, 1.0, 0xe6dcc8, -0.6); H.lamps.append((U0 + 0.5, MID, 22.6, 2.2))
window(k, EE, wine, 0.8, 0xc08a68, 0, (2, 3), 0x4a3a30); reveal(k, EE, low, 0, 1.2, 0xd8c8c0, 'lit oldbrick'); face(k, 'lit wood', EE, low, 1.2, 0x4a3b34, -1.2); band(k, EE, wine, 0.2, 0xffe8dc, 0, 0.04, 'lit oldbrick', False)
EW.block(k, 'lit wood', 2.6, 10.0, 0, 0.75, 21.15, 21.3, WOOD, 'i'); H.lamps += [(U0 + 0.9, MID + e, 21.9, 1.3) for e in (-2.6, 2.6)]      # (the long shelf high up on the western end, with its barrels and wheels)
def barrel_(u, v, y, r=0.27, h=0.66, c=WOOD): k.lathe('lit wood', u, v, [(r * 0.8, y), (r, y + h * 0.35), (r, y + h * 0.65), (r * 0.8, y + h), (0.0, y + h)], c, 10); [k.lathe('lit metal', u, v, [(r * 0.97, y + h * q - 0.02), (r * 0.97, y + h * q + 0.02)], IRON, 10, cap=False) for q in (0.2, 0.8)]
def wheel(l, x, y, r, o=0.1, c=0x9a7350):
    P = [(x + r * math.cos(2 * math.pi * i / 12), y + r * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    for a, b in zip(P, P[1:] + P[:1]): k.bar('lit wood', l.P(a[0], o, a[1]), l.P(b[0], o, b[1]), 0.07, 0.07, c, 'az')
    for a in P[::2]: k.bar('lit wood', l.P(x, o, y), l.P(a[0], o, a[1]), 0.05, 0.05, c, 'az')
for i, z in enumerate((3.0, 3.6, 4.2, 4.8, 8.2, 8.8, 9.5)): barrel_(U0 + 0.38, V0 + z, 21.3, 0.22 + 0.05 * (i % 3), 0.5 + 0.12 * ((i * 5) % 3), dim(WOOD, 0.8 + 0.15 * (i % 3)))
wheel(EW, 5.4, 21.72, 0.4, 0.45); wheel(EW, 7.5, 21.7, 0.38, 0.45)

# dark timbers let into the vault, the small dark holes under them, lanterns on their chains
for e in (-1, 1):
    for i in range(7):
        u = U0 + 2.2 + (U1 - U0 - 4.4) * i / 6
        for t0, t1 in ((0.235, 0.275),): a, b = prof(t0), prof(t1); q = lambda p, d: (u, MID - e * -p[0] * (1 - d / 6), p[1] - d); k.bar('lit wood', q(a, 0.1), q(b, 0.1), 0.26, 0.3, DARK)
        z = prof(0.035); hu_ = u + 1.4
        if i < 6: k.box('lit render', hu_ - 0.17, hu_ + 0.17, *sorted((MID + e * -z[0] - 0.02 * e, MID + e * -z[0] - 0.16 * e)), z[1] - 0.05, z[1] + 0.3, 0x3b2b26, '')
    pts = [(U0 + 3.0 + 4.2 * i, MID + e * 4.75, 19.95) for i in range(6)]
    for i, (u, v, y) in enumerate(pts):
        lamp(k, (u, v), y, 0.13, part='lit metal'); top_ = 21.3; k.bar('lit metal', (u, v, y + 0.28), (u, v, top_), 0.02, 0.02, IRON, 'az'); H.lamps.append((u, v, y - 0.35, 3.0)); H.lamps.append((u, v - e * 0.25, y + 0.55, 1.5))
        if i < 5:                                                            # (the chain sags from one to the next)
            L = [(u + 4.2 * j / 6, v, top_ - 0.75 * (1 - (2 * j / 6 - 1) ** 2)) for j in range(7)]
            for a, b in zip(L, L[1:]): k.bar('lit metal', a, b, 0.025, 0.025, IRON, 'az')
for u in np.arange(5.5, 27, 4.2): H.lamps.append((u, MID, 22.4, 1.8))

# ---------------------------------------------------------------- the galleries round all four sides, on heavy posts
ring_ = Polygon([(U0, V0), (U1, V0), (U1, V1), (U0, V1)], [[(GU0, GV0), (GU1, GV0), (GU1, GV1), (GU0, GV1)]])
tiles(k, 'lit boards', ring_, GAL, 1.3, lambda i, j: dim(0x6b4c37, 0.85 + 0.1 * ((i + 2 * j) % 3)), 1); tiles(k, 'lit boards', ring_, GAL - 0.28, 1.5, 0x9a7556, -1)
E = [Line((GU0, GV0), (GU1, GV0), (0, 1)), Line((GU0, GV1), (GU1, GV1), (0, -1)), Line((GU0, GV0), (GU0, GV1), (1, 0)), Line((GU1, GV0), (GU1, GV1), (-1, 0))]
for l in E:
    n = max(1, round(l.L / 2.6)); l.block(k, 'lit wood', -0.15, l.L + 0.15, -0.16, 0.14, GAL - 0.36, GAL + 0.03, dim(RAILC, 0.72), 'i')
    for i in range(n): x0, x1 = l.L * i / n, l.L * (i + 1) / n; l.block(k, 'lit boards', x0, x1, -0.06, 0.02, GAL, GAL + 0.92, dim(WOOD, 0.9 + 0.12 * (i % 2)), 'tbaz'); l.block(k, 'lit wood', x0, x1, -0.14, 0.1, GAL + 0.92, GAL + 1.13, RAILC, 'baz')
    for i in range(n + 1): x = l.L * i / n; l.block(k, 'lit wood', x - 0.08, x + 0.08, -0.1, 0.08, GAL, GAL + 0.95, DARK, 'tb'); l.block(k, 'lit metal', x - 0.04, x + 0.04, 0.09, 0.12, GAL + 0.35, GAL + 1.0, IRON, 'itb')
def prop(u, v):
    k.box('lit wood', u - 0.15, u + 0.15, v - 0.15, v + 0.15, FL, GAL - 0.36, 0x8a6a4e, 'tb'); post(u, v, 0.18, 0.18, 17.2)
    for e in (-1, 1): k.bar('lit wood', (u, v, GAL - 1.2), (u + e * 0.72, v, GAL - 0.42), 0.12, 0.14, 0x7c5d44)
for u in (4.95, 9.75, 13.45, 18.55, 21.95, 26.95): prop(u, GV0)
for u in (7.4, 11.6, 20.7, 24.4, 27.2): prop(u, GV1)
def mugs(l, a, b, rows=3, y=16.95):
    for r in range(rows):
        k.bar('lit wood', l.P(a, 0.2 + 0.05 * r, y - 0.19 * r + 0.1), l.P(b, 0.2 + 0.05 * r, y - 0.19 * r + 0.1), 0.03, 0.03, DARK, 'az')
        for i in range(int((b - a) / 0.17)): x = a + 0.17 * (i + (0.5 if r % 2 else 0.2)); l.block(k, 'lit render', x, x + 0.09, 0.16 + 0.05 * r, 0.25 + 0.05 * r, y - 0.19 * r - 0.06, y - 0.19 * r + 0.07, 0xf3ead8, 'i')
mugs(E[2], 0.3, 5.0); mugs(E[0], 2.6, 6.0, 2); mugs(E[0], 11.4, 14.3, 2)
for (a, b, f, d) in ((GU0 + 1.0, GU1 - 1.0, V0 + 1.45, 1), (GU0 + 1.0, GU1 - 1.0, V1 - 1.6, -1)):      # (tables up there, their little lamps along the rail)
    for u in np.arange(a, b, 3.3): table(k, u + 0.8, f, (0, 1), 1.5, 0.75, 0x8a6446, 0.74, GAL); k.box('lit cloth', u + 0.55, u + 1.05, f - 0.35, f + 0.35, GAL + 0.745, GAL + 0.755, 0xe2b7a6, 'b'); k.lathe('lamp', u + 0.8, f + d * 0.55, [(0.13, GAL + 0.98), (0.08, GAL + 1.18)], 0xffd98a, 8, cap=False); H.lamps.append((u + 0.8, f + d * 0.55, GAL + 1.35, 0.7)); [k.box('lit wood', u + 0.8 + e - 0.16, u + 0.8 + e + 0.16, f - 0.75, f + 0.75, GAL + 0.4, GAL + 0.46, 0x6b4c37, '') for e in (-0.72, 0.72)]
for u in np.arange(GU0 + 0.6, GU1 - 1.4, 1.5):                                # (the regulars' own mugs, in glazed cupboards along the hill's wall)
    z = V1 - 0.02; y = GAL + 0.95; w = 1.25; off = HALF + prof(0.03)[0]
    k.box('lit wood', u, u + w, z - off - 0.32, z - off, y, y + 1.15, DARK, ''); k.box('lit render', u + 0.05, u + w - 0.05, z - off - 0.33, z - off - 0.31, y + 0.05, y + 1.1, 0xd9c9ac, 'b')
    for r in range(3):
        for i in range(5): x = u + 0.12 + 0.22 * i; k.box('lit render', x, x + 0.13, z - off - 0.36, z - off - 0.33, y + 0.12 + 0.34 * r, y + 0.33 + 0.34 * r, 0xf6efdf, 'b')

# ---------------------------------------------------------------- the bar under the western gallery, the stair beside it, the stage under the southern one
BL = Line((4.9, 5.6), (4.9, 10.9), (1, 0)); counter(k, BL, 0, BL.L, 0x5a3f30, 0xa87b50, -0.7, 0.0, 1.12, solid=True)
for i in range(5): BL.block(k, 'lit wood', 0.15 + 1.04 * i, 1.0 + 1.04 * i, 0, 0.04, FL + 0.18, FL + 0.95, 0x6f4f3b, 'i')
RL = Line((U0, 5.4), (U0, 11.2), (1, 0)); shelf(k, RL, 0.1, 2.9, 'home', 0.36, 5, back=0xd9b98e); RL.sheet(k, 'lamp', 3.0, 5.7, FL + 1.1, FL + 2.3, 0xdcecff, 0.06, True); H.lamps += [(3.6, 9.5, 16.0, 2.6), (3.6, 6.6, 16.6, 2.0), (6.3, 6.6, 16.4, 1.6), (6.3, 9.8, 16.4, 1.6)]
for r in range(3):
    RL.block(k, 'lit wood', 3.0, 5.7, 0, 0.3, FL + 1.0 + 0.44 * r, FL + 1.04 + 0.44 * r, 0x6f4f3b, 'i')
    for i in range(17): x = 3.08 + 0.155 * i; c = (0x4f7a4c, 0xb98443, 0x7a3b34, 0xd8d2c4, 0x3f5f7f)[(i * 3 + r) % 5]; RL.block(k, 'lit render', x, x + 0.09, 0.12, 0.21, FL + 1.04 + 0.44 * r, FL + 1.36 + 0.44 * r, c, 'ib')
for i, x in enumerate((1.0, 1.5, 3.6, 4.2)): k.box('lit metal', 4.35, 4.47, 5.6 + x, 5.72 + x, FL + 1.18, FL + 1.62, (0xd6b25e, 0xc9ccd2)[i % 2], 'b')
wl_ = E[2]                                                                    # (the house's round sign, lit)
face(k, 'lamp', wl_, disc(4.3, 17.75, 0.62, 20), 2.0, 0xb23a34, 0.17, True); band(k, wl_, disc(4.3, 17.75, 0.62, 20), 0.12, 0xf0d69a, 0.06, 0.12, 'lit metal', False); letters(k, wl_, 4.3, 17.66, 'PÜSS', 0.24, 0xffe9b8, 0.2, 'lamp', lit=True); H.lamps.append((GU0 + 0.7, GV0 + 4.3, 17.6, 0.8))
n = 15; a0, a1 = 11.3, 7.5                                                     # (the stair, up towards the west behind the bar's end)
for i in range(n): x0, x1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; y = FL + (GAL - FL) * (i + 1) / n; k.box('lit wood', x1, x0, 11.45, 12.75, FL, y, dim(WOOD, 0.85 + 0.1 * (i % 2)), 'bw')
post((a0 + a1) / 2, 12.1, (a0 - a1) / 2, 0.75, 17.2)
for v in (11.45, 12.75): k.bar('lit wood', (a0, v, FL + 1.0), (a1, v, GAL + 1.0), 0.12, 0.16, RAILC); [k.box('lit wood', a0 + (a1 - a0) * q - 0.05, a0 + (a1 - a0) * q + 0.05, v - 0.05, v + 0.05, FL + (GAL - FL) * q, FL + (GAL - FL) * q + 1.0, DARK, 'tb') for q in np.arange(0, 1.01, 0.125)]
S0, S1, SV = 12.3, 20.2, 11.55; k.box('lit cloth', S0, S1, SV, V1, FL, FL + 0.5, 0x3b2d28, 'bt'); tiles(k, 'lit cloth', box(S0, SV, S1, V1), FL + 0.5, 1.2, 0x4a6bbd, 1); post((S0 + S1) / 2, (SV + V1) / 2, (S1 - S0) / 2, (V1 - SV) / 2, FL + 1.4)
BD = Line((S0, V1), (S1, V1), (0, -1)); BD.sheet(k, 'lit cloth', 0, BD.L, FL + 0.5, 17.1, 0x34509a, 0.08)
for r in range(3):
    for i in range(9):
        x = 0.45 + 0.85 * i + (0.42 if r % 2 else 0)
        if x < BD.L - 0.4 and not (r == 1 and 2.6 < x < 5.4): q = arch(x, 0.34, FL + 0.95 + 0.72 * r, FL + 1.2 + 0.72 * r, 0.17, 6); band(k, BD, q, 0.03, 0xc7d4f2, 0.09, 0.005, 'lit cloth', False)
letters(k, BD, BD.L / 2, FL + 1.75, 'PÜSSIROHU', 0.26, 0xf2f5ff, 0.1, 'lit cloth'); letters(k, BD, BD.L / 2, FL + 1.38, 'KELDER', 0.26, 0xf2f5ff, 0.1, 'lit cloth')
for u, c in ((15.0, 0xd8b98a), (17.2, 0xd8b98a)): chair(k, u, 13.0, (1, 0), c, FL + 0.5)
k.box('lit render', 13.0, 13.7, 11.9, 12.3, FL + 0.5, FL + 0.95, 0x2c2a2e, 'b'); k.box('lit render', 18.8, 19.5, 11.9, 12.3, FL + 0.5, FL + 0.95, 0x2c2a2e, 'b')
for u in (14.4, 16.1, 17.9): k.bar('lit metal', (u, 12.4, FL + 0.5), (u, 12.4, FL + 1.95), 0.03, 0.03, IRON, 'az'); k.bar('lit metal', (u - 0.25, 12.4, FL + 0.52), (u + 0.25, 12.4, FL + 0.52), 0.03, 0.03, IRON)
H.lamps += [(14.0, 11.6, 16.6, 2.4), (18.4, 11.6, 16.6, 2.4), (16.2, 12.6, 17.0, 1.6)]
SH = Line((12.6, GV1), (19.9, GV1), (0, -1)); SH.block(k, 'lit wood', 0, SH.L, 0.12, 0.72, GAL - 0.12, GAL, WOOD, 'i')          # (the plants and the lit tree on their shelf over it)
for x in (0.7, 2.3, 5.4, 6.7): p = SH.p(x, 0.42); k.lathe('lit wood', *p, [(0.17, GAL), (0.22, GAL + 0.34), (0.0, GAL + 0.32)], WOOD, 8, cap=False); leaves(k, *p, GAL + 0.2, 0.62, 12)
p = SH.p(3.9, 0.42)
for i in range(5): r = 0.46 * (1 - i / 5.5); k.lathe('lit cloth', *p, [(r, GAL + 0.15 + 0.3 * i), (0.04, GAL + 0.62 + 0.3 * i)], (0x3f6b45, 0x487a4d)[i % 2], 9, cap=False)
for i in range(46): t = i * 2.4; q = i / 46; r = 0.47 * (1 - q) + 0.02; y = GAL + 0.2 + 1.55 * q; k.box('lamp', p[0] + r * math.cos(t) - 0.022, p[0] + r * math.cos(t) + 0.022, p[1] + r * math.sin(t) - 0.022, p[1] + r * math.sin(t) + 0.022, y, y + 0.045, 0xffe7a8, 'b', True)
wheel(SH, 1.5, GAL + 0.5, 0.42, 0.2); wheel(SH, 4.7, GAL + 0.5, 0.42, 0.2); H.lamps.append((p[0], p[1] - 0.8, GAL + 0.8, 1.4))

# long tables between the doorways, boxes with high backs in the south-east, a row under the eastern gallery
def board_(u, v, L, way=(1, 0), cloth=None):
    table(k, u, v, way, L, 0.85, 0xc99a63, 0.76); post(u, v, L / 2, 0.8, FL + 1.0, way); l = Line((u - way[0] * L / 2, v - way[1] * L / 2), (u + way[0] * L / 2, v + way[1] * L / 2), (-way[1], way[0]))
    for e in (-0.72, 0.72): l.block(k, 'lit wood', 0, L, e - 0.15, e + 0.15, FL + 0.42, FL + 0.48, 0x6b4c37, ''); [l.block(k, 'lit wood', x, x + 0.08, e - 0.12, e + 0.12, FL, FL + 0.42, DARK, 'tb') for x in (0.2, L - 0.28)]
    for i in range(round(L / 0.62)): x = 0.3 + 0.62 * i; k.box('lit render', *sorted((l.p(x, 0.22)[0], l.p(x + 0.09, 0.31)[0])), *sorted((l.p(x, 0.22)[1], l.p(x + 0.09, 0.31)[1])), FL + 0.76, FL + 0.9, (0xf3ead8, 0xe0b45c)[i % 2], 'b')
    k.lathe('lamp', *l.p(L / 2), [(0.05, FL + 0.76), (0.05, FL + 0.86)], 0xff9a6a, 7)
for u0, u1 in ((9.6, 13.4), (18.7, 21.8)): board_((u0 + u1) / 2, 3.25, u1 - u0); H.lamps.append(((u0 + u1) / 2, 3.6, 16.7, 2.4)); lamp(k, ((u0 + u1) / 2, 3.6), 16.75, 0.12, part='lit metal')
for v in (7.0, 10.0): board_(27.2, v, 2.2, (0, 1))
for u in (21.5, 23.6):
    board_(u, 13.3, 1.9, (0, 1)); k.box('lit boards', u + 0.95, u + 1.03, 12.2, V1, FL, FL + 1.5, WOOD, 'b'); post(u + 1.0, 13.4, 0.06, 1.2, FL + 1.5)
for u, v in ((22.6, 12.6), (26.0, 12.8), (26.6, 6.0), (8.6, 3.2), (11.0, 9.6), (21.0, 8.2), (16.0, 8.2)): H.lamps.append((u, v, 16.8 if not 5 < v < 11.2 else 18.6, 1.7))
EE_ = Line((U1, 5.4), (U1, 6.6), (-1, 0)); counter(k, EE_, 0, 0.4, 0x5a3f30, 0x8a6446, 0.1, 0.6)
halls.SKY, halls.GLOW = (0.34, 0.38, 0.52), (0.0, 0.0, 0.0)
yard = [box(16.5, -7.0, 27.5, -0.1), box(-4.0, -37.0, 31.0, -5.0)]            # (the survey's canopy and pergola were solid blocks)
finish(ground=FL, power=1.25, free=unary_union(yard))
