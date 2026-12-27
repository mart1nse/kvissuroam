"""Pärnu Museum in the old granary on Aida street, its hall one drives into. Run: <venv python> tools/prn/blender/muus.py

Its outside stays the painted one (src/world/prn/places2.js). The way in is where the paved path on the slanted air photographs ends, in the north wall near its west end;
the second door is the one painted in the middle of the south wall. No plan was found: the hall is the granary's own outline, and what stands in it is made up after what the
museum tells of (the people of Pulli ten thousand years ago, the Hanseatic town and its cogs, the seaside resort, the last century). Nobody and no real exhibit is shown."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

PALE, TEAL, CLAY, ROSE_, SAND, DEEP, FLOOR, FRAME = 0xf0ece2, 0x7fa5a3, 0xc98f74, 0xd9aab0, 0xe2cda4, 0x4f6470, 0xb9a083, 0x565d64
OUT = [(0, 0), (49.3, 0), (49.3, -19.1), (0, -19.1)]
Y, LOW, HIGH = 4.3, 7.75, 11.4                                         # (the floor, the lobby's ceiling, the exhibition's)
begin('muus', (2930.8, 1865.8), (2881.6, 1868.8), OUT, Y, LOW, 7.0, 15.0, city='prn')
kept(); thick(0.45)
N, W, S, E = (front(*q, H.F) for q in ((25, 0), (49.3, -10), (25, -19.1), (0, -10))); i = kit('in'); over = roof_over(285, 2906, 1877)

main = gate('main door', N, N.at(39, 0), 3.0, 2.9, 'flat', far=3.4, wood=FRAME, trim=0x6a7178, wall=PALE, inwall=PALE, band=0.16)
yard = gate('yard door', S, S.at(24.65, -19.1), 2.8, 2.8, 'flat', far=2.2, wood=FRAME, trim=0x6a7178, wall=PALE, inwall=PALE, band=0.16)
LOB, EXH = box(33.4, -18.65, 48.85, -0.45), box(0.45, -18.65, 33.0, -0.45)
hall(LOB.union(box(32.9, -18.65, 33.5, -0.45)), 'lit slabs', 0xd8d2c6, WHITE, 1.5); spots(i, box(33.6, -18.4, 48.7, -0.6), 3.6, 1.9)
hall(EXH, 'lit boards', FLOOR, 0xcfc8bf, 1.6, cy=HIGH); [strip(i, (3 + 6.7 * j, -17.6), (3 + 6.7 * j, -1.6), HIGH - 0.9, 0.16, 1.1) for j in range(5)]
under(over, 'the lobby', LOB, LOW); under(over, 'the exhibition', EXH, HIGH)

# ---------------------------------------------------------------- the walls: the lobby has windows, the exhibition coloured walls with its pictures
OPS = {id(l): [] for l in H.F}
def win(l, u, v, y): o = Op(l.at(u, v), 1.3, y, y + 1.75, 'flat'); OPS[id(l)].append(o); window(l, o, PALE, frame=0x8d8f8e, across=2, rows=0.9, out=False, inwall=PALE, din=0.3)
for u in (34.6, 43.4, 46.4): win(N, u, 0, 4.95)
for u in (35.4, 38.4, 41.4, 44.4, 47.2): win(S, u, -19.1, 5.4)
for v in (-3.4, -7.2, -11.8, -15.6): win(W, 49.3, v, 5.2)
for l, ops in ((N, [main]), (S, [yard]), (W, []), (E, [])): lining(l, OPS[id(l)] + ops, Y, HIGH if l in (N, S, E) else LOW, PALE)
arches(Line((33.4, -18.65), (33.4, -0.45), (1, 0)), 0.4, [Op(4.6, 4.6, Y, Y + 2.9, 'flat'), Op(14.1, 4.6, Y, Y + 2.9, 'flat')], Y, LOW, HIGH, DEEP, trim=BRASS, band=0.1, bcol=0x8ba2a8)
solid(6.9)
inn = lambda l, o: Line(l.p(0, -o), l.p(l.L, -o), (-l.n[0], -l.n[1])); n_, s_, e_ = inn(N, 0.45), inn(S, 0.45), inn(E, 0.45)
def field(l, u0, u1, v, col, y1=HIGH - 0.4): a, b = sorted((l.at(u0, v), l.at(u1, v))); l.block(i, 'lit render', a, b, 0.0, 0.1, Y, y1, col, 'ib')
field(n_, 0.6, 15.5, 0, CLAY); field(n_, 16.2, 32.8, 0, TEAL); field(s_, 0.6, 22.6, -19, ROSE_); field(s_, 26.7, 32.8, -19, SAND)
title = lambda l, u, v, y, t, h, c: letters(i, l, l.at(u, v) - width(t, h) / 2, y, t, h, c, 0.13, 'lamp')
title(n_, 8, 0, 9.3, 'PULLI', 1.05, 0xfff3df); title(n_, 24.5, 0, 9.3, 'HANSALINN', 1.05, 0xfff3df); title(s_, 11.6, -19, 9.3, 'KUURORT', 1.05, 0xfff3df); title(s_, 29.8, -19, 9.3, 'XX', 1.05, 0xfff3df)

# ---------------------------------------------------------------- ten thousand years ago: a hut of hides, an elk, a dugout, birches
def hut(u, v, r, h):
    for a in range(9): t = a * 2 * math.pi / 9; i.bar('lit wood', (u + r * math.cos(t), v + r * math.sin(t), Y), (u - 0.25 * math.cos(t), v - 0.25 * math.sin(t), Y + h + 0.5), 0.08, 0.08, WOOD, 'az')
    for a in range(1, 9): t, q = (a - 0.5 + 0.15) * 2 * math.pi / 9 + 1.1, (a + 0.5 + 0.15) * 2 * math.pi / 9 + 1.1; p = lambda t, r, y: (u + r * math.cos(t), v + r * math.sin(t), y); m = (t + q) / 2; F = [p(t, r + 0.05, Y), p(q, r + 0.05, Y), p(q, 0.25, Y + h), p(t, 0.25, Y + h)]; c = mixed(0xb48a63, 0xd0ab80, rnd.random()); i.face('lit render', F, c, (math.cos(m), math.sin(m), 0.4)); i.face('lit render', F, dim(c, 0.6), (-math.cos(m), -math.sin(m), -0.4))
    post(u, v, r * 0.85, r * 0.85, Y + h)
hut(3.6, -3.4, 1.9, 3.3)
ELK = [(0.2, 0), (0.42, 0), (0.5, 1.0), (0.9, 1.15), (1.6, 1.1), (2.0, 0.95), (2.02, 0), (2.24, 0), (2.4, 1.1), (2.55, 1.7), (2.9, 2.15), (3.5, 2.0), (3.62, 2.2), (3.1, 2.62), (2.95, 2.75), (3.35, 3.0), (3.5, 3.5), (3.25, 3.2), (3.15, 3.55), (2.95, 3.15), (2.75, 3.5), (2.75, 3.05), (2.4, 3.3), (2.65, 2.75), (2.5, 2.55), (2.1, 2.1), (1.5, 2.0), (0.7, 1.85), (0.3, 1.75), (0.1, 1.3)]
wall_n = Line((14.6, -2.2), (10.9, -2.2), (0, -1)); cutout(i, wall_n, ELK, 0x7a5a48, 0.0, 0.14); post(12.75, -2.2, 1.8, 0.3, Y + 2.5)
for u, v in ((9.9, -1.2), (7.2, -1.1), (15.1, -1.1), (6.2, -1.3)): i.lathe('lit render', u, v, [(0.12, Y), (0.09, Y + 3), (0.07, 9.0)], 0xeae6dc, 7, cap=False); [i.lathe('lit render', u, v, [(0.115 - 0.004 * j, Y + 0.6 + j * 0.8), (0.113 - 0.004 * j, Y + 0.72 + j * 0.8)], 0x5a5450, 7, cap=False) for j in range(6)]; post(u, v, 0.2, 0.2, Y + 3)
def hull(k, u, v, L, W_, H_, y, col, sheer=0.35, keel=0.1, wall_=0.07, n=12, rows_=5, bands=None, inner_=0xa07c58, way=1):
    """A boat's body, planks from its keel up, its bow at +u."""
    def ring_(t):
        w = max(0.02, (1 - abs(2 * t - 1) ** 2.6)) ** 0.7; lift = abs(2 * t - 1) ** 2.2; z0, z1 = y + H_ * 0.32 * lift, y + H_ * (1 + sheer * lift)
        return [(u + way * (t - 0.5) * L * (0.86 + 0.14 * j / rows_), W_ / 2 * w * math.sin(min(1.0, 0.18 + 0.86 * j / rows_) * math.pi / 2), z0 + (z1 - z0) * (j / rows_) ** 1.15) for j in range(rows_ + 1)]
    R = [ring_(a / n) for a in range(n + 1)]
    for a in range(n):
        for j in range(rows_):
            for e in (1, -1):
                F = [(p[0], v + e * p[1], p[2]) for p in (R[a][j], R[a + 1][j], R[a + 1][j + 1], R[a][j + 1])]; c = bands[j] if bands else dim(col, 0.9 + 0.2 * ((j * 7 + a // 3) % 3) / 2); nn = (0.0, e * 1.0, -0.35)
                k.face('lit render', F, c, nn); k.face('lit render', F, dim(inner_, 0.9), (-nn[0], -nn[1], 0.35))
    return R
hull(i, 9.3, -4.6, 4.6, 0.9, 0.55, Y + 0.25, 0x8a6242, n=8, rows_=3); [i.bar('lit wood', (u, -5.1, Y + 0.25), (u, -4.1, Y + 0.25), 0.12, 0.5, WOOD, '') for u in (8.0, 10.6)]; post(9.3, -4.6, 2.3, 0.5, Y + 1.1)

# ---------------------------------------------------------------- the Hanseatic town: its cog in the middle of the hall, the goods it brought, a merchant's gable
CU, CV = 13.4, -9.55
R = hull(i, CU, CV, 11.0, 3.9, 2.1, Y + 0.45, 0x9a7050, 0.55)
for u in (CU - 3, CU, CU + 3): i.bar('lit wood', (u, CV - 1.4, Y + 0.25), (u, CV + 1.4, Y + 0.25), 0.3, 0.5, WOOD, '')
tiles(i, 'lit boards', Polygon([(CU + (a / 12 - 0.5) * 10.4, CV + e * 1.95 * max(0.02, 1 - abs(a / 6 - 1) ** 2.6) ** 0.7 * 0.9) for e in (1, -1) for a in (range(13) if e > 0 else range(12, -1, -1))]).buffer(0), Y + 2.05, 1.4, 0xb18a63, 1)
i.lathe('lit wood', CU + 0.4, CV, [(0.17, Y + 2.0), (0.14, Y + 5.0), (0.1, HIGH - 0.5)], 0x7d5a42, 8, cap=False)
i.bar('lit wood', (CU + 0.4, CV - 2.9, HIGH - 1.3), (CU + 0.4, CV + 2.9, HIGH - 1.3), 0.14, 0.14, 0x7d5a42)
def sail(m=6):
    for a in range(m):
        for b in range(5):
            q = lambda s, z: (CU + 0.5 + 0.85 * math.sin(math.pi * s) * math.sin(math.pi * (0.12 + 0.8 * z)), CV - 2.7 + 5.4 * s, HIGH - 1.35 - 3.0 * (1 - z)); F = [q(a / m, b / 5), q((a + 1) / m, b / 5), q((a + 1) / m, (b + 1) / 5), q(a / m, (b + 1) / 5)]
            c = 0xf1e8d6 if a % 2 else 0xd99c92; i.face('lit render', F, c, (1, 0, 0.1)); i.face('lit render', F, dim(c, 0.86), (-1, 0, -0.1))
sail()
for e in (-1, 1): [i.bar('lit render', (CU + d, CV + e * 1.7, Y + 2.6), (CU + 0.4, CV, HIGH - 0.8), 0.03, 0.03, 0x5a4a3e, 'az') for d in (-0.8, 0.4, 1.6)]
for a, w, d in ((CU - 4.9, 1.0, 1.7), (CU + 4.7, 0.9, 1.5)):               # (the castles fore and aft)
    i.box('lit boards', a - w, a + w, CV - d, CV + d, Y + 2.95, Y + 3.05, 0xa57d58)
    for e in (-1, 1): i.box('lit boards', a - w, a + w, CV + e * d - 0.04, CV + e * d + 0.04, Y + 3.05, Y + 3.65, 0x9c5f58)
    for e in (-1, 1): i.box('lit boards', a + e * w - 0.04, a + e * w + 0.04, CV - d, CV + d, Y + 3.05, Y + 3.65, 0x9c5f58)
post(CU, CV, 5.4, 1.9, Y + 3.5)
def cask(u, v, r=0.36, h=0.95, y=Y): i.lathe('lit wood', u, v, [(r * 0.8, y), (r, y + h / 2), (r * 0.8, y + h), (0.0, y + h)], 0x9a7050, 10, cap=False); [i.lathe('lit render', u, v, [(r * 0.93, y + z), (r * 0.95, y + z + 0.06)], 0x4a4644, 10, cap=False) for z in (h * 0.2, h * 0.74)]
for u, v, y in ((18.0, -1.3, Y), (18.9, -1.3, Y), (18.45, -1.25, Y + 0.95), (19.8, -1.4, Y), (18.2, -2.2, Y)): cask(u, v, y=y)
for u, v, w in ((21.3, -1.4, 0.5), (22.5, -1.3, 0.42), (21.6, -2.5, 0.4)): i.box('lit boards', u - w, u + w, v - w, v + w, Y, Y + 1.5 * w, 0xb18a63)
post(20.3, -1.8, 2.6, 1.0, Y + 1.8)
G = [(-2.4, 0), (2.4, 0), (2.4, 3.2), (1.8, 3.2), (1.8, 3.9), (1.2, 3.9), (1.2, 4.6), (0.6, 4.6), (0.6, 5.2), (-0.6, 5.2), (-0.6, 4.6), (-1.2, 4.6), (-1.2, 3.9), (-1.8, 3.9), (-1.8, 3.2), (-2.4, 3.2)]
gl = Line((29.6, -1.0), (25.0, -1.0), (0, -1)); cutout(i, gl, [(2.3 + a, b * 0.86) for a, b in G], 0xc98476, 0.0, 0.5, back=False); [sheet(i, 'lit render', gl, Op(2.3 + a, 0.8, Y + b, Y + b + 1.2, 0.4).poly(), 0x4f5a62, 0.27, size=9) for a, b in ((-1.3, 1.9), (0, 1.9), (1.3, 1.9), (0, 3.2))]; sheet(i, 'lit render', gl, Op(2.3, 1.2, Y, Y + 1.7, 0.6).poly(), 0x6a4c39, 0.27, size=9); post(27.3, -1.0, 2.4, 0.4, Y + 4)

# ---------------------------------------------------------------- the resort: a bathing cabin on wheels, beach chairs, a parasol, sand and sea
sea = lambda a, b: mixed(0xe9d9b4, 0xd8c49a, a * 0.5) if b < 0.2 else mixed(0x9fcdd0, 0x6fa9b8, (b - 0.2) / 0.35) if b < 0.55 else mixed(0xf3d9cf, 0xc3d3e2, (b - 0.55) / 0.45)
panel(i, s_, s_.at(11.6, -19), Y + 0.9, 13.0, 3.1, WHITE, 0xf5f1e9, 0.1, 'flat', sea)
def cabin(u, v):
    a, b, c, d = u - 1.05, u + 1.05, v - 0.95, v + 0.95; y = Y + 0.75
    for l in sides([(a, c), (b, c), (b, d), (a, d)]):
        m = 6
        for j in range(m): l.block(i, 'lit boards', l.L * j / m, l.L * (j + 1) / m, -0.04, 0.0, y, y + 2.0, 0xf5efe4 if j % 2 else 0x8fb7bd, 'itb')
    for e in (-1, 1): i.face('lit boards', [(a - 0.15, v, y + 2.65), (b + 0.15, v, y + 2.65), (b + 0.15, v + e * 1.15, y + 1.9), (a - 0.15, v + e * 1.15, y + 1.9)], 0xc77d72, (0, e * 0.6, 1)); [i.face('lit render', [(q, v - 0.95, y + 2.0), (q, v + 0.95, y + 2.0), (q, v, y + 2.62)], 0xf5efe4, (1 if q > u else -1, 0, 0)) for q in (a, b)]
    for p in (a + 0.4, b - 0.4):
        for e in (-1, 1):
            q = v + e * 1.02
            for t in range(10): t0, t1 = t * math.pi / 5, (t + 1) * math.pi / 5; f = lambda t, r: (p + r * math.cos(t), q, Y + 0.5 + r * math.sin(t)); i.face('lit render', [f(t0, 0.5), f(t1, 0.5), f(t1, 0.4), f(t0, 0.4)], 0x7a5a48, (0, e, 0))
            for t in range(3): f = t * math.pi / 3; i.bar('lit render', (p - 0.42 * math.cos(f), q, Y + 0.5 - 0.42 * math.sin(f)), (p + 0.42 * math.cos(f), q, Y + 0.5 + 0.42 * math.sin(f)), 0.05, 0.05, 0x7a5a48, 'az')
    i.box('lit boards', a, b, c, d, y - 0.12, y, 0x9a7050); post(u, v, 1.15, 1.1, Y + 3)
cabin(6.2, -16.4); cabin(9.4, -16.9)
def deck(u, v, col):
    for j in range(5): p, q = j / 5, (j + 1) / 5; f = lambda t: (v + 0.6 - 1.2 * t, Y + 0.32 + 0.75 * t * t); i.face('lit render', [(u - 0.3, *f(p)), (u + 0.3, *f(p)), (u + 0.3, *f(q)), (u - 0.3, *f(q))], col if j % 2 else 0xf5efe4, (0, 0.5, 1))
    for e in (-0.33, 0.33): i.bar('lit wood', (u + e, v + 0.6, Y + 0.3), (u + e, v - 0.65, Y + 1.1), 0.04, 0.05, WOOD, 'az'); i.bar('lit wood', (u + e, v + 0.3, Y + 0.6), (u + e, v - 0.5, Y), 0.04, 0.05, WOOD, 'az')
for j, c in enumerate((0xd98f86, 0x86aeb6, 0xe2bd7f)): deck(12.6 + j * 1.5, -17.0, c)
post(14.1, -17.0, 2.1, 0.75, Y + 1.0)
for u in (16.9, 20.2): i.lathe('lit render', u, -17.0, [(0.03, Y), (0.03, Y + 2.4)], 0xe9e2d6, 6, cap=False); [i.face('lit render', [(u + 1.3 * math.cos(t), -17.0 + 1.3 * math.sin(t), Y + 2.05), (u + 1.3 * math.cos(t + 0.785), -17.0 + 1.3 * math.sin(t + 0.785), Y + 2.05), (u, -17.0, Y + 2.5)], 0xf5efe4 if j % 2 else 0xd98f86, (0, 0, 1 if up else -1)) for up in (0, 1) for j, t in enumerate(np.arange(0, 6.28, 0.785))]; post(u, -17.0, 0.3, 0.3, Y + 2)

# ---------------------------------------------------------------- the last century, the cases down the way, the lobby
for u, v in ((4.2, -8.0), (4.2, -11.0)): case(i, u, v, (0, 1), 2.4, 0.8, 0x7f8f93)
case(i, 21.6, -9.6, (0, 1), 3.4, 1.0, 0x7f8f93); case(i, 30.9, -17.9, (1, 0), 3.2, 0.8, 0x9a7b6a)
for j, c in enumerate((0xb7a48c, 0x9fb0a4, 0xc9a5a0)): panel(i, e_, e_.at(0, -5.0 - j * 4.6), Y + 1.5, 2.6, 3.4, c, 0x6a4c39, 0.0, 'flat', lambda a, b, c=c: mixed(c, 0xf3ead8, max(0.0, min(1.0, 1.25 - 2.2 * math.hypot(a - 0.5, (b - 0.6) * 1.2)))))
for u, v in ((27.5, -6.6), (27.5, -12.6)): bench(i, u, v, (1, 0), 2.6, OAK)
dk = Line((47.9, -3.0), (47.9, -9.4), (-1, 0)); counter(i, dk, 0, 6.4, 0x7fa5a3, WHITE, -0.4, 0.45, 1.05, 'lit boards', solid=True)
board(i, Line((48.85, -0.45), (48.85, -18.65), (-1, 0)), 3.0, 6.75, 'PILETID', 0.42, DEEP, 0xfff3df, 0.03, part='lit render') if False else None
wl = inn(W, 0.45); letters(i, wl, wl.at(49, -6.2) - width('PÄRNU MUUSEUM', 0.5) / 2, 7.05, 'PÄRNU MUUSEUM', 0.5, DEEP, 0.03, 'lit render')
sl = Line((34.2, -18.2), (42.6, -18.2), (0, 1)); shelf(i, sl, 0, 3.2, 'books', 0.45, 4); shelf(i, sl, 4.6, 8.0, 'books', 0.45, 4)
for u, v in ((45.6, -16.6), (46.6, -13.4), (43.4, -14.6)): cafe(i, u, v, 0xc98f74, 3)
for u, v in ((34.5, -1.4), (48.0, -1.3), (48.1, -11.6)): plant(i, u, v, 1.7)
sofa(i, 35.0, -9.4, (0, 1), 2.6, 0xc98f74)
finish(power=1.25)
