"""Riga's own street furniture made in Blender: what src/world/props.js has for Riga alone (its kinds 66 to 80), and its lamp post in galvanised steel.

    /path/to/python-with-bpy tools/riga/blender/streetthings.py [--samples 48] [--only adpillar,terrace]       (5 s)

After street photographs of 2022 to 2026 (tools/riga/see.py; for looking at only): the lamp on a pole that the trams' and trolleybuses' wires
hang from (src/world/hel/rails.js draws the pole), the pale dome that hangs on a wire over the middle of a street, the Old Town's iron lantern on its scrolled bracket, the round grey
advertising pillar with a moulded cornice and a ball. The posters and the parcel lockers carry colours alone, no firm's name. Made with Tartu's own shapes
(tools/tartu/blender/street.py: the frame, the baked shade, the file's format), into public/data/riga/bake/street.bin; src/world/streetforms.js reads it on Riga's
pages beside Tartu's file. Seeded: the same input gives the same file.
"""
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
q = importlib.util.spec_from_file_location('tartu_street', os.path.join(HERE, '..', '..', 'tartu', 'blender', 'street.py'))
T = importlib.util.module_from_spec(q)
q.loader.exec_module(T)
T.OUT = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'public', 'data', 'riga', 'bake'))
turned, pipe, bar, loft, poly, shade, strip = T.turned, T.pipe, T.bar, T.loft, T.poly, T.shade, T.strip
SAGE, SAGED, GALV, IRON, CREAM = 0x8f9a96, 0x7d8784, 0x9aa0a8, 0x26262d, 0xf5ead9
sc = lambda a, r=1.0: (r * math.cos(a), r * math.sin(a))


def light(k):
    T.DARK = GALV
    T.light(k)


def polelamp(k):
    """The lamp of a street with wires over it, on the pole that holds them (src/world/hel/rails.js draws the pole): a sleeve round its top, an arm, a flat head."""
    turned(k, [(0.105, 6.28), (0.105, 6.42), (0.09, 6.46), (0.086, 8.5), (0.075, 8.56), (0.0001, 8.58)], 9, SAGE)
    turned(k, [(0.11, 7.9), (0.11, 8.02)], 9, SAGED)
    pipe(k, [(0, 0.05, 7.96), (0, 0.22, 8.62), (0, 0.7, 9.02), (0, 1.8, 9.18)], [0.046, 0.044, 0.04, 0.034], 8, SAGE)
    T.led_head(k, 1.8, 2.52, 0.14, 9.13, 0x7c8089)


def hung(k):
    """A dome of pale steel under a finned case, on the wire over the street."""
    turned(k, [(0.075, 7.36), (0.09, 7.33), (0.095, 7.2), (0.12, 7.17), (0.2, 7.09), (0.262, 7.0), (0.275, 6.955)], 16, 0x8d939c)
    turned(k, [(0.27, 6.955), (0.25, 6.985), (0.19, 7.05)], 16, 0xf2eee6)
    for i in range(8):
        c, s = sc(2 * math.pi * i / 8)
        poly(k, [(0.09 * c, 0.09 * s, 7.32), (0.125 * c, 0.125 * s, 7.3), (0.125 * c, 0.125 * s, 7.18), (0.09 * c, 0.09 * s, 7.18)], 0x767c86, (-s, c, 0))
        poly(k, [(0.09 * c, 0.09 * s, 7.32), (0.125 * c, 0.125 * s, 7.3), (0.125 * c, 0.125 * s, 7.18), (0.09 * c, 0.09 * s, 7.18)], 0x767c86, (s, -c, 0))
    pipe(k, [(0, 0, 7.36), (0, 0, 7.46)], 0.016, 6, 0x5d6068)
    bar(k, -0.05, 0.05, -0.02, 0.02, 7.44, 7.5, 0x5d6068)


def walllamp(k):
    """An iron lantern of six panes on a scrolled bracket: the wall is at v = 0."""
    k.box('body', -0.045, 0.045, 0.0, 0.022, 3.12, 3.86, IRON)
    for y in (3.1, 3.88): turned(k, [(0.0001, 0.0), (0.05, 0.004), (0.05, 0.02), (0.0001, 0.03)], 8, IRON, 0, y, axis='v')
    strip(k, [(0.02, 3.78), (0.2, 3.8), (0.42, 3.7), (0.55, 3.52), (0.62, 3.44)], [0.04, 0.034, 0.03, 0.028, 0.03], -0.012, 0.012, IRON)
    strip(k, [(0.02, 3.2), (0.16, 3.24), (0.3, 3.36), (0.36, 3.52), (0.3, 3.62), (0.2, 3.6), (0.17, 3.52), (0.22, 3.47)], [0.034, 0.03, 0.028, 0.026, 0.024, 0.02, 0.018, 0.014], -0.009, 0.009, IRON)
    V = 0.62
    turned(k, [(0.0001, 3.36), (0.03, 3.38), (0.02, 3.42), (0.05, 3.46), (0.1, 3.485), (0.105, 3.505)], 6, IRON, 0, V)
    for i in range(6):
        a = 2 * math.pi * i / 6
        c, s = sc(a)
        pipe(k, [(0.1 * c, V + 0.1 * s, 3.49), (0.165 * c, V + 0.165 * s, 3.88)], 0.0085, 4, IRON)
    turned(k, [(0.165, 3.86), (0.2, 3.875), (0.2, 3.895), (0.15, 3.96), (0.09, 4.03), (0.06, 4.05), (0.06, 4.09), (0.075, 4.1), (0.03, 4.15), (0.02, 4.2), (0.0001, 4.23)], 6, IRON, 0, V)


def adpillar(k):
    """The round advertising pillar: a plinth, bills on a drum, a moulded cornice, a low dome with a ball on it."""
    G, N = 0x6a6f7b, 28
    turned(k, [(0.7, -0.08), (0.7, 0.1), (0.665, 0.13), (0.655, 0.3), (0.63, 0.34), (0.61, 0.36)], N, G)
    turned(k, [(0.6, 0.35), (0.6, 2.62)], N, 0xefe7e6)
    bills = [(0.0, 0.92, 0.5, 2.45, 0xe8a6b4, 0xfdf4ee), (1.02, 0.78, 0.62, 1.75, 0x86c4c4, 0x3f6f86), (1.02, 0.78, 1.82, 2.5, 0xf6dcae, 0xb9718c), (1.95, 0.98, 0.48, 2.35, 0xa9a0d8, 0xf7ecf2), (3.06, 0.8, 0.7, 2.5, 0xf0c98e, 0x7d6fb8),
             (3.98, 0.9, 0.5, 1.9, 0xdfe6ee, 0xd98aa2), (5.0, 1.0, 0.55, 2.45, 0x7fa8cf, 0xfff3df)]
    for a0, wide, y0, y1, col, ink in bills:                                          # (a bill, a paler or darker field in it, two lines of something)
        def patch(b0, b1, z0, z1, c, r):
            n = max(2, round((b1 - b0) / 0.16))
            for i in range(n):
                p, q_ = b0 + (b1 - b0) * i / n, b0 + (b1 - b0) * (i + 1) / n
                (c0, s0), (c1, s1) = sc(p, r), sc(q_, r)
                poly(k, [(c0, s0, z0), (c1, s1, z0), (c1, s1, z1), (c0, s0, z1)], c, (c0 + c1, s0 + s1, 0))
        h = y1 - y0
        patch(a0, a0 + wide, y0, y1, col, 0.606)
        patch(a0 + 0.1, a0 + wide - 0.1, y0 + h * 0.36, y1 - h * 0.12, ink, 0.61)
        patch(a0 + 0.1, a0 + wide * 0.8, y0 + h * 0.2, y0 + h * 0.27, ink, 0.61)
        patch(a0 + 0.1, a0 + wide * 0.6, y0 + h * 0.09, y0 + h * 0.13, ink, 0.61)
    turned(k, [(0.6, 2.58), (0.63, 2.62), (0.64, 2.68), (0.69, 2.72), (0.76, 2.76), (0.78, 2.8), (0.78, 2.86), (0.72, 2.9), (0.66, 2.93), (0.62, 3.02), (0.5, 3.14), (0.33, 3.23), (0.2, 3.27), (0.12, 3.28), (0.1, 3.33)], N, G)
    turned(k, [(0.1, 3.3), (0.16, 3.36), (0.185, 3.45), (0.16, 3.54), (0.09, 3.61), (0.0001, 3.63)], 14, shade(G, 1.12))


def poster(k):
    D = 0x4a4d57
    k.box('body', -0.36, 0.36, -0.2, 0.2, -0.05, 0.03, D)
    loft(k, [(-0.07, 0.09, 0.03, 0.6, 0.02), (0.07, 0.09, 0.03, 0.6, 0.02)], D)
    loft(k, [(-0.075, 0.665, 0.55, 2.55, 0.03), (0.075, 0.665, 0.55, 2.55, 0.03)], D)
    for s in (-1, 1): bar(k, -0.6, 0.6, s * 0.075 - 0.006, s * 0.075 + 0.006, 2.44, 2.475, 0xc9ccd4, 0.002)


def locker(hexv, pale):
    def f(k):
        """Parcel lockers under a small roof: doors in three sizes, the screen in the coloured column."""
        L, H, Z = 1.3, 2.1, 0.3
        k.box('body', -L, L, -Z, Z, -0.05, 0.08, 0x5a5c66)
        loft(k, [(-Z, L, 0.08, H, 0.012), (Z - 0.012, L, 0.08, H, 0.012)], pale)
        cols = [-1.28, -0.78, -0.31, 0.31, 0.78, 1.28]
        for i in range(5):
            u0, u1 = cols[i] + 0.012, cols[i + 1] - 0.012
            if i == 2:
                k.box('body', u0, u1, Z - 0.012, Z + 0.004, 0.1, H - 0.02, hexv)
                k.box('body', -0.17, 0.17, Z + 0.004, Z + 0.012, 1.2, 1.46, 0x25262e); k.box('body', -0.13, 0.13, Z + 0.012, Z + 0.014, 1.235, 1.425, 0x9fd4dc)
                k.box('body', -0.13, 0.13, Z + 0.004, Z + 0.02, 1.0, 1.12, 0x3a3c46)
                continue
            n = [9, 6, 0, 5, 8][i]
            hs = [H * 0.96 / n] * n
            y = 0.1
            for j, h in enumerate(hs):
                k.box('body', u0, u1, Z - 0.012, Z, y + 0.008, y + h - 0.008, shade(pale, 1.0 if (i + j) % 5 else 0.97))
                k.box('body', u1 - 0.05, u1 - 0.02, Z, Z + 0.005, y + h / 2 - 0.03, y + h / 2 + 0.03, 0x8d909a)
                y += h
        loft(k, [(-Z - 0.03, L + 0.06, H, H + 0.12, 0.02), (Z + 0.3, L + 0.06, H + 0.05, H + 0.15, 0.02)], hexv)
    return f


def terrace(k):
    """A cafe's square umbrella over a table for four: canvas that sags between its ribs, a hanging edge, wooden slat chairs."""
    R_, y0, y1 = 1.5, 2.3, 2.92
    P = [(-R_, -R_), (R_, -R_), (R_, R_), (-R_, R_)]
    for i in range(4):
        a, b = P[i], P[(i + 1) % 4]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        at = lambda t, p, d=0.0: (p[0] * t, p[1] * t, y1 - (y1 - y0) * t ** 1.15 - d)
        top = [(0, 0, y1), at(0.5, a), at(1, a), at(0.5, m, 0.035), at(1, m, 0.05), at(0.5, b), at(1, b)]
        F = [(0, 1, 3), (0, 3, 5), (1, 2, 4, 3), (5, 3, 4, 6)]
        n = (m[0], m[1], 2.2)
        k.parts['body'].append(('smooth', (top, F, [n] * 4), CREAM))
        k.parts['body'].append(('smooth', ([(x, y, z - 0.006) for x, y, z in top], F, [(-n[0], -n[1], -2.2)] * 4), shade(CREAM, 0.78)))
        for p, q_ in ((top[2], top[4]), (top[4], top[6])):
            f = [p, q_, (q_[0], q_[1], q_[2] - 0.19), (p[0], p[1], p[2] - 0.19)]
            poly(k, f, shade(CREAM, 0.97), (m[0], m[1], 0)); poly(k, [(x * 0.996, y * 0.996, z) for x, y, z in f], shade(CREAM, 0.76), (-m[0], -m[1], 0))
        pipe(k, [(a[0] * 0.03, a[1] * 0.03, y1 - 0.1), (a[0] * 0.98, a[1] * 0.98, y0 - 0.0)], 0.011, 4, 0xb08c66)
    turned(k, [(0.025, 0.05), (0.025, y1)], 8, 0xc9a37c); turned(k, [(0.035, y1 - 0.05), (0.02, y1 + 0.05), (0.03, y1 + 0.08), (0.0001, y1 + 0.13)], 8, 0xb08c66)
    k.box('body', -0.28, 0.28, -0.28, 0.28, -0.04, 0.07, 0x8d8a92)
    for i in range(6): bar(k, -0.4, 0.4, -0.395 + i * 0.133, -0.27 + i * 0.133, 0.715, 0.745, shade(0xc79c74, (1, 0.95, 1.03, 0.97, 1.02, 0.94)[i]), 0.004)
    for u in (-0.34, 0.34):
        for v in (-0.34, 0.34): bar(k, u - 0.018, u + 0.018, v - 0.018, v + 0.018, -0.03, 0.715, 0x4a4650, 0.004, along='y')
    for s in (-1, 1):
        for i in range(4): bar(k, -0.2, 0.2, s * 0.78 - 0.18 + i * 0.09, s * 0.78 - 0.1 + i * 0.09, 0.435, 0.455, shade(0xb58a63, (1, 0.95, 1.04, 0.98)[i]), 0.004)
        for y in (0.6, 0.7, 0.8): bar(k, -0.2, 0.2, s * (1.0 + (y - 0.6) * 0.12) - 0.01, s * (1.0 + (y - 0.6) * 0.12) + 0.01, y, y + 0.07, 0xb58a63, 0.004)
        for u in (-0.2, 0.2):
            pipe(k, [(u, s * 0.6, -0.03), (u, s * 0.63, 0.44)], 0.012, 5, 0x4a4650)
            pipe(k, [(u, s * 1.0, -0.03), (u, s * 0.96, 0.44), (u, s * 1.04, 0.88)], 0.012, 5, 0x4a4650)
    # (Martin, 26 Dec 2026, of the Old Town: candles on the tables, blankets over the chairs)
    candle(k, 0.17, 0.09, 0.745)
    throw(k, 1, PLUM, 1.025); throw(k, -1, ROSE, 1.025)


FLAME = 0xfff0cf                                                    # (what shines of its own is the piece `lit`: src/world/streetforms.js draws it brighter than any light falls on it)
PLUM, MOSS, ROSE = 0x7a4a62, 0x6d7a52, 0xc77f86


def candle(k, u, v, y, r=0.042):
    """A candle in a glass jar on a table: the jar's amber body, the flame's light at its brim."""
    turned(k, [(r, y), (r * 1.08, y + 0.03), (r * 1.08, y + 0.052)], 7, 0xd98f58, u, v)
    turned(k, [(r * 1.02, y + 0.052), (r * 0.98, y + 0.085), (0.0001, y + 0.088)], 7, FLAME, u, v, to='lit')
    turned(k, [(0.0001, y + 0.085), (0.011, y + 0.1), (0.0001, y + 0.135)], 5, FLAME, u, v, to='lit')


def throw(k, s, hexv, back=1.0, top=0.885, seat=0.455):
    """A blanket folded over a chair's back and let down on its seat; s: which side of the table the chair stands on."""
    b = s * back
    strip(k, [(b - s * 0.05, seat + 0.05), (b - s * 0.035, 0.66), (b + s * 0.005, top + 0.02), (b + s * 0.03, top + 0.026), (b + s * 0.055, top - 0.01), (b + s * 0.05, 0.62)], [0.02, 0.018, 0.018, 0.018, 0.018, 0.016], -0.165, 0.165, hexv)
    strip(k, [(b + s * 0.052, 0.66), (b + s * 0.05, 0.605)], [0.024, 0.024], -0.165, 0.165, shade(hexv, 1.28))      # (a pale stripe along its hem, and a fringe)
    for i in range(9): bar(k, -0.16 + i * 0.0375, -0.145 + i * 0.0375, b + s * 0.05 - 0.004, b + s * 0.05 + 0.004, 0.57, 0.612, shade(hexv, 1.2), 0.0)


def rattan(k, v, face, hexv):
    """A round-backed cafe chair of woven cane: its seat at v, its back away from the table (face 1: the table lies towards +v)."""
    turned(k, [(0.0001, 0.44), (0.19, 0.44), (0.2, 0.455), (0.19, 0.47), (0.0001, 0.474)], 12, hexv, 0, v)
    b = v - face * 0.17
    arc = [(math.sin(a) * 0.205, v - face * (0.02 + math.cos(a) * 0.19)) for a in [math.radians(-88 + 176 * i / 8) for i in range(9)]]
    pipe(k, [(u, w, 0.66 + 0.2 * math.cos(math.radians(-80 + 160 * i / 8)) ** 0.5) for i, (u, w) in enumerate(arc)], 0.014, 5, shade(hexv, 0.72))
    for i in range(8):                                                               # (the back's weave: a sheet that follows the hoop)
        (u0, w0), (u1, w1) = arc[i], arc[i + 1]
        h = lambda q: 0.655 + 0.2 * math.cos(math.radians(-80 + 160 * q / 8)) ** 0.5
        q_ = [(u0, w0, 0.5), (u1, w1, 0.5), (u1, w1, h(i + 1)), (u0, w0, h(i))]
        m = ((u0 + u1) / 2, (w0 + w1) / 2 - v, 0)
        poly(k, q_, shade(hexv, (0.96, 1.04)[i % 2]), m); poly(k, [(a * 0.985, v + (c - v) * 0.985, y) for a, c, y in q_], shade(hexv, (1.02, 0.94)[i % 2]), (-m[0], -m[1], 0))
    for su in (-1, 1):
        for sv in (-1, 1): pipe(k, [(su * 0.13, v + sv * 0.12, 0.45), (su * 0.17, v + sv * 0.17, -0.03)], 0.011, 5, shade(hexv, 0.7))
    return b


def bistro(k):
    """Two cane chairs at a small round table with a candle and two glasses, a blanket over one of them: what stands along a lane's wall (the wall at v < 0: the chairs sit along it)."""
    turned(k, [(0.0001, 0.02), (0.2, 0.02), (0.21, -0.02), (0.21, -0.05)], 12, 0x35323c); pipe(k, [(0, 0, 0.0), (0, 0, 0.71)], 0.021, 7, 0x35323c)
    turned(k, [(0.29, 0.712), (0.305, 0.72), (0.305, 0.738), (0.295, 0.746), (0.0001, 0.746)], 16, 0xe9e2dc)
    turned(k, [(0.308, 0.716), (0.311, 0.73), (0.308, 0.744)], 16, 0xb58a4e)
    candle(k, 0.0, 0.02, 0.746)
    for u, v, c in ((0.13, 0.12, 0xb9566a), (-0.14, -0.11, 0xe9c07a)):                # (a glass of red and one of white)
        turned(k, [(0.03, 0.748), (0.004, 0.754), (0.004, 0.81)], 6, 0xd9dde2, u, v); turned(k, [(0.004, 0.81), (0.03, 0.835), (0.032, 0.862), (0.0001, 0.864)], 7, c, u, v); turned(k, [(0.032, 0.862), (0.028, 0.9)], 7, 0xdfe4ea, u, v)
    for s, c in ((1, 0xc08a5a), (-1, 0xc08a5a)): rattan(k, s * 0.58, -s, c)
    throw(k, 1, MOSS, 0.775, 0.8)


def menuboard(k):
    """A slate on two legs before a cafe's door: a cup drawn in chalk over the day's lines."""
    for s in (-1, 1):
        a, b = (s * 0.23, 0.0), (s * 0.03, 1.12)                                      # (v at the foot and at the hinge)
        at = lambda y, d=0.0: a[0] + (b[0] - a[0]) * y / b[1] + s * d
        strip(k, [(at(0.12), 0.12), (at(1.08), 1.08)], [0.016, 0.016], -0.27, 0.27, 0x2c3038)
        for u in (-0.29, 0.29): pipe(k, [(u, at(-0.03), -0.03), (u, at(1.14), 1.14)], 0.021, 4, 0x9c6b45)
        for y in (0.13, 1.1): pipe(k, [(-0.29, at(y), y), (0.29, at(y), y)], 0.02, 4, 0x9c6b45)
        ink = lambda u0, u1, y, h, c: poly(k, [(u0, at(y - h, 0.011), y - h), (u1, at(y - h, 0.011), y - h), (u1, at(y + h, 0.011), y + h), (u0, at(y + h, 0.011), y + h)], c, (0, s, 0.2))
        for u0, u1, y, h in ((-0.09, 0.07, 0.93, 0.045), (0.07, 0.11, 0.935, 0.02), (-0.12, 0.1, 0.868, 0.007)): ink(u0, u1, y, h, 0xf3efe6)
        for u in (-0.05, 0.03): ink(u - 0.006, u + 0.006, 1.005, 0.02, 0xf3efe6)
        for i, (w, c) in enumerate(((0.17, 0xf0b7a4), (0.2, 0xf3efe6), (0.14, 0xf3efe6), (0.19, 0xf3efe6), (0.12, 0xf5d58c))): ink(-w, w * 0.45, 0.74 - i * 0.105, 0.012, c); ink(w * 0.6, w * 0.95, 0.74 - i * 0.105, 0.012, c)


def tub(k):
    """Half a wine barrel with red geraniums, and what hangs over its rim."""
    import random
    r = random.Random(11)
    turned(k, [(0.27, -0.05), (0.285, 0.05), (0.325, 0.28), (0.33, 0.46), (0.3, 0.47), (0.29, 0.43), (0.0001, 0.43)], 14, 0x8a6446)
    for y, q in ((0.07, 0.292), (0.36, 0.332)): turned(k, [(q, y - 0.022), (q + 0.006, y - 0.02), (q + 0.008, y + 0.02), (q + 0.004, y + 0.022)], 14, 0x4d4a52)
    for i in range(46):
        a, d = r.random() * 2 * math.pi, 0.33 * math.sqrt(r.random())
        c, s = sc(a)
        over = d > 0.25 and i % 3 == 0
        h = (0.44 if over else 0.6 + 0.16 * (1 - (d / 0.33) ** 2)) + r.random() * 0.06
        w, t = 0.075 + 0.045 * r.random(), r.random() * 3
        u, v = c * d * 1.2, s * d * 1.2
        du, dv = math.cos(t) * w, math.sin(t) * w
        poly(k, [(u - du, v - dv, h - 0.05), (u + dv * 0.7, v - du * 0.7, h), (u + du, v + dv, h - 0.045), (u - dv * 0.7, v + du * 0.7, h - 0.02)], (0x55804f, 0x6d9a58, 0x47704a)[i % 3], (c * d * 1.6, s * d * 1.6, 0.6))
    for i in range(20):
        a, d = r.random() * 2 * math.pi, 0.32 * math.sqrt(r.random())
        c, s = sc(a, d)
        h = 0.68 + 0.17 * (1 - (d / 0.33) ** 2) + r.random() * 0.05
        turned(k, [(0.042, h), (0.03, h + 0.024), (0.0001, h + 0.03)], 5, (0xc9384a, 0xd9485a, 0xe0707c)[i % 3], c * 1.12, s * 1.12)


def planter(k):
    """A bowl of pale stone with a summer's flowers in it."""
    import random
    r = random.Random(7)
    turned(k, [(0.33, -0.05), (0.33, 0.06), (0.28, 0.1), (0.3, 0.14), (0.42, 0.27), (0.49, 0.44), (0.5, 0.5), (0.53, 0.51), (0.53, 0.56), (0.46, 0.56), (0.45, 0.5), (0.0001, 0.5)], 12, 0xc2bcc0)
    for i in range(34):                                                               # (leaves, then the heads of the flowers)
        a, d = r.random() * 2 * math.pi, 0.44 * math.sqrt(r.random())
        c, s = sc(a)
        h = 0.62 + 0.2 * (1 - (d / 0.44) ** 2) + r.random() * 0.07
        w, t = 0.1 + 0.06 * r.random(), r.random() * 3
        u, v = c * d * 1.12, s * d * 1.12
        du, dv = math.cos(t) * w, math.sin(t) * w
        g = (0x6f9a62, 0x86ae6c, 0x5d8a5c)[i % 3]
        poly(k, [(u - du, v - dv, h - 0.07), (u + dv * 0.6, v - du * 0.6, h), (u + du, v + dv, h - 0.05), (u - dv * 0.6, v + du * 0.6, h - 0.02)], g, (c * d, s * d, 1))
    for i in range(17):
        a, d = r.random() * 2 * math.pi, 0.45 * math.sqrt(r.random())
        c, s = sc(a, d)
        h = 0.7 + 0.2 * (1 - (d / 0.45) ** 2) + r.random() * 0.06
        turned(k, [(0.05, h), (0.032, h + 0.024), (0.0001, h + 0.028)], 5, (0xef9ab6, 0xf6d9e2, 0xc98ad0, 0xf7c98f)[i % 4], c * 1.1, s * 1.1)


UNITS = [('light', [0], light), ('polelamp', [66], polelamp), ('hung', [68], hung), ('walllamp', [69], walllamp), ('adpillar', [70], adpillar), ('poster', [71], poster),
         ('locker', [72], locker(0xf08a3c, 0xf1ede8)), ('terrace', [73], terrace, ('body', 'lit')), ('planter', [74], planter), ('bistro', [78], bistro, ('body', 'lit')), ('menuboard', [79], menuboard), ('tub', [80], tub), ('lockerred', [75], locker(0xc9384a, 0xf1ede8)), ('lockeryellow', [76], locker(0xf2c33e, 0xe9e7ec))]

if __name__ == '__main__':
    T.main(UNITS, 'street')
