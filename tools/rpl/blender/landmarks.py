"""Rapla's landmarks modelled in Blender (Martin, 22 Dec 2026: "do the blender look for rapla city aswell"): the church with
its two towers (the culture centre, the square, the bridge and the station are in places.py). A Rapla page with ?fin=1 alone; src/world/tartu/landmarks.js sets them
down as Tartu's (src/world/rpl/marks.js says where).

    /path/to/python-with-bpy tools/rpl/blender/landmarks.py [--file kirik] [--samples 48] [--only front]

The toolbox, the frame (u along the front to the right as seen from the street, y up, v out to the street) and the files'
form are tools/tartu/blender/landmarks.py's; the files go to public/data/rpl/bake/lm-<file>.bin. One piece more: `lime`,
coursed limestone (the shared brick grain laid at two and a half times its size, so its courses are 18 cm high).
Measured on the Land Board's low laser flight of 2021 and its slanted air photos, the fronts read off Mapillary street
photographs (CC BY-SA, never in the repo).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tartu', 'blender'))
import street as S                                                # noqa: E402
import landmarks as T                                             # noqa: E402
from landmarks import Face, arc, archwin, bar_on, coping, cuts, mix, minus, mould, quad, rnd, ring_band     # noqa: E402
from street import pipe, shade, turned                            # noqa: E402

S.OUT = os.path.join(S.ROOT, 'public', 'data', 'rpl', 'bake')
PIECES = ('wall', 'lime', 'stone', 'brick', 'glass', 'lit')


def masonry(k, f, s0, s1, y0, y1, d, col, holes=(), seed=0, w=1.9, h=0.54, tone=0.13, other=None, to='lime', lo=None):
    """A masonry face laid in patches a hair their own tone (the courses themselves are the grain's); holes: (s0, s1, y0, y1);
    lo(s): a slope the face ends on at its top."""
    n = max(1, round((y1 - y0) / h))
    for j in range(n):
        a, b, s, i = y0 + (y1 - y0) * j / n, y0 + (y1 - y0) * (j + 1) / n, s0, 0
        while s < s1 - 1e-6:
            e = s + w * (0.7 + 0.7 * rnd(seed, j, i)); e = s1 if e > s1 - 0.45 else e
            c = shade(mix(col, other or col, 0.8 * rnd(seed, j, i, 1) ** 2), 1 - tone / 2 + tone * rnd(seed, j, i, 2))
            for p, q, y, z in minus((s, e, a, b), holes):
                if lo is None: f.rect(k, to, p, q, y, z, d, c); continue
                g = under([(p, y), (q, y), (q, z), (p, z)], lo)
                if len(g) > 2: f.quad(k, to, [(u, d, t) for u, t in g], c)
            s, i = e, i + 1


def under(P, lo):
    """What of a polygon (s, y) lies under a line lo(s)."""
    out = []
    for (a, y), (b, z) in zip(P, P[1:] + P[:1]):
        p, q = lo(a) - y, lo(b) - z
        if p >= 0: out.append((a, y))
        if (p > 0) != (q > 0) and abs(p - q) > 1e-9: t = p / (p - q); out.append((a + (b - a) * t, y + (z - y) * t))
    return [x for i, x in enumerate(out) if abs(x[0] - out[i - 1][0]) + abs(x[1] - out[i - 1][1]) > 1e-4]


def arched(k, f, c, lo, sp, r, d, col, trim, seed, **kw):
    """An arched window with what of the wall its square hole left open; gives back the hole for `masonry`."""
    R = r + trim * 0.9; top = sp + R + 0.06
    A = arc(c, sp, R, 10)
    for p, q in zip(A, A[1:]): f.quad(k, 'lime', [(p[0], d, p[1]), (q[0], d, q[1]), (q[0], d, top), (p[0], d, top)], col)
    archwin(k, f, c, lo, sp, r, d, trim_col(col), seed, trim=trim, key=False, **kw)
    return (c - R, c + R, lo - 0.02, top)


trim_col = lambda col: mix(col, 0xe6dfd0, 0.55)


def ledge(k, f, s0, s1, y, d0, d1, col, rise=0.28, lip=0.07, ends=True):
    """A sloping ledge under zinc: from d1 at y up to d0."""
    f.quad(k, 'wall', [(s0, d1, y), (s1, d1, y), (s1, d0, y + rise), (s0, d0, y + rise)], col, (0, 0.5, 1))
    f.quad(k, 'wall', [(s0, d1, y - lip), (s1, d1, y - lip), (s1, d1, y), (s0, d1, y)], shade(col, 0.96))
    f.quad(k, 'wall', [(s0, d0, y - lip), (s1, d0, y - lip), (s1, d1, y - lip), (s0, d1, y - lip)], shade(col, 0.75), (0, 0, -1))
    if ends:
        for s, o in ((s0, -1), (s1, 1)): f.quad(k, 'wall', [(s, d0, y - lip), (s, d1, y - lip), (s, d1, y), (s, d0, y + rise)], shade(col, 0.92), (o, 0, 0))


def buttress(k, f, s0, s1, y0, steps, col, other, zinc, seed, base=0.0):
    """A stepped buttress: steps (top, how far out) from the ground up, each capped with a sloping zinc sheet."""
    lo = y0
    for i, (y1, d) in enumerate(steps):
        up = steps[i + 1][1] if i + 1 < len(steps) else base
        masonry(k, f, s0, s1, lo, y1, d, col, seed=(seed, i), other=other, w=2.0)
        for p, q in ((f.at(s0, base, 0)[:2], f.at(s0, d, 0)[:2]), (f.at(s1, d, 0)[:2], f.at(s1, base, 0)[:2])): masonry(k, Face(p, q), 0, d - base, lo, y1, 0, col, seed=(seed, i, p), other=other, w=2.0)
        ledge(k, f, s0 - 0.05, s1 + 0.05, y1, up, d + 0.07, zinc, rise=(d - up) * 0.85 + 0.12)
        for s, o in ((s0, -1), (s1, 1)):                              # the masonry under the slope, at its sides
            f.quad(k, 'lime', [(s, up, y1), (s, d, y1), (s, up, y1 + (d - up) * 0.85)], shade(col, 0.97), (o, 0, 0))
        lo = y1
    d = steps[0][1]
    f.block(k, 'wall', s0 - 0.06, s1 + 0.06, 0, d + 0.06, 1.48, 1.62, trim_col(col), 0.03)


def seams(k, pts, n, col, out, seed, tone=0.1, rib=0.0):
    """A roof's face as sheets with standing seams: pts (eave left, eave right, top right, top left), n sheets across."""
    A, B, C, D = pts
    P = lambda p, q, t: tuple(a + (b - a) * t for a, b in zip(p, q))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        q = [P(A, B, a), P(A, B, b), P(D, C, b), P(D, C, a)]
        q = [x for j, x in enumerate(q) if sum(abs(u - v) for u, v in zip(x, q[j - 1])) > 1e-4]
        quad(k, 'wall', q, shade(col, 1 - tone / 2 + tone * rnd(seed, i)), out)


# ------------------------------------------------------------------ the church of Mary Magdalene (1901), Tallinna mnt 21: the only country
# church in Estonia with two towers. y 0 at world 63.4, v 0 the front line 2743.8 m west; its axis leans 1.4 degrees, as it stands.
LIME, WARM, ZINC, ZINCD = 0xd8d1c3, 0xc4b295, 0xc3ccd3, 0xa3aeb7
RED, IRON = 0x9a3038, 0x3a3436
TU, TV, TH = 7.92, -3.4, 3.15                                     # the towers: their middles' u and v, half their width
AISLE, CLER, CHOIR, AMB = 9.95, 7.92, 6.95, 9.45                    # half widths: aisles, the nave over them, choir, ambulatory
NV0, NV1, CV1 = -6.55, -36.2, -46.0                                 # the nave from the towers to its east gable, the choir's end
GROUND = [[(-40, 20, 0.0), (40, 20, 0.0), (40, -70, 0.0), (-40, -70, 0.0)]]
BAYS = [(-6.9, -13.75), (-13.75, -20.6), (-20.6, -27.5), (-27.5, -34.6)]         # the aisles' four bays, buttress to buttress


def plinth(k, path, closed=False, y=1.55, out=0.2):
    mould(k, path, [(out, -0.7), (out, 0.42), (out * 0.55, 0.5), (out * 0.55, y - 0.16), (out * 0.8, y - 0.12), (out * 0.8, y), (0, y + 0.12)], trim_col(LIME), closed, 'wall', tone=0.08)


def frieze(k, f, s0, s1, y, d, col, pitch=0.62, h=0.34):
    """A row of little round arches hung under a string course."""
    n = max(1, round((s1 - s0) / pitch)); p = (s1 - s0) / n
    f.block(k, 'wall', s0, s1, 0, d + 0.05, y, y + 0.14, trim_col(col), 0.02)
    for i in range(n):
        a, b = s0 + p * i, s0 + p * (i + 1); c, r = (a + b) / 2, p * 0.36
        A = [(c - r * math.cos(t), y - 0.1 - r + r * math.sin(t)) for t in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi)]
        for g, e in zip(A, A[1:]): f.quad(k, 'wall', [(g[0], d, g[1]), (e[0], d, e[1]), (e[0], d, y), (g[0], d, y)], trim_col(col))
        for x0, x1 in ((a, c - r), (c + r, b)): f.rect(k, 'wall', x0, x1, y - h - 0.02, y, d, trim_col(col))
        f.quad(k, 'wall', [(a, 0, y - h - 0.02), (a + p * 0.14, 0, y - h - 0.02), (a + p * 0.14, d, y - h - 0.02), (a, d, y - h - 0.02)], shade(col, 0.7), (0, 0, -1))
        f.rect(k, 'wall', c - r, c + r, y - 0.1 - r, y, 0.004, shade(col, 0.72))


def slit(k, f, c, y0, y1, r, d, seed, deep=0.34):
    """A tall narrow window with a square head, its panes in iron."""
    T.hollow(k, f, c - r, c + r, y0, y1, d, deep, trim_col(LIME))
    T.panes_on(k, f, [c - r, c, c + r], [y0 + (y1 - y0) * i / 7 for i in range(8)], d - deep, IRON, T.panes(seed), w=0.035, t=0.04, edge=0.05)
    for a, b in ((c - r - 0.16, c - r), (c + r, c + r + 0.16)): f.block(k, 'wall', a, b, d, d + 0.05, y0, y1, trim_col(LIME), 0.015)
    f.block(k, 'wall', c - r - 0.2, c + r + 0.2, d, d + 0.06, y1, y1 + 0.28, trim_col(LIME), 0.015)
    return (c - r, c + r, y0, y1)


def kr_front(k):
    """The west front up to the white band at 13.9 m: the towers' lower stages between their buttresses, the door, the gallery of
    blind arches, and the gable between the towers with its cross."""
    k.at, k.low, k.floor = (0.0, 9.5, -2.0), -0.5, GROUND
    V = TV + TH
    for e in (-1, 1):
        c = TU * e
        out = Face((c + TH, V), (c + TH, V - 2 * TH)) if e > 0 else Face((c - TH, V - 2 * TH), (c - TH, V))
        for f, name in ((Face((c - TH, V), (c + TH, V)), 'w'), (out, 's')):
            m = TH
            h = slit(k, f, m, 6.4, 11.0, 0.33, 0, ('kt', e, name))
            masonry(k, f, 0.9, 2 * TH - 0.9, 5.1, 13.7, 0, LIME, [h], ('kt', e, name), other=WARM)
            masonry(k, f, 0.9, 2 * TH - 0.9, -0.7, 4.8, 0.32, LIME, seed=('kl', e, name), other=WARM)       # the thicker foot, its ledge under the window
            ledge(k, f, 0.9, 2 * TH - 0.9, 4.8, 0, 0.4, ZINC, 0.34, ends=False)
            f.block(k, 'wall', 0.9, 2 * TH - 0.9, 0.3, 0.4, 1.48, 1.62, trim_col(LIME), 0.03)
            for i, (a, b) in enumerate(((0.0, 1.2), (2 * TH - 1.2, 2 * TH))): buttress(k, f, a, b, -0.7, [(4.75, 1.18), (12.75, 0.62)], LIME, WARM, ZINC, ('kb', e, name, i))
            ledge(k, f, -0.12, 2 * TH + 0.12, 13.85, 0, 0.18, ZINC, 0.16)
        g = Face((c + TH, V - 2 * TH), (c - TH, V - 2 * TH)); masonry(k, g, 0, 2 * TH, -0.7, 13.75, 0, LIME, seed=('kr', e), other=WARM)       # its back, over the aisle's roof and beside it
        # its side to the front's middle, down to the porch
        f = Face((c - e * TH, V - 0.4), (c - e * TH, V)) if e > 0 else Face((c + TH, V), (c + TH, V - 0.4))
        masonry(k, f, 0, 0.4, -0.7, 13.9, 0, LIME, seed=('ki', e), other=WARM)
    # the front's middle
    W = V - 0.35; H = TU - TH
    B = Face((-H, W), (H, W)); L = B.len
    holes, n, p = [], 7, L / 7.0
    p = 1.17; s0 = L / 2 - p * 3
    for i in range(n):                                                # seven arches, every other one a window
        c = s0 + p * i
        if i % 2: holes.append(arched(k, B, c, 11.75, 12.75, 0.3, 0, LIME, 0.14, ('kg', i), nx=1, ny=3, deep=0.42, sill=False, bars=IRON))
        else:
            holes.append((c - 0.36, c + 0.36, 11.6, 13.17))
            A = arc(c, 12.8, 0.36, 8)
            for a, b in zip(A, A[1:]): B.quad(k, 'lime', [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0, 13.17), (a[0], 0, 13.17)], LIME)
            k.parts['lime'].append(('quads', [[B.at(c - 0.36, -0.16, 11.6), B.at(c + 0.36, -0.16, 11.6), *[B.at(a, -0.16, b) for a, b in reversed(A)]]], shade(LIME, 0.9), B.out(0, 1, 0)))
            Q = [(c - 0.36, 11.6), *A, (c + 0.36, 11.6)]
            for a, b in zip(Q, Q[1:]): B.quad(k, 'wall', [(a[0], -0.16, a[1]), (b[0], -0.16, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], trim_col(LIME), (c - (a[0] + b[0]) / 2, 0, -max(0.0, (a[1] + b[1]) / 2 - 12.8)))
            B.quad(k, 'wall', [(c - 0.36, -0.16, 11.6), (c + 0.36, -0.16, 11.6), (c + 0.36, 0, 11.6), (c - 0.36, 0, 11.6)], trim_col(LIME), (0, 0, 1))
        B.block(k, 'wall', c + 0.44, c + p - 0.44, 0, 0.05, 11.6, 12.8, trim_col(LIME), 0.02) if i < n - 1 else None
    masonry(k, B, 0, L, -0.7, 13.85, 0, LIME, holes, 'kf', other=WARM)
    ledge(k, B, 0, L, 11.2, 0, 0.2, ZINC, 0.16, ends=False)
    frieze(k, B, 0.35, L - 0.35, 10.85, 0.09, LIME, 0.6)
    ledge(k, B, 0, L, 13.85, -0.1, 0.24, ZINC, 0.2, ends=False)
    # two small windows low beside the porch
    # the gable, its window, the zinc on its slopes and the stone cross
    G = Face((-H, W - 0.12), (H, W - 0.12)); top = lambda s: 16.95 + (20.35 - 16.95) * (1 - abs(s - L / 2) / (L / 2))
    h = arched(k, G, L / 2, 15.0, 17.3, 0.42, 0, LIME, 0.18, 'kgw', nx=2, ny=5, deep=0.35, bars=0xb9b4aa)
    for a, b in ((0, L / 2), (L / 2, L)): masonry(k, G, a, b, 13.95, 20.4, 0, LIME, [h], ('kgb', a), other=WARM, lo=top)
    vg = W - 0.12
    coping(k, (-H - 0.02, 16.98), (0, 20.38), vg - 0.75, vg + 0.16, 0.16, ZINC); coping(k, (0, 20.38), (H + 0.02, 16.98), vg - 0.75, vg + 0.16, 0.16, ZINC)
    k.box('wall', -0.24, 0.24, vg - 0.5, vg - 0.04, 20.4, 20.95, trim_col(LIME))
    stone_cross(k, 0, vg - 0.27, 20.95, 1.25)
    rt = lambda u: 13.82 + 6.11 * (1 - abs(u) / 8.3)                  # the great roof runs on between the towers to the gable
    for e in (-1, 1): seams(k, [(e * H, vg - 0.6, rt(H)), (e * H, NV0, rt(H)), (0, NV0, rt(0)), (0, vg - 0.6, rt(0))], 9, 0xccd3d9, (e * 6, 0, 8), ('kfr', e), 0.08)
    # the porch: a gabled front of smooth stone, a deep round arch, red leaves under a plain tympanum
    P, h2 = Face((-2.3, W + 0.85), (2.3, W + 0.85)), 2.3
    r, sp = 1.42, 3.95
    smooth = trim_col(LIME)
    gt = lambda s: 5.3 + (7.75 - 5.3) * (1 - abs(s - h2) / h2)
    A = arc(h2, sp, r, 12)
    for a, b in ((0, h2 - r), (h2 + r, 2 * h2)): P.quad(k, 'wall', [(a, 0, 0.0), (b, 0, 0.0), (b, 0, sp), (a, 0, sp)], smooth)
    P.quad(k, 'wall', [(0, 0, sp), (h2 - r, 0, sp), (h2 - r, 0, gt(h2 - r)), (0, 0, gt(0))], smooth); P.quad(k, 'wall', [(h2 + r, 0, sp), (2 * h2, 0, sp), (2 * h2, 0, gt(0)), (h2 + r, 0, gt(h2 + r))], smooth)
    for a, b in zip(A, A[1:]): P.quad(k, 'wall', [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 0, gt(b[0])), (a[0], 0, gt(a[0]))], smooth)
    for i, (rr, d) in enumerate(((r, 0.0), (r - 0.18, -0.24), (r - 0.36, -0.46))):          # three orders, each a step further in
        d1 = d - 0.24 if i < 2 else d - 0.3
        Q = [(h2 - rr, 0.0), *arc(h2, sp, rr, 12), (h2 + rr, 0.0)]
        for a, b in zip(Q, Q[1:]): P.quad(k, 'wall', [(a[0], d1, a[1]), (b[0], d1, b[1]), (b[0], d, b[1]), (a[0], d, a[1])], shade(smooth, 0.95), (h2 - (a[0] + b[0]) / 2, 0, -max(0.0, (a[1] + b[1]) / 2 - sp)))
        if i < 2: ring_band(k, P, h2, 0.0, sp, rr - 0.18, rr, d1 - 0.01, d1, shade(smooth, 1.02), n=12)
    rr, d = r - 0.36, -0.76
    k.parts['wall'].append(('quads', [[P.at(a, d, b) for a, b in arc(h2, sp, rr, 12)]], shade(smooth, 0.92), P.out(0, 1, 0)))
    P.rect(k, 'wall', h2 - rr, h2 + rr, 3.25, sp, d, shade(smooth, 0.92)); P.block(k, 'wall', h2 - rr, h2 + rr, d, d + 0.07, 3.2, 3.36, smooth, 0.02)
    for e in (-1, 1):
        a, b = sorted((h2 + e * 0.02, h2 + e * rr)); P.rect(k, 'wall', a, b, 0.4, 3.2, d + 0.01, shade(RED, 0.85))
        for y0, y1 in ((0.6, 1.2), (1.34, 2.05), (2.19, 3.05)):
            s0_, s1_ = sorted((h2 + e * 0.13, h2 + e * (rr - 0.12))); P.block(k, 'wall', s0_, s1_, d, d + 0.06, y0, y1, shade(RED, 0.95 + 0.1 * rnd('kd', e, y0)), 0.04)
        pipe(k, [P.at(h2 + e * 0.08, d + 0.02, 1.5), P.at(h2 + e * 0.08, d + 0.09, 1.53), P.at(h2 + e * 0.08, d + 0.09, 1.78), P.at(h2 + e * 0.08, d + 0.02, 1.81)], 0.014, 5, 0xc9b27a, 'wall')
        for a, b in ((h2 + e * r, h2 + e * 2.3),): s0_, s1_ = sorted((a, b)); P.block(k, 'wall', s0_ - 0.04, s1_ + 0.04, 0, 0.1, sp - 0.25, sp - 0.05, smooth, 0.03); P.block(k, 'wall', s0_ - 0.02, s1_ + 0.02, 0, 0.09, 0.0, 0.95, shade(smooth, 0.97), 0.05)
        q = Face((2.3, W + 0.85), (2.3, W)) if e > 0 else Face((-2.3, W), (-2.3, W + 0.85))
        masonry(k, q, 0, 0.85, -0.7, 5.4, 0, LIME, seed=('kps', e), other=WARM)
    coping(k, (-2.62, 5.05), (0, 7.8), W, W + 1.05, 0.2, ZINC); coping(k, (0, 7.8), (2.62, 5.05), W, W + 1.05, 0.2, ZINC)
    stone_cross(k, 0, W + 0.85, 7.95, 0.85)
    turned(k, [(0.0001, 3.5), (0.12, 3.56), (0.16, 3.68), (0.1, 3.8), (0.0001, 3.84)], 8, 0xffe9c8, 0, W + 0.32, to='lit')
    # the steps, a rail of steel up their side
    for i in range(3): k.box('stone', -2.75 + 0.0 * i, 2.75, W, W + 2.75 - 0.36 * i, -0.4 if not i else 0.02 + 0.14 * i, 0.16 + 0.14 * i, shade(0xb9b4ab, 0.95 + 0.04 * i))
    pipe(k, [(2.2, W + 2.6, 0.2), (2.2, W + 2.6, 1.1), (2.2, W + 1.2, 1.35), (2.2, W + 1.2, 0.45)], 0.024, 6, 0x6d7078, 'wall')


def stone_cross(k, u, v, y, h, col=0xd8d0be):
    """A cross with widening arms, both faces and its rim."""
    w, a = h * 0.16, h * 0.42; c = y + h * 0.58
    arms = [[(-w * 0.5, 0.0), (w * 0.5, 0.0), (w, a), (-w, a)]]
    for t in range(4):
        q = math.pi / 2 * t
        L_ = a if t != 2 else c - y
        P = [(-w * 0.45, 0.0), (w * 0.45, 0.0), (w * (1.15 if t != 2 else 0.8), L_), (-w * (1.15 if t != 2 else 0.8), L_)]
        P = [(p * math.cos(q) + r * math.sin(q), -p * math.sin(q) + r * math.cos(q)) for p, r in P]
        for e in (-1, 1): quad(k, 'wall', [(u + p, v + e * 0.09, c + r) for p, r in P], col, (0, e, 0))
        for (p0, r0), (p1, r1) in zip(P[1:], P[2:] + P[:1]): quad(k, 'wall', [(u + p0, v - 0.09, c + r0), (u + p1, v - 0.09, c + r1), (u + p1, v + 0.09, c + r1), (u + p0, v + 0.09, c + r0)], shade(col, 0.88), (r1 - r0, 0, p0 - p1) if False else (((p0 + p1) / 2), 0, ((r0 + r1) / 2)))


def tower_sides(c, h): return [Face((c - h, TV + h), (c + h, TV + h)), Face((c + h, TV + h), (c + h, TV - h)), Face((c + h, TV - h), (c - h, TV - h)), Face((c - h, TV - h), (c - h, TV + h))]


def kr_tower(k, e):
    """A tower over the band: the tall window, the white string, the paired belfry openings with their red slats, the frieze."""
    c = TU * e
    k.at, k.low, k.floor = (c, 21.0, TV), -99.0, [[(-20, 10, 13.7), (20, 10, 13.7), (20, -20, 13.7), (-20, -20, 13.7)]]
    q = [(c - TH, TV + TH), (c + TH, TV + TH), (c + TH, TV - TH), (c - TH, TV - TH)]
    for i, f in enumerate(tower_sides(c, TH)):
        inner = (i == 3 and e > 0) or (i == 1 and e < 0)
        holes = [arched(k, f, TH + d, 22.55, 24.95, 0.6, 0, LIME, 0.2, ('kbf', e, i, d), louvre=RED, deep=0.4) for d in (-0.92, 0.92)]
        if i != 2 and not inner: holes.append(arched(k, f, TH, 15.0, 18.6, 0.72, 0, LIME, 0.22, ('ktw', e, i), nx=3, ny=7, deep=0.42, bars=0x7e2f35))
        masonry(k, f, 0, 2 * TH, 13.7, 27.75, 0, LIME, holes, ('kts', e, i), other=WARM)
        frieze(k, f, 0.12, 2 * TH - 0.12, 27.2, 0.1, LIME, 0.6)
    mould(k, q, [(0, 21.72), (0.16, 21.74), (0.18, 21.84), (0.14, 21.9), (0, 22.08)], ZINC, True)
    mould(k, q, [(0.1, 27.34), (0.16, 27.4), (0.16, 27.55), (0.24, 27.62), (0.24, 27.78)], trim_col(LIME), True)


def kr_spire(k, e):
    """A spire: eight sides of zinc in standing seams that swell out to the square eaves, a pyramid at each corner, the
    ball and the iron cross."""
    c = TU * e
    k.at, k.low, k.floor = (c, 35.5, TV), -99.0, [[(-20, 10, 27.0), (20, 10, 27.0), (20, -20, 27.0), (-20, -20, 27.0)]]
    E, y0 = TH + 0.33, 27.82
    q = [(c - E, TV + E), (c + E, TV + E), (c + E, TV - E), (c - E, TV - E)]
    mould(k, q, [(-0.4, y0 - 0.1), (0, y0 - 0.1), (0.02, y0 + 0.02)], ZINCD, True)
    R = [(2.72, 29.15), (2.36, 30.6), (1.9, 32.9), (1.36, 35.6), (0.82, 38.2), (0.32, 40.4)]         # half widths of the eight sides, from where they stand free
    O = lambda r: [(c + a * r, TV + b * r) for a, b in ((-0.414, 1), (0.414, 1), (1, 0.414), (1, -0.414), (0.414, -1), (-0.414, -1), (-1, -0.414), (-1, 0.414))]
    P0 = O(R[0][0])
    for i, f in enumerate(tower_sides(c, E)):                              # the four sides that come down to the eaves
        a, b = P0[2 * i], P0[2 * i + 1]
        n = f.n
        seams(k, [f.at(0, 0, y0), f.at(f.len, 0, y0), (*b, R[0][1]), (*a, R[0][1])], 5, ZINC, (n[0], n[1], 1.2), ('ks', e, i))
    for i in range(4):                                                    # the corners: a small pyramid leaning on the spire's own corner side
        x, z = q[(i + 1) % 4]; a, b = P0[2 * i + 1], P0[(2 * i + 2) % 8]
        o = (x - c, z - TV); tip = ((a[0] + b[0]) / 2 + o[0] * 0.02, (a[1] + b[1]) / 2 + o[1] * 0.02, 31.0)
        quad(k, 'wall', [(*a, R[0][1]), (x, z, y0), tip], shade(ZINC, 1.03), (a[0] - c + o[0] * 0.2, a[1] - TV + o[1] * 0.2, 0.6)); quad(k, 'wall', [(x, z, y0), (*b, R[0][1]), tip], shade(ZINC, 0.95), (b[0] - c + o[0] * 0.2, b[1] - TV + o[1] * 0.2, 0.6))
    for j, ((r0, h0), (r1, h1)) in enumerate(zip(R, R[1:])):
        A, B = O(r0), O(r1)
        for i in range(8):
            m = (i + 1) % 8; o = (A[i][0] + A[m][0] - 2 * c, A[i][1] + A[m][1] - 2 * TV, 1.0)
            seams(k, [(*A[i], h0), (*A[m], h0), (*B[m], h1), (*B[i], h1)], 3 if j < 3 and i % 2 == 0 else 2 if j < 4 else 1, ZINC, o, ('ksp', e, i), 0.12)
    for i in range(8): pipe(k, [(*O(r + 0.012)[i], h) for r, h in R], 0.03, 4, shade(ZINC, 1.12), 'wall')
    turned(k, [(0.36, 40.3), (0.4, 40.38), (0.2, 40.62), (0.1, 41.0)], 8, ZINCD, c, TV, to='wall')
    turned(k, [(0.0001, 40.95), (0.2, 41.05), (0.3, 41.28), (0.2, 41.5), (0.0001, 41.6)], 10, 0xd8b45a, c, TV, to='wall')
    for a, b in (((0, 0, 41.5), (0, 0, 43.85)), ((-0.72, 0, 43.0), (0.72, 0, 43.0))):
        for d in (0, 1):
            p, r = [(c + x * 1.0, TV + z, y) for x, z, y in (a, b)]
            w = 0.06
            if d: quad(k, 'wall', [(p[0] - (w if a[0] == b[0] else 0), TV + 0.04, p[2] - (0 if a[0] == b[0] else w)), (r[0] + (w if a[0] == b[0] else 0) if a[0] != b[0] else p[0] + w, TV + 0.04, p[2] - (0 if a[0] == b[0] else w)), (r[0] + (w if a[0] == b[0] else 0), TV + 0.04, r[2] + (0 if a[0] == b[0] else w)), (p[0] - (w if a[0] == b[0] else 0), TV + 0.04, r[2] + (0 if a[0] == b[0] else w))], IRON, (0, 1, 0))
            else: pipe(k, [p, r], 0.05, 6, IRON, 'wall', ends=True)


def kr_nave(k, bays, east):
    """Two bays of the nave: aisles with paired windows between buttresses, the lean-to roof, the clerestory, the great roof."""
    a0, a1 = bays[0][0], NV1 if east else bays[-1][1]
    if a0 > -8: a0 = NV0
    k.at, k.low, k.floor = (0.0, 9.6, (a0 + a1) / 2), -0.5, GROUND
    for side in (-1, 1):
        F_ = lambda U, p, q: Face((U, p), (U, q)) if side > 0 else Face((-U, q), (-U, p))
        f = F_(AISLE, a0, a1); S_ = (lambda v: a0 - v) if side > 0 else (lambda v: v - a1)
        holes = []
        for i, (b0, b1) in enumerate(bays):
            m = S_((b0 + b1) / 2)
            for d in (-0.95, 0.95): holes.append(arched(k, f, m + d, 4.95, 8.0, 0.62, 0, LIME, 0.2, ('kn', side, east, i, d), nx=3, ny=6, deep=0.4, bars=0x5a4a48, sill=False))
            door = side > 0 and east and i == 0
            if door:
                holes.append((m - 1.35, m + 1.35, 0.0, 4.2)); aisle_door(k, f, m)
            else:
                for d in (-1.1, 0, 1.1): holes.append(arched(k, f, m + d, 2.55, 3.4, 0.3, 0, LIME, 0.13, ('kns', side, east, i, d), nx=1, ny=3, deep=0.34, bars=0x5a4a48, sill=False))
            ledge(k, f, m - 2.5, m + 2.5, 4.5, 0, 0.2, ZINC, 0.18)
        masonry(k, f, 0, f.len, -0.7, 10.6, 0, LIME, holes, ('knw', side, east), other=WARM)
        frieze(k, f, 0, f.len, 10.1, 0.1, LIME, 0.62)
        line = [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]]
        plinth(k, line)
        mould(k, line, [(0.1, 10.24), (0.2, 10.34), (0.2, 10.5), (0.34, 10.6), (0.36, 10.74)], trim_col(LIME))
        for i, (b0, b1) in enumerate(bays):
            v = b1
            buttress(k, f, S_(v) - 0.5, S_(v) + 0.5, -0.7, [(4.45, 0.95), (11.0, 0.5)], LIME, WARM, ZINC, ('knb', side, v))
        # the lean-to, the clerestory over it, the great roof
        n = round((a0 - a1) / 0.62)
        E0, E1, C = AISLE + 0.36, CLER, CLER
        seams(k, [(side * E0, a0, 10.72), (side * E0, a1, 10.72), (side * E1, a1, 12.35), (side * E1, a0, 12.35)], n, ZINC, (side * 0.6, 0, 1), ('kr1', side, east))
        g = F_(CLER, a0, a1); masonry(k, g, 0, g.len, 12.3, 13.85, 0, LIME, seed=('kc', side, east), other=WARM); frieze(k, g, 0, g.len, 13.5, 0.09, LIME, 0.62)
        X, Y = CLER + 0.38, 13.82
        seams(k, [(side * X, a0, Y), (side * X, a1, Y), (0, a1, 19.93), (0, a0, 19.93)], n, 0xccd3d9, (side * 6, 0, 8), ('kr2', side, east), 0.08)
        mould(k, [g.at(0, 0, 0)[:2], g.at(g.len, 0, 0)[:2]], [(0.3, Y - 0.14), (0.42, Y - 0.1), (0.46, Y + 0.02), (0.38, Y + 0.02)], ZINCD)
        pipe(k, [g.at(S_(bays[0][1]), d, y) for d, y in ((0.42, Y - 0.1), (0.1, Y - 0.5), (0.1, 12.6))], 0.06, 6, ZINCD, 'wall')
        pipe(k, [f.at(S_(bays[0][1]) + 0.72, d, y) for d, y in ((0.36, 10.6), (0.12, 10.0), (0.12, 0.3))], 0.06, 6, ZINCD, 'wall')
    if not east: return
    # the east gable stands over both roofs, capped, with a turret for its cross
    v = NV1; top = lambda u: 13.9 + (20.4 - 13.9) * (1 - abs(u) / (CLER + 0.5))
    for way in (1, -1):
        f = Face((-CLER - 0.5, v + 0.45), (CLER + 0.5, v + 0.45)) if way > 0 else Face((CLER + 0.5, v - 0.45), (-CLER - 0.5, v - 0.45))
        for a, b in ((0, f.len / 2), (f.len / 2, f.len)): masonry(k, f, a, b, 12.0 if way < 0 else 13.9, 20.5, 0, LIME, seed=('kge', way, a), other=WARM, lo=lambda s: top(s - f.len / 2))
    f = Face((AISLE, v), (-AISLE, v)); lean = lambda s: 10.7 + 1.65 * min(1, (AISLE - abs(s - AISLE)) / (AISLE - CLER))                      # the aisles' east ends beside the choir
    for a, b in ((0, AISLE - CHOIR), (AISLE + CHOIR, 2 * AISLE)):
        q = AISLE - CLER if a == 0 else AISLE + CLER
        for g, e in ((a, q), (q, b)): masonry(k, f, g, e, -0.7, 13.95, 0, LIME, seed=('kgl', a), other=WARM, lo=lambda s, m=(g + e) / 2: lean(s) if CLER < abs(m - AISLE) else 99)
    coping(k, (-CLER - 0.62, 13.95), (0, 20.45), v - 0.55, v + 0.55, 0.16, ZINC); coping(k, (0, 20.45), (CLER + 0.62, 13.95), v - 0.55, v + 0.55, 0.16, ZINC)
    for e in (-1, 1): k.box('wall', e * CLER, e * (CLER + 0.9), v - 0.6, v + 0.6, 13.3, 15.0, trim_col(LIME)); k.box('wall', e * CLER - e * 0.08, e * (CLER + 0.98), v - 0.68, v + 0.68, 15.0, 15.14, ZINC)
    k.box('wall', -0.55, 0.55, v - 0.55, v + 0.55, 19.9, 22.0, trim_col(LIME)); k.box('wall', -0.68, 0.68, v - 0.68, v + 0.68, 22.0, 22.14, ZINC)
    for a, b in (((-.6, .6), (.6, .6)), ((.6, .6), (.6, -.6)), ((.6, -.6), (-.6, -.6)), ((-.6, -.6), (-.6, .6))): quad(k, 'wall', [(a[0], v + a[1], 22.14), (b[0], v + b[1], 22.14), (0, v, 23.7)], ZINC, (a[0] + b[0], a[1] + b[1], 0.8))
    stone_cross(k, 0, v, 23.6, 1.0, IRON)


def aisle_door(k, f, m):
    """The side door in the third bay: a round arch in a smooth frame, brown leaves, two steps."""
    smooth = trim_col(LIME); r, sp = 0.92, 2.55
    A = arc(m, sp, r, 10)
    for a, b in ((m - 1.35, m - r), (m + r, m + 1.35)): f.rect(k, 'wall', a, b, 0, sp, 0.05, smooth)
    for a, b in zip(A, A[1:]): f.quad(k, 'wall', [(a[0], 0.05, a[1]), (b[0], 0.05, b[1]), (b[0], 0.05, 4.2), (a[0], 0.05, 4.2)], smooth)
    for a, b in ((m - 1.35, m - r), (m + r, m + 1.35)): f.rect(k, 'wall', a, b, sp, 4.2, 0.05, smooth)
    Q = [(m - r, 0.0), *A, (m + r, 0.0)]
    for a, b in zip(Q, Q[1:]): f.quad(k, 'wall', [(a[0], -0.4, a[1]), (b[0], -0.4, b[1]), (b[0], 0.05, b[1]), (a[0], 0.05, a[1])], shade(smooth, 0.94), (m - (a[0] + b[0]) / 2, 0, -max(0.0, (a[1] + b[1]) / 2 - sp)))
    k.parts['wall'].append(('quads', [[f.at(a, -0.4, b) for a, b in Q]], shade(RED, 0.8), f.out(0, 1, 0)))
    for e in (-1, 1):
        for y0, y1 in ((0.4, 1.2), (1.35, 2.4)): s0, s1 = sorted((m + e * 0.1, m + e * 0.8)); f.block(k, 'wall', s0, s1, -0.4, -0.34, y0, y1, RED, 0.03)
    for i in range(2): f.block(k, 'stone', m - 1.5, m + 1.5, 0, 1.3 - 0.4 * i, -0.4, 0.15 + 0.15 * i, 0xb9b4ab, 0.02)


def kr_choir(k):
    """The choir: five sides of an octagon with paired windows and a gallery of small arches, the ambulatory round its foot."""
    k.at, k.low, k.floor = (0.0, 9.5, -43.5), -0.5, GROUND
    v0 = NV1 - 0.45
    k1, k2 = CHOIR * 0.4142, CV1 + CHOIR * 0.5858                          # (half its east side, where its sides turn)
    P = [(CHOIR, v0), (CHOIR, k2), (k1, CV1), (-k1, CV1), (-CHOIR, k2), (-CHOIR, v0)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        f = Face(p, q); m = f.len / 2; holes = []
        for d in (-0.85, 0.85): holes.append(arched(k, f, m + d, 7.9, 9.2, 0.52, 0, LIME, 0.18, ('kh', i, d), nx=2, ny=4, deep=0.36, bars=0x5a4a48, sill=False))
        n = 5
        for j in range(n): holes.append(arched(k, f, m + (j - 2) * 0.95, 11.35, 12.05, 0.28, 0, LIME, 0.13, ('kh2', i, j), nx=1, ny=2, deep=0.3, bars=0x5a4a48, sill=False))
        masonry(k, f, 0, f.len, 5.4, 12.9, 0, LIME, holes, ('khw', i), other=WARM)
    mould(k, P, [(0, 10.72), (0.16, 10.74), (0.18, 10.84), (0, 11.0)], ZINC); mould(k, P, [(0, 12.7), (0.16, 12.8), (0.16, 12.95), (0.34, 13.05), (0.36, 13.2)], trim_col(LIME))
    # its roof: from the octagon's eaves up to the ridge's end
    E, vk, H = CHOIR + 0.36, -40.4, 18.55
    kx = lambda r: r * 0.4142
    Q = [(E, v0), (E, CV1 - 0.36 + E * 0.5858), (kx(E), CV1 - 0.36), (-kx(E), CV1 - 0.36), (-E, CV1 - 0.36 + E * 0.5858), (-E, v0)]
    seams(k, [(*Q[0], 13.2), (*Q[1], 13.2), (0, vk, H), (0, v0, H)], 9, ZINC, (1, 0, 1), 'khr0')
    for i in range(1, 4): seams(k, [(*Q[i], 13.2), (*Q[i + 1], 13.2), (0, vk, H), (0, vk, H)], 7, ZINC, (Q[i][0] + Q[i + 1][0], Q[i][1] + Q[i + 1][1] - 2 * vk, 7), ('khr', i))
    seams(k, [(*Q[4], 13.2), (*Q[5], 13.2), (0, v0, H), (0, vk, H)], 9, ZINC, (-1, 0, 1), 'khr4')
    for q in Q[1:5]: pipe(k, [(*q, 13.22), (0, vk, H + 0.02)], 0.05, 5, shade(ZINC, 1.1), 'wall')
    turned(k, [(0.12, H - 0.1), (0.16, H + 0.1), (0.05, H + 0.5), (0.02, H + 1.0)], 6, ZINCD, 0, vk, to='wall')
    # the ambulatory
    A1, CH = -48.75, 2.75
    W_ = [(AMB, v0 + 0.45), (AMB, A1 + CH), (AMB - CH, A1), (-AMB + CH, A1), (-AMB, A1 + CH), (-AMB, v0 + 0.45)]
    for i, (p, q) in enumerate(zip(W_, W_[1:])):
        f = Face(p, q); holes = []
        cs = [f.len * (j + 0.5) / 3 for j in range(3)] if i in (0, 4) else [f.len / 2] if i in (1, 3) else [f.len / 2 + (j - 3) * 1.5 for j in range(7)]
        for j, c in enumerate(cs): holes.append(arched(k, f, c, 2.35, 3.2, 0.34, 0, LIME, 0.15, ('ka', i, j), nx=1, ny=3, deep=0.34, bars=0x5a4a48))
        masonry(k, f, 0, f.len, -0.7, 4.35, 0, LIME, holes, ('kaw', i), other=WARM)
    plinth(k, W_); mould(k, W_, [(0, 4.1), (0.14, 4.18), (0.14, 4.3), (0.32, 4.4), (0.34, 4.55)], trim_col(LIME))
    E, D = AMB + 0.34, A1 - 0.34; c = CH + 0.14
    h = lambda d: 4.56 + 0.47 * d
    M = [(e * (E - 4.8), D + 4.8, h(4.8)) for e in (1, -1)]
    R0, R1 = h(E - CHOIR), h(CV1 - D)
    for e, m in ((1, M[0]), (-1, M[1])):
        pts = [(e * E, v0 + 0.45, h(0)), (e * E, D + c, h(0)), m, (e * CHOIR, k2, R0), (e * CHOIR, v0 + 0.45, R0)]
        seams(k, [pts[0], pts[1], (e * (E - 2.9), D + c + 1.4, h(2.9)), pts[4]], 12, ZINC, (e * 0.5, 0, 1), ('kar', e)); quad(k, 'wall', [pts[1], m, pts[3], (e * (E - 2.9), D + c + 1.4, h(2.9))], ZINC, (e * 0.5, 0, 1))
        quad(k, 'wall', [(e * E, D + c, h(0)), (e * (E - c), D, h(0)), m], shade(ZINC, 1.04), (e, -1, 1.5))
    quad(k, 'wall', [(E - c, D, h(0)), (-E + c, D, h(0)), (-k1, CV1, R1), (k1, CV1, R1)], ZINC, (0, -0.5, 1))
    for e, m in ((1, M[0]), (-1, M[1])): quad(k, 'wall', [(e * (E - c), D, h(0)), m, (e * k1, CV1, R1)], shade(ZINC, 0.98), (0, -0.5, 1))
    k.box('stone', -1.5, 1.5, A1 - 1.7, A1, -0.4, 0.95, 0xb9b4ab)                      # the head of the cellar stair at its east end
    k.box('wall', -1.6, 1.6, A1 - 1.8, A1, 0.95, 1.04, ZINC)


# the churchyard before the west front: its rough wall along the street, the four pillars, the gates, the memorial, the thujas'
# places left to the game. (u, v, the ground there), measured on the map's own ground; what stops a car is src/world/rpl/centre.js's
YARD = [[(-25.27, 19.59, -0.28), (-22.26, 19.46, -0.30), (-19.26, 19.33, -0.37), (-16.26, 19.21, -0.41), (-12.95, 18.94, -0.41), (-9.64, 18.67, -0.49), (-6.33, 18.4, -0.55), (-3.03, 18.13, -0.53)],
        [(2.38, 17.86, -0.57), (5.86, 17.62, -0.52), (9.33, 17.37, -0.58), (12.8, 17.12, -0.72), (15.95, 16.5, -0.79), (19.09, 15.87, -0.82), (22.23, 15.25, -0.81), (25.37, 14.63, -0.91)]]
GATE = [(-2.32, 18.1, -0.53), (1.68, 17.9, -0.58)]
ENDS = [(-25.67, 19.63, -0.28), (25.87, 14.44, -0.91)]


def gate_post(k, u, v, y, h=3.35, w=0.46, cap=1.75):
    """A pillar of ashlar on a plinth: four small gables under a pointed zinc cap with its iron flower."""
    k.box('lime', u - w - 0.1, u + w + 0.1, v - w - 0.1, v + w + 0.1, y - 0.4, y + 0.5, LIME)
    q = [(u - w - 0.1, v + w + 0.1), (u + w + 0.1, v + w + 0.1), (u + w + 0.1, v - w - 0.1), (u - w - 0.1, v - w - 0.1)]
    mould(k, q, [(0, y + 0.42), (0.03, y + 0.5), (-0.1, y + 0.62)], trim_col(LIME), True)
    c = [(u - w, v + w), (u + w, v + w), (u + w, v - w), (u - w, v - w)]
    E, top = w + 0.13, y + h
    e = [(u - E, v + E), (u + E, v + E), (u + E, v - E), (u - E, v - E)]
    tip = (u, v, top + 0.62 + cap)
    for i in range(4):
        f, g = Face(c[i], c[(i + 1) % 4]), Face(e[i], e[(i + 1) % 4])
        peak = lambda s: top + 0.62 * (1 - abs(s - w) / w)
        for a, b in ((0, w), (w, 2 * w)): masonry(k, f, a, b, y + 0.5, top + 0.62, 0, LIME, seed=('kgp', u, i), other=0xc9bda6, w=0.6, h=0.32, lo=peak)
        m = g.at(E, 0, top + 0.68); a, b = g.at(0, 0, top - 0.06), g.at(2 * E, 0, top - 0.06)
        o = (f.n[0], f.n[1], 0.7)
        quad(k, 'wall', [a, m, tip], shade(ZINC, 1.02), (o[0] - f.t[0] * 0.6, o[1] - f.t[1] * 0.6, 0.5)); quad(k, 'wall', [m, b, tip], shade(ZINC, 0.96), (o[0] + f.t[0] * 0.6, o[1] + f.t[1] * 0.6, 0.5))
        for p, r in ((a, m), (m, b)): quad(k, 'wall', [(p[0], p[1], p[2] - 0.07), (r[0], r[1], r[2] - 0.07), r, p], shade(ZINC, 0.8), (*f.n, 0))
        for p, r in ((a, m), (m, b)):
            i0, i1 = (p[0] - f.n[0] * 0.2, p[1] - f.n[1] * 0.2, p[2] - 0.07), (r[0] - f.n[0] * 0.2, r[1] - f.n[1] * 0.2, r[2] - 0.07)
            quad(k, 'wall', [(p[0], p[1], p[2] - 0.07), (r[0], r[1], r[2] - 0.07), i1, i0], shade(ZINC, 0.55), (0, 0, -1))
    T_ = tip[2]
    pipe(k, [(u, v, T_ - 0.1), (u, v, T_ + 0.6)], 0.022, 5, IRON, 'wall')
    for d in range(4):
        q_ = math.pi / 2 * d + 0.4
        pipe(k, [(u, v, T_ + 0.3), (u + 0.13 * math.cos(q_), v + 0.13 * math.sin(q_), T_ + 0.36), (u + 0.15 * math.cos(q_), v + 0.15 * math.sin(q_), T_ + 0.48)], 0.016, 4, IRON, 'wall')
    turned(k, [(0.0001, T_ + 0.0), (0.06, T_ + 0.05), (0.0001, T_ + 0.12)], 6, IRON, u, v, to='wall')


def rough_wall(k, line, seed, h=1.18, t=0.3, col=0xb9b0a0):
    """A dry wall of thin limestone: uneven courses of stones that stand out more and less, dark between them, rough slabs on
    top. Its yard side is the same in longer stones."""
    L = [0.0]
    for p, q in zip(line, line[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    def P(s, d, y):
        i = next((i for i in range(1, len(line) - 1) if L[i] >= s), len(line) - 1); f = (s - L[i - 1]) / (L[i] - L[i - 1]); p, q = line[i - 1], line[i]
        l = L[i] - L[i - 1]; o = (-(q[1] - p[1]) / l, (q[0] - p[0]) / l)
        return (p[0] + (q[0] - p[0]) * f + o[0] * d, p[1] + (q[1] - p[1]) * f + o[1] * d, p[2] + (q[2] - p[2]) * f + y)
    end, out = L[-1], lambda s, w: tuple(a - b for a, b in zip(P(s, w, 0)[:2], P(s, 0, 0)[:2])) + (0.0,)
    for side in (1, -1):
        n = round(end / 2.5)
        for i in range(n): a, b = end * i / n, end * (i + 1) / n; quad(k, 'stone', [P(a, side * (t - 0.03), -0.35), P(b, side * (t - 0.03), -0.35), P(b, side * (t - 0.03), h), P(a, side * (t - 0.03), h)], 0x6f685c, out((a + b) / 2, side))
        y, j = -0.3, 0
        while y < h - 0.02:
            z = min(h, y + (0.3 if not j else 0.09 + 0.15 * rnd(seed, side, j))); z = h if h - z < 0.07 else z; s, i = 0.0, 0
            while s < end - 0.01:
                e = min(end, s + (0.26 + 0.75 * rnd(seed, side, j, i)) * (1 if side > 0 else 1.7)); d = t + 0.03 * rnd(seed, side, j, i, 1) - 0.02 * (y / h)
                c = shade(mix(col, 0x8d8679, 0.8 * rnd(seed, side, j, i, 2) ** 2), 0.84 + 0.3 * rnd(seed, side, j, i, 3))
                g = 0.012; r = [g * rnd(seed, side, j, i, m) * 1.6 for m in (4, 5, 6, 7)]
                quad(k, 'stone', [P(s + g, side * d, y + r[0]), P(e, side * d, y + r[1]), P(e, side * (d - 0.012), z - g - r[2]), P(s + g, side * (d - 0.012), z - g - r[3])], c, out((s + e) / 2, side))
                s, i = e, i + 1
            y, j = z, j + 1
    s, i = 0.0, 0
    while s < end - 0.01:
        e = min(end, s + 0.5 + 0.8 * rnd(seed, 'top', i)); w = t + 0.05 + 0.05 * rnd(seed, 'top', i, 1); y = h + 0.06 + 0.05 * rnd(seed, 'top', i, 2); c = shade(0xc3baaa, 0.86 + 0.24 * rnd(seed, 'top', i, 3))
        quad(k, 'stone', [P(s, -w, y), P(e, -w, y), P(e, w, y + 0.01), P(s, w, y + 0.01)], c, (0, 0, 1))
        for side in (1, -1): quad(k, 'stone', [P(s, side * w, h - 0.01), P(e, side * w, h - 0.01), P(e, side * w, y + 0.01), P(s, side * w, y + 0.01)], shade(c, 0.86), out((s + e) / 2, side))
        s, i = e, i + 1


def kr_yard(k, w):
    side = YARD[w]; m = side[len(side) // 2]
    k.at, k.low, k.floor = (m[0], 0.5, m[1]), -99.0, [[(p[0], p[1] - 9, p[2]), (q[0], q[1] - 9, q[2]), (q[0], q[1] + 9, q[2]), (p[0], p[1] + 9, p[2])] for p, q in zip(side, side[1:])]
    rough_wall(k, side, ('ky', w))
    gate_post(k, *GATE[w]); gate_post(k, *ENDS[w], 2.1, 0.4, 1.0)
    # its leaf of the iron gate, open to the yard
    u, v, y = GATE[w]; e = 1 if w == 0 else -1
    P = lambda s, h: (u + e * (0.5 + 0.35 * s), v - 0.35 - s * 0.93, y + h)
    N = 11
    for i in range(N + 1):
        s = 1.75 * i / N; tall = 1.62 + 0.22 * math.sin(math.pi * i / N * 0.5) if i % 2 == 0 else 1.5
        pipe(k, [P(s, 0.12), P(s, tall)], 0.012 if 0 < i < N else 0.022, 4, IRON, 'wall')
        if i % 2 == 0: turned(k, [(0.03, P(s, tall)[2]), (0.0001, P(s, tall)[2] + 0.13)], 4, IRON, P(s, 0)[0], P(s, 0)[1], to='wall')
    for h in (0.16, 0.55, 1.36, 1.5): pipe(k, [P(0, h), P(1.75, h)], 0.015, 4, IRON, 'wall')
    for i in range(7): s = 1.75 * (i + 0.5) / 7; pipe(k, [(P(s, 0)[0], P(s, 0)[1], y + 1.43 + 0.055 * math.sin(a)) if j % 4 in (0, 2) else P(s + 0.055 * math.cos(a), 1.43) for j, a in enumerate(math.pi / 2 * i_ for i_ in range(5))], 0.008, 3, IRON, 'wall')


def kr_monument(k):
    """The War of Independence memorial: a tapering pale stone on three steps, its tablet and cross."""
    u, v, y = 24.28, 6.2, -0.57
    k.at, k.low, k.floor = (u, 1.5, v), -99.0, [[(u - 9, v - 9, y), (u + 9, v - 9, y), (u + 9, v + 9, y), (u - 9, v + 9, y)]]
    c = 0xd3cfc4
    for i, (r, h) in enumerate(((1.7, 0.18), (1.35, 0.38), (1.0, 0.58))): k.box('stone', u - r, u + r, v - r, v + r, y - 0.3 if not i else y + 0.18 + 0.2 * (i - 1), y + h, shade(0xb9b4a8, 0.96 + 0.04 * i))
    k.box('wall', u - 0.7, u + 0.7, v - 0.55, v + 0.55, y + 0.58, y + 1.35, c)
    q = [(u - 0.7, v + 0.55), (u + 0.7, v + 0.55), (u + 0.7, v - 0.55), (u - 0.7, v - 0.55)]
    mould(k, q, [(0, y + 1.3), (0.08, y + 1.36), (0.08, y + 1.46), (-0.1, y + 1.56)], c, True)
    A = [(0.56, 0.42, y + 1.5), (0.42, 0.32, y + 3.7)]
    for sx, sz, n in ((0, 1, 0), (1, 0, 1), (0, -1, 2), (-1, 0, 3)):
        def P(t, i):
            a, b, h = A[i]
            return (u + t * a * (1 if sz > 0 else -1), v + sz * b, h) if sz else (u + sx * a, v - t * b * sx, h)
        quad(k, 'wall', [P(-1, 0), P(1, 0), P(1, 1), P(-1, 1)], shade(c, 1.0 - 0.02 * n), (sx, sz, 0.05)); a, b, h = A[1]
        T0 = (u, v, h + 0.36); quad(k, 'wall', [P(-1, 1), P(1, 1), T0], shade(c, 1.03), (sx, sz, 1))
    k.box('wall', u - 0.34, u + 0.34, v + 0.47, v + 0.52, y + 1.75, y + 2.55, 0x57544f)
    for a, b, h0, h1 in ((-0.04, 0.04, 2.7, 3.3), (-0.17, 0.17, 3.02, 3.1)): k.box('wall', u + a, u + b, v + 0.36, v + 0.45, y + h0, y + h1, 0x6a665e)


KIRIK = [('front', ['front'], kr_front, PIECES),
         ('north', ['north'], lambda k: kr_tower(k, -1), PIECES), ('south', ['south'], lambda k: kr_tower(k, 1), PIECES),
         ('spiren', ['spiren'], lambda k: kr_spire(k, -1), PIECES), ('spires', ['spires'], lambda k: kr_spire(k, 1), PIECES),
         ('nave', ['nave'], lambda k: kr_nave(k, BAYS[:2], False), PIECES), ('navee', ['navee'], lambda k: kr_nave(k, BAYS[2:], True), PIECES),
         ('choir', ['choir'], kr_choir, PIECES),
         ('yardn', ['yardn'], lambda k: kr_yard(k, 0), PIECES), ('yards', ['yards'], lambda k: kr_yard(k, 1), PIECES), ('monument', ['monument'], kr_monument, PIECES)]

FILES = {'kirik': KIRIK}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
