"""The houses round Vabaduse väljak, Tallinn (Martin, 22 Dec 2026: "add some detail and blender wizardry to vabaduse väljak"):
the City Government with its fourteen tall strips of windows, the Art Hall with its great window and two bronze figures, the
grey house beside it, the limestone house up Harju and St John's church, whole. Windows, doors and cornices are read off street
photos (tools/tln/elevation.py) to about 10 cm; the church's shape and every roof off the laser scan.

    /tmp/bv/bin/python tools/tln/blender/vabafronts.py          (a Python 3.13 with bpy 5.3.1, shapely)

-> public/data/tln/bake/vabafronts.bin and its line in src/world/tln/remaster.json. The square itself is vabaduse.py's.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from fronts import Front, GLASS
from parts import Kit, dim, mixed
from place import Place

PL = Place('vabafronts', (-5750.0, 3300.0), 14.0)
WHITE, IRON = 0xf3efe6, 0x35363a
parts.hold(0.62)


def seams(k, p, col, wide=0.6):
    """A sheet metal roof's face with its standing seams: p its corners (x, z, y), the first two along the eaves."""
    q = [(*PL.uv(c), c[2]) for c in p]; ax, az = q[1][0] - q[0][0], q[1][1] - q[0][1]; l = math.hypot(ax, az); ax, az = ax / l, az / l
    A = [(c[0] - q[0][0]) * ax + (c[1] - q[0][1]) * az for c in q]; B = [math.hypot((c[0] - q[0][0]) * az - (c[1] - q[0][1]) * ax, c[2] - q[0][2]) for c in q]
    tint = lambda u, v, y: dim(col, 0.94 + 0.08 * math.sin(u * 0.37 + v * 0.61) + 0.05 * math.sin(u * 1.3 - v * 0.9))
    # (cut into bays of some 6 m, so its weathering shows)
    n = max(1, round(l / 6)) if len(q) == 4 else 1; mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
    for i in range(n):
        a, b = i / n, (i + 1) / n
        r = [mix(q[0], q[1], a), mix(q[0], q[1], b), mix(q[3], q[2], b), mix(q[3], q[2], a)] if len(q) == 4 else q
        AA = [(c[0] - q[0][0]) * ax + (c[1] - q[0][1]) * az for c in r]; BB = [math.hypot((c[0] - q[0][0]) * az - (c[1] - q[0][1]) * ax, c[2] - q[0][2]) for c in r]
        k.face('boards', r, tint, (0, 0, 1), uv=[(y, x * 0.14 / wide) for x, y in zip(AA, BB)])


def light(k, x, z, y, w, h, a, slope=0.0):
    """A skylight lying in a roof: its kerb and its glass."""
    u, v = PL.uv((x, z)); c, s = math.cos(a), math.sin(a)
    P = lambda i, j, t: (u + c * i - s * j, v + s * i + c * j, y + t - slope * j)
    for t, part, col, m in ((0.12, 'metal', 0x4a4d52, 0), (0.14, 'glass', 0x5d7186, 0.09)):
        k.face(part, [P(-w / 2 + m, -h / 2 + m, t), P(w / 2 - m, -h / 2 + m, t), P(w / 2 - m, h / 2 - m, t), P(-w / 2 + m, h / 2 - m, t)], col, (0, 0, 1))
    for (i0, j0), (i1, j1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        k.face('metal', [P(i0 * w / 2, j0 * h / 2, -0.05), P(i1 * w / 2, j1 * h / 2, -0.05), P(i1 * w / 2, j1 * h / 2, .12), P(i0 * w / 2, j0 * h / 2, .12)], 0x4a4d52, (c * (i0 + i1) - s * (j0 + j1), s * (i0 + i1) + c * (j0 + j1), 0))


# ------------------------------------------------------------------------------------------------ the City Government
CREAM, SLATE = 0xe6dfd0, 0x93988f


def strips(f, ss):
    """The tall strips of windows, one a bay from the first floor to an arch: glass and carved slate panels in turn."""
    N, E, W = f.dirs()
    for s in ss:
        o = f.cut(s, 1.6, 21.95, 41.45, 'round', .7, depth=.3, reveal=dim(CREAM, .93))
        part = lambda a, b, arc=None: dict(o, y0=a, y1=b, sp=o['sp'] if arc else b, arc=arc)
        f.casing(part(40.6, 41.45, o['arc']), .2, dim(CREAM, 1.04), .05)
        lo = part(21.95, 24.3); f.glaze(lo, .3, lit=f.rnd.random() < .3, curtain=False); f.bars(lo, .3, .22, 0x55565a, [], [], .06)
        for a, b in ((26.3, 27.95), (29.75, 31.3), (33.05, 34.65), (36.4, 38.05)):
            w = part(a, b); f.glaze(w, .3); f.bars(w, .3, .23, WHITE, [(s, .16)], [], .09)
        w = part(39.85, 41.45, o['arc']); f.glaze(w, .3, curtain=False); f.bars(w, .3, .23, WHITE, [(s, .14)], [], .09)
        for a, b in ((24.3, 26.3), (27.95, 29.75), (31.3, 33.05), (34.65, 36.4), (38.05, 39.85)):
            f.quad('stone', [(o['s0'], -.24, a), (o['s1'], -.24, a), (o['s1'], -.24, b), (o['s0'], -.24, b)], lambda u, v, y: dim(SLATE, .8 if y > b - .1 else 1), N)
            f.quad('stone', [(o['s0'], -.24, b), (o['s1'], -.24, b), (o['s1'], -.3, b), (o['s0'], -.3, b)], dim(SLATE, 1.3), (0, 0, 1))
            m = (a + b) / 2                                                    # (its carving: a frame, a boss and two leaves)
            f.box('stone', s - .62, s + .62, -.24, -.2, a + .22, b - .22, dim(SLATE, .92), ''); f.box('stone', s - .5, s + .5, -.2, -.185, a + .34, b - .34, dim(SLATE, .78), '')
            f.box('stone', s - .16, s + .16, -.2, -.13, m - .2, m + .2, dim(SLATE, 1.18), ''); [f.box('stone', s + q - .1, s + q + .1, -.2, -.15, m - .12, m + .12, dim(SLATE, 1.08), '') for q in (-.34, .34)]
        f.sill(s - .92, s + .92, 21.95, dim(CREAM, .96), .1, .12)
        r = .4; M = [(s + r * math.cos(math.pi * i / 6), 43.72 + r * math.sin(math.pi * i / 6)) for i in range(12)]      # (the round window under the eaves)
        for i in range(1, 11): f.quad('stone', [(M[0][0], .012, M[0][1]), (M[i][0], .012, M[i][1]), (M[i + 1][0], .012, M[i + 1][1])], 0x55585a, N)
        for i in range(12):
            (a, ya), (b, yb) = M[i], M[(i + 1) % 12]; g = 1.3; A, YA, B, YB = s + (a - s) * g, 43.72 + (ya - 43.72) * g, s + (b - s) * g, 43.72 + (yb - 43.72) * g
            f.quad('plaster', [(a, .05, ya), (b, .05, yb), (B, .05, YB), (A, .05, YA)], dim(CREAM, 1.05), N); f.quad('plaster', [(a, .012, ya), (b, .012, yb), (b, .05, yb), (a, .05, ya)], dim(CREAM, .8), ((s - a) * f.d[0], (s - a) * f.d[1], 43.72 - ya))


def city():
    k = Kit(PL.y0, 41); L = 41.74; S = [2.45 + 2.869 * i for i in range(14)]
    f = PL.front(k, (-5788.70, 3279.05), (-5747.05, 3276.35), 44.7, CREAM, seed=5, lit=.14); gy = f.yg
    w = PL.front(k, (-5790.65, 3253.2), (-5788.70, 3279.05), 44.7, CREAM, seed=6, lit=.14)
    # (the wall's northern foot, lower, belongs to the house behind)
    strips(f, S); strips(w, [w.L - 2.45 - 2.869 * i for i in range(8)])
    for g in (f, w):
        g.string(0, g.L, 43.02, dim(CREAM, 1.03), .2, .09); g.string(0, g.L, 21.35, dim(CREAM, 1.02), .22, .14); g.cornice(-.4 if g is f else 0, g.L, 44.28, dim(CREAM, 1.02), .46, .72)
        g.zone(g.y0, 20.2, 0x4b4744, 'stone')
    # shops and cafés under the canopy: big panes, slim dark posts, the doors
    for s, wd in ((3.9, 4.6), (9.7, 3.4), (17.2, 3.2), (21.4, 3.6), (25.6, 3.6), (29.8, 3.6), (34.0, 3.6), (38.2, 3.6)): f.shop(s, wd, gy(s) + .02, 20.05, 3, frame=IRON, riser=.35, trans=.8)
    f.door(12.9, 3.4, gy(12.9) + .06, 20.0, col=0x2f3236, leaves=4, kind='glass', light=.2); f.door(7.1, 1.3, gy(7.1) + .06, 19.6, col=0x2f3236, leaves=1, kind='glass')
    for s, wd in ((23.4, 3.8), (19.2, 3.2), (15.6, 2.6)): w.shop(s, wd, w.yg(s) + .02, 20.05, 3, frame=IRON, riser=.35)
    w.door(12.2, 2.4, w.yg(12.2) + .06, 20.4, col=0x3a2f2a, leaves=2, kind='glass', light=.25)
    f.sign(22.1, 21.02, 'WABADUS', .62, WHITE, .06, o=.45, space=1.05); f.sign(33.1, 21.02, 'VABANK', .66, WHITE, .06, o=.45, space=1.35)
    f.done(); w.done()
    # the canopy round the corner: a thin slab, its dark edge, lamps under it
    A = [(-5790.60, 3281.40), (-5746.90, 3278.45)]; d = f.d
    def slab(g, s0, s1, out):
        g.box('plaster', s0, s1, 0, out, 20.72, 20.95, 0xd9d6cf, ''); g.box('metal', s0 - .02, s1 + .02, out, out + .05, 20.36, 21.0, 0x8b9094, ''); g.box('plaster', s0, s1, 0, out, 20.34, 20.38, 0xbab5ac, 't')
        n = round((s1 - s0) / 2.87)
        for i in range(n): m = s0 + (s1 - s0) * (i + .5) / n; g.box('lamp', m - .16, m + .16, out * .55, out * .55 + .32, 20.31, 20.34, 0xffe3b4, 't', True)
        for i in range(n * 2): m = s0 + (s1 - s0) * (i + .5) / (n * 2); g.box('metal', m - .02, m + .02, out + .05, out + .065, 20.4, 20.96, 0x767b80, 'bt')
    slab(f, -2.05, L, 2.05); slab(w, 8.1, w.L, 1.85)
    # the red roof: a low hipped sheet over both wings, its skylights and the works on it
    RED = 0xb5534a; e = 0.55; Y = 44.86; up = 0.62
    out = [(-5790.65 - e, 3249.7), (-5788.70 - e, 3279.05 + e), (-5747.05 + e, 3276.35 + e), (-5747.95 + e, 3262.7), (-5775.7, 3264.55), (-5776.75, 3248.8)]
    r = 6.95; ins = [(-5783.9, 3256.6), (-5782.0, 3271.75), (-5754.0, 3269.85)]
    P = lambda c, y: (*c, y)
    for a, b, c, dd in ((out[0], out[1], ins[1], ins[0]), (out[1], out[2], ins[2], ins[1]), (out[3], out[4], ins[1], ins[2]), (out[4], out[5], ins[0], ins[1])): seams(k, [P(a, Y), P(b, Y), P(c, Y + up), P(dd, Y + up)], RED)
    seams(k, [P(out[2], Y), P(out[3], Y), P(ins[2], Y + up)], RED); seams(k, [P(out[5], Y), P(out[0], Y), P(ins[0], Y + up)], RED)
    for a, b in ((out[0], out[1]), (out[1], out[2]), (out[2], out[3])):
        n = 8; q = [(*PL.uv((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)), Y - .06) for i in range(n + 1)]
        k.tube('metal', q, .09, 0x9a4a42, 6)
        ix, iz = (b[1] - a[1]), -(b[0] - a[0]); l = math.hypot(ix, iz); ix, iz = ix / l, iz / l; ix, iz = (ix, iz) if (ix * (-5768 - a[0]) + iz * (3262 - a[1])) > 0 else (-ix, -iz)
        for h in (.14, .3): k.tube('metal', [(u + ix * .9, v + iz * .9, y + .12 + h) for u, v, y in q], .022, 0x8a4039, 4)       # (the rail that holds the snow)
    a = math.atan2(-2.7, 41.65)
    for i in range(12): light(k, -5785.2 + 3.3 * i, 3275.6 - .214 * i, Y + .3, .8, 1.15, a, .09)
    for i in range(6): light(k, -5786.9 + .15 * i, 3254.5 + 3.1 * i, Y + .3, .8, 1.15, a + math.pi / 2, .09)
    for x, z, wx, wz, h, c in ((-5779.4, 3269.0, 1.1, 2.4, 1.0, 0xd8d5cf), (-5776.2, 3268.4, 1.6, .7, 1.3, 0x9aa0a4), (-5768.0, 3268.6, .5, 2.0, .8, RED), (-5761.0, 3268.2, .5, 2.0, .8, RED), (-5781.4, 3261.0, 1.2, .6, 1.0, RED), (-5772.5, 3271.8, .4, .4, .7, 0xaeb4b8), (-5757.0, 3271.0, .4, .4, .7, 0xaeb4b8)):
        u, v = PL.uv((x, z)); k.box('plaster', u - wx / 2, u + wx / 2, v - wz / 2, v + wz / 2, Y + .1, Y + .5 + h, c, 'b'); k.box('plaster', u - wx / 2 - .06, u + wx / 2 + .06, v - wz / 2 - .06, v + wz / 2 + .06, Y + .5 + h, Y + .58 + h, dim(c, .8), 'b')
    for x, z, h in ((-5786.6, 3272.0, 2.4), (-5779.0, 3267.2, 3.4), (-5766.0, 3270.4, 2.2)): u, v = PL.uv((x, z)); k.tube('metal', [(u, v, Y + .3), (u, v, Y + .3 + h)], .035, 0xb9bdc0, 5)
    PL.house(1731, -5769, 3264, CREAM, roof=True); PL.house(2044, -5769, 3270, CREAM, hide=True)
    k.shade(1.5, 32, .74)
    return k


# ------------------------------------------------------------------------------------------------ the Art Hall and the grey house
def bronze(f, s, y0, lean):
    """A bronze figure in its niche: a cloaked body on its block, head and arms (Freedom's two neighbours by the great window)."""
    k = f.k; o = f.cut(s, .95, y0, y0 + 3.0, depth=.42, reveal=0x3d3835); f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], .42, 0x35302e, 'stone')
    f.box('stone', s - .55, s + .55, -.4, .34, y0 - .34, y0 + .02, 0x3b3633, ''); u, v = f.P(s, .02, 0)[:2]; C = 0x857a6d
    prof = [(.0, 0), (.27, .0), (.25, .5), (.2, .95), (.19, 1.2), (.24, 1.5), (.25, 1.72), (.13, 1.9), (.09, 1.98), (.12, 2.08), (.135, 2.2), (.11, 2.32), (.0, 2.38)]
    k.lathe('stone', u, v, [(r, y0 + .02 + h) for r, h in prof], C, 9)
    for sg in (-1, 1):
        a, b, c = f.P(s + sg * .22, .04, y0 + 1.68), f.P(s + sg * (.36 if sg == lean else .3), .12, y0 + 1.25), f.P(s + sg * (.1 if sg == lean else .3), .26, y0 + (1.45 if sg == lean else .85)); k.tube('stone', [a, b, c], .065, C, 6)
    k.tube('stone', [f.P(s + lean * .34, .16, y0 + .05), f.P(s + lean * .3, .2, y0 + 2.2)], .03, dim(C, 1.2), 5)


def art():
    k = Kit(PL.y0, 43); PINK, FR = 0xc49a8c, 0x7c8084
    f = PL.front(k, (-5747.05, 3276.35), (-5725.80, 3275.05), 39.7, PINK, seed=7, lit=.1); gy = f.yg; q = dict(frame=WHITE, sill=dim(PINK, .9), depth=.2, mull=.07)
    for y0, y1 in ((35.8, 37.05), (32.4, 33.4), (29.0, 30.0), (25.75, 26.75)):
        for s in (2.1, 19.2): f.win(s, 1.45, y0, y1, panes=(2, 1), **q)
    for i in range(6): f.win(6.05 + 2.0 * i, 1.3, 35.85, 37.35, panes=(2, 1), **q)
    bronze(f, 2.45, 21.5, 1); bronze(f, 19.15, 21.5, -1)
    # the great window: a stone grey frame standing out, three bays of steel and glass, eight panes high
    s0, s1, y0, y1 = 4.85, 17.65, 21.05, 34.5; f.box('stone', s0, s0 + .42, 0, .42, y0, y1, FR, ''); f.box('stone', s1 - .42, s1, 0, .42, y0, y1, FR, ''); f.box('stone', s0 - .1, s1 + .1, 0, .55, y1 - .42, y1 + .06, FR, ''); f.box('stone', s0, s1, 0, .5, y0 - .1, y0 + .32, FR, '')
    bays = [(s0 + .42, s0 + 4.25), (s0 + 4.58, s0 + 8.2), (s0 + 8.53, s1 - .42)]
    for a in (s0 + 4.25, s0 + 8.2): f.box('stone', a, a + .33, 0, .4, y0 + .3, y1 - .4, FR, 'tb')
    for a, b in bays:
        o = f.cut((a + b) / 2, b - a, y0 + .32, y1 - .42, depth=.24, reveal=0x55585c); h = (o['y1'] - o['y0']) / 8
        for j in range(8):
            c = f.rnd.choice(GLASS); c = dim(c, .75 if j % 2 else 1.15)
            for t0, t1 in ((0, .24), (.24, .76), (.76, 1)):
                lit = (j in (0, 1) and f.rnd.random() < .7) or f.rnd.random() < .08; f.pane(o, a + (b - a) * t0, a + (b - a) * t1, o['y0'] + h * j, o['y0'] + h * (j + 1), .24, dim(0xffd9a6, .7 + .25 * f.rnd.random()) if lit else dim(c, .9 + .25 * f.rnd.random()), 'lamp' if lit else 'glass', lit)
        f.bars(o, .24, .1, 0xb9bdbf, [(a + (b - a) * t, .07) for t in (.24, .76)], [(o['y0'] + h * j, .07 if j % 2 else .1) for j in range(1, 8)], .08)
    # the ground floor: pink piers, the hall's shop windows with their posters, two small canopies, its name
    f.zone(f.y0, 20.35, 0x8f817a, 'stone'); f.string(0, f.L, 20.45, dim(PINK, .92), .2, .16)
    for i, (s, wd) in enumerate(((2.35, 3.4), (6.55, 3.1), (10.6, 3.4), (14.8, 3.4), (19.0, 2.8))):
        if i == 2: f.door(s, 2.6, gy(s) + .06, 20.0, col=0x4a3a35, leaves=2, kind='glass', light=.2); continue
        o = f.shop(s, wd, gy(s) + .02, 20.05, 2, frame=IRON, riser=.4, trans=None)
        c = (0x5f86ad, 0xb56a66, 0, 0xc7a35c, 0x8d7aa3)[i]; f.pane(o, s - wd * .4, s + wd * .05, o['y0'] + .3, o['y1'] - .35, .17, c, 'plaster'); f.pane(o, s - wd * .33, s - wd * .08, o['y0'] + .55, o['y1'] - 1.1, .165, dim(c, 1.35), 'plaster')
    for s in (4.75, 8.6, 12.6, 16.75): f.pilaster(s - .22, s + .22, gy(s) - .1, 20.35, 0xb9857d, .16)
    for a, b in ((.1, 4.4), (17.2, 21.1)): f.quad('metal', [(a, 0, 20.6), (b, 0, 20.6), (b, 1.5, 20.15), (a, 1.5, 20.15)], 0x9fb0b4, (0, 0, 1)); f.box('metal', a, b, 1.46, 1.52, 20.02, 20.17, 0x5b6064, ''); f.quad('metal', [(a, 0, 20.5), (b, 0, 20.5), (b, 1.46, 20.08), (a, 1.46, 20.08)], 0x7a8286, (0, 0, -1))
    f.sign(10.9, 20.66, 'TALLINNA KUNSTIHOONE', .3, 0xd9d3c9, .05, space=1.45)
    f.cornice(0, f.L, 39.3, dim(PINK, .85), .34, .42); f.pipe(.35, gy(.3) + .1, 39.5, 0x6a7a74); f.pipe(f.L - .2, gy(21) + .1, 39.5, 0x6a7a74); f.plinth(.35, 0x77706b); f.done()
    PL.roof(k, 1700, -5737, 3256, 0x4f8573, part='pantiles', over=.45, ridge=None, gut=0x4f7a6c, lift=.06)
    k.shade(1.5, 32, .76)
    return k


def grey():
    k = Kit(PL.y0, 47); G, ST = 0xbdb8ad, 0xa39c90
    f = PL.front(k, (-5725.80, 3275.05), (-5688.25, 3272.70), 39.7, G, seed=9, lit=.13); gy = f.yg; S = [2.4 + 2.99 * i for i in range(12)]
    q = dict(frame=WHITE, sill=ST, depth=.18, mull=.12, case=.17, cc=ST, cp=.05)
    f.zone(36.35, 39.0, dim(ST, .9), 'stone')
    for i, s in enumerate(S):
        f.win(s, 1.3, 36.95, 38.4, panes=(2, 1), frame=WHITE, sill=None, depth=.16, mull=.12, case=.2, cc=0xe4dfd4, cp=.09)
        for y0, y1 in ((33.0, 35.0), (29.5, 31.35), (26.1, 27.85)): f.win(s, 1.3, y0, y1, panes=(2, 1), **q)
        if i not in (5, 6):
            f.win(s, 1.62, 22.2, 24.5, panes=(1, 3), trans=.38, frame=WHITE, sill=ST, depth=.2, case=.24, cc=ST, cp=.08, hood='flat', hc=ST)
            f.box('stone', s - .3, s + .3, 0, .16, 24.72, 25.12, dim(ST, 1.1), ''); f.box('stone', s - .13, s + .13, 0, .2, 25.12, 25.4, dim(ST, 1.15), '')
        if i % 3 == 2:                                                          # (carved panels between the floors, small bosses on the rest)
            for y in (28.15, 31.75): f.box('stone', s - .8, s + .8, 0, .07, y, y + .95, dim(ST, 1.05), ''); f.box('stone', s - .62, s + .62, .07, .09, y + .14, y + .81, dim(ST, .85), ''); f.box('stone', s - .25, s + .25, .07, .15, y + .22, y + .72, dim(ST, 1.2), '')
        elif i % 3 == 0:
            for y in (28.4, 32.0): f.box('stone', s - .16, s + .16, 0, .14, y, y + .36, dim(ST, 1.05), '')
        m = s + 1.495                                                           # (the attic's cartouches)
        if i < 11: f.box('stone', m - .42, m + .42, 0, .12, 37.05, 38.3, dim(ST, 1.12), ''); f.box('stone', m - .26, m + .26, .12, .22, 37.3, 38.1, dim(ST, 1.25), ''); f.box('stone', m - .52, m + .52, 0, .1, 38.1, 38.36, ST, '')
    f.string(0, f.L, 36.2, dim(ST, 1.1), .26, .2, 'stone'); f.string(0, f.L, 38.72, ST, .22, .16, 'stone'); f.dentils(0, f.L, 39.0, dim(ST, 1.05), .3, .26, .3, .34, 'stone'); f.cornice(0, f.L, 39.28, ST, .4, .62, 'stone')
    f.zone(f.y0, 21.2, 0xb0a99d, 'ashlar'); f.string(0, f.L, 21.15, ST, .34, .3, 'stone')
    # the entrance: two pillars, a carved surround, the balcony with its rail and the arms over it
    a, b = 16.05, 21.65; m = (a + b) / 2
    for s in (a + .5, b - .5): f.box('ashlar', s - .42, s + .42, 0, 1.0, gy(s) - .3, 23.4, 0xcfc7b8, ''); f.box('stone', s - .52, s + .52, 0, 1.12, 22.95, 23.45, 0xd8d0c2, ''); f.box('stone', s - .52, s + .52, 0, 1.1, gy(s) - .3, gy(s) + .5, dim(ST, .9), '')
    f.box('stone', a - .15, b + .15, 0, 1.3, 23.45, 23.95, 0xc9c1b3, ''); f.box('stone', a - .3, b + .3, 0, 1.5, 23.95, 24.15, 0xb8a493, '')
    for i in range(15): s = a + .25 + (b - a - .5) * i / 14; f.box('stone', s - .07, s + .07, 1.24, 1.38, 24.15, 24.85, 0xc9c1b3, 'tb')
    f.box('stone', a - .1, b + .1, 1.18, 1.44, 24.85, 25.02, 0xc9c1b3, ''); [f.box('stone', s - .18, s + .18, 0 if s in (a + .05, b - .05) else 1.14, 1.46, 24.15, 25.12, 0xc9c1b3, '') for s in (a + .05, m, b - .05)]
    f.box('stone', m - .5, m + .5, 1.4, 1.56, 23.75, 24.75, 0xd8d0c2, ''); f.box('stone', m - .3, m + .3, 1.56, 1.66, 23.95, 24.55, 0xb0a090, '')
    f.shop(m, 3.2, 21.4, 22.95, 4, frame=WHITE, riser=.1, trans=None); f.door(m, 2.5, gy(m) + .12, 20.4, col=0x8a5f42, leaves=2, light=.22, case=.4, cc=0xcfc7b8, cp=.14, steps=1)
    for s in (m - 1.85, m + 1.85):
        for i in range(9): y = gy(s) + .5 + .32 * i; f.box('stone', s - .13, s + .13, 0, .16 + .05 * (i % 2), y, y + .22, 0xd8d0c2, '')
    for s, w in ((3.5, 5.4), (12.6, 4.6), (24.9, 4.8), (33.6, 5.0)): f.shop(s, w, gy(s) + .02, 20.3, 4, frame=0x6a665f, riser=.5, trans=None)
    for s in (24.9, 33.6): f.awning(s - 2.6, s + 2.6, 20.6, 0xe9e6df, 1.5, .75)
    for s in (8.1, 29.3): f.door(s, 1.9, gy(s) + .1, 20.0, col=0x8a5f42, leaves=2, kind='glass', light=.2, case=.16, cc=ST)
    f.quoins(0, 1, 21.6, 36.1, dim(G, 1.04), .7, .45, .03, 'plaster'); f.quoins(f.L, -1, 21.6, 36.1, dim(G, 1.04), .7, .45, .03, 'plaster')
    f.pipe(.3, gy(.3) + .1, 39.5, 0x6a7a74); f.plinth(.45, 0x8d877d); f.done()
    from oldtown import eyebrow
    PL.roof(k, 1559, -5707, 3259, 0x4f8573, part='pantiles', over=.4, ridge=None, gut=0x4f7a6c, lift=.06)
    for i in range(6): eyebrow(f, 5.4 + 5.75 * i, -2.2, 40.9, 1.5, .85, 0x4a7d6c)
    k.shade(1.5, 32, .76)
    return k


# ------------------------------------------------------------------------------------------------ the limestone house up Harju
def dormer(f, s, col, y=36.75, w=1.25, h=1.75):
    """A round-headed dormer standing in a steep roof: its window in a white ring, a sheet metal barrel behind it."""
    N, E, W = f.dirs(); r = w / 2; A = [(-r, 0), *[(-r * math.cos(math.pi * i / 8), h - r + r * math.sin(math.pi * i / 8)) for i in range(9)], (r, 0)]; g = 1 + .2 / r; O, B = -.18, -1.9
    out = [(x * g, max(0, z - (h - r)) * g + min(z, h - r)) for x, z in A]
    f.quad('glass', [(s + x, O, y + z) for x, z in A], 0x4a5563, N)
    for (a, b), (p, q) in zip(zip(A, A[1:]), zip(out, out[1:])):
        f.quad('plaster', [(s + a[0], O + .04, y + a[1]), (s + b[0], O + .04, y + b[1]), (s + q[0], O + .04, y + q[1]), (s + p[0], O + .04, y + p[1])], WHITE, N)
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - (h - r) if p[1] > h - r - .01 else 0); f.quad('stone', [(s + p[0], O + .1, y + p[1]), (s + q[0], O + .1, y + q[1]), (s + q[0], B, y + q[1]), (s + p[0], B, y + p[1])], dim(col, .92), (m[0] * f.d[0], m[0] * f.d[1], m[1] + .01))
    f.box('metal', s - .03, s + .03, O, O + .03, y, y + h, WHITE, ''); f.box('metal', s - r, s + r, O, O + .03, y + h - r - .03, y + h - r + .03, WHITE, ''); f.box('stone', s - r - .25, s + r + .25, O - .3, O + .14, y - .12, y, 0xb9ad98, '')


def hill():
    k = Kit(PL.y0, 53); LS, GR = 0xcfc2ab, 0x5c7f86
    def upper(f, S, big=True):
        for s in S:
            if big: f.win(s, 1.6, 23.35, 27.3, panes=(2, 3), head='round', rise=.8, frame=WHITE, sill=0xb5aa98, depth=.24, case=.26, cc=dim(LS, 1.06), cp=.07)
            f.win(s, 1.45, 30.75, 33.1, panes=(2, 3), head='seg', rise=.22, frame=WHITE, sill=0xb5aa98, depth=.2, case=.2, cc=dim(LS, 1.05), cp=.06)
    e = PL.front(k, (-5806.10, 3256.70), (-5803.70, 3229.50), 36.2, LS, 'ashlar', seed=31, lit=.12); gy = e.yg
    upper(e, (1.9, 5.45, 9.45, 13.0, 17.9, 22.8, 25.6))
    for s, w in ((3.7, 5.3), (11.4, 5.3), (25.0, 4.0)): e.shop(s, w, gy(s) + .4, 21.0, 3, frame=0x3a3633, riser=.3, trans=None); e.box('plaster', s - w / 2 - .25, s + w / 2 + .25, 0, .05, 21.2, 22.6, 0xe2d5bc, ''); e.box('metal', s - w / 2, s + w / 2, .05, .12, 21.6, 22.3, 0x2f2d2c, '')
    e.door(18.2, 2.0, gy(18.2) + .35, 21.1, head='seg', rise=.4, col=0x2f2d2c, leaves=2, kind='glass', light=.25, case=.3, cc=0xe2d5bc, steps=2)
    e.zone(e.y0, 22.8, 0xdacdb4, 'plaster')
    for s in (7.35, 15.05, 21.0): e.pilaster(s - .5, s + .5, gy(s) - .1, 22.8, 0xc4b69d, .16, 'ashlar'); e.pilaster(s - .42, s + .42, 23.4, 28.7, dim(LS, 1.03), .12, 'ashlar'); e.pilaster(s - .42, s + .42, 30.2, 35.2, dim(LS, 1.03), .12, 'ashlar')
    s0 = (-5819.45, 3263.05); s = PL.front(k, s0, (-5807.10, 3262.35), 26.3, LS, 'ashlar', seed=33)
    s.win(3.2, 1.9, 21.0, 25.0, panes=(2, 3), head='round', rise=.95, frame=WHITE, case=.3, cc=dim(LS, 1.06), depth=.25); s.win(8.8, 1.9, 21.0, 25.0, panes=(2, 3), head='round', rise=.95, frame=WHITE, case=.3, cc=dim(LS, 1.06), depth=.25)
    s.cornice(0, s.L, 25.75, 0xb9ad98, .5, .4, 'stone'); s.plinth(.7, 0xa59a87); s.done()
    s.string(0, s.L, 23.0, 0xb9ad98, .34, .2, 'stone')
    t = PL.front(k, (-5805.75, 3263.05), (-5806.10, 3256.70), 26.4, LS, 'ashlar', seed=34); t.win(2.9, 1.9, 21.0, 25.0, panes=(2, 3), head='round', rise=.95, frame=WHITE, case=.3, cc=dim(LS, 1.06), depth=.25)
    t.cornice(0, t.L, 25.75, 0xb9ad98, .5, .4, 'stone'); t.plinth(.7, 0xa59a87); t.done()
    b = PL.front(k, (-5829.85, 3257.80), (-5819.90, 3257.35), 36.2, LS, 'ashlar', seed=35); upper(b, (2.2, 5.2)); upper(b, (8.2,), False)
    b2 = PL.front(k, (-5819.85, 3258.30), (-5806.05, 3257.65), 36.2, LS, 'ashlar', seed=36); b2.y0 = 26.6; b2.yg = lambda q: 26.6; upper(b2, (1.9, 5.2, 8.6, 11.9), False)
    c = PL.front(k, (-5848.85, 3262.10), (-5830.25, 3259.65), 32.6, LS, 'ashlar', seed=37)
    for x in (2.4, 5.6, 8.8, 12.0, 15.2): c.win(x, 1.4, 29.3, 31.4, panes=(2, 3), head='seg', rise=.2, frame=WHITE, case=.18, cc=dim(LS, 1.05), depth=.2)
    n = PL.front(k, (-5806.90, 3230.10), (-5833.20, 3235.10), 36.2, LS, 'ashlar', seed=39); upper(n, [2.2 + 3.7 * i for i in range(7)])
    n.zone(n.y0, 22.8, 0xdacdb4, 'plaster'); [n.shop(x, 2.8, n.yg(x) + .4, 21.0, 2, frame=0x3a3633, riser=.6, trans=None) for x in (4.0, 11.4, 18.8)]
    for f in (e, n):
        f.string(0, f.L, 23.0, 0xb9ad98, .34, .2, 'stone'); f.string(0, f.L, 29.1, 0xb9ad98, .34, .2, 'stone')
    for f in (e, n, b, b2): f.string(0, f.L, 30.35, 0xb9ad98, .22, .14, 'stone'); f.dentils(0, f.L, 35.0, 0xc2b69f, .45, .3, .55, .34, 'stone'); f.cornice(0, f.L, 35.45, 0xc2b69f, .7, .7, 'stone')
    c.cornice(0, c.L, 32.1, 0xb9ad98, .5, .4, 'stone')
    # the middle's curved gable over the mansard, with its small arched window
    m = 17.9; e.box('ashlar', m - 3.0, m + 3.0, -.2, .3, 36.1, 37.6, LS, 'b'); pts = [(m - 2.2 * math.cos(math.pi * i / 8), 37.6 + 1.5 * math.sin(math.pi * i / 8)) for i in range(9)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): e.quad('ashlar', [(x0, .3, 37.6), (x1, .3, 37.6), (x1, .3, y1), (x0, .3, y0)], LS, e.dirs()[0]); e.slope('stone', x0, y0, x1, y1, .28, .5, 0xb9ad98, -.9)
    e.box('stone', m - 3.2, m + 3.2, -.3, .5, 37.5, 37.72, 0xb9ad98, ''); e.quad('glass', [(m - .55, .315, 36.6), (m + .55, .315, 36.6), (m + .55, .315, 37.95), (m - .55, .315, 37.95)], 0x4a5f73, e.dirs()[0])
    # the green mansard of the eastern block with its round-headed dormers, a low hipped sheet over it
    SH = 0x6f9a88; Q = [(-5806.05, 3257.65), (-5803.70, 3229.50), (-5833.20, 3235.10), (-5829.85, 3257.80)]; cx, cz = -5818.2, 3245.2; ins = lambda c, d: (c[0] + (cx - c[0]) / math.dist(c, (cx, cz)) * d, c[1] + (cz - c[1]) / math.dist(c, (cx, cz)) * d)
    lo, hi = [ins(c, .1) for c in Q], [ins(c, 1.7) for c in Q]; R = [(-5811.5, 3244.0), (-5826.0, 3246.2)]
    for i in range(4):
        a, b_ = i, (i + 1) % 4; seams(k, [(*lo[a], 36.2), (*lo[b_], 36.2), (*hi[b_], 39.3), (*hi[a], 39.3)], SH)
        p, q = PL.uv(hi[a]), PL.uv(hi[b_]); k.tube('stone', [(*p, 39.32), (*q, 39.32)], .1, dim(SH, .7), 6)
    for x in ((hi[0], hi[1], R[0]), (hi[1], hi[2], R[1], R[0]), (hi[2], hi[3], R[1]), (hi[3], hi[0], R[0], R[1])): seams(k, [(*c, 40.75 if c in R else 39.3) for c in x], dim(SH, 1.05))
    for f, S in ((e, (3.6, 11.4, 25.0)), (b2, (1.6, 5.0, 8.4, 11.8)), (b, (3.0, 7.0)), (n, [3.0 + 4.2 * i for i in range(6)])): [dormer(f, x, SH) for x in S]
    for f in (e, b, b2, c, n): f.done()
    PL.roof(k, 1653, -5840, 3247, 0x7ba392, part='pantiles', over=.3, ridge=None, gut=0x55706a, lift=.06)
    k.shade(1.5, 32, .76)
    return k


# ------------------------------------------------------------------------------------------------ St John's church
CE, CR, CO = (0.9773, 0.2121), (-0.2121, 0.9773), (-5722.0, 3328.4)            # along it from the tower to the choir, across it to the south; the tower's foot
YEL, TRIM, GREEN = 0xf4e2a4, 0xf6f2e8, 0x74b39a


def church():
    k = Kit(PL.y0, 59); X = lambda e, r: (CO[0] + e * CE[0] + r * CR[0], CO[1] + e * CE[1] + r * CR[1])
    def F(e0, r0, e1, r1, top, seed=1, **o): return PL.front(k, X(e0, r0), X(e1, r1), top, YEL, cut=False, proud=0, seed=seed, lit=0, **o)
    U = lambda e, r, y: (*PL.uv(X(e, r)), y)
    def sheet(*p, col=GREEN): seams(k, [(*X(e, r), y) for e, r, y in p], col, .55)
    def lancet(f, s, w, y0, y1, rise=None, case=.42, cols=3):
        """A pointed window in its white splay: leaded panes, the tracery's two small arches and circle at its head."""
        rise = rise or w * .95; o = f.win(s, w, y0, y1, panes=(cols, 7), head='point', rise=rise, frame=0x4d4a48, fw=.07, mull=.05, bar=.035, sill=0x9ea29d, depth=.34, case=case, cc=TRIM, cp=.05, tone=0x59666f, lit=False, curtain=False, reveal=TRIM)
        return o
    def rake(f, s0, y0, s1, y1, t=.75): f.slope('plaster', s0, y0 - t * 1.12, s1, y1 - t * 1.12, t, .16, TRIM, 0); f.slope('metal', s0, y0 - .06, s1, y1 - .06, .1, .3, dim(GREEN, .8), 0)
    def pier(f, s, y1=25.3, out=1.05, w=1.5):
        """A buttress: a stepped yellow pier with a white blind arch, under its own small gable of green metal."""
        N, E, W = f.dirs(); g = f.yg(s)
        f.box('plaster', s - w / 2 - .12, s + w / 2 + .12, 0, out + .18, g - .6, 19.9, YEL, 'b'); f.box('stone', s - w / 2 - .18, s + w / 2 + .18, 0, out + .26, g - .6, g + .45, 0xb9b6ac, 'b'); f.box('stone', s - w / 2 - .16, s + w / 2 + .16, 0, out + .22, 19.85, 20.05, 0xaeb0a8, '')
        f.box('plaster', s - w / 2, s + w / 2, 0, out, 20.05, y1, YEL, 'bt'); f.quad('plaster', [(s - w / 2, out, y1), (s + w / 2, out, y1), (s, out, y1 + .95)], YEL, N)
        f.box('plaster', s - .3, s + .3, out, out + .035, 20.9, y1 - .45, TRIM, ''); f.quad('plaster', [(s - .3, out + .035, y1 - .45), (s + .3, out + .035, y1 - .45), (s, out + .035, y1 - .02)], TRIM, N)
        for sg in (-1, 1): f.quad('stone', [(s + sg * (w / 2 + .2), 0, y1 - .2), (s + sg * (w / 2 + .2), out + .2, y1 - .2), (s, out + .2, y1 + 1.02), (s, 0, y1 + 1.02)], GREEN, (sg * f.d[0], sg * f.d[1], .8)); f.slope('plaster', *((s - w / 2 - .18, y1 - .3, s, y1 + .86) if sg < 0 else (s, y1 + .86, s + w / 2 + .18, y1 - .3)), .1, out + .16, TRIM, out - .02)
    def foot(f): f.string(0, f.L, 19.82, 0xb3b5ac, .24, .1, 'stone'); f.plinth(.5, 0xb9b6ac, .1)
    e0, e1, R = 2.7, 49.7, 13.9
    G = [(0, 28.6), (2.7, 29.65), (7.5, 32.8), (7.5, 37.75), (13.9, 41.95), (20.3, 37.75), (20.3, 32.8), (25.1, 29.65), (27.8, 28.6)]
    w = F(e0, -R, e0, R, G, 3); ea = F(e1, R, e1, -R, G, 4)
    for f in (w, ea):
        for s in (13.9 - 9.1, 13.9 + 9.1): lancet(f, s, 1.62, 20.7, 25.0)
        for p, q in ((G[0], G[1]), (G[1], G[2]), (G[3], G[4]), (G[4], G[5]), (G[6], G[7]), (G[7], G[8])): rake(f, *p, *q)
        for s in (1.0, 26.8): pier(f, s, 25.2)
        foot(f)
    for i in range(9): ea.box('plaster', 9.6 + 1.0 * i, 9.6 + 1.0 * i + .45, 0, .14, 38.35 + 2.0 * (1 - abs(i - 4) / 4) - .5, 38.35 + 2.0 * (1 - abs(i - 4) / 4), TRIM, '')      # (the arched frieze under the east gable)
    lancet(ea, 13.9, .95, 34.4, 36.4, case=.22, cols=2)
    w.done(); ea.done()
    for sd in (1, -1):                                                          # the two aisles and the nave's windows over them
        f = F(e0, R, e1, R, 28.65, 5) if sd > 0 else F(e1, -R, e0, -R, 28.65, 6); at = (lambda e: e - e0) if sd > 0 else (lambda e: e1 - e)
        for e in (8.45, 17.1, 35.4, 44.0): lancet(f, at(e), 1.62, 20.7, 25.0)
        for e in (4.0, 12.8, 39.6, 48.3): pier(f, at(e), 25.2)
        f.cornice(0, f.L, 28.0, TRIM, .55, .42); f.band(0, f.L, 27.55, .4, .05, TRIM); foot(f); f.pipe(at(13.9), 17.6, 28.5, 0xe9e2c8); f.pipe(at(38.4), 17.6, 28.5, 0xe9e2c8); f.done()
        c = F(4.2, 6.35, 49.8, 6.35, 37.7, 7) if sd > 0 else F(49.8, -6.35, 4.2, -6.35, 37.7, 8); at = (lambda e: e - 4.2) if sd > 0 else (lambda e: 49.8 - e)
        c.y0 = 32.0; c.yg = lambda s: 31.0
        for e in (8.3, 16.9, 25.5, 34.1, 42.7): lancet(c, at(e), .95, 34.1, 36.2, case=.2, cols=2)
        c.cornice(0, c.L, 37.05, TRIM, .55, .4); c.done()
        # their roofs: green sheets, the aisle's flaring at its eaves
        a = sd * 14.35; sheet((2.3, a, 28.5), (50.1, a, 28.5), (50.1, sd * 11.2, 29.8), (2.3, sd * 11.2, 29.8)); sheet((2.3, sd * 11.2, 29.8), (50.1, sd * 11.2, 29.8), (50.1, sd * 6.3, 32.95), (2.3, sd * 6.3, 32.95))
        sheet((2.3, sd * 6.85, 37.55), (50.1, sd * 6.85, 37.55), (50.1, 0.05, 41.97), (2.3, 0.05, 41.97))
        for q, y, o in ((sd * 14.38, 28.45, .09), (sd * 6.9, 37.5, .09)): k.tube('metal', [U(2.4 + 47.6 * i / 10, q, y) for i in range(11)], o, dim(GREEN, .7), 6)
        k.tube('metal', [U(2.6 + 47.2 * i / 10, sd * 13.4, 29.2) for i in range(11)], .022, dim(GREEN, .6), 4)
        # the side porches: a gable, a door or a window, a round light
        r1 = 21.7 * sd; p = [(20.7, 25.7), (22.6, 26.2), (24.4, 27.15), (26.3, 28.45), (28.2, 27.15), (30.0, 26.2), (31.9, 25.7)]
        a0, a1 = 21.05, 31.55; T = [(s - a0, y - .1) for s, y in ((a0, 25.75), *p[1:-1], (a1, 25.75))]
        f = F(a0, r1, a1, r1, T, 9) if sd > 0 else F(a1, r1, a0, r1, T, 10); L = f.L
        if sd > 0: f.door(L / 2, 2.0, f.yg(L / 2) + .2, 21.6, head='point', rise=1.5, col=0x8a5f42, leaves=2, kind='plank', light=.0, case=.5, cc=0xb9b6ac, cp=.08, steps=2)
        else: lancet(f, L / 2, 1.4, 19.6, 23.2)
        rose(f, L / 2, 24.7, .62)
        for (s0, y0), (s1, y1) in zip(T, T[1:]): rake(f, s0, y0 + .1, s1, y1 + .1, .5)
        foot(f); f.done()
        for ee, sg in ((a0, -1), (a1, 1)):
            g = F(ee, r1, ee, R * sd, 25.6, 11) if (sg > 0) == (sd > 0) else F(ee, R * sd, ee, r1, 25.6, 11)
            lancet(g, g.L / 2, 1.0, 20.7, 23.6, case=.3, cols=2); g.cornice(0, g.L, 25.2, TRIM, .4, .3); foot(g); g.done()
        for (s0, y0), (s1, y1) in zip(p, p[1:]):
            q = [(s0, r1 + sd * .35, y0), (s0, sd * 13.2, y0), (s1, sd * 13.2, y1), (s1, r1 + sd * .35, y1)]; seams(k, [(*X(e, r), y) for e, r, y in (q if y0 < y1 else (q[3], q[2], q[1], q[0]))], GREEN, .55)
    u, v = PL.uv(X(23.6, -13.1)); k.box('plaster', u - .5, u + .5, v - .5, v + .5, 28.5, 31.2, TRIM, 'b'); k.box('metal', u - .6, u + .6, v - .6, v + .6, 31.2, 31.34, dim(GREEN, .8), '')
    # the choir: five sides under a green cap
    A = [(e1, 5.9), (52.7, 5.9), (56.0, 2.35), (56.0, -2.35), (52.7, -5.9), (e1, -5.9)]
    for i, (p, q) in enumerate(zip(A, A[1:])):
        f = F(*p, *q, 28.6, 20 + i)
        if f.L > 4: lancet(f, f.L / 2, 1.5, 20.7, 25.0)
        f.cornice(0, f.L, 28.05, TRIM, .55, .4); foot(f); f.done()
        g = 1.075; o = lambda c: (e1 + (c[0] - e1) * g, c[1] * g); sheet((*o(p), 28.5), (*o(q), 28.5), (e1 + .2, 0, 32.4))
    # the east gable's little turret with its cross
    u, v = PL.uv(X(49.4, 0.05)); k.box('plaster', u - .62, u + .62, v - .62, v + .62, 41.2, 42.9, TRIM, 'b'); k.lathe('stone', u, v, [(.95, 42.85), (.95, 43.0), (.1, 43.9)], GREEN, 4); k.tube('metal', [(u, v, 43.8), (u, v, 45.2)], .045, 0xd2b25e, 5); k.tube('metal', [U(49.4, -.35, 44.75), U(49.4, .45, 44.75)], .04, 0xd2b25e, 5)
    tower(k, X, U, F, lancet, foot, sheet, rake)
    PL.house(1632, -5697, 3335, YEL, hide=True)
    k.shade(1.7, 32, .74)
    return k


def rose(f, s, y, r):
    """A round window: its white ring, coloured panes and the stone petals before them."""
    N = f.dirs()[0]; n = 16; C = (0xa85f55, 0x5f79a8, 0xc9a25a, 0x5f9488); at = lambda q, t: (s + q * r * math.cos(t), y + q * r * math.sin(t))
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for q0, q1, c in ((.0, .32, C[2]), (.32, .72, C[i // 2 % 2]), (.72, 1.0, C[(i // 2) % 4])):
            P = [(*at(q0, t0), .02), (*at(q1, t0), .02), (*at(q1, t1), .02), (*at(q0, t1), .02)] if q0 else [(s, y, .02), (*at(q1, t0), .02), (*at(q1, t1), .02)]
            f.quad('glass', [(a, o, b) for a, b, o in P], c, N)
        P = [(at(1.0, t0), .06), (at(1.0, t1), .06), (at(1.42, t1), .06), (at(1.42, t0), .06)]; f.quad('plaster', [(a, o, b) for (a, b), o in P], TRIM, N)
        a, b = at(1.42, t0), at(1.42, t1); f.quad('plaster', [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], .06, b[1]), (a[0], .06, a[1])], dim(TRIM, .9), (math.cos(t0) * f.d[0], math.cos(t0) * f.d[1], math.sin(t0)))
    for i in range(8):
        t = 2 * math.pi * i / 8; a, b = at(.3, t), at(1.0, t); f.k.tube('stone', [f.P(a[0], .05, a[1]), f.P(b[0], .05, b[1])], .03 * r / .8, 0x6a655e, 4)
    for q in (.31, .71): f.k.tube('stone', [f.P(*(lambda c: (c[0], .05, c[1]))(at(q, 2 * math.pi * i / 16))) for i in range(17)], .028 * r / .8, 0x6a655e, 4)


def tower(k, X, U, F, lancet, foot, sheet, rake):
    a0, a1, r0, r1 = -2.5, 4.3, -3.35, 3.35; top = 52.3
    side = [(a0, r0, a0, r1), (a0, r1, a1, r1), (a1, r1, a1, r0), (a1, r0, a0, r0)]
    for i, q in enumerate(side):
        f = F(*q, top, 30 + i); L = f.L; m = L / 2; w = L - 2 * .95
        if i: f.y0 = 24.0 if i != 2 else 40.5; f.yg = lambda s: 20.0
        # the bells' three louvred openings between white bands, the sunk panel under them with the clock
        for s in (m - 1.42, m, m + 1.42):
            o = f.cut(s, 1.08, 45.6, 49.75, 'point', 1.0, depth=.5, reveal=TRIM); f.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], .5, 0x6b4a30, 'wood')
            for j in range(12):
                y = 45.7 + .31 * j; h = min(f.headat(o, o['s0'] + .12), 49.6)
                if y + .2 > h: continue
                f.quad('wood', [(o['s0'] + .1, -.46, y + .2), (o['s1'] - .1, -.46, y + .2), (o['s1'] - .1, -.32, y), (o['s0'] + .1, -.32, y)], 0xc08a4c, (f.n[0], f.n[1], .8))
            f.bars(o, .46, .3, 0xb98546, [], [], .1, 'wood')
        f.box('plaster', .95, L - .95, 0, .1, 44.45, 45.25, TRIM, ''); f.box('stone', .9, L - .9, 0, .34, 45.25, 45.5, 0x8f938d, ''); f.box('plaster', .95, L - .95, 0, .12, 50.55, 51.35, TRIM, ''); f.box('plaster', .95, L - .95, 0, .22, 51.35, 51.5, TRIM, '')
        f.box('stone', .95, L - .95, 0, .1, 38.62, 38.78, 0x8f938d, ''); [f.box('plaster', *z, 0, .07, 38.7, 50.5, YEL, 'b') for z in ((0, .95), (L - .95, L))]
        if i != 2:
            n = 20; R = .66; N = f.dirs()[0]; P = [(m + R * math.sin(2 * math.pi * j / n), 41.45 + R * math.cos(2 * math.pi * j / n)) for j in range(n)]; Q = [(m + (s - m) * 1.3, 41.45 + (y - 41.45) * 1.3) for s, y in P]
            for j in range(n):
                p, q_, s, t = P[j], P[(j + 1) % n], Q[(j + 1) % n], Q[j]; f.quad('metal', [(m, .06, 41.45), (p[0], .06, p[1]), (q_[0], .06, q_[1])], 0x35383a, N); f.quad('plaster', [(p[0], .1, p[1]), (q_[0], .1, q_[1]), (s[0], .1, s[1]), (t[0], .1, t[1])], TRIM, N)
            for j in range(12): a = math.pi * j / 6; k.bar('metal', f.P(m + .5 * math.sin(a), .075, 41.45 + .5 * math.cos(a)), f.P(m + .6 * math.sin(a), .075, 41.45 + .6 * math.cos(a)), .05, .03, 0xe2c878)
            for a, l in ((2.4, .5), (3.75, .34)): k.bar('metal', f.P(m, .09, 41.45), f.P(m + l * math.sin(a), .09, 41.45 + l * math.cos(a)), .05, .03, 0xe2c878)
            f.win(m, .48, 33.85, 35.05, panes=(1, 1), frame=0x4a4745, sill=0x9ea29d, depth=.3, tone=0x3d444c, lit=False, curtain=False)
        f.done(ends='')
    # the corners' four pinnacles, the parapet's green edge
    for e, r in ((a0, r0), (a0, r1), (a1, r1), (a1, r0)):
        se, sr = (1 if e < 1 else -1), (1 if r < 0 else -1); ce, cr = e + se * .5, r + sr * .5
        def block(half, y0, y1, col, part='plaster', top=True):
            C = [(ce + p * half, cr + q * half) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for (p, q) in zip(C, C[1:] + C[:1]): mx, my = (p[0] + q[0]) / 2 - ce, (p[1] + q[1]) / 2 - cr; k.face(part, [U(*p, y0), U(*q, y0), U(*q, y1), U(*p, y1)], col, (mx * CE[0] + my * CR[0], mx * CE[1] + my * CR[1], 0))
            if top: k.face(part, [U(*c, y1) for c in C], col, (0, 0, 1)); k.face(part, [U(*c, y0) for c in C], dim(col, .85), (0, 0, -1))
        block(.6, 50.5, 53.75, YEL); block(.66, 53.75, 53.95, TRIM); block(.76, 53.95, 54.3, TRIM); block(.68, 54.3, 54.42, dim(GREEN, .85), 'stone')
        for p, q in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            o = .615; a, b = (ce + p * o - q * .24, cr + q * o - p * .24), (ce + p * o + q * .24, cr + q * o + p * .24); n = (p * CE[0] + q * CR[0], p * CE[1] + q * CR[1], 0)
            k.face('plaster', [U(*a, 50.9), U(*b, 50.9), U(*b, 52.7), U(*a, 52.7)], TRIM, n); k.face('plaster', [U(*a, 52.7), U(*b, 52.7), U(ce + p * o, cr + q * o, 53.2)], TRIM, n)
    for q in side:
        L = math.hypot(q[2] - q[0], q[3] - q[1]); d = ((q[2] - q[0]) / L, (q[3] - q[1]) / L); n = (d[1], -d[0]); n = n if (n[0] * (q[0] - .9) + n[1] * q[1]) > 0 else (-n[0], -n[1])
        p = [(q[0] + d[0] * s, q[1] + d[1] * s) for s in (1.0, L - 1.0)]; o = .18; k.face('stone', [U(p[0][0] + n[0] * o, p[0][1] + n[1] * o, top), U(p[1][0] + n[0] * o, p[1][1] + n[1] * o, top), U(p[1][0] - n[0] * .5, p[1][1] - n[1] * .5, top + .16), U(p[0][0] - n[0] * .5, p[0][1] - n[1] * .5, top + .16)], GREEN, (0, 0, 1)); k.face('stone', [U(p[0][0] + n[0] * o, p[0][1] + n[1] * o, top - .16), U(p[1][0] + n[0] * o, p[1][1] + n[1] * o, top - .16), U(p[1][0] + n[0] * o, p[1][1] + n[1] * o, top), U(p[0][0] + n[0] * o, p[0][1] + n[1] * o, top)], dim(GREEN, .8), (n[0] * CE[0] + n[1] * CR[0], n[0] * CE[1] + n[1] * CR[1], 0))
    # the dark roof, the open lantern, the spire with its ball and cross
    BR = 0x5b4a45; ce, cr = .9, 0.0; ring = lambda h, y, n=8, t=.5: [U(ce + h * math.cos(2 * math.pi * (j + t) / n), cr + h * math.sin(2 * math.pi * (j + t) / n), y) for j in range(n)]
    def skirt(A, B, col, part='boards'):
        n = len(A)
        for j in range(n):
            p = [A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]]; m = [sum(c[i] for c in p) / 4 for i in range(3)]; c0 = U(ce, cr, 0); x = (m[0] - c0[0], m[1] - c0[1], .25); l = math.dist(p[0], p[1])
            k.face(part, p, col, x, uv=[(0, 0), (0, l * .23), (math.dist(p[1], p[2]), l * .23), (math.dist(p[0], p[3]), 0)] if part == 'boards' else None)
    sq = [U(e, r, 52.4) for e, r in ((a0 + .2, r0 + .2), (a0 + .2, .0), (a0 + .2, r1 - .2), (ce, r1 - .2), (a1 - .2, r1 - .2), (a1 - .2, .0), (a1 - .2, r0 + .2), (ce, r0 + .2))]; o8 = [U(ce + 1.45 * math.cos(t), cr + 1.45 * math.sin(t), 55.0) for t in (math.pi * 1.25, math.pi, math.pi * .75, math.pi / 2, math.pi / 4, 0, -math.pi / 4, -math.pi / 2)]
    skirt(sq, o8, BR); skirt(ring(1.42, 54.9), ring(1.42, 55.7), dim(BR, 1.15), 'wood'); skirt(ring(1.6, 55.7), ring(1.35, 55.85), dim(BR, .9), 'wood')
    for p in ring(1.18, 0): k.tube('wood', [(p[0], p[1], 55.7), (p[0], p[1], 57.9)], .13, dim(BR, 1.1), 6)
    skirt(ring(.8, 55.75), ring(.8, 58.0), 0x2c2725, 'wood')
    for j in range(8): a, b = ring(1.18, 57.45)[j], ring(1.18, 57.45)[(j + 1) % 8]; k.bar('wood', a, b, .12, .5, dim(BR, 1.05))
    skirt(ring(1.95, 57.8), ring(1.95, 57.95), dim(BR, 1.2), 'wood'); skirt(ring(1.95, 57.95), ring(1.0, 58.9), BR); skirt(ring(1.0, 58.9), ring(.62, 59.9), BR); skirt(ring(.62, 59.9), ring(.05, 69.4), BR)
    for j in range(8): p, q = ring(1.95, 57.8)[j], ring(1.95, 57.8)[(j + 1) % 8]; k.face('wood', [p, q, U(ce, cr, 57.8)], dim(BR, .7), (0, 0, -1))
    u, v, _ = U(ce, cr, 0); GO = 0xe0b95c; k.lathe('stone', u, v, [(.0, 69.2), (.2, 69.32), (.28, 69.55), (.2, 69.78), (.0, 69.9)], GO, 10); k.tube('metal', [(u, v, 69.8), (u, v, 71.6)], .05, GO, 5); k.tube('metal', [U(ce, -.45, 70.95), U(ce, .45, 70.95)], .045, GO, 5)
    # the porch before the tower: a gable with a white cap, the rose, the stone doorway, two notice boards and the steps
    p0, w = -3.15, 4.15; T = [(0, 25.95), (.95, 26.1), (3.55, 28.85), (3.55, 29.35), (4.75, 29.35), (4.75, 28.85), (7.35, 26.1), (8.3, 25.95)]
    f = F(p0, -w, p0, w, T, 41); L = f.L; m = L / 2; gy = f.yg
    o = f.cut(m, 2.0, gy(m) + .42, 22.45, 'point', 1.35, depth=.55, reveal=0xaaa79d); f.casing(o, .62, 0xb1aea4, .12, 'ashlar'); D = dict(o, y1=21.1, sp=21.1, arc=None)
    for a, b in ((m - 1, m - .02), (m + .02, m + 1)):
        f.pane(D, a, b, o['y0'], 21.1, .5, 0x7a4f34, 'wood')
        for j in range(3): y = o['y0'] + .2 + 1.05 * j; f.box('wood', a + .16, b - .16, -.5, -.46, y, y + .85, 0x8f6040, ''); f.box('wood', a + .3, b - .3, -.46, -.43, y + .14, y + .71, 0x744a30, '')
    top_ = dict(o, y0=21.1); f.pane(top_, o['s0'], o['s1'], 21.1, o['y1'], .5, 0xb07a44, 'glass'); f.bars(top_, .5, .4, 0x6b4a34, [(m - .5, .06), (m, .08), (m + .5, .06)], [(21.6, .06)], .1, 'wood'); f.box('wood', m - 1, m + 1, -.5, -.38, 21.0, 21.16, 0x6b4a34, '')
    rose(f, m, 25.0, .86)
    for s in (m - 2.55, m + 2.0): f.box('wood', s - .4, s + .4, 0, .1, 18.35, 19.5, 0x8a5f42, ''); f.quad('glass', [(s - .32, .105, 18.45), (s + .32, .105, 18.45), (s + .32, .105, 19.4), (s - .32, .105, 19.4)], 0xd9dcd6, f.dirs()[0])
    for (s0, y0), (s1, y1) in (((0, 26.0), (.95, 26.15)), ((.95, 26.15), (3.6, 28.95)), ((4.7, 28.95), (7.35, 26.15)), ((7.35, 26.15), (8.3, 26.0))): rake(f, s0, y0, s1, y1, .7)
    f.box('plaster', 3.4, 4.9, -.2, .2, 28.5, 29.4, TRIM, ''); f.box('stone', 3.25, 5.05, -.3, .32, 29.4, 29.55, dim(GREEN, .85), ''); foot(f)
    for j in range(3): h = .14 * (3 - j); f.box('stone', m - 1.9 - .35 * j, m + 1.9 + .35 * j, 0, .5 + .4 * j, gy(m) - .4, gy(m) + h, 0xb9b6ac, 'b')
    f.done()
    for q, s in (((p0, w, 2.8, w), 1), ((2.8, -w, p0, -w), -1)):
        g = F(*q, 25.6, 43); lancet(g, 1.9 if s > 0 else g.L - 1.9, 1.0, 20.2, 24.3, case=.3, cols=2); g.cornice(0, g.L, 25.2, TRIM, .45, .3); foot(g); g.done()
        seams(k, [(*X(e, r), y) for e, r, y in ((p0 - .1, s * (w + .4), 25.7), (2.8, s * (w + .4), 25.7), (2.8, s * 3.3, 26.25), (p0 - .1, s * 3.3, 26.25))], GREEN, .55)
    seams(k, [(*X(e, r), y) for e, r, y in ((p0 - .15, -3.35, 26.2), (a0, -3.35, 26.2), (a0, -.6, 29.0), (p0 - .15, -.6, 29.0))], GREEN); seams(k, [(*X(e, r), y) for e, r, y in ((a0, 3.35, 26.2), (p0 - .15, 3.35, 26.2), (p0 - .15, .6, 29.0), (a0, .6, 29.0))], GREEN)


if __name__ == '__main__':
    want = sys.argv[1:] or ['city', 'art', 'grey', 'hill', 'church']; kits = {}
    for q in want: kits[q] = globals()[q]()
    PL.save(kits, None if len(want) == 5 else 'vabafronts-try')
