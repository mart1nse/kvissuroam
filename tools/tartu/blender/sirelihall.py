"""Inside Sireli 7a in Kõrveküla (src/world/sireli.js draws the house): up a ramp of boards onto the terrace, through the big glazed gable into the living
room and on into the kitchen (Martin, 27 Dec 2026: "make the indows glow and you can look into them. also this larrge window place you see here, make it so you
can drive upthe rterrace and drive thourgh the windowy part so you can enter the livign room / kitchen").
Known: the walls, the roofs and every window, off the pictures sireli.js was made from. Guessed: every room, the stair and all furniture; nobody's own home is
shown. The ramp is not there in life. The lower panes of the gable are sireli.js's own (a car breaks them).
The frame is that file's: u east along the house, v south (its -n), heights over the house's own foot (Y0 there, the ground's as it is in the map).
Run: /tmp/bv/bin/python tools/tartu/blender/sirelihall.py (after a new bake of the ground there Y0 is another: sireli.js floorY)"""
from inside import *

Y0 = 27.3476; ROT = math.radians(10); O = (4020.25, -2310.75)
Y = lambda y: Y0 + y
FL, CE, HEAD = Y(0.32), Y(2.87), Y(2.6)
MW, ML, XW, XS, XN, NR = 6.6, 12.3, -7.0, 4.78, 10.58, 7.68      # main house wide and long; the annex: its west wall, south and north walls, ridge
TAN = (4.75 - 2.9) / (NR - XS); T, TX = 0.3, 0.2                  # the walls' thickness, house and annex
OUT = [(XW, -XN), (0, -XN), (0, -ML), (MW, -ML), (MW, 0), (0, 0), (0, -XS), (XW, -XS)]
begin('sirelihall', O, (O[0] + math.cos(ROT), O[1] + math.sin(ROT)), OUT, FL, CE, HEAD, Y(6))
door('the glazed gable', (XW, -NR), 4.8, 0.4, g=FL + 0.04)
k, near, far = kit('in'), kit('near'), kit('far')
IVORY, WARM, SAGE, BLUSH, FRONT, STONE, OAKF, BLACKISH, BRASS = 0xf4ecdf, 0xefdfc9, 0x8fa392, 0xdcb3a6, 0x5f7a70, 0xe9e3d8, 0xc9a273, 0x33343a, 0xc9a557
roof = lambda u, v: Y(4.75 - abs(-v - NR) * TAN - 0.06)

# ---------------------------------------------------------------- what is driven on
LIVING, HOUSE = box(XW, -XN, 0, -XS), box(0, -ML, MW, 0); WELL = box(MW - T - 1.02, -6.5, MW - T, -2.4)
oak = lambda i, j: dim(OAKF, 0.88 + 0.2 * ((i * 5 + j * 3) % 5) / 4)
hall(LIVING, 'lit boards', oak, None, size=1.1, cy=roof); hall(HOUSE, 'lit boards', oak, IVORY, size=1.1); H.holes.append(WELL)
for a, b in ((-XN, -NR), (-NR, -XS)): tiles(k, 'lit boards', box(XW + 0.05, a, 0, b), roof, 1.4, IVORY, -1)
W0, W1 = -10.4, -14.9; LAWN = Y(-0.9)
hall(box(W0, -10.42, XW, -XS), None, ceil=None); hall(box(W0, -XS, 0, -1.55), None, ceil=None)                      # the porch's boards and the terrace's (sireli.js draws them)
ramp = slope((W0, -5, FL), (W0, -10, FL), (W1, -5, LAWN)); hall(box(W1, -10.2, W0, -5.1), None, ceil=None, plane=ramp)
s = kit('shell')
for i in range(30):                                          # (the ramp: boards across it on two side beams)
    a, b = W0 + (W1 - W0) * i / 30, W0 + (W1 - W0) * (i + 0.94) / 30; ya, yb = ramp(a, -7), ramp(b, -7); c = dim(0x84604e, 0.9 + 0.2 * ((i * 7) % 5) / 4)
    s.face('wood', [(a, -10.2, ya), (b, -10.2, yb), (b, -5.1, yb), (a, -5.1, ya)], c, (0, 0, 1)); s.face('wood', [(b, -10.2, yb), (b, -5.1, yb), (b, -5.1, yb - 0.04), (b, -10.2, yb - 0.04)], dim(c, 0.6), (-1, 0, 0))
for v, o in ((-10.2, -1), (-5.1, 1)): s.face('boards', [(W0, v, FL), (W1, v, LAWN), (W1, v, LAWN - 0.5), (W0, v, LAWN - 0.5)], 0x5f4438, (0, o, 0))
# the deck's edges, for a car on the lawn; the porch's closed north side and its two posts
for a, b, o in (((W0, -5.1), (W0, -1.55), (-1, 0)), ((W0, -10.42), (W0, -10.2), (-1, 0)), ((W0, -1.55), (0, -1.55), (0, 1))): wall(a, b, o, FL - 0.02)
for v, o in ((-10.2, -1), (-5.1, 1)): wall((W0, v), (W0 - 2.6, v), (0, o), Y(-0.3))
both((-9.2, -10.5), (XW, -10.5), (0, -1), Y(2.9)); wall((W0, -10.42), (-9.2, -10.42), (0, -1), FL - 0.02)
for v in (-(XS + 0.1), -(XN - 0.1)): post(-9.31, v, 0.13, 0.13, Y(2.9))
# what stands on the terrace: table and chairs, loungers, bench, barbecue, the canopy's posts
for u, v, a, b in ((-2.9, -3.15, 1.0, 1.0), (-7.0, -2.6, 0.8, 0.75), (-5.45, -4.4, 0.55, 0.2), (-0.75, -2.2, 0.3, 0.3), (-0.75, -4.15, 0.25, 0.5)): post(u, v, a, b, FL + 0.9)
for u in (-4.7, -3.15, -1.6, -0.12): post(u, -1.545, 0.06, 0.06, Y(2.56))


# ---------------------------------------------------------------- walls with their windows
def glazed(l, t, opens, col, y0, y1, dado=None, skirt=True):
    """A wall seen from its room: opens [(s0, s1, y0, y1, curtain)] over the house's foot, real holes with clear glass at the outer face; from afar a lit sheet."""
    gone = []; back = Line(l.a, l.b, (-l.n[0], -l.n[1]))
    for a, b, p, q, cloth in opens:
        P = [(a, Y(p)), (a, Y(q)), (b, Y(q)), (b, Y(p))]; gone.append(Polygon(P)); edge(k, l, P, -t + 0.03, 0, 'lit render', IVORY, foot=True); l.sheet(near, 'clear', a, b, Y(p), Y(q), 0x6e6656, -t + 0.05)
        m = Y(p) + (q - p) * 0.45; z = 0.92 + 0.16 * rnd.random()
        for c, d, e, f in ((Y(p), m, 0x8d6f52, 0xd9b283), (m, Y(q), 0xd9b283, 0xf0cf9c)): back.sheet(far, 'lit render', a, b, c, d, lambda u, v, y, c=c, e=e, f=f: dim(e if y < c + 0.01 else f, z), t - 0.06)
        if cloth:
            w = min(0.42, (b - a) * 0.2); f0 = max(y0, Y(p) - 0.25)
            for c, d in ((a - 0.16, a - 0.16 + w), (b + 0.16 - w, b + 0.16)):
                n = 5
                for i in range(n): x = c + (d - c) * i / n; l.block(k, 'lit cloth', x, x + (d - c) / n, 0.05, 0.09 + 0.03 * (i % 2), f0, Y(q) + 0.16, dim(cloth, 0.92 + 0.12 * (i % 2)), 'itb')
            l.block(k, 'lit metal', a - 0.25, b + 0.25, 0.08, 0.11, Y(q) + 0.16, Y(q) + 0.19, BLACKISH, 'i')
    top = Polygon([(0, y0), (l.L, y0), (l.L, y1), (0, y1)]) if not callable(y1) else Polygon([(0, y0), *[(x, y1(*l.p(x))) for x in ((l.L, 0) if l.L < 3 else (l.L, l.at(l.a[0], -NR), 0))]])
    plate(k, l, top.difference(unary_union(gone)) if gone else top, 'lit render', col, 1.1)
    if skirt:
        x = 0.0
        for a, b in sorted((q[0], q[1]) for q in opens if q[2] < 0.6) + [(l.L, l.L)]:
            if a - x > 0.1: l.block(k, 'lit wood', x, a, 0, 0.03, y0, y0 + 0.1, 0xfbf7ee, 'iazb')
            x = b


SW, NW = -XS - TX, -XN + TX
south = Line((XW, SW), (T, SW), (0, -1)); north = Line((XW, NW), (T, NW), (0, 1))
glazed(south, TX + 0.03, [(1.25, 2.0, 0.38, 2.45, None), (2.8, 5.7, 0.38, 2.5, 0xe8d9c4)], IVORY, FL, roof(0, SW))
glazed(north, TX + 0.03, [(4.4, 5.2, 1.1, 2.0, None), (2.9, 3.7, 1.1, 2.0, None), (1.4, 1.75, 0.4, 2.2, None)], BLUSH, FL, roof(0, NW))
# the gable from inside: a strip of wall on each side of its glass
for a, b in ((-XN + TX, -10.08), (-5.28, -XS - TX)):
    l = Line((XW + 0.04, a), (XW + 0.04, b), (1, 0)); q = Polygon([(0, FL), (l.L, FL), (l.L, roof(0, b)), (0, roof(0, a))]); plate(k, l, q, 'lit render', IVORY, 1.2)
G0, G1 = -10.08, -5.28; g_ = lambda v: roof(0, v) - 0.08
for K_, part, col in ((near, 'clear', lambda u, v, y: 0x6e6656), (far, 'lit render', lambda u, v, y: mixed(0xcfa677, 0xf2d3a2, min(1, (y - HEAD) / 1.4)))):
    for a, b in ((G0, -NR), (-NR, G1)): K_.face(part, [(XW - 0.04, a, Y(2.66)), (XW - 0.04, b, Y(2.66)), (XW - 0.04, b, g_(b)), (XW - 0.04, a, g_(a))], col, (-1, 0, 0))
for i in range(4): a = G0 + 1.2 * i; far.face('lit render', [(XW + 0.02, a, FL), (XW + 0.02, a + 1.2, FL), (XW + 0.02, a + 1.2, Y(2.66)), (XW + 0.02, a, Y(2.66))], lambda u, v, y: 0x8a6a4c if y < FL + 0.1 else 0xcfa677, (-1, 0, 0))
# the broad opening between the annex and the house
A, B, OT = -10.1, -5.2, Y(2.68)
l = Line((-0.04, NW), (-0.04, SW), (-1, 0)); q = Polygon([(0, FL), (l.L, FL), (l.L, roof(0, SW)), (l.at(0, -NR), roof(0, -NR)), (0, roof(0, NW))]); w_ = rect(l.at(0, A), l.at(0, B), FL - 1, OT); plate(k, l, q.difference(w_), 'lit render', WARM, 1.1)
west = Line((T, -ML + T), (T, -T), (1, 0)); w2 = rect(west.at(0, A), west.at(0, B), FL - 1, OT)
gone = rect(ML - T - 4.1, ML - T - 1.75, Y(0.38), Y(2.5)); plate(k, west, rect(0, west.L, FL, CE).difference(unary_union([w2, gone])), 'lit render', IVORY, 1.1)
part = Line((T, -4.6), (T, -T), (1, 0)); glazed(part, T, [(4.6 - 4.1, 4.6 - 1.75, 0.38, 2.5, 0xe8d9c4)], IVORY, FL, FL + 0.001, skirt=False)
for v, o in ((A, 1), (B, -1)):
    k.box('lit wood', -0.06, T + 0.02, v - 0.02 + o * -0.005, v + 0.02 + o * -0.005, FL, OT, 0xfbf7ee, 'b'); wall((0, v), (T, v), (0, o), Y(3))
k.box('lit wood', -0.06, T + 0.02, A, B, OT - 0.05, OT, 0xfbf7ee, 't')
for a, b in ((-XN, A), (B, -XS)): both((T, a), (T, b), (1, 0), Y(6))
wall((T, -ML + T), (T, A), (1, 0), Y(6)); wall((T, B), (T, -T), (1, 0), Y(6))
for x0, x1, v, o in ((XW, 0, SW, -1), (XW, 0, NW, 1), (T, MW - T, -T, -1), (T, MW - T, -ML + T, 1)): wall((x0, v), (x1, v), (0, o), Y(6))
wall((MW - T, -ML + T), (MW - T, -T), (-1, 0), Y(6))
g = Line((T, -T), (MW - T, -T), (0, -1)); glazed(g, T, [(3.6, 4.55, 0.35, 2.25, None)], IVORY, FL, CE)
b = Line((T, -ML + T), (MW - T, -ML + T), (0, 1)); glazed(b, T, [(4.65, 5.25, 0.35, 2.1, None)], SAGE, FL, CE)
r = Line((MW - T, -ML + T), (MW - T, -T), (-1, 0)); glazed(r, T + 0.04, [(ML - T - 8.7, ML - T - 8.35, 0.34, 2.25, None)], IVORY, FL, CE)
for l, a, c, col in ((r, ML - T - 8.2, ML - T - 7.2, 0x7a5243), (b, 0.9, 1.8, 0xf4efe4)):             # the front door and the back door, shut
    l.block(k, 'lit wood', a - 0.07, c + 0.07, 0, 0.03, FL, Y(2.36), 0xfbf7ee, 'ib'); l.block(k, 'lit wood', a, c, 0.03, 0.045, FL + 0.01, Y(2.29), col, 'ib'); l.block(k, 'lit metal', c - 0.14, c - 0.05, 0.045, 0.09, FL + 1.0, FL + 1.03, BRASS, 'i')

# ---------------------------------------------------------------- the living room
rug = lambda i, j: (0xb98a86, 0xc9a19a, 0xd8c3ad)[(i + 2 * j) % 3]
tiles(k, 'lit cloth', box(-5.6, -9.4, -1.7, -7.0), FL + 0.012, 0.65, rug, 1)
sofa(k, -3.05, -9.9, (-1, 0), 2.3, 0x7f93a6); sofa(k, -5.3, -9.88, (-1, 0), 0.95, 0xc98f6d)
for u, c in ((-3.9, 0xe0b46c), (-2.2, 0xd8a0a0), (-3.45, 0xe9e0d0)): k.box('lit cloth', u - 0.2, u + 0.2, -10.08, -9.94, FL + 0.44, FL + 0.82, c, 'b')
plant(k, -6.35, -9.8, 1.3, 0.28)
u, v = -0.5, SW - 0.42                                             # the stove, its fire and its pipe
k.lathe('lit metal', u, v, [(0.3, FL), (0.3, FL + 0.06), (0.26, FL + 0.07), (0.26, FL + 1.12), (0.0, FL + 1.13)], BLACKISH, 14); k.lathe('lit metal', u, v, [(0.075, FL + 1.12), (0.075, roof(u, v))], BLACKISH, 8); post(u, v, 0.28, 0.28, FL + 1.2)
k.box('lamp', u - 0.15, u + 0.15, v - 0.275, v - 0.262, FL + 0.42, FL + 0.8, lambda x, y, z: 0xff9a3c if z < FL + 0.6 else 0xc8501e, 'esbt', lit=True); H.lamps.append((u, v - 0.5, FL + 0.6, 1.2))
l = Line((-1.75, NW), (-0.15, NW), (0, 1))                       # the books
l.block(k, 'lit wood', 0, 1.6, 0, 0.02, FL, Y(2.4), dim(OAKF, 0.7), 'iaz'); post(-0.95, NW + 0.16, 0.8, 0.17, Y(2.4))
for x in (0, 0.52, 1.04, 1.56): l.block(k, 'lit wood', x, x + 0.04, 0.02, 0.3, FL, Y(2.4), OAKF, 'ib')
for j in range(6):
    y = FL + 0.06 + 0.4 * j; l.block(k, 'lit wood', 0, 1.6, 0.02, 0.3, y - 0.03, y, OAKF, 'iaz')
    for i in range(3):
        x = 0.06 + 0.52 * i
        while j < 5 and x < 0.06 + 0.52 * i + (0.42 if (i + j) % 3 else 0.2): w = 0.035 + 0.03 * rnd.random(); l.block(k, 'lit cloth', x, x + w - 0.004, 0.05, 0.24, y, y + 0.22 + 0.1 * rnd.random(), rnd.choice((0xa85b4a, 0x4f6f86, 0xd9b26a, 0xe9e0d0, 0x6f8a6b, 0x7a5a78, 0x39424f)), 'iab'); x += w
for u, y in ((-5.6, 3.25), (-3.5, 3.05), (-1.4, 3.25)):          # three round lamps under the ridge
    k.bar('lit metal', (u, -NR, Y(y)), (u, -NR, roof(u, -NR)), 0.015, 0.015, BLACKISH, 'az'); k.lathe('lamp', u, -NR, [(0.02, Y(y) - 0.38), (0.15, Y(y) - 0.33), (0.21, Y(y) - 0.19), (0.15, Y(y) - 0.05), (0.03, Y(y))], 0xffe2b0, 12); H.lamps.append((u, -NR, Y(y) - 0.5, 4.2))
def picture(l, s, y, w, h, cols, frame=BLACKISH):
    l.block(k, 'lit wood', s - w / 2 - 0.03, s + w / 2 + 0.03, 0, 0.03, y - 0.03, y + h + 0.03, frame, 'i'); n = len(cols)
    for i, c in enumerate(cols): l.sheet(k, 'lit render', s - w / 2, s + w / 2, y + h * i / n, y + h * (i + 1) / n, c, 0.035)
picture(south, 0.72, FL + 1.1, 0.6, 0.85, (0x6f7fa3, 0xb18fb0, 0xe8a98c, 0xf3d6a4)); picture(Line((-0.04, NW), (-0.04, SW), (-1, 0)), 2.7, Y(3.0), 1.5, 0.75, (0x31455c, 0x5d7f93, 0xa8bcc0, 0xeed9b6))

# ---------------------------------------------------------------- the kitchen, the table, the stair
l = b; c0, c1 = 2.05, 4.45
l.block(k, 'lit wood', c0, c1, 0, 0.56, FL, FL + 0.1, BLACKISH, 'ib'); l.block(k, 'lit boards', c0, c1, 0, 0.6, FL + 0.1, FL + 0.88, FRONT, 'ib'); l.block(k, 'lit slabs', c0 - 0.02, c1 + 0.02, 0, 0.63, FL + 0.88, FL + 0.92, STONE, 'i'); l.block(k, 'lit boards', c0, c1, 0, 0.36, FL + 1.5, FL + 2.2, FRONT, 'i')
l.sheet(k, 'lit slabs', c0, c1, FL + 0.92, FL + 1.5, 0xf3ede2, 0.012); l.block(k, 'lamp', c0 + 0.05, c1 - 0.05, 0.2, 0.25, FL + 1.488, FL + 1.5, 0xffe9c4, 't', lit=True); H.lamps += [(*l.p(c0 + 0.6 * i + 0.3, 0.4), FL + 1.42, 0.55) for i in range(4)]
for i in range(1, 4):
    x = c0 + 0.6 * i
    for y0, y1, o in ((FL + 0.12, FL + 0.87, 0.6), (FL + 1.51, FL + 2.19, 0.36)): l.block(k, 'lit render', x - 0.006, x + 0.006, o, o + 0.004, y0, y1, dim(FRONT, 0.5), 'iaztb')
for i in range(4): x = c0 + 0.6 * i + 0.3; l.block(k, 'lit metal', x - 0.12, x + 0.12, 0.6, 0.625, FL + 0.78, FL + 0.795, BRASS, 'i'); l.block(k, 'lit metal', x - 0.12, x + 0.12, 0.36, 0.385, FL + 1.55, FL + 1.565, BRASS, 'i')
l.block(k, 'lit metal', c0 + 0.62, c0 + 1.18, 0.6, 0.612, FL + 0.16, FL + 0.74, BLACKISH, 'i'); l.block(k, 'lamp', c0 + 0.7, c0 + 1.1, 0.612, 0.614, FL + 0.3, FL + 0.55, 0xe8a25a, 'iaztb', lit=True)      # the oven
l.block(k, 'lit metal', c0 + 0.65, c0 + 1.15, 0.08, 0.55, FL + 0.92, FL + 0.927, BLACKISH, 'ib')
x = c0 + 1.8; q = l.p(x, 0.12); k.bar('lit metal', (*q, FL + 0.92), (*q, FL + 1.22), 0.025, 0.025, BRASS); k.bar('lit metal', (*q, FL + 1.21), (*l.p(x, 0.32), FL + 1.21), 0.022, 0.022, BRASS)
for x, c, h in ((c0 + 0.2, 0xd98f5c, 0.2), (c0 + 0.36, 0xe9e0d0, 0.15), (c1 - 0.2, 0x6f8a6b, 0.24)): k.lathe('lit render', *l.p(x, 0.22), [(0.05, FL + 0.92), (0.07, FL + 0.95), (0.06, FL + 0.92 + h), (0.0, FL + 0.92 + h)], c, 8)
post(T + (c0 + c1) / 2, -ML + T + 0.31, (c1 - c0) / 2, 0.32, CE)
l.block(k, 'lit metal', 5.36, 5.98, 0, 0.62, FL, FL + 2.0, 0xc9cdd2, 'ib'); l.block(k, 'lit render', 5.36, 5.98, 0.62, 0.624, FL + 0.7, FL + 0.71, 0x6d7278, 'iaztb'); post(MW - T - 0.32, -ML + T + 0.31, 0.32, 0.32, CE)          # the fridge
IU, IV = 3.3, -10.45                                              # the island, its stools and lamps
k.box('lit boards', IU - 1.0, IU + 1.0, IV - 0.34, IV + 0.3, FL, FL + 0.88, 0xc79a6b); k.box('lit slabs', IU - 1.08, IU + 1.08, IV - 0.4, IV + 0.44, FL + 0.88, FL + 0.93, STONE); post(IU, IV, 1.05, 0.4, FL + 1.0)
for i in range(3):
    u = IU - 0.65 + 0.65 * i; k.lathe('lit cloth', u, IV + 0.4, [(0.0, FL + 0.64), (0.17, FL + 0.64), (0.17, FL + 0.7), (0.0, FL + 0.71)], 0xb0705a, 10); k.lathe('lit metal', u, IV + 0.4, [(0.14, FL), (0.03, FL + 0.03), (0.025, FL + 0.64)], BLACKISH, 8)
    k.bar('lit metal', (u, IV, FL + 1.95), (u, IV, CE), 0.012, 0.012, BLACKISH, 'az'); k.lathe('lit metal', u, IV, [(0.13, FL + 1.7), (0.09, FL + 1.88), (0.02, FL + 1.95)], BRASS, 12); k.lathe('lamp', u, IV, [(0.0, FL + 1.69), (0.12, FL + 1.705)], 0xffe6ba, 12, False); H.lamps.append((u, IV, FL + 1.6, 1.9))
k.lathe('lit render', IU + 0.55, IV, [(0.08, FL + 0.93), (0.19, FL + 1.02), (0.17, FL + 1.02), (0.05, FL + 0.95)], 0xf4efe4, 12)
for i in range(5): t = i * 1.26; k.lathe('lit render', IU + 0.55 + 0.08 * math.cos(t), IV + 0.08 * math.sin(t), [(0.02, FL + 0.97), (0.045, FL + 1.0), (0.02, FL + 1.045)], (0xd9713c, 0xe0b04a, 0xb8463a)[i % 3], 6)
DU, DV = 2.35, -1.95                                              # the dining table
table(k, DU, DV, (1, 0), 2.0, 0.9, OAKF); post(DU, DV, 1.05, 0.85, FL + 0.9)
for i in range(3):
    for s_ in (-1, 1): chair(k, DU - 0.62 + 0.62 * i, DV + s_ * 0.68, (-s_, 0), (0x5f7a70, 0xd9b26a, 0xb0705a)[(i + (s_ > 0)) % 3])
for u in (DU - 0.5, DU + 0.5):
    k.bar('lit metal', (u, DV, FL + 1.75), (u, DV, CE), 0.012, 0.012, BLACKISH, 'az'); k.lathe('lit cloth', u, DV, [(0.24, FL + 1.45), (0.14, FL + 1.68), (0.02, FL + 1.75)], 0xe9d9bd, 14); k.lathe('lamp', u, DV, [(0.0, FL + 1.47), (0.22, FL + 1.46)], 0xffe6ba, 14, False); H.lamps.append((u, DV, FL + 1.35, 2.6))
k.lathe('lit render', DU, DV, [(0.05, FL + 0.74), (0.08, FL + 0.82), (0.04, FL + 0.94)], 0x86a3b8, 10); [k.bar('lit cloth', (DU, DV, FL + 0.9), (DU + 0.13 * math.cos(t), DV + 0.13 * math.sin(t), FL + 1.18), 0.03, 0.03, (0xd8a0a0, 0xe0b46c, 0x7f9a6e)[i % 3]) for i, t in enumerate(np.arange(0, 6.2, 0.9))]
U0, U1, N = MW - T - 0.95, MW - T, 14                               # the stair up along the east wall
for i in range(N):
    a = -6.4 + 0.27 * i; y = FL + (Y(3.2) - FL) * (i + 1) / N; k.box('lit wood', U0, U1, a, a + 0.31, y - 0.05, y, OAKF, 'e'); k.box('lit render', U0 + 0.02, U1, a + 0.02, a + 0.05, y - 0.2, y - 0.05, 0xf8f3ea, 'etb')
    if i % 2 == 0: k.bar('lit metal', (U0 + 0.03, a + 0.12, y), (U0 + 0.03, a + 0.12, min(CE, y + 0.95)), 0.02, 0.02, BLACKISH, 'az')
post((U0 + U1) / 2, -4.5, 0.48, 1.95, CE)
for l_ in (Line((U0 - 0.07, -6.5), (U0 - 0.07, -2.4), (1, 0)), Line((U1, -6.5), (U1, -2.4), (-1, 0)), Line((U0 - 0.07, -2.4), (U1, -2.4), (0, -1)), Line((U0 - 0.07, -6.5), (U1, -6.5), (0, 1))): l_.sheet(k, 'lit render', 0, l_.L, CE, Y(3.6), IVORY)
tiles(k, 'lit render', WELL, Y(3.6), 1.2, IVORY, -1); H.lamps.append(((U0 + U1) / 2, -3.4, Y(3.4), 1.2))
s0 = r.at(0, -11.2); r.block(k, 'lit wood', s0, s0 + 1.9, 0, 0.4, FL + 0.12, FL + 0.5, OAKF, 'i'); post(MW - T - 0.2, -10.25, 0.2, 0.97, FL + 1.2)     # the television, seen from the lawn
r.block(k, 'lit metal', s0 + 0.12, s0 + 1.78, 0.02, 0.06, FL + 0.72, FL + 1.68, BLACKISH, 'i')
for i, (c, d) in enumerate(((0x2b3a78, 0x6a4aa0), (0xb05a9a, 0xe88a8a), (0xf0b27a, 0xf7dca0))): r.block(k, 'lamp', s0 + 0.15, s0 + 1.75, 0.06, 0.062, FL + 0.75 + 0.3 * i, FL + 1.05 + 0.3 * i, lambda u, v, y, c=c, d=d, y0=FL + 0.8 + 0.3 * i: c if y < y0 else d, 'iaztb', lit=True)
H.lamps.append((MW - T - 0.5, -10.25, FL + 1.2, 0.8)); spots(k, box(0.8, -9.4, 5.2, -3.4), 2.1, 1.5, 0.07)
picture(west, west.at(0, -0.9), FL + 1.0, 0.7, 0.95, (0x8a5a4a, 0xd9a07a, 0xf0dcb8)); plant(k, MW - 0.65, -0.65, 1.5, 0.3)

# ---------------------------------------------------------------- upstairs: what is seen through its windows from below
LOW, UP = Y(3.62), Y(5.72)
def room(u0, v0, u1, v1, col, wins, lamp, cloth):
    """wins: {side: [(n or e from, to, y0, y1)]}, side s w e n."""
    for side, a, b_, out in (('s', (u0, v1), (u1, v1), (0, -1)), ('n', (u0, v0), (u1, v0), (0, 1)), ('w', (u0, v0), (u0, v1), (1, 0)), ('e', (u1, v0), (u1, v1), (-1, 0))):
        l = Line(a, b_, out); W = []
        for p, q, y0, y1 in wins.get(side, ()): m = sorted((l.at(p, 0), l.at(q, 0)) if side in 'sn' else (l.at(0, -p), l.at(0, -q))); W.append((*m, y0, y1, cloth))
        glazed(l, T + (0.04 if side == 'e' else 0), W, col, LOW, UP, skirt=False)
    tiles(k, 'lit render', box(u0, v0, u1, v1), UP, 1.4, IVORY, -1); tiles(k, 'lit boards', box(u0, v0, u1, v1), LOW, 1.6, OAKF, 1); u, v = (u0 + u1) / 2, (v0 + v1) / 2
    k.bar('lit metal', (u, v, UP - 0.3), (u, v, UP), 0.015, 0.015, BLACKISH, 'az'); k.lathe('lamp', u, v, [(0.05, UP - 0.62), (0.24, UP - 0.55), (0.26, UP - 0.4), (0.1, UP - 0.3)], lamp, 12); H.lamps.append((u, v, UP - 0.75, 4.0))
room(T, -3.9, MW - T, -T, 0xc9b7cf, {'s': [(1.5, 2.9, 3.9, 5.3)], 'w': [(1.9, 3.4, 3.9, 5.3)]}, 0xffdfae, 0xe9dcc6)
room(T, -11.9, 3.4, -7.0, 0xa9bccb, {'w': [(8.5, 10.1, 4.15, 5.45)]}, 0xffe6bf, 0xd9b283)
room(3.5, -8.4, MW - T, -4.0, 0xe3c9a8, {'e': [(4.6, 5.8, 4.2, 5.3), (6.8, 8.0, 4.2, 5.3)]}, 0xffdfae, 0xc98f7f)
room(3.5, -11.9, MW - T, -8.5, 0xb9cdb8, {'e': [(9.0, 10.2, 4.2, 5.3)]}, 0xffe6bf, 0xe9dcc6)
for u0, u1, v, d, h, c in ((4.4, 6.0, -0.45, -1, 1.5, 0xf4efe4), (1.2, 2.6, -11.75, 1, 1.45, OAKF)): k.box('lit wood', u0, u1, v, v + d * 0.55, LOW, LOW + h, c, 'b')      # (wardrobes)

# ---------------------------------------------------------------- the light that falls out onto the boards
def pool(u0, v0, u1, v1, d, col):
    """From the line (u0, v0) - (u1, v1) out to d (du, dv), gone at its end."""
    n = 6; y = FL + 0.012
    for i in range(n):
        f, g = (i / n), ((i + 1) / n); c = lambda t: dim(col, (1 - t) ** 1.6); q = [(u0 + d[0] * f, v0 + d[1] * f, y), (u1 + d[0] * f, v1 + d[1] * f, y), (u1 + d[0] * g, v1 + d[1] * g, y), (u0 + d[0] * g, v0 + d[1] * g, y)]
        k.face('glow', q, lambda u, v, y, f=f, g=g: c(f) if abs((u - u0) * (d[0] != 0) + (v - v0) * (d[1] != 0) - (d[0] + d[1]) * f) < 1e-3 else c(g), (0, 0, 1), True)
pool(XW - 0.12, -10.05, XW - 0.12, -5.3, (-3.2, 0), 0x6b4c26); pool(-4.2, -XS + 0.06, -1.3, -XS + 0.06, (0, 1.9), 0x553c1e); pool(-0.06, -4.1, -0.06, -1.75, (-1.9, 0), 0x553c1e)

# (evening lamps: all that they light leans to gold, or the rooms read as white boxes under the violet sky)
for n, k_ in K.items():
    if n.startswith('in_'):
        for f in k_.f:
            if f.part.startswith('lit'): f.c = [tuple(q * w for q, w in zip(c, (1.06, 0.84, 0.56))) for c in f.c]

H.hide = Polygon(OUT).buffer(0.7, join_style=2).union(box(W1, -10.6, 0, -1.4))
finish(ground=Y(-0.5), power=1.0, free=unary_union([box(XW - 0.3, -XN - 0.3, 0.3, -XS + 0.3), box(-0.3, -ML - 0.3, MW + 0.3, 0.3), box(W1, -10.5, XW, -1.2), box(XW, -XS, 0, -1.2)]))
