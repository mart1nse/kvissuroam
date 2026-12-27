"""The Old Observatory on Toomemägi (Lossi 40; J. W. Krause, 1810), the University's museum of astronomy, open to drive through (halls.py): in by the main door
into the foyer, left into the east hall past the Fraunhofer telescope or right into the west hall under its star chart, and out by a door in each hall's front
(Martin, 27 Dec 2026: "Let's do them! Find inside pics too, use whatever resource needed").
Known: the plan, the section and the four fronts to the centimetre (the architect's drawings of its restoration, ARC Projekt 2008-078, among the papers of the
museum's own competition, muuseum.ut.ee), where its windows, doors, piers and arches stand, and how each room looks (the photographs of the rooms in the same papers).
Guessed or changed so that a car gets through: the main door is 2.2 m wide, the foyer's side doors 2.1 (here 3.3 and 4), the foyer is two metres longer at the
stairs' cost, the outermost window of each hall's front is a doorway here, the lavatory in the west hall and one block of stone in the east one are left out.
The stairs, the cellar and the tower's own rooms are not there.
u: along the front to the east, 0 in the tower's middle; v: from the main door to the back (south).
Run: /tmp/bv/bin/python tools/tartu/blender/tahetorn.py"""
from inside import *

parts.hold(0.5)
FL, CL, HD = 31.75, 37.55, 35.1
EV, RIDGE = FL + 6.9, FL + 10.65
UW, UE, VF, VR, VB, UB = -16.94, 16.86, 3.47, 13.74, 18.68, 4.02            # (the halls' ends, their front and back, the rear wing's end, half the middle's width)
VM, T = 8.6, 1.1                                                            # (the tower's middle; how thick the walls are)
BODY, FRONT, REAR = box(UW, VF, UE, VR), box(-UB, 0, UB, VF + 0.1), box(-UB, VR - 0.1, UB, VB)
ALL = unary_union([BODY, FRONT, REAR]).simplify(0.01); ring_ = lambda g: list(orient(g, -1).exterior.coords)[:-1]
begin('tahetorn', (1292.25, 2989.05), (1302.25, 2988.65), ring_(ALL), FL, CL, HD, EV)
DW, DE = -13.6, 13.6                                                        # (the doors of the halls' fronts)
D0 = door('the main door', (0, 0), 3.3, 2.6, FL + 3.4); D1 = door('the west hall', (DW, VF), 3.6, 2.6, FL + 3.0); D2 = door('the east hall', (DE, VF), 3.6, 2.6, FL + 3.0)
F = lambda a, b, n: Line(a, b, n)
s, fine, far, k = kit('shell'), kit('fine'), kit('far'), kit('in')
WALL, TRIM, PLINTH, SASH, PANE, TILE, DOOR, RAIL, DARK, WHITE_ = 0xf0e8d6, 0xcfcdc8, 0xb4b2ae, 0x4a423c, 0x4f5866, 0xb4614a, 0x7a3328, 0xa9543f, 0x35343a, 0xf1efe9
IRON, BRASS_, COAL = 0x23232a, 0xa98042, 0x24242a
rnd = __import__('random').Random(11)
B = 30.4
WY, WZ, WW = FL + 1.6, FL + 5.7, 1.64                                       # (a window's foot, head and width)


# ---------------------------------------------------------------- outside
def front_(l, wins, d=None, over=None, y1=EV):
    """A front: its plaster, its tall windows, its doorway (over: the foot and head of the window above it), a plinth, a cornice and what stands out of it."""
    x = 0
    for p, q in [*([(d['s'] - d['w'] / 2, d['s'] + d['w'] / 2)] if d else []), (l.L, l.L)]:
        if p - x > 0.05: pierced(l, x, p, B, y1, [(a - w / 2, a + w / 2, c, e) for a, w, c, e in wins], 'plaster', WALL, 0.24, SASH, PANE, 0.16, 0.42, vary=0.03); l.block(s, 'concrete', x, p, 0, 0.06, B, FL + 0.5, PLINTH, 'i')
        x = q
    if d: a, w, h = d['s'], d['w'], d['head']; pierced(l, a - w / 2, a + w / 2, h, y1, [(a - over[2] / 2, a + over[2] / 2, over[0], over[1])] if over else [], 'plaster', WALL, 0.24, SASH, PANE, 0.16, 0.42, vary=0.03)
    for a, b, c, o in ((y1 - 0.72, y1 - 0.62, TRIM, 0.06), (y1 - 0.34, y1 - 0.22, TRIM, 0.16), (y1 - 0.22, y1, TRIM, 0.28)): l.block(s, 'plaster', -o * (l.L > 6 or abs(l.n[1]) > 0.5), l.L + o * (l.L > 6 or abs(l.n[1]) > 0.5), 0, o, a, b, c, 'i')
    for a, w, c, e in [*wins, *([(d['s'], over[2], *over[:2])] if over else [])]:
        if c < FL + 2: l.block(fine, 'concrete', a - w / 2 - 0.08, a + w / 2 + 0.08, 0, 0.1, c - 0.1, c, TRIM, 'i')
        for i in range(1, 4): l.block(fine, 'paint', a - w / 2 + w * i / 4 - 0.02, a - w / 2 + w * i / 4 + 0.02, -0.22, -0.17, c, e, SASH, 'itb')
        n = max(2, round((e - c) / 0.5))
        for i in range(1, n): l.block(fine, 'paint', a - w / 2, a + w / 2, -0.22, -0.17, c + (e - c) * i / n - 0.02, c + (e - c) * i / n + 0.02, SASH, 'iaz')
one = lambda l, u, v, w=WW, a=WY, b=WZ: (l.at(u, v), w, a, b)
for l in H.F:
    (mu, mv), hor = l.p(l.L / 2), abs(l.n[1]) > 0.5
    if hor and mv < 0.2: front_(l, [], D0, (FL + 3.62, FL + 5.3, 2.1)); MAIN = l
    elif hor and mv < 5: front_(l, [one(l, q, mv) for q in ((-7.0, -10.5) if mu < 0 else (10.3,))], D1 if mu < 0 else D2, (FL + 3.4, WZ, WW)); q = l.at(6.9, mv); l.block(s, 'wood', q - 0.42, q + 0.42, 0, 0.05, WY - 0.3, EV - 0.72, DARK, 'i') if mu > 0 else None
    elif hor and mv < 15: front_(l, [one(l, q, mv) for q in ((-7.0, -10.5, -14.0) if mu < 0 else (10.3, 13.8))]); q = l.at(6.9, mv); l.block(s, 'wood', q - 0.42, q + 0.42, 0, 0.05, WY - 0.3, EV - 0.72, DARK, 'i') if mu > 0 else None
    elif hor: front_(l, [one(l, q, mv, 1.1, y, y + 1.9) for q in (-1.7, 1.7) for y in (FL + 0.9, FL + 4.0)])
    elif abs(mu) > 10: front_(l, [one(l, mu, q) for q in ((6.1, 11.1) if mu > 0 else (6.1,))])
    else: front_(l, [one(l, mu, 16.2, 1.1, y, y + 1.9) for y in (FL + 0.9, FL + 4.0)] if mv > 10 else [])
# the main door: its grey border, its two leaves folded open against the wall, the lamp, the plate
l, m, w = MAIN, D0['s'], D0['w'] / 2
for a, b in ((m - w - 0.24, m - w), (m + w, m + w + 0.24)): l.block(s, 'plaster', a, b, 0, 0.07, FL - 0.1, FL + 5.5, TRIM, 'i')
l.block(s, 'plaster', m - w - 0.24, m + w + 0.24, 0, 0.07, FL + 5.5, FL + 5.74, TRIM, 'i'); l.block(s, 'wood', m - w, m + w, -0.2, 0.05, FL + 3.4, FL + 3.58, DOOR, 'i')
for a in (0.25, 7.35): l.block(s, 'plaster', a - 0.25, a + 0.45, 0, 0.09, FL + 0.5, EV - 0.72, WHITE_, 'i')
def leafs(d, kk, col=DOOR, h=None):
    """A door's leaves, open into the wall's depth."""
    l, a, b, h = d['line'], d['s'] - d['w'] / 2, d['s'] + d['w'] / 2, h or d['head']
    for x, n in ((a, 1), (b, -1)):
        q, e = l.p(x + n * 0.03, -T), l.p(x + n * 0.03, -0.12); g = Line(q, e, (l.d[0] * n, l.d[1] * n)); g.block(kk, 'wood', 0, g.L, 0, 0.06, FL, h - 0.03, col, 'i')
        for i in range(4): y = FL + 0.15 + (h - FL - 0.25) * i / 4; g.sheet(kk, 'wood', 0.12, g.L - 0.12, y, y + (h - FL - 0.25) / 4 - 0.1, dim(col, 0.8), 0.065)
for d in (D0, D1, D2): leafs(d, fine); l2 = d['line']
for d in (D0, D1, D2):                                                          # (granite slabs before each door, down to the lawn)
    l2, a, b = d['line'], d['s'] - d['w'] / 2, d['s'] + d['w'] / 2; n = 4
    for i in range(n): p, q = i / n, (i + 1) / n; y = lambda t: FL + (d['g'] - 0.03 - FL) * t; s.face('concrete', [l2.P(a, d['far'] * p, y(p)), l2.P(b, d['far'] * p, y(p)), l2.P(b, d['far'] * q, y(q)), l2.P(a, d['far'] * q, y(q))], (0xb5a9a0, 0xaaa19b)[i % 2], (0, 0, 1))
    for x, n_ in ((a, l2.W), (b, l2.E)): s.face('concrete', [l2.P(x, 0, FL), l2.P(x, d['far'], d['g']), l2.P(x, d['far'], d['g'] - 0.3), l2.P(x, 0, d['g'] - 0.3)], 0x9a938c, n_)
x = m + w + 0.62; l.block(fine, 'metal', x - 0.03, x + 0.03, 0, 0.55, FL + 3.5, FL + 3.56, IRON); fine.lathe('metal', *l.p(x, 0.55), [(0.02, FL + 3.5), (0.13, FL + 3.42), (0.16, FL + 3.0), (0.05, FL + 2.92)], IRON, 6); fine.lathe('lamp', *l.p(x, 0.55), [(0.11, FL + 3.02), (0.135, FL + 3.38)], 0xffdf9e, 6)
for x in (m - w - 0.7, m + w + 0.62): l.block(fine, 'paint', x - 0.25, x + 0.25, 0, 0.03, FL + 1.75, FL + 2.0, 0x3f3270, 'i')

# the roofs: red tiles over the halls and the rear wing, hipped; the middle's low gable
o = 0.32
def slab(P, y, col, n, part='pantiles'): s.face(part, [(*p, y(*p)) for p in P], col, n); H.roofs.append(dict(p=P, y=y))
R0, R1, hv = UW + 5.0, UE - 5.0, (VF + VR) / 2; run = VR - hv + o
pf, pb = slope((0, VF - o, EV), (1, VF - o, EV), (0, hv, RIDGE)), slope((0, VR + o, EV), (1, VR + o, EV), (0, hv, RIDGE))
slab([(UW - o, VF - o), (UE + o, VF - o), (R1, hv), (R0, hv)], pf, TILE, (0, -0.7, 1)); slab([(UW - o, VR + o), (UE + o, VR + o), (R1, hv), (R0, hv)], pb, dim(TILE, 0.95), (0, 0.7, 1))
slab([(UW - o, VF - o), (R0, hv), (UW - o, VR + o)], slope((UW - o, 0, EV), (UW - o, 1, EV), (R0, 0, RIDGE)), dim(TILE, 0.9), (-0.7, 0, 1)); slab([(UE + o, VF - o), (R1, hv), (UE + o, VR + o)], slope((UE + o, 0, EV), (UE + o, 1, EV), (R1, 0, RIDGE)), dim(TILE, 1.04), (0.7, 0, 1))
for a, b in (((UW - o, VF - o, EV), (R0, hv, RIDGE)), ((UW - o, VR + o, EV), (R0, hv, RIDGE)), ((UE + o, VF - o, EV), (R1, hv, RIDGE)), ((UE + o, VR + o, EV), (R1, hv, RIDGE)), ((R0, hv, RIDGE), (R1, hv, RIDGE))): fine.bar('metal', a, b, 0.2, 0.12, dim(TILE, 0.8))
PK = EV + 1.75                                                                  # (the gable over the main door: grey metal behind it, as low as its peak)
GV = hv - (hv - VF + o) * (1 - (PK - EV) / (RIDGE - EV))                        # (where its ridge runs into the halls' roof)
for g in (-1, 1): slab([(g * (UB + o), -o), (0, -o), (0, GV), (g * (UB + o), VF - o)], slope((g * (UB + o), 0, EV), (g * (UB + o), 1, EV), (0, 0, PK)), 0x8d9095, (g * 0.4, 0, 1), 'metal')
s.face('plaster', [(-UB, 0.02, EV), (UB, 0.02, EV), (0, 0.02, PK - 0.2)], WALL, (0, -1, 0))
for g in (-1, 1): s.bar('plaster', (g * (UB + 0.3), -0.12, EV + 0.1), (0, -0.12, PK), 0.34, 0.2, TRIM)
rv = VB - 4.0
for g in (-1, 1): slab([(g * (UB + o), VR + o), (g * (UB + o), VB + o), (0, rv), (0, hv + 1.2)], slope((g * (UB + o), 0, EV), (g * (UB + o), 1, EV), (0, 0, EV + 3.0)), dim(TILE, 1.0 if g > 0 else 0.9), (g * 0.7, 0, 1))
slab([(-UB - o, VB + o), (UB + o, VB + o), (0, rv)], slope((0, VB + o, EV), (1, VB + o, EV), (0, rv, EV + 3.0)), dim(TILE, 0.96), (0, 0.7, 1))

# the tower: the round drum, the wooden gallery on its brackets, the turning room with its shutters, its crown and the flag
N = 16; pt = lambda r, i, n=N, h=0.5: (r * math.cos(2 * math.pi * (i + h) / n), VM + r * math.sin(2 * math.pi * (i + h) / n))
def band(r0, r1, y0, y1, part, col, n=N, kk=None):
    for i in range(n): a, b, c, d_ = pt(r0, i, n), pt(r0, i + 1, n), pt(r1, i + 1, n), pt(r1, i, n); q = 2 * math.pi * (i + 1) / n; (kk or s).face(part, [(*a, y0), (*b, y0), (*c, y1), (*d_, y1)], col(i) if callable(col) else col, (math.cos(q), math.sin(q), 0) if abs(y1 - y0) > 0.01 else (0, 0, 1 if r1 < r0 else -1))
GF = FL + 13.4
s.lathe('plaster', 0, VM, [(4.05, EV - 0.3), (4.05, GF - 0.5)], WALL, 32, cap=False); s.lathe('plaster', 0, VM, [(4.05, GF - 0.62), (4.2, GF - 0.5), (4.2, GF - 0.2)], TRIM, 32, cap=False)
for i in range(6):                                                              # (its small windows)
    q = math.pi * (i / 3 + 1 / 6); c, z = math.cos(q), math.sin(q); w = F((4.06 * c - 0.42 * z, VM + 4.06 * z + 0.42 * c), (4.06 * c + 0.42 * z, VM + 4.06 * z - 0.42 * c), (c, z))
    if z < 0.9: w.sheet(s, 'glass', 0, w.L, GF - 2.4, GF - 1.1, PANE, 0.0); [w.block(fine, 'paint', a, a + 0.07, -0.05, 0.05, GF - 2.4, GF - 1.1, WHITE_, '') for a in (0, 0.385, 0.77)]; [w.block(fine, 'paint', 0, w.L, -0.05, 0.05, y, y + 0.07, WHITE_, '') for y in (GF - 2.45, GF - 1.8, GF - 1.15)]
band(4.1, 5.6, GF - 0.22, GF - 0.22, 'wood', dim(RAIL, 0.6)); band(5.6, 5.6, GF - 0.25, GF, 'wood', dim(RAIL, 0.85)); band(5.6, 3.8, GF, GF, 'wood', 0x8a7a6e)
for i in range(N):
    a, b = pt(5.62, i), pt(5.62, i + 1); l = F(a, b, ((a[0] + b[0]), (a[1] + b[1]) - 2 * VM)); L_ = l.L
    l.block(s, 'wood', 0, L_, -0.06, 0.03, GF + 0.02, GF + 0.62, RAIL, ''); l.block(s, 'wood', -0.05, L_ + 0.05, -0.1, 0.08, GF + 1.28, GF + 1.4, dim(RAIL, 0.9), ''); l.block(fine, 'wood', -0.05, L_ + 0.05, -0.08, 0.06, GF + 0.62, GF + 0.7, dim(RAIL, 0.85), '')
    l.block(s, 'wood', -0.07, 0.07, -0.09, 0.07, GF, GF + 1.34, dim(RAIL, 1.06), 'b')
    for j in range(2): p, q = L_ * j / 2 + 0.06, L_ * (j + 1) / 2; fine.bar('wood', l.P(p, -0.01, GF + 0.72), l.P(q, -0.01, GF + 1.28), 0.05, 0.05, RAIL); fine.bar('wood', l.P(q, -0.01, GF + 0.72), l.P(p, -0.01, GF + 1.28), 0.05, 0.05, RAIL)
    u, v = pt(1, i, h=0.5); s.bar('wood', (u * 4.1, VM + (v - VM) * 4.1, GF - 1.25), (u * 5.3, VM + (v - VM) * 5.3, GF - 0.25), 0.16, 0.18, 0x4b3a34); s.bar('wood', (u * 4.1, VM + (v - VM) * 4.1, GF - 0.32), (u * 5.5, VM + (v - VM) * 5.5, GF - 0.32), 0.16, 0.16, 0x4b3a34)
RT, M_ = FL + 18.1, 12
band(3.87, 3.87, GF, RT, 'wood', lambda i: (0x4b403c, 0x564a44)[i % 2], M_); band(3.87, 4.15, RT - 0.05, RT, 'wood', RAIL, M_); band(4.15, 4.15, RT, RT + 0.42, 'wood', RAIL, M_); band(4.15, 0.02, RT + 0.42, RT + 0.42, 'metal', 0x6d6f74, M_)
for i in range(M_):
    a, b = pt(3.88, i, M_), pt(3.88, i + 1, M_); l = F(a, b, (a[0] + b[0], a[1] + b[1] - 2 * VM)); l.block(s, 'wood', -0.12, 0.2, -0.05, 0.1, GF, RT, WHITE_, 'tb')
    if i % 3 == 1: l.sheet(s, 'glass', 0.45, l.L - 0.35, GF + 0.95, RT - 0.7, 0x5a6470, 0.02); [l.block(fine, 'paint', q, q + 0.08, 0, 0.06, GF + 0.95, RT - 0.7, 0xd9b04a, 'i') for q in (0.4, l.L / 2, l.L - 0.4)]; [l.block(fine, 'paint', 0.4, l.L - 0.32, 0, 0.06, y, y + 0.08, 0xd9b04a, 'i') for y in (GF + 0.9, (GF + RT) / 2, RT - 0.72)]
    if i % 4 != 2: l.block(s, 'wood', 0.25, l.L - 0.25, -0.2, 0.0, RT + 0.42, RT + 1.4, WHITE_, 'b'); [l.block(fine, 'wood', q, q + 0.3, 0.0, 0.03, RT + 0.6, RT + 1.25, dim(WHITE_, 0.88), 'i') for q in (0.42, l.L - 0.72)]
s.lathe('metal', 0, VM, [(0.07, RT + 0.4), (0.045, FL + 23.4)], 0xe9e9ea, 8); s.lathe('metal', 0, VM, [(0.0, FL + 23.35), (0.1, FL + 23.45), (0.0, FL + 23.6)], BRASS_, 8)
for i, c in enumerate((0xf2f2ef, 0x2a2b30, 0x3f74b8)):
    for j in range(4): z = lambda t: 0.16 * math.sin(t * 5.0); p, q = 0.06 + j * 0.42, 0.06 + (j + 1) * 0.42; [s.face('sheet' if 0 else 'paint', [(p, VM + z(p), FL + 22.1 + i * 0.34), (q, VM + z(q), FL + 22.0 + i * 0.34), (q, VM + z(q), FL + 22.34 + i * 0.34), (p, VM + z(p), FL + 22.44 + i * 0.34)], c, (0, n, 0)) for n in (-1, 1)]
for u, v in ((-9.4, 9.6), (9.9, 9.6)): s.box('brick', u - 0.4, u + 0.4, v - 0.35, v + 0.35, RIDGE - 1.6, RIDGE + 0.9, 0xe4ddd0, 'b'); s.box('metal', u - 0.47, u + 0.47, v - 0.42, v + 0.42, RIDGE + 0.9, RIDGE + 1.0, 0x6d6f74)


# ---------------------------------------------------------------- inside
s = None
CREAM, HALLW, PINK = 0xf1ead6, 0xf0ead9, 0xe3d6cd                           # (the foyer's walls, the halls', the clock room's)
MAH, OAK_, GRAN, VIO, ORG, REDP = 0x6e2f25, 0x8f6844, 0x8a6448, 0x4b3b86, 0xe0733a, 0xb4482e
FV1, IU, HV0, HV1, WI, EI = 8.9, 2.9, 4.54, 12.67, -15.83, 15.75
NV0, NV1, NH = 4.62, 8.62, FL + 4.2                                         # (the ways from the foyer into the halls)
CV0, CV1, CC, KH = 11.5, 17.56, FL + 3.4, FL + 2.7                          # (the clock room, its ceiling, its doors' heads)
def tube(P, r, col, part='lit metal'):
    for p, q in zip(P, P[1:]): k.bar(part, p, q, r * 2, r * 2, col)
def disc_(l, x, y, r, o, col, part='lit render', n=20): k.face(part, [l.P(x + r * math.cos(2 * math.pi * i / n), o, y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], col, l.N)
def hoop(c, ax, r, w, col, n=28, part='lit metal'):
    """A ring in an upright plane: c its middle, ax the way its plane runs (u, v)."""
    P = [(c[0] + ax[0] * r * math.cos(2 * math.pi * i / n), c[1] + ax[1] * r * math.cos(2 * math.pi * i / n), c[2] + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; tube(P, w, col, part)
def shut(l, gaps, top):
    x = 0
    for p, q in [*sorted((a, b) for a, b, h in gaps), (l.L, l.L)]:
        if p - x > 0.05: both(l.p(x), l.p(p), l.n, top)
        x = q
def room(l, y1, col, gaps=(), panes=(), size=1.7, part='lit render', deep=0.7, skirt=None, sky=0xb9c9e6, power=2.6):
    """A room's wall: its ways (from, to, head), its windows (from, to, foot, head), a moulding under the ceiling, a skirting."""
    got = [rect(p, q, H.floor - 1, h) for p, q, h in gaps] + [pane(k, l, (p + q) / 2, q - p, a, b, 0, None, deep, part, col, 4, 0.52, sky, power, 0x8d8378) for p, q, a, b in panes]
    plate(k, l, rect(0, l.L, H.floor, y1).difference(unary_union(got)) if got else rect(0, l.L, H.floor, y1), part, col, size); shut(l, gaps, H.floor + 3)
    x = 0
    for p, q in [*sorted((a, b) for a, b, h in gaps), (l.L, l.L)]:
        if skirt and p - x > 0.1: l.block(k, 'lit wood', x, p, 0, 0.04, H.floor, H.floor + 0.24, skirt, 'ib')
        x = q
    l.block(k, 'lit render', 0, l.L, 0, 0.12, y1 - 0.2, y1, dim(col, 1.02), 'it'); l.block(k, 'lit render', 0, l.L, 0, 0.06, y1 - 0.32, y1 - 0.2, col, 'it')
    for p, q, a, b in panes: l.block(k, 'lit render', p - 0.05, q + 0.05, 0, 0.1, a - 0.08, a, dim(col, 0.95), 'i')
def neck(l, a, b, h, col, deep=T, part='lit render'):
    a, b = min(a, b), max(a, b); edge(k, l, head((a + b) / 2, b - a, H.floor, h, 0, None), -deep, 0, part, col); [both(l.p(x, 0), l.p(x, -deep), l.d, H.floor + 3) for x in (a, b)]; return a, b, h
def washer(l, x, y, p=2.2): l.block(k, 'lit render', x - 0.2, x + 0.2, 0, 0.14, y, y + 0.12, 0x9b9a98, 'i'); l.block(k, 'lamp', x - 0.18, x + 0.18, 0.02, 0.12, y + 0.12, y + 0.125, 0xfff0d2, 'iazb'); H.lamps.append((*l.p(x, 0.45), y + 0.35, p))
def leaf(u, v, way, w, y0, h, cols=(MAH, REDP), n=6):
    """A tall painted door leaf standing open: dark frame, red panels."""
    l = F((u, v), (u + way[0] * w, v + way[1] * w), (way[1], -way[0])); l.block(k, 'lit wood', 0, l.L, -0.04, 0.04, y0, y0 + h, cols[0], 'b')
    for i in range(n): a = y0 + 0.16 + (h - 0.24) * i / n; [l.block(k, 'lit render', 0.12, l.L - 0.12, o0, o1, a, a + (h - 0.24) / n - 0.13, cols[1], sk) for o0, o1, sk in ((0.04, 0.05, 'i'), (-0.05, -0.04, 'o'))]
def stool(u, v, h=0.62, r=0.2, col=0xb9322c): k.lathe('lit wood', u, v, [(r, FL + h - 0.05), (r, FL + h)], col, 10); [k.bar('lit wood', (u + a * r, v + b * r, FL), (u + a * r * 0.6, v + b * r * 0.6, FL + h - 0.04), 0.045, 0.045, dim(col, 0.9)) for a in (-1, 1) for b in (-1, 1)]
def rail_(P):
    """Low posts with a cord, as round what may not be touched."""
    for u, v in P: k.lathe('lit metal', u, v, [(0.13, FL), (0.13, FL + 0.03), (0.018, FL + 0.04), (0.018, FL + 0.8)], 0x9fa1a3, 8)
    for (a, b), (c, d) in zip(P, P[1:]): tube([(a, b, FL + 0.76), ((a + c) / 2, (b + d) / 2, FL + 0.6), (c, d, FL + 0.76)], 0.012, 0x5b4a40)
def label(u, v, turn=0.0): c, z = math.cos(turn), math.sin(turn); k.bar('lit metal', (u, v, FL), (u, v, FL + 0.95), 0.03, 0.03, 0x9fa1a3); k.face('lit render', [(u + c * a - z * b, v + z * a + c * b, FL + 0.98 - b * 0.4) for a, b in ((-0.2, -0.14), (0.2, -0.14), (0.2, 0.14), (-0.2, 0.14))], WHITE_, (0, 0, 1))
def scope(u, v, way, y, L_, r, col=BRASS_, tilt=0.35, h=None):
    """A small telescope on its stand of three legs."""
    d = (way[0] * math.cos(tilt), way[1] * math.cos(tilt), math.sin(tilt)); P = lambda t: (u + d[0] * t, v + d[1] * t, y + d[2] * t)
    tube([P(-L_ * 0.45), P(L_ * 0.55)], r, col); tube([P(L_ * 0.5), P(L_ * 0.62)], r * 1.25, dim(col, 0.8)); tube([P(-L_ * 0.58), P(-L_ * 0.45)], r * 0.55, dim(col, 0.75))
    if h: [k.bar('lit wood', (u, v, y - 0.08), (u + 0.42 * math.cos(q), v + 0.42 * math.sin(q), h), 0.04, 0.05, OAK_) for q in (0.4, 2.5, 4.6)]
STONE = (0xa09a86, 0x8f8f80, 0xa98f7c, 0x9a8f7a, 0x86897c, 0xb0a48c)
fl = lambda i, j: STONE[(i * 7 + j * 13 + i * j) % 6]

# ---- the foyer: slabs of limestone, the glass porch, the star arc on one wall and a galaxy on the other, the desk under two lamps
foy = box(-IU, 1.11, IU, FV1); hall(unary_union([foy, box(-D0['w'] / 2, 0, D0['w'] / 2, 1.2)]), 'lit limestone', fl, None, size=1.1); hall(foy, None, 0, 0xf2eee2, cy=CL, name='foyer')
hall(box(IU, NV0, 4.02, NV1), 'lit boards', 0x68493f, None); hall(box(-4.02, NV0, -IU, NV1), 'lit boards', 0x6a321e, None)
LN, LS, LE, LW = F((-IU, 1.11), (IU, 1.11), (0, 1)), F((-IU, FV1), (IU, FV1), (0, -1)), F((IU, 1.11), (IU, FV1), (-1, 0)), F((-IU, 1.11), (-IU, FV1), (1, 0))
g = neck(LN, LN.at(-D0['w'] / 2, 1.11), LN.at(D0['w'] / 2, 1.11), D0['head'], CREAM); q = LN.at(0, 1.11)
room(LN, CL, CREAM, [g], [(q - 1.05, q + 1.05, FL + 3.62, FL + 5.3)])
ge = neck(LE, LE.at(IU, NV0), LE.at(IU, NV1), NH, CREAM); gw = neck(LW, LW.at(-IU, NV0), LW.at(-IU, NV1), NH, CREAM); room(LE, CL, CREAM, [ge]); room(LW, CL, CREAM, [gw])
room(LS, CL, CREAM, [], [(LS.at(-0.4, FV1) if LS.d[0] > 0 else LS.at(0.4, FV1), LS.at(0.4, FV1) if LS.d[0] > 0 else LS.at(-0.4, FV1), FL + 3.5, FL + 4.5)], sky=0x6f6a66, power=0.8)
for r in (2.2, 2.45): tube([(r * 1.05 * math.cos(2 * math.pi * i / 32), 4.9 + r * 1.35 * math.sin(2 * math.pi * i / 32), CL - 0.03) for i in range(33)], 0.035, 0xf2eee2, 'lit render')
for u in (-2.15, 2.15): k.box('lit metal', u - 0.05, u + 0.05, 2.35, 2.45, FL, FL + 3.5, IRON); k.box('clear', u - 0.01, u + 0.01, 1.15, 2.35, FL + 0.1, FL + 3.45, 0x9fb0b4); k.box('lit metal', u - 0.05, u + 0.05, 1.12, 2.45, FL + 3.45, FL + 3.55, IRON); both((u, 1.11), (u, 2.45), (1, 0), FL + 3)
k.box('lit metal', -2.2, 2.2, 2.33, 2.47, FL + 3.42, FL + 3.58, IRON); [k.box('lit metal', u - 0.03, u + 0.03, 1.12, 2.4, FL + 3.46, FL + 3.54, IRON) for u in (-0.75, 0.75)]
k.box('lit render', -1.2, 1.2, 2.7, 4.3, FL + 0.004, FL + 0.018, 0x1f2024); k.box('lit render', -1.3, 1.3, 6.2, 7.4, FL + 0.004, FL + 0.018, 0x1f2024)
l = LE; a, b = 1.55, 3.25                                                       # (the arc's map, drawn as the old engraving is)
l.block(k, 'lit render', a, b, 0, 0.03, FL + 0.8, FL + 4.6, 0xdccdb2, 'i')
Z = [(a + (b - a) * (0.55 + 0.16 * math.sin(i * 2.1) + 0.05 * math.sin(i * 5.3)), FL + 1.0 + i * 0.17) for i in range(21)]; Z2 = [(x + (0.16 if i % 2 else -0.17), y + 0.05) for i, (x, y) in enumerate(Z)]
for L_ in (Z, Z2, [q for w in zip(Z, Z2) for q in w]): [k.bar('lit render', l.P(p[0], 0.036, p[1]), l.P(q[0], 0.036, q[1]), 0.016, 0.008, 0x6f5746) for p, q in zip(L_, L_[1:])]
l.block(k, 'lit render', (a + b) / 2 + 0.08, (a + b) / 2 + 0.095, 0.03, 0.036, FL + 0.9, FL + 4.5, 0x8f7560, 'i')
def stars(l, s0, s1, y0, y1, n, o=0.05, glow=lambda x, y: 0.0, big=1.0, clip=None):
    """Stars on a dark wall: little lit squares, more of them where it glows."""
    c = 0
    while c < n:
        x, y = s0 + (s1 - s0) * rnd.random(), y0 + (y1 - y0) * rnd.random()
        if rnd.random() > 0.35 + glow(x, y) or clip and not clip(x, y): continue
        c += 1; r = (0.012 + 0.022 * rnd.random() ** 4) * big; k.face('lamp', [l.P(x - r, o, y), l.P(x, o, y - r), l.P(x + r, o, y), l.P(x, o, y + r)], (0xffffff, 0xffe9c4, 0xcfe0ff)[c % 3], l.N, True)
l = LW; a, b = 0.95, 3.2; gx, gy = (a + b) / 2, FL + 3.0
gal = lambda x, y: max(0.0, 1 - math.hypot(((x - gx) * 0.8 + (y - gy) * 0.6) / 0.38, ((y - gy) * 0.8 - (x - gx) * 0.6) / 1.25))
l.block(k, 'lit render', a, b, 0, 0.04, FL + 1.1, FL + 4.9, 0x0e0f16, 'i'); plate(k, l, rect(a + 0.02, b - 0.02, FL + 1.12, FL + 4.88), 'lamp', lambda x, y: mixed(0x0b0c14, 0xd9d2cf, gal(x, y) ** 1.3 * 0.9), 0.14, 0.045, True); stars(l, a + 0.05, b - 0.05, FL + 1.2, FL + 4.8, 46, 0.055, gal)
bench(k, -IU + 0.32, 2.6 + 0.6, (0, 1), 1.9, 0x3b3b40) if 0 else k.box('lit wood', -IU + 0.06, -IU + 0.5, 2.0, 4.3, FL + 0.4, FL + 0.48, 0x33333a)
for v in (2.1, 4.1): k.box('lit metal', -IU + 0.1, -IU + 0.46, v, v + 0.05, FL, FL + 0.4, IRON)
post(-IU + 0.28, 3.15, 0.25, 1.15, FL + 1.0)
l = LS; m = l.L / 2                                                             # (the black desk with its shelves)
l.block(k, 'lit render', m - 1.5, m + 1.5, 0, 0.5, FL, FL + 2.5, 0x1f1f25, 'ib'); l.block(k, 'lamp', m - 1.3, m + 1.3, 0.5, 0.505, FL + 2.28, FL + 2.32, 0xf4ecff, 'i'); H.lamps.append((*l.p(m, 1.1), FL + 2.1, 4.0))
for i in range(5):
    for j in range(4): c = (0xe9e3f0, 0x9c7fd0, 0xd94f6f, 0x7fc0e8, 0xf0c25a, 0x5fa88a)[(i * 3 + j * 5) % 6]; l.block(k, 'lit render', m - 1.25 + i * 0.52, m - 1.25 + i * 0.52 + 0.4, 0.5, 0.53, FL + 1.0 + j * 0.32, FL + 1.22 + j * 0.32, c, 'i')
l.block(k, 'lit render', m - 1.5, m + 1.5, 0.5, 0.95, FL, FL + 0.95, 0x26262d, 'ib'); post(*l.p(m, 0.5), 1.5, 0.5, FL + 2.4, l.d)
for x in (m - 2.1, m + 2.1):
    for y in (2.55, 3.12): l.block(k, 'lamp', x - 0.07, x + 0.07, 0.08, 0.2, FL + y, FL + y + 0.52, 0xfff4dc, 'i')
    l.block(k, 'lit metal', x - 0.1, x + 0.1, 0, 0.22, FL + 2.48, FL + 2.55, IRON, 'i'); l.block(k, 'lit metal', x - 0.1, x + 0.1, 0, 0.22, FL + 3.64, FL + 3.7, IRON, 'i'); H.lamps.append((*l.p(x, 0.55), FL + 3.2, 7.0))
leaf(4.06, NV1 + 0.05, (0, 1), 1.05, FL, 4.1); leaf(-4.06, NV1 + 0.05, (0, 1), 1.05, FL, 4.1)
k.lathe('lamp', 0, 4.9, [(0.0, CL - 0.3), (0.3, CL - 0.26), (0.3, CL - 0.2)], 0xfff2d8, 14); H.lamps.append((0, 4.9, CL - 0.6, 16.0))

# ---- both halls: their walls, windows, boards
def bigroom(e, col, wcol, floor, nc=None):
    """One of the two halls (e: 1 the east one, -1 the west one)."""
    a, b = (4.02, EI) if e > 0 else (WI, -4.02); d = D2 if e > 0 else D1; dw = DE if e > 0 else DW; P = box(a, HV0, b, HV1)
    hall(unary_union([P, box(dw - d['w'] / 2, VF, dw + d['w'] / 2, HV0 + 0.1)]), 'lit strips', floor, None, size=1.2); hall(P, None, 0, 0xf3efe6, cy=CL)
    n, z, i, o_ = F((a, HV0), (b, HV0), (0, 1)), F((a, HV1), (b, HV1), (0, -1)), F((4.02 * e, HV0), (4.02 * e, HV1), (e, 0)), F(((b if e > 0 else a), HV0), ((b if e > 0 else a), HV1), (-e, 0))
    at = lambda l, us, v: [(l.at(u, v) - WW / 2, l.at(u, v) + WW / 2, WY, WZ - 0.25) for u in us]
    g = neck(n, n.at(dw - d['w'] / 2, HV0), n.at(dw + d['w'] / 2, HV0), d['head'], wcol, VF - HV0 and HV0 - VF); q = n.at(dw, HV0)
    room(n, CL, wcol, [g], [*at(n, (10.3,) if e > 0 else (-7.0, -10.5), HV0), (q - WW / 2, q + WW / 2, FL + 3.4, WZ - 0.25)], skirt=0x5a3a30)
    room(z, CL, wcol, [], at(z, (10.3, 13.8) if e > 0 else (-7.0, -10.5, -14.0), HV1), skirt=0x5a3a30)
    c = sorted((i.at(4.02 * e, CV0 + 0.02), i.at(4.02 * e, HV1 - 0.06))); gc = neck(i, *c, KH, wcol); gn = tuple(sorted((i.at(4.02 * e, NV0), i.at(4.02 * e, NV1)))) + (NH,)
    room(i, CL, wcol, [gn, gc], skirt=0x5a3a30); room(o_, CL, wcol, [], [(o_.at(0, v) - WW / 2, o_.at(0, v) + WW / 2, WY, WZ - 0.25) for v in ((6.1, 11.1) if e > 0 else ())], skirt=0x5a3a30)
    both(i.p(c[0]), i.p(c[1]), i.n, FL + 3)                                     # (a man's door, too narrow for a car)
    return n, z, i, o_
NE, SE, IE, GE = bigroom(1, 0, HALLW, 0x68493f); NW, SW, IW, GW = bigroom(-1, 0, 0xf1e2bd, 0x6a321e)
for l, xs in ((NE, (8.6, 12.0)), (SE, (8.6, 12.05)), (NW, (-8.75, -12.0)), (SW, (-5.2, -8.75, -12.25))): [washer(l, l.at(u, 0), FL + 3.7, 5.0) for u in xs]
for l in (GE,): washer(l, l.at(0, 8.6), FL + 3.7, 5.0)
for e in (1, -1):
    for u in (8.2 * e, 12.4 * e): k.lathe('lit render', u, 8.6, [(0.22, CL - 0.02), (0.22, CL)], 0x8d8f92, 12); H.lamps.append((u, 8.6, CL - 0.9, 11.0 if e > 0 else 6.0))

# ---- the east hall: the arch with the meridian's slit, the pale piers and their brass, the great refractor on its trestle, the cases
R_ = 3.72; cy_ = FL + 1.75; mv_ = (HV0 + HV1) / 2; AU0, AU1 = 6.35, 7.45
for u, n_ in ((AU0, -1), (AU1, 1)):                                              # (its two faces, the wall over it)
    l = F((u, HV0), (u, HV1), (n_, 0)); X = l.L / 2; arc = [(X + R_ * math.cos(math.pi * i / 24), cy_ + R_ * math.sin(math.pi * i / 24)) for i in range(25)]
    plate(k, l, rect(0, l.L, FL, CL).difference(Polygon([(X + R_, FL - 1), *arc, (X - R_, FL - 1)])), 'lit render', HALLW, 1.7)
    for p, q in zip([(X + R_, FL), *arc], [*arc, (X - R_, FL)]): k.bar('lit render', l.P(*(lambda t: (t[0], 0.02, t[1]))(p)), l.P(*(lambda t: (t[0], 0.02, t[1]))(q)), 0.1, 0.06, dim(HALLW, 0.93))
l = F((AU0, HV0), (AU0, HV1), (-1, 0)); X = l.L / 2; P = [(X + R_, FL), *[(X + R_ * math.cos(math.pi * i / 24), cy_ + R_ * math.sin(math.pi * i / 24)) for i in range(25)], (X - R_, FL)]
for p, q in zip(P, P[1:]):                                                      # (under it: plaster, the black slit in the middle, plaster)
    w = (-(q[1] - p[1]), q[0] - p[0]); w = w if w[0] * (X - p[0]) + w[1] * (cy_ - p[1]) > 0 else (-w[0], -w[1]); N_ = (l.d[0] * w[0], l.d[1] * w[0], w[1])
    for a, b, c in ((0, 0.28, HALLW), (0.28, 0.82, 0x2b211e), (0.82, 1.1, HALLW)): k.face('lit render', [l.P(p[0], -a, p[1]), l.P(q[0], -a, q[1]), l.P(q[0], -b, q[1]), l.P(p[0], -b, p[1])], c, N_)
for v in (HV0 + 0.17, HV1 - 0.17): post((AU0 + AU1) / 2, v, (AU1 - AU0) / 2, 0.2, FL + 3)
for u, h in ((5.85, 1.85), (7.95, 1.95)):                                        # (the piers)
    k.box('lit render', u - 0.34, u + 0.34, VM + 0.02, VM + 0.7, FL, FL + h, WHITE_, 'b'); [k.box('lit render', u - 0.35, u + 0.35, VM + 0.01, VM + 0.71, FL + y, FL + y + 0.05, 0x2c2c33, '') for y in (h - 0.72, h - 0.36)]; k.box('lit metal', u - 0.3, u + 0.3, VM + 0.06, VM + 0.66, FL + h, FL + h + 0.05, IRON); post(u, VM + 0.36, 0.36, 0.36, FL + h)
scope(7.95, VM + 0.36, (0.5, -0.86), FL + 2.5, 1.1, 0.055, BRASS_, 0.5); hoop((7.95, VM + 0.36, FL + 2.3), (1, 0), 0.24, 0.018, BRASS_); k.bar('lit metal', (7.95, VM + 0.36, FL + 2.0), (7.95, VM + 0.36, FL + 2.5), 0.06, 0.06, 0x35312f)
k.lathe('lit metal', 5.85, VM + 0.36, [(0.2, FL + 1.9), (0.2, FL + 1.95), (0.04, FL + 2.0), (0.04, FL + 2.25)], BRASS_, 12); scope(5.85, VM + 0.36, (0.9, 0.3), FL + 2.3, 0.6, 0.04, BRASS_, 0.15)
# the refractor: a trestle of mahogany, the slanted axis, a tube of 4.3 m that looks up into the corner
U, V = 13.55, 10.55; top = (U - 0.1, V, FL + 2.35); d_ = (0.42, 0.33, 0.845); TB = lambda t: (top[0] + d_[0] * t, top[1] + d_[1] * t, top[2] + d_[2] * t)
for g_ in (-1, 1): k.box('lit wood', U - 1.45, U + 1.25, V + g_ * 0.62 - 0.09, V + g_ * 0.62 + 0.09, FL + 0.06, FL + 0.26, MAH, ''); k.bar('lit wood', (U - 1.15, V + g_ * 0.62, FL + 0.2), (U + 0.1, V + g_ * 0.18, FL + 2.15), 0.13, 0.16, MAH); k.bar('lit wood', (U + 1.05, V + g_ * 0.62, FL + 0.2), (U + 0.1, V + g_ * 0.18, FL + 2.15), 0.13, 0.16, MAH)
for u in (U - 1.15, U + 1.05): k.box('lit wood', u - 0.09, u + 0.09, V - 0.8, V + 0.8, FL + 0.08, FL + 0.24, dim(MAH, 0.9), '')
k.box('lit wood', U - 0.75, U + 0.72, V - 0.4, V + 0.4, FL + 0.98, FL + 1.08, dim(MAH, 1.1), ''); k.box('lit wood', U - 0.12, U + 0.32, V - 0.2, V + 0.2, FL + 1.9, FL + 2.25, MAH, '')
tube([(U + 0.35, V, FL + 1.7), (U - 0.35, V, FL + 2.6)], 0.085, BRASS_); hoop((U + 0.18, V, FL + 1.95), (0, 1), 0.34, 0.02, BRASS_)
k.tube('lit wood', [TB(-1.45), TB(2.55)], 0.15, 0x7a3a2a, 14); [k.tube('lit metal', [TB(a), TB(a + w)], r, BRASS_, 14) for a, w, r in ((-1.5, 0.12, 0.165), (-0.3, 0.16, 0.17), (0.5, 0.12, 0.17), (2.45, 0.16, 0.175))]; k.tube('lit metal', [TB(-1.9), TB(-1.5)], 0.06, BRASS_, 10)
sd = lambda t, o_, y=0.0: (TB(t)[0] + o_[0], TB(t)[1] + o_[1], TB(t)[2] + y)
tube([sd(-1.3, (0.12, -0.2)), sd(-0.2, (0.12, -0.2))], 0.03, BRASS_); tube([sd(-0.9, (-0.2, 0.1)), sd(2.3, (-0.2, 0.06))], 0.018, BRASS_); hoop(sd(-0.1, (0, -0.3)), (1, 0), 0.26, 0.018, BRASS_)
post(U - 0.05, V, 1.45, 0.75, FL + 3.0); rail_([(11.9, 11.7), (11.75, 10.3), (12.1, 9.35), (13.6, 9.25), (15.2, 9.35)]); label(12.2, 9.1, 0.5)
# the long box the telescope came in, the tripod, the clock, the violet cases, the cabinet
for u, v, w, d in ((9.9, 11.75, 1.25, 0.42),):
    k.box('lit wood', u - w, u + w, v - d, v + d, FL + 0.36, FL + 0.8, 0x7a4a36, 't'); k.box('lit wood', u - w + 0.05, u + w - 0.05, v - d + 0.05, v + d - 0.05, FL + 0.6, FL + 0.62, 0x3c2a28); k.face('lit wood', [(u - w, v + d, FL + 0.8), (u + w, v + d, FL + 0.8), (u + w, v + d + 0.32, FL + 1.5), (u - w, v + d + 0.32, FL + 1.5)], 0x91583e, (0, -0.7, 0.4))
    tube([(u - w + 0.2, v, FL + 0.68), (u + w - 0.2, v, FL + 0.68)], 0.08, BRASS_); [k.box('lit wood', u + a - 0.05, u + a + 0.05, v - d + 0.05, v + d - 0.05, FL, FL + 0.36, OAK_) for a in (-0.9, 0.9)]; post(u, v, w, d, FL + 1)
def case_(u, v, w, d, way=(1, 0), col=VIO, y=0.72):
    """A show case on legs: violet wood under a slanted glass."""
    l = F((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (way[1], -way[0])); l.block(k, 'lit wood', 0, w, -d / 2, d / 2, FL + y, FL + y + 0.24, col, ''); [l.block(k, 'lit wood', a, a + 0.07, b, b + 0.07, FL, FL + y, col, 'tb') for a in (0.03, w - 0.1) for b in (-d / 2 + 0.03, d / 2 - 0.1)]
    l.sheet(k, 'lit render', 0.05, w - 0.05, FL + y + 0.1, FL + y + 0.101, 0xe4dccb) if 0 else l.block(k, 'lit render', 0.05, w - 0.05, -d / 2 + 0.05, d / 2 - 0.05, FL + y + 0.24, FL + y + 0.25, 0xe4dccb, 'b')
    for i in range(int(w / 0.3)): l.block(k, 'lit metal', 0.12 + i * 0.3, 0.12 + i * 0.3 + 0.13, -0.1, 0.08, FL + y + 0.25, FL + y + 0.31, (BRASS_, 0x7a6a55, 0xcfc6b2)[i % 3], 'b')
    l.block(k, 'clear', 0, w, -d / 2, d / 2, FL + y + 0.25, FL + y + 0.45, 0xb8c4cc, 'b'); post(u, v, w / 2, d / 2, FL + 1.0, way)
case_(8.75, 5.1, 1.4, 0.7); case_(12.2, 12.2, 1.2, 0.55) if 0 else None; scope(15.15, 7.5, (-0.6, -0.8), FL + 1.5, 0.95, 0.05, BRASS_, 0.5, FL); post(15.15, 7.5, 0.35, 0.35, FL + 1.5); stool(15.35, 8.5); label(14.75, 8.2, 1.2)
l = GE; x = l.at(0, 4.98); l.block(k, 'lit wood', x - 0.24, x + 0.24, 0, 0.26, FL, FL + 1.95, 0x5e3226, 'ib'); disc_(l, x, FL + 1.6, 0.17, 0.265, 0xf4efe2); l.block(k, 'lit metal', x - 0.09, x + 0.09, 0.26, 0.27, FL + 0.5, FL + 1.2, BRASS_, 'i')
l = IE; q = sorted((l.at(4.02, NV1 + 1.25), l.at(4.02, CV0 - 0.12)))             # (the cabinet of dark red wood against the foyer's side)
l.block(k, 'lit wood', *q, 0, 0.42, FL, FL + 2.3, 0x71352a, 'ib'); l.block(k, 'lit wood', q[0] - 0.05, q[1] + 0.05, 0, 0.5, FL + 2.3, FL + 2.42, 0x5e2b22, 'i'); n = 3
for i in range(n): a, b = q[0] + (q[1] - q[0]) * i / n + 0.05, q[0] + (q[1] - q[0]) * (i + 1) / n - 0.05; l.sheet(k, 'lamp', a, b, FL + 0.95, FL + 2.18, 0xd9c79f, 0.425, True); [l.block(k, 'lit wood', a, b, 0.42, 0.45, y, y + 0.03, 0x5e2b22, 'i') for y in (FL + 1.35, FL + 1.76)]; [l.block(k, 'lit metal', a + 0.08 + j * 0.16, a + 0.18 + j * 0.16, 0.43, 0.46, y, y + 0.1 + 0.12 * rnd.random(), (BRASS_, 0x6b5a4a, 0xe7dfcf, 0x4a5a6a)[(i + j) % 4], 'i') for y in (FL + 0.98, FL + 1.39, FL + 1.8) for j in range(3)]
post(*l.p((q[0] + q[1]) / 2, 0.22), (q[1] - q[0]) / 2, 0.24, FL + 2.3, l.d)
for l, us, v in ((NE, (10.3,), HV0), (SE, (10.3,), HV1), (GE, (0,), 6.1)):       # (pale blue blinds, printed with a winter's trees)
    for u in us:
        x = l.at(u, v); l.sheet(k, 'lamp', x - WW / 2 + 0.04, x + WW / 2 - 0.04, WY + 0.02, WZ - 0.32, 0xbcd0ee, -0.4, True)
        for j in range(4):
            a = x - 0.55 + j * 0.36; k.bar('lit render', l.P(a, -0.39, WY + 0.05), l.P(a + 0.05, -0.39, WY + 2.3 + 0.4 * rnd.random()), 0.045, 0.01, 0x6c86b4)
            for m_ in range(7): y = WY + 0.8 + m_ * 0.27; g_ = 1 if m_ % 2 else -1; k.bar('lit render', l.P(a + 0.02, -0.39, y), l.P(a + 0.02 + g_ * (0.36 - m_ * 0.03), -0.39, y + 0.36), 0.018, 0.008, 0x7f98c4)

# ---- the west hall: the star chart over the gable, the row of lit panels, the granite piers with the meridian circle
l = GW; a, b = 0.35, l.L - 0.35; y0, y1 = FL + 2.75, CL - 0.35; step_ = Polygon([(a, y0), (b, y0), (b, y1 - 0.5), (b - 1.5, y1 - 0.5), (b - 1.5, y1), (a + 1.2, y1), (a + 1.2, y1 - 0.42), (a, y1 - 0.42)])
way = lambda x, y: max(0.0, 1 - abs((y - y0 - 0.9) - 0.16 * (x - l.L / 2) - 0.25 * math.sin(x * 1.3)) / 0.95) * (0.72 + 0.28 * math.sin(x * 3.1 + 1.7 * math.sin(y * 4.0)))
plate(k, l, step_, 'lit render', 0x14131a, 1.6, 0.06); edge(k, l, list(step_.exterior.coords)[:-1], 0.0, 0.06, 'lit render', 0x14131a); plate(k, l, step_.buffer(-0.02), 'lamp', lambda x, y: mixed(0x0d0d15, 0x9a8a86, max(0.0, way(x, y)) * 0.55), 0.2, 0.066, True); stars(l, a, b, y0, y1, 150, 0.075, way, 1.25, lambda x, y: step_.contains(Point(x, y)))
for u in (0.6, l.L / 2, l.L - 0.6): H.lamps.append((*l.p(u, 0.9), CL - 0.5, 3.0))
x = l.at(0, 8.6); P = [(x - 0.45, FL), (x + 0.45, FL), (x + 0.45, FL + 1.75), *[(x + 0.45 * math.cos(math.pi * i / 10), FL + 1.75 + 0.45 * math.sin(math.pi * i / 10)) for i in range(1, 10)], (x - 0.45, FL + 1.75)]; k.face('lit render', [l.P(p, 0.02, y) for p, y in P], 0x4a372e, l.N)
for i in range(3):
    for j in range(5): disc_(l, x - 0.26 + i * 0.26, FL + 0.4 + j * 0.32, 0.1, 0.03, (0xe8e4de, 0xc9b6a4, 0xd97f63)[(i + j) % 3], n=10)
bx = lambda v0, v1: sorted((l.at(0, v0), l.at(0, v1)))
q = bx(9.6, 11.3); l.block(k, 'lit wood', q[0], q[1], 0.05, 0.45, FL + 0.42, FL + 0.5, 0x7d7b78, 'i'); l.block(k, 'lit render', q[0], q[1], 0.03, 0.1, FL + 0.5, FL + 0.92, 0x8d8a87, 'i'); post(*l.p((q[0] + q[1]) / 2, 0.25), 0.85, 0.25, FL + 0.9, l.d); q = bx(10.0, 11.2); l.block(k, 'lit render', q[0], q[1], 0, 0.08, FL + 1.35, FL + 2.05, 0x15161c, 'i')
for v in (6.7, 7.35): x = l.at(0, v); wh = [l.P(x + 0.29 * math.cos(2 * math.pi * i / 20), 0.12, FL + 0.55 + 0.29 * math.sin(2 * math.pi * i / 20)) for i in range(20)]; k.face('lit render', wh, WHITE_, l.N); disc_(l, x, FL + 0.55, 0.07, 0.13, 0x3a3a40, n=10); hoop((*l.p(x, 0.1), FL + 0.55), l.d, 0.29, 0.02, 0x3c3c42, 20)
def glowpanel(l, a, b, kind, h=2.55):
    """A lit panel of the exhibition: from violet to orange, or stars, or grey with pictures."""
    l.block(k, 'lit render', a, b, 0, 0.12, FL, FL + h, 0x56555c, 'ib')
    if kind == 'sky': plate(k, l, rect(a + 0.05, b - 0.05, FL + 0.55, FL + h - 0.06), 'lamp', lambda x, y: mixed(0x11131f, 0x8c86a8, max(0.0, 0.5 + 0.5 * math.sin(x * 4.0 + y * 3.0)) * 0.5), 0.3, 0.125, True); stars(l, a + 0.1, b - 0.1, FL + 0.6, FL + h - 0.1, int((b - a) * 11), 0.135)
    elif kind == 'grey':
        for j in range(max(1, int((b - a) / 0.75))): x = a + 0.12 + j * 0.75; l.block(k, 'lit render', x, x + 0.6, 0.12, 0.14, FL + 1.35, FL + 2.3, (0xdedad2, 0x8f98a6, 0xc9a98a, 0x6b7484)[j % 4], 'i'); l.block(k, 'lit render', x, x + 0.6, 0.12, 0.14, FL + 0.65, FL + 1.22, 0xb8b4ae, 'i')
    else:
        up, lo = ((0xa8284a, 0xf7922e), (0x7a2a68, 0xee5a34), (0x5a2a6c, 0xd8405a))[kind]; plate(k, l, rect(a + 0.05, b - 0.05, FL + 0.55, FL + h - 0.06), 'lamp', lambda x, y: mixed(lo, up, max(0.0, min(1.0, (y - FL - 0.55) / (h - 0.75)))), 0.34, 0.125, True)
        l.block(k, 'lit render', a + 0.12, b - 0.12, 0.12, 0.15, FL + 0.95, FL + 1.4, 0x1b1c24, 'i') if b - a < 1.3 else None
        for j in range(5): l.block(k, 'lamp', a + 0.15, a + 0.15 + (b - a - 0.3) * (0.55 + 0.4 * rnd.random()), 0.13, 0.135, FL + 2.2 - j * 0.09, FL + 2.215 - j * 0.09, 0xf6dfe6, 'i')
    H.lamps.append((*l.p((a + b) / 2, 0.75), FL + 1.5, 1.6 * (b - a)))
l = SW; xs = lambda u0, u1: sorted((l.at(u0, HV1), l.at(u1, HV1)))
K_ = [0, 'sky', 1, 2, 'grey', 0, 'sky', 1, 'grey', 2]; U_ = [-5.4, -6.4, -7.6, -8.6, -9.6, -11.1, -12.0, -13.1, -14.0, -15.1, -15.75]
for a, b, t in zip(U_, U_[1:], K_): glowpanel(l, *xs(a, b), t)
post(*l.p((xs(-5.4, -15.75)[0] + xs(-5.4, -15.75)[1]) / 2, 0.08), 5.18, 0.08, FL + 2.5, l.d)
l = NW; xs = lambda u0, u1: sorted((l.at(u0, HV0), l.at(u1, HV0)))
for a, b, t in ((-5.3, -6.5, 'grey'), (-6.5, -8.0, 'sky'), (-8.0, -9.0, 1), (-9.0, -10.4, 0), (-10.4, -11.4, 'grey')): glowpanel(l, *xs(a, b), t)
post(*l.p((xs(-5.3, -11.4)[0] + xs(-5.3, -11.4)[1]) / 2, 0.08), 3.05, 0.08, FL + 2.5, l.d)
for u in (-6.2, -8.05):                                                          # (the granite piers, the circle with its two wheels and its brass tube between them)
    k.box('lit concrete', u - 0.26, u + 0.26, VM + 0.1, VM + 0.75, FL, FL + 2.15, GRAN, 'b'); k.box('lit render', u - 0.29, u + 0.29, VM + 0.07, VM + 0.78, FL, FL + 0.12, 0x5a2a20, 'b'); k.box('lit concrete', u - 0.2, u + 0.2, VM + 0.2, VM + 0.66, FL + 2.15, FL + 2.3, dim(GRAN, 0.9), ''); post(u, VM + 0.42, 0.28, 0.35, FL + 2.3)
M = (-7.12, VM + 0.42, FL + 2.55); k.tube('lit metal', [(-8.1, M[1], M[2]), (-6.15, M[1], M[2])], 0.06, BRASS_, 10); post(-7.12, VM + 0.42, 0.7, 0.2, FL + 2.0)
for u in (-7.62, -6.62):
    hoop((u, M[1], M[2]), (0, 1), 0.62, 0.03, BRASS_, 32)
    for i in range(8): q = math.pi * i / 4; k.bar('lit metal', (u, M[1], M[2]), (u, M[1] + 0.61 * math.cos(q), M[2] + 0.61 * math.sin(q)), 0.02, 0.02, BRASS_)
q = 0.75; MT = lambda t: (M[0], M[1] - math.cos(q) * t, M[2] + math.sin(q) * t); k.tube('lit metal', [MT(-0.75), MT(0.75)], 0.12, BRASS_, 12); k.tube('lit metal', [MT(0.7), MT(0.9)], 0.15, dim(BRASS_, 0.9), 12); k.tube('lit metal', [MT(-0.95), MT(-0.75)], 0.045, 0x4a3a2a, 8)
for u in (-7.9, -6.35): k.bar('lit metal', (u, M[1], M[2]), (u, M[1], FL + 3.6), 0.035, 0.035, BRASS_)
k.bar('lit metal', (-8.0, M[1], FL + 3.6), (-6.25, M[1], FL + 3.6), 0.05, 0.05, BRASS_); rail_([(-5.6, 9.9), (-7.1, 10.0), (-8.7, 9.9)])
u, v = -10.4, 11.35; k.box('lit render', u - 1.05, u + 1.05, v - 0.4, v + 0.4, FL, FL + 0.92, 0x202027, 'b'); [k.box('lamp', u + a - 0.38, u + a + 0.38, v - 0.27, v + 0.27, FL + 0.92, FL + 0.925, 0x5f8fae, 'b') for a in (-0.5, 0.5)]; post(u, v, 1.05, 0.4, FL + 1)
u, v = -13.6, 11.2; O8 = [(u + 0.95 * math.cos(math.pi * (i + 0.5) / 4), v + 0.95 * math.sin(math.pi * (i + 0.5) / 4)) for i in range(8)]; tiles(k, 'lit render', Polygon(O8), FL + 0.62, 0.8, 0xdcd9cc, 1, lit=False); post(u, v, 0.85, 0.85, FL + 0.7)
for a, b in zip(O8, O8[1:] + O8[:1]): l = F(a, b, (a[0] + b[0] - 2 * u, a[1] + b[1] - 2 * v)); l.block(k, 'lit render', 0, l.L, -0.02, 0, FL + 0.42, FL + 0.62, 0xc4c1b4, 'it')
k.lathe('lit render', u, v, [(0.5, FL), (0.5, FL + 0.42)], 0x4b4a50, 12, cap=False)
for i, (r, w, c) in enumerate(((0.0, 0.13, 0xf0b440), (0.3, 0.03, 0xb98f6a), (0.43, 0.045, 0x5f8fc0), (0.57, 0.035, 0xc05a3a), (0.75, 0.085, 0xd9b48a))): t = 1.3 * i; k.lathe('lit render', u + r * math.cos(t), v + r * math.sin(t), [(w * math.sin(math.pi * j / 6), FL + 0.64 + w - w * math.cos(math.pi * j / 6)) for j in range(7)], c, 10)
for r in (0.3, 0.43, 0.57, 0.75): tube([(u + r * math.cos(2 * math.pi * i / 28), v + r * math.sin(2 * math.pi * i / 28), FL + 0.63) for i in range(29)], 0.006, 0x8f8c80, 'lit render')
# a satellite and its panels hang under the ceiling
u, v, y = -11.8, 9.0, FL + 4.6; k.box('lit metal', u - 0.22, u + 0.22, v - 0.2, v + 0.2, y - 0.2, y + 0.2, 0xd9a441, ''); [k.bar('lit render', (u + a, v + b, y), (u + a, v + b, CL), 0.006, 0.006, 0x55555c) for a, b in ((-0.15, 0), (0.15, 0))]
for g_ in (-1, 1): k.face('lit render', [(u + g_ * 0.3, v - 0.25, y - 0.08), (u + g_ * 1.5, v - 0.25, y - 0.08), (u + g_ * 1.5, v + 0.25, y + 0.08), (u + g_ * 0.3, v + 0.25, y + 0.08)], 0x2f3c66, (0, 0.3, -1)); k.bar('lit metal', (u + g_ * 0.2, v, y), (u + g_ * 1.5, v, y), 0.03, 0.03, 0xb9bcc0)

# ---- the clock room, seen through its two doors
with level(FL, CC, KH):
    c = box(-IU, CV0, IU, CV1); hall(unary_union([c, box(-4.02, CV0 + 0.02, 4.02, HV1 - 0.06)]), 'lit boards', 0x5d4a45, None, size=1.2); hall(c, None, 0, 0xf1efe9, cy=CC)
    A, B_, C_, D_ = F((-IU, CV0), (IU, CV0), (0, 1)), F((-IU, CV1), (IU, CV1), (0, -1)), F((IU, CV0), (IU, CV1), (-1, 0)), F((-IU, CV0), (-IU, CV1), (1, 0))
    dr = lambda l, u: tuple(sorted((l.at(u, CV0 + 0.02), l.at(u, HV1 - 0.06)))) + (KH,)
    room(A, CC, PINK); room(B_, CC, PINK, [], [(B_.at(u, 0) - 0.55, B_.at(u, 0) + 0.55, FL + 0.95, FL + 2.8) for u in (-1.7, 1.7)]); room(C_, CC, PINK, [dr(C_, IU)], [(C_.at(0, 16.2) - 0.55, C_.at(0, 16.2) + 0.55, FL + 0.95, FL + 2.8)]); room(D_, CC, PINK, [dr(D_, -IU)], [(D_.at(0, 16.2) - 0.55, D_.at(0, 16.2) + 0.55, FL + 0.95, FL + 2.8)])
    for v in (12.9, 14.5, 16.2): k.box('lamp', -0.9, 0.9, v - 0.35, v + 0.35, CC - 0.03, CC - 0.02, 0xf4f8ff, 't'); H.lamps.append((0, v, CC - 0.35, 5.0))
    for l, v in ((C_, 14.3), (D_, 14.3)):                                       # (a cabinet on one side, clocks and pictures on the other)
        x = l.at(0, v)
        if l is C_:
            l.block(k, 'lit wood', x - 0.95, x + 0.95, 0, 0.42, FL, FL + 2.35, 0x6b3a28, 'ib')
            for j in range(3): l.sheet(k, 'lamp', x - 0.87 + j * 0.6, x - 0.35 + j * 0.6, FL + 0.9, FL + 2.2, 0xd2b98a, 0.425, True)
        else:
            for j in (-0.7, 0.6): l.block(k, 'lit wood', x + j - 0.17, x + j + 0.17, 0, 0.18, FL + 0.9, FL + 2.3, 0x5a3222, 'i'); disc_(l, x + j, FL + 2.02, 0.13, 0.185, 0xf4efe2)
            for j, y in ((0.0, 1.7), (-0.05, 2.25), (1.1, 1.8)): l.block(k, 'lit render', x + j - 0.18, x + j + 0.18, 0, 0.03, FL + y, FL + y + 0.42, 0x2a2622, 'i'); l.sheet(k, 'lit render', x + j - 0.13, x + j + 0.13, FL + y + 0.05, FL + y + 0.37, 0xd9d3c6, 0.035)
    k.box('lit wood', -1.2, 0.5, 15.2, 16.0, FL + 0.72, FL + 0.8, OAK_, ''); [k.box('lit wood', a, a + 0.45, 15.25, 15.95, FL, FL + 0.72, dim(OAK_, 0.85), 'tb') for a in (-1.15, 0.0)]; k.box('lit render', -0.7, -0.2, 15.4, 15.75, FL + 0.8, FL + 0.81, 0xf2eee2, 'b')
    chair(k, -0.3, 16.5, (0, -1), WHITE_); chair(k, 1.6, 13.4, (-1, 0), 0x3f6fb0)

shine((4.1, HV0, EI, HV1), CL, FL, 0.45, 6); shine((WI, HV0, -4.1, HV1), CL, FL, 0.55, 5); shine((-IU, 1.2, IU, FV1), CL, FL, 0.3, 8)
H.base = [(ring_(ALL.buffer(-0.02, join_style=2)), FL, CL)]; H.banked = True
H.hide = ALL.buffer(0.7, join_style=2).simplify(0.01)
H.bright = 0.6
for u, v, a in ((0, 0, 0),): far.box('lit' if 0 else 'paint', -0.01, 0.01, 1.0, 1.01, FL, FL + 0.01, WALL)
finish(ground=FL - 0.1, power=1.25, free=H.hide, zones={'a': (0, VM, FL + 2, 20)})
