"""The houses round the crossing of Tartu maantee, Liivalaia and Pronksi, Tallinn (Martin, 24 Dec 2026, with fifteen street pictures:
"perhaps revamp the end of tartu mnt in tallin with its nice shiny buildings"): the corner house of Tartu mnt 18 (Marsh, Bigbank), the
two beside it (16, with Pindi at its foot, and the yellow Tornimäe 7), Novira Plaza, Stockmann, the ribbed house behind it on Liivalaia
and OlyBet. They were blue painted blocks (src/world/tln/kanga.js). Their walls are the map's own (the laser scanned bodies, so what
a car meets is where it was); what they are clad in is off his pictures and the slanted air photos (none of them in the repository).

    /tmp/bv/bin/python tools/tln/blender/tartumnt.py [novira ...]          (a Python 3.13 with bpy 5.3.1, shapely)

-> public/data/tln/bake/{tartumnt,stockmann}.bin and their lines in src/world/tln/remaster.json. The towers up the street are
citytowers.py's, whose walls, roofs and glass (`Wall.curtain`, src/world/curtain.js) these use.
"""
import math
import random
import sys

import bpy
import numpy as np
from shapely.geometry import Polygon, box

from citytowers import DARK, PALE, ROOF, STEEL, WHITE, Deck, faces, rail, roofs, walls
import mapdata as M
from parts import Face, Kit, dim, mixed, normal_of, soft
from place import Place

BOLD = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
PL = Place('tartumnt', (-4705.0, 3375.0), 0.0)
PS = Place('stockmann', (-4790.0, 3495.0), 0.0)


# ---------------------------------------------------------------- a wall that goes round a corner
class Path:
    """A line on the ground that a wall follows, left to right as seen from outside: P(s, o, y) a point o m before it."""
    def __init__(self, PL, pts):
        self.p = [(x - PL.o[0], z - PL.o[1]) for x, z in pts]; self.s = [0.0]
        for a, b in zip(self.p, self.p[1:]): self.s.append(self.s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        self.L = self.s[-1]; self.seg = []
        for a, b in zip(self.p, self.p[1:]): l = math.hypot(b[0] - a[0], b[1] - a[1]); self.seg.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
        self.nor = [self.seg[0]]
        for a, b in zip(self.seg, self.seg[1:]): v = (a[0] + b[0], a[1] + b[1]); l = math.hypot(*v); self.nor.append((v[0] / l, v[1] / l))
        self.nor.append(self.seg[-1])

    def at(self, s):
        """That place of it: the point and the way it looks out, turning evenly from corner to corner."""
        i = max(0, min(len(self.seg) - 1, next((i for i, q in enumerate(self.s[1:]) if s <= q), len(self.seg) - 1))); t = (s - self.s[i]) / (self.s[i + 1] - self.s[i]); a, b = self.p[i], self.p[i + 1]; u = min(1, max(0, t)); m, n = self.nor[i], self.nor[i + 1]
        v = (m[0] + (n[0] - m[0]) * u, m[1] + (n[1] - m[1]) * u); l = math.hypot(*v); return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (v[0] / l, v[1] / l)

    def P(self, s, o, y): p, n = self.at(s); return (p[0] + n[0] * o, p[1] + n[1] * o, y)
    def N(self, s): n = self.at(s)[1]; return (n[0], n[1], 0.0)


def strip(k, part, W, s0, s1, y0, y1, col, o=0.0, uv=None, lit=False, look=None, y2=None):
    """That stretch of a path's wall from y0 to y1 (y2 at its right end), round where the path turns. look: +1 its top seen, -1 its underside (then
    y0 is its height and o a pair of distances)."""
    S = [s0, *[q for q in W.s if s0 + 0.02 < q < s1 - 0.02], s1]; top = lambda s: y1 if y2 is None else y1 + (y2 - y1) * (s - s0) / (s1 - s0)
    for a, b in zip(S, S[1:]):
        if look: q, m = [W.P(a, o[0], y0), W.P(b, o[0], y0), W.P(b, o[1], y0), W.P(a, o[1], y0)], [(0, 0, look)] * 4; t = None
        else: q, m, t = [W.P(a, o, y0), W.P(b, o, y0), W.P(b, o, top(b)), W.P(a, o, top(a))], [W.N(a), W.N(b), W.N(b), W.N(a)], [(uv or (lambda s, y: (s, y)))(s, y) for s, y in ((a, y0), (b, y0), (b, top(b)), (a, top(a)))]
        p = [(x, y - k.y0, z) for x, z, y in q]; n = normal_of(p); m = [(x, y, z) for x, z, y in m]
        if n == (0.0, 0.0, 0.0): continue
        if sum(i * sum(v[j] for v in m) for j, i in enumerate(n)) < 0: p.reverse(); m.reverse(); q.reverse(); t = t and t[::-1]; n = tuple(-x for x in n)
        c = [soft(col(*x)) if callable(col) else soft(col) for x in q]; k.f.append(Face(part, p, c, n, m, lit=lit, uv=t))


def ledge(k, part, W, s0, s1, o0, o1, y0, y1, col):
    """A bar along a path's wall, from o0 to o1 before it."""
    strip(k, part, W, s0, s1, y0, y1, col, o1); strip(k, part, W, s0, s1, y1, y1, col, (o0, o1), look=1); strip(k, part, W, s0, s1, y0, y0, dim(col, 0.7), (o0, o1), look=-1)
    for s, e in ((s0, -1), (s1, 1)): a, b = W.P(s, o0, y0), W.P(s, o1, y0); n = W.N(s); k.face(part, [a, b, (b[0], b[1], y1), (a[0], a[1], y1)], dim(col, 0.85), (e * n[1], -e * n[0], 0))


def glass(k, W, s0, s1, y0, y1, kind, bay, row, col=0xaab4c0, o=0.0, base=None, seed=0):
    """Coated glass along a path (Wall.curtain's way)."""
    n = max(1, round((s1 - s0) / bay)); b = (s1 - s0) / n; i0 = random.Random(f'{s0:.1f} {y0:.1f} {seed}').randrange(8); base = y0 if base is None else base
    strip(k, 'curtain ' + kind, W, s0, s1, y0, y1, col, o, uv=lambda s, y: (i0 + (s - s0) / b, (y - base) / row), lit=True)


def word(k, W, s, y, text, h, col=WHITE, depth=0.16, o=0.06, wide=1.0, fat=0.0, font=BOLD, space=1.0, part='metal', side=None):
    """Letters on a wall or a path, s their middle, y their foot, h a capital's height; wide: drawn out so much, fat: their strokes thicker, side: the colour of their edges. They go round with a path."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = h / 0.72; cu.align_x = 'CENTER'; cu.resolution_u = 2; cu.space_character = space; cu.offset = fat
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = [(q.co.x * wide, q.co.y) for q in me.vertices]; near = (lambda a: W.N(a)) if isinstance(W, Path) else (lambda a: W.N); edges = {}
    for poly in me.polygons:
        q = [V[i] for i in poly.vertices]
        for i in range(1, len(q) - 1): k.face(part, [W.P(s + a, o + depth, y + b) for a, b in (q[0], q[i], q[i + 1])], col, near(s + q[0][0]))
        i = list(poly.vertices)
        for a, b in zip(i, i[1:] + i[:1]): edges[a, b] = 1
    for a, b in edges:
        if (b, a) in edges or depth < 0.05: continue
        p, q = V[a], V[b]; dx, dy = q[0] - p[0], q[1] - p[1]; n = near(s + p[0]); t = (n[1], -n[0])
        k.face(part, [W.P(s + p[0], o, y + p[1]), W.P(s + q[0], o, y + q[1]), W.P(s + q[0], o + depth, y + q[1]), W.P(s + p[0], o + depth, y + p[1])], dim(col, 0.8) if side is None else side, (dy * t[0], dy * t[1], -dx))
    ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)


def win(w, s, y, wide, high, n=1, m=1, kind='window', col=0xa3aebb, o=0.02, sill=0xd9dcdd):
    """A window of a plain wall, s its left end, y its foot: panes of glass whose frames are the glass's own program (no shape), a sill under it."""
    r = random.Random(f'{w.at(s)[0]:.1f} {y:.1f}') if hasattr(w, 'o') and not isinstance(w, Path) else random.Random(f'{s:.1f} {y:.1f}'); i, j = r.randrange(8), r.randrange(8); N = w.N(s) if isinstance(w, Path) else w.N
    q = ((0, 0), (1, 0), (1, 1), (0, 1)); w_ = [w.P(s + wide * a, o, y + high * b) for a, b in q]; k = w.k; k.face('curtain ' + kind, w_, col, N, lit=True, uv=[(i + n * a, j + m * b) for a, b in q])
    if sill is not None: w.box('metal', s - 0.05, s + wide + 0.05, 0, 0.12, y - 0.10, y, sill, '')


def ground(w): return M.ground(*w.at(w.L / 2, 1.0))
def flags(k, PL, at, y0, y1, cols):
    """Flags hanging on their poles."""
    for (x, z), c in zip(at, cols):
        u, v = x - PL.o[0], z - PL.o[1]; k.tube('metal', [(u, v, y0), (u, v, y1)], 0.05, 0xe3e6e8, 5); c = c if isinstance(c, tuple) else (c,)
        for i, h in enumerate(c):
            t = 1.5 / len(c); a, b = y1 - 0.15 - i * t, y1 - 0.15 - (i + 1) * t
            for s0, s1, d in ((0, 0.5, 0.10), (0.5, 0.95, -0.08)): k.face('plaster', [(u + 0.05 + s0, v + (0 if s0 == 0 else 0.10), a - s0 * 0.5), (u + 0.05 + s1, v + 0.10 + d * 0.5, a - s1 * 0.5), (u + 0.05 + s1, v + 0.10 + d * 0.5, b - s1 * 0.5), (u + 0.05 + s0, v + (0 if s0 == 0 else 0.10), b - s0 * 0.5)], h, (0, 1, 0)); k.face('plaster', [(u + 0.05 + s0, v + (0 if s0 == 0 else 0.10) - 0.01, a - s0 * 0.5), (u + 0.05 + s1, v + 0.09 + d * 0.5, a - s1 * 0.5), (u + 0.05 + s1, v + 0.09 + d * 0.5, b - s1 * 0.5), (u + 0.05 + s0, v + (0 if s0 == 0 else 0.10) - 0.01, b - s0 * 0.5)], h, (0, -1, 0))


# ---------------------------------------------------------------- Tartu mnt 18: two shafts of concrete round a drum of blue glass, silver glass up the street
CONC, FOOT = 0xa4a9a4, 14.2


def marsh(k):
    front = ((-4713.3, 3401.0), (-4712.9, 3399.7), (-4711.9, 3397.2)); g = 7.0
    for w in walls(k, PL, 659, -4715, 3383, 40):
        low = w.y0 < 6; W = w.n
        if faces(w, -0.59, 0.81, 0.99) and low and w.L > 20:                       # up Tartu maantee: a pale strip with bands of green glass, then the silver sheet
            w.face('concrete', w.zone(FOOT, 99, 0, 4.6), 0xb4b9b9)
            for i in range(8): win(w, 0.5, FOOT + 0.9 + 3.4 * i, 3.4, 1.35, 3, 1, 'drum', sill=0xc9cdce)
            w.face('metal', w.zone(-99, 99, 4.6, 5.6), 0x596166, -0.0)
            w.curtain(w.zone(FOOT, 99, 5.6, w.L - 0.9), 'stripes', 1.35, 3.4, y0=FOOT, col=0xb4bcc4)
            w.box('metal', w.L - 0.9, w.L + 0.1, 0, 0.22, FOOT - 0.2, 39.2, 0xaeb5b8, ''); w.box('metal', 5.5, w.L, 0, 0.35, FOOT - 0.35, FOOT, 0x6f7779, '')
            w.coping(0xc3c9ca, y=30, h=0.2); w.rail(w.y1 + 0.2, 5.6, 21.6, 0.5); w.rail(39.3, 21.9, w.L - 0.2, 0.5)
            word(k, w, w.L - 7.2, 18.6, 'Marsh', 1.35, WHITE, 0.35, 0.12, side=0x23272c); word(k, w, w.L - 6.6, 15.3, 'Bigbank', 1.05, WHITE, 0.25, 0.12, side=0x23272c)
            for a, b in ((0.0, 0.55), (0.75, 1.3)): k.face('metal', [w.P(w.L - 11.3 + a, 0.3, 19.2 - a * 0.3), w.P(w.L - 10.5 + a, 0.3, 19.7 - a * 0.3), w.P(w.L - 10.5 + a, 0.3, 19.1 - a * 0.3), w.P(w.L - 11.3 + a, 0.3, 18.6 - a * 0.3)], WHITE, w.N)
        elif faces(w, 0.70, -0.71, 0.99) and low and w.L > 25:                      # to the tram: the same glass between the shaft and a pier
            w.curtain(w.zone(FOOT, 99, 2.4, w.L - 0.9), 'stripes', 1.35, 3.4, y0=FOOT, col=0xb9b8b2, seed=2)
            w.face('concrete', w.zone(FOOT, 99, 0, 2.4), CONC); w.box('concrete', w.L - 0.9, w.L, 0, 0.18, 5, w.y1, 0xb2b7b5, ''); w.box('metal', 2.3, w.L - 0.9, 0, 0.35, FOOT - 0.35, FOOT, 0x6f7779, '')
            w.coping(0xc3c9ca, y=30, h=0.2); w.box('metal', 10.0, 14.8, 0, 0.1, 11.8, 13.4, 0x2c3338, ''); word(k, w, 12.4, 12.2, 'Bigbank', 0.95, WHITE, 0.12, 0.12)
        elif low and w.mid[1] > 3392 and w.L < 5:                                     # (the junction's side: below, in one go)
            continue
        elif low: w.face('concrete', w.poly, 0x8b8f8d); continue
        else:                                                                         # the crown: brown sheets, a band of windows, terraces round it
            band = w.y0 < 40 and w.L > 4
            w.face('metal', w.poly, 0x9a8375 if not band else 0x74777a)
            if band and w.L > 8: w.face('curtain drum', w.zone(39.9, 41.7, 0.4, w.L - 0.4), 0xaab4c0, 0.03, uv=lambda s, y: (s / 1.6, (y - 39.9) / 1.8)); [w.upright(w.zone(39, 43), s, 0.12, 0.3, 0xa7adac, part='concrete') for s in np.arange(4, w.L - 1, 4.2)]
            elif w.L > 6:
                for i in range(int(w.L / 1.8) - 1): win(w, 1.2 + 1.8 * i, 44.6, 0.5, 0.42, kind='windark', sill=None)
                w.level(w.poly, 44.0, 0.05, 0.06, 0x7d6a5e)
            w.coping(0xa89488, y=42, h=0.18)
    # the junction's side: the first shaft, the drum between them, the second with the bank's tall board
    A = Path(PL, [(-4714.6, 3400.1), (-4713.6, 3400.8), (-4712.9, 3400.2), (-4712.3, 3398.7), (-4711.8, 3397.2), (-4712.1, 3396.2)]); B = Path(PL, [(-4712.1, 3396.2), (-4711.5, 3395.2), (-4710.7, 3393.9), (-4709.7, 3392.5)])
    C = Path(PL, [(-4709.6, 3392.5), (-4706.2, 3395.4)]); D = Path(PL, [(-4706.2, 3395.4), (-4705.8, 3395.75), (-4705.2, 3395.9), (-4704.4, 3395.6), (-4700.8, 3393.0)])
    tone = lambda u, v, y: mixed(0x969b95, 0xb0b5b0, min(1, max(0, (y - 12) / 26)) * 0.8 + 0.1 * math.sin(y * 1.9 + u))
    strip(k, 'concrete', A, 0, A.L, FOOT - 0.4, 40.3, tone); strip(k, 'concrete', D, 0, D.L, 12.6, 40.0, tone); strip(k, 'concrete', D, 0, D.L, 12.6, 12.6, 0x6d726e, (-3.0, 0.0), look=-1); strip(k, 'concrete', A, 0, A.L, FOOT - 0.4, FOOT, 0x6d726e, (-2.5, 0.0), look=-1)
    for W, y in ((A, 40.3), (D, 40.0)):
        for q in range(10): strip(k, 'metal', W, 0, W.L, FOOT + 1.6 + 2.5 * q, FOOT + 1.63 + 2.5 * q, 0x6c716d, 0.012)
        for h in (0.55, 1.05): strip(k, 'metal', W, 0, W.L, y + h - 0.04, y + h + 0.03, STEEL, -0.15)
        for s in np.linspace(0.1, W.L - 0.1, 6): k.bar('metal', W.P(s, -0.15, y), W.P(s, -0.15, y + 1.05), 0.06, 0.06, STEEL, skip='az')
    glass(k, B, 0, B.L, 13.4, 43.4, 'drum', 1.25, 1.7, 0xa3b4c0, 0.35); glass(k, C, 0, C.L, 13.4, 43.0, 'drum', 1.2, 1.7, 0x59636c)
    strip(k, 'metal', B, 0, B.L, 43.4, 46.6, 0x8d8a84, 0.38); strip(k, 'metal', B, 0, B.L, 46.6, 46.6, 0x8a8f90, (-4, 0.5), look=1)
    s = 4.45; L = D.L; board = lambda a, b, c, d, col, o=0.36: k.face('metal', [D.P(a, o, c), D.P(b, o, c), D.P(b, o, d), D.P(a, o, d)], col, D.N(L - 1), lit=True)
    s0, s1 = L - 4.0, L - 0.45; m = (s0 + s1) / 2; ledge(k, 'metal', D, s0 - 0.12, s1 + 0.12, 0.05, 0.33, 16.4, 37.2, 0x3a4145)
    board(s0, s1, 24.3, 37.0, lambda u, v, y: mixed(0x2f8a72, 0x46a487, (y - 24) / 13)); board(s0, s1, 16.6, 24.3, lambda u, v, y: mixed(0x7f6a5d, 0x4d7f74, (y - 16.6) / 7.7))
    word(k, D, m + 0.35, 35.0, 'Bigbank', 0.62, WHITE, 0.02, 0.38); board(s0 + 0.35, s0 + 0.8, 34.95, 35.7, 0xdff3ea, 0.38)
    word(k, D, m, 33.2, 'Meil teenid', 0.42, WHITE, 0.02, 0.38); word(k, D, m, 32.4, 'kontojäägilt', 0.42, WHITE, 0.02, 0.38); word(k, D, m, 29.7, '2%', 1.75, WHITE, 0.02, 0.38); word(k, D, m, 28.6, 'intressi', 0.6, WHITE, 0.02, 0.38)
    board(m - 1.2, m + 1.2, 26.9, 27.7, 0x2c3560, 0.375); word(k, D, m, 27.1, 'bigbank.ee', 0.34, WHITE, 0.02, 0.38)
    for a, b, c, h in ((0.2, 1.5, 18.0, 2.2), (1.1, 2.9, 17.2, 1.4), (2.2, 3.4, 18.6, 3.4)): board(s0 + a, s0 + b, c, c + h, (0xcfe0cf, 0x9fbf8f, 0x8a6a52)[int(a)], 0.37)
    # under them the foot of green glass, set back, on round columns
    F = Path(PL, [(-4736.4, 3384.4), (-4714.3, 3400.4), (-4712.9, 3400.4), (-4711.3, 3397.0), (-4709.2, 3395.6), (-4706.4, 3397.0), (-4704.0, 3395.4), (-4701.0, 3393.2)])
    glass(k, F, 5.6, F.L, g - 0.2, FOOT - 0.3, 'greenfoot', 1.7, 1.75, 0x9fb5ae, -0.25); strip(k, 'concrete', F, 0, 1.2, g - 0.5, FOOT, 0xb4b9b9, -0.02); glass(k, F, 1.2, 5.6, g - 0.2, FOOT - 0.3, 'greenfoot', 1.5, 1.75, 0x9fb5ae, -0.02); strip(k, 'metal', F, 1.2, 5.6, FOOT - 0.3, FOOT, 0x6c7274, -0.02)
    ledge(k, 'metal', F, 5.6, F.L, -0.3, 0.12, g - 0.5, g + 0.35, 0x4a5152); ledge(k, 'metal', F, 26.5, F.L - 4.2, -0.3, 0.25, 13.2, 13.45, 0x8f989a)
    for s in (7.2, 12.4, 17.6, 22.8): p = F.P(s, 0.35, 0); k.lathe('concrete', p[0], p[1], [(0.42, g - 0.5), (0.42, FOOT - 0.3)], 0x8d9390, 12, cap=False)
    k.face('metal', [F.P(8.6, 0.3, 10.4), F.P(11.6, 0.3, 10.4), F.P(11.6, 0.3, 12.7), F.P(8.6, 0.3, 12.7)], 0x4fb56a, F.N(10), lit=True)
    for w in walls(k, PL, 659, -4715, 3383, 40):
        if faces(w, 0.70, -0.71, 0.99) and w.y0 < 6 and w.L > 25:                      # (the tram's side of the foot)
            w.curtain(w.zone(-99, FOOT - 0.3, 0.4, w.L - 0.9), 'greenfoot', 1.9, 1.75, y0=g - 0.2, col=0x93a5a2, o=-0.2)
            for s in np.arange(2.0, w.L - 2, 5.2): u, v = w.at(s, 0.45); k.lathe('concrete', u - PL.o[0], v - PL.o[1], [(0.4, g - 0.6), (0.4, FOOT - 0.3)], 0x8d9390, 12, cap=False)
    roofs(k, PL, 659, -4715, 3383, lambda x, z, y, n: 0xa07f70 if y > 45 else 0x8d7a6e, r=40)
    d = Deck(k, PL, 40); Y = 46.9
    d.cooler(-4727.4, 3377.6, Y, 5)
    for i, (x, z) in enumerate(((-4721, 3380), (-4719, 3384), (-4722.4, 3385.6), (-4726, 3382.8))):
        for j in range(3): k.lathe('metal', x + j * 0.9 - PL.o[0], z + j * 0.7 - PL.o[1], [(0.3, Y), (0.34, Y + 0.7), (0.1, Y + 0.85)], 0xd3d8da, 8)
    d.pipe([(-4715, 3389, Y - 3.4), (-4715, 3389, Y + 0.9), (-4711.6, 3392.4, Y + 1.1)], 0.75, 0x8a9094, 12); d.pipe([(-4731.4, 3381.4, Y), (-4731.4, 3381.4, Y + 1.9)], 0.55, 0xdfe2e3, 12)
    for i in range(6): a = (-4709.4 + i * 0.62, 3388.6 + i * 0.62); k.bar('metal', (a[0] - PL.o[0] + 1.4, a[1] - PL.o[1] - 1.1, 42.6), (a[0] - PL.o[0] + 5.4, a[1] - PL.o[1] - 1.1 + 3.4 - 3.1, 42.9), 0.12, 0.16, WHITE)
    for a in ((-4706.6, 3389.4), (-4703.6, 3392.0)): k.bar('metal', (a[0] - PL.o[0], a[1] - PL.o[1], 40), (a[0] - PL.o[0], a[1] - PL.o[1], 42.7), 0.12, 0.12, WHITE)


# ---------------------------------------------------------------- Tartu mnt 16: pale stone that leans over dark boards, Pindi at its foot, old limestone to the tram
def pindi(k):
    STONE, BROWN = 0xd3cfc9, 0x67574f
    for w in walls(k, PL, 631, -4738, 3368, 40):
        g = ground(w); low = w.y0 < 6
        if w.L < 0.8: w.face('plaster', w.poly, BROWN if w.y0 > 15 else STONE); continue
        if low and faces(w, -0.74, 0.67, 0.99) and w.L > 10:                         # the dark half: boards, bands of windows, two pale boxes that stand askew
            lean = Polygon([(6.2, 14.2), (20, 14.2), (20, 60), (13.0, 60), (12.6, 45)]); pale = w.poly.intersection(lean)
            w.face('boards', w.zone(12.6).difference(lean), BROWN); w.face('stone', pale, STONE, 0.12); k.face('stone', [w.P(6.2, 0, 14.2), w.P(6.2, 0.12, 14.2), w.P(12.6, 0.12, 45), w.P(12.6, 0, 45)], dim(STONE, 0.7), w.W)
            for i in range(9):
                y = 16.2 + 3.3 * i; edge = 6.2 + 6.4 * (y - 14.2) / 30.8
                if y < 43: 
                    if not (20.8 > y > 11.6 or 38.6 > y > 29.0): win(w, 0.7, y, 2.9, 1.5, 3, 1, 'windark', sill=0x6b625d)
                    if edge > 6.6: win(w, 5.2, y + (0.4 if i % 2 else 0), min(4.6, edge - 5.9), 1.5, 3, 1, 'windark', sill=0x6b625d)
                    if 13.2 - edge > 2.6: win(w, edge + 0.9 + (0.5 if i % 2 else 0), y, min(2.6, 12.6 - edge), 1.5, 2, 1, 'windark', o=0.15, sill=None)
            for y0, y1 in ((12.9, 20.6), (30.2, 39.8)):
                q = [(-0.3, y0 + 0.5), (4.6, y0), (4.9, y1 - 0.5), (0.0, y1)]; k.face('stone', [w.P(s, 0.45, y) for s, y in q], STONE, w.N)
                for (a, b), (c, d) in zip(q, q[1:] + q[:1]): k.face('stone', [w.P(a, 0, b), w.P(c, 0, d), w.P(c, 0.45, d), w.P(a, 0.45, b)], dim(STONE, 0.82), (*[t * (d - b) for t in w.t], -(c - a)))
                win(w, 0.7, y0 + 1.6, 3.2, 1.5, 3, 1, 'windark', o=0.47, sill=None); win(w, 1.6 if y0 < 20 else 0.7, y0 + 5.0, 2.3 if y0 < 20 else 3.2, 1.5, 2, 1, 'windark', o=0.47, sill=None)
            w.face('metal', w.zone(g + 4.0, 12.6), 0x3a3837); w.shops(w.zone(-99, g + 4.0), g, 4.0, 2.4, 0x2f2f32, fc=0x3a3837); w.box('metal', 4.8, 9.2, 0, 0.3, 11.2, 13.4, 0xe3e5e6, ''); w.coping(0x6f6863, y=30)
        elif low and faces(w, -0.61, 0.79, 0.99):                                    # the pale half: windows that jump from floor to floor
            w.face('stone', w.zone(14.2, 42.2), STONE); w.face('plaster', w.zone(42.2), 0xe4e2de)
            for i in range(8):
                y = 15.6 + 3.3 * i; a = ((0.8, 3.0, 2), (5.6, 4.6, 3)) if i % 2 else ((2.6, 4.4, 3), (8.8, 2.4, 2))
                for s, b, n in a: win(w, s, y, b, 1.5, n, 1, 'windark', sill=0xbcb8b2)
            for s in (0.9, 6.6): win(w, s, 42.9, 4.6, 1.5, 4, 1, 'windark', sill=None)
            w.box('metal', 0, w.L, 0, 0.35, 42.1, 42.3, 0x6d7072, ''); w.coping(0xbfc3c4, y=30)
            for q in range(1, 9): w.level(w.zone(14.2, 42.2), 14.2 + 3.3 * q - 0.2, 0.012, 0.03, 0xa9a5a0, ends=False)
            F = Path(PL, [w.at(s, 0.05 + 0.75 * math.sin(math.pi * s / 9.6)) for s in np.linspace(0, 9.6, 9)])                  # Pindi's bowed foot
            glass(k, F, 0, F.L, g - 0.3, 14.2, 'greenfoot', 1.4, 1.75, 0x4a4f55); strip(k, 'metal', F, 0, F.L, 14.2, 14.2, 0x3c3e42, (-0.9, 0.05), look=1)
            w.face('metal', w.zone(-99, 14.2, 0, 9.6), 0x35373a); w.face('concrete', w.zone(-99, 14.2, 9.6), 0xb0b3b1); strip(k, 'metal', F, 1.0, 8.4, 10.3, 12.9, 0x2b2f35, 0.1)
            word(k, F, F.L * 0.48, 11.5, 'PINDI', 1.2, WHITE, 0.12, 0.12, side=0x9aa0a6); word(k, F, F.L * 0.48, 10.6, 'KINNISVARA', 0.6, WHITE, 0.1, 0.12, side=0x9aa0a6)
        elif w.n[0] > 0.6 and w.n[1] < -0.4 and w.y1 > 40 and w.y0 < 20:               # to the tram: brown boards in bands over an old front of limestone, a pale storey over it all
            end = w.L < 4 or w.y0 > 15
            if w.L < 4 and w.y1 < 43:                                                  # (its boards go on round the corner)
                w.face('boards', w.poly, BROWN); w.coping(0xbfc3c4, y=30)
                for i in range(7): w.L > 2 and win(w, 0.5, 18.0 + 3.1 * i, 2.0, 1.45, 2, 1, 'window', sill=0x6b625d)
                continue
            w.face('rubble', w.zone(-99, 16.8), 0xc9bfae); w.face('boards' if not end else 'plaster', w.zone(16.8, 39.4), BROWN if not end else 0xe4e2de); w.face('plaster', w.zone(39.4), 0xe4e2de)
            for i in range(7):
                y = 18.0 + 3.1 * i
                if end: win(w, 0.7, y, min(1.6, w.L - 1.2), 1.6, 1, 1, 'windark'); continue
                n = max(1, int((w.L - 1.6) / 2.3)); b = (w.L - 1.6) / n; [win(w, 0.8 + b * j + 0.12, y, b - 0.24, 1.45, 2, 1, 'window', sill=None) for j in range(n)]; w.box('metal', 0.7, w.L - 0.7, 0, 0.14, y - 0.12, y, 0x6b625d, '')
            if not end:
                for j in range(int(w.L / 2.6)): win(w, 0.9 + 2.6 * j, 41.0, 1.4, 1.5, 1, 1, 'windark')
                for j in range(int(w.L / 3.0)):
                    s = 1.0 + 3.0 * j
                    for y, h in ((g + 1.1, 2.2), (g + 5.6, 2.3)): w.box('stone', s - 0.22, s + 1.42, 0, 0.09, y - 0.22, y + h + 0.25, 0xe3ddd0, ''); win(w, s, y, 1.2, h, 2, 2, 'window', o=0.11, sill=None)
                w.box('stone', 0, w.L, 0, 0.22, g + 4.5, g + 4.75, 0xddd5c6, ''); w.box('stone', 0, w.L, 0, 0.35, 16.6, 16.95, 0xddd5c6, '')
            w.coping(0xbfc3c4, y=30)
        else:
            side = w.n[0] < 0 and w.n[1] < 0; w.face('boards' if side and w.y1 > 40 else 'plaster', w.poly, BROWN if side else 0xdcdad6)
            if side and low and w.L > 15: [win(w, 2.5 + 5.5 * j, 19 + 3.3 * i, 2.6, 0.9, 2, 1, 'windark', sill=None) for i in range(7) for j in range(3)]
            w.coping(0xbfc3c4, y=30)
    roofs(k, PL, 631, -4738, 3368, lambda x, z, y, n: ('boards', 0x8f918f) if y > 46 else 0x8b8d8c, r=40)
    d = Deck(k, PL, 48); d.cooler(-4752.4, 3370.8, 45.6, 4); d.cooler(-4750.8, 3372.4, 45.6, 4)
    for x, z, y in ((-4735, 3372, 48.4), (-4738, 3368, 48.6), (-4741, 3374, 47.8)): k.lathe('metal', x - PL.o[0], z - PL.o[1], [(0.6, y - 0.6), (0.6, y + 1.0), (0.66, y + 1.0), (0.2, y + 1.1)], 0xdadddd, 12)
    for x, z, y in ((-4740, 3362, 48.6), (-4744, 3366, 48.4), (-4733, 3368, 48.2), (-4731.6, 3370.6, 47.6)): d.box('metal', x, z, 1.1, 0.8, y - 0.5, y + 0.7, 0xb9bec1)


# ---------------------------------------------------------------- Tornimäe 7: a yellow wall under a roof that falls along it
def yellow(k):
    YEL, GREY, WB = 0xe3b84e, 0x474c54, 0xd6d3cc
    for w in walls(k, PL, 588, -4765, 3345, 40):
        g = ground(w); low = w.y0 < 6
        def fits(s, y, a, b): return w.poly.contains(box(s, y, s + a, y + b + 0.5))
        if low and faces(w, -0.77, 0.64, 0.99) and w.L > 20:
            foot = 13.2; w.face('plaster', w.zone(foot), lambda u, v, y: mixed(dim(YEL, 0.93), YEL, min(1, (y - foot) / 14)))
            for i in range(11):
                for s, a, n in ((4.4, 3.4, 2), (9.5, 1.6, 1), (13.1, 1.6, 1), (16.5, 3.4, 2)):
                    y = 15.0 + 3.05 * i + (0.45 if n == 1 else 0)
                    if i == 0: a, n, s = 1.5, 1, s + (0.9 if n == 2 else 0)
                    if fits(s, y, a, 1.4): win(w, s, y, a, 1.4, n, 1, 'windark', sill=0xb98f3a)
            win(w, 1.5, 12.0, w.L - 3, 1.0, 14, 1, 'windark', o=0.03, sill=None); w.box('metal', 0, w.L, 0, 0.12, 11.7, 12.0, GREY, ''); w.face('metal', w.zone(g + 3.3, foot), 0x45484d)      # (none behind the shops' glass: two faces in one plane flicker)
            w.box('metal', 6.0, w.L, 0.0, 0.3, g + 3.3, g + 4.6, 0xc9403c, '')
            for s in (9.6, 18.4): word(k, w, s, g + 4.02, 'SPORTLAND', 0.36, WHITE, 0.03, 0.31); word(k, w, s, g + 3.5, 'OUTLET', 0.34, WHITE, 0.03, 0.31)
            w.shops(w.zone(-99, g + 3.3), g, 3.3, 2.4, 0x33363b, fc=0x45484d, fascia=0.2); w.coping(0x3d4147, y=30, h=0.25)
            for q in np.arange(1.4, w.L, 5.4): w.upright(w.zone(foot), q, 0.004, 0.025, 0xc49c40)
        elif low and w.y1 > 30 and w.L > 4 and w.n[1] > 0.5:                          # the dark boarded strip beside it, and the wall to the neighbour
            w.face('boards', w.zone(g + 4.2), GREY); w.face('metal', w.zone(-99, g + 4.2), 0x3c3f45); w.coping(0x3d4147, y=30, h=0.25)
            for i in range(10):
                for s in ((0.9, 4.0) if w.L > 6 and w.L < 10 else (1.2,)):
                    if w.L < 10 and fits(s, 13.4 + 3.05 * i, 2.2, 1.4): win(w, s, 13.4 + 3.05 * i, 2.2, 1.4, 2, 1, 'window', sill=0x7b828b)
        elif low and faces(w, -0.65, -0.76, 0.99) and w.L > 10:                      # the end: steel balconies before dark boards
            w.face('boards', w.zone(g + 4.0), GREY); w.face('metal', w.zone(-99, g + 4.0), 0x3c3f45)
            for i in range(8):
                y = 14.0 + 3.05 * i
                if not fits(1.0, y, 5.5, 2.4): continue
                w.box('metal', 0.6, 7.4, 0, 1.0, y - 0.16, y, 0x6b7078, ''); win(w, 1.2, y + 0.1, 2.2, 2.1, 2, 1, 'windark', sill=None); win(w, 4.4, y + 0.1, 2.2, 2.1, 2, 1, 'windark', sill=None)
                for h in (0.35, 0.7, 1.05): w.box('metal', 0.6, 7.4, 0.95, 1.0, y + h - 0.025, y + h + 0.025, 0x8f959c, '')
            w.coping(0x3d4147, y=30, h=0.25)
        elif w.n[1] < -0.9 and w.y0 > 15 and w.y1 > 30:                              # the yellow back over the white base
            w.face('plaster', w.poly, lambda u, v, y: mixed(dim(YEL, 0.9), YEL, min(1, (y - 17) / 14)))
            for i in range(6):
                for s in np.arange(1.2, w.L - 2.2, 3.0): fits(s, 19.0 + 3.05 * i, 1.8, 1.3) and win(w, s, 19.0 + 3.05 * i, 1.8, 1.3, 2, 1, 'windark', sill=0xb98f3a)
            w.coping(0x3d4147, y=30, h=0.25)
        elif w.y1 < 19:                                                               # the base: white brick, a row of small windows
            shop = low and w.L > 12; w.face('brick', w.zone(g + 3.4) if shop else w.poly, WB); w.coping(0x4b4f55, y=12, h=0.2)
            if shop:
                for s in np.arange(1.4, w.L - 1.6, 3.0): win(w, s, 14.0, 1.0, 1.5, 1, 1, 'windark', sill=None)
                w.shops(w.zone(-99, g + 3.4), g, 3.4, 2.6, 0x3c3f45, fc=0xb8433f)
        else: w.face('boards', w.poly, GREY); w.y1 > 30 and w.coping(0x3d4147, y=30, h=0.25)
    roofs(k, PL, 588, -4765, 3345, lambda x, z, y, n: ('boards', 0x5b5f64) if y > 25 else 0x4a4d51, r=40)


# ---------------------------------------------------------------- Novira Plaza, Pronksi 19: one blue mirror with round corners
def novira(k):
    g = 6.9; lo = 14.0
    for w in walls(k, PL, 640, -4694, 3370, 40):
        if w.y0 > 50: w.face('metal', w.poly, 0x8b9196); w.coping(0xa9afb3, y=60, h=0.15); continue
        if w.L < 1.0 and w.n[0] * 0.5 + w.n[1] * 0.1 > -0.4 and not faces(w, -0.73, 0.68, 0.99): continue              # (the round corners: below)
        w.curtain(w.zone(lo), 'novira', 1.5, 3.4, y0=lo, col=0xa3b2c6); w.face('metal', w.zone(lo - 0.45, lo), 0x3a4654, 0.05)
        back = w.n[0] < 0 and w.n[1] < 0
        if back and w.L > 5: [w.upright(w.zone(lo), min(w.L - 0.1, max(0.1, s)), 0.30, 0.08, 0xb9c6d2) for s in np.arange(0.1, w.L, 1.5)]
        w.shops(w.zone(-99, lo - 0.45), g, lo - 0.45 - g, 1.9, 0x2b3036, fc=0x343b43, glass=0x55636f, fascia=0.35)
        w.box('metal', 0, w.L, 0, 0.14, g + 3.4, g + 3.75, 0x2f353c, ''); w.coping(0x8f9ba8, y=50, h=0.35); w.L > 3 and w.rail(57.6, 0, w.L, 0.45, 1.5, 0xa9b6c4)
        if faces(w, 0.85, 0.53, 0.99): word(k, w, w.L * 0.52, 57.95, 'NOVIRA PLAZA', 1.25, WHITE, 0.25, 0.5, space=1.05, side=0x3a4654)
        if faces(w, 0.92, 0.38, 0.99): word(k, w, w.L * 0.55, 10.6, 'NOVIRA', 0.95, 0xd7e3f5, 0.12, 0.2); word(k, w, w.L * 0.55, 9.3, 'PLAZA', 0.95, 0xd7e3f5, 0.12, 0.2)
    for pts in ([(-4693.95, 3374.05), (-4693.4, 3374.4), (-4692.8, 3374.5), (-4692.1, 3374.3), (-4691.7, 3373.85)], [(-4679.75, 3351.4), (-4679.5, 3350.55), (-4679.5, 3349.65), (-4679.9, 3348.8), (-4680.4, 3348.05)]):
        W = Path(PL, pts); W.nor[0], W.nor[-1] = ((-0.74, 0.67), (0.85, 0.53)) if pts[0][1] > 3360 else ((0.92, 0.38), (0.67, -0.74))
        glass(k, W, 0, W.L, lo, 59.1, 'novira', W.L, 3.4, 0xa3b2c6); strip(k, 'metal', W, 0, W.L, lo - 0.45, lo, 0x3a4654, 0.05); glass(k, W, 0, W.L, g - 0.3, lo - 0.45, 'greenfoot', W.L, 3.4, 0x55636f); ledge(k, 'concrete', W, 0, W.L, -0.4, 0.12, 58.9, 59.45, 0x8f9ba8); strip(k, 'metal', W, 0, W.L, 57.6, 57.72, 0xa9b6c4, 0.45)
    roofs(k, PL, 640, -4694, 3370, lambda x, z, y, n: ('boards', 0xb08a68) if y < 60 else 0x8d9196, r=40)
    d = Deck(k, PL, 48); d.pipe([(-4693, 3362.4, 59.8), (-4690.4, 3359.4, 59.8)], 0.4, 0xdfe3e5, 10); d.cooler(-4697, 3352.4, 59.3, 3); d.box('metal', -4690.6, 3365.0, 1.6, 1.2, 59.1, 60.4, 0xc9ced1)
    for x, z in ((-4688, 3350.5), (-4696.4, 3359.6)): d.box('metal', x, z, 1.4, 1.0, 62.3, 63.1, 0xaab0b4)


# ---------------------------------------------------------------- OlyBet, Pronksi 19: a leaning front of dark glass into a drum of pale sheets
def olybet(k):
    WHT = 0xd9dcdd; g = 7.1; r = random.Random(9)
    drum = Path(PL, [(-4649.2, 3391.3), (-4649.2, 3392.8), (-4649.0, 3393.6), (-4648.5, 3395.1), (-4647.6, 3396.4), (-4645.9, 3397.7), (-4644.4, 3398.3), (-4642.4, 3398.6), (-4640.7, 3398.3), (-4638.9, 3397.4), (-4637.6, 3396.1), (-4636.7, 3394.5), (-4636.5, 3393.7)])
    drum.nor[0] = (-0.97, -0.23)
    top = Path(PL, [(-4641.7, 3376.0), (-4645.9, 3390.4), (-4646.2, 3392.3), (-4645.7, 3394.2), (-4644.5, 3395.6), (-4642.8, 3396.2), (-4641.1, 3395.8), (-4639.8, 3394.6), (-4639.0, 3393.0), (-4636.1, 3383.4)])          # (the storey over it, as round)
    top.nor[0], top.nor[-1] = (-0.96, -0.28), (0.96, 0.28)
    for w in walls(k, PL, 509, -4630, 3365, 60):
        low = w.y0 < 6
        if (low and w.L < 1.7 or not low and w.y1 < 24.9) and w.mid[1] > 3391.2 or w.y0 > 24 and w.y1 > 27 and (w.L > 13 and w.mid[1] > 3380 or w.mid[1] > 3394): continue
        if faces(w, -0.97, -0.23, 0.99) and w.L > 50:
            m = w.L - 15.5                                                            # (where the sheets of the drum begin)
            w.curtain(w.zone(g + 3.4, 19.4, 0, m), 'plate', 1.75, 1.8, y0=g + 3.4, col=0x8d949b); w.curtain(w.zone(19.4, 21.2, 0, m), 'office', 2.4, 1.8, y0=19.4, col=0x9aa4ad)
            w.face('sheet', w.zone(21.2, 99, 0, m), WHT); w.face('sheet', w.zone(11.6, 99, m), WHT)
            for y in (14.0, 16.4, 18.8, 22.6): w.level(w.zone(11.6, 99, m), y, 0.012, 0.05, 0x8d9397, ends=False)
            for s in np.arange(m, w.L, 3.1): w.upright(w.zone(11.6), min(s + 0.03, w.L - 0.03), 0.012, 0.05, 0x8d9397)
            for s in np.arange(0, m, 4.8): w.upright(w.zone(21.2), s + 0.03, 0.012, 0.05, 0x8d9397)
            w.face('curtain office', w.zone(19.5, 21.0, m + 0.6), 0xaab4bd, 0.03, uv=lambda s, y: ((s - m) / 1.9, (y - 19.5) / 1.5))
            w.shops(w.zone(-99, g + 3.4, 0, m), g, 3.4, 2.6, 0x2f343a, fc=0x474d54); w.face('concrete', w.zone(-99, 11.6, m), 0x8f9598); w.box('metal', m - 0.2, w.L, 0, 0.5, 11.4, 11.7, 0xb9bec1, ''); w.box('metal', 0, m, 0, 0.9, g + 3.3, g + 3.6, 0x8b9399, '')
            word(k, w, m - 3.2, 22.0, 'OlyBet', 2.1, 0xe0403a, 0.4, 0.3); w.coping(0xe6e8e8, y=20, h=0.25); w.box('metal', m + 1.2, w.L - 0.5, 0, 0.14, 21.0, 21.15, 0xf0f1f1, '')
            continue
        if w.y1 - w.y0 < 1.5 or w.L < 0.8: w.face('sheet', w.poly, 0xc9cdcf); continue
        up = w.y0 > 18
        w.face('sheet' if w.y1 > 21 or up else 'plaster', w.poly, WHT if not up or w.mid[1] > 3372 else 0xb9bec1)
        if up and w.mid[1] > 3372 and w.y1 > 27 and w.L > 5: w.face('curtain office', w.zone(24.7, 26.1, 0.5, w.L - 0.5), 0xaab4bd, 0.03, uv=lambda s, y: (s / 1.9, (y - 24.7) / 1.4)); w.rail(25.0, 0, w.L, 1.5, 1.8)
        if low and w.y1 > 21: [w.level(w.zone(11.6), y, 0.012, 0.05, 0x8d9397, ends=False) for y in (11.6, 14.0, 16.4, 18.8)]
        if low and w.L > 9:
            for i in range(4):
                for s in np.arange(1.4, w.L - 3, 4.2): win(w, s, g + 1.2 + 3.4 * i, 2.8, 1.5, 3, 1, 'windark', sill=0xb9bec1)
        w.coping(0xe6e8e8, y=20, h=0.22)
    for a, b in zip(drum.p[1:], drum.p[2:]): k.face('concrete', [(*drum.p[0], 24.3), (*a, 24.3), (*b, 24.3)], 0x9a9a97, (0, 0, 1))              # (its roof, a terrace)
    c = (-4640.6 - PL.o[0], 3385.0 - PL.o[1], 28.0); [k.face('concrete', [c, (*a, 28.0), (*b, 28.0)], 0x9a9a97, (0, 0, 1)) for a, b in zip(top.p, top.p[1:] + top.p[:1])]
    strip(k, 'sheet', top, 0, top.L, 24.2, 28.2, WHT); ledge(k, 'metal', top, 0, top.L, -0.4, 0.12, 28.0, 28.35, 0xe6e8e8); glass(k, top, 0.4, top.L - 0.4, 24.8, 26.2, 'office', 1.9, 1.4, 0xaab4bd, 0.03); strip(k, 'metal', top, 0, top.L, 27.1, 27.15, 0x8d9397, 0.012)
    strip(k, 'concrete', drum, 0, drum.L, g - 0.6, 11.6, 0xa9adad); strip(k, 'sheet', drum, 0, drum.L, 11.6, 24.4, WHT); ledge(k, 'metal', drum, 0, drum.L, -0.1, 0.5, 11.4, 11.7, 0xb9bec1); ledge(k, 'metal', drum, 0, drum.L, -0.5, 0.12, 24.3, 24.65, 0xe6e8e8)
    glass(k, drum, 0.2, drum.L - 1, 19.5, 21.0, 'office', 1.9, 1.5, 0xaab4bd, 0.03)
    for y in (14.0, 16.4, 18.8, 22.6): strip(k, 'metal', drum, 0, drum.L, y - 0.025, y + 0.025, 0x8d9397, 0.012)
    for h in (0.5, 1.0): strip(k, 'metal', drum, 0, drum.L, 24.6 + h, 24.66 + h, WHITE, 0.0)
    roofs(k, PL, 509, -4630, 3365, lambda x, z, y, n: None if y > 26.5 and z > 3375 else 0x9a9a97, r=60)
    d = Deck(k, PL, 76); d.box('sheet', -4640.6, 3378.4, 1.5, 1.7, 27.8, 37.6, 0xcfd3d5); d.box('sheet', -4640.0, 3382.4, 3.0, 2.2, 27.8, 33.4, 0xc3c8cb); d.pipe([(-4640.4, 3379, 35.8), (-4640.2, 3381.6, 35.8), (-4640.2, 3381.6, 33.4)], 0.09, 0x7d848a, 5)
    for x, z in ((-4641.2, 3368.4), (-4640.2, 3363.0)): k.lathe('metal', x - PL.o[0], z - PL.o[1], [(1.05, 23), (1.05, 28.4), (0.9, 28.4), (0.9, 27.6)], 0x4a5158, 14)
    flags(k, PL, ((-4651.9, 3372.5), (-4652.5, 3375.1), (-4653.2, 3377.7)), 6.9, 17.6, (0xc4473f, (0x3f7fc0, 0x33363c, 0xf0f0ee), 0x35508c))


# ---------------------------------------------------------------- Stockmann: a black drum of boards with its name round it, orange brick behind
def mark(k, W, s, y, h, o=0.3, col=WHITE):
    """Stockmann's S: three strokes that turn back on one another, and a dot in the upper crook."""
    f = lambda pts: k.face('metal', [W.P(s + (a - 0.18) * h, o, y + b * h) for a, b in pts], col, W.N(s) if isinstance(W, Path) else W.N); r = 0.36
    for a, b in ((0.0, 0.17), (0.51, 0.318), (0.66, 0.852)): f([(0, a), (r, b), (r, b + 0.148), (0, a + 0.148)])
    c = [(0.236 + 0.098 * math.cos((i + 0.5) * math.pi / 5), 0.652 + 0.098 * math.sin((i + 0.5) * math.pi / 5)) for i in range(10)]; f(c[:5]); f([c[0], c[4], c[5], c[9]]); f(c[5:])


def stockmann(k):
    BLACK, BRICK = 0x353940, 0xc87048; g = 7.7
    D = Path(PS, [(-4761.4, 3497.6), (-4740.8, 3458.5), (-4738.95, 3454.45), (-4737.7, 3450.0), (-4737.5, 3445.9), (-4737.9, 3442.4), (-4738.8, 3438.5), (-4740.4, 3434.7), (-4742.1, 3431.45)]); T = 27.4; lo = 14.6; D.nor[0] = D.seg[0]; D.nor[1] = D.seg[0]
    for w in walls(k, PS, 490, -4777, 3470, 130):
        if w.mid[1] > 3511.5 + (w.mid[0] + 4800) * 0.0 and (w.mid[0] + 4800) * -0.88 + (w.mid[1] - 3508) * 0.47 > 0 or w.mid[1] > 3524: continue               # (the ribbed house behind it: `ribbed`)
        low = w.y0 < 6; g1 = ground(w)
        if low and w.y1 < 30 and w.n[0] > 0.8 and w.mid[1] < 3479 and w.mid[0] > -4752 or low and w.mid[0] > -4743.5 and w.mid[1] < 3460 and w.mid[1] > 3432 and w.L < 5: continue              # (the drum and the front on Liivalaia: below)
        if w.L < 0.8: w.face('brick', w.poly, BRICK); continue
        w.face('brick', w.poly, lambda u, v, y: mixed(dim(BRICK, 0.92), BRICK, min(1, max(0, (y - 8) / 20)))); w.coping(0x5c4a44, y=20, h=0.2)
        if low and w.L > 9:
            corner = faces(w, 0.64, -0.77, 0.99)
            for y in np.arange(11.6, w.y1 - 1, 3.6): w.level(w.poly, y, 0.02, 0.16, 0x7e4630, ends=False)
            if corner:                                                                 # the corner by the hotel: a dark panel with a tall picture on it
                w.box('brick', -0.35, 0.03, -0.5, 0.01, w.y0, 31.0, BRICK, '')                 # (the map's walls do not quite meet there)
                w.face('metal', w.zone(6, 25.6, 5.2, 12.6), 0x2c3036, 0.03); w.box('metal', 5.9, 11.9, 0.03, 0.35, 14.0, 25.0, 0x202327, ''); q = lambda a, b, c, e, col, o=0.37: k.face('metal', [w.P(a, o, c), w.P(b, o, c), w.P(b, o, e), w.P(a, o, e)], col, w.N, lit=True)
                q(6.1, 11.7, 14.2, 24.8, lambda u, v, y: mixed(0xd9c4b4, 0xf0e6dd, (y - 14) / 11)); q(6.9, 9.4, 14.8, 21.0, 0xbfa08f, 0.375); q(8.6, 11.0, 16.2, 23.0, 0xe7d3c6, 0.38); word(k, w, 8.9, 17.2, 'CALVIN', 0.8, WHITE, 0.02, 0.39); word(k, w, 8.9, 16.1, 'KLEIN', 0.8, WHITE, 0.02, 0.39)
                q(6.4, 8.8, 8.6, 11.9, 0xc9b3ad, 0.06); q(9.3, 11.8, 8.6, 11.9, 0x9db0c4, 0.06)
            elif w.n[0] > 0 or w.n[1] > 0.8:
                for s in np.arange(1.6, w.L - 2.4, 4.4):
                    for y in np.arange(14.5, w.y1 - 6, 7.2): win(w, s, y, 1.5, 0.9, 2, 1, 'windark', sill=None)
    # black boards from the shops up, along the front and round the drum
    strip(k, 'boards', D, 0, D.L, lo, T, BLACK); e = 44.2
    for y in (lo, T): ledge(k, 'metal', D, 0, D.L, -0.3, 0.14, y - 0.12, y + 0.12, 0x3a3d43)
    strip(k, 'metal', D, 0, D.L, T + 0.05, T + 0.05, 0x7d7a77, (-3.5, 0.1), look=1)
    glass(k, D, 0, D.L, g - 0.2, lo - 0.1, 'shopglass', 2.2, 3.5, 0x9aa5ad, -0.05); ledge(k, 'metal', D, 0, D.L, -0.1, 0.08, g - 0.6, g + 0.25, 0x2d3035)
    for h in (0.5, 0.9, 1.35): strip(k, 'metal', D, e - 8, D.L, T + h, T + h + 0.05, 0xd3d8db, -0.33)
    for s in np.arange(e - 8, D.L, 3.9): k.bar('metal', D.P(s, -0.4, T), D.P(s, -0.4, T + 3.0), 0.07, 0.07, 0xc3c9cd, skip='a')
    word(k, D, 57.0, 22.9, 'STOCKMANN', 3.05, WHITE, 0.4, 0.15, wide=1.28, fat=0.014, space=1.05, side=0x8b9095); mark(k, D, 39.6, 22.2, 4.6)
    word(k, D, 63.0, 19.6, 'my', 0.75, WHITE, 0.08, 0.1); word(k, D, 67.0, 19.3, 'sushi', 0.8, WHITE, 0.08, 0.1); c = D.P(64.9, 0.16, 19.8)
    for i in range(16):                                                                # (the plate between the two words)
        a, b = i * math.pi / 8, (i + 1) * math.pi / 8; R = lambda r, q: D.P(64.9 + r * math.cos(q), 0.18, 19.8 + r * math.sin(q)); k.face('metal', [R(0.5, a), R(0.5, b), R(0.72, b), R(0.72, a)], WHITE, D.N(64.9)); k.face('metal', [R(0.0, a), R(0.24, a), R(0.24, b)], WHITE, D.N(64.9))
    word(k, D, 70.0, 18.4, 'KATHARINENTHAL', 0.36, WHITE, 0.05, 0.1); word(k, D, 70.0, 17.8, 'CAFE & BAKERY', 0.24, WHITE, 0.05, 0.1)
    def poster(s0, s1, y0, y1, a, b, shapes=(), text=()):
        ledge(k, 'metal', D, s0 - 0.12, s1 + 0.12, 0.02, 0.24, y0 - 0.12, y1 + 0.12, 0x33363b); strip(k, 'metal', D, s0, s1, y0, y1, lambda u, v, y: mixed(a, b, (y - y0) / (y1 - y0)), 0.26, lit=True)
        for i, (q0, q1, z0, z1, col) in enumerate(shapes): strip(k, 'metal', D, s0 + q0, s0 + q1, y0 + z0, y0 + z1, col, 0.275 + 0.015 * i, lit=True)       # (each before the one under it, or they flicker)
        for s, y, t, h, col in text: word(k, D, s0 + s, y0 + y, t, h, col, 0.0, 0.29 + 0.015 * len(shapes))
    poster(43.6, 58.4, 15.6, 21.6, 0xdfe6e6, 0xb9cccb, ((1.0, 4.4, 0.4, 4.4, 0x2f7a62), (1.4, 4.0, 0.8, 4.0, 0xf3f3ee), (2.62, 2.78, 2.3, 3.7, 0x33383c), (2.7, 3.6, 2.3, 2.46, 0x33383c), (5.4, 6.4, 0.4, 1.4, 0xc4473f), (5.8, 6.0, 0.4, 1.4, 0xf0e6d6), (9.2, 13.8, 0.3, 2.0, 0xf4f5f3)), ((10.9, 4.4, 'JÕULUDEL ON', 0.55, WHITE), (10.9, 3.6, 'AADRESS', 0.55, WHITE)))
    poster(24.0, 37.0, 15.8, 25.6, 0xf2f1ee, 0xe0e4e8, ((7.0, 12.2, 0.8, 9.0, 0x8fa6c6), (8.4, 10.8, 0.8, 7.0, 0x5a7294)), ((3.4, 6.6, 'stockmann', 0.62, 0x33383c),))
    poster(6.0, 19.0, 15.8, 25.6, 0xe9e2dc, 0xf3efe9, ((1.0, 6.0, 0.8, 9.0, 0xc9a89a), (2.4, 4.8, 0.8, 6.8, 0x9b7566)), ((9.4, 5.6, 'KAUBAMAJA', 0.62, 0x4a4340),))
    # the glazed gallery over the doors, on white trusses
    a, b = 38.0, 57.0; y = 11.3
    ledge(k, 'metal', D, a, b, 0.0, 2.3, y, y + 0.34, 0xd9dcda); ledge(k, 'metal', D, a, b, 1.95, 2.2, y + 2.75, y + 3.0, 0xe3e5e3); strip(k, 'metal', D, a, b, y + 2.98, y + 2.98, 0x9aa3a8, (0, 2.2), look=1)
    n = 7
    for i in range(n + 1):
        s = a + (b - a) * i / n; k.bar('metal', D.P(s, 2.08, y + 0.3), D.P(s, 2.08, y + 2.8), 0.14, 0.14, 0xe3e5e3, skip='az'); i % 2 or k.bar('metal', D.P(s, 1.7, g - 0.4), D.P(s, 1.7, y), 0.3, 0.3, 0xc9cdca, skip='az')
        if i < n: t = a + (b - a) * (i + 1) / n; k.bar('metal', D.P(s if i % 2 else t, 2.08, y + 0.35), D.P(t if i % 2 else s, 2.08, y + 2.8), 0.09, 0.09, 0xe3e5e3, skip='az')
    strip(k, 'metal', D, 42.5, 52.5, g + 2.6, y - 0.05, 0xe8e5de, 0.06); word(k, D, 47.5, g + 2.85, 'STOCKMANN', 0.42, 0xb9a06a, 0.06, 0.08, wide=1.2)
    for s in (43.2, 51.0): strip(k, 'metal', D, s, s + 0.9, g + 0.1, g + 2.5, 0x2c6b58, 0.07); mark(k, D, s + 0.45, g + 0.45, 1.8, 0.09)
    roofs(k, PS, 490, -4777, 3470, lambda x, z, y, n: None if z > 3524 or z > 3511.5 and (x + 4800) * -0.88 + (z - 3508) * 0.47 > 0 else 0x9c8176 if y > 26 else 0x6f6f70, r=130)
    d = Deck(k, PS, 28)
    for i in range(3): d.cooler(-4806 + i * 2.6, 3486 + i * 5.0, 35.6, 5)
    for x, z, y in ((-4789, 3470, 35.6), (-4775, 3462, 31.4), (-4772, 3478, 31.4), (-4764, 3448, 31.4), (-4766, 3456, 31.4)): d.box('metal', x, z, 2.4, 1.6, y, y + 1.3, 0xb9bec1)
    # the sign on the corner of the roof: three dark sides with the white mark
    C = (-4754.2, 3425.6); R = 2.5; q = [(C[0] + R * math.cos(t), C[1] + R * math.sin(t)) for t in (math.radians(-6 + 120 * i) for i in range(3))]
    for i in range(3):
        a, b = q[(i + 1) % 3], q[i]; W = Path(PS, [a, b])
        if (W.nor[0][0] * ((a[0] + b[0]) / 2 - C[0]) + W.nor[0][1] * ((a[1] + b[1]) / 2 - C[1])) < 0: W = Path(PS, [b, a])
        strip(k, 'metal', W, 0, W.L, 34.4, 43.6, 0x24272c); mark(k, W, W.L / 2, 35.6, 6.9, 0.12)
    k.face('metal', [(x - PS.o[0], z - PS.o[1], 43.6) for x, z in q], 0x33363b, (0, 0, 1))


# ---------------------------------------------------------------- Liivalaia 53: grey ribs in white frames, round at its far end
def ribbed(k):
    RIB = 0xb4babd
    for w in walls(k, PS, 490, -4823, 3538, 60):
        if not (w.mid[1] > 3524 or w.mid[1] > 3511.5 and (w.mid[0] + 4800) * -0.88 + (w.mid[1] - 3508) * 0.47 > 0): continue
        g = ground(w); low = w.y0 < 6
        if not low: w.face('metal', w.poly, 0xa9afb2); continue
        front = faces(w, 0.89, 0.47, 0.985) and w.L > 30; big = w.L > 4.5
        w.face('boards', w.zone(g + 5.0), RIB, uv=lambda s, y: (y, s)); w.coping(0xdfe2e3, y=15, h=0.2)
        if big or front:
            n = max(1, round(w.L / 5.9))
            for i in range(n + 1): w.upright(w.zone(g + 5.0), min(w.L - 0.08, max(0.08, w.L * i / n)), 0.10, 0.16, 0xe0e3e4)
            w.level(w.zone(g + 5.0), g + 9.8, 0.10, 0.16, 0xe0e3e4, ends=False)
            w.shops(w.zone(-99, g + 5.0), g, 5.0, 2.6, 0x3a4046, fc=0xc3c8ca)
        else: w.face('glass', w.zone(-99, g + 5.0), 0x5b6975)
        if front:
            word(k, w, w.L - 9.8, 18.6, 'Melior Clinic', 2.0, WHITE, 0.2, 0.18, side=0x59646c); word(k, w, 10.0, 19.4, 'skin', 1.7, WHITE, 0.2, 0.18, side=0x59646c); w.box('metal', 0, w.L, 0, 1.6, g + 4.0, g + 4.25, 0xdfe2e3, '')
            for s, a in ((3.0, 0xc4736a), (13.0, 0xd9dce3), (22.0, 0x7f9fb8), (33.0, 0xe3c9b4), (44.0, 0xb9c9b0)): k.face('metal', [w.P(s, 0.06, g + 0.9), w.P(s + 2.2, 0.06, g + 0.9), w.P(s + 2.2, 0.06, g + 3.3), w.P(s, 0.06, g + 3.3)], a, w.N, lit=True)
    roofs(k, PS, 490, -4823, 3538, lambda x, z, y, n: (0xd3d6d6 if (x + 4823) * -0.88 + (z - 3538) * -0.47 > 2 else 0x5c5f63) if z > 3524 or z > 3511.5 and (x + 4800) * -0.88 + (z - 3508) * 0.47 > 0 else None, r=60)
    flags(k, PS, ((-4806.8, 3556.4), (-4808.6, 3559.8), (-4810.4, 3563.2)), 23.0, 29.5, (0xe9ebec, 0xe9ebec, 0xe9ebec))


# ---------------------------------------------------------------- everything into its file
if __name__ == '__main__':
    only = sys.argv[1:]
    for place, F, H in ((PL, dict(marsh=marsh, pindi=pindi, yellow=yellow, novira=novira, olybet=olybet), ((659, -4715, 3383), (631, -4738, 3368), (588, -4765, 3345), (640, -4694, 3370), (509, -4630, 3365))),
                        (PS, dict(stockmann=stockmann, ribbed=ribbed), ((490, -4777, 3470), (490, -4823, 3538)))):
        K = {}
        for name, f in F.items():
            if only and name not in only: continue
            k = K[name] = Kit(0.0, seed=3); f(k)
            for q in k.f: q.lit = q.lit or q.part.startswith('curtain')
            print(name, sum(len(q.p) - 2 for q in k.f), 'triangles', flush=True)
        for h in H: place.house(*h, None, hide=True, reach={490: 90, 509: 64}.get(h[0], 0))             # (long ones: their far ends too)
        # (the colour survey has a point of its own on Stockmann's corner by the hotel, over 30 m from the house's middle: not named here it kept the map's
        # walls round it, in the plane of the new brick, and the two flickered)
        if place is PS: place.houses.insert(1, dict(base=490, x=-4760.8, z=3437.2, wall=place.last, reach=90, hide=1))
        for q in ((-4776, 3332, -4678, 3404), (-4654, 3326, -4620, 3400)) if place is PL else ((-4842, 3424, -4735, 3566),): place.bare(*q)      # (the map's own shop signs hung before the new fronts)
        if not only: place.save(K)
