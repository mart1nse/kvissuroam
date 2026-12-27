"""The Ice Age Centre in Äksi (Jääaja Keskus, Saadjärve 20), open to drive through (halls.py): in by the glass doors under the canopy, by the side door at the
corner, by the goods' door in the south end or from the square by the lake; round the mammoth under the gallery, through the café and out again (Martin,
27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if
possible floor plan").
Known: the outline, heights, doors, banners and roofs (the Land Board's laser flight and slanted air photographs, street pictures; src/world/jaaaeg.js has built
the outside by them since November); what is shown inside (jaaaeg.ee: a woolly mammoth in its landscape, an Irish elk, a cave lion, a cave to play in, ice to
touch, the polar bear Franz on the third floor); how the halls look (photographs at visittartu.com: nearly black, a polished floor, the mammoth before a painted
storm, elk, boulder and lion on a white base before a red steppe, three yellow rounds on the gallery, bear and penguin in one case, children's boards).
Guessed, for no plan was found: where exactly each of them stands, the well through the floors, the desk, the shop and
the café, how wide the doors are; ramps lie where steps and the goods' dock are.
u: along the hall from its south end; v: across it, to the car park. What stands round the house is still src/world/jaaaeg.js.
Run: /tmp/bv/bin/python tools/tartu/blender/jaaaeg.py"""
import sys

import halls
from inside import *
sys.path.append(os.path.join(HERE, '..', '..', 'tln', 'blender'))
from insides import art, lay, paint
from jaaart import R as ART
sys.path.append(os.path.join(HERE, '..', '..', 'riga', 'blender'))
from statue import Field

parts.hold(0.5)
A, R = (-1930.1, -13218.8), math.atan2(-9.1, 21.5); at = lambda e, n: (A[0] + e * math.cos(R) + n * math.sin(R), A[1] + e * math.sin(R) - n * math.cos(R))
Y = 21.64; FL, LOW, GAL, UP3, CL = Y + 0.18, 25.9, 26.25, 29.8, 32.9; TOP = 34.0        # (Y: the car park by the long wall; the floors of the hall)
HALL_T, TOW_T, ENT_T, WING_T = Y + 11.8, Y + 10.8, Y + 5.4, Y + 8.2; LC, WC = 25.45, 25.7      # (roof edges; the ceilings of the lobby and the wing)
L, D = 41.2, 23.3; HP, TP, EP, WP = box(0, 0, L, D), box(26.4, -2.4, 35.4, 0), box(L, 10.5, 55.3, 19.4), box(L, -2.4, 65.9, 10.5)
begin('jaaaeg', at(0, 0), at(0, L), [(0, 0), (26.4, 0), (26.4, -2.4), (35.4, -2.4), (35.4, 0), (L, 0), (L, -2.4), (65.9, -2.4), (65.9, 10.5), (55.3, 10.5), (55.3, 19.4), (L, 19.4), (L, D), (0, D)], FL, LOW, FL + 3.4, TOP)
S, E, N, EE, EN, WE, WN, WW, W1, W3 = front(0, 12), front(20, D), front(L, 21.4), front(48, 19.4), front(55.3, 15), front(61, 10.5), front(65.9, 4), front(55, -2.4), front(10, 0), front(38, 0)
MAIN, SQ, SIDE, GOODS = 51.4, 57.6, 2.8, 8.0
door('the glass doors', (MAIN, 19.4), 3.8, 5.0, g=21.3, head=Y + 3.0, col=0x3a3d44); door('the square', (SQ, 10.5), 3.4, 7.5, g=20.98, head=FL + 2.9, col=0x3a3d44)
door('the side door', (SIDE, D), 3.3, 2.6, g=21.58, head=Y + 2.68, col=0x3a3d44); door('the goods door', (0, GOODS), 3.8, 4.5, g=21.31, head=FL + 3.0, col=0x8d9097)
DR = {d['name']: d for d in H.doors}; hole = lambda d, w=0.0: (d['s'] - d['w'] / 2 - w, d['s'] + d['w'] / 2 + w)
WHITE_, GREY, WINGC, SLATE, INK, ICE_, FRAME, DARKF = 0xf2f1ee, 0xb0afae, 0xa9a8a9, 0x5d5f66, 0x46505e, 0xcfe4f0, 0xdddcd8, 0x3a3d44
k, s, fine, near, far = kit('in'), kit('shell'), kit('fine'), kit('near'), kit('far')

# ---------------------------------------------------------------- walls
def faces(kk, l, shape, part, col, o=0.0, n=None):
    """An outline (s, y) on a line, as few faces as it takes."""
    for g in getattr(shape, 'geoms', [shape]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.002: continue
        for q in convexes(g):
            for t in range(1, len(q) - 1, 2): kk.face(part, [l.P(p[0], o, p[1]) for p in (q[0], q[t], q[t + 1], *q[t + 2:t + 3])], col, n or l.N)
def folded(kk, l, shape, nx, ny, tones, part='plaster', o=0.0, seed=1, bend=0.12):
    """A wall of big flat triangles like folded paper: tones a list, or f(s, y, chance) -> colour."""
    r = random.Random(seed); a0, b0, a1, b1 = shape.bounds; G = {}
    for j in range(ny + 1):
        for i in range(nx + 1): G[i, j] = ((a0 + (a1 - a0) * (i + (0 < i < nx) * (r.random() - 0.5) * 0.75) / nx), (b0 + (b1 - b0) * (j + (0 < j < ny) * (r.random() - 0.5) * 0.75) / ny))
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = G[i, j], G[i + 1, j], G[i, j + 1], G[i + 1, j + 1]
            for t in (((a, b, c), (b, d, c)) if r.random() < 0.5 else ((a, b, d), (a, d, c))):
                m = (sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3); col = tones(*m, r.random()) if callable(tones) else r.choice(tones); x, z = (r.random() - 0.5) * 2 * bend, (r.random() - 0.5) * 2 * bend
                faces(kk, l, Polygon(t).buffer(0).intersection(shape), part, col, o, (l.n[0] + l.d[0] * x, l.n[1] + l.d[1] * x, z))
PAPER = (0xb9b8b6, 0xaaa9a8, 0xc6c5c2, 0xa09f9f, 0xb1b0ae, 0xbfbebb)
def opening(l, a, b, y0, y1, clear=False, bay=1.3, frame=FRAME, col=GREY, deep=0.14):
    """A band of windows, its frame and bars; clear: one looks in."""
    q = [(a, y0), (b, y0), (b, y1), (a, y1)]
    for (p, z), (r_, w), n in zip(q, q[1:] + q[:1], ((0, 0, 1), l.W, (0, 0, -1), l.E)): s.face('plaster', [l.P(p, 0, z), l.P(r_, 0, w), l.P(r_, -deep, w), l.P(p, -deep, z)], dim(col, 0.8), n)
    n = max(1, round((b - a) / bay)); w = (b - a) / n
    for i in range(n):
        x, e = a + w * i, a + w * (i + 1)
        if clear:
            l.sheet(near, 'clear', x, e, y0, y1, 0x5a6f74, -deep); z = 0.85 + 0.3 * rnd.random(); l.sheet(far, 'lit render', x, e, y0, y1, dim(0x9d8d78, z), -deep)
        else: l.sheet(s, 'glass', x, e, y0, y1, dim(0x6d8394, 0.85 + 0.3 * rnd.random()), -deep)
        if i: l.block(s, 'paint', x - 0.03, x + 0.03, -deep, -0.04, y0, y1, frame, 'itb')
    for z0, z1 in ((y0 - 0.07, y0), (y1, y1 + 0.07)): l.block(s, 'paint', a - 0.07, b + 0.07, -0.02, 0.05, z0, z1, frame, 'i')
    for x0, x1 in ((a - 0.07, a), (b, b + 0.07)): l.block(s, 'paint', x0, x1, -0.02, 0.05, y0, y1, frame, 'itb')
    return rect(a, b, y0, y1)
def over(l, lo, hi, w, y0, y1):                              # (a window from u or v `lo` to `hi`, wherever the line begins)
    a, b = sorted((l.at(*lo), l.at(*hi))); return opening(l, a, b, y0, y1, **w)
door_hole = lambda n: rect(*hole(DR[n]), FL - 9, DR[n]['head'])
FOOT = {id(S): 20.7, id(E): 21.0}
# the long wall to the car park and the north end over the lobby: grey facets; three banners of purple cloth, veined like ice
folded(s, E, rect(0, E.L, 20.9, HALL_T).difference(door_hole('the side door')), 9, 3, PAPER, seed=5); portal(DR['the side door'], DARKF)
CLOTH_ = (0xb48ccc, 0xc3a0d8, 0xa67bc0, 0xbd97d3, 0xcdb0e0, 0x9b6fb6)
for i, u in enumerate((16.0, 24.7, 33.2)): m = E.at(u, D); folded(s, E, rect(m - 2.5, m + 2.5, Y + 1.15, Y + 10.35), 3, 5, CLOTH_, 'cloth', 0.09, 31 + i, 0.05); E.block(s, 'metal', m - 2.62, m + 2.62, 0, 0.08, Y + 1.05, Y + 10.45, 0x8a8a8c, 'i')
up_n = Line((L, 0), (L, D), (1, 0)); big = unary_union([rect(up_n.at(L, 19.4), up_n.at(L, D), 20.8, HALL_T), rect(up_n.at(L, 10.5), up_n.at(L, 19.4), ENT_T - 0.4, HALL_T), rect(up_n.at(L, 0), up_n.at(L, 10.5), WING_T - 0.4, HALL_T)])
slits = [over(up_n, (L, v - 0.2), (L, v + 0.2), dict(frame=0x5d5e62), Y + 6.9, Y + 10.1) for v in (16.0, 14.5, 13.0)]; folded(s, up_n, big.difference(unary_union(slits)), 5, 3, PAPER, seed=8)
# the white south end: the mark, four small windows, the goods' door under its long canopy
wins = [over(S, (0, v - 0.4), (0, v + 0.4), {}, Y + 4.6, Y + 6.3) for v in (2.2, 5.9, 9.6, 13.2)]; plate(s, S, rect(0, S.L, 20.7, HALL_T).difference(unary_union([*wins, door_hole('the goods door')])), 'plaster', WHITE_, 3.0); portal(DR['the goods door'], 0x8d9097)
a_, b_ = sorted((S.at(0, 0.8), S.at(0, 17.2))); yy = 21.31; S.block(s, 'metal', a_, b_, 0, 2.6, yy + 3.55, yy + 3.77, 0x8b8b8d, 'i')
for q in (0.95, 5.4, 11.7, 17.05): p = S.P(S.at(0, q), 2.48, yy - 0.1); s.box('metal', p[0] - 0.05, p[0] + 0.05, p[1] - 0.05, p[1] + 0.05, yy - 0.2, yy + 3.55, 0x9da0a6, 'tb'); post(p[0], p[1], 0.1, 0.1, yy + 2.6)
for v in (3.1, 13.8): m = S.at(0, v); S.block(s, 'metal', m - 0.55, m + 0.55, 0, 0.06, FL, FL + 2.05, 0x8c8e93, 'ib')
x_ = lambda px: S.at(0, 14.3 + px * 7.6 / 680); y_ = lambda py: Y + 10.1 - py * 5.35 / 480                          # (the mammoth folded out of pale blue ice, 680 by 480 on the wall)
BODY = Polygon([(196, 292), (182, 150), (196, 95), (235, 56), (300, 34), (345, 20), (395, 24), (438, 44), (478, 80), (500, 130), (496, 196), (470, 276), (432, 236), (424, 150), (398, 262), (352, 298), (336, 168), (300, 180), (262, 290)]).buffer(0)
M_ = lambda g: Polygon([(x_(a), y_(b)) for a, b in g.exterior.coords]) if g.geom_type == 'Polygon' else unary_union([M_(q) for q in g.geoms if q.geom_type == 'Polygon'])
bits = [(Polygon([(150, 310), (176, 120), (262, 150), (250, 310)]), 0x8dbbdd), (Polygon([(320, 0), (372, 0), (352, 310), (326, 310)]), 0xa3cbe8), (Polygon([(372, 0), (520, 60), (430, 170)]), 0xd6ecf9), (Polygon([(430, 170), (520, 100), (480, 300), (430, 250)]), 0x9cc6e4)]; rest = BODY
for g, c in bits: faces(s, S, M_(rest.intersection(g)), 'paint', c, 0.05); rest = rest.difference(g)
faces(s, S, M_(rest), 'paint', 0xbfe0f5, 0.05); SCRIPT = '/usr/share/fonts/opentype/inter/Inter-SemiBoldItalic.otf'; letters(s, S, S.at(0, 18.1), Y + 5.25, 'Jääaja Keskus', 0.72, 0x6f8fab, 0.03, 'paint', 0.04, SCRIPT)
# the garden side, white: small windows; the stair tower
for l, us in ((W1, (3.2, 9.2, 15.2, 21.2)), (W3, (38.2,))):
    ws = [over(l, (u - 0.6, 0), (u + 0.6, 0), {}, Y + 5.2, Y + 6.9) for u in us]; plate(s, l, rect(0, l.L, 20.0, HALL_T).difference(unary_union(ws)), 'plaster', WHITE_, 3.0)
tow = [front(26.4, -1.2), front(31, -2.4), front(35.4, -1.2)]
for l in tow: ws = [over(l, (u - 0.5, -2.4), (u + 0.5, -2.4), {}, Y + 1.5 + q, Y + 3.2 + q) for u, q in ((29.0, 3.7), (32.8, 3.7), (29.0, 7.0), (32.8, 7.0))] if l.L > 5 else []; plate(s, l, rect(0, l.L, 19.8, TOW_T).difference(unary_union(ws)), 'plaster', WHITE_, 3.0)
l = Line((26.4, 0), (35.4, 0), (0, -1)); plate(s, l, rect(0, l.L, TOW_T - 0.4, HALL_T), 'plaster', WHITE_, 3.0)
# the lobby's front: facets, the oval window, the glass under the canopy on its seven white rods
g0, g1 = sorted((EE.at(47.7, 19.4), EE.at(55.3, 19.4))); ov = EE.at(44.5, 19.4); GT = Y + 3.02; ell = lambda r: Polygon([(ov + r * math.cos(t), Y + 1.85 + r * 0.66 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 29)[:-1]])
folded(s, EE, rect(0, EE.L, 20.6, ENT_T).difference(unary_union([rect(g0, g1, 20.0, GT), ell(0.95)])), 4, 2, PAPER, seed=21); folded(s, EN, rect(0, EN.L, 20.3, ENT_T), 3, 2, PAPER, seed=27)
faces(s, EE, ell(1.12).difference(ell(0.95)), 'metal', 0x77787b, 0.05); faces(near, EE, ell(0.95), 'clear', 0x5a6f74, -0.1); faces(far, EE, ell(0.95), 'lit render', 0x9d8d78, -0.1)
glassfront(EE, g0, g1, GT + 0.02, bay=1.25, bar=0x23262c, band=0x23262c); canopy(EE, g0 - 0.3, g1 + 0.1, 3.3, Y + 3.05, 0.22, 0x8b8b8d, 0xe6e5e1)
for i in range(7): x = g0 + 0.1 + i * 1.18; s.bar('paint', EE.P(x, 3.15, Y + 3.27), EE.P(x + 0.45, 0.04, Y + 4.75), 0.09, 0.09, 0xf1f0ec)
m = DR['the glass doors']['s']
for g in (-1, 1):                                            # (the terrace beside the ramp, a rail on it)
    a, b = sorted((m + g * 1.95, g1 if g * (g1 - m) > 0 else g0)); EE.block(s, 'concrete', a, b, 0, 4.0, 20.6, FL, 0xb5b2ae, 'ib'); x = m + g * 2.0
    for z in (0.5, 0.95): s.bar('metal', EE.P(x, 0.4, FL + z), EE.P(x, 3.95, FL + z), 0.045, 0.045, 0x9da0a6); s.bar('metal', EE.P(a + 0.05, 3.95, FL + z), EE.P(b - 0.05, 3.95, FL + z), 0.045, 0.045, 0x9da0a6)
    for o in (0.4, 2.2, 3.95): s.bar('metal', EE.P(x, o, FL), EE.P(x, o, FL + 0.97), 0.045, 0.045, 0x9da0a6, 'az')
    c = EE.p((a + b) / 2, 2.0); post(c[0], c[1], (b - a) / 2, 1.95, FL + 0.9)
# the wing to the lake: bands of glass
CLR = dict(clear=True, frame=0x77787b, col=WINGC); BND = dict(frame=0x77787b, col=WINGC); W0, W1_ = Y + 1.2, Y + 3.0
LAKE = [(2.6, 9.7)]; ws = [over(WN, (65.9, -1.6), (65.9, 9.7), BND, Y + 5.0, Y + 6.7), over(WN, (65.9, 2.6), (65.9, 9.7), CLR, W0, W1_)]; plate(s, WN, rect(0, WN.L, 19.6, WING_T).difference(unary_union(ws)), 'plaster', WINGC, 3.0)
ws = [over(WE, (56.3, 10.5), (64.9, 10.5), BND, Y + 5.0, Y + 6.7), over(WE, (60.6, 10.5), (64.9, 10.5), CLR, W0, W1_), door_hole('the square')]; plate(s, WE, rect(0, WE.L, 19.9, WING_T).difference(unary_union(ws)), 'plaster', WINGC, 3.0); portal(DR['the square'], DARKF)
ws = [over(WW, (42.3, -2.4), (64.9, -2.4), BND, Y + 5.0, Y + 6.7), over(WW, (42.3, -2.4), (64.9, -2.4), CLR, W0, W1_)]; plate(s, WW, rect(0, WW.L, 19.4, WING_T).difference(unary_union(ws)), 'plaster', WINGC, 3.0)
l = front(L, -1.2); plate(s, l, rect(0, l.L, 19.6, WING_T), 'plaster', WINGC, 3.0); l = Line((L, 10.5), (55.3, 10.5), (0, 1)); plate(s, l, rect(0, l.L, ENT_T - 0.4, WING_T), 'plaster', WINGC, 3.0)
# the roofs: dark, a low edge; sun panels on the hall's north half, lights, a duct and plant on its south
for p, t, w in ((HP, HALL_T, WHITE_), (TP, TOW_T, WHITE_), (EP, ENT_T, GREY), (WP, WING_T, WINGC)): roof(p, t - 0.26, t + 0.03, SLATE, 0x76777c, s, 0.25, 7, True, 'plaster', w)
storey([(0, 0), (L, 0), (L, D), (0, D)], ENT_T - 0.3); storey([(L, -2.4), (65.9, -2.4), (65.9, 10.5), (L, 10.5)], ENT_T - 0.3); RR = HALL_T - 0.26
for q in (box(20.6, 2.3, 39.8, 10.7), box(20.6, 12.5, 39.8, 20.9)): panels(q, RR, (2.35, 1.05), None)
for v, u in ((6.5, 5), (15.5, 5.5), (5.5, 13), (11, 9.5), (17, 13.5), (11.6, 17)): s.box('metal', u - 0.7, u + 0.7, v - 0.9, v + 0.9, RR, RR + 0.42, 0xcfd1d5, 'b'); s.box('glass', u - 0.55, u + 0.55, v - 0.75, v + 0.75, RR + 0.42, RR + 0.5, 0xb4c6d4, 'b')
s.bar('metal', (17.5, 4.5, RR + 0.32), (3.2, 11.5, RR + 0.32), 0.55, 0.5, 0xc3c6cb); s.box('metal', 1.6, 3.4, 18.6, 21.4, RR, RR + 1.05, 0xb1b4ba, 'b'); s.box('metal', 1.6, 4.4, 1.6, 3.4, RR, RR + 0.8, 0xb1b4ba, 'b'); s.box('metal', 44, 46, 12.5, 14.5, ENT_T - 0.26, ENT_T + 0.5, 0xb1b4ba, 'b')
for v, u in ((1, 46), (5, 52), (7.5, 60)): s.box('metal', u - 0.6, u + 0.6, v - 0.7, v + 0.7, WING_T - 0.26, WING_T + 0.3, 0xcfd1d5, 'b')

# ---------------------------------------------------------------- inside: rooms, floors
art('jaa'); parts.hold(0.2); H.bright = 0.42; NIGHT, NIGHT2, LIGHT, POL = 0x36353a, 0x29282c, 0xe9e6df, 0xa39c92       # (walls and ceilings nearly black, what is shown stands in its own light; a floor of polished concrete)
B0, B1, C0, C1 = 0.4, 40.8, 0.4, 22.9; ROOM, LOB, CAFE, TOWER = box(B0, C0, B1, C1), box(41.6, 10.9, 54.9, 19.0), box(41.6, -2.0, 65.5, 10.1), box(26.8, -2.0, 35.0, 0.4)
G0, G1, J0, J1, T0 = 6.2, 35.0, 5.9, 17.4, 29.0; WELL = box(G0, J0, G1, J1).union(box(10.0, J1, 29.0, C1))                     # (the well through the floors; T0: where the third floor's edge is)
ICEF = lambda i, j: (0xc9d2da, 0xbcc7d1, 0xd3dae0)[(i * 2 + j * 3 + (i * j) % 3) % 3]; TIMBER = 0xc9a77c
hall(ROOM, 'lit concrete', POL, NIGHT2, size=2.4, cy=CL); H.halls[-1]['cy'] = CL; hall(TOWER, 'lit concrete', POL, WHITE, size=2.4, cy=TOW_T - 0.7)
with level(FL, LC, FL + 3.4): hall(LOB, 'lit concrete', POL, WHITE, size=2.4)
with level(FL, WC, FL + 3.4): hall(CAFE, 'lit boards', TIMBER, WHITE, size=1.8)
JOIN = {'lobby': (box(40.8, 13.0, 41.6, 18.0), 15.5), 'cafe': (box(40.8, 2.3, 41.6, 7.3), 4.8), 'between': (box(45.9, 10.1, 50.9, 10.9), 48.4)}; PH = FL + 3.2
for p, _ in JOIN.values(): hall(p, 'lit concrete', POL, WHITE, size=2.4, cy=PH)
for n, p in (('the glass doors', box(MAIN - 1.9, 19.0, MAIN + 1.9, 19.4)), ('the square', box(SQ - 1.7, 10.1, SQ + 1.7, 10.5)), ('the side door', box(SIDE - 1.65, 22.9, SIDE + 1.65, D)), ('the goods door', box(0, GOODS - 1.9, 0.4, GOODS + 1.9))): hall(p, 'lit concrete', POL, WHITE, size=2.4, cy=DR[n]['head'])
H.base = [([(0, 0), (L, 0), (L, D), (0, D)], FL, CL), (list(TP.exterior.coords)[:-1], FL, CL - 1.4), (list(EP.exterior.coords)[:-1], FL, LC), (list(WP.exterior.coords)[:-1], FL, WC)]
WALL_, BAND_ = 0xe6ebef, 0x5c7690
shine((0.4, 0.4, 40.8, 22.9), CL, k=0.5, blur=5, at=(27.0, 16.5)); shine((41.6, 10.9, 54.9, 19.0), LC, k=0.5, blur=5); shine((41.6, -2.0, 65.5, 10.1), WC, k=0.3, blur=7)
def jamb(l, s_, w, y1, deep, col=0xaeb9c4): P_ = head(s_, w, FL - 0.05, y1, 0, None); edge(k, l, P_, -deep, 0, 'lit render', col); jambs(l, s_ - w / 2, s_ + w / 2, -deep, 0, y1); return Polygon(P_)
def room(l, y1, gaps=(), wins=(), cut=None, col=WALL_, band=BAND_, thick=0.4):
    """A wall inside: gaps [(middle, width, head)], wins [(from, to, y0, y1)] clear ones; its foot a dark band, what a car meets."""
    gaps = [(l.at(*p), w, t) for p, w, t in gaps]; holes = [jamb(l, a, w, t, thick / 2 if t == PH else thick) for a, w, t in gaps]
    for a, b, z0, z1 in wins: q = [(a, z0), (a, z1), (b, z1), (b, z0)]; edge(k, l, q, -0.24, 0, 'lit render', WHITE, foot=True); holes.append(Polygon(q))
    gone = unary_union([*holes, cut or Polygon()]); plate(k, l, rect(0, l.L, FL + 0.01, FL + 0.3).difference(gone), 'lit render', band, 1.8); plate(k, l, rect(0, l.L, FL + 0.3, y1 - 0.01).difference(gone), 'lit render', col, 1.8)
    x = 0.0
    for a, w, _ in sorted(gaps): both(l.p(x), l.p(a - w / 2), l.n, TOP); x = a + w / 2
    both(l.p(x), l.p(l.L), l.n, TOP)
RS, RN, RW, RE = Line((B0, C0), (B0, C1), (1, 0)), Line((B1, C0), (B1, C1), (-1, 0)), Line((B0, C0), (B1, C0), (0, 1)), Line((B0, C1), (B1, C1), (0, -1))
room(RS, LOW, [((B0, GOODS), 3.8, DR['the goods door']['head'])], col=NIGHT, band=NIGHT2); room(RN, LOW, [((B1, 15.5), 5.0, PH), ((B1, 4.8), 5.0, PH)], col=NIGHT, band=NIGHT2); room(RE, LOW, [((SIDE, C1), 3.3, DR['the side door']['head'])], col=NIGHT, band=NIGHT2); room(RW, LOW, [((30.9, C0), 8.2, LOW - 0.3)], thick=0.02, col=NIGHT, band=NIGHT2)
for l in (RS, RN, RW, RE): plate(k, l, rect(0, l.L, GAL if l is not RE else LOW, CL), 'lit render', NIGHT, 2.4)
a_, b_ = sorted((RE.at(10.0, C1), RE.at(29.0, C1))); paint(RE, a_ + 0.05, b_ - 0.05, FL + 0.3, CL - 0.35, ART['storm'], 0.05)         # (the storm behind the mammoth, up through all floors)
for v in (8.0, 11.65, 15.3):                                 # (three great yellow rounds on the gallery's wall, as if one looked out of them)
    m = RS.at(B0, v); c_ = [(m + 1.35 * math.cos(t), GAL + 1.85 + 1.35 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]; faces(k, RS, Polygon(c_), 'lamp', 0xc79a2c, 0.05); faces(k, RS, Polygon([(m + (x - m) * 1.05, GAL + 1.85 + (y_ - GAL - 1.85) * 1.05) for x, y_ in c_]), 'lit render', 0x1f1e20, 0.03)
    RS.block(k, 'lit render', m - 0.7, m + 0.7, 0.35, 0.8, GAL, GAL + 0.85, LIGHT, 'b')
LS, LN, LW, LE = Line((41.6, 10.9), (41.6, 19.0), (1, 0)), Line((54.9, 10.9), (54.9, 19.0), (-1, 0)), Line((41.6, 10.9), (54.9, 10.9), (0, 1)), Line((41.6, 19.0), (54.9, 19.0), (0, -1))
room(LS, LC, [((41.6, 15.5), 5.0, PH)]); room(LN, LC); room(LW, LC, [((48.4, 10.9), 5.0, PH)])
ga, gb = sorted((LE.at(47.75, 19), LE.at(54.9, 19))); oi = LE.at(44.5, 19); oq = [(oi + 0.95 * math.cos(t), Y + 1.85 + 0.63 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]; edge(k, LE, oq, -0.3, 0, 'lit render', WHITE, foot=True)
gone = unary_union([rect(ga, gb, FL - 1, GT - 0.04), Polygon(oq)]); plate(k, LE, rect(0, LE.L, FL + 0.01, FL + 0.3).difference(gone), 'lit render', BAND_, 1.8); plate(k, LE, rect(0, LE.L, FL + 0.3, LC - 0.01).difference(gone), 'lit render', WALL_, 1.8); both(LE.p(0), LE.p(ga if ga > 1 else gb), LE.n, TOP) if False else None
tiles(k, 'lit slabs', box(47.75, 19.0, 54.9, 19.4).difference(box(MAIN - 1.9, 18, MAIN + 1.9, 20)), FL, 1.3, POL, 1); tiles(k, 'lit render', box(47.75, 19.0, 54.9, 19.4).difference(box(MAIN - 1.9, 18, MAIN + 1.9, 20)), GT - 0.04, 1.3, WHITE, -1); both((41.6, 19.0), (47.75, 19.0), (0, -1), TOP)
KS, KN, KW, KE = Line((41.6, -2.0), (41.6, 10.1), (1, 0)), Line((65.5, -2.0), (65.5, 10.1), (-1, 0)), Line((41.6, -2.0), (65.5, -2.0), (0, 1)), Line((41.6, 10.1), (65.5, 10.1), (0, -1)); span = lambda l, p, q: (*sorted((l.at(*p), l.at(*q))), W0, W1_)
WARM_ = 0xefe6da; room(KS, WC, [((41.6, 4.8), 5.0, PH)], (), None, WARM_, 0x8a6f55); room(KN, WC, (), [span(KN, (65.5, 2.6), (65.5, 9.7))], None, WARM_, 0x8a6f55); room(KW, WC, (), [span(KW, (42.3, -2), (64.9, -2))], None, WARM_, 0x8a6f55)
room(KE, WC, [((48.4, 10.1), 5.0, PH), ((SQ, 10.1), 3.4, DR['the square']['head'])], [span(KE, (60.6, 10.1), (64.9, 10.1))], None, WARM_, 0x8a6f55)
for l, y1 in ((Line((26.8, -2.0), (26.8, C0), (1, 0)), TOW_T - 0.7), (Line((35.0, -2.0), (35.0, C0), (-1, 0)), TOW_T - 0.7), (Line((26.8, -2.0), (35.0, -2.0), (0, 1)), TOW_T - 0.7)): plate(k, l, rect(0, l.L, FL, y1), 'lit render', 0xb9cad8, 1.9); both(l.p(0), l.p(l.L), l.n, TOP)

# the upper floors: the gallery round the well, the third floor over its north end; glass rails with a wooden top
def deck(poly, y, thick, edges):
    tiles(k, 'lit render', poly, y - thick, 1.6, 0x47433f, -1); tiles(k, 'lit concrete', poly, y, 2.4, 0xa39d94, 1); H.under.append((poly, y - thick))
    for l in edges:
        n = max(1, round(l.L / 1.6))
        for i in range(n): l.sheet(k, 'lit render', l.L * i / n, l.L * (i + 1) / n, y - thick, y + 0.1, 0x3b3a3e, 0.0)
        l.sheet(k, 'clear', 0, l.L, y + 0.12, y + 1.0, 0x6f8c98, -0.05); l.block(k, 'lit metal', 0, l.L, -0.08, -0.02, y + 1.0, y + 1.06, 0xb4b6ba, 'az')
        for i in range(n + 1): x = l.L * i / n; k.bar('lit metal', l.P(x, -0.05, y + 0.08), l.P(x, -0.05, y + 1.0), 0.04, 0.04, STEEL, 'az')
hole_ = box(28.6, C0, 34.9, C0 + 0.01)
deck(ROOM.difference(WELL), GAL, GAL - LOW, [Line((G0, J0), (G1, J0), (0, 1)), Line((G0, J1), (10.0, J1), (0, -1)), Line((29.0, J1), (G1, J1), (0, -1)), Line((10.0, J1), (10.0, C1), (1, 0)), Line((29.0, J1), (29.0, C1), (-1, 0)), Line((G0, J0), (G0, J1), (1, 0)), Line((G1, J0), (G1, J1), (-1, 0))])
deck(box(T0, C0, B1, C1), UP3, 0.35, [Line((T0, C0), (T0, C1), (-1, 0))])
for u in (G0, 10.0, 20.4, 31.2, G1):
    for v in (J0, J1): pier(k, u, v, 0.23, 0.23, FL, UP3 - 0.36 if u > T0 else CL, 'lit render', 0x3a393d, 0.05, 1.7); post(u, v, 0.28, 0.28, GAL)
for u in (13.4, 20.6, 27.8): k.box('lit wood', u - 0.12, u + 0.12, C0, C1, CL - 0.5, CL, 0x201f22, 't')
def spot(u, v, y, power, to=(0, 0)):                          # (a black spotlight on a rail, its eye alight)
    k.box('lit metal', u - 0.09, u + 0.09, v - 0.09, v + 0.09, y, y + 0.32, 0x17171a, 't'); k.box('lamp', u - 0.07, u + 0.07, v - 0.07, v + 0.07, y - 0.015, y, 0xfff0d6, 't'); H.lamps.append((u + to[0], v + to[1], y - 0.25, power))
for v in (6.6, 16.6): k.bar('lit metal', (7, v, CL - 0.55), (28.5, v, CL - 0.55), 0.06, 0.06, 0x17171a)
for u, v, w in ((9.0, 6.6, 7), (13.0, 6.6, 7), (22.5, 6.6, 15), (25.5, 6.6, 15), (11.5, 16.6, 14), (15.0, 16.6, 11), (19.0, 16.6, 11), (23.0, 16.6, 13), (26.8, 16.6, 13)): spot(u, v, CL - 0.88, w)
for u in (12.0, 16.0, 20.0, 24.0, 27.4): spot(u, 19.9, CL - 0.3, 4.5)                                # (on the painting)
for u in (3.2, 37.9):
    for v in (3.2, 11.65, 20.0): spot(u, v, LOW - 0.33, 1.7); spot(u, v, CL - 0.33 if u < 9 else UP3 - 0.68, 1.3)
for u in (8.5, 13.5, 18.5, 23.5): spot(u, 4.3, LOW - 0.33, 1.6); spot(u, 3.2, CL - 0.33, 1.6)
for u, v in ((8.0, 20.2), (32.0, 20.2), (32.0, 3.4), (30.5, 15.2), (33.6, 11.6)): spot(u, v, LOW - 0.33 if not WELL.contains(Point(u, v)) else UP3 - 0.68, 2.0)
for v in (3.6, 11.65, 19.8): spot(35.5, v, CL - 0.33, 2.2)
def violet(l, s0, s1, y=None):                               # (a slot of violet light where a wall meets the gallery over it)
    y = y or LOW - 0.02; l.block(k, 'lamp', s0, s1, 0.12, 0.3, y - 0.05, y, 0x8a4ae0, 'z')
violet(RS, 14.6, 21.6); violet(RN, 6.2, 9.0); violet(RW, *sorted((RW.at(2.0, C0), RW.at(8.0, C0)))); violet(RE, *sorted((RE.at(31.0, C1), RE.at(40.0, C1)))); violet(RN, 1.5, 20.0, CL - 0.02); violet(RW, 3.0, 24.0, CL - 0.02)
def screen(l, s_, y, w=2.2):
    l.block(k, 'lit render', s_ - w / 2 - 0.06, s_ + w / 2 + 0.06, 0, 0.09, y - 0.06, y + w * 0.51 + 0.06, 0x17171a, 'i'); paint(l, s_ - w / 2, s_ + w / 2, y, y + w * 0.51, ART['screen'], 0.11, lit=True)
for l, u, v in ((RW, 5.0, C0), (RN, B1, 9.7)): screen(l, l.at(u, v), FL + 1.2)
for u in (6.0, 12.0, 18.0, 24.0): screen(RW, RW.at(u, C0), GAL + 1.1, 2.6)
for v in (4.0, 19.5): screen(RN, RN.at(B1, v), GAL + 1.1, 2.6)
strip(k, (28.4, -0.9), (34.4, -0.9), TOW_T - 0.72, 0.14, 3.0)
for u in (43.8, 47.4, 51.0, 53.6):
    for v in (12.8, 16.6): k.lathe('lamp', u, v, [(0.0, LC - 0.05), (0.3, LC - 0.04), (0.3, LC - 0.01)], 0xfff0d8, 10); H.lamps.append((u, v, LC - 0.15, 1.5))
for u in (45.0, 51.0, 57.0, 62.5): ring(k, u, 4.6, WC - 0.75, 0.8, up=WC); H.lamps.append((u, 4.6, WC - 0.9, 2.2))
# the stair in its tower
n_ = 18; h_ = (GAL - FL) / n_
for i in range(n_): u = 34.2 - i * 0.32; k.box('lit slabs', u - 0.32, u, -1.95, -0.55, max(FL, FL + h_ * (i - 1)), FL + h_ * (i + 1), 0xd5dbe0, '')
k.bar('lit wood', (34.2, -0.5, FL + 1.05), (34.2 - n_ * 0.32, -0.5, GAL + 1.0), 0.07, 0.07, TIMBER); post(31.3, -1.25, 3.0, 0.75, GAL)
for i in range(0, n_ + 1, 2): u = 34.2 - i * 0.32; k.bar('lit metal', (u, -0.5, FL + h_ * i), (u, -0.5, FL + h_ * i + 1.0), 0.035, 0.035, STEEL, 'az')

# ---------------------------------------------------------------- the animals: fields of distances, round to the eye
ROUND = []
def body(F, n, col, u, v, y, way=0.0, part='lit render', hair=None):
    """A shape (x ahead, y aside, z up) set down at (u, v), its floor at y, looking `way` degrees round from u. col: a colour or f(x, y, z)."""
    V, T = F.mesh(n, 1); V = np.array(V); c, d = math.cos(math.radians(way)), math.sin(math.radians(way)); Q = np.stack([u + V[:, 0] * c - V[:, 1] * d, v + V[:, 0] * d + V[:, 1] * c, y + V[:, 2]], 1)
    for t in T:
        p = Q[t]; m = np.cross(p[1] - p[0], p[2] - p[0]); w = np.linalg.norm(m)
        if w < 1e-9: continue
        a = len(k.f); k.face(part, [tuple(map(float, x)) for x in p], col(*V[t].mean(0)) if callable(col) else col, tuple(map(float, m / w))); ROUND.extend(k.f[a:])
    if hair: fur(Q, T, *hair)
def fur(Q, T, n, long, tones, low=-9.0):
    """Hair over a shape: thin locks, each hanging down along the skin from a place of its own."""
    r = np.random.default_rng(4); A_, B_, C_ = Q[T[:, 0]], Q[T[:, 1]], Q[T[:, 2]]; N_ = np.cross(B_ - A_, C_ - A_); w = np.linalg.norm(N_, axis=1); N_ = N_ / np.maximum(w, 1e-9)[:, None]
    for i in r.choice(len(T), n, p=w / w.sum()):
        a, b = sorted(r.random(2)); m = N_[i]; p = A_[i] * a + B_[i] * (b - a) + C_[i] * (1 - b) + m * 0.025
        if p[2] < low: continue
        g = np.array((0, 0, -1.0)); t = g - (g @ m) * m; q = np.linalg.norm(t); t = t / q if q > 0.25 else np.array((r.random() - 0.5, r.random() - 0.5, -0.4)); t = t + np.cross(m, t) * (r.random() - 0.5) * 0.5; l_ = long * (0.55 + 0.8 * r.random()); s_ = np.cross(m, t); s_ = s_ / max(1e-6, np.linalg.norm(s_)) * (0.014 + 0.058 * l_)
        c = dim(tones[int(r.random() * len(tones))], 0.84 + 0.26 * r.random()); k.face('lit render', [tuple(map(float, x)) for x in (p + s_, p - s_, p + t * l_ * 1.15 + m * 0.035)], c, tuple(map(float, m)))
_light = halls.light
def light(power=1.3):
    """The light as ever, then evened over each animal's corners, so that its skin is round."""
    _light(power); sums = {}
    for f in ROUND:
        for p, c in zip(f.p, f.c): sums.setdefault(tuple(round(q, 3) for q in p), []).append(c)
    for f in ROUND: f.c = [tuple(sum(c[i] for c in g) / len(g) for i in range(3)) for g in (sums[tuple(round(q, 3) for q in p)] for p in f.p)]
halls.light = light
def legs(F, L_, k_=0.08):
    for x, y, r in L_:
        for g in (-1, 1): F.limb([(px, g * py, pz) for px, py, pz in zip(x, y, r[0])], list(r[1]), k_)
EARTH, STRAW = (0x6a4a36, 0x7d5a40, 0x5a3f30, 0x87664a), (0xb79c5c, 0x9d8a4c, 0x7f8344, 0xc7ad70)
def ground(u, v, hu, hv, seed, high=0.42, tufts=70):
    """Brown earth with dry grass on a white base, a low pane of glass before it."""
    r = random.Random(seed); F = Field((-hu - 0.1, -hv - 0.1, -0.3), (hu + 0.1, hv + 0.1, 1.1), 0.12); F.block((0, 0, high / 2 - 0.12), (hu - 0.12, hv - 0.12, high / 2 + 0.1), 0, 0.0, 0.05)
    for i in range(9): q = r.random(); F.egg(((r.random() * 1.6 - 0.8) * hu, (r.random() * 1.4 - 0.7) * hv, high - 0.07), (0.7 + 0.6 * q, 0.5 + 0.3 * q, 0.1 + 0.08 * q), 0.25)
    body(F, 900, lambda x, y, z: dim(EARTH[int(r.random() * 4)], 0.85 + 0.3 * r.random()), u, v, FL); post(u, v, hu, hv, FL + 2.6)
    k.box('lit render', u - hu - 0.03, u + hu + 0.03, v - hv - 0.03, v + hv + 0.03, FL, FL + high - 0.1, 0xeceae5, 'tb')
    for a, b, n in (((u - hu, v - hv), (u + hu, v - hv), (0, -1)), ((u - hu, v + hv), (u + hu, v + hv), (0, 1)), ((u - hu, v - hv), (u - hu, v + hv), (-1, 0)), ((u + hu, v - hv), (u + hu, v + hv), (1, 0))):
        l = Line(a, b, n); l.sheet(k, 'clear', 0, l.L, FL + high - 0.1, FL + high + 0.5, 0x6f8c98, 0.03)
        for x in np.arange(0.3, l.L, 1.25): l.block(k, 'lit metal', x - 0.03, x + 0.03, 0.03, 0.05, FL + high - 0.24, FL + high - 0.18, STEEL, '')
    for i in range(tufts):
        a, b = u + (r.random() * 1.86 - 0.93) * hu, v + (r.random() * 1.86 - 0.93) * hv; big = 0.6 + 0.9 * r.random()
        for j in range(7): t = r.random() * 6.3; c, d = math.cos(t), math.sin(t); h = (0.2 + 0.26 * r.random()) * big; g = (0.05 + 0.14 * r.random()) * big; q = [(a - d * 0.02, b + c * 0.02, FL + high - 0.05), (a + d * 0.02, b - c * 0.02, FL + high - 0.05), (a + c * g, b + d * g, FL + high + h)]; e = dim(STRAW[int(r.random() * 4)], 0.75 + 0.5 * r.random()); k.face('lit render', q, e, (c, d, 0.3)); k.face('lit render', q, e, (-c, -d, 0.3))
    for i in range(6):                                       # (stones)
        q = 0.09 + 0.13 * r.random(); G_ = Field((-0.4, -0.4, -0.2), (0.4, 0.4, 0.4), 0.07); G_.egg((0, 0, 0), (q * 1.3, q, q * 0.8)); body(G_, 40, dim(0x9a8574, 0.8 + 0.4 * r.random()), u + (r.random() * 1.7 - 0.85) * hu, v + (r.random() * 1.7 - 0.85) * hv, FL + high)
def sign(u, v, way, word):
    """A slanting board before an animal with its name."""
    l = Line((u - way[0] * 0.8, v - way[1] * 0.8), (u + way[0] * 0.8, v + way[1] * 0.8), (way[1], -way[0])); board(k, l, 0.8, FL + 0.62, word, 0.2, INK, 0xe9f4fb, 0.0, 0.16, 0.06, 'lit render', w=1.6)
    for x in (0.2, 1.4): l.block(k, 'lit metal', x - 0.025, x + 0.025, 0, 0.05, FL, FL + 0.62, STEEL, 'tb')
HI = 0.42
# the woolly mammoth
MU, MV = 19.4, 11.65; ground(20.4, MV, 4.2, 2.45, 3, tufts=120); y = FL + HI - 0.05
F = Field((-2.4, -1.25, -0.05), (3.9, 1.25, 4.05), 0.075); F.egg((0, 0, 2.05), (1.7, 0.86, 0.95), 0.1); F.egg((0.85, 0, 2.5), (0.85, 0.74, 0.85), 0.25); F.egg((-1.15, 0, 1.95), (0.8, 0.78, 0.85), 0.25); F.egg((0.05, 0, 1.55), (1.55, 0.8, 0.72), 0.12)
F.limb([(1.35, 0, 2.7), (1.95, 0, 2.85)], [0.62, 0.55], 0.2); F.egg((2.05, 0, 2.85), (0.56, 0.52, 0.72), 0.14); F.egg((1.95, 0, 3.45), (0.4, 0.38, 0.42), 0.16); F.limb([(2.45, 0, 2.75), (2.85, 0, 2.05), (2.92, 0, 1.3), (3.05, 0, 0.72), (3.35, 0, 0.5), (3.6, 0, 0.72)], [0.33, 0.25, 0.19, 0.14, 0.11, 0.08], 0.1)
legs(F, [((0.95, 1.05, 1.0), (0.42, 0.45, 0.45), ((1.7, 0.85, 0.12), (0.44, 0.31, 0.32))), ((-1.2, -1.0, -1.15), (0.42, 0.45, 0.45), ((1.6, 0.85, 0.12), (0.44, 0.3, 0.31)))]); F.limb([(-1.85, 0, 2.2), (-2.05, 0, 1.6), (-2.05, 0, 1.15)], [0.12, 0.07, 0.09], 0.06)
for g in (-1, 1): F.egg((1.75, 0.55 * g, 2.95), (0.16, 0.08, 0.3), 0.05)
F.creases(0.022, 15.0, 0.12, lambda P: np.clip((2.9 - P[..., 2]) / 1.2, 0.25, 1)); r2 = random.Random(9)
body(F, 5200, lambda x, y_, z: dim(mixed(0x2c1b12, 0x54341f, min(1, max(0, (z - 1.1) / 2.3))), 0.84 + 0.3 * r2.random()), MU, MV, y, 6, hair=(7000, 0.42, (0x3a2416, 0x4d2f1c, 0x5f3c23, 0x2d1b11, 0x6b4427), FL + HI + 0.35))
for g in (-1, 1):
    F = Field((2.2, -1.25, 1.1), (4.5, 1.25, 3.2), 0.05); F.limb([(2.3, 0.26 * g, 2.35), (2.75, 0.5 * g, 1.8), (3.25, 0.78 * g, 1.5), (3.75, 0.86 * g, 1.6), (4.1, 0.66 * g, 1.98), (4.18, 0.36 * g, 2.45)], [0.14, 0.13, 0.115, 0.095, 0.065, 0.02], 0.03); body(F, 420, lambda x, y_, z: mixed(0xcdb791, 0xf5ecd8, min(1, max(0, x - 2.4))), MU, MV, y, 6)
    F = Field((2.3, -0.7, 2.8), (2.7, 0.7, 3.2), 0.035); F.egg((2.42, 0.4 * g, 2.98), (0.07, 0.06, 0.07)); body(F, 60, 0x1d1614, MU, MV, y, 6)
sign(24.75, 13.5, (0, 1), 'MAMMUT')
# the Irish elk, its antlers wider than a car is long
EU, EV = 8.35, 14.0; ground(9.3, 12.7, 2.7, 2.7, 5, tufts=90); H_ = Line((6.42, 9.9), (6.42, 15.5), (1, 0))
k.box('lit render', 6.22, 6.42, 9.9, 15.5, FL, LOW, NIGHT, 'b'); paint(H_, 0.02, H_.L - 0.02, FL + 0.3, FL + 3.4, ART['steppe'], 0.02); post(6.32, 12.7, 0.1, 2.8, LOW)          # (the painted autumn behind them hangs under the gallery's edge)
F = Field((-0.9, -0.9, -0.2), (0.9, 0.9, 1.7), 0.07); F.block((0, 0, 0.62), (0.42, 0.5, 0.78), 14, 0.0, 0.2); F.egg((0.18, 0.1, 0.25), (0.66, 0.7, 0.42), 0.2); F.egg((-0.1, -0.12, 1.25), (0.38, 0.42, 0.28), 0.15); F.creases(0.03, 7.0, 0.3, lambda P: 1.0); body(F, 900, lambda x, y_, z: dim(mixed(0x7c5a45, 0xb48c6c, min(1, max(0, z / 1.5))), 0.8 + 0.4 * r2.random()), 9.9, 12.85, y)
F = Field((-1.6, -0.6, -0.05), (1.9, 0.6, 2.75), 0.055); F.egg((0, 0, 1.45), (1.05, 0.4, 0.45), 0.08); F.egg((0.65, 0, 1.6), (0.5, 0.36, 0.5), 0.15); F.egg((-0.75, 0, 1.45), (0.5, 0.38, 0.44), 0.15)
F.limb([(0.9, 0, 1.75), (1.2, 0, 2.15), (1.35, 0, 2.38)], [0.33, 0.22, 0.17], 0.12); F.limb([(1.35, 0, 2.4), (1.75, 0, 2.2)], [0.17, 0.09], 0.05); legs(F, [((0.7, 0.75, 0.72, 0.76), (0.2, 0.21, 0.2, 0.2), ((1.35, 0.8, 0.4, 0.05), (0.2, 0.1, 0.07, 0.08))), ((-0.85, -0.75, -0.95, -0.88), (0.2, 0.22, 0.2, 0.2), ((1.35, 0.85, 0.5, 0.05), (0.24, 0.12, 0.07, 0.08)))], 0.05)
for g in (-1, 1): F.limb([(1.22, 0.14 * g, 2.45), (1.1, 0.36 * g, 2.5)], [0.07, 0.03], 0.03)
body(F, 2100, lambda x, y_, z: dim(mixed(0x4d3221, 0x8a6039, min(1, max(0, (z - 0.4) / 1.6))), 0.88 + 0.24 * r2.random()), EU, EV, y, -14, hair=(1100, 0.16, (0x6d4a2e, 0x8a6039, 0x4a3020), FL + 1.5))
for g in (-1, 1):
    F = Field((0.5, -1.85, 2.4), (2.1, 1.85, 3.75), 0.05); P_ = lambda x, a, z: (x, a * g, z); F.limb([P_(1.3, 0.08, 2.5), P_(1.2, 0.35, 2.75), P_(1.15, 0.7, 2.85)], [0.06, 0.06, 0.09], 0.03); F.egg(P_(1.12, 1.05, 3.0), (0.3, 0.45, 0.09), 0.08, 0)
    for a, b in (((1.35, 0.5, 2.8), (1.75, 0.55, 3.0)), ((1.35, 0.85, 2.98), (1.75, 1.0, 3.3)), ((1.3, 1.15, 3.05), (1.6, 1.4, 3.5)), ((1.15, 1.4, 3.05), (1.2, 1.78, 3.55)), ((0.95, 1.25, 3.02), (0.72, 1.6, 3.45)), ((0.9, 0.9, 2.98), (0.62, 1.1, 3.35))): F.limb([P_(*a), P_(*b)], [0.07, 0.02], 0.05)
    body(F, 700, 0xb0854f, EU, EV, y, -14)
sign(12.35, 14.4, (0, 1), 'HIIDHIRV')
# the cave lion beside it, a boulder between them
LU, LV = 9.75, 11.3; ly = y
F = Field((-1.5, -0.5, -0.05), (1.7, 0.5, 1.6), 0.045); F.egg((0, 0, 0.92), (0.85, 0.26, 0.29), 0.06); F.egg((0.6, 0, 1.0), (0.36, 0.27, 0.36), 0.12); F.egg((-0.65, 0, 0.95), (0.36, 0.26, 0.32), 0.12); F.limb([(0.85, 0, 1.1), (1.15, 0, 1.24)], [0.24, 0.2], 0.1); F.egg((1.25, 0, 1.26), (0.2, 0.19, 0.2), 0.06); F.egg((1.43, 0, 1.18), (0.14, 0.12, 0.11), 0.05)
legs(F, [((0.6, 0.58, 0.72), (0.17, 0.18, 0.18), ((0.85, 0.45, 0.08), (0.17, 0.1, 0.09))), ((-0.75, -0.6, -0.85, -0.72), (0.17, 0.18, 0.18, 0.18), ((0.85, 0.55, 0.32, 0.08), (0.19, 0.12, 0.08, 0.09)))], 0.05); F.limb([(-0.95, 0, 1.0), (-1.2, 0.05, 0.75), (-1.35, 0.1, 0.4)], [0.07, 0.05, 0.06], 0.04)
for g in (-1, 1): F.egg((1.18, 0.15 * g, 1.45), (0.05, 0.06, 0.07), 0.03)
body(F, 1900, lambda x, y_, z: dim(mixed(0x9c5f2c, 0xc98a4a, min(1, max(0, (z - 0.3) / 0.8))), 0.92 + 0.16 * r2.random()), LU, LV, ly, 72, hair=(2300, 0.13, (0xb8763a, 0xcf9250, 0x9a5c2a, 0xdda866), FL + 0.8)); sign(12.35, 11.0, (0, 1), 'KOOPALÕVI')
# the great leaning board that bids one welcome, before the lobby
W_ = lambda a, b: (31.5 - 0.75 * b, MV + 2.5 - 5.0 * a, FL + 0.02 + 2.68 * b); lay(W_, ART['card'], 5.0, 2.75, k, 1.4, out=(1, 0, 0.28)); q_ = [W_(1, 0), W_(0, 0), W_(0, 1), W_(1, 1)]; k.face('lit render', [(a - 0.14, b, c) for a, b, c in q_], 0xe3e2de, (-1, 0, -0.28))
for a in (0, 1): p_, r_ = W_(a, 0), W_(a, 1); k.face('lit render', [p_, r_, (r_[0] - 0.14, *r_[1:]), (p_[0] - 0.14, *p_[1:])], 0xe3e2de, (0, 1 - 2 * a, 0))
p_, r_ = W_(0, 1), W_(1, 1); k.face('lit render', [p_, r_, (r_[0] - 0.14, *r_[1:]), (p_[0] - 0.14, *p_[1:])], 0xe3e2de, (0, 0, 1)); k.bar('lit metal', (29.9, MV - 1.4, FL), (30.9, MV - 1.4, FL + 2.0), 0.07, 0.07, STEEL); k.bar('lit metal', (29.9, MV + 1.4, FL), (30.9, MV + 1.4, FL + 2.0), 0.07, 0.07, STEEL); post(30.7, MV, 0.95, 2.55, FL + 2.7); H.lamps.append((33.3, MV, LOW + 1.2, 5.0))
# the polar bear Franz, looking down from the third floor
F = Field((-1.5, -0.65, -0.05), (1.8, 0.65, 1.75), 0.05); F.egg((0, 0, 1.0), (0.95, 0.45, 0.45), 0.08); F.egg((-0.6, 0, 1.05), (0.5, 0.46, 0.48), 0.15); F.egg((0.55, 0, 1.0), (0.45, 0.4, 0.42), 0.15); F.limb([(0.85, 0, 1.1), (1.25, 0, 1.12)], [0.32, 0.22], 0.12); F.egg((1.32, 0, 1.13), (0.2, 0.18, 0.18), 0.06); F.limb([(1.42, 0, 1.1), (1.65, 0, 1.04)], [0.12, 0.08], 0.04)
legs(F, [((0.6, 0.65, 0.75), (0.25, 0.27, 0.27), ((0.85, 0.45, 0.09), (0.24, 0.17, 0.14))), ((-0.7, -0.62, -0.6), (0.26, 0.28, 0.28), ((0.9, 0.45, 0.09), (0.28, 0.18, 0.14)))], 0.06)
for g in (-1, 1): F.egg((1.22, 0.16 * g, 1.31), (0.04, 0.06, 0.06), 0.02)
body(F, 1500, lambda x, y_, z: 0x2a2624 if x > 1.66 else dim(0xf6f0e2, 0.95 + 0.08 * r2.random()), 31.2, MV, UP3 + 0.3, 180); k.box('lit render', 29.35, 33.3, MV - 1.9, MV + 1.9, UP3, UP3 + 0.3, 0xe6e8e6, 'b')
lay(lambda a, b: (33.3 - 3.95 * b, MV + 1.9 - 3.8 * a, UP3 + 0.31), ART['world'], 3.8, 3.95, k, out=(0, 0, 1)); BK = Line((33.3, MV - 1.9), (33.3, MV + 1.9), (-1, 0)); BK.block(k, 'lit render', 0, BK.L, -0.12, 0.0, UP3, UP3 + 2.35, 0x2b2b30, 'b'); paint(BK, 0.03, BK.L - 0.03, UP3 + 0.32, UP3 + 2.3, ART['arctic'], 0.02); H.lamps.append((31.2, MV + 1.2, UP3 + 2.2, 2.2)); H.lamps.append((31.2, MV - 1.2, UP3 + 2.2, 2.2))
for a, b, n in (((29.35, MV - 1.9), (29.35, MV + 1.9), (-1, 0)), ((29.35, MV - 1.9), (33.3, MV - 1.9), (0, -1)), ((29.35, MV + 1.9), (33.3, MV + 1.9), (0, 1))): l = Line(a, b, n); l.sheet(k, 'clear', 0, l.L, UP3 + 0.3, UP3 + 2.3, 0x7f9a92, 0.0); l.block(k, 'lit metal', 0, l.L, -0.03, 0.03, UP3 + 2.3, UP3 + 2.35, 0x2b2b30, '')
F = Field((-0.35, -0.35, -0.05), (0.4, 0.35, 1.15), 0.035); F.egg((0, 0, 0.48), (0.2, 0.22, 0.45), 0.05); F.egg((0.03, 0, 0.95), (0.12, 0.11, 0.13), 0.06); F.limb([(0.12, 0, 0.95), (0.28, 0, 0.93)], [0.04, 0.015], 0.02); [F.limb([(-0.02, 0.2 * g, 0.75), (-0.06, 0.26 * g, 0.35)], [0.05, 0.03], 0.02) for g in (-1, 1)]; [F.egg((0.08, 0.1 * g, 0.03), (0.13, 0.07, 0.04), 0.02) for g in (-1, 1)]      # (and a penguin beside him, from the other end of the world)
body(F, 420, lambda x, y_, z: 0xeeeae0 if x > 0.06 and z < 0.82 and abs(y_) < 0.15 else 0xd9a040 if z < 0.07 or x > 0.17 else 0x232327, 29.95, MV - 1.25, UP3 + 0.3, 160)
l = Line((T0, C0), (T0, C1), (-1, 0)); letters(k, l, l.at(T0, MV), UP3 - 0.27, 'JÄÄKARU FRANZ', 0.2, LIGHT, 0.01, 'lit render')
for a, b, n in ((14.3, 20.1, 'strokes'), (20.1, 25.9, 'beasts')): a_, b_ = sorted((RW.at(a, C0), RW.at(b, C0))); paint(RW, a_, b_, FL + 0.1, LOW - 0.1, ART[n], 0.03, 1.95 if n == 'strokes' else 2.9, 1.95 if n == 'strokes' else 3.0)       # (the children's corner: white boards)
# along the walls: the cave to crawl into, a tent of hides on mammoth bones, blocks of ice to touch
F = Field((-3.0, -1.25, -0.1), (3.0, 1.35, 3.1), 0.11); F.egg((-0.4, -0.2, 0.9), (2.4, 1.15, 1.9), 0.1); F.egg((1.7, -0.3, 0.6), (1.1, 1.0, 1.35), 0.3); F.egg((-1.9, -0.2, 0.5), (0.9, 1.0, 1.1), 0.3); F.block((0, 0, -0.6), (3.2, 1.6, 0.55), 0, 0.03, 0.02, True); F.egg((-0.3, 0.6, 0.55), (1.0, 1.35, 1.15), 0.12, less=True); F.block((0, -1.9, 1.5), (3.2, 0.75, 2.0), 0, 0.03, 0.02, True)
body(F, 1700, lambda x, y_, z: dim(mixed(0x6d655f, 0x9a9087, min(1, max(0, z / 2.4))), 0.86 + 0.26 * r2.random()), 11.2, C0 + 1.15, FL); post(11.2, C0 + 1.05, 2.9, 1.1, FL + 2.4); H.lamps.append((10.9, C0 + 1.1, FL + 1.5, 1.6)); letters(k, RW, RW.at(11.2, C0), FL + 2.95, 'JÄÄAJA KOOBAS', 0.3, LIGHT, 0.03, 'lit render')
TU, TV = 17.2, C0 + 1.35; HIDE = (0xb08a63, 0x9a7450, 0xc7a57a, 0x8a6546)
for i in range(11):
    a, b = 0.95 + i * 5.55 / 11, 0.95 + (i + 1) * 5.55 / 11; a += math.pi / 2 - 0.47; b += math.pi / 2 - 0.47; q = lambda t, r_, z: (TU + r_ * math.cos(t), TV + r_ * 0.92 * math.sin(t), FL + z)
    for (r0, z0), (r1, z1) in zip(((1.35, 0), (1.25, 0.9), (0.85, 1.7)), ((1.25, 0.9), (0.85, 1.7), (0.22, 2.35))): c = r2.choice(HIDE); m = (a + b) / 2; Q_ = [q(a, r0, z0), q(b, r0, z0), q(b, r1, z1), q(a, r1, z1)]; k.face('lit render', Q_, c, (math.cos(m), math.sin(m), 0.4)); k.face('lit render', Q_, dim(c, 0.6), (-math.cos(m), -math.sin(m), -0.4))
for g in (-1, 1):
    F = Field((-0.2, -0.2, -0.05), (1.3, 0.2, 2.3), 0.045); F.limb([(0.95, 0, 0), (1.1, 0, 0.7), (0.85, 0, 1.4), (0.4, 0, 1.85), (0.0, 0, 2.0)], [0.12, 0.11, 0.09, 0.06, 0.03], 0.03); body(F, 260, 0xf0e4cc, TU, TV + 1.12, FL, 0 if g > 0 else 180)
post(TU, TV, 1.35, 1.35, FL + 2.2); letters(k, RW, RW.at(TU, C0), FL + 2.95, 'KÜTTIDE KODA', 0.3, INK, 0.03, 'lit render')
for i in range(5):
    for j in range(2 + (i % 3 > 0)):
        a = 20.9 + i * 0.86; w = 0.78 - 0.05 * j; k.box('lit render', a + 0.03 * j, a + 0.03 * j + w, C0 + 0.05, C0 + 0.85 - 0.12 * j, FL + 0.55 * j, FL + 0.55 * j + 0.52, (0xbfe3f2, 0xa5d3ea, 0xd6eff8, 0x93c6e2)[(i + 2 * j) % 4], 'b')
        k.box('lamp', a + 0.06, a + w - 0.06, C0 + 0.86 - 0.12 * j, C0 + 0.87 - 0.12 * j, FL + 0.55 * j + 0.47, FL + 0.55 * j + 0.5, 0xc9ecfa, 'b')
post(23.05, C0 + 0.45, 2.15, 0.45, FL + 1.8); H.lamps.append((23, C0 + 1.3, FL + 1.9, 1.4)); letters(k, RW, RW.at(23.0, C0), FL + 2.95, 'PUUDUTA JÄÄD', 0.3, INK, 0.03, 'lit render')
# the long wall: the ages of ice one after another, each a folded land under its own sky, a case of finds under it
AGES = ((7.2, 'MANDRIJÄÄ', 'world'), (32.4, 'TUNDRA', 'steppe'), (37.4, 'SAADJÄRV', 'storm'))
for i, (u, w, n) in enumerate(AGES):
    m = RE.at(u, C1); x, y_, a, b = ART[n]; RE.block(k, 'lit render', m - 2.0, m + 2.0, 0, 0.06, FL + 1.05, FL + 2.95, 0x1b1b1e, 'i'); paint(RE, m - 1.92, m + 1.92, FL + 1.13, FL + 2.87, (x, y_ + b * 0.12, a, b * 0.86), 0.08); letters(k, RE, m, FL + 3.12, w, 0.24, LIGHT, 0.03, 'lit render')
    RE.block(k, 'lit render', m - 1.5, m + 1.5, 0.05, 0.6, FL, FL + 0.7, 0xe3e1dc, 'ib'); RE.block(k, 'clear', m - 1.5, m + 1.5, 0.05, 0.6, FL + 0.7, FL + 0.98, 0x6f8c98, 'ib'); post(*RE.p(m, 0.3), 1.55, 0.35, FL + 1.6); H.lamps.append((*RE.p(m, 1.1), FL + 3.0, 1.2))
    for j in range(5): x, z = m - 1.2 + j * 0.6, 0.07 + 0.09 * r2.random(); k.lathe('lit render', *RE.p(x, 0.33), [(z * 0.9, FL + 0.7), (z, FL + 0.7 + z * 0.7), (0.0, FL + 0.7 + z * 1.5)], (0xd9c7a4, 0x9d9a97, 0xb98d5c, 0xe9dfc8, 0x8a6f62)[j], 7, cap=False)
# round stones the ice carried here, and the house's name over the way in from the lobby
for v, r_ in ((14.4, 0.62), (16.0, 0.48), (17.3, 0.7), (19.0, 0.5)): F = Field((-1, -1, -0.1), (1, 1, 1.2), 0.1); F.egg((0, 0, r_ * 0.55), (r_, r_ * 0.85, r_ * 0.7)); body(F, 150, dim((0xb98d80, 0x9d9a97, 0xc2a596, 0x8e8f92)[int(v) % 4], 1.05), B0 + 0.85, v, FL, v * 40); post(B0 + 0.85, v, r_ * 0.8, r_ * 0.8, FL + 1.0)
letters(k, RS, RS.at(B0, 16.7), FL + 2.2, 'RÄNDKIVID', 0.34, LIGHT, 0.03, 'lit render'); letters(k, RS, RS.at(B0, 16.7), FL + 2.8, 'JÄÄAEG', 0.62, 0x5c8fb4, 0.03, 'lit render'); letters(k, RN, RN.at(B1, 10.15), FL + 2.3, 'JÄÄAJA', 0.62, 0x5c8fb4, 0.03, 'lit render'); letters(k, RN, RN.at(B1, 10.15), FL + 1.35, 'KESKUS', 0.62, 0x5c8fb4, 0.03, 'lit render')
for v in (9.0, 11.3): bench(k, B1 - 0.6, v, (0, 1), 1.9, TIMBER)
for u, v in ((9, 2.6), (15, 2.6), (23, 21.2), (15, 21.2)): table(k, u, v, (1, 0), 1.8, 0.8, 0xeef1f3, 0.9, GAL)
# the lobby: tickets, the shop's shelves
with level(FL, LC, FL + 3.4):
    l = Line((53.3, 11.9), (53.3, 17.4), (-1, 0)); counter(k, l, 0, l.L, 0x7fa9c4, WHITE, h=1.05, solid=True); m = LN.at(54.9, 14.6); board(k, LN, m, FL + 2.5, 'PILETID', 0.36, INK, 0xe9f4fb, 0.03, 0.4, 0.08, 'lit render'); folded(k, LN, rect(m - 2.4, m + 2.4, FL + 1.1, FL + 2.3), 7, 3, CLOTH_, 'lit render', 0.05, 91, 0.05)
    for a in (0.8, 3.6): l.block(k, 'lit render', a, a + 0.5, -0.1, -0.05, FL + 1.15, FL + 1.5, 0x2c2e36, '')
    shelf(k, LW, LW.at(42.0, 10.9) if LW.at(42.0, 10.9) < LW.at(45.4, 10.9) else LW.at(45.4, 10.9), max(LW.at(42.0, 10.9), LW.at(45.4, 10.9)), 'toys', rows=5); post(43.7, 11.1, 1.75, 0.35, FL + 2.4); letters(k, LW, LW.at(43.7, 10.9), FL + 2.75, 'POOD', 0.34, INK, 0.03, 'lit render')
    stack(k, 43.6, 18.2, (1, 0), 1.9, 0.8, 'books'); post(43.6, 18.2, 1.0, 0.45, FL + 1.2); plant(k, 47.2, 18.5, 1.3)
# the wing: coffee by the lake, a house of snow for children
with level(FL, WC, FL + 3.4):
    a, b = sorted((KE.at(51.6, 10.1), KE.at(55.2, 10.1))); l = Line(KE.p(a, 1.3), KE.p(b, 1.3), KE.n); counter(k, l, 0, l.L, 0x8a6f55, WHITE, h=1.05, solid=True); shelf(k, KE, a, b, 'food', 0.35, 4); post(*KE.p((a + b) / 2, 0.2), (b - a) / 2, 0.3, FL + 2.0); board(k, KE, (a + b) / 2, FL + 2.75, 'KOHVIK', 0.36, 0x8a6f55, 0xfff6e8, 0.05, 0.4, 0.08, 'lit render')
    for u in (43.6, 46.6, 49.6, 52.6, 55.6, 58.6): cafe(k, u, -0.7, (0x7fa9c4, 0xb48ccc, 0xd8a35c)[int(u) % 3], 3)
    for v in (0.4, 9.2): cafe(k, 64.2, v, 0x7fa9c4, 3)
    IU, IV, IR = 62.4, 4.9, 1.75
    for j in range(6):                                       # (blocks of snow laid round, a low way in to the south)
        t0, t1 = j * math.pi / 13, (j + 1) * math.pi / 13; n_ = max(5, round(15 * math.cos(t0)))
        for i in range(n_):
            a, b = 2 * math.pi * (i + 0.5 * (j % 2)) / n_, 2 * math.pi * (i + 1 + 0.5 * (j % 2)) / n_; m = (a + b) / 2
            if j < 2 and abs(math.remainder(m - math.pi, 2 * math.pi)) < 0.42: continue
            p = lambda t, e, r_=IR: (IU + r_ * math.cos(t) * math.cos(e), IV + r_ * math.sin(t) * math.cos(e), FL + r_ * 1.05 * math.sin(e)); k.face('lit render', [p(a, t0), p(b, t0), p(b, t1), p(a, t1)], dim((0xf4f9fc, 0xe3eff6, 0xd4e6f1)[(i + j) % 3], 1), (math.cos(m), math.sin(m), math.tan(t0) + 0.1)); k.face('lit render', [p(a, t0, IR - 0.12), p(b, t0, IR - 0.12), p(b, t1, IR - 0.12), p(a, t1, IR - 0.12)], 0xc3dbe8, (-math.cos(m), -math.sin(m), -0.2))
    post(IU, IV, 1.5, 1.5, FL + 1.8); plant(k, 42.4, 9.3, 1.5); plant(k, 59.9, 9.4, 1.4)
finish(ground=21.2)
