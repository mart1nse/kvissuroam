"""What stands on and by Tapa's tracks, made in Blender: three kinds of goods wagon (a tank, a covered hopper, an open one) and the electric train at the platform (its end car and its middle one) as units for
copies, u along the track, v across it, nought on the rails' tops, each with a form for afar; and a road crossing's half barrier with its lamps, its arm
up, u the way its driver looks, v to his right (src/world/tapa/rails.js sets them down). No operator's name or mark.

    /path/to/python-with-bpy tools/tapa/blender/rails.py
"""
import math
import sys

import numpy as np

import houses  # noqa: F401  (its first lines find Tallinn's tools)
from parts import PAINT, Kit, dim, hold, write
from station import disc, drum, text

DARK, BLACK, STEEL, WHITE = 0x4c4a4f, 0x37353b, 0x8d8f94, 0xe9e6de


def under(k, L):
    """What every wagon has: two bogies, the beam between them, couplers with their hoses, brake gear, steps at the ends."""
    h = L / 2
    for c in (-h + 2.4, h - 2.4):
        for a in (-0.925, 0.925):
            for o in (-1, 1):
                v = 0.76 * o; f = v + 0.07 * o; n = 14
                for i in range(n):
                    p, q = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; N = [(math.cos(p), 0.0, math.sin(p)), (math.cos(q), 0.0, math.sin(q))]
                    k._smooth('metal', [(c + a + 0.475 * N[0][0], v - 0.06 * o, 0.475 + 0.475 * N[0][2]), (c + a + 0.475 * N[0][0], f, 0.475 + 0.475 * N[0][2]), (c + a + 0.475 * N[1][0], f, 0.475 + 0.475 * N[1][2]), (c + a + 0.475 * N[1][0], v - 0.06 * o, 0.475 + 0.475 * N[1][2])], [N[0], N[0], N[1], N[1]], [tuple(0.45 for _ in range(3))] * 4)
                disc(k, 'metal', c + a, f, 0.475, 0.475, 0x86807c, o, n, 0.4); disc(k, 'metal', c + a, f - 0.02 * o, 0.475, 0.4, 0x5b5350, o, n)
            k.box('metal', c + a - 0.08, c + a + 0.08, -0.72, 0.72, 0.4, 0.55, BLACK, 'ns')
        for o in (-1, 1):
            v = 0.98 * o; a, b = sorted((v - 0.07, v + 0.07)); k.box('metal', c - 1.15, c + 1.15, a, b, 0.52, 0.72, DARK, ''); k.box('metal', c - 0.45, c + 0.45, a, b, 0.34, 0.52, DARK, ''); k.box('metal', c - 0.28, c + 0.28, a - 0.03, b + 0.03, 0.42, 0.8, dim(DARK, 0.85), '')
            for q in (-0.925, 0.925): k.box('metal', c + q - 0.15, c + q + 0.15, a - 0.03, b + 0.03, 0.36, 0.62, dim(DARK, 1.15), '')
        k.box('metal', c - 0.3, c + 0.3, -1.0, 1.0, 0.7, 0.95, DARK, '')
    k.box('metal', -h + 0.45, h - 0.45, -0.18, 0.18, 0.78, 1.1, DARK, ''); k.box('metal', -h + 0.4, -h + 0.55, -1.45, 1.45, 0.82, 1.14, DARK, ''); k.box('metal', h - 0.55, h - 0.4, -1.45, 1.45, 0.82, 1.14, DARK, '')
    for o in (-1, 1):
        k.box('metal', *sorted((o * (h - 0.4), o * (h + 0.02))), -0.13, 0.13, 0.86, 1.12, 0x5e5450, ''); k.box('metal', *sorted((o * (h - 0.06), o * (h + 0.16))), -0.2, 0.1, 0.88, 1.1, 0x6b5a50, '')
        k.tube('metal', [(o * (h - 0.35), 0.4, 0.95), (o * (h - 0.1), 0.42, 0.62), (o * (h + 0.1), 0.35, 0.8)], 0.025, BLACK, 5)
        for v in (-1.35, 1.35): k.tube('metal', [(o * (h - 0.5), v, 0.95), (o * (h - 0.5), v, 0.42), (o * (h - 0.95), v, 0.42), (o * (h - 0.95), v, 0.95)], 0.02, STEEL, 4)
    drum(k, 'metal', -1.2, -0.3, 0.55, 0.72, 0.18, DARK, 10, caps='az'); drum(k, 'metal', 0.4, 0.8, 0.5, 0.75, 0.13, DARK, 10, caps='az')


def ladder(k, u, v, y0, y1, w=0.42, along=True, col=STEEL):
    P = (lambda a, y: (u + a, v, y)) if along else (lambda a, y: (u, v + a, y))
    for a in (-w / 2, w / 2): k.tube('metal', [P(a, y0), P(a, y1)], 0.018, col, 4)
    for i in range(round((y1 - y0) / 0.32)): y = y0 + 0.16 + 0.32 * i; k.tube('metal', [P(-w / 2, y), P(w / 2, y)], 0.012, col, 3)


def cistern():
    """A tank for oil: the barrel in its copy's own colour, a band underneath gone dark, the walk and the dome on top."""
    L = 12.0; k = Kit(0.0, 201); under(k, L); R, Y = 1.5, 2.78; e = L / 2 - 0.75
    drum(k, 'metal', -e, e, 0, Y, R, PAINT, 26)
    for o in (-1, 1):                                                  # (the dished ends)
        for (r0, d0), (r1, d1) in zip(((R, 0), (R * 0.86, 0.2), (R * 0.55, 0.36)), ((R * 0.86, 0.2), (R * 0.55, 0.36), (0.0, 0.42))): drum(k, 'metal', *((e + d0, e + d1) if o > 0 else (-e - d1, -e - d0)), 0, Y, r0 if o > 0 else r1, PAINT, 20, r1 if o > 0 else r0)
        k.box('metal', *sorted((o * (e - 1.5), o * (e - 0.9))), -1.2, 1.2, 1.08, 1.75, DARK, 'b')
        drum(k, 'metal', *sorted((o * (e - 1.3), o * (e - 1.12))), 0, Y, R + 0.025, DARK, 26, caps='az')
    drum(k, 'metal', -2.6, 2.6, 0, Y, R + 0.012, dim(BLACK, 1.1), 10, a0=-math.pi * 0.86, a1=-math.pi * 0.14)      # (what ran down it)
    k.lathe('metal', 0, 0, [(0.42, Y + R - 0.06), (0.42, Y + R + 0.22), (0.36, Y + R + 0.26)], STEEL, 14); k.lathe('metal', 1.0, 0, [(0.1, Y + R - 0.03), (0.1, Y + R + 0.2)], STEEL, 8)
    for v in (-0.62, 0.62): k.box('metal', -1.5, 1.5, v - 0.2, v + 0.2, Y + R - 0.08, Y + R - 0.03, STEEL, '')
    for v in (-0.84, 0.84): k.tube('metal', [(-1.5, v, Y + R - 0.05), (-1.5, v, Y + R + 0.6), (1.5, v, Y + R + 0.6), (1.5, v, Y + R - 0.05)], 0.018, STEEL, 4)
    for v in (-1.53, 1.53): ladder(k, 0, v, 1.1, Y + R - 0.35)
    for v, o in ((-1.512, -1), (1.512, 1)):
        for i in range(5): u = 2.6 + 0.24 * i; k.face('plaster', [(u, v, Y - 0.12), (u + 0.13, v, Y - 0.12), (u + 0.13, v, Y + 0.12), (u, v, Y + 0.12)], WHITE, (0, o, 0), lit=True)          # (where its number is)
    k.shade(1.0, 24, 0.7); return k


def hopper():
    """A covered hopper for grain: leaning ends, ribs down its sides, a row of hatches along the walk on top, its chutes below."""
    L = 14.6; k = Kit(0.0, 202); under(k, L); h = L / 2 - 0.5; W, W1 = 1.58, 1.3; Y0, Y1, Y2 = 1.55, 4.1, 4.55; IN = 1.7
    for o in (-1, 1):
        k.face('metal', [(-h + IN, o * W, Y0), (h - IN, o * W, Y0), (h, o * W, Y0 + 1.5), (h, o * W, Y1), (-h, o * W, Y1), (-h, o * W, Y0 + 1.5)], PAINT, (0, o, 0))
        k.face('metal', [(-h, o * W, Y1), (h, o * W, Y1), (h - 0.05, o * 0.45, Y2), (-h + 0.05, o * 0.45, Y2)], PAINT, (0, o * 0.4, 1))
        k.face('metal', [(o * (h - IN), -W, Y0), (o * (h - IN), W, Y0), (o * h, W, Y0 + 1.5), (o * h, -W, Y0 + 1.5)], PAINT, (o, 0, -1)); k.face('metal', [(o * h, -W, Y0 + 1.5), (o * h, W, Y0 + 1.5), (o * h, W, Y1), (o * h, 0.45, Y2), (o * h, -0.45, Y2), (o * h, -W, Y1)], PAINT, (o, 0, 0))
        for i in range(12):
            u = -h + 0.15 + (2 * h - 0.3) * i / 11; y0 = Y0 + max(0.0, (abs(u) - (h - IN)) / IN * 1.5); a, b = sorted((o * W, o * (W + 0.07))); k.box('metal', u - 0.05, u + 0.05, a, b, y0, Y1, PAINT, '')
        a, b = sorted((o * W, o * (W + 0.09))); k.box('metal', -h, h, a, b, Y1 - 0.12, Y1 + 0.02, PAINT, ''); k.box('metal', -h + IN, h - IN, a, b, Y0 - 0.05, Y0 + 0.1, dim(STEEL, 0.9), '')
        for i in range(6): u = 1.2 + 0.24 * i; k.face('plaster', [(u, o * (W + 0.005), 3.0), (u + 0.13, o * (W + 0.005), 3.0), (u + 0.13, o * (W + 0.005), 3.25), (u, o * (W + 0.005), 3.25)], WHITE, (0, o, 0), lit=True)
        k.box('metal', *sorted((o * (h - 0.05), o * (h - 0.35))), -1.3, 1.3, 1.1, 1.18, STEEL, ''); ladder(k, o * (h + 0.06), 0.9, 1.2, Y2 + 0.05, along=False)
        for v in (-1.2, 1.2): k.tube('metal', [(o * (h - 0.1), v, 1.12), (o * (h - 0.1), v, Y0 + 1.55)], 0.05, DARK, 5)
    k.face('metal', [(-h, -0.45, Y2), (h, -0.45, Y2), (h, 0.45, Y2), (-h, 0.45, Y2)], PAINT, (0, 0, 1)); k.box('metal', -h, h, 0.52, 0.95, Y2 + 0.06, Y2 + 0.1, STEEL, '')
    for u in (-4.6, -1.5, 1.5, 4.6): k.lathe('metal', u, 0, [(0.4, Y2 - 0.02), (0.4, Y2 + 0.16), (0.32, Y2 + 0.22)], dim(STEEL, 1.1), 12)
    for u in (-3.6, -1.2, 1.2, 3.6):
        for o in (-1, 1): k.face('metal', [(u - 1.1, o * 1.4, Y0), (u + 1.1, o * 1.4, Y0), (u + 0.5, o * 0.75, 0.95), (u - 0.5, o * 0.75, 0.95)], DARK, (0, o, -0.6)); k.face('metal', [(u + o * 1.1, -1.4, Y0), (u + o * 1.1, 1.4, Y0), (u + o * 0.5, 0.75, 0.95), (u + o * 0.5, -0.75, 0.95)], DARK, (o, 0, -0.6))
    k.shade(1.0, 24, 0.7); return k


def gondola():
    """An open wagon: ribbed steel sides, a load of ballast or logs is not to be seen from the road: a dark heap a little under its rim."""
    L = 13.9; k = Kit(0.0, 203); under(k, L); h = L / 2 - 0.55; W = 1.5; Y0, Y1 = 1.12, 3.35
    for o in (-1, 1):
        k.face('metal', [(-h, o * W, Y0), (h, o * W, Y0), (h, o * W, Y1), (-h, o * W, Y1)], PAINT, (0, o, 0)); k.face('metal', [(-h, o * (W - 0.05), 2.4), (h, o * (W - 0.05), 2.4), (h, o * (W - 0.05), Y1), (-h, o * (W - 0.05), Y1)], 0x6a5a52, (0, -o, 0))
        a, b = sorted((o * W, o * (W + 0.1))); [k.box('metal', u - 0.07, u + 0.07, a, b, Y0 + 0.02, Y1 - 0.1, PAINT, '') for u in np.linspace(-h + 0.08, h - 0.08, 9)]
        a, b = sorted((o * (W - 0.06), o * (W + 0.12))); k.box('metal', -h, h, a, b, Y1 - 0.12, Y1 + 0.04, PAINT, ''); k.box('metal', -h, h, a, b, Y0 - 0.12, Y0 + 0.06, dim(DARK, 1.1), '')
        for y in (1.85, 2.6): a, b = sorted((o * W, o * (W + 0.03))); k.box('metal', -h, h, a, b, y - 0.04, y + 0.04, PAINT, '')
        k.face('metal', [(o * h, -W, Y0), (o * h, W, Y0), (o * h, W, Y1), (o * h, -W, Y1)], PAINT, (o, 0, 0)); k.face('metal', [(o * (h - 0.05), -W, 2.4), (o * (h - 0.05), W, 2.4), (o * (h - 0.05), W, Y1), (o * (h - 0.05), -W, Y1)], 0x6a5a52, (-o, 0, 0))
        a, b = sorted((o * h, o * (h + 0.09))); k.box('metal', a, b, -W, W, Y1 - 0.12, Y1 + 0.04, PAINT, ''); [k.box('metal', a, b, v - 0.06, v + 0.06, Y0, Y1 - 0.1, PAINT, '') for v in (-0.75, 0.75)]; [k.box('metal', a, b, -W, W, y - 0.05, y + 0.05, PAINT, '') for y in (1.85, 2.6)]
        ladder(k, o * (h - 0.35), o * (W + 0.13), 0.6, Y1 - 0.1, 0.36)
        for i in range(5): u = -4.4 + 0.24 * i; k.face('plaster', [(u, o * (W + 0.006), 2.0), (u + 0.13, o * (W + 0.006), 2.0), (u + 0.13, o * (W + 0.006), 2.25), (u, o * (W + 0.006), 2.25)], WHITE, (0, o, 0), lit=True)
    rnd = np.random.default_rng(3); n, m = 15, 5; H = 2.55 + rnd.uniform(-0.12, 0.12, (n, m)) + 0.45 * np.cos(np.linspace(-1.2, 1.2, m))[None, :] * (0.7 + 0.3 * np.sin(np.linspace(0, 9, n))[:, None]); U, V = np.linspace(-h + 0.05, h - 0.05, n), np.linspace(-W + 0.05, W - 0.05, m)
    for i in range(n - 1):
        for j in range(m - 1): k.face('rubble', [(U[i], V[j], H[i, j]), (U[i + 1], V[j], H[i + 1, j]), (U[i + 1], V[j + 1], H[i + 1, j + 1]), (U[i], V[j + 1], H[i, j + 1])], 0x9a928c, (0, 0, 1), lit=True)
    k.shade(1.0, 24, 0.7); return k


def afar(L, body):
    """A wagon past some 70 m: its body, the dark under it, the wheels as four blocks."""
    k = Kit(0.0, 210); h = L / 2; body(k); k.box('metal', -h + 0.4, h - 0.4, -1.2, 1.2, 0.8, 1.12, DARK, '')
    for c in (-h + 2.4, h - 2.4): k.box('metal', c - 1.3, c + 1.3, -0.95, 0.95, 0.1, 0.8, DARK, 'b')
    k.shade(1.0, 12, 0.7); return k


def barrier():
    hold(1.0); k = Kit(0.0, 220); V, RED = 0.0, 0xc2323a
    k.box('concrete', -0.35, 0.35, -0.35, 0.35, -0.6, 0.12, 0xb9b3aa, 'b'); k.box('metal', -0.24, 0.24, -0.22, 0.22, 0.12, 1.15, 0xe6e4e0, ''); k.box('metal', -0.26, 0.26, -0.24, 0.24, 1.15, 1.2, STEEL, '')
    k.tube('metal', [(-0.05, 0.42, 0.0), (-0.05, 0.42, 3.55)], 0.055, STEEL, 8); k.box('concrete', -0.25, 0.15, 0.24, 0.62, -0.5, 0.06, 0xb9b3aa, 'b')
    # (the lamps' board to the driver, u against his way: two red over a white one, then the slanted cross)
    k.box('paint', -0.14, -0.1, 0.0, 0.84, 2.0, 2.72, WHITE, ''); k.box('paint', -0.155, -0.14, 0.04, 0.8, 2.04, 2.68, 0x2c2b31, '')
    for v, y, c in ((0.22, 2.48, 0x8c2b31), (0.62, 2.48, 0x8c2b31), (0.42, 2.2, 0xe9e6de)): drum(k, 'paint', -0.3, -0.155, v, y, 0.115, 0x2c2b31, 12); k.face('paint', [(-0.165, v + 0.1 * math.cos(2 * math.pi * i / 12), y + 0.1 * math.sin(2 * math.pi * i / 12)) for i in range(12)], c, (-1, 0, 0), lit=True)
    for o in (-1, 1):
        d = (0.52, 0.2 * o); e = (-0.11 * o * 0.35, 0.11)
        for a, b, c in ((-1, -0.42, RED), (-0.42, 0.42, WHITE), (0.42, 1, RED)):
            P = lambda t, w: (-0.12 - 0.012 * (o > 0), 0.42 + d[0] * t + e[0] * w * 0.7, 3.1 + d[1] * t + e[1] * w * 0.7)
            k.face('paint', [P(a, -1), P(b, -1), P(b, 1), P(a, 1)], c, (-1, 0, 0), lit=True); k.face('paint', [(q[0] + 0.02, q[1], q[2]) for q in (P(a, -1), P(b, -1), P(b, 1), P(a, 1))], STEEL, (1, 0, 0))
    # (the arm, up: over the road when it is down, to the driver's left)
    a0 = math.radians(82); c, s = math.cos(a0), math.sin(a0); L = 4.8
    for i in range(12):
        t0, t1 = 0.2 + (L - 0.2) * i / 12, 0.2 + (L - 0.2) * (i + 1) / 12; k.bar('paint', (0.3, -0.05 - c * t0, 1.0 + s * t0), (0.3, -0.05 - c * t1, 1.0 + s * t1), 0.05, 0.11, RED if i % 2 else WHITE)
    k.bar('metal', (0.3, -0.05, 1.0), (0.3, -0.05 + c * 0.7, 1.0 - s * 0.7), 0.05, 0.1, STEEL); k.box('metal', 0.24, 0.36, -0.22, 0.42, 0.2, 0.42, DARK, '')
    k.shade(1.0, 24, 0.7); return k


CARROT, SILVER, INK, W = 0xe9743a, 0xd9dadc, 0x2b2a31, 1.7
# (its outline from the sill up: height, and the half width as a share of W; then what each height of its nose reaches to, from the nose's tip)
RING = [(0.72, 0.965), (1.25, 1.0), (1.72, 1.0), (2.0, 1.0), (3.0, 0.99), (3.32, 0.975), (3.72, 0.9), (4.0, 0.72), (4.14, 0.38), (4.18, 0.0)]
NOSE = [0.12, 0.0, 0.1, 0.22, 0.98, 1.3, 1.75, 2.15, 2.4, 2.5]


def body(k, L, nose, fine=True):
    """The train's shell: carrot orange, a dark band of windows down its sides that runs round its nose as the windscreen, a silver top."""
    h, ring = L / 2, RING if fine else [RING[i] for i in (0, 3, 4, 6, 9)]; tip = [NOSE[RING.index(r)] for r in ring]; side = (1.3, 0.75, 0.35, 0.1, 0.0) if fine else (1.0, 0.0)
    row = lambda i, o: [(-h, o * W * ring[i][1], ring[i][0])] + ([(h - tip[i] - d, o * W * ring[i][1] * (0.7 + 0.3 * math.sin(math.pi / 2 * d / side[0])), ring[i][0]) for d in side] + [(h - tip[i] + 0.1 * (ring[i][0] < 3.5), 0.0, ring[i][0])] if nose else [(h, o * W * ring[i][1], ring[i][0])])
    for o in (-1, 1):
        rows = [row(i, o) for i in range(len(ring))]
        for i in range(len(ring) - 1):
            y = (ring[i][0] + ring[i + 1][0]) / 2
            for j in range(len(rows[0]) - 1):
                q = [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]; front = nose and j >= len(side) - (2 if fine else 1)
                if q[2] == q[3]: q = q[:3]
                m = np.mean(q, axis=0); n = (max(0.0, m[0] - (h - 2.6)) * 1.0 if nose and j else 0.0, o * (1.0 if y < 3.6 else 0.35) * (0.25 if front else 1.0), 0.0 if y < 3.2 else 0.5 if y < 3.8 else 1.4)
                k.face('metal', q, INK if 2.0 < y < 3.0 or (front and 2.0 < y < 3.9) else CARROT if y < 3.2 else SILVER if y < 3.8 else 0x6d6c73, n)
    if not nose: k.face('metal', [(h, v, y) for v, y in ((-1.5, 0.75), (1.5, 0.75), (1.5, 3.9), (-1.5, 3.9))], INK, (1, 0, 0))
    k.face('metal', [(-h, v, y) for v, y in ((-1.5, 0.75), (1.5, 0.75), (1.5, 3.9), (-1.5, 3.9))], INK, (-1, 0, 0)); k.face('metal', [(-h, -1.6, 0.72), (h - 0.3, -1.6 + 0.4 * nose, 0.72), (h - 0.3, 1.6 - 0.4 * nose, 0.72), (-h, 1.6, 0.72)], DARK, (0, 0, -1))


def dress(k, L, nose, doors, axles):
    """Its doors, panes, skirts, wheels and what stands on its roof."""
    h = L / 2; ends = h - 2.9 if nose else h - 0.5
    for o in (-1, 1):
        def pane(u0, u1, y0, y1, col, out=0.008, part='metal', lit=False): k.face(part, [(u0, o * (W + out), y0), (u1, o * (W + out), y0), (u1, o * (W + out), y1), (u0, o * (W + out), y1)], col, (0, o, 0), lit=lit)
        for u in doors:
            pane(u - 0.72, u + 0.72, 0.8, 3.02, INK, 0.006); pane(u - 0.66, u - 0.02, 0.86, 2.97, SILVER, 0.014); pane(u + 0.02, u + 0.66, 0.86, 2.97, SILVER, 0.014)
            for a in (-0.34, 0.34): pane(u + a - 0.2, u + a + 0.2, 1.5, 2.75, 0x4d5563, 0.02, 'glass')
        u = -h + 0.5
        for e in [d - 0.95 for d in doors] + [ends]:
            n = max(1, round((e - u) / 1.75)); w = (e - u) / n
            for i in range(n): pane(u + w * i + 0.05, u + w * (i + 1) - 0.05, 2.06, 2.94, 0x4d5563, 0.01, 'glass')
            u = e + 1.9
        pane(-h, ends + 0.6, 1.25, 1.33, SILVER, 0.006, lit=True)
        a, b = sorted((o * 1.45, o * 1.6)); free = sorted(axles); u = -h + 0.1
        for c in free + [None]:
            e = (c - 0.75 if c is not None else h - 0.75 if nose else h - 0.1)
            if e - u > 0.8: k.box('metal', u, e, a, b, 0.32, 0.74, 0x57555d, 't')
            u = c + 0.75 if c is not None else e
        for c in axles:
            v = 0.76 * o; f = v + 0.07 * o; disc(k, 'metal', c, f, 0.43, 0.43, 0x86807c, o, 14, 0.36); disc(k, 'metal', c, f - 0.015 * o, 0.43, 0.36, 0x5b5350, o, 14)
            a1, b1 = sorted((v + 0.1 * o, v + 0.26 * o)); k.box('metal', c - 0.62, c + 0.62, a1, b1, 0.46, 0.74, DARK, 't')
    for c in axles: k.box('metal', c - 0.6, c + 0.6, -0.7, 0.7, 0.3, 0.72, BLACK, 't')
    k.box('metal', -h - 0.32, -h + 0.02, -1.35, 1.35, 0.85, 3.75, INK, '')                                       # (the bellows between two cars)
    for u0, u1, w, y in ((-h + 0.8, -h + 3.4, 1.0, 4.5), (-h + 4.0, -h + 5.2, 0.8, 4.42), (-h + 7.6, -h + 11.4, 1.05, 4.52)): k.box('metal', u0, u1, -w, w, 4.0, y, 0x98979d, 'b'); [k.box('metal', q, q + 0.05, -w + 0.1, w - 0.1, y, y + 0.03, 0x5f5e66, 'b') for q in np.arange(u0 + 0.2, u1 - 0.2, 0.32)]


def endcar():
    hold(0.55); L = 20.2; k = Kit(0.0, 204); h = L / 2; body(k, L, True); dress(k, L, True, (-5.6, 1.4), (-h + 1.35, h - 5.2, h - 2.7))
    for o in (-1, 1):                                                  # (its lamps, the red ones beside them, and the coupler's lid)
        for v, r, c in ((1.02, 0.11, 0xf6f1e2), (0.76, 0.085, 0xf6f1e2)): u = h + 0.09 - 0.085 * v; k.face('paint', [(u - 0.16 * max(0.0, y - 1.5), o * v + r * math.cos(2 * math.pi * i / 10), 1.5 + r * math.sin(2 * math.pi * i / 10)) for i, y in ((i, 1.5 + r * math.sin(2 * math.pi * i / 10)) for i in range(10))], c, (1, 0, 0.1), lit=True)
    k.box('metal', h - 0.15, h + 0.12, -0.34, 0.34, 0.78, 1.2, INK, ''); k.box('metal', h - 1.2, h - 0.25, -1.05, 1.05, 0.28, 0.72, 0x57555d, 't'); k.tube('metal', [(h - 0.72, -0.1, 2.45), (h - 0.42, 0.5, 2.1)], 0.015, 0x17161c, 3)
    k.shade(1.0, 24, 0.7); return k


def middlecar():
    hold(0.55); L = 17.2; k = Kit(0.0, 205); h = L / 2; body(k, L, False); dress(k, L, False, (-4.2, 4.2), (-h + 1.35, h - 1.35)); k.box('metal', h - 3.2, h - 0.9, -0.95, 0.95, 4.0, 4.45, 0x98979d, 'b')
    for v in (-0.5, 0.5): k.tube('metal', [(4.6, v, 4.25), (3.2, v * 0.6, 4.75), (4.7, v * 0.5, 5.38)], 0.03, 0x6d6c73, 5)          # (the bow that takes the current off the wire)
    k.box('metal', 4.62, 4.78, -0.8, 0.8, 5.36, 5.42, INK, ''); k.box('metal', 3.0, 4.9, -0.6, 0.6, 4.12, 4.26, 0x6d6c73, 'b')
    k.shade(1.0, 24, 0.7); return k


def far_car(L, nose): return lambda k: (hold(0.55), body(k, L, nose, False), k.box('metal', -L / 2 + 0.8, L / 2 - 3.6, -1.0, 1.0, 4.0, 4.48, 0x98979d, 'b'))


def far_tank(k): drum(k, 'metal', -5.5, 5.5, 0, 2.78, 1.5, PAINT, 10, caps=''); [k.face('metal', [(o * 5.5, 1.5 * math.cos(2 * math.pi * i / 10), 2.78 + 1.5 * math.sin(2 * math.pi * i / 10)) for i in range(10)], PAINT, (o, 0, 0)) for o in (-1, 1)]
def far_hopper(k): k.box('metal', -5.1, 5.1, -1.58, 1.58, 1.3, 3.0, PAINT, 't'); k.box('metal', -6.8, 6.8, -1.58, 1.58, 3.0, 4.1, PAINT, 't'); [k.face('metal', [(-6.8, o * 1.58, 4.1), (6.8, o * 1.58, 4.1), (6.75, o * 0.3, 4.55), (-6.75, o * 0.3, 4.55)], PAINT, (0, o * 0.4, 1)) for o in (-1, 1)]; k.box('metal', -6.75, 6.75, -0.95, 0.95, 4.5, 4.62, STEEL, '')
def far_gondola(k): k.box('metal', -6.4, 6.4, -1.55, 1.55, 1.05, 3.35, PAINT, 't'); k.box('rubble', -6.35, 6.35, -1.5, 1.5, 2.6, 2.95, 0x9a928c, '')


if __name__ == '__main__': write('tapa-wagons', dict(cistern=cistern(), hopper=hopper(), gondola=gondola(), cisternfar=afar(12.0, far_tank), hopperfar=afar(14.6, far_hopper), gondolafar=afar(13.9, far_gondola), endcar=endcar(), middlecar=middlecar(),
                                                       endcarfar=afar(20.2, far_car(20.2, True)), middlecarfar=afar(17.2, far_car(17.2, False)), barrier=barrier()))
