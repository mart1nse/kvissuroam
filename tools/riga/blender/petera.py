"""St Peter's church in Riga (Svetapetera baznica): the brick basilica with its ring of choir chapels, the sandstone west front of 1692 with its three
portals between scrolls, and the spire of 123 m in three copper storeys with open galleries, a clock on four sides and the gilded cockerel on its tip.
Plan and heights are the city's own 3D model and the laser scan of 2023 (ground 6.4, aisles 22.4, nave 37.5 and 47.2, masonry of the tower 51, cockerel
128.9), the fronts were read off street photographs.

    /tmp/bv/bin/python tools/riga/blender/petera.py
"""
import math

from riga import GOLD, M, Kit, Site, dim, granite_wall, mixed
import parts
from shapes import skin
from brickwork import COCK, GLASS, LEAD, PALE, big, brickwork, ring_, small
from flatwork import gone

parts.hold(0.86)                                    # (its brick is what one knows it by)
C, O = (617.77, 455.39), (645.0, 456.0)
S = Site('petera', O, 6.0); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, C, -5.0, f); q = t.small()     # u along the church to the east, v to the south, from the tower's middle
B, BP, ASH = 0xb0593c, 0xc06c4c, 0xd3b59f
COP, COPD, COPL, DOOR, PIPE = 0x8aa99a, 0x70907f, 0xb4d2c5, 0x3f6a5a, 0x74463f
EAVE, FOOT = 22.4, 4.6
W_ = brickwork(S, t, B, BP, FOOT, EAVE); ground, wall, church, eaves, buttress, foot, octagon, turret, vase, copper, clock, cutout, slope, statue, lying = (getattr(W_, n) for n in 'ground wall church eaves buttress foot octagon turret vase copper clock cutout slope statue lying'.split())


# ---------------------------------------------------------------- the aisles
def south():
    F = wall((-5.8, 16.4), (38.44, 16.4)); s = lambda u: u + 5.8; foot(F)
    church(F, s(0.1), 3.3, 9.2, 19.6, 4, rise=1.9, panel=1.7); church(F, s(10.5), 2.7, 9.2, 19.4, 4, panel=1.7); church(F, s(18.3), 2.5, 9.2, 19.4, 4, panel=1.7)
    church(F, s(26.6), 2.9, 9.2, 19.6, 4, panel=1.5); church(F, s(34.9), 2.9, 9.2, 19.6, 4, panel=1.5)
    for a, b in ((13.44, 14.94), (21.72, 23.2), (30.03, 31.49)): buttress(F, s((a + b) / 2), b - a, 1.05, 21.6)
    eaves(F, frieze='arch'); F.done(ends=''); [F.pipe(s(u), 6.9, EAVE, PIPE) for u in (7.9, 23.6)]
    turret(6.3, 16.75, 1.42, FOOT, 24.3, 27.0, faces=(7, 0, 1, 2, 3, 4)); G = wall((5.75, 18.06), (6.85, 18.06), 24.0, 20.0)
    for y in (9.5, 13.5, 17.5): q.box('glass', 6.18, 6.42, 18.0, 18.07, y, y + 1.0, 0x3a3a44, 'b')
    F = wall((38.44, 17.05), (53.2, 17.05)); foot(F); church(F, 3.3, 2.05, 9.5, 19.4, 3, tracery=False, case=0.0); church(F, 6.0, 2.05, 9.5, 19.4, 3, tracery=False, case=0.0); church(F, 11.6, 2.7, 9.5, 20.0, 5, tracery=False, case=0.32)
    F.string(0, F.L, 8.85, PALE, 0.18, 0.09, 'stone'); eaves(F); F.done(ends='')
    for u, v0, v1, g in ((38.44, 16.3, 17.05, -1), (53.2, 16.2, 17.05, 1)): t.face('brick', [(u, v0, FOOT), (u, v1, FOOT), (u, v1, EAVE), (u, v0, EAVE)], B, (g, 0, 0))


def north():
    F = wall((4.96, -17.1), (-5.8, -17.1)); foot(F); church(F, 5.2, 2.7, 9.4, 19.2, 4, panel=0.8); eaves(F, frieze='arch'); F.done(ends='')
    F = wall((22.1, -17.1), (4.96, -17.1)); s = lambda u: 22.1 - u; foot(F); church(F, s(10.5), 2.7, 9.4, 19.2, 4, panel=0.8); church(F, s(18.8), 2.7, 9.4, 19.2, 4, panel=0.8)
    buttress(F, s(5.98), 2.05, 1.4, 21.6); buttress(F, s(14.77), 1.46, 1.4, 21.6); eaves(F, frieze='arch'); F.done(ends=''); F.pipe(s(21.7), 6.8, EAVE, PIPE)
    # the porch chapel with its own roof
    e, w, n = 32.1, 22.1, -24.35
    F = wall((e, n), (w, n)); foot(F); church(F, 5.0, 2.7, 9.2, 18.9, 4); eaves(F, frieze=None); F.mould(0, F.L, 21.2, [(0, 0), (0.12, 0.04), (0.12, 0.2), (0, 0.26)], BP, 'brick', False)
    for x in (1.55, 8.45): F.cut(x, 1.0, 16.6, 19.4, 'point', 0.8, 0.16); F.quad('brick', [(x - 0.55, -0.16, 16.5), (x + 0.55, -0.16, 16.5), (x + 0.55, -0.16, 19.5), (x - 0.55, -0.16, 19.5)], dim(B, 0.95), F.dirs()[0])
    small(F); ring_(F, 1.55, 11.6, 0.42, 0.56, 0, 2 * math.pi, 0.03, BP, 14, 'brick'); big(F); F.done(ends=''); F.pipe(0.3, 6.8, EAVE, PIPE); F.pipe(F.L - 0.3, 6.8, EAVE, PIPE)
    for a, b in (((w, n), (w, -17.0)), ((e, -17.0), (e, n))):
        F = wall(a, b); foot(F); church(F, 3.5, 1.75, 9.0, 18.3, 3, case=0.2); F.cut(6.1 if a[0] == e else 1.2, 0.95, 16.3, 19.2, 'point', 0.8, 0.16); x = 6.1 if a[0] == e else 1.2
        F.quad('brick', [(x - 0.5, -0.16, 16.2), (x + 0.5, -0.16, 16.2), (x + 0.5, -0.16, 19.3), (x - 0.5, -0.16, 19.3)], dim(B, 0.95), F.dirs()[0]); eaves(F, frieze=None); F.mould(0, F.L, 21.2, [(0, 0), (0.12, 0.04), (0.12, 0.2), (0, 0.26)], BP, 'brick', False); F.done(ends='')
    x0, x1, y = w - 0.4, e + 0.4, EAVE + 0.1; m, vt, vb = 27.1, -20.1, -11.9; A = (m, vt, 26.4)
    t.face('concrete', [(x0, n - 0.4, y), (x1, n - 0.4, y), A], COP, (0, -1, 1)); t.face('concrete', [(x0, n - 0.4, y), A, (m, vb, 26.4), (x0, -17.3, y)], COP, (-0.7, 0, 1)); t.face('concrete', [(x1, n - 0.4, y), A, (m, vb, 26.4), (x1, -17.3, y)], dim(COP, 0.95), (0.7, 0, 1))
    F = wall((39.36, -17.05), (32.1, -17.05)); foot(F); church(F, 39.36 - 36.3, 2.85, 9.3, 19.0, 4, panel=1.5); eaves(F, frieze='arch'); F.done(ends='')
    # the choir's flank, a step proud of it: the great window, the pair under one round light, the teeth left for a wall never built
    F = wall((54.05, -17.95), (39.36, -17.7)); s = lambda u: 54.05 - u; foot(F); church(F, s(50.7), 2.7, 9.5, 20.0, 5, tracery=False, case=0.34)
    for u in (42.72, 45.45): church(F, s(u), 2.05, 9.5, 19.4, 3, tracery=False, case=0.0)
    ring_(F, s(44.08), 19.75, 0.55, 0.8, 0, 2 * math.pi, 0.05, BP, 12, 'brick'); ring_(F, s(44.08), 19.75, 0.0, 0.56, 0, 2 * math.pi, 0.02, 0x4a5260, 12, 'glass')
    F.string(0, F.L, 8.85, PALE, 0.18, 0.09, 'stone'); eaves(F); F.done(ends=''); small(F)
    for u, v0, v1, g in ((39.36, -17.0, -17.7, -1), (54.05, -16.9, -17.95, 1)): t.face('brick', [(u, v0, FOOT), (u, v1, FOOT), (u, v1, EAVE), (u, v0, EAVE)], B, (g, 0, 0))
    for i in range(24): F.box('brick', F.L - 1.0 - 0.25 * (i % 2), F.L - 0.25, 0, 0.13 + 0.05 * (i % 3), 11.6 + i * 0.4, 11.8 + i * 0.4, dim(B, 0.92 + 0.04 * (i % 4)), 'b')
    F.box('metal', s(43.0), s(41.9), 0, 0.05, 7.6, 8.7, 0x3a3d42, 'b'); big(F); F.pipe(0.35, 6.8, EAVE, PIPE)


# ---------------------------------------------------------------- the ring of chapels: deep buttresses with arches from one to the next, the windows back in their shade
N_ = [(53.15, 16.5), (56.5, 16.35), (61.6, 15.6), (67.1, 12.3), (69.5, 9.0), (72.1, 2.0), (72.35, -1.45), (71.45, -5.2), (70.4, -8.1), (67.4, -12.1), (62.4, -15.5), (57.3, -16.8), (54.0, -17.0)]
WIN = [(1.1, 11.2, 18.6, 2), (2.7, 9.4, 20.0, 5), None, (1.7, 9.4, 19.4, 3), (2.7, 9.4, 20.0, 5), (1.5, 9.4, 19.4, 3), (1.7, 9.4, 19.4, 3), (1.4, 9.4, 19.4, 3), (2.4, 9.4, 19.8, 4), None, (2.7, 9.4, 20.0, 5), (1.3, 11.4, 18.8, 2)]
def corbel(P, y):
    """The courses under an eave that goes round corners, mitred, with its gutter."""
    t.mould(P, [(0, y - 0.62), (0.08, y - 0.62), (0.08, y - 0.48), (0.16, y - 0.48), (0.16, y - 0.32), (0.27, y - 0.32), (0.27, y - 0.14), (0.34, y - 0.12), (0.34, y), (0, y + 0.04)], B, False, 'brick'); t.mould(P, [(0.34, y + 0.02), (0.46, y - 0.02), (0.5, y + 0.08), (0.3, y + 0.12)], 0x59504f, False, 'concrete')


def choir():
    for i, (a, b) in enumerate(zip(N_, N_[1:])):
        L = math.dist(a, b); F = wall(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); W = WIN[i]; D = 1.35
        if W:
            w = L - 1.15; F.cut(L / 2, w, FOOT, 20.95, 'seg', min(0.85, w * 0.24), D); h = 0.575; p = lambda s: (a[0] + d[0] * s - n[0] * D, a[1] + d[1] * s - n[1] * D)
            G = wall(p(h), p(L - h), 20.95); church(G, w / 2, min(W[0], w - 0.5), W[1], W[2], W[3], tracery=False, case=0.16 if w > W[0] + 1 else 0.0, depth=0.3); G.string(0, w, W[1] - 0.55, PALE, 0.16, 0.08, 'stone')
            if W[3] == 2: o = G.cut(w / 2, 1.5, FOOT, 9.6, 'round', 0.75, 0.5); G.pane(o, o['s0'], o['s1'], FOOT, 9.6, 0.5, 0x4a2f2a, 'wood')
            foot(G); G.done(ends='', cap=False)
        else: turret(*[(a[j] + b[j]) / 2 - n[j] * 0.1 for j in (0, 1)], 1.15, FOOT, 23.0, 24.9, faces=None); foot(F)
        eaves(F, frieze='zig' if W else None, steps=False, gut=False); F.done(ends='')
    corbel(N_, EAVE)
    for i in range(1, len(N_) - 1):                                              # (the buttresses themselves, each looking straight out)
        a, c, b = N_[i - 1], N_[i], N_[i + 1]; e = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*e); e = (e[0] / l, e[1] / l); w = 1.15; F = wall((c[0] - e[0] * w / 2, c[1] - e[1] * w / 2), (c[0] + e[0] * w / 2, c[1] + e[1] * w / 2), 21.4)
        buttress(F, w / 2, w, 0.95, 15.2, 21.6, 0.4)


# ---------------------------------------------------------------- the nave over them, and the roofs
VN, VS, UP = -6.95, 6.55, 37.5
APSE = [(56.6, VS), (59.0, 6.3), (62.6, 3.0), (63.25, -0.2), (62.6, -3.3), (59.6, -6.55), (56.6, VN)]
def nave():
    kinds = [(10.8, 1), (18.6, 1), (26.6, 1), (34.7, 1), (43.6, 2), (45.7, 2), (49.7, 2), (51.9, 2)]
    for g, (a, b) in ((1, ((7.0, VS), (56.6, VS))), (-1, ((56.6, VN), (7.0, VN)))):
        F = wall(a, b, UP, 29.0); s = (lambda u: u - 7.0) if g > 0 else (lambda u: 56.6 - u)
        for u, n in kinds: church(F, s(u), 2.1 if n == 1 else 1.55, 32.0, 35.3, 3 if n == 1 else 2, 'round', 0.8 if n == 1 else 0.77, 0.3, tracery=False, case=0.22, step=0.9)
        for u in (14.7, 22.45, 30.75, 38.6, 47.4, 54.2): F.box('brick', s(u) - 0.42, s(u) + 0.42, 0, 0.32, 29.6, 36.0, B, 'b')
        eaves(F, UP); F.done(ends='')
    for a, b in zip(APSE, APSE[1:]):
        F = wall(a, b, UP, 28.4); w = min(1.9, F.L - 0.9); church(F, F.L / 2, w, 32.0, 35.3, 3, 'round', w / 2, 0.3, tracery=False, case=0.2, step=0.9); eaves(F, UP, steps=False, gut=False); F.done(ends='')
        F.box('brick', -0.36, 0.36, 0, 0.42, 29.0, 36.2, B, 'b')
    corbel(APSE, UP)
    # the roofs of grey sheet
    lo, wall_ = EAVE + 0.1, 30.4
    for g, (ve, vk, vw) in ((1, (16.8, 14.6, VS)), (-1, (-17.5, -15.2, VN))):
        for u0, u1 in ((-5.45, 7.0), (7.0, 22.1), (22.1, 38.4), (38.4, 53.85)): x = 0.6 if u0 > 38 else 0.0; slope((u0, ve + g * x), (u1, ve + g * x), (u0, vk), (u1, vk), (u0, vw), (u1, vw), lo, 23.6, wall_, dim(LEAD, 1.0 if g > 0 else 0.96))
    IN = [(56.6, VS), (57.3, VS), (59.0, 6.3), (61.0, 4.6), (62.6, 3.0), (63.2, 0.9), (63.25, -0.2), (63.2, -1.2), (62.6, -3.3), (61.6, -4.5), (59.6, -6.55), (57.5, VN), (56.6, VN)]; N0 = [(53.6, 17.0), *N_[1:-1], (53.6, -17.5)]; IN[0], IN[-1] = (53.6, VS), (53.6, VN)
    for (a, b), (c, d) in zip(zip(N0, N0[1:]), zip(IN, IN[1:])):
        o = lambda p: (p[0] + 0.42 * (p[0] - 50) / math.hypot(p[0] - 50, p[1]), p[1] + 0.42 * p[1] / math.hypot(p[0] - 50, p[1])); e = lambda p, r: (o(p)[0] + (r[0] - o(p)[0]) * 0.2, o(p)[1] + (r[1] - o(p)[1]) * 0.2)
        slope(o(a), o(b), e(a, c), e(b, d), c, d, lo, 23.6, wall_, LEAD, 1.1)
    R0, R1 = (6.9, -0.2), (56.3, -0.2); y, yk, yr = UP + 0.1, 38.9, 47.2
    for g, vw in ((1, VS), (-1, VN)): slope((6.9, vw + g * 0.45), (56.6, vw + g * 0.45), (6.9, vw - g * 1.0), (56.6, vw - g * 1.0), R0, R1, y, yk, yr, dim(LEAD, 1.02 if g > 0 else 0.96))
    for a, b in zip(APSE, APSE[1:]):
        o = lambda p, e: (R1[0] + (p[0] - R1[0]) * (1 + e / math.dist(p, R1)), R1[1] + (p[1] - R1[1]) * (1 + e / math.dist(p, R1))); slope(o(a, 0.45), o(b, 0.45), o(a, -1.0), o(b, -1.0), R1, R1, y, yk, yr, LEAD, 1.2)
    q.bar('metal', (*R0, yr + 0.06), (*R1, yr + 0.06), 0.3, 0.14, dim(LEAD, 1.1)); t.lathe('concrete', *R1, [(0.35, yr - 0.1), (0.2, yr + 0.5), (0.04, yr + 2.4)], LEAD, 8)
    for g in (1, -1):                                                            # (its small dormers)
        for u, y0 in ((15, 39.9), (31, 39.9), (49.5, 39.9), (23, 44.4), (40.6, 44.4)):
            v = -0.2 + g * (5.75 - (y0 - 38.9) * 0.69); t.box('concrete', u - 0.45, u + 0.45, v - g * 1.2, v + g * 0.15, y0, y0 + 0.9, dim(LEAD, 0.9), 'b'); t.face('concrete', [(u - 0.6, v + g * 0.3, y0 + 0.9), (u, v + g * 0.3, y0 + 1.45), (u, v - g * 1.6, y0 + 1.45), (u - 0.6, v - g * 1.6, y0 + 0.9)], LEAD, (-0.6, 0, 1)); t.face('concrete', [(u + 0.6, v + g * 0.3, y0 + 0.9), (u, v + g * 0.3, y0 + 1.45), (u, v - g * 1.6, y0 + 1.45), (u + 0.6, v - g * 1.6, y0 + 0.9)], LEAD, (0.6, 0, 1))
            t.face('concrete', [(u - 0.6, v + g * 0.28, y0 + 0.9), (u + 0.6, v + g * 0.28, y0 + 0.9), (u, v + g * 0.28, y0 + 1.45)], dim(LEAD, 0.8), (0, g, 0)); q.box('glass', u - 0.3, u + 0.3, v + g * 0.1, v + g * 0.17, y0 + 0.15, y0 + 0.8, 0x3a3f4a, 'b')
    turret(40.65, -7.3, 1.35, 28.6, 40.0, 42.7); turret(40.0, 6.9, 1.35, 28.6, 40.0, 42.7)


south(); north(); choir(); nave()


# ---------------------------------------------------------------- the west front
UW, V0 = -6.97, -18.05
TOP = [(-18.05, 24.3), (-17.85, 24.31), (-17.84, 24.86), (-16.7, 24.86), (-16.69, 24.31), (-16.45, 24.31), (-16.44, 25.0), (-16.36, 25.7), (-16.0, 26.35), (-15.4, 26.7), (-14.3, 26.95), (-13.25, 27.25), (-12.3, 27.75), (-11.33, 28.5), (-10.5, 29.4), (-9.6, 30.7), (-8.7, 32.2), (-7.9, 33.7), (-7.25, 35.1), (-7.1, 36.2), (-7.0, 41.31)]
TOP = [*TOP, *[(-v + (0.0 if v < -8 else 0.35), y) for v, y in TOP[::-1]]]; TOP = [(min(17.74, v), y) for v, y in TOP]
def west():
    D = 1.3; F = t.front((UW + D, V0), (UW + D, 17.74), [(v - V0, y) for v, y in TOP], FOOT, ASH, part='ashlar', proud=D, yg=lambda s: ground(UW, V0 + s), foot=0.92, seed=5); s = lambda v: v - V0
    for v, w in ((0.0, 8.7), (-10.25, 7.4), (10.1, 7.4)): F.o.append(dict(s0=s(v) - w / 2, s1=s(v) + w / 2, s=s(v), w=w, y0=FOOT + 0.01, y1=12.0, sp=12.0, arc=None, depth=0.5))
    o = church(F, s(0.0), 2.7, 14.3, 19.7, 3, 'round', depth=0.5, tracery=True, case=0.3, tone=0x8796a4, sill=PALE, step=0.9, cc=dim(ASH, 1.06), cpart='ashlar', lit=False)
    for v in (-10.25, 10.1): church(F, s(v), 2.15, 13.0, 17.9, 2, 'round', depth=0.45, case=0.26, tone=0x8796a4, sill=None, cc=dim(ASH, 1.06), cpart='ashlar')
    for v in (-1.95, 1.95):
        for y0, y1 in ((25.0, 28.15), (34.0, 37.2)):
            F.win(s(v), 1.6, y0, y1, (2, 3), 'round', 0.8, frame=0x4a463f, fw=0.12, mull=0.16, depth=0.5, case=0.24, cc=0xeeeae0, cp=0.07, sill=None, tone=0x2e2c33, lit=False, curtain=False); F.box('stone', s(v) - 1.2, s(v) + 1.2, 0, 0.14, y0 - 0.16, y0, dim(PALE, 0.95), '')
    # (new stones let in here and there, paler)
    R = F.rnd; small(F)
    for i in range(130):
        y = FOOT + 2.2 + 0.4 * R.randrange(0, 82); a = R.uniform(0.3, F.L - 1.5); w = R.uniform(0.5, 1.4)
        if y + 0.5 > min(F.topat(a), F.topat(a + w)) or any(o['s0'] - 0.5 < a + w and a < o['s1'] + 0.5 and o['y0'] - 0.5 < y < o['y1'] + 0.6 for o in F.o) or abs(y - 21.8) < 1.6 or (y < 14.5 and any(abs(a + w / 2 - s(v)) < 5.2 for v in (0, -10.2, 10.1))): continue
        F.quad('ashlar', [(a, 0.006, y), (a + w, 0.006, y), (a + w, 0.006, y + 0.4), (a, 0.006, y + 0.4)], mixed(ASH, PALE, R.uniform(0.4, 1.0)), F.dirs()[0])
    big(F)
    P = [(0, 0), (0.08, 0.02), (0.12, 0.2), (0.32, 0.34), (0.36, 0.5), (0.0, 0.62)]; pale = 0xcfc6b8
    F.mould(0, F.L, 21.05, [(0, 0), (0.1, 0.04), (0.14, 0.2), (0.0, 0.3)], pale, 'stone'); F.mould(0, F.L, 22.1, P, pale, 'stone')
    for a, b in ((0.0, s(-7.0)), (s(7.3), F.L)): F.mould(a, b, 24.35, [(0, 0), (0.1, 0.04), (0.22, 0.2), (0.24, 0.34), (0, 0.42)], pale, 'stone')
    for v in (-6.3, 6.6): F.box('plaster', s(v) - 0.85, s(v) + 0.85, 0, 0.16, 22.72, 24.4, PALE, 'b'); F.box('stone', s(v) - 1.0, s(v) + 1.0, 0, 0.36, 24.35, 24.75, pale, ''); F.box('ashlar', s(v) - 0.5, s(v) + 0.5, 0, 0.07, 24.75, 40.7, dim(ASH, 1.03), 'b')
    F.cornice(s(-7.05), s(7.4), 40.75, pale, 0.62, 0.42, 'stone'); F.copings(pale, 0.16, 0.12, -1.35, 'stone', only=lambda a, y0, b, y1: b - a > 0.05 and y1 < 41 and 1.6 < a < F.L - 1.65); foot(F, 1.05)
    for a, b in ((V0, -13.9), (-6.6, -4.3), (4.3, 6.45), (13.75, 17.74)): F.string(s(a), s(b), ground(UW, 0) + 1.02, PALE, 0.18, 0.13, 'stone')
    F.done(ends='lr'); N = F.dirs()[0]
    for v, g in ((-15.3, 1), (15.3, -1)):                                        # (the scrolls' eyes; vases on the corners)
        for i in range(16): a0, a1 = math.pi * (0.75 + i * 0.16), math.pi * (0.75 + (i + 1) * 0.16); r = lambda i: 1.15 - i * 0.055; F.quad('stone', [(s(v) + g * -rr * math.cos(a), 0.1, 25.6 + rr * math.sin(a)) for rr, a in ((r(i), a0), (r(i + 1), a1), (r(i + 1) - 0.17, a1), (r(i) - 0.17, a0))], pale, N)
    for v in (V0 + 0.75, 17.0): vase(UW + 0.8, v, 24.95, 1.85, pale)
    # its back, over the aisles' roofs
    X = UW + D + 0.25; T = [p for p in TOP if p[1] < 41.5]
    for a, b in ((V0, -17.0), (16.3, 17.74)): t.face('ashlar', [(X, a, FOOT), (X, b, FOOT), (X, b, 20.6), (X, a, 20.6)], dim(ASH, 0.92), (1, 0, 0))
    for (a, ya), (b, yb) in zip(T, T[1:]):
        if b - a > 0.02: t.face('ashlar', [(X, a, 20.5), (X, b, 20.5), (X, b, yb), (X, a, ya)], dim(ASH, 0.92), (1, 0, 0))
    for a, b in (((UW + 1.5, 7.2), (7.2, 7.2)), ((7.2, -7.2), (UW + 1.5, -7.2)), ((7.2, 7.2), (7.2, -7.2))):       # (the tower's other three sides)
        G = t.front(a, b, 41.31, 23.0, ASH, part='ashlar', proud=0.0, foot=1.0); G.done(ends='', cap=False)
        G.cornice(0, G.L, 40.75, pale, 0.62, 0.36, 'stone', ends=False)




def niche(G, s, w, y0, y1, col, seed):
    """A niche with a shell in its head and a figure of stone on its foot."""
    o = G.cut(s, w, y0, y1, 'round', w / 2, 0.42, floor=True); N = G.dirs()[0]; G.pane(o, o['s0'], o['s1'], y0, y1, 0.42, dim(col, 0.72), 'plaster'); small(G)
    for i in range(7): a0, a1 = math.pi * (i + 0.12) / 7, math.pi * (i + 0.88) / 7; r = w / 2 - 0.02; G.quad('plaster', [(s + 0.1 * math.cos(a0), -0.34, o['sp'] + 0.02), (s + r * math.cos(a0), -0.1, o['sp'] + r * math.sin(a0)), (s + r * math.cos(a1), -0.1, o['sp'] + r * math.sin(a1)), (s + 0.1 * math.cos(a1), -0.34, o['sp'] + 0.02)], dim(col, 1.03), N)
    big(G); return o


def portal(v, half, door, y1, cols, ped, ent, top):
    """One of the three doorways: a slab of pale stone with its arch, columns on tall feet, niches with figures between them, an entablature that steps out over each column, the
    halves of a broken pediment with a figure lying on each, vases at the ends."""
    c = 0xd9d1c2; U = UW - 0.32; G = t.front((U, v - half), (U, v + half), ent[1], FOOT, c, part='plaster', proud=0.0, yg=lambda s: ground(UW, v - half + s), foot=0.93, seed=int(v) + 30); m = half; g = ground(UW - 1, v)
    lit = v == 0.0; o = G.cut(m, door, FOOT, y1, 'round', door / 2, 0.75, floor=False); yl = o['sp'] - 0.1
    if lit:                                                                      # (the great door: one leaf open on the light inside, a fan of bars in the round)
        G.pane(o, o['s0'], o['s1'], yl, y1, 0.75, lambda u, v_, y: 0xe9b878 if y < yl + 0.3 else 0xc98f52, 'lamp', True); G.pane(o, m - 0.1, o['s1'], FOOT, yl, 0.75, lambda u, v_, y: 0x9a6a40 if y < 7 else 0xe2ab6a, 'lamp', True)
        for a, b in ((o['s0'], m - 0.05),): G.pane(o, a, b, FOOT, yl, 0.62, DOOR, 'wood'); [G.box('wood', a + 0.16, b - 0.12, -0.62, -0.57, y, y + h, dim(DOOR, 1.15), '') for y, h in ((g + 0.35, 0.95), (g + 1.55, 1.1), (g + 2.85, 0.8))]
        for y in (g + 2.45,): G.box('wood', m, o['s1'], -0.74, -0.68, y, y + 0.09, 0xc7a36a, '')
        for x in (m + 0.02, m + 0.62): G.box('wood', x, x + 0.08, -0.74, -0.68, FOOT, yl, 0xc7a36a, 'bt')
        G.quad('wood', [(o['s1'] - 0.02, -0.7, FOOT), (o['s1'] - 0.12, 0.5, FOOT), (o['s1'] - 0.12, 0.5, yl), (o['s1'] - 0.02, -0.7, yl)], DOOR, (0, -1, 0)); G.quad('wood', [(o['s1'] + 0.04, -0.7, FOOT), (o['s1'] - 0.06, 0.5, FOOT), (o['s1'] - 0.06, 0.5, yl), (o['s1'] + 0.04, -0.7, yl)], dim(DOOR, 0.8), (0, 1, 0)); G.quad('wood', [(o['s1'] - 0.12, 0.5, FOOT), (o['s1'] - 0.06, 0.5, FOOT), (o['s1'] - 0.06, 0.5, yl), (o['s1'] - 0.12, 0.5, yl)], DOOR, (-1, 0, 0))
    else:
        G.pane(o, o['s0'], o['s1'], FOOT, y1, 0.75, dim(DOOR, 0.72), 'wood')
        for a, b in ((o['s0'] + 0.03, m - 0.02), (m + 0.02, o['s1'] - 0.03)): [G.box('wood', a + 0.12, b - 0.12, -0.75, -0.69, y, y + h, dim(DOOR, 0.86), '') for y, h in ((g + 0.35, 0.95), (g + 1.5, 1.1), (g + 2.8, 0.75))]
    G.box('metal', o['s0'], o['s1'], -0.75, -0.6, yl - 0.09, yl + 0.09, dim(DOOR, 0.8), 'lr'); small(G)
    n = 9
    for i in range(1, n): a = math.pi * i / n; r = door / 2; p = lambda r, d: (m + r * math.cos(a) - d * math.sin(a), -0.66, o['sp'] + r * math.sin(a) + d * math.cos(a)); G.quad('metal', [p(0.3, -0.025), p(r, -0.025), p(r, 0.025), p(0.3, 0.025)], DOOR, G.dirs()[0])
    ring_(G, m, o['sp'], 0.26, 0.34, 0, math.pi, -0.655, DOOR, 8, 'metal'); ring_(G, m, o['sp'], door * 0.33, door * 0.33 + 0.05, 0, math.pi, -0.655, DOOR, 10, 'metal'); big(G)
    G.casing(o, 0.26, dim(c, 1.04), 0.09, 'plaster'); ring_(G, m, o['sp'], door / 2 + 0.02, door / 2 + 0.12, 0, math.pi, 0.13, dim(c, 1.08), 9)
    for x in (o['s0'] - 0.3, o['s1'] + 0.02): G.box('plaster', x, x + 0.28, -0.1, 0.16, o['sp'] - 0.2, o['sp'], dim(c, 1.06), '')
    G.box('plaster', m - 0.16, m + 0.16, 0, 0.3, y1 - 0.02, y1 + 0.42, dim(c, 1.06), '')
    a, b = cols; w = b - a - 0.62
    for sg in (-1, 1):
        x = m + sg * (a + b) / 2; niche(G, x, w, ped + 0.35, ent[0] - 1.0, c, 1); G.box('plaster', x - w / 2 - 0.06, x + w / 2 + 0.06, 0, 0.18, ped + 0.13, ped + 0.35, dim(c, 1.05), '')
        statue(int(v) + sg + 20, U + 0.14, v + sg * (a + b) / 2, ped + 0.55, ent[0] - 1.2 - ped - 0.45, (-1, 0), dim(c, 1.06), to=q, n=280); G.box('plaster', x - 0.24, x + 0.24, -0.4, 0.1, ped + 0.35, ped + 0.57, c, '')
        G.box('plaster', x - w / 2, x + w / 2, 0, 0.05, ent[0] - 0.72, ent[0] - 0.24, dim(c, 1.07), ''); G.box('plaster', x - w / 2 + 0.1, x + w / 2 - 0.1, 0, 0.2, g + 0.3, ped - 0.35, dim(c, 1.03), 'b')
        for e in (a, b):                                                         # (a tall foot, a column, a block that carries the cornice forward)
            y = v + sg * e; k0 = 0.29; t.box('plaster', U - 0.72, U, y - k0, y + k0, FOOT, ped, c, 'be'); t.box('plaster', U - 0.8, U, y - k0 - 0.07, y + k0 + 0.07, FOOT, g + 0.3, dim(c, 0.98), 'be')
            t.column(U - 0.42, y, ped + 0.13, ent[0], 0.2, dim(c, 1.04), 'corinthian', 9); t.box('plaster', U - 0.12, U, y - 0.2, y + 0.2, ped + 0.13, ent[0], c, 'be')
    Y = sorted(sg * e for sg in (-1, 1) for e in cols)
    def path(p0, p1, w):
        P = [(U, v - half)]
        for y in Y: P += [(U - p0, v + y - w), (U - p1, v + y - w), (U - p1, v + y + w), (U - p0, v + y + w)]
        P[0] = (U - p0, v - half); return [*P, (U - p0, v + half)]
    for sg in (-1, 1):                                                           # (the ledge the columns stand on)
        P = [(U, v + sg * (a if sg < 0 else b) + sg * 0.0 - (0 if sg > 0 else 0))]; lo, hi = sorted((v + sg * (a - 0.36), v + sg * (b + 0.36))); t.box('plaster', U - 0.8, U, lo, hi, ped - 0.02, ped + 0.13, dim(c, 1.06), 'e'); t.mould([(U, lo), (U - 0.72, lo), (U - 0.72, hi), (U, hi)], [(0, ped - 0.2), (0.1, ped - 0.08), (0.12, ped + 0.02), (0, ped + 0.02)], dim(c, 1.02), False)
        t.box('plaster', U - 0.35, U, lo + 0.1, hi - 0.1, FOOT, ped - 0.02, dim(c, 0.96), 'be')
    h = ent[1] - ent[0]; e0, e1 = ent
    t.mould(path(0.0, 0.62, 0.23), [(0, e0), (0.03, e0), (0.03, e0 + h * 0.22), (0.07, e0 + h * 0.25), (0.0, e0 + h * 0.3), (0.0, e0 + h * 0.6)], dim(c, 1.02), False)
    t.mould(path(0.0, 0.62, 0.23), [(0.0, e0 + h * 0.6), (0.1, e0 + h * 0.66), (0.14, e0 + h * 0.75), (0.32, e0 + h * 0.8), (0.34, e0 + h * 0.93), (0.4, e1), (0.0, e1 + 0.06)], dim(c, 1.06), False)
    t.box('plaster', U - 0.1, U + 0.35, v - half, v + half, e1, e1 + 0.05, c, 'be'); t.face('plaster', [(U, v - half, e0 + h * 0.6), (U, v + half, e0 + h * 0.6), (U, v + half, e1), (U, v - half, e1)], c, (-1, 0, 0))
    for sg in (-1, 1):
        x0, x1, H = v + sg * (b - 0.35), v + sg * (a - 0.55), 0.95; d = U - 0.95                      # (half a pediment: low outside, its high end broken off towards the middle)
        t.face('plaster', [(d + 0.2, x0, e1 + 0.05), (d + 0.2, x1, e1 + 0.05), (d + 0.2, x1, e1 + H - 0.2)], dim(c, 0.95), (-1, 0, 0)); t.face('plaster', [(d + 0.2, x1, e1), (U + 0.3, x1, e1), (U + 0.3, x1, e1 + H - 0.2), (d + 0.2, x1, e1 + H - 0.2)], c, (0, -sg, 0))
        n = (x1 - x0, H); l = math.hypot(*n); T = 0.2
        for z0, z1, dd in ((0.0, T, d - 0.05),):
            A = [(x0, e1 + 0.05), (x1 - sg * 0.12, e1 + H - 0.1)]; t.face('plaster', [(dd, A[0][0], A[0][1]), (dd, A[1][0], A[1][1]), (dd, A[1][0], A[1][1] + T), (dd, A[0][0], A[0][1] + T)], dim(c, 1.05), (-1, 0, 0)); t.face('plaster', [(dd, A[0][0], A[0][1] + T), (dd, A[1][0], A[1][1] + T), (U + 0.3, A[1][0], A[1][1] + T), (U + 0.3, A[0][0], A[0][1] + T)], dim(c, 1.07), (0, sg * H, l)); t.face('plaster', [(dd, A[1][0], A[1][1]), (U + 0.3, A[1][0], A[1][1]), (U + 0.3, A[1][0], A[1][1] + T), (dd, A[1][0], A[1][1] + T)], c, (0, -sg, 0)); t.face('plaster', [(dd, A[0][0], A[0][1]), (dd, A[1][0], A[1][1]), (d + 0.2, A[1][0], A[1][1]), (d + 0.2, A[0][0], A[0][1])], dim(c, 0.85), (0, 0, -1))
        lying(sg + 1, U - 0.5, v + sg * (a + b) / 2 - sg * 0.1, e1 + 0.05 + H * 0.3 + T, 1.55, (-1, 0), sg < 0, dim(c, 1.04), 90 - 38 * 0.7, 230); vase(U - 0.5, v + sg * (b + 0.02), e1 + 0.18, 1.15, c, 8, 'plaster')
    for i, (x, r) in enumerate(((0, 0.34), (-0.55, 0.22), (0.55, 0.22), (-0.95, 0.15), (0.95, 0.15))): q.lathe('plaster', U - 0.25, v + x, [(r * 0.7, e1 + 0.05), (r, e1 + 0.05 + r * 0.8), (r * 0.6, e1 + 0.05 + r * 1.7), (0.02, e1 + 0.05 + r * 2)], dim(c, 0.98), 7)
    if top: t.box('plaster', U - 0.55, U + 0.2, v - 0.42, v + 0.42, e1 + 0.05, e1 + 0.6, c, 'b'); statue(3 if v < 0 else 4, U - 0.18, v, e1 + 0.6, 2.5, (-1, 0), dim(c, 1.05), n=400)
    foot(G, 0.12); G.done(ends='lr')
    p = lambda u, w: tuple(x + y for x, y in zip(t.P(u, w), O))
    for sg in (-1, 1): lo, hi = sorted((v + sg * (a - 0.36), v + sg * (b + 0.36))); S.wall(p(U, lo), p(U - 0.75, lo), p(U - 0.75, hi), p(U, hi), top=ent[1])


# ---------------------------------------------------------------- the tower: stone up to 51 m, then copper in three storeys


def gallery(r, y0, y1, core, posts, light, w=0.34, rail=1.05, floor=COPD):
    """An open storey: eight posts under small arches, the railing between them, its ceiling lit from inside."""
    V = [math.radians(22.5 + 45 * i) for i in range(9)]; R = r * 1.04 - w * 0.3; P = lambda a, d: (d * math.cos(a), d * math.sin(a)); octagon(0, 0, r * 1.04 + 0.12, y0 - 0.12, y0 + 0.02, dim(COP, 0.9), 'concrete')
    for y, up, c, part in ((y0 + 0.02, 1, dim(floor, 0.9), 'concrete'), (y1 + 0.02, -1, light, 'lamp')):
        for i in range(8): t.face(part, [(0, 0, y), (*P(V[i], r * 1.05), y), (*P(V[i + 1], r * 1.05), y)], c, (0, 0, up), lit=part == 'lamp')
    n = 8; octagon(0, 0, core, y0, y1, lambda u, v, y: light if y > (y0 + y1) / 2 else dim(light, 0.45), 'lamp')
    for i in range(8):
        a, b = V[i], V[i + 1]; (x, z), (x1, z1) = P(a, R), P(b, R); T = t.turn((x, z), math.degrees(a)); T.box('concrete', -w / 2, w / 2, -w / 2, w / 2, y0, y1, posts, 'bt'); T.box('concrete', -w * 0.75, w * 0.75, -w * 0.75, w * 0.75, y1 - 0.62, y1 - 0.42, dim(posts, 1.05), ''); T.box('concrete', -w * 0.75, w * 0.75, -w * 0.75, w * 0.75, y0, y0 + 0.25, dim(posts, 0.95), 'b')
        F = t.front((x1, z1), (x, z), y1 + 0.02, y1 - 0.85, dim(COP, 0.95), part='concrete', proud=0.06, foot=1.0); F.cut(F.L / 2, F.L - 0.7, y1 - 0.86, y1 - 0.15, 'seg', 0.55, 0.25); F.done(ends='', cap=False)
        t.bar('concrete', (x, z, y0 + rail), (x1, z1, y0 + rail), 0.09, 0.09, dim(COPD, 0.95), 'az'); m = max(3, round(math.dist((x, z), (x1, z1)) / 0.42))
        for j in range(1, m): e = j / m; q.bar('metal', (x + (x1 - x) * e, z + (z1 - z) * e, y0 + 0.05), (x + (x1 - x) * e, z + (z1 - z) * e, y0 + rail), 0.035, 0.035, dim(COPD, 0.8), 'az')
        q.bar('metal', (x, z, y0 + 0.18), (x1, z1, y0 + 0.18), 0.05, 0.05, dim(COPD, 0.8), 'az')






def tower():
    c, r = 0xdccdb9, 6.82; V = [math.radians(22.5 + 45 * i) for i in range(9)]; P = lambda a, d: (d * math.cos(a), d * math.sin(a))
    octagon(0, 0, r * 1.04 + 0.3, 41.3, 42.2, dim(c, 1.02), 'ashlar'); octagon(0, 0, r * 1.04 + 0.36, 42.2, 42.42, dim(PALE, 0.97), 'stone', r1=r * 1.04 + 0.02)
    for i in range(8):
        F = t.front(P(V[i + 1], r * 1.04), P(V[i], r * 1.04), 51.2, 42.2, c, part='ashlar', proud=0.0, foot=1.0, seed=i); m = F.L / 2
        for w, y0, y1 in ((1.35, 43.5, 46.2), (1.25, 47.6, 49.7)): F.win(m, w, y0, y1, (2, 3), 'round', w / 2, frame=0x5a5048, fw=0.1, mull=0.12, depth=0.4, case=0.24, cc=0xf0ece2, cp=0.07, sill=0xd6cfc2, tone=0x34323a, lit=y0 > 47 and i % 3 == 0, curtain=False)
        F.box('ashlar', 0, 0.55, 0, 0.12, 42.2, 50.2, dim(c, 1.05), 'lb'); F.box('ashlar', F.L - 0.55, F.L, 0, 0.12, 42.2, 50.2, dim(c, 1.05), 'rb'); F.string(0.55, F.L - 0.55, 46.75, PALE, 0.18, 0.09, 'stone'); F.done(ends='', cap=False)
        T = t.turn(P(V[i], r * 1.04), math.degrees(V[i])); T.box('concrete', -0.5, 0.32, -0.42, 0.42, 50.2, 51.25, COPD, ''); T.box('concrete', -0.5, 0.4, -0.5, 0.5, 50.95, 51.25, COP, ''); T.box('ashlar', -0.5, 0.5, -0.55, 0.55, 41.3, 42.9, dim(c, 1.04), 'b')
    if t.k is not None:
        copper([(6.9, 51.15), (7.0, 51.3), (7.07, 51.45), (7.07, 52.0), (6.95, 52.05), (6.95, 52.5), (7.2, 52.75), (7.22, 52.95), (6.6, 54.15), (6.85, 54.3), (6.96, 54.6), (6.55, 54.8)], COPD, seams=-1)
        copper([(6.55, 54.8), (6.75, 55.6), (6.72, 57.2), (6.48, 59.2), (6.0, 61.1), (5.4, 62.7)], COP, seams=3); copper([(5.4, 62.7), (5.62, 62.85), (5.6, 63.0), (5.28, 63.2), (5.26, 64.15), (5.44, 64.3), (5.42, 64.6)], COPD, seams=-1)
        gallery(5.02, 64.65, 68.3, 2.1, COPL, 0xf0a457)
        copper([(5.05, 68.3), (5.12, 68.45), (5.12, 69.05), (5.3, 69.15), (5.3, 69.9), (5.5, 70.1), (5.85, 70.4), (5.86, 70.6), (5.21, 71.4), (4.85, 71.9)], COPD, seams=-1)
        copper([(4.85, 71.9), (5.03, 72.8), (5.1, 73.6), (5.02, 75.0), (4.64, 76.4), (3.98, 77.6), (3.6, 78.25)], COP, seams=2); copper([(3.6, 78.25), (3.76, 78.4), (3.72, 78.55), (3.44, 78.7), (3.44, 79.4), (3.62, 79.55), (3.6, 80.05)], COPD, seams=-1)
        gallery(3.32, 80.1, 83.4, 1.3, COPL, 0xb86a40, 0.27, 0.95)
        copper([(3.35, 83.4), (3.6, 83.55), (3.5, 84.2), (3.98, 84.6), (4.0, 84.75), (3.6, 85.5), (3.42, 86.1)], COPD, seams=-1); copper([(3.42, 86.1), (3.55, 87.2), (3.56, 88.4), (3.36, 89.6), (2.97, 90.5), (2.42, 91.3)], COP, seams=1)
        copper([(2.42, 91.3), (2.55, 91.45), (2.52, 92.8), (2.3, 93.05), (2.05, 93.1)], COPD, seams=-1)
        for i in range(8):                                                       # (the lantern: posts, dark between them)
            a, b = V[i], V[i + 1]; (x, z), (x1, z1) = P(a, 2.05), P(b, 2.05); g = (a + b) / 2; t.face('concrete', [(*P(a, 1.75), 93.1), (*P(b, 1.75), 93.1), (*P(b, 1.75), 96.6), (*P(a, 1.75), 96.6)], 0x5a3b35, (math.cos(g), math.sin(g), 0)); T = t.turn((x, z), math.degrees(a)); T.box('concrete', -0.3, 0.16, -0.16, 0.16, 93.1, 96.6, COPL, 'bt')
            F = t.front((x1, z1), (x, z), 96.65, 95.75, COP, part='concrete', proud=0.05, foot=1.0); F.cut(F.L / 2, F.L - 0.4, 95.74, 96.4, 'seg', 0.35, 0.2); F.done(ends='', cap=False); t.bar('concrete', (x, z, 94.0), (x1, z1, 94.0), 0.07, 0.07, COPD, 'az')
        copper([(2.05, 96.6), (2.72, 96.8), (2.75, 97.0), (2.15, 97.5), (2.0, 98.1)], COPD, seams=-1); copper([(2.0, 98.1), (2.4, 98.6), (2.53, 99.1), (2.35, 99.8), (1.84, 100.4), (1.72, 100.8)], COP, seams=1)
        copper([(1.72, 100.8), (1.62, 101.4), (0.95, 110.0), (0.3, 118.0), (0.1, 121.0)], COPL, seams=0, bright=1.04)
    for d in (0, 90, 180, 270): clock(d, 6.45, 58.55, 1.75, 0.12)
    for d in (45, 135, 225, 315): a = math.radians(d); T = t.turn((6.2 * math.cos(a), 6.2 * math.sin(a)), d - 90); T.box('concrete', -0.62, 0.62, -0.8, 0.42, 57.9, 59.3, COPD, 'b'); T.box('concrete', -0.75, 0.75, -0.8, 0.55, 59.3, 59.42, COPL, ''); T.box('glass', -0.42, 0.42, 0.42, 0.45, 58.1, 59.1, 0x37414a, 'b')
    t.lathe('paint', 0, 0, [(0.1, 120.9), (0.2, 121.2), (0.1, 121.5), (0.08, 122.8), (0.3, 122.95), (0.52, 123.2), (0.6, 123.5), (0.52, 123.8), (0.28, 124.05), (0.07, 124.15), (0.06, 127.4)], GOLD, 12)
    cutout((0, 0), 40, [(x, 127.3 + y * 0.95) for x, y in COCK], 0.16, GOLD)


def kiosk():
    """The cream summer house of plaster against the choir, green below, two arched windows a side under a bell of copper."""
    P = [(71.75, 2.1), (69.3, 8.9), (75.5, 11.4), (78.0, 4.5)]; c, gr = 0xf0e3c4, 0x6f8f7c; gy = min(ground(*p) for p in P); y1 = 10.7
    for i in (1, 2, 3):
        F = wall(P[i], P[(i + 1) % 4], y1, FOOT, c, 'plaster'); F.plinth(1.05, gr, 0.06, 'plaster'); L = F.L
        for x in (L * 0.28, L * 0.72):
            if i == 3 and x > L / 2: F.door(x, 1.3, F.yg(x) + 0.1, 8.9, None, col=gr, leaves=1, depth=0.2, case=0.14, cc=dim(gr, 0.85), sc=0xb9b3a8, steps=1); continue
            F.win(x, 1.55, 7.75, 9.95, (3, 4), 'seg', 0.45, frame=gr, fw=0.09, mull=0.1, depth=0.2, case=0.16, cc=dim(gr, 0.8), cp=0.06, sill=dim(gr, 0.9), lit=x < L / 2 and i == 2)
        F.done(ends='')
    t.mould(P, [(0, y1 - 0.4), (0.1, y1 - 0.36), (0.14, y1 - 0.2), (0.4, y1 - 0.1), (0.46, y1 + 0.1), (0, y1 + 0.16)], dim(c, 0.98), True); m = (sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4); L = [(1.1, y1 + 0.12), (0.9, y1 + 0.75), (0.78, y1 + 1.5), (0.58, y1 + 2.2), (0.3, y1 + 2.65), (0.05, y1 + 2.95), (0.03, y1 + 3.3)]
    for a, b in zip(P, P[1:] + P[:1]):
        G = [[(m[0] + (p[0] - m[0]) * r, m[1] + (p[1] - m[1]) * r, y) for r, y in L] for p in (a, b)]; skin(t, 'concrete', G, COP, ((a[0] + b[0]) / 2 - m[0], (a[1] + b[1]) / 2 - m[1], 1.0))
    t.lathe('paint', *m, [(0.04, y1 + 3.2), (0.14, y1 + 3.4), (0.14, y1 + 3.5), (0.02, y1 + 3.7)], GOLD, 8)


def around():
    """The square: stone posts with chains before the front, the lamps, the low fieldstone walls of the old foundations, the four musicians of Bremen."""
    X = [(607.0, 440.3), (607.2, 442.7), (607.5, 445.0), (607.8, 447.5), (608.0, 449.9), (608.2, 452.4), (608.7, 457.9), (608.9, 460.4), (609.1, 462.6), (609.4, 465.1), (609.6, 467.5), (609.8, 470.1), (610.4, 472.6)]
    W_.bollards(X, chain=[(i, i + 1) for i in range(len(X) - 1) if i != 5]); S.clear((606.2, 439.4), (609.4, 439.4), (612.2, 473.6), (609.2, 473.6)); W_.lamp(609.5, 452.6, 0, 3.5); W_.lamp(609.9, 457.6, 0, 3.5)
    for x, z in ((634.0, 427.0), (661.5, 421.0), (699.8, 440.2)): W_.lamp(x, z, 5, 4.6)
    for x, z, d in ((639.6, 416.4, 170), (634.9, 417.6, 170), (665.6, 419.7, 120), (673.6, 420.4, 30)): W_.bench(x, z, d)
    for P in ([(701.2, 441.2), (707.2, 444.4), (711.2, 448.9), (712.0, 448.3), (716.2, 453.8)], [(690.6, 438.0), (694.7, 431.3), (682.3, 424.3), (681.4, 426.0)], [(677.2, 423.6), (678.3, 421.7), (666.6, 415.0), (663.0, 422.2)]):
        granite_wall(S, k, P, [M.ground(*p) + 0.75 for p in P], 0xa08f86, part='rubble', t=0.6, coping=0.2, over=0.02, inner=min(M.ground(*p) for p in P), cc=0xab9c92)
    x, z = 677.4, 427.8; u, v = S.uv((x, z)); y = M.ground(x, z); T = type(t)(k, (u, v), math.radians(65)); c, gl = 0x8a6a44, 0xc99f55          # (their noses are worn to gold)
    T.box('stone', -0.75, 0.75, -0.5, 0.5, y - 0.2, y + 0.35, 0xa49c94); S.post(x, z, 0.8, y + 2.6)
    for sgn in (-0.42, 0.42): T.box('paint', sgn - 0.09, sgn + 0.09, -0.3, -0.2, y + 0.35, y + 2.5, dim(c, 0.8))
    def beast(y0, r, nose, ears, col):
        T.lathe('paint', 0, 0.0, [(r * 0.55, y0), (r, y0 + r * 0.6), (r * 0.95, y0 + r * 1.3), (r * 0.5, y0 + r * 1.8), (0.02, y0 + r * 1.95)], col, 9); T.k.tube('paint', [(*T.P(0, 0.05), y0 + r * 1.1), (*T.P(0, r + nose * 0.6), y0 + r * 0.95), (*T.P(0, r + nose), y0 + r * 0.8)], r * 0.42, col, 7); T.box('paint', -r * 0.36, r * 0.36, r + nose - 0.05, r + nose + 0.05, y0 + r * 0.45, y0 + r * 1.12, gl, '')
        for e in (-1, 1): T.bar('paint', (e * r * 0.55, -0.02, y0 + r * 1.5), (e * r * 0.75, -0.06, y0 + r * 1.6 + ears), r * 0.3, r * 0.16, col)
    beast(y + 0.4, 0.34, 0.42, 0.42, c); beast(y + 1.05, 0.27, 0.28, 0.12, dim(c, 1.08)); beast(y + 1.58, 0.21, 0.14, 0.12, c)
    TT = T.turn((0, 0), 90); [TT.box('paint', a, b, -0.05, 0.05, y + 1.98 + lo, y + 1.98 + hi, dim(c, 1.05), '') for a, b, lo, hi in ((-0.2, 0.16, 0.1, 0.34), (0.08, 0.2, 0.3, 0.56), (-0.36, -0.16, 0.2, 0.5))]; TT.box('paint', 0.18, 0.32, -0.03, 0.03, y + 2.44, y + 2.5, gl, '')


kiosk(); around()
west(); portal(0.0, 4.35, 2.6, 11.55, (1.95, 3.7), 8.1, (12.35, 13.35), False)
for v in (-10.25, 10.1): portal(v, 3.7, 2.1, 11.1, (1.62, 3.05), 7.95, (11.85, 12.65), True)
tower()
if __name__ == '__main__':
    for ring_uv in ([(-6.6, -25.2), (63.0, -25.2), (63.0, 19.0), (-6.6, 19.0)], [(71.6, 1.9), (69.1, 9.0), (75.5, 11.6), (78.2, 4.4)]): gone(S, M, [(t.P(*p)[0] + S.o[0], t.P(*p)[1] + S.o[1]) for p in ring_uv])       # (the map's own church and kiosk: a car goes on meeting their walls)
    print('main', len(k.f), 'fine', len(f.f), 'faces', flush=True)
    k.shade(1.8, 24, 0.7, others=[f]); f.shade(0.7, 12, 0.6, others=[k])
    S.save(dict(main=k, fine=f))
