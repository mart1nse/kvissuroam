"""Motorcycles for the rows (24 Dec 2026): carlife's own is some 1,000 triangles, right for one before a kiosk; where they stand by the dozen this one is a fifth of it and
reads the same from a car (lite: a wheel of eight corners, for the long rows). Four kinds: 'cruiser' (long fork, high bars, bags), 'naked', 'sport' (a fairing with its screen), 'tour' (screen, top box and cases).
    from carbikes import bike;  bike(L, x, z, deg, 0x8f3f46, 'cruiser')          # its front looks to +u of deg's frame, as carlife's: deg 0 its nose east, 90 south"""
import math

from hel import M, dim, mixed
from parts import hold

RUBBER, CHROME, ENGINE, SEAT, DARK = 0x2b2c31, 0xd3d6da, 0x7f858d, 0x2f2a2e, 0x35363d


def bike(L, x, z, deg, col=0x8f3f46, kind='naked', lean=0.15, y=None, lamp=False, lite=False):
    F = L.T(x, z, deg).small(); y = M.ground(x, z) if y is None else y; P = lambda u, q, v=0.0: (u, v + lean * q, y + q); cr, sp, to = kind == 'cruiser', kind == 'sport', kind == 'tour'
    f = 0.92 if cr else 0.74; b = -0.74 if cr else -0.7; r = 0.32; hold(0.45)

    def wheel(c, w, n=8 if lite else 10):
        q = lambda e, i, v: P(c + e * math.cos(2 * math.pi * i / n + 0.3), r + e * math.sin(2 * math.pi * i / n + 0.3), v)
        for i in range(n): m = 2 * math.pi * (i + 0.5) / n + 0.3; F.face('paint', [q(r, i, -w), q(r, i + 1, -w), q(r, i + 1, w), q(r, i, w)], RUBBER, (math.cos(m), 0, math.sin(m)))
        for s in (-1, 1):
            F.face('paint', [q(r, i, s * w) for i in range(n)], RUBBER, (0, s, 0)); F.face('metal', [q(r * 0.7, i, s * (w + 0.004)) for i in range(n)], 0x5b5e67, (0, s, 0))
            for a in (0.5, 2.05) if lite else (0.2, 1.25, 2.3): c0, s0 = math.cos(a) * r * 0.68, math.sin(a) * r * 0.68; e = 0.022; F.face('metal', [P(c - c0 - s0 * e / r, r - s0 + c0 * e / r, s * (w + 0.008)), P(c - c0 + s0 * e / r, r - s0 - c0 * e / r, s * (w + 0.008)), P(c + c0 + s0 * e / r, r + s0 - c0 * e / r, s * (w + 0.008)), P(c + c0 - s0 * e / r, r + s0 + c0 * e / r, s * (w + 0.008))], CHROME, (0, s, 0))

    def body(R, c, part='paint', n=6, caps=False):                      # (rings across the bike [(u, middle, half height, half width)...])
        q = lambda a, i: P(a[0], a[1] + a[2] * math.cos(2 * math.pi * i / n), a[3] * math.sin(2 * math.pi * i / n))
        for a, e in zip(R, R[1:]):
            for i in range(n): m = 2 * math.pi * (i + 0.5) / n; F.face(part, [q(a, i), q(a, i + 1), q(e, i + 1), q(e, i)], c, (a[2] - e[2], math.sin(m), math.cos(m)))
        for a, s in ((R[0], -1), (R[-1], 1)) if caps else (): F.face(part, [q(a, i) for i in range(n)], c, (s, 0, 0))

    wheel(b, 0.08 if cr else 0.075); wheel(f, 0.05)
    head = (0.36, 0.95) if cr else (0.4, 0.92)
    for s in (-1, 1): F.bar('metal', P(f, r, s * 0.085), P(head[0], head[1], s * 0.085), 0.045, 0.05, CHROME, skip='az')
    F.bar('metal', P(b, r, 0.12), P(-0.1, 0.36, 0.12), 0.035, 0.05, 0x55565e, skip='az')
    F.box('metal', -0.24, 0.24, lean * 0.4 - 0.13, lean * 0.4 + 0.13, y + 0.24, y + 0.5, ENGINE, 'b')
    if not sp:
        for e in (-0.13, 0.15): F.bar('metal', P(0.0, 0.48), P(e, 0.74), 0.2, 0.13, dim(CHROME, 0.9), skip='az')
    # the tank, the saddle with its hump, the tail
    body([(-0.16, 0.76, 0.05, 0.06), (0.0, 0.83, 0.13, 0.14), (0.28, 0.88, 0.13, 0.15), (0.42, 0.88, 0.05, 0.05)], col)
    if cr: body([(-0.62, 0.72, 0.045, 0.13), (-0.34, 0.68, 0.05, 0.16), (-0.12, 0.76, 0.05, 0.09)], SEAT, n=5, caps=True)
    else: body([(-0.86, 0.9, 0.03, 0.06), (-0.62, 0.84, 0.06, 0.12), (-0.3, 0.77, 0.06, 0.13), (-0.12, 0.79, 0.04, 0.09)], SEAT, n=5)
    if sp: body([(-0.92, 0.94, 0.03, 0.05), (-0.6, 0.76, 0.07, 0.11), (-0.35, 0.7, 0.07, 0.12)], col, n=5)
    # fenders: three flat pieces over each wheel
    for c, a0, a1, w, e in ((b, 0.7, 2.9 if cr else 2.2, 0.1, 0.05), (f, 0.9, 2.3, 0.065, 0.045)):
        q = lambda t, v: P(c + (r + e) * math.cos(t), r + (r + e) * math.sin(t), v); T = [a0 + (a1 - a0) * i / 3 for i in range(4)]
        for a, d in zip(T, T[1:]): F.face('paint', [q(a, -w), q(a, w), q(d, w), q(d, -w)], col, (math.cos((a + d) / 2), 0, math.sin((a + d) / 2)))
    # bars, lamp, screen
    h = 1.16 if cr else 0.98 if sp else 1.06
    F.bar('metal', P(head[0], head[1]), P(head[0] - 0.1, h), 0.05, 0.05, CHROME, skip='az'); F.bar('metal', P(head[0] - 0.12 - 0.05 * cr, h, -0.38), P(head[0] - 0.12 - 0.05 * cr, h, 0.38), 0.03, 0.03, DARK)
    c = (0.5, 0.88)
    if sp or to:
        n = 5; body([(0.28, 0.86, 0.14, 0.17), (0.52, 0.86, 0.13, 0.17), (0.72, 0.8, 0.05, 0.07)], col, n=6, caps=False); F.face('sheet', [P(0.52, 0.97, -0.13), P(0.52, 0.97, 0.13), P(0.36 if sp else 0.4, 1.12 if sp else 1.3, 0.11), P(0.36 if sp else 0.4, 1.12 if sp else 1.3, -0.11)], 0x8fa3b4, (0.6, 0, 0.8)); c = (0.735, 0.8)
        if sp: [F.face('paint', [P(0.5, 0.76, s * 0.165), P(0.22, 0.8, s * 0.17), P(-0.2, 0.34, s * 0.16), P(0.3, 0.3, s * 0.15)], col, (0, s, 0)) for s in (-1, 1)]
    else: body([(0.38, 0.9, 0.04, 0.04), (0.5, 0.9, 0.085, 0.085)], CHROME, 'metal', 6); c = (0.505, 0.9)
    F.face('lamp' if lamp else 'milk', [P(c[0], c[1] + 0.075 * math.cos(2 * math.pi * i / 6), 0.075 * math.sin(2 * math.pi * i / 6)) for i in range(6)], 0xfff6dc, (1, 0, 0), lamp)
    F.face('paint', [P(-0.93 if not cr else b - 0.36, 0.84 if not cr else 0.56, -0.05), P(-0.93 if not cr else b - 0.36, 0.84 if not cr else 0.56, 0.05), P(-0.92 if not cr else b - 0.33, 0.9 if not cr else 0.63, 0.05), P(-0.92 if not cr else b - 0.33, 0.9 if not cr else 0.63, -0.05)], 0xc0353a, (-1, 0, 0))
    # exhausts, bags, the box behind, the stand
    for s in ((1, -1) if cr else (1,)): F.bar('metal', P(0.12, 0.3, s * 0.17), P(b - 0.2, 0.3 if cr else 0.5, s * 0.17), 0.075, 0.075, CHROME, skip='a')
    if cr or to:
        for s in (-1, 1): F.box('paint', b - 0.26, b + 0.2, lean * 0.55 + s * 0.25 - 0.075, lean * 0.55 + s * 0.25 + 0.075, y + 0.42, y + 0.7, SEAT if cr else dim(col, 0.9), '')
    if to: F.box('paint', -1.04, -0.68, lean * 1.0 - 0.18, lean * 1.0 + 0.18, y + 0.93, y + 1.2, dim(col, 0.9), 'b')
    F.bar('metal', P(-0.1, 0.3, -0.1), (-0.14, -0.24, y), 0.02, 0.02, DARK, skip='az'); hold(1.0)
