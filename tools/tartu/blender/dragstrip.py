"""What stands on and beside the drag strip at Ülenurme, made in Blender (Martin, 28 Dec 2026: "perhaps revamp ülenurma drag strip
tarmac its lines and other items with blender and make it a notch nicer"): the start arch, the christmas tree, the cones,
the fence, the feather flags' poles, the tents, the finish and the eighth mile's posts, the timing beams. After his
photographs of the yearly drag there. (Its tarmac, rubber and lines are runway.py's.)

    /path/to/python-with-bpy tools/tartu/blender/dragstrip.py [--samples 48] [--only tree] (one unit: a file in /tmp to look at)

The shapes, the baked contact shade and the file are street.py's own (see its head); this one writes public/data/tartu/
bake/dragstrip.bin, set down by src/race/dragthings.js. A unit takes the room its plain shape took in src/race/
dragstrip.js: the lamps, the boards, the banner and what a car meets are placed there and stay where they are.
Frame: y up; what faces the cars on the line (arch, tree, posts) has u to their right and v towards them, the fence, a
flag and a tent have u along the strip.
"""
import math

import street as S
from street import bar, loft, pipe, poly, shade, turned

W = 0xffffff                                      # (the game's colour comes in here)
ALU, STEEL, INK, CLOTH, RUBBER = 0xb4b7bf, 0x8f939b, 0x2c2b2d, 0x3f3d41, 0x302f32
ORANGE, FOOT = 0xf0602a, 0xc4481c


# ------------------------------------------------------------------ cloth and trusses
def sheet(k, f, ns, nt, col, out, to='cloth', back=0.012):
    """Cloth: f(s, t) with s and t from 0 to 1 -> (u, v, y); looked at from `out`, its other side a hair behind it."""
    P = [[f(i / ns, j / nt) for i in range(ns + 1)] for j in range(nt + 1)]
    n = ns + 1
    L = math.sqrt(sum(x * x for x in out))
    for g in ((1, -1) if back else (1,)):
        off = 0 if g > 0 else back
        verts = [tuple(p[c] - out[c] / L * off for c in range(3)) for row in P for p in row]
        faces = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nt) for i in range(ns)]
        k.parts[to].append(('smooth', (verts, faces, [tuple(g * x for x in out)] * len(faces)), col if g > 0 else shade(col, 0.8)))


def folds(s, t, a, n, seed=0.0):
    """Creases of a hung cloth: gathers that lean a little and die out towards its ends."""
    q = s * n + 0.35 * math.sin(3.1 * t + seed) + seed
    return a * (0.6 * math.sin(2 * math.pi * q) + 0.4 * math.sin(2 * math.pi * (q * 1.73 + 0.4 * t) + seed)) * math.sin(math.pi * min(1, max(0, s))) ** 0.5


def truss_up(k, u, v, y0, y1, hu, hv, r=0.024, bay=0.55, to='metal', n=6):
    """A box truss standing up: four tubes, the zigzag between them on its four sides."""
    for a in (-1, 1):
        for b in (-1, 1): pipe(k, [(u + a * hu, v + b * hv, y0), (u + a * hu, v + b * hv, y1)], r, n, ALU, to)
    m = max(1, round((y1 - y0) / bay)); d = (y1 - y0) / m
    for i in range(m):
        g = 1 if i % 2 else -1
        for b in (-1, 1): pipe(k, [(u - g * hu, v + b * hv, y0 + i * d), (u + g * hu, v + b * hv, y0 + (i + 1) * d)], r * 0.5, 4, STEEL, to)
        for a in (-1, 1): pipe(k, [(u + a * hu, v - g * hv, y0 + i * d), (u + a * hu, v + g * hv, y0 + (i + 1) * d)], r * 0.5, 4, STEEL, to)


def truss_along(k, u0, u1, v, y, hv, hy, r=0.024, bay=0.6, to='metal'):
    for a in (-1, 1):
        for b in (-1, 1): pipe(k, [(u0, v + a * hv, y + b * hy), (u1, v + a * hv, y + b * hy)], r, 6, ALU, to, ends=True)
    m = max(1, round((u1 - u0) / bay)); d = (u1 - u0) / m
    for i in range(m + 1):
        for a in (-1, 1): pipe(k, [(u0 + i * d, v + a * hv, y - hy), (u0 + i * d, v + a * hv, y + hy)], r * 0.5, 4, STEEL, to)
        if i < m:
            g = 1 if i % 2 else -1
            for a in (-1, 1): pipe(k, [(u0 + i * d, v + a * hv, y - g * hy), (u0 + (i + 1) * d, v + a * hv, y + g * hy)], r * 0.5, 4, STEEL, to)
            pipe(k, [(u0 + i * d, v - g * hv, y + hy), (u0 + (i + 1) * d, v + g * hv, y + hy)], r * 0.5, 4, STEEL, to)


def bag(k, u, v, y, col=0x5a5148, turn=0.0, l=0.26, w=0.15, h=0.1):
    """A sandbag lying over a foot."""
    n, m, c, s = 10, 5, math.cos(turn), math.sin(turn)
    verts, faces, outs = [], [], []
    for j in range(m + 1):
        q = math.pi * j / m - math.pi / 2
        for i in range(n):
            a = 2 * math.pi * i / n
            x, z = math.cos(q) ** 0.6 * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)) * l, math.cos(q) ** 0.6 * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a)) * w
            verts.append((u + x * c - z * s, v + x * s + z * c, y + h / 2 + math.sin(q) * h / 2))
    for j in range(m):
        for i in range(n):
            f = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            p = [sum(verts[x][c_] for x in f) / 4 for c_ in range(3)]
            faces.append(f); outs.append((p[0] - u, p[1] - v, (p[2] - y - h / 2) * 4))
    k.parts['body'].append(('smooth', S.weld(verts, faces, outs), col))


# ------------------------------------------------------------------ the start arch (src/race/arch.js: a 12.4, tower 1.45 by 1.2, beam 4.3 to 5.9, 0.9 deep)
A, TW, TD, CL, BH, BD = 12.4, 1.45, 1.2, 4.3, 1.6, 0.9


def arch(k):
    top = CL + BH
    for s in (-1, 1):
        c = s * (A + TW / 2)
        # the tower: a truss on a steel plate, dark cloth laced round it from knee height up, the truss bare over it
        k.box('body', c - TW / 2 - 0.12, c + TW / 2 + 0.12, -TD / 2 - 0.12, TD / 2 + 0.12, -0.25, 0.03, 0x63666e)
        truss_up(k, c, 0, 0.02, top + 0.42, TW / 2 - 0.06, TD / 2 - 0.06, 0.03, 0.62)
        y0, y1 = 0.34, top + 0.02
        for a, b, w, d in ((0, 1, TW, TD), (0, -1, TW, TD), (1, 0, TD, TW), (-1, 0, TD, TW)):
            def f(q, t, a=a, b=b, w=w, d=d):
                x = (q - 0.5) * (w - 0.02)
                hang = 0.02 * math.sin(math.pi * t) * math.sin(math.pi * q)                                        # (drawn in between its lacings)
                z = d / 2 - 0.012 - hang + folds(q, t, 0.008, 3, a + 2 * b + s) - 0.012 * abs(math.sin(7 * math.pi * t)) * (1 - math.sin(math.pi * q))
                y = y0 + (y1 - y0) * t + (0.03 * math.cos(4 * math.pi * q) if t == 0 else 0)
                return (c + (x if b else a * z), b * z if b else x, y)
            sheet(k, f, 10, 14, CLOTH, (a, b, 0), back=0)
        for y in (0.42, 2.3, 4.2, 5.82):                      # straps round the cloth
            for b in (-1, 1): k.box('body', c - TW / 2, c + TW / 2, *sorted((b * (TD / 2 - 0.01), b * (TD / 2 + 0.006))), y, y + 0.05, 0x55565f)
            for a in (-1, 1): k.box('body', *sorted((c + a * (TW / 2 - 0.01), c + a * (TW / 2 + 0.006))), -TD / 2, TD / 2, y, y + 0.05, 0x55565f)
        for i, (du, dv, tn) in enumerate([(-0.5, 0.68, 0.1), (0.02, 0.7, -0.08), (0.52, 0.67, 0.14), (-0.3, -0.68, 0.06), (0.34, -0.69, -0.1)]): bag(k, c + du, dv, 0.02, (0x5d5a63, 0x57535a, 0x625c5c)[i % 3], tn)
    # the beam: cloth over its truss, both faces kept flat enough for the banner on them, eased round its edges
    for b in (-1, 1):
        def f(q, t, b=b):
            e = min(t, 1 - t)
            z = BD / 2 - 0.004 - 0.05 * max(0, 1 - e / 0.07) ** 2 - 0.004 * (1 + math.sin(2 * math.pi * (q * 17 + 0.6 * t)))
            return ((q - 0.5) * 2 * (A + 0.05), b * z, CL + BH * t)
        sheet(k, f, 48, 8, CLOTH, (0, b, 0), back=0)
    for y, o in ((CL, -1), (top, 1)):
        def f(q, t, y=y, o=o): return ((q - 0.5) * 2 * (A + 0.05), (t - 0.5) * (BD - 0.108), y + (0.0 if o > 0 else 0.035 * math.sin(math.pi * t) * (0.6 + 0.4 * math.sin(2 * math.pi * q * 9))))
        sheet(k, f, 40, 3, shade(CLOTH, 0.9), (0, 0, o), back=0)
    truss_along(k, -A - TW + 0.06, A + TW - 0.06, 0, top + 0.3, 0.26, 0.21, 0.028, 0.72)
    # lamps on the truss, looking down at the line, and small flags along its top
    for i in range(6):
        u = -A + 2.0 + i * (2 * A - 4.0) / 5
        pipe(k, [(u, 0.26, top + 0.3), (u, 0.46, top + 0.34)], 0.018, 5, INK, 'body')
        bar(k, u - 0.15, u + 0.15, 0.42, 0.58, top + 0.2, top + 0.47, INK, 0.03)
        poly(k, [(u - 0.12, 0.584, top + 0.225), (u + 0.12, 0.584, top + 0.225), (u + 0.12, 0.584, top + 0.445), (u - 0.12, 0.584, top + 0.445)], 0xf4e6cf, (0, 1, 0), 'lit')
    tones = [0xe9a9b6, 0xf0dcc0, 0xa9c4dc, 0xd9b4de, 0xb9dccb]
    for i in range(9):
        u, col = -A - TW / 2 + i * (2 * A + TW) / 8, tones[i % 5]
        pipe(k, [(u, 0, top + 0.5), (u, 0, top + 1.72)], [0.016, 0.011], 5, 0xd8d8de, 'metal')
        def f(q, t, u=u, i=i): return (u + 0.012 + q * 0.92, 0.09 * q * math.sin(5.2 * q + i * 1.3 + 0.8 * t), top + 1.14 + 0.54 * t - 0.09 * q * q - 0.03 * q * math.sin(4 * q + i))
        sheet(k, f, 10, 4, col, (0, 1, 0))


# ------------------------------------------------------------------ the christmas tree (its lamps are the game's: u ±0.16, their faces at v 0.135)
def tree(k):
    y0, y1 = 0.85, 2.75
    # the cloth over its tripod: a square tent of dark tarp, drawn in at the post, its hem lying on the tarmac in soft waves
    n, m = 48, 9
    verts, faces, outs = [], [], []
    for j in range(m + 1):
        t = j / m
        for i in range(n):
            a = 2 * math.pi * i / n
            sq = 0.67 / max(abs(math.cos(a)), abs(math.sin(a)))
            sq = min(sq, 0.86)                                                      # (its corners not sharp)
            r = 0.085 + (sq - 0.085) * (1 - t) ** 1.25
            r *= 1 + 0.05 * (1 - t) * math.sin(9 * a + 1.3 * math.sin(2 * a)) + 0.03 * math.sin(5 * a + 4 * t) * (1 - t)
            verts.append((r * math.cos(a), r * math.sin(a), 0.004 + 0.8 * t + (0.012 * (1 + math.sin(9 * a)) if j == 0 else 0)))
    for j in range(m):
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            faces.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)); outs.append((math.cos(a), math.sin(a), 0.7))
    k.parts['cloth'].append(('smooth', (verts, faces, outs), 0x3a383b))
    turned(k, [(0.1, 0.74), (0.1, 0.78), (0.0001, 0.785)], 14, 0x3b3c45)            # (the strap that ties it)
    bar(k, -0.05, 0.05, -0.05, 0.05, 0.6, 0.9, 0x55565f, 0.008, along='y')
    # the housing: a tray with eased edges, a dished front plate, ribs and a handle behind
    loft(k, [(-0.11, 0.3, y0 + 0.02, y1 - 0.02, 0.04), (-0.085, 0.33, y0, y1, 0.035), (0.1, 0.33, y0, y1, 0.035), (0.112, 0.322, y0 + 0.008, y1 - 0.008, 0.032)], INK)
    loft(k, [(0.105, 0.3, y0 + 0.03, y1 - 0.03, 0.03), (0.1165, 0.297, y0 + 0.033, y1 - 0.033, 0.03)], 0x2c2c35, caps=(False, True))
    for i in range(9): bar(k, -0.26, 0.26, -0.128, -0.1, y0 + 0.2 + i * 0.19, y0 + 0.235 + i * 0.19, 0x2a2b32, 0.006)
    pipe(k, [(-0.12, -0.1, 2.42), (-0.12, -0.2, 2.42), (0.12, -0.2, 2.42), (0.12, -0.1, 2.42)], 0.014, 6, STEEL)
    k.box('body', -0.004, 0.004, 0.115, 0.128, y0 + 0.06, y1 - 0.06, 0x5a5b66)      # (the rib between the two lanes' lamps)
    # each lamp's rim and hood
    d = -0.6
    for s in (-1, 1):
        w = s * 0.16
        for y in (3.22, 3.08):
            for g in (-1, 1): lamp(k, w + g * 0.07, y + d, 0.045, 0.05)
        for y, r in ((2.83, 0.085), (2.6, 0.085), (2.37, 0.085), (2.08, 0.1), (1.78, 0.085)): lamp(k, w, y + d, r, 0.085)
    # the board over it, its picture the game's (v 0.14, y 2.76 to 2.92)
    bar(k, -0.335, 0.335, 0.06, 0.134, 2.745, 2.935, INK, 0.012)
    for g in (-1, 1): bar(k, g * 0.24 - 0.012, g * 0.24 + 0.012, 0.03, 0.06, 2.7, 2.9, STEEL, 0.004, along='y')
    # its cable off behind, lying on the tarmac
    pipe(k, [(0.0, -0.1, 0.95), (0.03, -0.24, 0.8), (0.05, -0.5, 0.35), (0.1, -0.86, 0.022), (0.35, -1.3, 0.016), (0.2, -1.9, 0.016), (0.0, -2.6, 0.016)], 0.014, 5, 0x3c3a44)


def lamp(k, u, y, r, hood):
    n = 14
    P = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    R, r1, v0, v1 = r + 0.017, r + 0.002, 0.114, 0.143
    for i in range(n):
        (a, b), (c, e) = P[i], P[i + 1]
        o = (a + c, 0, b + e)
        k.poly('body', [[(u + R * a, v0, y + R * b), (u + R * c, v0, y + R * e), (u + R * c, v1, y + R * e), (u + R * a, v1, y + R * b)]], 0x3a3a44, o)
        k.poly('body', [[(u + R * a, v1, y + R * b), (u + R * c, v1, y + R * e), (u + r1 * c, v1, y + r1 * e), (u + r1 * a, v1, y + r1 * b)]], 0x4c4c58, (0, 1, 0))
        k.poly('body', [[(u + r1 * a, v0, y + r1 * b), (u + r1 * c, v0, y + r1 * e), (u + r1 * c, v1, y + r1 * e), (u + r1 * a, v1, y + r1 * b)]], 0x18181d, (-o[0], 0, -o[2]))
    m = 8
    for i in range(m):                                        # the hood: over its upper half, longest at the top
        a0, a1 = math.pi * (0.06 + 0.88 * i / m), math.pi * (0.06 + 0.88 * (i + 1) / m)
        l0, l1 = v1 + hood * math.sin(a0) ** 0.7, v1 + hood * math.sin(a1) ** 0.7
        q = [(u + R * math.cos(a0), v1, y + R * math.sin(a0)), (u + R * math.cos(a1), v1, y + R * math.sin(a1)), (u + R * math.cos(a1), l1, y + R * math.sin(a1)), (u + R * math.cos(a0), l0, y + R * math.sin(a0))]
        o = (math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2))
        k.poly('body', [q], 0x2b2b33, o)
        k.poly('body', [[(u + (x - u) * 0.97, v, y + (z - y) * 0.97) for x, v, z in q]], 0x17171b, tuple(-x for x in o))


# ------------------------------------------------------------------ a cone (src/race/dragcones.js: 0.9 m, foot 0.54 m square)
def cone(k):
    r = lambda y: 0.2 - 0.172 * (y - 0.07) / 0.83
    n = 12
    turned(k, [(0.232, 0.058), (0.222, 0.092), (0.206, 0.104), (r(0.125), 0.125), (r(0.325), 0.325)], n, ORANGE)
    turned(k, [(r(0.325), 0.325), (r(0.328) + 0.005, 0.329), (r(0.431) + 0.005, 0.431), (r(0.435), 0.435)], n, 0xf3f1ec)
    turned(k, [(r(0.435), 0.435), (r(0.515), 0.515)], n, ORANGE)
    turned(k, [(r(0.515), 0.515), (r(0.519) + 0.005, 0.519), (r(0.641) + 0.005, 0.641), (r(0.645), 0.645)], n, 0xf3f1ec)
    turned(k, [(r(0.645), 0.645), (r(0.88), 0.88), (0.026, 0.905), (0.013, 0.92), (0.0001, 0.922)], n, ORANGE)
    # the foot: a slab with cut corners, four pads under it, scuffed a little darker
    def ring8(h, c, y): return [(-h + c, -h, y), (h - c, -h, y), (h, -h + c, y), (h, h - c, y), (h - c, h, y), (-h + c, h, y), (-h, h - c, y), (-h, -h + c, y)]
    R = [ring8(0.262, 0.06, 0.012), ring8(0.27, 0.06, 0.026), ring8(0.262, 0.058, 0.05), ring8(0.246, 0.055, 0.062)]
    for a, b in zip(R, R[1:]):
        for i in range(8):
            q = [a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]]
            m = [sum(p[c] for p in q) / 4 for c in range(3)]
            k.poly('body', [q], FOOT, (m[0], m[1], 0.02))
    poly(k, R[-1], FOOT, (0, 0, 1)); poly(k, R[0], shade(FOOT, 0.6), (0, 0, -1))
    for a in (-1, 1):
        for b in (-1, 1): k.box('body', a * 0.2 - 0.04, a * 0.2 + 0.04, b * 0.2 - 0.04, b * 0.2 + 0.04, 0.0, 0.014, shade(FOOT, 0.55))


# ------------------------------------------------------------------ a panel of the fence, 3.5 m, its post at u 0 (the banner on it is the game's: v -0.04)
def fence(k):
    P = [(0.05, 0, 0.17), (0.05, 0, 1.9), (0.075, 0, 1.965), (0.14, 0, 1.99), (3.36, 0, 1.99), (3.425, 0, 1.965), (3.45, 0, 1.9), (3.45, 0, 0.17), (0.05, 0, 0.17)]
    pipe(k, P, 0.02, 6, ALU, 'metal')
    pipe(k, [(0.05, 0, 1.2), (3.45, 0, 1.2)], 0.013, 5, ALU, 'metal')
    for i in range(1, 17): pipe(k, [(0.05 + i * 0.2, 0, 0.17), (0.05 + i * 0.2, 0, 1.98)], 0.0075, 3, STEEL, 'metal')
    # its foot: a block of recycled rubber with the tube in it, a clamp to the next panel
    loft(k, [(-0.36, 0.1, 0, 0.09, 0.02), (-0.3, 0.115, 0, 0.13, 0.03), (0.3, 0.115, 0, 0.13, 0.03), (0.36, 0.1, 0, 0.09, 0.02)], 0x4a4952)
    for y in (0.55, 1.6): bar(k, -0.07, 0.075, -0.03, 0.03, y, y + 0.05, 0x6d7079, 0.006)
    # cable ties along the banner's upper edge
    for i in range(5): k.box('body', 0.18 + i * 0.78, 0.195 + i * 0.78, -0.052, 0.022, 1.1, 1.215, 0xe4e4e8)


# ------------------------------------------------------------------ a feather flag's pole (bend: src/race/dragthings.js has the same line for its cloth)
def bend(t): return 0.86 * max(0.0, (t - 0.72) / 0.28) ** 2.1


def feather(k):
    pipe(k, [(0, 0, 0.02), (0, 0, 1.2)], 0.021, 7, 0x3a3b44, 'metal')
    path = []
    for i in range(17):
        t = i / 16
        path.append((bend(t), 0, 1.2 + 3.4 * t - 0.16 * max(0, (t - 0.72) / 0.28) ** 3))
    pipe(k, path, [0.017 - 0.009 * i / 16 for i in range(17)], 6, 0x5a5b66, 'metal')
    for a in range(4):
        q = math.pi / 4 + a * math.pi / 2
        pipe(k, [(0, 0, 0.09), (0.2 * math.cos(q), 0.2 * math.sin(q), 0.05), (0.46 * math.cos(q), 0.46 * math.sin(q), 0.016)], 0.013, 5, STEEL, 'metal')
    turned(k, [(0.045, 0.02), (0.045, 0.16), (0.03, 0.2)], 8, INK)
    for i, (u, v, t) in enumerate([(0.02, 0.17, 0.1), (-0.04, -0.17, -0.2)]): bag(k, u, v, 0.03, (0x4f5260, 0x5a5563)[i], t, 0.24, 0.12, 0.09)


# ------------------------------------------------------------------ a pop-up tent, 2.9 m square, open towards the strip (v 0 the middle, -v the strip)
def tent(k):
    H, E = 1.45, 2.2
    for a in (-1, 1):
        for b in (-1, 1):
            bar(k, a * H - 0.024, a * H + 0.024, b * H - 0.024, b * H + 0.024, 0.02, E - 0.02, ALU, 0.007, 'metal', along='y')
            bar(k, a * H - 0.03, a * H + 0.03, b * H - 0.03, b * H + 0.03, 1.02, 1.1, INK, 0.007, along='y')
            k.box('body', a * H - 0.07, a * H + 0.07, b * H - 0.07, b * H + 0.07, 0, 0.018, 0x6d7079)
            bag(k, a * (H - 0.06), b * (H - 0.12), 0.018, 0x57565f, 0.3 * a * b, 0.2, 0.12, 0.13)
    for a in (-1, 1):                                          # the scissor frame under the edges
        for i in range(4):
            q0, q1 = -H + i * H / 2, -H + (i + 1) * H / 2
            for y0, y1 in ((1.82, 2.12), (2.12, 1.82)):
                pipe(k, [(q0, a * H, y0), (q1, a * H, y1)], 0.009, 4, ALU, 'metal')
                pipe(k, [(a * H, q0, y0), (a * H, q1, y1)], 0.009, 4, ALU, 'metal')
    # the roof: four panels drawn tight from the ridge to the eaves, hollow between
    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        def f(q, t, a=a, b=b):
            e = (H + 0.05) * (1 - t)
            x, z = (q - 0.5) * 2 * e, e
            sag = 0.12 * math.sin(math.pi * t) * (1 - 0.35 * abs(2 * q - 1) ** 2) + 0.03 * math.sin(math.pi * q) * math.sin(math.pi * t)
            y = E + 0.02 + 1.08 * t - sag
            return (x if b else a * z, b * z if b else x, y)
        sheet(k, f, 10, 8, W, (a, b, 1.0), 'canopy')
        def g(q, t, a=a, b=b):                                 # its valance, in scallops
            x, z = (q - 0.5) * 2 * (H + 0.05), H + 0.05 + 0.012 * math.sin(14 * q + a + b) * (1 - t)
            y = E + 0.02 - (1 - t) * (0.2 + 0.075 * abs(math.sin(math.pi * q * 6)) ** 0.7)
            return (x if b else a * z, b * z if b else x, y)
        sheet(k, g, 24, 2, shade(W, 0.94), (a, b, 0), 'canopy')
    # its back wall, hanging a little loose
    def f(q, t): return ((q - 0.5) * 2 * (H - 0.03), H + 0.01 + folds(q, t, 0.03, 5, 0.6) * (1 - 0.7 * t), 0.06 + (E - 0.1) * t)
    sheet(k, f, 22, 6, shade(W, 0.9), (0, -1, 0), 'canopy')
    # inside: a folding table with a cloth, timing papers and a flat case on it, two crates, a drum, an extinguisher
    k.box('body', -0.92, 0.92, -0.2, 0.5, 0.72, 0.75, 0xd9d6cf)
    def f(q, t): return ((q - 0.5) * 1.88, -0.215 - folds(q, t, 0.02, 6, 1.1) * (1 - t) - 0.02 * (1 - t), 0.1 + 0.655 * t)
    sheet(k, f, 24, 4, 0x4b5a78, (0, -1, 0), 'cloth')
    for a in (-1, 1): pipe(k, [(a * 0.82, 0.4, 0.02), (a * 0.82, 0.4, 0.72)], 0.014, 5, STEEL, 'metal')
    bar(k, -0.55, -0.12, 0.0, 0.3, 0.752, 0.772, 0x3b3d47, 0.006)
    poly(k, [(-0.54, 0.3, 0.775), (-0.13, 0.3, 0.775), (-0.13, 0.4, 1.03), (-0.54, 0.4, 1.03)], 0x33353f, (0, 1, 0))
    poly(k, [(-0.54, 0.292, 0.775), (-0.13, 0.292, 0.775), (-0.13, 0.392, 1.03), (-0.54, 0.392, 1.03)], 0x9fc4d6, (0, -1, 0.4), 'lit')
    for i, (u, v, c) in enumerate([(0.2, 0.05, 0xf1efe8), (0.36, 0.16, 0xe8e2d2), (0.62, 0.02, 0xf4c9b4)]): k.box('body', u, u + 0.21, v, v + 0.29, 0.752, 0.756 + 0.004 * i, c)
    for u, v, h, c in ((-1.12, 0.95, 0.34, 0x7a8f86), (-1.1, 0.96, 0.66, 0x8a7f97)): bar(k, u, u + 0.62, v - 0.2, v + 0.22, h - 0.32, h, c, 0.014)
    turned(k, [(0.28, 0.0), (0.29, 0.02), (0.28, 0.04), (0.28, 0.28), (0.292, 0.295), (0.28, 0.31), (0.28, 0.58), (0.292, 0.595), (0.28, 0.61), (0.28, 0.85), (0.292, 0.87), (0.27, 0.88), (0.265, 0.862), (0.0001, 0.862)], 16, 0x5f7794, 1.0, 1.0)
    turned(k, [(0.075, 0.02), (0.078, 0.05), (0.078, 0.4), (0.05, 0.46), (0.025, 0.48), (0.025, 0.53), (0.0001, 0.54)], 10, 0xc9474a, 1.18, -0.3)
    pipe(k, [(1.18, -0.3, 0.5), (1.24, -0.34, 0.46), (1.25, -0.36, 0.28)], 0.01, 5, INK)


# ------------------------------------------------------------------ the finish (its board: v 0.08, u ±1.3, y 3 to 3.65; the win light: v 0.05, y 4, r 0.2) and the eighth mile
def finishpost(k):
    truss_up(k, 0, -0.15, 0.03, 4.2, 0.1, 0.1, 0.018, 0.34)
    k.box('body', -0.42, 0.42, -0.42, 0.42, -0.05, 0.03, 0x63666e)
    for i, (u, v, t) in enumerate([(-0.24, 0.24, 0.5), (0.25, -0.2, 0.4), (0.24, 0.26, -0.6), (-0.25, -0.24, -0.4)]): bag(k, u, v, 0.03, (0x5d5a63, 0x57535a)[i % 2], t, 0.2, 0.13)
    # the board's frame and back
    k.box('body', -1.3, 1.3, 0.045, 0.074, 3.0, 3.65, 0x34343d)
    for y in (2.975, 3.65): bar(k, -1.33, 1.33, 0.035, 0.095, y, y + 0.028, ALU, 0.006, 'metal')
    for u in (-1.33, 1.302): bar(k, u, u + 0.028, 0.035, 0.095, 2.975, 3.678, ALU, 0.006, 'metal', along='y')
    for y in (3.14, 3.5): bar(k, -1.25, 1.25, -0.045, 0.045, y, y + 0.04, STEEL, 0.006, 'metal')
    # the win light's box: a deep round hood
    loft(k, [(-0.13, 0.2, 3.79, 4.21, 0.05), (-0.09, 0.25, 3.74, 4.26, 0.05), (0.03, 0.25, 3.74, 4.26, 0.05)], INK)
    n = 20
    P = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        (a, b), (c, e) = P[i], P[i + 1]
        v1 = lambda s: 0.1 + 0.12 * max(0, s + 0.2)
        for r, g, col in ((0.235, 1, 0x2b2b33), (0.206, -1, 0x17171b)): k.poly('body', [[(r * a, 0.03, 4 + r * b), (r * c, 0.03, 4 + r * e), (r * c, v1(e), 4 + r * e), (r * a, v1(b), 4 + r * b)]], col, (g * (a + c), 0, g * (b + e)))
        k.poly('body', [[(0.235 * a, v1(b), 4 + 0.235 * b), (0.235 * c, v1(e), 4 + 0.235 * e), (0.206 * c, v1(e), 4 + 0.206 * e), (0.206 * a, v1(b), 4 + 0.206 * b)]], 0x4c4c58, (0, 1, 0))
    # the timing eye on a low stand at its foot
    eye(k, 0.0, 0.6)


def eye(k, u, v, col=0x3a3b44):
    k.box('body', u - 0.1, u + 0.1, v - 0.09, v + 0.09, 0.0, 0.016, 0x6d7079)
    pipe(k, [(u, v, 0.01), (u, v, 0.14)], 0.013, 5, STEEL, 'metal')
    bar(k, u - 0.05, u + 0.05, v - 0.045, v + 0.045, 0.13, 0.22, col, 0.012)
    turned(k, [(0.024, u + 0.05), (0.024, u + 0.062), (0.0001, u + 0.064)], 8, 0xd2576a, v, 0.175, axis='u')


def eighth(k):
    pipe(k, [(0, 0, 0.0), (0, 0, 2.12)], 0.035, 8, ALU, 'metal', ends=True)
    turned(k, [(0.3, 0.0), (0.3, 0.05), (0.27, 0.075), (0.07, 0.085), (0.05, 0.16)], 14, 0x4a4952)
    k.box('body', -0.85, 0.85, 0.03, 0.054, 1.6, 2.02, 0x34343d)
    for y in (1.578, 2.02): bar(k, -0.875, 0.875, 0.022, 0.072, y, y + 0.022, ALU, 0.005, 'metal')
    for u in (-0.875, 0.853): bar(k, u, u + 0.022, 0.022, 0.072, 1.578, 2.042, ALU, 0.005, 'metal', along='y')


# ------------------------------------------------------------------ the start's timing beams beside a lane: two eyes on a flat rubber strip, 0.4 m apart, and their cable (v towards the cars)
def beam(k):
    bar(k, -0.09, 0.09, -0.3, 0.75, 0.0, 0.018, RUBBER, 0.008, along='v')
    for v in (0.0, 0.42): eye(k, 0.0, v)
    pipe(k, [(0.05, -0.28, 0.012), (0.1, -0.6, 0.012), (0.02, -1.1, 0.012)], 0.011, 5, 0x3c3a44)


P = ('metal', 'cloth', 'body', 'lit')
UNITS = [('arch', ['arch'], arch, P), ('tree', ['tree'], tree, P), ('cone', ['cone'], cone, P), ('fence', ['fence'], fence, P), ('feather', ['feather'], feather, P),
         ('tent', ['tent'], tent, P + ('canopy',)), ('finish', ['finish'], finishpost, P), ('eighth', ['eighth'], eighth, P), ('beam', ['beam'], beam, P)]

if __name__ == '__main__':
    S.main(UNITS, 'dragstrip')
