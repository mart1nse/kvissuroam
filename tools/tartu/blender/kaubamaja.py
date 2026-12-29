"""Tartu Kaubamaja (Riia 1), the department store on the hill between the town hall's street and the bus station, open to drive through
(halls.py). It stands on a slope: from Küüni and from the park's steps one comes into its upper floor, from Turu
and by the car park into the lower one, 3.25 m further down, and a wide ramp under a skylight joins the two.
Its roof on white columns, its fronts and what stands on its roof are after the Land Board's 3D houses and slanted air photos and street
photographs; none of them is in the repository. On Riia there is no way in for a car (Martin, 28 Dec 2026: "no large doors actually on this
side"): a white wall down to the pavement under the K, a corner shop under the canopy, shop windows behind the terrace. The columns stand where they stood: a car met them there before.
u: along the park's front from Turu to Küüni; v: out to the park, so the house lies at -v.
Run: /tmp/bv/bin/python tools/tartu/blender/kaubamaja.py"""
from real import *

STONE, PANEL, INK, ORANGE, RUST, LACE, GRASS = 0xd3d2d4, 0xe9e8e6, 0x26262c, 0xdd8358, 0xc9764f, 0xec9468, 0x7f9a6c
TEAL, REDWOOD, SLATE = 0x6fa3b0, 0x7d4334, 0x34353a
U0, U1, V0, V1 = 1.6, 100.1, -72.2, -4.5                                 # the body; its roof reaches 4 m further
FL, FU, CL, CU, SOFFIT, TOP = 1.7, 4.95, 6.2, 8.9, 19.9, 22.2
RAMP, WAY = 61.2, (61.2, 69.2)                                           # where the ramp comes up; the way from the park's door to Riia's
begin('kaubamaja', (1735.0, 3016.1), (1660.0, 3089.2), [(U0, V0), (U1, V0), (U1, V1), (U0, V1)], FL, CL, FL + 3.4, TOP - 0.4)
kuuni, riia, turu, park = (front(*p) for p in ((U1, -40), (50, V0), (U0, -40), (50, V1)))
over = [(-0.4, -77.7), (104.9, -77.7), (104.9, 0.4), (-0.4, 0.4)]; roof(over, TOP - 0.42, top=TOP, col=0x55555f, cap=0xe9e8e6, edge=True, step=7)
RO = sides(over if area(over) < 0 else over[::-1]); edge = lambda u, v: front(u, v, RO)

# ---------------------------------------------------------------- the ways in, and the paving round the house that leads to them
door('Turu', (U0, -55.85), 6.8, 4.0); D4 = door('the car park', (39.1, V1), 6.8, 8.6, FL + 2.85, ORANGE, g=3.06)
with level(FU, CU, FU + 3.5): door('Küüni', (U1, -21.4), 7.0, 2.6, g=4.86); door('the park', (65.0, V1), 7.0, 3.4, g=FU - 0.01)
s = kit('shell')
def pave(poly, y, col=0xc4bfb9, part='slabs', size=3.0, drawn=True):
    """Paving before the house: a floor to drive on, over the map's ground."""
    q = hall(poly, None, ceil=None, plane=flat(y)); tiles(s, part, q, y, size, col, 1) if drawn else None; return q
def kerbwall(a, b, y0, y1, h=0.95, col=ORANGE, w=0.26, foot=0.9, meets=True):
    """A low wall whose top goes with the ground, from a (y0) to b (y1)."""
    l = Line(a, b, (0, 1) if abs(b[0] - a[0]) > abs(b[1] - a[1]) else (1, 0)); n = max(1, round(l.L / 6)); f = lambda x: y0 + (y1 - y0) * x / l.L; P = l.P
    for i in range(n):
        p, q = l.L * i / n, l.L * (i + 1) / n; c = dim(col, 0.97 + 0.06 * rnd.random())
        for o, N in ((w / 2, l.N), (-w / 2, l.I)): s.face('concrete', [P(p, o, f(p) - foot), P(q, o, f(q) - foot), P(q, o, f(q) + h), P(p, o, f(p) + h)], c, N)
        s.face('concrete', [P(p, -w / 2, f(p) + h), P(q, -w / 2, f(q) + h), P(q, w / 2, f(q) + h), P(p, w / 2, f(p) + h)], dim(col, 1.08), (0, 0, 1))
    for x, N in ((0, l.W), (l.L, l.E)): s.face('concrete', [P(x, -w / 2, f(x) - foot), P(x, w / 2, f(x) - foot), P(x, w / 2, f(x) + h), P(x, -w / 2, f(x) + h)], col, N)
    if meets: both(a, b, l.n, max(y0, y1) + h + 0.3)
# along the park: the pavement under the columns, the mouth of the car park between its orange walls, the steps up to the glass
E0, E1 = 3.8, 5.4; w0, w1, w2 = (lambda u, v: 1.95 + 0.0305 * u), (lambda u, v: 3.18 + 0.0212 * (u - 44)), (lambda u, v: 3.77 + 0.0304 * (u - 72))
pave(box(-0.4, V1, 35.4, E0), w0); pave(box(42.8, V1, 57.0, E0), w1); pave(box(74.0, V1, 104.9, E0), w2)
for u, w in ((35.45, w0), (42.75, w1)): kerbwall((u, V1), (u, E0 + 0.2), w(u, 0), w(u, 0), foot=2.2)
STEP = slope((57, -1, FU), (74, -1, FU), (65, E1, 3.6)); pave(box(57, V1, 74, -1), FU, 0xbdb7b0); pave(box(57, -1, 74, E1), STEP, drawn=False)
for a, b in ((57.2, 61.5), (68.5, 73.8)):
    for i in range(9): z0, z1 = -1 + 6.4 * i / 9, -1 + 6.4 * (i + 1) / 9; y = FU - 1.35 * (i + 0.45) / 9; s.face('slabs', [(a, z0, y), (b, z0, y), (b, z1, y), (a, z1, y)], 0xc8c3bc, (0, 0, 1)); s.face('concrete', [(a, z1, y - 0.15), (b, z1, y - 0.15), (b, z1, y), (a, z1, y)], 0x9c9791, (0, 1, 0))
    for u in (a, b): s.bar('paint', (u, -1, FU + 0.95), (u, E1, 4.55), 0.05, 0.05, STEEL, ''); [s.bar('paint', (u, v, STEP(u, v)), (u, v, STEP(u, v) + 0.95), 0.05, 0.05, STEEL, 'az') for v in (-0.9, 2.2, 5.3)]
tiles(s, 'pavers', box(61.5, -1, 68.5, E1), STEP, 2.4, 0xb3aca6, 1)
for u in (57.0, 74.0): kerbwall((u, V1), (u, -1), FU, FU, foot=2.9); kerbwall((u, -1), (u, E1), FU, 3.6, 0.8, foot=2.4)
# along Küüni: the forecourt at the floor's own level
pave(box(U1, -46.5, 104.9, 0.4), 4.86, 0xc9c1bb)
# on Riia: the terrace over the slope, its orange wall, the canopy over the doors; the sunken yard by Turu behind its orange parapet
TE = [(57.4, V0), (57.4, -79.6), (90.6, -79.6), (97.0, -76.6), (97.0, V0)]; pave(TE, FU - 0.02, 0xbdb4ac, 'boards', 2.4)
for a, b in ((TE[0], TE[1]), (TE[1], TE[2]), (TE[2], TE[3])): kerbwall(a, b, FU, FU, 0.3, foot=2.6, meets=False); l = Line(a, b, (0, -1) if a[1] < -75 else (-1, 0)); both(a, b, l.n, FU + 1.35)
for a, b in ((TE[1], TE[2]), (TE[2], TE[3])):
    l = Line(a, b, (0, -1)); n = round(l.L / 2.4)
    for y in (0.36, 1.1): l.block(s, 'paint', 0, l.L, -0.025, 0.025, FU + y, FU + y + 0.05, STEEL, 'az')
    for x in np.arange(0.15, l.L, 0.3): l.block(kit('near'), 'paint', x - 0.02, x + 0.02, -0.02, 0.02, FU + 0.4, FU + 1.1, STEEL, 'tb')
    for i in range(n + 1): x = l.L * i / n; l.block(s, 'paint', max(0, x - 0.03), min(l.L, x + 0.03), -0.03, 0.03, FU + 0.3, FU + 1.1, STEEL, 'tb')
for u in (62, 69, 76, 83):                                               # (benches before the wall, down on the pavement)
    y = 2.0 + 0.0205 * (u - 36) + 0.12; [s.box('wood', u - 1.1, u + 1.1, -80.5 - o, -80.38 - o, y + 0.42, y + 0.48, OAK) for o in (0, 0.17, 0.34)]; [s.box('paint', u + x - 0.04, u + x + 0.04, -80.9, -80.36, y - 0.1, y + 0.42, STEEL, 'tb') for x in (-0.8, 0.8)]
canopy(riia, *sorted((riia.at(46.2, V0), riia.at(79.5, V0))), 7.9, 8.95, 1.1, PANEL, 0xd9d5cd)
# the corner shop under the canopy's end: glass in a dark frame down to the pavement, a violet band over it, a door for people
for a, b, n, y0 in (((46.5, -79.3), (57.3, -79.3), (0, -1), 1.9), ((46.5, V0), (46.5, -79.3), (-1, 0), 1.9), ((57.3, V0), (57.3, -79.3), (1, 0), FU - 0.1)):
    l = Line(a, b, n); m = max(1, round(l.L / 1.8)); curtain(l, 0, l.L, y0, 6.3, 'shopglass', l.L / m, 4.4, 0x8f9aa0, 0.0, y0); l.sheet(s, 'paint', 0, l.L, 6.3, 8.95, 0x54457c)
    for i in range(m + 1): x = l.L * i / m; l.block(s, 'paint', max(0, x - 0.05), min(l.L, x + 0.05), 0, 0.07, y0, 8.95, INK, 'tb')
    for y in (4.75, 6.3, 7.6): l.block(s, 'paint', 0, l.L, 0, 0.06, y - 0.05, y + 0.05, INK, 'az') if y > y0 + 0.3 else None
    both(a, b, n, 9.0)
    if n[1]:
        for x in (4.6, 5.6, 6.6): l.block(s, 'paint', x - 0.05, x + 0.05, 0, 0.1, 2.3, 4.7, WHITE, 'b')
        l.block(s, 'paint', 4.55, 6.65, 0, 0.1, 4.62, 4.72, WHITE, 'iaz')
s.box('render', 46.2, 46.7, -79.5, -78.9, 1.8, 8.95, PANEL, 'tb')
for u in (58.0, 71.6, 78.8): s.box('metal', u - 0.17, u + 0.17, -79.5, -79.16, FU - 0.1, 9.4, PANEL, 'tb'); post(u, -79.33, 0.2, 0.2, 9.3)
PIT = [((13.4, V0), (13.4, -80.6)), ((13.4, -80.6), (34.0, -80.6)), ((34.0, -80.6), (34.0, V0))]
for (a, b), y in zip(PIT, ((1.4, 1.4), (1.4, 1.97), (1.97, 1.97))): kerbwall(a, b, *y, foot=2.0)
for i in range(7): u = 27.2 - i * 0.55; s.box('concrete', u - 0.55, u, -80.3, -78.2, 0.1, 1.55 - i * 0.2, 0xb8b2ab, 'b')
# trees and shrubs in troughs against the lower walls
def trough(u0, u1, v0, v1, y, h=0.75, col=0xb9b3ad, tall=1.1, meets=True):
    s.box('concrete', u0, u1, v0, v1, y - 1.2, y + h, col, 'b'); s.face('rubble', [(u0 + 0.12, v0 + 0.12, y + h + 0.01), (u1 - 0.12, v0 + 0.12, y + h + 0.01), (u1 - 0.12, v1 - 0.12, y + h + 0.01), (u0 + 0.12, v1 - 0.12, y + h + 0.01)], 0x5b4a40, (0, 0, 1)); a = u1 - u0 > v1 - v0; L = max(u1 - u0, v1 - v0)
    for x in np.arange(0.5, L - 0.3, 0.8): c = ((v0 + v1) / 2 if a else (u0 + u1) / 2) + (rnd.random() - 0.5) * (min(u1 - u0, v1 - v0) - 1.0); leaves(kit('fine'), *((u0 + x, c) if a else (c, v0 + x)), y + h - 0.15, tall * (0.75 + 0.5 * rnd.random()), 10, 'paint')
    if meets: post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, y + h + 0.8)
trough(29.0, 33.8, -74.7, V0 - 0.05, 2.35)
pave(box(34.1, -80.4, 46.5, V0), lambda u, v: 2.07 + 0.0285 * (u - 36))                                     # (the pavement up to the white wall under the K)

# the map's ground: under the floors, and out under the paving
H.dig = [(box(U0 + 0.4, V0 + 0.3, 55.0, -2.2), 1.35), (box(28.0, -74.2, 46.0, V0 + 1), 1.35), (box(34.4, -79.2, 46.0, V0), 1.35), (box(46.0, -74.2, 55.5, V0 + 1), 1.35), (box(36.2, V1, 42.0, 1.4), 1.35), (box(2.0, V1, 35.0, 2.2), 1.5), (box(43, V1, 57, 1.5), 2.7),
         (box(55.0, V0 + 0.4, 101.8, V1), 4.45), (box(74.5, V1 - 1, 102.6, 2.2), 3.55), (box(100, -20, 104.2, 0), 4.5)]
high = Polygon([(U1, V1), (52, V1), (52, -27), (44, -27), (44, -38), (RAMP, -38), (RAMP, -48), (44, -48), (44, V0), (U1, V0)]).buffer(-3, join_style=2)
H.dig.append((unary_union([high, box(58.5, -9, 72.5, -1.5), box(60.2, -77, 95, -69)]), 4.62, True))     # (and up under the upper floor, the landing and the terrace)
H.hide = box(-1.0, -78.4, 105.5, 1.0)

# ---------------------------------------------------------------- the lower floor: the food hall, the way in from Turu and Riia, the car park
k = kit('in'); TILE = lambda i, j: (0xd9d6d0, 0xd4d0ca, 0xdcd9d4)[(i * 2 + j) % 3]; T = box(35, -59.9, 44, -38).union(box(35, V0, 44, -59.8))
H.base = [([(U0, V0), (44, V0), (44, V1), (U0, V1)], FL, CL)]
hall(box(17, -51.8, 35, -27).union(box(U0, -59.9, 35, -51.8)), 'lit slabs', TILE, size=1.5); hall(T, 'lit slabs', TILE, size=1.5, cy=CU)
arcade(((25, -38), (44, -38)), ((25, -27), (44, -27)), [(6, 'home', 'LILLED', 0x7f9f7a), (6.5, 'cafe', 'KOHVIBAAR', 0x7a5a48), (6.5, 'food', 'VEINIPOOD', 0x8a4a5c)], ends=('shop', 'wall'))
Shop([(17, -51.8), (17, -27), (U0 + 0.1, -27), (U0 + 0.1, -51.8)], 'grocery', 'TOIDUMAAILM', 0x5f9466, size=0.7, gate=13.4)
arcade(((U0 + 0.1, -59.9), (35, -59.9)), ((U0 + 0.1, V0 + 0.1), (35, V0 + 0.1)), [(8.4, 'pharmacy', 'APTEEK', 0x58a07c), (8.2, 'phones', 'TELEFONID', 0x5b7fa8), (8.4, 'home', 'LEMMIKLOOMAD', 0xcf9a5a), (8.4, 'toys', 'MÄNGUASJAD', 0xc8708a)], ends=('wall', 'shop'))
# (the tall end by the ramp: white walls over the shops, the K once more, the railing of the floor above)
for a, b, n in (((35, -38), (35, V0), (1, 0)), ((35, -38), (44, -38), (0, -1))): inner(k, Line(a, b, n), 0, math.dist(a, b), CL, CU, 'lit render', WHITE, 2.2, ())
end = Line((44, -48), (44, V0), (-1, 0)); inner(k, end, 0, 16, FL, FU + 0.04, 'lit render', CHALK, 2.0, (1.4,)); inner(k, end, 16, end.L, FL, CU, 'lit render', WHITE, 2.0)
for x, t, c in ((3.2, 'MOEMAAILM', 0xf0c8a4), (8.6, 'ILUMAAILM', 0xe7bccb), (15.6, 'KINO', 0xb9d6d0), (20.9, 'KOHVIK', 0xf0d3a8)): end.sheet(k, 'lamp', x - 2.2, x + 2.2, FL + 0.75, FL + 2.75, lambda u, v, y, c=c: mixed(c, 0xc9b0dc, (y - FL - 0.75) / 2), 0.05, True); letters(k, end, x, FL + 1.55, t, 0.42, 0x6b3f4d, 0.08, 'lit paint')
# (Martin, 29 Dec 2026: "could i drive through the glass here and jump down?": the railing over it breaks, H.glass below, so the wall under it holds only whoever comes from the lower
# floor. Nothing stands where one lands, nor before the glass between the sofas and the bookshop)
wall((44, -48), (44, -64), (-1, 0), FU - 0.15); both((44, -64), (44, V0), (1, 0), CU)
back = Line((35, V0 + 0.12), (44, V0 + 0.12), (0, 1)); inner(k, back, 0, 9, FL, CU, 'lit render', WHITE, 2.2, ())
def kring(line, k, x, y, R, part, col, o, w=0.13, d=0.12):
    """The house's K: a ring cut by an upright bar, the letter's two arms within it."""
    q = lambda a, r: line.P(x + (1 if line.r else -1) * r * math.cos(a), o + d, y + r * math.sin(a)); n = 40; z = lambda P: [line.P(x + (1 if line.r else -1) * p, o + d, y + h) for p, h in P]
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; k.face(part, [q(a, R * (1 - w)), q(b, R * (1 - w)), q(b, R * (1 + w / 2)), q(a, R * (1 + w / 2))], col, line.N)
    t = R * w * 0.62; r = R * (1 - w) + 0.02; h = math.sqrt(r * r - (0.28 * R) ** 2)
    k.face(part, z([(-0.28 * R - t, -h), (-0.28 * R + t, -h), (-0.28 * R + t, h), (-0.28 * R - t, h)]), col, line.N)
    for e in (1, -1): a, b = (-0.28 * R + t, 0.0), (0.6 * R, e * 0.68 * R); g = t * 1.25; k.face(part, z([(a[0], a[1] - 0.0), (a[0] + g * 1.6, 0.0), (b[0] + g * 0.75, b[1] - e * g * 0.7), (b[0] - g * 0.75, b[1] + e * g * 0.7)]), col, line.N)
kring(back, k, 4.5, 7.1, 1.35, 'lit paint', 0x3a3a42, 0.02, d=0.04)
# market stalls between the two ways: counters under striped awnings
STALL = [('PAGAR', 0xd9a066), ('JUUST', 0xd8c06a), ('KALA', 0x7fa3bd)]
for w, v in ((1, -48.5), (-1, -51.3)):
    l = Line((25.4, v), (34.6, v), (0, w)); counter(k, l, 0, l.L, 0xe5ddd0, 0x4a4b50, -0.9, 0.0, 1.0)
    for i, (t, c) in enumerate(STALL):
        a, b = l.L * i / 3 + 0.08, l.L * (i + 1) / 3 - 0.08; goods(k, l, a, b, -0.1, FL + 1.06, 0.34, 0.4, SHELVES['food'][2]); m = 6
        for j in range(m): x0, x1 = a + (b - a) * j / m, a + (b - a) * (j + 1) / m; k.face('lit render', [l.P(x0, 0.35, FL + 2.35), l.P(x1, 0.35, FL + 2.35), l.P(x1, -1.4, FL + 2.95), l.P(x0, -1.4, FL + 2.95)], c if j % 2 else WHITE, (0, w * 0.4, 1)); k.face('lit render', [l.P(x0, 0.35, FL + 2.35), l.P(x1, 0.35, FL + 2.35), l.P(x1, -1.4, FL + 2.95), l.P(x0, -1.4, FL + 2.95)], dim(c if j % 2 else WHITE, 0.8), (0, -w * 0.4, -1)); l.sheet(k, 'lit render', x0, x1, FL + 2.1, FL + 2.35, c if j % 2 else WHITE, 0.35)
        letters(k, l, (a + b) / 2, FL + 0.42, t, 0.3, 0x5b4636, 0.03, 'lit paint')
for u in (25.5, 34.5):
    for v in (-48.3, -51.5): k.box('lit wood', u - 0.05, u + 0.05, v - 0.05, v + 0.05, FL, FL + 2.45, OAK2, 'tb')
post(30, -49.9, 4.8, 1.8, FL + 2.9)
for v in (-40.2, -45.8): strip(k, (18.5, v), (34.4, v), CL - 0.02, 0.14, 1.7)
strip(k, (21, -28.5), (21, -37), CL - 0.02, 0.14, 1.6); strip(k, (21, -48.5), (21, -58.5), CL - 0.02, 0.14, 1.6)
for v in (-53.8, -57.9): strip(k, (2.6, v), (34, v), CL - 0.02, 0.14, 1.5)
for u in (37, 42): strip(k, (u, -39), (u, V0 + 1), CU - 0.02, 0.16, 2.6)
l = Line((37.0, V0 + 2.0), (42.0, V0 + 2.0), (0, 1)); counter(k, l, 0, l.L, OAK2, WHITE, solid=True); goods(k, l, 0.4, 2.6, 0.0, FL + 1.06, 0.3, 0.4, SHELVES['food'][2]); letters(k, back, 4.5, FL + 2.7, 'KOHVIK', 0.5, 0x6b3f4d, 0.05, 'lit paint')
for u, v in ((37.0, -66.6), (39.6, -67.8), (42.2, -66.6)): cafe(k, u, v, 0xc98a6a)
plant(k, 35.8, -71.2, 1.9); plant(k, 43.2, -71.2, 1.9); plant(k, 35.8, -64.6, 1.8); plant(k, 18.0, -28.0, 1.7); plant(k, 24.2, -28.0, 1.7); plant(k, 2.6, -52.6, 1.7)

# the car park under the stone: orange and yellow, tubes along the lanes, the doors to the food hall at its far side
GC = 4.62
with level(FL, GC, FL + 2.85):
    G = hall(box(U0, -27, 52, V1), 'lit concrete', lambda i, j: (0xa9a6a3, 0xa3a09e, 0xaeaaa5)[(i * 3 + j) % 3], 0xc9c6c0, 2.6); H.base.append(([(44, -27), (52, -27), (52, V1), (44, V1)], FL, GC))
    for a, b, n, gaps in (((U0 + 0.12, V1), (U0 + 0.12, -27), (1, 0), ()), ((U0, V1 - 0.12), (52, V1 - 0.12), (0, -1), ((D4['s'] - 3.4, D4['s'] + 3.4),)), ((51.9, V1), (51.9, -27), (-1, 0), ()), ((U0, -26.9), (52, -26.9), (0, 1), ((17 - U0, 25 - U0),))):
        l = Line(a, b, n); x = 0; cut = [(q if l.at(*park.p(q)) < l.L else q) for g in gaps for q in g]
        if gaps and n[1] < 0: cut = sorted(l.at(*park.p(q)) for q in gaps[0])
        for x0, x1 in zip([0, *cut[1::2]], [*cut[::2], l.L]):
            inner(k, l, x0, x1, FL, FL + 0.95, 'lit render', 0xdf8a5c, 2.4, ()); inner(k, l, x0, x1, FL + 0.95, GC, 'lit render', 0xead9a2, 2.4, (2.0,))
            for q in np.arange(x0 + 0.4, x1 - 0.3, 2.5): l.block(k, 'lit metal', q, q + 0.08, 0, 0.1, FL, FL + 0.7, STEEL, 'ib')
            l.block(k, 'lit paint', x0 + 0.2, x1 - 0.2, 0.1, 0.16, FL + 0.45, FL + 0.68, 0xe9e4da, 'i')
    l = Line((17, -26.9), (25, -26.9), (0, 1)); inner(k, l, 0, 8, FL + 2.85, GC, 'lit render', 0x5f9466, 2.0, ()); letters(k, l, 4, FL + 3.05, 'TOIDUMAAILM', 0.42, 0xfff6e6, 0.05, 'lamp', 0, BOLD, True)
    for u in (17, 25): k.box('lit render', u - 0.12, u + 0.12, -27.25, -26.75, FL, FL + 2.9, 0xe9e4da, 'tb')
    for v in (-10.6, -20.9):
        for u in (8.6, 17.0 if v > -15 else 15.9, 26.2, 34.2, 44.4):
            k.box('lit render', u - 0.26, u + 0.26, v - 0.26, v + 0.26, FL + 1.0, GC, 0xf0ece2, 'tb'); k.box('lit paint', u - 0.27, u + 0.27, v - 0.27, v + 0.27, FL, FL + 1.0, 0xdf8a5c, 'b'); post(u, v, 0.28, 0.28, GC)
            w = -1 if v > -15 else 1; letters(k, Line((u - 0.26, v + 0.26 * w), (u + 0.26, v + 0.26 * w), (0, w)), 0.26, FL + 1.6, '-1', 0.3, 0x3a3a42, 0.03, 'lit paint')
    for v0, v1, us in ((V1 - 0.2, -10.0, np.arange(3.2, 34.5, 2.6)), (-26.8, -21.4, (*np.arange(27.6, 51.6, 2.6), *np.arange(3.2, 15.4, 2.6)))):
        for u in us: k.box('lit render', u - 0.05, u + 0.05, min(v0, v1), max(v0, v1), FL + 0.02, FL + 0.03, 0xf0ece2, 'btaz'); k.face('lit render', [(u - 0.05, v0, FL + 0.03), (u + 0.05, v0, FL + 0.03), (u + 0.05, v1, FL + 0.03), (u - 0.05, v1, FL + 0.03)], 0xf0ece2, (0, 0, 1))
    for v in (-7.2, -13.2, -18.3, -24.2):
        for u in np.arange(3.5, 50, 4.4): strip(k, (u, v), (u + 1.6, v), GC - 0.02, 0.1, 1.9, 0xf4f3ea)
    for u in (30.5, 12.5):                                                  # (arrows on the lane)
        for P in ([(u, -15.4), (u + 1.6, -15.4), (u + 1.6, -15.9), (u, -15.9)], [(u, -14.8), (u, -16.5), (u - 1.3, -15.65)]): k.face('lit render', [(*p, FL + 0.03) for p in P], 0xf0ece2, (0, 0, 1))
    k.box('lit paint', 26.1, 26.9, -26.6, -26.0, FL, FL + 1.75, 0x4f7fae, 'b'); k.box('lamp', 26.25, 26.75, -25.99, -25.98, FL + 1.05, FL + 1.5, 0xe8f2ff, 'tbazi', lit=True); post(26.5, -26.3, 0.45, 0.35, FL + 1.8)
both((U0, -27), (17, -27), (0, 1), CL); both((25, -27), (52, -27), (0, 1), CU); both((52, -27), (52, V1), (1, 0), CU)
l = Line((17, -27.1), (25, -27.1), (0, -1)); inner(k, l, 0, 8, FL + 2.85, CL, 'lit render', WHITE, 2.0, ()); board(k, l, 4, FL + 3.25, 'P  PARKLA', 0.42, 0x4f7fae, 0xfff6e6, 0.02, part='lit paint')

# ---------------------------------------------------------------- the ramp between the floors, under the galleries and the skylight
with level(FL, CU), zone('b'):
    b = kit('in'); up = lambda u, v: FL + (FU - FL) * min(1, max(0, (u - 44) / (RAMP - 44))); plane = slope((44, -38, FL), (44, -48, FL), (RAMP, -38, FU))
    hall(box(44, -48, RAMP, -38), 'lit slabs', lambda i, j: 0xd6d2cb if i % 4 else 0x8f8c88, WHITE, 1.3, plane=plane, first=True)
    for v, w in ((-38, -1), (-48, 1)):
        l = Line((44, v), (RAMP, v), (0, w)); n = 9; both(l.a, l.b, l.n, CU)
        for i in range(n):
            x0, x1 = l.L * i / n, l.L * (i + 1) / n; q = lambda x: up(44 + x, 0); b.face('lit render', [l.P(x0, 0, q(x0)), l.P(x1, 0, q(x1)), l.P(x1, 0, FU + 0.14), l.P(x0, 0, FU + 0.14)], CHALK, l.N)
            l.sheet(kit('near'), 'clear', x0, x1, FU + 0.14, FU + 1.1, TEAL, -0.08)
        l.block(b, 'lit wood', 0, l.L, -0.13, -0.03, FU + 1.1, FU + 1.16, REDWOOD, 'az'); l.block(b, 'lit paint', 0, l.L, 0.0, 0.04, FU - 0.5, FU + 0.14, TEAL, 'azi')
        l.sheet(b, 'lamp', 0.4, l.L - 0.4, FU - 0.02, FU + 0.05, 0xffe8c4, 0.02, True)

# ---------------------------------------------------------------- the upper floor: fashion, beauty, the way from Küüni and from the park to Riia
with level(FU, CU), zone('b'):
    H.base += [([(44, V0), (U1, V0), (U1, V1), (52, V1), (52, -27), (44, -27)], FU, CU)]
    U = Polygon([(U1, V1), (52, V1), (52, -27), (44, -27), (44, -38), (RAMP, -38), (RAMP, -48), (44, -48), (44, V0), (U1, V0)])
    # (white glossy tiles with dark joints; a dark ceiling with white bars hung in triangles over the departments, a plain white one round the skylight)
    PALE_ = lambda i, j: (0xe4e2de, 0xdfddd8, 0xe7e5e1)[(i + 2 * j) % 3]; HOLE = box(46.0, -47.2, 60.2, -38.8); CALM = U.intersection(box(44, -48.9, 69.2, -37.1)); REST = U.difference(CALM)
    hall(CALM, 'lit slabs', PALE_, CHALK, size=1.6); hall(REST, 'lit slabs', PALE_, SLATE, size=1.6)
    OPEN = REST.difference(unary_union([box(52, -17.5, 61.2, V1), box(69.2, -17.5, U1, V1), box(87.6, V0, U1, -25.5), box(44, V0, 61.2, -64), box(69.2, V0, 87.6, -64)])); lattice(b, OPEN, CU - 0.42, 2.7, lamps=2.4)
    atrium(HOLE, [9.5, 14.0], 18.4, 4.4, 'glass', 0.35, 0.5, CHALK, handrail=REDWOOD, tint=TEAL, glasscol=TEAL, roof=ridge(18.4), power=6.0,
           fronts=[('APOLLO KINO', INKY, 0xfff6e6), ('LASTEMAAILM', CHALK, INKY), ('RAAMATUD', INKY, 0xfff6e6), ('KODUMAAILM', CHALK, INKY), ('RESTORAN', INKY, 0xfff6e6)])
    for u in (47.2, 53.1, 59.0):
        for v, w in ((-37.55, 0.45), (-48.45, -0.45)):
            goldcolumn(b, u, v, FU, CU, bands=[(CU - 0.75, '1')])
            for i, (y0, y1) in enumerate(((9.5, 13.65), (14.0, 18.4))): goldcolumn(b, u, (-38.8 if w > 0 else -47.2) + w, y0, y1, bands=[(y1 - 0.7, str(i + 2))], solid=False)
    for v in (-37.9, -48.1):
        for u in (50.1, 56.0, 63.5): b.box('lamp', u - 0.6, u + 0.6, v - 0.2, v + 0.2, CU - 0.02, CU - 0.01, 0xfff4e2, 'tnsew', lit=True); H.lamps.append((u, v, CU - 0.4, 2.0))
    Shop([(61.2, -17.5), (61.2, V1), (52, V1), (52, -17.5)], 'home', 'KODUMAAILM', 0xb98f6a, looks=('shop', 'wall', 'wall', 'shop'), gate=6.5)
    arcade(((69.2, -17.5), (87.6, -17.5)), ((69.2, V1), (87.6, V1)), [(10, 'beauty', 'ILUMAAILM', 0xc98aa0), (8.4, 'phones', 'EHTED JA KELLAD', 0x6f6a8c)], ends=('shop', 'wall'))
    Shop([(87.6, -17.5), (U1, -17.5), (U1, V1), (87.6, V1)], 'cafe', 'GUSTAV', 0x7d4b56, looks=('shop', '', '', 'wall'), font='/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf', size=0.6)
    arcade(((87.6, -25.5), (87.6, -64)), ((U1, -25.5), (U1, -64)), [(13, 'clothes', 'TOMMY HILFIGER', 0x2f3b5e), (14, 'sport', 'SPORTLAND', 0xb8443f), (11.5, 'cafe', 'WOK STOP', 0x56775a)], ends=('posters', 'wall'), back='')
    arcade(((44.1, -64), (61.2, -64)), ((44.1, V0 + 0.1), (61.2, V0 + 0.1)), [(8.2, 'books', 'RAHVA RAAMAT', 0x8d3f4e), (8.9, 'clothes', 'DENIM DREAM', 0x3f5478)], ends=('wall', 'shop'))
    arcade(((69.2, -64), (87.6, -64)), ((69.2, V0 + 0.1), (87.6, V0 + 0.1)), [(9, 'shoes', 'ABC KING', 0xc0564c), (9.4, 'beauty', 'JUUKSUR', 0x7f7fa8)], ends=('shop', 'wall'))
    H.extra.append([(87.6, V0), (U1, V0), (U1, -64), (87.6, -64)])
    for a, c, n, look in (((52, -17.5), (52, -27), (1, 0), 'posters'), ((44, -27), (52, -27), (0, -1), 'wood'), ((44, -27), (44, -38), (1, 0), 'posters'), ((87.6, V0), (87.6, -64), (-1, 0), 'plain')): plainwall(b, Line(a, c, n), look, None)
    def dept(u0, v0, u1, v1, name, kinds, col):
        """A part of the open floor: a low step of boards with rails of clothes and tables on it, its name hanging over it."""
        b.box('lit boards', u0, u1, v0, v1, FU, FU + 0.05, OAK, 'bt'); tiles(b, 'lit boards', box(u0, v0, u1, v1), FU + 0.05, 1.9, 0xc9b49a, 1); post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, FU + 2.2)
        for i, u in enumerate(np.arange(u0 + 1.3, u1 - 0.8, 2.3)):
            for j, v in enumerate(np.arange(v0 + 1.0, v1 - 0.7, 1.75)):
                kind = kinds[(i + j) % len(kinds)]
                if kind == 'rack': rack(b, u, v, (1, 0) if (i + 2 * j) % 3 else (0, 1), 1.6)
                elif kind == 'shelf': gondola(b, (u - 0.8, v), (u + 0.8, v), 'shoes', 3)
                else: stack(b, u, v, (1, 0), 1.6, 0.9, kind)
        w = width(name, 0.5) + 1.0
        for n in (1, -1): l = Line(((u0 + u1) / 2 - w / 2, (v0 + v1) / 2 + n * 0.06), ((u0 + u1) / 2 + w / 2, (v0 + v1) / 2 + n * 0.06), (0, n)); l.sheet(b, 'lit paint', 0, w, FU + 2.65, FU + 3.45, col, 0); letters(b, l, w / 2, FU + 2.8, name, 0.5, 0xfff6e6, 0.03, 'lamp', 0, BOLD, True)
        for u in (-w / 2 + 0.3, w / 2 - 0.3): b.bar('lit render', ((u0 + u1) / 2 + u, (v0 + v1) / 2, FU + 3.45), ((u0 + u1) / 2 + u, (v0 + v1) / 2, CU), 0.03, 0.03, STEEL, 'az')
    dept(45.2, -36.6, 60.0, -28.2, 'MEESTEMOOD', ('rack', 'clothes', 'rack', 'shelf'), INKY); dept(69.6, -37.4, 79.2, -26.0, 'NAISTEMOOD', ('rack', 'rack', 'clothes', 'rack'), INKY); dept(69.6, -55.4, 79.2, -48.4, 'LASTEMAAILM', ('shelf', 'toys', 'rack'), INKY)
    dept(48.5, -55.0, 60.2, -49.2, 'JALATSID', ('shelf', 'shoes'), INKY)
    for u, v, du in ((60.5, -28.4, -0.9), (60.5, -55.2, -0.9), (69.0, -26.0, 1.0), (79.8, -37.2, -1.0), (69.0, -55.2, 1.0), (79.8, -48.6, -1.0), (52.6, -27.7, 0.8)): leaning(b, u, v, du, 0)
    rail = Line((44.12, -48), (44.12, -64), (1, 0)); rail.block(b, 'lit render', 0, 16, -0.12, 0.1, FU, FU + 0.04, WHITE, 'b')
    H.glass = [dict(u=44.12, v=[-64, -48], n=8, y=FU, foot=0.04, top=1.1, hand=[0.1, 0.06])]       # (its panes and the handrail on them are the game's: src/world/sireliglass.js)
    for v in (-50.5, -53.5): sofa(b, 46.2, v, (0, 1), 2.0, SEATS[int(-v) % 6])
    plant(b, 45.2, -52.0, 1.6)
    for u, v in ((64.0, -57.5), (66.4, -21.4), (83.6, -43)): H.lamps.append((u, v, CU - 0.8, 3.0))
    for u, v in ((87.0, -26.3), (87.0, -36.8), (87.0, -49.0), (87.0, -63.2), (99.2, -24.6), (99.2, -18.3), (53.0, -26.2), (61.9, -5.6), (68.4, -5.6), (61.9, -71.2), (68.4, -71.2)): plant(b, u, v, 1.8)
    for v in (-41, -45): bench(b, 86.6, v, (0, 1), 2.2)

# ---------------------------------------------------------------- outside
def stonewall(l, s0, s1, y0, y1, opens=(), col=STONE, part='concrete', step=2.4, row=2.35, deep=0.22, warm=0.22, frame=BLACK, bay=1.3, vary=0.045, slab=None):
    """A wall of big plates with a joint's shade between their tones, and windows set in it: opens [(s0, s1, y0, y1[, colour])...]."""
    holes = unary_union([box(o[0], o[2], o[1], o[3]) for o in opens]) if opens else Polygon(); n = max(1, round((s1 - s0) / step)); m = max(1, round((y1 - y0) / row)); P = l.P
    for i in range(n):
        for j in range(m):
            c = box(s0 + (s1 - s0) * i / n, y0 + (y1 - y0) * j / m, s0 + (s1 - s0) * (i + 1) / n, y0 + (y1 - y0) * (j + 1) / m).difference(holes); t = dim(col, 1 - vary + 2 * vary * rnd.random())
            for g in getattr(c, 'geoms', [c]):
                if g.geom_type != 'Polygon' or g.area < 0.01: continue
                for q in convexes(g):
                    for z in range(1, len(q) - 1, 2): s.face(part, [P(p[0], 0, p[1]) for p in ([q[0], q[z], q[z + 1]] + ([q[z + 2]] if z + 2 < len(q) else []))], t, l.N)
    for a, b, y, z, *c in opens:
        for x, w in ((a, l.E), (b, l.W)): s.face(part, [P(x, 0, y), P(x, -deep, y), P(x, -deep, z), P(x, 0, z)], dim(col, 0.72), w)
        s.face(part, [P(a, 0, z), P(b, 0, z), P(b, -deep, z), P(a, -deep, z)], dim(col, 0.55), (0, 0, -1)); s.face(part, [P(a, 0, y), P(b, 0, y), P(b, -deep, y), P(a, -deep, y)], PALE, (0, 0, 1)); n = max(1, round((b - a) / bay)); m = max(1, round((z - y) / 2.3))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for j in range(m): y2, y3 = y + (z - y) * j / m, y + (z - y) * (j + 1) / m; l.sheet(s, 'glass', p, q, y2, y3, mixed(0xe8cf9f, 0xd8b98a, rnd.random()) if rnd.random() < warm else dim(c[0] if c else WIN, 0.85 + 0.3 * rnd.random()), -deep)
            if i: l.block(s, 'paint', p - 0.03, p + 0.03, -deep, -deep + 0.09, y, z, frame, 'itb')
        for j in range(1, m): l.block(s, 'paint', a, b, -deep, -deep + 0.07, y + (z - y) * j / m - 0.03, y + (z - y) * j / m + 0.03, frame, 'iaz')
def poster(l, x0, x1, y0, y1, top, low, word='', h=0.9, disc=None):
    l.block(s, 'paint', x0 - 0.14, x1 + 0.14, 0.0, 0.16, y0 - 0.14, y1 + 0.14, 0xf0eeea, 'i')
    for i in range(4): a, b = y0 + (y1 - y0) * i / 4, y0 + (y1 - y0) * (i + 1) / 4; l.sheet(s, 'paint', x0, x1, a, b, lambda u, v, y: mixed(low, top, (y - y0) / (y1 - y0)), 0.18)
    if disc: spot(l, (x0 + x1) / 2, y0 + (y1 - y0) * 0.62, (x1 - x0) * 0.24, disc, 0.2)
    if word: letters(s, l, (x0 + x1) / 2, y0 + (y1 - y0) * 0.14, word, min(h, h * (x1 - x0 - 0.8) / width(word, h, HEAVY)), 0xfff6ee, 0.2, 'paint', 0, HEAVY)
def spot(l, x, y, r, col, o, n=12, hole=0.0, lo=None, hi=None):
    """A disc or a ring on a wall, cut off at the heights lo and hi."""
    c = Point(x, y).buffer(r, n // 4)
    if hole: c = c.difference(Point(x, y).buffer(hole, n // 4))
    if lo is not None: c = c.intersection(box(x - 9, lo, x + 9, hi))
    for g in getattr(c, 'geoms', [c]):
        if g.geom_type == 'Polygon' and g.area > 0.01:
            for q in convexes(g):
                for z in range(1, len(q) - 1, 2): s.face('paint', [l.P(p[0], o, p[1]) for p in ([q[0], q[z], q[z + 1]] + ([q[z + 2]] if z + 2 < len(q) else []))], col, l.N)
def boards(l, a, b, y0, y1, col=RUST):
    n = max(1, round((b - a) / 3)); m = max(1, round((y1 - y0) / 2.6))
    for i in range(n):
        for j in range(m): l.sheet(s, 'boards', a + (b - a) * i / n, a + (b - a) * (i + 1) / n, y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m, dim(col, 0.94 + 0.12 * rnd.random()), 0.06)
    l.block(s, 'boards', a, b, 0, 0.06, y0, y0 + 0.1, dim(col, 0.6), 'iaz')
def tall(l, a, b, y0, y1=SOFFIT, col=0xa9c0c6): curtain(l, a, b, y0, y1, 'office', 1.35, 1.9, col, 0.03, y0)
def span(l, *us): return sorted(l.at(*((u, l.a[1]) if abs(l.d[0]) > 0.5 else (l.a[0], u))) for u in us)
S_ = lambda l, a, b, *r: (*span(l, a, b), *r)

# Küüni: glass along the street, the tall glass over the doors, the café's balcony, the poster by the park's corner (kaubamaja.js hangs it)
with level(FU, CU, FU + 3.5):
    glassfront(kuuni, *span(kuuni, V1, -26.6), CU, foot=1.2); glassfront(kuuni, *span(kuuni, -26.6, -64), CU, foot=1.2)
    a, c = span(kuuni, -64, V0); curtain(kuuni, a, c, FU - 0.6, CU, 'shopglass', 1.9, 3.95, 0x8f9aa0, 0.0, FU)
stonewall(kuuni, *span(kuuni, V1, -16.5), CU, SOFFIT); tall(kuuni, *span(kuuni, -16.5, -26.6), CU)
kuuni.block(s, 'paint', *span(kuuni, -4.6, -11.6), 0, 0.14, 9.9, 19.62, 0xf0eeea, 'i')
stonewall(kuuni, *span(kuuni, -26.6, -50.5), CU, SOFFIT, [S_(kuuni, -28.5, -48.5, 14.4, 16.2), S_(kuuni, -28.0, -49.5, 10.1, 12.5)]); boards(kuuni, *span(kuuni, -50.5, V0), CU, SOFFIT)
a, c = span(kuuni, -27.0, -50.0); kuuni.block(s, 'metal', a, c, 0, 2.6, 9.5, 9.85, 0xe0ddd6, 'i')
for i in range(12): x = a + (c - a) * i / 12; kuuni.sheet(kit('near'), 'clear', x, x + (c - a) / 12, 9.85, 10.9, 0x5a6f74, 2.5); kuuni.block(s, 'paint', x, x + 0.05, 2.46, 2.54, 9.85, 10.95, STEEL, 'tb')
kuuni.block(s, 'paint', a, c, 2.45, 2.55, 10.92, 10.98, STEEL, 'az'); canopy(kuuni, *span(kuuni, -16.3, -26.8), 3.4, FU + 3.75, 0.35, PANEL)
# the park: the car park's mouth under the stone, the K, the glass over the steps, the orange corner over the café
stonewall(park, *span(park, U0, 35.6), w0(4, 0) - 1.2, SOFFIT, [S_(park, 9.6, 12.4, 3.4, 19.0), S_(park, 14, 34.4, 3.9, 5.1)])
a, c = span(park, 35.6, 42.6); stonewall(park, a, c, FL + 2.85, SOFFIT, [(a + 0.01, c - 0.01, 15.6, 16.7)]); stonewall(park, *span(park, 42.6, 59.6), 2.4, SOFFIT, [S_(park, 43.6, 59.0, 15.6, 16.7), S_(park, 50, 58.6, 11.2, 12.8), S_(park, 44, 58.6, 4.5, 6.2)])
park.block(s, 'paint', a - 0.25, a, -0.1, 0.35, 1.9, FL + 3.7, ORANGE, 'b'); park.block(s, 'paint', c, c + 0.25, -0.1, 0.35, 1.9, FL + 3.7, ORANGE, 'b'); park.block(s, 'paint', a - 0.25, c + 0.25, -0.1, 0.35, FL + 2.9, FL + 3.75, ORANGE, ''); board(s, park, (a + c) / 2 - 0.6, FL + 2.98, 'AVATUD  OPEN', 0.36, INK, 0x9fe0a8, 0.36, 0.2, 0.08); board(s, park, (a + c) / 2, 5.95, 'P', 1.3, 0x4f7fae, 0xfff6ee, 0.0, lit=False)
kring(park, s, park.at(25.6, V1), 11.4, 6.3, 'paint', INK, 0.0)
with level(FU, CU, FU + 3.5): glassfront(park, *span(park, 59.6, 71.6), CU, foot=1.4, stone=[tuple(span(park, 59.6, 61.4)), tuple(span(park, 69.0, 71.6))]); [curtain(park, *span(park, *q), FU - 1.4, CU, 'office', 1.35, 1.9, 0xa9c0c6, 0.03, FU) for q in ((59.6, 61.4), (69.0, 71.6))]; glassfront(park, *span(park, 87.6, U1), CU, foot=1.4)
tall(park, *span(park, 59.6, 71.6), CU); a, c = span(park, 60.4, 69.6); canopy(park, a, c, 2.6, CU - 0.35, 0.3, PANEL); board(s, park, (a + c) / 2, CU + 0.05, 'tartu kaubamaja', 0.62, PANEL, 0xdc5a2c, 2.3, 0.2, 0.12, lit=False)
stonewall(park, *span(park, 71.6, 87.6), 2.6, SOFFIT, [S_(park, 73.4, 86.6, 5.4, 7.9), S_(park, 84.2, 87.0, 9.6, 18.2)]); poster(park, *span(park, 75.8, 82.0), 9.4, 18.4, 0xd9707c, 0xf0b0a8, '%', 2.6, 0xfbe8dc); boards(park, *span(park, 87.6, U1), CU, SOFFIT)
# Riia: pale panels cut by dark slits, the glass over the terrace, the K over the lower doors, the ballet's poster
def clipped(l, x0, y0, shape, col, o):
    """A shape (metres from x0, y0 on a wall, to the right and up) laid on it, cut off by the roof's underside."""
    shape = shape.intersection(box(-30, -30, 30, SOFFIT - y0))
    for g in getattr(shape, 'geoms', [shape]):
        if g.geom_type == 'Polygon' and g.area > 0.01:
            for q in convexes(g):
                for z in range(1, len(q) - 1, 2): s.face('paint', [l.P(x0 + (1 if l.r else -1) * p[0], o, y0 + p[1]) for p in ([q[0], q[z], q[z + 1]] + ([q[z + 2]] if z + 2 < len(q) else []))], col, l.N)
# (the great K, measured: 21 m across, its foot 2 m over the pavement, its head behind the roof's edge)
R, KX, KY = 10.5, riia.at(36.8, V0), 14.4; disc = Point(0, 0).buffer(R - 1.62, 24); n = 48; q = lambda i, r: (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n))
for i in range(n): clipped(riia, KX, KY, Polygon([q(i, R - 1.6), q(i + 1, R - 1.6), q(i + 1, R), q(i, R)]), INK, 0.03)
bar = box(-4.6, -R, -2.95, R); high_ = Polygon([(-2.95, -5.2), (-2.95, -2.8), (7.4, 8.6), (9.0, 7.95)]); low_ = Polygon([(-0.95, -2.95), (0.45, -0.9), (9.4, -8.9), (8.2, -10.0)]).difference(high_)
for c in (bar, high_, low_): clipped(riia, KX, KY, c.intersection(disc), INK, 0.03)
stonewall(riia, *span(riia, U0, 46.5), 0.0, SOFFIT, [S_(riia, 6.2, 23.1, 17.1, 18.8, 0x5f8480), S_(riia, 2.6, 23.0, 2.3, 5.1, 0x5f8480)], PANEL)
riia.block(s, 'concrete', *span(riia, 18.6, 23.0), 0, 0.1, 5.35, 11.4, 0x96929a, 'i'); poster(riia, *span(riia, 9.4, 17.8), 5.8, 16.2, 0xb8434e, 0xe08a88, 'BALLETT', 0.95, 0xf6dcd0)
for q, y0, y1 in (((23.2, 25.5), 2.3, 18.8), ((48.2, 50.2), 10.05, 16.8)): curtain(riia, *span(riia, *q), y0, y1, 'office', 1.15, 1.65, 0x86b4b0, 0.02)          # (the stairs' tall glass)
a, c = span(riia, 23.45, 24.95)                                          # (the stairs' own door in the tall glass)
for x in (a, (a + c) / 2, c): riia.block(s, 'paint', x - 0.05, x + 0.05, 0, 0.1, 2.3, 4.6, WHITE, 'b')
riia.block(s, 'paint', a, c, 0, 0.1, 4.5, 4.62, WHITE, 'iaz')
stonewall(riia, *span(riia, 46.5, 58.6), 1.6, CU, [], PANEL); stonewall(riia, *span(riia, 72.4, U1), 2.6, CU, [S_(riia, 73.4, 90.0, 5.3, 8.3, 0x5f8480), S_(riia, 91.5, 99.6, 5.2, 8.2, 0x5f8480)], PANEL)
with level(FU, CU, FU + 3.5): glassfront(riia, *span(riia, 58.6, 72.4), CU, foot=1.4, stone=[tuple(span(riia, 58.6, 61.6)), tuple(span(riia, 69.2, 72.4))]); [curtain(riia, *span(riia, *q), FU - 0.2, CU, 'office', 1.35, 1.9, 0xa9c0c6, 0.03, FU) for q in ((58.6, 61.6), (69.2, 72.4))]
stonewall(riia, *span(riia, 46.5, U1), CU, SOFFIT, [S_(riia, 50.3, 80.2, 15.0, 16.8, 0x5f8480), S_(riia, 90.2, 95.6, 15.0, 16.8, 0x5f8480)], PANEL); boards(riia, *span(riia, 96.2, U1), CU, SOFFIT)
poster(riia, *span(riia, 80.9, 89.3), 9.2, 18.6, 0x55565f, 0x8c8893, 'UUS HOOAEG', 0.9, 0xe9b594)
# Turu: the black strip with its golden rings along the pavement, a band of windows under the roof, the doors under a yellow banner
a, c = span(turu, -52.2, -59.6); stonewall(turu, *span(turu, -56.0 + 3.8, V1), 0.6, SOFFIT, [S_(turu, -15, -51.6, 15.6, 16.7)]); stonewall(turu, a, c, FL + 3.5, SOFFIT)
stonewall(turu, *span(turu, -59.5, -61), 0.6, SOFFIT); boards(turu, *span(turu, -61, V0), 5.6, SOFFIT); curtain(turu, *span(turu, -61, V0), 0.8, 5.6, 'shopglass', 1.9, 3.9, 0x8f9aa0, 0.0, FL)
with level(FL, CL, FL + 3.4): glassfront(turu, a, c, FL + 3.55, foot=0.9)
a2, c2 = span(turu, -52.4, -6.0); turu.block(s, 'paint', a2, c2, 0, 0.12, 0.7, FL + 3.1, INK, 'ib'); x = a2 + 1.2
while x < c2 - 1.0:
    r = 0.28 + 0.72 * rnd.random(); y = FL + 0.4 + rnd.random() * 1.9; h = rnd.random(); spot(turu, x, y, r, (0xd9b25a, 0xe6c98a, 0xc99a50)[int(h * 3)], 0.14, 14, 0 if h < 0.45 else r * 0.72, 0.8, FL + 3.05); x += 0.75 + 1.3 * rnd.random()
poster(turu, *span(turu, -43.5, -50), 6.4, 15.0, 0x5f98c4, 0xb4d6e6, 'SUUR ALE', 1.0, 0xf6ead4); poster(turu, *span(turu, -24, -30.5), 6.4, 15.0, 0xc98aa0, 0xf0cdb8, 'KEVAD', 1.0, 0xfbe8dc); m = (a + c) / 2; poster(turu, m - 1.1, m + 1.1, 6.6, 15.2, 0xe9c75a, 0xf0d98a)
# the roof: its underside, its columns, the white edge with the orange rings, the name on every side
body = Polygon([(U0, V0), (U1, V0), (U1, V1), (U0, V1)]); tiles(s, 'concrete', Polygon(over).difference(body), SOFFIT, 6.5, 0xdcdadb, -1)
COLS = [(0.22 + 8.6417 * i, -0.53 + 0.0342 * i) for i in range(13)] + [(0.62 + 8.6417 * i, -77.13 + 0.0342 * i) for i in range(13)] + [(103.93 + 0.0427 * i, -0.12 - 8.511 * i) for i in range(1, 9)] + [(0.22 + 0.0437 * i, -0.53 - 8.511 * i) for i in range(1, 9)]
for u, v in COLS: y = land(u, v) - 1.2; s.lathe('metal', u, v, [(0.4, y), (0.4, y + 2.6), (0.4, 11), (0.4, SOFFIT)], 0xf0efec, 12, cap=False); post(u, v, 0.4, 0.4, SOFFIT)
AT = {id(edge(104.9, -30)): 27, id(edge(50, -77.7)): 43, id(edge(-0.4, -30)): 50, id(edge(50, 0.4)): 22}
for l in RO:
    n = round(l.L / 6); x0 = AT[id(l)]
    for i in range(n): l.sheet(s, 'metal', l.L * i / n, l.L * (i + 1) / n, SOFFIT - 0.02, TOP, 0xf0efec, 0.02)
    for e in (1, -1):
        for i in range(24):
            q = rnd.random(); x = (0 if e > 0 else l.L) + e * (0.35 + 16.5 * q ** 1.5); r = min((0.4 + 0.6 * rnd.random()) * (1 - q * 0.45), abs(x), abs(l.L - x)); y = SOFFIT + 0.3 + rnd.random() * 1.8; h = rnd.random()
            if abs(x - x0) > 10.5 and r > 0.2: spot(l, x, y, r, LACE, 0.05 + 0.006 * i, 12, 0 if h < 0.45 else r * 0.55, SOFFIT, TOP)
    letters(s, l, x0 - 7.1, SOFFIT + 0.42, 'tartu', 1.45, 0xdc5a2c, 0.06, 'paint', 0.14, SEMI); letters(s, l, x0 + 3.3, SOFFIT + 0.42, 'kaubamaja', 1.45, 0xdc5a2c, 0.06, 'paint', 0.14, HEAVY)
R = TOP - 0.42
def house(pts, y, top=0x5b5b64, side=0xaab0b8):
    P = [uv(*p) for p in pts]; P = P if area(P) < 0 else P[::-1]
    for l in sides(P): n = max(1, round(l.L / 5)); [l.sheet(s, 'metal', l.L * i / n, l.L * (i + 1) / n, R, y, dim(side, 0.95 + 0.1 * rnd.random())) for i in range(n)]; l.block(s, 'metal', 0, l.L, -0.25, 0.04, y, y + 0.22, 0xc4c8cc, 'b')
    tiles(s, 'concrete', Polygon(P), y, 7, top, 1); H.roofs.append(dict(p=P, y=y)); storey(P, R); return P
A = house([(1677, 3090), (1713.5, 3054.7), (1725.5, 3067.5), (1688.7, 3102.5)], 28.3); B = house([(1706, 3120.5), (1748.5, 3079.5), (1760.5, 3091.5), (1717.5, 3132.5)], 27.7)
house([(1669.2, 3080.6), (1680.6, 3069.6), (1688.9, 3078.4), (1677.1, 3089.8)], 23.9); house([(1698, 3128.2), (1706.1, 3120.7), (1717.3, 3132.4), (1709.8, 3139.8)], 23.9)
P = [uv(*p) for p in ((1713.7, 3104.2), (1738.2, 3080.6), (1740.2, 3082.6), (1715.7, 3106.2))]; skylight(P, R, 1.6, 0.7, 0x7fb0c0, 1.5)
P = [uv(*p) for p in ((1709.6, 3053.4), (1740.2, 3024.2), (1742.4, 3027.6), (1713.8, 3055.2))]; L4 = Line(P[0], P[1], (0, 1)); L4.block(s, 'metal', 0, L4.L, -2.6, 0, R, 23.4, 0xc9cfd2, 'b')
for x, z in ((1695.2, 3103.4), (1698.6, 3107.2), (1702.6, 3109.8), (1706.4, 3112.6)):
    u, v = uv(x, z); s.box('metal', u - 3.1, u + 3.1, v - 0.95, v + 0.95, R + 0.35, 24.0, 0xc6ccd0, 'b')
    for i in range(5):
        for e in (-0.45, 0.45): s.lathe('paint', u - 2.4 + i * 1.2, v + e, [(0.36, 24.0), (0.36, 24.1), (0.0, 24.06)], 0x4a4d55, 8, cap=False)
for P, y in ((A, 28.3), (B, 27.7)):
    q = Polygon(P); a0, b0, a1, b1 = q.bounds
    for i in range(7):
        u, v = a0 + 3 + (a1 - a0 - 6) * rnd.random(), b0 + 2 + (b1 - b0 - 4) * rnd.random(); s.box('metal', u - 0.4, u + 0.4, v - 0.4, v + 0.4, y, y + 0.7, 0xa9adb3, 'b')
# (the pale ring somebody once laid on the roof over Turu)
c = uv(1750, 3052)
for u, v, r, a0, a1 in ((c[0] - 6, c[1] + 8, 7.5, 0.3, 3.9), (c[0] + 8, c[1] + 6, 7.0, -1.2, 2.2), (c[0] + 1, c[1] - 7, 8.0, 3.0, 6.4)):
    for i in range(14): a, b_ = a0 + (a1 - a0) * i / 14, a0 + (a1 - a0) * (i + 1) / 14; s.face('concrete', [(u + math.cos(t) * q, v + math.sin(t) * q, R + 0.03) for t, q in ((a, r - 0.25), (b_, r - 0.25), (b_, r + 0.25), (a, r + 0.25))], 0x8a8783, (0, 0, 1))

H.bright, H.small, H.dots, H.ways = 0.44, 2.5, 1536, 16
finish(ground=None, zones={'a': (24, -38, 4, 42), 'b': (73, -38, 7, 46)}, power=1.3, free=box(-1.0, -78.4, 105.5, 1.0))
