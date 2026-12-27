"""Pirita Keskus at the end of Kloostrimetsa tee, on the lap's left turn onto Merivälja tee (Martin, 27 Dec 2026: "add blendered look to all
houses and objects around the pirita kose kloostrimetsa track now aswell"): the white drum on the corner with its band of windows and the
wood-lined entrance, the two wings with their terraces, the parcel lockers, and what stands before it: planters, advert stands, the sign gantry.
The outlines and heights are those of src/world/tln/piritakeskus.js (its painted house, after Martin's street pictures of 2024), whose kerbs,
trees and solids stay what a car meets. Models round (-668, -607), their height from the plaza at the drum's foot.

    /path/to/python-with-bpy tools/tln/blender/piritakeskus.py        (writes public/data/tln/bake/piritakeskus.bin; some seconds)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                    # noqa: F401
from fronts import Front, clip                # noqa: F401
from parts import Face, Kit, dim, write

O = (-668.0, -607.0)
EDGE = [(-685.0, -618), (-685.0, -612), (-684.9, -605), (-684.2, -600.5), (-682.5, -596.5), (-680, -593.6), (-677, -591.9), (-673.5, -591.0), (-670, -590.7), (-666.5, -591.1), (-663.6, -592.0)]
DRUM_H, WING_H, WEST_H, RAIL = 11.3, 7.2, 6.5, 1.1
WING_END, WEST, ENTRANCE = (-623.6, -597.6), [(-679.4, -639.4), (-684.2, -618)], (-684.1, -600.2)
LOCKERS = [(2.3, 3.3, 0xc8102e, 'dpd'), (5.6, 3.0, 0x8d9196, None), (8.9, 7.6, 0xf26a1b, 'omniva'), (16.7, 2.4, 0xffcc00, 'DHL')]
GANTRY = [(-681.6, -579.7), (-679.8, -566.8)]
WHITE, GREY, FRAME, STEEL, RED = 0xf1f0ec, 0xb4b4b0, 0x3a4048, 0x6c7177, 0xd2233c


def drum_line():
    P = []
    for x, z in EDGE:
        d = math.hypot(x - O[0], z - O[1]); P.append((x - (x - O[0]) / d * 0.8, z - (z - O[1]) / d * 0.8))
    out = [P[0]]                                                             # (kerb.js rounded(), once)
    for a, b in zip(P, P[1:]): out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
    return out + [P[-1]]


class Line:
    """A wall's line on the ground: metres along it and metres out from it, its way turning evenly from piece to piece."""
    def __init__(self, pts):
        self.p = [(x - O[0], z - O[1]) for x, z in pts]; self.c = [0.0]
        for a, b in zip(self.p, self.p[1:]): self.c.append(self.c[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.L = self.c[-1]; d = [((b[0] - a[0]), (b[1] - a[1])) for a, b in zip(self.p, self.p[1:])]; d = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in d]
        self.t = [d[0]] + [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(d, d[1:])] + [d[-1]]

    def at(self, s):
        j = 0; q = min(max(s, 0), self.L)
        while j < len(self.c) - 2 and self.c[j + 1] < q: j += 1
        f = (q - self.c[j]) / (self.c[j + 1] - self.c[j]); a, b, t, u = self.p[j], self.p[j + 1], self.t[j], self.t[j + 1]
        w = (t[0] + (u[0] - t[0]) * f, t[1] + (u[1] - t[1]) * f); l = math.hypot(*w); w = (w[0] / l, w[1] / l); past = s - q
        return a[0] + (b[0] - a[0]) * f + w[0] * past, a[1] + (b[1] - a[1]) * f + w[1] * past, w


def bend(k, flat, line, step=1.3):
    """What was built along a straight front (u along, v out) laid along a line; long faces cut so that they follow it."""
    for f in flat.f:
        V = list(zip(f.p, f.c)); lo, hi = min(p[0] for p in f.p), max(p[0] for p in f.p); cuts = [lo]
        if step:
            n = math.floor(lo / step) + 1
            while n * step < hi - 0.02:
                if n * step > lo + 0.02: cuts.append(n * step)
                n += 1
        cuts.append(hi)
        for a, b in zip(cuts, cuts[1:]):
            P = V
            for x, sg in ((a, 1), (b, -1)):
                if len(cuts) == 2: break
                R = []
                for i, (p, c) in enumerate(P):
                    q, e = P[i - 1]; dp, dq = (p[0] - x) * sg, (q[0] - x) * sg
                    if (dp < -1e-9) != (dq < -1e-9):
                        t = dq / (dq - dp); R.append((tuple(m + (n - m) * t for m, n in zip(q, p)), tuple(m + (n - m) * t for m, n in zip(e, c))))
                    if dp >= -1e-9: R.append((p, c))
                P = R
            if len(P) < 3: continue
            pts, nor = [], []
            for p, _ in P:
                x, z, w = line.at(p[0]); o = p[2]; pts.append((x - w[1] * o, p[1], z + w[0] * o))
                n = f.n; nor.append((w[0] * n[0] - w[1] * n[2], n[1], w[1] * n[0] + w[0] * n[2]))
            up = abs(f.n[1]) > 0.7; g = Face(f.part, pts, [c for _, c in P], tuple(sum(q[i] for q in nor) / len(nor) for i in range(3)), nor, f.lit,
                [(p[0], p[2]) if up else (p[0] + p[2], p[1]) for p, _ in P]); g.lift = f.lift
            if len(pts) <= 4: k.f.append(g)
            else:
                for i in range(1, len(pts) - 1): h = Face(g.part, [pts[0], pts[i], pts[i + 1]], [g.c[0], g.c[i], g.c[i + 1]], g.n, [nor[0], nor[i], nor[i + 1]], g.lit, [g.uv[0], g.uv[i], g.uv[i + 1]]); h.lift = g.lift; k.f.append(h)


def front(L, top, seed): f = Front(Kit(), (0, 0), (L, 0), top, -0.4, WHITE, proud=0.0, yg=lambda s: 0.0, seed=seed, foot=0.8); return f


def band(f, a, b, y0, y1, bays, depth=0.3, rail=None, frame=FRAME):
    """A row of big panes, some of the rooms behind it lit."""
    o = f.cut((a + b) / 2, b - a, y0, y1, depth=depth); w = (b - a) / bays; x = a
    for i in range(bays):
        bay = dict(o, s0=a + w * i, s1=a + w * (i + 1), w=w, s=a + w * (i + 0.5)); lit = (i * 7 + bays) % 5 in (1, 3); f.glaze(bay, depth, lit=lit, curtain=False)
        if lit:                                                              # (what stands in the room: tables, plants)
            q = bay['s0'] + 0.2
            while q < bay['s1'] - 0.5: g = f.rnd.uniform(0.25, 0.7); t = f.rnd.uniform(0.3, 0.9); f.pane(o, q, q + g, y0, y0 + t, depth - 0.02, dim(f.rnd.choice((0x6b5a58, 0x55606f, 0x5f6a55)), f.rnd.uniform(0.5, 0.9)), 'plaster'); q += g + f.rnd.uniform(0.2, 0.7)
    f.bars(o, depth, depth - 0.09, frame, [(a + w * i, 0.08) for i in range(1, bays)], [(rail, 0.06)] if rail else [], 0.08)
    return o


def railing(f, y, o=-0.12):
    k, L = f.k, f.L; n = round(L / 1.5)
    for i in range(n + 1): s = 0.04 + (L - 0.08) * i / n; f.box('metal', s - 0.025, s + 0.025, o - 0.025, o + 0.025, y, y + RAIL - 0.02, STEEL, 'bt')
    k.tube('metal', [(0, o, y + RAIL), (L, o, y + RAIL)], 0.032, STEEL, 6)
    for h in (0.3, 0.58, 0.84): f.box('metal', 0, L, o - 0.012, o + 0.012, y + h, y + h + 0.03, STEEL, 'lr')


def drum(k):
    ln = Line(drum_line()); f = front(ln.L, DRUM_H, 5); t = f.k
    E = min(range(len(ln.p)), key=lambda j: math.hypot(ln.p[j][0] + O[0] - ENTRANCE[0], ln.p[j][1] + O[1] - ENTRANCE[1])); uE = ln.c[E]
    a, b = max(1.5, uE - 12), min(ln.L - 2.2, uE + 20.5)
    band(f, a, b, 6.3, 8.75, round((b - a) / 2.9), 0.35, 7.55)
    f.box('concrete', a - 0.2, b + 0.2, 0, 0.12, 6.12, 6.3, 0xc6c6c2)
    f.box('metal', a - 0.3, b + 0.3, 0, 1.0, 8.8, 8.96, 0x9ea2a6, ''); f.box('metal', a - 0.3, b + 0.3, 0.96, 1.03, 8.72, 9.02, 0x7c8084, '')
    n = round((b - a) / 2.9)
    for i in range(n + 1): s = a + (b - a) * i / n; f.box('metal', s - 0.03, s + 0.03, 0.02, 0.95, 8.66, 8.8, 0x8a8e92, 'l' if i < 0 else '')
    # the entrance: boards round a deep recess, three steps up into it between two columns, glass and its doors behind
    f.zone(0.0, 4.4, 0x9a6a42, 'boards', uE - 4.7, uE + 4.7); D = 1.3
    o = f.cut(uE, 7.4, 0.0, 3.95, depth=D, reveal=0x8b5b36, floor=False); s0, s1 = o['s0'], o['s1']
    for i in range(3): f.quad('stone', [(s0, -0.34 * i, 0.15 * i), (s1, -0.34 * i, 0.15 * i), (s1, -0.34 * i, 0.15 * i + 0.15), (s0, -0.34 * i, 0.15 * i + 0.15)], 0xa9a7a1, (0, 1, 0)); f.quad('stone', [(s0, -0.34 * i, 0.15 * i + 0.15), (s1, -0.34 * i, 0.15 * i + 0.15), (s1, -0.34 * (i + 1) if i < 2 else -D, 0.15 * i + 0.15), (s0, -0.34 * (i + 1) if i < 2 else -D, 0.15 * i + 0.15)], 0xb9b7b1, (0, 0, 1))
    q = dict(o, y0=0.45)
    for i in range(4): c = dict(q, s0=s0 + 1.85 * i, s1=s0 + 1.85 * (i + 1), w=1.85); f.glaze(c, D, lit=i in (1, 2), curtain=False)
    f.bars(q, D, D - 0.08, 0x4a5058, [(s0 + 1.85 * i, 0.08) for i in range(1, 4)], [(2.78, 0.07)], 0.08)
    for s in (uE - 0.12, uE + 0.12): f.box('metal', s - 0.02, s + 0.02, -D + 0.08, -D + 0.13, 1.1, 2.0, 0xc4c8cc, '')
    for s in (uE - 1.75, uE + 1.75): t.lathe('plaster', s, -0.18, [(0.19, 0.0), (0.19, 0.16), (0.16, 0.2), (0.16, 3.8), (0.2, 3.95)], 0xecebe6, 14, False)
    f.box('metal', s0 - 1.0, s1 + 1.0, 0, 0.05, 4.4, 4.5, 0x5a4a3e, '')
    for s in (uE - 2.6, uE, uE + 2.6): f.box('lamp', s - 0.12, s + 0.12, -0.75, -0.51, 3.9, 3.945, 0xffe2b0, 't', True)
    f.sign(uE, 4.76, 'Rimi', 0.94, 0xc2c5c9, 0.12); f.sign(uE, 9.62, 'KESKUS', 0.62, RED, 0.1, space=1.5)
    for s in (uE - 8.6, min(ln.L - 3.2, uE + 17.6)):                          # the portholes: a round pane in a white ring
        if s < 1.2: continue
        R = [(math.cos(math.tau * i / 24), math.sin(math.tau * i / 24)) for i in range(25)]
        for (c0, e0), (c1, e1) in zip(R, R[1:]):
            f.quad('glass', [(s, 0.02, 2.95), (s + c0 * 0.86, 0.02, 2.95 + e0 * 0.86), (s + c1 * 0.86, 0.02, 2.95 + e1 * 0.86)], lambda u, v, y: dim(0x3d4a5e, 0.75 + 0.25 * (y - 2)), (0, 1, 0))
            for r0, o0, r1, o1, out in ((0.86, 0.02, 0.9, 0.1, -1), (0.9, 0.1, 1.0, 0.1, 0), (1.0, 0.1, 1.05, 0.0, 1)):
                m = ((c0 + c1) / 2 * out, 1 if out == 0 else 0.3, (e0 + e1) / 2 * out)
                f.quad('plaster', [(s + c0 * r0, o0, 2.95 + e0 * r0), (s + c1 * r0, o0, 2.95 + e1 * r0), (s + c1 * r1, o1, 2.95 + e1 * r1), (s + c0 * r1, o1, 2.95 + e0 * r1)], 0xe2e2de, m)
        f.box('metal', s - 0.03, s + 0.03, 0.02, 0.05, 2.09, 3.81, 0x59606a, 'bt')
    f.plinth(0.24, GREY, 0.05, 'concrete'); f.string(0, ln.L, DRUM_H - 0.5, 0xe9e8e3, 0.12, 0.06); f.box('metal', 0, ln.L, -0.3, 0.09, DRUM_H - 0.02, DRUM_H + 0.09, 0x96989a, '')
    f.quad('plaster', [(0, -0.28, DRUM_H - 0.4), (ln.L, -0.28, DRUM_H - 0.4), (ln.L, -0.28, DRUM_H), (0, -0.28, DRUM_H)], dim(WHITE, 0.85), (0, -1, 0))
    # the red letters on the roof, on their frame
    f.sign(uE, DRUM_H + 0.35, 'PIRITA', 1.75, RED, 0.16, o=-0.1, space=1.25)
    for y in (DRUM_H + 0.62, DRUM_H + 1.75): f.box('metal', uE - 5.6, uE + 5.6, -0.2, -0.15, y, y + 0.05, STEEL, '')
    for i in range(7): s = uE - 5.4 + 1.8 * i; f.box('metal', s - 0.03, s + 0.03, -0.21, -0.15, DRUM_H - 0.4, DRUM_H + 1.95, STEEL, 'b'); t.bar('metal', (s, -0.2, DRUM_H + 1.5), (s, -1.1, DRUM_H - 0.38), 0.05, 0.05, STEEL)
    f.done(rows=(3.0, 4.6, 5.6, 9.4), cap=False); bend(k, t, ln, 1.0)
    P = [ln.at(s) for s in [ln.L * i / 40 for i in range(41)]]; y = DRUM_H - 0.4
    for (x0, z0, w0), (x1, z1, w1) in zip(P, P[1:]): k.face('concrete', [(0, 0, y), (x0 + w0[1] * 0.28, z0 - w0[0] * 0.28, y), (x1 + w1[1] * 0.28, z1 - w1[0] * 0.28, y)], 0x63666b, (0, 0, 1))
    for x, z, w in (P[0], P[-1]): k.face('plaster', [(x, z, 6), (0, 0, 6), (0, 0, DRUM_H), (x, z, DRUM_H)], WHITE, (x, z - 40, 0) if w[1] > 0.5 else (1, -0.4, 0))
    for x, z, s, h in ((-5, 4, 1.6, 1.1), (-2, 8, 1.1, 0.8), (-9, -2, 2.2, 1.3)): k.box('metal', x - s / 2, x + s / 2, z - s / 2, z + s / 2, y, y + h, 0x9a9da1)     # (what airs the shop)
    return ln


def wing(k, a):
    ln = Line([a, WING_END]); f = front(ln.L, WING_H, 9); L = ln.L; t = f.k; x = 1.5
    while x + 2.3 < L - 0.8: f.win(x + 1.15, 2.3, 3.95, 5.4, panes=(3, 1), frame=FRAME, fw=0.07, mull=0.06, bar=0.05, depth=0.2, sill=0xcfcfcb, lit=round(x / 3.15) % 4 == 2); x += 3.15
    x = 20.4
    while x + 2.3 < L - 0.8: f.win(x + 1.15, 2.3, 1.0, 2.5, panes=(3, 1), frame=FRAME, fw=0.07, bar=0.05, depth=0.2, sill=0xcfcfcb); x += 6.3
    f.sign(5.2, 3.12, 'my', 0.36, RED, 0.06); f.sign(6.9, 3.12, 'fitness', 0.36, 0x6f7378, 0.06)
    f.box('metal', 9.1, 12.3, 0, 0.1, 3.02, 3.55, 0x2f6fb5, ''); f.sign(10.7, 3.19, 'FITPOINTEE', 0.2, 0xffffff, 0.02, o=0.1)
    f.plinth(0.22, GREY, 0.05, 'concrete'); f.box('metal', 0, L, -0.3, 0.08, WING_H - 0.02, WING_H + 0.05, 0x96989a, 'lr'); f.string(0, L, WING_H - 0.42, 0xe9e8e3, 0.1, 0.05)
    for s in (13.6, 27.0, L - 0.35): f.pipe(s, 0.0, WING_H - 0.1, 0x8a8e92)
    railing(f, WING_H + 0.05); f.done(rows=(2.8, 3.7, 5.8), cap=False)
    f.quad('concrete', [(0, -0.3, WING_H - 0.05), (L, -0.3, WING_H - 0.05), (L, -3.3, WING_H - 0.05), (0, -3.3, WING_H - 0.05)], 0xd9cfb4, (0, 0, 1))
    f.quad('plaster', [(L, 0, -0.4), (L, -3.3, -0.4), (L, -3.3, WING_H), (L, 0, WING_H)], dim(WHITE, 0.94), (1, 0, 0))
    # the parcel lockers: doors with their gaps, a screen, the name on the lid
    for u, w, col, name in LOCKERS:
        t.box('metal', u, u + w, 0.02, 0.8, -0.1, 2.3, dim(col, 0.62), 'b'); t.box('metal', u - 0.03, u + w + 0.03, 0.02, 0.88, 2.28, 2.36, 0x8b8f94, '')
        n = round((w - 0.12) / 0.5); d = (w - 0.12) / n; m = n // 2
        for i in range(n):
            for j in range(6):
                if i == m and j in (2, 3, 4): continue
                x0 = u + 0.06 + d * i; y = 0.12 + 0.31 * j; t.face('metal', [(x0 + 0.012, 0.815, y + 0.012), (x0 + d - 0.012, 0.815, y + 0.012), (x0 + d - 0.012, 0.815, y + 0.298), (x0 + 0.012, 0.815, y + 0.298)], dim(col, 0.94 + 0.06 * ((i * 3 + j * 5) % 4) / 3), (0, 1, 0))
        x0 = u + 0.06 + d * m; t.box('metal', x0, x0 + d, 0.78, 0.83, 0.74, 1.67, 0x20242a, 'n'); t.face('lamp', [(x0 + 0.06, 0.834, 1.24), (x0 + d - 0.06, 0.834, 1.24), (x0 + d - 0.06, 0.834, 1.56), (x0 + 0.06, 0.834, 1.56)], 0x7fa6c4, (0, 1, 0), True)
        t.face('metal', [(u + 0.06, 0.815, 2.0), (u + w - 0.06, 0.815, 2.0), (u + w - 0.06, 0.815, 2.26), (u + 0.06, 0.815, 2.26)], col, (0, 1, 0))
        if name: f.sign(u + w / 2, 2.05, name, 0.17, 0xd40511 if name == 'DHL' else 0xffffff, 0.012, o=0.816)
    bend(k, t, ln, 0)


def west(k):
    ln = Line(WEST); f = front(ln.L, WEST_H, 3); L = ln.L; x = 0.5; i = 0
    while x + 2.3 < L:
        for j, (ya, yb) in enumerate(((0.5, 3.0), (3.55, 5.95))): f.win(x + 1.15, 2.3, ya, yb, panes=(2, 1), frame=0xe6e5e0, fw=0.08, depth=0.18, sill=None if j == 0 else 0xcfcfcb, lit=(i * 3 + j) % 5 == 1, trans=0.72)
        x += 2.7; i += 1
    f.plinth(0.22, GREY, 0.05, 'concrete'); f.box('metal', 0, L, -0.3, 0.08, WEST_H - 0.02, WEST_H + 0.05, 0x96989a, 'lr'); railing(f, WEST_H + 0.05); f.done(rows=(3.3,), cap=False)
    y, m = WEST_H - 0.05, L * 0.62
    f.quad('lawn', [(0, -0.3, y), (m, -0.3, y), (m, -9, y), (0, -9, y)], 0x9fc48d, (0, 0, 1)); f.quad('concrete', [(m, -0.3, y), (L, -0.3, y), (L, -9, y), (m, -9, y)], 0xcfc9b8, (0, 0, 1))
    for s, o in ((0, (-1, 0, 0)), (L, (1, 0, 0))): f.quad('plaster', [(s, 0, -0.4), (s, -9, -0.4), (s, -9, WEST_H), (s, 0, WEST_H)], dim(WHITE, 0.94), o)
    bend(k, f.k, ln, 0)


def planter():
    k = Kit(); a = 0.55
    for i in range(4):                                                        # boards round a box of earth, corner posts
        y = 0.02 + 0.175 * i
        for s in (-1, 1): k.box('wood', -a + 0.05, a - 0.05, s * (a - 0.04), s * a, y, y + 0.165, dim(0x8a684f, 0.92 + 0.08 * (i % 2)), ''); k.box('wood', s * (a - 0.04), s * a, -a + 0.05, a - 0.05, y, y + 0.165, dim(0x8a684f, 1 - 0.07 * (i % 2)), '')
    for s in (-1, 1):
        for t in (-1, 1): k.box('wood', s * a, s * (a - 0.09), t * a, t * (a - 0.09), -0.05, 0.74, 0x6f523e)
    k.face('concrete', [(-a + 0.04, -a + 0.04, 0.66), (a - 0.04, -a + 0.04, 0.66), (a - 0.04, a - 0.04, 0.66), (-a + 0.04, a - 0.04, 0.66)], 0x4a4038, (0, 0, 1))
    return k.shade(0.5, ground=0.0)


def ad():
    """An advert stand: its face along v, seen from both sides (u)."""
    k = Kit(); k.box('metal', -0.09, 0.09, -0.25, 0.25, -0.05, 0.52, 0x2a2d33); k.box('metal', -0.14, 0.14, -0.42, 0.42, -0.05, 0.05, 0x3a3d43); k.box('metal', -0.1, 0.1, -0.68, 0.68, 0.5, 2.45, 0x2a2d33, '')
    for s in (-1, 1):
        f = Front(k, (0.1 * s, -0.65 * s), (0.1 * s, 0.65 * s), 2.4, 0.5, 0x2f7fd0, proud=0.0) if s < 0 else Front(k, (0.1, 0.65), (0.1, -0.65), 2.4, 0.5, 0x2f7fd0, proud=0.0)
        if (f.n[0] > 0) != (s > 0): f = Front(k, f.b, f.a, 2.4, 0.5, 0x2f7fd0, proud=0.0)
        f.quad('lamp', [(0.06, 0.004, 0.57), (1.24, 0.004, 0.57), (1.24, 0.004, 2.38), (0.06, 0.004, 2.38)], lambda u, v, y: 0x2a5f9c if y < 1 else 0x4a90cc, f.dirs()[0], True)
        R = [(math.cos(math.tau * i / 20), math.sin(math.tau * i / 20)) for i in range(21)]
        for (c0, e0), (c1, e1) in zip(R, R[1:]): f.quad('lamp', [(0.78, 0.007, 1.33), (0.78 + c0 * 0.36, 0.007, 1.33 + e0 * 0.36), (0.78 + c1 * 0.36, 0.007, 1.33 + e1 * 0.36)], 0xffd872, f.dirs()[0], True)
        f.sign(0.65, 1.98, 'PIRITA', 0.15, 0xffffff, 0.002, 'lamp', 0.01, True); f.sign(0.65, 1.8, 'KESKUS', 0.1, 0xffffff, 0.002, 'lamp', 0.01, True)
        f.box('metal', 0.0, 1.3, 0, 0.03, 0.5, 0.57, 0x2a2d33, ''); f.box('metal', 0.0, 1.3, 0, 0.03, 2.38, 2.45, 0x2a2d33, '')
    return k.shade(0.5, ground=0.0)


def gantry(L):
    """The sign gantry over the road, its north pole at 0, along +u; y = 0 is 6.7 m under its beam."""
    k = Kit(); c = 0xa6aaae; T = 6.7
    for s in (0, L): k.lathe('metal', s, 0, [(0.3, -0.9), (0.3, 0.04), (0.19, 0.06), (0.17, 0.5), (0.155, T + 0.3), (0.05, T + 0.36)], c, 14); [k.lathe('metal', s + 0.24 * math.cos(q), 0.24 * math.sin(q), [(0.03, 0.03), (0.03, 0.1)], 0x7a7e84, 6) for q in (0.8, 2.4, 3.9, 5.5)]
    for y in (T - 0.18, T + 0.13):
        for v in (-0.13, 0.13): k.box('metal', 0, L, v - 0.03, v + 0.03, y - 0.03, y + 0.03, c, 'we')
    n = round(L / 0.62)
    for i in range(n):
        a, b = L * i / n, L * (i + 1) / n; lo, hi = (T - 0.18, T + 0.13) if i % 2 else (T + 0.13, T - 0.18)
        for v in (-0.13, 0.13): k.bar('metal', (a, v, lo), (b, v, hi), 0.03, 0.03, dim(c, 0.92))
        k.bar('metal', (a, -0.13 if i % 2 else 0.13, T + 0.13), (b, 0.13 if i % 2 else -0.13, T + 0.13), 0.03, 0.03, dim(c, 0.95))
    m = L * 0.42                                                               # the board over the lanes to the junction, its dark face to the traffic
    k.box('metal', m - 1.85, m + 1.85, -0.3, -0.2, T - 1.0, T + 0.9, 0x5d6167, '')
    for v, d in ((-0.3, -1), (-0.2, 1)):
        k.face('metal', [(m - 1.78, v + d * 0.004, T - 0.93), (m + 1.78, v + d * 0.004, T - 0.93), (m + 1.78, v + d * 0.004, T + 0.83), (m - 1.78, v + d * 0.004, T + 0.83)], 0x22252a if d > 0 else 0x8b8f94, (0, d, 0))
    for y in (T - 0.35, T + 0.25): k.box('metal', m - 1.78, m + 1.78, -0.2, -0.185, y - 0.012, y + 0.012, 0x101215, 'n'); k.box('metal', m - 1.8, m + 1.8, -0.36, -0.3, y - 0.03, y + 0.03, c, 's')
    for s in (m - 1.2, m + 1.2): k.box('metal', s - 0.04, s + 0.04, -0.4, -0.13, T - 0.9, T + 0.8, c, '')
    return k.shade(0.6)


if __name__ == '__main__':
    house = Kit(); ln = drum(house); e = ln.p[-1]; wing(house, (e[0] + O[0], e[1] + O[1])); west(house); house.shade(1.6, 32, ground=0.0)
    write('piritakeskus', dict(house=house, planter=planter(), ad=ad(), gantry=gantry(math.hypot(GANTRY[1][0] - GANTRY[0][0], GANTRY[1][1] - GANTRY[0][1]))))
