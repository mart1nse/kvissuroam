"""Inside Häme Castle (Hämeen linna), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py and naves.py; its outside is hamelinna.py, whose two
doorways stand open at the same places.

What is known (the building history of Senate Properties, 2010; its old plans; photographs): the keep is a square of some 34 m with a court in its middle open to the sky and
halls all round it, walls of rough grey stone below and brick above, brick arches and vaults, floors of brick tiles; an old doorway with a round head in the middle of its south-east
side; upstairs the King's Hall, two aisles of white star vaults on octagonal pillars down its middle; a brick hall where the armour stands; white blind arches round the court.
What is guessed: a car cannot climb to the second floor, so the King's Hall and the armour stand on the ground floor here, one on each side; the floor is one level all through; the
openings from hall to hall and into the court are wide enough for a car; the second door, to the yard at the lake, is there so that one can drive out again.
u: to the south-east, v: to the south-west, 0 0 in the court's middle at (2283.3, 94).
Run: /tmp/bv/bin/python tools/hel/blender/in_hamelinna.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402

GRAN, GRAN2, BRICK, BRICK2, WHITE_, TILE, TILE2, OAK_, INK_, STEEL_, LIN = 0x9d958e, 0x8b847f, 0xa8604a, 0xb87258, 0xeae5dc, 0xa56a50, 0x96604a, 0x6d4a33, 0x26262b, 0xa9afb8, 0xf6ead0
FL = -8.3; HO, HI, CO, CI = 17.2, 14.7, 7.8, 6.7; TOP = FL + 7.5; YC = -1.0                                  # (its outer face, the halls' outer wall, their wall to the court, the court's own face)
a = math.radians(43.5); begin('hamelinna', (2283.3, 94.0), (2283.3 + math.cos(a), 94.0 + math.sin(a)), [(HO, HO), (HO, -HO), (-HO, -HO), (-HO, HO)], FL, TOP, FL + 2.9, 9.0, city='hml'); k = kit('in')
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
    for g in G: reveal(k, l, g, 0, deep, dim(ring, 0.94), 'lit brick', foot=False); band(k, l, Polygon([(x, max(y, FL)) for x, y in g.exterior.coords]), 0.34, ring, 0, 0.07, 'lit brick')
    return l


def slot(l, s, y0, y1, w=0.8, deep=1.1, col=GRAN2, glow=0.8): g = arch(s, w, y0, y1 - w / 2, w / 2); window(k, l, g, deep, col, bars=(2, 3), bar=0x5a4a40, tone=(0x55709a, 0x9fc0b8), glow=glow); return g
def through(u, v, w, way):
    """The floor of an opening from hall to hall."""
    t = (CO - CI) / 2 + 0.02; hall(box(u - (t if way == 'u' else w / 2), v - (w / 2 if way == 'u' else t), u + (t if way == 'u' else w / 2), v + (w / 2 if way == 'u' else t)), col=CLAY, ceil=None, size=0.9, cy=FL + 4.4)
def floorlamp(u, v, h=1.75):
    """The castle's own: a white square shade on a thin stand."""
    k.box('lit metal', u - 0.16, u + 0.16, v - 0.16, v + 0.16, FL, FL + 0.03, INK_); k.box('lit metal', u - 0.02, u + 0.02, v - 0.02, v + 0.02, FL, FL + h - 0.5, INK_); k.box('lamp', u - 0.22, u + 0.22, v - 0.22, v + 0.22, FL + h - 0.55, FL + h, LIN, '', True); H.lamps.append((u, v, FL + h + 0.25, 2.6)); H.lamps.append((u, v, FL + h - 0.8, 2.2)); post(u, v, 0.18, 0.18, FL + h)
def sconce(l, s, y=2.5, power=2.4): l.block(k, 'lit metal', s - 0.04, s + 0.04, 0.0, 0.3, FL + y - 0.3, FL + y - 0.24, INK_); l.block(k, 'lamp', s - 0.11, s + 0.11, 0.16, 0.38, FL + y - 0.24, FL + y + 0.08, LIN, '', True); H.lamps.append((*l.p(s, 0.55), FL + y, power))


AR = 11.25; AW, AS, AI = 5.2, 2.7, 1.5                                       # (the openings at the four corners: their middle, how wide, their sides, their heads)
# ---------------------------------------------------------------- the hall behind the old doorway: stone and brick under a barrel of brick
SP, RI = FL + 3.1, 3.4; HH = (HI - CO) / 2; mu = (HI + CO) / 2; hall(box(CO, -HI, HI, HI), col=CLAY, ceil=None, size=1.0, cy=FL + 6.4)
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
        for c in (-11.0, 11.0, -5.7, 5.7):                                   # (old window seats: a bench of oak along the wall under each window)
            s = at_(c); l.block(k, 'lit wood', s - 0.9, s + 0.9, 0.04, 0.46, FL + 0.42, FL + 0.5, OAK_); [l.block(k, 'lit wood', s + e - 0.05, s + e + 0.05, 0.08, 0.42, FL, FL + 0.42, OAK_) for e in (-0.75, 0.75)]; post(*l.p(s, 0.25), 0.95, 0.25, FL + 0.6, l.d)
    else: [sconce(l, (HI + c if math.dist(l.p(0), (CO, -HI)) < 0.01 else HI - c), 2.3, 2.2) for c in (-5.2, 5.2)]
for n in ('v0', 'v1'):
    l = S_[n][0]; g = arch(HH, 0.9, FL + 3.6, FL + 4.7, 0.45) if n == 'v0' else None; rough(S_, n, SP, line=2.2, extra=lune(0, 2 * HH, SP, RI), holes=[g] if g else ())
    if g: window(k, l, g, 1.1, GRAN2, bars=(2, 3), bar=0x5a4a40, tone=(0x55709a, 0x9fc0b8), glow=0.8)
for g, v in ((-1, -HI + 0.9), (1, HI - 0.9)):                                 # (barrels at its two ends)
    for i, (du, r, h) in enumerate(((-2.6, 0.42, 1.05), (-1.6, 0.38, 0.95), (2.7, 0.42, 1.05))): k.lathe('lit wood', mu + du, v, [(r * 0.82, FL), (r, FL + h * 0.35), (r, FL + h * 0.65), (r * 0.82, FL + h)], (0x7a5236, 0x86603f, 0x6d4a33)[i], 12); [k.lathe('lit metal', mu + du, v, [(r * q + 0.012, FL + h * t - 0.03), (r * q + 0.012, FL + h * t + 0.03)], INK_, 12, cap=False) for t, q in ((0.2, 0.93), (0.8, 0.93))]; post(mu + du, v, r, r, FL + h)

# ---------------------------------------------------------------- the armour hall: brick to the ceiling, beams of oak on stone corbels
BY = FL + 5.6; hall(box(-CI, CO, CI, HI), col=CLAY, ceil=None, size=1.0, cy=BY); [through(e * (CO + CI) / 2, AR, AW, 'u') for e in (-1, 1)]
A_ = room(-CI, CO, CI, HI, (('u0', AR, AW, AS, AI), ('u1', AR, AW, AS, AI))); GW = [g for g in (arch(-5.6 + CI, 0.8, FL + 4.3, FL + 5.05, 0.4),)]
for n in ('u0', 'u1', 'v0'): rough(A_, n, BY, line=1.1 if n != 'v0' else 2.0)
l, _, mir, at = mirror(A_, 'v1'); w = arch(at(-5.6), 0.8, FL + 4.0, FL + 4.75, 0.4); NI = [arch(at(c), 1.7, FL + 0.55, FL + 2.7, 0.85) for c in (-2.3, 0.6, 3.5)]; rough(A_, 'v1', BY, line=0.5, holes=[w, *NI]); window(k, l, w, 1.1, BRICK2, bars=(2, 3), bar=0x5a4a40, tone=(0x55709a, 0x9fc0b8), glow=0.8)
def harness(l, s, o, y, col=STEEL_):
    """A suit of plate on its stand: a helmet with its slit, a breastplate, shoulders, skirt, no hands and no legs under it, so nobody takes it for a man."""
    p = l.p(s, o); k.box('lit wood', p[0] - 0.24, p[0] + 0.24, p[1] - 0.24, p[1] + 0.24, y, y + 0.06, OAK_); k.lathe('lit wood', *p, [(0.035, y + 0.06), (0.035, y + 0.75)], OAK_, 6, cap=False)
    k.lathe('lit metal', *p, [(0.25, y + 0.62), (0.17, y + 0.88), (0.24, y + 1.12), (0.25, y + 1.3), (0.12, y + 1.42)], col, 12); [k.lathe('lit metal', *l.p(s + e * 0.29, o), [(0.02, y + 1.12), (0.12, y + 1.18), (0.13, y + 1.32), (0.03, y + 1.42)], dim(col, 0.92), 8) for e in (-1, 1)]
    k.lathe('lit metal', *p, [(0.1, y + 1.46), (0.145, y + 1.54), (0.15, y + 1.68), (0.1, y + 1.8), (0.0, y + 1.85)], col, 10, cap=False); l.block(k, 'lit metal', s - 0.1, s + 0.1, o + 0.12, o + 0.155, y + 1.635, y + 1.665, INK_)
for g in NI:
    s = (g.bounds[0] + g.bounds[2]) / 2; reveal(k, l, g, 0, 0.75, BRICK2, 'lit brick'); face(k, 'lit render', l, g, 1.2, WHITE_, -0.75); harness(l, s, -0.36, FL + 0.56); H.lamps.append((*l.p(s, -0.2), FL + 3.2, 1.5)); l.block(k, 'lamp', s - 0.3, s + 0.3, -0.5, -0.42, FL + 3.3, FL + 3.33, LIN, '', True)
l0, _, _, at0 = mirror(A_, 'v0')
for i, c in enumerate((-4.6, -2.3, 2.3, 4.6)):                                 # (shields with plain fields of colour, crossed halberds between them)
    s = at0(c); P = Polygon([(s - 0.42, FL + 3.4), (s + 0.42, FL + 3.4), (s + 0.4, FL + 2.75), (s + 0.2, FL + 2.4), (s, FL + 2.22), (s - 0.2, FL + 2.4), (s - 0.4, FL + 2.75)]); C1, C2 = ((0x8c3a2e, 0xd9b95a), (0x35557a, 0xe9e4d6), (0xd9b95a, 0x35557a), (0xe9e4d6, 0x8c3a2e))[i]
    face(k, 'lit render', l0, P.intersection(box(-99, -99, s, 99)), 2, C1, 0.08); face(k, 'lit render', l0, P.intersection(box(s, -99, 99, 99)), 2, C2, 0.08); reveal_out(k, l0, P, 0.0, 0.08, INK_, 'lit metal')
s = at0(0); [k.bar('lit wood', l0.P(s - e * 0.9, 0.08, FL + 2.0), l0.P(s + e * 0.75, 0.08, FL + 4.0), 0.04, 0.04, OAK_) for e in (-1, 1)]; [face(k, 'lit metal', l0, Polygon([(s + e * 0.75, FL + 4.0), (s + e * 1.0, FL + 4.15), (s + e * 0.98, FL + 3.75), (s + e * 0.7, FL + 3.8)]), 2, STEEL_, 0.1) for e in (-1, 1)]
for i in range(9):
    u = -CI + 2 * CI * (i + 0.5) / 9; k.box('lit wood', u - 0.15, u + 0.15, CO, HI, BY - 0.34, BY, OAK_, 't')
    for l in (A_['v0'][0], A_['v1'][0]): q = l.at(u, 0); l.block(k, 'lit rubble', q - 0.16, q + 0.16, 0, 0.3, BY - 0.62, BY - 0.34, GRAN, 'i')
for i in range(8):
    for j in range(6): u0, v0 = -CI + 2 * CI * i / 8, CO + (HI - CO) * j / 6; k.face('lit boards', [(u0, v0, BY), (u0 + 2 * CI / 8, v0, BY), (u0 + 2 * CI / 8, v0 + (HI - CO) / 6, BY), (u0, v0 + (HI - CO) / 6, BY)], 0x7d5a40, (0, 0, -1))
for u in (-3.4, 3.4): chandelier(k, u, AR, FL + 3.9, 0.75, BY - 0.3, 10, INK_, 0.95)
for u in (-6.0, 6.0): sconce(A_['v0'][0], at0(u), 2.5, 1.6)

# ---------------------------------------------------------------- the King's Hall: two aisles of white star vaults on three octagonal pillars
KS, KR = FL + 3.3, 3.5; N0, N1 = -HI, -CO; nm = (N0 + N1) / 2; hall(box(N0, -HI, N1, HI), col=MIX(0xb27a5e, 0xa36c53, 0xbb8567), ceil=None, size=1.0, cy=FL + 6.2)
K_ = room(N0, -HI, N1, HI, (('u1', AR, AW, AS, AI), ('u1', -AR, AW, AS, AI))); BAY = 2 * HI / 4; hw = (N1 - N0) / 4; arc = lambda t: KS + KR * max(0.0, 1 - abs(t) ** 2.3) ** 0.62       # (t: -1 to 1 across a bay)
KW = (-3 * BAY / 2, -BAY / 2, BAY / 2, 3 * BAY / 2)
def bay_shape(n, i0, L_, s_of):
    """What an outer wall reaches up to under the vaults: an arch a bay."""
    return unary_union([Polygon([(s_of(c - h), KS - 0.02), *[(s_of(c + h * t / 10), arc(t / 10)) for t in range(-10, 11)], (s_of(c + h), KS - 0.02)]).buffer(0) for c, h in L_])
for n, L_ in (('u0', [(c, BAY / 2) for c in KW]), ('u1', [(c, BAY / 2) for c in KW]), ('v0', [(nm - hw, hw), (nm + hw, hw)]), ('v1', [(nm - hw, hw), (nm + hw, hw)])):
    l, _, mir, at = mirror(K_, n); X = bay_shape(n, 0, L_, at); wn = [arch(at(c), 0.9, FL + 4.3, FL + 5.15, 0.45) for c in KW] if n == 'u0' else [arch(at(nm + (0.0 if False else e * hw)), 0.9, FL + 3.6, FL + 4.6, 0.45) for e in (1,)] if n == 'v0' else []
    rough(K_, n, KS, WHITE_, WHITE_, 0, X, wn, 0.55, 'lit render', 'lit render', BRICK2)
    for g in wn: window(k, l, g, 1.1, WHITE_, bars=(2, 3), bar=0x5a4a40, tone=(0x55709a, 0x9fc0b8), glow=1.0)
    face(k, 'lit brick', l, sheet(0, l.L, FL, FL + 0.45).difference(unary_union([mir(arch(m, w + 0.68, FL - 1, FL + sp, r)) for m, w, sp, r in K_[n][2]])) if K_[n][2] else sheet(0, l.L, FL, FL + 0.45), 2.0, BRICK2, 0.05)
M_, NN = 10, 10
for iu, cu_ in enumerate((nm - hw, nm + hw)):
    for cv_ in KW:
        P = lambda s, t, d=0.0: (cu_ + hw * s, cv_ + BAY / 2 * t, max(arc(s), arc(t)) - d)
        for i in range(M_):
            for j in range(NN):
                s0, s1, t0, t1 = -1 + 2 * i / M_, -1 + 2 * (i + 1) / M_, -1 + 2 * j / NN, -1 + 2 * (j + 1) / NN; q = [P(s0, t0), P(s1, t0), P(s1, t1), P(s0, t1)]; sm, tm = (s0 + s1) / 2, (t0 + t1) / 2
                dn = (-(sm if abs(sm) < abs(tm) else 0.0), -(tm if abs(tm) < abs(sm) else 0.0), -1.0)
                if (s0 + s1) * (t0 + t1) > 0: k.face('lit render', [q[0], q[1], q[2]], WHITE_, dn); k.face('lit render', [q[0], q[2], q[3]], WHITE_, dn)
                else: k.face('lit render', [q[0], q[1], q[3]], WHITE_, dn); k.face('lit render', [q[1], q[2], q[3]], WHITE_, dn)
        def ribs(a_, b_, n=8, w=0.1, d=0.13):
            for i in range(n):
                p, r = P(*lerp(a_, b_, i / n), 0.05), P(*lerp(a_, b_, (i + 1) / n), 0.05); k.bar('lit render', p, r, w * 1.6, d, 0xc98d74)
        for a_ in (-1, 1):
            for b_ in (-1, 1): ribs((a_ * 0.97, b_ * 0.97), (0, 0)); ribs((a_ * 0.97, b_ * 0.97), (0, b_ * 0.42), 6); ribs((a_ * 0.97, b_ * 0.97), (a_ * 0.42, 0), 6)
            ribs((0, a_ * 0.42), (0, 0), 3); ribs((a_ * 0.42, 0), (0, 0), 3)
for v in (-BAY, 0.0, BAY): pillar(k, nm, v, 0.36, FL, KS + 0.12, WHITE_, cap=0xd9cfc0, n=8, foot=0.6, high=0.45)
for v in KW: chandelier(k, nm - hw, v, FL + 4.1, 0.62, KS + KR - 0.2, 8, INK_, 0.62); chandelier(k, nm + hw, v, FL + 4.1, 0.62, KS + KR - 0.2, 8, INK_, 0.62)
l, _, _, at = mirror(K_, 'u1')
for c in (-5.2, 0.0, 5.2):                                                     # (hangings of wool in plain broad stripes on the court's side)
    s = at(c); C = (0x8c3a2e, 0xd9b95a, 0x35557a, 0xe9e4d6); [face(k, 'lit render', l, sheet(s - 1.1 + 0.275 * i, s - 1.1 + 0.275 * (i + 1), FL + 1.5, FL + 3.6), 1.2, C[(i + int(c)) % 4 if i % 2 else 0], 0.05) for i in range(8)]; l.block(k, 'lit wood', s - 1.25, s + 1.25, 0.02, 0.1, FL + 3.6, FL + 3.68, OAK_)
for v in (-1.7, 1.7): floorlamp(N1 - 0.55, v)
l, _, _, at = mirror(K_, 'u0')
for c in KW[1:3]: s = at(c); l.block(k, 'lit wood', s - 1.3, s + 1.3, 0.06, 0.5, FL + 0.44, FL + 0.52, OAK_); [l.block(k, 'lit wood', s + e - 0.05, s + e + 0.05, 0.1, 0.46, FL, FL + 0.44, OAK_) for e in (-1.1, 1.1)]; post(*l.p(s, 0.28), 1.35, 0.27, FL + 0.6, l.d)

# ---------------------------------------------------------------- the lakeside hall: stone, a barrel of brick across, the way out
hall(box(-CI, -HI, CI, -CO), col=CLAY, ceil=None, size=1.0, cy=FL + 6.4); [through(e * (CO + CI) / 2, -AR, AW, 'u') for e in (-1, 1)]
N_ = room(-CI, -HI, CI, -CO, (('v0', 0, DW, DS, DR), ('v1', 0, 3.8, 2.3, 1.7), ('u0', -AR, AW, AS, AI), ('u1', -AR, AW, AS, AI))); NS = [arch(c + CI, 1.5, SP, FL + 5.0, 0.45) for c in (-4.8, 4.8)]; IN_, OUT_ = [DOOR(CI, 3.8, 2.3, 1.7)], [DOOR(CI, DW, DS, DR), *NS]
nl = Line((-CI, -AR), (CI, -AR), (0, 2 * CI)); lunettes(k, (-CI, -AR), (CI, -AR), HH, SP, RI, BRICK2, (OUT_, IN_) if nl.n[1] > 0 else (IN_, OUT_), n=7, step=1.7, part='lit brick', cheek=BRICK)
for s in (CI - 3.0, CI + 3.0): rib(k, Line((-CI, -AR), (CI, -AR), (0, 1)), s, 0.55, HH, SP, RI, BRICK, 14, 0.2, 'lit brick')
for n in ('u0', 'u1'): rough(N_, n, SP, line=2.0, extra=lune(0, 2 * HH, SP, RI))
l, _, _, at = mirror(N_, 'v0'); rough(N_, 'v0', SP, line=2.3)
for c in (-4.8, 4.8): s = at(c); g = arch(s, 1.5, SP, FL + 5.0, 0.45); w = arch(s, 0.8, FL + 3.55, FL + 4.5, 0.4); face(k, 'lit brick', l, g.difference(w), 1.7, BRICK2); slot(l, s, FL + 3.55, FL + 4.9)
[sconce(l, at(c), 2.3, 2.8) for c in (-3.0, 3.0)]; l = rough(N_, 'v1', SP, line=1.6); _, _, _, at = mirror(N_, 'v1'); [sconce(l, at(c), 2.3, 2.2) for c in (-4.6, 4.6)]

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
end(power=1.25, sky=(0.36, 0.46, 0.5))
