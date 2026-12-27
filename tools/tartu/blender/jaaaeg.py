"""The Ice Age Centre in Äksi (Jääaja Keskus, Saadjärve 20), open to drive through (halls.py): in by the glass doors under the canopy, by the side door at the
corner, by the goods' door in the south end or from the square by the lake; round the mammoth under the gallery, through the café and out again (Martin,
27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if
possible floor plan").
Known: the outline, heights, doors, banners and roofs (the Land Board's laser flight and slanted air photographs, street pictures; src/world/jaaaeg.js has built
the outside by them since November); what is shown inside (jaaaeg.ee: a woolly mammoth in its landscape, an Irish elk, a cave lion, a cave to play in, ice to
touch, the polar bear Franz on the third floor). Guessed, for no plan was found: where each of them stands, the well through the floors, the desk, the shop and
the café, how wide the doors are; ramps lie where steps and the goods' dock are.
u: along the hall from its south end; v: across it, to the car park. What stands round the house is still src/world/jaaaeg.js.
Run: /tmp/bv/bin/python tools/tartu/blender/jaaaeg.py"""
import sys

import halls
from inside import *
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
B0, B1, C0, C1 = 0.4, 40.8, 0.4, 22.9; ROOM, LOB, CAFE, TOWER = box(B0, C0, B1, C1), box(41.6, 10.9, 54.9, 19.0), box(41.6, -2.0, 65.5, 10.1), box(26.8, -2.0, 35.0, 0.4)
G0, G1, J0, J1, T0 = 6.2, 35.0, 5.9, 17.4, 29.0; WELL = box(G0, J0, G1, J1)                     # (the well through the floors; T0: where the third floor's edge is)
ICEF = lambda i, j: (0xc9d2da, 0xbcc7d1, 0xd3dae0)[(i * 2 + j * 3 + (i * j) % 3) % 3]; TIMBER = 0xc9a77c
hall(ROOM, 'lit slabs', ICEF, 0xdfe5ea, size=1.45, cy=CL); H.halls[-1]['cy'] = CL; hall(TOWER, 'lit slabs', 0xbcc7d1, WHITE, size=1.4, cy=TOW_T - 0.7)
with level(FL, LC, FL + 3.4): hall(LOB, 'lit slabs', ICEF, WHITE, size=1.45)
with level(FL, WC, FL + 3.4): hall(CAFE, 'lit boards', TIMBER, WHITE, size=1.8)
JOIN = {'lobby': (box(40.8, 13.0, 41.6, 18.0), 15.5), 'cafe': (box(40.8, 2.3, 41.6, 7.3), 4.8), 'between': (box(45.9, 10.1, 50.9, 10.9), 48.4)}; PH = FL + 3.2
for p, _ in JOIN.values(): hall(p, 'lit slabs', 0xaeb9c4, WHITE, size=1.3, cy=PH)
for n, p in (('the glass doors', box(MAIN - 1.9, 19.0, MAIN + 1.9, 19.4)), ('the square', box(SQ - 1.7, 10.1, SQ + 1.7, 10.5)), ('the side door', box(SIDE - 1.65, 22.9, SIDE + 1.65, D)), ('the goods door', box(0, GOODS - 1.9, 0.4, GOODS + 1.9))): hall(p, 'lit slabs', 0xaeb9c4, WHITE, size=1.3, cy=DR[n]['head'])
H.base = [([(0, 0), (L, 0), (L, D), (0, D)], FL, CL), (list(TP.exterior.coords)[:-1], FL, CL - 1.4), (list(EP.exterior.coords)[:-1], FL, LC), (list(WP.exterior.coords)[:-1], FL, WC)]
WALL_, BAND_ = 0xe6ebef, 0x5c7690
def snow(s_, y, c):                                          # (the painted land over the gallery: ice mountains under an evening sky)
    r_ = 28.9 + 1.5 * math.sin(s_ * 0.31 + 0.7) + 0.8 * math.sin(s_ * 0.83); return dim(mixed(0xf0d9d6, 0xb9cbe6, min(1, max(0, (y - r_) / 3.2))), 0.97 + 0.06 * c) if y > r_ else (0x9cc8e0, 0xbcdcec, 0xe4f2f8, 0x86b4d3, 0xd2e8f3)[int(c * 5)]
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
room(RS, LOW, [((B0, GOODS), 3.8, DR['the goods door']['head'])]); room(RN, LOW, [((B1, 15.5), 5.0, PH), ((B1, 4.8), 5.0, PH)]); room(RE, LOW, [((SIDE, C1), 3.3, DR['the side door']['head'])]); room(RW, LOW, [((30.9, C0), 8.2, LOW - 0.3)], thick=0.02)
for i, l in enumerate((RS, RN, RW, RE)): folded(k, l, rect(0, l.L, GAL, CL), max(6, round(l.L / 2.6)), 5, snow, 'lit render', 0, 50 + i, 0.1)
LS, LN, LW, LE = Line((41.6, 10.9), (41.6, 19.0), (1, 0)), Line((54.9, 10.9), (54.9, 19.0), (-1, 0)), Line((41.6, 10.9), (54.9, 10.9), (0, 1)), Line((41.6, 19.0), (54.9, 19.0), (0, -1))
room(LS, LC, [((41.6, 15.5), 5.0, PH)]); room(LN, LC); room(LW, LC, [((48.4, 10.9), 5.0, PH)])
ga, gb = sorted((LE.at(47.75, 19), LE.at(54.9, 19))); oi = LE.at(44.5, 19); oq = [(oi + 0.95 * math.cos(t), Y + 1.85 + 0.63 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]; edge(k, LE, oq, -0.3, 0, 'lit render', WHITE, foot=True)
gone = unary_union([rect(ga, gb, FL - 1, GT - 0.04), Polygon(oq)]); plate(k, LE, rect(0, LE.L, FL + 0.01, FL + 0.3).difference(gone), 'lit render', BAND_, 1.8); plate(k, LE, rect(0, LE.L, FL + 0.3, LC - 0.01).difference(gone), 'lit render', WALL_, 1.8); both(LE.p(0), LE.p(ga if ga > 1 else gb), LE.n, TOP) if False else None
tiles(k, 'lit slabs', box(47.75, 19.0, 54.9, 19.4).difference(box(MAIN - 1.9, 18, MAIN + 1.9, 20)), FL, 1.3, 0xaeb9c4, 1); tiles(k, 'lit render', box(47.75, 19.0, 54.9, 19.4).difference(box(MAIN - 1.9, 18, MAIN + 1.9, 20)), GT - 0.04, 1.3, WHITE, -1); both((41.6, 19.0), (47.75, 19.0), (0, -1), TOP)
KS, KN, KW, KE = Line((41.6, -2.0), (41.6, 10.1), (1, 0)), Line((65.5, -2.0), (65.5, 10.1), (-1, 0)), Line((41.6, -2.0), (65.5, -2.0), (0, 1)), Line((41.6, 10.1), (65.5, 10.1), (0, -1)); span = lambda l, p, q: (*sorted((l.at(*p), l.at(*q))), W0, W1_)
WARM_ = 0xefe6da; room(KS, WC, [((41.6, 4.8), 5.0, PH)], (), None, WARM_, 0x8a6f55); room(KN, WC, (), [span(KN, (65.5, 2.6), (65.5, 9.7))], None, WARM_, 0x8a6f55); room(KW, WC, (), [span(KW, (42.3, -2), (64.9, -2))], None, WARM_, 0x8a6f55)
room(KE, WC, [((48.4, 10.1), 5.0, PH), ((SQ, 10.1), 3.4, DR['the square']['head'])], [span(KE, (60.6, 10.1), (64.9, 10.1))], None, WARM_, 0x8a6f55)
for l, y1 in ((Line((26.8, -2.0), (26.8, C0), (1, 0)), TOW_T - 0.7), (Line((35.0, -2.0), (35.0, C0), (-1, 0)), TOW_T - 0.7), (Line((26.8, -2.0), (35.0, -2.0), (0, 1)), TOW_T - 0.7)): plate(k, l, rect(0, l.L, FL, y1), 'lit render', 0xb9cad8, 1.9); both(l.p(0), l.p(l.L), l.n, TOP)

# the upper floors: the gallery round the well, the third floor over its north end; glass rails with a wooden top
def deck(poly, y, thick, edges):
    tiles(k, 'lit render', poly, y - thick, 1.6, 0xeef1f3, -1); tiles(k, 'lit boards', poly, y, 2.2, 0xb79b78, 1); H.under.append((poly, y - thick))
    for l in edges:
        n = max(1, round(l.L / 1.6))
        for i in range(n): l.sheet(k, 'lit render', l.L * i / n, l.L * (i + 1) / n, y - thick, y + 0.1, 0xf2f4f5, 0.0)
        l.sheet(k, 'clear', 0, l.L, y + 0.12, y + 1.0, 0x6f8c98, -0.05); l.block(k, 'lit wood', 0, l.L, -0.1, 0.0, y + 1.0, y + 1.07, TIMBER, 'az')
        for i in range(n + 1): x = l.L * i / n; k.bar('lit metal', l.P(x, -0.05, y + 0.08), l.P(x, -0.05, y + 1.0), 0.04, 0.04, STEEL, 'az')
hole_ = box(28.6, C0, 34.9, C0 + 0.01)
deck(ROOM.difference(WELL), GAL, GAL - LOW, [Line((G0, J0), (G1, J0), (0, 1)), Line((G0, J1), (G1, J1), (0, -1)), Line((G0, J0), (G0, J1), (1, 0)), Line((G1, J0), (G1, J1), (-1, 0))])
deck(box(T0, C0, B1, C1), UP3, 0.35, [Line((T0, C0), (T0, C1), (-1, 0))])
for u in (G0, 10.0, 20.4, 31.2, G1):
    for v in (J0, J1): pier(k, u, v, 0.23, 0.23, FL, UP3 - 0.36 if u > T0 else CL, 'lit render', 0xeef1f3, 0.05, 1.7); post(u, v, 0.28, 0.28, GAL)
for u in (13.4, 20.6, 27.8): k.box('lit wood', u - 0.12, u + 0.12, C0, C1, CL - 0.5, CL, 0xa98660, 't')
for u in (4.0, 9.8, 17.0, 24.2):
    for v in (4.0, 11.65, 19.3):
        k.box('lamp', u - 0.6, u + 0.6, v - 0.45, v + 0.45, CL - 0.04, CL - 0.02, 0xdfeaf6, 't'); H.lamps.append((u, v, CL - 0.3, 9.0))
for a, b in (((B0 + 2.6, 1.6), (B0 + 2.6, 21.6)), ((37.9, 1.6), (37.9, 21.6)), ((7, 3.6), (25.5, 3.6)), ((7, 20.0), (34, 20.0))): strip(k, a, b, LOW - 0.01, 0.12, 1.15, 0xf2f3f4)
for v in (3.6, 11.65, 19.8): strip(k, (30.5, v), (39.5, v), UP3 - 0.36, 0.12, 1.4, 0xf2f3f4)
strip(k, (28.4, -0.9), (34.4, -0.9), TOW_T - 0.72, 0.14, 3.0)
for u in (43.8, 47.4, 51.0, 53.6):
    for v in (12.8, 16.6): k.lathe('lamp', u, v, [(0.0, LC - 0.05), (0.3, LC - 0.04), (0.3, LC - 0.01)], 0xfff0d8, 10); H.lamps.append((u, v, LC - 0.15, 2.4))
for u in (45.0, 51.0, 57.0, 62.5): ring(k, u, 4.6, WC - 0.75, 0.8, up=WC); H.lamps.append((u, 4.6, WC - 0.9, 3.4))
# the stair in its tower
n_ = 18; h_ = (GAL - FL) / n_
for i in range(n_): u = 34.2 - i * 0.32; k.box('lit slabs', u - 0.32, u, -1.95, -0.55, max(FL, FL + h_ * (i - 1)), FL + h_ * (i + 1), 0xd5dbe0, '')
k.bar('lit wood', (34.2, -0.5, FL + 1.05), (34.2 - n_ * 0.32, -0.5, GAL + 1.0), 0.07, 0.07, TIMBER); post(31.3, -1.25, 3.0, 0.75, GAL)
for i in range(0, n_ + 1, 2): u = 34.2 - i * 0.32; k.bar('lit metal', (u, -0.5, FL + h_ * i), (u, -0.5, FL + h_ * i + 1.0), 0.035, 0.035, STEEL, 'az')

# ---------------------------------------------------------------- the animals: fields of distances, round to the eye
ROUND = []
def body(F, n, col, u, v, y, way=0.0, part='lit render'):
    """A shape (x ahead, y aside, z up) set down at (u, v), its floor at y, looking `way` degrees round from u. col: a colour or f(x, y, z)."""
    V, T = F.mesh(n, 1); V = np.array(V); c, d = math.cos(math.radians(way)), math.sin(math.radians(way)); Q = np.stack([u + V[:, 0] * c - V[:, 1] * d, v + V[:, 0] * d + V[:, 1] * c, y + V[:, 2]], 1)
    for t in T:
        p = Q[t]; m = np.cross(p[1] - p[0], p[2] - p[0]); w = np.linalg.norm(m)
        if w < 1e-9: continue
        a = len(k.f); k.face(part, [tuple(map(float, x)) for x in p], col(*V[t].mean(0)) if callable(col) else col, tuple(map(float, m / w))); ROUND.extend(k.f[a:])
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
def ground(u, v, hu, hv, col, seed, high=0.42):
    """A low hill of tundra under an animal."""
    r = random.Random(seed); F = Field((-hu - 0.3, -hv - 0.3, -0.3), (hu + 0.3, hv + 0.3, 1.1), 0.13); F.block((0, 0, high / 2 - 0.12), (hu - 0.15, hv - 0.15, high / 2 + 0.12), 0, 0.0, 0.14)
    for i in range(7): q = r.random(); F.egg(((r.random() * 1.7 - 0.85) * hu, (r.random() * 1.5 - 0.75) * hv, high - 0.05), (0.7 + 0.6 * q, 0.5 + 0.3 * q, 0.1 + 0.08 * q), 0.25)
    body(F, 620, lambda x, y, z: mixed(col, (0xf4f7f9, 0x9aa077, 0xc9b98e)[int(r.random() * 3)], 0.25 + 0.4 * r.random()) if z > high - 0.1 else dim(0x8b8a88, 0.85 + 0.3 * r.random()), u, v, FL); post(u, v, hu, hv, FL + 2.6)
    for i in range(24):                                      # (tufts of dry grass)
        a, b = u + (r.random() * 1.8 - 0.9) * hu, v + (r.random() * 1.8 - 0.9) * hv
        for j in range(6): t = r.random() * 6.3; c, d = math.cos(t), math.sin(t); h = 0.22 + 0.24 * r.random(); g = 0.05 + 0.13 * r.random(); q = [(a - d * 0.022, b + c * 0.022, FL + high - 0.04), (a + d * 0.022, b - c * 0.022, FL + high - 0.04), (a + c * g, b + d * g, FL + high + h)]; e = dim(0xcdb87c, 0.75 + 0.5 * r.random()); k.face('lit render', q, e, (c, d, 0.3)); k.face('lit render', q, e, (-c, -d, 0.3))
def sign(u, v, way, word):
    """A slanting board before an animal with its name."""
    l = Line((u - way[0] * 0.8, v - way[1] * 0.8), (u + way[0] * 0.8, v + way[1] * 0.8), (way[1], -way[0])); board(k, l, 0.8, FL + 0.62, word, 0.2, INK, 0xe9f4fb, 0.0, 0.16, 0.06, 'lit render', w=1.6)
    for x in (0.2, 1.4): l.block(k, 'lit metal', x - 0.025, x + 0.025, 0, 0.05, FL, FL + 0.62, STEEL, 'tb')
HI = 0.42
# the woolly mammoth
MU, MV = 19.4, 11.65; ground(20.4, MV, 4.2, 2.45, 0x9aa077, 3); y = FL + HI - 0.05
F = Field((-2.4, -1.25, -0.05), (3.9, 1.25, 4.05), 0.075); F.egg((0, 0, 2.05), (1.7, 0.86, 0.95), 0.1); F.egg((0.85, 0, 2.5), (0.85, 0.74, 0.85), 0.25); F.egg((-1.15, 0, 1.95), (0.8, 0.78, 0.85), 0.25); F.egg((0.05, 0, 1.55), (1.55, 0.8, 0.72), 0.12)
F.limb([(1.35, 0, 2.7), (1.95, 0, 2.85)], [0.62, 0.55], 0.2); F.egg((2.05, 0, 2.85), (0.56, 0.52, 0.72), 0.14); F.egg((1.95, 0, 3.45), (0.4, 0.38, 0.42), 0.16); F.limb([(2.45, 0, 2.75), (2.85, 0, 2.05), (2.92, 0, 1.3), (3.05, 0, 0.72), (3.35, 0, 0.5), (3.6, 0, 0.72)], [0.33, 0.25, 0.19, 0.14, 0.11, 0.08], 0.1)
legs(F, [((0.95, 1.05, 1.0), (0.42, 0.45, 0.45), ((1.7, 0.85, 0.12), (0.44, 0.31, 0.32))), ((-1.2, -1.0, -1.15), (0.42, 0.45, 0.45), ((1.6, 0.85, 0.12), (0.44, 0.3, 0.31)))]); F.limb([(-1.85, 0, 2.2), (-2.05, 0, 1.6), (-2.05, 0, 1.15)], [0.12, 0.07, 0.09], 0.06)
for g in (-1, 1): F.egg((1.75, 0.55 * g, 2.95), (0.16, 0.08, 0.3), 0.05)
F.creases(0.022, 15.0, 0.12, lambda P: np.clip((2.9 - P[..., 2]) / 1.2, 0.25, 1)); r2 = random.Random(9)
body(F, 5200, lambda x, y_, z: dim(mixed(0x6d4632, 0xa9764c, min(1, max(0, (z - 1.1) / 2.3))), 0.84 + 0.3 * r2.random()), MU, MV, y, 6)
for g in (-1, 1):
    F = Field((2.2, -1.25, 1.1), (4.5, 1.25, 3.2), 0.05); F.limb([(2.3, 0.26 * g, 2.35), (2.75, 0.5 * g, 1.8), (3.25, 0.78 * g, 1.5), (3.75, 0.86 * g, 1.6), (4.1, 0.66 * g, 1.98), (4.18, 0.36 * g, 2.45)], [0.14, 0.13, 0.115, 0.095, 0.065, 0.02], 0.03); body(F, 420, lambda x, y_, z: mixed(0xcdb791, 0xf5ecd8, min(1, max(0, x - 2.4))), MU, MV, y, 6)
    F = Field((2.3, -0.7, 2.8), (2.7, 0.7, 3.2), 0.035); F.egg((2.42, 0.4 * g, 2.98), (0.07, 0.06, 0.07)); body(F, 60, 0x1d1614, MU, MV, y, 6)
sign(24.75, 13.5, (0, 1), 'MAMMUT')
# the Irish elk, its antlers wider than a car is long
EU = 9.5; ground(EU, MV, 2.15, 1.8, 0x9aa077, 5); F = Field((-1.6, -0.6, -0.05), (1.9, 0.6, 2.75), 0.055); F.egg((0, 0, 1.45), (1.05, 0.4, 0.45), 0.08); F.egg((0.65, 0, 1.6), (0.5, 0.36, 0.5), 0.15); F.egg((-0.75, 0, 1.45), (0.5, 0.38, 0.44), 0.15)
F.limb([(0.9, 0, 1.75), (1.2, 0, 2.15), (1.35, 0, 2.38)], [0.33, 0.22, 0.17], 0.12); F.limb([(1.35, 0, 2.4), (1.75, 0, 2.2)], [0.17, 0.09], 0.05); legs(F, [((0.7, 0.75, 0.72, 0.76), (0.2, 0.21, 0.2, 0.2), ((1.35, 0.8, 0.4, 0.05), (0.2, 0.1, 0.07, 0.08))), ((-0.85, -0.75, -0.95, -0.88), (0.2, 0.22, 0.2, 0.2), ((1.35, 0.85, 0.5, 0.05), (0.24, 0.12, 0.07, 0.08)))], 0.05)
for g in (-1, 1): F.limb([(1.22, 0.14 * g, 2.45), (1.1, 0.36 * g, 2.5)], [0.07, 0.03], 0.03)
body(F, 2100, lambda x, y_, z: dim(mixed(0x6f4d36, 0xb48a5e, min(1, max(0, (z - 0.4) / 1.6))), 0.88 + 0.24 * r2.random()), EU + 0.3, MV, y, 180)
for g in (-1, 1):
    F = Field((0.5, -1.85, 2.4), (2.1, 1.85, 3.75), 0.05); P_ = lambda x, a, z: (x, a * g, z); F.limb([P_(1.3, 0.08, 2.5), P_(1.2, 0.35, 2.75), P_(1.15, 0.7, 2.85)], [0.06, 0.06, 0.09], 0.03); F.egg(P_(1.12, 1.05, 3.0), (0.3, 0.45, 0.09), 0.08, 0)
    for a, b in (((1.35, 0.5, 2.8), (1.75, 0.55, 3.0)), ((1.35, 0.85, 2.98), (1.75, 1.0, 3.3)), ((1.3, 1.15, 3.05), (1.6, 1.4, 3.5)), ((1.15, 1.4, 3.05), (1.2, 1.78, 3.55)), ((0.95, 1.25, 3.02), (0.72, 1.6, 3.45)), ((0.9, 0.9, 2.98), (0.62, 1.1, 3.35))): F.limb([P_(*a), P_(*b)], [0.07, 0.02], 0.05)
    body(F, 700, 0xd9c7a4, EU + 0.3, MV, y, 180)
sign(11.8, 10.3, (0, 1), 'HIIDHIRV')
# the cave lion on its rock
LU = 31.2; ground(LU, MV, 2.3, 1.65, 0xa9a39a, 7); F = Field((-1.6, -0.8, -0.1), (1.6, 0.8, 0.75), 0.08); F.block((0, 0, 0.22), (1.25, 0.55, 0.3), 6, 0.0, 0.16); F.egg((0.7, 0.1, 0.4), (0.6, 0.45, 0.22), 0.15); body(F, 380, lambda *q: dim(0x9d9a97, 0.85 + 0.3 * r2.random()), LU, MV, y); ly = y + 0.5
F = Field((-1.5, -0.5, -0.05), (1.7, 0.5, 1.6), 0.045); F.egg((0, 0, 0.92), (0.85, 0.26, 0.29), 0.06); F.egg((0.6, 0, 1.0), (0.36, 0.27, 0.36), 0.12); F.egg((-0.65, 0, 0.95), (0.36, 0.26, 0.32), 0.12); F.limb([(0.85, 0, 1.1), (1.15, 0, 1.24)], [0.24, 0.2], 0.1); F.egg((1.25, 0, 1.26), (0.2, 0.19, 0.2), 0.06); F.egg((1.43, 0, 1.18), (0.14, 0.12, 0.11), 0.05)
legs(F, [((0.6, 0.58, 0.72), (0.17, 0.18, 0.18), ((0.85, 0.45, 0.08), (0.17, 0.1, 0.09))), ((-0.75, -0.6, -0.85, -0.72), (0.17, 0.18, 0.18, 0.18), ((0.85, 0.55, 0.32, 0.08), (0.19, 0.12, 0.08, 0.09)))], 0.05); F.limb([(-0.95, 0, 1.0), (-1.2, 0.05, 0.75), (-1.35, 0.1, 0.4)], [0.07, 0.05, 0.06], 0.04)
for g in (-1, 1): F.egg((1.18, 0.15 * g, 1.45), (0.05, 0.06, 0.07), 0.03)
body(F, 1900, lambda x, y_, z: dim(mixed(0xb98d5c, 0xdcb986, min(1, max(0, (z - 0.3) / 0.8))), 0.92 + 0.16 * r2.random()), LU - 0.1, MV, ly); sign(33.55, 10.6, (0, 1), 'KOOPALÕVI')
# the polar bear Franz, looking down from the third floor
F = Field((-1.5, -0.65, -0.05), (1.8, 0.65, 1.75), 0.05); F.egg((0, 0, 1.0), (0.95, 0.45, 0.45), 0.08); F.egg((-0.6, 0, 1.05), (0.5, 0.46, 0.48), 0.15); F.egg((0.55, 0, 1.0), (0.45, 0.4, 0.42), 0.15); F.limb([(0.85, 0, 1.1), (1.25, 0, 1.12)], [0.32, 0.22], 0.12); F.egg((1.32, 0, 1.13), (0.2, 0.18, 0.18), 0.06); F.limb([(1.42, 0, 1.1), (1.65, 0, 1.04)], [0.12, 0.08], 0.04)
legs(F, [((0.6, 0.65, 0.75), (0.25, 0.27, 0.27), ((0.85, 0.45, 0.09), (0.24, 0.17, 0.14))), ((-0.7, -0.62, -0.6), (0.26, 0.28, 0.28), ((0.9, 0.45, 0.09), (0.28, 0.18, 0.14)))], 0.06)
for g in (-1, 1): F.egg((1.22, 0.16 * g, 1.31), (0.04, 0.06, 0.06), 0.02)
body(F, 1500, lambda x, y_, z: 0x2a2624 if x > 1.66 else dim(0xf6f0e2, 0.95 + 0.08 * r2.random()), 31.2, MV, UP3 + 0.3, 180); k.box('lit render', 29.35, 32.9, MV - 0.95, MV + 0.95, UP3, UP3 + 0.33, 0xe3f0f7, 'b')
l = Line((T0, C0), (T0, C1), (-1, 0)); letters(k, l, l.at(T0, MV), UP3 - 0.27, 'JÄÄKARU FRANZ', 0.2, INK, 0.01, 'lit render')
# along the walls: the cave to crawl into, a tent of hides on mammoth bones, blocks of ice to touch
F = Field((-3.0, -1.25, -0.1), (3.0, 1.35, 3.1), 0.11); F.egg((-0.4, -0.2, 0.9), (2.4, 1.15, 1.9), 0.1); F.egg((1.7, -0.3, 0.6), (1.1, 1.0, 1.35), 0.3); F.egg((-1.9, -0.2, 0.5), (0.9, 1.0, 1.1), 0.3); F.block((0, 0, -0.6), (3.2, 1.6, 0.55), 0, 0.03, 0.02, True); F.egg((-0.3, 0.6, 0.55), (1.0, 1.35, 1.15), 0.12, less=True); F.block((0, -1.9, 1.5), (3.2, 0.75, 2.0), 0, 0.03, 0.02, True)
body(F, 1700, lambda x, y_, z: dim(mixed(0x8f8a86, 0xbab4ad, min(1, max(0, z / 2.4))), 0.86 + 0.26 * r2.random()), 11.2, C0 + 1.15, FL); post(11.2, C0 + 1.05, 2.9, 1.1, FL + 2.4); H.lamps.append((10.9, C0 + 1.1, FL + 1.5, 1.6)); letters(k, RW, RW.at(11.2, C0), FL + 2.95, 'JÄÄAJA KOOBAS', 0.3, INK, 0.03, 'lit render')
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
def land_(top, low, base):
    def f(s_, y_, c): r_ = FL + 1.75 + base + 0.32 * math.sin(s_ * 1.1 + base * 9); return mixed(top, WHITE, 0.25 * c) if y_ > r_ else low[int(c * len(low))]
    return f
AGES = (('MANDRIJÄÄ', 0xb7cbe6, (0xe6f3f9, 0xc3dfee, 0xa4cce3), 0.5), ('SULAVESI', 0xcfdcea, (0x8fb9d0, 0xa9cddd, 0xe9f3f7), 0.2), ('VOORED', 0xf0dcc8, (0xa9b98a, 0xc0c79c, 0x91a77a), 0.35), ('RÄNDRAHNUD', 0xe4d3df, (0xb0a59c, 0x968f8b, 0xcabfb2), 0.25), ('TUNDRA', 0xdfe6ea, (0xc2ae78, 0xa99a68, 0xd8cba0), 0.15), ('SAADJÄRV', 0xf3d6c6, (0x6f9ab8, 0x8db4cb, 0xb9d3de), 0.1))
for i, (w, t, lo, b) in enumerate(AGES):
    m = RE.at(8.6 + i * 5.4, C1); folded(k, RE, rect(m - 1.9, m + 1.9, FL + 1.15, FL + 2.85), 7, 4, land_(t, lo, b), 'lit render', 0.07, 80 + i, 0.05); RE.block(k, 'lit wood', m - 2.0, m + 2.0, 0, 0.06, FL + 1.05, FL + 2.95, 0xf6f7f8, 'i'); letters(k, RE, m, FL + 3.12, w, 0.24, INK, 0.03, 'lit render')
    RE.block(k, 'lit render', m - 1.5, m + 1.5, 0.05, 0.6, FL, FL + 0.7, 0x5c7690, 'ib'); RE.block(k, 'clear', m - 1.5, m + 1.5, 0.05, 0.6, FL + 0.7, FL + 0.98, 0x6f8c98, 'ib'); post(*RE.p(m, 0.3), 1.55, 0.35, FL + 1.6); H.lamps.append((*RE.p(m, 1.1), FL + 3.0, 1.2))
    for j in range(5): x, z = m - 1.2 + j * 0.6, 0.07 + 0.09 * r2.random(); k.lathe('lit render', *RE.p(x, 0.33), [(z * 0.9, FL + 0.7), (z, FL + 0.7 + z * 0.7), (0.0, FL + 0.7 + z * 1.5)], (0xd9c7a4, 0x9d9a97, 0xb98d5c, 0xe9dfc8, 0x8a6f62)[j], 7, cap=False)
# round stones the ice carried here, and the house's name over the way in from the lobby
for v, r_ in ((14.4, 0.62), (16.0, 0.48), (17.3, 0.7), (19.0, 0.5)): F = Field((-1, -1, -0.1), (1, 1, 1.2), 0.1); F.egg((0, 0, r_ * 0.55), (r_, r_ * 0.85, r_ * 0.7)); body(F, 150, dim((0xb98d80, 0x9d9a97, 0xc2a596, 0x8e8f92)[int(v) % 4], 1.05), B0 + 0.85, v, FL, v * 40); post(B0 + 0.85, v, r_ * 0.8, r_ * 0.8, FL + 1.0)
letters(k, RS, RS.at(B0, 16.7), FL + 2.2, 'RÄNDKIVID', 0.34, INK, 0.03, 'lit render'); letters(k, RS, RS.at(B0, 16.7), FL + 2.8, 'JÄÄAEG', 0.62, 0x5c8fb4, 0.03, 'lit render'); letters(k, RN, RN.at(B1, 10.15), FL + 2.3, 'JÄÄAJA', 0.62, 0x5c8fb4, 0.03, 'lit render'); letters(k, RN, RN.at(B1, 10.15), FL + 1.35, 'KESKUS', 0.62, 0x5c8fb4, 0.03, 'lit render')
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
