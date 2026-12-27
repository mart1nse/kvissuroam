"""The Baltic station's hall for the commuter trains, the one under a dome (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and
make them possible to drive into", then "do a realism update to all the insides ... use whatever tools needed to get photos or layouts"), over Tartu's halls.

What is measured (the Land Board's laser scanned model): the house's outline with its open court, its flat roof, the dome over a square of 24 m, higher along
the middle of each side than at its corners, the ground round it. What photographs show (the station's owner has them on its page on the house's history,
of 1997 and of 2016, when the hall was made good again, and from the air by night): the thin shell on four flat arches full of windows, the ledge with its
railing under them, the ceiling lower between two free pillars of dark granite and the glass on both ways through, limestone walls with small doors, the
floor of pale terrazzo with dark lines along the pillars and short ones across. What is written there: the trains' waiting room, ticket office and desk are
in it since May 2022, a kiosk, a fuel firm's shop and a burger bar in the house. Made up: where each of them stands, the way south past the court.

  <python with bpy> tools/tln/blender/paviljon.py     # public/data/tln/bake/halls/paviljon(in).bin, src/world/tln/halls/paviljon.json

Frame: baltijaam.py's own, u metres along the platforms (to the northeast), v metres towards the street; heights the map's."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402

O, YAW, F, C, HEAD, TOP = (-6172.8, 2646.4), 0.5785, 15.95, 19.55, 18.95, 20.7
UW, UE, VN, VS = 67.4, 97.7, -50.1, -4.3
OUT = [(UW, VN), (UE, VN), (UE, VS), (UW, VS), (UW, -11.5), (86.7, -11.5), (86.7, -19.9), (74.6, -19.9), (74.6, -23.6), (UW, -23.6)]
begin('paviljon', O, (O[0] + math.cos(YAW), O[1] - math.sin(YAW)), OUT, F, C, HEAD, TOP, city='tln'); H.level = True; H.bright = 0.62
LIME, LIME2, NAVY, PALE_, ROOF_, DARK_, GRAN = 0xd9c7a0, 0xc6b48e, 0x20242f, 0xe2ddd0, 0x4b525e, 0x2c3034, 0x2a2f36
CREAM, INK, ORANGE = 0xe6e1d6, 0x3a3f49, 0xe8642c
s, far, near = kit('shell'), kit('far'), kit('near')
CU, CV, DU, DV = 82.3, -36.9, 12.0, 12.3                                   # (the dome's middle, half its square)
P0, P1 = CU - DU + 1.05, CU + DU - 1.05                                    # (the pillars' lines: the ledge's inner edge over the two ways through)
E_ = 20.35                                                                 # (the ledge)
shell_ = lambda u, v, y=26.1: y - 1.95 * ((u - CU) / DU) ** 2 - 1.95 * ((v - CV) / DV) ** 2
east, west, north, south, cover = front(UE, CV), front(UW, CV), front(CU, VN), front(90, VS), front(UW, -8)
door('square', (UE, CV), 5.2, far=0.8, line=east); door('platforms', (UW, CV), 5.2, far=0.8, line=west); door('covered', (UW, -7.3), 4.6, far=2.6, line=cover); door('south', (89.75, VS), 4.6, far=3.4, line=south)

# ================================================================ the outside
def span(l, a, b): return sorted((l.at(*a), l.at(*b)))
def stone(l, x0, x1, y0=F, y1=TOP, opens=()): pierced(l, x0, x1, y0, y1, list(opens), 'stone', LIME, deep=0.3, frame=NAVY, glass=0x59646c, warm=0.35, bay=1.5, step=3.2)
def panes(l, x0, x1): glassfront(l, x0, x1, C + 0.1, bay=1.95, foot=1.0, bar=NAVY, band=NAVY, glow=(0xb0835c, 0xf0d7ae, 0xd8c3a0)); l.block(s, 'stone', x0, x1, -0.05, 0.02, C + 0.1, TOP, LIME, 'izab')
for l, (a, b), G_ in ((east, span(east, (UE, VN), (UE, VS)), [span(east, (UE, -47.4), (UE, -26.0)), span(east, (UE, -23.4), (UE, -5.2))]), (west, span(west, (UW, VN), (UW, -23.6)), [span(west, (UW, -48.6), (UW, -25.2))]),
                      (north, span(north, (UW, VN), (UE, VN)), []), (south, span(south, (UW, VS), (UE, VS)), [span(south, (87.2, VS), (92.3, VS))]), (cover, span(cover, (UW, -11.5), (UW, VS)), [span(cover, (UW, -9.9), (UW, -4.8))])):
    x = a; slits = [(q, q + 1.1, F + 1.9, F + 3.3) for q in np.arange(a + 2.0, b - 2.4, 3.1)] if l in (north, south) else []
    for p, q in sorted(G_): stone(l, x, p, opens=[w for w in slits if w[0] > x + 0.4 and w[1] < p - 0.4]); panes(l, p, q); x = q
    stone(l, x, b, opens=[w for w in slits if w[0] > x + 0.4 and w[1] < b - 0.4]); l.block(s, 'stone', a, b, -0.05, 0.08, F - 2.2, F - 0.02, LIME2, 'izb')
    l.block(s, 'metal', a - 0.05, b + 0.05, -0.35, 0.12, TOP - 0.02, TOP + 0.14, DARK_, 'b')
# the open court between the hall and the south wing
for a, b in (((74.6, -23.6), (UW, -23.6)), ((74.6, -19.9), (74.6, -23.6)), ((86.7, -19.9), (74.6, -19.9)), ((86.7, -11.5), (86.7, -19.9)), ((UW, -11.5), (86.7, -11.5))):
    l = front((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l.block(s, 'metal', 0, l.L, -0.35, 0.1, TOP - 0.02, TOP + 0.14, DARK_, 'b')
    if l.L > 8 and abs(l.n[0]) > 0.5: glassfront(l, 0, l.L, C + 0.1, bay=1.95, foot=1.0, bar=NAVY, band=NAVY); l.block(s, 'stone', 0, l.L, -0.05, 0.02, C + 0.1, TOP, LIME, 'izab')
    else: stone(l, 0, l.L, opens=[(q, q + 1.4, F + 0.9, F + 3.0) for q in np.arange(1.2, l.L - 1.6, 2.7)]); l.block(s, 'stone', 0, l.L, -0.05, 0.08, F - 2.2, F - 0.02, LIME2, 'izb')
for x, t, c, h in ((east.at(UE, CV), 'BALTI JAAM', 0x23407a, 0.72), (west.at(UW, CV), 'ELRON  ·  PILETID', 0xb8502a, 0.5)): letters(s, east if t[0] == 'B' else west, x, C + 0.3, t, h, c, 0.05, 'paint', 0.1, BOLD)
board(s, east, east.at(UE, -10.0), 19.75, 'CIRCLE K', 0.5, 0xd8452c, 0xffffff, o=0.14, pad=0.35); board(s, east, east.at(UE, -19.0), 19.75, 'BURGER KING', 0.5, 0x7a3b22, 0xffe0a8, o=0.14, pad=0.35)
# its flat roof round the dome, the dome itself: a shell of 25 cm, a pale rim out over the windows
SQ = R(CU - DU, CV - DV, CU + DU, CV + DV); flat_ = Polygon(OUT).difference(SQ); tiles(s, 'concrete', flat_, TOP, 6, lambda i, j: dim(ROOF_, 0.95 + 0.03 * ((i * 3 + j) % 3)), 1)
for q in (R(UW, VN, UE, CV - DV), R(UW, CV + DV, UE, -23.6), R(UW, CV - DV, CU - DU, CV + DV), R(CU + DU, CV - DV, UE, CV + DV), R(74.6, -23.6, UE, -19.9), R(86.7, -19.9, UE, -11.5), R(UW, -11.5, UE, VS)): H.roofs.append(dict(p=list(q.exterior.coords[:-1]), y=TOP + 0.02))
X = 1.0; U_, V_ = np.linspace(CU - DU - X, CU + DU + X, 19), np.linspace(CV - DV - X, CV + DV + X, 19); H.roofs.append(dict(p=[(U_[0], V_[0]), (U_[-1], V_[0]), (U_[-1], V_[-1]), (U_[0], V_[-1])], y=Round((CU, CV), (1, 1), [(r, 26.42 - 1.95 * (r / 12.15) ** 2) for r in range(0, 20)])))
def over(k, part, U, V, dy, col, up, lit=False):
    for a, b in zip(U, U[1:]):
        for c, d in zip(V, V[1:]):
            Q = [(p, q, shell_(p, q) + dy) for p, q in ((a, c), (b, c), (b, d), (a, d))]; n = (0, 0, up); C_ = col(a, c) if callable(col) else col
            k.face(part, Q[:3], C_, n, lit); k.face(part, [Q[0], *Q[2:]], C_, n, lit)
over(s, 'concrete', U_, V_, 0.32, lambda a, b: dim(0x46505e, 0.96 + 0.03 * ((int(a) + int(b * 1.3)) % 3)), 1)
for i, l in enumerate(sides([(U_[0], V_[0]), (U_[0], V_[-1]), (U_[-1], V_[-1]), (U_[-1], V_[0])])):                       # (the rim: its face, its under side back to the glass)
    n = 18; L_ = [l.p(l.L * j / n) for j in range(n + 1)]; I_ = [l.p(l.L * j / n, -X - 0.05) for j in range(n + 1)]
    for a, b, c, d in zip(L_, L_[1:], I_, I_[1:]): s.face('stone', [(*a, shell_(*a) - 0.12), (*b, shell_(*b) - 0.12), (*b, shell_(*b) + 0.36), (*a, shell_(*a) + 0.36)], PALE_, l.N); s.face('stone', [(*a, shell_(*a) - 0.12), (*b, shell_(*b) - 0.12), (*d, shell_(*d) - 0.02), (*c, shell_(*c) - 0.02)], PALE_, (0, 0, -1))
# the four flat arches: clear panes between dark bars, a mullion every 1.5 m, two bars across; from afar lit
def arch(l, half):
    n = 2 * round(half / 1.52); T = lambda x: shell_(*l.p(x)) - 0.02; B = TOP + 0.02
    for i in range(n):
        a, b = l.L * i / n, l.L * (i + 1) / n
        near.face('clear', [l.P(a, 0, B), l.P(b, 0, B), l.P(b, 0, T(b)), l.P(a, 0, T(a))], 0x5a6f74, l.N)
        far.face('lit render', [l.P(a, 0, B), l.P(b, 0, B), l.P(b, 0, T(b)), l.P(a, 0, T(a))], dim(0xf0d7ae, 0.8 + 0.1 * (i % 3)), l.N)
        for y in (B + 1.15, B + 2.35):
            if T(a) > y + 0.1 or T(b) > y + 0.1: s.bar('paint', l.P(a, 0, y), l.P(b, 0, y), 0.06, 0.09, NAVY, 'az')
        s.bar('paint', l.P(a, 0.02, T(a) - 0.08), l.P(b, 0.02, T(b) - 0.08), 0.16, 0.16, NAVY, 'az')
    for i in range(n + 1): x = min(l.L - 0.05, max(0.05, l.L * i / n)); l.block(s, 'paint', x - 0.05, x + 0.05, -0.09, 0.09, B, T(x), NAVY, 'tb')
    l.block(s, 'paint', 0, l.L, -0.09, 0.1, B - 0.05, B + 0.1, NAVY, 'baz')
SQL = [Line(a, b, o) for a, b, o in (((CU - DU, CV - DV), (CU + DU, CV - DV), (0, -1)), ((CU - DU, CV + DV), (CU + DU, CV + DV), (0, 1)), ((CU - DU, CV - DV), (CU - DU, CV + DV), (-1, 0)), ((CU + DU, CV - DV), (CU + DU, CV + DV), (1, 0)))]
for l in SQL: arch(l, l.L / 2)

# ================================================================ the hall
W0, W1 = VN + 0.75, -24.55                                                 # (its two walls of stone)
MU, ML, MM = P0 - 0.32, P1 + 0.32, 3.85                                    # (the pillars' rows, half of the way between a row's two)
with zone('a'):
    k = kit('in')
    # its floor: pale terrazzo, dark lines on the pillars' axes and by the walls, short ones across, each second a slab's length further
    full = R(UW + 0.3, W0, UE - 0.3, W1); long_ = [box(UW + 0.3, v - w, UE - 0.3, v + w) for v, w in ((CV, 0.17), (CV - MM, 0.15), (CV + MM, 0.15), (CV - 2 * MM - 0.3, 0.13), (CV + 2 * MM + 0.3, 0.13))]
    cross, specks = [], []; rows_ = [W0, CV - 2 * MM - 0.3, CV - MM, CV, CV + MM, CV + 2 * MM + 0.3, W1]
    for j, (a, b) in enumerate(zip(rows_, rows_[1:])):
        for i, u in enumerate(np.arange(UW + 1.4 + (j % 2) * 1.25, UE - 1.2, 2.5)):
            c, d = (a, a + (b - a) * 0.62) if (i + j) % 2 else (a + (b - a) * 0.4, b); cross.append(box(u - 0.1, c, u + 0.1, d))
            if (i * 5 + j * 3) % 7 == 0: specks.append(box(u + 0.1, a, u + 2.4, b))
    dark = unary_union(long_ + cross); speck = unary_union(specks).difference(dark); hall(full, None, ceil=None, cy=C)
    tiles(k, 'lit terrazzo', full.difference(dark).difference(speck), F, 2.5, lambda i, j: dim(0xe6e1d6, 0.96 + 0.02 * ((i * 7 + j * 3) % 3)), 1); tiles(k, 'lit terrazzo', speck, F, 2.5, 0xb9b4aa, 1); tiles(k, 'lit terrazzo', dark, F, 6, 0x4a4a50, 1)
    H.halls[-1]['cy'] = C; hall(R(P0, W0, P1, W1), None, ceil=None, cy=Round((CU, CV), (1, 1), [(r, 26.0 - 1.95 * (r / 12.15) ** 2) for r in range(0, 18)]), first=True)
    # the shell from below, the light that lies on it comes from lamps along the ledge
    over(k, 'lit render', np.linspace(CU - DU, CU + DU, 17), np.linspace(CV - DV, CV + DV, 17), 0.0, 0xf0ece4, -1)
    for g in (-1, 1):
        # the ways through: a lower ceiling, two free pillars of dark granite, two against the walls, what stands on them
        p, q, l = (UW + 0.3, P0, Line((P0, W0), (P0, W1), (1, 0))) if g < 0 else (P1, UE - 0.3, Line((P1, W0), (P1, W1), (-1, 0))); m = MU if g < 0 else ML
        tiles(k, 'lit render', R(p, W0, q, W1), C, 2.4, 0xece6da, -1); l.block(k, 'lit render', 0, l.L, -0.05, 0, C, E_ - 0.32, 0xece6da, 'iaztb'); l.block(k, 'lit metal', 0, l.L, -0.05, 0.05, E_ - 0.32, E_ - 0.02, NAVY, 'iaz')
        for v in (CV - MM, CV + MM): k.box('lit marble', m - 0.32, m + 0.32, v - 0.6, v + 0.6, F, C, 0x74767a, 'tb'); post(m, v, 0.34, 0.62, C)
        for v, w in ((W0, 1), (W1, -1)): a, b = sorted((v, v + w * 0.42)); k.box('lit marble', m - 0.95, m + 0.95, a, b, F, C, 0x74767a, 'tb'); post(m, (a + b) / 2, 0.97, 0.22, C)
        o = (UW + 0.34, W0, W1, 1) if g < 0 else (UE - 0.34, W0, W1, -1); f_ = Line((o[0], o[1]), (o[0], o[2]), (o[3], 0)); f_.sheet(k, 'lit render', 0, f_.L, HEAD + 0.02, C, 0xece6da)
        for a, b in ((0, 1.5), (f_.L - 1.6, f_.L)): f_.sheet(k, 'lit limestone', a, b, F, HEAD + 0.02, CREAM)
        for v in np.arange(W0 + 3.2, W1 - 2, 4.6): strip(k, ((p + q) / 2, v - 1.1), ((p + q) / 2, v + 1.1), C, 0.1, 1.5)
    for v, g in ((W0, 1), (W1, -1)):
        # the walls of limestone with their small doors; along the south one the ticket windows
        l = Line((UW + 0.3, v), (UE - 0.3, v), (0, g)); X_ = lambda u: l.at(u, v); gap = [] if g > 0 else [(X_(87.0), X_(92.4), HEAD)]; x = 0.0; tw = [] if g > 0 else [(X_(a), X_(a + 1.7)) for a in (76.6, 79.2, 81.8)]
        for a, b, h in [*gap, (l.L, l.L, None)]:
            y0_ = x
            for c, d in [w for w in tw if x <= w[0] < a] + [(a, a)]:
                n = max(1, round((c - y0_) / 1.3))
                for i in range(n):
                    if c - y0_ > 0.05: l.sheet(k, 'lit limestone', y0_ + (c - y0_) * i / n, y0_ + (c - y0_) * (i + 1) / n, F, C, dim(CREAM, 0.95 + 0.025 * ((i * 5) % 3)))
                if d > c: l.sheet(k, 'lit limestone', c, d, F, F + 1.0, CREAM); l.sheet(k, 'lit limestone', c, d, F + 2.3, C, CREAM)
                y0_ = d
            both(l.p(x), l.p(a), l.n, C)
            if h: l.sheet(k, 'lit limestone', a, b, h, C, CREAM); both(l.p(a), l.p(b), l.n, C, h + 0.1)
            x = b
        l2 = Line((P0, v + g * 0.0), (P1, v), (0, g)); l2.block(k, 'lit render', 0, l2.L, 0, 1.05, C, E_ - 0.32, 0xece6da, 'iaz'); l2.block(k, 'lit metal', 0, l2.L, 1.0, 1.1, E_ - 0.32, E_ - 0.02, NAVY, 'iaz')
        for u in ((74.2, 90.6) if g > 0 else (74.0,)): l.block(k, 'lit metal', X_(u) - 0.52, X_(u) + 0.52, 0.0, 0.05, F, F + 2.15, 0x2c3138, 'ib'); l.block(k, 'lit metal', X_(u) + 0.34, X_(u) + 0.4, 0.05, 0.1, F + 0.95, F + 1.15, 0xb9bdc2, 'i')
    # the ledge all round under the windows, its railing of dark steel with a net in it
    L0, L1, N0, N1 = P0, P1, W0 + 1.05, W1 - 1.05; rim_ = R(CU - DU, CV - DV, CU + DU, CV + DV).difference(R(L0, N0, L1, N1)); tiles(k, 'lit render', rim_, E_, 2.4, 0xd9d2c4, 1)
    for l in SQL: q = Line(l.b, l.a, (-l.n[0], -l.n[1])); q.block(k, 'lit render', 0, q.L, 0, 0.12, E_, TOP + 0.05, 0xd9d2c4, 'izab')
    for a, b, o in (((L0, N0), (L1, N0), (0, 1)), ((L0, N1), (L1, N1), (0, -1)), ((L0, N0), (L0, N1), (1, 0)), ((L1, N0), (L1, N1), (-1, 0))):
        l = Line(a, b, o); n = round(l.L / 1.52)
        for y, w in ((E_ + 1.08, 0.07), (E_ + 0.14, 0.05), (E_ + 0.8, 0.04)): l.block(k, 'lit metal', 0, l.L, -0.09, -0.09 + w, y, y + w, NAVY, 'az')
        for i in range(n + 1): x = l.L * i / n; l.block(k, 'lit metal', max(0, x - 0.025), min(l.L, x + 0.025), -0.09, -0.04, E_, E_ + 1.1, NAVY, 'tb')
        for i in range(4 * n): x = l.L * (i + 0.5) / (4 * n); l.block(k, 'lit metal', x - 0.008, x + 0.008, -0.075, -0.06, E_ + 0.14, E_ + 0.8, 0x4a5262, 'tbiaz')
        for i in range(n // 2): x = l.L * (i + 0.5) / (n // 2); lamp_at(*l.p(x, 0.5), E_ + 0.9, 16)
    for g in (-1, 1): lamp_at(CU + g * 5.0, CV, 23.6, 26)
    # the trains' board over the way to the platforms, the hall's clock over the other
    l = Line((P0, W0), (P0, W1), (1, 0)); m = l.at(P0, CV); l.block(k, 'lit metal', m - 3.4, m + 3.4, 0.05, 0.3, F + 3.05, F + 4.25, 0x14171d, 'i')
    for i, (h, t, n_) in enumerate((('14:18', 'PÄÄSKÜLA', '8'), ('14:24', 'AEGVIIDU', '9'), ('14:31', 'PALDISKI', '8'), ('14:40', 'TARTU', '4'))): [letters(k, l, m + x, F + 3.95 - 0.27 * i, w_, 0.17, 0xffb45c, 0.32, 'lamp', 0, BOLD, True) for x, w_ in ((-2.7, h), (0.1, t), (2.9, n_))]
    l = Line((P1, W0), (P1, W1), (-1, 0)); m = l.at(P1, CV); dial = [l.P(m + 0.62 * math.cos(t), 0.14, E_ - 0.55 + 0.62 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]; k.face('lamp', dial, 0xfff4e2, l.N, lit=True)
    for a, b in zip(dial, dial[1:] + dial[:1]): k.bar('lit metal', a, b, 0.06, 0.08, NAVY, 'az')
    for t, r, w in ((2.05, 0.34, 0.05), (0.35, 0.5, 0.035)): k.bar('lit metal', l.P(m, 0.17, E_ - 0.55), l.P(m + r * math.cos(t), 0.17, E_ - 0.55 + r * math.sin(t)), w, 0.02, NAVY)
    # the ticket office behind its windows, the desk beside them, the trains' own seats, machines, plants
    T0, T1 = -24.35, -20.2; b = R(75.0, T0, 86.6, T1); tiles(k, 'lit terrazzo', b, F + 0.02, 2.5, 0xcfc3ab, 1); tiles(k, 'lit render', b, C, 2.4, 0xece6da, -1); q = Line((75.0, T1), (86.6, T1), (0, -1)); inner(k, q, 0, q.L, F, C, 'lit render', 0xe9e3d6, 2.4, ()); q.block(k, 'lit render', 1.0, 9.6, 0, 0.06, F + 1.0, F + 2.5, ORANGE, 'i')
    letters(k, q, 5.3, F + 1.5, 'ELRON', 0.62, 0xffffff, 0.08, 'lamp', 0, BOLD, True); [Line((u, T0), (u, T1), (o, 0)).sheet(k, 'lit render', 0, T1 - T0, F, C, 0xe9e3d6) for u, o in ((75.0, 1), (86.6, -1))]; strip(k, (77.0, -22.3), (84.0, -22.3), C, 0.12, 2.0)
    l = Line((UW + 0.3, W1), (UE - 0.3, W1), (0, -1)); letters(k, l, l.at(80.1, W1), F + 2.62, 'PILETID  ·  TICKETS', 0.34, 0xb8502a, 0.04, 'lit render', 0.05, BOLD)
    for i, a in enumerate((76.6, 79.2, 81.8)):
        c, d = l.at(a, W1), l.at(a + 1.7, W1); l.block(k, 'lit wood', c - 0.05, d + 0.05, -0.35, 0.28, F + 0.98, F + 1.05, 0x9a6f48, ''); [l.block(k, 'lit metal', x - 0.04, x + 0.04, -0.2, 0.05, F + 1.05, F + 2.35, NAVY, 'tb') for x in (c, d)]; l.block(k, 'lit metal', c - 0.04, d + 0.04, -0.2, 0.05, F + 2.28, F + 2.38, NAVY, '')
        near.face('clear', [l.P(c, -0.05, F + 1.2), l.P(d, -0.05, F + 1.2), l.P(d, -0.05, F + 2.28), l.P(c, -0.05, F + 2.28)], 0x5a6f74, l.N); letters(k, l, (c + d) / 2, F + 2.42, str(i + 1), 0.16, 0x3a3f49, 0.03, 'lit render', 0.0, BOLD)
        Line((a + 0.3, -22.9), (a + 1.4, -22.9), (0, -1)).block(k, 'lit render', 0, 0.7, 0, 0.05, F + 1.1, F + 1.5, 0x23262e, '')
    for u, v, w, n_ in ((76.6, -46.2, (1, 0), 7), (76.6, -42.6, (1, 0), 7), (87.4, -46.2, (1, 0), 7), (87.4, -42.6, (1, 0), 7), (77.4, -30.6, (1, 0), 7)): seats(k, u, v, w, n_, INK); l = Line((u - n_ * 0.29, v), (u + n_ * 0.29, v), (0, 1)); [l.block(k, 'lit render', 0.03, l.L - 0.03, *o, F + 0.62, F + 0.72, ORANGE, 'azb') for o in ((0.05, 0.12), (-0.12, -0.05))]
    for v, c, t in ((-47.2, 0xb8502a, 'PILETID'), (-45.9, 0x2f6a72, 'KOHV'), (-26.4, 0x2f5fa8, 'JOOGID')):                         # (machines by the pillars at the walls, out of the way)
        u = 71.9 if v > -40 else 92.7; g = 1 if u < CU else -1; k.box('lit metal', u - 0.4, u + 0.4, v - 0.48, v + 0.48, F, F + 1.95, 0x30353f, 'b'); q = Line((u + g * 0.41, v - 0.48), (u + g * 0.41, v + 0.48), (g, 0)); q.sheet(k, 'lamp', 0.1, 0.86, F + 0.95, F + 1.75, mixed(c, 0xffe9c8, 0.55), 0.01, True); q.sheet(k, 'lit render', 0.06, 0.9, F + 0.1, F + 0.85, c, 0.01); post(u, v, 0.42, 0.5, F + 2)
    [plant(k, u, v, 1.9, 0.42) for u, v in ((73.0, -48.3), (91.6, -48.3), (73.0, -25.9))]; [case(k, u, v, F, t) for u, v, t in ((79.3, -44.5, 0.3), (84.6, -41.4, 1.2), (79.9, -31.9, 0.7))]
    sign(k, 89.7, -25.3, 18.95, 'LINNALE  ·  TO THE TOWN', 0.24, 0x2f6a4a, up=E_ - 0.4, way=(1, 0))
    shine((UW + 0.4, W0, UE - 0.4, W1), 24.4, k=0.85, blur=3, at=(CU, CV)); 
# ================================================================ the way south past the court, the south wing to the covered way
with zone('b'):
    k = kit('in'); A0, A1, B0, B1 = 87.0, 92.4, -9.9, VS - 0.3; grey = lambda i, j: dim(0xb5ada0, 0.94 + 0.03 * ((i * 7 + j * 5) % 3))
    ns, ew = R(A0, W1 - 0.05, A1, VS - 0.02), R(UW + 0.02, B0, A0, B1); hall(ns.union(ew), 'lit terrazzo', grey, 0xece6da, 1.6, csize=2.4)
    glassy(k, (A0, -19.75), (A0, -11.65), (1, 0), F + 0.35, HEAD, C, step=1.95, col=0xe9e3d6, solid=True)                     # (the court through it)
    run((A0, W1), (A0, -19.75), (1, 0), F, C, 'lit limestone', CREAM, k=k); run((A0, -11.65), (A0, B0 - 0.0), (1, 0), F, C, 'lit limestone', CREAM, k=k)
    Shop([(A1, -14.0), (A1, W1 + 0.1), (UE - 0.15, W1 + 0.1), (UE - 0.15, -14.0)], 'food', 'BURGER KING', 0x7a3b22, 0xffe0a8, looks=('shop', 'wall', '', 'wall'), size=0.42)
    Shop([(A1, B1), (A1, -14.0), (UE - 0.15, -14.0), (UE - 0.15, B1)], 'grocery', 'CIRCLE K', 0xd8452c, looks=('shop', 'wall', '', 'wall'), size=0.46)
    l = Line((UW + 0.3, B0), (A0, B0), (0, 1)); Shop([(82.0, B0), (74.0, B0), (74.0, -11.3), (82.0, -11.3)], 'books', 'R-KIOSK', 0x2f5fa8, looks=('shop', 'wall', 'wall', 'wall'), size=0.4)
    for a, b in ((UW + 0.3, 74.0), (82.0, A0)): run((a, B0), (b, B0), (0, 1), F, C, 'lit limestone', CREAM, k=k)
    run((UW + 0.3, B1), (A0 + 0.1, B1), (0, -1), F, C, 'lit limestone', CREAM, k=k)
    for a, b, o in (((UW + 0.34, B0), (UW + 0.34, B1), (1, 0)), ((A0, VS - 0.34), (A1, VS - 0.34), (0, -1))): q = Line(a, b, o); q.sheet(k, 'lit render', 0, q.L, HEAD + 0.02, C, 0xece6da)
    for i in range(6):                                                     # (lockers for parcels along the wing's outer wall)
        u = 70.0 + 0.95 * i; k.box('lit metal', u, u + 0.93, B1 - 0.55, B1 - 0.02, F, F + 2.1, 0xe2752f if i % 3 else 0x3a3f49, 'sb'); [k.box('lit metal', u + 0.05, u + 0.88, B1 - 0.57, B1 - 0.55, F + 0.1 + 0.4 * j, F + 0.46 + 0.4 * j, 0xe8e2d6, 's') for j in range(5)]
    post(72.85, B1 - 0.28, 2.9, 0.3, F + 2.1)
    for v in np.arange(-22.4, -5.5, 3.9): strip(k, (88.0, v), (91.4, v), power=1.5)
    for u in np.arange(69.4, 85.5, 4.0): strip(k, (u, B0 + 0.8), (u, B1 - 0.8), power=1.5)
    sign(k, 89.7, -11.0, 18.95, 'BUSS  ·  TRAMM  ·  TOOMPUIESTEE', 0.24, 0x2f6a4a, up=C, way=(1, 0)); sign(k, 84.4, -7.3, 18.95, 'BALTI JAAM  ·  PERROONID 1 – 7', 0.22, 0x23407a, up=C, way=(0, 1))
    [plant(k, u, v, 1.7, 0.4) for u, v in ((87.7, -20.6), (87.7, -12.4))]; shine((A0, W1, A1, VS), C, k=0.6); shine((UW, B0, A0, B1), C, k=0.6)
# the court: boards, tables under umbrellas, bushes in tubs
P_ = R(75.6, -19.0, 85.6, -12.4); yb = float(np.median([land(u, v) for u in (77, 80, 84) for v in (-18, -16, -13)])) + 0.14; tiles(s, 'wood', P_, yb, 2.0, 0x9a7350, 1)
for q in sides(list(P_.exterior.coords[:-1])): q.block(s, 'wood', 0, q.L, -0.05, 0.0, yb - 0.5, yb, 0x7d5b3f, 'itb'); both(q.a, q.b, q.n, yb + 0.9)
for u, v, c in ((77.6, -17.2, 0xe9d9bd), (80.8, -14.2, 0xd98b6a), (83.8, -17.0, 0xe9d9bd)):
    s.lathe('metal', u, v, [(0.03, yb), (0.03, yb + 2.5)], 0x55585e, 6, cap=False); s.lathe('paint', u, v, [(1.45, yb + 2.05), (0.75, yb + 2.4), (0.03, yb + 2.62)], c, 8); s.lathe('wood', u, v, [(0.42, yb + 0.72), (0.42, yb + 0.76)], 0x7d5b3f, 10); post(u, v, 0.5, 0.5, yb + 1.2)
    for t in (0.5, 2.6, 4.7): x, z = u + 0.85 * math.cos(t), v + 0.85 * math.sin(t); s.box('wood', x - 0.2, x + 0.2, z - 0.2, z + 0.2, yb + 0.4, yb + 0.46, 0x3f4650, ''); s.box('wood', x - 0.03, x + 0.03, z - 0.03, z + 0.03, yb, yb + 0.4, 0x3f4650, 'tb')

H.hide = Polygon(OUT).buffer(1.1, join_style=2)
if __name__ == '__main__': finish(ground=15.6, power=1.0, zones={'a': (CU, CV, 20, 22), 'b': (84, -10, 18, 20)}, free=Polygon(OUT).buffer(1.1, join_style=2))
