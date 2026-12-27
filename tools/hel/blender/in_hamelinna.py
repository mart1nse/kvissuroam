"""Inside Häme Castle (Hämeen linna), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is hamelinna.py, whose two
doorways stand open at the same places.

What is known (the building history of Senate Properties, 2010; its old plans; photographs): the keep is a square of some 34 m with a court in its middle open to the sky and
halls all round it, walls of rough grey stone below and brick above, brick arches and vaults, floors of brick tiles; an old doorway with a round head in the middle of its south-east
side; upstairs the King's Hall, two aisles of white star vaults on octagonal pillars down its middle; an arcade of white arches with niches behind them, a floor
of bricks and a ceiling of pine, where the harnesses stand; a white hall under beams with seats in its deep windows and a hooded hearth; oak tables; a court with cobbles and white blind arches.
What is guessed: a car cannot climb to the second floor, so the King's Hall stands on the ground floor here; the floor is one level all through; the
openings from hall to hall and into the court are wide enough for a car; the second door, to the yard at the lake, is there so that one can drive out again.
u: to the south-east, v: to the south-west, 0 0 in the court's middle at (2283.3, 94).
Run: /tmp/bv/bin/python tools/hel/blender/in_hamelinna.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

GRAN, GRAN2, BRICK, BRICK2, WHITE_, TILE, TILE2, OAK_, INK_, STEEL_, LIN = 0x9d958e, 0x8b847f, 0xa8604a, 0xb87258, 0xeae5dc, 0xa56a50, 0x96604a, 0x6d4a33, 0x26262b, 0xa9afb8, 0xf6ead0
FL = -8.3; HO, HI, CO, CI = 17.2, 14.7, 7.8, 6.7; TOP = FL + 7.5; YC = -1.0                                  # (its outer face, the halls' outer wall, their wall to the court, the court's own face)
a = math.radians(43.5); begin('hamelinna', (2283.3, 94.0), (2283.3 + math.cos(a), 94.0 + math.sin(a)), [(HO, HO), (HO, -HO), (-HO, -HO), (-HO, HO)], FL, TOP, FL + 2.9, 9.0, city='hml'); k = kit('in'); H.bright = 0.33
H.base = [(P, FL, TOP) for P in ([(CI, -HO), (HO, -HO), (HO, HO), (CI, HO)], [(-HO, -HO), (-CI, -HO), (-CI, HO), (-HO, HO)], [(-CI, CI), (CI, CI), (CI, HO), (-CI, HO)], [(-CI, -HO), (CI, -HO), (CI, -CI), (-CI, -CI)])]
H.cut.append(([(HO - 0.7, -HO + 0.7), (HO - 0.7, HO - 0.7), (-HO + 0.7, HO - 0.7), (-HO + 0.7, -HO + 0.7)], FL - 0.45))      # (the slope it stands in ends at its walls)
MIX = lambda *c: (lambda i, j: c[(i * 5 + j * 3) % len(c)]); CLAY = MIX(TILE, TILE2, 0xb07658, 0x9d6549)
DW, DS, DR = 3.7, 2.45, 1.85                                                # (its doorways: how wide, how high their sides, their heads)
se = door('the old doorway', (HO, 0), DW, 3.6, FL + 3.0); ne = door('the lakeside doorway', (0, -HO), DW, 3.6, FL + 3.0)
for d in (se, ne): gate(d, arch(d['s'], DW, FL, FL + DS, DR), OAK_, HO - HI, GRAN2, leaves='flat')


def room(u0, v0, u1, v1, opens=(), top=FL + 6):
    """Four walls of a hall seen from inside: opens (side 'u0' 'u1' 'v0' 'v1', middle along it, width, how high its sides, its head's rise)."""
    L_ = {}
    for name, p, q, n in (('v0', (u0, v0), (u1, v0), (0, 1)), ('v1', (u0, v1), (u1, v1), (0, -1)), ('u0', (u0, v0), (u0, v1), (1, 0)), ('u1', (u1, v0), (u1, v1), (-1, 0))):
        l = Line(p, q, n); s0 = p[0] if name[0] == 'v' else p[1]; W = [(m - s0, w, sp, r) for side, m, w, sp, r in opens if side == name]; L_[name] = (l, s0, W); x = 0.0
        flip = lambda s: s if math.dist(l.p(0), p) < 0.01 else l.L - s
        for m, w, *_ in sorted(W): both(l.p(flip(x)), l.p(flip(m - w / 2)), n, top); x = m + w / 2
        both(l.p(flip(x)), l.p(flip(l.L)), n, top)
    return L_


def mirror(L_, name):
    l, s0, W = L_[name]; t = abs(l.p(0)[0 if name[0] == 'v' else 1] - s0) > 0.01; return l, W, (lambda g: Polygon([(l.L - x, y) for x, y in g.exterior.coords]) if t else g), (lambda c: l.L - (c - s0) if t else c - s0)


def rough(L_, name, y1, low=GRAN, high=BRICK, line=1.9, extra=None, holes=(), deep=0.55, lowpart='lit rubble', highpart='lit brick', ring=BRICK2):
    """One wall: rough stone to a ragged edge, brick over it, round heads of brick round its openings (holes: what else is cut out of it)."""
    l, W, mir, _ = mirror(L_, name); G = [mir(arch(m, w, FL - 0.02, FL + sp, r)) for m, w, sp, r in W]; s = sheet(0, l.L, FL, y1); s = unary_union([s, extra]) if extra is not None else s
    s = s.difference(unary_union([*G, *holes])) if G or holes else s; n = max(3, round(l.L / 1.7)); E = [(l.L * i / n, FL + line + 0.55 * math.sin(i * 2.3 + l.L) + 0.3 * math.sin(i * 5.1)) for i in range(n + 1)]; under = Polygon([(-1, FL - 1), *[(-1, E[0][1])], *E, (l.L + 1, E[-1][1]), (l.L + 1, FL - 1)])
    if line > 0: face(k, lowpart, l, s.intersection(under), 1.7, low); s = s.difference(under)
    face(k, highpart, l, s, 1.7, high)
    for g in G: plain = highpart == 'lit render'; reveal(k, l, g, 0, deep, dim(ring, 0.94), highpart if plain else 'lit brick', foot=False); plain or band(k, l, Polygon([(x, max(y, FL)) for x, y in g.exterior.coords]), 0.34, ring, 0, 0.07, 'lit brick')
    return l


def slot(l, s, y0, y1, w=0.8, deep=1.1, col=GRAN2, glow=0.8): g = arch(s, w, y0, y1 - w / 2, w / 2); window(k, l, g, deep, col, bars=(2, 3), bar=0x5a4a40, tone=(0x55709a, 0x9fc0b8), glow=glow); return g
def through(u, v, w, way):
    """The floor of an opening from hall to hall."""
    t = (CO - CI) / 2 + 0.02; hall(box(u - (t if way == 'u' else w / 2), v - (w / 2 if way == 'u' else t), u + (t if way == 'u' else w / 2), v + (w / 2 if way == 'u' else t)), col=CLAY, ceil=None, size=0.9, cy=FL + 4.4)
def floorlamp(u, v, h=1.75, solid=True):
    """The castle's own: a white square shade on a thin stand."""
    k.box('lit metal', u - 0.16, u + 0.16, v - 0.16, v + 0.16, FL, FL + 0.03, INK_); k.box('lit metal', u - 0.02, u + 0.02, v - 0.02, v + 0.02, FL, FL + h - 0.5, INK_); k.box('lamp', u - 0.22, u + 0.22, v - 0.22, v + 0.22, FL + h - 0.55, FL + h, LIN, '', True); H.lamps.append((u, v, FL + h + 0.3, 0.7 * 2.6)); H.lamps.append((u, v, FL + h - 0.8, 2.2)); post(u, v, 0.18, 0.18, FL + h) if solid else None
def sconce(l, s, y=2.5, power=2.4): l.block(k, 'lit metal', s - 0.04, s + 0.04, 0.0, 0.3, FL + y - 0.3, FL + y - 0.24, INK_); l.block(k, 'lamp', s - 0.11, s + 0.11, 0.16, 0.38, FL + y - 0.24, FL + y + 0.08, LIN, '', True); H.lamps.append((*l.p(s, 0.55), FL + y, power))


AR = 11.25; AW, AS, AI = 5.2, 2.7, 1.15                                       # (the openings at the four corners: their middle, how wide, their sides, their heads)
# ---------------------------------------------------------------- the hall behind the old doorway: stone and brick under a barrel of brick
SP, RI = FL + 3.1, 3.4; HH = (HI - CO) / 2; mu = (HI + CO) / 2; hall(box(CO, -HI, HI, HI), col=MIX(0x94573f, 0x8b503a, 0x9b5d44, 0x86503c), ceil=None, size=1.0, cy=FL + 6.4); shine((CO, -HI, HI, HI), FL + 6, k=0.2, blur=8)
S_ = room(CO, -HI, HI, HI, (('u1', 0, DW, DS, DR), ('u0', 0, 3.8, 2.3, 1.7), ('u0', AR, AW, AS, AI), ('u0', -AR, AW, AS, AI)))
l_, W_, mir_, at_ = mirror(S_, 'u1'); DOOR = lambda m, w, sp, r: arch(m, w, FL - 0.02, FL + sp, r); WS = (-11.0, -6.0, 6.0, 11.0); SL = [arch(c + HI, 1.5, SP, FL + 5.0, 0.45) for c in WS]
lunettes(k, (mu, -HI), (mu, HI), HH, SP, RI, BRICK2, ([DOOR(HI, 3.8, 2.3, 1.7), DOOR(HI + AR, AW, AS, AI), DOOR(HI - AR, AW, AS, AI)], [DOOR(HI, DW, DS, DR), *SL]) if Line((mu, -HI), (mu, HI), (-(2 * HI), 0)).n[0] > 9 else ([DOOR(HI, DW, DS, DR), *SL], [DOOR(HI, 3.8, 2.3, 1.7), DOOR(HI + AR, AW, AS, AI), DOOR(HI - AR, AW, AS, AI)]), n=7, step=1.7, part='lit brick', cheek=BRICK)
bl = Line((mu, -HI), (mu, HI), (-1, 0))
for s in (HI - 2.9, HI + 2.9, HI - 8.4, HI + 8.4): rib(k, bl, s, 0.55, HH, SP, RI, BRICK, 14, 0.2, 'lit brick')
for n in ('u0', 'u1'):
    l = rough(S_, n, SP, line=1.7)
    if n == 'u1':
        for c in WS: s = at_(c); g = arch(s, 1.5, SP, FL + 5.0, 0.45); w = arch(s, 0.8, FL + 3.55, FL + 4.5, 0.4); face(k, 'lit brick', l, g.difference(w), 1.7, BRICK2); slot(l, s, FL + 3.55, FL + 4.9)
        for c in (-8.4, -3.0, 3.0, 8.4): sconce(l, at_(c), 2.3, 2.8)
    else: [sconce(l, (HI + c if math.dist(l.p(0), (CO, -HI)) < 0.01 else HI - c), 2.3, 2.2) for c in (-5.2, 5.2)]
for n in ('v0', 'v1'):
    l = S_[n][0]; g = arch(HH, 0.9, FL + 3.6, FL + 4.7, 0.45) if n == 'v0' else None; rough(S_, n, SP, line=2.2, extra=lune(0, 2 * HH, SP, RI), holes=[g] if g else ())
    if g: window(k, l, g, 1.1, GRAN2, bars=(2, 3), bar=0x5a4a40, tone=(0x55709a, 0x9fc0b8), glow=0.8)
def oakchair(l, s, o, way=1):
    """The castle's own: a square frame of pale oak, a dark seat, one board for a back."""
    C = 0xb27a48; [l.block(k, 'lit wood', s + a_ * 0.2 - 0.02, s + a_ * 0.2 + 0.02, o + b_ * 0.19 - 0.02, o + b_ * 0.19 + 0.02, FL, FL + (0.84 if b_ == way else 0.42), C, 'b') for a_ in (-1, 1) for b_ in (-1, 1)]; l.block(k, 'lit render', s - 0.22, s + 0.22, o - 0.21, o + 0.21, FL + 0.42, FL + 0.46, 0x2f3b3a); l.block(k, 'lit wood', s - 0.22, s + 0.22, o + way * 0.19 - 0.015, o + way * 0.19 + 0.015, FL + 0.66, FL + 0.84, C)
l, _, _, at = mirror(S_, 'u1')                                               # (long oak tables down the outer wall, to both sides of the door)
for c0, c1 in ((2.9, 13.3), (-13.3, -2.9)):
    s0, s1 = sorted((at(c0), at(c1))); n = 6
    for i in range(n): a_, b_ = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; l.block(k, 'lit wood', a_ + 0.005, b_ - 0.005, 0.72, 1.5, FL + 0.7, FL + 0.75, (0xb07845, 0xa9713f, 0xb67f4c)[i % 3]); [l.block(k, 'lit wood', q - 0.03, q + 0.03, 0.78, 1.44, FL, FL + 0.7, 0x9a6638, 'tb') for q in (a_ + 0.12, b_ - 0.12)]
    m = int((s1 - s0) / 0.62); [oakchair(l, s0 + (s1 - s0) * (i + 0.5) / m, 1.72, 1) for i in range(m)]; [oakchair(l, s0 + (s1 - s0) * (i + 0.5) / m, 0.48, -1) for i in range(m)]; post(*l.p((s0 + s1) / 2, 1.05), (s1 - s0) / 2, 0.92, FL + 0.9, l.d)
l, _, _, at = mirror(S_, 'u0'); oakdoor_at = [at(4.9), at(-4.9)]

# ---------------------------------------------------------------- the arcade: white arches with niches behind them, a floor of bricks, a ceiling of pine
def lampbox(l, s, y=2.35, power=1.1): l.block(k, 'lit metal', s - 0.05, s + 0.05, 0.0, 0.1, FL + y, FL + y + 0.1, INK_); l.block(k, 'lamp', s - 0.13, s + 0.13, 0.1, 0.2, FL + y - 0.14, FL + y + 0.2, LIN, '', True); H.lamps.append((*l.p(s, 0.5), FL + y, power))
def oakdoor(l, s, w=1.0, h=2.05, o=0.02):
    """A low door of upright boards under a round head, its iron bands across it."""
    g = arch(s, w, FL, FL + h - w / 2, w / 2); band(k, l, g, 0.16, BRICK2, 0, 0.03, 'lit brick'); face(k, 'lit boards', l, g, 1.0, 0x7d573a, o, up=True); [l.block(k, 'lit metal', s - w * 0.46, s + w * 0.4, o, o + 0.03, FL + h * q, FL + h * q + 0.07, INK_, 'i') for q in (0.22, 0.68)]; l.block(k, 'lit metal', s + w * 0.28, s + w * 0.34, o, o + 0.07, FL + 0.95, FL + 1.12, INK_, 'i')
def pinebench(l, s0, s1, o=0.08, col=0xb9743f):
    l.block(k, 'lit wood', s0, s1, o, o + 0.42, FL + 0.42, FL + 0.48, col); n = max(1, round((s1 - s0) / 1.7)); [l.block(k, 'lit wood', q - 0.04, q + 0.04, o + 0.04, o + 0.38, FL, FL + 0.42, dim(col, 0.88), 'b') for q in (s0 + 0.12 + (s1 - s0 - 0.24) * i / n for i in range(n + 1))]; c = l.p((s0 + s1) / 2, o + 0.22); post(*c, (s1 - s0) / 2, 0.22, FL + 0.6, l.d)
BY = FL + 3.95; PAVE = MIX(0x934a34, 0x8c4631, 0x984e37); PINE = 0xb27544; hall(box(-CI, CO, CI, HI), 'lit pavers', PAVE, None, 1.0, cy=BY); [through(e * (CO + CI) / 2, AR, AW, 'u') for e in (-1, 1)]; shine((-CI, CO, CI, HI), BY, k=0.32, blur=6)
AO = 1.0; A_ = room(-CI, CO, CI, HI, (('u0', AR, AW, AS, AI), ('u1', AR, AW, AS, AI)))
for n in ('u0', 'u1'): rough(A_, n, BY, WHITE_, WHITE_, 0, highpart='lit render', ring=WHITE_)
l, _, mir, at = mirror(A_, 'v1'); face(k, 'lit render', l, sheet(0, l.L, FL, BY), 1.7, WHITE_); pinebench(l, 0.9, 6.0); pinebench(l, 8.2, 12.2); [lampbox(l, q) for q in (2.2, 4.9, 9.0, 11.6)]; oakdoor(l, 7.1)
b_ = A_['v0'][0]; PI = [0.0, 0.62]; NA = 4; pw = (b_.L - 0.62 * (NA + 1)) / NA                  # (the arches stand AO before the wall, piers of 0.62 between them)
cen = [0.62 + pw / 2 + (pw + 0.62) * i for i in range(NA)]; OP = [arch(c, pw, FL, FL + 1.75, 1.15, 14) for c in cen]; face(k, 'lit render', b_, sheet(0, b_.L, FL, BY - 0.24).difference(unary_union(OP)), 1.7, WHITE_, AO); b_.block(k, 'lit wood', 0, b_.L, AO - 0.12, AO + 0.12, BY - 0.24, BY, dim(PINE, 0.82), 'ab')
for i, (c, g) in enumerate(zip(cen, OP)):
    reveal(k, b_, g, AO, 0.55, WHITE_, foot=False); a0, a1 = c - pw / 2 - 0.31, c + pw / 2 + 0.31; b0, b1 = max(0, a0), min(b_.L, a1)
    hole = [None, arch(c + 0.2, 1.3, FL + 0.62, FL + 1.5, 0.45), arch(c, 1.25, FL + 0.72, FL + 1.75, 0.62), None][i]; F = sheet(b0, b1, FL, BY - 0.24); face(k, 'lit render', b_, F.difference(hole) if hole is not None else F, 1.7, WHITE_, 0.02); q = [b_.P(b0, 0, BY - 0.24), b_.P(b1, 0, BY - 0.24), b_.P(b1, AO, BY - 0.24), b_.P(b0, AO, BY - 0.24)]; k.face('lit render', q, WHITE_, (0, 0, -1))
    if i != 3: b_.block(k, 'lit render', a0 + 0.31, a1 - 0.31, 0.0, 0.42, FL, FL + (0.62 if i == 1 else 0.5), WHITE_, 'bi')
    if i == 1: reveal(k, b_, hole, 0.02, 0.62, 0x4a3a34, 'lit brick'); face(k, 'lit brick', b_, hole, 1.0, 0x2a2422, -0.6); H.lamps.append((*b_.p(c + 0.2, -0.25), FL + 0.9, 0.12))
    if i == 2: band(k, b_, hole, 0.26, 0xa3563f, 0.02, 0.03, 'lit brick'); reveal(k, b_, hole, 0.02, 0.8, 0x8d6a58, 'lit rubble'); face(k, 'lit rubble', b_, hole, 0.8, 0x7d6a5c, -0.78)
    if i in (0, 3): H.lamps.append((*b_.p(c, 0.5), FL + 2.4, 0.5))
[post(*b_.p(0.31 + (pw + 0.62) * i, AO / 2), 0.31, AO / 2 + 0.02, BY, b_.d) for i in range(NA + 1)]; [post(*b_.p(c, 0.21), pw / 2, 0.22, FL + 0.6, b_.d) for c in cen]
def harness(l, s, o, y, col=STEEL_):
    """A suit of plate on its stand: a helmet with its slit, a breastplate, shoulders, skirt, no hands and no legs under it, so nobody takes it for a man."""
    p = l.p(s, o); k.box('lit wood', p[0] - 0.24, p[0] + 0.24, p[1] - 0.24, p[1] + 0.24, y, y + 0.06, OAK_); k.lathe('lit wood', *p, [(0.035, y + 0.06), (0.035, y + 0.75)], OAK_, 6, cap=False)
    k.lathe('lit metal', *p, [(0.25, y + 0.62), (0.17, y + 0.88), (0.24, y + 1.12), (0.25, y + 1.3), (0.12, y + 1.42)], col, 12); [k.lathe('lit metal', *l.p(s + e * 0.29, o), [(0.02, y + 1.12), (0.12, y + 1.18), (0.13, y + 1.32), (0.03, y + 1.42)], dim(col, 0.92), 8) for e in (-1, 1)]
    k.lathe('lit metal', *p, [(0.1, y + 1.46), (0.145, y + 1.54), (0.15, y + 1.68), (0.1, y + 1.8), (0.0, y + 1.85)], col, 10, cap=False); l.block(k, 'lit metal', s - 0.1, s + 0.1, o + 0.12, o + 0.155, y + 1.635, y + 1.665, INK_)
[harness(b_, cen[3] + e * 0.62, 0.36, FL + 0.32) for e in (-1, 1)]; b_.block(k, 'lit render', cen[3] - pw / 2, cen[3] + pw / 2, 0.02, 0.75, FL, FL + 0.32, 0x4a4541, 'bi')
for i in range(5):
    for j in range(5): u0, v0, a_, c_ = -CI + 2 * CI * i / 5, CO + (HI - CO) * j / 5, 2 * CI / 5, (HI - CO) / 5; k.face('lit boards', [(u0, v0, BY), (u0 + a_, v0, BY), (u0 + a_, v0 + c_, BY), (u0, v0 + c_, BY)], dim(PINE, 0.94 + 0.05 * ((i * 3 + j) % 3)), (0, 0, -1))

for q in oakdoor_at: oakdoor(mirror(S_, 'u0')[0], q)

# ---------------------------------------------------------------- the King's Hall: two aisles of white star vaults, their ribs running down onto a row of eight-sided pillars
KS, KR = FL + 2.35, 4.35; N0, N1 = -HI, -CO; nm = (N0 + N1) / 2; WASH = 0xf0ece4; hall(box(N0, -HI, N1, HI), col=MIX(0x94573f, 0x8b503a, 0x9b5d44, 0x86503c, 0x965a42), ceil=None, size=1.1, cy=FL + 6.2); shine((N0, -HI, N1, HI), FL + 6, k=0.2, blur=8)
K_ = room(N0, -HI, N1, HI, (('u1', AR, AW, AS, AI), ('u1', -AR, AW, AS, AI))); BAY = 2 * HI / 4; hw = (N1 - N0) / 4; arc = lambda t: KS + KR * max(0.0, 1 - abs(t) ** 2.0) ** 0.6       # (t: -1 to 1 across a bay)
KW = (-3 * BAY / 2, -BAY / 2, BAY / 2, 3 * BAY / 2)
for n, L_ in (('u0', [(c, BAY / 2) for c in KW]), ('u1', [(c, BAY / 2) for c in KW]), ('v0', [(nm - hw, hw), (nm + hw, hw)]), ('v1', [(nm - hw, hw), (nm + hw, hw)])):
    l, _, mir, at = mirror(K_, n); X = unary_union([Polygon([(at(c - h), KS - 0.02), *[(at(c + h * t / 12), arc(t / 12)) for t in range(-12, 13)], (at(c + h), KS - 0.02)]).buffer(0) for c, h in L_]); BIG, SM = [], []
    for c in KW if n == 'u0' else (): BIG.append(arch(at(c), 2.3, FL + 1.5, FL + 3.3, 1.15)); SM.append(arch(at(c), 1.05, FL + 2.15, FL + 3.4, 0.52))
    RUIN = [arch(at(-BAY / 2 + 0.2), 1.7, FL + 0.95, FL + 2.3, 0.85), arch(at(BAY / 2 - 0.1), 0.95, FL, FL + 1.65, 0.42)] if n == 'u1' else [arch(at(nm + hw), 0.95, FL, FL + 1.65, 0.42)] if n == 'v0' else []
    rough(K_, n, KS, WASH, WASH, 0, X, [*BIG, *RUIN], 0.55, 'lit render', 'lit render', WASH)
    for g, h in zip(BIG, SM): splay(k, l, g, h, 1.1, WASH, glow=0.5)
    for g in RUIN:
        low = g.bounds[1] < FL + 0.1; reveal(k, l, g, 0, 0.6, WASH if low else 0x9a7a68, 'lit render' if low else 'lit rubble'); face(k, 'lit boards' if low else 'lit rubble', l, g, 0.9, 0x5a4032 if low else 0x6d5a50, -0.4 if low else -0.58, up=low)
M_, NN = 12, 12
for iu, cu_ in enumerate((nm - hw, nm + hw)):
    for cv_ in KW:
        P = lambda s, t, d=0.0: (cu_ + hw * s, cv_ + BAY / 2 * t, max(arc(s), arc(t)) - d); T_ = lambda i: math.copysign(1 - (1 - abs(2 * i / M_ - 1)) ** 1.35, 2 * i / M_ - 1)
        for i in range(M_):
            for j in range(NN):
                s0, s1, t0, t1 = T_(i), T_(i + 1), T_(j), T_(j + 1); q = [P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)]; sm, tm = (s0 + s1) / 2, (t0 + t1) / 2
                dn = (-(sm if abs(sm) < abs(tm) else 0.0), -(tm if abs(tm) < abs(sm) else 0.0), -1.0)
                if (s0 + s1) * (t0 + t1) > 0: k.face('lit render', [q[0], q[1], q[2]], WASH, dn); k.face('lit render', [q[0], q[2], q[3]], WASH, dn)
                else: k.face('lit render', [q[0], q[1], q[3]], WASH, dn); k.face('lit render', [q[1], q[2], q[3]], WASH, dn)
        def ribs(a_, b_, n=9, w=0.1, d=0.14):
            for i in range(n):
                g0, g1 = (1 - (1 - z) ** 1.5 for z in (1 - i / n, 1 - (i + 1) / n)); p, r = P(*lerp(b_, a_, g0), 0.05), P(*lerp(b_, a_, g1), 0.05); m = [(r[c] - p[c]) * 0.05 for c in (0, 1, 2)]; p, r = [p[c] - m[c] for c in (0, 1, 2)], [r[c] + m[c] for c in (0, 1, 2)]; k.bar('lit render', p, r, w * 1.5, d, WASH)
        for a_ in (-1, 1):
            for b_ in (-1, 1): ribs((a_ * 0.965, b_ * 0.98), (0, 0)); ribs((a_ * 0.965, b_ * 0.98), (0, b_ * 0.42), 8); ribs((a_ * 0.965, b_ * 0.98), (a_ * 0.42, 0), 8)
            ribs((0, a_ * 0.42), (0, 0), 3); ribs((a_ * 0.42, 0), (0, 0), 3)
for v in (-BAY, 0.0, BAY): k.lathe('lit render', nm, v, [(0.42, FL), (0.42, FL + 0.12), (0.36, FL + 0.2), (0.35, KS - 0.02), (0.39, KS + 0.02), (0.39, KS + 0.1), (0.3, KS + 0.5)], WASH, 8, cap=False); post(nm, v, 0.4, 0.4, FL + 5)
for u, v in ((N0 + 0.26, 0.0), (N0 + 0.26, -BAY), (N0 + 0.26, BAY), (N1 - 0.26, 0.15), (N1 - 0.26, -7.7), (N1 - 0.26, 7.7), (N0 + 0.5, HI - 0.5), (N0 + 0.5, 0.5 - HI)): floorlamp(u, v, 1.62, solid=False)      # (a car passes between them and the pillars with a hand's breadth to spare: they hold nobody)

# ---------------------------------------------------------------- the lakeside hall: white walls under beams, window seats in the thick wall, a hooded hearth; the way out
LY = FL + 4.75; hall(box(-CI, -HI, CI, -CO), col=MIX(0x94573f, 0x8b503a, 0x9b5d44, 0x86503c), ceil=None, size=1.0, cy=LY); [through(e * (CO + CI) / 2, -AR, AW, 'u') for e in (-1, 1)]; shine((-CI, -HI, CI, -CO), LY, k=0.2, blur=8)
N_ = room(-CI, -HI, CI, -CO, (('v0', 0, DW, DS, DR), ('v1', 0, 3.8, 2.3, 1.7), ('u0', -AR, AW, AS, AI), ('u1', -AR, AW, AS, AI)))
for n in ('u0', 'u1', 'v1'): rough(N_, n, LY, WASH, WASH, 0, highpart='lit render', ring=WASH)
l, _, _, at = mirror(N_, 'v0'); SEAT = [(arch(at(c), 1.9, FL + 0.02, FL + 2.45, 0.5), arch(at(c), 1.0, FL + 1.05, FL + 2.5, 0.12)) for c in (-4.6, 4.6)]; rough(N_, 'v0', LY, WASH, WASH, 0, None, [g for g, _ in SEAT], highpart='lit render', ring=WASH)
for g, h in SEAT:
    s = (g.bounds[0] + g.bounds[2]) / 2; splay(k, l, g, h, 1.35, WASH,  bars=(2, 4), bar=0x9a7650, glow=0.7); [(l.block(k, 'lit render', s + e * 0.66 - 0.3, s + e * 0.66 + 0.3, -1.0, 0.05, FL, FL + 0.46, WASH, 'b'), l.block(k, 'lit wood', s + e * 0.66 - 0.33, s + e * 0.66 + 0.33, -1.0, 0.09, FL + 0.46, FL + 0.52, 0xa9825a, '')) for e in (-1, 1)]; post(*l.p(s, -0.4), 0.95, 0.5, FL + 0.7, l.d)
l, _, _, at = mirror(N_, 'v1'); s = at(4.5); HO_ = arch(s, 1.45, FL + 0.32, FL + 0.95, 0.4)      # (the hearth: a low brick floor, a round mouth, its hood drawing in up to the beams)
l.block(k, 'lit brick', s - 1.15, s + 1.15, 0.0, 0.85, FL, FL + 0.3, 0x9a5a44, 'bi'); face(k, 'lit render', l, sheet(s - 1.0, s + 1.0, FL + 0.3, FL + 1.55).difference(HO_), 1.0, WASH, 0.72); reveal(k, l, HO_, 0.72, 0.7, 0x5a4a44, 'lit brick', foot=False); face(k, 'lit brick', l, HO_, 0.8, 0x2b2624, 0.03)
A4, B4 = [(s - 1.0, 0.72), (s + 1.0, 0.72), (s + 1.0, 0.0), (s - 1.0, 0.0)], [(s - 0.38, 0.34), (s + 0.38, 0.34), (s + 0.38, 0.0), (s - 0.38, 0.0)]
for i, w_ in ((0, (0, 1)), (1, (1, 0)), (3, (-1, 0))): e = (i + 1) % 4; N3 = (l.d[0] * w_[0] + l.n[0] * w_[1], l.d[1] * w_[0] + l.n[1] * w_[1], 0.35); k.face('lit render', [l.P(*A4[i], FL + 1.55), l.P(*A4[e], FL + 1.55), l.P(*B4[e], LY), l.P(*B4[i], LY)], WASH, N3); i and k.face('lit render', [l.P(*A4[i], FL + 0.3), l.P(*A4[e], FL + 0.3), l.P(*A4[e], FL + 1.55), l.P(*A4[i], FL + 1.55)], WASH, (N3[0], N3[1], 0))
[k.bar('lit wood', l.P(s - 0.35 + 0.1 * i, 0.3 + 0.1 * (i % 2), FL + 0.37 + 0.07 * (i // 3)), l.P(s + 0.3 - 0.06 * i, 0.42 - 0.12 * (i % 2), FL + 0.4 + 0.07 * (i // 3)), 0.1, 0.1, (0x6d4a33, 0x4a3428)[i % 2]) for i in range(5)]; H.lamps.append((*l.p(s, 0.4), FL + 0.8, 0.25)); post(*l.p(s, 0.4), 1.15, 0.45, FL + 2, l.d); floorlamp(*l.p(s + 1.55 * (1 if s > l.L / 2 else -1) * -1, 0.4), 1.62)
s = at(-4.4); l.block(k, 'lit wood', s - 1.15, s + 1.15, 0.12, 0.68, FL + 0.7, FL + 0.78, 0x4f3527, ''); [(l.block(k, 'lit wood', s + e * 0.8 - 0.05, s + e * 0.8 + 0.05, 0.3, 0.5, FL + 0.08, FL + 0.7, 0x45301f), l.block(k, 'lit wood', s + e * 0.8 - 0.06, s + e * 0.8 + 0.06, 0.14, 0.66, FL, FL + 0.09, 0x45301f)) for e in (-1, 1)]; l.block(k, 'lit wood', s - 0.8, s + 0.8, 0.37, 0.43, FL + 0.3, FL + 0.4, 0x45301f); post(*l.p(s, 0.4), 1.15, 0.3, FL + 0.9, l.d); lampbox(l, s, 2.1)
for i in range(7): u = -CI + 2 * CI * (i + 0.5) / 7; k.box('lit wood', u - 0.13, u + 0.13, -HI, -CO, LY - 0.28, LY, 0x8f7a64, 't')
for i in range(5):
    for j in range(4): u0, v0, a_, c_ = -CI + 2 * CI * i / 5, -HI + (HI - CO) * j / 4, 2 * CI / 5, (HI - CO) / 4; k.face('lit boards', [(u0, v0, LY), (u0 + a_, v0, LY), (u0 + a_, v0 + c_, LY), (u0, v0 + c_, LY)], 0x9d8870, (0, 0, -1))
[H.lamps.append((u, -AR, LY - 0.6, 1.2)) for u in (-3.6, 0, 3.6)]

# ---------------------------------------------------------------- the court, open to the sky: cobbles, brick with white blind arches, a well
hall(box(-CI, -CI, CI, CI), 'lit cobbles', MIX(0xa39d95, 0x969089, 0xada69d), None, 1.6); through((CO + CI) / 2, 0, 3.8, 'u'); through(0, -(CO + CI) / 2, 3.8, 'v')
Y_ = room(-CI, -CI, CI, CI, (('u1', 0, 3.8, 2.3, 1.7), ('v0', 0, 3.8, 2.3, 1.7)), FL + 7)
for n in ('u0', 'u1', 'v0', 'v1'):
    l, W, mir, at = mirror(Y_, n); BL = [arch(at(c), 1.5, FL + 1.1, FL + 2.7, 0.75) for c in ((-4.9, 4.9) if W else (-4.9, -1.65, 1.65, 4.9))]; UP = [arch(CI + e, 1.0, FL + 4.9, FL + 6.1, 0.5) for e in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0)]
    rough(Y_, n, YC, line=0.9, holes=[*BL, *UP], high=BRICK)
    for g in (*BL, *UP): reveal(k, l, g, 0, 0.16, BRICK2, 'lit brick'); face(k, 'lit render', l, g, 1.2, WHITE_, -0.16)
    for c in ((-3.1, 3.1) if W else (0.0,)): sconce(l, at(c), 2.7, 2.6)
WU, WV = -4.3, 4.3; k.lathe('lit rubble', WU, WV, [(1.0, FL), (1.0, FL + 0.8), (0.72, FL + 0.8), (0.72, FL + 0.1)], GRAN, 14, cap=False); k.lathe('lit render', WU, WV, [(0.72, FL + 0.1), (0.0, FL + 0.1)], INK_, 14, cap=False); post(WU, WV, 1.0, 1.0, FL + 0.9)
for e in (-1, 1): k.box('lit wood', WU + e * 0.95 - 0.07, WU + e * 0.95 + 0.07, WV - 0.07, WV + 0.07, FL, FL + 2.1, OAK_)
k.bar('lit wood', (WU - 1.1, WV, FL + 1.6), (WU + 1.1, WV, FL + 1.6), 0.16, 0.16, OAK_); k.bar('lit metal', (WU, WV, FL + 0.9), (WU, WV, FL + 1.6), 0.03, 0.03, INK_)
for e in (-1, 1): k.face('lit boards', [(WU - 1.25, WV, FL + 2.7), (WU + 1.25, WV, FL + 2.7), (WU + 1.25, WV + e * 0.95, FL + 2.05), (WU - 1.25, WV + e * 0.95, FL + 2.05)], 0x6d5140, (0, e, 1)); k.face('lit boards', [(WU - 1.25, WV, FL + 2.68), (WU + 1.25, WV, FL + 2.68), (WU + 1.25, WV + e * 0.95, FL + 2.03), (WU - 1.25, WV + e * 0.95, FL + 2.03)], 0x5a4234, (0, -e, -1))
end(sky=(0.36, 0.46, 0.5))
