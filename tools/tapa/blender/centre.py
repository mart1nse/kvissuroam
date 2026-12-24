"""The middle of Tapa made in Blender after the Land Board's slanted air photos, its laser scan and street photographs (23 Dec 2026): the church
of St James in its park, the shops, the culture houses, the town hall and the library. The same tools and rules as houses.py, station.py,
town.py and quarter.py beside it.

    /path/to/python-with-bpy tools/tapa/blender/centre.py [jakobi] ...
"""
import math
import sys

import numpy as np

from houses import PVC, Polygon, bands, chimney, flat, gable, hips, mid, ribs, sheetroof, stoop  # noqa: F401  (its first lines find Tallinn's tools)
import mapdata as M
import parts
import place
from fronts import Front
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


def plane(k, A, C, col, pitch=0.35, along=None, seam=None, edges=(), gut=None, part='metal', w=0.03):
    """A flat sheet of a roof with its ribs up the slope: C its corners [(u, v, y)...] in the house's own way, along the way of its eaves in it,
    edges the sides [i...] (from corner i to the next) that show a board, gut a colour for a gutter on the first of those."""
    P = [(*A.uv(u, v), y) for u, v, y in C]; M_ = [A.map(u, v) for u, v, _ in C]; a, b, c = (np.array(p) for p in P[:3]); n = np.cross(b - a, c - a); n = n if n[2] > 0 else -n
    k.face(part, P, col, tuple(n), lit=True); al = A.D if along is None else A.D * along[0] + A.E * along[1]; o = np.array(A.PL.o)
    Y = lambda x, z: a[2] - (n[0] * (x - o[0] - a[0]) + n[1] * (z - o[1] - a[1])) / n[2]
    ribs(k, A.PL, Polygon(M_).buffer(-0.02), al, Y, seam or dim(col, 1.12), pitch, w)
    c = np.mean([p[:2] for p in P], 0)
    for i in edges:
        p, q = P[i], P[(i + 1) % len(P)]; d = np.array(q[:2]) - p[:2]; m = np.array((d[1], -d[0])); m = m if m @ (np.array(p[:2]) - c) > 0 else -m
        k.face('metal', [p, q, (*q[:2], q[2] - 0.24), (*p[:2], p[2] - 0.24)], dim(col, 0.72), (*m, 0))
        if gut is not None and i == edges[0]: m = m / np.hypot(*m) * 0.08; k.tube('metal', [(p[0] + m[0], p[1] + m[1], p[2] - 0.1), (q[0] + m[0], q[1] + m[1], q[2] - 0.1)], 0.07, gut, 6)


def wide(s, h):
    """How wide a word is at h a capital's height."""
    import bpy
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = h / 0.72; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update(); w = ob.dimensions.x
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); return w


def words(f, s, y, h, runs, o=0.0, gap=0.08, depth=0.06):
    """A word of several colours on a wall, s its middle: runs [(letters, colour)...]."""
    W = [wide(t, h) for t, _ in runs]; x = s - (sum(W) + gap * h * (len(W) - 1)) / 2
    for (t, c), w in zip(runs, W): f.sign(x + w / 2, y, t, h, c, o=o, depth=depth, lit=True); x += w + gap * h


def box(k, A, u0, u1, v0, v1, y0, y1, col, part='metal', skip='b'):
    """A box in the house's own way."""
    P = lambda u, v, y: (*A.uv(u, v), y); d, e = tuple(A.D), tuple(A.E)
    for c, q, n in (('w', [(u0, v0), (u0, v1)], (-d[0], -d[1], 0)), ('e', [(u1, v0), (u1, v1)], (*d, 0)), ('s', [(u0, v0), (u1, v0)], (-e[0], -e[1], 0)), ('n', [(u0, v1), (u1, v1)], (*e, 0))):
        if c not in skip: k.face(part, [P(*q[0], y0), P(*q[1], y0), P(*q[1], y1), P(*q[0], y1)], col, n)
    if 't' not in skip: k.face(part, [P(u0, v0, y1), P(u1, v0, y1), P(u1, v1, y1), P(u0, v1, y1)], col, (0, 0, 1))
    if 'b' not in skip: k.face(part, [P(u0, v0, y0), P(u1, v0, y0), P(u1, v1, y0), P(u0, v1, y0)], dim(col, 0.8), (0, 0, -1))


def skylight(k, A, u, v, y, a=1.3, b=0.9, h=0.45, col=0xeceae4):
    """A roof light: a white kerb and its pane."""
    box(k, A, u - a / 2, u + a / 2, v - b / 2, v + b / 2, y - 0.2, y + h, col, 'metal', 'bt'); P = lambda p, q: (*A.uv(u + p * a / 2, v + q * b / 2), y + h); k.face('glass', [P(-1, -1), P(1, -1), P(1, 1), P(-1, 1)], 0xa9b7c4, (0, 0, 1))


def cowl(k, A, u, v, y, h=0.7, r=0.13, col=0x54525a):
    """A pipe through the roof with its hat."""
    c = A.uv(u, v); k.lathe('metal', *c, [(r, y - 0.2), (r, y + h), (r * 1.7, y + h + 0.06), (r * 1.6, y + h + 0.16), (0.01, y + h + 0.24)], col, 8)


# ------------------------------------------------------------------ Maxima on Pikk: a long low hall under a roof of brick red sheets, grey panels to the street with one row of high
# windows, and at the crossing the glazed corner under its blue fascia
def maxima():
    X, Z = 16030.0, 3166.0; G = 51.6; PL = place.Place('tapa-maxima', (X, Z), G); k = Kit(PL.y0, 211); A = Axes(PL, (16024.0, 3143.64), (0.654, 0.7565)); m = A.map; d2, e2 = tuple(A.D), tuple(A.E)
    PAN, DARK, RF, RF2, WH, BLUE, RED, FR = 0x9b9588, 0x5d5d61, 0xb2533f, 0x9c3530, 0xf2efe8, 0x2c55a6, 0xd0342c, 0x34323a; R0, RT = 58.5, lambda v: 58.5 - (0.127 * (8 - v) if v < 8 else 0.149 * (v - 8))
    def front(a, b, top, col, seed, part='metal', **o): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=o.pop('lit', 0.0), part=part, **o)
    def lines(f, y0, y1, step=1.0, s0=0.0, s1=None, col=PAN):               # (the panels' joints)
        for y in np.arange(y0, y1, step): f.box('metal', s0, f.L if s1 is None else s1, 0, 0.014, y, y + 0.035, dim(col, 0.78), '')
    # to the street
    f = front(m(12.07, 20.41), m(49.32, 20.41), RT(20.4), PAN, 1); L = f.L; y = f.yg(15); f.zone(f.y0, y + 0.3, 0x85817c, 'concrete'); lines(f, y + 1.15, 56.4)
    for i in range(6): f.win(5.0 + 2.05 * i, 1.95, y + 2.55, y + 3.6, panes=(2, 1), frame=FR, sill=None, depth=0.1)
    f.door(22.4, 1.1, y + 0.05, y + 2.15, col=0x6d6b6f, leaves=1, depth=0.06); f.zone(y + 0.3, RT(20.4), dim(PAN, 1.12), 'metal', s0=L - 6.2, s1=L); lines(f, y + 0.8, 56.4, 0.5, L - 6.2, L, dim(PAN, 1.12))
    for s in np.arange(6.0, L - 6.3, 6.1): f.box('metal', s - 0.02, s + 0.02, 0, 0.016, y + 0.3, 56.5, dim(PAN, 0.72), 'tb')
    f.pipe(0.7, y, 56.4, FR); f.pipe(L - 6.4, y, 56.4, FR); f.pipe(L - 0.3, y, 56.4, FR); f.box('metal', 14.6, 17.0, 0, 0.1, y + 3.8, y + 4.7, WH, ''); f.done()
    # its ends: white where the hall was made longer, grey behind; the wall over the entrance
    f = front(m(49.33, 20.41), m(49.33, 8.02), [(0, RT(20.4)), (12.39, R0)], WH, 2, 'plaster'); y = f.yg(6); f.plinth(0.35, 0x8d8a86, 0.03, 'concrete'); f.done()
    f = front(m(49.33, 8.02), m(44.7, 8.02), R0, dim(WH, 0.96), 3, 'plaster'); f.done()
    f = front(m(44.7, 8.02), m(44.7, -4.53), [(0, R0), (12.55, RT(-4.53))], DARK, 4); y = f.yg(6); lines(f, y + 0.6, 56.6, 1.0, col=DARK); f.box('metal', 6.2, 6.26, 0, 0.03, y, 57.5, dim(DARK, 0.75), 'tb'); f.done()
    f = front(m(44.7, -4.53), m(22.12, -4.53), RT(-4.53), DARK, 5); y = f.yg(6); lines(f, y + 0.6, 56.6, 1.0, col=DARK); f.door(12.0, 1.1, f.yg(12) + 0.1, f.yg(12) + 2.2, col=0x77757b, leaves=1, depth=0.06); f.done()
    f = front(m(12.65, 0.01), m(0.0, 0.01), RT(0), DARK, 6); y = f.yg(6); lines(f, y + 0.6, 57.2, 1.0, col=DARK); f.door(5.0, 2.4, f.yg(5) + 0.05, f.yg(5) + 2.7, col=0x8b8a90, leaves=2, kind='plank', depth=0.08); f.done()
    f = front(m(22.12, 0.01), m(12.65, 0.01), RT(0), DARK, 7); f.done(); f = front(m(22.12, -4.53), m(22.12, 0.0), [(0, RT(-4.53)), (4.53, RT(0))], DARK, 8); f.done()
    f = front(m(0.0, 0.0), m(0.0, 20.41), [(0, RT(0)), (8.0, R0), (20.41, RT(20.41))], PAN, 9); y = f.yg(5); f.zone(f.y0, y + 0.3, 0x85817c, 'concrete'); lines(f, y + 1.15, 57.4); f.box('metal', 5.4, 8.4, 0, 0.7, y + 0.15, y + 2.3, 0xe46f2c, 'b'); [f.box('metal', 5.42 + 0.6 * i, 5.45 + 0.6 * i, 0.7, 0.71, y + 0.2, y + 2.25, 0xb9521c, '') for i in range(1, 5)]; f.done()     # (the parcel lockers)
    f = front(m(0.0, 20.41), m(12.07, 20.41), RT(20.41), PAN, 16); f.done()
    # the coolers' yard behind
    f = front(m(22.13, -6.93), m(12.65, -6.94), 55.3, DARK, 10); y = f.yg(4); f.door(3.0, 2.6, y + 0.6, y + 3.2, col=0x9a999e, leaves=1, kind='plank', depth=0.1); f.done(); f = front(m(12.65, -6.98), m(12.65, 0.0), 55.3, DARK, 11); f.done(); f = front(m(22.13, -4.5), m(22.13, -6.93), 55.3, DARK, 12); f.done()
    flat(k, PL, Polygon([m(12.65, -6.94), m(22.13, -6.94), m(22.13, 0), m(12.65, 0)]), 55.3, 0x57555c, 0x4a4850, w=0.2, lip=0.2)
    for u, v, a, b, h in ((15.0, -3.6, 2.4, 2.2, 1.1), (18.6, -3.4, 2.2, 2.6, 1.3)): box(k, A, u - a / 2, u + a / 2, v - b / 2, v + b / 2, 55.1, 55.1 + h, 0xb7bcc0); [k.lathe('metal', *A.uv(u + q, v), [(0.42, 55.1 + h), (0.42, 55.2 + h), (0.38, 55.21 + h), (0.1, 55.12 + h)], 0x4b4a51, 12) for q in (-0.55, 0.55)]
    # the roof: two slopes, their eaves, a darker last bay
    E, t = 0.45, 0.16; y1 = lambda v: RT(v) + t
    plane(k, A, [(-0.35, 20.41 + E, y1(20.41 + E)), (45.0, 20.41 + E, y1(20.41 + E)), (45.0, 8, R0 + t), (-0.35, 8, R0 + t)], RF, 0.36, edges=(0, 3), gut=0x4a4850); plane(k, A, [(45.0, 20.41 + E, y1(20.41 + E)), (49.7, 20.41 + E, y1(20.41 + E)), (49.7, 8, R0 + t), (45.0, 8, R0 + t)], RF2, 0.36, edges=(0, 1), gut=0x4a4850)
    plane(k, A, [(-0.35, -E, y1(-E)), (22.12, -E, y1(-E)), (22.12, 8, R0 + t), (-0.35, 8, R0 + t)], RF, 0.36, edges=(0, 3), gut=0x4a4850); plane(k, A, [(22.12, -4.53 - E, y1(-4.53 - E)), (45.05, -4.53 - E, y1(-4.53 - E)), (45.05, 8, R0 + t), (22.12, 8, R0 + t)], RF, 0.36, edges=(0, 1, 3), gut=0x4a4850)
    hips(k, PL, [((*m(-0.35, 8), R0), (*m(49.7, 8), R0))], dim(RF, 0.92), w=0.24, lift=t + 0.04)
    for u, v in ((8.0, 10.4), (23.5, 10.6), (39.0, 10.4), (16.0, 3.6), (31.0, 0.6), (18.0, 6.2)): skylight(k, A, u, v, y1(v))
    for u, v in ((16.0, 17.6), (34.0, 17.4), (28.0, 5.0), (36.5, 1.5), (39.0, 1.0), (24.5, 14.6)): cowl(k, A, u, v, y1(v))
    # the glazed corner: dark panels and glass under the blue fascia that stands out all round it
    CU, CV0, CV1, U1 = -1.78, 10.78, 21.53, 12.07; Y0, Y1 = 54.35, 56.6
    f = front(m(CU, CV0), m(CU, CV1), Y0 + 0.2, FR, 13, lit=0.0); y = f.yg(5) + 0.04; f.shop(5.0, 7.4, y, y + 2.62, nx=5, frame=FR, riser=0.1, trans=0.86, lit=True, depth=0.16); f.done(rows=())
    f = front(m(CU, CV1), m(U1, CV1), Y0 + 0.2, FR, 14, lit=0.0); y = f.yg(5) + 0.04; f.shop(2.6, 3.6, y, y + 2.62, nx=3, frame=FR, riser=0.1, trans=0.86, lit=True, depth=0.16); f.shop(6.0, 2.5, y - 0.02, y + 2.62, nx=2, frame=FR, riser=0.02, trans=0.86, lit=True, depth=0.3); f.shop(9.5, 3.4, y, y + 2.62, nx=3, frame=FR, riser=0.1, trans=0.86, lit=True, depth=0.16)
    f.box('metal', 4.42, 4.72, 0, 0.03, y, y + 2.62, FR, ''); words(f, 7.3, y + 1.6, 0.24, [('8-22', WH)], o=0.03); f.done(rows=()); f = front(m(U1, CV1), m(U1, 20.36), Y0 + 0.2, FR, 15); f.done()
    o = 0.75; B = [(CU - o, CV0 - 0.05), (CU - o, CV1 + o), (U1 + 0.45, CV1 + o), (U1 + 0.45, 20.6)]; q = lambda i: m(*B[i])
    F = [Front(k, PL.uv(a), PL.uv(b), Y1, Y0, BLUE, part='metal', proud=0.0, seed=20 + i, lit=0.0, yg=lambda s: Y0) for i, (a, b) in enumerate(((q(0), q(1)), (q(1), q(2)), (q(2), q(3))))]
    for f, s, sx in ((F[0], 4.3, 8.9), (F[1], 6.4, 11.4)):
        words(f, s, Y0 + 0.62, 1.12, [('MA', WH), ('X', RED), ('IMA', WH)], gap=0.04); e = Kit(k.y0, 5); c, sn = math.cos(0.12), math.sin(0.12); e.face('metal', [(a * c - b * sn, 0, a * sn + b * c) for a, b in ((-0.42, -0.62), (0.42, -0.62), (0.42, 0.62), (-0.42, 0.62))], WH, (0, 1, 0), lit=True); text(e, 'X', 0, 0.02, -0.42, 0.84, RED, part='metal'); lay(k, e, f.P(sx, 0.05, 0)[:2], f.d, Y0 + 1.15)
    for f in F: f.done()
    k.face('metal', [(*PL.uv(p), Y1) for p in (q(0), q(1), q(2), q(3), m(0.2, 20.6), m(0.2, CV0))], 0x57555c, (0, 0, 1)); k.face('plaster', [(*PL.uv(p), Y0) for p in (q(0), q(1), m(U1 + 0.45, CV1 + o), m(U1 + 0.45, CV1), m(CU, CV1), m(CU, CV0))], 0xc9c6c0, (0, 0, -1), lit=True)
    # before it: flower tubs of concrete, hoops for the bicycles
    for u, v in ((-6.0, 12.5), (-6.4, 14.6), (4.0, 27.2), (7.4, 27.0), (-5.0, 24.4)):
        c = A.uv(u, v); y = M.ground(*m(u, v)); k.lathe('concrete', *c, [(0.34, y - 0.1), (0.55, y + 0.12), (0.62, y + 0.45), (0.5, y + 0.46), (0.48, y + 0.36)], 0xa9a49a, 12)
        for i in range(14): a = 2.4 * i; r = 0.42 * math.sqrt((i + 0.5) / 14); p = (c[0] + r * math.cos(a), c[1] + r * math.sin(a)); k.lathe('plaster', *p, [(0.02, y + 0.34), (0.13, y + 0.5), (0.1, y + 0.62), (0.01, y + 0.66)], (0xc94f7a, 0xd96a8c, 0x6f8a52, 0xb93d5e)[i % 4], 5)
    for i in range(5):
        u = -1.0 + 1.1 * i; a, b = A.uv(u, 24.6), A.uv(u, 25.4); y = M.ground(*m(u, 25)); k.tube('metal', [(*a, y - 0.1), (*a, y + 0.72), (*A.uv(u, 24.72), y + 0.82), (*A.uv(u, 25.28), y + 0.82), (*b, y + 0.72), (*b, y - 0.1)], 0.028, 0xb4b8bb, 6)
    PL.house(5063, 16031.6, 3168.9, PAN, hide=True); PL.bare(16000, 3135, 16060, 3198); k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ Grossi on the square: a long cream hall of big panels under grey sheets, a hipped pavilion the hall's whole
# width over the entrance at the south end and a slimmer, taller one at the north
def grossi():
    X, Z = 15757.0, 2562.0; G = 51.2; PL = place.Place('tapa-grossi', (X, Z), G); k = Kit(PL.y0, 221); A = Axes(PL, (15740.0, 2539.79), (0.181, 0.9835)); m = A.map
    W, RF, RED, FR, TW, WH = 0xefe9da, 0x8b919b, 0xc9402f, 0x4a4b53, 0xd6cdbf, 0xf6f3ea; EV, RG, U1, V1 = 59.3, 61.45, 51.05, -26.95; UP, VT0, VT1, EP, ET = 37.6, -4.7, -21.2, 61.75, 64.45
    def front(a, b, top, seed, col=W, **o): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=o.pop('lit', 0.1), part=o.pop('part', 'plaster'), **o)
    def joints(f, y, y1, s0=0.0, s1=None, wide_=6.1):
        s1 = f.L if s1 is None else s1
        for q in np.arange(y + 1.6, y1 - 0.4, 1.2): f.box('plaster', s0, s1, 0, 0.012, q, q + 0.03, dim(W, 0.82), '')
        for s in np.arange(s0 + wide_, s1 - 1.0, wide_): f.box('plaster', s - 0.015, s + 0.015, 0, 0.012, y + 0.4, y1 - 0.2, dim(W, 0.82), 'tb')
    def tall(f, s, y, w=1.5): f.win(s, w, y + 3.0, y + 7.2, panes=(2, 4), frame=FR, sill=0xc9c4b8, depth=0.14, tone=None)
    o = dict(frame=PVC, sill=0xc9c4b8, depth=0.12)
    # the two long sides, the south pavilion's walls in them
    top = [(0, EV), (UP, EV), (UP + 0.01, EP), (U1, EP)]
    f = front(m(0, 0), m(U1, 0), top, 1); y = f.yg(20); f.plinth(0.45, 0x8f8b86, 0.04, 'concrete'); joints(f, y, EV, 0, UP); joints(f, y, EP, UP, U1, 20); tall(f, UP + 2.4, y); f.win(U1 - 4.0, 1.3, y + 1.0, y + 2.0, panes=(2, 1), **o)
    for s in (0.3, 7.6, 15.0, 22.6, 30.2, UP - 0.3): f.pipe(s, y, EV - 0.15, 0x7b7f86)
    f.pipe(U1 - 0.3, y, EP - 0.2, 0x7b7f86); [f.win(s, 1.5, yy, yy + 1.35, panes=(2, 1), **o) for s in (4.0,) for yy in (y + 1.0, y + 4.3)]; f.door(11.0, 1.1, y + 0.1, y + 2.2, col=0x8d9096, leaves=1); f.done()
    f = front(m(U1, V1), m(0, V1), [(0, EP), (U1 - UP, EP), (U1 - UP + 0.01, EV), (U1, EV)], 2); y = f.yg(20); P = U1 - UP; f.plinth(0.45, 0x8f8b86, 0.04, 'concrete'); joints(f, y, EP, 0, P, 20); joints(f, y, EV, P, U1)
    tall(f, 2.6, y); f.sign(8.6, y + 6.5, 'Grossi', 1.15, 0x2a2930, depth=0.08, lit=True); f.box('metal', 6.4, 10.8, 0, 0.1, y + 5.35, y + 6.1, RED, 'b', lit=True); f.sign(8.6, y + 5.5, 'TOIDUKAUBAD', 0.42, WH, o=0.1, depth=0.02, lit=True)
    f.box('metal', 12.3, 18.6, 0, 0.8, y + 0.1, y + 2.35, 0xe46f2c, 'b'); [f.box('metal', 12.9 + 0.6 * i, 12.93 + 0.6 * i, 0.8, 0.81, y + 0.15, y + 2.3, 0xb9521c, '') for i in range(9)]     # (the parcel lockers)
    [f.win(U1 - 11.0, 1.45, yy, yy + 1.35, panes=(2, 1), **o) for yy in (y + 1.2, y + 4.4)]; tall(f, U1 - 3.2, y, 1.6); f.door(U1 - 3.2, 1.5, y + 0.08, y + 2.3, col=0x54555d, leaves=2, light=0.7); [f.pipe(s, y, EV - 0.15, 0x7b7f86) for s in (P + 0.3, P + 9.0, P + 18.0, P + 27.5, U1 - 0.3)]; f.pipe(0.3, y, EP - 0.2, 0x7b7f86); f.done()
    # the north end: the tower's wall stands in it
    f = front(m(0, V1), m(0, 0), [(0, EV), (V1 * -1 + VT1, EV + 0.86), (V1 * -1 + VT1 + 0.01, ET), (V1 * -1 + VT0, ET), (V1 * -1 + VT0 + 0.01, EV + 0.7), (-V1, EV)], 3); y = f.yg(14); f.plinth(0.45, 0x8f8b86, 0.04, 'concrete'); joints(f, y, EV); [f.win(s, 1.3, y + 9.2, y + 11.6, panes=(2, 2), **o) for s in (10.6, 13.9, 17.2)]; [f.win(s, 1.3, y + 4.6, y + 6.2, panes=(2, 1), **o) for s in (10.6, 13.9, 17.2)]
    for s in (13.0, 17.6): f.door(s, 1.6, y + 0.1, y + 2.4, col=0x6b6d75, leaves=2, light=0.4); f.box('metal', s - 1.2, s + 1.2, 0, 1.3, y + 2.75, y + 2.87, 0x7f838b, '')
    f.win(24.0, 1.4, y + 1.0, y + 2.4, panes=(2, 1), **o); f.done()
    # the tower's other walls over the roof, the north side of the pavilion
    Yr = lambda v: EV + (RG - EV) * (1 - abs(v - V1 / 2) / (-V1 / 2)); pl = lambda P_, n: k.face('plaster', [(*A.uv(u, v), y) for u, v, y in P_], TW, n)
    for v, s in ((VT0, 1), (VT1, -1)): pl([(0, v, Yr(v) - 0.2), (13.9, v, Yr(v) - 0.2), (13.9, v, ET), (0, v, ET)], (*(A.E * s), 0))
    pl([(13.9, VT0, Yr(VT0) - 0.2), (13.9, V1 / 2, RG - 0.1), (13.9, VT1, Yr(VT1) - 0.2), (13.9, VT1, ET), (13.9, VT0, ET)], (*A.D, 0)); pl([(UP, 0, EV), (UP, V1 / 2, RG), (UP, V1, EV), (UP, V1, EP), (UP, 0, EP)], (*(-A.D), 0))
    # the south end: glass behind a red frame under a deep canopy
    f = front(m(U1, 0), m(U1, V1), EP, 4, lit=0.3); y = f.yg(13); f.plinth(0.45, 0x8f8b86, 0.04, 'concrete'); joints(f, y, EP, 0, f.L, 40); S0, S1 = 6.4, 21.2; f.zone(y - 0.2, y + 6.6, RED, 'metal', s0=S0, s1=S1)
    f.shop(10.2, 5.8, y + 0.04, y + 3.2, nx=5, frame=FR, riser=0.06, trans=0.82, lit=True); f.shop(17.4, 5.8, y + 0.04, y + 3.2, nx=5, frame=FR, riser=0.06, trans=0.82, lit=True); f.box('metal', S0, S0 + 0.3, 0, 0.35, y, y + 6.6, RED, 'b'); f.box('metal', S1 - 0.3, S1, 0, 0.35, y, y + 6.6, RED, 'b'); f.box('metal', S0, S1, 0, 0.35, y + 6.3, y + 6.6, RED, '')
    f.box('metal', S0 + 0.5, S1 - 0.5, 0.0, 4.8, y + 3.5, y + 3.85, 0xa9adb3, ''); [f.box('metal', s - 0.07, s + 0.07, 4.4, 4.54, y - 0.1, y + 3.5, FR, 'tb') for s in (S0 + 1.0, 13.8, S1 - 1.0)]; f.sign(13.8, y + 4.9, 'Grossi', 1.0, WH, depth=0.06, lit=True); f.box('metal', 11.9, 15.7, 0, 0.05, y + 4.2, y + 4.75, WH, 'b'); f.sign(13.8, y + 4.31, 'TOIDUKAUBAD', 0.32, RED, o=0.05, depth=0.02, lit=True); f.done()
    # the roofs
    t, E = 0.14, 0.45; sl = (RG - EV) / (-V1 / 2); yo = EV - sl * E + t
    for v0, vt in ((E, VT0), (V1 - E, VT1)): plane(k, A, [(-0.4, v0, yo), (13.9, v0, yo), (13.9, vt, Yr(vt) + t), (-0.4, vt, Yr(vt) + t)], RF, 0.55, edges=(0, 3), gut=0x7b7f86); plane(k, A, [(13.9, v0, yo), (UP, v0, yo), (UP, V1 / 2, RG + t), (13.9, V1 / 2, RG + t)], RF, 0.55, edges=(0,), gut=0x7b7f86)
    hips(k, PL, [((*m(13.9, V1 / 2), RG), (*m(UP, V1 / 2), RG))], dim(RF, 1.08), w=0.26, lift=t + 0.04)
    um = (UP + U1) / 2; sheetroof(k, PL, [m(UP, 0), m(U1, 0), m(U1, V1), m(UP, V1)], ((*m(um, -7.2), 65.9), (*m(um, V1 + 7.2), 65.9)), EP, RF, over=0.55, pitch=0.55, gut=0x7b7f86, soffit=0xe2ddd0)
    sheetroof(k, PL, [m(0, VT0), m(13.9, VT0), m(13.9, VT1), m(0, VT1)], ((*m(6.95, -11.9), 67.6), (*m(6.95, -14.0), 67.6)), ET, RF, over=0.5, pitch=0.55, gut=0x7b7f86, soffit=0xe2ddd0)
    box(k, A, 10.0, 11.9, -20.0, -18.6, 64.9, 67.3, 0x4d4e56); box(k, A, 9.9, 12.0, -20.1, -18.5, 67.3, 67.4, 0x3c3d44)
    for u, v in ((18.5, -12.6), (26.5, -14.6), (28.2, -12.2), (22.0, -20.0), (33.0, -6.0)): cowl(k, A, u, v, Yr(v) + t, 0.75, 0.2)
    for u, v in ((um - 2.4, -10.0), (um - 2.4, -12.0), (um + 2.0, -18.0)): cowl(k, A, u, v, 64.9, 0.6, 0.16)
    # the porch for the bottle machine, the bins' green hood by it
    q = [m(-4.1, -25.4), m(-4.1, -16.6), m(0, -16.6), m(0, -25.4)]
    for i, (a, b) in enumerate(((q[3], q[0]), (q[0], q[1]), (q[1], q[2]))):
        f = front(a, b, 54.0, 10 + i); y = f.yg(1)
        if i == 1: f.shop(3.0, 4.2, y + 0.06, y + 2.2, nx=4, frame=FR, riser=0.1, lit=True); f.box('metal', 0.8, 8.0, 0, 0.06, 53.35, 53.85, WH, 'b'); f.sign(4.4, 53.47, 'TAARAAUTOMAAT', 0.27, 0x2f62a8, o=0.06, depth=0.02, lit=True)
        f.done()
    flat(k, PL, Polygon(q), 54.0, 0x6f727a, 0x7f838b, w=0.2, lip=0.15)
    PL.house(5087, 15757.9, 2562.4, W, hide=True); PL.bare(15730, 2528, 15788, 2602); k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ Coop Konsum: an L of dark panels with rows of pale diamonds over them, glass under a deep band at the west front
# and round its south corner, thirteen roof lights; its blue cube on a pole at the crossing
def konsum():
    X, Z = 15982.0, 2508.0; PL = place.Place('tapa-konsum', (X, Z), 51.0); k = Kit(PL.y0, 231); A = Axes(PL, (15946.78, 2484.27), (0.991, 0.133)); m = A.map
    COL, LINE, FR, WH, BLUE, T, U, V, U1, V1 = 0x6b6e77, 0xb4b9c0, 0x2f3036, 0xf4f3ee, 0x2f7ec4, 56.95, 79.15, 48.1, 51.6, 15.45; CO, SO = 17.0, 8.0          # (the glass begins at CO on the front, ends at SO on the south side)
    def front(a, b, top, seed, col=COL, **o): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=o.pop('lit', 0.0), part='metal', **o)
    def diamonds(f, s0, s1, y0, y1, w=5.9):
        n = max(1, round((s1 - s0) / w)); w = (s1 - s0) / n; ym, h = (y0 + y1) / 2, (y1 - y0) / 2; N = f.dirs()[0]
        for i in range(n):
            c = s0 + w * (i + 0.5)
            for r, t in ((0.98, 0.13), (0.72, 0.09), (0.42, 0.09)):
                for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1)):           # (each side a band of its own from the tip above or below to the one beside)
                    p, q = (c, ym + b * h * r), (c + a * w / 2 * r, ym); f.quad('metal', [(p[0], 0.014, p[1]), (q[0], 0.014, q[1]), (q[0] - a * t * 1.25, 0.014, q[1]), (p[0], 0.014, p[1] - b * t * 1.25)], LINE, N)
            for a, b in ((0, 0.16), (0.16, 0), (0, -0.16), (-0.16, 0)): x, y = c + a * 3.2, ym + b * 3.2; f.quad('metal', [(x - 0.16, 0.014, y), (x, 0.014, y - 0.2), (x + 0.16, 0.014, y), (x, 0.014, y + 0.2)], LINE, N)
    def base(f, s0=0.0, s1=None): y = f.yg(f.L / 2); f.zone(f.y0, y + 0.3, 0x86848a, 'concrete', s0=s0, s1=s1); return y
    # the north side, the ends of the long wing, the yard
    f = front(m(U, 0.05), m(0, 0.05), T, 1); y = base(f); diamonds(f, 0.6, f.L - 0.6, y + 0.6, T - 0.35); f.done()
    f = front(m(U, V1), m(U, 0.05), T, 2); y = base(f); diamonds(f, 0.8, f.L - 0.8, y + 0.6, T - 0.35, 6.9); f.done()
    f = front(m(U1, V1), m(U, V1), T, 3); y = base(f); diamonds(f, 0.6, 18.4, y + 3.3, T - 0.35, 4.4); f.door(21.4, 3.0, y + 0.1, y + 3.1, col=0xc9ccd0, leaves=1, kind='plank', depth=0.08); f.door(25.0, 1.1, y + 0.1, y + 2.3, col=0xc9ccd0, leaves=1, depth=0.06); f.box('concrete', 0, 18.0, 0, 1.6, y - 0.3, y + 0.16, 0xc9c6bd, ''); f.done()
    f = front(m(U1, V), m(U1, V1), T, 4); y = base(f); diamonds(f, 0.6, f.L - 0.6, y + 3.3, T - 0.35, 5.4); f.box('concrete', 0, f.L, 0, 1.9, y - 0.3, y + 0.16, 0xc9c6bd, '')
    for s in (6.0, 13.0): f.door(s, 3.0, y + 0.2, y + 3.1, col=0xc9ccd0, leaves=1, kind='plank', depth=0.08)
    f.door(20.0, 1.1, y + 0.2, y + 2.3, col=0xc9ccd0, leaves=1, depth=0.06); f.box('metal', 3.6, 15.4, 0, 1.7, y + 3.25, y + 3.4, 0x3c3e45, ''); f.done()
    f = front(m(SO, V), m(U1, V), T, 5); y = base(f); diamonds(f, 0.7, f.L - 0.7, y + 0.6, T - 0.35); f.done()
    # the glass under its band: the wall stands 2 m back, posts at the band's edge
    f = front(m(0, 0.05), m(0, CO), T, 6); y = base(f); diamonds(f, 0.7, f.L - 0.4, y + 0.6, T - 0.35, 5.3); f.done(); IN, YB = 2.0, 54.35
    for a, b, i in ((m(0, CO), m(IN, CO), 7), (m(SO, V - IN), m(SO, V), 8)): f = front(a, b, YB, i); f.done()
    f = front(m(IN, CO), m(IN, V - IN), YB, 9, FR); L = f.L; y = f.yg(L / 2) + 0.03
    for s, w in ((3.4, 5.6), (9.4, 5.6), (15.4, 5.6), (24.0, 7.6)): f.shop(s, w, y, y + 3.0, nx=round(w / 1.3), frame=FR, riser=0.05, trans=0.85, lit=True, depth=0.14)
    f.box('metal', 18.4, 20.0, 0, 0.05, y, y + 3.0, BLUE, 'b'); f.done(rows=()); f = front(m(IN, V - IN), m(SO, V - IN), YB, 10, FR); f.shop(3.0, 5.4, y, y + 3.0, nx=4, frame=FR, riser=0.05, trans=0.85, lit=True, depth=0.14); f.done(rows=())
    f = Front(k, A.uv(0, CO), A.uv(0, V), T, YB, COL, part='metal', proud=0.02, seed=11, lit=0.0, yg=lambda s: YB); L = f.L; n = 62
    for i in range(n):                                                   # (the band: upright slats of two greys, in a zigzag)
        s = L * (i + 0.5) / n; t = abs(i % 12 - 6) / 6 * 0.9; f.box('metal', s - 0.09, s + 0.09, 0, 0.09, YB + 0.1 + t, YB + 0.1 + t + 1.35, LINE, '')
    f.box('metal', 3.0, 9.4, 0.05, 0.22, YB + 0.55, YB + 2.05, BLUE, ''); f.sign(6.2, YB + 0.85, 'coop', 1.05, WH, o=0.22, depth=0.06, lit=True); f.box('metal', 12.0, 20.6, 0.05, 0.22, YB + 0.55, YB + 2.05, BLUE, ''); f.sign(16.3, YB + 0.95, 'Ehituskeskus', 0.86, WH, o=0.22, depth=0.06, lit=True); f.box('metal', 23.0, 28.9, 0.05, 0.22, YB + 0.55, YB + 2.05, BLUE, ''); f.sign(26.0, YB + 0.95, 'Konsum', 0.86, WH, o=0.22, depth=0.06, lit=True); f.done(rows=())
    f = Front(k, A.uv(0, V), A.uv(SO, V), T, YB, COL, part='metal', proud=0.02, seed=12, lit=0.0, yg=lambda s: YB); f.box('metal', 1.0, 7.0, 0.05, 0.22, YB + 0.55, YB + 2.05, BLUE, ''); f.sign(4.0, YB + 0.85, 'coop', 1.05, WH, o=0.22, depth=0.06, lit=True); f.done(rows=())
    k.face('metal', [(*A.uv(u, v), YB) for u, v in ((0, CO), (IN, CO), (IN, V - IN), (SO, V - IN), (SO, V), (0, V))], 0xd6d4ce, (0, 0, -1), lit=True)
    for u, v in ((0.35, V - 0.35), (0.35, V - 8.5), (0.35, V - 16.5), (0.35, V - 24.5)): c = A.uv(u, v); y = M.ground(*m(u, v)); k.lathe('metal', *c, [(0.13, y - 0.2), (0.13, YB)], FR, 10)
    flat(k, PL, Polygon([m(0, 0.05), m(U, 0.05), m(U, V1), m(U1, V1), m(U1, V), m(0, V)]), T, 0x6d6f76, 0x3c3e45, w=0.25, lip=0.22)
    for u, v in ((8, 6), (22, 6), (37, 6), (52, 6), (68, 6), (8, 17), (22, 17), (37, 17), (8, 28), (22, 28), (8, 39), (22, 39), (40, 28)): skylight(k, A, u, v, T - 0.2, 1.5, 1.5, 0.5)
    for u, v, a, b, h in ((44.0, 38.0, 4.6, 1.3, 1.5), (42.0, 40.6, 2.4, 1.2, 1.3), (46.5, 29.5, 1.8, 1.4, 1.7)): box(k, A, u - a / 2, u + a / 2, v - b / 2, v + b / 2, T - 0.2, T + h, 0xc4c8cb)
    for u, v in ((35, 44), (38, 45.5), (41, 46), (33, 33), (14, 11.5), (30, 11.5), (45, 11.5), (60, 11.5), (14, 23), (30, 23)): cowl(k, A, u, v, T - 0.2, 0.6, 0.12)
    # the cube
    c = A.uv(-22.3, 47.2); y = M.ground(*m(-22.3, 47.2)); k.lathe('metal', *c, [(0.16, y - 0.2), (0.14, y + 6.0)], 0xb9bdc0, 10); a = 1.45; box(k, A, -22.3 - a, -22.3 + a, 47.2 - a, 47.2 + a, y + 6.0, y + 8.9, BLUE, skip=''); d, e = np.array(A.D), np.array(A.E)
    for w, n in ((e, d), (d, -e), (-e, -d), (-d, e)):
        t = Kit(k.y0, 5); text(t, 'coop', 0, 0.02, 1.55, 0.72, WH, part='metal'); text(t, 'Konsum', 0, 0.02, 1.05, 0.26, WH, part='metal'); text(t, 'Ehituskeskus', 0, 0.02, 0.62, 0.26, WH, part='metal'); lay(k, t, (c[0] + n[0] * a, c[1] + n[1] * a), (n[1], -n[0]), y + 6.0)
    # the yard's green hood over the bottles
    u, v = 74.0, 19.5; y = M.ground(*m(u, v)); box(k, A, u - 1.6, u + 1.6, v - 1.1, v + 1.1, y - 0.1, y + 1.5, 0x3f8a5c); box(k, A, u - 1.3, u + 1.3, v - 0.7, v + 0.7, y + 1.5, y + 1.95, 0x4f9a6c)
    PL.house(4998, 15982.7, 2511.6, COL, hide=True); PL.houses[-1]['reach'] = 62; PL.bare(15900, 2470, 16032, 2548); k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the department store of the seventies on Pikk ("meie"): two storeys with a row of glass right round the upper
# one, red letters on the white band between, a long low wing under a canopy along the street and a yellow one behind
def meie():
    X, Z = 15659.0, 2925.5; PL = place.Place('tapa-meie', (X, Z), 51.0); k = Kit(PL.y0, 241); A = Axes(PL, (15682.55, 2919.11), (-0.812, 0.584)); m = A.map
    CR, WH, RED, FR, YEL, BRN, T, LO = 0xe6ddc6, 0xf1efe8, 0xc63a3c, 0x3a3b42, 0xd9b565, 0x7a5a46, 59.2, 54.72
    def front(a, b, top, seed, col=CR, **o): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=o.pop('lit', 0.15), part=o.pop('part', 'plaster'), **o)
    def upper(f, s0, s1, w=2.55):                                          # the glass right round the upper floor, white bands over and under it
        f.box('metal', s0, s1, 0, 0.14, 58.0, T, WH, ''); f.box('metal', s0, s1, 0, 0.24, 54.15, 55.6, WH, ''); n = max(1, round((s1 - s0 - 0.3) / w)); w = (s1 - s0 - 0.3) / n
        for s in np.arange(s0, s1, 0.32): f.box('metal', s, s + 0.03, 0.14, 0.155, 58.05, T - 0.08, dim(WH, 0.86), 'tb')
        for i in range(n): f.win(s0 + 0.15 + w * (i + 0.5), w - 0.14, 55.75, 57.9, panes=(2, 1), frame=FR, sill=None, depth=0.12)
    def low(f, s0, s1, y):                                                # the shop windows under it with their red strip
        f.box('metal', s0, s1, 0, 0.12, y + 2.55, 54.1, RED, 'b'); n = max(1, round((s1 - s0) / 4.4)); w = (s1 - s0) / n; [f.shop(s0 + w * (i + 0.5), w - 0.35, y + 0.15, y + 2.5, nx=3, frame=FR, riser=0.35, rc=0x8e3a38, trans=0.82, lit=True, depth=0.18) for i in range(n)]
    # the end on the crossing, and the street's side of the two storeys
    f = front(m(0, 0), m(0, 18.6), T, 1); L = f.L; y = f.yg(9); upper(f, 0.0, L); low(f, 0.3, L - 0.3, y); words(f, L * 0.6, 54.42, 1.0, [('meie', RED)], o=0.24, depth=0.12); words(f, 3.2, 54.6, 0.55, [('KESKUS', 0x3b3a42)], o=0.24, depth=0.04)
    [f.sign(s, y + 2.72, 'meie', 0.34, WH, o=0.12, depth=0.02, lit=True) for s in (3.4, 9.3, 15.2)]; f.done(rows=())
    f = front(m(0, 18.6), m(14.93, 18.6), T, 2); L = f.L; y = f.yg(7); upper(f, 0.0, L); low(f, 0.3, L - 0.3, y); words(f, 5.0, 54.62, 0.5, [('KAUBAMAJA', 0x8c3a3a)], o=0.24, depth=0.04); f.done(rows=())
    # the two storeys over the low parts
    f = front(m(14.93, 18.6), m(27.66, 18.6), T, 3); f.done(rows=()); f = front(m(27.66, 18.6), m(27.66, -3.85), T, 4); L = f.L
    for i in range(9): f.win(1.6 + 2.35 * i, 1.7, 56.1, 57.5, panes=(2, 1), frame=FR, sill=0xb9b4a8, depth=0.12)
    f.done(rows=()); f = front(m(27.66, -3.85), m(14.71, -3.85), T, 5); y = f.yg(6); [f.win(s, 1.6, yy, yy + 1.4, panes=(2, 1), frame=FR, sill=0xb9b4a8, depth=0.12) for s in (2.2, 4.4, 9.6) for yy in (y + 1.3, y + 5.0)]; f.door(7.0, 1.3, y + 0.2, y + 2.3, col=0x8a7d70, leaves=2); f.done()
    f = front(m(14.71, -3.85), m(14.71, 0), T, 6); f.done(); f = front(m(14.71, 0), m(8.63, 0), T, 7); f.done(rows=()); f = front(m(8.63, 0), m(0, 0), T, 8); y = f.yg(4); upper(f, 5.6, 8.65); [f.win(s, 1.5, 56.0, 57.4, panes=(2, 1), frame=FR, sill=0xb9b4a8, depth=0.12) for s in (1.6, 3.9)]; f.door(3.0, 1.5, y + 0.1, y + 2.4, col=0x8a7d70, leaves=2); f.done()
    # the little rooms and the bay for goods behind
    for i, (a, b, t) in enumerate((((8.63, 0), (8.63, -4.06), 54.76), ((14.71, -8.72), (19.2, -8.72), 54.9), ((14.71, -4.06), (14.71, -8.75), 54.9), ((19.2, -8.73), (19.2, -3.8), 54.9))): f = front(m(*b), m(*a), t, 20 + i); f.done()
    f = front(m(14.7, -4.08), m(8.63, -4.08), 54.76, 24); f.door(3.0, 2.4, f.yg(3) + 0.6, f.yg(3) + 3.0, col=0x9b9489, leaves=2, kind='plank'); f.done()
    flat(k, PL, Polygon([m(8.63, 0), m(14.71, 0), m(14.71, -4.08), m(8.63, -4.08)]), 54.76, 0x6d6b70, WH, w=0.2, lip=0.15); flat(k, PL, Polygon([m(14.71, -3.85), m(19.2, -3.85), m(19.2, -8.73), m(14.71, -8.73)]), 54.9, 0x6d6b70, WH, w=0.2, lip=0.15)
    # the wing along the street: a wall of dark boards, glass and a door under the canopy
    f = front(m(14.93, 21.4 - 1.5), m(42.92, 21.4 - 1.5), LO, 9, BRN, part='wood'); L = f.L; y = f.yg(10); f.shop(7.0, 7.6, y + 0.1, y + 2.75, nx=8, frame=FR, riser=0.3, trans=0.8, lit=True, depth=0.14); f.door(1.8, 1.9, y + 0.08, y + 2.5, col=0x4a3b38, leaves=2, light=0.7, depth=0.2); f.box('metal', 0.2, 3.4, 0, 0.06, y + 2.6, y + 3.05, RED, '')
    for s in np.arange(11.6, L - 0.2, 0.42): f.box('wood', s, s + 0.03, 0, 0.012, y + 0.3, LO - 0.6, dim(BRN, 0.7), 'tb')
    f.done(rows=()); box(k, A, 14.9, 43.3, 19.2, 21.9, LO - 0.72, LO + 0.12, WH, skip=''); w = Front(k, A.uv(14.9, 21.9), A.uv(43.3, 21.9), LO + 0.12, LO - 0.72, WH, part='metal', proud=0.012, seed=30, lit=0, yg=lambda s: LO - 0.72)
    for s in np.arange(0.2, w.L, 0.3): w.box('metal', s, s + 0.03, 0, 0.012, LO - 0.68, LO + 0.08, dim(WH, 0.86), 'tb')
    words(w, 3.6, LO - 0.1, 0.85, [('meie', RED)], o=0.02, depth=0.12); w.done(rows=())
    f = front(m(42.92, 21.35), m(42.92, 17.93), LO, 10, BRN, part='wood'); f.done(rows=()); f = front(m(42.92, 17.93), m(41.42, 17.93), LO, 11); f.done(); f = front(m(41.42, 17.93), m(41.42, 11.63), LO, 12); f.win(3.0, 1.4, f.yg(3) + 1.4, f.yg(3) + 2.5, panes=(2, 1), frame=FR); f.done()
    f = front(m(41.41, 11.63), m(27.65, 11.63), LO, 13); y = f.yg(6); [f.win(s, 1.3, y + 1.2, y + 2.4, panes=(2, 1), frame=FR) for s in (3.0, 9.5)]; f.door(6.0, 1.0, y + 0.1, y + 2.2, col=0x8a7d70, leaves=1); f.done()
    flat(k, PL, Polygon([m(27.66, 11.63), m(41.42, 11.63), m(41.42, 17.93), m(42.92, 17.93), m(42.92, 21.35), m(14.93, 21.35), m(14.93, 18.6), m(27.66, 18.6)]), LO, 0x5f5d63, WH, w=0.2, lip=0.12)
    # the yellow wing with its coolers and the chimney's foot
    f = front(m(27.69, 2.25), m(42.4, 2.25), 54.75, 14, YEL); L = f.L; y = f.yg(6); [f.door(s, 2.0, y + 0.7, y + 2.9, col=0xd4d3cc, leaves=2, kind='plank') for s in (5.0, 10.6)]; f.box('concrete', 3.0, 12.4, 0, 1.4, y - 0.4, y + 0.66, 0xa9a49b, ''); f.done(); f = front(m(42.4, 2.25), m(42.4, -3.87), 54.75, 15, YEL); f.win(3.0, 1.3, f.yg(3) + 1.2, f.yg(3) + 2.4, panes=(2, 1), frame=FR); f.done()
    f = front(m(42.4, -3.86), m(19.2, -3.86), 54.85, 16, YEL); y = f.yg(6); [f.win(s, 1.3, y + 1.3, y + 2.5, panes=(2, 1), frame=FR) for s in (2.6, 6.0, 9.4, 12.8)]; f.done(); flat(k, PL, Polygon([m(27.66, 2.25), m(42.4, 2.25), m(42.4, -3.86), m(27.66, -3.86)]), 54.8, 0x5f5d63, WH, w=0.2, lip=0.12); box(k, A, 34.0, 37.0, -1.4, -0.3, 54.7, 55.8, 0xc4c8cb)
    chimney(k, PL, *m(28.3, -4.6), M.ground(*m(28.3, -4.6)) - 0.3, 64.6, 0.85, 0.85, col=0xb9b1a2, turn=tuple(A.D))
    # the roof with its long shafts and the lit sign over the crossing
    flat(k, PL, Polygon([m(0, 0), m(0, 18.6), m(27.66, 18.6), m(27.66, -3.85), m(14.71, -3.85), m(14.71, 0)]), T, 0x57555b, WH, w=0.3, lip=0.15); box(k, A, 16.6, 17.8, 5.6, 8.6, T - 0.1, T + 0.95, 0x8d8a86); box(k, A, 16.4, 17.6, -3.2, 0.2, T - 0.1, T + 0.9, 0x8d8a86); box(k, A, 0.7, 1.5, 11.6, 16.4, T - 0.1, T + 0.5, 0x8d8a86)
    for u, v in ((8, 6), (8, 9), (22, 12), (12, 14)): cowl(k, A, u, v, T - 0.1, 0.55, 0.16)
    s = Front(k, A.uv(0.5, 9.6), A.uv(0.5, 15.6), 61.35, 59.6, RED, part='metal', proud=0.0, seed=31, lit=0, yg=lambda s: 59.6); s.box('metal', 4.3, 6.0, 0, 0.02, 59.6, 61.35, 0xe8a33a, ''); s.sign(2.2, 60.05, 'meie', 0.8, WH, o=0.02, depth=0.03, lit=True); s.done(rows=()); box(k, A, 0.51, 0.8, 9.6, 15.6, 59.6, 61.35, 0x6d3a3a); [box(k, A, 0.55, 0.65, v, v + 0.1, T - 0.1, 59.6, FR) for v in (10.4, 12.6, 14.8)]
    PL.house(5074, 15658.9, 2925.5, CR, hide=True); PL.bare(15630, 2895, 15690, 2952); k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the town hall: three white storeys, slim double piers between the windows on the street, a hipped roof of dark
# sheets with a small gable over the door
def linn():
    X, Z = 15767.0, 2811.0; PL = place.Place('tapa-linn', (X, Z), 50.6); k = Kit(PL.y0, 251); A = Axes(PL, (15762.12, 2796.78), (-0.205, 0.9788)); m = A.map
    WH, FR, RF, PIER, SILL, EV = 0xefeae0, 0x43342f, 0x57535a, 0xe6dcc4, 0xc9c1b2, 61.4; L, W, A0, A1, D1 = 25.84, -13.79, 7.67, 12.32, -18.48
    def front(a, b, top, seed, col=WH): return PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=0.2, part='plaster')
    o = dict(panes=(2, 1), frame=FR, sill=SILL, depth=0.2, fw=0.08); YF = (51.75, 55.35, 58.75); H = (2.1, 2.0, 1.9)
    def axis(f, s, w=1.45, rows=(0, 1, 2)): [f.win(s, w, YF[i], YF[i] + H[i], **o) for i in rows]
    # the street
    f = front(m(0, 0), m(L, 0), EV, 1); y = f.yg(12); f.plinth(0.75, 0xa79f92, 0.08, 'rubble'); S = (1.9, 5.3, 8.7, 17.2, 20.6, 24.0); [axis(f, s) for s in S]
    for s in (0.25, 3.6, 7.0, 10.4, 15.5, 18.9, 22.3, L - 0.25):
        for q in (-0.17, 0.17): f.box('plaster', s + q - 0.09, s + q + 0.09, 0, 0.09, y + 0.75, 54.35, PIER, 'b'); f.box('plaster', s + q - 0.09, s + q + 0.09, 0, 0.09, 54.75, EV - 0.35, PIER, '')
    f.string(-0.05, L + 0.05, 54.38, PIER, h=0.34, p=0.16); f.cornice(-0.05, L + 0.05, EV - 0.42, PIER, h=0.42, p=0.32)
    f.door(12.95, 1.9, y + 0.35, y + 2.9, col=0x5a4238, leaves=2, light=0.4, depth=0.3, case=0.14, cc=PIER, steps=2); f.box('metal', 11.3, 14.6, 0, 1.5, y + 3.2, y + 3.5, 0x6a6460, ''); f.win(12.95, 1.0, 55.2, 60.2, panes=(2, 5), frame=FR, sill=SILL, depth=0.2)
    [f.pipe(s, y + 0.1, EV - 0.3, 0xc8c2b4) for s in (0.75, L - 0.75)]
    for j, s in enumerate((21.9, 22.7)):                                  # (two flags on slanted poles over the string course)
        p = f.P(s, 0.05, 55.15); d = np.array((*f.n, 0.0)); q = np.array(p) + d * 1.9 + np.array((0, 0, 2.6)); k.tube('metal', [p, tuple(q)], 0.028, 0xe8e6e0, 5); a = np.array(p) + (q - p) * 0.98; b = np.array(p) + (q - p) * 0.42; dr = np.array((f.d[0] * 0.25, f.d[1] * 0.25, -1.15))
        for i, c in enumerate(((0x3f72b8, 0x26252b, 0xf2f0ea), (0xf2f0ea, 0x4a8a58, 0x3f72b8))[j]):
            u, v = a + (b - a) * 0.0, a + (b - a) * 1.0; t0, t1 = i / 3, (i + 1) / 3; Q = [u + dr * t0, v + dr * t0, v + dr * t1, u + dr * t1]
            for g in (1, -1): k.face('plaster', [tuple(r + np.array((f.d[0], f.d[1], 0)) * 0.006 * g) for r in Q], c, (f.d[0] * g, f.d[1] * g, 0), lit=True)
    f.done()
    # the ends, the back with its narrow wing
    f = front(m(0, W), m(0, 0), EV, 2); f.plinth(0.75, 0xa79f92, 0.08, 'rubble'); [axis(f, s, 1.3) for s in (6.1, 8.7)]; f.box('plaster', 0, f.L, 0, 0.1, EV - 0.3, EV, PIER, 'b'); f.done()
    f = front(m(L, 0), m(L, W), EV, 3); f.plinth(0.75, 0xa79f92, 0.08, 'rubble'); axis(f, 4.6, 1.3, (0, 1)); axis(f, 6.9, 1.3, (1, 2)); axis(f, 9.2, 1.3, (0, 1)); f.box('plaster', 0, f.L, 0, 0.1, EV - 0.3, EV, PIER, 'b'); f.done()
    f = front(m(L, W), m(A1, W), EV, 4); f.plinth(0.75, 0xa79f92, 0.08, 'rubble'); [axis(f, s, 1.4) for s in (2.2, 5.6, 9.0)]; f.pipe(0.3, 51.0, EV - 0.2, 0xc8c2b4); f.done(); f = front(m(A0, W), m(0, W), EV, 5); f.plinth(0.75, 0xa79f92, 0.08, 'rubble'); [axis(f, s, 1.4) for s in (2.6, 5.6)]; f.pipe(f.L - 0.3, 51.0, EV - 0.2, 0xc8c2b4); f.done()
    e = EV + 0.35; f = front(m(A1, W), m(A1, D1), e, 6); f.done(); f = front(m(A1, D1), m(A0, D1), e, 7); y = f.yg(2); f.plinth(0.75, 0xa79f92, 0.08, 'rubble'); axis(f, 2.3, 1.2, (1, 2)); f.done(); f = front(m(A0, D1), m(A0, W), e, 8); f.door(3.2, 1.0, f.yg(3) + 0.3, f.yg(3) + 2.4, col=0x5a4238, leaves=1); f.box('metal', 2.3, 4.1, 0, 1.1, f.yg(3) + 2.7, f.yg(3) + 2.82, 0x6a6460, ''); f.done()
    hr = 63.55; sheetroof(k, PL, [m(0, 0), m(0, W), m(L, W), m(L, 0)], ((*m(6.3, W / 2), hr), (*m(L - 6.3, W / 2), hr)), EV, RF, over=0.62, pitch=0.6, gut=0x5d5960, soffit=0xd9d1c0)
    ue = (A0 + A1) / 2; sheetroof(k, PL, [m(A0, D1), m(A1, D1), m(A1, W / 2), m(A0, W / 2)], ((*m(ue, D1 + 2.4), 62.95), (*m(ue, W / 2), 62.95)), e, RF, over=0.45, pitch=0.6, gut=0x5d5960, soffit=0xd9d1c0)
    # (the gable over the door)
    P = lambda u, v, y: (*A.uv(u, v), y); c0, hw, yb, yt = 12.95, 1.7, 61.55, 63.0; k.face('plaster', [P(c0 - hw, 0.15, yb), P(c0 + hw, 0.15, yb), P(c0, 0.15, yt)], WH, (*A.E, 0))
    for g in (-1, 1): k.face('metal', [P(c0 + g * (hw + 0.3), 0.45, yb - 0.2), P(c0, 0.45, yt + 0.12), P(c0, -4.6, yt + 0.12), P(c0 + g * (hw + 0.3), -0.4, yb - 0.1)], RF, (*(A.D * g), 1.0), lit=True); k.face('metal', [P(c0 + g * (hw + 0.3), 0.45, yb - 0.36), P(c0, 0.45, yt - 0.06), P(c0, 0.45, yt + 0.12), P(c0 + g * (hw + 0.3), 0.45, yb - 0.2)], dim(RF, 0.8), (*A.E, 0))
    for u, v, h, a in ((5.6, -8.0, 64.3, 0.7), (8.4, -6.4, 64.7, 1.1), (13.0, -7.2, 64.6, 1.0), (17.6, -6.6, 64.7, 1.1)): chimney(k, PL, *m(u, v), 62.0, h, a, 0.6, col=0x8c8580, turn=tuple(A.D))
    PL.house(5033, 15767.7, 2810.9, WH, hide=True); PL.bare(15750, 2792, 15782, 2828); k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the culture house: a black box of upright boards with small windows strewn over it, glass from floor to roof in its
# one notched corner, where the door is
def kultuur():
    X, Z = 15556.0, 2702.0; PL = place.Place('tapa-kultuur', (X, Z), 50.0); k = Kit(PL.y0, 261); A = Axes(PL, (15539.48, 2699.48), (0.799, -0.6013)); m = A.map
    BL, EDGE, WH, T, U, V, N0, NV = 0x67686f, 0x3c3d44, 0xeceae4, 59.8, 25.44, 26.58, 18.57, 23.88; r = np.random.RandomState(8)
    def front(a, b, seed):
        f = PL.front(k, a, b, T, BL, cut=False, proud=0.02, seed=seed, lit=0.35, part='wood'); f.zone(f.y0, f.yg(f.L / 2) + 0.25, 0x77757a, 'concrete')
        f.holes = []; return f
    def slats(f):                                                         # (the boards' joints, between the windows)
        for s in np.arange(0.25, f.L - 0.1, 0.5):
            y = f.yg(s) + 0.25
            for a, b in sorted((h[1], h[2]) for h in f.holes if abs(s - h[0]) < h[3]) + [(T - 0.2, 99)]:
                if a > y: f.box('wood', s - 0.035, s + 0.035, 0, 0.022, y, a, EDGE, 'tb')
                y = max(y, b)
        f.done()
    def win(f, s, w, y0, y1, frame=WH, panes=(1, 1)): f.holes.append((s, y0 - 0.1, y1 + 0.1, w / 2 + 0.15)); f.win(s, w, y0, y1, panes=panes, frame=frame, fw=0.05, mull=0.05, sill=None, depth=0.12, reveal=frame, case=0.07, cc=frame, cp=0.03)
    f = front(m(0, 0), m(0, V), 1); win(f, 16.6, 1.8, 54.4, 56.6, panes=(2, 2)); [win(f, s, 0.62, 54.4, 56.4) for s in (20.7, 22.2, 23.6, 25.0)]; win(f, 6.0, 0.7, 56.2, 57.0); win(f, 9.4, 0.7, 53.4, 54.2)
    y = f.yg(14); f.box('concrete', 9.0, V, 0, 1.5, y - 0.3, y + 0.35, 0xb9b6ae, ''); slats(f)                              # (its ramp)
    f = front(m(0, V), m(N0, V), 2); C = (0xf2f0ea, 0xe8cf7c, 0xf2f0ea, 0xd99a8c, 0xa9c8d8)
    for i, s in enumerate((7.8, 10.3, 13.1, 14.4, 16.0, 17.3)): [win(f, s + r.uniform(-0.25, 0.25), 0.66, y0 + d, y0 + d + 0.66, C[(i * 2 + j) % 5]) for j, (y0, d) in enumerate(((56.7, r.uniform(-0.3, 0.4)), (54.3, r.uniform(-0.3, 0.4))))]
    y = f.yg(6); f.box('metal', 0.0, 13.4, 0, 1.7, 53.15, 53.42, 0x6d6e74, ''); [f.door(s, 2.3, y + 0.05, y + 2.45, col=0x8d5a4c, leaves=2, kind='plank', depth=0.12) for s in (5.6, 10.2)]; [f.door(s, 1.0, y + 0.05, y + 2.2, col=0x6d6e74, leaves=1, depth=0.12) for s in (2.2, 7.9)]
    for s in (1.0, 12.9): f.box('metal', s - 0.06, s + 0.06, 1.5, 1.62, y - 0.2, 53.15, 0x6d6e74, 't')
    slats(f); f = front(m(N0, V), m(N0, NV), 3); slats(f)
    # the glass corner
    f = PL.front(k, m(N0, NV), m(U, NV), T, WH, cut=False, proud=0.02, seed=4, lit=0.6, part='metal'); L = f.L; y = f.yg(3) + 0.08; f.shop(L / 2, L - 0.5, y, y + 2.9, nx=6, frame=WH, riser=0.06, trans=0.82, lit=True, depth=0.16)
    for y0, y1 in ((53.35, 56.0), (56.25, 59.1)): f.win(L / 2, L - 0.5, y0, y1, panes=(6, 2), frame=WH, fw=0.08, mull=0.06, sill=None, depth=0.16, lit=True, curtain=False)
    f.done(rows=()); f = front(m(U, NV), m(U, 0), 5); y = f.yg(2) + 0.08
    win(f, 1.9, 1.9, 56.6, 58.4, panes=(2, 1)); [win(f, NV - v, 1.7, 56.9, 58.4, panes=(2, 1)) for v in (17.3, 13.9, 10.0)]; [win(f, NV - v, 0.62, 54.9, 56.4) for v in (17.7, 16.4, 15.1, 13.8)]; [win(f, NV - v, 1.6, 52.2, 53.6, 0x8b8c92, panes=(2, 1)) for v in (10.8, 7.0, 2.8)]
    f.door(2.0, 2.4, y, y + 2.75, col=0x4a4b52, leaves=2, kind='glass', frame=WH, depth=0.2); f.sign(8.2, 53.75, 'KULTUURIKODA', 0.5, WH, o=0.03, depth=0.05, lit=True); slats(f)
    box(k, A, U, U + 3.0, 20.4, 26.0, 53.2, 53.45, 0x6d6e74, skip=''); c = A.uv(U + 2.7, 25.7); k.lathe('metal', *c, [(0.08, M.ground(*m(U + 2.7, 25.7)) - 0.2), (0.08, 53.2)], EDGE, 8); c = A.uv(U + 2.7, 20.7); k.lathe('metal', *c, [(0.08, M.ground(*m(U + 2.7, 20.7)) - 0.2), (0.08, 53.2)], EDGE, 8)
    f = front(m(U, 0), m(0, 0), 6); [win(f, s, 0.7, y0, y0 + 0.7) for s, y0 in ((4.0, 56.6), (7.4, 54.6), (12.2, 56.9), (15.8, 55.0), (20.4, 56.6))]; f.door(9.0, 1.0, f.yg(9) + 0.05, f.yg(9) + 2.2, col=0x6d6e74, leaves=1, depth=0.12); slats(f)
    flat(k, PL, Polygon([m(0, 0), m(U, 0), m(U, NV), m(N0, NV), m(N0, V), m(0, V)]), T, 0x807f86, EDGE, w=0.35, lip=0.5)
    for u, v, a in ((3.4, 24.0, 1.2), (22.4, 21.6, 1.8), (2.0, 4.0, 0.9)): box(k, A, u - a / 2, u + a / 2, v - 0.5, v + 0.5, 59.2, 60.3, 0xc9ccd0)
    for u, v in ((5.0, 9.0), (6.2, 9.4), (15.0, 23.0), (17.0, 16.0)): cowl(k, A, u, v, 59.25, 0.8, 0.14)
    for i in range(3): c = A.uv(14.5 + 1.9 * i, V + 5.2); y = M.ground(*m(14.5 + 1.9 * i, V + 5.2)); k.lathe('metal', *c, [(0.06, y - 0.2), (0.035, y + 8.0), (0.06, y + 8.05), (0.01, y + 8.15)], WH, 8)
    PL.house(4947, 15556.9, 2702.4, BL, hide=True); PL.bare(15536, 2682, 15577, 2723); k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the Methodist church: a small white hall under one steep roof of pale sheets, a slim spire astride its front gable, a
# crosswise gable at its far end; and the tall red pipe of the boiler house over the hedge
def metod():
    X, Z = 15551.0, 2770.0; PL = place.Place('tapa-metod', (X, Z), 49.8); k = Kit(PL.y0, 271); A = Axes(PL, (15549.33, 2757.2), (0.5832, 0.8123)); m, Q = A.map, A.uv
    WH, FR, RF, SEAM, CASE, L, W, EV, RG = 0xeeeae0, 0x5a4a44, 0xc6ced3, 0xacb5bb, 0xd9d2c2, 22.36, 11.68, 54.2, 59.35; H = W / 2; X0, X1, XV = 18.15, 22.36, 14.31; slope = (RG - EV) / H
    def front(a, b, top, seed): f = PL.front(k, a, b, top, WH, cut=False, proud=0.02, seed=seed, lit=0.3, part='plaster'); f.plinth(0.5, 0xa79f92, 0.07, 'rubble'); return f
    def arch(f, s, w=1.0, y0=51.35, y1=53.55, **o): f.win(s, w, y0, y1, panes=(2, 4), head='round', rise=w / 2, frame=FR, fw=0.06, mull=0.05, sill=0xb9b2a4, depth=0.24, case=0.16, cc=CASE, cp=0.04, **o)
    def pair(f, s, w=0.75): arch(f, s - 0.52, w); arch(f, s + 0.52, w)
    f = front(m(0, 0), m(0, W), gable(W, EV, RG), 1); y = f.yg(H) + 0.35; f.door(H, 1.7, y, y + 3.0, head='round', rise=0.85, col=0x6d4a3a, leaves=2, light=0.26, depth=0.35, case=0.24, cc=CASE, cp=0.07)
    for i in range(2): f.box('stone', H - 1.7 + 0.3 * i, H + 1.7 - 0.3 * i, 0, 1.3 - 0.4 * i, y - 0.7, y - 0.17 + 0.17 * i, 0xb4aca0, '')
    [arch(f, s, 0.9, 51.35, 53.4) for s in (2.3, W - 2.3)]; [arch(f, H + d, 0.62, 54.9, 56.4) for d in (-0.8, 0.8)]; f.box('plaster', 0, W, 0, 0.08, 54.2, 54.42, CASE, ''); f.done()
    f = front(m(0, W), m(X0, W), EV, 2); [pair(f, s) for s in (2.9, 7.0, 11.1, 15.2)]; f.box('plaster', 0, f.L, 0, 0.1, EV - 0.34, EV - 0.1, CASE, ''); f.pipe(0.35, 50.0, EV - 0.2, 0xa9b0b5); f.done()
    f = front(m(L, 0), m(0, 0), [(0, 55.4), (2.1, 57.0), (4.2, 55.4), (4.21, EV), (L, EV)], 3); [pair(f, L - s) for s in (2.9, 7.0, 11.1, 15.2)]; f.door(2.1, 1.0, f.yg(2) + 0.3, f.yg(2) + 2.4, col=0x6d4a3a, leaves=1, depth=0.2, case=0.12, cc=CASE, steps=1); arch(f, 2.1, 0.7, 53.9, 55.3); f.box('plaster', 4.4, f.L, 0, 0.1, EV - 0.34, EV - 0.1, CASE, ''); f.pipe(L - 0.35, 50.0, EV - 0.2, 0xa9b0b5); f.done()
    f = front(m(X0, W), m(X0, XV), 55.4, 4); f.done(); f = front(m(X0, XV), m(X1, XV), gable(4.21, 55.4, 57.0), 5); [f.win(s, 0.8, y0, y0 + 1.15, panes=(2, 2), frame=FR, sill=0xb9b2a4, depth=0.2, case=0.12, cc=CASE) for s in (1.2, 3.0) for y0 in (51.3, 53.8)]; f.done()
    f = front(m(X1, XV), m(X1, 0), [(0, 55.4), (XV - W, 55.4), (XV - W + 0.01, EV + 0.4), (XV - H, RG), (XV, EV)], 6); [f.win(s, 0.9, 51.3, 52.6, panes=(2, 2), frame=FR, sill=0xb9b2a4, depth=0.2, case=0.12, cc=CASE) for s in (4.2, 7.0, 10.6)]; f.win(XV - H, 0.8, 54.6, 55.7, panes=(2, 2), frame=FR, sill=0xb9b2a4, depth=0.2); f.done()
    C4 = [m(0, W), m(0, 0), m(L, 0), m(L, W)]; sheetroof(k, PL, C4, ((*m(0, H), RG), (*m(L, H), RG)), EV, RF, over=0.4, pitch=0.6, gut=0xa9b1b6, soffit=0xd8d2c4, seam=SEAM)
    # (the crosswise gable's roof runs into the big one: each side of it a sheet from the outer end to where the two meet)
    ur, ye, yr = (X0 + X1) / 2, 55.4, 57.05; s2 = (yr - ye) / ((X1 - X0) / 2); vb = lambda y: (y - EV) / slope                     # (how far in from the eaves the big roof is as high as y)
    for v0, sg in ((XV, 1), (0.0, -1)):
        for g in (-1, 1):
            ue = ur + g * ((X1 - X0) / 2 + 0.3); y0 = ye - 0.3 * s2; o = v0 + sg * 0.35; into = lambda y: W - vb(y) if sg > 0 else vb(y); a = [(ue, o, y0 + 0.17), (ur, o, yr + 0.17), (ur, into(yr) - sg * 0.1, yr + 0.17), (ue, into(y0) - sg * 0.1, y0 + 0.17)]; plane(k, A, a, dim(RF, 1.02), pitch=0.6, along=(0, 1), seam=SEAM, edges=(0,))
            b = [(*Q(u, v), y - 0.17) for u, v, y in a]; k.face('plaster', b, 0xd8d2c4, (0, 0, -1)); k.face('metal', [(*Q(ue, o), y0 - 0.05), (*Q(ue, a[3][1]), y0 - 0.05), (*Q(ue, a[3][1]), y0 + 0.17), (*Q(ue, o), y0 + 0.17)], dim(RF, 0.85), tuple(np.array(A.D) * g) + (0,))
    # the spire
    c = (1.6, H); S = lambda u, v: Q(c[0] + u, c[1] + v); square(k, S, [(1.3, 57.0), (1.3, 60.2)], RF, SEAM); square(k, S, [(1.62, 60.1), (1.62, 60.24), (1.18, 60.75), (0.86, 61.5), (0.5, 62.9), (0.06, 65.0)], RF, SEAM)
    k.face('metal', [(*S(a * 1.62, b * 1.62), 60.1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], dim(RF, 0.7), (0, 0, -1)); k.box('metal', *(lambda p: (p[0] - 0.04, p[0] + 0.04, p[1] - 0.04, p[1] + 0.04))(S(0, 0)), 64.8, 66.1, 0xe3d9b8, ''); k.bar('metal', (*S(0, -0.35), 65.7), (*S(0, 0.35), 65.7), 0.08, 0.08, 0xe3d9b8)
    for n, t in ((A.E, A.D), (-A.E, A.D), (-A.D, A.E)):                    # (slats before the bell on three sides)
        p = np.array(S(0, 0)) + np.array(n) * 1.315
        for i in range(6): y = 58.95 + 0.17 * i; k.face('metal', [(*(p - np.array(t) * 0.45), y), (*(p + np.array(t) * 0.45), y), (*(p + np.array(t) * 0.45), y + 0.1), (*(p - np.array(t) * 0.45), y + 0.1)], 0x6a6f76, (*n, 0))
    chimney(k, PL, *m(17.4, H - 0.2), 58.6, 60.4, 0.6, 0.6, col=0xa98f80, turn=tuple(A.D))
    # the red pipe
    q = PL.uv((15529.2, 2789.6)); y = M.ground(15529.2, 2789.6); k.lathe('metal', *q, [(0.75, y - 0.3), (0.75, y + 0.5), (0.52, y + 0.6), (0.42, 71.8), (0.48, 71.85), (0.48, 72.1), (0.3, 72.1)], 0xb4544a, 14)
    for h in (57.0, 63.0, 68.5): k.lathe('metal', *q, [(0.5, h), (0.56, h + 0.02), (0.56, h + 0.14), (0.5, h + 0.16)], 0x8d3f38, 14)
    PL.house(4961, 15551.1, 2770.4, WH, hide=True); PL.bare(15536, 2754, 15566, 2786); k.shade(1.3, 24, 0.75); PL.save({'maja': k})


# ------------------------------------------------------------------ the library: two white storeys under a hipped roof of red sheets, a red-roofed porch on the walk to the south, a low
# flat annexe behind
def raamat():
    X, Z = 15514.0, 2917.0; PL = place.Place('tapa-raamat', (X, Z), 50.6); k = Kit(PL.y0, 281); A = Axes(PL, (15493.84, 2924.66), (0.8534, -0.5213)); m = A.map
    WH, FR, RF, L, W, EV = 0xefece4, 0xf4f3ee, 0xb8584c, 38.6, 14.81, 57.55; o = dict(panes=(2, 1), frame=FR, sill=0xb9b4a8, depth=0.16)
    def front(a, b, top, seed, col=WH): f = PL.front(k, a, b, top, col, cut=False, proud=0.02, seed=seed, lit=0.25, part='plaster'); f.plinth(0.5, 0x9d968c, 0.05, 'plaster'); return f
    S = [1.75 + 3.19 * i for i in range(12)]; G0, G1 = 51.75, 54.85
    f = front(m(0, W), m(L, W), EV, 1)
    for s in S:
        f.win(s, 1.7, G1, G1 + 1.75, **o)
        if not 14.8 < s < 24.3: f.win(s, 1.35, G0, G0 + 1.7, **o)
    [f.pipe(s, 50.7, EV - 0.2, 0xe3dfd6) for s in (0.3, L - 0.3)]; f.done()
    f = front(m(L, 0), m(0, 0), EV, 2)
    for s in S:
        f.win(s, 1.5, G1, G1 + 1.75, **o)
        if not L - 31.4 < s < L - 24.2: f.win(s, 1.5, G0, G0 + 1.7, **o)
    f.door(L - 12.9, 1.0, f.yg(20) + 0.2, f.yg(20) + 2.3, col=0x8a5a4c, leaves=1, steps=1); [f.pipe(s, 50.7, EV - 0.2, 0xe3dfd6) for s in (0.3, L / 2, L - 0.3)]; f.done()
    f = front(m(0, 0), m(0, W), EV, 3); [f.win(s, 1.35, G0, G0 + 1.7, **o) for s in (4.4, 7.6, 10.8)]; f.done(); f = front(m(L, W), m(L, 0), EV, 4); [f.win(s, 1.35, G0, G0 + 1.7, **o) for s in (2.7, 5.6)]; f.done()
    sheetroof(k, PL, [m(0, 0), m(0, W), m(L, W), m(L, 0)], ((*m(W / 2 + 0.7, W / 2), 61.7), (*m(L - W / 2 - 0.7, W / 2), 61.7)), EV, RF, over=0.65, pitch=0.5, gut=0xa04c42, soffit=0xe3dfd6); chimney(k, PL, *m(W / 2 + 1.3, W / 2 + 0.1), 61.0, 62.9, 0.8, 0.6, col=0xb4695a, turn=tuple(A.D))
    for u in (12.0, 30.0): cowl(k, A, u, 5.0, 60.0, 0.9, 0.16)
    # the porch
    P0, P1, PV, PE = 15.8, 23.3, 19.25, 53.75; f = front(m(P0, PV), m(P1, PV), PE, 5); y = f.yg(3.7) + 0.12; f.door(3.75, 1.9, y, y + 2.35, col=0x6d4a40, leaves=2, kind='glass', frame=FR, depth=0.25, steps=1); [f.win(s, 1.3, y + 0.9, y + 2.3, **o) for s in (1.4, 6.1)]; f.sign(3.75, y + 2.52, 'RAAMATUKOGU', 0.26, 0x8d4338, o=0.02, depth=0.03); f.done()
    f = front(m(P0, W), m(P0, PV), PE, 6); f.win(2.2, 1.1, f.yg(2) + 1.0, f.yg(2) + 2.4, **o); f.done(); f = front(m(P1, PV), m(P1, W), PE, 7); f.win(2.2, 1.1, f.yg(2) + 1.0, f.yg(2) + 2.4, **o); f.done()
    ue, rv = (P0 + P1) / 2, PV - 2.4; sheetroof(k, PL, [m(P1, PV), m(P0, PV), m(P0, W + 0.02), m(P1, W + 0.02)], ((*m(ue, rv), 55.45), (*m(ue, W + 0.02), 55.45)), PE, RF, over=0.5, pitch=0.5, gut=0xa04c42, soffit=0xe3dfd6)
    # the annexe and its link
    AN = 54.1; f = front(m(31.82, 0), m(31.82, -15.33), AN, 8); [f.win(s, 1.2, G0 + 0.1, G0 + 1.5, **o) for s in (3.4, 6.2, 9.0, 11.8)]; f.done(); f = front(m(31.82, -15.33), m(23.38, -15.33), AN, 9); [f.win(s, 1.2, G0 + 0.1, G0 + 1.5, **o) for s in (1.6, 3.4, 5.2, 7.0)]; f.done()
    f = front(m(23.38, -15.33), m(23.38, 0), AN, 10); [f.win(s, 1.2, G0 + 0.1, G0 + 1.5, **o) for s in (9.0, 11.6)]; f.door(4.2, 1.7, f.yg(4) + 0.1, f.yg(4) + 2.3, col=0x8b8f94, leaves=2); f.box('concrete', 3.0, 5.4, 0, 1.1, f.yg(4) + 2.5, f.yg(4) + 2.64, 0xa9a49b, ''); f.done()
    flat(k, PL, Polygon([m(23.38, 0), m(31.82, 0), m(31.82, -15.33), m(23.38, -15.33)]), AN, 0x8a8a8e, 0xb9b6ae, w=0.25, lip=0.12)
    PL.house(5036, 15514.0, 2917.0, WH, hide=True); PL.houses[-1].update(x=15514.0, z=2917.0); PL.bare(15490, 2885, 15540, 2942); k.shade(1.3, 24, 0.75); PL.save({'maja': k})

# ------------------------------------------------------------------ the car wash by the end of Lai: four bays under a white roof with a red rim, the plant's room in the second, three flags, the vacuum by the
# way in; and the fuel firm's container that stands by itself at the yard's south edge
def pesula():
    X, Z = 14916.4, 3418.1; G = 51.48; PL = place.Place('tapa-pesula', (X, Z), G); k = Kit(PL.y0, 291); RED, WH, GR, PANE, INK = 0xc93a30, 0xf1efea, 0xa9adb2, 0x8d93a0, 0x3a3c44
    U0, U1, V0, V1, YB, YT = -3.35, 3.35, -9.25, 9.25, 55.1, 55.8; V = [V0 + 0.2, V0 + 4.7, 0.0, V1 - 4.7, V1 - 0.2]; b = lambda *q, **o: k.box(*q, **o)
    b('metal', U0, U1, V0, V1, YB, YT, RED, 'tb'); k.face('metal', [(U0, V0, YB), (U1, V0, YB), (U1, V1, YB), (U0, V1, YB)], WH, (0, 0, -1)); k.face('metal', [(U0 + 0.2, V0 + 0.2, YT - 0.12), (U1 - 0.2, V0 + 0.2, YT - 0.12), (U1 - 0.2, V1 - 0.2, YT - 0.12), (U0 + 0.2, V1 - 0.2, YT - 0.12)], 0xf4f3f0, (0, 0, 1))
    for u0, u1, v0, v1 in ((U0, U0 + 0.2, V0, V1), (U1 - 0.2, U1, V0, V1), (U0, U1, V0, V0 + 0.2), (U0, U1, V1 - 0.2, V1)): k.face('metal', [(u0, v0, YT), (u1, v0, YT), (u1, v1, YT), (u0, v1, YT)], RED, (0, 0, 1))
    for v in V:                                                            # (posts, and between them the sheets that part the bays: white below, a grey pane above)
        for u in (U0 + 0.2, U1 - 0.2): b('metal', u - 0.17, u + 0.17, v - 0.17, v + 0.17, G - 0.3, YB, RED, 'tb')
        for u in (-1.55, 0.0, 1.55): b('metal', u - 0.03, u + 0.03, v - 0.03, v + 0.03, G, YB, GR, 'tb')
        for y in (G + 0.3, G + 1.68, G + 3.05): b('metal', U0 + 0.37, U1 - 0.37, v - 0.03, v + 0.03, y, y + 0.05, GR, '')
        b('plaster', U0 + 0.37, U1 - 0.37, v - 0.012, v + 0.012, G + 0.35, G + 1.68, WH, 'tb'); b('metal', U0 + 0.37, U1 - 0.37, v - 0.012, v + 0.012, G + 1.73, G + 3.05, PANE, 'tb')
        PL.block(X, Z + v, 0.0, U1 - U0, 0.3, -9.0, YT)
    b('metal', -1.8, 1.8, V[1], 0.0, G - 0.2, YB, dim(RED, 0.9), 'tb'); PL.block(X, Z + V[1] / 2, 0.0, 3.6, -V[1], -9.0, YT)      # (the plant)
    for s in (-1, 1): b('metal', 1.8 * s - 0.03, 1.8 * s + 0.03, -3.3, -2.3, G + 0.05, G + 2.15, 0xd8d6d2, 'b'); b('metal', 1.8 * s - 0.05, 1.8 * s + 0.05, -1.9, -0.9, G + 0.9, G + 2.0, INK, ''); b('metal', 1.8 * s - 0.06, 1.8 * s + 0.06, -1.75, -1.05, G + 1.5, G + 1.85, 0x9fd6e6, '', lit=True)
    for v in (V[0] + 2.25, V[2] + 2.3, V[3] + 2.25):                       # (a bay: its drain, the boom that turns under the roof with its hose, the lance's box)
        b('metal', -2.6, 2.6, v - 0.2, v + 0.2, G + 0.0, G + 0.04, INK); k.lathe('metal', 0, v, [(0.12, YB - 0.25), (0.12, YB)], GR, 8); k.tube('metal', [(0, v, YB - 0.2), (0.9, v + 0.9, YB - 0.24), (1.5, v + 1.5, YB - 0.3)], 0.03, GR, 6)
        k.tube('metal', [(1.5, v + 1.5, YB - 0.3), (1.62, v + 1.75, G + 1.7), (1.5, v + 1.95, G + 0.75), (1.35, v + 2.05, G + 1.5)], 0.02, INK, 5); b('metal', -2.4, -1.9, v - 2.02, v - 1.9, G + 1.0, G + 1.9, RED, ''); b('metal', -2.32, -1.98, v - 1.9, v - 1.88, G + 1.45, G + 1.8, 0x9fd6e6, '', lit=True)
        b('metal', -0.9, 0.9, v - 0.07, v + 0.07, YB - 0.09, YB - 0.02, 0xfff6e2, 't', lit=True)
    f = Front(k, PL.uv((X + U0 - 0.06, Z + V0 + 2.9)), PL.uv((X + U0 - 0.06, Z + V0 + 6.6)), 56.45, YB - 0.05, RED, part='metal', proud=0.0, seed=2, lit=0.0, yg=lambda s: YB); f.sign(1.85, YB + 0.36, 'EVAN', 0.72, WH, depth=0.07, lit=True); f.done()
    b('metal', U0 - 0.05, U0 + 0.1, V0 + 2.9, V0 + 6.6, YB, 56.45, RED, '')
    # the flags, the vacuum with its two hoses, its board
    for i, x in enumerate((14914.0, 14918.0, 14922.0)):
        u, v = PL.uv((x, 3401.4)); y = M.ground(x, 3401.4); k.lathe('metal', u, v, [(0.06, y - 0.2), (0.045, y + 7.4), (0.07, y + 7.42), (0.01, y + 7.52)], WH, 8); PL.block(x, 3401.4, 0.0, 0.16, 0.16, -9.0, y + 7.5)
        w = [(u + 0.06 + 0.2 * j, v + 0.13 * math.sin(1.1 * j + i) * min(1, j / 3)) for j in range(10)]; h = lambda j: y + 7.2 - 0.05 * j
        for j in range(9):
            for n in (1, -1): k.face('plaster', [(*w[j], h(j)), (*w[j + 1], h(j + 1)), (*w[j + 1], h(j + 1) - 1.15), (*w[j], h(j) - 1.15)], RED if not 3 <= j <= 5 else mixed(RED, WH, 0.25), (0, n, 0))
    u, v = PL.uv((14905.2, 3406.4)); y = M.ground(14905.2, 3406.4); b('metal', u - 0.5, u + 0.5, v - 0.4, v + 0.4, y - 0.1, y + 1.75, 0xdedcd8); b('metal', u - 0.52, u + 0.52, v - 0.42, v + 0.42, y + 1.2, y + 1.6, RED, ''); PL.block(14905.2, 3406.4, 0.0, 1.0, 0.8, -9.0, y + 1.75)
    for s in (-1, 1): k.tube('metal', [(u + 0.3 * s, v, y + 1.75), (u + 0.35 * s, v, y + 2.4), (u + 0.75 * s, v, y + 2.65), (u + 1.05 * s, v, y + 2.3), (u + 1.05 * s, v, y + 0.4), (u + 0.55 * s, v + 0.1, y + 0.3)], 0.035, INK, 6)
    u, v = PL.uv((14908.6, 3403.0)); y = M.ground(14908.6, 3403.0); b('metal', u - 0.85, u + 0.85, v - 0.03, v + 0.03, y + 0.4, y + 1.7, 0xd9938b, ''); [b('metal', u + s - 0.03, u + s + 0.03, v - 0.03, v + 0.03, y - 0.1, y + 1.75, GR) for s in (-0.88, 0.88)]
    # the fuel container: white, a red band over the pump's bay to the yard, on its slab
    x0, x1, z0, z1 = 14911.8, 14918.1, 3439.9, 3442.4; y = M.ground(14915, 3438.5) + 0.05; (u0, v0), (u1, v1) = PL.uv((x0, z0)), PL.uv((x1, z1)); T = y + 2.6
    b('concrete', u0 - 0.5, u1 + 0.5, v0 - 1.6, v1 + 0.4, y - 0.5, y + 0.12, 0xb3b0a8); y += 0.12
    f = Front(k, (u0, v1), (u0, v0), T, y, WH, part='metal', proud=0.0, seed=5, lit=0.0, yg=lambda s: y); [f.box('metal', s, s + 0.1, 0, 0.04, y + 0.1, T - 0.1, dim(WH, 0.9), 'tb') for s in np.arange(0.2, 2.4, 0.3)]; f.done()
    f = Front(k, (u1, v0), (u1, v1), T, y, WH, part='metal', proud=0.0, seed=6, lit=0.0, yg=lambda s: y); [f.box('metal', s, s + 0.1, 0, 0.04, y + 0.1, T - 0.1, dim(WH, 0.9), 'tb') for s in np.arange(0.2, 2.4, 0.3)]; f.done()
    f = Front(k, (u0, v1), (u1, v1), T, y, WH, part='metal', proud=0.0, seed=7, lit=0.0, yg=lambda s: y); [f.box('metal', s, s + 0.1, 0, 0.04, y + 0.1, T - 0.1, dim(WH, 0.9), 'tb') for s in np.arange(0.2, 6.2, 0.3)]; f.done()
    f = Front(k, (u1, v0), (u0, v0), T, y, WH, part='metal', proud=0.0, seed=8, lit=0.0, yg=lambda s: y); L = f.L; f.zone(T - 0.62, T, RED, 'metal'); f.sign(L / 2, T - 0.48, 'JETOIL', 0.36, WH, depth=0.03, lit=True)
    f.box('metal', 0.5, 3.4, 0.0, 0.05, y + 0.2, T - 0.75, 0x55585f, ''); f.box('metal', 0.9, 1.9, 0.05, 0.42, y + 0.05, y + 1.75, 0xe9e7e2, ''); f.box('metal', 1.05, 1.75, 0.42, 0.44, y + 1.2, y + 1.6, 0x9fd6e6, '', lit=True); f.box('metal', 2.3, 3.0, 0.05, 0.3, y + 0.3, y + 1.6, 0xe9e7e2, ''); f.box('metal', 2.42, 2.88, 0.3, 0.32, y + 1.05, y + 1.45, 0x9fd6e6, '', lit=True)
    f.box('metal', 4.2, 5.4, 0.0, 0.03, y + 0.1, y + 2.0, dim(WH, 0.86), ''); f.done(); k.face('metal', [(u0, v0, T), (u1, v0, T), (u1, v1, T), (u0, v1, T)], 0xf2f0ec, (0, 0, 1))
    c = PL.uv((14912.4, 3438.6)); k.lathe('metal', *c, [(0.05, y - 0.1), (0.05, y + 3.4)], GR, 8); b('metal', c[0] - 0.6, c[0] + 0.6, c[1] - 0.05, c[1] + 0.05, y + 2.0, y + 3.4, RED, ''); PL.block((x0 + x1) / 2, (z0 + z1) / 2, 0.0, x1 - x0, z1 - z0, -9.0, T)
    PL.house(5505, 14916.4, 3418.1, WH, hide=True); PL.bare(14890, 3395, 14990, 3455); k.shade(1.3, 24, 0.75); PL.save({'maja': k})

# ------------------------------------------------------------------ the cream wooden house on Pikk by the playground, one storey under a tall dark roof with its ends cut: a two-storeyed
# middle to the street and one to the yard, dormers beside it, a wing behind (the map had it 20 m tall: the laser gets no answer from that new roof)
def pikk():
    X, Z = 15607.4, 2950.6; G = 50.6; PL = place.Place('tapa-pikk', (X, Z), G); k = Kit(PL.y0, 301); A = Axes(PL, (15590.7, 2953.4), (22.87, -17.05)); m = A.map
    W, WH, RF, L, D, t = 0xe8dcb2, 0xf4f1e8, 0x42454e, 28.5, 14.2, 0.1; E0, R, YR, H, YW = 55.15, 7.1, 62.75, 58.1, 61.9; F = lambda v: E0 + v + 0.5; B = lambda v: E0 + 14.7 - v
    def front(a, b, top, seed, v=None): f = PL.front(k, m(*a), m(*b), top, W, cut=False, proud=0.02, seed=seed, lit=0.3, part='wood'); f.plinth(0.55, 0x8f8c88, 0.05, 'concrete'); return f
    def win(f, s, w, y0, y1, n=2): f.win(s, w, y0, y1, panes=(n, 3), frame=WH, fw=0.05, mull=0.05, sill=WH, depth=0.11, case=0.11, cc=WH, cp=0.035)
    def corner(f, y1, *S): [f.box('wood', s - 0.09, s + 0.09, 0, 0.03, f.yg(s) + 0.5, y1, WH, 'tb') for s in S]
    lo, up = (51.75, 53.95), (55.55, 57.5)
    # to the street: the two low sides with a door in each corner by the middle, the middle itself
    f = front((L, 0), (20, 0), F(0), 1); [win(f, L - u, w, *lo, n) for u, w, n in ((26.6, 1.0, 2), (24.3, 2.3, 4), (22.3, 1.0, 2))]; y = f.yg(8) + 0.1; f.door(7.75, 1.0, y, y + 2.3, col=0x5b4238, leaves=1, light=0.4, frame=WH, steps=1); corner(f, F(0), 0.1); f.pipe(0.35, y, 55.0, WH); f.done()
    f = front((10, 0), (0, 0), F(0), 2); [win(f, 10 - u, w, *lo, n) for u, w, n in ((8.0, 1.0, 2), (6.1, 2.3, 4), (3.9, 1.0, 2), (1.8, 1.3, 2))]; corner(f, F(0), 9.9); f.pipe(9.65, f.yg(9), 55.0, WH); f.done()
    f = front((20, -1.3), (10, -1.3), H, 3); [(win(f, s, 1.5, *lo, 2), win(f, s, 1.35, *up, 2)) for s in (2.3, 5.0, 7.7)]; corner(f, H, 0.1, 9.9); f.box('wood', 0, 10, 0, 0.05, 54.75, 54.9, WH, ''); f.done()
    f = front((20, 0), (20, -1.3), H, 4); f.done(); f = front((10, -1.3), (10, 0), H, 5); f.done()
    side = lambda C, n: k.face('wood', [(*A.uv(u, v), y) for u, v, y in C], W, n)
    for u, s in ((10.0, -1), (20.0, 1)): side([(u, -0.02, F(0) - 0.1), (u, -0.02, H), (u, H - E0 - 0.5, H)], (*(A.D * s), 0)); side([(u, D, B(D) - 0.1), (u, D, H), (u, E0 + 14.7 - H, H)], (*(A.D * s), 0))
    for u0, u1 in ((9.3, 11.0), (19.0, 20.7)): box(k, A, u0, u1, -1.85, -1.3, 55.1, 55.28, RF, 'metal', '')                           # (the eaves' little returns on the middle's corners)
    for u0, u1 in ((8.6, 10.0), (20.0, 21.4)): box(k, A, u0, u1, -1.5, 0.0, 53.35, 53.5, RF, 'metal', '')
    # its ends
    top = [(0, F(0)), (H - F(0), H), (D - (H - F(0)), H), (D, F(0))]
    f = front((0, 0), (0, D), top, 6); [win(f, s, 1.0, *lo) for s in (4.4, 9.6)]; [win(f, s, 0.95, *up) for s in (4.8, 9.3)]; corner(f, F(0), 0.1, D - 0.1); f.done()
    f = front((L, D), (L, 0), top, 7); win(f, D - 7.5, 1.9, *lo, 3); win(f, D - 12.4, 1.1, *lo); [win(f, D - v, 0.95, *up) for v in (4.65, 7.4, 10.4)]; corner(f, F(0), D - 0.1); f.done(); f = front((L, 17.6), (L, D), 55.75, 8); f.done()
    # to the yard
    f = front((0, D), (10, D), F(0), 9); [win(f, s, 1.1, *lo) for s in (1.9, 7.6)]; y = f.yg(5) + 0.3; f.door(4.8, 1.1, y, y + 2.2, col=0x5b4238, leaves=1, light=0.4, frame=WH, steps=2); f.box('metal', 3.9, 5.7, 0, 1.1, y + 2.5, y + 2.62, RF, ''); corner(f, F(0), 0.1); f.done()
    f = front((10, D), (10, 15.1), H, 14); f.done(); f = front((20, 15.1), (20, D), H, 15); f.done(); f = front((10, 15.1), (20, 15.1), H, 10); [win(f, s, 1.1, *lo) for s in (1.5, 3.9, 6.2, 8.5)]; [win(f, s, 0.85, 55.9, 57.4) for s in (1.4, 3.2, 5.0, 6.8, 8.6)]; corner(f, H, 0.1, 9.9); f.done(); f = front((20, D), (20.8, D), F(0), 11); f.done()
    f = front((20.8, D), (20.8, 17.6), 55.75, 12); y = f.yg(1.6) + 0.15; f.door(1.7, 1.0, y, y + 2.2, col=0x5b4238, leaves=1, light=0.4, frame=WH, steps=1); f.box('metal', 0.8, 2.6, 0, 1.0, y + 2.5, y + 2.62, RF, ''); f.done()
    f = front((20.8, 17.6), (L, 17.6), [(0, 55.75), (1.15, 57.3), (6.55, 57.3), (7.7, 55.75)], 13); [win(f, s, 1.2, *lo) for s in (2.0, 5.7)]; win(f, 3.85, 1.0, 55.0, 56.6); corner(f, 55.75, 0.1, 7.6); f.done()
    # the roof: the long body, the middle's two crosswise halves, the wing, the dormers
    pl = lambda C, e=(), al=None, gut=None: plane(k, A, [(u, v, y + t) for u, v, y in C], RF, 0.5, along=al, seam=dim(RF, 1.25), edges=e, gut=gut); a0, a1, u0, u1 = -0.5, L + 0.5, 3.75, L - 3.75; v0, v1 = H - E0 - 0.5, E0 + 14.7 - H
    pl([(a0, -0.5, E0), (a1, -0.5, E0), (a1, v0, H), (u1, R, YR), (u0, R, YR), (a0, v0, H)], (0, 1, 5), None, WH); pl([(a1, 14.7, E0), (a0, 14.7, E0), (a0, v1, H), (u0, R, YR), (u1, R, YR), (a1, v1, H)], (0, 1, 5), None, WH)
    pl([(a0, v0, H), (a0, v1, H), (u0, R, YR)], (0,), (0, 1)); pl([(a1, v1, H), (a1, v0, H), (u1, R, YR)], (0,), (0, 1))
    for vf, va, vr, vc in ((-1.8, 2.6, YW - E0 - 0.5, v0), (15.6, 10.9, E0 + 14.7 - YW, v1)):
        pl([(9.5, vf, H), (20.5, vf, H), (15, va, YW)], (0,), None, WH); [pl([(ue, vc, H), (ue, vf, H), (15, va, YW), (15, vr, YW)], (0,), (0, 1)) for ue in (9.5, 20.5)]
    for s in (-1, 1): q = lambda o: 24.65 + s * o; pl([(q(4.35), 14.75, 55.1), (q(4.35), 18.1, 55.1), (q(2.62), 18.1, 57.4), (24.65, 15.5, 60.9), (24.65, 8.95, 60.9)], (0, 1), (0, 1), WH)
    pl([(22.03, 18.1, 57.4), (27.27, 18.1, 57.4), (24.65, 15.5, 60.9)], (0,))
    for i, c in enumerate((6.1, 23.3)):
        f = Front(k, A.uv(c + 1.65, 0.35), A.uv(c - 1.65, 0.35), H, F(0.35) - 0.1, W, part='wood', proud=0.0, seed=20 + i, lit=0.4, yg=lambda s: F(0.35)); win(f, 1.65, 2.2, 56.35, 57.8, 4); f.done()
        for s in (-1, 1): side([(c + 1.65 * s, 0.35, F(0.35) - 0.1), (c + 1.65 * s, 0.35, H), (c + 1.65 * s, v0, H)], (*(A.D * s), 0)); pl([(c + 1.95 * s, v0, H), (c + 1.95 * s, -0.1, H), (c, 1.4, 59.6), (c, 59.6 - E0 - 0.5, 59.6)], (0,), (0, 1))
        pl([(c - 1.95, -0.1, H), (c + 1.95, -0.1, H), (c, 1.4, 59.6)], (0,))
    hips(k, PL, [((*m(u0, R), YR), (*m(u1, R), YR)), ((*m(15, 2.6), YW), (*m(15, R - 0.8), YW)), ((*m(15, 10.9), YW), (*m(15, R + 0.8), YW)), ((*m(24.65, 15.5), 60.9), (*m(24.65, 9.0), 60.9))], dim(RF, 1.1), w=0.2, lift=t + 0.03)
    box(k, A, 23.6, 24.5, 5.7, 6.5, 60.4, 63.7, 0x6a6560, 'plaster'); box(k, A, 23.5, 24.6, 5.6, 6.6, 63.7, 63.82, 0x3c3d44); [cowl(k, A, u, 8.4, B(8.4), 0.7, 0.12) for u in (8.0, 19.0)]
    PL.house(4997, 15607.4, 2950.6, W, hide=True); PL.bare(15580, 2925, 15634, 2975); k.shade(1.3, 24, 0.75); PL.save({'maja': k})

ALL = dict(jakobi=jakobi, maxima=maxima, grossi=grossi, konsum=konsum, meie=meie, linn=linn, kultuur=kultuur, metod=metod, raamat=raamat, pesula=pesula, pikk=pikk)
if __name__ == '__main__':
    for n in sys.argv[1:] or ALL: ALL[n](); print(n)
