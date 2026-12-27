"""Inside Hämeenlinna's old prison beside the castle (the Prison Museum, a cell house of the 1870s), open to drive through (27 Dec 2026; in_station.py has Martin's words): halls.py
and naves.py; its outside is vankila.py, whose three doorways stand open at the same places.

What is known, from photographs: one hall of cells from end to end, open up to the roof between two galleries of boards on stepped brackets of wood, their black iron railings, the net
of wire over the hall, yellow walls of one strong tone with the brackets and doors a shade nearer to orange, brown lino waxed until the end windows stand in it, the deep doorways of the cells with a hatch beside each, the pairs of tall windows in the end walls, the arches in the middle to the stairs
and to the entrance, a cell with its white iron bunk, desk, television, red shelf, pictures, guitar and striped rag rugs.
What is guessed: how wide the hall is (5.2 m), how many cells there are (as the windows outside), what stands in the entrance and the stairs' way up. The hall's floor lies at the height of the
yard, a metre lower than it does, so that a car gets in; the ground storey is that much higher.
u: along the hall to the south east, v: to the south west, 0 0 at (2250.4, 177.9).
Run: /tmp/bv/bin/python tools/hel/blender/in_vankila.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from naves import *                                                       # noqa: E402
from hmlart import R as ART                                                 # noqa: E402

parts.hold(0.4)                                                          # (its yellow is what one remembers of it: not a pastel's)
YEL, YEL2, PALE_, WOOD_, DOOR, IRON, LINO, WHITE_, GREY = 0xe9d676, 0xe6d26f, 0xf0de90, 0xead092, 0xdcaf6c, 0x2f3136, 0xa58a62, 0xf1ece0, 0x5f5a52
FL, G1, G2, TOP = -14.35, -10.35, -7.0, -3.05                                         # (the hall's floor, the two galleries, the ceiling under the roof)
U, V, OPEN, MID = 19.05, 2.6, 1.3, 3.3                                                # (half its length and width, half the gap between the galleries, half the closed middle)
CELLS = [e * (5.1 + 2.6 * i) for e in (-1, 1) for i in range(5)]
a = math.radians(58.8); O_ = (2250.4, 177.9)
out = [(-19.8, -6.9), (-6.5, -6.9), (-6.5, -11.1), (6.5, -11.1), (6.5, -6.9), (19.8, -6.9), (19.8, 6.8), (3.6, 6.8), (3.6, 9.0), (-3.6, 9.0), (-3.6, 6.8), (-19.8, 6.8)]
begin('vankila', O_, (O_[0] + math.cos(a), O_[1] + math.sin(a)), out, FL, TOP, FL + 2.75, -1.9, city='hml')
H.cut.append(([(u * (1 - 0.6 / max(abs(u), 1)), v * (1 - 0.6 / max(abs(v), 1))) for u, v in out], FL - 0.45))
k = kit('in'); yard = door("the yard's door", (19.8, 0), 3.1, 6.6); back = door("the north west door", (-19.8, 0), 3.1, 1.6); fort = door("the castle's door", (0, -11.1), 3.1, 2.8, FL + 3.15)
for d in (yard, back): gate(d, None, WHITE_, 0.75, YEL, leaves='flat', part='lit paint')
gate(fort, arch(fort['s'], 3.1, FL, FL + 2.4, 0.75), WHITE_, 0.75, PALE_, leaves='flat', part='lit paint')

# ---------------------------------------------------------------- the floors: lino with its seams along the hall, stone where the stairs and the entrance are
lino = lambda i, j: dim(LINO, 0.985 + 0.01 * ((i * 5 + j * 3) % 4))
hall(unary_union([box(-U, -V, U, V), *[box(min(e * 19.8, e * (U - 0.05)), -1.55, max(e * 19.8, e * (U - 0.05)), 1.55) for e in (-1, 1)]]), part='lit concrete', col=lino, ceil=None, size=1.3, cy=TOP)
shine((-U, -V, U, V), TOP, k=1.0, blur=3); shine((-2.9, -10.35, 2.9, -3.05), G1 - 0.3, k=0.45, blur=6)      # (waxed: the end windows lie in it as long streaks)
for part in ((box(-2.9, -10.35, 2.9, -3.05), box(-2.2, -3.1, 2.2, -V + 0.01), box(-1.55, -11.1, 1.55, -10.3)), (box(-2.9, 3.05, 2.9, 8.3), box(-1.6, V - 0.01, 1.6, 3.1))):
    hall(unary_union(part), col=lambda i, j: (0x8f8a84, 0x9b958d)[(i + j) % 2], ceil=None, size=0.6, cy=G1 - 0.2)
tiles(k, 'lit boards', box(-U, -V, U, V), TOP, 1.5, PALE_, -1)
for u in np.arange(-U + 1.3, U, 2.6): k.box('lit render', u - 0.1, u + 0.1, -V, V, TOP - 0.26, TOP, WOOD_, 't')

# ---------------------------------------------------------------- the long walls: three storeys of cells, each doorway deep in the wall, its hatch and its lock beside it
INSIDE = {(1, 5.1), (1, 10.3), (-1, -7.7), (-1, 12.9)}                               # (the cells whose doors stand open: side, u)
def doorway(l, s, y, h=2.08, open_=False, shut=0.34):
    w = 0.92; sh = sheet(s - w / 2, s + w / 2, y, y + h); reveal(k, l, sh, 0.0, 0.45 if open_ else shut, YEL2, foot=False)
    if not open_:
        l.block(k, 'lit paint', s - w / 2, s + w / 2, -shut - 0.05, -shut, y, y + h, DOOR, 'iaztb')
        k.face('lit boards', [l.P(s - w / 2, 0, y), l.P(s + w / 2, 0, y), l.P(s + w / 2, -shut, y), l.P(s - w / 2, -shut, y)], dim(GREY, 1.1), (0, 0, 1))
        if y == FL:
            for q in (0.35, 1.65): l.block(k, 'lit metal', s - w / 2, s + w * 0.3, -shut, -shut + 0.02, y + q, y + q + 0.07, IRON, 'iaztb')
            l.block(k, 'lit metal', s - 0.05, s + 0.05, -shut, -shut + 0.02, y + 1.42, y + 1.52, IRON, 'iaztb'); l.block(k, 'lit metal', s + w / 2 - 0.2, s + w / 2 - 0.04, -shut, -shut + 0.04, y + 0.95, y + 1.2, IRON, 'i')
    else:                                                                  # (its leaf stands open against the wall: boards, black straps)
        o0, o1 = 0.02, 0.09; s0, s1 = s - w / 2 - w, s - w / 2; l.block(k, 'lit paint', s0, s1, o0, o1, y + 0.02, y + h - 0.02, DOOR, 'i')
        for q in (0.35, 1.65): l.block(k, 'lit metal', s0 + 0.15, s1, o1, o1 + 0.015, y + q, y + q + 0.07, IRON, 'iz')
        l.block(k, 'lit metal', s0 + 0.04, s0 + 0.2, o1, o1 + 0.03, y + 0.95, y + 1.2, IRON, 'i')
    if y == FL and not open_:
        q = s + 0.86; l.block(k, 'lit render', q - 0.24, q + 0.24, 0, 0.09, y + 0.98, y + 1.03, WHITE_, 'i'); l.block(k, 'lit render', q - 0.2, q + 0.2, 0, 0.012, y + 1.05, y + 1.25, dim(YEL2, 0.42), 'iaztb'); l.block(k, 'lit metal', s + 0.6, s + 0.7, 0, 0.03, y + 1.42, y + 1.68, IRON, 'i')
    return sh
for f in (-1, 1):
    l = Line((-U, f * V), (U, f * V), (0, -f)); m = U; holes = []
    for y in (FL, G1, G2): holes += [doorway(l, l.at(u, f * V), y, 2.08 if y == FL else 1.98, y == FL and (f, round(u, 1)) in INSIDE, 0.34 if y == FL else 0.2) for u in CELLS]
    way = arch(m, 4.4, FL, FL + 2.35, 1.05) if f < 0 else arch(m, 3.2, FL, FL + 2.3, 1.0); reveal(k, l, way, 0.0, 0.5, YEL, foot=False); holes.append(way)
    for u in (-1.6, 1.6): holes += [doorway(l, l.at(u, f * V), y, 1.98, False, 0.2) for y in (G1, G2)]
    w = sheet(0, l.L, FL, TOP).difference(unary_union(holes)); low = sheet(0, l.L, FL, FL + 1.5)
    face(k, 'lit render', l, w.intersection(low), 1.6, YEL2); face(k, 'lit render', l, w.difference(low), 1.9, YEL)
    cuts = sorted([(h.bounds[0], h.bounds[2]) for h in holes if h.bounds[1] < FL + 0.1]); x = 0.0
    for s0, s1 in [*cuts, (l.L, l.L)]:
        if s0 - x > 0.1: l.block(k, 'lit wood', x, s0, 0, 0.03, FL, FL + 0.16, GREY, 'iaz')
        x = s1
    band(k, l, way, 0.16, PALE_, 0.0, 0.05, 'lit render', False)

# ---------------------------------------------------------------- the end walls: the way in, the pairs of tall windows over it
for e in (-1, 1):
    l = Line((e * U, -V), (e * U, V), (-e, 0)); W2 = [arch(V + d * 0.68, 0.98, G1 + 0.9, G1 + 2.95, 0.02) if False else sheet(V + d * 0.68 - 0.49, V + d * 0.68 + 0.49, G1 + 0.85, G1 + 2.95) for d in (-1, 1)] + [arch(V + d * 0.68, 0.98, G2 + 0.85, G2 + 2.65, 0.35) for d in (-1, 1)]
    face(k, 'lit render', l, sheet(0, l.L, FL, TOP).difference(unary_union([sheet(V - 1.55, V + 1.55, FL - 1, FL + 2.75), *W2])), 1.7, YEL)
    for w in W2: window(k, l, w, 0.55, WHITE_, bars=(2, 4), bar=WHITE_, tone=(0xa9b0b8, 0xd6d6d2), thick=0.05, glow=2.2, part='lit render')
    l.block(k, 'lit wood', V - 1.67, V - 1.55, 0, 0.05, FL, FL + 2.87, WHITE_, 'ib'); l.block(k, 'lit wood', V + 1.55, V + 1.67, 0, 0.05, FL, FL + 2.87, WHITE_, 'ib'); l.block(k, 'lit wood', V - 1.67, V + 1.67, 0, 0.05, FL + 2.75, FL + 2.87, WHITE_, 'i')
    l.block(k, 'lamp', V - 0.28, V + 0.28, 0.02, 0.08, FL + 2.98, FL + 3.18, 0x3f9a62, 'i', True); l.block(k, 'lamp', V - 0.16, V + 0.02, 0.08, 0.09, FL + 3.05, FL + 3.11, 0xf0f6ee, 'i', True); l.block(k, 'lamp', V + 0.06, V + 0.14, 0.08, 0.09, FL + 3.02, FL + 3.14, 0xf0f6ee, 'i', True)

# ---------------------------------------------------------------- the galleries: boards on stepped brackets, a closed floor in the middle and a way across at each end, iron railings, the net
holes = [box(MID, -OPEN, U - 1.25, OPEN), box(-U + 1.25, -OPEN, -MID, OPEN)]; deck = box(-U, -V, U, V).difference(unary_union(holes))
for n, y in enumerate((G1, G2)):
    tiles(k, 'lit boards', deck, y - 0.14, 1.6, PALE_, -1); tiles(k, 'lit boards', deck, y, 2.6, 0xa9855c, 1)
    for f in (-1, 1):
        l = Line((-U, f * V), (U, f * V), (0, -f)); D = V - OPEN
        for u in np.arange(-U + 0.65, U, 1.3):
            s = l.at(u, f * V)
            if abs(u) < MID: continue
            l.block(k, 'lit render', s - 0.08, s + 0.08, 0, D - 0.02, y - 0.4, y - 0.14, WOOD_, 'it'); l.block(k, 'lit render', s - 0.08, s + 0.08, 0, D * 0.72, y - 0.57, y - 0.4, dim(WOOD_, 0.97), 'it'); l.block(k, 'lit render', s - 0.08, s + 0.08, 0, D * 0.46, y - 0.73, y - 0.57, dim(WOOD_, 0.94), 'it')
            k.bar('lit render', l.P(s, 0.06, y - 1.2), l.P(s, D * 0.6, y - 0.5), 0.13, 0.13, WOOD_, 'az')
    for h in holes:
        u0, v0, u1, v1 = h.bounds
        for p, q in (((u0, v0), (u1, v0)), ((u0, v1), (u1, v1)), ((u0, v0), (u0, v1)), ((u1, v0), (u1, v1))):
            c = ((u0 + u1) / 2 - (p[0] + q[0]) / 2, (v0 + v1) / 2 - (p[1] + q[1]) / 2); l = Line(p, q, c); m = max(2, round(l.L / 1.3))
            l.block(k, 'lit metal', 0, l.L, 0, 0.05, y - 0.16, y + 0.05, IRON, 'iaz'); l.block(k, 'lit metal', -0.02, l.L + 0.02, -0.05, 0.03, y + 1.0, y + 1.05, IRON, 'az'); l.block(k, 'lit metal', 0, l.L, -0.02, 0.0, y + 0.12, y + 0.15, IRON, 'az')
            for i in range(m + 1): s = l.L * i / m; l.block(k, 'lit metal', s - 0.02, s + 0.02, -0.03, 0.01, y, y + 1.0, IRON, 'tb')
            for i in range(m):
                s0, s1 = l.L * i / m, l.L * (i + 1) / m
                if i % 2 == 0: k.bar('lit metal', l.P(s0, 0, y + 0.13), l.P(s1, 0, y + 1.0), 0.02, 0.02, IRON, 'az'); k.bar('lit metal', l.P(s0, 0, y + 1.0), l.P(s1, 0, y + 0.13), 0.02, 0.02, IRON, 'az')
                for q in range(1, 5): s = s0 + (s1 - s0) * q / 5; l.block(k, 'lit metal', s - 0.006, s + 0.006, -0.01, 0.0, y + 0.15, y + 1.0, IRON, 'iaztb')
for h in holes:                                                            # (wire in squares set on their corners, a little slack)
    u0, v0, u1, v1 = h.bounds; y = G1 + 0.02; w = v1 - v0; d = 0.62; m = int((u1 - u0 + w) / d)
    for e in (-1, 1):
        for i in range(1, m + 1):
            c = u0 - w + i * d if e > 0 else u0 + i * d; A, B = max(u0, c), min(u1, c + w)
            if e < 0: A, B = max(u0, c - w), min(u1, c)
            if B - A < 0.15: continue
            va, vb = (v0 + A - c, v0 + B - c) if e > 0 else (v0 + c - A, v0 + c - B); g = 0.011
            for up in (-1, 1): k.face('lit metal', [(A - g, va + e * g, y), (A + g, va - e * g, y), (B + g, vb - e * g, y), (B - g, vb + e * g, y)], 0x3a3a3e, (0, 0, up))
for u in (-MID + 0.12, 0.0, MID - 0.12): [k.box('lit render', u - 0.12, u + 0.12, -V, V, y - 0.48, y - 0.14, WOOD_, 'tns') for y in (G1, G2)]

# ---------------------------------------------------------------- four cells whose doors stand open, each furnished out of another time
def cell(f, u, kind):
    v0, v1 = f * 3.05, f * 6.35; c = Line((u - 1.1, v1), (u + 1.1, v1), (0, -f)); A = Line((u - 1.1, v0), (u - 1.1, v1), (1, 0)); B = Line((u + 1.1, v0), (u + 1.1, v1), (-1, 0)); F_ = Line((u - 1.1, v0), (u + 1.1, v0), (0, f)); T_ = FL + 2.95
    wall_, foot_ = ((0xd9d5c8, 0x8d8a80), (0xe9e2c8, 0x7f9a86), (0xf0dc9c, 0xf0dc9c))[kind]
    w = arch(c.L / 2, 1.05, FL + 1.95, FL + 2.5, 0.16)
    for l in (c, A, B, F_):
        s = sheet(0, l.L, FL, T_)
        if l is c: s = s.difference(w)
        if l is F_: s = s.difference(sheet(l.L / 2 - 0.46, l.L / 2 + 0.46, FL - 1, FL + 2.08))
        g = sheet(0, l.L, FL, FL + 1.4); face(k, 'lit render', l, s.intersection(g), 1.5, foot_); face(k, 'lit render', l, s.difference(g), 1.5, wall_)
    window(k, c, w, 0.45, wall_, bars=(2, 2) if kind == 2 else (4, 2), bar=WHITE_ if kind == 2 else 0x4a4a4c, tone=(0xa9b0b8, 0xd6d6d2), thick=0.06 if kind == 2 else 0.045, glow=1.3)
    tiles(k, 'lit render', box(u - 1.1, min(v0, v1), u + 1.1, max(v0, v1)), T_, 1.6, wall_, -1); hall(box(u - 1.1, min(v0, v1), u + 1.1, max(v0, v1)).union(box(u - 0.46, min(f * 2.55, v0), u + 0.46, max(f * 2.55, v0))), part='lit boards' if kind < 2 else 'lit paint', col=0x8a6f50 if kind < 2 else 0x7d6a58, ceil=None, size=1.2, cy=T_)
    k.lathe('lamp', u, f * 4.6, [(0.0, T_ - 0.32), (0.1, T_ - 0.28), (0.13, T_ - 0.16), (0.08, T_ - 0.04), (0.0, T_)], 0xffeccb, 8, cap=False)
    for q in k.f[-24:]: q.lit = q.lit or q.part == 'lamp'
    H.lamps.append((u, f * 4.6, T_ - 0.35, 1.3)); L_ = A.L
    beds = (0.42,) if kind == 0 else (0.42, 1.5); blanket = (0x8a8478, 0x5f7a8a, 0x8494a8)[kind]
    for y in beds:
        A.block(k, 'lit metal' if kind else 'lit wood', L_ - 2.05, L_ - 0.1, 0.03, 0.78, FL + y - 0.08, FL + y, WHITE_ if kind else 0x7a5c40, 'i'); A.block(k, 'lit render', L_ - 2.0, L_ - 0.15, 0.06, 0.76, FL + y, FL + y + 0.13, blanket, 'ib'); A.block(k, 'lit render', L_ - 0.55, L_ - 0.16, 0.1, 0.72, FL + y + 0.13, FL + y + 0.22, 0xf2efe6, 'ib')
    if kind:                                                               # (an iron bunk painted white, bars across its ends)
        for q in (L_ - 2.08, L_ - 0.1):
            for o in (0.03, 0.74): A.block(k, 'lit paint', q, q + 0.045, o, o + 0.045, FL, FL + 1.98, WHITE_, 'b')
            for y in (0.3, 0.86, 1.4, 1.95): A.block(k, 'lit paint', q + 0.008, q + 0.037, 0.075, 0.74, FL + y, FL + y + 0.035, WHITE_, 'io')
    B.block(k, 'lit wood', L_ - 1.5, L_ - 0.6, 0, 0.5, FL + 0.72, FL + 0.76, (0x7a5c40, 0x9a7450, 0xc98f58)[kind], 'i'); B.block(k, 'lit wood', L_ - 1.5, L_ - 1.45, 0.42, 0.47, FL, FL + 0.72, 0x6a665f, 'tb'); B.block(k, 'lit wood', L_ - 0.65, L_ - 0.6, 0.42, 0.47, FL, FL + 0.72, 0x6a665f, 'tb'); B.block(k, 'lit wood', L_ - 1.3, L_ - 0.8, 0.62, 1.0, FL + 0.42, FL + 0.46, (0x7a5c40, 0x7a5c40, 0xd8703a)[kind]); [B.block(k, 'lit wood', s, s + 0.04, o, o + 0.04, FL, FL + 0.42, 0x6a665f, 'tb') for s in (L_ - 1.3, L_ - 0.84) for o in (0.64, 0.94)]
    if kind == 2:                                                          # (the one of our own day: a chair, the television on the desk's end, a red shelf of books, pictures, a guitar, two rag rugs, the radiator)
        B.block(k, 'lit paint', L_ - 1.3, L_ - 0.8, 0.98, 1.02, FL + 0.46, FL + 0.86, 0xc8b89a); B.block(k, 'lit render', L_ - 0.58, L_ - 0.06, 0.05, 0.45, FL + 0.8, FL + 1.18, 0x3a3634, 'i'); B.block(k, 'lamp', L_ - 0.53, L_ - 0.2, 0.45, 0.455, FL + 0.85, FL + 1.13, 0x7f8c9c, 'iaztb', True); B.block(k, 'lit wood', L_ - 0.62, L_ - 0.04, 0, 0.5, FL + 0.74, FL + 0.8, 0xb98a55, 'i')
        for y in (1.3, 1.62, 1.94): B.block(k, 'lit paint', L_ - 0.98, L_ - 0.12, 0, 0.2, FL + y, FL + y + 0.025, 0xc2542e, 'i')
        for q in (L_ - 1.0, L_ - 0.12): B.block(k, 'lit paint', q, q + 0.02, 0, 0.2, FL + 1.26, FL + 1.98, 0xc2542e, 'i')
        painted(k, 'hml', ART['books'], B, sheet(L_ - 0.97, L_ - 0.14, FL + 1.33, FL + 1.55), 0.17); painted(k, 'hml', ART['books'], B, sheet(L_ - 0.97, L_ - 0.4, FL + 1.65, FL + 1.85), 0.17)
        for i, n in enumerate(('p0', 'p2', 'p4', 'p1', 'p5')): painted(k, 'hml', ART[n], B, sheet(L_ - 1.36 - 0.33 * i, L_ - 1.08 - 0.33 * i, FL + 1.3 + 0.13 * (i % 2), FL + 1.69 + 0.13 * (i % 2)), 0.012)
        for i, n in enumerate(('p3', 'p5', 'p0', 'p2')): painted(k, 'hml', ART[n], c, sheet(0.42 + 0.26 * i, 0.64 + 0.26 * i, FL + 1.4, FL + 1.71), 0.012)
        for v in (3.62, 4.7): m = Line((u - 0.42 if f > 0 else u + 0.42, f * v), (u + 0.42 if f > 0 else u - 0.42, f * v), (0, f)); Q = ART['rug']; q0, r0, q1, r1 = Q[0] / 1024, Q[1] / 1024, (Q[0] + Q[2]) / 1024, (Q[1] + Q[3]) / 1024; k.face('lit art hml', [m.P(0, 0, FL + 0.012), m.P(m.L, 0, FL + 0.012), m.P(m.L, 0.94, FL + 0.012), m.P(0, 0.94, FL + 0.012)], parts.PAINT, (0, 0, 1), uv=[(q0, r0), (q0, r1), (q1, r1), (q1, r0)])
        for i in range(6): c.block(k, 'lit paint', c.L / 2 - 0.3 + 0.1 * i, c.L / 2 - 0.23 + 0.1 * i, 0.05, 0.17, FL + 0.16, FL + 0.82, WHITE_, 'ib')
        g = unary_union([Point(1.9 if f > 0 else 0.3, FL + 1.98).buffer(0.17, 5), Point(1.9 if f > 0 else 0.3, FL + 2.22).buffer(0.125, 5)]); q = g.centroid.x; face(k, 'lit paint', c, g, 1, 0xc98236, 0.1); band(k, c, g, 0.012, 0x7a4a24, 0.02, 0.09, 'lit paint', False); face(k, 'lit paint', c, Point(q, FL + 2.12).buffer(0.045, 4), 1, 0x33241a, 0.106); c.block(k, 'lit paint', q - 0.025, q + 0.025, 0.1, 0.12, FL + 2.15, FL + 2.78, 0x4a3020, 'i')
    else: B.block(k, 'lit wood', L_ - 1.5, L_ - 0.7, 0, 0.2, FL + 1.35, FL + 1.38, 0x7a5c40, 'i'); goods(k, B, L_ - 1.45, L_ - 0.8, 0.1, FL + 1.38, 0.14, 0.18, (0x7a3f36, 0x3f5a6a, 0x8a7a4a, 0xd8d2c0))
    k.lathe('lit metal', u + 0.85, f * 3.35, [(0.14, FL), (0.16, FL + 0.32), (0.17, FL + 0.34), (0.0, FL + 0.34)], 0xb9b9b4, 10, cap=False)
for (f, u), kind in {(1, 5.1): 2, (1, 10.3): 0, (-1, -7.7): 1, (-1, 12.9): 2}.items(): cell(f, u, kind)

# ---------------------------------------------------------------- the entrance to the castle: a counter with the keys behind it, a bench, two doors, the old clock
E0, E1 = Line((-2.9, -10.35), (-2.9, -3.05), (1, 0)), Line((2.9, -10.35), (2.9, -3.05), (-1, 0)); CY = G1 - 0.2; N0, N1 = Line((-2.9, -10.35), (2.9, -10.35), (0, 1)), Line((-2.9, -3.05), (2.9, -3.05), (0, -1))
for l in (E0, E1): face(k, 'lit render', l, sheet(0, l.L, FL, FL + 1.5), 1.6, YEL2); face(k, 'lit render', l, sheet(0, l.L, FL + 1.5, CY), 1.7, PALE_)
s = sheet(0, 5.8, FL, CY).difference(arch(2.9, 3.1, FL - 0.01, FL + 2.4, 0.75)); ws = [arch(2.9 + d * 2.25, 0.8, FL + 1.7, FL + 3.0, 0.25) for d in (-1, 1)]; face(k, 'lit render', N0, s.difference(unary_union(ws)), 1.6, PALE_); [window(k, N0, w, 0.4, WHITE_, bars=(2, 3), bar=WHITE_, tone=(0xa9b0b8, 0xd6d6d2), thick=0.05, glow=1.2) for w in ws]
face(k, 'lit render', N1, sheet(0, 5.8, FL, CY).difference(arch(2.9, 4.4, FL, FL + 2.35, 1.05)), 1.6, PALE_); tiles(k, 'lit render', box(-2.9, -10.35, 2.9, -3.05), CY, 1.6, WHITE_, -1)
for v in (-8.6, -6.7, -4.8): k.box('lit render', -2.9, 2.9, v - 0.1, v + 0.1, CY - 0.24, CY, WOOD_, 't')
z = Line((2.3, -9.0), (2.3, -6.0), (-1, 0)); z.block(k, 'lit wood', 0, z.L, -0.25, 0.25, FL, FL + 1.02, 0x8a6240, 'b'); z.block(k, 'lit wood', -0.05, z.L + 0.05, -0.3, 0.32, FL + 1.02, FL + 1.07, 0x4a3426); post(2.45, -7.5, 1.6, 0.6, FL + 1.1, (0, 1))
for i in range(6): z.block(k, 'lit wood', 0.12 + 0.48 * i, 0.5 + 0.48 * i, 0.25, 0.27, FL + 0.15, FL + 0.88, dim(0x8a6240, 1.15), 'i')
s = E1.at(2.9, -7.5); E1.block(k, 'lit wood', s - 0.9, s + 0.9, 0, 0.1, FL + 1.35, FL + 2.35, 0x5a3f2c, 'i'); E1.block(k, 'lit wood', s - 0.84, s + 0.84, 0.1, 0.105, FL + 1.41, FL + 2.29, 0xb39a74, 'iaztb')
for i in range(9):
    for j in range(3): q = s - 0.72 + 0.18 * i; y = FL + 2.2 - 0.29 * j; E1.block(k, 'lit metal', q - 0.02, q + 0.02, 0.105, 0.13, y - 0.05, y, BRASS, 'i'); E1.block(k, 'lit metal', q - 0.008, q + 0.012, 0.11, 0.12, y - 0.2, y - 0.05, 0x3a3634, 'i')
bench(k, -2.55, -6.6, (0, 1), 2.6, 0x9a7450); dial(k, E0, E0.at(-2.9, -6.6), FL + 2.6, 0.42, 0.1, (9, 48))
for l, v in ((E0, -4.3), (E1, -4.3), (E0, -9.0)): s = l.at(l.a[0], v); l.block(k, 'lit wood', s - 0.48, s + 0.48, 0, 0.06, FL, FL + 2.1, DOOR, 'ib'); band(k, l, sheet(s - 0.48, s + 0.48, FL, FL + 2.1), 0.1, WHITE_, 0.0, 0.08); l.block(k, 'lit metal', s + 0.32, s + 0.4, 0.06, 0.12, FL + 1.0, FL + 1.06, BRASS, 'i')
for v in (-8.6 + 0.95, -4.8 + 0.95): globes(k, 0, v, FL + 3.15, CY, 0.17, 1, power=2.2, col=0xffe6bf)

# ---------------------------------------------------------------- the stairs behind the other arch, a cell's old door shown beside them
S0, S1 = Line((-2.9, 3.05), (-2.9, 8.3), (1, 0)), Line((2.9, 3.05), (2.9, 8.3), (-1, 0)); X0, X1 = Line((-2.9, 3.05), (2.9, 3.05), (0, 1)), Line((-2.9, 8.3), (2.9, 8.3), (0, -1))
for l in (S0, S1): face(k, 'lit render', l, sheet(0, l.L, FL, FL + 1.5), 1.6, YEL2); face(k, 'lit render', l, sheet(0, l.L, FL + 1.5, CY), 1.7, YEL)
ws = [arch(2.9 + d * 1.6, 1.0, FL + 2.0, FL + 3.4, 0.2) for d in (-1, 1)]; face(k, 'lit render', X1, sheet(0, 5.8, FL, CY).difference(unary_union(ws)), 1.6, YEL); [window(k, X1, w, 0.4, WHITE_, bars=(2, 3), bar=WHITE_, tone=(0xa9b0b8, 0xd6d6d2), thick=0.05, glow=1.6) for w in ws]
face(k, 'lit render', X0, sheet(0, 5.8, FL, CY).difference(arch(2.9, 3.2, FL, FL + 2.3, 1.0)), 1.6, YEL); tiles(k, 'lit render', box(-2.9, 3.05, 2.9, 8.3), CY, 1.6, PALE_, -1)
for i in range(13):
    v = 3.7 + 0.28 * i; y = FL + 0.165 * (i + 1); k.box('lit slabs', -2.9, -0.2, v, v + 0.28 if i < 12 else 8.3, y - 0.165, y, 0x9b958d, 'bws'); k.box('lit metal', -0.24, -0.2, v + 0.12, v + 0.15, y, y + 0.92, IRON, 'b')
k.bar('lit wood', (-0.22, 3.8, FL + 1.1), (-0.22, 7.2, FL + 3.08), 0.07, 0.06, 0x7a4c2c); k.face('lit render', [(-0.2, 3.7, FL), (-0.2, 8.3, FL), (-0.2, 8.3, FL + 2.1), (-0.2, 7.06, FL + 2.1)], YEL2, (1, 0, 0)); post(-1.55, 5.98, 1.35, 2.32, FL + 1.6)
k.box('lit wood', 1.0, 2.0, 6.9, 7.0, FL + 0.12, FL + 2.2, DOOR, ''); [k.box('lit metal', 1.0, 1.8, 6.88, 6.9, FL + q, FL + q + 0.08, IRON, 's') for q in (0.45, 1.75)]; k.box('lit metal', 1.75, 1.95, 6.86, 6.9, FL + 1.05, FL + 1.35, IRON, 's'); k.box('lit wood', 0.85, 2.15, 6.7, 7.2, FL, FL + 0.12, GREY, 'b'); post(1.5, 6.95, 0.7, 0.3, FL + 2)
globes(k, 0.4, 5.2, FL + 3.05, CY, 0.17, 1, power=2.6, col=0xffe6bf)

# ---------------------------------------------------------------- what stands along the hall: radiators, low benches, boards, the sign with its arrow; the tubes of light under the galleries
def board_(f, u, w, h, r, y=1.15):                                        # (what hangs on the walls: a frame, a painted sheet in it)
    l = Line((-U, f * V), (U, f * V), (0, -f)); s = l.at(u, f * V); band(k, l, sheet(s - w / 2, s + w / 2, FL + y, FL + y + h), 0.045, 0xb98a55, 0.0, 0.05, 'lit paint', False); painted(k, 'hml', r, l, sheet(s - w / 2, s + w / 2, FL + y, FL + y + h), 0.02)
for f, u, w, h, n in ((-1, -3.05, 0.62, 0.86, 'p1'), (1, -3.0, 0.62, 0.86, 'p3'), (1, 2.6, 0.62, 0.86, 'p0'), (-1, 17.75, 1.2, 0.56, 'notes'), (1, -17.75, 1.2, 0.56, 'notes')): board_(f, u, w, h, ART[n], 1.45 if n == 'notes' else 1.15)
for f, u in ((1, -6.4), (-1, 6.4), (1, 14.2), (-1, -14.2)):
    l = Line((-U, f * V), (U, f * V), (0, -f)); s = l.at(u, f * V) + 0.45
    for i in range(6): l.block(k, 'lit metal', s - 0.3 + 0.1 * i, s - 0.22 + 0.1 * i, 0.05, 0.2, FL + 0.12, FL + 0.95, WHITE_, 'ib')
    post(*l.p(s, 0.12), 0.35, 0.12, FL + 1.0, l.d)
for f, u in ((1, -11.6), (-1, 3.95 + 5.9)): bench(k, u, f * (V - 0.25), (1, 0), 1.3, 0xd8d4c8)
k.lathe('lit metal', 2.75, -2.1, [(0.26, FL), (0.26, FL + 0.03), (0.02, FL + 0.05), (0.02, FL + 1.32), (0.0, FL + 1.32)], IRON, 10, cap=False); k.box('lit metal', 2.4, 3.1, -2.12, -2.08, FL + 1.3, FL + 1.52, IRON, ''); [k.box('lit paint', 2.5 + 0.12 * i, 2.56 + 0.12 * i, -2.08, -2.075, FL + 1.37, FL + 1.45, WHITE_, 'nwetb') for i in range(5)]; post(2.75, -2.1, 0.2, 0.2, FL + 1.4)
for f in (-1, 1):
    for u in (-16.8, -11.6, -6.4, 6.4, 11.6, 16.8):
        l = Line((-U, f * V), (U, f * V), (0, -f)); s = l.at(u, f * V)
        for y, w in ((G1, 1.7), (G2, 1.2)): l.block(k, 'lamp', s - 0.6, s + 0.6, 0.42, 0.5, y - 0.72 - 0.08, y - 0.73, 0xfff0d0, 't', True); H.lamps.append((u, f * (V - 0.75), y - 0.95, w))
for u in (-11, 11): H.lamps.append((u, 0, G2 + 1.6, 3.0)); globes(k, u, 0, TOP - 0.9, TOP - 0.26, 0.2, 1, power=1.4, col=0xffe6bf)
globes(k, 0, 0, FL + 3.1, G1 - 0.14, 0.18, 1, power=1.8, col=0xffe6bf); H.lamps += [(e * 17.6, 0, G1 - 1.0, 1.2) for e in (-1, 1)]

# ---------------------------------------------------------------- what a car meets in there
for e in (-1, 1):
    both((e * U, e * 1.55), (e * U, e * V), (-e, 0), G1); both((e * U, -e * 1.55), (e * U, -e * V), (-e, 0), G1)
    for q in (-1, 1): both((e * 19.75, q * 1.55), (e * U, q * 1.55), (0, -q), G1)
    both((e * 2.2, -V), (e * U, -V), (0, 1), G1); both((e * 1.6, V), (e * U, V), (0, -1), G1); both((e * 2.2, -V), (e * 2.2, -3.05), (-e, 0), G1); both((e * 1.6, V), (e * 1.6, 3.05), (-e, 0), G1)
    both((e * 2.2, -3.05), (e * 2.9, -3.05), (0, -1), G1); both((e * 2.9, -3.05), (e * 2.9, -10.35), (-e, 0), G1); both((e * 1.55, -10.35), (e * 2.9, -10.35), (0, 1), G1); both((e * 1.55, -10.35), (e * 1.55, -11.05), (-e, 0), G1)
    both((e * 1.6, 3.05), (e * 2.9, 3.05), (0, 1), G1); both((e * 2.9, 3.05), (e * 2.9, 8.3), (-e, 0), G1)
both((-2.9, 8.3), (2.9, 8.3), (0, -1), G1)
H.bright = 0.6; end(power=1.0, sky=(0.42, 0.42, 0.44), clear=0.4)
