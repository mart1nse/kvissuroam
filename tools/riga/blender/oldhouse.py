"""What the old town's plain burgher houses share (trisbrali.py, zviedruvarti.py): casement windows of small panes in a white band, boxes of geraniums under them, iron anchors at the
beams' ends, dormers, and roofs of red pantiles with their boards and gutters.

    H = oldhouse(k, f, t); H.casements(F, 2.4, 1.2, 7.6, 9.4, 2, 2, box=True); H.saddle(a, b, c, d, 14.3, 21.7)
"""
import math
from types import SimpleNamespace

from mathutils import Vector
from shapely.geometry import Polygon

from riga import dim
from brickwork import big, ring_, small
from flatwork import fill
from squarekit import LEAVES, clump, leafy

PI = math.pi
SHADY, BLOOMS = (0x4f7a42, 0x5f8649, 0x466c3a), (0xc8281c, 0xd8382a, 0xb82018, 0xe0503c)
WHITE, TILE, IRON, NIGHT, LEADEN = 0xeeeae0, 0xb9583c, 0x2b292c, 0x3e4852, 0x7c858c


def oldhouse(k, f, t):
    """The tools for one place: its two kits and the frame its fronts and roofs stand in."""
    def casements(F, s, wd, y0, y1, n=2, m=2, frame=WHITE, case=0.16, cc=WHITE, box=None, lit=False, low=0.42, tone=None, dark=False):
        """An old window: n casements side by side, a second row over them, each with small panes; a white band round it, black iron corners."""
        o = F.cut(s, wd, y0, y1, None, 0, 0.12); F.glaze(o, 0.12, tone or (NIGHT if not lit else None), lit, False); h = y1 - y0
        F.bars(o, 0.12, 0.05, frame, [(o['s0'] + wd * i / n, 0.1) for i in range(1, n)] + [(o['s0'] + wd * (i + 0.5) / n, 0.035) for i in range(n)], [(y0 + h * (1 - low), 0.1)] + [(y0 + h * (1 - low) * j / (m + 1), 0.035) for j in range(1, m + 1)] + [(y0 + h * (1 - low / 2), 0.035)], 0.07)
        if case: F.casing(o, case, cc, 0.03, bottom=True)
        if dark:                                                                     # (the iron angles at the casements' corners)
            small(F)
            for i in range(n):
                for y, g in ((y0 + 0.12, 1), (y0 + h * (1 - low) - 0.14, -1), (y0 + h * (1 - low) + 0.12, 1), (y1 - 0.14, -1)): x = o['s0'] + wd * i / n + 0.05; F.box('metal', x, x + 0.16, -0.05, -0.035, y - 0.015, y + 0.015, IRON, 'lrtb'); F.box('metal', x, x + 0.03, -0.05, -0.035, *sorted((y, y + 0.14 * g)), IRON, 'lrtb')
            big(F)
        if box: flowers(F, s, wd, y0)
        return o

    def flowers(F, s, wd, y0, seed=None):
        """A window box of boards on two irons, red geraniums over its edge."""
        F.box('boards', s - wd / 2 - 0.1, s + wd / 2 + 0.1, 0.04, 0.27, y0 - 0.34, y0 - 0.1, 0x6b4634, ''); seed = seed or int(s * 13 + y0 * 7); n = max(2, round(wd / 0.42))
        for i in range(n):
            x = s - wd / 2 + wd * (i + 0.5) / n; p = F.P(x, 0.17, 0)[:2]; clump(k, (*p, y0 - 0.04), (0.24, 0.15, 0.13), SHADY, seed + i, 7, 3, rough=0.4); leafy(f, (*p, y0 - 0.02), (0.3, 0.2, 0.15), 22, LEAVES, 0.12, seed + i, hollow=0.6, droop=0.4)
            leafy(f, (*p, y0 + 0.08), (0.27, 0.2, 0.17), 26, BLOOMS, 0.1, seed + i + 50, hollow=0.75, droop=0.1); clump(k, (*F.P(x + 0.06, 0.2, 0)[:2], y0 + 0.09), (0.11, 0.1, 0.08), BLOOMS, seed + i + 9, 5, 3)

    def anchor(F, s, y, h=0.62):
        """The iron that holds a beam's end: an upright with two curls and a tip."""
        small(F); F.box('metal', s - 0.03, s + 0.03, 0.02, 0.07, y - h / 2, y + h / 2, IRON, ''); r = h * 0.17
        for g in (-1, 1): ring_(F, s + g * (r + 0.01), y + h * 0.16, r - 0.045, r, 0, 2 * PI, 0.05, IRON, 8, 'metal'); ring_(F, s + g * r * 0.9, y - h * 0.18, r * 0.7 - 0.04, r * 0.7, 0, 2 * PI, 0.05, IRON, 7, 'metal')
        big(F)

    def pitch(e0, e1, r0, r1, col=TILE, over=0.35, part='pantiles', gutter=True):
        """One slope of a roof, its eave e0-e1 and its ridge r0-r1 as (u, v, y): tiles laid out past the eave, a board under them and a gutter."""
        A, B, C, D = (Vector(p) for p in (e0, e1, r1, r0)); d = (B - A).normalized(); n = d.cross(C - B if (C - B).length > 0.01 else D - A).normalized(); n = n if n[2] > 0 else -n
        fall = d.cross(n); fall = fall if fall[2] < 0 else -fall; h = Vector((fall[0], fall[1], 0)).length or 1.0; P, R = A + fall * (over / h), B + fall * (over / h); out = (fall[0] / h, fall[1] / h, 0); m = max(1, round((R - P).length / 6)) if (C - D).length > 0.1 else 1
        for i in range(m):
            q = [P.lerp(R, i / m), P.lerp(R, (i + 1) / m), D.lerp(C, (i + 1) / m), D.lerp(C, i / m)]; t.face(part, [tuple(x) for x in (q if (C - D).length > 0.1 else q[:3])], col, tuple(n))
        dn = Vector((0, 0, 0.14)); t.face('wood', [tuple(P - dn), tuple(R - dn), tuple(R), tuple(P)], 0x6a5a4e, out); t.face('wood', [tuple(P - dn), tuple(R - dn), tuple(B - dn), tuple(A - dn)], 0x5a4c42, (0, 0, -1))
        if gutter: g = Vector(out) * 0.05 - Vector((0, 0, 0.03)); t.tube('metal', [tuple(P + g), tuple(R + g)], 0.07, LEADEN, 5)

    def ridge(a, b, col=TILE): t.bar('paint', (*a[:2], a[2] + 0.03), (*b[:2], b[2] + 0.03), 0.24, 0.12, dim(col, 0.9))

    def saddle(a, b, c, d, eave, top, col=TILE, over=0.35, gable=None, part='pantiles'):
        """A roof with its gables at the front a-b and the back d-c (a, d on one side); gable: the back wall's colour."""
        m0, m1 = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, top), ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2, top); pitch((*a, eave), (*d, eave), m0, m1, col, over, part); pitch((*b, eave), (*c, eave), m0, m1, col, over, part); ridge(m0, m1, col)
        if gable is not None: t.face('plaster', [(*c, eave - 0.1), (*d, eave - 0.1), (*m1[:2], top - 0.05)], gable, (m1[0] - m0[0], m1[1] - m0[1], 0))

    def dormer(F, s, dp, wd, y0, y1, back, col, sheet=TILE, frame=WHITE, lit=False):
        """A little house on a roof with a bowed top: its front dp behind the front's face, running back metres into the roof."""
        N, E, W = F.dirs(); a, b = s - wd / 2, s + wd / 2; F.quad('plaster', [(a, -dp, y0), (b, -dp, y0), (b, -dp, y1), (a, -dp, y1)], col, N); top = [(s + wd * 0.62 * math.cos(PI * i / 8), y1 + 0.3 * math.sin(PI * i / 8)) for i in range(9)]; fill(F, 'plaster', Polygon(top), -dp, dim(col, 1.05))
        for x, g in ((a, W), (b, E)): F.quad('plaster', [(x, -dp, y0), (x, -dp - back, y1), (x, -dp, y1)], col, tuple(-e for e in g))
        for (s0, h0), (s1, h1) in zip(top, top[1:]): F.quad('sheet', [(s0, -dp + 0.14, h0), (s1, -dp + 0.14, h1), (s1, -dp - back - 0.5, h1), (s0, -dp - back - 0.5, h0)], sheet, (F.d[0] * (s0 - s) * 0.4, F.d[1] * (s0 - s) * 0.4, 1)); F.k.bar('plaster', F.P(s0, -dp + 0.07, h0 - 0.03), F.P(s1, -dp + 0.07, h1 - 0.03), 0.14, 0.09, WHITE)
        x0, x1, h0, h1 = s - wd * 0.33, s + wd * 0.33, y0 + 0.35, y1 - 0.12; F.quad('glass', [(x0, -dp + 0.02, h0), (x1, -dp + 0.02, h0), (x1, -dp + 0.02, h1), (x0, -dp + 0.02, h1)], 0xffd9a0 if lit else NIGHT, N, lit); small(F)
        for x in (x0, s, x1): F.box('wood', x - 0.035, x + 0.035, -dp + 0.02, -dp + 0.07, h0, h1, frame, 'tb')
        for y in (h0, (h0 + h1) / 2, h1): F.box('wood', x0 - 0.035, x1 + 0.035, -dp + 0.02, -dp + 0.07, y - 0.03, y + 0.03, frame, '')
        big(F)

    def stack(u, v, a, b, y0, y1, col=0xb4654a):
        """A chimney of bricks with its cap and pots."""
        t.box('brick', u - a / 2, u + a / 2, v - b / 2, v + b / 2, y0, y1, col, 'b'); t.box('brick', u - a / 2 - 0.08, u + a / 2 + 0.08, v - b / 2 - 0.08, v + b / 2 + 0.08, y1, y1 + 0.18, dim(col, 1.1), '')
        for i in range(max(1, round(max(a, b) / 0.5))): x = (i + 0.5) * 0.5 - max(a, b) / 2; f.lathe('pantiles', *t.P(u + (x if a >= b else 0), v + (0 if a >= b else x))[:2], [(0.11, y1 + 0.18), (0.09, y1 + 0.55), (0.0, y1 + 0.55)], TILE, 6)

    def lamp(F, s, y, out=0.62, size=1.0):
        """An iron lantern of six panes on a curled arm, lit."""
        c = F.P(s, out, 0)[:2]; q = size; k.lathe('lamp', *c, [(0.1 * q, y + 0.1 * q), (0.19 * q, y + 0.5 * q)], 0xffdca2, 6, cap=False); k.lathe('metal', *c, [(0.03, y - 0.06), (0.12 * q, y + 0.06 * q), (0.11 * q, y + 0.1 * q)], IRON, 6); k.lathe('metal', *c, [(0.24 * q, y + 0.5 * q), (0.1 * q, y + 0.72 * q), (0.09 * q, y + 0.8 * q), (0.02, y + 0.95 * q)], IRON, 6)
        k.bar('metal', F.P(s, 0, y - 0.08), F.P(s, out, y - 0.08), 0.045, 0.045, IRON); k.bar('metal', F.P(s, 0.0, y - 0.62 * q), F.P(s, out * 0.75, y - 0.12), 0.035, 0.035, IRON); small(F); F.box('metal', s - 0.05, s + 0.05, 0, 0.03, y - 0.75 * q, y + 0.08, IRON, '')
        for i in range(6): a = PI * i / 3 + PI / 6; f.bar('metal', (c[0] + 0.1 * q * math.cos(a), c[1] + 0.1 * q * math.sin(a), y + 0.1 * q), (c[0] + 0.195 * q * math.cos(a), c[1] + 0.195 * q * math.sin(a), y + 0.5 * q), 0.018, 0.018, IRON)
        big(F)

    return SimpleNamespace(casements=casements, flowers=flowers, anchor=anchor, pitch=pitch, ridge=ridge, saddle=saddle, dormer=dormer, stack=stack, lamp=lamp)
