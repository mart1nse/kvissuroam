"""Tapa's railway station and what stands round it, made in Blender (23 Dec 2026, from the street pictures Martin sent: the station of
two storeys and long low wings, the water tower with its white pump house, the platforms' curved lamps and roofs, the steam locomotive
L-1361 on its piece of track). The same tools and rules as houses.py beside it.

    /path/to/python-with-bpy tools/tapa/blender/station.py [jaam] [veetorn] [perroon] [vedur]
"""
import math
import sys

import numpy as np

from houses import M, PVC, chimney, dim, gable, grey_roof, hips, mid, mixed, place, ribs, sheetroof, tops, walls  # noqa: F401
import parts
from parts import PAINT, Kit, soft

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

# ------------------------------------------------------------------ a thing made in its own frame (u along it, v to its right side, y over its foot)
# and set down turned
def lay(k, e, at, d, y=0.0):
    """Kit e's faces into k: its u along d (x, z), its nought at the point `at` (k's u, v) and the height y."""
    c, s = d; R = lambda p, o=0.0: (p[0] * c - p[2] * s, p[1] + o, p[0] * s + p[2] * c)
    for f in e.f:
        p = [R(q, y - k.y0 + e.y0) for q in f.p]; f.p = [(a + at[0], b, g + at[1]) for a, b, g in p]; f.n = R(f.n)
        if f.smooth: f.smooth = [R(q) for q in f.smooth]
        k.f.append(f)


def cut(e, part, levels, w0, w1, col, ends=False):
    """A board cut to a shape and w0 to w1 thick: levels [(y, from u, to u)...] from its foot up."""
    for (y0, a0, b0), (y1, a1, b1) in zip(levels, levels[1:]):
        for w, o in ((w0, -1), (w1, 1)): e.face(part, [(a0, w, y0), (b0, w, y0), (b1, w, y1), (a1, w, y1)], col, (0, o, 0))
        e.face(part, [(a0, w0, y0), (a0, w1, y0), (a1, w1, y1), (a1, w0, y1)], dim(col, 0.92), (y0 - y1, 0, a1 - a0)); e.face(part, [(b0, w0, y0), (b0, w1, y0), (b1, w1, y1), (b1, w0, y1)], dim(col, 0.92), (y1 - y0, 0, b0 - b1))
    if ends:
        for (y, a, b), o in ((levels[0], -1), (levels[-1], 1)): e.face(part, [(a, w0, y), (b, w0, y), (b, w1, y), (a, w1, y)], col, (0, 0, o))


def text(e, s, u, v, y, h, col, across=False, flip=1, part='plaster'):
    """Flat letters, h high, their middle at (u, v), their foot at y, on a face that looks along v (or along u: across), towards flip."""
    import bpy
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = h / 0.72; cu.align_x = 'CENTER'; cu.resolution_u = 2
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); vs = [(q.co.x, q.co.y) for q in me.vertices]
    P = (lambda a, b: (u, v - a * flip, y + b)) if across else (lambda a, b: (u + a * flip, v, y + b)); o = (flip, 0, 0) if across else (0, flip, 0)
    for poly in me.polygons:
        V = [vs[i] for i in poly.vertices]
        for i in range(1, len(V) - 1): e.face(part, [P(*V[0]), P(*V[i]), P(*V[i + 1])], col, o, lit=True)
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)


def disc(e, part, u, v, y, r, col, o, n=12, r0=0.0, dy=0.0):
    """A round plate looking along v (o = -1 or 1), or a ring of it from r0; o a (u, v) way for any other."""
    way = (0, o) if not isinstance(o, tuple) else o; t = (way[1], -way[0])
    P = lambda q, a: (u + t[0] * q * math.cos(a), v + t[1] * q * math.cos(a), y + q * math.sin(a))
    for i in range(n if r0 else n // 2):
        a, b = (2 * math.pi * j / n for j in (i, i + 1))
        if r0: e.face(part, [P(r0, a), P(r, a), P(r, b), P(r0, b)], col, (*way, 0))
        else: a, b, c, d = (P(r, 2 * math.pi * j / n) for j in ((i, i + 1, n - i - 1, n - i) if i else (0, 1, n - 1, n - 1))); e.face(part, [a, b, c] if i == 0 else [a, b, c, d], col, (*way, 0))


def drum(e, part, u0, u1, v, y, r, col, n=16, r1=None, caps='', a0=0.0, a1=2 * math.pi):
    """A round body lying along u, smooth; caps: 'a' its first end shut, 'z' its last."""
    r1 = r if r1 is None else r1
    for i in range(n):
        q = [a0 + (a1 - a0) * j / n for j in (i, i + 1)]; N = [(0.0, math.cos(a), math.sin(a)) for a in q]
        e._smooth(part, [(u0, v + r * N[0][1], y + r * N[0][2]), (u1, v + r1 * N[0][1], y + r1 * N[0][2]), (u1, v + r1 * N[1][1], y + r1 * N[1][2]), (u0, v + r * N[1][1], y + r * N[1][2])], [N[0], N[0], N[1], N[1]], [(1.0, 1.0, 1.0) if col == PAINT else soft(col)] * 4)
    if 'a' in caps: disc(e, part, u0, v, y, r, col, (-1, 0), n)
    if 'z' in caps: disc(e, part, u1, v, y, r1, col, (1, 0), n)


# ------------------------------------------------------------------ the two island platforms: concrete edges, ramps with railings, a row of bent dark
# lamp posts leaning now one way, now the other, a wavy roof of three parts on each, and the edges of the station's own island
T = 51.05                                                                  # (their top over the rails' bed at some 50.3)
NORTH = ([(15552.4, 2443.1), (15598.0, 2434.4), (15640.0, 2425.7), (15700.2, 2414.1)], [(15553.3, 2447.5), (15608.0, 2437.3), (15640.0, 2430.3), (15701.3, 2417.9)])
SOUTH = ([(15560.2, 2483.6), (15608.0, 2474.8), (15661.4, 2464.3), (15707.5, 2455.5)], [(15561.3, 2488.7), (15608.0, 2479.8), (15661.0, 2469.0), (15708.6, 2459.3)])
IRON, MAST, PALE_, ZINC, YELL = 0x2c2c32, 0x74777d, 0xe3e5e6, 0xa9adb0, 0xd8b85e


def at_x(line, x):
    """The point of a line of points at that x."""
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        if x <= x1 or (x1, z1) == line[-1]: return (x, z0 + (z1 - z0) * (x - x0) / (x1 - x0))


def lamp(lean):
    """A platform's lamp post: a boot to sit on, a mast bent over it, two flat heads across the platform."""
    e = Kit(0.0, 5); g = lean; S = lambda q: [(y, *sorted((a * g, b * g))) for y, a, b in q]
    cut(e, 'metal', S([(0.0, -0.3, 0.72), (0.42, -0.27, 0.68)]), -0.17, 0.17, IRON, ends=True)
    M_ = [(0.42, -0.27, 0.32), (0.6, -0.27, 0.24), (1.1, -0.25, 0.19), (1.8, -0.2, 0.2), (2.6, -0.06, 0.29), (3.4, 0.2, 0.5), (4.2, 0.58, 0.84), (4.75, 0.94, 1.16), (5.0, 1.12, 1.34)]
    cut(e, 'metal', S(M_[:4]), -0.14, 0.14, IRON); cut(e, 'metal', S(M_[3:]), -0.12, 0.12, MAST, ends=True)
    for o in (-1, 1):
        a, b = (1.24 * g, 0.05 * o, 4.95), (1.24 * g, 1.85 * o, 5.32); e.bar('metal', a, b, 0.2, 0.07, PALE_)
        e.face('lamp', [(1.24 * g - 0.08, 0.7 * o, 5.04), (1.24 * g + 0.08, 0.7 * o, 5.04), (1.24 * g + 0.08, 1.8 * o, 5.27), (1.24 * g - 0.08, 1.8 * o, 5.27)], 0xfff0d2, (0, 0, -1), lit=True)
    return e


def shelter(number):
    """A platform's roof, 26 m: three waves on three bent legs, dark ribs under a pale skin, half round panes of red and grey glass before the legs."""
    e = Kit(0.0, 6); W, M_ = 1.95, 7.7; legs = (-M_, 0.0, M_); E = 1.5 * M_ + 1.55
    def y(t):
        a = abs(t)
        if a > 1.5 * M_: return 2.78 + (a - 1.5 * M_) * 0.2
        q = (t + 1.5 * M_) % M_ / M_; return 2.78 + 0.36 * math.sin(math.pi * q) ** 1.4
    n = 52; U = [-E + 2 * E * i / n for i in range(n + 1)]
    for a, b in zip(U, U[1:]):
        o = (y(a) - y(b), 0, b - a); e.face('plaster', [(a, -W, y(a) + 0.06), (b, -W, y(b) + 0.06), (b, W, y(b) + 0.06), (a, W, y(a) + 0.06)], 0xe6e7e4, o); e.face('plaster', [(a, -W, y(a) + 0.03), (b, -W, y(b) + 0.03), (b, W, y(b) + 0.03), (a, W, y(a) + 0.03)], 0xcfd0cd, (-o[0], 0, -o[2]))
        for w in (-W, W): e.face('metal', [(a, w * 1.02, y(a) - 0.2), (b, w * 1.02, y(b) - 0.2), (b, w * 1.02, y(b) + 0.09), (a, w * 1.02, y(a) + 0.09)], MAST, (0, w, 0)); e.face('metal', [(a, w * 0.98, y(a) - 0.2), (b, w * 0.98, y(b) - 0.2), (b, w * 0.98, y(b) + 0.05), (a, w * 0.98, y(a) + 0.05)], IRON, (0, -w, 0)); e.face('metal', [(a, w * 1.02, y(a) - 0.2), (b, w * 1.02, y(b) - 0.2), (b, w * 0.98, y(b) - 0.2), (a, w * 0.98, y(a) - 0.2)], IRON, (0, 0, -1))
    for i in range(n // 2 + 1): t = -E + 2 * E * i / (n // 2); t = min(max(t, -E + 0.04), E - 0.04); e.box('metal', t - 0.035, t + 0.035, -W * 0.98, W * 0.98, y(t) - 0.17, y(t) + 0.03, IRON, 't')
    for t in legs:
        cut(e, 'metal', [(0.0, t - 2.35, t + 2.0), (0.4, t - 2.3, t + 1.95)], -0.26, 0.26, IRON, ends=True)
        L = [(0.4, -1.5, 1.35), (0.55, -1.0, 0.98), (0.85, -0.6, 0.66), (1.3, -0.38, 0.42), (1.7, -0.42, 0.36), (2.1, -0.7, 0.5), (2.4, -1.15, 0.84), (2.6, -1.72, 1.4), (2.76, -2.4, 2.2)]
        cut(e, 'metal', [(h, t + a, t + b) for h, a, b in L], -0.17, 0.17, 0x3a3a41)
        # (the pane fills the round of the leg's west side, its other edge a straight slanting line)
        edge = lambda h: t - 1.95 - 0.5 * (h - 0.4) / 2.36
        for (h0, a0, _), (h1, a1, _) in zip(L, L[1:]):
            for w, o in ((-0.03, -1), (0.03, 1)):
                m0, m1 = (max(edge(h), min(t + a, t - 1.25 + 0.35 * math.sin(h * 1.3))) for h, a in ((h0, a0), (h1, a1)))
                e.face('glass', [(edge(h0), w, h0), (m0, w, h0), (m1, w, h1), (edge(h1), w, h1)], 0xb7b4b0, (0, o, 0)); e.face('glass', [(m0, w, h0), (t + a0, w, h0), (t + a1, w, h1), (m1, w, h1)], 0xb25a50, (0, o, 0))
        for i in range(3):
            for o in (-1, 1): e.box('metal', t - 0.16, t + 0.2, 0.171 * o, 0.185 * o, 2.02 + 0.13 * i, 2.1 + 0.13 * i, 0xc2443c, '')
    for g in (-1, 1):                                                      # (the name under each end, a post with the time table, a bin)
        c = g * (1.5 * M_ - 0.4); e.box('plaster', c - 0.05, c + 0.05, -0.72, 0.72, 2.12, 2.5, 0xf0efea, '')
        for o in (-1, 1): text(e, 'TAPA', c + 0.052 * o, 0, 2.21, 0.2, 0x2a2a2e, True, o); e.bar('metal', (c, 0.5 * o, 2.5), (c, 0.5 * o, 2.72), 0.03, 0.03, IRON)
        e.box('metal', c + g * 0.2, c + g * 0.42, -0.62, -0.12, 0, 2.05, IRON); e.box('plaster', c + g * 0.425, c + g * 0.43, -0.56, -0.18, 1.2, 1.85, 0xe9e4da, ''); e.box('metal', c + g * 1.3, c + g * 1.7, -0.2, 0.2, 0, 1.0, IRON)
        for w, s in ((-0.75, number[0]), (0.75, number[1])):
            q = g * (E + 1.6)
            for o in (-1, 1): disc(e, 'plaster', q + 0.03 * o, w, 2.4, 0.27, 0xf2f1ec, (o, 0), 14); text(e, s, q + 0.04 * o, w, 2.26, 0.28, 0x2a2a2e, True, o)
        e.box('metal', g * (E + 1.6) - 0.02, g * (E + 1.6) + 0.02, -0.6, 0.6, 2.37, 2.43, IRON, ''); e.box('metal', g * (E + 1.6) - 0.06, g * (E + 1.6) + 0.06, -0.06, 0.06, 0, 2.5, IRON)
    return e


def fence(k, P, y, h=1.05, step=1.9, col=ZINC):
    """A railing of pipes along the points P [(u, v, y)...]: two rails and posts."""
    for (a, b) in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a)[:2])); n = max(1, round(L / step))
        for q in (h, h * 0.52): k.tube('metal', [(*a[:2], a[2] + q), (*b[:2], b[2] + q)], 0.024, col, 5)
        for i in range(n + 1): p = a + (b - a) * i / n; k.tube('metal', [(*p[:2], p[2] - 0.05), (*p[:2], p[2] + h)], 0.024, col, 5)


def perroon():
    X, Z = 15632.0, 2452.0; G = 50.4; PL = place.Place('tapa-perroon', (X, Z), G); k = Kit(PL.y0, 63); CON, TOP_ = 0xb3aa9c, 0xc9bca6
    def slab(N, S, x0, x1):
        n = 40; X_ = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; a = [PL.uv(at_x(N, x)) for x in X_]; b = [PL.uv(at_x(S, x + (S[0][0] - N[0][0]) * (1 - (x - x0) / (x1 - x0)) + (S[-1][0] - N[-1][0]) * (x - x0) / (x1 - x0))) for x in X_]
        for i in range(n):
            q = lambda t, j: tuple(np.array(a[j]) * (1 - t) + np.array(b[j]) * t)
            for t0, t1, c, p in ((0.0, 0.07, 0xd2ccc0, 'concrete'), (0.07, 0.175, TOP_, 'pavers'), (0.175, 0.195, YELL, 'plaster'), (0.195, 0.5, TOP_, 'pavers'), (0.5, 0.805, TOP_, 'pavers'), (0.805, 0.825, YELL, 'plaster'), (0.825, 0.93, TOP_, 'pavers'), (0.93, 1.0, 0xd2ccc0, 'concrete')): k.face(p, [(*q(t0, i), T), (*q(t0, i + 1), T), (*q(t1, i + 1), T), (*q(t1, i), T)], c, (0, 0, 1))
            for l, o in ((a, -1), (b, 1)): u0, u1 = l[i], l[i + 1]; w = (0.17 * o, 0.98 * o); k.face('concrete', [(*u0, T - 0.95), (*u1, T - 0.95), (*u1, T - 0.14), (*u0, T - 0.14)], CON, (*w, 0)); g = np.array(w) * 0.09; k.face('concrete', [(*(u0 + g), T - 0.14), (*(u1 + g), T - 0.14), (*(u1 + g), T), (*(u0 + g), T)], 0xc9c3b7, (*w, 0)); k.face('concrete', [(*u0, T), (*u1, T), (*(u1 + g), T), (*(u0 + g), T)], 0xd2ccc0, (0, 0, 1)); k.face('concrete', [(*u0, T - 0.14), (*u1, T - 0.14), (*(u1 + g), T - 0.14), (*(u0 + g), T - 0.14)], CON, (0, 0, -1))
        for l, r, o in ((a[0], b[0], -1), (a[-1], b[-1], 1)): k.face('concrete', [(*l, T - 0.95), (*r, T - 0.95), (*r, T), (*l, T)], CON, (0.98 * o, -0.17 * o, 0))
        for j in range(0, n, 5):                                           # (a car's floor and walls, a piece at a time: the platforms bend a little)
            c0, c1 = (np.array(a[j]) + b[j]) / 2, (np.array(a[j + 5]) + b[j + 5]) / 2; m = (c0 + c1) / 2; v = c1 - c0; w = float(np.hypot(*(np.array(a[j]) - b[j]))); PL.block(m[0] + X, m[1] + Z, math.atan2(v[1], v[0]), float(np.hypot(*v)) + 0.3, w * 0.985, -9.0, T)
        # each end: three steps on one side, a ramp on the other, railings along both
        for l, r, o in ((np.array(a[0]), np.array(b[0]), -1), (np.array(a[-1]), np.array(b[-1]), 1)):
            d = np.array(a[1 if o < 0 else -1]) - np.array(a[0 if o < 0 else -2]); d = d / np.hypot(*d) * o; e = r - l; w = float(np.hypot(*e)); e = e / w; P = lambda s, t: tuple(l + e * s + d * t)
            g = lambda s, t: M.ground(P(s, t)[0] + X, P(s, t)[1] + Z)
            for i in range(3): y = T - 0.19 * (i + 1); q = [P(0.35, 0.33 * i), P(1.85, 0.33 * i), P(1.85, 0.33 * (i + 1)), P(0.35, 0.33 * (i + 1))]; k.face('concrete', [(*p, y) for p in q], TOP_, (0, 0, 1)); k.face('concrete', [(*q[2], y - 0.6), (*q[3], y - 0.6), (*q[3], y), (*q[2], y)], CON, (*d, 0)); [k.face('concrete', [(*p, y - 0.6), (*p1, y - 0.6), (*p1, y), (*p, y)], CON, (*(e * s), 0)) for p, p1, s in ((q[0], q[3], -1), (q[1], q[2], 1))]
            s0, s1, R = w - 2.0, w - 0.3, 7.0; y1 = g((s0 + s1) / 2, R) + 0.03
            k.face('concrete', [(*P(s0, 0), T), (*P(s1, 0), T), (*P(s1, R), y1), (*P(s0, R), y1)], 0xb9b4aa, (0, 0, 1))
            for s, q in ((s0, -1), (s1, 1)): k.face('concrete', [(*P(s, 0), T), (*P(s, R), y1), (*P(s, R), y1 - 0.3), (*P(s, 0), T - 0.9)], CON, (*(e * q), 0)); fence(k, [(*P(s, 0.0), T), (*P(s, R), y1), (*P(s, R + 1.2), g(s, R + 1.2))], 0)
            for s in (0.32, 1.88): fence(k, [(*P(s, -0.6), T), (*P(s, 0.0), T), (*P(s, 1.1), T - 0.6)], 0)
    for (N, S), num, hole in ((NORTH, '21', (15609.0, 15643.5)), (SOUTH, '34', (15616.5, 15651.5))):
        slab(N, S, N[0][0], N[-1][0]); x = N[0][0] + 5.5; i = 0; m = lambda x: tuple((np.array(at_x(N, x)) + at_x(S, x + 0.85)) / 2)
        way = lambda x: (lambda v: tuple(v / np.hypot(*v)))(np.array(m(x + 3)) - m(x - 3))
        while x < N[-1][0] - 3:
            if not hole[0] - 1 < x < hole[1] + 1: lay(k, lamp((1, -1)[i % 2]), PL.uv(m(x)), way(x), T)
            x += 9.85; i += 1
        c = (hole[0] + hole[1]) / 2; lay(k, shelter(num), PL.uv(m(c)), way(c), T)
    for b, x, z in ((5346, 15626.6, 2430.8), (5345, 15634.5, 2472.1)): PL.house(b, x, z, 0xe6e7e4, hide=True)
    # the edges of the station's island on both sides
    for E, o in (([(15490, 2468.5), (15537.5, 2459.0), (15608, 2446.2), (15640, 2439.4), (15711.4, 2426.4)], -1), ([(15490, 2493.1), (15548, 2482.5), (15608, 2470.9), (15640, 2464.9), (15715.4, 2450.0)], 1)):
        for (x0, z0), (x1, z1) in zip(E, E[1:]):
            L = math.hypot(x1 - x0, z1 - z0); n = max(1, round(L / 6)); d = ((x1 - x0) / L, (z1 - z0) / L); w = (d[1] * o * -1, d[0] * o)
            for i in range(n):
                p, q = ((x0 + (x1 - x0) * j / n, z0 + (z1 - z0) * j / n) for j in (i, i + 1)); yp, yq = (max(50.82, M.ground(r[0] - w[0] * 1.2, r[1] - w[1] * 1.2) + 0.05) for r in (p, q)); A = [PL.uv(r) for r in (p, q)]; g = np.array(w) * 0.42
                k.face('concrete', [(*A[0], yp), (*A[1], yq), (*(A[1] - g), yq), (*(A[0] - g), yp)], 0xd9d3c7, (0, 0, 1)); k.face('concrete', [(*A[0], yp), (*A[1], yq), (*A[1], yq - 0.85), (*A[0], yp - 0.85)], CON, (*w, 0)); k.face('concrete', [(*(A[0] - g), yp), (*(A[1] - g), yq), (*(A[1] - g), yq - 0.2), (*(A[0] - g), yp - 0.2)], 0xc4beb2, (-w[0], -w[1], 0))
    # the park's thin lamp posts, two flat heads each
    for x, z in ((15560.8, 2458.0), (15579.0, 2454.6), (15597.4, 2451.0), (15615.0, 2447.5), (15564.0, 2475.0), (15582.0, 2471.9), (15600.5, 2468.4), (15618.7, 2465.0), (15546.5, 2478.4), (15541.0, 2461.5)):
        g = M.ground(x, z); u = PL.uv((x, z)); k.tube('metal', [(*u, g - 0.2), (*u, g + 5.6)], 0.05, ZINC, 6); d = (-0.17, -0.98) if z > 2463 else (0.17, 0.98)
        for h, r in ((5.6, 0.55), (4.7, 0.28)): e = (u[0] + d[0] * r, u[1] + d[1] * r, g + h + 0.06); k.bar('metal', (*u, g + h), e, 0.16 if h > 5 else 0.1, 0.06, 0x8d9194)
    k.shade(1.2, 20, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the steam locomotive L-1361 on its piece of track, its nose to the west
def wheel(e, u, o, y, r, red, spokes, turn=0.0, crank=None):
    """A wheel on side o (-1, 1): white tyre, spokes in its colour, a counterweight."""
    v = 0.8 * o; f = v + 0.1 * o; RED, W_ = 0x9c1a1f, 0xe8e6e0; c = RED if red else 0x2b2b30; n = 22
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; N = [(math.cos(q), 0.0, math.sin(q)) for q in (a, b)]; e._smooth('metal', [(u + r * N[0][0], v - 0.06 * o, y + r * N[0][2]), (u + r * N[0][0], f, y + r * N[0][2]), (u + r * N[1][0], f, y + r * N[1][2]), (u + r * N[1][0], v - 0.06 * o, y + r * N[1][2])], [N[0], N[0], N[1], N[1]], [soft(0x6d6a68)] * 4)
    disc(e, 'plaster', u, f, y, r, W_, o, n, r - 0.055); disc(e, 'metal', u, f - 0.012 * o, y, r - 0.055, c, o, n, r - 0.14); disc(e, 'metal', u, v, y, r - 0.1, 0x1d1c20, o, n)
    if not spokes: disc(e, 'metal', u, f - 0.03 * o, y, r - 0.14, dim(c, 0.86), o, n); disc(e, 'metal', u, f + 0.02 * o, y, r * 0.3, dim(c, 1.1), o, 10); return
    for i in range(spokes): a = 2 * math.pi * i / spokes + turn; t = np.array((math.cos(a), math.sin(a))); s = np.array((-t[1], t[0])) * 0.03; p, q = t * 0.12, t * (r - 0.12); e.face('metal', [(u + p[0] - s[0], f - 0.02 * o, y + p[1] - s[1]), (u + p[0] + s[0], f - 0.02 * o, y + p[1] + s[1]), (u + q[0] + s[0], f - 0.02 * o, y + q[1] + s[1]), (u + q[0] - s[0], f - 0.02 * o, y + q[1] - s[1])], c, (0, o, 0))
    disc(e, 'metal', u, f + 0.02 * o, y, 0.17, c, o, 12)
    if crank is not None:                                                 # (the weight opposite the crank)
        A = [crank + math.pi + q for q in (-0.75, -0.38, 0.0, 0.38, 0.75)]; R = r - 0.13
        for a, b in zip(A, A[1:]): e.face('metal', [(u + R * math.cos(a), f - 0.005 * o, y + R * math.sin(a)), (u + R * math.cos(b), f - 0.005 * o, y + R * math.sin(b)), (u + R * 0.62 * math.cos(b), f - 0.005 * o, y + R * 0.62 * math.sin(b)), (u + R * 0.62 * math.cos(a), f - 0.005 * o, y + R * 0.62 * math.sin(a))], c, (0, o, 0))


def vedur():
    parts.hold(0.35)                                                      # (its red is what it is known by)
    X, Z = 15583.2, 2462.9; G = 50.86; PL = place.Place('tapa-vedur', (X, Z), G); k = Kit(PL.y0, 64); e = Kit(0.0, 65); rnd = e.rnd
    BL, DK, SM, RED, CR, GR = 0x4c4c54, 0x393940, 0x43434b, 0x9c1a1f, 0xece4c8, 0x8f8c88
    # the nose: the red cowcatcher with its slots, the beam with the coupling and two lamps, ladders with a red edge
    # (its face is bent: drawn in small squares, the slots just before them)
    N_ = lambda s, t, d=0.0: (0.55 * t + 0.07 * abs(s) * t + 0.35 * abs(s) * (1 - t) - d, s * (1.42 * (1 - t) + 0.68 * t), 0.14 + 0.84 * t)
    for i in range(-10, 10):
        for j in range(4): e.face('metal', [N_(i / 10, j / 4), N_((i + 1) / 10, j / 4), N_((i + 1) / 10, (j + 1) / 4), N_(i / 10, (j + 1) / 4)], RED, (-1, 0.25 * (1 if i >= 0 else -1), 0.6))
    for o in (-1, 1): e.face('metal', [(0.62, 0.68 * o, 0.98), (0.35, 1.42 * o, 0.14), (0.85, 1.42 * o, 0.14), (0.8, 0.68 * o, 0.98)], dim(RED, 0.8), (0, o, 0.4))
    for i in range(-4, 5):
        for t0, t1 in ((0.13, 0.42), (0.54, 0.83)): e.face('metal', [N_(i * 0.21 - 0.04, t0, 0.02), N_(i * 0.21 + 0.04, t0, 0.02), N_(i * 0.21 + 0.045, t1, 0.02), N_(i * 0.21 - 0.045, t1, 0.02)], 0x2a292d, (-1, 0, 0.6))
    e.box('metal', 0.58, 0.82, -1.5, 1.5, 0.98, 1.62, DK); e.box('metal', 0.16, 0.6, -0.15, 0.15, 1.0, 1.36, 0x35353c); e.box('metal', 0.1, 0.3, -0.2, 0.02, 1.04, 1.32, 0x414044); e.tube('metal', [(0.5, -0.32, 1.2), (0.38, -0.36, 0.75), (0.44, -0.4, 0.3)], 0.035, 0x303035, 6)
    for i in range(-6, 7): e.box('metal', 0.565, 0.58, i * 0.22 - 0.02, i * 0.22 + 0.02, 1.5, 1.54, 0x63636b, 'e')
    for o in (-1, 1):
        drum(e, 'metal', 0.66, 0.9, 0.92 * o, 1.93, 0.21, DK, 14, caps='z'); disc(e, 'lamp', 0.67, 0.92 * o, 1.93, 0.175, CR, (-1, 0), 14); disc(e, 'metal', 0.66, 0.92 * o, 1.93, 0.21, 0x2e2e34, (-1, 0), 14, 0.175); e.box('metal', 0.72, 0.84, 0.88 * o, 0.96 * o, 1.6, 1.74, DK)
        a, b, c = (0.62, 0.0, 0.66), (2.0, 0.0, 2.36), (2.35, 0.0, 3.55)
        for v, col, w in ((1.62, RED, 0.07), (1.2, DK, 0.05)): e.bar('metal', (a[0], v * o, a[2]), (b[0], v * o, b[2]), w, 0.09, col); 
        for i in range(6): t = i / 6 + 0.06; e.box('metal', a[0] + (b[0] - a[0]) * t - 0.05, a[0] + (b[0] - a[0]) * t + 0.12, 1.2 * o, 1.62 * o, a[2] + (b[2] - a[2]) * t, a[2] + (b[2] - a[2]) * t + 0.035, DK, '')
        e.tube('metal', [(0.75, 1.42 * o, 1.6), (1.35, 1.32 * o, 3.0), (2.3, 1.12 * o, 4.0), (5.0, 1.1 * o, 4.12), (12.6, 1.16 * o, 4.05)], 0.024, 0x63636a, 5)
    e.box('metal', 0.8, 2.6, -1.4, 1.4, 1.56, 1.63, DK, ''); e.box('metal', 1.0, 13.6, -0.56, 0.56, 0.62, 1.42, 0x563f41, ''); e.box('metal', 2.2, 3.7, -0.72, 0.72, 1.4, 2.5, SM)
    for v in (-0.5, 0.5): e.bar('metal', (0.85, v, 1.65), (1.95, v * 1.15, 2.55), 0.09, 0.09, DK); e.tube('metal', [(1.5, v * 1.5, 1.6), (1.6, v * 1.4, 2.5)], 0.17, SM, 10)
    # the boiler, its smokebox's face with a door, hinges and rivets, the big lamp before a short wide chimney, a long hood over the domes
    A, R = 3.26, 1.02
    drum(e, 'metal', 1.95, 4.35, 0, A, R + 0.02, BL, 28); drum(e, 'metal', 4.35, 10.4, 0, A, R - 0.03, 0x52525c, 28); disc(e, 'metal', 1.95, 0, A, R + 0.02, 0x47474f, (-1, 0), 28); disc(e, 'metal', 1.93, 0, A - 0.05, 0.66, 0x54545e, (-1, 0), 24); disc(e, 'metal', 1.935, 0, A - 0.05, 0.7, 0x343439, (-1, 0), 24, 0.655)
    drum(e, 'metal', 1.84, 1.93, 0, A - 0.05, 0.09, SM, 10, r1=0.42, caps='a')
    for u in (4.35, 5.55, 6.75, 7.95, 9.15, 10.35): drum(e, 'metal', u - 0.045, u + 0.045, 0, A, R - 0.01, 0x64646f, 28)
    for i in range(30): a = 2 * math.pi * i / 30; e.box('metal', 1.93, 1.95, 0.94 * math.cos(a) - 0.018, 0.94 * math.cos(a) + 0.018, A + 0.94 * math.sin(a) - 0.018, A + 0.94 * math.sin(a) + 0.018, 0x6b6b75, 'e')
    for h in (A - 0.4, A + 0.3): e.box('metal', 1.9, 1.94, -0.86, -0.3, h - 0.045, h + 0.045, 0x39393f, 'e')
    e.tube('metal', [(1.88, -0.55, A - 0.78), (1.85, 0, A - 0.86), (1.88, 0.55, A - 0.78)], 0.022, 0x6a6a72, 5)
    drum(e, 'metal', 1.72, 2.4, 0, 4.42, 0.37, DK, 18, caps='z'); disc(e, 'lamp', 1.74, 0, 4.42, 0.33, CR, (-1, 0), 18); disc(e, 'metal', 1.715, 0, 4.42, 0.375, 0x2c2c31, (-1, 0), 18, 0.33); e.box('metal', 1.95, 2.35, -0.2, 0.2, 4.0, 4.2, DK)
    e.lathe('metal', 3.05, 0, [(0.5, 4.1), (0.45, 4.35), (0.44, 4.86), (0.5, 4.93), (0.5, 5.02), (0.4, 5.02), (0.38, 4.6)], SM, 18, cap=False); e.lathe('metal', 3.05, 0, [(0.39, 4.7), (0.0, 4.71)], 0x1e1e21, 18, cap=False)
    O_ = [(-0.5, 4.02), (-0.46, 4.5), (-0.3, 4.72), (0.0, 4.79), (0.3, 4.72), (0.46, 4.5), (0.5, 4.02)]
    for (v0, y0), (v1, y1) in zip(O_, O_[1:]): e.face('metal', [(3.75, v0, y0), (9.9, v0, y0), (9.9, v1, y1), (3.75, v1, y1)], 0x56565f, (0, (v0 + v1) / 2, 0.35 if abs(v0 + v1) < 0.9 else 0.02))
    for u, o in ((3.75, -1), (9.9, 1)): e.face('metal', [(u, *O_[1]), (u, *O_[2]), (u, *O_[4]), (u, *O_[5])], SM, (o, 0, 0)); e.face('metal', [(u, *O_[2]), (u, *O_[3]), (u, *O_[4])], SM, (o, 0, 0)); e.face('metal', [(u, *O_[0]), (u, *O_[1]), (u, *O_[5]), (u, *O_[6])], SM, (o, 0, 0))
    for u in (5.0, 6.6, 8.2): e.box('metal', u - 0.25, u + 0.25, -0.2, 0.2, 4.76, 4.88, 0x63636d)
    # the firebox, the running boards with their red edge, what hangs under and stands on them
    F_ = [(-1.22, 1.5), (-1.24, 3.1), (-1.08, 3.75), (-0.62, 4.2), (0.0, 4.36), (0.62, 4.2), (1.08, 3.75), (1.24, 3.1), (1.22, 1.5)]
    for (v0, y0), (v1, y1) in zip(F_, F_[1:]): e.face('metal', [(10.4, v0, y0), (12.8, v0, y0), (12.8, v1, y1), (10.4, v1, y1)], 0x4f4f58, (0, (v0 + v1) / 2, max(0.01, (y0 + y1) / 2 - 3.2)))
    for a, b in zip(F_[:4], F_[::-1][:4]): i = F_.index(a); e.face('metal', [(10.4, *a), (10.4, *b), (10.4, *F_[8 - i - 1]), (10.4, *F_[i + 1])], SM, (-1, 0, 0))
    for o in (-1, 1):
        e.box('metal', 2.0, 12.8, 0.92 * o, 1.62 * o, 2.34, 2.4, DK, ''); e.box('metal', 1.95, 12.8, 1.62 * o, 1.66 * o, 2.28, 2.42, RED, ''); 
        for i in range(8): u = 3.4 + 1.25 * i; e.bar('metal', (u, 1.0 * o, 2.0), (u, 1.55 * o, 2.34), 0.05, 0.06, DK)
        drum(e, 'metal', 7.4, 11.6, 1.3 * o, 1.98, 0.27, 0x54545e, 16, caps='az'); drum(e, 'metal', 4.0, 5.1, 1.34 * o, 2.72, 0.26, SM, 14, caps='az')
        e.box('metal', 5.5, 6.2, 1.05 * o, 1.5 * o, 2.4, 3.2, SM); e.lathe('metal', 6.7, 1.3 * o, [(0.2, 2.4), (0.2, 3.25), (0.12, 3.35)], 0x54545e, 12); e.tube('metal', [(5.9, 1.2 * o, 3.2), (5.9, 1.12 * o, 3.8), (7.2, 1.04 * o, 3.95)], 0.045, 0x6a6a72, 6); e.tube('metal', [(4.4, 1.12 * o, 2.95), (6.0, 1.09 * o, 3.05), (12.6, 1.12 * o, 3.0)], 0.05, 0x66666f, 6)
        # the cylinder and its valve chest, the rods
        drum(e, 'metal', 2.15, 3.75, 1.2 * o, 0.98, 0.47, BL, 20, caps='az'); drum(e, 'metal', 2.05, 2.15, 1.2 * o, 0.98, 0.3, SM, 16, caps='a'); drum(e, 'metal', 2.0, 3.9, 1.18 * o, 1.72, 0.25, BL, 16, caps='az'); e.box('metal', 2.3, 3.6, 0.7 * o, 1.36 * o, 1.0, 1.75, BL)
        AX = (5.0, 6.6, 8.2, 9.8, 11.4); ca = -0.9 if o > 0 else 2.0; cx, cy = 0.35 * math.cos(ca), 0.35 * math.sin(ca)
        for i, u in enumerate(AX): wheel(e, u, o, 0.75, 0.75, True, 14, 0.1 * i, ca)
        wheel(e, 1.55, o, 0.45, 0.45, True, 10, 0.2)
        e.bar('metal', (AX[0] + cx, 1.04 * o, 0.75 + cy), (AX[-1] + cx, 1.04 * o, 0.75 + cy), 0.05, 0.13, GR)
        for u in AX: disc(e, 'metal', u + cx, 1.075 * o, 0.75 + cy, 0.12, 0xa6a39e, o, 10)
        e.bar('metal', (3.75, 1.2 * o, 0.98), (5.2, 1.2 * o, 0.98), 0.07, 0.07, 0xb5b2ac); e.box('metal', 3.75, 5.6, 1.12 * o, 1.28 * o, 1.14, 1.22, SM, ''); e.box('metal', 5.05, 5.4, 1.1 * o, 1.3 * o, 0.8, 1.14, 0x6a6a72, ''); e.bar('metal', (5.2, 1.17 * o, 0.98), (AX[2] + cx, 1.17 * o, 0.75 + cy), 0.06, 0.14, GR)
        e.bar('metal', (5.6, 1.12 * o, 1.7), (AX[2] + cx * 0.6, 1.24 * o, 0.75 + cy * 0.5), 0.05, 0.08, GR); e.bar('metal', (3.9, 1.18 * o, 1.72), (5.6, 1.14 * o, 1.62), 0.05, 0.06, 0xa6a39e); e.box('metal', 5.4, 5.75, 0.9 * o, 1.2 * o, 1.2, 2.34, SM)
        for u in (6.6, 9.8): e.box('metal', u + 0.55, u + 1.05, 0.62 * o, 0.8 * o, 0.35, 1.3, RED)
        # the cab: a window, a door's gap, the number; its steps
        e.box('metal', 12.7, 15.3, 1.5 * o, 1.56 * o, 1.42, 3.05, BL); e.box('metal', 12.7, 13.15, 1.5 * o, 1.56 * o, 3.05, 3.95, BL); e.box('metal', 14.85, 15.3, 1.5 * o, 1.56 * o, 3.05, 3.95, BL); e.box('metal', 12.7, 15.3, 1.5 * o, 1.56 * o, 3.95, 4.16, BL); e.box('glass', 13.15, 14.0, 1.51 * o, 1.53 * o, 3.05, 3.95, 0x57626d); e.box('metal', 13.98, 14.04, 1.5 * o, 1.57 * o, 3.05, 3.95, DK); e.box('metal', 14.04, 14.85, 1.42 * o, 1.46 * o, 3.05, 3.95, 0x252529); text(e, 'L-1361', 13.95, 1.567 * o, 2.2, 0.24, 0xe6e4dc, False, o)
        for i in range(3): e.box('metal', 14.9, 15.3, 1.42 * o, 1.7 * o, 0.42 + 0.36 * i, 0.46 + 0.36 * i, DK, '')
        e.box('metal', 15.28, 15.33, 1.42 * o, 1.62 * o, 0.42, 1.42, DK); e.tube('metal', [(15.36, 1.62 * o, 1.6), (15.36, 1.62 * o, 3.3)], 0.022, CR, 5)
        # the tender: a red beam, a tall black tank with its rim, two bogies
        e.box('metal', 16.0, 23.75, 1.42 * o, 1.52 * o, 1.12, 1.34, RED, ''); e.box('metal', 15.95, 23.8, 0.6 * o, 1.44 * o, 1.05, 1.3, DK, '')
        for u in (17.0, 18.8, 21.1, 22.9): wheel(e, u, o, 0.46, 0.46, False, 0)
        for u in (17.9, 22.0): e.box('metal', u - 1.45, u + 1.45, 0.98 * o, 1.08 * o, 0.42, 0.72, 0x47474f, ''); e.box('metal', u - 0.28, u + 0.28, 0.95 * o, 1.12 * o, 0.3, 1.05, 0x4e4e56, ''); [e.box('metal', u + g * 0.9 - 0.16, u + g * 0.9 + 0.16, 0.97 * o, 1.14 * o, 0.3, 0.66, 0x575760, '') for g in (-1, 1)]
        S = [(15.95, 1.34, 3.5), (18.6, 1.34, 3.5), (19.3, 1.34, 3.95), (23.7, 1.34, 3.95)]
        for (u0, y0, y1), (u1, _, y2) in zip(S, S[1:]): e.face('metal', [(u0, 1.54 * o, y0), (u1, 1.54 * o, y0), (u1, 1.54 * o, y2), (u0, 1.54 * o, y1)], dim(0x4a4b54, 0.86), (0, o, 0), lit=True); e.bar('metal', (u0, 1.55 * o, y1), (u1, 1.55 * o, y2), 0.09, 0.07, 0x63636d)
        for u in (17.2, 18.5, 19.8, 21.1, 22.4): e.box('metal', u - 0.03, u + 0.03, 1.54 * o, 1.565 * o, 1.34, 3.45, 0x585a63, '')
        e.tube('metal', [(23.72, 1.45 * o, 1.6), (23.72, 1.45 * o, 3.4)], 0.022, 0x8d8b86, 5)
    e.box('metal', 12.7, 12.76, -1.5, 1.5, 2.4, 4.16, SM); e.box('metal', 15.2, 15.3, -1.5, 1.5, 1.42, 1.5, DK, ''); e.box('metal', 12.76, 15.3, -1.5, 1.5, 1.42, 1.48, DK, '')
    for o in (-1, 1): e.box('glass', 12.68, 12.7, 1.08 * o, 1.44 * o, 3.2, 3.95, 0x57626d, 'e')
    R_ = [(-1.68, 4.12), (-1.3, 4.42), (-0.7, 4.66), (0, 4.75), (0.7, 4.66), (1.3, 4.42), (1.68, 4.12)]
    for (v0, y0), (v1, y1) in zip(R_, R_[1:]): e.face('metal', [(12.5, v0, y0), (15.9, v0, y0), (15.9, v1, y1), (12.5, v1, y1)], 0x54545e, (0, (v0 + v1) / 2 * 0.3, 1)); e.face('metal', [(12.55, v0, y0 - 0.05), (15.85, v0, y0 - 0.05), (15.85, v1, y1 - 0.05), (12.55, v1, y1 - 0.05)], DK, (0, -(v0 + v1) / 2 * 0.3, -1)); e.face('metal', [(12.7, v0, 4.1), (12.7, v1, 4.1), (12.7, v1, y1), (12.7, v0, y0)], SM, (-1, 0, 0))
    e.box('metal', 23.7, 23.76, -1.54, 1.54, 1.34, 3.95, 0x474852); e.box('metal', 15.95, 16.02, -1.54, 1.54, 1.34, 3.5, 0x393940); e.face('metal', [(19.3, -1.54, 3.85), (23.7, -1.54, 3.85), (23.7, 1.54, 3.85), (19.3, 1.54, 3.85)], 0x404047, (0, 0, 1)); e.face('metal', [(16, -1.54, 3.1), (18.7, -1.54, 3.1), (18.7, 1.54, 3.1), (16, 1.54, 3.1)], 0x2e2d31, (0, 0, 1)); e.face('metal', [(18.7, -1.54, 3.1), (19.3, -1.54, 3.85), (19.3, 1.54, 3.85), (18.7, 1.54, 3.1)], 0x35353b, (-1, 0, 1)); e.lathe('metal', 22.2, 0, [(0.4, 3.85), (0.4, 4.05), (0.3, 4.1)], 0x54545e, 14)
    e.box('metal', 23.76, 23.95, -1.5, 1.5, 0.98, 1.4, DK); e.box('metal', 23.95, 24.3, -0.15, 0.15, 1.0, 1.36, 0x35353c); disc(e, 'lamp', 23.77, 0, 3.4, 0.16, CR, (1, 0), 12)
    d = np.array((15594.95 - 15571.35, 2460.85 - 2465.05)); d = d / np.hypot(*d); at = PL.uv((15571.35, 2465.05)); RAIL = G + 0.36; lay(k, e, at, tuple(d), RAIL)
    # its bed: a kerb round the stones, two rusty rails on sleepers
    b = Kit(0.0, 66); a0, a1, w = -2.2, 25.6, 1.75
    for u0, u1, v0, v1 in ((a0, a1, -w, -w + 0.13), (a0, a1, w - 0.13, w), (a0, a0 + 0.13, -w + 0.13, w - 0.13), (a1 - 0.13, a1, -w + 0.13, w - 0.13)): b.box('concrete', u0, u1, v0, v1, -0.3, 0.13, 0xc2bdb3)
    nu, nv = 56, 8; H = [[(0.1 + 0.09 * rnd.random()) if 0 < i < nu and 0 < j < nv else 0.06 for j in range(nv + 1)] for i in range(nu + 1)]; Q = lambda i, j: (a0 + 0.13 + (a1 - a0 - 0.26) * i / nu, -w + 0.13 + (2 * w - 0.26) * j / nv, H[i][j])
    for i in range(nu):
        for j in range(nv): b.face('rubble', [Q(i, j), Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1)], rnd.choice((0xa79c94, 0x9b928c, 0xb3a79c, 0x958a86)), (0, 0, 1))
    for i in range(36): u = a0 + 0.7 + (a1 - a0 - 1.4) * i / 35; b.box('wood', u - 0.12, u + 0.12, -1.3, 1.3, 0.0, 0.2, mixed(0x6d5a50, 0x57494a, rnd.random()))
    for o in (-1, 1): b.box('metal', a0 + 0.4, a1 - 0.4, 0.73 * o, 0.8 * o, 0.19, 0.36, 0x7e5a4c); b.box('metal', a0 + 0.4, a1 - 0.4, 0.69 * o, 0.84 * o, 0.19, 0.22, 0x6b4c42)
    lay(k, b, at, tuple(d), G)
    c = np.array((15571.35, 2465.05)) + d * 12.0; PL.block(c[0], c[1], math.atan2(d[1], d[0]), 24.4, 3.2, -9.0, G + 5.0)
    k.shade(0.9, 20, 0.7); PL.save({'maja': k}); parts.hold(1.0)


ALL = ('jaam', 'veetorn', 'perroon', 'vedur')
if __name__ == '__main__':
    for name in sys.argv[1:] or ALL: globals()[name]()
