"""Magaziin (Astelpaju 2b, Kvissentali), the household store by road 3, open to drive through (halls.py): in by its glass doors on the road's side
under the steel canopy, past the tills and between the shelves, out by the goods gate towards Astelpaju, or the other way (Martin, 27 Dec 2026:
"kvissentali magaziin to be drivable"). Its outline is the Land Board's of 2026, its front and the place of its doors Martin's photographs of
22 Nov 2026. No picture or plan of this shop's inside is public: how it looks is after the chain's own photographs of its other shops
(magaziin.ee/kauplused: white shelves with red price rails, red signs on the lattice beams, a pale polished floor, grey tills, balloons), what lies on
the shelves is painted (magaziinart.py), what stands where and the goods gate are made up.
u: along the road's front from its northern corner to the south; v: out of the house to the road (in it v is under 0).
Run: /tmp/bv/bin/python tools/tartu/blender/magaziin.py"""
import sys

from halls import *
sys.path.append(os.path.join(HERE, '..', '..', 'tln', 'blender'))
from insides import art, lay, paint
from magaziinart import R as ART

L, D = 40.4, 36.4
RED, BLUE, GREY, SLATE, PANEL = 0xd4202e, 0x2648c8, 0x9a9ca2, 0x34363b, 0xb9bcc2
art('magaziin'); parts.hold(0.3); H.bright = 0.5
begin('magaziin', (538.6, -155.09), (542.7, -114.9), [(0, 0), (L, 0), (L, -D), (0, -D)], 10.62, 15.6, 14.0, 17.2)
FL, CL, TOP, HIGH = H.floor, H.ceil, H.top, 18.9            # (HIGH: the raised red corner)
MAIN, WEDGE = 19.8, 14.76                                   # (the doors' middle; where the grey wedge ends)
ALMOST = lambda s: HIGH - 0.6 * s / WEDGE                   # (the wedge's sloping top)
W = front(20, 0); S = front(L, -10); N = front(0, -10); B = front(20, -D)
door('the road', (MAIN, 0), 6.6, 2.6); door('the goods gate', (L, -28.5), 6.4, 3.4, head=FL + 3.7, col=0x8d9097)

# ---------------------------------------------------------------- the hall: one room, its shelves in rows from the front to the back
hall(box(0.2, -D + 0.2, L - 0.2, -0.2), 'lit concrete', 0xc2c2bf, 0xe2e3e4, size=2.4, csize=2.6)
k = kit('in'); ROOM = [Line((0.12, -D + 0.12), (0.12, -0.12), (1, 0)), Line((0.12, -D + 0.12), (L - 0.12, -D + 0.12), (0, 1)), Line((L - 0.12, -D + 0.12), (L - 0.12, -0.12), (-1, 0)), Line((0.12, -0.12), (L - 0.12, -0.12), (0, -1))]
gate, way_in = [d for d in H.doors if d['name'] == 'the goods gate'][0], H.doors[0]
def walls_of(l, holes=()):
    x = 0.0
    for a, b, h in sorted(holes): inner(k, l, x, a, FL, CL, 'lit render', WHITE, 2.4); inner(k, l, a, b, h, CL, 'lit render', WHITE, 2.4, ()); x = b
    inner(k, l, x, l.L, FL, CL, 'lit render', WHITE, 2.4)
walls_of(ROOM[0]); walls_of(ROOM[1])
g = ROOM[2].at(L, -28.5); walls_of(ROOM[2], [(g - 3.3, g + 3.3, gate['head'])])
walls_of(ROOM[3], [(WEDGE, 24.0, way_in['head'])])

RACK, STEP = 0xe6e6e3, 0.42
def sign(l, s, y, t, w=None, o=0.0, both_=False):
    """A red board with white letters."""
    w = w or width(t, 0.24) + 0.5; l.block(k, 'lamp', s - w / 2, s + w / 2, o, o + 0.05, y, y + 0.46, 0xa81420, 'i' if not both_ else '', lit=True); letters(k, l, s, y + 0.12, t, 0.24, 0xfff6ee, o + 0.06, 'lamp', 0, BOLD, True); return w
def shelves(l, s0, s1, kinds, rows=5, deep=0.44, back=True):
    """White shelves with what the shop sells painted on them, a red rail with the prices before each board, a white foot."""
    top = FL + 0.2 + rows * STEP; n = max(1, round((s1 - s0) / 2.4)); w = (s1 - s0) / n
    l.block(k, 'lit render', s0, s1, 0, deep, FL, FL + 0.16, RACK, 'ib')
    if back: l.block(k, 'lit render', s0, s1, 0, 0.04, FL + 0.16, top + 0.1, RACK, 'ib')
    for i in range(n):
        for j in range(rows):
            y = FL + 0.2 + j * STEP; o = deep - 0.05 - (0.1 if j > 1 else 0.0); q = kinds[(i * 3 + j) % len(kinds)] if i % 2 == 0 else kinds[(i + j // 2) % len(kinds)]; a, b = s0 + i * w, s0 + (i + 1) * w
            paint(l, a + 0.02, b - 0.02, y, y + 0.38, ART[q], o - 0.03, lit=True, tint=(0xcdcac5, 0xd8d5d0)[j > 1]); paint(l, a, b, y - 0.05, y + 0.01, ART['rail'], o + 0.03, lit=True, tint=0xdcd6d2)
            k.face('lit render', [l.P(a, o - 0.03, y), l.P(b, o - 0.03, y), l.P(b, o + 0.03, y), l.P(a, o + 0.03, y)], RACK, (0, 0, 1)); k.face('lit render', [l.P(a, 0, y + 0.38), l.P(b, 0, y + 0.38), l.P(b, o - 0.03, y + 0.38), l.P(a, o - 0.03, y + 0.38)], RACK, (0, 0, 1))
    for x in [s0 + i * w for i in range(n + 1)]: l.block(k, 'lit render', x - 0.025, x + 0.025, 0, deep - 0.1, FL + 0.16, top + 0.1, RACK, 'b')
def balloons(u, v, y):
    for i, c in enumerate((RED, BLUE, 0xf4f4f2)): a = 0.6 + 2.1 * i; x, z, q = u + 0.17 * math.cos(a), v + 0.17 * math.sin(a), y + 0.1 * i; k.lathe('lit cloth', x, z, [(0.02, q), (0.11, q + 0.08), (0.17, q + 0.22), (0.13, q + 0.36), (0.0, q + 0.42)], c, 9, cap=False); k.bar('lit render', (u, v, y - 0.3), (x, z, q), 0.008, 0.008, 0xd8d8d8, 'az')
def offer(u, v, w=(0, 1), which='offer', y=FL + 2.45):
    """A price on a card over the goods, on a thin pole."""
    l = Line((u - 0.17 * w[1], v + 0.17 * w[0]), (u + 0.17 * w[1], v - 0.17 * w[0]), w); paint(l, 0, l.L, y, y + 0.48, ART[which], 0.01, lit=True, tint=0xe4e2de); m = Line((u - 0.17 * w[1], v + 0.17 * w[0]), (u + 0.17 * w[1], v - 0.17 * w[0]), (-w[0], -w[1])); paint(m, 0, m.L, y, y + 0.48, ART[which], 0.01, lit=True, tint=0xe4e2de)
    k.bar('lit metal', (u, v, y - 0.35), (u, v, y), 0.02, 0.02, STEEL, 'az')

# along the walls: shelves, over them the departments' red boards and the chain's grey pictures
def wallrow(l, a, b, names, kinds):
    n = len(names)
    for i, t in enumerate(names):
        p, q = a + (b - a) * i / n + 0.06, a + (b - a) * (i + 1) / n - 0.06; m = (p + q) / 2; shelves(l, p, q, kinds[i], 5, 0.5); sign(l, m, FL + 2.72, t, None, 0.1)
        for g, v in ((-1, f'view{1 + i % 3}'), (1, f'view{1 + (i + 1) % 3}')):
            x = m + g * (q - p) * 0.33
            if q - p > 6: l.block(k, 'lit render', x - 0.9, x + 0.9, 0, 0.04, FL + 2.7, FL + 3.8, 0x2c2c2f, 'i'); paint(l, x - 0.86, x + 0.86, FL + 2.74, FL + 3.76, ART[v], 0.05)
    both(l.p(a, 0.52), l.p(b, 0.52), l.n, CL - 0.02)
wallrow(ROOM[0], 0.4, 35.6, ['TÖÖRIISTAD', 'ELEKTER', 'AED', 'JALANÕUD'], (('tools', 'gloves', 'boxes'), ('boxes', 'tools', 'jars'), ('flowers', 'tubs', 'gloves', 'vases'), ('boots', 'boots', 'gloves')))
wallrow(ROOM[1], 0.8, 32.2, ['KODUTEKSTIIL', 'VOODIPESU', 'KÖÖK', 'NÕUD'], (('towels', 'cushions'), ('cushions', 'towels', 'towels'), ('jars', 'mugs', 'boxes'), ('mugs', 'vases', 'jars')))
s0, s1 = sorted((ROOM[2].at(L, -23.6), ROOM[2].at(L, -1.0))); wallrow(ROOM[2], s0, s1, ['MÄNGUASJAD', 'PEOKAUBAD', 'MAIUSTUSED'], (('toys', 'toys', 'boxes'), ('party', 'party', 'candles'), ('sweets', 'sweets', 'boxes')))
ROWS = [(8.6, ('lanterns', 'candles', 'vases', 'flowers'), 'KODU'), (13.6, ('shampoo', 'soap', 'shampoo', 'towels'), 'ILU JA PUHTUS'), (26.4, ('toys', 'party', 'boots', 'toys'), 'LASTELE'), (31.4, ('sweets', 'mugs', 'sweets', 'jars'), 'MAIUSTUSED')]
for i, (u, kinds, t) in enumerate(ROWS):                     # (the way from the doors to the back stays open between the second and the third)
    for j, (v0, v1) in enumerate(((-27.4, -19.8), (-17.6, -10.0))):
        for g in (-1, 1): shelves(Line((u, v0), (u, v1), (g, 0)), 0, v1 - v0, kinds[j:] + kinds[:j], 4)
        post(u, (v0 + v1) / 2, 0.46, (v1 - v0) / 2, FL + 2.0)
        for e, o in ((v1, 1), (v0, -1)): shelves(Line((u - 0.44, e), (u + 0.44, e), (0, o)), 0, 0.88, (kinds[(j + 2) % 4],), 4, 0.36)
        balloons(u, v1 - 0.2 if (i + j) % 2 else v0 + 0.2, FL + 2.3); [offer(u, v0 + (v1 - v0) * q, (0, 1), 'offer' if (i + j + n_) % 2 else 'offer2', FL + 2.2) for n_, q in enumerate((0.3, 0.7))]
    for o in (1, -1):
        q = Line((u - 1.5, -9.4 if o > 0 else -28.0), (u + 1.5, -9.4 if o > 0 else -28.0), (0, o)); w = sign(q, 1.5, FL + 3.3, t, 3.0); q.block(k, 'lamp', 0, 3.0, -0.02, 0, FL + 3.3, FL + 3.76, dim(RED, 0.7), 'o', lit=True)
        for s in (0.3, 2.7): k.bar('lit render', q.P(s, 0.03, FL + 3.76), q.P(s, 0.03, CL - 0.8), 0.015, 0.015, STEEL, 'az')
# white tables with offers by the way: jars and tubs, candles, sweets in a tower
for u, v, kinds in ((17.0, -13.5, ('jars', 'tubs')), (17.0, -23.5, ('candles', 'lanterns')), (23.0, -18.5, ('sweets', 'sweets'))):
    k.box('lit render', u - 0.5, u + 0.5, v - 1.2, v + 1.2, FL, FL + 0.55, 0xf0efec, 'b'); post(u, v, 0.55, 1.25, FL + 1.1)
    for y, d, e in ((0.55, 0.42, 1.1), (0.95, 0.24, 0.72)):
        for l in (Line((u - d, v - e), (u - d, v + e), (-1, 0)), Line((u + d, v - e), (u + d, v + e), (1, 0))): paint(l, 0, l.L, FL + y, FL + y + 0.4, ART[kinds[y > 0.6]], 0.0, 2.4, lit=True, tint=0xd8d5d0)
        for l in (Line((u - d, v - e), (u + d, v - e), (0, -1)), Line((u - d, v + e), (u + d, v + e), (0, 1))): paint(l, 0, l.L, FL + y, FL + y + 0.4, ART[kinds[y > 0.6]], 0.0, 2.4, lit=True, tint=0xd8d5d0)
        k.face('lit render', [(u - d, v - e, FL + y + 0.4), (u + d, v - e, FL + y + 0.4), (u + d, v + e, FL + y + 0.4), (u - d, v + e, FL + y + 0.4)], 0xb9b4ac, (0, 0, 1))
    offer(u, v, (0, 1), 'offer2', FL + 1.75)
# garden chairs in stacks on pallets by the gate, plants beside them
for i, c in enumerate((0x4fa04a, 0x2f7fc0, 0xe07a34, 0xc4313a)):
    u, v = 33.0 + 1.0 * i, -34.6; k.box('lit wood', u - 0.42, u + 0.42, v - 0.42, v + 0.42, FL, FL + 0.13, 0xb8935f, 'b')
    for j in range(7):
        y = FL + 0.55 + 0.13 * j; e = dim(c, 0.86 + 0.04 * (j % 3)); k.box('lit render', u - 0.24, u + 0.24, v - 0.2 + 0.02 * j, v + 0.24 + 0.02 * j, y, y + 0.035, e); k.face('lit render', [(u - 0.23, v - 0.2 + 0.02 * j, y), (u + 0.23, v - 0.2 + 0.02 * j, y), (u + 0.21, v - 0.32 + 0.02 * j, y + 0.45), (u - 0.21, v - 0.32 + 0.02 * j, y + 0.45)], e, (0, 1, 0.2)); k.face('lit render', [(u - 0.23, v - 0.21 + 0.02 * j, y), (u + 0.23, v - 0.21 + 0.02 * j, y), (u + 0.21, v - 0.33 + 0.02 * j, y + 0.45), (u - 0.21, v - 0.33 + 0.02 * j, y + 0.45)], e, (0, -1, -0.2))
    for a in (-0.22, 0.22):
        for b in (-0.18, 0.22): k.bar('lit render', (u + a, v + b, FL + 0.13), (u + a * 0.92, v + b * 0.92, FL + 0.56), 0.035, 0.035, dim(c, 0.8), 'az')
post(34.5, -34.6, 2.0, 0.5, FL + 1.6); plant(k, 37.8, -32.6, 1.5); plant(k, 38.6, -34.6, 1.3)
# two rails of clothes between the shelves and the wall by the doors
for u, v in ((1.55, -31.0), (1.55, -4.0)): rack(k, u, v, (0, 1), 2.6); post(u, v, 0.3, 1.35, FL + 1.6)
# the tills to the south of the doors: grey, a belt, a screen on a stalk, blue baskets; trolleys to the north
for i, u in enumerate((26.6, 29.4, 32.2)):
    l = Line((u, -6.6), (u, -3.6), (1, 0)); l.block(k, 'lit render', 0, 3.0, -0.4, 0.4, FL, FL + 0.86, 0x7f868b, 'b'); l.block(k, 'lit metal', -0.03, 3.03, -0.43, 0.43, FL + 0.86, FL + 0.92, 0xb4babd); l.block(k, 'lit render', 0.1, 1.9, -0.3, 0.3, FL + 0.92, FL + 0.94, 0x2d2f33, 'b'); post(u, -5.1, 0.45, 1.5, FL + 1.4)
    l.block(k, 'lit render', 2.1, 2.75, -0.2, 0.2, FL + 0.92, FL + 1.06, 0x3a3d42, 'b'); k.bar('lit render', l.P(2.4, 0, FL + 1.06), l.P(2.4, 0, FL + 1.35), 0.05, 0.05, 0x3a3d42, 'az'); l.block(k, 'lit render', 2.2, 2.62, -0.05, -0.02, FL + 1.3, FL + 1.62, 0x2d2f33); l.sheet(k, 'lamp', 2.23, 2.59, FL + 1.33, FL + 1.59, 0x9fc0d8, -0.015); l.block(k, 'lit paint', 0, 3.0, 0.4, 0.41, FL + 0.12, FL + 0.2, RED, 'i')
    m = Line((u - 0.75, -4.1), (u - 0.05, -4.1), (0, 1)); k.bar('lit metal', (u - 0.4, -4.1, FL + 0.9), (u - 0.4, -4.1, FL + 2.5), 0.05, 0.05, STEEL, 'az'); sign(m, 0.35, FL + 2.5, str(i + 1), 0.6, 0.02)
    for j in range(6): k.box('lit render', u - 0.27, u + 0.27, -7.15, -6.78, FL + 0.05 + 0.12 * j, FL + 0.15 + 0.12 * j, dim(0x2f62b0, 0.85 + 0.1 * (j % 2)))
q = Line((27.4, -3.0), (31.4, -3.0), (0, -1)); sign(q, 2.0, FL + 3.3, 'KASSA', 2.2)
for i in range(6):
    u = 6.6 + i * 0.42; k.box('lit metal', u, u + 0.06, -3.0, -2.2, FL + 0.3, FL + 1.0, 0xb9bec3); k.box('lit metal', u, u + 0.4, -3.0, -2.2, FL + 0.94, FL + 1.0, RED if i % 2 else 0xb9bec3); k.box('lit metal', u, u + 0.4, -3.0, -2.96, FL + 0.4, FL + 0.94, 0xb9bec3); k.box('lit metal', u, u + 0.4, -2.24, -2.2, FL + 0.4, FL + 0.94, 0xb9bec3)
post(7.8, -2.6, 1.4, 0.45, FL + 1.1)
# what holds the roof: white lattice beams across the room, the lines of light hung under them
for u in (3.6, 36.4): column(k, u, -18.7, 0.18, 0xe3e4e5)
for v in np.arange(-35, -1, 5.6):
    for y in (CL - 0.06, CL - 0.78): k.bar('lit render', (0.3, v, y), (L - 0.3, v, y), 0.11, 0.09, 0xe8e9ea, 'az')
    n = 20
    for i in range(n):
        x = lambda j: 0.3 + (L - 0.6) * j / (2 * n); k.bar('lit render', (x(2 * i), v, CL - 0.1), (x(2 * i + 1), v, CL - 0.76), 0.045, 0.045, 0xe0e2e4, 'az'); k.bar('lit render', (x(2 * i + 1), v, CL - 0.76), (x(2 * i + 2), v, CL - 0.1), 0.045, 0.045, 0xe0e2e4, 'az')
for u in (3.4, 6.4, 11.1, 16.0, 20.0, 24.0, 28.9, 33.9, 37.2):
    for v0, v1 in ((-34.6, -29.8), (-28.8, -24.2), (-23.2, -18.6), (-17.6, -13.0), (-12.0, -7.4), (-6.4, -1.4)): strip(k, (u, v0), (u, v1), CL - 0.84, 0.12, 0.72)

# ---------------------------------------------------------------- outside
s = kit('shell'); G0 = 9.0
def slats(l, a, b, y0, y1, col, bar, step=0.5, deep=0.05, w=0.09):
    skin(l, 'metal', a, b, y0, y1, col, vary=0.03); f = kit('fine')
    n = max(1, round((b - a) / step))
    for i in range(n): x = a + (b - a) * (i + 0.5) / n; l.block(f, 'metal', x - w / 2, x + w / 2, 0, deep, y0, y1, bar, 'itb')
# (seen from the road the front reads from the north, on the left, to the south)
u_ = lambda u: W.at(u, 0); sp = lambda a, b: sorted((u_(a), u_(b)))
a, b = sp(WEDGE, 24.4); glassfront(W, a, b, 14.15, bay=1.05, foot=0.6); W.sheet(s, 'glass', a, b, 14.15, TOP - 0.2, 0x55657a)
for x in np.arange(a, b + 0.01, (b - a) / 9): W.block(s, 'paint', x - 0.035, x + 0.035, 0, 0.08, 14.15, TOP - 0.2, BLACK, 'itb')
W.block(s, 'metal', a, b, 0, 0.1, TOP - 0.2, TOP, SLATE, 'iaz')
a, b = sp(24.4, 28.1); slats(W, a, b, FL, TOP, 0x2c2e33, 0x43464d)
a, b = sp(28.1, L); slats(W, a, b, FL, 13.8, 0x2c2e33, 0x43464d); W.block(s, 'paint', a, b, 0, 0.12, 13.8, TOP, PANEL, 'i')
letters(s, W, u_(34.25), 14.2, 'MAGAZIIN', 1.95, RED, 0.14, 'lamp', 0.1, HEAVY, side=0x8f1a24)
# the wedge at the northern end: grey with its slats, red under a diagonal at the corner, the opening hours on it
def slope_wall(l, part, pts, col, o=0.0):                    # (a plate with a sloping top, cut in upright stripes)
    for (p, y0, y1), (q, z0, z1) in zip(pts, pts[1:]): l_ = [l.P(u_(p), o, y0), l.P(u_(q), o, z0), l.P(u_(q), o, z1), l.P(u_(p), o, y1)]; s.face(part, l_, col, l.N)
diag = lambda x: 18.4 - (x - 1.45) * 0.95                    # (the red's edge)
slope_wall(W, 'metal', [(x, FL, ALMOST(x)) for x in np.linspace(0, WEDGE, 9)], GREY)
fine = kit('fine')
for x in np.arange(0.5, WEDGE, 0.5):
    y0 = max(FL, diag(x) if x > 1.45 else 99)
    if x > 1.5 and ALMOST(x) - y0 > 0.2: p, q = sorted((u_(x), u_(x + 0.12))); W.block(fine, 'metal', p, q, 0, 0.06, y0, ALMOST(x), 0x6d7076, 'itb')
slope_wall(W, 'paint', [(0, FL, ALMOST(0)), (0.7, FL, ALMOST(0.7)), (1.45, FL, 18.4), (4.0, FL, diag(4.0)), (6.5, FL, diag(6.5)), (8.4, FL, diag(8.4))], RED, 0.03)
for t, y in (('E-R  9-19', 14.5), ('L-P  9-17', 13.55)): letters(s, W, u_(2.95), y, t, 0.56, 0xffffff, 0.06, 'paint', 0, BOLD)
back_ = Line((0, -0.5), (WEDGE, -0.5), (0, -1)); s.face('metal', [back_.P(0, 0, TOP - 0.2), back_.P(WEDGE, 0, TOP - 0.2), back_.P(WEDGE, 0, ALMOST(WEDGE)), back_.P(0, 0, HIGH)], GREY, back_.N)
s.face('metal', [(0, 0.04, HIGH), (WEDGE, 0.04, ALMOST(WEDGE)), (WEDGE, -0.5, ALMOST(WEDGE)), (0, -0.5, HIGH)], CAP, (0, 0, 1))
s.face('metal', [(WEDGE, 0.0, TOP - 0.2), (WEDGE, -0.5, TOP - 0.2), (WEDGE, -0.5, ALMOST(WEDGE)), (WEDGE, 0.0, ALMOST(WEDGE))], GREY, (1, 0, 0)); s.face('paint', [(0, 0, TOP - 0.2), (0, -0.5, TOP - 0.2), (0, -0.5, HIGH), (0, 0, HIGH)], RED, (-1, 0, 0))
# the blue triangle of perforated sheet standing before the wedge on its thin legs
T0, T1, YB, YT = 3.1, WEDGE, FL + 0.25, 18.45; edge = lambda x: YB + (YT - YB) * (x - T0) / (T1 - T0)
cols = np.linspace(T0, T1, 25); rows = np.arange(YB, YT, 0.49)
for x0, x1 in zip(cols, cols[1:]):                           # (holes would be a picture's work: small plates in two blues, and a violet one here and there, read the same)
    for y0 in rows:
        y1 = y0 + 0.49; a_, b_ = min(y1, max(y0, edge(x0))), min(y1, max(y0, edge(x1)))
        if b_ - y0 < 0.02: continue
        c = dim(mixed(BLUE, 0x7d2f8e, 0.4 if rnd.random() < 0.1 else 0.1 * rnd.random()), 0.94 + 0.12 * rnd.random())
        for o, n in ((0.66, W.N), (0.63, W.I)): s.face('paint', [(x0, o, y0), (x1, o, y0), (x1, o, b_), (x0, o, a_)], c, n)
s.bar('paint', (T0, 0.645, YB), (T1, 0.645, YB), 0.09, 0.09, dim(BLUE, 0.75)); s.bar('paint', (T1, 0.645, YB), (T1, 0.645, YT), 0.09, 0.09, dim(BLUE, 0.75)); s.bar('paint', (T0, 0.645, YB), (T1, 0.645, YT), 0.09, 0.09, dim(BLUE, 0.75))
for x in (6.0, 10.4, T1 - 0.1): s.bar('metal', (x, 0.645, edge(x) - 0.4), (x, 0.0, edge(x) - 0.4), 0.07, 0.07, STEEL)
wall((T0, 0.7), (T1, 0.7), (0, 1), 13.5)
# the canopy over the doors: its posts and crossed braces stand at its two ends, and none before the doors (in life there are some in the middle too)
c0, c1, dp, y = 15.0, 24.6, 4.2, FL + 3.75
s.box('metal', c0, c1, 0, dp, y, y + 0.24, 0x8b8e94)
for u in (c0 + 0.1, c1 - 0.1):
    for v in (0.35, dp - 0.12): s.box('metal', u - 0.06, u + 0.06, v - 0.06, v + 0.06, 9.9, y, 0x5c5f66, 'tb')
    for p, q in ((9.95, y - 0.1), (y - 0.1, 9.95)): s.bar('metal', (u, 0.35, p), (u, dp - 0.12, q), 0.06, 0.06, 0x5c5f66)
    post(u, dp / 2 + 0.1, 0.12, dp / 2, y)
H.roofs.append(dict(p=[(c0, 0), (c1, 0), (c1, dp), (c0, dp)], y=y + 0.24)); H.under.append((box(c0, 0, c1, dp), y - 0.1))
for x in np.arange(c0 + 0.6, c1 - 0.3, 1.2): s.face('lamp', [(x, 1.6, y - 0.01), (x + 0.5, 1.6, y - 0.01), (x + 0.5, 1.75, y - 0.01), (x, 1.75, y - 0.01)], 0xfff3df, (0, 0, -1), lit=True)
# the low wall with its bed before the triangle (what grows in it is the place's own, src/world/astelpaju.js), the bicycle stands beyond the canopy
s.box('concrete', 3.6, 14.4, 1.85, 2.15, 9.6, 10.92, 0xc9c9c6, 'b'); s.box('concrete', 3.6, 3.9, 0.75, 1.85, 9.6, 10.92, 0xc9c9c6, 'b'); s.box('concrete', 14.1, 14.4, 0.75, 1.85, 9.6, 10.92, 0xc9c9c6, 'b')
s.face('concrete', [(3.9, 0.7, 10.8), (14.1, 0.7, 10.8), (14.1, 1.85, 10.8), (3.9, 1.85, 10.8)], 0x5f7a55, (0, 0, 1)); post(9.0, 1.45, 5.4, 0.72, 10.92)
for x in np.arange(25.6, 27.9, 0.75):
    for v in (0.9, 1.75): s.bar('metal', (x, v, 10.2), (x, v, 11.25), 0.05, 0.05, 0x9fa2a8)
    s.bar('metal', (x, 0.9, 11.25), (x, 1.75, 11.25), 0.05, 0.05, 0x9fa2a8)
post(26.7, 1.35, 1.2, 0.5, 11.3)
# the plain sides: dark slats over a concrete foot; the goods gate's roller door is up, a lamp over it
for l in (S, B, N):
    x = 0.0
    for d in [d for d in H.doors if d['line'] is l]:
        a, b = d['s'] - d['w'] / 2, d['s'] + d['w'] / 2; slats(l, x, a, FL + 0.3, TOP, 0x3d4046, 0x4f525a, 0.9); skin(l, 'concrete', x, a, G0 - 0.6, FL + 0.3, 0xc9c9c6, 0.04); x = b
        slats(l, a, b, d['head'], TOP, 0x3d4046, 0x4f525a, 0.9); portal(d, SLATE); l.block(s, 'metal', a, b, -0.45, -0.05, d['head'] - 0.02, d['head'] + 0.5, 0xb4b7bb, 'azt')
        l.block(s, 'lamp', d['s'] - 0.5, d['s'] + 0.5, 0.02, 0.2, d['head'] + 0.25, d['head'] + 0.4, 0xfff1d8, 'i', lit=True)
    slats(l, x, l.L, FL + 0.3, TOP, 0x3d4046, 0x4f525a, 0.9); skin(l, 'concrete', x, l.L, G0 - 0.6, FL + 0.3, 0xc9c9c6, 0.04)
a, b = sorted((N.at(0, 0), N.at(0, -0.7))); N.block(s, 'paint', a, b, 0, 0.06, FL + 0.3, HIGH - 0.2, RED, 'i')
for p, q in ((0, WEDGE), (24.4, L)): a, b = sp(p, q); skin(W, 'concrete', a, b, G0, FL + 0.02, 0xc9c9c6, 0.05)
roof([(0, 0), (L, 0), (L, -D), (0, -D)], TOP - 0.35, TOP + 0.02, 0x85888d, 0x9a9da3)
for u, v in ((9, -12), (9, -25), (30, -12), (30, -25), (20, -31)): s.box('metal', u, u + 1.8, v, v + 1.3, TOP - 0.35, TOP + 0.5, 0xb9bec3, 'b')
for u in (15, 25): s.box('glass', u, u + 1.4, -21, -15, TOP - 0.35, TOP + 0.05, 0x8fa6b8, 'b')
finish(ground=10.3)
