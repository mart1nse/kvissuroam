"""A Finnish show lorry for the car people's places (cars_*.py): a cab over its engine with rounded corners, a glowing name board and a row of round lamps on its roof,
a bull bar with more, chrome stacks, light under its skirts; by itself, with a bed that is a band's stage, or with a painted box. No make, no plate.

    from lorry import lorry, stage, box
    T, y = lorry(L, x, z, deg, 'HÄMEEN YÖ')      # deg: where its nose points; T: its frame, u forward (the front axle near u 1.4), v to its right hand"""
import math

from carlife import AMBER, DARK, RUBBER, STEEL, WARM, WHITE, dim, hold, mixed


def disc(F, part, u, v, y, r, out, col, n=10, lit=False):
    """A round plate looking along out (u or v, one of +1 -1 as (o, 0) or (0, o))."""
    q = [(2 * math.pi * i / n) for i in range(n)]; F.face(part, [(u, v + r * math.cos(t), y + r * math.sin(t)) if out[0] else (u + r * math.cos(t), v, y + r * math.sin(t)) for t in q], col, (*out, 0), lit)


def wheel(F, u, v, y, s, r=0.5, w=0.32, n=14):
    """A lorry's wheel, s the side it is seen from (+1, -1 along v): the tyre, a dished rim, its hub."""
    q = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]; f = lambda c, e, o: (u + e * c[0], v + s * o, y + e * c[1]); hold(0.6)
    for a, b in zip(q, q[1:] + q[:1]):
        m = (a[0] + b[0], a[1] + b[1]); F.face('paint', [f(a, r, -w / 2), f(b, r, -w / 2), f(b, r, w / 2 - 0.03), f(a, r, w / 2 - 0.03)], RUBBER, (m[0], 0, m[1])); F.face('paint', [f(a, r, w / 2 - 0.03), f(b, r, w / 2 - 0.03), f(b, r * 0.62, w / 2), f(a, r * 0.62, w / 2)], 0x3a3b42, (m[0] * 0.2, s, m[1] * 0.2))
        F.face('metal', [f(a, r * 0.62, w / 2), f(b, r * 0.62, w / 2), f(b, r * 0.3, w / 2 - 0.12), f(a, r * 0.3, w / 2 - 0.12)], 0xd6d8dc, (-m[0] * 0.5, s, -m[1] * 0.5))
    F.face('paint', [f(c, r, -w / 2) for c in q], 0x26272e, (0, -s, 0)); q = q[::2]; F.face('metal', [f(c, r * 0.3, w / 2 - 0.02) for c in q], 0xeceef0, (0, s, 0)); [F.face('metal', [f(a, r * 0.3, w / 2 - 0.12), f(b, r * 0.3, w / 2 - 0.12), f(b, r * 0.3, w / 2 - 0.02), f(a, r * 0.3, w / 2 - 0.02)], 0xb9bec6, (a[0] + b[0], 0, a[1] + b[1])) for a, b in zip(q, q[1:] + q[:1])]


def lorry(L, x, z, deg, name=None, col=0x5d6fb0, low=0xe7a9c4, neon=AMBER, tail=True):
    T = L.T(x, z, deg + 90); F = T.small(); y = max(L.gy(T, 1.4), L.gy(T, -3.0)); w = 1.24; hold(0.45); paint = lambda u, v, q: mixed(low, col, min(1, max(0, (q - y - 0.6) / 1.5)))
    R = lambda f, b, s, c: [(b, -s), (f - c, -s), (f - c * 0.3, -s + c * 0.3), (f, -s + c), (f, s - c), (f - c * 0.3, s - c * 0.3), (f - c, s), (b, s)]          # (the cab's outline at a height, from its back left corner round the nose)
    rows = [(0.42, R(2.78, 0.55, w, 0.3)), (1.02, R(2.86, 0.55, w, 0.3)), (1.72, R(2.84, 0.55, w, 0.3)), (2.62, R(2.58, 0.55, w - 0.05, 0.32)), (2.78, R(2.5, 0.55, w - 0.07, 0.32)), (3.36, R(1.95, 0.6, w - 0.14, 0.3)), (3.44, R(1.8, 0.7, w - 0.22, 0.25))]
    for j, ((h0, a), (h1, b)) in enumerate(zip(rows, rows[1:])):
        for i in range(7):
            m = ((a[i][0] + a[i + 1][0]) / 2 - 1.5, (a[i][1] + a[i + 1][1]) / 2); glass = j == 2 and 1 <= i <= 5; out = {0: (0, -1, 0.05), 6: (0, 1, 0.05), 3: (1, 0, 0.2)}.get(i, (1, -1 if i < 3 else 1, 0.2))
            T.face('glass' if glass else 'paint', [(*a[i], y + h0), (*a[i + 1], y + h0), (*b[i + 1], y + h1), (*b[i], y + h1)], 0x2c3142 if glass else paint, out)
        T.face('paint', [(*a[0], y + h0), (*a[7], y + h0), (*b[7], y + h1), (*b[0], y + h1)], dim(col, 0.8), (-1, 0, 0))
    T.face('paint', [(*p, y + 3.44) for p in rows[-1][1]], col, (0, 0, 1)); T.face('paint', [(*p, y + 0.42) for p in rows[0][1]], DARK, (0, 0, -1))
    for s in (-1, 1):                                               # door windows, handles, mirrors, steps, a stripe
        f = lambda u, h, e=0.012: (u, s * (w + e - 0.05 * max(0, (h - 1.72) / 0.9)), y + h); T.face('glass', [f(1.12, 1.74), f(2.3, 1.74), f(2.2, 2.56), f(1.12, 2.56)], 0x2c3142, (0, s, 0.05)); hold(0.6); F.box('metal', 1.12, 1.3, *sorted((s * w, s * (w + 0.03))), y + 1.5, y + 1.55, 0xd6d8dc, ''); hold(0.45)
        F.bar('metal', (2.62, s * 1.2, y + 2.45), (2.86, s * 1.48, y + 2.45), 0.05, 0.05, DARK); T.box('paint', 2.78, 2.92, *sorted((s * 1.38, s * 1.6)), y + 1.85, y + 2.5, col, ''); [F.box('metal', 1.75, 2.45, *sorted((s * (w - 0.1), s * (w + 0.02))), y + h, y + h + 0.04, 0xc7ccd2, '') for h in (0.5, 0.86)]
        F.face('paint', [f(0.57, 1.3, 0.01), f(2.5, 1.12, 0.01), f(2.5, 1.2, 0.01), f(0.57, 1.44, 0.01)], WHITE, (0, s, 0))
    # the nose: a dark grille with chrome bars, its lamps, a bumper, a bull bar with four round lamps, a visor over the screen
    F.box('metal', 2.84, 2.875, -0.78, 0.78, y + 0.78, y + 1.6, 0x26272e, 'w'); hold(0.7); [F.box('metal', 2.87, 2.9, -0.78, 0.78, y + 0.86 + i * 0.14, y + 0.9 + i * 0.14, 0xd6d8dc, 'w') for i in range(5)]; T.box('metal', 2.5, 2.95, -w + 0.05, w - 0.05, y + 0.36, y + 0.72, 0xd0d4da, 'w'); hold(0.45)
    for s in (-1, 1): F.box('lamp', 2.94, 2.96, *sorted((s * 0.72, s * 1.08)), y + 0.48, y + 0.62, 0xfff4dc, 'w', True); T.tube('metal', [(2.92, s * 0.62, y + 0.4), (3.08, s * 0.62, y + 0.9), (3.0, s * 0.62, y + 1.5)], 0.035, 0xd6d8dc, 6)
    for h in (0.78, 1.34): T.tube('metal', [(3.07, -0.95, y + h), (3.07, 0.95, y + h)], 0.035, 0xd6d8dc, 6)
    for i in range(4): disc(F, 'metal', 3.09, -0.6 + 0.4 * i, y + 1.06, 0.165, (1, 0), 0xd6d8dc); disc(F, 'lamp', 3.1, -0.6 + 0.4 * i, y + 1.06, 0.135, (1, 0), 0xfff0c8, lit=True)
    T.box('paint', 2.52, 2.86, -w + 0.12, w - 0.12, y + 2.62, y + 2.68, dim(col, 0.8), ''); hold(0.15); [F.box('lamp', 2.86, 2.875, -0.96 + 0.48 * i - 0.05, -0.96 + 0.48 * i + 0.05, y + 2.62, y + 2.68, AMBER, 'w', True) for i in range(5)]
    # the roof: the name on a glowing board, a bar of six round lamps over it, horns, a beacon
    T.box('lamp', 2.42, 2.5, -0.82, 0.82, y + 2.86, y + 3.24, 0xfff2d6, '', True); hold(0.5); T.box('metal', 2.38, 2.47, -0.88, 0.88, y + 2.8, y + 3.3, DARK, 'e'); W = T.turn((2.5, 0), -90)
    if name: L.word(W.small(), 0, 0.012, y + 2.95, name, min(0.24, 2.0 / max(4, len(name))), 0x7a2f55, font='slant', keep=0.3)
    T.tube('metal', [(2.1, -1.05, y + 3.58), (2.1, 1.05, y + 3.58)], 0.035, 0xd6d8dc, 6); [F.bar('metal', (2.1, s * 0.9, y + 3.3), (2.1, s * 0.9, y + 3.58), 0.05, 0.05, 0xd6d8dc) for s in (-1, 1)]
    for i in range(6): disc(F, 'metal', 2.15, -0.85 + 0.34 * i, y + 3.74, 0.16, (1, 0), 0xd6d8dc); disc(F, 'lamp', 2.16, -0.85 + 0.34 * i, y + 3.74, 0.132, (1, 0), 0xfff0c8, lit=True); F.lathe('metal', 2.04, -0.85 + 0.34 * i, [(0.06, y + 3.6), (0.09, y + 3.74), (0.05, y + 3.86)], DARK, 6)
    hold(0.6)
    for s in (-1, 1):                                               # stacks, tanks, wheels, wings, a tube of light along the skirt
        T.lathe('metal', 0.36, s * 0.98, [(0.085, y + 0.9), (0.085, y + 3.3), (0.1, y + 3.34), (0.075, y + 3.62)], 0xd6d8dc, 8); T.box('metal', -1.5, 0.2, *sorted((s * 0.62, s * 1.2)), y + 0.42, y + 0.98, 0xc7ccd2, ''); [F.box('metal', u - 0.03, u + 0.03, *sorted((s * 0.6, s * 1.215)), y + 0.4, y + 1.0, 0x8d939b, '') for u in (-1.2, -0.65, -0.1)]
        for u, r in ((1.45, 0.5), *(((-2.35, 0.5), (-3.55, 0.5)) if tail else ())): front = u > 0; wheel(F, u, s * (1.12 if front else 1.06), y + r, s, r); front and T.face('paint', [(u + 0.6 * math.cos(t), s * 1.245, y + max(0.42, r + 0.6 * math.sin(t))) for t in (math.pi * i / 8 for i in range(-1, 10))], 0x26272e, (0, s, 0)); T.tube('paint', [(u + 0.6 * math.cos(t), s * (1.25 if front else 1.1), y + r + 0.6 * math.sin(t)) for t in (math.pi * i / 6 for i in range(7))], 0.045, dim(col, 0.6), 5)
        L.tube(T, [(-1.5, s * 1.24, y + 0.36), (0.2, s * 1.24, y + 0.36)], neon, 0.022); L.tube(T, [(0.6, s * 1.25, y + 0.38), (0.85, s * 1.25, y + 0.38)], neon, 0.022); hold(0.6)
    if tail:
        for s in (-1, 1): T.box('metal', -4.2, 0.6, *sorted((s * 0.36, s * 0.46)), y + 0.72, y + 0.98, 0x55606e, ''); F.box('lamp', -4.24, -4.2, *sorted((s * 0.6, s * 1.0)), y + 0.72, y + 0.84, 0xff5a4f, 'e', True)
        T.lathe('metal', -2.9, 0, [(0.5, y + 0.98), (0.5, y + 1.1)], 0x3b3c44, 10); T.box('metal', -4.2, -4.12, -1.0, 1.0, y + 0.7, y + 0.86, 0x55606e, ''); T.box('boards', -0.2, 0.42, -0.6, 0.6, y + 0.98, y + 1.02, 0x8d939b, '')
    hold(1.0); L.solid(T, -4.2 if tail else 0.0, 3.1, -1.26, 1.26, y + 3.4); L.pool(*L.xz(T, 5.2, 0), 3.4, WARM, 0.16, oval=1.3, deg=deg + 90)
    for s in (-1, 1): L.pool(*L.xz(T, -0.6, s * 1.7), 1.1, neon, 0.13, oval=2.0, deg=deg + 90)
    return T, y


def trailer(L, T, y, u0, u1, bed, col=0x55606e):
    """What rolls behind it from u0 (its back) to u1: frame, three axles, landing legs, tail lamps; returns nothing, its bed is at `bed`."""
    F = T.small(); hold(0.6)
    for s in (-1, 1):
        T.box('metal', u0, u1, *sorted((s * 0.42, s * 0.54)), y + bed - 0.42, y + bed - 0.12, col, ''); [wheel(F, u0 + 1.2 + i * 1.28, s * 1.06, y + 0.5, s) for i in range(3)]; F.box('metal', u1 - 3.6, u1 - 3.45, *sorted((s * 0.7, s * 0.85)), y, y + bed - 0.12, 0x8d939b, ''); T.box('metal', u0 + 0.3, u0 + 4.4, *sorted((s * 1.14, s * 1.24)), y + 1.06, y + 1.1, DARK, '')
        F.box('lamp', u0 - 0.03, u0, *sorted((s * 0.75, s * 1.15)), y + bed - 0.36, y + bed - 0.24, 0xff5a4f, 'e', True)
        hold(0.15); [F.box('lamp', u0 + 0.8 + i * (u1 - u0 - 1.6) / 4 - 0.05, u0 + 0.8 + i * (u1 - u0 - 1.6) / 4 + 0.05, *sorted((s * 1.25, s * 1.265)), y + bed - 0.07, y + bed - 0.02, AMBER, 'n' if s > 0 else 's', True) for i in range(5)]; hold(0.6)
    hold(1.0)
