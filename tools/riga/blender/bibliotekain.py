"""The National Library of Latvia from inside, after some fifteen open photographs of its ground floor: one long hall of dark polished granite between square pillars of grey steel, open upwards
through eight floors to the light in the roof; round it a gallery a floor, each a little further in than the one below, its foot of grey metal panels, glass and a rail of pale wood over it, a line of
light under the lowest; the people's bookshelf, five floors of books behind a grid of black steel, at one end, stairs that cross like an X at the other; pale birch on the walls, black leather sofas,
planters of pale slats. The entrance, the river front's tall glass and the atrium's height are the real house's. No plan of its ground floor was found: which end the books stand at, and where the
desk, the cloakroom, the exhibition and the cafe are, is guessed. One of the two turning doors stands open here as a wide one, and so does the glass of one bay by the terrace, or no car would come in.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/bibliotekain.py"""
from inside import *

F0, C0, TOP = 5.5, 10.2, 40.0; BIRCH, SLAT, STEEL_, DARKM, SOFFIT, PANEL, LEATHER = 0xecd9b6, 0xdcc296, 0xaeb3b8, 0x4a4e54, 0x9da2a8, 0xc3bcae, 0x4a4b52; halls.LAMP = (1.0, 0.95, 0.88)
LOBBY, MAIN = box(-59.4, -26.4, -40.0, -9.0), box(-40.0, -22.2, 62.0, 14.0); WELL = box(-8.0, -11.0, 28.0, 6.0); BAY = 34.77
start('biblioteka', (-119.0, 1170.0), 46.327, list(LOBBY.union(MAIN).exterior.coords[:-1]), F0, C0, 43.0, sun=230); k, near = kit('in'), kit('near')
inn = way('entrance', (-59.4, -19.3), 2.6, 0.6, 1.0, head=2.8, col=0xd9d3c6, g=5.5, seen=0.4, out=1.2)
bay = way('terrace', (BAY, -22.2), 2.6, 0.6, 2.7, head=4.0, col=0xaebcb8, g=4.93, seen=0.4, out=0.05)

# ---------------------------------------------------------------- the floor: polished granite, dark slabs and darker ones in a loose chequer; the ceiling: grey metal with round lamps in it
GRAN = (0x7c8086, 0x5f6369, 0x70747b, 0x565a61)
def granite(i, j): return dim(GRAN[(i + j) % 2 + (2 if (i * 7 + j * 13) % 5 < 2 else 0)], 0.93 + 0.14 * rnd.random())
hall(H.poly, 'lit polished', granite, lambda i, j: dim(SOFFIT, 0.97 + 0.06 * ((i + j) % 2)), 1.6, csize=2.4)
WINS = [(s + 1.37, -22.2, 2.7, 5.9, 9.6, dict(rise=0.0, lights=2, plain=True, deep=0.35)) for s in (18.4 + 3.747 * i for i in range(12)) if s + 2.8 < 62 and abs(s + 1.37 - BAY) > 1.5]
WINS += [(-37.4 + 5.0 * i, -22.2, 4.4, 5.8, 9.8, dict(rise=0.0, lights=4, plain=True, deep=0.3)) for i in range(11)] + [(-55.5 + 5.2 * i, -26.4, 4.6, 5.8, 9.4, dict(rise=0.0, lights=4, plain=True, deep=0.3)) for i in range(3)]
WINS += [(-59.4, v, 1.5, 5.8, 8.2, dict(rise=0.0, lights=1, plain=True, deep=0.3)) for v in (-23.9, -16.6)]
walls_(k, WINS, C0, 'lit render', lambda *q: dim(BIRCH, 0.95 + 0.09 * rnd.random()), base=(0.18, 'lit render', DARKM), holes=[((-59.4, -19.3), inn), ((BAY, -22.2), bay)], size=2.4)

# ---------------------------------------------------------------- the atrium: the galleries, floor over floor, each 0.55 m further in
FL = [11.0, 15.8, 20.6, 25.4, 30.2, 35.0]; IN, DEEP, FASC = 0.55, 4.2, 1.25; ringat = lambda f: WELL.buffer(-IN * f, join_style=2); H.holes.append(WELL)
def around(poly): return [Line(l.a, l.b, l.I[:2]) for l in sides(list(poly.exterior.coords[:-1]))]                # (each looks into the hole)
def flight(l, o, s0, s1, y0, y1, w=1.5):
    """A stair up along a line, a landing half way: white steel at its side, yellow under it and on its steps."""
    m, ym, e = (s0 + s1) / 2, (y0 + y1) / 2, 0.9 * (1 if s1 > s0 else -1); P = [(s0, y0), (m - e, ym), (m + e, ym), (s1, y1)]
    for (a, ya), (b, yb) in zip(P, P[1:]):
        k.face('lit render', [l.P(a, o, ya - 0.42), l.P(b, o, yb - 0.42), l.P(b, o, yb + 0.1), l.P(a, o, ya + 0.1)], 0xf6f4ef, l.N); k.face('lit render', [l.P(a, o, ya - 0.42), l.P(b, o, yb - 0.42), l.P(b, o - w, yb - 0.42), l.P(a, o - w, ya - 0.42)], 0xf0c63e, (0, 0, -1))
        k.face('lit render', [l.P(a, o, ya + 0.1), l.P(b, o, yb + 0.1), l.P(b, o - w, yb + 0.1), l.P(a, o - w, ya + 0.1)], 0xe9bd3a, (0, 0, 1)); k.face('lit wood', [l.P(a, o, ya + 1.0), l.P(b, o, yb + 1.0), l.P(b, o, yb + 1.09), l.P(a, o, ya + 1.09)], BIRCH, l.N)
        near.face('clear', [l.P(a, o, ya + 0.1), l.P(b, o, yb + 0.1), l.P(b, o, yb + 1.0), l.P(a, o, ya + 1.0)], 0x5a6f74, l.N)
for f, y in enumerate(FL):
    R = ringat(f); foot = C0 if f == 0 else y - FASC; up = (FL[f + 1] - FASC) if f + 1 < len(FL) else TOP; wide = WELL.buffer(DEEP, join_style=2)
    for i, l in enumerate(around(R)):
        n = max(2, round(l.L / 2.4)); end = l.L < 20; books = end and l.p(0)[0] > 10; stairs = end and not books; q = lambda j: l.L * j / n; cu, cv = l.p(l.L / 2)
        for j in range(n):                                                   # (panels of grey metal, a dark band of slats at their foot, glass and a pale rail over them)
            c = dim(PANEL, 0.95 + 0.08 * rnd.random()); l.sheet(k, 'lit render', q(j) + 0.015, q(j + 1) - 0.015, foot + 0.34, y + 0.14, c, 0.0)
        l.sheet(k, 'lit render', 0, l.L, foot + 0.04, y + 0.12, 0x6d6a64, -0.02); l.sheet(k, 'lit render', 0, l.L, foot, foot + 0.34, DARKM, 0.005); l.block(k, 'lit render', 0, l.L, -0.06, 0.03, y + 0.14, y + 0.2, 0x8f949a, 'i')
        l.sheet(near, 'clear', 0, l.L, y + 0.2, y + 1.08, 0x5a6f74); l.block(k, 'lit wood', 0, l.L, -0.05, 0.05, y + 1.08, y + 1.16, BIRCH, '')
        if f < 2: l.block(k, 'lamp', 0.2, l.L - 0.2, 0.0, 0.05, foot + 0.36, foot + 0.46, 0xfffaf0, 'i', lit=True); H.lamps += [(*l.p(l.L * (j + 0.5) / 6, 0.5), foot + 0.3, 2.2) for j in range(6)]
        d = IN * f + DEEP                                                     # (the gallery behind it: its floor, its wall of birch, glass and books, its ceiling with a lamp every few metres)
        for j in range(n):
            a, b = q(j), q(j + 1); kind = (j * 3 + f + i) % 5; l.sheet(k, 'lit wood', a, b, y + 0.12, up, dim(BIRCH, 0.96 + 0.06 * rnd.random()), -d)
            if kind < 2 and not end:
                for z in np.arange(y + 0.3, y + 2.6, 0.8): art('books', k, l, (a + b) / 2, z, b - a - 0.3, 0.8, -d + 0.04)
            elif kind == 2: l.sheet(k, 'lit render', a + 0.2, b - 0.2, y + 0.3, y + 2.7, 0x9fb6c4, -d + 0.03)
            for z, w, c, p in ((y + 0.12, 1, 0xd9c9a9, 'lit wood'), (up, -1, SOFFIT, 'lit render')): k.face(p, [l.P(a, 0, z), l.P(b, 0, z), l.P(b, -d, z), l.P(a, -d, z)], c, (0, 0, w))
            if j % 2 == 0: x, z = l.p((a + b) / 2, -1.6); k.face('lamp', [(x + 0.13 * math.cos(t), z + 0.13 * math.sin(t), up - 0.015) for t in (0.4, 1.97, 3.54, 5.11)], 0xfff3df, (0, 0, -1), lit=True); H.lamps.append((x, z, up - 0.2, 2.6))
        for a, b in ((-d, 0), (l.L, l.L + d)):                                 # (its corners)
            l.sheet(k, 'lit wood', a, b, y + 0.12, up, BIRCH, -d); [k.face('lit render', [l.P(a, 0, z), l.P(b, 0, z), l.P(b, -d, z), l.P(a, -d, z)], c, (0, 0, w)) for z, w, c in ((y + 0.12, 1, 0xd9c9a9), (up, -1, SOFFIT))]
        if stairs and f + 1 < len(FL): m = l.L / 2; flight(l, -0.9, m - 5.2, m + 5.2, y + 0.12, FL[f + 1] + 0.12); flight(l, -2.7, m + 5.2, m - 5.2, y + 0.12, FL[f + 1] + 0.12)
        if up < TOP: l2 = around(ringat(f + 1))[i]; k.face('lit render', [l.P(0, 0, up), l.P(l.L, 0, up), l2.P(l2.L, 0, up), l2.P(0, 0, up)], SOFFIT, (0, 0, -1))   # (what the next one reaches further in)
# (the roof: glass between white ribs, two dark blue bands of cells across it)
over = WELL.buffer(DEEP, join_style=2); a0, b0, a1, b1 = over.bounds
tiles(k, 'lamp', over, TOP, 2.4, lambda i, j: mixed(0xc6cdea, 0xf0cfd6, 0.5 + 0.5 * math.sin(j * 0.9 + i * 0.3)), -1, lit=True)
for u in np.arange(math.ceil(a0 / 2.4) * 2.4, a1, 2.4): k.box('lit render', u - 0.05, u + 0.05, b0, b1, TOP - 0.28, TOP - 0.01, 0xf4f2ec, 'tns')
for u in (6.0, 13.2): k.box('lit render', u - 0.9, u + 0.9, b0, b1, TOP - 0.1, TOP - 0.03, 0x3f5388, 'tns')
for u in np.arange(-6.8, 28, 2.4): H.lamps += [(u, v, TOP - 0.6, 5.0) for v in np.arange(-9.8, 6, 2.4)]

# (the people's bookshelf: warm shelves five floors high behind a grid of black steel, before the galleries of that end)
B = Line((24.95, -8.0), (24.95, 3.0), (-1, 0)); Y0, Y1 = 12.6, 33.4; W = B.L; NB = 6; NR = 5
B.sheet(k, 'lit wood', 0, W, Y0, Y1, 0xf0c98a, -1.0)
for e, s in ((0, 0.0), (1, W)): k.face('lit wood', [B.P(s, 0, Y0), B.P(s, -1, Y0), B.P(s, -1, Y1), B.P(s, 0, Y1)], 0xe9bd7c, (0, 1 - 2 * e, 0)); [k.face('lit render', [B.P(s, 0.05, y), B.P(s, -3.0, y), B.P(s, -3.0, y + 2.08), B.P(s, 0.05, y + 2.08)], dim(PANEL, 0.96 + 0.06 * rnd.random()), (0, 2 * e - 1, 0)) for y in np.arange(Y0, Y1 - 0.1, 2.08)]
for z, w in ((Y0, 1), (Y1, -1)): k.face('lit wood', [B.P(0, 0, z), B.P(W, 0, z), B.P(W, -1, z), B.P(0, -1, z)], 0xe9bd7c, (0, 0, w)); k.face('lit render', [B.P(0, 0.05, z), B.P(W, 0.05, z), B.P(W, -3.0, z), B.P(0, -3.0, z)], PANEL, (0, 0, -w))
for r in range(NR):
    y0, y1 = Y0 + (Y1 - Y0) * r / NR, Y0 + (Y1 - Y0) * (r + 1) / NR; B.block(k, 'lit wood', 0, W, -1.0, -0.35, y0, y0 + 0.24, 0xf3d29a, 'i'); H.lamps += [(*B.p(W * (i + 0.5) / 5, 0.4), y1 - 0.6, 3.4) for i in range(5)]
    for i in range(4): artband(k, B, 0.35, W - 0.35, y0 + 0.36 + 0.92 * i, y0 + 1.2 + 0.92 * i, 'books', -0.72, col=0xffe9c4, lift=1.5)
for i in range(NB + 1): s = W * i / NB; B.block(k, 'lit render', s - 0.045, s + 0.045, -0.05, 0.05, Y0, Y1, 0x2b2c30, 'tbi')
for i in range(NR * 2 + 1): z = Y0 + (Y1 - Y0) * i / (NR * 2); B.block(k, 'lit render', 0, W, -0.05, 0.05, z - (0.16 if i % 2 == 0 else 0.04), z + (0.16 if i % 2 == 0 else 0.04), 0x2b2c30, 'azi')
# (a long white banner with the house's name; it turns nobody's head who drives under it)
for g in (1, -1): b = Line((-6.2, -3.15), (-6.2, -1.85), (g, 0)); b.sheet(k, 'lit render', 0, b.L, 11.4, 20.0, 0xfbfaf6, 0.01); [letters(k, b, 0.65, 19.0 - 0.62 * i, c, 0.4, 0x7a2b36, 0.03, 'lit paint', 0, BOLD) for i, c in enumerate('BIBLIOTĒKA')]

# ---------------------------------------------------------------- pillars, square and clad in steel, and the lamps between them
def pillar(u, v, h=0.42):
    for a, b in ((F0 + 0.12, F0 + 2.4), (F0 + 2.42, C0)): k.box('lit render', u - h, u + h, v - h, v + h, a, b, STEEL_, 'tb')
    k.box('lit render', u - h + 0.03, u + h - 0.03, v - h + 0.03, v + h - 0.03, F0, C0, DARKM, 'tb'); post(u, v, h, h, C0)
for u, v in [(u, -13.2) for u in (-35, -23, -11.6, 0, 10, 20, 40, 50, 59)] + [(u, 7.0) for u in (-35, -23, -11.6, 0, 10, 20, 31.4)]: pillar(u, v)     # (none where the way turns to the terrace)
def lamps(poly, step=3.4, power=2.6, r=0.17):
    a0, b0, a1, b1 = poly.bounds
    for u in np.arange(a0 + step / 2, a1, step):
        for v in np.arange(b0 + step / 2, b1, step): k.face('lamp', [(u + r * math.cos(t * 1.0472), v + r * math.sin(t * 1.0472), C0 - 0.012) for t in range(4)], 0xfff6e6, (0, 0, -1), lit=True); k.face('lamp', [(u + r * math.cos(t * 1.0472), v + r * math.sin(t * 1.0472), C0 - 0.012) for t in (3, 4, 5, 6)], 0xfff6e6, (0, 0, -1), lit=True); H.lamps.append((u, v, C0 - 0.9, power))
for q in ((-39, -21.6, 61, -14.2), (-39, -12.4, -9.4, 6.2), (29.4, -12.4, 61.4, 6.2), (-39, 7.8, 61, 13.6), (-58.8, -25.8, -40.4, -9.4)): lamps(box(*q))

# ---------------------------------------------------------------- the walls' birch: slats in bundles, posters in grey frames, the dark wall of notices
def slats(l, s0, s1, y0=F0 + 0.18, y1=C0):
    for s in np.arange(s0, s1, 0.2): l.block(k, 'lit wood', s, s + 0.09, 0, 0.06, y0, y1, SLAT, 'itb')
back = line((-39.9, 13.95), (61.9, 13.95), (0, -1)); wall((-39, 13.4), (60, 13.4), (0, -1), F0 + 2.8)
for s in (6, 21, 38, 56, 74, 92): slats(back, s, s + 2.2)
back.sheet(k, 'lit render', 9.5, 19.5, F0 + 0.5, F0 + 3.6, 0x555a61, 0.04); [art(('poster0', 'poster1', 'poster2', 'times')[i % 4], k, back, 10.6 + 1.3 * i, F0 + 1.1 + 0.5 * (i % 2), 0.95, None, 0.07) for i in range(7)]
for s, n in ((26, 'poster2'), (28.4, 'poster0'), (44, 'poster1'), (46.4, 'poster2'), (62, 'poster0'), (64.4, 'poster1')): art(n, k, back, s, F0 + 1.0, 1.35, None, 0.05, frame=('lit render', 0x8f949a, 0.05, 0.03))
for a, b in ((30.5, 36.5), (48.5, 54.5), (66.5, 72.5), (78, 90)): [artband(k, back, a, b, F0 + 0.35 + 0.92 * i, F0 + 1.2 + 0.92 * i, 'books', 0.06) for i in range(3)]; back.block(k, 'lit wood', a - 0.1, b + 0.1, 0, 0.12, F0 + 3.12, F0 + 3.24, SLAT, 'i')
east = line((61.95, -22), (61.95, 13.9), (-1, 0)); wall((61.4, -21), (61.4, 13), (-1, 0), F0 + 2.8); slats(east, 3, 6); slats(east, 25, 28); [artband(k, east, 9, 22, F0 + 0.35 + 0.92 * i, F0 + 1.2 + 0.92 * i, 'books', 0.06) for i in range(3)]

# ---------------------------------------------------------------- the lobby: the desk, the cloakroom
def desk(l, s0, s1, w=0.5):
    """A long desk lit white from within, a dark foot, a top of birch."""
    l.block(k, 'lit render', s0, s1, -w + 0.06, w - 0.06, F0, F0 + 0.16, DARKM, 'b'); l.block(k, 'lamp', s0, s1, -w, w, F0 + 0.16, F0 + 1.02, 0xf4f1ea, 'tb', lit=True); l.block(k, 'lit wood', s0 - 0.06, s1 + 0.06, -w - 0.08, w + 0.08, F0 + 1.02, F0 + 1.1, BIRCH, '')
    H.lamps += [(*l.p(s, g * (w + 0.4)), F0 + 0.7, 0.9) for s in np.arange(s0 + 0.6, s1, 1.6) for g in (-1, 1)]; post(*l.p((s0 + s1) / 2), (s1 - s0) / 2 + 0.1, w + 0.1, F0 + 1.4, l.d)
    for s in np.arange(s0 + 1, s1, 2.4): l.block(k, 'lit render', s, s + 0.5, -0.1, -0.06, F0 + 1.2, F0 + 1.52, 0x2f3136, ''); l.block(k, 'lit render', s + 0.22, s + 0.28, -0.1, -0.06, F0 + 1.1, F0 + 1.2, 0x8f949a, 'tb')
desk(line((-55.5, -11.6), (-45.5, -11.6), (0, -1)), 0, 10)
w = line((-59.3, -9.05), (-40.1, -9.05), (0, -1)); slats(w, 0.6, 3.4); slats(w, 15.8, 18.6); letters(k, w, 9.5, F0 + 2.9, 'INFORMĀCIJA', 0.55, 0x4d5a5e, 0.07, 'lit paint', 0.05, BOLD); art('poster2', k, w, 5.2, F0 + 1.0, 1.35, None, 0.05); art('poster0', k, w, 13.8, F0 + 1.0, 1.35, None, 0.05)
for u in (-52, -46): bench(k, u, -24.4, (1, 0), 2.6)

# ---------------------------------------------------------------- what stands in the hall: planters of slats, sofas and cubes of black leather, small square tables
FLOWER = (0xe8674a, 0xef7d57, 0xf2ead8, 0xe8674a)
def trough(u, v, way_=(1, 0), w=3.4, d=1.15):
    """A big planter of pale wood, its ends cut askew, slats along its sides, green leaves and flowers in it."""
    l = Line((u - way_[0] * w / 2, v - way_[1] * w / 2), (u + way_[0] * w / 2, v + way_[1] * w / 2), (-way_[1], way_[0])); f, h, q, e = F0, 0.78, d / 2, 0.22
    for g in (1, -1):
        N = tuple(c * g for c in l.N); k.face('lit wood', [l.P(e, g * (q - 0.12), f), l.P(w - e, g * (q - 0.12), f), l.P(w, g * q, f + h), l.P(0, g * q, f + h)], BIRCH, N)
        for i in range(6): y = f + 0.12 + 0.1 * i; t = (y - f) / h; o = g * (q - 0.12 + 0.12 * t + 0.02); k.face('lit wood', [l.P(e * (1 - t) + 0.1, o, y), l.P(w - e * (1 - t) - 0.1, o, y), l.P(w - e * (1 - t) - 0.1, o, y + 0.035), l.P(e * (1 - t) + 0.1, o, y + 0.035)], 0xa98a5e, N)
        a, b = (0, e) if g < 0 else (w, w - e); D = tuple(c * g for c in (*l.d, 0)); k.face('lit wood', [l.P(b, -(q - 0.12), f), l.P(b, q - 0.12, f), l.P(a, q, f + h), l.P(a, -q, f + h)], dim(BIRCH, 0.95), D)
    k.face('lit render', [l.P(0.02, -q + 0.02, f + h - 0.06), l.P(w - 0.02, -q + 0.02, f + h - 0.06), l.P(w - 0.02, q - 0.02, f + h - 0.06), l.P(0.02, q - 0.02, f + h - 0.06)], 0x5a4a3c, (0, 0, 1))
    for s in np.arange(0.35, w - 0.2, 0.55):
        for g in (-0.27, 0.27):
            p = l.p(s + 0.12 * rnd.random(), g); leaves(near if rnd.random() < 0.5 else k, *p, f + h - 0.3, 0.72 * (0.8 + 0.4 * rnd.random()), 9)
            for i in range(2): a, r = rnd.random() * 6.3, 0.1 + 0.16 * rnd.random(); x, y, z = p[0] + r * math.cos(a), p[1] + r * math.sin(a), f + h + 0.36 + 0.24 * rnd.random(); near.face('lit render', [(x + 0.075 * math.cos(t), y + 0.075 * math.sin(t), z + 0.03 * math.sin(t * 2)) for t in (0.3, 1.9, 3.4, 5.0)], rnd.choice(FLOWER), (0, 0, 1))
    post(u, v, w / 2, q, f + h + 0.6, way_)
def couch(u, v, way_=(1, 0), w=2.0):
    l = Line((u - way_[0] * w / 2, v - way_[1] * w / 2), (u + way_[0] * w / 2, v + way_[1] * w / 2), (-way_[1], way_[0])); f = F0
    l.block(k, 'lit render', 0, w, -0.42, 0.42, f + 0.06, f + 0.42, LEATHER, 'b'); l.block(k, 'lit render', 0, w, 0.22, 0.42, f + 0.42, f + 0.74, LEATHER, 'b')
    for s in (0.0, w - 0.18): l.block(k, 'lit render', s, s + 0.18, -0.42, 0.22, f + 0.42, f + 0.62, LEATHER, 'b')
    for s in (0.2, w / 2 + 0.01): l.block(k, 'lit render', s, s + w / 2 - 0.21, -0.4, 0.2, f + 0.42, f + 0.47, dim(LEATHER, 1.25), 'b')
    post(u, v, w / 2 + 0.05, 0.47, f + 1.0, way_)
def square(u, v, s=0.36):
    k.box('lit wood', u - s, u + s, v - s, v + s, F0 + 0.62, F0 + 0.66, BIRCH, ''); k.lathe('lit metal', u, v, [(0.24, F0), (0.23, F0 + 0.03), (0.035, F0 + 0.05), (0.035, F0 + 0.62)], 0xc9ced2, 8, False)
def cube(u, v): k.box('lit render', u - 0.24, u + 0.24, v - 0.24, v + 0.24, F0 + 0.03, F0 + 0.44, LEATHER, 'b')
def group(u, v): couch(u, v + 1.35, (1, 0)); couch(u, v - 1.35, (-1, 0)); square(u - 0.45, v); square(u + 0.55, v); post(u, v, 0.9, 0.4, F0 + 1.0)
for u in (-4.5, 12.0): trough(u, -2.5)
for u in (0.0, 7.0): group(u, -2.5)
trough(16.8, -2.5)
for u, v in ((3.5, -2.9), (3.5, -2.0), (9.8, -2.2)): cube(u, v)
desk(line((20.6, -8.4), (20.6, 3.4), (-1, 0)), 0, 11.8, 0.55); letters(k, line((20.0, -8.4), (20.0, 3.4), (-1, 0)), 5.9, F0 + 0.42, 'INFORMĀCIJA', 0.34, 0x4d5a5e, -0.02, 'lit paint', 0, BOLD)     # (the long desk under the books)
for u, v, w_ in ((-31, -1, (0, 1)), (44, -3, (0, 1)), (53.5, -3, (0, 1))): trough(u, v, w_)

# the west rooms: an exhibition: glass cases with a lamp in them, easels; the cloakroom's counter before its rails
def vitrine(u, v, way_=(1, 0), w=1.9):
    l = Line((u - way_[0] * w / 2, v - way_[1] * w / 2), (u + way_[0] * w / 2, v + way_[1] * w / 2), (-way_[1], way_[0])); l.block(k, 'lit render', 0, w, -0.36, 0.36, F0, F0 + 0.82, 0xf4f2ec, 'b'); l.block(near, 'clear', 0, w, -0.36, 0.36, F0 + 0.82, F0 + 1.36, 0x5a6f74, 'b'); l.block(k, 'lamp', 0.05, w - 0.05, -0.03, 0.03, F0 + 1.33, F0 + 1.36, 0xfff6e4, '', lit=True)
    for i in range(4): s = 0.18 + i * (w - 0.3) / 4; l.block(k, 'lit render', s, s + 0.3, -0.2, 0.12, F0 + 0.82, F0 + 0.85 + 0.03 * (i % 3), rnd.choice((0x8d5b52, 0xe2d8c6, 0x55708f, 0xcfa85d)), 'b')
    H.lamps.append((u, v, F0 + 1.6, 1.4)); post(u, v, w / 2, 0.36, F0 + 1.5, way_)
for u in (-25.5, -20.0): [vitrine(u, v) for v in (-8, -4.6, -1.2, 2.2)]
def easel(u, v, name):
    for e in (-0.35, 0.35): k.bar('lit wood', (u - 0.05, v + e, F0), (u + 0.12, v + e * 0.25, F0 + 1.9), 0.035, 0.035, 0xb98f6a)
    l = Line((u - 0.04, v - 0.4), (u - 0.04, v + 0.4), (-1, 0)); art(name, k, l, 0.4, F0 + 0.75, 0.75, None, 0.02); l.block(k, 'lit render', 0.02, 0.78, -0.03, 0.0, F0 + 0.73, F0 + 1.85, 0xf4f2ec, ''); post(u, v, 0.15, 0.4, F0 + 1.6)
for i, v in enumerate((-9.5, -7.9, -6.3)): easel(-15.8, v, ('poster0', 'poster1', 'poster2')[i])
cl = line((-37.5, 10.2), (-17.5, 10.2), (0, -1)); desk(cl, 0, 8.5, 0.35); letters(k, back, 4.6, F0 + 3.4, 'GARDEROBE', 0.42, 0x4d5a5e, 0.07, 'lit paint', 0.05, BOLD)
for i in range(4): u = -36.6 + 2.1 * i; k.box('lit metal', u - 0.8, u + 0.8, 12.28, 12.32, F0 + 1.72, F0 + 1.76, 0xc9ced2, ''); [k.box('lit render', u - 0.75 + 0.16 * j, u - 0.66 + 0.16 * j, 12.08, 12.52, F0 + 0.75 + 0.1 * (j % 3), F0 + 1.7, rnd.choice((0x3f4a63, 0x7a5a4a, 0x55606a, 0x9a4f4a, 0xc7b79a, 0x2f3338)), 'b') for j in range(9) if rnd.random() < 0.7]; [k.box('lit metal', u + e - 0.02, u + e + 0.02, 12.28, 12.32, F0, F0 + 1.72, 0xc9ced2, 'tb') for e in (-0.78, 0.78)]

# the east end: the cafe under the galleries, black chairs at pale tables, its counter
for u, v in ((40.5, 1.5), (47, -8), (48.5, 2.5), (49.5, -4), (57, -8), (57.5, -2), (56, 3)): cafe(k, u, v, 0x3b3c42, 4)
l = line((43, 9.4), (57, 9.4), (0, -1)); l.block(k, 'lit wood', 0, 14, -0.45, 0.45, F0, F0 + 1.05, BIRCH, 'b'); l.block(k, 'lit render', -0.05, 14.05, -0.55, 0.55, F0 + 1.05, F0 + 1.11, 0x3b3c42, ''); post(50, 9.4, 7.1, 0.6, F0 + 1.4)
l.block(near, 'clear', 2, 6, -0.3, 0.3, F0 + 1.11, F0 + 1.5, 0x5a6f74, 'b'); art('loaves', k, l, 4, F0 + 1.12, 3.6, 0.3, 0.2)
for u in (44, 47, 50, 53, 56): k.lathe('lamp', u, 9.4, [(0.05, F0 + 3.0), (0.26, F0 + 2.7), (0.0, F0 + 2.7)], 0xffe0b0, 9); k.box('lit metal', u - 0.01, u + 0.01, 9.39, 9.41, F0 + 3.0, C0, 0x8a8a90, 'bt'); H.lamps.append((u, 9.0, F0 + 2.5, 1.6))
letters(k, back, 90, F0 + 3.45, 'KAFEJNĪCA', 0.5, 0x4d5a5e, 0.07, 'lit paint', 0.05, BOLD); letters(k, back, 14.5, F0 + 3.9, 'IZSTĀDE', 0.42, 0x4d5a5e, 0.07, 'lit paint', 0.05, BOLD)
for u, v in ((30.2, -20.6), (39.2, -20.6), (60.6, -20.8), (-38.6, -20.8), (-57.6, -25.2), (-57.6, -13.2), (-41.5, -25.2)):      # (bins of birch, in pairs)
    for e in (-0.3, 0.3): k.box('lit wood', u + e - 0.24, u + e + 0.24, v - 0.24, v + 0.24, F0, F0 + 0.92, dim(BIRCH, 1.0 if e < 0 else 0.92), 'b'); k.box('lit render', u + e - 0.12, u + e + 0.12, v - 0.12, v + 0.12, F0 + 0.92, F0 + 0.925, 0x3b3c42, 'b')
    post(u, v, 0.55, 0.25, F0 + 1.0)
H.bright = 0.66
for b, y, at in ((LOBBY.bounds, C0, None), ((-40.0, -22.2, -8.0, 14.0), C0, None), ((-8.0, -22.2, 28.0, 14.0), TOP, (10.0, -14.0)), ((28.0, -22.2, 62.0, 14.0), C0, None)): shine(b, y, k=0.95, blur=3, at=at)       # (polished granite)
done(power=1.15)
