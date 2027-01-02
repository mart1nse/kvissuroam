"""What stands beside the Vanamõisa ringrada, made in Blender (Martin, 2 Jan 2027: "check the videos frame by frame ... and start building the
track"). After the newsreel of the races of 1959 to 1965: tarred poles, some braced and carrying loudspeakers, a line of telegraph poles, limewashed
trees cut back to their knuckles beside the long straight, white wooden gates with a brace across, a plank along the pits, a post with a box at the
inner edge. Not in the film but how such a day was: the corners' names on boards, straw, the cloth over the line, the judges' stand.
Nobody stands there and no firm's name is on anything.

    /path/to/python-with-bpy tools/tartu/blender/vanamoisa.py [--samples 48] [--only horn]

The shapes, the baked contact shade and the file are street.py's own (see its head): public/data/tartu/bake/vanamoisa.bin, set down by
src/world/tartu/vanamoisaside.js from the lists there. Frame: y up, u along the road, v towards it (a name board and the cloth: towards whoever comes).
"""
import math

import bpy

import street as S
from street import bar, pipe, poly, shade, turned

TAR, GREY, LIME, WHITE, INK, STEEL, STRAW = 0x4b433d, 0x8a8178, 0xe6e2d8, 0xe9e5db, 0x33323a, 0x8f939b, 0xd8c08a


def rnd(i, k=0):
    s = math.sin(i * 12.9898 + k * 78.233) * 43758.5453
    return s - math.floor(s)


def word(k, text, size, u, v, y, col, side=1, to='paint'):
    """A word lying on the plane v, its middle at (u, y), read from +v (side -1: from -v)."""
    c = bpy.data.curves.new('w', 'FONT')
    c.body, c.size, c.align_x, c.align_y, c.resolution_u = text, size, 'CENTER', 'CENTER', 2
    o = bpy.data.objects.new('w', c); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.calc_loop_triangles()
    for t in me.loop_triangles:
        q = [(u + side * me.vertices[i].co.x, v, y + me.vertices[i].co.y) for i in t.vertices]
        k.parts[to].append(('quads', [q], col, (0, side, 0)))
    bpy.data.objects.remove(o)


def trunk(k, r0, r1, h, col, foot=None, n=9, lean=0.0, seed=1):
    """A pole as it was felled: no two metres of it quite round or straight; its foot darker with tar."""
    hs = [-0.5, 0.0, 0.9, 1.9] + [1.9 + (h - 1.9) * i / 4 for i in range(1, 5)]
    at = lambda y: (lean * y / h + 0.018 * math.sin(y * 1.3 + seed), 0.014 * math.sin(y * 0.9 + 2 * seed), y)
    R = lambda y: (r0 + (r1 - r0) * max(0, y) / h) * (1.1 if y <= 0 else 1)
    cut = 3 if foot else 0
    if foot: pipe(k, [at(y) for y in hs[:cut + 1]], [R(y) * 1.015 for y in hs[:cut + 1]], n, foot, 'body')
    pipe(k, [at(y) for y in hs[cut:]], [R(y) for y in hs[cut:]], n, col, 'body')
    x, v, y = at(h)
    turned(k, [(r1 * 1.0, h - 0.01), (0.0001, h + 0.06)], n, shade(col, 1.25), x, v)
    return at


def iron(k, at, y, r, col=STEEL):
    u, v, _ = at(y)
    turned(k, [(r, y - 0.03), (r + 0.012, y - 0.025), (r + 0.012, y + 0.025), (r, y + 0.03)], 9, col, u, v, to='metal')


def pole(k): trunk(k, 0.135, 0.1, 8.2, GREY, TAR)


def tallpole(k): trunk(k, 0.16, 0.11, 10.6, GREY, TAR, n=10, lean=0.12, seed=3)


def insulator(k, u, v, y):
    pipe(k, [(u, v, y - 0.06), (u, v, y + 0.05)], 0.009, 4, INK, 'metal')
    turned(k, [(0.034, y + 0.03), (0.04, y + 0.05), (0.026, y + 0.08), (0.036, y + 0.1), (0.024, y + 0.14), (0.0001, y + 0.15)], 7, 0xe8e6df, u, v)


def wirepole(k):
    at = trunk(k, 0.14, 0.1, 8.0, GREY, TAR, seed=2)
    for i, y in enumerate((7.72, 7.34, 6.96)):
        u, v, _ = at(y)
        # (the arms lie across the line of poles, along v)
        bar(k, u + 0.09, u + 0.17, v - 1.0, v + 1.0, y - 0.05, y + 0.05, shade(GREY, 0.9), 0.01, 'body', along='v')
        pipe(k, [(u + 0.13, v - 0.55, y - 0.03), (u + 0.02, v, y - 0.34), (u + 0.13, v + 0.55, y - 0.03)], 0.012, 4, STEEL, 'metal')
        for a in (-0.9, -0.55, 0.55, 0.9): insulator(k, u + 0.13, v + a, y + 0.1)


def horns(k, at, y, ways):
    """Loudspeakers of the time: round bells of sheet iron, grey, on a strap."""
    for a in ways:
        u, v, _ = at(y)
        c, s = math.cos(a), math.sin(a)
        prof = [(0.05, 0.10), (0.06, 0.2), (0.085, 0.3), (0.13, 0.4), (0.21, 0.49), (0.225, 0.5), (0.2, 0.485), (0.11, 0.39), (0.05, 0.28), (0.0001, 0.27)]
        n = 14
        verts, faces, outs = [], [], []
        for r, d in prof:
            for i in range(n):
                q = 2 * math.pi * i / n
                w, h = r * math.cos(q), r * math.sin(q)
                verts.append((u + c * d - s * w, v + s * d + c * w, y + h - 0.12 * d))
        for j in range(len(prof) - 1):
            dr, dd = prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1]
            for i in range(n):
                q = 2 * math.pi * (i + 0.5) / n
                rr, al = dd, -dr
                faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
                outs.append((c * al - s * rr * math.cos(q), s * al + c * rr * math.cos(q), rr * math.sin(q)))
        k.parts['metal'].append(('smooth', S.weld(verts, faces, outs), 0xb3b1aa))
        pipe(k, [(u, v, y), (u + c * 0.14, v + s * 0.14, y - 0.01)], 0.02, 5, INK, 'metal')
    iron(k, at, y, 0.12)


def horn(k):
    at = trunk(k, 0.14, 0.1, 7.4, GREY, TAR, seed=4)
    # its brace: a second log let in two thirds of the way up, on a short stump
    pipe(k, [(2.3, 0.0, -0.45), (1.2, 0.0, 2.35), (0.11, 0.0, 5.0)], [0.1, 0.09, 0.08], 8, TAR, 'body', ends=True)
    iron(k, at, 4.95, 0.13)
    horns(k, at, 6.7, (math.radians(35), math.radians(145)))
    pipe(k, [(0.0, 0.13, 6.6), (0.02, 0.15, 4.0), (0.0, 0.16, 1.5)], 0.01, 4, INK, 'metal')
    bar(k, -0.1, 0.1, 0.13, 0.21, 1.35, 1.62, 0x6f736f, 0.012, 'body')


def boxpost(k):
    trunk(k, 0.09, 0.08, 2.3, TAR, n=8, seed=5)
    bar(k, -0.16, 0.16, 0.08, 0.26, 1.7, 2.14, 0xc9c5ba, 0.015)
    bar(k, -0.19, 0.19, 0.05, 0.3, 2.14, 2.17, 0x77756f, 0.006)
    turned(k, [(0.07, 0.262), (0.07, 0.29), (0.05, 0.3), (0.0001, 0.305)], 12, 0xd98a7a, 0, 1.92, axis='v')


def board_(k, u0, u1, v0, v1, y0, y1, col, i, to='body'):
    bar(k, u0, u1, v0, v1, y0 + 0.006 * (rnd(i) - 0.5), y1 + 0.006 * (rnd(i, 1) - 0.5), shade(col, 0.9 + 0.14 * rnd(i, 2)), 0.006, to)


def gate(k):
    """A white wooden gate, 3.2 m: four boards, a brace across, its two posts."""
    for s in (-1, 1): bar(k, s * 1.56 - 0.05, s * 1.56 + 0.05, -0.05, 0.05, -0.4, 1.28, shade(WHITE, 0.96), 0.012, along='y')
    for i, y in enumerate((0.3, 0.62, 0.92, 1.16)): board_(k, -1.52, 1.52, 0.05, 0.078, y - 0.05, y + 0.05, WHITE, i)
    for a, b in (((-1.48, 0.27), (0.0, 1.19)), ((0.0, 0.27), (1.48, 1.19))):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); n = (-(b[1] - a[1]) / l * 0.045, (b[0] - a[0]) / l * 0.045)
        q = [(a[0] + n[0], a[1] + n[1]), (b[0] + n[0], b[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (a[0] - n[0], a[1] - n[1])]
        poly(k, [(x, 0.1, y) for x, y in q], shade(WHITE, 0.95), (0, 1, 0)); poly(k, [(x, 0.028, y) for x, y in q], shade(WHITE, 0.8), (0, -1, 0))
        for i in range(4):
            p, r = q[i], q[(i + 1) % 4]
            m = ((p[0] + r[0]) / 2 - (a[0] + b[0]) / 2, 0, (p[1] + r[1]) / 2 - (a[1] + b[1]) / 2)
            poly(k, [(p[0], 0.028, p[1]), (r[0], 0.028, r[1]), (r[0], 0.1, r[1]), (p[0], 0.1, p[1])], shade(WHITE, 0.85), m)


def plank(k):
    """The pits' edge: thick planks end to end on short pegs, 4 m."""
    for i, u in enumerate((-1.95, -0.65, 0.65, 1.95)):
        for s in (-1, 1): bar(k, u - 0.03, u + 0.03, s * 0.045 - 0.018, s * 0.045 + 0.018, -0.25, 0.26, GREY, 0.005, along='y')
    board_(k, -2.0, -0.02, -0.026, 0.026, 0.02, 0.23, 0xc2b8a6, 3); board_(k, 0.0, 2.0, -0.026, 0.026, 0.02, 0.235, 0xb9ae9b, 5)


def pollard(k):
    """A roadside tree limewashed to a man's height and cut back to its knuckles, its first thin shoots on it."""
    lime, bark = LIME, 0x7d746a
    pipe(k, [(0, 0, -0.3), (0.01, 0.0, 0.2), (0.03, 0.01, 1.55)], [0.17, 0.12, 0.095], 9, lime)
    pipe(k, [(0.03, 0.01, 1.55), (0.05, -0.01, 2.3), (0.03, 0.02, 2.9)], [0.094, 0.085, 0.09], 9, bark)
    for i in range(6):
        a = 2 * math.pi * (i + 0.5 * rnd(i, 3)) / 6
        l, up = 0.45 + 0.35 * rnd(i, 4), 0.5 + 0.5 * rnd(i, 5)
        y0 = 2.55 + 0.35 * rnd(i, 6)
        p = [(0.04, 0.0, y0), (0.04 + l * 0.6 * math.cos(a), l * 0.6 * math.sin(a), y0 + up * 0.45), (0.04 + l * math.cos(a), l * math.sin(a), y0 + up)]
        pipe(k, p, [0.05, 0.038, 0.045], 6, bark)
        turned(k, [(0.0001, p[2][2] - 0.07), (0.065, p[2][2]), (0.05, p[2][2] + 0.06), (0.0001, p[2][2] + 0.085)], 7, shade(bark, 1.1), p[2][0], p[2][1])
        for j in range(5):
            b = a + 2.4 * (rnd(i * 7 + j, 7) - 0.5); s = 0.35 + 0.45 * rnd(i * 7 + j, 8)
            e = (p[2][0] + 0.45 * s * math.cos(b), p[2][1] + 0.45 * s * math.sin(b), p[2][2] + s)
            pipe(k, [p[2], e], [0.011, 0.004], 3, 0x8c7c62)
            for q in range(3):                                       # a few leaves, each two small faces
                t = 0.45 + 0.25 * q
                c = [p[2][x] + (e[x] - p[2][x]) * t for x in range(3)]
                w = 0.05 + 0.03 * rnd(i * 31 + j * 5 + q); g = (0x8fa277, 0x9cae80, 0x86996f)[(i + j + q) % 3]
                f = [(c[0] - w, c[1], c[2]), (c[0], c[1] + w * 0.5, c[2] + w), (c[0] + w, c[1], c[2] + 0.02), (c[0], c[1] - w * 0.5, c[2] - w * 0.8)]
                poly(k, f, g, (0.2, 0.6, 1)); poly(k, f, shade(g, 0.8), (-0.2, -0.6, -1))


def name(text):
    def unit(k):
        w = 0.22 * len(text) * 0.62 + 0.22
        for s in (-1, 1):
            bar(k, s * (w - 0.14) - 0.04, s * (w - 0.14) + 0.04, -0.075, -0.015, -0.45, 1.95, 0x8e8375, 0.008, along='y')
        for i in range(3): board_(k, -w, w, -0.014, 0.014, 1.3 + 0.19 * i, 1.487 + 0.19 * i, 0xe4dfd2, i + len(text))
        for y in (1.285, 1.87): bar(k, -w - 0.02, w + 0.02, -0.02, 0.024, y, y + 0.028, INK, 0.005)
        word(k, text, 0.42, 0.0, 0.0165, 1.585, INK)
    return unit


SPAN = 5.6
def cloth(k):
    """START-FINIŠ over the line: two braced poles and a strip of linen that sags between them, lettered on both sides."""
    for s in (-1, 1):
        pipe(k, [(s * SPAN, 0, -0.6), (s * (SPAN + 0.02), 0.01, 2.6), (s * (SPAN - 0.03), 0, 5.75)], [0.1, 0.09, 0.075], 9, shade(GREY, 1.05), ends=True)
        pipe(k, [(s * (SPAN + 1.7), 0, -0.3), (s * (SPAN + 0.07), 0, 3.3)], [0.07, 0.06], 7, TAR, ends=True)
        for y in (4.55, 5.5): pipe(k, [(s * SPAN, 0, y), (s * (SPAN - 0.55), 0, y - 0.05 - 0.02)], 0.01, 4, 0xa79a84)
    L, n = SPAN - 0.55, 36
    sag = lambda u: -0.07 - 0.16 * (1 - (u / L) ** 2)
    f = lambda u, t: 0.03 * math.sin(u * 2.3) * (1 - 0.5 * t)
    for g in (1, -1):
        for i in range(n):
            a, b = -L + 2 * L * i / n, -L + 2 * L * (i + 1) / n
            for t0, t1 in ((0, 0.5), (0.5, 1)):
                q = [(a, f(a, t0) + g * 0.004, 4.57 + 0.95 * t0 + sag(a)), (b, f(b, t0) + g * 0.004, 4.57 + 0.95 * t0 + sag(b)), (b, f(b, t1) + g * 0.004, 4.57 + 0.95 * t1 + sag(b)), (a, f(a, t1) + g * 0.004, 4.57 + 0.95 * t1 + sag(a))]
                poly(k, q, 0xe9e0cf if i % 7 else 0xe2d8c5, (0, g, 0), 'cloth')
        word(k, 'START - FINIŠ', 0.95, 0.0, 0.0, 5.05, 0x9c4a4a, g)
        # (the letters go with the linen: its sag and its folds)
        m = len(k.parts['paint'])
        for j in range(k.done, m):
            kind, qs, col, out = k.parts['paint'][j]
            k.parts['paint'][j] = (kind, [[(u, f(u, (y - 4.57) / 0.95) + g * 0.014, y + sag(u)) for u, v, y in q] for q in qs], col, out)
        k.done = m


def clothunit(k): k.done = 0; cloth(k)


def stand(k):
    """The judges' stand: a platform of planks at chest height with a railing, steps and a lean-to roof; a table, a bench, a bell."""
    W, D, H = 1.9, 1.15, 1.25
    for u in (-W, 0, W):
        for v in (-D, D): bar(k, u - 0.055, u + 0.055, v - 0.055, v + 0.055, -0.5, (3.55 if v > 0 else 3.2), 0xa99c87, 0.01, along='y')
    for v in (-D, D): bar(k, -W - 0.1, W + 0.1, v - 0.03, v + 0.03, H - 0.19, H - 0.03, 0x9c8f7b, 0.008)
    n = 14
    for i in range(n): u = -W - 0.08 + (2 * W + 0.16) * i / n; bar(k, u, u + (2 * W + 0.16) / n - 0.012, -D - 0.1, D + 0.1, H - 0.03, H, shade(0xb5a893, 0.9 + 0.16 * rnd(i, 9)), 0.004, along='v')
    for i, y in enumerate((H + 0.3, H + 0.62, H + 0.93)):
        board_(k, -W - 0.05, W + 0.05, D + 0.055, D + 0.08, y - 0.06, y + 0.06, WHITE, i + 9)
        for s in (-1, 1): bar(k, s * (W + 0.07) - 0.0125, s * (W + 0.07) + 0.0125, -D if s > 0 else -D, D, y - 0.06, y + 0.06, shade(WHITE, 0.95), 0.005, along='v')
    for i in range(6):                                                         # crossed laths under the floor, as on a dance stand
        u = -W + 2 * W * (i + 0.5) / 6
        for g in (-1, 1): pipe(k, [(u - g * 0.33, D + 0.04, 0.05), (u + g * 0.33, D + 0.04, H - 0.2)], 0.018, 4, 0xa59a88)
    a, b = (-D - 0.4, 3.18), (D + 0.45, 3.68)                                  # the roof: boards with tarred felt over them
    for (c, off, g) in ((0x5b5853, 0.05, 1), (0x9d917e, 0.0, -1)):
        poly(k, [(-W - 0.35, a[0], a[1] + off), (W + 0.35, a[0], a[1] + off), (W + 0.35, b[0], b[1] + off), (-W - 0.35, b[0], b[1] + off)], c, (0, -0.2 * g, g))
    bar(k, -W - 0.37, W + 0.37, b[0], b[0] + 0.03, b[1] - 0.09, b[1] + 0.07, WHITE, 0.005); bar(k, -W - 0.37, W + 0.37, a[0] - 0.03, a[0], a[1] - 0.09, a[1] + 0.07, shade(WHITE, 0.9), 0.005)
    for s in (-1, 1): k.parts['body'].append(('quads', [[(s * (W + 0.35), a[0], a[1] - 0.05), (s * (W + 0.35), b[0], b[1] - 0.05), (s * (W + 0.35), b[0], b[1] + 0.05), (s * (W + 0.35), a[0], a[1] + 0.05)]], WHITE, (s, 0, 0)))
    bar(k, -1.3, 1.0, 0.25, 0.75, H + 0.72, H + 0.76, 0xb9ac95, 0.006)           # table, bench, papers
    for u in (-1.2, 0.9):
        for v in (0.3, 0.7): bar(k, u - 0.03, u + 0.03, v - 0.03, v + 0.03, H, H + 0.72, 0x9a8d78, 0.005, along='y')
    bar(k, -1.2, 0.9, -0.35, -0.05, H + 0.42, H + 0.46, 0xa99c87, 0.006)
    for u in (-1.0, 0.7): bar(k, u - 0.03, u + 0.03, -0.33, -0.07, H, H + 0.42, 0x94876f, 0.005, along='y')
    for i, (u, v) in enumerate(((-0.9, 0.35), (-0.4, 0.42), (0.3, 0.36))): k.box('body', u, u + 0.21, v, v + 0.29, H + 0.761, H + 0.766 + 0.004 * i, 0xf1eee4)
    turned(k, [(0.11, H + 1.62), (0.1, H + 1.66), (0.07, H + 1.75), (0.055, H + 1.83), (0.0001, H + 1.85)], 12, 0xb89a5c, W - 0.35, D - 0.1, to='metal')
    pipe(k, [(W - 0.35, D - 0.1, H + 1.83), (W - 0.35, D - 0.1, H + 2.3)], 0.008, 4, INK, 'metal')
    for i in range(5): y = 0.25 * (i + 1); bar(k, -W - 1.35 + 0.25 * i, -W - 1.07 + 0.25 * i, -0.95, -0.25, y - 0.035, y, 0xa99c87, 0.004, along='v')
    for v in (-0.97, -0.23): pipe(k, [(-W - 1.3, v, -0.1), (-W - 0.1, v, H - 0.06)], 0.035, 4, 0x94876f)


def bale1(k, u, v, y, turn, i):
    """A bale off an old press: round at its edges, two strings drawn into it."""
    L, W, H = 0.42, 0.22, 0.34
    c, s = math.cos(turn), math.sin(turn)
    sec = [(-L, 0.03), (-L + 0.05, 0.0), (-0.2, 0.0), (-0.17, 0.018), (-0.14, 0.0), (0.14, 0.0), (0.17, 0.018), (0.2, 0.0), (L - 0.05, 0.0), (L, 0.03)]
    verts, faces, outs = [], [], []
    n = 8
    for j, (a, d) in enumerate(sec):
        for q in range(n):
            t = 2 * math.pi * (q + 0.5) / n
            x, z = math.copysign(abs(math.cos(t)) ** 0.35, math.cos(t)) * (W - d), math.copysign(abs(math.sin(t)) ** 0.35, math.sin(t)) * (H / 2 - d)
            r = 0.014 * (rnd(j * 13 + q, i) - 0.5)
            verts.append((u + a * c - (x + r) * s, v + a * s + (x + r) * c, y + H / 2 + z + r))
    for j in range(len(sec) - 1):
        for q in range(n):
            f = (j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q)
            m = [sum(verts[x][w] for x in f) / 4 for w in range(3)]
            faces.append(f); outs.append((-(s) * ((m[1] - v) * c - (m[0] - u) * s), c * ((m[1] - v) * c - (m[0] - u) * s), m[2] - y - H / 2))
    col = shade(STRAW, 0.92 + 0.14 * rnd(i, 11))
    k.parts['straw'].append(('smooth', (verts, faces, outs), col))
    for j, g in ((0, -1), (len(sec) - 1, 1)): poly(k, [verts[j * n + q] for q in range(n)], shade(col, 0.88), (g * c, g * s, 0), 'straw')


def bales(k):
    """Five to a length of 1.8 m: three in the foot's row, two over them."""
    for i, (u, v, y, t) in enumerate(((-0.88, 0.0, -0.02, 0.05), (0.0, 0.02, -0.02, -0.03), (0.88, -0.01, -0.02, 0.04), (-0.44, 0.0, 0.32, -0.06), (0.46, 0.02, 0.32, 0.05))): bale1(k, u, v, y, t, i)


def stone(k):
    """A road's own edge post of those years: concrete, limewashed, a black band under its slanted top."""
    bar(k, -0.07, 0.07, -0.07, 0.07, -0.4, 0.56, LIME, 0.015, along='y'); bar(k, -0.071, 0.071, -0.071, 0.071, 0.56, 0.7, INK, 0.015, along='y'); bar(k, -0.07, 0.07, -0.07, 0.07, 0.7, 0.8, LIME, 0.02, along='y')


P = ('body', 'metal', 'paint', 'cloth', 'straw')
UNITS = [(n, [n], f, P) for n, f in (
    ('pole', pole), ('tallpole', tallpole), ('wirepole', wirepole), ('horn', horn), ('boxpost', boxpost), ('gate', gate), ('plank', plank), ('pollard', pollard),
    ('linna', name('LINNA KURV')), ('jurioo', name('JÜRIÖÖ S KURV')), ('povvatu', name('PÕVVATU KURV')), ('vana', name('VANAMÕISA KURV')),
    ('cloth', clothunit), ('stand', stand), ('bales', bales), ('stone', stone))]

if __name__ == '__main__':
    S.main(UNITS, 'vanamoisa')
