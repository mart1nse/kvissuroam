"""Rapla's railway station from inside: its waiting hall under the open roof and the café beside it, both driven into. Run: <venv python> tools/rpl/blender/jaamin.py, then places.py jaam

Its outside is places.py's, the doorways cut in it there. The three doors are the real ones, off street photographs: the street's in the gabled porch, the one across from it
to the track under the yellow lattice, and the last of the track's side; each is some 2.9 m wide where the real one is 1.2. No plan was found: that the hall lies between
the first two follows from them, the café and all that stands inside is made up after waiting rooms of its age (1900)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from sights import *                                                   # noqa: E402,F403

BRICK, CREAM, GREEN, TIMBER, DOORC, FLOOR2 = 0x9e4836, 0xf0e7d3, 0x6f8f7c, 0x9a6b45, 0x6d4a36, 0xb9a58c
RAPLA_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rapla.ttf')   # (that word is always in this one)
RIM = [(-559.45, 3309.85), (-552.34, 3321.01), (-554.35, 3322.30), (-552.15, 3325.80), (-550.07, 3324.50), (-544.64, 3333.04), (-533.45, 3326.0), (-546.80, 3304.85), (-552.55, 3308.50), (-553.90, 3306.35)]
Y, EAVE = 62.12, 64.9
begin('jaam', RIM[0], RIM[1], [(0, 0), (1, 0), (1, -1)], Y, 68.4, 6.2, 70.0, city='rpl'); PTS = [uv(*p) for p in RIM]
begin('jaam', RIM[0], RIM[1], PTS, Y, 68.4, 6.2, 70.0, city='rpl')         # (u: along the street's front to the south, v: out to the street)
kept(); thick(0.4); i = kit('in'); over = roof_over(6176, -546, 3318, 40); IN = H.poly.buffer(-0.4, join_style=2)
W1, PS, PF, PN, W2, G2, T, G1, L1, L2 = H.F; V0 = min(p[1] for p in PTS); RID = V0 / 2
vault_ = lambda u, v: EAVE + 0.5 * max(0.0, min(-v, v - V0) - 0.4)       # (the roof's own timber: open up to the ridge)
street = gate('the street', PF, 1.95, 2.8, 2.75, 'flat', far=2.2, wood=DOORC, trim=None, wall=BRICK, inwall=CREAM, leaf=False, deep=0.25)
track = gate('the track', T, 13.0, 2.9, 2.75, 'flat', far=1.7, wood=DOORC, trim=None, wall=BRICK, inwall=CREAM, deep=0.25)
second = gate('the café', T, 4.6, 2.9, 2.75, 'flat', far=1.7, wood=DOORC, trim=None, wall=BRICK, inwall=CREAM, deep=0.25)

# ---------------------------------------------------------------- the rooms: the hall, its porch, the café south of it; the ticket office is behind the hall's north wall
U1, U2 = 4.8, 19.1; HALL_ = IN.intersection(box(U1, -20, U2, 0)); PORCH = IN.intersection(box(12, -0.4, 19, 3)); CAFE = IN.intersection(box(U2 + 0.3, -20, 30, 0))
checks = lambda a, b: (0xd8cdb8, 0x9f8c78)[(a + b) % 2]
hall(HALL_, 'lit slabs', checks, None, 0.8, cy=65.9); vault(HALL_.intersection(box(0, RID, 30, 0)), vault_, 1.6, CREAM, 'lit boards'); vault(HALL_.intersection(box(0, -20, 30, RID)), vault_, 1.6, CREAM, 'lit boards'); under(over, 'the hall', HALL_, vault_, 1.0)
hall(PORCH, 'lit slabs', checks, None, 0.8, cy=65.4); PC = 65.1; tiles(i, 'lit boards', PORCH, PC, 1.2, CREAM, -1); under(over, 'the porch', PORCH, PC, 0.5)
hall(CAFE, 'lit boards', FLOOR2, None, 1.6, cy=65.9); vault(CAFE.intersection(box(0, RID, 30, 0)), vault_, 1.6, CREAM, 'lit boards'); vault(CAFE.intersection(box(0, -20, 30, RID)), vault_, 1.6, CREAM, 'lit boards')

# the walls: cream over a green dado of boards, the station's own tall windows
dado = (1.1, GREEN, 'lit boards'); gab = lambda l, a, b: [(s, vault_(*l.p(s, -0.4))) for s in sorted({a, b, *([l.at(l.a[0], RID)] if abs(l.d[1]) > 0.5 and a < l.at(l.a[0], RID) < b else [])})]
wins = {id(W1): [6.2, 8.05, 9.9, 11.75], id(W2): [1.5, 3.8, 6.1, 8.5], id(G2): [3.3, 9.6], id(T): [1.7, 7.4, 10.2, 15.8, 18.6]}; ops = {}
for l in (W1, W2, G2, T):
    ops[id(l)] = [Op(s, 1.0, Y + 0.8, Y + 2.8, 'flat') for s in wins[id(l)]]
    for o in ops[id(l)]: window(l, o, CREAM, frame=0xf4f3f0, across=2, rows=1.3, out=False, inwall=CREAM, din=0.2, power=0.7)
for l, a, b, d in ((W1, U1, 13.05, []), (W2, 0.35, W2.at(U2, 0), []), (W2, W2.at(U2 + 0.3, 0), W2.L - 0.4, []), (T, T.at(U2, V0), T.at(U1, V0), [track]), (T, 0.4, T.at(U2 + 0.3, V0), [second]), (G2, 0.4, G2.L - 0.4, [])):
    lining(l, [o for o in ops[id(l)] if a < o.s < b] + d, Y, gab(l, a, b), CREAM, s0=a, s1=b, dado=dado)
for l in (PS, PN): lining(l, [], Y, PC, CREAM, dado=dado, s0=0.0 if l is PS else 0.4, s1=l.L - 0.4 if l is PS else l.L)
lining(PF, [street], Y, PC, CREAM, dado=dado)
z = Line((PTS[1][0] - 0.1, -0.4), (W2.a[0] + 0.45, -0.4), (0, -1)); porch_ = Op(z.at(PTS[2][0] + 2.0, 0), 3.2, Y, Y + 2.85, 0.35); inner(z, [porch_], Y, EAVE, CREAM); edge(i, 'lit wood', z, porch_.pts(), 0.02, -0.12, DOORC, foot=False)

# the wall to the ticket office: three round ticket windows in a wooden front, the clock over them; the wall to the café: a wide arch
A = Line((U1, V0 + 0.2), (U1, 0), (1, 0)); top = [(0, vault_(0, V0 + 0.4)), (A.at(0, RID), vault_(0, RID)), (A.L, vault_(0, -0.4))]; kiosk = [Op(A.at(0, RID + d), 1.15, Y + 1.0, Y + 2.35) for d in (-2.1, 0.0, 2.1)]; door_ = Op(A.at(0, -1.7), 1.0, Y, Y + 2.2, 'flat')
inner(A, kiosk + [door_], Y, top, CREAM, dado=dado); a, b = kiosk[0].s - 1.1, kiosk[2].s + 1.1
A.sheet(i, 'lit boards', door_.s - 0.5, door_.s + 0.5, Y, Y + 2.2, DOORC); front_ = box(a, Y, b, Y + 2.85).difference(unary_union([o.poly() for o in kiosk])); sheet(i, 'lit boards', A, front_, 0x8a5e3e, 0.1); edge(i, 'lit wood', A, [(a, Y), (b, Y), (b, Y + 2.85), (a, Y + 2.85)], 0, 0.1, 0x7c5236, into=False)
A.block(i, 'lit wood', a - 0.1, b + 0.1, 0.0, 0.26, Y + 2.85, Y + 3.0, 0x7c5236); A.block(i, 'lit wood', a, b, 0.1, 0.42, Y + 0.94, Y + 1.0, 0xc79a6b); post(U1 + 0.2, RID, 0.2, (b - a) / 2, Y + 1.0)
for o in kiosk:
    sheet(i, 'lamp', A, o.poly(), lambda u, v, y: mixed(0xf3c98c, 0xf9e6c0, (y - Y - 1) / 1.35), -0.25, lit=True); edge(i, 'lit wood', A, o.pts(), 0.13, -0.25, 0x7c5236); H.lamps.append((*A.p(o.s, 0.4), Y + 1.8, 0.7))
    for x in np.linspace(o.s - 0.38, o.s + 0.38, 5): i.bar('lit render', A.P(x, 0.02, Y + 1.0), A.P(x, 0.02, Y + 1.8), 0.02, 0.02, BRASS)
    A.block(i, 'lit render', o.s - 0.57, o.s + 0.57, 0.0, 0.04, Y + 1.78, Y + 1.82, BRASS)
letters(i, A, (a + b) / 2 - width('PILETID', 0.34) / 2, Y + 2.45, 'PILETID', 0.34, 0xffe2ae, 0.13, 'lamp', 0.02)
def clock(l, s, y, r=0.55):
    """The station's clock: a white face in a green ring, a quarter past seven."""
    c = Op(s, 2 * r, y - r, y + r, 'disc', 14); d = Op(s, 2 * r + 0.18, y - r - 0.09, y + r + 0.09, 'disc', 14); sheet(i, 'lit render', l, d.poly(), 0x4f6f60, 0.14, size=9); edge(i, 'lit render', l, d.pts(), 0.0, 0.14, 0x4f6f60, into=False); sheet(i, 'lamp', l, c.poly(), 0xfaf2df, 0.15, size=9, lit=True)
    for q in range(12): x, z_ = math.sin(q * math.pi / 6), math.cos(q * math.pi / 6); i.bar('lit render', l.P(s + x * r * 0.8, 0.165, y + z_ * r * 0.8), l.P(s + x * r * 0.93, 0.165, y + z_ * r * 0.93), 0.035, 0.02, 0x3a3437)
    for q, n in ((7.25 / 12, 0.52), (0.25, 0.78)): x, z_ = math.sin(q * 2 * math.pi), math.cos(q * 2 * math.pi); i.bar('lit render', l.P(s, 0.175, y), l.P(s + x * r * n, 0.175, y + z_ * r * n), 0.045, 0.02, 0x2f2a2d)
    H.lamps.append((*l.p(s, 0.6), y, 0.6))
clock(A, A.at(0, RID), Y + 4.05)
B = Line((U2, 0), (U2, V0 + 0.2), (-1, 0)); arch_ = Op(B.at(U2, -6.3), 4.2, Y, Y + 3.35, 0.7); top = [(0, vault_(0, -0.4)), (B.at(0, RID), vault_(0, RID)), (B.L, vault_(0, V0 + 0.4))]
arches(B, 0.3, [arch_], Y, top, [(0, vault_(0, -0.4)), (B.at(0, RID), vault_(0, RID)), (B.L, vault_(0, V0 + 0.4))], CREAM, trim=0x8a5e3e, band=0.18); hall([B.p(arch_.s - 2.1, 0.01), B.p(arch_.s + 2.1, 0.01), B.p(arch_.s + 2.1, -0.31), B.p(arch_.s - 2.1, -0.31)], 'lit wood', DOORC, None, 1.2, first=True)
letters(i, B, arch_.s - width('KOHVIK', 0.42) / 2, Y + 3.75, 'KOHVIK', 0.42, 0xa8423f, 0.05, 'lit paint', 0.05)

# ---------------------------------------------------------------- the hall: its beams, lamps, benches back to back, the stove, a luggage cart, pictures of trains, the board of departures
def beams(u):
    """The roof's timber, high enough for whoever looks over a car: two rafters from the walls to the ridge, a collar between them, a post on it."""
    w, c, y = -0.42, 2.7, EAVE + 1.15; f = lambda v: vault_(u, v) - 0.12
    for a_, b_ in ((w, RID), (V0 - w, RID)): i.bar('lit wood', (u, a_, f(a_)), (u, b_, f(b_)), 0.18, 0.2, TIMBER, 'az'); i.bar('lit wood', (u, a_ + (0.03 if a_ < RID else -0.03), EAVE - 0.55), (u, a_ + (0.9 if a_ < RID else -0.9), f(a_ + (0.9 if a_ < RID else -0.9))), 0.12, 0.12, TIMBER, 'az')
    i.bar('lit wood', (u, -c, y), (u, V0 + c, y), 0.17, 0.2, TIMBER, 'az'); i.bar('lit wood', (u, RID, y), (u, RID, f(RID)), 0.14, 0.14, TIMBER, 'az')
for u in (7.6, 10.4, 13.2, 16.0, 21.9): beams(u)
def lamp_(u, v, y, up, col=0x4f6f60):
    """An enamel shade on its rod."""
    i.lathe('lit render', u, v, [(0.34, y), (0.3, y + 0.08), (0.1, y + 0.24), (0.05, y + 0.36)], col, 12, cap=False); i.lathe('lamp', u, v, [(0.0, y - 0.03), (0.16, y), (0.3, y + 0.03)], 0xfff0d2, 10, cap=False); i.bar('lit render', (u, v, y + 0.3), (u, v, up), 0.025, 0.025, 0x3a3437, 'az'); H.lamps.append((u, v, y - 0.5, 2.6))
for u in (9.0, 14.6): [lamp_(u, v, Y + 3.0, vault_(u, v)) for v in (-3.4, -9.8)]
for v in (-3.6, -9.6): lamp_(21.9, v, Y + 2.75, vault_(21.9, v), 0xa8423f)
lamp_(15.3, 0.9, Y + 2.35, PC)
def seats(u, v0, v1):
    """The waiting room's bench: slats bent to a back, one on each side of it."""
    for w in (-1, 1):
        l = Line((u, v0), (u, v1), (w, 0))
        for a_, y_, z_ in ((0.12, 0.44, 0.0), (0.24, 0.43, 0.0), (0.36, 0.42, 0.0), (0.48, 0.44, 0.0)): l.block(i, 'lit wood', 0, l.L, a_, a_ + 0.1, Y + y_, Y + y_ + 0.035, 0xb98752)
        for y_, o_ in ((0.56, 0.1), (0.7, 0.07), (0.84, 0.04), (0.98, 0.0)): l.block(i, 'lit wood', 0, l.L, o_, o_ + 0.035, Y + y_, Y + y_ + 0.11, 0xb98752, 'i')
        for s in (0.05, l.L / 2, l.L - 0.1): l.block(i, 'lit render', s, s + 0.05, 0.0, 0.56, Y, Y + 0.42, 0x3a4a44, 't'); l.block(i, 'lit render', s, s + 0.05, 0.0, 0.05, Y + 0.42, Y + 1.1, 0x3a4a44, '')
    post(u, (v0 + v1) / 2, 0.58, (v1 - v0) / 2, Y + 1.0)
seats(8.6, -5.0, -1.4); seats(8.6, -11.6, -8.2); seats(11.0, -5.0, -1.4)
u, v = 17.9, -11.6                                                      # (the stove: green tiles, a crown, brass doors)
i.box('lit pavers', u - 0.55, u + 0.55, v - 0.55, v + 0.55, Y, Y + 0.35, 0x4f7566); i.box('lit pavers', u - 0.48, u + 0.48, v - 0.48, v + 0.48, Y + 0.35, Y + 2.3, 0x6a9a86); i.box('lit render', u - 0.6, u + 0.6, v - 0.6, v + 0.6, Y + 2.3, Y + 2.45, 0x4f7566); i.box('lit pavers', u - 0.4, u + 0.4, v - 0.4, v + 0.4, Y + 2.45, Y + 2.75, 0x6a9a86)
i.box('lit render', u - 0.22, u + 0.22, v + 0.48, v + 0.53, Y + 0.5, Y + 0.95, BRASS); i.box('lamp', u - 0.13, u + 0.13, v + 0.53, v + 0.54, Y + 0.6, Y + 0.82, 0xffa860); i.tube('lit render', [(u, v, Y + 2.7), (u, v, Y + 3.6), (u, v - 0.7, Y + 4.0)], 0.09, 0x3a3437, 8); H.lamps.append((u, v + 1.0, Y + 0.6, 0.5)); post(u, v, 0.58, 0.58, Y + 2.7)
u, v = 17.6, -2.2                                                       # (the cart: two wheels, a handle, cases)
i.box('lit boards', u - 0.95, u + 0.95, v - 0.5, v + 0.5, Y + 0.5, Y + 0.58, 0x8a5e3e); [i.tube('lit render', [(u + a_ + 0.3 * math.cos(q), v + b_, Y + 0.3 + 0.3 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 13)], 0.035, 0x3a4a44, 5) for a_ in (-0.6, 0.6) for b_ in (-0.45, 0.45)]
i.tube('lit render', [(u + 0.9, v - 0.4, Y + 0.55), (u + 1.15, v - 0.4, Y + 1.15), (u + 1.15, v + 0.4, Y + 1.15), (u + 0.9, v + 0.4, Y + 0.55)], 0.025, 0x3a4a44, 5)
for a_, b_, w_, d_, z0, z1, c in ((-0.85, -0.42, 0.75, 0.5, 0.58, 0.82, 0xa8685a), (-0.05, -0.4, 0.8, 0.45, 0.58, 0.9, 0x7a6248), (-0.75, -0.38, 0.6, 0.42, 0.82, 1.02, 0xd9b27a), (0.05, 0.1, 0.7, 0.34, 0.58, 1.05, 0x5f7f86), (-0.8, 0.14, 0.62, 0.3, 0.58, 0.98, 0xb9936a)):
    i.box('lit render', u + a_, u + a_ + w_, v + b_, v + b_ + d_, Y + z0, Y + z1, c, 'b')
    for x in (0.16, 0.76): i.box('lit render', u + a_ + w_ * x, u + a_ + w_ * x + 0.05, v + b_ - 0.008, v + b_ + d_ + 0.008, Y + z0, Y + z1 + 0.008, dim(c, 0.6), 'b')
post(u, v, 1.1, 0.55, Y + 1.1)
def train(l, s, y, w, col, sky_, steam=False):
    """A framed picture of a train: sky, a field, a carriage or an engine with its steam."""
    h = w * 0.58; panel(i, l, s, y, w, h, sky_, 0x7c5236, 0.0, pic=lambda a_, b_: mixed(0xf1d2ad, sky_, min(1, b_ * 1.2)) if b_ > 0.3 else 0x93a578); q = lambda a_, b_, c_, d_, c, o: l.sheet(i, 'lit render', s + w * (a_ - 0.5), s + w * (c_ - 0.5), y + h * b_, y + h * d_, c, o)
    q(0.0, 0.2, 1.0, 0.24, 0x5a4f4a, 0.06); q(0.12, 0.27, 0.95 if not steam else 0.6, 0.6, col, 0.065); q(0.12, 0.27, 0.95 if not steam else 0.9, 0.33, dim(col, 0.6), 0.07)
    if steam: q(0.6, 0.27, 0.88, 0.5, dim(col, 0.8), 0.07); q(0.8, 0.5, 0.85, 0.68, 0x3a3437, 0.07); [sheet(i, 'lit render', l, Op(s + w * (0.32 - 0.13 * n), w * (0.1 + 0.03 * n), y + h * (0.7 + 0.05 * n), y + h * (0.7 + 0.05 * n) + w * (0.1 + 0.02 * n), 'disc', 6).poly(), 0xf4ece2, 0.072 + 0.003 * n, size=9) for n in range(3)]
    for n in range(5 if not steam else 3): q(0.18 + n * 0.15, 0.42, 0.27 + n * 0.15, 0.54, 0xf6dfae, 0.075)
sT = lambda u_: T.at(u_, V0); IT, IW = Line(T.p(0, -0.42), T.p(T.L, -0.42), (-T.n[0], -T.n[1])), Line(W1.p(0, -0.42), W1.p(W1.L, -0.42), (0, -1)); train(IT, IT.at(18.2 - 1.0, V0), Y + 1.55, 1.15, 0xd9743c, 0x9fb4d0); train(IT, IT.at(6.1, V0), Y + 1.5, 1.5, 0x4f6f60, 0xc3b6d6, True)
IB = Line((U2 - 0.02, -0.4), (U2 - 0.02, V0 + 0.4), (-1, 0)); train(IB, IB.at(0, -11.3), Y + 3.0, 1.3, 0xa8423f, 0xb7c3d8, True); train(IB, IB.at(0, -1.8), Y + 1.55, 1.7, 0xd9743c, 0xb7c3d8)

u, l = 13.0, Line((13.0, -7.3), (13.0, -4.7), (1, 0))                    # (the board of departures hangs from a beam, both ways)
for n in (l, Line((12.9, -4.7), (12.9, -7.3), (-1, 0))):
    n.block(i, 'lit render', 0, n.L, -0.05, 0.0, Y + 3.05, Y + 3.95, 0x2f3a38, ''); letters(i, n, n.L - 0.12 - width('RAPLA', 0.15, RAPLA_), Y + 3.72, 'RAPLA', 0.15, 0xf4ead2, 0.01, 'lamp', 0.0, font=RAPLA_)
    for j, (h_, t) in enumerate((('07.32', 'TALLINN'), ('08.05', 'VILJANDI'), ('09.14', 'TÜRI'), ('10.32', 'TALLINN'))): letters(i, n, n.L - 0.12 - width(h_, 0.085), Y + 3.5 - 0.13 * j, h_, 0.085, 0xffc46a, 0.01, 'lamp', 0.0); letters(i, n, n.L - 0.62 - width(t, 0.085), Y + 3.5 - 0.13 * j, t, 0.085, 0xffc46a, 0.01, 'lamp', 0.0)
for v_ in (-7.0, -5.0): i.bar('lit render', (12.95, v_, Y + 3.95), (12.95, v_, vault_(12.95, v_)), 0.03, 0.03, 0x3a3437, 'az')
for u_, v_ in ((12.1, -12.3), (6.0, -12.2), (18.5, -3.7)): plant(i, u_, v_, 1.6)

# ---------------------------------------------------------------- the café: a counter along its end wall, shelves behind it, round tables by the windows
E = Line((PTS[6][0] - 1.55, -10.2), (PTS[6][0] - 1.55, -3.8), (-1, 0)); counter(i, E, 0, E.L, 0x6f8f7c, 0xc79a6b, solid=True)
for n, s in enumerate((0.5, 1.4, 2.3)): E.block(i, 'lamp' if n == 1 else 'lit render', s, s + 0.7, -0.25, 0.25, Y + 1.0, Y + 1.42, (0xb9bcc4, 0xffe3b4, 0x9aa0aa)[n], 'b')
l = Line(G2.p(0, -0.44), G2.p(G2.L, -0.44), (-G2.n[0], -G2.n[1]))
for j in range(3):
    s0, s1 = sorted((l.at(l.a[0], -8.1), l.at(l.a[0], -5.0))); l.block(i, 'lit wood', s0, s1, 0.0, 0.3, Y + 1.25 + 0.42 * j, Y + 1.29 + 0.42 * j, 0x8a5e3e)
    for q in np.arange(s0 + 0.12, s1 - 0.1, 0.19): r = 0.045 + 0.03 * rnd.random(); i.lathe('lit render', *l.p(q, 0.15), [(r, Y + 1.29 + 0.42 * j), (r, Y + 1.29 + 0.42 * j + 0.1 + 0.16 * rnd.random()), (r * 0.5, Y + 1.58 + 0.42 * j)], rnd.choice((0xd9b27a, 0xa8685a, 0x7f9f8c, 0xefe4cd, 0x7a6248)), 7)
l.sheet(i, 'lit render', s0 + 0.2, s1 - 0.2, Y + 2.62, Y + 3.5, 0x3b4642, 0.03); [letters(i, l, (s0 + s1 - width(t, 0.17)) / 2, Y + y_, t, 0.17, 0xf4ead2, 0.04, 'lit paint', 0.0) for t, y_ in (('KOHV  2.80', 3.18), ('PIRUKAS  1.90', 2.9))]
for u_, v_, c in ((20.5, -1.7, 0xa8423f), (22.7, -1.7, 0x6f8f7c), (20.4, -11.7, 0x6f8f7c)): cafe(i, u_, v_, c)
finish(power=1.25)
