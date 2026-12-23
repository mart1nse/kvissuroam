"""The middle of Tapa made in Blender after the Land Board's slanted air photos, its laser scan and street photographs (23 Dec 2026): the church
of St James in its park, the shops, the culture houses, the town hall and the library. The same tools and rules as houses.py, station.py,
town.py and quarter.py beside it.

    /path/to/python-with-bpy tools/tapa/blender/centre.py [jakobi] ...
"""
import math
import sys

import numpy as np

from houses import PVC, Polygon, bands, chimney, flat, gable, mid, sheetroof, stoop  # noqa: F401  (its first lines find Tallinn's tools)
import mapdata as M
import parts
import place
from parts import Kit, dim, mixed  # noqa: F401
from station import lay, ring, text  # noqa: F401
from town import octo


class Axes:
    """A house's own way of saying where: u from its front's middle O along D, v across (to the right of whoever looks at the front ... from behind)."""
    def __init__(self, PL, O, D):
        l = math.hypot(*D); self.PL, self.O, self.D = PL, np.array(O, float), np.array(D, float) / l; self.E = np.array((-self.D[1], self.D[0]))

    def map(self, u, v): return tuple(self.O + self.D * u + self.E * v)
    def uv(self, u, v): return self.PL.uv(self.map(u, v))


# ------------------------------------------------------------------ the church of St James (1932): walls of broken limestone with lighter corners and piers, five bays a side with a
# round-headed window over a small square one, a stair turret at each front corner, the tower in the ridge with its bent spire of steel sheets,
# a five-sided altar end over low rooms
def jakobi():
    X, Z = 15620.0, 2645.0; G = 50.05; PL = place.Place('tapa-jakobi', (X, Z), G); k = Kit(PL.y0, 201); A = Axes(PL, (15611.38, 2633.45), (0.6065, 0.7953)); Q = A.uv
    ST, PALE, RF, SEAM, BR, SILL = 0xd3c4a4, 0xe6dcc4, 0xb9c1c5, 0xa3acb1, 0x6a4334, 0xb9b2a4; H, EV, RG, LEN = 7.63, 58.5, 66.5, 27.1; d2, e2 = tuple(A.D), tuple(A.E); seed = [0]
    def wall(p, q, top, part='rubble', col=ST, foot=True, **o):
        seed[0] += 1; f = PL.front(k, A.map(*p), A.map(*q), top, col, cut=False, proud=0.0, seed=seed[0], lit=o.pop('lit', 0.3), part=part, **o)
        if foot: f.zone(f.y0, G + 0.75, 0xa49a8b, 'rubble'); f.box('ashlar', -0.03, f.L + 0.03, 0, 0.07, G + 0.72, G + 0.86, dim(PALE, 0.86), '')
        return f
    def arched(f, s, w, y0, y1, kind='win'):               # (a round head, a pale frame round it with its keystone)
        if kind == 'win': o = f.win(s, w, y0, y1, panes=(2, 4), head='round', rise=w / 2, frame=BR, fw=0.07, mull=0.07, depth=0.32, sill=SILL, case=0.22, cc=PALE, cp=0.05)
        else:
            o = f.cut(s, w, y0, y1, 'round', w / 2, 0.36); f.pane(o, o['s0'], o['s1'], y0, y1, 0.36, 0x3a2c2c, 'wood'); f.casing(o, 0.18, PALE, 0.05); f.sill(o['s0'] - 0.2, o['s1'] + 0.2, y0, SILL)
            n = round((y1 - y0) / 0.2)
            for i in range(n):                                          # (slats before the bells)
                y = y0 + (y1 - y0) * (i + 0.35) / n; h = w / 2 - 0.02
                if y > y1 - w / 2: h = math.sqrt(max(0.0, (w / 2) ** 2 - (y - y1 + w / 2) ** 2)) - 0.03
                if h > 0.08: f.box('wood', s - h, s + h, -0.3, -0.18, y, y + 0.1, 0x7a3f33, '')
        f.box('ashlar', s - 0.11, s + 0.11, 0, 0.1, y1 - 0.02, y1 + 0.34, PALE, ''); return o
    def small(f, s, w, y0, y1): f.win(s, w, y0, y1, panes=(2, 2), frame=BR, fw=0.06, mull=0.05, depth=0.3, sill=SILL, case=0.18, cc=PALE, cp=0.05)
    def pier(f, s, w, top, out=0.62):                       # (two steps, each with its slanting top)
        f.box('ashlar', s - w / 2, s + w / 2, 0, out, f.y0, G + 3.6, PALE, 'b'); f.box('ashlar', s - w / 2, s + w / 2, 0, out * 0.55, G + 3.6, top - 0.45, dim(PALE, 1.02), 'b')
        for o0, o1, y in ((out * 0.55, out + 0.05, G + 3.6), (0.0, out * 0.55 + 0.05, top - 0.45)):
            f.quad('metal', [(s - w / 2 - 0.04, o1, y), (s + w / 2 + 0.04, o1, y), (s + w / 2 + 0.04, o0, y + 0.45), (s - w / 2 - 0.04, o0, y + 0.45)], RF, (*(np.array(f.n) * 0.45), o1 - o0))
            for e in (-1, 1): f.quad('ashlar', [(s + e * w / 2, o0, y), (s + e * w / 2, o1 - 0.05, y), (s + e * w / 2, o0, y + 0.42)], PALE, (f.d[0] * e, f.d[1] * e, 0))
    roof = lambda v: EV + (RG - EV) * (1 - abs(v) / H)
    # the front: the tower stands out of it a little
    TC, TV, TH, TE = 2.65, -0.25, 3.1, 71.0
    for v0, v1 in ((-H, TV - TH), (TV + TH, H)):
        f = wall((0, v0), (0, v1), [(0, roof(v0)), (abs(v1 - v0), roof(v1))]); s = f.L / 2 + (0.35 if v0 > 0 else -0.35); arched(f, s, 1.05, 55.2, 57.4); small(f, s, 1.05, 52.0, 53.3)
        f.slope('ashlar', 0, roof(v0) - 0.02, f.L, roof(v1) - 0.02, 0.16, 0.18, PALE, -0.1); f.done()
    T0, T1 = TC - TH, TC + TH; L = 2 * TH
    f = wall((T0, TV - TH), (T0, TV + TH), TE); m = L / 2; y = G + 0.5
    o = f.door(m, 1.9, y, y + 3.35, head='round', rise=0.95, col=0x6d4030, leaves=2, light=0.28, frame=BR, depth=0.55, case=0.34, cc=PALE, cp=0.1); ring(f, m, y + 2.4, 1.29, 1.62, 1, dim(PALE, 0.94), 0.17, 'ashlar', 11)
    for e in (-1, 1): a, b = sorted((m + e * 1.3, m + e * 1.72)); f.box('ashlar', a, b, 0, 0.2, G + 0.4, y + 2.3, PALE, ''); f.box('ashlar', a - 0.06, b + 0.06, 0, 0.27, y + 2.3, y + 2.5, dim(PALE, 0.95), '')
    for i in range(3): f.box('stone', m - 2.6 + 0.3 * i, m + 2.6 - 0.3 * i, 0, 0.9 + 0.34 * (2 - i), G - 0.3, G + 0.17 * (i + 1), dim(0xb4aca0, 1 + 0.03 * i), '')
    for s, y1 in ((m - 1.05, 58.7), (m, 59.3), (m + 1.05, 58.7)): arched(f, s, 0.72, 56.3, y1)
    f.box('ashlar', -0.05, L + 0.05, 0, 0.1, 55.35, 55.55, PALE, ''); small(f, m, 0.6, 62.2, 63.3)
    faces = [f]
    for p, q in (((T0, TV + TH), (T1, TV + TH)), ((T1, TV + TH), (T1, TV - TH)), ((T1, TV - TH), (T0, TV - TH))): faces.append(wall(p, q, TE))
    for i, f in enumerate(faces):
        f.box('ashlar', -0.06, L + 0.06, 0, 0.12, 66.75, 66.95, PALE, ''); f.box('ashlar', -0.06, L + 0.06, 0, 0.16, TE - 0.32, TE - 0.08, PALE, '')
        for s in (m - 0.72, m + 0.72): arched(f, s, 0.92, 67.45, 69.75, 'bell')
        f.quoins(0.0, 1, G + 0.9, 66.7, PALE, 0.62, 0.42, 0.035, 'ashlar'); f.quoins(L, -1, G + 0.9, 66.7, PALE, 0.62, 0.42, 0.035, 'ashlar'); f.quoins(0.0, 1, 67.0, TE - 0.35, PALE, 0.5, 0.42, 0.03, 'ashlar'); f.quoins(L, -1, 67.0, TE - 0.35, PALE, 0.5, 0.42, 0.03, 'ashlar')
        if i in (1, 3): small(f, m, 0.6, 64.6, 65.6)
        f.done()
    # the spire, and what stands on it
    C = Q(TC, TV); S = lambda u, v: (C[0] + d2[0] * u + e2[0] * v, C[1] + d2[1] * u + e2[1] * v)
    prof = [(3.72, TE - 0.02), (3.35, 71.38), (2.92, 71.98), (2.52, 72.8), (2.2, 73.85), (1.95, 75.3), (1.56, 78.0), (0.92, 82.2), (0.1, 87.05)]
    square(k, S, [(3.72, TE - 0.16), (3.72, TE - 0.02)], dim(RF, 0.8)); square(k, S, prof, RF, SEAM)
    k.face('plaster', [(*S(a * 3.72, b * 3.72), TE - 0.16) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0xc9bea8, (0, 0, -1))
    parts.hold(0.5); k.lathe('metal', *C, [(0.0, 86.9), (0.1, 87.0), (0.24, 87.2), (0.3, 87.48), (0.2, 87.8), (0.06, 88.0)], 0xdba93c, 10); parts.hold(1.0)
    k.box('metal', C[0] - 0.05, C[0] + 0.05, C[1] - 0.05, C[1] + 0.05, 87.9, 89.35, 0xdba93c, ''); k.bar('metal', (*S(0, -0.42), 88.85), (*S(0, 0.42), 88.85), 0.1, 0.1, 0xdba93c)
    # the long sides: five bays between piers, a turret of five sides by the front
    B0, B1 = 5.35, 25.2; bw = (B1 - B0) / 5
    for g in (-1, 1):
        side = lambda u0, u1, v, top, **o: wall((u0, v * g), (u1, v * g), top, **o) if g > 0 else wall((u1, v * g), (u0, v * g), top, **o)
        f = side(0, 27.0, H, EV); S_ = lambda u: u if g > 0 else f.L - u
        for i in range(5): u = B0 + bw * (i + 0.5); arched(f, S_(u), 1.15, 55.0, 57.35); small(f, S_(u), 1.05, 51.75, 53.05)
        for i in range(6): pier(f, S_(B0 + bw * i + (0.05 if i == 0 else -0.3 if i == 5 else 0)), 0.62, 57.7)
        f.cornice(0.0, f.L, EV - 0.52, PALE, 0.42, 0.28, 'ashlar', ends=False); f.done(); [f.pipe(S_(u), G + 0.1, EV - 0.3, 0x8f979b, 0.055) for u in (5.05, 24.4)]
        # the turret
        tc = (3.0, g * 7.55); R = 2.38; a5 = [math.pi * i / 5 for i in range(6)]; P5 = [(tc[0] - R * math.cos(t), tc[1] + g * R * 1.08 * math.sin(t)) for t in a5]
        for i in range(5):
            p, q = (P5[i], P5[i + 1]) if g > 0 else (P5[i + 1], P5[i]); f = wall(p, q, 54.85)
            if i == 2: small(f, f.L / 2, 0.5, 52.5, 53.5)
            elif i in (1, 3): f.win(f.L / 2, 0.34, 51.9, 53.0, panes=(1, 1), frame=BR, depth=0.3, sill=SILL)
            f.box('ashlar', 0, f.L, 0, 0.12, 54.55, 54.85, PALE, ''); f.done()
        apex = (*Q(3.0, g * 7.62), 57.35); R2 = R + 0.32; E5 = [Q(tc[0] - R2 * math.cos(t), tc[1] + g * R2 * 1.08 * math.sin(t)) for t in a5]
        for i in range(5):
            a, b = E5[i], E5[i + 1]; c = np.array(a) + b; c = c / 2 - Q(*tc); k.face('metal', [(*a, 54.8), (*b, 54.8), apex], dim(RF, 1 + 0.05 * (i % 2)), (*(c * 0.9), 2.6), lit=True); k.bar('metal', (*b, 54.83), (apex[0], apex[1], apex[2] + 0.02), 0.06, 0.06, SEAM)
            k.face('metal', [(*a, 54.68), (*b, 54.68), (*b, 54.82), (*a, 54.82)], dim(RF, 0.82), (*c, 0)); k.face('plaster', [(*a, 54.69), (*b, 54.69), (*Q(*tc), 54.69)], 0xc9bea8, (0, 0, -1))
        w = A.map(3.0, g * 8.8); PL.block(*w, math.atan2(d2[1], d2[0]), 4.4, 2.6, G - 0.8, 54.9)
    # the gable over the altar's end and the big roof; three lids to let the light in on each side, a chimney by each end
    f = wall((27.0, H), (27.0, -H), gable(2 * H, EV, RG)); [f.slope('ashlar', a, ya, b, yb, 0.16, 0.18, PALE, -0.1) for a, ya, b, yb in ((0, EV - 0.02, H, RG - 0.02), (H, RG - 0.02, 2 * H, EV - 0.02))]; f.done()
    C4 = [A.map(0, H), A.map(0, -H), A.map(27.0, -H), A.map(27.0, H)]; sheetroof(k, PL, C4, ((*A.map(0, 0), RG), (*A.map(27.0, 0), RG)), EV, RF, over=0.42, pitch=0.58, gut=0x9aa2a6, soffit=0xd5cab4, seam=SEAM)
    for g in (-1, 1):
        for u in (8.0, 13.7, 19.6):
            r = lambda v: roof(v) + 0.16; v0, v1, y1 = 6.75, 5.05, 61.15; q = lambda du, v, y: (*Q(u + du, g * v), y); W = 0.85
            k.face('wood', [q(-W, v0, r(v0) - 0.1), q(W, v0, r(v0) - 0.1), q(W, v0, y1), q(-W, v0, y1)], 0x8d8579, (*(A.E * g), 0)); k.face('metal', [q(-W - 0.12, v0 + 0.22, y1 - 0.02), q(W + 0.12, v0 + 0.22, y1 - 0.02), q(W + 0.12, v1 - 0.3, r(v1 - 0.3) + 0.06), q(-W - 0.12, v1 - 0.3, r(v1 - 0.3) + 0.06)], dim(RF, 1.03), (*(A.E * g * 0.3), 1), lit=True)
            for e in (-1, 1): k.face('metal', [q(e * W, v0, r(v0) - 0.1), q(e * W, v0, y1), q(e * W, v1 - 0.3, r(v1 - 0.3))], dim(RF, 0.88), (*(A.D * e), 0))
            for du in (-0.4, 0.4): k.face('glass', [q(du - 0.3, v0 + 0.02, 59.8), q(du + 0.3, v0 + 0.02, 59.8), q(du + 0.3, v0 + 0.02, 60.85), q(du - 0.3, v0 + 0.02, 60.85)], 0x46566a, (*(A.E * g), 0))
        for u in (5.35, 25.6): p = A.map(u, g * 6.05); chimney(k, PL, *p, 59.6, 62.75, 0.62, 0.62, PALE, 'ashlar', turn=d2)
    # the altar: five sides under a pointed roof, a round window high in each; round it the low rooms
    P5 = [(27.0 + 4.05 * math.sin(math.pi * i / 5), 4.05 * math.cos(math.pi * i / 5)) for i in range(6)]
    for i in range(5):
        f = wall(P5[i], P5[i + 1], 58.25, foot=False); s = f.L / 2; o = f.cut(s, 0.8, 56.55, 57.35, 'round', 0.4, 0.2); f.pane(o, o['s0'], o['s1'], 56.55, 57.35, 0.2, 0x3f4d60); f.casing(o, 0.16, PALE, 0.05, bottom=True); f.box('ashlar', 0, f.L, 0, 0.14, 57.9, 58.25, PALE, ''); f.done()
    ap = (*Q(27.1, 0), 62.7); R2 = 4.55; E5 = [Q(27.0 + R2 * math.sin(math.pi * i / 5), R2 * math.cos(math.pi * i / 5)) for i in range(6)]
    for i in range(5):
        a, b = np.array(E5[i]), np.array(E5[i + 1]); c = (a + b) / 2 - Q(27.0, 0); k.face('metal', [(*a, 58.2), (*b, 58.2), ap], dim(RF, 1 + 0.05 * (i % 2)), (*(c * 1.0), 4.2), lit=True); k.face('metal', [(*a, 58.06), (*b, 58.06), (*b, 58.22), (*a, 58.22)], dim(RF, 0.82), (*c, 0))
        for t in (0.0, 0.33, 0.67, 1.0): p = a + (b - a) * t; k.bar('metal', (*p, 58.23), (ap[0], ap[1], ap[2] + 0.02), 0.05, 0.05, SEAM)
    LO = 54.05; N5 = [(31.45, 3.9), (33.2, 1.75), (33.2, -1.75), (31.45, -3.9)]
    def low(p, q, seq=()):
        f = wall(p, q, LO); [small(f, f.L * t, 0.62, 52.05, 53.05) for t in seq]; f.box('ashlar', 0, f.L, 0, 0.12, LO - 0.3, LO, PALE, ''); return f
    f = low((B1, 8.3), (31.45, 8.3), (0.36, 0.6)); f.done(); f = low((31.45, 8.3), (31.45, 3.9)); f.door(1.6, 1.0, G + 0.35, G + 2.45, col=0x6d4030, leaves=1, frame=BR, case=0.16, cc=PALE); stoop(f, 1.6, 1.7, 1.2, 0.3); f.done()
    for a, b in zip(N5, N5[1:]): f = low(a, b, (0.5,)); f.done()
    f = low((31.45, -3.9), (31.45, -7.5), (0.5,)); f.done(); f = low((31.45, -7.5), (27.0, -7.5), (0.35, 0.65)); f.done(); f = low((B1, H), (B1, 8.3)); f.done()
    # (their roofs: from the wall up to the altar's, and the hips between)
    IN = [(31.0 if abs(v) < 2 else 30.4, v) for _, v in N5]; top = 55.75
    def plane(P, h): n = np.cross(np.subtract((*P[1], h[1]), (*P[0], h[0])), np.subtract((*P[2], h[2]), (*P[0], h[0]))); n = n if n[2] > 0 else -n; k.face('metal', [(*p, y) for p, y in zip(P, h)], RF, tuple(n), lit=True); return P, h
    def slab(P, h, pitch=0.6):
        P = [Q(*p) for p in P]; plane(P, h); a, b, c, d = (np.array((*p, y)) for p, y in zip(P, h)); n = max(1, round(np.hypot(*(b - a)[:2]) / pitch)); up = np.array((0, 0, 0.03)); k.face('metal', [tuple(a - (0, 0, 0.14)), tuple(b - (0, 0, 0.14)), tuple(b), tuple(a)], dim(RF, 0.82), (*((a + b)[:2] / 2 - (c + d)[:2] / 2), 0))
        for i in range(n + 1): k.bar('metal', tuple(a + (b - a) * i / n + up), tuple(d + (c - d) * i / n + up), 0.045, 0.045, SEAM)
    o = 0.35; W5 = [(31.45 + o, 3.9 + o * 0.4), (33.2 + o, 1.75 + o * 0.4), (33.2 + o, -1.75 - o * 0.4), (31.45 + o, -3.9 - o * 0.4)]; I5 = [(30.2, 3.4), (30.95, 1.25), (30.95, -1.25), (30.2, -3.4)]
    for i in range(3): slab([W5[i], W5[i + 1], I5[i + 1], I5[i]], [LO, LO, top, top])
    for g, w, b in ((1, 8.3, B1), (-1, 7.5, 27.0)):
        slab([(b - (0.35 if g > 0 else 0), g * (w + o)), (31.45 + o, g * (w + o)), (29.0, g * 4.6), (27.0, g * 4.0)], [LO, LO, 56.2, 56.6]); slab([(31.45 + o, g * (w + o)), (31.45 + o, g * 4.05), (30.0, g * 3.3), (29.0, g * 4.6)], [LO, LO, 55.9, 56.2])
        if g > 0: slab([(b - 0.35, g * (w + o)), (b - 0.35, g * H), (27.0, g * 4.0), (27.0, g * 4.0)], [LO, 54.4, 56.6, 56.6])
    # (the roof on two posts over the door to the low rooms)
    slab([(34.6, 5.2), (34.6, 7.2), (31.5, 7.2), (31.5, 5.2)], [52.95, 52.95, 53.25, 53.25]); [k.box('wood', p[0] - 0.06, p[0] + 0.06, p[1] - 0.06, p[1] + 0.06, G - 0.3, 52.9, 0x7a5a48, 't') for p in (Q(34.4, 5.4), Q(34.4, 7.0))]
    PL.house(4982, 15620.8, 2646.1, ST, hide=True); k.shade(1.6, 24, 0.72); PL.save({'maja': k})


def square(k, S, prof, col, seam=None, pitch=0.62):
    """A body of four sides round S's nought (S(u, v) -> the kit's), prof [(half its width, y)...]; seams up its sheets."""
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for i, (a, b) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
            m = np.array(S((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) - S(0, 0); k.face('metal', [(*S(a[0] * r0, a[1] * r0), y0), (*S(b[0] * r0, b[1] * r0), y0), (*S(b[0] * r1, b[1] * r1), y1), (*S(a[0] * r1, a[1] * r1), y1)], dim(col, 1 + 0.05 * (i % 2)), (*(m * (y1 - y0)), r0 - r1), lit=True)
            if seam:
                k.bar('metal', (*S(a[0] * (r0 + 0.02), a[1] * (r0 + 0.02)), y0), (*S(a[0] * (r1 + 0.02), a[1] * (r1 + 0.02)), y1), 0.07, 0.07, seam)
                n = max(1, round(2 * prof[0][0] / pitch))
                for j in range(1, n):                                     # (they run straight up: a side that narrows loses its outer ones)
                    w = -prof[0][0] + 2 * prof[0][0] * j / n
                    if abs(w) > r0: continue
                    t = 1.0 if abs(w) <= r1 or r0 - r1 < 1e-6 else (r0 - abs(w)) / (r0 - r1); r, y = r0 + (r1 - r0) * t, y0 + (y1 - y0) * t; at = lambda r_: (b[0] * r_ if a[0] == b[0] else w * (b[0] - a[0]) / 2, b[1] * r_ if a[1] == b[1] else w * (b[1] - a[1]) / 2)
                    k.bar('metal', (*S(*at(r0 + 0.015)), y0), (*S(*at(r + 0.015)), y), 0.035, 0.045, seam)


ALL = dict(jakobi=jakobi)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n](); print(n)
