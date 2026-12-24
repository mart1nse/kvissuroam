"""The techno station: the fuel station of Ruskeasanta on Tuusulantie in Vantaa, open since the early 1990s, where hundreds of the capital region's young car people come on
weekend nights until the roads near it jam (24 Dec 2026). Built is a late Saturday on its lorry yard: two rows of low cars back to back with their bonnets up, a van whose back
is a wall of loudspeakers, a dropped lorry trailer for a stage with an equaliser in it and TEKNO in neon on its roof, a hot dog trailer, a skip for a table, burnt rubber.
    <Blender python> tools/hel/blender/cars_tekno.py"""
import math

from carlife import AMBER, CYAN, DARK, LIME, M, PINK, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, outline
from lorry import trailer
from street import noise
from tunerlife import Life

L = Life('cars_tekno', (3396.0, -5457.0)); GREEN = 0x4dff8a
C, N, E = (3394.7, -5459.0), (0.148, -0.989), (0.989, 0.148)              # the middle of the two rows; the way they run (the lorries' own bays, 8.5 degrees off north), and across it
at = lambda s, e: (C[0] + N[0] * s + E[0] * e, C[1] + N[1] * s + E[1] * e)
norm = lambda *p: tuple(q / (math.sqrt(sum(e * e for e in p)) or 1) for q in p)

# ---- cars that are worked on: length and width, then the closed bonnet from its front edge over its middle to the windscreen (metres ahead of the car's middle, height), half its width in front and behind
SHAPE = dict(s14=(4.63, 1.84, (2.0, 0.66), (1.5, 0.778), (0.66, 0.89), 0.6, 0.7), supra=(4.62, 1.94, (2.0, 0.62), (1.45, 0.762), (0.56, 0.862), 0.6, 0.72), rx7=(4.34, 1.84, (1.9, 0.6), (1.35, 0.7), (0.84, 0.775), 0.55, 0.68),
             civic=(4.21, 1.94, (1.93, 0.655), (1.35, 0.775), (0.78, 0.865), 0.58, 0.68), golf2=(4.5, 1.84, (1.86, 0.75), (1.3, 0.835), (0.8, 0.89), 0.66, 0.72), e36=(4.53, 1.94, (1.92, 0.655), (1.35, 0.79), (0.82, 0.885), 0.6, 0.7),
             v940=(4.92, 1.86, (2.06, 0.735), (1.4, 0.83), (0.72, 0.905), 0.68, 0.74), evo6=(4.46, 1.86, (1.96, 0.75), (1.53, 0.86), (0.8, 0.93), 0.66, 0.74), hiace=(4.58, 1.8), s2=(4.5, 1.82))
# the tail's opening: the tailgate's hinge and its foot (metres behind the middle, height), half its width
TAIL = dict(golf2=((1.36, 1.27), (1.74, 0.76), 0.6), civic=((1.44, 1.24), (1.88, 0.86), 0.6), v940=((2.24, 1.3), (2.5, 0.66), 0.62), hiace=((2.23, 1.86), (2.36, 0.6), 0.72))
LONG = ('s14', 'supra', 'rx7', 'e36', 'v940')                              # (engines that lie along the car)


def stood(x, z, deg):
    """A frame on a car's own four wheels, v ahead: the frame and the height of a point (u, v) h metres over the car's floor."""
    T = L.T(x, z, deg); g = [[L.gy(T, u, v) for v in (-1.28, 1.28)] for u in (-0.72, 0.72)]; m = sum(map(sum, g)) / 4; a, b = (g[1][0] + g[1][1] - g[0][0] - g[0][1]) / 2.88, (g[0][1] + g[1][1] - g[0][0] - g[1][0]) / 5.12
    return T, lambda u, v, h: (u, v, m + a * u + b * v + h)


def own(x, z, deg, what, neon=None):
    """A car that nobody can push: a line round it stops whoever comes near, so that what is put on it stays on it. neon: tubes along its sills and their light."""
    k = what.split(' ')[0]; L.car(x, z, deg, what); T, P = stood(x, z, deg); a, b = SHAPE[k][1] / 2 + 0.13, SHAPE[k][0] / 2 + 0.13; top = P(0, 0, 1.3)[2]; q = [L.xz(T, *p) for p in ((-a, -b), (a, -b), (a, b), (-a, b), (-a, -b))]; L.S.wall(*q, top=top, half=0.06)
    if neon is not None:
        L.pool(x, z, 1.75, neon, 0.95, 16, oval=1.5, deg=deg + 90)
        for s in (-1, 1): L.tube(T, [P(s * 0.8, -0.95, 0.15), P(s * 0.8, 0.95, 0.15)], neon, 0.022)
    return T, P


def bonnet(T, P, k, paint, lift=52, cover=0xb01c26, lamp=None):
    """Its bonnet up on a rod, the engine under it."""
    _, _, f, m, c, wf, wc = SHAPE[k]; F = T.small(); t = math.radians(lift); hold(0.35); q = [(c, wc - 0.05), (m, (wf + wc) / 2 - 0.06), (f, wf - 0.05)]
    for (a, wa), (b, wb) in zip(q, q[1:]): T.face('paint', [P(-wa, a[0], a[1] + 0.03), P(wa, a[0], a[1] + 0.03), P(wb, b[0], b[1] + 0.03), P(-wb, b[0], b[1] + 0.03)], 0x1f2026, (0, 0, 1))
    y = lambda v: (m[1] + (c[1] - m[1]) * (m[0] - v) / (m[0] - c[0]) if v < m[0] else m[1] + (f[1] - m[1]) * (v - m[0]) / (f[0] - m[0])) + 0.03          # (the bay's floor)
    B = lambda part, u0, u1, v0, v1, h0, h1, col, skip='b': [F.face(part, [P(*p) for p in q], col, o) for n, q, o in (('t', [(u0, v0, y(v0) + h1), (u1, v0, y(v0) + h1), (u1, v1, y(v1) + h1), (u0, v1, y(v1) + h1)], (0, 0, 1)), ('n', [(u0, v0, y(v0) + h0), (u1, v0, y(v0) + h0), (u1, v0, y(v0) + h1), (u0, v0, y(v0) + h1)], (0, -1, 0)), ('s', [(u0, v1, y(v1) + h0), (u1, v1, y(v1) + h0), (u1, v1, y(v1) + h1), (u0, v1, y(v1) + h1)], (0, 1, 0)),
         ('w', [(u0, v0, y(v0) + h0), (u0, v1, y(v1) + h0), (u0, v1, y(v1) + h1), (u0, v0, y(v0) + h1)], (-1, 0, 0)), ('e', [(u1, v0, y(v0) + h0), (u1, v1, y(v1) + h0), (u1, v1, y(v1) + h1), (u1, v0, y(v0) + h1)], (1, 0, 0))) if n not in skip]
    d = m[0]; A = 0xc3c8ce
    if k in LONG: B('paint', -0.1, 0.12, c[0] + 0.12, f[0] - 0.36, 0, 0.09, cover); B('metal', -0.02, 0.04, c[0] + 0.2, f[0] - 0.44, 0.09, 0.105, A); B('metal', -0.34, -0.16, c[0] + 0.2, f[0] - 0.5, 0, 0.06, 0x8d939b)
    else: B('paint', -0.36, 0.26, d - 0.12, d + 0.1, 0, 0.09, cover); B('metal', -0.3, 0.2, d - 0.03, d + 0.02, 0.09, 0.105, A); B('metal', -0.34, 0.24, d - 0.34, d - 0.16, 0, 0.06, 0x8d939b)
    e = wf - 0.12; B('metal', -e + 0.05, e - 0.05, f[0] - 0.22, f[0] - 0.08, 0, 0.05, 0x9aa1a8); B('paint', -e, -e + 0.24, d - 0.36, d - 0.12, 0, 0.1, 0x3a3f4a); B('paint', e - 0.2, e, d - 0.02, d + 0.2, 0, 0.09, 0xe8e6da)          # (radiator, battery, a white bottle)
    F.tube('metal', [P(0.18, d - 0.1, y(d) + 0.05), P(0.34, d + 0.08, y(d + 0.1) + 0.08), P(0.36, f[0] - 0.36, y(f[0] - 0.36) + 0.06), P(0.12, f[0] - 0.2, y(f[0] - 0.2) + 0.05)], 0.04, 0xdfe3e8, 6)
    v = c[0] + 0.24; F.bar('metal', P(-wc + 0.13, v, y(v) + 0.1), P(wc - 0.13, v, y(v) + 0.1), 0.05, 0.03, L.r.choice((0xd97a9c, 0x5fb8c4, 0xe7c25a)))
    for s in (-1, 1): F.lathe('metal', s * (wc - 0.14), v, [(0.075, P(0, v, y(v))[2]), (0.075, P(0, v, y(v) + 0.07)[2])], A, 8)
    # the panel: turned up round its back edge
    def up(p, h=0.0): a, b = p[0] - c[0], p[1] - c[1] + h; return c[0] + 0.02 + a * math.cos(t) - b * math.sin(t), c[1] + 0.045 + a * math.sin(t) + b * math.cos(t)
    R = [(c, wc), (((c[0] + m[0]) / 2, (c[1] + m[1]) / 2 + 0.008), (wc * 3 + wf) / 4), (m, (wc + wf) / 2), (f, wf)]; hold(0.0)
    for (a, wa), (b, wb) in zip(R, R[1:]):
        for s in (-1, 1): T.face('paint', [P(0, *up(a, 0.025)), P(s * wa, *up(a)), P(s * wb, *up(b)), P(0, *up(b, 0.025))], paint, (0, -math.sin(t), math.cos(t)))
        T.face('paint', [P(-wa, *up(a, -0.03)), P(wa, *up(a, -0.03)), P(wb, *up(b, -0.03)), P(-wb, *up(b, -0.03))], dim(paint, 0.55), (0, math.sin(t), -math.cos(t)))
        for s in (-1, 1): T.face('paint', [P(s * wa, *up(a)), P(s * wb, *up(b)), P(s * wb, *up(b, -0.03)), P(s * wa, *up(a, -0.03))], dim(paint, 0.85), (s, 0, 0))
    T.face('paint', [P(-wf, *up(f)), P(wf, *up(f)), P(wf, *up(f, -0.03)), P(-wf, *up(f, -0.03))], dim(paint, 0.9), (0, math.cos(t), math.sin(t))); hold(0.4)
    i = lambda s, a, b: ((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s)); a, b = i(0.22, c, m), i(0.55, m, f); F.face('sheet', [P(-wc + 0.14, *up(a, -0.04)), P(wc - 0.14, *up(a, -0.04)), P(wf - 0.12, *up(b, -0.04)), P(-wf + 0.12, *up(b, -0.04))], 0x3a3b42, (0, math.sin(t), -math.cos(t)))          # (its felt)
    F.bar('metal', P(wf - 0.04, f[0] - 0.12, y(f[0] - 0.12)), P(wf + 0.0, *up(i(0.7, m, f), -0.03)), 0.014, 0.014, 0xd6d8dc, skip='az'); hold(1.0)
    if lamp is not None: L.tube(T, [P(-wc + 0.16, *up(i(0.7, c, m), -0.06)), P(wc - 0.16, *up(i(0.7, c, m), -0.06))], lamp, 0.018); L.pool3(T, *P(0, (c[0] + f[0]) / 2, y(d) + 0.12), 0.44, 0.4, lamp, 0.45, 10)


def cone(F, c, w, n, r, ring=None, col=0x24252c):
    """A loudspeaker, its middle c, w up its board, n out of it; ring: a ring of light round it."""
    u = (w[1] * n[2] - w[2] * n[1], w[2] * n[0] - w[0] * n[2], w[0] * n[1] - w[1] * n[0]); q = [(math.cos(2 * math.pi * i / 12), math.sin(2 * math.pi * i / 12)) for i in range(12)]; p = lambda a, e, o: tuple(c[j] + (u[j] * a[0] + w[j] * a[1]) * e + n[j] * o for j in range(3)); hold(0.4)
    for a, b in zip(q, q[1:] + q[:1]):
        F.face('metal', [p(a, r, 0.02), p(b, r, 0.02), p(b, r * 0.85, 0.03), p(a, r * 0.85, 0.03)], 0xaeb3ba, n); F.face('paint', [p(a, r * 0.85, 0.03), p(b, r * 0.85, 0.03), p(b, r * 0.36, 0.005), p(a, r * 0.36, 0.005)], col, n)
        if ring is not None: hold(0.1); F.face('lamp', [p(a, r * 1.13, 0.012), p(b, r * 1.13, 0.012), p(b, r, 0.018), p(a, r, 0.018)], ring, n, True); hold(0.4)
    F.face('metal', [p(a, r * 0.36, 0.02) for a in q[::2]], 0x8d93a0, n); hold(1.0)


def gate(x, z, deg, k, paint, lift=100, lights=(PINK, CYAN)):
    """Its tailgate up, the hole behind it filled with loudspeakers."""
    T, P0 = stood(x, z, deg + 180); (hv, hy), (fv, fy), w = TAIL[k]; F = T.small(); P = P0; van = k == 'hiace'; l = math.hypot(fv - hv, fy - hy); n = norm(0, hy - fy, fv - hv); on = lambda t, u, o: (u, fv + (hv - fv) * t + n[1] * o, fy + (hy - fy) * t + n[2] * o); hold(0.5)
    T.face('paint', [P(*on(0, -w, 0.05)), P(*on(0, w, 0.05)), P(*on(1, w, 0.05)), P(*on(1, -w, 0.05))], 0x2a2b33, n)
    for a, b, o in (((0, -w), (1, -w), (-1, 0, 0)), ((0, w), (1, w), (1, 0, 0)), ((0, -w), (0, w), (0, 0, -1)), ((1, -w), (1, w), (0, 0, 1))): T.face('paint', [P(*on(*a, -0.05)), P(*on(*b, -0.05)), P(*on(*b, 0.05)), P(*on(*a, 0.05))], 0x44454f, o)
    up = norm(0, hv - fv, hy - fy); O = lambda t, u: P(*on(t, u, 0.052))
    if van:
        for i in range(3): cone(F, O(0.2, (i - 1) * 0.47), up, n, 0.2, lights[i % 2])
        for i in range(2): cone(F, O(0.58, (i - 0.5) * 0.86), up, n, 0.235, lights[(i + 1) % 2])
        for i in range(4): cone(F, O(0.89, (i - 1.5) * 0.36), up, n, 0.1, None if i % 2 else lights[0], 0xd9b45a)
        a = O(0.58, 0); hold(0.1); [F.face('lamp', [(a[0] - 0.13 + i * 0.055, a[1] + 0.01, a[2] - 0.16), (a[0] - 0.09 + i * 0.055, a[1] + 0.01, a[2] - 0.16), (a[0] - 0.09 + i * 0.055, a[1] + 0.01, a[2] - 0.16 + h), (a[0] - 0.13 + i * 0.055, a[1] + 0.01, a[2] - 0.16 + h)], (CYAN, PINK, LIME)[i % 3], n, True) for i, h in enumerate((0.12, 0.26, 0.32, 0.2, 0.14))]; hold(1.0)
    else: [cone(F, O(0.44, s * w * 0.5), up, n, min(0.26, l * 0.34), lights[0]) for s in (-1, 1)]; [cone(F, O(0.86, s * w * 0.78), up, n, 0.06, None, 0xd9b45a) for s in (-1, 1)]
    # the gate itself: glass above, paint below, on its two struts
    t = math.radians(lift - 90); d = (math.cos(t), math.sin(t)); e = lambda s, u, o=0.0: P(u, hv + 0.02 + d[0] * s - d[1] * o, hy + 0.03 + d[1] * s + d[0] * o); g = l * (0.5 if van else 0.62); W = w + 0.04; top = 0xf0eee6 if van else paint
    hold(0.0); T.face('paint', [e(0, -W), e(0, W), e(l, W), e(l, -W)], paint if not van else top, (0, -d[1], d[0])); T.face('paint', [e(0, -W, -0.05), e(0, W, -0.05), e(l, W, -0.05), e(l, -W, -0.05)], dim(paint, 0.6), (0, d[1], -d[0]))
    for a, b, o in (((0, -W), (l, -W), (-1, 0, 0)), ((0, W), (l, W), (1, 0, 0)), ((l, -W), (l, W), (0, d[0], d[1]))): T.face('paint', [e(*a), e(*b), e(*b, -0.05), e(*a, -0.05)], dim(paint, 0.9), o)
    for o, s in ((0.006, 1), (-0.056, -1)): F.face('glass', [e(0.09, -W + 0.1, o), e(0.09, W - 0.1, o), e(g, W - 0.1, o), e(g, -W + 0.1, o)], 0x2b3040, (0, -d[1] * s, d[0] * s))
    hold(0.5)
    for s in (-1, 1): F.bar('metal', P(*on(0.72, s * (w - 0.02), 0.06)), e(l * 0.45, s * (W - 0.05), -0.05), 0.025, 0.025, 0x3a3b42, skip='az')
    hold(1.0); x1, z1 = L.xz(T, 0, fv + 1.3); L.pool(x1, z1, 2.4 if van else 1.3, lights[0], 0.5 if van else 0.28, 14, oval=1.25, deg=deg); return T, P, e, l


def cans(T, y, up, down=()):
    """Energy drink cans standing at (u, v), and lying."""
    F = T.small(); cols = (0x7fe0d8, 0xf58fc0, 0xcdf07a, 0xe9e6ef, 0x8f7be0)
    for i, (u, v) in enumerate(up): hold(0.25); F.lathe('metal', u, v, [(0.028, y), (0.034, y + 0.012), (0.034, y + 0.15), (0.026, y + 0.168)], cols[i % 5], 6); hold(1.0)
    for i, (u, v, a) in enumerate(down): g = L.gy(T, u, v); hold(0.25); F.tube('metal', [(u, v, g + 0.034), (u + 0.16 * math.cos(a), v + 0.16 * math.sin(a), g + 0.034)], 0.034, cols[(i * 2 + 1) % 5], 6); hold(1.0)


# ---- the island: two rows back to back, noses out to the lanes round them, a gap between their tails where one sits
for s, e, deg, what, neon, up in ((-6.3, 3.5, 277.0, 'rx7 #f2b41c', PINK, (50, 0x3a3c44, None)), (-3.3, 3.45, 280.5, 's14 ~5a3f86', CYAN, None), (-0.2, 3.6, 278.0, 'evo6 #c80d14', None, (55, 0xc0392f, CYAN)), (2.9, 3.4, 276.5, 'e36 #e9e9e6', None, None),
                                  (-6.2, -3.4, 99.5, 'golf2 #b01217', LIME, (56, 0x2f3036, None)), (-3.1, -3.6, 97.0, 'v940 #f1f1ec', None, (58, 0xb01c26, WARM)), (2.8, -3.5, 100.0, 'supra #1c2a52', None, None), (5.9, -3.45, 96.5, 'civic #f2b90f', VIOLET, (54, 0xb01c26, None)),
                                  (-10.4, -1.75, 13.0, 's14 ~2b4f8a', CYAN, (52, 0xb01c26, PINK)), (-10.2, 1.8, 4.0, 'supra #d4500f', VIOLET, (50, 0x2f3036, None))):
    x, z = at(s, e); k, paint = what.split(' ')
    if neon is None and up is None: L.car(x, z, deg, what); continue
    T, P = own(x, z, deg, what, neon)
    if up: bonnet(T, P, k, int(paint[1:], 16), *up)

# ---- the van with the sound: its back a wall of loudspeakers towards the stage, the laser on its roof over the two rows, chairs left standing in a half circle before it
V = at(7.4, 0.95); own(*V, 10.0, 'hiace #2f5f95'); R, Q, _, _ = gate(*V, 10.0, 'hiace', 0x2f5f95, 104)
T, P = stood(*V, 10.0); F = T.small(); hold(0.5); r = P(0, -0.2, 1.93); F.box('metal', -0.34, 0.34, -0.42, 0.02, r[2], r[2] + 0.06, STEEL, 'b'); F.box('paint', -0.17, 0.17, -0.34, -0.02, r[2] + 0.06, r[2] + 0.24, 0x26272e, 'b'); [F.bar('metal', (e, -1.6, r[2]), (e, 0.9, r[2]), 0.04, 0.04, 0x55565e) for e in (-0.6, 0.6)]
F.tube('paint', [(0.17, -0.3, r[2] + 0.1), (0.6, -1.0, r[2] + 0.02), (0.62, -1.9, r[2] - 0.05)], 0.012, DARK, 4); hold(0.1); F.face('lamp', [(-0.13, -0.018, r[2] + 0.12), (0.13, -0.018, r[2] + 0.12), (0.13, -0.018, r[2] + 0.18), (-0.13, -0.018, r[2] + 0.18)], GREEN, (0, 1, 0), True); hold(1.0)


def beam(T, a, az, el, l, k, col=(0.012, 0.62, 0.13), w=0.04):
    """One thin beam from a (u, v, y), az across and el up in degrees, l metres till it is gone: two sheets through each other, bright along their middle."""
    p, q = math.radians(az), math.radians(el); d = (math.sin(p) * math.cos(q), math.cos(p) * math.cos(q), math.sin(q)); b = tuple(a[i] + d[i] * l for i in range(3)); s1 = (math.cos(p), -math.sin(p), 0.0); s2 = (-math.sin(p) * math.sin(q), -math.cos(p) * math.sin(q), math.cos(q)); g = tuple(c * k for c in col); o = (0.0, 0.0, 0.0); X = lambda c, s, e: (*T.P(c[0] + s[0] * e, c[1] + s[1] * e), c[2] + s[2] * e)
    for s, n in ((s1, s2), (s2, s1)):
        for e in (-1, 1):
            for m in (1, -1): L.raw('glow', [X(a, s, 0), X(b, s, 0), X(b, s, e * w), X(a, s, e * w * 0.5)], [g, o, o, o], out=T.D(tuple(c * m for c in n)))


for i in range(9): beam(T, (0, 0, r[2] + 0.15), -46 + 11.5 * i, 9 + 5 * abs(math.sin(i * 1.3)), 15 + 3 * math.cos(i * 2.1), 0.38)
for i, (t, d) in enumerate(((-62, 3.0), (-30, 3.3), (4, 3.5), (33, 3.2), (66, 2.9))): a = math.radians(t); L.chair(*L.xz(R, d * math.sin(a), 2.0 + d * math.cos(a)), 190 + 180 - t + (9, -14, 6, 0, -20)[i], (0x5f9ea8, 0xc97a8a, 0x8f7be0, 0x6f8f72, 0xd9a24a)[i])
cans(R, L.gy(R, -1.6, 4.4), (), ((-1.4, 4.0, 0.4), (1.9, 5.0, 2.0), (0.4, 4.6, 1.2), (2.5, 3.6, 0.1))); L.cooler(*L.xz(R, 3.1, 4.3), 30)

x, z = L.xz(R, -2.3, 1.5); L.board(x, z, 172, [('dB', '151,3', LIME)], 1.5, 0.5, 1.15, neon=LIME)          # (how loud it was)

# ---- the stage: a lorry's trailer dropped at the yard's end, its curtain drawn aside; behind the decks an equaliser of light bars, on its roof what everybody calls the station
S0 = (3388.2, -5478.4); T = L.T(*S0, 315); F = T.small(); lo, y = L.foot(T, -5.2, 5.2, -1.25, 1.25); bed, roof, a, b = y + 1.18, y + 4.0, 5.2, 1.25; CUR = 0x6f63b8
trailer(L, T, y, -a, a, 1.18); hold(0.6); T.box('metal', -a, a, -b, b, bed - 0.12, bed, 0x55606e, ''); T.box('boards', -a + 0.05, a - 0.05, -b + 0.05, b - 0.02, bed, bed + 0.015, 0x8a7762, 'bnswe')
T.box('metal', -a, a, -b, b, roof - 0.1, roof, 0xdfe1e6, ''); T.box('metal', a - 0.08, a, -b, b, bed, roof - 0.1, 0xd6d8de, 'tb'); T.box('metal', -a, -a + 0.08, -b, b, bed, roof - 0.1, 0xc9ccd4, 'tb'); T.box('metal', -a, a, b - 0.06, b + 0.03, roof - 0.3, roof + 0.02, 0x3f3a55, '')
for i in range(26):                                                       # (the curtain behind: closed, with its straps)
    u0, u1 = -a + 0.4 * i, -a + 0.4 * (i + 1); T.face('sheet', [(u0, -b, bed - 0.2), (u1, -b, bed - 0.2), (u1, -b, roof - 0.05), (u0, -b, roof - 0.05)], dim(CUR, 0.94 + 0.1 * (i % 2)), (0, -1, 0))
    if i % 2: F.box('paint', u0 - 0.03, u0 + 0.03, -b - 0.015, -b, bed - 0.34, bed + 0.5, WHITE, 's')
for s in (-1, 1):                                                         # (and before: pushed together at both ends)
    for i in range(9): e0, e1 = s * (a - 0.03 - i * 0.075), s * (a - 0.03 - (i + 1) * 0.075); v0, v1 = (b - 0.02, b + 0.12) if i % 2 else (b + 0.12, b - 0.02); T.face('sheet', [(e0, v0, bed - 0.2), (e1, v1, bed - 0.2), (e1, v1, roof - 0.28), (e0, v0, roof - 0.28)], dim(CUR, 0.85 + 0.2 * (i % 2)), (-s * (1 if v0 > v1 else -1), 0.6, 0))
    T.box('metal', *sorted((s * (a - 0.02), s * (a - 0.12))), b - 0.12, b - 0.02, bed, roof - 0.1, 0x9aa1a8, 'tb')
hold(1.0); L.solid(T, -a, a, -b, b + 0.05, roof); L.tube(T, [(-a + 0.8, b + 0.05, roof - 0.14), (a - 0.8, b + 0.05, roof - 0.14)], CYAN, 0.03)
# the equaliser: sixteen columns of nine bars
w0, y0, y1 = 3.45, bed + 0.12, roof - 0.34; hold(0.4); T.box('metal', -w0 - 0.1, w0 + 0.1, -0.72, -0.6, y0 - 0.1, y1 + 0.06, 0x17181f, 'n'); EQ = (4, 6, 8, 5, 3, 6, 9, 7, 4, 7, 8, 5, 6, 9, 5, 3)
for i, h in enumerate(EQ):
    for j in range(9):
        u0, u1 = -w0 + 2 * w0 * i / 16 + 0.045, -w0 + 2 * w0 * (i + 1) / 16 - 0.045; q0, q1 = y0 + (y1 - y0) * j / 9 + 0.03, y0 + (y1 - y0) * (j + 1) / 9 - 0.03; on = j < h or j == h + 1; c = CYAN if j < 4 else PINK if j < 7 else LIME; hold(0.05 if on else 0.4); (T if on else F).face('lamp' if on else 'paint', [(u0, -0.59, q0), (u1, -0.59, q0), (u1, -0.59, q1), (u0, -0.59, q1)], c if on else dim(c, 0.22), (0, 1, 0), on)
hold(1.0); L.halo(T, 0, -0.5, (y0 + y1) / 2, 4.6, 1.9, PINK, 0.3, 14)
for i, (c, u) in enumerate((((0.9, 0.06, 0.32), -2.9), ((0.05, 0.6, 0.68), -1.75), ((0.5, 0.75, 0.08), -0.6), ((0.9, 0.06, 0.32), 0.6), ((0.05, 0.6, 0.68), 1.75), ((0.5, 0.75, 0.08), 2.9))):          # (lamps under the roof's edge, their short beams)
    hold(0.5); F.box('paint', u - 0.11, u + 0.11, 0.78, 1.02, roof - 0.42, roof - 0.12, 0x26272e, 't'); hold(1.0); beam(T, (u, 0.9, roof - 0.42), (-28, 16, -9, 9, -16, 28)[i], -58, 3.4, 0.3, c, 0.3)
# the decks, a laptop, the loudspeakers on the bed and before it
hold(0.5); T.box('sheet', -1.05, 1.05, 0.15, 0.85, bed, bed + 0.98, 0x26242f, 'b'); t = bed + 0.98; L.word(F, 0, 0.856, bed + 0.36, 'LAUANTAI', 0.26, 0xf4e9ff, 'lamp', 'slant', lit=True, keep=0.2); hold(0.5)
for s in (-1, 1): F.box('paint', s * 0.68 - 0.24, s * 0.68 + 0.24, 0.27, 0.71, t, t + 0.09, 0x4a4b55, 'b'); F.lathe('paint', s * 0.68 - 0.04, 0.49, [(0.17, t + 0.09), (0.17, t + 0.105)], 0x1c1d23, 14); F.lathe('lamp', s * 0.68 - 0.04, 0.49, [(0.05, t + 0.106), (0.0, t + 0.107)], PINK if s < 0 else CYAN, 8, cap=False); F.bar('metal', (s * 0.68 + 0.18, 0.66, t + 0.13), (s * 0.68 + 0.07, 0.42, t + 0.12), 0.015, 0.015, STEEL)
F.box('paint', -0.19, 0.19, 0.3, 0.68, t, t + 0.08, 0x33343d, 'b'); [F.box('lamp', -0.14 + i * 0.07, -0.11 + i * 0.07, 0.4 + 0.06 * (i % 2), 0.43 + 0.06 * (i % 2), t + 0.08, t + 0.095, (LIME, PINK, CYAN, AMBER, LIME)[i], 'b', True) for i in range(5)]
for s in (-1, 1):
    T.box('paint', s * 4.02 - 0.42, s * 4.02 + 0.42, -0.45, 0.35, bed, bed + 2.05, 0x26272e, 'b'); [cone(F, (s * 4.02, 0.36, bed + h), (0, 0, 1), (0, 1, 0), r) for h, r in ((0.42, 0.33), (1.15, 0.33))]; F.box('paint', s * 4.02 - 0.34, s * 4.02 + 0.34, 0.35, 0.37, bed + 1.6, bed + 1.92, 0x4a4b55, 'nb')
    for i in range(2): u = s * (3.3 + i * 0.98); g = L.gy(T, u, 1.95); hold(0.5); T.box('paint', u - 0.46, u + 0.46, 1.6, 2.3, g, g + 0.66, 0x2c2d35, 'b'); cone(F, (u, 2.31, g + 0.33), (0, 0, 1), (0, 1, 0), 0.27, CYAN if i else PINK)
    L.solid(T, *sorted((s * 2.8, s * 4.8)), 1.55, 2.33, y + 0.66)
T.box('metal', -0.55, 0.55, b + 0.05, b + 0.35, y + 0.55, y + 0.6, 0x8d939b, ''); T.box('metal', -0.55, 0.55, b + 0.35, b + 0.65, y + 0.22, y + 0.27, 0x8d939b, ''); [F.bar('metal', (s * 0.55, b + 0.68, y), (s * 0.55, b + 0.02, y + 0.95), 0.05, 0.05, 0x6b6c75, skip='az') for s in (-1, 1)]          # (the steps up)

# TEKNO: glowing letters with a tube bent along their middle and another round their edge, on a dark board; the same word from behind for who comes down Tuusulantie
def letters(T, v, y, h, word, face, inner, outer):
    ask = h / 0.69; B = {}                                                # (the toolbox's capitals are 0.69 of the height it is asked for)
    for c in word: xs = [p[0] for f, _ in outline(c, ask, 'sans')[0] for p in f]; B[c] = (min(xs), max(xs))
    gap = h * 0.13; u = -(sum(r - l for l, r in (B[c] for c in word)) + gap * (len(word) - 1)) / 2; e = h * 0.115
    for c in word:
        l, r = B[c]; u -= l; l, r = l + e, r - e; X = lambda *p: [(u + a, v + 0.05, y + b) for a, b in p]; t = h - e * 0.9; S = dict(T=[X((l - e * 0.3, t), (r + e * 0.3, t)), X((0, t), (0, e * 0.5))], E=[X((r, t), (l, t), (l, e), (r, e)), X((l, h * 0.505), (r - e * 0.4, h * 0.505))], K=[X((l, h - e * 0.5), (l, e * 0.5)), X((r - e * 0.5, h - e * 0.7), (l + e * 0.2, h * 0.38)), X((l + (r - l) * 0.36, h * 0.6), (r - e * 0.1, e * 0.7))],
              N=[X((l, e * 0.5), (l, h - e), (r, e), (r, h - e * 0.5))], O=[X(*(((r - e * 0.1) * math.cos(2 * math.pi * i / 16), h / 2 + (h / 2 - e * 0.95) * math.sin(2 * math.pi * i / 16)) for i in range(17)))])[c]
        L.word(T, u, v, y, c, ask, face, 'lamp', 'sans', lit=True, keep=0.05)
        if outer is not None: L.neon(T, u, v, y, c, ask, outer, 'sans', r=0.03, halo=0)
        for q in S: L.tube(T, q, inner, 0.042, 5)
        u += B[c][1] + gap


H = 1.85; f = roof + 0.66; hold(0.5); T.box('metal', -4.55, 4.55, -0.26, -0.12, f - 0.3, f + H + 0.3, 0x241f38, ''); hold(0.6)
for i in range(6): u = -4.25 + 1.7 * i; T.bar('metal', (u, -0.3, roof), (u, -0.3, f + H + 0.2), 0.08, 0.08, 0x55565e, skip='a'); F.bar('metal', (u, -1.15, roof), (u, -0.3, f + H * 0.7), 0.05, 0.05, 0x55565e, skip='az')
hold(1.0); letters(T, -0.1, f, H, 'TEKNO', 0xe8337f, 0xffe3f0, CYAN); BK = L.T(*S0, 135); letters(BK, 0.36, f, H, 'TEKNO', 0x5a3fc0, 0xd9ccff, None)
for t, v, c in ((T, -0.08, CYAN), (BK, 0.3, PINK)): L.tube(t, [(-4.45, v, f - 0.2), (4.45, v, f - 0.2), (4.45, v, f + H + 0.2), (-4.45, v, f + H + 0.2), (-4.45, v, f - 0.2)], c, 0.03)
L.halo(T, 0, -0.3, f + H / 2, 6.2, 2.5, PINK, 0.12, 18); x, z = L.xz(T, 0, 4.4); L.pool(x, z, 4.6, PINK, 0.19, 18, oval=1.6, deg=315); x, z = L.xz(T, 0, 2.6); L.pool(x, z, 2.6, CYAN, 0.1, 16, oval=2.0, deg=315)

for e, az, el, c in ((-4.2, -24, 66, (0.6, 0.06, 0.26)), (4.2, 30, 62, (0.05, 0.42, 0.5))): F.lathe('paint', e, -0.75, [(0.2, roof), (0.2, roof + 0.12), (0.26, roof + 0.2), (0.26, roof + 0.44)], 0x33343d, 10); beam(T, (e, -0.75, roof + 0.44), az, el, 46, 0.085, c, 1.5)          # (two searchlights: the yard is found by them from the motorway)

F.box('paint', 5.7, 6.6, -0.45, 0.15, y + 0.12, y + 0.72, 0xe0a83c, ''); F.box('metal', 5.75, 6.55, -0.4, 0.1, y + 0.02, y + 0.12, 0x33343b, ''); [F.bar('metal', (5.68, v, y + 0.8), (6.62, v, y + 0.8), 0.035, 0.035, 0x33343b) for v in (-0.48, 0.18)]; F.tube('metal', [(6.5, -0.1, y + 0.72), (6.5, -0.1, y + 0.95), (6.6, -0.1, y + 1.0)], 0.03, 0x6b6c75, 6); F.tube('paint', [(5.7, 0.0, y + 0.3), (5.45, 0.2, y + 0.03), (5.3, 0.1, y + 0.3), (5.21, 0.1, y + 1.2)], 0.02, 0xe5703f, 4); L.solid(T, 5.7, 6.6, -0.45, 0.15, y + 0.8)          # (its generator)
D = L.T(*L.xz(T, -5.9, 1.9), 322); g = L.gy(D); D.lathe('metal', 0, 0, [(0.03, g - 0.1), (0.03, g + 2.2)], 0x9aa1a8, 6); hold(0.3); D.box('paint', -0.42, 0.42, 0.03, 0.05, g + 1.55, g + 2.15, 0xf4f1e9, ''); L.word(D, 0, 0.055, g + 1.88, 'YÖRAUHA', 0.17, 0x2a3f80, keep=0.4); L.word(D, 0, 0.055, g + 1.64, 'KLO 22–07', 0.17, 0x2a3f80, keep=0.4); hold(1.0); L.post(D, 0, 0, 0.1, 2.2)          # (hush after ten, says the yard's own sign)

# ---- what lies between the two rows' tails, and the sign nobody has ever minded
x, z = at(-7.7, 0.05); T = L.T(x, z, 8.5); F = T.small(); y = L.gy(T); disc = lambda r, n=20: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]; T.lathe('metal', 0, 0, [(0.2, y - 0.02), (0.2, y + 0.05), (0.035, y + 0.09), (0.03, y + 2.95)], 0x9aa1a8, 8); hold(0.2); D = [(p, q + y + 2.62) for p, q in disc(0.33)]
T.face('paint', [(p, 0.045, q) for p, q in D], 0xc22d3a, (0, 1, 0)); T.face('metal', [(p, -0.03, q) for p, q in D], 0x8d939b, (0, -1, 0)); T.face('paint', [(p * 0.8, 0.05, y + 2.62 + q * 0.8) for p, q in disc(0.33)], 0x2f5fc0, (0, 1, 0)); T.face('paint', [(-0.21, 0.056, y + 2.79), (-0.17, 0.056, y + 2.83), (0.21, 0.056, y + 2.45), (0.17, 0.056, y + 2.41)], 0xc22d3a, (0, 1, 0))
T.box('paint', -0.36, 0.36, 0.035, 0.05, y + 1.98, y + 2.22, 0xf0d25a, 'n'); L.word(F, 0, 0.054, y + 2.12, 'EI KOSKE', 0.065, 0x22232a); L.word(F, 0, 0.054, y + 2.02, 'LAUANTAITA', 0.065, 0x22232a); hold(1.0); L.post(T, 0, 0, 0.2, 2.9)
x, z = at(1.3, 0.1); L.pallets(x, z, 14, 4, cushion=None); T = L.T(x, z, 14); cans(T, L.gy(T) + 0.58, ((-0.4, 0.1), (-0.3, -0.12), (0.1, 0.2), (0.35, -0.05), (0.42, 0.18)), ((0.9, 0.4, 0.5), (-0.9, -0.6, 2.0))); L.boombox(*L.xz(T, 0.02, -0.18), 14, y=L.gy(T) + 0.58)
for s, e, d, c in ((2.75, 0.2, 200, 0x8f7be0), (0.1, 0.55, 20, 0x5f9ea8), (0.0, -0.5, -20, 0xd97a9c)): L.chair(*at(s, e), d, c)
L.rims(*at(-3.0, 0.35), 0, 4, 0xe9e9ee, 5); L.rims(*at(-2.35, -0.15), 0, 3, 0xe9e9ee, 5); L.jack(*at(-4.4, 0.2), 98); L.cooler(*at(-1.4, -0.3), 40, 0xc97a8a); L.tyres(*at(4.9, -0.2), 3)
x, z = at(-0.1, -5.0); L.parts(x, z, 98.5, 0x3d3a55, 'VAIHDOSSA'); x, z = at(0.2, -3.2); L.engine(x, z, 30); L.cans(*at(-1.0, -2.6), 100, 2)

# ---- the rows on the yard's two sides
for i, (what, e, turn) in enumerate((('civic #c21a20', 0.1, 3), ('', 0, 0), ('golf2 #0f4d38', 0.0, 180), ('e36 #e3ab12', 0.15, -3), ('v940 #14233f', 0.1, 178))):          # (two of them with their tails to the lane, open)
    if not what: continue
    x, z, d = 3377.35 + 0.196 * 3.1 * i + e, -5448.4 - 0.98 * 3.1 * i, (281.3 + turn) % 360; k, paint = what.split(' ')
    if abs(turn) < 90: L.car(x, z, d, what)
    else: own(x, z, d, what); gate(x, z, d, k, int(paint[1:], 16), 112, (LIME,) if i == 2 else (AMBER,))
L.car(3379.4, -5440.6, 318, 's2 #c4c8cc'); L.car(3411.3, -5465.4, 93, 'rx7 #c9ccd0')
for i, (what, e, d) in enumerate((('s2 #0b4a36', 0.0, 91), ('civic #22252a', -0.3, 86), ('e36 #5a2f94', 0.1, 92))): L.car(3409.9 + e, -5456.0 - 3.0 * i, d, what)

def board(T, u, v, y, text, h, col):
    """A short word in tube on a dark board on a wall."""
    w = outline(text, h, 'slim')[1] + 0.24; hold(0.6); T.box('metal', u - w, u + w, v, v + 0.09, y, y + h * 0.69 + 0.3, 0x2a2740, 'n'); hold(1.0); L.neon(T, u, v + 0.06, y + 0.15, text, h, col, r=0.016, halo=0.1); L.tube(T, [(u - w + 0.05, v + 0.11, y + 0.05), (u + w - 0.05, v + 0.11, y + 0.05)], col, 0.012)


# ---- the two long service halls on the yard's street side, one of them open for the night
T, y = L.hall(3417.3, -5458.9, 90, 8.8, 9.2, 4.3, 2, (), None, 0xe6e4df, 0xc9d3dc, 0x4a4470, PINK, 'panels'); board(T, 0, 4.61, y + 3.42, 'HUOLTO 24 H', 0.48, CYAN)
T, y = L.hall(3415.6, -5472.0, 90, 9.0, 9.0, 4.3, 2, (1,), None, 0xe6e4df, 0xc9d3dc, 0x4a4470, PINK, 'panels', lifts=(1,)); board(T, 0, 4.51, y + 3.42, 'PESU', 0.6, PINK); x, z = L.xz(T, 2.25, -0.2); L.car(x, z, 90, 'golf2 #40359a', y - M.ground(x, z) + 1.3)

L.mural((3412.8, -5454.4), (3421.9, -5454.4), 3.5, 'nelonen'); L.mural((3420.0, -5476.6), (3411.2, -5476.6), 3.5, 'yö'); L.vending(3410.7, -5476.0, 90, 0xe9e6ef, CYAN); L.rubbish(3410.6, -5475.1, 0x8f7be0)

# ---- supper: a trailer, its bulbs, two who came for it
L.trailer(3408.0, -5432.6, 180, 'NAKIT', 0xf2b8c6, 0xfff2dc, PINK); T = L.T(3408.0, -5432.6, 180); y = L.foot(T, -2.2, 2.2, -1.05, 1.05)[1] + 2.75; L.sausage(T, 0.1, -0.35, y + 0.62, 3.0); [T.small().bar('metal', (u, -0.35, y), (u, -0.35, y + 0.45), 0.06, 0.06, 0x55565e, skip='az') for u in (-0.7, 0.9)]; L.picnic(3405.2, -5436.4, 168); L.picnic(3409.6, -5436.9, 186); L.rubbish(3403.9, -5434.0); T = L.T(3405.2, -5436.4, 168); cans(T, L.gy(T) + 0.76, ((-0.5, 0.1), (0.2, -0.1), (0.3, 0.12)))
L.lights([(3403.0, -5432.6), (3403.4, -5438.7), (3411.4, -5438.7), (3411.6, -5432.4)], h=3.7); L.car(3400.2, -5432.0, 184, 's14 ~a01c2a'); L.car(3397.2, -5432.3, 177, 'v940 #5a1418'); L.bike(3403.9, -5429.6, 200, 0x3f5f9a); L.bike(3402.7, -5429.4, 196, 0xb0405a)

# ---- a skip for a table at the yard's corner, a trolley from some shop far away
T = L.T(3398.0, -5486.6, 333.4); F = T.small(); lo, y = L.foot(T, -1.5, 1.5, -0.85, 0.85); hold(0.5); c = 0x4f8f8a
for (u0, u1), w0, w1 in (((-1.05, 1.05), y + 0.12, y + 1.15),):
    for s in (-1, 1): T.face('metal', [(-1.05, s * 0.8, w0), (1.05, s * 0.8, w0), (1.65, s * 0.86, w1), (-1.65, s * 0.86, w1)], lambda u, v, q: mixed(c, 0x9b6a4c, 0.55 if q < y + 0.3 else 0.1), (0, s, -0.05)); T.face('metal', [(s * 1.05, -0.8, w0), (s * 1.05, 0.8, w0), (s * 1.65, 0.86, w1), (s * 1.65, -0.86, w1)], dim(c, 0.9), (s, 0, -0.5)); [F.bar('metal', (e, s * 0.82, w0), (e * 1.3, s * 0.89, w1), 0.07, 0.07, dim(c, 0.85), skip='az') for e in (-0.92, 0.92)]; F.tube('metal', [(s * 1.2, -0.95, y + 0.75), (s * 1.2, 0.95, y + 0.75)], 0.05, 0x33343b, 6); T.box('metal', *sorted((s * 1.6, s * 1.72)), -0.92, 0.92, w1 - 0.06, w1 + 0.03, dim(c, 1.1), '')
    for s in (-1, 1): T.box('metal', -1.7, 1.7, *sorted((s * 0.84, s * 0.95)), w1 - 0.06, w1 + 0.03, dim(c, 1.1), '')
    T.face('paint', [(-1.55, -0.84, w1 - 0.16), (1.55, -0.84, w1 - 0.16), (1.55, 0.84, w1 - 0.16), (-1.55, 0.84, w1 - 0.16)], 0x5a5560, (0, 0, 1))
for i in range(4): T.box('wood', -1.75 + 0.02 * i, 0.55 + 0.05 * (i % 2), -0.62 + i * 0.32, -0.62 + i * 0.32 + 0.29, y + 1.18, y + 1.215, dim(WOOD, 0.85 + 0.2 * noise(i, 4)), '')
for u, v, h, q in ((0.95, -0.3, 0.42, 0x9a7f62), (1.25, 0.35, 0.3, 0xb99a78), (0.8, 0.4, 0.22, 0x8f9ba6)): T.box('paint', u - 0.22, u + 0.22, v - 0.2, v + 0.2, y + 0.95, y + 0.95 + h, q, 'b')
hold(1.0); L.solid(T, -1.7, 1.7, -0.92, 0.92, y + 1.2); L.word(F, 0, 0.875, y + 0.5, 'EI ROSKIA', 0.24, 0xf1efe8, font='sans', keep=0.4)
cans(T, y + 1.215, ((-1.5, 0.3), (-1.35, -0.2), (-1.1, 0.42), (-0.9, -0.42), (-0.62, 0.1), (-0.5, 0.25), (-0.1, -0.3), (0.05, 0.3), (0.3, 0.05), (-1.2, 0.05), (0.32, 0.46)), ((-0.6, 1.4, 0.6), (0.4, 1.7, 1.8), (1.3, 1.3, 0.2), (-1.9, 1.5, 2.6), (2.1, 0.7, 1.1))); L.boombox(*L.xz(T, -0.3, -0.45), 333, y=y + 1.215, col=0xc97a8a)
T = L.T(3394.9, -5484.0, 20); F = T.small(); y = L.gy(T) + 0.02; hold(0.4); G = 0xc3c8ce; w = lambda h: 0.2 + 0.05 * h; r0, r1 = 0.42, 0.95                       # (the trolley, u its length)
for h in (0.0, 0.33, 0.66, 1.0): q = y + r0 + (r1 - r0) * h; e0, e1 = -0.36 - 0.05 * h, 0.36 + 0.1 * h; P4 = [(e0, -w(h), q), (e1, -w(h) * 0.85, q), (e1, w(h) * 0.85, q), (e0, w(h), q)]; [F.bar('metal', m, n, 0.014, 0.014, G, skip='az') for m, n in zip(P4, P4[1:] + P4[:1])]
for i in range(7):
    for s in (-1, 1): e = -0.36 + 0.72 * i / 6; F.bar('metal', (e, s * w(0) * (1 - 0.15 * i / 6), y + r0), (e * 1.18 + 0.02, s * w(1) * (1 - 0.15 * i / 6), y + r1), 0.012, 0.012, G, skip='az')
for i in range(3):
    for s, e in ((-1, 0.41), (1, 0.46)): v = -0.13 + 0.13 * i; F.bar('metal', (s * 0.36, v, y + r0), (s * e, v * 1.2, y + r1), 0.012, 0.012, G, skip='az')
    F.bar('metal', (-0.36, -0.13 + 0.13 * i, y + r0), (0.36, -0.13 + 0.13 * i, y + r0), 0.012, 0.012, G, skip='az')
for s in (-1, 1): F.bar('metal', (-0.42, s * 0.2, y + 0.16), (0.42, s * 0.16, y + 0.16), 0.03, 0.03, STEEL); F.bar('metal', (-0.42, s * 0.2, y + 0.16), (-0.36, s * 0.2, y + r0), 0.03, 0.03, STEEL, skip='az'); F.bar('metal', (0.4, s * 0.16, y + 0.16), (-0.3, s * 0.18, y + r0), 0.025, 0.025, STEEL, skip='az'); [F.lathe('paint', e, s * 0.18, [(0.05, y), (0.05, y + 0.1)], RUBBER, 6) for e in (-0.4, 0.4)]
F.bar('paint', (-0.5, -0.26, y + 1.03), (-0.5, 0.26, y + 1.03), 0.04, 0.04, 0xe5503f); [F.bar('metal', (-0.41, s * 0.25, y + r1), (-0.5, s * 0.25, y + 1.03), 0.02, 0.02, G, skip='az') for s in (-1, 1)]; hold(0.3)
for i, (u, v, c) in enumerate(((-0.2, 0.05, 0xf58fc0), (0.05, -0.06, 0x7fe0d8), (0.24, 0.06, 0xcdf07a))): F.box('paint', u - 0.12, u + 0.12, v - 0.09, v + 0.09, y + r0 + 0.01, y + r0 + 0.17 + 0.05 * i, c, 'b')
hold(1.0); L.post(T, 0, 0, 0.35, 1.0)

# ---- the yard's own light, and what the tyres left: circles on the open ground before the pumps, bent lines out to the road by both ways
L.flood(3375.4, -5456.1, 281, 9.0, 2, throw=9, k=0.16)
L.donut(3385.6, -5431.6, 4.2, 2.1, 0.4); L.donut(3390.6, -5434.6, 3.3, 1.5, 2.2, dark=0.46); L.burn((3403.4, -5468.0), (3421.5, -5486.6), -4.5); L.burn((3399.0, -5442.4), (3423.0, -5446.8), 1.6); L.burn((3386.4, -5446.0), (3386.2, -5462.0), 0.8, dark=0.5)
L.S.clear((3377, -5447), (3379.6, -5462), (3383.0, -5475.0), (3391, -5485), (3400, -5489.4), (3403, -5470), (3412, -5466), (3412, -5447)); L.S.clear((3410.8, -5477), (3420.3, -5477), (3422.2, -5454), (3412, -5454))
L.done()
