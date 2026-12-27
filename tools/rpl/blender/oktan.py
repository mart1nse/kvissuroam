"""Rapla's Okta Centrum, the KEK's octagon of 1977 (architect Toomas Rein, interior Aulo Padar), open to drive through: in under its overhanging upper floor from the forecourt,
through the ring of the ground floor into the hall in its middle, out by the garden door. Run: <venv python> tools/rpl/blender/oktan.py

The whole house is drawn here in place of the map's. Its shape, its steps, its windows and both doors' places are off the Land Board's laser flight and slanted air photographs; that a
lobby and rooms for shops lie on the ground floor, a cafe towards the garden and a sports hall in the middle under the stepped roof is written about it. No plan was found: how the
hall lies open to the ring, and everything that stands in it, is made up. The doors are widened for a car.
u: along the north front from its east end to the west; v: out of it to the north."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

PANEL, SOFFIT, BROWN, TAR, FRAME = 0xf0eee8, 0xd8d5cd, 0x4e4742, 0x55565c, 0x35373c           # (outside)
CREAM, PARQUET, BOARDS, TILE_, OLIVE, RUST, SAND, BLUE, STEEL_ = 0xefe8da, 0xcb9a62, 0xc8976a, 0xb9b0a3, 0x74805f, 0xb0604a, 0xd8b98a, 0x5b7fa6, 0x8d9296
NAME = os.path.join(ROOT, 'tools', 'rpl', 'blender', 'rapla.ttf')
MU, MV, Y, RING = 11.3, -23.2, 60.12, 63.05                               # (its middle; the floor; the ring's ceiling)
def octa(n, s, e, w, d):
    """An octagon round the middle: how far it reaches north, south, east and west, and d to its slanting sides. Its corners from the north side's east end on."""
    r = d * math.sqrt(2); p = box(e, s, w, n).intersection(Polygon([(MU + r, MV), (MU, MV + r), (MU - r, MV), (MU, MV - r)])); q = list(orient(p, -1).exterior.coords)[:-1]
    i = min(range(len(q)), key=lambda j: (round(-q[j][1], 2), q[j][0])); return q[i:] + q[:i]
OUTER, GROUND = octa(0, -46.2, -14.2, 36.8, 24.9), octa(-2.2, -44.0, -12.0, 34.6, 22.7)
STEP = [(octa(-8.0, -38.6, -6.6, 29.3, 17.3), 68.3, 67.85), (octa(-8.0, -35.9, -4.0, 26.6, 14.8), 69.6, 69.15), (octa(-13.0, -33.4, -1.5, 24.1, 12.3), 70.9, 70.45),
        (octa(-15.4, -30.9, 1.0, 21.6, 9.8), 72.15, 71.7), (octa(-18.0, -28.4, 3.5, 19.0, 7.3), 73.45, 73.0)]          # (each step of the roof: its outline, its top, its ceiling)
R0, LAN = 67.2, box(6.3, -26.0, 16.4, -20.6); R1 = STEP[0][0]
begin('okta', (-2524.8, 2772.8), (-2548.05, 2770.3), GROUND, Y, RING, 62.75, R0, city='rpl'); H.banked = True; thick(0.4); i, k = kit('in'), kit('shell')
side = lambda u, v, of=None: front(u, v, of or H.F)
N, S = side(MU, -2.2), side(MU, -44.0)
fore = gate('the forecourt', N, N.at(MU, 0), 4.4, 2.6, 'flat', far=3.0, wall=BROWN, trim=FRAME, inwall=CREAM, band=0.14, deep=0.3, leaf=False)
gard = gate('the garden', S, S.at(MU, 0), 4.4, 2.6, 'flat', far=3.0, wall=BROWN, trim=FRAME, inwall=CREAM, band=0.14, deep=0.3, leaf=False)

# ---------------------------------------------------------------- the ring: eight stretches round the hall
IN = octa(-2.6, -43.6, -11.6, 34.2, 22.3); part_of = {}
for a, b, c, d in zip(R1, R1[1:] + R1[:1], IN[1:] + IN[:1], IN):
    p = Polygon([a, b, c, d]); m = lerp(lerp(a, b, 0.5), lerp(c, d, 0.5), 0.5); q = ('n' if m[1] > -12 else 's' if m[1] < -34 else '') + ('e' if m[0] < 2 else 'w' if m[0] > 20 else ''); part_of[q] = p
    hall(p, 'lit slabs', lambda x, y: (TILE_, 0xc4bbae, 0xaea598)[(x * 2 + y) % 3], CREAM, 1.1); strip(i, lerp(lerp(a, d, 0.5), lerp(b, c, 0.5), 0.1), lerp(lerp(a, d, 0.5), lerp(b, c, 0.5), 0.9), RING - 0.02, 0.22, power=0.95)
strips_ = [Op(q.L * (j + 0.5) / n, 2.0, 61.85, 62.7, 'flat') for q in H.F for n in (round(q.L / 2.4),) for j in range(n)]; j = 0
for l in H.F:                                                            # (to the forecourt and the garden tall windows, elsewhere a strip over the bank)
    n = round(l.L / 2.4)
    if l in (N, S): ops = [Op(l.at(MU, 0) + e * (3.9 + 2.5 * t), 2.2, Y + 0.6, 62.55, 'flat') for e in (-1, 1) for t in range(3) if l.L / 2 > 3.9 + 2.5 * t + 1.2]
    else: ops = strips_[j:j + n]
    j += n
    for o in ops: window(l, o, BROWN, 0.12, FRAME, across=2, rows=9, sill=False, inwall=CREAM, din=0.25, power=0.8)
    ways_ = [fore] if l is N else [gard] if l is S else []
    face(l, ops + ways_, 59.4, 62.9, [(59.4, BROWN)]); lining(l, ops + ways_, Y, RING, CREAM, dado=(0.9, OAK2, 'lit boards'))

# ---------------------------------------------------------------- the hall: parquet, white walls with the upper corridor's lit windows, a ceiling of boards that climbs in five steps
hall(Polygon(R1), 'lit boards', PARQUET, None, 1.7); H.base = [(R1, Y, 67.75), (GROUND, Y, RING)]
wide = 5.0
for l in sides(R1):
    straight = abs(l.n[0]) > 0.98 or abs(l.n[1]) > 0.98; ops = [Op(l.at(MU, MV), wide, Y, 62.75, 'flat')] if straight else []
    arches(l, 0.4, ops, Y, RING, STEP[0][2], CREAM, trim=OLIVE, band=0.16, stop=66.9)
    w = Line(l.p(0, -0.4), l.p(l.L, -0.4), l.I[:2]); n = max(3, round((l.L - 2.0) / 1.9))
    for q in range(n):
        s = l.L / 2 + (q - (n - 1) / 2) * 1.9; o = Op(s, 1.6, 64.4, 66.3, 'flat'); sheet(i, 'lamp', w, o.poly(), (0xf3cf9f, 0xeabf98, 0xf0d9b4)[(q * 5 + n) % 3], 0.02, size=9, lit=True)
        for t in (-0.84, 0.0, 0.84): w.block(i, 'lit render', s + t - 0.04, s + t + 0.04, 0.02, 0.08, 64.36, 66.34, OLIVE, 'i')
        for y in (64.32, 65.7, 66.3): w.block(i, 'lit render', s - 0.88, s + 0.88, 0.02, 0.08, y, y + 0.07, OLIVE, 'i')
    if not straight: w.block(i, 'lit boards', 0.2, l.L - 0.2, 0.0, 0.05, Y, Y + 2.3, OAK, 'i')
IC = [Polygon(p).buffer(-0.4 if j == 0 else -0.3, join_style=2) for j, (p, _, _) in enumerate(STEP)]
for j, (g, (_, _, y)) in enumerate(zip(IC, STEP)):
    inner_ = IC[j + 1] if j + 1 < len(IC) else LAN
    tiles(i, 'lit boards', g.difference(inner_), y, 1.7, dim(BOARDS, 1.0 + 0.05 * j), -1)
    if j:                                                                 # (the step up to it: white, a row of windows under the roof)
        for l in sides(list(orient(g, 1).exterior.coords)[:-1]):
            w = Line(l.a, l.b, l.I[:2]); y0 = STEP[j - 1][2]; n = max(1, int((l.L - 0.4) / 1.35)); pan = [Op(l.L / 2 + (q - (n - 1) / 2) * 1.35, 1.1, y0 + 0.42, y0 + 1.02, 'flat') for q in range(n)]
            inner(w, pan, y0, y, CREAM); [sheet(i, 'lamp', w, o.poly(), mixed(DUSK[1], DUSK[2], 0.3 + 0.1 * j), -0.04, size=9, lit=True) for o in pan]
            H.lamps.append((*w.p(l.L / 2, 0.5), y0 + 0.7, 2.2))
for l in sides(list(LAN.exterior.coords)[:-1]): w = Line(l.a, l.b, l.I[:2]); inner(w, [], 73.0, 74.0, CREAM)
tiles(i, 'lamp', LAN, 74.0, 1.8, lambda a, b: mixed(0xc6cdea, 0xf0cfd6, 0.5 + 0.5 * math.sin(a * 0.9 + b * 0.5)), -1, lit=True)
for u in np.arange(6.3, 16.5, 1.44): i.box('lit render', u - 0.05, u + 0.05, -26.0, -20.6, 73.8, 73.99, CREAM, 't')
for u in (8, 11.3, 14.6): H.lamps.append((u, MV, 73.2, 9.0))
for j, (g, (_, _, y)) in enumerate(zip(IC, STEP)):                       # (lamps in the boards, round each step)
    q = g.buffer(-0.95, join_style=2)
    if j < 4:
        for l in sides(list(orient(q, 1).exterior.coords)[:-1]):
            n = max(1, round(l.L / 3.4))
            for t in range(n): u, v = l.p(l.L * (t + 0.5) / n); i.box('lamp', u - 0.16, u + 0.16, v - 0.16, v + 0.16, y - 0.05, y - 0.005, 0xfff3df, 't'); H.lamps.append((u, v, y - 0.4, 3.0))
for u in (-0.5, 11.3, 23.1): [H.lamps.append((u, v, 65.6, 9.0)) for v in (-32.0, MV, -14.4)]          # (their light where it is wanted: on the floor)

# the court's lines, a basket at each end, held out from the wall over the way; what an old school's gym has along its walls
def line_(shape, col, w=0.06, y=0.012):
    q = shape.buffer(w / 2, cap_style=2, join_style=2) if shape.geom_type == 'LineString' else shape.exterior.buffer(w / 2, join_style=2); tiles(i, 'lit render', q, Y + y, 2.4, col, 1)
WHITE_ = 0xf6f2ea; court = box(MU - 14, MV - 7.5, MU + 14, MV + 7.5); volley = box(MU - 9, MV - 4.5, MU + 9, MV + 4.5)
line_(court, WHITE_); line_(volley, BLUE, 0.05, 0.02); line_(LineString([(MU, MV - 7.5), (MU, MV + 7.5)]), WHITE_, 0.06, 0.016); line_(Point(MU, MV).buffer(1.8, 12), WHITE_); tiles(i, 'lit render', Point(MU, MV).buffer(1.74, 12), Y + 0.01, 1.2, RUST, 1)
for e in (-1, 1):
    u = MU + e * 14; key = box(min(u, u - e * 5.8), MV - 2.45, max(u, u - e * 5.8), MV + 2.45); tiles(i, 'lit render', key, Y + 0.008, 2.0, mixed(RUST, PARQUET, 0.45), 1); line_(key, WHITE_)
    line_(LineString([(u, MV - 6.6)] + [(u - e * (1.58 + 6.6 * math.sin(t)), MV - 6.6 * math.cos(t)) for t in np.linspace(0, math.pi, 17)] + [(u, MV + 6.6)]), WHITE_)
    b = MU + e * 12.8; bl = Line((b, MV - 0.9), (b, MV + 0.9), (-e, 0)); bl.block(i, 'lit render', 0, 1.8, -0.05, 0.0, Y + 2.9, Y + 3.95, 0xf2efe8); bl.block(i, 'lit render', 0.6, 1.2, 0.0, 0.012, Y + 3.05, Y + 3.5, RUST, 'i'); bl.block(i, 'lit render', 0.65, 1.15, 0.012, 0.02, Y + 3.1, Y + 3.45, 0xf2efe8, 'i')
    hp = lambda t, r, y: (b - e * (0.38 + r * math.sin(t)), MV + r * math.cos(t), y)
    for q in range(10): t0, t1 = 2 * math.pi * q / 10, 2 * math.pi * (q + 1) / 10; i.bar('lit render', hp(t0, 0.23, Y + 3.05), hp(t1, 0.23, Y + 3.05), 0.025, 0.025, 0xd0673f); i.bar('lit render', hp(t0, 0.23, Y + 3.04), hp(t0, 0.14, Y + 2.6), 0.012, 0.012, 0xf4f0e8)
    for s in (-0.75, 0.75): i.bar('lit render', (b + e * 0.05, MV + s, Y + 3.8), (MU + e * 17.45, MV + s, Y + 4.05), 0.08, 0.08, STEEL_); i.bar('lit render', (b + e * 0.05, MV + s, Y + 3.0), (MU + e * 17.45, MV + s, Y + 4.0), 0.06, 0.06, STEEL_)
HL = {('n' if l.n[1] > 0.6 else 's' if l.n[1] < -0.6 else '') + ('e' if l.n[0] < -0.6 else 'w' if l.n[0] > 0.6 else ''): Line(l.p(0, -0.4), l.p(l.L, -0.4), l.I[:2]) for l in sides(R1)}
for q in ('ne', 'sw'):                                                     # wall bars, mats rolled out before them
    l = HL[q]
    for c in (l.L / 2 + 2.3 * t for t in range(-2, 3)):
        for y in np.arange(Y + 0.3, Y + 2.7, 0.24): l.block(i, 'lit wood', c - 0.95, c + 0.95, 0.14, 0.18, y, y + 0.05, 0xd0a878, 'i')
        for d in (-0.98, 0.0, 0.98): l.block(i, 'lit wood', c + d - 0.03, c + d + 0.03, 0.05, 0.2, Y, Y + 2.8, 0xb98f60, 'i')
    for c in (l.L / 2 - 4.4, l.L / 2 + 4.4): l.block(i, 'lit render', c - 1.0, c + 1.0, 0.4, 1.7, Y, Y + 0.09, BLUE if q == 'ne' else RUST, 'b')
    post(*l.p(l.L / 2, 0.1), l.L / 2 - 0.4, 0.1, Y + 2.8, l.d)
for q in ('nw', 'se'):                                                     # long low benches; pennants over them
    l = HL[q]
    for c in (l.L / 2 - 3.7, l.L / 2, l.L / 2 + 3.7): bench(i, *l.p(c, 0.55), l.d, 3.4, OAK2)
    for t, c in enumerate((RUST, SAND, BLUE, OLIVE, RUST, SAND)): s = l.L / 2 + (t - 2.5) * 2.0; cutout(i, l, [(s - 0.5, 64.1), (s + 0.5, 64.1), (s, 62.75)], c, 0.05, 0.02, back=False)
l = HL['se']; u, v = l.p(3.2, 2.2); i.box('lit boards', u - 0.5, u + 0.5, v - 0.75, v + 0.75, Y, Y + 0.95, OAK2, 'b'); i.box('lit render', u - 0.42, u + 0.42, v - 0.8, v + 0.8, Y + 0.95, Y + 1.15, 0x9a5b44, 'b'); post(u, v, 0.55, 0.85, Y + 1.2)
l = HL['nw']; u, v = l.p(3.4, 2.2); [i.box('lit render', u - 1.0, u + 1.0, v - 0.6, v + 0.6, Y + 0.14 * t, Y + 0.14 * t + 0.13, (BLUE, 0x6d8fb4)[t % 2], 'b') for t in range(5)]; post(u, v, 1.05, 0.65, Y + 0.8)
for t in range(4): u, v = HL['ne'].p(7.0 + 1.3 * t, 3.0); i.bar('lit render', (u, v, STEP[0][2] if t in (0,) else 67.85), (u, v, Y + 3.2), 0.045, 0.045, SAND, ''); i.lathe('lit render', u, v, [(0.0, Y + 3.05), (0.09, Y + 3.12), (0.07, Y + 3.25)], SAND, 6, cap=False)
l = HL['n']; m = l.at(MU, 0); l.block(i, 'lit render', m - 2.0, m + 2.0, 0.02, 0.2, 62.98, 64.18, 0x2f3238, 'i'); [letters(i, l, m + a, y, t, h, c, 0.22, 'lamp', 0) for t, a, y, h, c in (('19', -1.35, 63.3, 0.6, 0xffc27a), ('77', 1.35, 63.3, 0.6, 0xffc27a), ('16:05', 0, 63.42, 0.36, 0xff9a86))]
l = HL['s']; letters(i, l, l.at(MU, 0), 63.05, 'RAPLA', 1.15, OLIVE, 0.05, 'lit paint', 0.05, font=NAME)

# ---------------------------------------------------------------- the ring's rooms: the lobby with a desk and the house in white under glass; pictures of its shapes; the cafe by the garden
def octagon(u, v, y, r, h, col): i.lathe('lit render', u, v, [(r, y), (r, y + h), (0.0, y + h)], col, 8, cap=False)
m = Line((3.6, -7.4), (7.4, -7.4), (0, 1)); counter(i, m, 0, m.L, OLIVE, 0xe0cba6, solid=True); letters(i, Line(R1[0], R1[1], (0, 1)), 2.6, 62.2, 'KEK 1977', 0.42, OLIVE, 0.05, 'lit paint', 0.04)
i.box('lit render', 17.3, 19.7, -6.5, -4.1, Y, Y + 0.8, CREAM, 'b'); i.box('lit render', 17.35, 19.65, -6.45, -4.15, Y + 0.8, Y + 0.82, 0x8fa07c, 'b'); post(18.5, -5.3, 1.25, 1.25, Y + 1.5)
for t, (r, h) in enumerate(((1.0, 0.24), (0.7, 0.31), (0.6, 0.38), (0.5, 0.45), (0.4, 0.51), (0.3, 0.57))): octagon(18.5, -5.3, Y + 0.82, r, h, dim(0xf6f3ec, 1.0 - 0.03 * (t % 2)))
for q, c in ((part_of['ne'], RUST), (part_of['nw'], OLIVE)): p = q.centroid; r = math.sqrt(0.5); sofa(i, p.x + (1.5 if p.x > MU else -1.5), p.y + 1.5, (r, -r if p.x > MU else r), 2.4, c); plant(i, p.x + (4.3 if p.x > MU else -4.3), p.y - 1.4, 1.6)
def rings(col, bg):                                                      # (a picture: the house's own eight corners, one in another)
    def f(a, b):
        x, y = abs(a - 0.5) * 2, abs(b - 0.5) * 2; r = max(x, y, (x + y) * 0.72); return bg if r > 0.9 else mixed(col, 0xf6f0e2, 0.85 if int(r * 5) % 2 else 0.1)
    return f
for q, cols in (('e', (RUST, OLIVE)), ('w', (BLUE, SAND))):              # (on the hall's own wall, either side of the way)
    l = next(l for l in sides(R1) if (l.n[0] < -0.98 if q == 'e' else l.n[0] > 0.98)); m = l.at(MU, MV)
    for e, c in zip((-1, 1), cols): panel(i, l, m + e * 4.55, Y + 0.95, 1.7, 1.7, CREAM, OAK2, 0.02, pic=rings(c, 0xe8dcc6))
for q, c in (('se', SAND), ('sw', RUST), ('ne', BLUE), ('nw', OLIVE)):
    l = next(l for l in sides(R1) if (l.n[0] < -0.6) == (q[1] == 'e') and (l.n[1] > 0.6) == (q[0] == 'n') and abs(l.n[0]) < 0.9 and abs(l.n[1]) < 0.9)
    for t in (-4.2, 0.0, 4.2): panel(i, l, l.L / 2 + t, Y + 1.0, 1.5, 1.5, CREAM, OAK2, 0.02, pic=rings(mixed(c, BLUE, 0.3 * (t > 0)), 0xe8dcc6))
c = Line((3.0, -39.3), (7.6, -39.3), (0, -1)); counter(i, c, 0, c.L, OAK, 0x3c3e44, solid=True); back = next(l for l in sides(R1) if l.n[1] < -0.98); s0 = back.at(5.3, 0)
back.block(i, 'lit paint', s0 - 2.2, s0 + 2.2, 0.02, 0.08, Y + 1.75, Y + 2.6, 0x3a3d38, 'i'); letters(i, back, s0, Y + 2.0, 'KOHVIK', 0.42, 0xfff0d8, 0.1, 'lamp', 0, BOLD, True)
for u, v, c in ((16.0, -41.6, RUST), (18.6, -40.4, OLIVE), (part_of['sw'].centroid.x - 1.4, part_of['sw'].centroid.y - 2.4, SAND), (part_of['sw'].centroid.x + 1.4, part_of['sw'].centroid.y + 0.6, RUST), (part_of['se'].centroid.x + 1.2, part_of['se'].centroid.y - 2.2, OLIVE)): cafe(i, u, v, c)
for q in ('se',): p = part_of[q].centroid; plant(i, p.x - 3.4, p.y + 4.0, 1.5)
solid(RING)

# ---------------------------------------------------------------- outside: the upper floor on its overhang, a ribbon of windows round it; the roof in five steps to the glass on top
for a, b, c, d in zip(OUTER, OUTER[1:] + OUTER[:1], GROUND[1:] + GROUND[:1], GROUND): tiles(k, 'concrete', Polygon([a, b, c, d]), 62.9, 6, SOFFIT, -1)
for l in sides(OUTER):
    south = l.n[1] < -0.98; m = l.at(MU, 0); n = round((l.L - 0.6) / 1.62); g = [Op(l.L / 2 + (q - (n - 1) / 2) * 1.62, 1.3, 64.55, 65.5, 'flat') for q in range(n)]
    if south: g = [o for o in g if abs(o.s - m) > 5.2] + [Op(m + (q - 5.5) * 0.82, 0.62, 63.5, 66.2, 'flat') for q in range(12)]
    for q, o in enumerate(g): window(l, o, PANEL, 0.14 if o.w > 1 else 0.3, FRAME, across=1, rows=9, sill=False, seen=False, glass=0x9a7f62 if (q * 7 + n) % 5 == 0 else WIN)
    p = max(1, round(l.L / 3.24)); ends = [l.L * q / p for q in range(p + 1)]
    for a, b in zip(ends, ends[1:]): face(l, g, 62.9, R0 + 0.35, [(62.9, dim(PANEL, 0.965 + 0.05 * rnd.random()))], s0=a, s1=b, size=1.7)
    l.block(k, 'concrete', 0, l.L, 0.0, 0.05, 62.9, 63.0, 0xd9d6ce, 'iaz')
    if abs(l.n[1]) > 0.98: wall(l.p(0), l.p(l.L), l.n, R0, 62.85)
    else: wall(l.p(0), l.p(l.L), l.n, R0)
n_ = side(MU, 0, sides(OUTER)); letters(k, n_, n_.at(MU, 0), 63.3, 'OKTA CENTRUM', 0.62, 0x3a3d42, 0.03, 'paint', 0.08)
for a, b in ((OUTER[0], GROUND[0]), (OUTER[1], GROUND[1]), (OUTER[4], GROUND[4]), (OUTER[5], GROUND[5])):          # (concrete cheeks that hold the bank beside both entrances)
    l = Line(a, b, (1, 0)); l.block(k, 'concrete', 0, l.L, -0.12, 0.12, 59.4, 62.9, dim(BROWN, 1.5), 'tb'); both(a, b, l.n, 62.85)
roof(OUTER, R0, R0 + 0.35, TAR, PANEL, wallcol=PANEL)
low = R0
for j, (p, y, _) in enumerate(STEP):
    roof(p, y, y + 0.35, TAR, PANEL, wallcol=PANEL)
    for l in sides(p):
        glazed = j == 0 and l.n[1] > 0.98; w = 0.95 if glazed else 1.35; n = max(1, int((l.L - 0.5) / w)); g = [Op(l.L / 2 + (q - (n - 1) / 2) * w, w - (0.12 if glazed else 0.3), low + 0.18, low + (0.98 if glazed else 0.72), 'flat') for q in range(n)] if j < 3 else []
        for o in g: window(l, o, PANEL, 0.1, FRAME, across=1, rows=9, sill=False, seen=False)
        face(l, g, low - 0.05, y + 0.35, [(0, PANEL)], size=40)
    storey(p, low); low = y
for l in sides(list(LAN.exterior.coords)[:-1]): face(l, [], low - 0.05, 74.05, [(0, PANEL)], size=40)
storey(list(LAN.exterior.coords)[:-1], low); H.roofs.append(dict(p=list(LAN.exterior.coords)[:-1], y=74.3)); u0, v0, u1, v1 = LAN.bounds; skylight([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 74.0, 0.7, 0.12)
for u, v, w in ((-8.5, -14.0, 1.1), (31.5, -33.0, 1.4), (20.0, -42.6, 0.9)): k.box('metal', u, u + w, v, v + w, R0, R0 + 0.8, 0xc3c6ca, 'b')
for e in (-1, 1):                                                         # (the red bed before the garden door: an open middle for the path)
    a, b = sorted((MU + e * 3.1, MU + e * 7.4)); k.box('concrete', a, b, -47.6, -46.7, 59.4, 60.5, 0xcfccc4, 'b')
    for u in np.arange(a + 0.35, b, 0.42): [leaves(k, u + 0.2 * rnd.random(), -47.15 + 0.3 * (rnd.random() - 0.5), 60.35, 0.62, 5, 'paint')]
    for u in np.arange(a + 0.2, b, 0.3): v = -47.15 + 0.5 * (rnd.random() - 0.5); z = 60.75 + 0.2 * rnd.random(); k.box('paint', u - 0.08, u + 0.08, v - 0.08, v + 0.08, z, z + 0.1, dim(0xc4574f, 0.85 + 0.3 * rnd.random()), 'b')
    post((a + b) / 2, -47.15, (b - a) / 2, 0.45, 60.9)
H.hide = Polygon(OUTER).buffer(0.7, join_style=2)
finish(ground=60.0, free=Polygon(OUTER).buffer(1, join_style=2), power=1.3)
