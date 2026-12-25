"""The Town Hall Square itself, for the recipe `ratslaukums`: its setts and the pale rows through them, Roland on his stone among four lamps, the line of the meridian, the plate where the first
decorated Christmas tree stood (1510) and the tree of iron and twigs beside it, the white boxes of trees north of the museum; and the Riflemen's square with its red fields of setts.
"""
import math
import random

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon

import figurines as fg
import okupacija as ok
from flatwork import geoms, join, rect, tris
from hel import Turn, dim, mixed
from squarekit import GREENS, bench, bollard, bowl, crook, drape, gy, ironpost, lantern, planter

GREY, PALE, REDP, KERB, SLAB = 0x877f79, 0xb4ada2, 0xa0716a, 0xb58a80, 0xb2aba1; ROSE, ROSED = 0xc39a8c, 0xb0887c; RO = (485.8, 453.7); RI = (434.0, 529.3)
lane = LineString([(385, 539), (390, 534), (413, 512), (450, 476), (450, 470), (447, 467), (430, 452)]).buffer(4.2, join_style='mitre')
SQ = [(462.9, 446.9), (483.2, 416.4), (492.6, 417.0), (513.0, 443.3), (516.6, 449.4), (519.0, 452.4), (531.0, 469.9), (521.6, 480.6), (519.3, 487), (516.4, 477.6), (512.0, 467.3), (498.3, 473.4), (483.2, 482.3), (485.9, 489.6), (494.2, 511.6), (488.7, 511.4), (470.4, 482.0), (459.0, 468.0), (456.2, 465.4)]
face = lambda k, part, P, col, out=(0, 0, 1): k.face(part, P, col, out)


def square(S, k, f):
    uv = S.uv; ring = Polygon(SQ).buffer(0); x, z = RO; Q = lambda a, r=0.0: [(x + a * c, z + a * s) for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))]
    t = math.tan(math.pi / 8) * 4.7; octo = Polygon([(x + a, z + b) for a, b in ((4.7, -t), (4.7, t), (t, 4.7), (-t, 4.7), (-4.7, t), (-4.7, -t), (-t, -4.7), (t, -4.7))])
    lines = join(*[LineString([(x - 70 * e, z + o - 70), (x + 70 * e, z + o + 70)]).buffer(0.24, cap_style='flat') for e in (1, -1) for o in (-6.95, 6.95, -20.85, 20.85, 34.75)]); apron = LineString([(461.5, 446.8), (496.5, 394.6)]).buffer(2.4, single_sided=False, cap_style='flat').intersection(ring)
    inner = Polygon(Q(6.71)); reds = inner.difference(octo); mer = rect(474.82, 456, 475.18, 489.5).intersection(ring); lines = lines.intersection(ring).difference(join(inner, apron, mer)); drape(S, k, apron, SLAB, 'slabs', 2.4, 0.035, 0, (0, 0), None, 0.05, 2); drape(S, k, reds, REDP, 'setts', 2.4, 0.035, 45, RO, None, 0.05, 3)
    drape(S, k, lines, PALE, 'pavers', 2.4, 0.035, 45, RO, None, 0.08, 4); drape(S, k, ring.difference(join(inner, apron, lines, mer)), GREY, 'setts', 2.4, 0.035, 0, (0, 0), None, 0.05, 5)

    # ---- the meridian: a dark band between two of brass, exactly north and south; the plate of the first tree
    for a, b, c, m in ((474.82, 474.9, 0xc9a562, 'metal'), (474.9, 475.1, 0x5d5660, 'concrete'), (475.1, 475.18, 0xc9a562, 'metal')): drape(S, k, rect(a, 456, b, 489.5).intersection(ring), c, m, 2.4, 0.035, tone=0)      # (laid into the setts, not over them: two sheets a finger apart blink from afar)
    c = (479.5, 466.0); y = gy(*c); u, v = uv(c); k.lathe('stone', u, v, [(0.62, y), (0.62, y + 0.05), (0.0, y + 0.055)], 0x3e3b44, 8); f.lathe('metal', u, v, [(0.66, y), (0.66, y + 0.058), (0.61, y + 0.06)], 0xd8b264, 8); f.lathe('metal', u, v, [(0.17, y + 0.055), (0.17, y + 0.066), (0, y + 0.068)], 0xd8b264, 8)
    for i in range(8): a = math.pi / 8 * (2 * i); f.bar('metal', (u + 0.24 * math.cos(a), v + 0.24 * math.sin(a), y + 0.06), (u + 0.54 * math.cos(a), v + 0.54 * math.sin(a), y + 0.06), 0.035, 0.012, 0xc9a458)

    # ---- the tree itself, of twisted twigs on black iron feet
    x1, z1 = 478.6, 474.6; y = gy(x1, z1); u, v = uv((x1, z1)); R = random.Random(9); k.lathe('straw', u, v, [(0.78, y + 0.62), (0.52, y + 1.55), (0.26, y + 2.5), (0.04, y + 3.35), (0.0, y + 3.4)], 0x8d6a4c, 9, False)
    for i in range(16):
        q0, r0 = y + 0.6 + 0.17 * i, 0.82 - 0.047 * i; a = R.random() * 6.28; f.tube('wood', [(u + r0 * (1 + 0.1 * math.sin(5 * b + i)) * math.cos(a + b), v + r0 * (1 + 0.1 * math.sin(5 * b + i)) * math.sin(a + b), q0 + 0.1 * math.sin(3 * b + i) + 0.04 * b) for b in [j * 6.283 / 9 for j in range(10)]], 0.028, mixed(0x7d5a42, 0xb08a5c, R.random()), 3)
    for i in range(34): j = R.random(); a = R.random() * 6.28; r0 = 0.86 - 0.8 * j; p = (u + r0 * math.cos(a), v + r0 * math.sin(a), y + 0.65 + 2.6 * j); f.lathe('metal', p[0], p[1], [(0, p[2] - 0.06), (0.055, p[2]), (0, p[2] + 0.06)], R.choice((0xe2b64e, 0xc9493c, 0xe2b64e, 0xd8d3cb)), 5)
    k.lathe('metal', u, v, [(0.0, y + 3.38), (0.1, y + 3.5), (0.0, y + 3.66)], 0xeac05a, 5)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; c, s = math.cos(a), math.sin(a); f.tube('paint', [(u + c * 0.1, v + s * 0.1, y + 0.62), (u + c * 0.55, v + s * 0.55, y + 0.6), (u + c * 0.98, v + s * 0.98, y + 0.34), (u + c * 1.12, v + s * 1.12, y + 0.08), (u + c * 1.0, v + s * 1.0, y + 0.02), (u + c * 0.9, v + s * 0.9, y + 0.14)], 0.032, 0x2c2d33, 4); f.tube('paint', [(u + c * 0.75, v + s * 0.75, y + 0.5), (u + math.cos(a + 1.571) * 0.75, v + math.sin(a + 1.571) * 0.75, y + 0.5)], 0.022, 0x2c2d33, 4)
    S.post(x1, z1, 0.95, y + 3.4)

    # ---- Roland
    Y = 6.13; C = list(octo.exterior.coords)[:-1]; drape(S, k, octo.buffer(-0.28, join_style='mitre'), 0xa89f96, 'cobbles', 2.4, 0, 22.5, RO, Y, 0.06, 6); S.slab(C[::-1], Y)
    I = list(octo.buffer(-0.28, join_style='mitre').exterior.coords)[:-1]
    for a, b in zip(C, C[1:] + C[:1]):
        p, q = min(I, key=lambda e: math.dist(e, a)), min(I, key=lambda e: math.dist(e, b)); o = ((a[0] + b[0]) / 2 - x, (a[1] + b[1]) / 2 - z)
        for t0, t1 in ((0, 0.5), (0.5, 1)):
            L = lambda A, B, t: uv((A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)); c = dim(KERB, 0.97 + 0.06 * (t0 > 0)); face(k, 'stone', [(*L(p, q, t0), Y), (*L(p, q, t1), Y), (*L(a, b, t1), Y), (*L(a, b, t0), Y)], c); face(k, 'stone', [(*L(a, b, t0), 5.75), (*L(a, b, t1), 5.75), (*L(a, b, t1), Y), (*L(a, b, t0), Y)], dim(c, 0.9), (*o, 0))
    T = Turn(k, uv(RO), 0.0, f); box = lambda h, y0, y1, col, part='stone', t=T: t.box(part, -h, h, -h, h, y0, y1, col, 'b'); RED, SAGE, RUST, BONE = 0xa0655a, 0x99a29b, 0xa98472, 0xe9dfcf; q = T.small()
    box(1.32, 6.1, 6.55, RED); box(0.98, 6.55, 6.8, dim(RED, 1.06)); box(0.86, 6.8, 7.06, dim(RED, 1.1)); box(0.68, 7.06, 7.2, dim(SAGE, 0.92)); box(0.6, 7.2, 8.34, SAGE); box(0.68, 8.34, 8.46, dim(SAGE, 0.95))
    T.mould([(e * 0.68, g * 0.68) for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::-1], [(0, 8.46), (0.05, 8.46), (0.1, 8.52), (0.17, 8.55), (0.2, 8.6), (0.2, 8.66), (0.05, 8.72), (-0.05, 8.82)], RUST, True, 'stone'); face(k, 'stone', [(*T.P(e * 0.63, g * 0.63), 8.82) for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1))], RUST)
    box(0.52, 8.8, 9.02, dim(BONE, 0.9)); box(0.46, 9.02, 9.32, BONE, 'plaster'); box(0.56, 9.32, 9.42, RUST); box(0.44, 9.42, 9.54, BONE, 'plaster')
    for e in (-1, 1):
        for g in (-1, 1): p = T.P(e * 0.58, g * 0.58); k.lathe('stone', *p, [(0.12, 7.2), (0.12, 7.28), (0.075, 7.32), (0.075, 8.12)], 0xb5796a, 7, False); f.lathe('plaster', *p, [(0.13, 7.2), (0.13, 7.27), (0.09, 7.33)], 0xf0e8da, 8); k.lathe('plaster', *p, [(0.08, 8.12), (0.13, 8.3), (0.14, 8.34)], 0xf0e8da, 7, False)
    f.face('paint', [(*T.P(-0.4, -0.605), 7.4), (*T.P(0.4, -0.605), 7.4), (*T.P(0.4, -0.605), 8.15), (*T.P(-0.4, -0.605), 8.15)], 0x8a948d, (0, -1, 0))
    for i in range(4): f.box('metal', *sorted((T.P(-0.28, 0)[0], T.P(0.28, 0)[0])), T.P(0, -0.625)[1], T.P(0, -0.6)[1], 8.0 - 0.13 * i, 8.045 - 0.13 * i, 0xdfbf76, 's')
    knight = fg.man('armour', (((-.33, .05, 1.2), (-.22, .24, 1.12)), ((.31, .1, 1.2), (.16, .27, 1.2))), ((-.11, .06), (.12, -.02)), 'curls', .06, .0, 1700, step=.02, broad=1.12, extra=lambda P: fg.melt(fg.melt(fg.capsule(P, (.16, .28, .98), (.16, .3, 1.32), .022, .022), fg.capsule(P, (.05, .29, 1.27), (.27, .29, 1.27), .02, .02), .01), fg.ball(P, (-.27, .3, .82), (.15, .035, .24)), .01))
    fold = lambda p: 0.9 + 0.12 * min(1, p / 1.4); fg.stand(k, 'plaster', knight, *uv(RO), 9.54, 2.42, (0, -1), BONE, lit=fold); at = lambda p: fg.at(*uv(RO), 9.54, 2.42, (0, -1), p); a, b = at((.16, .3, 1.3)), at((.16, .3, 2.0)); k.bar('plaster', a, b, 0.075, 0.03, dim(BONE, 0.97)); q_ = f; q_.face('plaster', [(b[0] - 0.037, b[1], b[2]), (b[0] + 0.037, b[1], b[2]), (b[0], b[1], b[2] + 0.12)], BONE, (0, -1, 0)); q_.face('plaster', [(b[0] - 0.037, b[1], b[2]), (b[0] + 0.037, b[1], b[2]), (b[0], b[1], b[2] + 0.12)], BONE, (0, 1, 0))
    B = [(x + e * 1.35, z + g * 1.35) for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; S.wall(*B, B[0], top=9.4)
    for i, (e, g) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): lantern(S, k, f, x + e * 2.75, z + g * 2.75, Y, seed=20 + i)
    for i in range(8): a = math.pi / 8 + i * math.pi / 4; bollard(S, k, x + 4.55 * math.cos(a), z + 4.55 * math.sin(a), Y, 0.17, 0.74, 0xd0aa9b)

    # ---- the pale floor north of the museum with its white boxes of trees, the row of iron posts, benches, lamps, bowls of flowers
    for i, (p, w, dd) in enumerate((((-3.4, 12.6), 1.7, 1.7), ((-3.5, 7.4), 1.7, 1.7), ((-3.6, 2.0), 2.6, 1.7), ((-7.9, 14.4), 1.7, 1.7), ((-8.2, 9.6), 2.6, 1.7), ((-8.2, 4.4), 1.7, 1.7), ((-8.0, -1.0), 1.7, 1.7), ((-3.5, -3.8), 1.7, 1.7), ((-3.4, -9.6), 2.6, 1.7), ((-7.6, -6.6), 1.7, 1.7), ((-7.2, -12.2), 1.7, 1.7), ((-12.4, 13.6), 1.7, 1.7))): p = ok.W(*p); planter(S, k, f, *p, gy(*p), ok.DEG, w, dd, 0.8, 50 + i, 'tree', (0x86a85a, 0x94b265, 0x7a9c54, 0x8ea65a) if i % 3 else (0x9ab86c, 0x8fae62, 0xa9b468))
    for i, w in enumerate((-18.5, -23.5, -28.5, -33.5, -38.5)): p = ok.W(-4.6, w); planter(S, k, f, *p, gy(*p), ok.DEG, 0.95, 0.95, 0.7, 80 + i, 'low', GREENS, 0x5d676b)
    a, b = (459.6, 468.6), (469.6, 479.8); n = 11
    for i in range(n + 1): p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); ironpost(S, k, *p, gy(*p))
    dg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for t in (0.3, 0.47, 0.76): p = (a[0] + (b[0] - a[0]) * t + 0.95, a[1] + (b[1] - a[1]) * t - 0.85); bench(S, k, f, *p, gy(*p) + 0.03, dg + 180, 1.9)
    p = (a[0] + (b[0] - a[0]) * 0.385 + 0.85, a[1] + (b[1] - a[1]) * 0.385 - 0.76); y = gy(*p); u, v = uv(p); k.lathe('paint', u, v, [(0.24, y), (0.26, y + 0.06), (0.25, y + 0.82), (0.29, y + 0.86), (0.29, y + 0.92), (0.2, y + 0.98), (0, y + 1.02)], 0x33353c, 10, False); S.post(*p, 0.27, y + 1.9)
    for i, p in enumerate(((501.6, 434.6), (507.6, 442.2), (514.2, 455.6), (519.4, 463.0))): bowl(S, k, f, *p, gy(*p), 1.05, 90 + i)
    for p, dg, m in (((481.2, 480.4), 200, 1), ((515.6, 463.6), 150, 1), ((464.4, 455.4), 20, 1), ((424.0, 509.5), 135, 2), ((436.4, 498.0), 135, 2), ((444.6, 489.6), 135, 2)): crook(S, k, f, *p, gy(*p), dg, 5.4 if m == 1 else 6.2, m)
    for dx, dz in ((0.0, 0.0), (6.0, -9.0), (12.0, -18.0)): p = (467.2 + dx, 444.6 + dz); lantern(S, k, f, *p, gy(*p), seed=30 + int(dx))


def riflemen(S, k, f, laid, turned):
    """The Riflemen's square: red fields of setts between bands of pale slabs, turned as the museum is; the three of red granite in their long coats on a field of cobbles."""
    into = lambda g: shapely.transform(g, lambda p: np.c_[(p[:, 0] - ok.O[0]) * ok.d[0] + (p[:, 1] - ok.O[1]) * ok.d[1], (p[:, 0] - ok.O[0]) * ok.n[0] + (p[:, 1] - ok.O[1]) * ok.n[1]])
    G = Polygon([(-17.5, 17.9), (-0.85, 19.6), (0.45, 15.5), (0.45, -0.2), (0.7, -14.5), (41.2, -14.5), (46.6, -13.5), (46.6, -2.2), (68.5, -2.2), (68.5, 0.9), (70.9, 0.9), (70.9, -3.0), (61.8, -6.8), (52.6, -45.6), (-17.5, -45.6)]).buffer(0)
    G = G.difference(into(lane)).difference(into(Polygon([(467.41, 554.28), (482.06, 543.97), (482.5, 544.56), (467.81, 554.88)])))
    G = max(geoms(G), key=lambda g: g.area)                                # (not what lies across the lane)
    reds = join(*[rect(7.2 + 8.95 * i, -16.8 - 8.9 * j - 7.4, 7.2 + 8.95 * i + 7.7, -16.8 - 8.9 * j) for i in range(5) for j in range(4)]); own = rect(16.15, -42.0, 23.85, -34.6); laid(G.difference(own), reds.difference(own)); drape(S, k, turned(own), 0xb09a8c, 'cobbles', 2.4, 0.035, ok.DEG, ok.O, None, 0.06, 8)
    for g in geoms(G): S.clear(*[ok.W(*p) for p in list(g.exterior.coords)[:-1]])
    S.clear(*SQ)

    # ---- the stone: three lobes back to back, in three courses, each a little narrower
    x, z = RI; uv = S.uv; y0 = 5.0; DIR = [(0.25, 1.0), (-0.99, -0.28), (0.74, -0.72)]; DIR = [(a / math.hypot(a, b), b / math.hypot(a, b)) for a, b in DIR]; R = random.Random(3)
    lobe = lambda s, h, w: join(*[Polygon([(x + a * s + (b * -g - a * 0.3 * abs(g)) * w, z + b * s + (a * g - b * 0.3 * abs(g)) * w) for g in (-1.0, -0.42, 0.42, 1.0)] + [(x - a * 0.9, z - b * 0.9)]) for a, b in DIR]).buffer(0.02)
    for i, (y, y1, s, w) in enumerate(((y0, 6.25, 2.32, 1.28), (6.25, 7.45, 2.24, 1.24), (7.45, 8.65, 2.16, 1.2))):
        P = max(geoms(lobe(s, 0, w)), key=lambda g: g.area); P = shapely.geometry.polygon.orient(P); c = list(P.simplify(0.03).exterior.coords)[:-1]
        for a, b in zip(c, c[1:] + c[:1]):
            L = math.dist(a, b); m = max(1, round(L / 1.5)); o = (b[1] - a[1], a[0] - b[0])
            for j in range(m): e0, e1 = ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (j / m, (j + 1) / m)); q = dim(ROSED, 0.95 + 0.09 * R.random()); face(k, 'stone', [(*uv(e0), y + 0.02), (*uv(e1), y + 0.02), (*uv(e1), y1), (*uv(e0), y1)], q, (*o, 0))
        for t in tris(P): face(k, 'stone', [(*uv(p), y1) for p in t], ROSE)
    S.wall(*[p for p in (lambda c: c + c[:1])(list(shapely.geometry.polygon.orient(P.convex_hull.buffer(0.1, join_style='mitre').simplify(0.05), 1).exterior.coords)[:-1])], top=8.6); S.post(x, z, 1.7, 10.0)      # (three points: a car's two corners would pass a point either side)

    def three(P):
        f = None
        for i, (a, b) in enumerate(DIR):                                  # (its own frame: x to the right, y ahead of a trio that looks to +z: u = -x, v = y)
            ax, ay = -a, b; X = np.empty_like(P); px, py = P[..., 0] - ax * 0.21, P[..., 1] - ay * 0.21; X[..., 0] = px * ay - py * ax; X[..., 1] = px * ax + py * ay; X[..., 2] = P[..., 2]
            t = np.clip((1.42 - X[..., 2]) / 1.42, 0, 1); w, dp = 0.215 + 0.075 * t + 0.02 * np.abs(t - .3), 0.13 + 0.085 * t; g = np.maximum(np.maximum(np.abs(X[..., 0]) - w, np.abs(X[..., 1] - 0.0) - dp), np.maximum((np.abs(X[..., 0]) + np.abs(X[..., 1])) * 0.7071 - (w + dp) * 0.60, np.abs(X[..., 2] - 0.71) - 0.71))   # (a coat like a block of stone)
            g = np.maximum(g, -np.maximum(np.abs(X[..., 0] - .02 * (i - 1)) - .012 - .02 * t, np.abs(X[..., 1] - dp) - .025)); g = fg.melt(g, fg.ball(X, (0, 0, 1.36), (.255, .14, .12)), .04); g = fg.melt(g, fg.capsule(X, (0, .01, 1.4), (0, .02, 1.58), .085), .03); g = fg.melt(g, fg.ball(X, (0, .02, 1.47), (.13, .12, .05)), .02)
            A = ((((-.3, .0, 1.12), (-.1, .2, 1.04)), ((.3, .0, 1.12), (.06, .22, 1.1))), (((-.31, .03, 1.1), (-.26, .16, .9)), ((.31, .04, 1.12), (.12, .22, 1.18))), (((-.32, .0, 1.08), (-.3, .1, .84)), ((.32, .0, 1.08), (.29, .12, .84))))[i]
            for s, (e, h) in zip((-1, 1), A): g = fg.melt(g, fg.melt(fg.capsule(X, (s * .22, 0, 1.34), e, .085, .072), fg.capsule(X, e, h, .07, .055), .02), .02); g = fg.melt(g, fg.ball(X, h, (.055, .05, .06)), .015)
            g = fg.melt(g, fg.ball(X, (0, .025, 1.665), (.1, .115, .125)), .03); g = fg.melt(g, fg.ball(X, (0, .14, 1.65), (.024, .034, .04)), .012); g = np.minimum(g, fg.capsule(X, (-.05, .118, 1.7), (.05, .118, 1.7), .02, .02))
            if i == 0: g = np.minimum(g, fg.ball(X, (0, .0, 1.765), (.118, .13, .055))); g = np.minimum(g, fg.ball(X, (0, .12, 1.738), (.085, .065, .02)))
            if i == 1: g = fg.melt(g, fg.ball(X, (0, .09, 1.56), (.065, .06, .09)), .03); g = np.minimum(g, fg.ball(X, (0, -.005, 1.735), (.11, .125, .085)))
            if i == 2: g = fg.melt(g, fg.ball(X, (0, -.01, 1.72), (.1, .115, .1)), .02)
            f = g if f is None else fg.melt(f, g, .02)
        return f
    TRIO = fg.cast(three, ((-.72, -.72, -.02), (.72, .72, 1.9)), 2900, .024); fg.stand(k, 'stone', TRIO, *uv(RI), 8.64, 6.65, (0, 1), ROSE, crease=0.8, lit=lambda p: 0.93 + 0.1 * p / 1.8)
