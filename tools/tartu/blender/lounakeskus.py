"""Lõunakeskus (Ringtee 75), its eastern house, open to drive through (halls.py): the long street behind the front shops, the slanting one past Coop to
the back street with the cinema's foyer, the ice hall with its rink at the western end, and behind the house the car park on two decks with its ramp. One
drives in by the two portals on the front, through Coop from the east, from the lower parking level under the deck and from the yard behind.
Heights and outlines are read from the Land Board's laser flight of 2024, looks from street photographs and the slanted air photos; none of them is in
the repository. The names over its doors are the ones that hang there. Its neighbour to the west (Rimi's side) stays the map's.
u: along the front to the west; v: out over the car park before it, so the house lies at -v.
Run: /tmp/bv/bin/python tools/tartu/blender/lounakeskus.py"""
from real import *
from shapely.geometry import LineString

FL, CL, FR, BAND, LOWR, HI = 41.0, 45.0, 47.2, 50.1, 47.9, 52.7
CARLITO = '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
MAROON, SOOT, YELLOW, RED, INKY, TAR, ASHY, SNOW, FROST = 0x5a4540, 0x3c3a3e, 0xe0b23e, 0xd0453c, 0x2b2b30, 0x5b5b63, 0x8f8d90, 0xeeece8, 0xd9dfe6
OUT = [(-72, -10.4), (-36.5, -10.4), (-36.5, 0), (108.3, 0), (108.3, -21.5), (189.4, -21.5), (189.4, -60), (108.3, -60), (108.3, -107), (96.8, -118.4), (96.8, -137.9), (-34, -137.9), (-34, -139.5), (-75.5, -139.5), (-75.5, -119.5), (-72, -119.5)]
begin('lounakeskus', (-1055.0, 5373.8), (-1145.9, 5327.2), OUT, FL, CL, FL + 3.4, FR)
corner, step, north, link, iceN, iceW, iceS, link2, slant, west, south = (front(*p) for p in ((-50, -10.4), (-36.5, -5), (40, 0), (108.3, -10), (150, -21.5), (189.4, -40), (150, -60), (108.3, -80), (102, -112.7), (96.8, -128), (40, -137.9)))
hotelS, hotelE, hotelN, east = (front(*p) for p in ((-55, -139.5), (-75.5, -130), (-74, -119.5), (-72, -60)))
s, fine = kit('shell'), kit('fine'); H.fat = 2.1
def span(l, *us): return sorted(l.at(*((u, l.a[1]) if abs(l.d[0]) > 0.5 else (l.a[0], u))) for u in us)
def zed(u): return 'a' if u < 37 else 'b'

looks(APRANGA='white', CCC='white', KALEV='wood', VAPIANO='wood', PEPCO=0x3f64a8, SPORTLAND='black', TALUTURG='wood', JYSK='white'); FRONT['H&M'] = SNOW; FRONT['APOLLO KINO'] = INKY; FRONT['LINDEX'] = 0xc8453c
# ---------------------------------------------------------------- the ways in
D1 = door('the eastern portal', (-26.3, 0), 6.8, 3.2); D2 = door('the western portal', (99.4, 0), 6.8, 3.2)
D3 = door('the lower parking level', (-4, -137.9), 6.8, 2.6); D4 = door('Coop, from the east', (-72, -53.5), 6.2, 3.0); D5 = door('the yard behind', (86, -137.9), 6.8, 7.0)

# ---------------------------------------------------------------- the ways inside: (outline, ceiling, the height its windows under the roof begin and end at, which walls have them)
TILE = lambda i, j: (0xb4b2ae, 0xaeaca8, 0xbab8b4)[(i * 2 + j) % 3]      # (polished grey stone under a dark ceiling)
NIGHT = 0x3b3b40
WAYS = []
def way(poly, cy=None, sky=None, side=None, col=TILE, part='lit slabs', size=2.2, ceil=NIGHT, strip_=None):
    """A stretch of street under a ceiling of its own height; what stands between its shops' ceilings and that is laid by `uppers`."""
    q = Polygon(poly) if not hasattr(poly, 'area') else poly
    for z, half in (('a', box(-100, -200, 37, 10)), ('b', box(37, -200, 200, 10))):
        c = q.intersection(half)
        if c.is_empty or c.area < 0.1: continue
        with zone(z): hall(c, part, col, None, size=size)
        with zone(z), level(FL, cy or CL): hall(c, None, ceil=ceil, csize=2.4)
    WAYS.append((q, cy or CL, sky, side)); return q
DL, DR = (lambda v: -24 + (-21 - v) / 63 * 8.5), (lambda v: -14 + (-21 - v) / 63 * 8)
FC, DC, BC = 46.5, 47.0, 47.0                                            # (dark ceilings hung well under the roofs; the windows up there are seen from outside alone)
FS = way(unary_union([box(-46, -21, 103.5, -13), box(-46, -13.01, -36.5, -10.4)]), FC)
DG = way([(DL(-21), -21), (DR(-21), -21), (DR(-25), -25), (DL(-25), -25)], FC); DG2 = way([(DL(-25), -25), (DR(-25), -25), (DR(-84), -84), (DL(-84), -84)], DC)
BS = way([(DL(-84), -84), (103.5, -84), (103.5, -92), (DL(-84), -92)], BC)
P1 = way(box(-30, -13, -22.6, 0)); P2 = way(box(95.5, -13, 103.5, 0)); WL = way(box(95.5, -84, 103.5, -21)); P3 = way(box(-8, -137.9, 0, -92)); P5 = way(box(82, -137.9, 90, -92))
I1 = way(box(103.5, -34, 108.3, -26)); I2 = way(box(103.5, -57, 108.3, -49))
CO = way([(-71.9, -69), (DL(-69), -69), (DL(-38), -38), (-71.9, -38)], None, col=lambda i, j: 0xe2ded6 if (i + j) % 2 else 0xdad6cd, ceil=WHITE)
LAN = box(96.6, -33, 102.4, -27); H.holes.append(LAN)

def uppers():
    """The walls over the shops: from the lower ceiling beside a way up to its own, with a band of windows where it stands over the roofs."""
    for q, cy, sky, side in WAYS:
        if cy < CL + 0.1: continue
        P = [p for p in q.exterior.coords[:-1]]; P = P if area(P) < 0 else P[::-1]
        for l in sides(P):
            n = max(1, round(l.L / 1.0)); low = [max([c for r, c, *_ in WAYS if r is not q and r.contains(Point(l.p(l.L * (i + 0.5) / n, 0.2)))], default=CL) for i in range(n)]; i = 0
            for j in range(1, n + 1):
                if j < n and low[j] == low[i]: continue
                a, b, y = l.L * i / n, l.L * j / n, low[i]; i = j
                if y > cy - 0.05: continue
                cuts = [a, *[x for x in ([l.at(37, l.a[1])] if abs(l.d[0]) > 0.9 else []) if a + 0.1 < x < b - 0.1], b]; inn = Line(l.a, l.b, l.I[:2])
                for p, r in zip(cuts, cuts[1:]):
                    k = kit('in', zed(l.p((p + r) / 2)[0]))
                    if sky and side(l) and r - p > 3 and y < sky[0]:
                        inner(k, inn, p, r, y, sky[0], 'lit render', WHITE, 2.4, ()); inner(k, inn, p, r, sky[1], cy, 'lit render', WHITE, 2.4, ()); m = max(1, round((r - p) / 2.4))
                        for t in range(m):
                            x0, x1 = p + (r - p) * t / m, p + (r - p) * (t + 1) / m; inn.sheet(k, 'lamp', x0, x1, *sky, lambda u, v, w: mixed(0xf3cdc9, 0xb9c4ea, (w - sky[0]) / (sky[1] - sky[0])), -0.12, True)
                            inn.block(k, 'lit render', x0 - 0.05, x0 + 0.05, -0.12, 0.04, *sky, SNOW, 'itb'); H.lamps.append((*l.p((x0 + x1) / 2, -0.5), (sky[0] + sky[1]) / 2, 1.7))
                    else: inner(k, inn, p, r, y, cy, 'lit render', NIGHT, 2.4, ())
uppers()
# the lantern over the western street, open to the sky
for l in sides([(96.6, -33), (96.6, -27), (102.4, -27), (102.4, -33)]):
    i_ = Line(l.a, l.b, l.I[:2]); inner(kit('in', 'b'), i_, 0, l.L, CL, 48.6, 'lit render', WHITE, 1.6, (5.2,))
tiles(kit('in', 'b'), 'lamp', LAN, 48.6, 1.45, lambda i, j: mixed(0xc6cdea, 0xf0cfd6, 0.5 + 0.5 * math.sin(i * 0.9 + j)), -1, lit=True); H.lamps += [(u, v, 48.0, 6.0) for u in (98, 101) for v in (-31.5, -28.5)]

# ---------------------------------------------------------------- the shops
E_, W_ = 'shop', 'wall'
with zone('a'):
    Shop([(-36.4, -13), (-30, -13), (-30, -0.1), (-36.4, -0.1)], 'cafe', 'REVAL CAFÉ', 0x8a4a4e, looks=(E_, E_, '', 'plain'), air=2.0, size=0.4)
    arcade(((-22.6, -13), (32.4, -13)), ((-22.6, -0.1), (32.4, -0.1)), [(11, 'food', 'KALEV', 0x7a5a8a), (15, 'beauty', 'ILU', 0x3f4a66), (14, 'shoes', 'SALAMANDER', 0x4f8a5f), (15, 'clothes', 'APRANGA', 0x4b4950)], ends=(E_, W_), back='', air=2.0)
    Shop([(-46, -10.5), (-46, -20.9), (-71.9, -20.9), (-71.9, -10.5)], 'clothes', 'H&M', SNOW, ink=0xc8322e, looks=(E_, W_, W_, ''), size=0.9, air=2.2)
    Shop([(-46, -21), (DL(-21), -21), (DL(-31), -31), (-46, -31)], 'clothes', 'LINDEX', RED, looks=(E_, E_, W_, W_), size=0.7, air=2.0)
    arcade(((DR(-21), -21), (41, -21)), ((DR(-31), -31), (41, -31)), [(14, 'cafe', 'VAPIANO', 0xa8434a), (13, 'clothes', 'NEW YORKER', INKY), (14, 'sport', 'SPORTLAND', 0xb8443f), (14, 'shoes', 'CCC', 0xd99a3e)], ends=(E_, W_), air=2.0)
    Shop([(DL(-31), -31), (DL(-38), -38), (-31, -38), (-31, -31)], 'pharmacy', 'BENU', 0x5a9a5f, looks=(E_, 'plain', W_, W_))
    Shop([(DL(-69), -69), (DL(-84), -84), (-28, -84), (-28, -69)], 'toys', 'JUKU', 0xd88a4a, looks=(E_, 'posters', W_, 'plain'), size=0.7, air=2.0)
    arcade(((DR(-31), -31), (DR(-74), -74)), ((-1.4, -31), (4, -74)), [(12, 'phones', 'TELIA', 0x7a4fa0), (17, 'books', 'RAHVA RAAMAT', 0x8d3f4e), (14, 'home', 'JYSK', 0x3f5f9f)], ends=(W_, W_), air=2.0)
    arcade(((DR(-84), -84), (37, -84)), ((DR(-74), -74), (37, -74)), [(13, 'clothes', 'TAKKO', 0xd9a63a), (15, 'phones', 'EURONICS', 0x3f5f9f), (15, 'home', 'TALUTURG', 0x6f8a4f)], ends=(E_, W_), air=2.0)
    Shop([(DL(-84), -92), (-8, -92), (-8, -102.9), (DL(-84), -102.9)], 'food', 'R-KIOSK', 0x3f64a8, looks=(E_, E_, W_, W_))
    arcade(((0, -92), (40, -92)), ((0, -102.9), (40, -102.9)), [(13, 'pharmacy', 'APOTHEKA', 0x3f8f7a), (13, 'beauty', 'KALLIS', 0xb0728c), (14, 'home', 'KODUMAAILM', 0x8a6f5a)], ends=(E_, W_), air=2.0)
    arcade(((-8, -103), (-8, -137.5)), ((-16, -103), (-16, -137.5)), [(10, 'beauty', 'JUUKSUR', 0x7f7fa8), (12, 'phones', 'IT HOOLDUS', 0x5b7fa8), (12, 'toys', 'LEMMIK', 0xcf9a5a)], ends=(W_, W_), air=2.0)
    plainwall(kit('in'), Line((0, -103), (0, -137.8), (-1, 0)), 'posters'); greenwall(kit('in'), Line((DL(-84), -84), (DL(-84), -92), (1, 0)), 0, 8, FL, CL, 'LÕUNAKESKUS'); both((DL(-84), -84), (DL(-84), -92), (1, 0), CL)
with zone('b'):
    arcade(((32.4, -13), (95.5, -13)), ((32.4, -0.1), (95.5, -0.1)), [(17, 'clothes', 'MONTON', 0x8d6f95), (14, 'phones', 'ELISA', 0x4f5f9a), (17, 'sport', 'RADEMAR', 0x3f6a9a), (15, 'shoes', 'DEICHMANN', 0x4f9a72)], ends=(W_, E_), back='', air=2.0)
    arcade(((41, -21), (95.5, -21)), ((41, -31), (95.5, -31)), [(14, 'clothes', 'SINSAY', 0xc07f92), (13, 'home', 'PEPCO', 0x3f64a8), (14, 'clothes', 'RESERVED', INKY), (13, 'beauty', 'DOUGLAS', 0x4a8f8a)], ends=(W_, E_), air=2.0)
    arcade(((95.5, -31), (95.5, -74)), ((85.6, -31), (85.6, -74)), [(14, 'shoes', 'ABC KING', 0xc0564c), (15, 'clothes', 'DENIM DREAM', 0x3f5478), (14, 'toys', 'MÄNGUD', 0xd39a4e)], ends=(W_, W_), air=2.0)
    arcade(((37, -84), (95.5, -84)), ((37, -74), (95.5, -74)), [(15, 'sport', 'MATKASPORT', 0x4f7a5a), (15, 'clothes', 'BASTION', 0xa3543f), (14, 'home', 'KANGADZUNGEL', 0x9a6f8a), (14, 'cafe', 'HESBURGER', 0xc0484c)], ends=(W_, E_), air=2.0)
    Shop([(40, -92), (59, -92), (59, -102.9), (40, -102.9)], 'lockers', 'MY FITNESS', 0xe0563e, looks=(E_, W_, W_, W_), size=0.7)
    Shop([(59, -92), (82, -92), (82, -102.9), (59, -102.9)], 'cafe', 'APOLLO KINO', RED, looks=(E_, E_, W_, W_), size=0.9, floor=0x7a4a55, air=2.0)
    Shop([(90, -92), (103.5, -92), (103.5, -102.9), (90, -102.9)], 'desk', 'POSTKONTOR', 0xd99a3e, looks=(E_, W_, W_, E_), air=2.0)
    Shop([(82, -103), (82, -119), (73, -119), (73, -103)], 'home', 'MÖÖBEL', 0x7a6a5a, looks=(E_, W_, W_, W_), air=2.0)
    for a, c, n, look in (((82, -119), (82, -137.8), (1, 0), 'wood'), ((90, -103), (90, -137.8), (-1, 0), 'posters'), ((103.5, -26), (108.3, -26), (0, -1), 'wood'), ((103.5, -34), (108.3, -34), (0, 1), 'plain'), ((103.5, -49), (108.3, -49), (0, -1), 'plain'), ((103.5, -57), (108.3, -57), (0, 1), 'wood')): plainwall(kit('in'), Line(a, c, n), look)
    slatstand(kit('in'), Line((103.5, -84), (103.5, -92), (-1, 0)), 0, 8, FL, CL, name='VAHVEL'); both((102.9, -84), (102.9, -92), (-1, 0), CL)
    Shop([(103.5, -0.1), (103.5, -13), (108.2, -13), (108.2, -0.1)], 'cafe', 'KOHVIK', 0x7a5a48, looks=(E_, W_, W_, ''))
    Shop([(103.5, -13), (103.5, -26), (108.2, -26), (108.2, -13)], 'beauty', 'SALONGIKAUP', 0xb0728c, looks=(E_, '', W_, W_))
    Shop([(103.5, -34), (103.5, -49), (108.2, -49), (108.2, -34)], 'cafe', 'JÄÄHALLI KOHVIK', 0x4f7f9f, looks=(E_, '', E_, ''), size=0.5)
    arcade(((103.5, -57), (103.5, -84)), ((108.2, -57), (108.2, -84)), [(13, 'pharmacy', 'OPTIKA', 0x5b7fa8), (14, 'phones', 'PARANDUS', 0x5f9466)], ends=(W_, W_))

# Coop: rows of shelves one may drive between, cold counters along its walls, the tills by the slanting street, its name over the opening there
with zone('a'):
    k = kit('in'); mouth = Line((DL(-38), -38), (DL(-69), -69), (1, 0))
    for i, u in enumerate(np.arange(-66.2, -30, 5.2)):
        for v0, v1 in ((-47.9, -40.6), (-66.4, -59.1)): gondola(k, (u, v0), (u, v1), ('food', 'food', 'home', 'food', 'beauty', 'food', 'toys', 'food')[i % 8], 4); post(u, (v0 + v1) / 2, 0.45, (v1 - v0) / 2, FL + 2.0)
    for a, c, n in (((-71.8, -38.1), (DL(-38) - 0.6, -38.1), (0, -1)), ((-71.8, -68.9), (DL(-69) - 0.6, -68.9), (0, 1)), ((-71.8, -68.4), (-71.8, -57.6), (1, 0)), ((-71.8, -49.4), (-71.8, -38.6), (1, 0))):
        l = Line(a, c, n); n_ = max(1, round(l.L / 9))
        for i in range(n_): p, q = l.L * i / n_ + 0.15, l.L * (i + 1) / n_ - 0.15; shelf(k, l, p, q, 'food', 0.6, 5); l.block(k, 'lit paint', p, q, 0.0, 0.5, FL + 2.45, FL + 3.0, (0x4f7fb4, 0x6f9a5f, 0xc9645a, 0xd9a84e)[i % 4], 'ib'); letters(k, l, (p + q) / 2, FL + 2.58, ('LEIB', 'PIIM', 'LIHA', 'PUUVILJAD', 'JOOGID')[i % 5], 0.28, 0xfff6e6, 0.52, 'lamp', 0, BOLD, True)
        both(*(l.p(x, 0.62) for x in (0, l.L)), l.n, CL - 0.02)
    for a, c, n, y0 in (((-71.8, -38.05), (DL(-38), -38.05), (0, -1), FL), ((-71.8, -68.95), (DL(-69), -68.95), (0, 1), FL), ((-71.85, -69), (-71.85, -56.7), (1, 0), FL), ((-71.85, -50.3), (-71.85, -38), (1, 0), FL), ((-71.85, -56.7), (-71.85, -50.3), (1, 0), D4['head'])): l = Line(a, c, n); inner(k, l, 0, l.L, y0, CL, 'lit render', FROST, 3.4, (43.2,) if y0 == FL else ())
    for v in (-40.8, -43.4, -46.0, -61.0, -63.6, -66.2): u = DL(v) - 2.6; k.box('lit render', u - 1.3, u + 1.3, v - 0.4, v + 0.4, FL, FL + 0.86, 0xd8d4cc, 'b'); k.box('lit render', u - 1.3, u + 1.3, v - 0.42, v + 0.42, FL + 0.86, FL + 0.92, INKY, 'b'); post(u, v, 1.35, 0.45, FL + 1.6); k.bar('lit render', (u + 1.0, v, FL + 0.9), (u + 1.0, v, FL + 2.3), 0.05, 0.05, STEEL); k.box('lamp', u + 0.82, u + 1.18, v - 0.03, v + 0.03, FL + 2.0, FL + 2.3, 0x9fe0a8, '')
    mouth.block(k, 'lit paint', 0, mouth.L, -0.12, 0.05, FL + 3.35, CL, INKY, 'az'); letters(k, mouth, mouth.at(DL(-46), -46), FL + 3.45, 'Maksimarket', 0.42, 0xfff6e6, 0.07, 'lamp', 0, SEMI, True); letters(k, mouth, mouth.at(DL(-62.5), -62.5), FL + 3.42, 'coop', 0.44, 0xfff6e6, 0.07, 'lamp', 0, HEAVY, True); letters(k, mouth, mouth.at(DL(-53.5), -53.5), CL + 0.5, 'coop', 1.9, 0x3f74a8, 0.04, 'lit paint', 0.1, HEAVY)
    for u in np.arange(-69, -24, 4.7): strip(k, (u + 0.1, -40), (u + 0.1, -48.5), CL - 0.02, 0.14, 1.35); strip(k, (u + 0.1, -58.5), (u + 0.1, -67.4), CL - 0.02, 0.14, 1.35); strip(k, (u - 1.2, -53.5), (u + 1.2, -53.5), CL - 0.02, 0.14, 1.5)

# ---------------------------------------------------------------- the ice hall
with zone('c'):
    k = kit('in'); I0, I1 = 108.35, 189.3; ICE = box(108.3, -59.9, 189.3, -21.6); RINK = Polygon(inset([(121, -53.5), (180, -53.5), (180, -28.5), (121, -28.5)], 7)).buffer(7, quad_segs=5); ice = lambda q: q.intersection(RINK.buffer(-0.15))
    arc = [(-59.9, 49.6), (-57.6, 50.7), (-54.5, 52.2), (-50.6, 53.7), (-45.8, 54.9), (-40, 55.1), (-35.4, 54.5), (-31.4, 53.2), (-27.4, 51.8), (-24.2, 50.7), (-21.6, 49.5)]
    hall(ICE.difference(RINK), 'lit render', 0x8f8c94, ceil=None, size=2.2); under = lambda v: float(np.interp(v, *zip(*arc)))
    for (v0, y0), (v1, y1) in zip(arc, arc[1:]):
        f = slope((108, v0, y0), (190, v0, y0), (108, v1, y1)); hall(box(I0, v0, I1, v1), None, ceil=0xe3dfe2, csize=5.4, cy=f)
    H.halls.append(dict(poly=RINK, part=None, col=0, ceil=None, y=CL, floor=FL, plane=None, size=2, csize=2, way=None, cpart='lit render', zone='c'))
    mid = (150.5, -41.0); spot_ = lambda u, v, r0, r1: Point(u, v).buffer(r1, quad_segs=7).difference(Point(u, v).buffer(r0, quad_segs=7)) if r0 else Point(u, v).buffer(r1, quad_segs=5)
    redl = ice(unary_union([box(150.35, -54, 150.65, -28), box(124.9, -54, 125.05, -28), box(175.95, -54, 176.1, -28)] + [spot_(u, v, 3.85, 4.0) for u in (130.5, 170.5) for v in (-47.5, -34.5)] + [spot_(u, v, 0, 0.35) for u in (130.5, 170.5) for v in (-47.5, -34.5)]))
    blue = ice(unary_union([box(141.6, -54, 141.95, -28), box(159.05, -54, 159.4, -28), spot_(*mid, 3.85, 4.0)])).difference(redl); crease = ice(unary_union([Point(125.05, -41).buffer(1.9, quad_segs=5).intersection(box(125.05, -44, 128, -38)), Point(175.95, -41).buffer(1.9, quad_segs=5).intersection(box(173, -44, 175.95, -38))])).difference(redl)
    for q, c in ((redl, 0xd9606a), (blue, 0x5a86c8), (crease, 0xa9cfe6)): tiles(k, 'lit paint', q, FL, 6, c, 1)
    tiles(k, 'lit paint', RINK.difference(unary_union([redl, blue, crease])), FL, 2.6, lambda i, j: mixed(0xc9dfec, 0xb3d0e4, rnd.random()), 1)
    P = list(RINK.exterior.coords[:-1]); P = P if area(P) < 0 else P[::-1]; x = 0; ADS = (0xc9645a, 0x4f7fb4, 0xd9a84e, 0x6f9a7f, 0x8d6f95, SNOW, 0x3f4a66)
    for l in sides(P):                                                     # (the boards, open towards the café: two gates)
        parts_ = [(0, l.L)]
        if l.a[0] < 121.2 and l.b[0] < 121.2: g0, g1 = span(l, -45.2, -36.8); parts_ = [(0, g0), (g1, l.L)] if g1 - g0 > 1 and g0 > 0 else parts_
        for a, c in parts_:
            if c - a < 0.05: continue
            l.block(k, 'lit paint', a, c, -0.06, 0.06, FL, FL + 0.22, 0xe6c24a, 'bt'); l.block(k, 'lit paint', a, c, -0.06, 0.06, FL + 0.2, FL + 1.1, SNOW, 'bt'); l.block(k, 'lit paint', a, c, -0.08, 0.08, FL + 1.1, FL + 1.18, 0x4f7fb4, ''); both(l.p(a), l.p(c), l.n, FL + 2.4)
            if c - a > 7:
                n = int((c - a) // 5.2)
                for i in range(n):
                    p = a + 0.6 + (c - a - 1.2) * i / n; col = ADS[int(x) % 7]; x += 1
                    for q_, i_ in enumerate((Line(l.a, l.b, l.I[:2]), l)): i_.sheet(k, 'lit paint', p, p + 3.9, FL + 0.32, FL + 1.0, col, 0.07); (x + q_) % 2 or letters(k, i_, p + 1.95, FL + 0.5, ('LINNARING', 'TARTU', 'JÄÄHALL', 'LÕUNAKESKUS', 'UISUTAMINE')[int(x) % 5], 0.3, SNOW if col != SNOW else INKY, 0.085, 'lit paint', 0, HEAVY)
            if (l.a[0] < 128 or l.a[0] > 172) and c - a > 0.4: l.sheet(kit('near'), 'clear', a, c, FL + 1.18, FL + 2.4, 0x5a6f74)
    for l, a, c in ((Line((I0, -21.6), (I0, -59.9), (1, 0)), 0, 38.3), (Line((I1, -21.6), (I1, -59.9), (-1, 0)), 0, 38.3)):      # (its end walls, each with its arched window)
        w = l.a[0] < 150; gaps = [(-26, -34), (-34, -49), (-49, -57)] if w else []; cuts = sorted([l.at(I0, v) for g in gaps for v in g] + [a, c]); n = 14
        for p, q in zip(cuts, cuts[1:]):
            m = -21.6 - (p + q) / 2
            if any(g1 < m < g0 for g0, g1 in gaps) or q - p < 0.1: continue
            inner(k, l, p, q, FL, CL, 'lit render', SNOW, 3.2); both(l.p(p), l.p(q), l.n, 47.0)
        skin(l, 'lit render', a, c, CL, lambda u, v: under(v) - 0.05, 0xe9e4e4, 0.0, 3.2, (48.0, 51.0), 0.0, k)
        for i in range(n):
            v0, v1 = -28.0 - 26 * i / n, -28.0 - 26 * (i + 1) / n; f = lambda u, v: 48.4 + (under(v) - 49.4) * 0.93; rise(l, k, 'lamp', l.at(I0, v0), l.at(I0, v1) - 0.12, 48.4, f, lambda u, v, y: mixed(0xf5cfc6, 0xaebdea, (y - 48.4) / 6), 0.05, True)
        for v in (-50, -41, -32): H.lamps.append((l.a[0] + (2 if w else -2), v, 50.5, 7.0))
    for v in (-21.6, -59.9):                                              # (its long walls: boards below, a long bench of spectators' steps on the north side)
        l = Line((I0, v), (I1, v), (0, -1 if v > -40 else 1)); inner(k, l, 0, l.L, FL, FL + 2.6, 'lit boards', OAK2, 3.4, (1.3,)); inner(k, l, 0, l.L, FL + 2.6, 49.55, 'lit render', FROST, 3.4, (5.0,))
        letters(k, l, l.L * 0.5, FL + 4.2, 'LÕUNAKESKUSE JÄÄHALL', 1.5, 0x6f97c4, 0.05, 'lamp', 0, HEAVY, True)
    for u in np.arange(114, 188, 9.2):                                    # (the glued beams under the roof)
        for (v0, y0), (v1, y1) in zip(arc, arc[1:]):
            for q, n_ in ((u - 0.16, (-1, 0, 0)), (u + 0.16, (1, 0, 0))): k.face('lit wood', [(q, v0, y0 - 0.8), (q, v1, y1 - 0.8), (q, v1, y1 - 0.02), (q, v0, y0 - 0.02)], OAK, n_)
            k.face('lit wood', [(u - 0.16, v0, y0 - 0.8), (u + 0.16, v0, y0 - 0.8), (u + 0.16, v1, y1 - 0.8), (u - 0.16, v1, y1 - 0.8)], OAK, (0, 0, -1))
    for v in (-52, -46.5, -41, -35.5, -30):
        for u in np.arange(122, 178, 9.2): strip(k, (u, v), (u + 5.4, v), under(v) - 1.0, 0.2, 3.4, 0xf4f3ff)
    for u in np.arange(118, 184, 7.3):                                    # (warm balls hung in two rows over the ice)
        for v in (-46.5, -35.5): globe(k, u, v, 49.6, 0.42, 0xffe2b0, 1.6); k.bar('lit render', (u, v, 50.0), (u, v, under(v)), 0.03, 0.03, STEEL, 'az')
    for u in np.arange(113, 187, 8.0): H.lamps += [(u, -55.5, 47.4, 2.6), (u, -26.0, 47.4, 2.6)]        # (what the ice throws back up under the eaves)
    for u in (113, 184.5): strip(k, (u, -54), (u, -28), 50.2, 0.2, 2.2, 0xf4f3ff)
    for u in (126, 134, 142, 158, 166, 174): bench(k, u, -22.4, (1, 0), 4.2)
    for v in (-52, -30): bench(k, 187.9, v, (0, 1), 4.2)
    k.box('lit paint', 149.0, 152.0, -41.5, -40.5, 50.3, 52.2, INKY, ''); [k.face('lamp', [(u0, -41 + 0.52 * q, 50.6), (u1, -41 + 0.52 * q, 50.6), (u1, -41 + 0.52 * q, 51.9), (u0, -41 + 0.52 * q, 51.9)], c, (0, q, 0), True) for q in (1, -1) for u0, u1, c in ((149.2, 150.2, 0xf0a05a), (150.8, 151.8, 0x6fd0e6))]; k.bar('lit render', (150.5, -41, 52.2), (150.5, -41, 55.0), 0.08, 0.08, STEEL)
    Z = Line((117.4, -56.3), (117.4, -52.1), (1, 0)); k.box('lit paint', 184.2, 186.2, -44, -40.6, FL + 0.35, FL + 1.5, 0x4f7fb4, 'b'); k.box('lit paint', 184.4, 186.0, -43.8, -42.4, FL + 1.5, FL + 2.1, SNOW, 'b'); k.box('lit render', 184.5, 185.9, -43.4, -41.0, FL, FL + 0.35, INKY, 'tb'); post(185.2, -42.3, 1.0, 1.7, FL + 2.0)      # (the ice machine)

# ---------------------------------------------------------------- light, plants and seats along the streets
def lit(us, a, c, y, p=2.0):
    for u in us: strip(kit('in', zed(u)), (u, a), (u, c), y, 0.14, p)
def wave(a, b, y, **o):
    """The winding band of wooden slats down the middle of a street, a zone's part at a time."""
    if a[0] < 37 < b[0]: m = (37, a[1] + (b[1] - a[1]) * (37 - a[0]) / (b[0] - a[0])); slatwave(kit('in', 'a'), a, m, y, **o); slatwave(kit('in', 'b'), m, b, y, phase=6.2832 * (37 - a[0]) / 17.0, **o)
    else: slatwave(kit('in', zed((a[0] + b[0]) / 2)), a, b, y, **o)
wave((-44, -17), (101, -17), FC); wave((-9.6, -88), (101.5, -88), BC); wave(((DL(-27) + DR(-27)) / 2, -27), ((DL(-82) + DR(-82)) / 2, -82), DC, wide=5.4, swing=0.9)
for v in (-4, -9.5): strip(kit('in', 'a'), (-28.6, v), (-24.0, v), CL - 0.02, 0.14, 1.6); strip(kit('in', 'b'), (97, v), (102, v), CL - 0.02, 0.14, 1.6)
for v in (-37, -43, -49, -55, -61, -67, -73, -79, -23.5): strip(kit('in', 'b'), (97, v), (102, v), CL - 0.02, 0.14, 1.6)
for v in (-96, -102, -108, -114, -120, -126, -132): strip(kit('in', 'a'), (-6.6, v), (-1.4, v), CL - 0.02, 0.14, 1.6); strip(kit('in', 'b'), (83.4, v), (88.6, v), CL - 0.02, 0.14, 1.6)
for v in (-30, -53): strip(kit('in', 'b'), (104.4, v), (107.6, v), CL - 0.02, 0.14, 1.4)
for u, v, h in ((-45.3, -11.2, 1.8), (-37.2, -11.2, 1.8), (102.8, -91.3, 1.7), (-14.8, -91.3, 1.7), (102.8, -83.2, 1.6), (108.9, -47.8, 1.5), (108.9, -35.2, 1.5)): plant(kit('in', 'c' if u > 108.3 else zed(u)), u, v, h)
# ---------------------------------------------------------------- the roofs, each with its height
WAVE = [(2, 52.9), (4, 53.5), (7, 54.7), (10, 55.8), (12, 56.0), (31, 56.0), (34, 57.1), (37, 58.7), (40, 58.8), (43, 58.0), (46, 57.6), (52, 57.5), (64, 57.5), (67, 57.7), (70, 58.6), (73, 60.2), (76, 61.4), (79, 61.4), (82, 60.6), (85, 60.1), (96.8, 60.1)]
bx = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
BAR = [(-60, 50.1), (-58, 50.9), (-56, 52.0), (-54, 52.9), (-51, 54.05), (-48, 54.8), (-44.5, 55.45), (-37.5, 55.4), (-34, 54.9), (-31, 54.1), (-28, 53.0), (-25, 51.6), (-21.5, 49.95)]
TRAP = [(-30, -25), (1, -25), (1, -81), (108.3, -81), (108.3, -95), (-17.5, -95), (-17.5, -80)]
R = [('strip', bx(-36.5, -10.4, 108.3, 2.0), FR, TAR), ('band', bx(-72, -25, 108.3, -10.4), BAND, TAR), ('coop', [(-72, -25), (-30, -25), (-17.5, -80), (-17.5, -95), (-36, -95), (-36, -119.5), (-72, -119.5)], LOWR, 0x66666e),
     ('trap', TRAP, HI, TAR), ('plant', bx(1, -47, 19.5, -25), 50.2, ASHY), ('mid', [(1, -81), (108.3, -81), (108.3, -35), (90, -35), (90, -25), (19.5, -25), (19.5, -47), (1, -47)], 47.8, 0x6b6b73), ('lantern', bx(90, -35, 108.3, -25), 48.9, ASHY),
     ('white', [(-36, -95), (-12.5, -95), (-12.5, -117), (12, -117), (12, -127), (-34, -127), (-34, -119.5), (-36, -119.5)], 54.2, TAR), ('white', bx(-12.5, -117, 12, -95), 52.8, TAR), ('white', bx(-34, -137.9, 2, -127), 52.8, TAR), ('white', bx(12, -112, 37, -95), 56.0, TAR), ('white', bx(37, -112, 96.8, -95), 57.5, TAR),
     ('white', [(96.8, -95), (108.3, -95), (108.3, -107), (96.8, -118.4)], 52.8, TAR), ('gutter', bx(108.3, -60, 110.5, -21.5), 48.8, SNOW), ('hotel', bx(-75.5, -139.5, -34, -119.5), 69.5, TAR)]
for (u0, y0), (u1, y1) in zip(WAVE, WAVE[1:]): R.append(('wave', bx(u0, -137.9, u1, -127 if u1 <= 12 else -112), y0 if abs(y0 - y1) < 0.02 else slope((u0, 0, y0), (u1, 0, y1), (u0, -10, y0)), 0xe6e4e2))
for (v0, y0), (v1, y1) in zip(BAR, BAR[1:]): R.append(('barrel', bx(110.5, v0, 189.4, v1), slope((0, v0, y0), (10, v0, y0), (0, v1, y1)), SNOW))
for n, p, y, col in R: roof(p, y, top=0 if callable(y) else y, col=col, edge=False, step=9 if n != 'barrel' else 13, part='metal' if n in ('wave', 'barrel') else 'concrete')
SHAPES = [(Polygon(p), flat(y), n) for n, p, y, _ in R]
def beside(u, v):
    """How high the map's own house stands there, to the west (off the laser)."""
    if u < 108.2 or v > 0: return None
    if u > 189: return 47.7
    return 47.8 if v > -12 else 50.1 if v > -21.4 else 50.1 if -72 < v < -60 else 51.0 if -108 < v < -60 else 46.4 if v < -108 else None
def over(u, v, but=None): return max((y(u, v) for q, y, _ in SHAPES if q is not but and q.contains(Point(u, v))), default=None)
def face_of(name, l, a, b, y0, top, mid):
    """What a wall between two roofs is of."""
    h = min(top(*l.p(a + 0.01, -0.1)), top(*l.p(b - 0.01, -0.1)))
    if name == 'trap' and h - y0 > 3:                                      # (glass between yellow frames)
        l.block(s, 'metal', a, b, -0.05, 0.05, y0, y0 + 0.5, 0x6a6a70, 'iaz'); curtain(l, a, b, y0 + 0.5, h - 0.35, 'shopglass', 1.6, 2.1, 0x9fb0b6, 0.0, y0 + 0.5); l.block(s, 'paint', a, b, -0.05, 0.12, h - 0.35, h + 0.12, YELLOW, 'ib')
        for i in range(max(1, round((b - a) / 4.8)) + 1): x = a + (b - a) * i / max(1, round((b - a) / 4.8)); l.block(s, 'paint', max(a, x - 0.07), min(b, x + 0.07), 0.0, 0.1, y0 + 0.5, h - 0.35, YELLOW, 'itb')
    elif name == 'lantern': curtain(l, a, b, y0, h, 'shopglass', 1.6, 1.4, 0x9fb0b6, 0.0, y0)
    elif name == 'band': skin(l, 'metal', a, b, y0, h, 0x584e4c, 0.0, 6.0, (), 0.05)
    elif name in ('white', 'wave'): skin(l, 'panels', a, b, y0, top if name == 'wave' else h, SNOW, 0.0, 6.0, (54.4,), 0.04)
    elif name == 'hotel': skin(l, 'concrete', a, b, y0, h, SNOW, 0.0, 7.0, (56.0, 62.5), 0.03)
    elif name == 'barrel': rise(l, s, 'metal', a, b, y0, top, SNOW)
    else: skin(l, 'metal', a, b, y0, h, 0x9a9aa0, 0.0, 6.0, (), 0.05)
    if name not in ('trap', 'barrel', 'wave'): l.block(s, 'metal', a, b, -0.3, 0.06, h, h + 0.14, INKY if name in ('band', 'white', 'hotel') else CAP, 'b')
def risers():
    """Every step between two roofs: its wall, seen and met; the outer fronts are drawn by themselves."""
    for q, y, name in SHAPES:
        P = list(q.exterior.coords[:-1]); P = P if area(P) < 0 else P[::-1]
        for l in sides(P):
            way_ = LineString([l.p(0, 0.15), l.p(l.L, 0.15)]); cuts = {0.0, l.L}
            for q2 in [r for r, *_ in SHAPES if r is not q] + [box(108.2, v0, 200, v1) for v0, v1 in ((-12, 0), (-21.4, -12), (-72, -60), (-108, -72), (-140, -108))]:
                g = way_.intersection(q2.boundary); cuts |= {min(l.L, max(0.0, round(l.at(*c), 2))) for h in getattr(g, 'geoms', [g]) for c in h.coords}
            cuts = sorted(cuts); cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 0.06]; cuts[-1] = l.L
            for a, b in zip(cuts, cuts[1:]):
                m = l.p((a + b) / 2, 0.15); z = over(*m, q); z = beside(*m) if z is None else z; top = y(*l.p((a + b) / 2, -0.1))
                if z is None or top - z < 0.25: continue
                face_of(name, l, a, b, z, y, (a + b) / 2); both(l.p(a), l.p(b), l.n, min(y(*l.p(a + 0.01, -0.1)), y(*l.p(b - 0.01, -0.1))), z + 0.3)
risers()
for l, y0 in ((iceN, 39.6), (iceS, 39.2)): skin(l, 'metal', 0, l.L, y0, 50.0, SNOW, 0.0, 8.0, (44.8,), 0.04)
skin(iceW, 'metal', 0, iceW.L, 38.4, 47.8, SNOW, 0.0, 6.4, (43.0,), 0.04)
barrel = lambda u, v: float(np.interp(v, *zip(*BAR)))
for l, y0 in ((iceW, 48.6), (Line((110.5, -21.5), (110.5, -60), (-1, 0)), 49.6)):      # (its gables' arched windows in their white rims)
    for i in range(12): v0, v1 = -27.0 - 27.4 * i / 12, -27.0 - 27.4 * (i + 1) / 12; rise(l, s, 'glass', *sorted((l.at(l.a[0], v0), l.at(l.a[0], v1) + (0.12 if l.at(l.a[0], v1) < l.at(l.a[0], v0) else -0.12))), y0, lambda u, v: y0 + (barrel(u, v) - y0) * 0.9, 0x5d6d80, 0.04)

# ---------------------------------------------------------------- the front
glassfront(corner, *span(corner, -72, -36.5), CL + 0.4, foot=0.6, band=ASHY); skin(corner, 'metal', 0, corner.L, CL + 0.4, BAND, 0x8a888b, 0.0, 6.0, (47.6,), 0.05); corner.block(s, 'metal', 0, corner.L, -0.3, 0.08, BAND, BAND + 0.16, INKY, 'b')
step.block(s, 'metal', 0, step.L, -0.1, 0.02, FL - 0.8, FR, MAROON, 'itb')
glassfront(north, 0, north.L, CL + 0.55, foot=0.6, band=0x4c4140); north.block(s, 'metal', 0, north.L, -0.3, 2.0, 45.55, FR, MAROON, 'i'); north.block(s, 'metal', 0, north.L, 1.9, 2.06, FR, FR + 0.12, INKY, 'b')
for i in range(20): a, b = north.L * i / 20, north.L * (i + 1) / 20; north.block(s, 'lamp', a + 2.6, a + 3.6, 1.0, 1.15, 45.53, 45.55, 0xffe6c0, 'taziob', True); s.face('lamp', [north.P(a + 2.6, 0.95, 45.54), north.P(a + 4.4, 0.95, 45.54), north.P(a + 4.4, 1.1, 45.54), north.P(a + 2.6, 1.1, 45.54)], 0xffe6c0, (0, 0, -1), True)
for u in (-22.5, 13, 32.4, 49.6, 63.6, 80.6, 95.4): x = north.at(u, 0); north.block(s, 'metal', x - 0.22, x + 0.22, -0.05, 0.16, FL - 0.4, 45.55, 0x4c4140, 'itb')
for u, t, h, c in ((-8, 'KALEV', 0.75, SNOW), (4, 'ILU', 0.85, SNOW), (18, 'SALAMANDER', 0.65, 0x9fd08f), (29, 'APRANGA', 0.65, SNOW), (38, 'MONTON', 0.65, SNOW), (52, 'elisa', 0.9, SNOW), (63.5, 'TALUTURG', 0.7, YELLOW), (76, 'RADEMAR', 0.75, SNOW), (87, 'DEICHMANN', 0.62, 0x9fd08f)): letters(s, north, north.at(u, 0), 45.98, t, h, c, 2.05, 'lamp', 0, HEAVY, True)
for u in (77.5,): letters(s, Line((-72, -10.4), (108.3, -10.4), (0, 1)), u + 72, 47.75, 'APOLLO', 1.15, 0xe8483e, 0.06, 'lamp', 0, HEAVY, True); letters(s, Line((-72, -10.4), (108.3, -10.4), (0, 1)), u + 72 + 10.2, 47.8, 'KINO-CINEMA', 0.95, SNOW, 0.06, 'lamp', 0, SEMI, True)
def portal_(u0, u1, legs):
    """The grey frame over a way in, on its white legs, with its greeting."""
    a, b = span(north, u0, u1); north.block(s, 'metal', a, b, 0.0, 3.0, 45.3, 48.3, 0xa7a9ad, 'i'); north.block(s, 'metal', a, b, -0.6, 0.0, FR, 48.3, 0x8f9196, 'ob'); north.block(s, 'paint', a + 0.5, b - 0.5, 3.0, 3.06, 45.75, 47.85, 0xd3d5d8, 'i'); letters(s, north, (a + b) / 2, 46.4, 'TERE TULEMAST!', 0.95, 0xe0453f, 3.08, 'lamp', 0, HEAVY, True)
    for u in legs: x = north.at(u, 0); y = land(*north.p(x, 2.4)) - 0.8; s.lathe('metal', *north.p(x, 2.5), [(0.27, y), (0.27, y + 2.4), (0.27, 45.3)], SNOW, 12, cap=False); post(*north.p(x, 2.5), 0.27, 0.27, 45.2)
    for i in range(3): s.face('lamp', [north.P(a + (b - a) * (i + p) / 3, o, 45.28) for p, o in ((0.3, 1.5), (0.7, 1.5), (0.7, 1.75), (0.3, 1.75))], 0xffe6c0, (0, 0, -1), True)
portal_(-37.0, -16.4, (-36.2, -30.5, -22.0, -17.2)); portal_(89.6, 108.6, (90.2, 94.9, 103.9, 108.0))
for D in (D1, D2): canopy_ = D['s']
# the golden name on its lattice, over the front strip
sign = Line((38, -3.4), (74, -3.4), (0, 1)); w = width('Lõunakeskus', 1.0, CARLITO); hh = 30.0 / w; letters(s, sign, 18, 49.0, 'Lõunakeskus', hh, 0xe6ac3a, 0.0, 'lamp', 0.35, CARLITO, True, 0x6a5a3a, side=0x8a6a34)
for i in range(13):
    x = 2.6 + 30.8 * i / 12; s.bar('paint', sign.P(x, -0.25, FR), sign.P(x, -0.25, 49.0 + hh * 0.92), 0.09, 0.09, INKY); s.bar('paint', sign.P(x, -2.2, FR), sign.P(x, -0.3, 49.0 + hh * 0.55), 0.07, 0.07, INKY)
    if i < 12: s.bar('paint', sign.P(x, -0.25, FR + 0.1), sign.P(x + 30.8 / 12, -0.25, 48.95), 0.05, 0.05, INKY)
for y in (48.95, 49.0 + hh * 0.5): s.bar('paint', sign.P(2.5, -0.25, y), sign.P(33.5, -0.25, y), 0.08, 0.08, INKY)
# the corner by H&M: a black lattice with its boards, Coop's dark band beside it
x0, x1 = span(corner, -72.6, -60.4); x0 = -0.6
for x in np.linspace(x0, x1, 6): s.bar('paint', corner.P(x, 1.3, FL - 0.6), corner.P(x, 1.3, 50.6), 0.14, 0.14, INKY); post(*corner.p(x, 1.3), 0.1, 0.1, 50.4)
for y in (44.6, 47.6, 50.6): corner.block(s, 'paint', x0 - 0.07, x1 + 0.07, 1.23, 1.37, y - 0.07, y + 0.07, INKY, '')
for x in np.linspace(x0, x1, 6): s.bar('paint', corner.P(x, 0.0, 50.0), corner.P(x, 1.3, 50.6), 0.08, 0.08, INKY)
corner.block(s, 'paint', x0 + 0.3, x0 + 7.2, 1.38, 1.5, 44.9, 50.3, 0x7a5aa0, 'i')
for i in range(6): a = i / 6; corner.sheet(s, 'lamp', x0 + 0.4, x0 + 7.1, 45.0 + 5.2 * a, 45.0 + 5.2 * (a + 1 / 6), mixed(0xc06ad0, 0x6f8cff, a), 1.52, True)
letters(s, corner, x0 + 3.75, 48.0, 'LINNARING', 0.86, SNOW, 1.55, 'lamp', 0, HEAVY, True); letters(s, corner, x0 + 3.75, 46.4, 'Tartu südames', 0.55, SNOW, 1.55, 'lamp', 0, SEMI, True)
corner.block(s, 'paint', x0 + 7.5, x1 - 0.1, 1.38, 1.5, 44.9, 50.3, INKY, 'i'); letters(s, corner, (x0 + 7.4 + x1) / 2, 48.7, 'H&M', 1.05, 0xe0453f, 1.52, 'lamp', 0, HEAVY, True); letters(s, corner, (x0 + 7.4 + x1) / 2, 47.3, 'LINDEX', 0.72, SNOW, 1.52, 'lamp', 0, HEAVY, True); letters(s, corner, (x0 + 7.4 + x1) / 2, 45.7, 'TAKKO', 0.8, YELLOW, 1.52, 'lamp', 0, HEAVY, True)
a, b = span(corner, -59.6, -40.4); corner.block(s, 'paint', a, b, 0.0, 0.14, 47.3, 49.4, 0x39404a, 'i'); letters(s, corner, a + 4.2, 47.85, 'coop', 1.15, SNOW, 0.16, 'lamp', 0, HEAVY, True); letters(s, corner, b - 6.6, 47.95, 'Maksimarket', 0.95, SNOW, 0.16, 'lamp', 0, SEMI, True); corner.block(s, 'paint', a + 8.0, a + 8.08, 0.14, 0.17, 47.7, 49.0, SNOW, 'i')

# ---------------------------------------------------------------- the east side: black, with its zigzag of panels on posts
for a, b, y in ((*span(east, -119.5, -25), LOWR), (*span(east, -25, -10.4), BAND)):
    q = [(a, b)] if y == BAND else [(a, D4['s'] - 3.1), (D4['s'] + 3.1, b)] if D4['s'] > a else [(a, b)]
    for p, r in q: skin(east, 'metal', p, r, FL - 1.0 if y == LOWR and p > 60 or y == BAND else 39.9, y, SOOT, 0.0, 6.0, (45.0,), 0.08)
    east.block(s, 'metal', a, b, -0.3, 0.08, y, y + 0.16, INKY, 'b')
east.block(s, 'metal', D4['s'] - 3.1, D4['s'] + 3.1, -0.1, 0.0, D4['head'], LOWR, SOOT, 'itaz'); portal(D4)
for i in range(17):
    v = -26.5 - 5.45 * i; x = east.at(-72, v); o = 1.6 + 1.5 * (i % 2)
    if abs(v + 53.5) < 4.6: y0 = 44.5
    else: y0 = 43.5
    P = [east.P(x - 2.5, o - 0.7, y0), east.P(x + 2.5, o + 0.7, y0), east.P(x + 2.5, o + 0.7, 46.5), east.P(x - 2.5, o - 0.7, 46.5)]; m = Line(P[0][:2], P[1][:2], east.n); m.block(s, 'glass', 0, m.L, -0.1, 0.0, y0, 46.5, dim(0x39465a, 0.8 + 0.4 * rnd.random()), '')
    for z in (0.3, m.L - 0.3): u_, v_ = m.p(z, -0.2); g = land(u_, v_); s.bar('metal', (u_, v_, g - 0.5), (u_, v_, 46.3), 0.1, 0.1, 0x7d8086); post(u_, v_, 0.09, 0.09, 46.2)
    s.bar('metal', east.P(x, 0, 46.2), east.P(x, o, 46.4), 0.08, 0.08, 0x7d8086)
east.block(s, 'paint', D4['s'] - 5.4, D4['s'] + 5.4, 0.0, 0.4, 46.75, 47.85, 0x3f74a8, 'i'); letters(s, east, D4['s'], 46.98, 'coop', 0.65, SNOW, 0.42, 'lamp', 0, HEAVY, True)

# ---------------------------------------------------------------- Hotell Sophia
for l, lo in ((hotelS, 39.6), (hotelE, 41.6), (hotelN, 40.0)): skin(l, 'concrete', 0, l.L, lo, 69.5, SNOW, 0.0, 7.0, (47.0, 54.2, 62.0), 0.03); l.block(s, 'metal', 0, l.L, -0.3, 0.06, 69.5, 69.66, INKY, 'b')
for l, us, y0 in ((hotelS, (-75.5, -34), 47.4), (Line((-72, -119.5), (-36, -119.5), (0, 1)), (-72, -36), 48.3)):
    a, b = (0, l.L) if l is not hotelS else span(l, *us); n = 7
    for i in range(n):
        m = a + 2.6 + (b - a - 5.2) * (i + 0.5) / n
        for d in (-1.25, 1.25): curtain(l, m + d - 0.72, m + d + 0.72, y0, 66.6, 'office', 1.44, 3.2, 0x56606e, 0.03, y0)
    l.block(s, 'metal', a, b, 0.0, 0.12, 67.0, 69.5, SOOT, 'i'); r_ = l.r; m = (a + b) / 2; e = 1 if r_ else -1; letters(s, l, m - e * 4.6, 67.55, 'HOTELL', 1.35, SNOW, 0.14, 'lamp', 0, HEAVY, True); letters(s, l, m + e * 4.4, 67.55, 'SOPHIA', 1.35, 0xe8623a, 0.14, 'lamp', 0, HEAVY, True)
for q in ((6.0, 7.6),): curtain(hotelE, *q, 47.4, 68.6, 'office', 1.6, 3.2, 0x56606e, 0.03, 47.4)
curtain(hotelE, 0.2, hotelE.L - 0.2, 43.3, 47.0, 'shopglass', 1.9, 3.6, 0x6f7a80, 0.04, 43.4); curtain(hotelS, *span(hotelS, -75.2, -62), 43.3, 47.0, 'shopglass', 1.9, 3.6, 0x6f7a80, 0.04, 43.4); hotelE.block(s, 'metal', 0, hotelE.L, 0.0, 1.6, 47.0, 47.3, SOOT, 'i'); hotelS.block(s, 'metal', *span(hotelS, -75.5, -61), 0.0, 1.2, 47.0, 47.3, SOOT, 'i')
s.box('metal', -52, -40, -134, -124, 69.5, 71.3, 0x8d8f96, 'b'); both((-52, -134), (-40, -134), (0, 1), 71.3, 69.8); both((-52, -124), (-40, -124), (0, 1), 71.3, 69.8); both((-52, -134), (-52, -124), (1, 0), 71.3, 69.8); both((-40, -134), (-40, -124), (1, 0), 71.3, 69.8)
l = Line((-34, -139.5), (-34, -137.9), (1, 0)); skin(l, 'concrete', 0, l.L, 40.0, 69.5, SNOW, 0.0, 7.0, (47.0, 54.2, 62.0), 0.03); l.block(s, 'metal', 0, l.L, -0.3, 0.06, 69.5, 69.66, INKY, 'b')

# ---------------------------------------------------------------- the south side: the parking level under the deck, glass and a black canopy on it, white walls with waves over all
DECK, UNDER, SLOT = 46.2, 45.8, 5
a, b = span(south, 96.8, -34); door_ = lambda D: (D['s'] - D['w'] / 2, D['s'] + D['w'] / 2)
stops = sorted([a, b, *door_(D3), *door_(D5)])
for p, q in ((stops[0], stops[1]), (stops[2], stops[3]), (stops[4], stops[5])): skin(south, 'concrete', p, q, 39.0, UNDER, 0xcfccc7, 0.0, 7.0, (), 0.05)
for D in (D3, D5): south.block(s, 'concrete', *door_(D), -0.1, 0.0, D['head'], UNDER, 0xcfccc7, 'itaz'); portal(D); board(s, south, D['s'], D['head'] + 0.15, 'LÕUNAKESKUS', 0.42, SOOT, 0xffd27a, 0.02, 0.3, 0.12)
wave_ = lambda u, v: float(np.interp(u, *zip(*WAVE))) if u > 2 else 52.8
g0, g1 = span(south, -33.8, 29.6); curtain(south, g0, g1, UNDER, 50.4, 'shopglass', 2.1, 4.2, 0x7f8a90, 0.0, DECK)
for u0, u1 in ((-34, 2), *[(p[0], q[0]) for p, q in zip(WAVE, WAVE[1:])]):
    for c0, c1 in ((u0, min(u1, 29.6)), (max(u0, 29.6), u1)):
        if c1 - c0 < 0.05: continue
        p, q = span(south, c0, c1); lo = 50.4 if c1 < 29.7 else UNDER; f = lambda u, v: wave_(u, v); n = max(1, round((q - p) / 6))
        for i in range(n): rise(south, s, 'panels', p + (q - p) * i / n, p + (q - p) * (i + 1) / n, lo, f, dim(FROST, 0.97 + 0.06 * rnd.random()))
        P0, P1 = south.p(p), south.p(q); s.face('metal', [(*south.p(p, 0.06), f(*P0) + 0.12), (*south.p(q, 0.06), f(*P1) + 0.12), (*south.p(q, -0.3), f(*P1) + 0.12), (*south.p(p, -0.3), f(*P0) + 0.12)], INKY, (0, 0, 1)); s.face('metal', [(*south.p(p, 0.06), f(*P0) - 0.08), (*south.p(q, 0.06), f(*P1) - 0.08), (*south.p(q, 0.06), f(*P1) + 0.12), (*south.p(p, 0.06), f(*P0) + 0.12)], INKY, south.N)
for j in range(5):                                                         # (the relief of long waves on it)
    pts = [(u, 51.6 + 0.95 * j + (0.5 + 0.12 * j) * math.sin(u * 0.105 + j * 0.55)) for u in np.arange(31, 96.6, 2.2)]
    for (u0, y0), (u1, y1) in zip(pts, pts[1:]):
        if max(y0, y1) < wave_(u0, 0) - 0.5: p, q = south.at(u0, -137.9), south.at(u1, -137.9); s.face('metal', [south.P(p, 0.05, y0), south.P(q, 0.05, y1), south.P(q, 0.05, y1 + 0.13), south.P(p, 0.05, y0 + 0.13)], 0xb3bcc8, south.N)
letters(s, south, south.at(46.5, -137.9), 47.6, 'Lõunakeskus', 21.0 / w, 0xf0b93c, 0.1, 'paint', 0.2, CARLITO, side=0x6a5a3a); letters(s, south, south.at(73, -137.9), 48.9, 'APOLLO', 1.7, 0xe0453f, 0.1, 'paint', 0.15, HEAVY); letters(s, south, south.at(73, -137.9), 47.3, 'KINO-CINEMA', 0.95, 0x55555c, 0.08, 'paint', 0, SEMI)
west.block(s, 'panels', 0, west.L, -0.1, 0.0, 39.2, 60.1, FROST, 'itbaz'); west.block(s, 'metal', 0, west.L, -0.3, 0.06, 60.1, 60.24, INKY, 'b'); skin(slant, 'panels', 0, slant.L, 39.4, 52.8, FROST, 0.0, 5.0, (46.0,), 0.04); slant.block(s, 'metal', 0, slant.L, -0.3, 0.06, 52.8, 52.94, INKY, 'b')
# the canopy: a long black leaf with a white edge that dips and rises, the services' names on it
N_ = 26; can = [(-33.6 + 63.4 * i / N_, 50.75 + 0.42 * math.sin(i * 0.62)) for i in range(N_ + 1)]
for (u0, y0), (u1, y1) in zip(can, can[1:]):
    p, q = south.at(u0, -137.9), south.at(u1, -137.9); P = south.P; o = 2.7
    s.face('metal', [P(p, 0, y0 + 0.3), P(q, 0, y1 + 0.3), P(q, o, y1 + 0.3), P(p, o, y0 + 0.3)], INKY, (0, 0, 1)); s.face('metal', [P(p, 0, y0), P(q, 0, y1), P(q, o, y1), P(p, o, y0)], 0x6a686c, (0, 0, -1)); s.face('metal', [P(p, o, y0 - 0.45), P(q, o, y1 - 0.45), P(q, o, y1 + 0.3), P(p, o, y0 + 0.3)], INKY, south.N); s.face('paint', [P(p, o + 0.02, y0 + 0.16), P(q, o + 0.02, y1 + 0.16), P(q, o + 0.02, y1 + 0.32), P(p, o + 0.02, y0 + 0.32)], SNOW, south.N)
for u, t in ((-27, 'JUUKSUR'), (-18, 'KOSMEETIK'), (-9, 'MASSAAŽ'), (1, 'IT HOOLDUS'), (11.5, 'POSTKONTOR'), (22, 'APTEEK')): letters(s, south, south.at(u, -137.9), float(np.interp(u, *zip(*can))) - 0.36, t, 0.44, SNOW, 2.73, 'lamp', 0, HEAVY, True)

# ---------------------------------------------------------------- the parking deck and its ramp
RAMP = [(-62, 43.42), (-56, 43.85), (-38, 45.72), (-29, DECK)]; RV0, RV1 = -156.0, -147.5
deck = Polygon([(-45.5, -176), (69, -176), (73, -172), (73, -137.9), (-30, -137.9), (-30, RV1), (-29, RV1), (-29, RV0), (-49.5, RV0), (-49.5, -172)])
n_ = len(s.f); tiles(s, 'concrete', deck, DECK, 6.2, 0xbdb9b4, 1)
for f in s.f[n_:]: f.lift = 1.7                                             # (no blots of shade from a thin railing: its corners are 6 m apart)
tiles(s, 'concrete', deck, UNDER, 8.4, 0x9b9893, -1); H.roofs.append(dict(p=list(deck.exterior.coords[:-1]), y=DECK))
def ramp_y(u): return float(np.interp(u, *zip(*RAMP)))
for (u0, y0), (u1, y1) in zip(RAMP, RAMP[1:]):
    f = slope((u0, 0, y0), (u1, 0, y1), (u0, -10, y0)); q = bx(u0, RV0, u1, RV1); tiles(s, 'concrete', Polygon(q), f, 4.3, 0xaaa7a2, 1); H.roofs.append(dict(p=q, y=f))
    if y1 > 44.6: tiles(s, 'concrete', Polygon(q), lambda u, v: f(u, v) - 0.4, 8, 0x8f8c88, -1)
def rail(p, q, out, y0, y1=None, k=fine):
    """A white railing along a deck's edge, on a kerb."""
    l = Line(p, q, out); y1 = y0 if y1 is None else y1; f = lambda x: y0 + (y1 - y0) * x / l.L; n = max(1, round(l.L / 2.4)); m = max(1, round(l.L / 9.0))
    for i in range(m): a, b = l.L * i / m, l.L * (i + 1) / m; s.face('concrete', [l.P(a, 0.02, f(a) - 0.5), l.P(b, 0.02, f(b) - 0.5), l.P(b, 0.02, f(b) + 0.22), l.P(a, 0.02, f(a) + 0.22)], 0xc9c6c0, l.N); s.face('concrete', [l.P(a, -0.2, f(a)), l.P(b, -0.2, f(b)), l.P(b, -0.2, f(b) + 0.22), l.P(a, -0.2, f(a) + 0.22)], 0xc9c6c0, l.I); s.face('concrete', [l.P(a, 0.02, f(a) + 0.22), l.P(b, 0.02, f(b) + 0.22), l.P(b, -0.2, f(b) + 0.22), l.P(a, -0.2, f(a) + 0.22)], 0xd6d3cd, (0, 0, 1))
    for i in range(n + 1): x = l.L * i / n; k.bar('paint', l.P(x, -0.09, f(x) + 0.2), l.P(x, -0.09, f(x) + 1.05), 0.05, 0.05, SNOW, 'az')
    for h in (0.62, 1.05): s.bar('paint', l.P(0, -0.09, y0 + h), l.P(l.L, -0.09, y1 + h), 0.055, 0.055, SNOW)
    c = max(1, round(abs(y1 - y0) / 0.5))
    for i in range(c): a, b = l.L * i / c, l.L * (i + 1) / c; both(l.p(a, -0.1), l.p(b, -0.1), l.n, max(f(a), f(b)) + 1.1, min(f(a), f(b)) - 0.45)
P = list(deck.exterior.coords[:-1]); P = P if area(P) < 0 else P[::-1]
for l in sides(P):
    m = l.p(l.L / 2)
    if m[1] > -138 or (abs(m[0] + 29) < 0.1 and RV0 < m[1] < RV1): continue      # (the house; where the ramp comes up)
    rail(l.a, l.b, l.n, DECK)
for (u0, y0), (u1, y1) in zip(RAMP[1:], RAMP[2:]):
    for v, n in ((RV0, (0, -1)), (RV1, (0, 1))):
        if v == RV0 and u1 > -49.5: u1_ = -49.5; rail((u0, v), (u1_, v), n, y0, y0 + (y1 - y0) * (u1_ - u0) / (u1 - u0)) if u0 < u1_ else None
        else: rail((u0, v), (u1, v), n, y0, y1)
for v, n in ((RV0, (0, -1)), (RV1, (0, 1))):                                # (the ramp's sides down to the ground)
    l = Line((-60, v), (-40, v), n); m = 8
    for i in range(m):
        a, b = l.L * i / m, l.L * (i + 1) / m; ya, yb = ramp_y(-60 + a) - 0.2, ramp_y(-60 + b) - 0.2; g = min(land(-60 + a, v + n[1] * 0.4), land(-60 + b, v + n[1] * 0.4)) - 0.5
        s.face('concrete', [l.P(a, 0, g), l.P(b, 0, g), l.P(b, 0, yb), l.P(a, 0, ya)], 0xb3b0ab, l.N); both(l.p(a), l.p(b), l.n, min(ya, yb))
e_ = Line((-40, RV0), (-40, RV1), (1, 0)); e_.block(s, 'concrete', 0, e_.L, -0.1, 0, 40.6, 45.1, 0xb3b0ab, 'itb'); both(e_.a, e_.b, e_.n, 45.0)
HOLES = [(-11, -157), (19, -157), (49, -157), (1.6, -144.6), (34, -144.6)]
for u, v in HOLES:                                                         # (openings that bring light down, railed round)
    q = bx(u, v, u + 4, v + 4)
    tiles(s, 'lamp', Polygon(q).buffer(-0.12, join_style=2), UNDER - 0.02, 2, 0xc6cbe4, -1, lit=True); tiles(s, 'glass', Polygon(q).buffer(-0.2, join_style=2), DECK + 0.03, 4, 0x55606c, 1)
    q = q if area(q) < 0 else q[::-1]
    for l in sides(q): rail(l.a, l.b, l.n, DECK)
cols = [(u, v) for u in np.arange(-46.8, 72, 8.2) for v in (-174.2, -166, -158, -149.6, -141.4)]
for u, v in cols:
    if RV0 - 1 < v < RV1 + 1 and u < -28: continue
    if u < -30 and v > -147.5: continue
    if abs(u + 4) < 4.4 and v > -147 or abs(u - 70) < 5 and v > -148: continue
    g = land(u, v) - 0.6; s.lathe('metal', u, v, [(0.2, g), (0.2, UNDER)], SNOW, 8, cap=False); post(u, v, 0.2, 0.2, UNDER - 0.05)
for u in np.arange(-42.7, 70, 8.2):
    for v in (-170, -153.8, -145.5):
        if u < -29 and v > -160: continue
        s.box('lamp', u - 0.7, u + 0.7, v - 0.07, v + 0.07, UNDER - 0.08, UNDER - 0.02, 0xffeccc, 't')
def bays(u0, u1, v0, v1, w=2.6, y=DECK + 0.012, blue=()):
    n = round((u1 - u0) / w)
    for i in range(n + 1): u = u0 + (u1 - u0) * i / n; s.face('line', [(u - 0.06, v0, y), (u + 0.06, v0, y), (u + 0.06, v1, y), (u - 0.06, v1, y)], 0xe9e6ef, (0, 0, 1))
    for i in blue: a, b = u0 + (u1 - u0) * i / n + 0.1, u0 + (u1 - u0) * (i + 1) / n - 0.1; s.face('line', [(a, v0, y - 0.004), (b, v0, y - 0.004), (b, v1, y - 0.004), (a, v1, y - 0.004)], 0x8fb0dc, (0, 0, 1))
bays(-43, 68.8, -175.2, -170.2); bays(-24, 68, -164.2, -159.2); bays(-24, 68, -159.2, -154.2); bays(9.2, 32.6, -146, -141, blue=(0, 1, 2)); bays(40.4, 63.8, -146, -141)
g = lambda u: land(u, -176.4)                                              # (along the south edge of the lower level: a low wall with grass on it, open in its middle)
for u0, u1 in ((-10, 19.4), (27.6, 48), (54, 68)):
    n = max(1, round((u1 - u0) / 5))
    for i in range(n): a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; y = max(g(a), g(b)) + 0.75; s.box('concrete', a, b, -176.0, -175.6, y - 1.5, y, 0xc4c1bb, 'b' + ('n' if i else '') ); [both((a, v), (b, v), (0, 1), y + 0.3) for v in (-176.0, -175.6)]
# the stair box, its bridge to the old halls, the black gate over the ramp's top
s.box('metal', 66, 74, -146, -139.0, 39.4, 49.3, 0x77787f, 'b'); s.box('concrete', 65.6, 74.4, -146.4, -138.6, 49.3, 49.55, INKY, ''); [both(p, q, n, 49.5) for p, q, n in (((66, -146), (74, -146), (0, -1)), ((66, -146), (66, -138), (-1, 0)), ((74, -146), (74, -138), (1, 0)))]; l = Line((66.6, -146), (73.4, -146), (0, -1)); curtain(l, 0, l.L, DECK, 49.0, 'shopglass', 1.7, 2.8, 0x7f8a90, 0.03, DECK); H.roofs.append(dict(p=bx(65.6, -146.4, 74.4, -137.9), y=49.55))
s.box('concrete', 74, 97, -144.2, -141.8, 45.2, 45.6, 0xcfccc7, 'zi'); [s.box('metal', 74, 97, v - 0.04, v + 0.04, 45.6, 46.7, 0xb9bfc6, 'bz') for v in (-144.1, -141.9)]; s.box('metal', 74, 97, -144.2, -141.8, 47.9, 48.05, 0xb9bfc6, ''); [s.bar('metal', (u, v, 45.6), (u, v, 47.9), 0.07, 0.07, 0x8d9097) for u in (78, 84, 90, 96) for v in (-144.1, -141.9)]
gate = Line((-31.5, RV0 - 0.4), (-31.5, RV1 + 0.4), (-1, 0)); y = 46.0
for x in (0.0, gate.L): s.bar('paint', gate.P(x, 0, 40.6), gate.P(x, 0, 51.0), 0.3, 0.3, INKY); post(*gate.p(x), 0.18, 0.18, 50.9)
gate.block(s, 'paint', -0.15, gate.L + 0.15, -0.2, 0.2, 49.7, 51.2, INKY, ''); letters(s, gate, gate.L / 2, 50.1, 'PARKLA', 0.75, 0xffd27a, 0.22, 'lamp', 0, HEAVY, True)

# ---------------------------------------------------------------- what stands on the roofs
panels(Polygon([(-27.8, -27.5), (-1.2, -27.5), (-1.2, -92.5), (-15.4, -92.5), (-15.4, -80)]).difference(unary_union([box(u, v, u + 4.2, v + 2.2) for u in (-20, -10) for v in (-36, -50, -64, -78)] + [box(-16, -89, -7, -79)])), HI)
def dome(u, v, w, d, y, col=0x8fa8ba): s.box('metal', u - w / 2, u + w / 2, v - d / 2, v + d / 2, y, y + 0.45, CAP, 'tb'); s.face('glass', [(u - w / 2, v - d / 2, y + 0.46), (u + w / 2, v - d / 2, y + 0.46), (u + w / 2, v + d / 2, y + 0.46), (u - w / 2, v + d / 2, y + 0.46)], col, (0, 0, 1))
for u in (-18, -8):
    for v in (-35, -49, -63, -77): dome(u, v, 3.4, 1.4, HI)
skylight([(95.5, -34), (103.5, -34), (103.5, -26), (95.5, -26)], 48.9, 1.6, 0.4, 0x9fb4c4, 1.6); skylight([(-15, -88), (-8, -88), (-8, -80), (-15, -80)], HI, 1.6, 0.5, 0x9fb4c4, 1.6)
for u in np.arange(12, 104, 11): dome(u, -88, 2.2, 1.6, HI)
for u in np.arange(28, 88, 12): dome(u, -40, 1.6, 1.6, 47.8); dome(u, -66, 1.6, 1.6, 47.8)
for i in range(6): u = 118 + i * 12.6; [s.face('glass', [(u, v0, y0 + 0.12), (u + 4.2, v0, y0 + 0.12), (u + 4.2, v1, y1 + 0.12), (u, v1, y1 + 0.12)], 0x4a5a6c, (0, 1 if v0 > -41 else -1, 1.6)) for (v0, y0), (v1, y1) in (((-53.6, 53.07), (-51.2, 53.97)), ((-31, 54.1), (-28.3, 53.1)))]
s.tube('metal', [(-27.4, -72, 49.6), (-26, -80, 49.6), (-26, -94.5, 49.6)], 0.8, 0xc2c6cb, 10); s.box('metal', -30.5, -25.0, -72.5, -66.5, LOWR, 51.0, 0xb4b8be, 'b'); post(-27.7, -69.5, 2.8, 3.0, 50.9)
for u0, v0, u1, v1, h in ((3, -44, 16, -36, 2.4), (26, -58, 34, -52, 2.0), (58, -56, 66, -50, 2.2), (-66, -90, -56, -82, 1.8), (-66, -44, -60, -38, 1.6), (20, -108, 30, -101, 1.6), (50, -108, 62, -102, 1.8), (76, -107, 84, -101, 1.6)):
    y = roof_at((u0 + u1) / 2, (v0 + v1) / 2); plantroom(u0, v0, u1, v1, y, h, dim(0xaeb2b8, 0.92 + 0.14 * rnd.random())); post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, y + h); [s.lathe('paint', u, v, [(0.55, y + h), (0.55, y + h + 0.12), (0.0, y + h + 0.08)], 0x3a3c44, 8, cap=False) for u in np.arange(u0 + 1.2, u1 - 0.6, 1.9) for v in ((v0 + v1) / 2 - 1.2, (v0 + v1) / 2 + 1.2)]
for i in range(44):
    q, y = (Polygon(bx(-72, -118, -37, -26)), LOWR) if i % 3 == 0 else (Polygon(bx(20, -80, 107, -36)), 47.8) if i % 3 == 1 else (Polygon(bx(-60, -24, 107, -11.5)), BAND); a0, b0, a1, b1 = q.bounds; u, v = a0 + 2 + (a1 - a0 - 4) * rnd.random(), b0 + 2 + (b1 - b0 - 4) * rnd.random(); h = 0.3 + 0.3 * rnd.random(); s.box('metal', u - h, u + h, v - h, v + h, y, y + 0.6 + h, dim(0xa9adb3, 0.8 + 0.3 * rnd.random()), 'b')

s.box('metal', 108.2, 111.7, -10.3, -0.35, 39.6, FR, INKY, 'b'); both((108.2, -0.35), (111.7, -0.35), (0, 1), FR); H.roofs.append(dict(p=bx(108.2, -10.3, 111.7, -0.35), y=FR))      # (what closes the gap to the house next door)

# ---------------------------------------------------------------- the map under it, what goes of it, and away
H.base = [([(-72, -10.4), (-36.5, -10.4), (-36.5, 0), (108.3, 0), (108.3, -107), (96.8, -118.4), (96.8, -137.9), (-34, -137.9), (-34, -119.5), (-72, -119.5)], FL, CL)]
ins = Polygon(H.base[0][0]).buffer(-0.5, join_style=2); H.dig = [(ins.intersection(box(-73, -100, 110, 1)), 40.72), (box(-30, -137.4, 96.3, -100).intersection(ins), 40.72), (box(-71.5, -119, -30, -100), 40.72), (box(109, -59.4, 188.9, -22), 40.6, True)]
H.ice = [RINK]; H.under = [(deck.difference(box(-50, -156.5, -28, -139)), UNDER - 0.1)]
H.hide = unary_union([Polygon(OUT).buffer(0.8, join_style=2), box(-42.6, -10.5, 109.1, 4.2), box(88.8, -10.6, 111.5, 6.4), box(74, -139.9, 97.8, -137), Polygon([(-46, -176.8), (70, -176.8), (74.6, -172.4), (74.6, -137), (-50.3, -137), (-50.3, -172)]), box(-62, -157, -45, -139), box(-77.5, -119, -71, -9)])
H.bright, H.small, H.dots, H.ways = 0.44, 2.5, 1536, 16
finish(ground=None, zones={'a': (-17, -68, 45, 86), 'b': (73, -68, 45, 80), 'c': (149, -41, 47, 46)}, power=1.3, free=H.hide)
