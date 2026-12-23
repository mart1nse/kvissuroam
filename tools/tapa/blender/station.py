"""Tapa's railway station and what stands round it, made in Blender (23 Dec 2026, from the street pictures Martin sent: the station of
two storeys and long low wings, the water tower with its white pump house, the platforms' curved lamps and roofs, the steam locomotive
L-1361 on its piece of track). The same tools and rules as houses.py beside it.

    /path/to/python-with-bpy tools/tapa/blender/station.py [jaam] [veetorn] [perroon] [vedur]
"""
import math
import sys

import numpy as np

from houses import M, PVC, chimney, dim, gable, grey_roof, hips, mid, mixed, place, ribs, sheetroof, tops, walls  # noqa: F401
from parts import Kit

OCHRE, DARK, STONE, PLANK = 0xbf8450, 0x7d4a3a, 0xc4b092, 0x4f2f2b


def ring(f, s, y, r0, r1, ry, col, p=0.05, part='brick', n=9, key=None):
    """A flat arch of bricks over an opening: half an ellipse r0 to r1 wide (its height ry times its width), a keystone in it."""
    P = lambda r, t: (s - r * math.cos(t), p, y + r * ry * math.sin(t))
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n
        f.quad(part, [P(r0, a), P(r0, b), P(r1, b), P(r1, a)], dim(col, 1.0 if i % 2 else 0.93), (*f.n, 0))
        q = [P(r1, a), P(r1, b)]; f.quad(part, [q[0], q[1], (q[1][0], 0, q[1][2]), (q[0][0], 0, q[0][2])], dim(col, 0.9), (-math.cos((a + b) / 2) * f.d[0], -math.cos((a + b) / 2) * f.d[1], 1))
        q = [P(r0, a), P(r0, b)]; f.quad(part, [q[0], q[1], (q[1][0], 0, q[1][2]), (q[0][0], 0, q[0][2])], dim(col, 0.7), (math.cos((a + b) / 2) * f.d[0], math.cos((a + b) / 2) * f.d[1], -1))
    if key is not None: f.box('ashlar', s - 0.09, s + 0.09, 0, p + 0.05, y + r0 * ry - 0.03, y + r1 * ry + 0.07, key, '')


def boards(f, s, w, y0, y1, head=None, rise=0.0, col=PLANK, depth=0.12, leaves=1):
    """An opening nailed shut with upright boards."""
    return f.door(s, w, y0, y1, head, rise, col=mixed(col, f.rnd.choice((0x6a3a32, 0x3f2a2a)), f.rnd.uniform(0, 0.45)), leaves=leaves, kind='plank', depth=depth)


# ------------------------------------------------------------------ the station: ochre brick with dark red pilasters and arches, all its openings
# boarded up; two storeys to the east, low wings under one arched hall
def jaam():
    B, X, Z = 5057, 15658.9, 2448.2; G = 50.6; EAVE, HIGH = 56.42, 58.12
    PL = place.Place('tapa-jaam', (X, Z), G); k = Kit(PL.y0, 61); ROWS = [G + h for h in (2.0, 3.25, 4.4, 5.6)]
    def front(a, b, top, seed, col=OCHRE, **o): return PL.front(k, a, b, top, col, cut=False, proud=0.03, seed=seed, lit=0, part='brick', **o)
    def frieze(f, y, s0=0.0, s1=None):
        s1 = f.L if s1 is None else s1; f.box('brick', s0, s1, 0, 0.05, y - 0.42, y - 0.02, DARK, ''); n = round((s1 - s0) / 0.55)
        for i in range(n): c = s0 + (s1 - s0) * (i + 0.5) / n; f.box('brick', c - 0.1, c + 0.1, 0.05, 0.13, y - 0.24, y - 0.04, dim(DARK, 0.9), 't')
    def foot(f): f.zone(f.y0, G + 0.86, 0x9a8172, 'rubble'); f.plinth(0.3, 0x857668, 0.05, 'rubble')
    def ledge(f, s0, s1): f.string(s0, s1, G + 0.86, STONE, 0.13, 0.1, 'ashlar')
    def ledges(f):                                                        # (the stone sill round the wall, not across the doors)
        a = 0.0
        for q in sorted((q for q in f.o if q['y0'] < G + 0.7), key=lambda q: q['s0']): ledge(f, a, q['s0'] - 0.05); a = q['s1'] + 0.05
        ledge(f, a, f.L)
    def two(f, s, door=False, blind=False):                               # (a bay of the two storeys)
        w = 1.16; [f.box('plaster', s + c0, s + c1, 0, 0.012, G + h0, G + h1, 0xd09a62, '') for c0, c1, h0, h1 in ((-0.86, -0.6, 4.3, 7.0), (0.6, 0.86, 4.3, 7.0), (-0.6, 0.6, 6.8, 7.0), (-0.6, 0.6, 4.3, 4.5))]; boards(f, s, w, G + 4.55, G + 6.78, col=0x46302f); f.sill(s - 0.68, s + 0.68, G + 4.55, STONE)
        y = f.yg(s) + 0.12 if door else G + 0.99
        if not blind: boards(f, s, w, y, G + 3.05, col=0x5b322c)
        if not door: f.sill(s - 0.68, s + 0.68, G + 0.99, STONE)
        ring(f, s, G + 3.12, 0.72, 1.02, 1.0, DARK, key=0x8c5a48); ring(f, s, G + 3.12, 0.63, 0.72, 1.0, STONE, 0.035, 'ashlar')
        for g in (-1, 1): f.box('ashlar', *sorted((s + g * 0.6, s + g * 1.05)), 0, 0.09, G + 3.0, G + 3.13, STONE, '')
    def one(f, s, w=1.5, door=False, top=4.4, sill=1.15):                 # (a bay of the wings)
        y = f.yg(s) + 0.1 if door else G + sill; boards(f, s, w, y, G + top, 'round', w / 2, col=0x5a312b if door else 0x4a2d2a, leaves=2 if door else 1, depth=0.16)
        yy = G + top - w / 2; ring(f, s, yy, w / 2, w / 2 + 0.09, 1.0, STONE, 0.05, 'ashlar'); ring(f, s, yy, w / 2 + 0.09, w / 2 + 0.4, 1.0, DARK, 0.075, key=0x8c5a48)
        for g in (-1, 1): f.box('ashlar', *sorted((s + g * w / 2, s + g * (w / 2 + 0.36))), 0, 0.1, yy - 0.11, yy + 0.02, STONE, ''); f.box('ashlar', *sorted((s + g * w / 2, s + g * (w / 2 + 0.09))), 0, 0.05, G + (0.2 if door else sill), yy - 0.11, STONE, '')
        if not door: f.sill(s - w / 2 - 0.06, s + w / 2 + 0.06, G + sill, STONE, 0.12, 0.09)
    def pillar(f, s0, s1, top): f.pilaster(s0, s1, G + 0.95, G + top, DARK, 0.09, 'brick', cap=False)
    # the two storeys: the tracks' side (north), the east end, the south
    f = front((15691.23, 2433.98), (15671.5, 2437.68), HIGH, 1); L = f.L; bays = [2.0 + 2.68 * i for i in range(7)]
    for i, s in enumerate(bays): two(f, s, i in (2, 4))
    for s0, s1 in ((-0.02, 0.85), (L - 0.85, L + 0.02), *[((bays[i] + bays[i + 1]) / 2 - 0.33, (bays[i] + bays[i + 1]) / 2 + 0.33) for i in range(1, 5)]): pillar(f, s0, s1, 7.1)
    frieze(f, HIGH); foot(f); ledges(f); f.done(ROWS); f.pipe(0.25, G + 0.1, HIGH - 0.05, 0x74463c, 0.06)
    f = front((15694.2, 2449.78), (15691.23, 2433.98), HIGH, 2, 0xc6886a); L = f.L
    for i, s in enumerate((5.55, 8.25, 10.95)): two(f, s, i == 0, i == 2)
    f.box('plaster', 12.6, 14.5, 0, 0.02, G + 5.75, G + 6.5, 0xd9c6a8, ''); frieze(f, HIGH); foot(f); ledges(f); f.done(ROWS); f.pipe(0.3, G + 0.1, HIGH - 0.05, 0x8a5548, 0.06); f.pipe(L - 0.3, G + 0.1, HIGH - 0.05, 0x8a5548, 0.06)
    for a, b, B_, seed in (((15687.6, 2450.98), (15694.2, 2449.78), (1.75, 4.6), 3), ((15681.1, 2451.05), (15687.55, 2449.82), (1.75, 4.6), 4), ((15674.4, 2453.5), (15681.35, 2452.2), (1.9, 4.75), 5)):
        f = front(a, b, HIGH, seed)
        for i, s in enumerate(B_): two(f, s, seed == 4 and i == 0)
        pillar(f, f.L / 2 - 0.3, f.L / 2 + 0.3, 7.1) if seed != 4 else None; frieze(f, HIGH); foot(f); ledges(f); f.done(ROWS)
    for a, b in (((15681.35, 2452.2), (15681.1, 2451.0)), ((15687.5, 2449.8), (15687.7, 2451.0))): f = front(a, b, HIGH, 6, DARK); f.done()
    f = front((15671.5, 2437.68), (15674.4, 2453.5), HIGH, 7, 0x9d4f42); f.done()      # (its red west wall over the low roofs)
    # the wing with six arches and the west wing with eight, both sides
    P = lambda t, s=0: mid(((15671.72, 2438.75), (15656.86, 2456.81))[s], ((15623.62, 2447.6), (15626.42, 2462.41))[s], t)
    N0, N1 = np.array((15671.72, 2438.75)), np.array((15623.62, 2447.6)); dn = (N1 - N0) / 48.91; n = lambda s: tuple(N0 + dn * s)
    S0, S1 = np.array((15626.42, 2462.41)), np.array((15674.4, 2453.55)); LS = float(np.hypot(*(S1 - S0))); ds = (S1 - S0) / LS; m = lambda s: tuple(S0 + ds * s)
    six, eight = (1.45, 4.15, 6.85, 10.05, 12.75, 15.45), (1.6, 4.35, 7.1, 9.85, 12.9, 15.65, 18.4, 21.3)
    for a, b, S, seed, D in ((n(0), n(16.9), six, 8, ()), (n(25.75), n(48.91), eight, 9, (1,)), (m(0), m(22.7), [22.9 - s for s in eight], 10, (3, 6)), (m(31.75), m(LS), [16.95 - s for s in six], 11, (2,))):
        f = front(a, b, EAVE, seed)
        for i, s in enumerate(S): one(f, s, 1.5, i in D)
        q = sorted(S)
        for u, v in zip(q, q[1:]):
            for g in ((-0.42, 0.42) if v - u > 2.9 else (0,)): c = (u + v) / 2 + g; f.box('brick', c - 0.2, c + 0.2, 0, 0.1, G + 0.98, G + 3.5, DARK, 'b'); f.box('ashlar', c - 0.25, c + 0.25, 0, 0.13, G + 3.5, G + 3.62, STONE, ''); f.box('brick', c - 0.2, c + 0.2, 0, 0.1, G + 3.62, G + 5.4, DARK, '')
        frieze(f, EAVE); foot(f); ledges(f); f.done()
    # the west end: three arches between two bays of banded brick, the station's name on its corner
    f = front((15623.6, 2447.7), (15626.45, 2462.5), EAVE, 12, 0xc0774c); L = f.L
    for s, d in ((4.75, 0), (7.5, 0), (10.25, 1)): one(f, s, 1.75, bool(d), 4.55, 1.2)
    for a, b in ((0.35, 2.95), (12.05, L - 0.3)):
        for i in range(4): f.box('plaster', a, b, 0, 0.03, G + 1.55 + 0.82 * i, G + 1.78 + 0.82 * i, 0xd2b894, '')
        for i in range(12): e = 0.42 if i % 2 else 0.24; f.box('ashlar', *((a, a + e) if a > 5 else (b - e, b)), 0, 0.06, G + 1.0 + 0.3 * i, G + 1.27 + 0.3 * i, 0xc9a884, '')
    f.box('plaster', 12.95, 14.75, 0, 0.03, G + 4.15, G + 4.85, 0xd6c8ab, ''); f.box('metal', 13.3, 14.55, 0.03, 0.06, G + 4.0, G + 4.42, 0xeee9da, ''); f.sign(13.92, G + 4.1, 'TAPA', 0.22, 0x2b2a2e, 0.006, 'plaster', 0.061)
    frieze(f, EAVE); foot(f); ledges(f); f.done()
    # the arched hall across the middle: a brick gable to each side, a vault of light sheet between them
    SP, RISE, W = 57.4, 2.55, 8.86
    for a, b, seed in ((n(16.9), n(25.75), 13), (m(22.7), m(31.75), 14)):
        L = math.dist(a, b); arc = [(L / 2 - L / 2 * math.cos(math.pi * i / 16), SP + RISE * math.sin(math.pi * i / 16)) for i in range(17)]
        f = front(a, b, [(0.0, SP), *arc[1:-1], (L, SP)], seed); c = L / 2
        q = f.cut(c, 5.5, G + 5.6, G + 7.6, 'round', 2.0, 0.2); f.pane(q, q['s0'], q['s1'], G + 5.6, G + 7.6, 0.2, 0x43302f, 'wood')
        for s in (-0.95, 0.95): f.box('ashlar', c + s - 0.1, c + s + 0.1, -0.2, 0.03, G + 5.6, G + 7.52, STONE, '')
        f.box('ashlar', c - 2.95, c + 2.95, 0, 0.12, G + 5.42, G + 5.6, STONE, ''); ring(f, c, G + 5.6, 2.75, 2.88, 2.0 / 2.75, STONE, 0.05, 'ashlar', 14); ring(f, c, G + 5.6, 2.88, 3.5, 2.0 / 2.75, DARK, 0.08, n=17)
        one(f, c - 2.2, 1.45, True, 4.4); one(f, c, 1.45, False, 4.4, 1.0); one(f, c + 2.2, 1.45, True, 4.4)
        for s0, s1 in ((-0.05, 1.05), (L - 1.05, L + 0.05)): f.box('brick', s0, s1, 0, 0.32, f.y0, SP - 0.12, 0x9b7f6d, 'b'); f.box('ashlar', s0 - 0.12, s1 + 0.12, 0, 0.42, SP - 0.12, SP + 0.1, STONE, '')
        f.box('metal', c - 0.42, c + 0.42, 0, 0.04, G + 5.05, G + 5.3, 0xe9e6da, ''); f.sign(c, G + 5.11, 'TAPA', 0.13, 0x2b2a2e, 0.006, 'plaster', 0.041)
        A = arc
        for (s0, y0), (s1, y1) in zip(A, A[1:]): f.slope('brick', s0, y0 - 0.34, s1, y1 - 0.34, 0.36, 0.14, dim(DARK, 1.02), -0.25); f.slope('metal', s0, y0 + 0.02, s1, y1 + 0.02, 0.05, 0.24, 0x9aa0a2, -0.3)
        foot(f); ledges(f); f.done()
        u = f.P(c, -0.05, 0); k.lathe('ashlar', u[0], u[1], [(0.3, SP + RISE), (0.3, SP + RISE + 0.18), (0.14, SP + RISE + 0.24)], 0xa79a8c, 8); k.lathe('ashlar', u[0], u[1], [(0.05, SP + RISE + 0.2)] + [(0.33 * math.sin(math.pi * i / 8), SP + RISE + 0.52 - 0.33 * math.cos(math.pi * i / 8)) for i in range(1, 8)] + [(0.02, SP + RISE + 0.85)], 0xa79a8c, 10)
    a0, a1, b0, b1 = (np.array(PL.uv(p)) for p in (n(16.9), n(25.75), m(31.75), m(22.7))); SH = 0xbcc6cb; NV = 14
    for i in range(NV):
        t0, t1 = (0.5 - 0.5 * math.cos(math.pi * j / NV) for j in (i, i + 1)); h0, h1 = (SP - 0.05 + RISE * math.sin(math.pi * j / NV) for j in (i, i + 1)); t = math.pi * (i + 0.5) / NV; o = (a1 - a0) / np.hypot(*(a1 - a0)) * -math.cos(t)
        q = [a0 + (a1 - a0) * t0, a0 + (a1 - a0) * t1, b0 + (b1 - b0) * t1, b0 + (b1 - b0) * t0]; k.face('metal', [(*q[0], h0), (*q[1], h1), (*q[2], h1), (*q[3], h0)], SH, (*o, math.sin(t)), lit=True)
        for j in range(1, 26):
            e = j / 26; p, r = q[0] + (q[3] - q[0]) * e, q[1] + (q[2] - q[1]) * e; d = (q[3] - q[0]) / np.hypot(*(q[3] - q[0])) * 0.03; k.face('metal', [(*(p - d), h0 + 0.035), (*(p + d), h0 + 0.035), (*(r + d), h1 + 0.035), (*(r - d), h1 + 0.035)], dim(SH, 1.12), (*o, math.sin(t)))
    for s, t in ((a0, b0), (a1, b1)): o = s - (a0 + a1) / 2; k.face('metal', [(*s, EAVE), (*t, EAVE), (*t, SP), (*s, SP)], dim(SH, 0.9), (*o, 0))
    # the roofs: moss on the old sheets, new light ones on the east wing
    PL.house(B, X, Z, OCHRE, hide=True)
    grey_roof(k, PL, [(15674.4, 2453.5), (15671.5, 2437.7), (15691.23, 2434.0), (15694.2, 2449.8)], ((15677.0, 2444.3, 60.05), (15686.2, 2442.45, 60.05)), HIGH, 0x776a52, over=0.55, soffit=0x8a4f42, gut=0x6e3f36)
    e0, e1 = mid(n(0), m(LS)), mid(n(16.9 + 2.5), m(29.2)); sh = np.array((0.1, -0.02))
    sheetroof(k, PL, [tuple(np.array(m(LS)) + sh), tuple(np.array(n(0)) + sh), n(18.9), m(29.7)], ((e0[0] + sh[0], e0[1] + sh[1], 59.32), (*mid(n(18.9), m(29.7)), 59.32)), EAVE, SH, over=0.4, pitch=0.55, soffit=0x8a4f42, gut=0x9aa0a2)
    r0, r1 = (*PL.uv(np.array(e0) + sh), 59.46), (*PL.uv((15675.4, 2444.75)), 59.46)          # (its ridge runs on into the higher roof)
    for g in (n(0), m(LS)): t = 0.42; q = mid(e0, g, t); k.face('metal', [(*PL.uv(q), 59.46 - 2.9 * t), r0, r1], SH, (g[0] - e0[0], g[1] - e0[1], 9), lit=True)
    w0 = mid(n(24.0), m(24.5)); grey_roof(k, PL, [m(24.5), n(24.0), n(48.91), m(0)], ((*w0, 59.7), (15632.0, 2453.45, 59.7)), EAVE, 0x8f8579, over=0.5, soffit=0x8a4f42, gut=0x6e3f36)
    for x, z, y0, y1, a, b in ((15634.6, 2451.9, 59.3, 61.7, 1.7, 0.7), (15640.6, 2449.3, 58.4, 60.6, 0.9, 0.6), (15682.2, 2445.6, 59.3, 61.2, 1.0, 0.6)):
        chimney(k, PL, x, z, y0, y1, a, b, 0xb99a77, cap=0xa8947a, turn=(0.983, -0.181))
        if a > 1.5:                                                      # (the big one has a little roof on arches)
            u, v = PL.uv((x, z)); t, o = (0.983, -0.181), (0.181, 0.983); Q = lambda p, q, y: (u + t[0] * p + o[0] * q, v + t[1] * p + o[1] * q, y)
            for i in range(5):
                for g in (-0.3, 0.3): c = -0.76 + 0.38 * i; k.bar('brick', Q(c, g, y1), Q(c, g, y1 + 0.34), 0.13, 0.1, 0xb99a77, 'az')
            for g in (-1, 1): k.face('concrete', [Q(-0.95, 0.5 * g, y1 + 0.32), Q(0.95, 0.5 * g, y1 + 0.32), Q(0.95, 0, y1 + 0.62), Q(-0.95, 0, y1 + 0.62)], 0xa08b72, (o[0] * g, o[1] * g, 1.5)); k.face('concrete', [Q(-0.95, 0.5 * g, y1 + 0.32), Q(0.95, 0.5 * g, y1 + 0.32), Q(0.95, 0, y1 + 0.32), Q(-0.95, 0, y1 + 0.32)], 0x7a6a58, (0, 0, -1)); k.face('concrete', [Q(0.95 * g, -0.5, y1 + 0.32), Q(0.95 * g, 0.5, y1 + 0.32), Q(0.95 * g, 0, y1 + 0.62)], 0xa08b72, (t[0] * g, t[1] * g, 0))
    p = PL.uv((15680.0, 2443.8)); k.tube('metal', [(*p, 59.9), (*p, 64.6)], 0.035, 0x4a4a50, 5)
    k.shade(1.3, 24, 0.8); PL.save({'maja': k})


# ------------------------------------------------------------------ the water tower: two eight-sided drums grown into one, wider on top over a ring of
# concrete; and the white pump house against it
def veetorn():
    B, X, Z = 5029, 15763.0, 2431.4; G = 50.55; PL = place.Place('tapa-veetorn', (X, Z), G); k = Kit(PL.y0, 62); BR, PALE = 0xb8705a, 0xcf9c7a
    O = [(15755.5, 2424.05), (15753.15, 2422.4), (15749.15, 2423.1), (15747.48, 2425.24), (15748.26, 2429.7), (15751.16, 2431.2), (15751.65, 2434.0), (15749.8, 2436.75), (15750.58, 2441.02), (15752.75, 2442.3), (15756.9, 2441.55), (15758.1, 2439.9), (15757.35, 2435.6), (15755.55, 2434.4), (15755.15, 2430.6), (15756.35, 2428.6)]
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    HEAD = orient(Polygon(O), 1.0); shaft = HEAD.buffer(-0.55, join_style=2); base = HEAD.buffer(0.28, join_style=2)
    R1, R2, TOP, SK = G + 11.95, G + 12.95, 69.42, G + 3.95
    def edges(P): c = list(orient(P, -1.0).exterior.coords)[:-1]; return [(c[i], c[(i + 1) % len(c)]) for i in range(len(c))]
    def pane(f, s, y, h, w=0.85): f.win(s, w, y, y + h, panes=(2, 3 if h > 1.3 else 2), frame=0x2f4a3f, fw=0.05, bar=0.035, mull=0.045, sill=0xa99f92, depth=0.2, curtain=False, lit=False, tone=0x33424a)
    def blind(f, s, y, h, w=0.8): q = f.cut(s, w, y, y + h, None, 0, 0.12); f.pane(q, q['s0'], q['s1'], y, y + h, 0.12, dim(f.col, 0.92), 'brick')
    out = lambda a, b: (-(b[1] - a[1]), b[0] - a[0])
    for i, (a, b) in enumerate(edges(base)):                              # the foot, a sloping skirt of light sheet over it
        n = out(a, b); f = PL.front(k, a, b, SK - 0.55, BR, cut=False, proud=0.0, seed=20 + i, part='brick')
        if f.L > 2.3 and PL.uv(mid(a, b))[0] < -4.5: pane(f, f.L / 2, G + 1.0, 1.35)
        f.box('plaster', -0.05, f.L + 0.05, 0, 0.12, SK - 0.75, SK - 0.55, 0xe2dfd8, ''); f.plinth(0.7, 0xcfccc6, 0.05, 'concrete'); f.done()
    A, C = (list(orient(p, -1.0).exterior.coords)[:-1] for p in (base.buffer(0.2, join_style=2), shaft)); j0 = min(range(len(C)), key=lambda j: math.dist(C[j], A[0])); C = C[j0:] + C[:j0]
    for i in range(len(A)): j = (i + 1) % len(A); n = out(A[i], A[j]); k.face('metal', [(*PL.uv(A[i]), SK - 0.55), (*PL.uv(A[j]), SK - 0.55), (*PL.uv(C[j]), SK + 0.25), (*PL.uv(C[i]), SK + 0.25)], 0xc3c9cb, (*n, 2.5))
    big = lambda f: f.L > 2.4
    for i, (a, b) in enumerate(edges(shaft)):                             # the shaft
        f = PL.front(k, a, b, R1 + 0.2, BR, cut=False, proud=0.0, seed=40 + i, part='brick', foot=1.0); n = f.n
        f.zone(G + 9.2, R1 + 0.2, mixed(BR, PALE, 0.35), 'brick')
        if big(f) and abs(n[1]) > 0.8 or f.L > 3.2 and n[0] < -0.8:
            for y in (4.75, 7.05, 9.45): pane(f, f.L / 2, G + y, 1.45)
        elif f.L > 1.7 and abs(n[1]) > 0.3 and n[0] != 0:
            for y, h in ((5.4, 1.7), (7.7, 1.1), (9.7, 0.7)): blind(f, f.L / 2, G + y, h)
        f.done()
    H, S = (list(orient(p, -1.0).exterior.coords)[:-1] for p in (HEAD, shaft)); j0 = min(range(len(S)), key=lambda j: math.dist(S[j], H[0])); S = S[j0:] + S[:j0]
    for i in range(len(H)):                                               # the ring that carries the head
        j = (i + 1) % len(H); n = out(H[i], H[j]); u = [PL.uv(p) for p in (S[i], S[j], H[j], H[i])]
        k.face('concrete', [(*u[0], R1), (*u[1], R1), (*u[2], R2 - 0.3), (*u[3], R2 - 0.3)], 0xa79e92, (*n, -1.2))
        f = PL.front(k, H[i], H[j], R2, 0xb3aa9d, cut=False, proud=0.06, seed=60, part='concrete', foot=1.0); f.y0 = R2 - 0.32; f.done()
    for i, (a, b) in enumerate(edges(HEAD)):                              # the head
        f = PL.front(k, a, b, TOP, PALE, cut=False, proud=0.0, seed=70 + i, part='brick', foot=1.0); f.y0 = R2 - 0.05; n = f.n; f.zone(f.y0, G + 14.6, mixed(BR, PALE, 0.3), 'brick')
        if big(f) and abs(n[1]) > 0.8 or f.L > 3.2 and n[0] < -0.8: pane(f, f.L / 2, G + 13.35, 1.45); pane(f, f.L / 2, G + 16.35, 1.25)
        elif f.L > 3 and n[0] > 0.8: pane(f, f.L / 2, G + 15.2, 1.9, 0.7)
        elif f.L > 2.0 and abs(n[1]) > 0.4: blind(f, f.L / 2, G + 14.2, 3.2, 0.9)
        f.box('brick', -0.02, f.L + 0.02, 0, 0.1, TOP - 0.36, TOP - 0.05, dim(PALE, 0.95), ''); f.box('metal', -0.06, f.L + 0.06, 0, 0.22, TOP - 0.05, TOP + 0.05, 0x7f868b, ''); f.done()
    RA, RB = np.array((15752.0, 2427.0)), np.array((15754.0, 2438.0)); ax = RB - RA; E = list(orient(HEAD.buffer(0.22, join_style=2), -1.0).exterior.coords)[:-1]
    up = lambda p: RA + ax * min(1, max(0, float((np.array(p) - RA) @ ax / (ax @ ax))))
    for i in range(len(E)):
        p, q = E[i], E[(i + 1) % len(E)]; u, v = up(p), up(q); P = [(*PL.uv(p), TOP + 0.05), (*PL.uv(q), TOP + 0.05), (*PL.uv(v), 71.0)] + ([(*PL.uv(u), 71.0)] if math.dist(u, v) > 0.05 else []); k.face('metal', P, dim(0x9aa3a8, 1.0 + 0.05 * (i % 2)), (*out(p, q), 4), lit=True)
    # the pump house: white, grey flat pillars, five dark arched windows a side; its east end in brick steps round a white field
    NE, SE, SW, NW = (15776.0, 2420.4), (15778.5, 2434.72), (15757.6, 2438.42), (15755.5, 2424.05); EAVE, RIDGE = 56.42, 60.0; WH, GR = 0xf0efec, 0xc9cacb
    for a, b, e, seed in ((NE, NW, 0, 81), (SW, SE, 1, 82)):
        f = PL.front(k, a, b, EAVE, WH, cut=False, proud=0.02, seed=seed); L = f.L; at = (lambda s: L - s) if e else (lambda s: s)
        for i in range(5): s = at(3.0 + 3.93 * i); f.door(s, 1.3, G + 1.0, G + 4.35, 'seg', 0.22, col=0x2e2a2d, leaves=2, kind='plank', depth=0.2); f.box('plaster', s - 1.45, s + 1.45, 0, 0.03, G + 5.1, G + 5.24, GR, '')
        for i in range(6): s = at(1.25 + 3.93 * i); f.box('plaster', s - 0.28, s + 0.28, 0, 0.09, G + 0.8, G + 5.25, GR, '') if 0 < s < L else None
        f.box('plaster', 0, L, 0, 0.1, G + 5.25, EAVE - 0.05, WH, ''); f.box('brick', *sorted((at(-0.03), at(0.98))), 0, 0.14, f.y0, EAVE, BR, 'b'); f.plinth(0.8, 0xe4e3df, 0.12, 'concrete'); f.done()
        for i in (1, 3, 5): s = at(1.25 + 3.93 * i); f.pipe(min(L - 0.3, s), G + 0.1, EAVE - 0.05, 0xb9bfc2, 0.055)
    L = math.dist(SE, NE); f = PL.front(k, SE, NE, [(0.0, EAVE + 0.95), (0.95, EAVE + 0.95), (L / 2 - 0.45, RIDGE + 0.75), (L / 2 + 0.45, RIDGE + 0.75), (L - 0.95, EAVE + 0.95), (L, EAVE + 0.95)], BR, cut=False, proud=0.02, seed=83, part='brick')
    f.zone(f.y0, G + 5.1, WH, 'plaster', 1.35, L - 1.35); step = 0.0
    for i in range(6): a = 1.35 + 0.8 * i; b = L - a; y = G + 5.1 + 0.52 * i; f.zone(y, y + 0.52, WH, 'plaster', a, b); f.box('brick', a - 0.42, a, 0, 0.1, y - 0.1, y + 0.42, dim(BR, 0.95), ''); f.box('brick', b, b + 0.42, 0, 0.1, y - 0.1, y + 0.42, dim(BR, 0.95), '')
    for s in (L / 2 - 2.05, L / 2 + 2.05): ring(f, s, G + 4.3, 1.45, 1.6, 0.35, 0xe3e1dc, 0.05, 'plaster', 9); [f.box('plaster', s + g * 1.52 - 0.08, s + g * 1.52 + 0.08, 0, 0.05, f.y0, G + 4.3, 0xe3e1dc, 'b') for g in (-1, 1)]
    f.door(L / 2 - 2.05, 1.1, f.yg(4) + 0.12, G + 2.35, col=0x4a4b50, leaves=1, kind='plank', depth=0.16); f.door(L / 2 + 2.05, 1.1, f.yg(9) + 0.12, G + 2.35, col=0x4a4b50, leaves=1, kind='plank', depth=0.16)
    for s, y, h in ((L / 2 - 0.42, 6.9, 1.35), (L / 2 + 0.42, 6.9, 1.35)): blind(f, s, G + y, h, 0.3)
    f.copings(0xaab0b3, 0.09, 0.16, -0.4, 'metal'); f.box('metal', L / 2 - 0.62, L / 2 + 0.62, -0.42, 0.2, RIDGE + 0.8, RIDGE + 0.95, 0x9aa1a5, ''); f.done()
    PL.house(B, X, Z, BR, hide=True); sheetroof(k, PL, [NE, SE, SW, NW], ((*mid(NE, SE), RIDGE), (*mid(SW, NW), RIDGE)), EAVE, 0xc2c9cc, over=0.3, pitch=0.6, gut=0xb9bfc2, soffit=0xe4e3df)
    k.shade(1.3, 24, 0.75); PL.save({'maja': k})


ALL = ('jaam', 'veetorn')
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL: globals()[name]()
