"""What Riga's two great brick churches (petera.py, doms.py) share: brick walls with their feet in stone, tall windows of leaded panes, eaves with a frieze, buttresses, stair
turrets, copper helms of eight sides, the dials of a tower clock, a cock of gilded sheet, and the iron lamps, stone bollards and benches of the squares before them.

    g = brickwork(S, t)                      # a Site and a frame of its own (hel.py Turn), its small things in the frame's fine kit
    F = g.wall((0, 16), (38, 16)); g.church(F, 6.0, 2.7, 9.4, 19.4); g.eaves(F); F.done(ends='')
"""
import functools
import json
import math
import os
from types import SimpleNamespace

import figurines as men
from riga import GOLD, IRON, M, dim
from shapes import skin

PALE, LEAD, MUL, GLASS = 0xddd6c9, 0x959c90, 0xb9b4aa, 0x66788a


MET = 1.8          # (what a car is to meet is higher in the plan than it looks: a post that ends under 1.5 m over the ground is driven over, src/world/data.js)


@functools.cache
def laid(sx, sz):
    """The lamps, benches and posts the city itself has in a square of the map (tools/riga/furniture.py): [(kind, x, z) ...]."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'public', 'data', 'riga', 'bm', f'{sx}_{sz}.json')
    L = json.load(open(f)).get('lamps', []) if os.path.exists(f) else []
    return [(L[i], L[i + 1], L[i + 2]) for i in range(0, len(L) - 4, 5)]


def has(x, z, kinds, r):
    """Whether the city has a thing of these kinds within r metres already: then none is made beside it."""
    q = lambda v: math.floor((v + 800) / 640)
    return any(k in kinds and math.hypot(a - x, b - z) < r for i in {q(x - r), q(x + r)} for j in {q(z - r), q(z + r)} for k, a, b in laid(i, j))


def small(F): F.k, F.was = F.kf, F.k
def big(F): F.k = F.was


def ring_(F, s, y, r0, r1, a0, a1, o, col, n=7, part='plaster'):
    """A flat band along an arc on a front, r0 to r1 from (s, y), o metres out."""
    N = F.dirs()[0]
    for i in range(n):
        p, e = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        F.quad(part, [(s + r * math.cos(w), o, y + r * math.sin(w)) for r, w in ((r0, p), (r1, p), (r1, e), (r0, e))], col, N)


COCK = [(-1.0, 1.42), (-1.18, 1.36), (-1.02, 1.28), (-0.88, 1.16), (-0.82, 0.86), (-0.62, 0.55), (-0.3, 0.36), (-0.12, 0.3), (-0.12, 0.02), (0.1, 0.02), (0.12, 0.32), (0.42, 0.46), (0.62, 0.7), (0.82, 0.56), (1.02, 0.62), (0.9, 0.8), (1.18, 0.86), (1.06, 1.02), (1.3, 1.16), (1.1, 1.28), (1.24, 1.5), (0.98, 1.52), (0.8, 1.44), (0.62, 1.16), (0.36, 0.98), (0.0, 0.94), (-0.3, 1.02), (-0.46, 1.26), (-0.52, 1.5), (-0.5, 1.72), (-0.64, 1.62), (-0.74, 1.78), (-0.84, 1.62), (-0.96, 1.66)]


@functools.lru_cache(None)
def saint(i, n=420):
    """A robed figure of stone, one of five."""
    A = (((-.27, .06, 1.16), (-.12, .22, 1.2)), ((.27, .04, 1.18), (.3, .16, 1.38))), (((-.27, .02, 1.2), (-.33, .14, 1.42)), ((.27, .06, 1.16), (.1, .22, 1.12))), (((-.26, .08, 1.15), (-.06, .23, 1.24)), ((.26, .08, 1.15), (.08, .24, 1.2))), (((-.28, .02, 1.17), (-.26, .14, .96)), ((.28, .06, 1.2), (.16, .24, 1.3))), (((-.27, .04, 1.17), (-.16, .24, 1.02)), ((.27, .0, 1.18), (.27, .1, .94)))
    return men.man('robe', A[i % 5], head=('bare', 'curls', 'bare', 'cap', 'curls')[i % 5], cloak=(.12, 0, .1, .1, 0)[i % 5], look=(.25, -.3, .1, -.2, .3)[i % 5], beard=(.05, 0, .07, .04, 0)[i % 5], n=n, step=.03, seed=i * 1.7)


def brickwork(S, t, B=0xb0593c, BP=0xc06c4c, FOOT=4.6, EAVE=22.4):
    """The tools below for one place: its bricks' colour B, a paler one BP round openings, how deep its walls go FOOT and their eaves EAVE."""
    q = t.small(); out = lambda u, v: (t.P(u, v)[0] + S.o[0], t.P(u, v)[1] + S.o[1])

    def ground(u, v): return M.ground(*out(u, v))

    def wall(a, b, top=EAVE, y0=FOOT, col=B, part='brick', to=t, **o):
        """A brick wall from a to b (a on the left from outside), its foot by the ground there."""
        ga, gb = (ground(*a), ground(*b)) if y0 == FOOT else (y0, y0); L = math.dist(a, b)
        return to.front(a, b, top, y0, col, part=part, proud=o.pop('proud', 0.0), yg=lambda s: ga + (gb - ga) * s / L, foot=o.pop('foot', 0.9), **o)

    def church(F, s, w, y0, y1, lights=4, head='point', rise=None, depth=0.42, tracery=True, panel=0.0, step=0.8, case=0.24, tone=GLASS, lit=False, sill=PALE, cc=None, cpart='brick'):
        """A tall window of leaded panes: its lights under small arches, a round of tracery in the head, the brick stepped in round it; panel: walled up so far from its sill."""
        rise = rise if rise is not None else (w * 0.72 if head == 'point' else w / 2)
        o = F.cut(s, w, y0, y1, head, rise, depth); g = o['y0'] + panel
        F.glaze(o, depth, tone, lit, False, y0=g)
        if panel: F.box('plaster', o['s0'], o['s1'], -depth, -depth + 0.1, y0, g, 0xcfcac0, 'lr')
        ups = [(o['s0'] + w * i / lights, 0.11) for i in range(1, lights)]; n = max(2, round((o['sp'] - g) / step))
        F.bars(o, depth, depth - 0.1, MUL, ups, [(g + (o['sp'] - g) * i / n, 0.045) for i in range(1, n + 1)], 0.1, 'plaster')
        small(F); lw = w / lights
        if tracery:                                                                  # (each light's small arch, and a round over every two)
            for i in range(lights): ring_(F, o['s0'] + lw * (i + 0.5), o['sp'], lw / 2 - 0.05, lw / 2 + 0.03, 0, math.pi, -depth + 0.12, MUL, 6)
            r = min(w * 0.19, rise * 0.3); y = o['sp'] + (rise * 0.52 if head == 'point' else rise * 0.6)
            if lights > 2: ring_(F, s, y, r - 0.07, r, 0, 2 * math.pi, -depth + 0.12, MUL, 12)
        else:
            for i in range(lights): F.box('plaster', o['s0'] + lw * (i + 0.5) - 0.018, o['s0'] + lw * (i + 0.5) + 0.018, -depth, -depth + 0.05, g, F.headat(o, o['s0'] + lw * (i + 0.5)), MUL, 'tb')
        big(F)
        if case: F.casing(o, case, cc or BP, 0.05, cpart)
        if sill: F.quad('stone', [(o['s0'] - 0.1, 0.1, y0 - 0.12), (o['s1'] + 0.1, 0.1, y0 - 0.12), (o['s1'], -depth, y0 + 0.16), (o['s0'], -depth, y0 + 0.16)], sill, (F.n[0], F.n[1], 1.2)); F.box('stone', o['s0'] - 0.1, o['s1'] + 0.1, 0, 0.1, y0 - 0.26, y0 - 0.12, dim(sill, 0.94), 'b')
        return o

    def eaves(F, y=EAVE, frieze='zig', s0=0.0, s1=None, gut=True, steps=True):
        """What runs under an eave: a row of brick (zigzag on a pale ground, or small arches), the courses that step out, the gutter."""
        s1 = F.L if s1 is None else s1; L = s1 - s0
        if steps: F.mould(s0, s1, y - 0.62, [(0, 0), (0.08, 0), (0.08, 0.14), (0.16, 0.14), (0.16, 0.3), (0.27, 0.3), (0.27, 0.48), (0.34, 0.5), (0.34, 0.62), (0, 0.66)], B, 'brick', ends=False)
        if frieze is None: return
        F.quad('plaster', [(s0, 0.02, y - 1.5), (s1, 0.02, y - 1.5), (s1, 0.02, y - 0.72), (s0, 0.02, y - 0.72)], 0xd9cdbd, F.dirs()[0]); F.box('brick', s0, s1, 0, 0.07, y - 1.62, y - 1.5, BP, 'lr')
        small(F); n = max(1, round(L / (0.62 if frieze == 'zig' else 0.7))); w = L / n; N = F.dirs()[0]
        for i in range(n):
            a = s0 + w * i
            if frieze == 'zig':
                F.quad('brick', [(a, 0.08, y - 1.5), (a + w, 0.08, y - 1.5), (a + w / 2, 0.08, y - 0.84)], B, N)
                for x, e, g in ((a, a + w / 2, -1), (a + w, a + w / 2, 1)): F.quad('brick', [(x, 0.0, y - 1.5), (x, 0.08, y - 1.5), (e, 0.08, y - 0.84), (e, 0.0, y - 0.84)], dim(B, 0.95), (g * F.d[0], g * F.d[1], 0.4))
            else:
                F.box('brick', a, a + w * 0.26, 0, 0.1, y - 1.5, y - 1.02, BP, 't'); ring_(F, a + w * 0.63, y - 1.04, w * 0.37, w * 0.5, 0, math.pi, 0.1, BP, 5, 'brick'); F.box('brick', a, a + w, 0, 0.1, y - 0.86, y - 0.7, BP, 'lr')
        big(F)
        if gut: F.gutter(s0, s1, y + 0.06, 0x59504f, 0.42, 0.09)

    def buttress(F, s, w, out, y1, y2=None, out2=None, cap=LEAD):
        """A buttress on a front, w wide: `out` metres deep up to y1 where a sheet of lead slopes back to out2, and on so to y2."""
        y2, N = y2 or y1, F.dirs()[0]; g = F.yg(s)
        for (o, a, b, back) in ((out, FOOT, y1, out2 or 0.0), (out2, y1, y2, 0.0)):
            if not o or b <= a: continue
            h = (o - back) * 0.75; F.box('brick', s - w / 2, s + w / 2, 0, o, a, b - h, B, 'bt'); e = 0.07; last = back == 0.0
            F.quad('concrete', [(s - w / 2 - e, o + e, b - h), (s + w / 2 + e, o + e, b - h), (s + w / 2 + e, back, b), (s - w / 2 - e, back, b)], cap, (F.n[0], F.n[1], 1.3))
            F.quad('concrete', [(s - w / 2 - e, o + e, b - h), (s + w / 2 + e, o + e, b - h), (s + w / 2 + e, o + e, b - h - 0.1), (s - w / 2 - e, o + e, b - h - 0.1)], dim(cap, 0.9), N)
            for x, sg in ((s - w / 2, -1), (s + w / 2, 1)): F.quad('brick', [(x, o, b - h), (x, back, b - h), (x, back, b)], B, (sg * F.d[0], sg * F.d[1], 0))
        if g: F.box('stone', s - w / 2 - 0.06, s + w / 2 + 0.06, 0, out + 0.06, FOOT, g + 0.55, 0xb9aea2, 'b')

    def foot(F, h=0.55): F.plinth(h, 0xb9aea2, 0.07, 'stone')

    def octagon(u, v, r, y0, y1, col=B, part='brick', n=8, a0=22.5, r1=None, faces=None):
        r1 = r if r1 is None else r1; V = [math.radians(a0 + 360 * i / n) for i in range(n)]; P = lambda a, d, y: (u + d * math.cos(a), v + d * math.sin(a), y)
        for i in range(n):
            if faces is not None and i not in faces: continue
            a, b = V[i], V[(i + 1) % n]; m = a + math.pi / n; t.face(part, [P(a, r, y0), P(b, r, y0), P(b, r1, y1), P(a, r1, y1)], col, (math.cos(m) * (y1 - y0), math.sin(m) * (y1 - y0), (r - r1) * math.cos(math.pi / n)))

    def turret(u, v, r, y0, y1, tip, faces=None, foot_=True):
        """A stair turret of eight sides with its small lead cap."""
        octagon(u, v, r, y0, y1 - 0.5, faces=faces); octagon(u, v, r + 0.14, y1 - 0.5, y1 - 0.3, BP); octagon(u, v, r + 0.24, y1 - 0.3, y1, B)
        h = tip - y1; L = [(r + 0.34, y1), (r + 0.3, y1 + 0.06), (r * 0.98, y1 + h * 0.3), (r * 0.72, y1 + h * 0.62), (r * 0.3, y1 + h * 0.86), (0.06, tip)]
        for (r0, a), (r1, b) in zip(L, L[1:]): octagon(u, v, r0, a, b, LEAD, 'concrete', r1=r1)
        q.lathe('metal', u, v, [(0.03, tip), (0.03, tip + 0.9)], IRON, 5); q.box('metal', u - 0.02, u + 0.5, v - 0.02, v + 0.02, tip + 0.62, tip + 0.84, IRON, '')

    def vase(u, v, y, h, col, n=8, part='stone'):
        r = h * 0.3; t.box(part, u - r * 0.75, u + r * 0.75, v - r * 0.75, v + r * 0.75, y - 0.12, y + h * 0.12, col, '')
        t.lathe(part, u, v, [(r * 0.45, y + h * 0.12), (r * 0.3, y + h * 0.22), (r * 0.8, y + h * 0.36), (r, y + h * 0.52), (r * 0.85, y + h * 0.62), (r * 0.5, y + h * 0.7), (r * 0.62, y + h * 0.76), (r * 0.4, y + h * 0.88), (0.02, y + h)], col, n)

    def copper(L, col, vert=0.35, seams=2, bright=1.0):
        """A storey of the spire: eight sides, a profile [(r, y)...], the sides round from foot to top and sharp at their eight corners; raised seams."""
        rr = lambda r: r * 1.04; V = [math.radians(22.5 + 45 * i) for i in range(9)]
        for i in range(8):
            a, b = V[i], V[i + 1]; m = (a + b) / 2; E = [((1 - e) * math.cos(a) + e * math.cos(b), (1 - e) * math.sin(a) + e * math.sin(b)) for e in (0.0, 0.5, 1.0)]
            G = [[(rr(r) * x, rr(r) * z, y) for r, y in L] for x, z in E]; skin(t, 'concrete', G, dim(col, bright * (0.97 + 0.05 * (i % 2))), (math.cos(m), math.sin(m), 0.05))
            for e in ([0.0] + [(j + 1) / (seams + 1) for j in range(seams)] if seams >= 0 else []):
                x, z = (1 - e) * math.cos(a) + e * math.cos(b), (1 - e) * math.sin(a) + e * math.sin(b); w = 0.12 if e == 0 else 0.05
                for (r0, y0), (r1, y1) in zip(L, L[1:]):
                    if y1 - y0 > 0.12: q.bar('concrete', (rr(r0 + 0.02) * x, rr(r0 + 0.02) * z, y0), (rr(r1 + 0.02) * x, rr(r1 + 0.02) * z, y1), w, w, dim(col, 1.1), 'az')

    def clock(deg, r, y, d, tilt, rim=0x70907f, plate=0x24423d):
        """A dial of the tower clock: a dark plate in a gilt ring, twelve gilt marks, two hands at ten past ten."""
        a = math.radians(deg); T = t.turn((r * math.cos(a), r * math.sin(a)), deg - 90); n = 20; c = lambda q0, w, o: (q0 * math.sin(w), o - q0 * math.cos(w) * tilt, y + q0 * math.cos(w)); W = [2 * math.pi * i / n for i in range(n + 1)]; N = (0, 1, tilt)
        for w0, w1 in zip(W, W[1:]):
            T.face('concrete', [c(0, 0, 0.3), c(d, w0, 0.3), c(d, w1, 0.3)], plate, N); T.face('paint', [c(d - 0.13, w0, 0.34), c(d + 0.06, w0, 0.34), c(d + 0.06, w1, 0.34), c(d - 0.13, w1, 0.34)], GOLD, N); T.face('concrete', [c(d + 0.06, w0, 0.34), c(d + 0.16, w0, -0.7), c(d + 0.16, w1, -0.7), c(d + 0.06, w1, 0.34)], rim, (math.sin((w0 + w1) / 2), 0.1, math.cos((w0 + w1) / 2)))
            T.small().face('paint', [c(d * 0.56, w0, 0.33), c(d * 0.6, w0, 0.33), c(d * 0.6, w1, 0.33), c(d * 0.56, w1, 0.33)], GOLD, N)
        def mark(w, r0, r1, b0, b1, o): s = lambda r_, b: c(math.hypot(r_, b), w + math.atan2(b, r_), o); T.face('paint', [s(r0, -b0), s(r0, b0), s(r1, b1), s(r1, -b1)], GOLD, N)
        for i in range(12): mark(math.pi * i / 6, d * 0.66, d * 0.87, 0.045 if i % 3 else 0.08, 0.065 if i % 3 else 0.12, 0.36)
        mark(math.radians(305), -0.2, d * 0.52, 0.1, 0.05, 0.4); mark(math.radians(60), -0.25, d * 0.8, 0.075, 0.03, 0.43)

    def cutout(at, deg, pts, w, col):
        """A flat shape of gilded sheet, w thick: pts [(s, y)...] round its edge."""
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        T = t.turn(at, deg); n = len(pts); area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        for tri in tessellate_polygon([[Vector((x, y, 0)) for x, y in pts]]):
            for o in (w / 2, -w / 2): T.face('paint', [(pts[i][0], o, pts[i][1]) for i in tri], col, (0, o, 0))
        for i in range(n): a, b = pts[i], pts[(i + 1) % n]; g = 1 if area > 0 else -1; T.face('paint', [(a[0], -w / 2, a[1]), (b[0], -w / 2, b[1]), (b[0], w / 2, b[1]), (a[0], w / 2, a[1])], dim(col, 0.92), ((b[1] - a[1]) * g, 0, -(b[0] - a[0]) * g))

    def slope(e0, e1, k0, k1, r0, r1, y0, yk, y1, col=LEAD, seams=0.9, part='concrete'):
        """A roof's side of sheet: its eave e0-e1 at y0, the line k0-k1 at yk where it steepens (None: it does not), the wall or ridge r0-r1 at y1; raised seams."""
        for (a, b, ya), (c, d, yc) in (((e0, e1, y0), (k0, k1, yk)), ((k0, k1, yk), (r0, r1, y1))) if k0 else (((e0, e1, y0), (r0, r1, y1)),):
            m = ((a[0] + b[0] - c[0] - d[0]) / 2, (a[1] + b[1] - c[1] - d[1]) / 2); P = [(*a, ya), (*b, ya), (*d, yc), (*c, yc)]; P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 0.02]; h = math.hypot(*m) or 1
            t.face(part, P, col, (m[0] / h * (yc - ya), m[1] / h * (yc - ya), h)); n = max(1, round(math.dist(a, b) / seams)) if seams else -1; z = 0.045
            ux, uy = (b[0] - a[0], b[1] - a[1]); l = math.hypot(ux, uy) or 1; ux, uy = ux / l, uy / l
            for i in range(0, n + 1):                                            # (a seam is two narrow faces, a ridge between them)
                g = i / n; A = (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, ya); C = (c[0] + (d[0] - c[0]) * g, c[1] + (d[1] - c[1]) * g, yc)
                for e in (-0.035, 0.035): q.face('metal', [(A[0] + ux * e, A[1] + uy * e, A[2]), (C[0] + ux * e, C[1] + uy * e, C[2]), (C[0], C[1], C[2] + z * 1.5), (A[0], A[1], A[2] + z * 1.5)], dim(col, 1.08), (ux * e * 20, uy * e * 20, 0.5))

    def bollards(P, h=0.85, col=0xb5aca2, chain=()):
        """Short stone posts at P [(x, z)...] of the map, iron chains hanging between the pairs of numbers in `chain`."""
        k, f = t.k, t.fine; W = [(*S.uv(p), M.ground(*p)) for p in P]
        for (u, v, g), p in zip(W, P): k.box('stone', u - 0.15, u + 0.15, v - 0.15, v + 0.15, g - 0.3, g + h, col); k.lathe('stone', u, v, [(0.19, g + h), (0.17, g + h + 0.06), (0.02, g + h + 0.13)], dim(col, 1.05), 8); S.post(*p, 0.2, g + max(h, MET))
        for a, b in chain:
            (u0, v0, g0), (u1, v1, g1) = W[a], W[b]; f.tube('metal', [(u0 + (u1 - u0) * e, v0 + (v1 - v0) * e, g0 + (g1 - g0) * e + h - 0.12 - 0.34 * 4 * e * (1 - e)) for e in (0, .17, .33, .5, .67, .83, 1)], 0.022, 0x3a3338, 4)

    def lamp(x, z, arms=4, h=4.3, col=0x2e3036):
        """An iron lamp post of the Old Town: a fluted foot, `arms` lanterns on curled brackets and one on its top, lit. None where the city has one."""
        if has(x, z, (0, 9, 41, 43, 66), 6): return
        k, f = t.k, t.fine; u, v = S.uv((x, z)); g = M.ground(x, z); S.post(x, z, 0.16, g + h); S.clear((x - 1.2, z - 1.2), (x + 1.2, z - 1.2), (x + 1.2, z + 1.2), (x - 1.2, z + 1.2))
        k.lathe('paint', u, v, [(0.21, g - 0.1), (0.21, g + 0.18), (0.15, g + 0.26), (0.15, g + 0.75), (0.09, g + 0.95), (0.075, g + 1.1), (0.055, g + h * 0.72), (0.085, g + h * 0.74), (0.045, g + h * 0.77), (0.04, g + h)], col, 8)
        for i in range(arms + 1):
            a = 2 * math.pi * i / max(1, arms) + 0.6; r = 0.62 if i < arms else 0.0; y = g + (h * 0.84 if i < arms else h); c, s = math.cos(a), math.sin(a); p = (u + c * r, v + s * r)
            if r: f.tube('paint', [(u, v, y - 0.35), (u + c * r * 0.5, v + s * r * 0.5, y - 0.42), (u + c * r * 0.95, v + s * r * 0.95, y - 0.22), (*p, y)], 0.022, col, 5)
            k.lathe('lamp', *p, [(0.085, y + 0.06), (0.15, y + 0.4)], 0xffdca2, 6, cap=False); k.lathe('paint', *p, [(0.03, y - 0.05), (0.1, y + 0.06)], col, 6, cap=False); k.lathe('paint', *p, [(0.19, y + 0.4), (0.12, y + 0.52), (0.05, y + 0.58), (0.02, y + 0.7)], col, 6)

    def bench(x, z, deg, L=1.9, col=0x9a6b48, iron=0x33353b):
        """A park bench of boards on two iron feet, its back to deg - 90. None where the city has one."""
        if has(x, z, (3,), 1.6): return
        u, v = S.uv((x, z)); g = M.ground(x, z); T = type(t)(t.k, (u, v), math.radians(deg)); F = type(t)(t.fine, (u, v), math.radians(deg))
        for i in range(4): T.box('wood', -L / 2, L / 2, -0.24 + i * 0.13, -0.13 + i * 0.13, g + 0.42, g + 0.46, dim(col, 0.96 + 0.05 * (i % 2)), '')
        for i in range(3): T.box('wood', -L / 2, L / 2, -0.33 - i * 0.03, -0.3 - i * 0.03, g + 0.54 + i * 0.13, g + 0.64 + i * 0.13, dim(col, 0.96 + 0.05 * (i % 2)), '')
        for s in (-L * 0.38, L * 0.38): F.box('paint', s - 0.03, s + 0.03, -0.32, 0.26, g + 0.36, g + 0.42, iron, ''); F.box('paint', s - 0.03, s + 0.03, 0.18, 0.24, g - 0.05, g + 0.38, iron, ''); F.box('paint', s - 0.03, s + 0.03, -0.36, -0.28, g - 0.05, g + 0.9, iron, '')
        S.post(x, z, 0.5, g + MET)

    def lying(i, u, v, y, h, face, to_left, col, lean=62, n=420):
        """The same saint lying on its side along a slope, propped up: its head to its own left (to_left) or right."""
        import numpy as np
        V, T_ = saint(i, n); V = V.copy(); a = math.radians(lean) * (-1 if to_left else 1); x, z = V[:, 0].copy(), V[:, 2].copy(); up = np.clip((z - 0.95) / 0.5, 0, 1) * 0.45 * (1 if to_left else -1)          # (its trunk rises from the hips)
        x = x + up * np.clip(z - 0.95, 0, 1); V[:, 0], V[:, 2] = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a); V[:, 2] -= V[:, 2].min(); V[:, 0] -= (V[:, 0].min() + V[:, 0].max()) / 2
        men.stand(q, 'plaster', (V, T_), u, v, y, h, face, col)

    def statue(i, u, v, y, h, face, col, part='plaster', n=420, to=None): men.stand(to or t, part, saint(i, n), u, v, y, h, face, col)

    return SimpleNamespace(**locals())
