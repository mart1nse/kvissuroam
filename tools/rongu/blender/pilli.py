"""Valga mnt 1 in Rõngu, the long house of brick that bends round the park (the instrument museum, Pilli muuseum, is in its far wing), and the green
timber houses beside it, Valga mnt 3 (Martin, 23 Dec 2026, with street pictures: "detaisl these parts, use of course blender as previously").
Heights and roofs from the laser flight, the openings' places from the slanted air photo and the pictures. Set down as centre.py's:

    FONTS=<folder> /path/to/python-with-bpy tools/rongu/blender/pilli.py [--samples 48] [--only wing_s]

FONTS holds unifrakturcook.ttf (an open font, npm @fontsource/unifrakturcook): the museum's name on its gate.
"""
import math
import os
import sys

from homes import *                                               # noqa: F401,F403
from homes import S, T, At, Face, Ground, split, unit             # noqa: E402
from places import box4                                           # noqa: E402
from street import poly                                           # noqa: E402
from centre import label                                          # noqa: E402

BLACK = os.path.join(os.environ.get('FONTS', '/usr/share/fonts'), 'unifrakturcook.ttf')
G = Ground('pilli', (-8455.0, 14285.0), (-0.737, -0.676), 30.07)
RED, REDOLD, YEL, YELOLD, STUC, STUCD = 0xbf8268, 0xa06c58, 0xbfa27f, 0x957e68, 0xeae7e2, 0xcfcac6
TILE, TILEOLD, NEWTILE, SHING, SHINGD, ZINC, OCHRE, SLATE = 0x937066, 0x7a6d64, 0xb87a60, 0x857a78, 0x66605f, 0xa3a7ac, 0xd0a562, 0x6f6c72


# ------------------------------------------------------------------ roofs of any outline, their courses level; plates of stucco with an arch cut out of them
def clip2(P, n, d):
    """A convex outline (u, w) where u*n0 + w*n1 <= d."""
    out = []
    for a, b in zip(P, P[1:] + P[:1]):
        x, y = a[0] * n[0] + a[1] * n[1] - d, b[0] * n[0] + b[1] * n[1] - d
        if x <= 1e-9: out.append(a)
        if (x < -1e-9 and y > 1e-9) or (x > 1e-9 and y < -1e-9): t = x / (x - y); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def roof(k, P, col, old, seed, row=0.36, wide=2.4, step=0.024, tone=0.12, amt=0.8, waves=0.0, wave=0.032, to='wall', flat=0.0):
    """A plane of roof: P its corners (s, r, y), convex, in courses row high, each lifted at its foot. waves: how far apart its rolls (pantiles) or ribs (sheet) run up it; flat: how
    wide a rib's top is."""
    n = [0.0, 0.0, 0.0]
    for a, b in zip(P, P[1:] + P[:1]): n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(sum(x * x for x in n)) * (1 if n[2] > 0 else -1); n = [x / l for x in n]; h = math.hypot(n[0], n[1]) or 1; u = (-n[1] / h, n[0] / h, 0.0)
    w = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]); w = w if w[2] > 0 else tuple(-x for x in w); O = P[0]
    Q = [(sum((p[i] - O[i]) * u[i] for i in range(3)), sum((p[i] - O[i]) * w[i] for i in range(3))) for p in P]
    at = lambda q, e=0.0: tuple(O[i] + u[i] * q[0] + w[i] * q[1] + n[i] * e for i in range(3))
    W0, W1 = min(q[1] for q in Q), max(q[1] for q in Q); m = max(1, round((W1 - W0) / row)); U0, U1 = min(q[0] for q in Q), max(q[0] for q in Q); c = max(1, round((U1 - U0) / wide))
    ton = lambda q: mix(col, old, min(1.0, amt * max(0.0, 0.5 * noise((seed, 1), q[0] / 1.9, q[1] / 1.4) + 0.3 * noise((seed, 2), q[0] / 0.7, q[1] / 0.6) + 0.2 * noise((seed, 3), q[0] / 5, q[1] / 4) - 0.3) * 2.0))
    for j in range(m):
        a, b = W0 + (W1 - W0) * j / m, W0 + (W1 - W0) * (j + 1) / m; R = clip2(clip2(Q, (0, -1), -a), (0, 1), b)
        if len(R) < 3: continue
        for i in range(c):
            p, q = U0 + (U1 - U0) * i / c, U0 + (U1 - U0) * (i + 1) / c; X = clip2(clip2(R, (-1, 0), -p), (1, 0), q)
            if len(X) < 3: continue
            g = 1 - tone / 2 + tone * rnd(seed, i, j); quad(k, to, [at(x, step * (b - x[1]) / (b - a)) for x in X], [shade(ton(x), g) for x in X], n)
        E = [x[0] for x in R if abs(x[1] - a) < 1e-6]
        if step and j and len(E) > 1: quad(k, 'trim', [at((min(E), a)), at((max(E), a)), at((max(E), a), step), at((min(E), a), step)], shade(col, 0.55), tuple(-x for x in w))
    if waves:
        def reach(x):
            y = []
            for a, b in zip(Q, Q[1:] + Q[:1]):
                if (a[0] - x) * (b[0] - x) <= 0 and abs(a[0] - b[0]) > 1e-9: y.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
            return (min(y), max(y)) if len(y) > 1 else None
        N = max(1, round((U1 - U0) / waves)); e = (U1 - U0) / N; o = step * 0.6
        for i in range(N):
            x = U0 + e * (i + 0.5); hw = e * 0.38 if not flat else flat; k0 = [reach(x - hw), reach(x), reach(x + hw)]
            if any(r is None or r[1] - r[0] < 0.25 for r in k0): continue
            for p, q, r0, r1, g in ((x - hw, x, k0[0], k0[1], 1.06), (x, x + hw, k0[1], k0[2], 0.9)):
                for y0, y1 in ((0, 0.5), (0.5, 1)):
                    z = lambda r, y: r[0] + (r[1] - r[0]) * y; H = lambda v: o + (wave if v == x else 0)
                    pts = [(p, z(r0, y0)), (q, z(r1, y0)), (q, z(r1, y1)), (p, z(r0, y1))]; sd = -1 if p < x else 1
                    quad(k, 'trim', [at(v, H(v[0])) for v in pts], [shade(ton(v), g) for v in pts], tuple(n[b] + u[b] * sd * 0.7 for b in range(3)))


def plate(k, f, pieces, d0, d1, col, to='wall'):
    """A flat piece standing from d0 to d1 off the wall: pieces of stations (s, foot, top), left to right."""
    for P in pieces:
        for (a, p, q), (b, u, v) in zip(P, P[1:]):
            if b - a < 1e-6: continue
            f.quad(k, to, [(a, d1, p), (b, d1, u), (b, d1, v), (a, d1, q)], col); f.quad(k, to, [(a, d0, q), (b, d0, v), (b, d1, v), (a, d1, q)], shade(col, 1.03), (q - v, 0, b - a)); f.quad(k, to, [(a, d0, p), (b, d0, u), (b, d1, u), (a, d1, p)], shade(col, 0.86), (p - u, 0, a - b))
        for (s, p, q), w in ((P[0], -1), (P[-1], 1)): f.quad(k, to, [(s, d0, p), (s, d1, p), (s, d1, q), (s, d0, q)], shade(col, 0.94), (w, 0, 0))


def arched(half, sp, rise): return lambda x: sp + rise * math.sqrt(max(0.0, 1 - (x / half) ** 2)) if abs(x) < half else sp


def head(c, half, sp, rise, tops, ear=None, n=5):
    """The pieces of a head over an arch: tops: (from, to, height at each) for the right half, mirrored; past the opening it ends at ear."""
    A = arched(half, sp, rise); out = []; ear = sp if ear is None else ear
    for a, b, p, q in [(-b, -a, q, p) for a, b, p, q in reversed(tops)] + list(tops):
        xs = sorted({a, b, *(x for x in (-half, half) if a < x < b), *(half * math.cos(math.pi * i / (2 * n)) * w for i in range(2 * n + 1) for w in (1,) if a < half * math.cos(math.pi * i / (2 * n)) * w < b)})
        for x0, x1 in zip(xs, xs[1:]):
            y = (lambda x: A(x)) if abs(x0 + x1) / 2 < half else (lambda x: ear)
            out.append([(c + x, y(x), p + (q - p) * (x - a) / (b - a)) for x in (x0, x1)])
    return out


def lights(k, f, c, y0, half, sp, rise, g, us, ys, frame, seed, bar=0.035, edge=0.07, thick=(), solid=0, skin=None, tone=None):
    """What stands in an arched opening: panes between bars at us (-1 to 1) and ys (heights) up to the arch; solid: how many of its lowest rows are boards."""
    A = arched(half, sp, rise); tone = tone or T.sky(seed); U = [c + half * u for u in us]
    for i, (p, q) in enumerate(zip(U, U[1:])):
        for j, (u, v) in enumerate(zip(ys, ys[1:] + [None])):
            if v is None: v0, v1 = A(p - c), A(q - c); m = (p + q) / 2; pts = [(p, g, u), (q, g, u), (q, g, max(v1, u)), (m, g, A(m - c)), (p, g, max(v0, u))]
            else: pts = [(p, g, u), (q, g, u), (q, g, v), (p, g, v)]
            if j < solid: f.quad(k, 'wall', pts, skin or frame); f.block(k, 'wall', p + 0.09, q - 0.09, g, g + 0.02, u + 0.1, v - 0.08, shade(skin or frame, 1.03), 0.02, flat=True) if q - p > 0.3 else None; continue
            kind, lo, hi = tone(i, j); f.quad(k, kind, pts, lo)
    for i, x in enumerate(U):
        w = edge if i in (0, len(U) - 1) or i in thick else bar; a = x if i == 0 else x - w if i == len(U) - 1 else x - w / 2; T.bar_on(k, f, a, a + w, y0, A(x - c) if 0 < i < len(U) - 1 else sp, g, g + 0.05, frame)
    for j, y in enumerate(ys): w = edge if j == 0 or (solid and j == solid) or j == len(ys) - 1 else bar; T.bar_on(k, f, c - half, c + half, y if j == 0 else y - w / 2, (y if j == 0 else y - w / 2) + w, g, g + 0.045, frame)
    n = 8; X = [c - half * math.cos(math.pi * i / n) for i in range(n + 1)]
    for a, b in zip(X, X[1:]): f.quad(k, 'wall', [(a, g + 0.05, A(a - c) - edge), (b, g + 0.05, A(b - c) - edge), (b, g + 0.05, A(b - c)), (a, g + 0.05, A(a - c))], frame)


def reveal(k, f, c, y0, half, sp, rise, d1, g, col, n=8, foot=None):
    A = arched(half, sp, rise); X = [c - half * math.cos(math.pi * i / n) for i in range(n + 1)]
    for s, w in ((c - half, 1), (c + half, -1)): f.quad(k, 'wall', [(s, d1, y0), (s, g, y0), (s, g, sp), (s, d1, sp)], shade(col, 0.92), (w, 0, 0))
    for a, b in zip(X, X[1:]): f.quad(k, 'wall', [(a, d1, A(a - c)), (b, d1, A(b - c)), (b, g, A(b - c)), (a, g, A(a - c))], shade(col, 0.86), (0, 0, -1))
    f.quad(k, 'wall', [(c - half, d1, y0), (c + half, d1, y0), (c + half, g, y0), (c - half, g, y0)], foot or shade(col, 0.95), (0, 0, 1))


def window(k, f, c, seed, y0=1.2, sp=3.35, half=0.56, jamb=0.3, d=0.0, sill=SLATE, top=0.28):
    """An arched window in its surround of white stucco: shoulders, a stepped key stone, a dark sill. Gives back the hole it wants in the wall."""
    rise, e = 0.24, half + jamb; g = d - 0.2; y1 = sp + rise; top = y1 + top
    reveal(k, f, c, y0, half, sp, rise, d + 0.06, g, STUC)
    plate(k, f, [[(c - e, y0, sp), (c - half, y0, sp)], [(c + half, y0, sp), (c + e, y0, sp)], *head(c, half, sp, rise, [(0.0, 0.17, top + 0.2, top + 0.2), (0.17, 0.32, top + 0.07, top + 0.05), (0.32, half + 0.06, top, top - 0.08), (half + 0.06, e, top - 0.2, top - 0.26)])], d, d + 0.06, STUC)
    f.block(k, 'wall', c - 0.13, c + 0.13, d + 0.06, d + 0.1, y1 - 0.02, top + 0.2, shade(STUC, 1.02), 0.012)
    for w in (-1, 1): f.block(k, 'wall', c + w * (e + 0.03) - 0.07, c + w * (e + 0.03) + 0.07, d, d + 0.08, sp + 0.02, sp + 0.1, STUC, 0.012)
    f.block(k, 'wall', c - e - 0.1, c + e + 0.1, d - 0.02, d + 0.14, y0 - 0.13, y0, sill, 0.02)
    lights(k, f, c, y0, half, sp, rise, g, (-1, -0.5, 0, 0.5, 1), [y0, y0 + 0.62, y0 + 1.22, y0 + 1.62, y0 + 1.95], STUC, (seed, c), thick=(2,))
    return (c - half, c + half, y0, y1)


def gate(k, f, c, seed, y0=0.35, sp=3.45, half=1.55, d=0.0, kind='glass', key=True):
    """A cart gate under a bent lintel of stucco: glazed over a panel (glass), of white boards (planks) or both (door)."""
    rise = 0.3; g = d - 0.24; y1 = sp + rise; L = 0.26; reveal(k, f, c, y0, half, sp, rise, d + 0.03, g, shade(STUC, 0.94), foot=0x9a9698)
    A = arched(half, sp, rise); xs = [-half + 2 * half * i / 12 for i in range(13)]
    plate(k, f, [[(c + x, A(x), A(x) + L + (0.0 if abs(x) < half * 0.8 else 0.05)) for x in xs], [(c - half - 0.24, sp - 0.02, sp + 0.2), (c - half, sp - 0.02, sp + L + 0.05)], [(c + half, sp - 0.02, sp + L + 0.05), (c + half + 0.24, sp - 0.02, sp + 0.2)]], d, d + 0.11, STUC)
    plate(k, f, [[(c - 0.46, y1 + L - 0.03, y1 + L + 0.02), (c - 0.24, y1 + L - 0.03, y1 + L + 0.12)], [(c - 0.24, y1 + 0.02, y1 + L + 0.24), (c + 0.24, y1 + 0.02, y1 + L + 0.24)], [(c + 0.24, y1 + L - 0.03, y1 + L + 0.12), (c + 0.46, y1 + L - 0.03, y1 + L + 0.02)]], d, d + 0.16, STUC)
    h = sp - y0; F = 0xf0efee
    if kind == 'planks':
        lights(k, f, c, y0, half, sp, rise, g, (-1, -0.5, 0, 0.5, 1), [y0, y0 + h * 0.36, y0 + h * 0.74], shade(F, 0.95), (seed, c), bar=0.05, solid=2, skin=0xe3e1df)
        if False: pass
    elif kind == 'boards':
        f.rect(k, 'wall', c - half, c + half, y0, sp, g, 0xe6e4e2); X = [-half * math.cos(math.pi * i / 8) for i in range(9)]
        for a, b in zip(X, X[1:]): f.quad(k, 'wall', [(c + a, g, sp), (c + b, g, sp), (c + b, g, A(b)), (c + a, g, A(a))], 0xe6e4e2)
        for x in (-half + 0.05, 0.0, half - 0.05): f.block(k, 'wall', c + x - 0.045, c + x + 0.045, g, g + 0.05, y0, sp + 0.1, F, 0.01)
        for y in (y0, y0 + h * 0.33, y0 + h * 0.62): f.block(k, 'wall', c - half, c + half, g, g + 0.04, y, y + 0.09, F, 0.01)
    else:
        lights(k, f, c, y0, half, sp, rise, g, (-1, -0.45, 0, 0.45, 1), [y0, y0 + h * 0.23, y0 + h * 0.46, y0 + h * 0.62, y0 + h * 0.78], F, (seed, c), bar=0.05, solid=1, skin=F, thick=(1, 2, 3))
        f.block(k, 'trim', c - 0.14, c - 0.1, g + 0.05, g + 0.09, y0 + 1.0, y0 + 1.25, 0x7e8087, 0.004)
    return (c - half, c + half, y0, y1)


def entry(k, f, c, seed, y0=0.15, d=0.0):
    """The museum's door: two glazed leaves under an arch, in the windows' surround."""
    half, sp, rise, e = 0.72, 3.0, 0.42, 1.02; g = d - 0.28; y1 = sp + rise; top = y1 + 0.26; reveal(k, f, c, y0, half, sp, rise, d + 0.06, g, STUC, foot=0x8d898c)
    plate(k, f, [[(c - e, y0, sp), (c - half, y0, sp)], [(c + half, y0, sp), (c + e, y0, sp)], *head(c, half, sp, rise, [(0.0, 0.2, top + 0.22, top + 0.22), (0.2, 0.42, top + 0.08, top + 0.04), (0.42, 0.78, top, top - 0.12), (0.78, e, top - 0.22, top - 0.3)])], d, d + 0.07, STUC)
    f.block(k, 'wall', c - 0.16, c + 0.16, d + 0.07, d + 0.12, y1 - 0.02, top + 0.22, shade(STUC, 1.02), 0.012); lights(k, f, c, y0, half, sp, rise, g, (-1, -0.5, 0, 0.5, 1), [y0, y0 + 0.75, y0 + 1.35, y0 + 1.95, y0 + 2.45], 0xf0efee, (seed, c), bar=0.045, solid=1, skin=0xefeeec, thick=(2,))
    return (c - half, c + half, y0, y1)


# ------------------------------------------------------------------ the two bent wings of red brick
SF, NF = [(-8415.86, 14321.2), (-8418.24, 14304.13), (-8421.37, 14296.74), (-8430.51, 14285.3), (-8432.1, 14283.2)], [(-8465.27, 14252.66), (-8471.83, 14248.83), (-8483.78, 14241.44), (-8487.57, 14240.09), (-8495.19, 14239.04), (-8512.14, 14239.37)]


def bend(P, n=40):
    """A smooth line through the corners of the map's outline, as points and the way along it at each."""
    Q = [(2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1]), *P, (2 * P[-1][0] - P[-2][0], 2 * P[-1][1] - P[-2][1])]; out = []; mx = lambda a, b, t, u, v: tuple(((v - t) * x + (t - u) * y) / (v - u) for x, y in zip(a, b))
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        t0 = 0.0; t1 = t0 + math.dist(a, b) ** 0.5; t2 = t1 + math.dist(b, c) ** 0.5; t3 = t2 + math.dist(c, d) ** 0.5
        for i in range(n):
            t = t1 + (t2 - t1) * i / n; A, B, C = mx(a, b, t, t0, t1), mx(b, c, t, t1, t2), mx(c, d, t, t2, t3); out.append(mx(mx(A, B, t, t0, t2), mx(B, C, t, t1, t3), t, t1, t2))
    out.append(P[-1]); L = [0.0]
    for a, b in zip(out, out[1:]): L.append(L[-1] + math.dist(a, b))
    return out, L


def along(line, s):
    """The point s metres along (straight on past its end)."""
    P, L = line; i = max(1, min(len(L) - 1, next((j for j, l in enumerate(L) if l >= s), len(L) - 1))); t = (s - L[i - 1]) / (L[i] - L[i - 1]); return tuple(a + (b - a) * t for a, b in zip(P[i - 1], P[i]))


SL, NL = bend(SF), bend(NF)
SA = At(G, SF[0], (SF[-1][0] - SF[0][0], SF[-1][1] - SF[0][1]), 30.07)
NA = At(G, NF[0], (NF[-1][0] - NF[0][0], NF[-1][1] - NF[0][1]), 30.07)
EAVE, RIDGE, RIN, BACK, BIN = 7.5, 9.98, 4.35, 5.3, 12.9


def wing(at, line, joints, things, free, seed, pipes, foot, floor, base):
    """joints: how far along each stretch of straight wall ends; things: (kind, how far along); free: which end stands free (0 the left, 1 the right). foot: the wall's foot at each joint."""
    def fn(k):
        inv = lambda p: ((p[0] - at.O[0]) * at.t[0] + (p[1] - at.O[1]) * at.t[1], (p[0] - at.O[0]) * at.n[0] + (p[1] - at.O[1]) * at.n[1])
        V = [inv(along(line, s)) for s in joints]; n = len(V); D = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(V, V[1:])]; D = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in D]; N = [(-y, x) for x, y in D]
        M = [N[0]] + [tuple((a[i] + b[i]) / (1 + a[0] * b[0] + a[1] * b[1]) for i in range(2)) for a, b in zip(N, N[1:])] + [N[-1]]                                         # (outwards at each joint, mitred)
        off = lambda i, r, e=0.0: (V[i][0] + M[i][0] * r + (D[0] if i == 0 else D[-1])[0] * e, V[i][1] + M[i][1] * r + (D[0] if i == 0 else D[-1])[1] * e)
        brick = plaster(RED, REDOLD, (seed, 'b'), 0.75, 0.55, 'brick'); fr = [Face(a, b) for a, b in zip(V, V[1:])]; bk = [Face(off(i + 1, -BIN), off(i, -BIN)) for i in range(n - 1)]
        for i, f in enumerate(fr):
            lo = min(foot[i], foot[i + 1]) - 0.4; H = []
            for j, (kind, s) in enumerate(things):
                if not joints[i] <= s < joints[i + 1]: continue
                c = (s - joints[i]) * f.len / (joints[i + 1] - joints[i])
                if kind == 'w': H.append(window(k, f, c, seed))
                elif kind == 'door': H.append(entry(k, f, c, seed, floor))
                elif kind == 'cellar': plate(k, f, head(c, 0.55, base - 0.75, 0.2, [(0.0, 0.7, base - 0.33, base - 0.4)], ear=base - 1.0), 0, 0.04, STUC); lights(k, f, c, base - 1.0, 0.55, base - 0.75, 0.2, -0.12, (-1, -0.33, 0.33, 1), [base - 1.0], STUC, (seed, j)); H.append((c - 0.55, c + 0.55, base - 1.0, base - 0.55))
                elif kind == 'vent': f.rect(k, 'wall', c - 0.53, c + 0.53, 6.28, 6.62, -0.1, 0x3a3336); H.append((c - 0.53, c + 0.53, 6.28, 6.62)); T.hollow(k, f, c - 0.53, c + 0.53, 6.28, 6.62, 0, 0.1, shade(REDOLD, 0.7), 'brick'); [T.bar_on(k, f, c - 0.53, c + 0.53, 6.34 + 0.09 * y, 6.37 + 0.09 * y, -0.06, -0.04, 0x5a4c4c) for y in range(3)]
                else: H.append(gate(k, f, c, seed, floor, kind=kind))
            C = [h for h in H if h[3] <= base]; H = [h for h in H if h[3] > base]
            if base > lo + 0.5: T.plain(k, f, 0, f.len, lo, base, 0.03, 0x8f8a90, C, 'wall', 0.06, (seed, i, 'p'), 3.0); f.quad(k, 'wall', [(0, 0, base), (f.len, 0, base), (f.len, 0.03, base), (0, 0.03, base)], 0xa19ca0, (0, 0, 1))
            wall(k, f, 0, f.len, [(max(lo, base), 2.2, brick), (2.2, 4.4, brick), (4.4, 6.9, brick)], H)
            # (the shallow joint where two stretches meet, a course of bricks on edge over the openings)
            f.rect(k, 'brick', 0.0, 0.05, max(lo, base), 6.85, 0.004, shade(REDOLD, 0.72)); T.bar_on(k, f, 0, f.len, 5.55, 5.63, 0.0, 0.03, shade(RED, 0.92), 'brick')
        path = [V[i] for i in range(n)]
        T.mould(k, path, [(0.0, 6.88), (0.05, 6.88), (0.05, 6.97), (0.11, 6.97), (0.11, 7.06), (0.17, 7.06), (0.17, 7.16)], REDOLD, to='brick', step=3.0, tone=0.08); T.mould(k, path, [(0.17, 7.1), (0.2, 7.1), (0.2, 7.2), (0.5, 7.1)], OCHRE, step=4.0, tone=0.05)
        # the end that stands free, its top sloping with the hip
        z = 0 if free == 0 else n - 1; e = -1 if free == 0 else 1; q = (off(0, -BIN), V[0]) if free == 0 else (V[-1], off(n - 1, -BIN)); f = Face(*q); up = lambda s: 5.2 + 1.95 * (s if free == 0 else f.len - s) / f.len; lo = foot[z] - 0.6
        wall(k, f, 0, f.len, [(max(lo, base) if base > lo + 0.5 else lo, 7.2, brick)], [], top(up)); T.bar_on(k, f, 0, f.len, 5.0, 5.06, 0, 0.02, shade(RED, 0.92), 'brick')
        if base > lo + 0.5: T.plain(k, f, 0, f.len, lo, base, 0.03, 0x8f8a90, [], 'wall', 0.06, (seed, 'pe'), 3.0)
        for a, b in ((0.0, 0.14), (0.14, 0.27)):                                                             # (the corbelled courses under its eave)
            P = [(0, a, up(0) - 0.34 + a), (f.len, a, up(f.len) - 0.34 + a), (f.len, b, up(f.len) - 0.34 + a), (0, b, up(0) - 0.34 + a)]; f.quad(k, 'brick', P, shade(REDOLD, 0.8), (0, 0, -1)); f.quad(k, 'brick', [(0, b, up(0) - 0.34 + a), (f.len, b, up(f.len) - 0.34 + a), (f.len, b, up(f.len) - 0.2 + a), (0, b, up(0) - 0.2 + a)], REDOLD if a else OCHRE)
        for i, f in enumerate(bk):
            lo = min(foot[i], foot[i + 1]) - 0.8; H = [(f.len / 2 - 0.6, f.len / 2 + 0.6, 1.4, 2.9)] if i % 2 else [(f.len / 2 - 1.2, f.len / 2 + 1.2, 0.2, 2.7)]; wall(k, f, 0, f.len, [(lo, 5.25, brick)], H)
            (win(k, f, H[0], 0xcac6c0, 0xcac6c0, 0.09, 0.12, 2, (0.6,), seed=(seed, 'bw', i)) if i % 2 else door(k, f, H[0], 0x7d6458, None, deep=0.14, seed=(seed, 'bd', i), leaves=2, handle=0))
        # the roof: old tiles to the street, new ones to the yard, a hip at the free end
        fE, bE, rI = 0.5, BIN + 0.4, RIN; yf, yb = EAVE - 0.57 * fE, BACK - 0.547 * 0.4; F = [off(i, fE) for i in range(n)]; R = [off(i, -rI) for i in range(n)]; B = [off(i, -bE) for i in range(n)]; hip = 3.7; end = (D[0] if free == 0 else D[-1]); w = 1 if free == 0 else -1
        tipR = (R[z][0] + end[0] * hip * w, R[z][1] + end[1] * hip * w); F[z], B[z] = tuple(F[z][i] - end[i] * 0.4 * w for i in (0, 1)), tuple(B[z][i] - end[i] * 0.4 * w for i in (0, 1)); R[z] = tipR
        for i in range(n - 1):
            roof(k, [(*F[i], yf), (*F[i + 1], yf), (*R[i + 1], RIDGE), (*R[i], RIDGE)], TILE, TILEOLD, (seed, 'f', i), 0.36, 1.6, waves=0.3); roof(k, [(*B[i + 1], yb), (*B[i], yb), (*R[i], RIDGE), (*R[i + 1], RIDGE)], NEWTILE, shade(NEWTILE, 0.9), (seed, 'k', i), 0.72, 2.4, tone=0.07)
            tube(k, [(*R[i], RIDGE + 0.02), (*R[i + 1], RIDGE + 0.02)], 0.1, shade(TILE, 0.95), 6)
            trough(k, (*[F[i][j] + M[i][j] * 0.06 for j in (0, 1)], yf - 0.02), (*[F[i + 1][j] + M[i + 1][j] * 0.06 for j in (0, 1)], yf - 0.02), ZINC, 0.075); quad(k, 'wall', [(*B[i + 1], yb - 0.14), (*B[i], yb - 0.14), (*B[i], yb), (*B[i + 1], yb)], 0xa89a90, tuple(-x for x in N[i]) + (0,))
            quad(k, 'wall', [(*B[i + 1], yb - 0.12), (*B[i], yb - 0.12), (*off(i, -BIN + 0.1), 5.2), (*off(i + 1, -BIN + 0.1), 5.2)], 0x8f7f74, (0, 0, -1))
        roof(k, [(*F[z], yf), (*B[z], yb), (*tipR, RIDGE)], TILE, TILEOLD, (seed, 'h'), 0.36, 1.6, waves=0.3)
        for a, y in ((F[z], yf), (B[z], yb)): tube(k, [(*tipR, RIDGE + 0.02), (*a, y + 0.03)], 0.095, shade(TILE, 0.95), 6)
        quad(k, 'wall', [(*F[z], yf - 0.12), (*B[z], yb - 0.12), (*B[z], yb), (*F[z], yf)], 0xa58d72, tuple(-x * w for x in end) + (0,))
        quad(k, 'wall', [(*F[z], yf - 0.1), (*B[z], yb - 0.1), (*off(z, -BIN), up(0 if free == 0 else fr[0].len) if False else 5.2), (*V[z], 7.15)], 0x9a8468, (0, 0, -1))
        for s in pipes:
            i = max(j for j in range(n - 1) if joints[j] <= s); f = fr[i]; c = (s - joints[i]) * f.len / (joints[i + 1] - joints[i]); a = f.at(c, 0.55, 0); b = f.at(c, 0.09, 0); spout(k, a[0], a[1], yf - 0.02, min(foot[i], foot[i + 1]), ZINC, (b[0], b[1]), N[i], 0.055)
        return V, N, off, fr
    return fn


def wing_s(k):
    V, N, off, fr = wing(SA, SL, [0, 6.4, 10.0, 14.2, 19.7, 25.0, 29.9, 34.6, SL[1][-1] + 0.9], [('glass', 3.4), ('w', 8.2), ('w', 12.1), ('planks', 16.8), ('glass', 22.5), ('w', 27.5), ('w', 32.3), ('glass', 37.4), ('vent', 20.6), ('vent', 24.2), ('vent', 36.0), ('vent', 38.8)], 0, 's',
                         [0.25, 19.7, 41.1], [0.35] * 9, 0.38, -1.0)(k)
    # two dormers for hay in the yard's slope, and the red lean-to by the yellow house
    f = fr[-1]; a, b = off(6, -BIN), off(8, -BIN - 0.0); c, d = off(6, -BIN - 3.6), off(8, -BIN - 3.6)
    roof(k, [(*c, 3.95), (*d, 3.95), (*b, 5.15), (*a, 5.15)], 0xb0545a, 0x8f4a50, 'lean', 3.0, 1.2, 0.006, waves=0.4, wave=0.025); g = Face(d, c); wall(k, g, 0, g.len, [(-0.2, 3.95, upright(0x9a7f70, 0x7d6a60, 'lean', 0.18))], [(2.0, 4.4, -0.2, 2.6)]); door(k, g, (2.0, 4.4, -0.2, 2.6), 0x6f5a50, None, seed='ld', leaves=2, handle=0)
    for p, q in ((c, a), (b, d)): h = Face(p, q); wall(k, h, 0, h.len, [(-0.2, 5.1, upright(0x9a7f70, 0x7d6a60, ('lean', p), 0.18))], [], top((lambda s, L=h.len: 3.9 + 1.2 * s / L) if p is c else (lambda s, L=h.len: 5.1 - 1.2 * s / L)))


NJ = [-0.5, 7.2, 12.0, 17.0, 23.0, 28.3, 33.6, 40.2, 47.0]


def wing_n(k):
    foot = [NA.ground(*[(p[0] - NA.O[0]) * NA.t[0] + (p[1] - NA.O[1]) * NA.t[1], (p[0] - NA.O[0]) * NA.n[0] + (p[1] - NA.O[1]) * NA.n[1] + 0.8]) for p in (along(NL, s) for s in NJ)]
    V, N, off, fr = wing(NA, NL, NJ, [('boards', 4.5), ('w', 9.7), ('door', 14.3), ('glass', 20.0), ('w', 25.7), ('w', 31.0), ('glass', 36.9), ('w', 43.4), ('cellar', 25.7), ('cellar', 31.0), ('cellar', 36.9), ('cellar', 43.4)], 1, 'n', [0.35, 17.2, 33.4, 46.6], foot, 0.12, -0.55)(k)
    # its name in black letter on the first gate
    f = fr[0]; c = 5.0 * f.len / 7.7
    for text, y, w in (('Pilli', 2.3, 2.1), ('muuseum', 1.35, 2.75)): label(k, f, text, c, y, 0.72, 0x2d2a30, -0.2, 0.05, BLACK, w, True, 'wall', fine=2)
    # the stair to its door between two dark walls, and the ramp along the front with its rail
    f = fr[2]; c = (14.3 - 12.0) * f.len / 5.0; g0 = min(foot[2], foot[3]); m = max(3, round((0.1 - g0) / 0.165)); P = lambda s, r: f.at(s, r, 0)[:2]; dark, lite = 0x8b868d, 0xa7a2a6
    f.block(k, 'wall', c - 1.35, c + 1.35, 0, 1.7, g0 - 0.5, 0.1, lite, 0.02)
    for i in range(m): f.block(k, 'wall', c - 1.35, c + 1.35, 1.7 + 0.3 * i, 2.0 + 0.3 * i, g0 - 0.5, 0.1 - (0.1 - g0) * (i + 1) / m, lite, 0.012)
    for w in (-1, 1): f.block(k, 'wall', c + w * 1.55 - 0.2, c + w * 1.55 + 0.2, 1.55, 2.1 + 0.3 * m, g0 - 0.5, 0.32, dark, 0.03); f.block(k, 'wall', c + w * 1.55 - 0.2, c + w * 1.55 + 0.2, 0.0, 1.55, 0.02 if w < 0 else g0 - 0.5, 0.32 if w > 0 else 0.1, dark, 0.03)
    pts = []
    for i, s0, s1, a, b in ((2, 0.0, c - 1.35, 0.55, 1.0), (1, 0.0, fr[1].len, 0.12, 0.55), (0, fr[0].len - 5.5, fr[0].len, -0.05, 0.12)):          # (the ramp, stretch by stretch from the landing down to the left; a, b: how much of the climb)
        h = fr[i]; ya, yb = (g0 + 0.12 + (0.1 - g0 - 0.12) * t for t in (a, b)); A, B, C, E = h.at(s0, 0, ya), h.at(s1, 0, yb), h.at(s1, 1.25, yb), h.at(s0, 1.25, ya)
        quad(k, 'wall', [A, B, C, E], lite, (0, 0, 1)); quad(k, 'wall', [(*E[:2], g0 - 0.6), (*C[:2], g0 - 0.6), C, E], dark, (*N[i], 0)); pts = [(h.at(s0, 1.2, ya), h.at(s1, 1.2, yb))] + pts
    for p, q in pts:
        for e in (0.55, 0.98): tube(k, [(p[0], p[1], p[2] + e), (q[0], q[1], q[2] + e)], 0.022, 0xb3b7bc, 5)
        for t in (0.0, 0.33, 0.66, 1.0): a = lerp(p, q, t); tube(k, [(a[0], a[1], a[2] - 0.05), (a[0], a[1], a[2] + 0.98)], 0.024, 0xb3b7bc, 5)


# ------------------------------------------------------------------ the yellow house between them, its gable to the park
MA = At(G, (-8431.95, 14281.6), (-8464.61 + 8432.76, 14253.27 - 14282.48), 30.07)                     # (its wall stands 1.2 m before the map's line)
M0, M1, MC, HALF, DEEP = -0.1, 43.0, 21.5, 7.75, 15.4


def quoins(k, f, s, y0, y1, seed, w=1.36, col=YEL):
    """A strip of blocks laid in brick, long and short by turns, a groove between each."""
    n = round((y1 - y0) / 0.74); h = (y1 - y0) / n
    for i in range(n): e = w / 2 * (1.0 if i % 2 else 0.8); f.block(k, 'brick', s - e, s + e, 0, 0.055, y0 + h * i + 0.035, y0 + h * (i + 1) - 0.035, shade(mix(col, YELOLD, 0.4), 0.95 + 0.1 * rnd(seed, i)), 0.012)


def triple(k, f, c, seed, y0=1.0, doorway=False):
    """The wide openings: a light under an arch between two stout columns, a narrow one past each, all in white stucco."""
    half, sp, rise, g, cx = 0.62, 3.67, 0.44, -0.32, 1.02; y1 = sp + rise; b = y0 + (0.9 if doorway else 0)
    for a, e in ((c - 1.76, c - 1.4), (c + 1.4, c + 1.76)):                                                                             # (the side lights)
        T.hollow(k, f, a, e, b, sp - 0.05, 0.02, 0.34, STUC); T.panes_on(k, f, [a, e], [b + (sp - 0.05 - b) * i / 4 for i in range(5)], g, STUC, T.sky((seed, a)), 0.03, 0.04, 0.04)
        if doorway: f.rect(k, 'wall', a, e, y0, b, 0.02, STUC)
    reveal(k, f, c, y0, half, sp, rise, 0.06, g, STUC)
    plate(k, f, [[(c + p, u, v), (c + q, u, v)] for p, q, u, v in ((-1.4, -half, y0, sp), (half, 1.4, y0, sp), (-2.0, -1.76, y0 - 0.02, y0 + 0.4), (-1.92, -1.76, y0 + 0.4, sp + 0.12), (1.76, 2.0, y0 - 0.02, y0 + 0.4), (1.76, 1.92, y0 + 0.4, sp + 0.12), (-1.76, -1.4, sp - 0.05, sp + 0.12), (1.4, 1.76, sp - 0.05, sp + 0.12))], 0, 0.06, STUC)
    plate(k, f, head(c, half, sp, rise, [(0.0, 0.22, y1 + 0.84, y1 + 0.82), (0.22, 0.42, y1 + 0.74, y1 + 0.66), (0.42, 0.74, y1 + 0.58, y1 + 0.42), (0.74, 1.04, y1 + 0.32, y1 + 0.16), (1.04, 1.38, y1 + 0.02, y1 - 0.14)]), 0, 0.1, STUC); f.block(k, 'wall', c - 0.17, c + 0.17, 0.1, 0.16, y1, y1 + 0.84, shade(STUC, 1.02), 0.015)
    for w in (-1, 1):
        f.block(k, 'wall', c + w * cx - 0.5, c + w * cx + 0.5, 0, 0.7, sp - 0.04, sp + 0.13, STUC, 0.03)
        f.block(k, 'wall', min(c + w * 1.4, c + w * 2.0), max(c + w * 1.4, c + w * 2.0), 0, 0.17, sp + 0.02, sp + 0.13, STUC, 0.02)
        p = f.at(c + w * cx, 0.32, 0); turned(k, [(0.4, y0 - 0.02), (0.4, y0 + 0.12), (0.35, y0 + 0.2), (0.355, y0 + 1.2), (0.31, sp - 0.2), (0.38, sp - 0.14), (0.38, sp - 0.03)], 16, STUC, p[0], p[1], to='wall')
    if doorway: lights(k, f, c, y0, half, sp, rise, g, (-1, 0, 1), [y0, y0 + 0.9, y0 + 1.5, y0 + 2.1, y0 + 2.45], 0xe7e5e2, (seed, 'd'), bar=0.05, solid=1, skin=0xe2dfdb, thick=(1,))
    else: f.block(k, 'wall', c - 1.5, c + 1.5, 0, 0.7, y0 - 0.14, y0, shade(STUCD, 0.95), 0.02); lights(k, f, c, y0, half, sp, rise, g, (-1, -0.45, 0, 0.45, 1), [y0, y0 + 0.6, y0 + 1.2, y0 + 1.66, y0 + 2.12, y0 + 2.6], STUC, (seed, 'l'), thick=(2,))
    for w in (-1, 1): f.rect(k, 'brick', *sorted((c + w * 1.76, c + w * 0.6)), sp + 0.1, y1, 0.0, mix(YEL, YELOLD, 0.3))
    return (c - 1.76, c + 1.76, y0, y1)


def middle(k):
    yb = plaster(YEL, YELOLD, 'yb', 0.8, 0.6, 'brick'); front, back = Face((M0, 0), (M1, 0)), Face((M1, -DEEP), (M0, -DEEP)); o = lambda s: s - M0; H = []
    f = front; lo = -0.75
    for w in (-1, 1):
        H.append(triple(k, f, o(MC + w * 2.75), ('t', w))); H.append(triple(k, f, o(MC + w * 17.1), ('d', w), 0.8, True))
        for x in (8.3, 12.2): H.append(window(k, f, o(MC + w * x), 'yw', 1.45, 3.53, 0.46, 0.44, top=0.4))
        for x in (5.75, 10.15, 14.3, 20.2): quoins(k, f, o(MC + w * x), 0.5, 5.6, ('q', w, x))
        for x in (2.75, 8.1, 12.2): c = o(MC + w * x); H.append((c - 0.42, c + 0.42, -0.06, 0.34)); f.rect(k, 'wall', c - 0.42, c + 0.42, -0.06, 0.34, -0.08, 0xb7c6d2); casing(k, f, (c - 0.38, c + 0.38, -0.02, 0.3), 0.07, -0.08, -0.05, 0xd4dbe0)
    quoins(k, f, o(MC), 0.5, 5.6, 'qm', 1.28)
    wall(k, f, 0, f.len, [(lo, 0.46, yb), (0.46, 2.6, yb), (2.6, 5.1, yb), (5.1, 7.25, yb)], H)
    # the courses under the eave: a string, hanging teeth, a cornice; under the gable they go on as its foot
    T.bar_on(k, f, 0, f.len, 0.4, 0.5, 0, 0.05, shade(YEL, 0.9), 'brick'); T.bar_on(k, f, 0, f.len, 5.66, 5.74, 0, 0.05, shade(YEL, 0.9), 'brick')
    n = round(f.len / 0.42)
    for i in range(n):
        s = f.len * (i + 0.5) / n; f.block(k, 'brick', s - 0.12, s + 0.12, 0, 0.07, 6.12, 6.52, shade(YEL, 0.95 + 0.08 * rnd('tt', i)), 0.0, True); f.quad(k, 'brick', [(s - 0.12, 0, 6.12), (s + 0.12, 0, 6.12), (s + 0.12, 0.07, 6.12), (s - 0.12, 0.07, 6.12)], shade(YELOLD, 0.7), (0, 0, -1))
    ends = [(M0, 0.0), (M1, 0.0)]; T.mould(k, ends, [(0.0, 6.52), (0.07, 6.52), (0.07, 6.64), (0.14, 6.64), (0.14, 6.76), (0.22, 6.76), (0.22, 6.86)], YELOLD, to='brick', step=3.0, tone=0.08)
    T.mould(k, ends, [(0.22, 6.8), (0.62, 6.8)], 0xa08a74, step=4.0, tone=0.05)
    # the gable: its wall, the half round light with a stout post each side of its middle, cornices up both sides
    a0, a1, fr, yf, br, yk, rr, Y = M0 - 0.2, M1 + 0.2, 0.72, 6.85, -DEEP - 0.65, 6.9, -7.65, 11.5; hf, hk, rb = (Y - yf) / 0.6, (Y - yk) / 0.6, 1.0                    # (rb: how far the gable's roof reaches out)
    g0, g1 = MC - hf + 0.4, MC + hf - 0.4; peak = Y - 0.12; rise = lambda s: peak - 0.6 * abs(s + M0 - MC)
    wall(k, f, o(g0), o(g1), [(6.9, peak, yb)], [], top(rise, o(MC)), 0.0)
    f.quad(k, 'brick', [(o(g0) - 0.3, 0, 7.06), (o(g1) + 0.3, 0, 7.06), (o(g1) + 0.3, rb - 0.1, 6.96), (o(g0) - 0.3, rb - 0.1, 6.96)], 0x7f858c, (0, 0.3, 1)); f.block(k, 'brick', o(g0) - 0.4, o(g1) + 0.4, 0, rb - 0.1, 6.8, 6.96, YELOLD, 0.02)
    c, b, R, T_ = o(MC), 7.66, 1.8, 1.32; n = 14; A = lambda x: b + T_ * math.sqrt(max(0.0, 1 - (x / R) ** 2)); X = [-R * math.cos(math.pi * i / n) for i in range(n + 1)]; q = 2.24 / R; B = lambda x: b + (A(x) - b) * 1.5 / T_
    for x0, x1 in zip(X, X[1:]):
        white = abs(x0 + x1) / 2 > 0.95; f.quad(k, 'glass', [(c + x0, 0.015, b), (c + x1, 0.015, b), (c + x1, 0.015, A(x1)), (c + x0, 0.015, A(x0))], shade(GLASS, 0.8 + 0.3 * rnd('lu', round(x0, 2))))
        for to, col, u in ((('wall', STUC, 0.02),) if white else (('brick', shade(YEL, 1.04), 0.05),)):
            f.quad(k, to, [(c + x0, u, A(x0)), (c + x1, u, A(x1)), (c + x1 * q, 0.09, B(x1)), (c + x0 * q, 0.09, B(x0))], col); f.quad(k, to, [(c + x0 * q, 0.09, B(x0)), (c + x1 * q, 0.09, B(x1)), (c + x1 * q, 0.0, B(x1)), (c + x0 * q, 0.0, B(x0))], shade(col, 0.95), (0, 0, 1))
    for w in (-1, 1):
        f.block(k, 'wall', c + w * 1.02 - 0.17, c + w * 1.02 + 0.17, 0, 0.2, b, b + 0.92, STUC, 0.02); f.block(k, 'wall', c + w * 1.02 - 0.23, c + w * 1.02 + 0.23, 0, 0.26, b + 0.92, b + 1.02, STUC, 0.02); plate(k, f, [[(c + w * 1.02 - 0.2, b + 1.02, b + 1.44 - 0.12 * (w < 0)), (c + w * 1.02 + 0.2, b + 1.02, b + 1.44 - 0.12 * (w > 0))]], 0, 0.2, STUC)
        for j in range(2): T.bar_on(k, f, *sorted((c + w * 1.19, c + w * (R - 0.06 - 0.12 * j))), b + 0.3 * j + 0.28, b + 0.3 * j + 0.31, 0.015, 0.045, STUC)
    plate(k, f, [[(c + x, b + 0.96, A(x) + 0.03) for x in (-0.86, -0.4, 0, 0.4, 0.86)]], 0.0, 0.1, shade(YEL, 1.12)); T.panes_on(k, f, [c + x for x in (-0.85, -0.57, -0.28, 0, 0.28, 0.57, 0.85)], [b, b + 0.24, b + 0.48, b + 0.72, b + 0.96], 0.02, STUC, T.sky('lun'), 0.03, 0.03, 0.05); f.block(k, 'wall', c - 0.035, c + 0.035, 0.02, 0.08, b, b + 0.96, STUC, 0.0); f.block(k, 'wall', c - 2.3, c + 2.3, 0, 0.1, b - 0.12, b, shade(YELOLD, 1.05), 0.02)
    for w in (-1, 1):                                                                                                  # (a second pair of courses inside the gable's edge)
        u, v = (c + w * (hf - 2.4), 7.06), (c, 7.06 + 0.6 * (hf - 2.4)); f.quad(k, 'brick', [(u[0], 0.05, u[1]), (v[0], 0.05, v[1]), (v[0], 0.05, v[1] + 0.13), (u[0], 0.05, u[1] + 0.13)], shade(YEL, 1.05)); f.quad(k, 'brick', [(u[0], 0, u[1]), (v[0], 0, v[1]), (v[0], 0.05, v[1]), (u[0], 0.05, u[1])], shade(YELOLD, 0.65), (0, 0, -1))
    # its other sides
    B = [(4.0 + 6.0 * i, 5.2 + 6.0 * i, 1.6, 3.3) for i in range(6)]; wall(k, back, 0, back.len, [(lo - 0.3, 7.2, yb)], B); [win(k, back, h, STUCD, STUCD, 0.12, 0.14, 2, (0.65,), seed=('mb', i)) for i, h in enumerate(B)]
    u, v = -rr, DEEP + rr; slope_ = lambda s, z: Y - 0.12 - (0.556 * (z - s) if s < z else 0.54 * (s - z))
    for p, q, z in (((M0, -DEEP), (M0, 0), v), ((M1, 0), (M1, -DEEP), u)): h = Face(p, q); wall(k, h, 0, h.len, [(lo, 5.0, yb), (5.0, Y, yb)], [], top((lambda s, z=z: Y - 0.12 - (0.54 * (z - s) if s < z else 0.556 * (s - z))) if z == v else (lambda s, z=z: slope_(s, z)), z))
    f2 = Face((MC + hf, -DEEP), (MC - hf, -DEEP)); wall(k, f2, 0, 2 * hf, [(6.9, peak, yb)], [], top(lambda s: peak - 0.6 * abs(s - hf), hf))
    # the roof: dark shingles to the park, pale sheets to the yard, the cross gable through both
    sh = dict(col=SHING, old=SHINGD, row=0.3, wide=1.9, step=0.02, tone=0.16, amt=1.0); pa = dict(col=0xb9b4b1, old=0x9b9694, row=1.1, wide=1.1, step=0.01, tone=0.08)
    for w, e in ((-1, a0), (1, a1)):
        roof(k, [(e, fr, yf), (MC + w * hf, fr, yf), (MC, rr, Y), (e, rr, Y)], seed=('mf', w), **sh); roof(k, [(MC + w * hf, rb, yf), (MC, rb, Y), (MC, rr, Y), (MC + w * hf, fr, yf)], seed=('mg', w), **sh)
        roof(k, [(e, br, yk), (MC + w * hk, br, yk), (MC, rr, Y), (e, rr, Y)], seed=('mk', w), **pa); roof(k, [(MC + w * hk, br, yk), (MC, br, Y), (MC, rr, Y)], seed=('mh', w), **(pa if w < 0 else sh))
        p, q = (MC + w * hf, fr, yf + 0.05), (MC, rr, Y + 0.03)                                                                                 # (the white mortar down the valley, broken here and there)
        for i in range(20):
            if rnd('mo', w, i) < 0.14: continue
            u, v = lerp(p, q, (i + 0.08) / 20), lerp(p, q, (i + 0.9) / 20); beam(k, 'wall', (u[0], u[1], u[2] - 0.02), (v[0], v[1], v[2] - 0.02), 0.2, 0.06, shade(0xe6e0da, 0.9 + 0.14 * rnd('mo2', w, i)))
        # (boards and stepped courses up the gable)
        quad(k, 'wall', [(MC + w * hf, rb, yf - 0.2), (MC, rb, Y - 0.2), (MC, rb, Y + 0.02), (MC + w * hf, rb, yf + 0.02)], 0x9c8a78, (0, 1, 0)); quad(k, 'wall', [(MC + w * hf, rb, yf - 0.16), (MC, rb, Y - 0.16), (MC, 0, Y - 0.16), (MC + w * hf, 0, yf - 0.16)], 0x7d6759, (0, 0, -1))
        for d, t in ((0.16, 0.5), (0.34, 0.32), (0.52, 0.17)):
            u, v = (o(MC + w * (hf - 0.35)), yf + 0.21 - 0.16), (o(MC), Y - 0.16); f.quad(k, 'brick', [(u[0], d, u[1] - t), (v[0], d, v[1] - t), (v[0], d, v[1]), (u[0], d, u[1])], shade(YELOLD, 1.1 if d < 0.2 else 0.95)); f.quad(k, 'brick', [(u[0], 0, u[1] - t), (v[0], 0, v[1] - t), (v[0], d, v[1] - t), (u[0], d, u[1] - t)], shade(YELOLD, 0.65), (0, 0, -1))
        quad(k, 'wall', [(e, fr, yf - 0.14), (e, rr, Y - 0.14), (e, rr, Y + 0.02), (e, fr, yf + 0.02)], 0x8d7565, (w, 0, 0)); quad(k, 'wall', [(e, br, yk - 0.14), (e, rr, Y - 0.14), (e, rr, Y + 0.02), (e, br, yk + 0.02)], 0x8d7565, (w, 0, 0))
        e0, e1 = sorted((e, MC + w * (hf - 0.1))); X = dense([e0, e1], 4.0); [trough(k, (a, fr + 0.07, yf - 0.02), (b, fr + 0.07, yf - 0.02), ZINC, 0.08) for a, b in zip(X, X[1:])]
        for x in (hf - 0.6, 21.3): spout(k, MC + w * x, fr + 0.06, yf - 0.02, -0.15, ZINC, (MC + w * x, 0.1), (0, 1), 0.055)
    quad(k, 'wall', [(a1, br, yk - 0.14), (a0, br, yk - 0.14), (a0, br, yk + 0.01), (a1, br, yk + 0.01)], 0x8d7565, (0, -1, 0)); quad(k, 'wall', [(a1, br, yk - 0.14), (a0, br, yk - 0.14), (a0, -DEEP, 7.15), (a1, -DEEP, 7.15)], 0x7d6759, (0, 0, -1))
    tube(k, [(MC, rb, Y + 0.02), (MC, br, Y + 0.02)], 0.09, shade(SHING, 0.9), 6); X = dense([a0, a1], 4.0); [tube(k, [(a, rr, Y + 0.02), (b, rr, Y + 0.02)], 0.09, shade(SHING, 0.9), 6) for a, b in zip(X, X[1:])]
    for s, r, h in ((6.0, -9.8, 11.5), (13.4, -10.0, 11.5), (17.2, -9.6, 11.9), (29.5, -9.6, 11.9), (37.0, -9.9, 11.5)): chimney(k, s, r, 0.55, 0.5, 9.6, h + 0.2, 0xd9d4ce if h < 11.8 else 0xc9c4c0, to='wall')
    # the stairs to its two doors, up along the wall from the left, their rails black
    for w in (-1, 1):
        c = MC + w * 17.1; g0 = min(MA.ground(c - 2.4, 1.2), 0.1); m = round((0.72 - g0) / 0.17); iron = 0x2e2d33; k.box('wall', c - 1.1, c + 1.5, 0.0, 1.35, g0 - 0.6, 0.74, 0x9d989b)
        for i in range(1, m): k.box('wall', c - 1.1 - 0.29 * i, c - 1.1 - 0.29 * (i - 1), 0.0, 1.35, g0 - 0.6, 0.74 - (0.74 - g0) * i / m, 0xa39ea1)
        e = c - 1.1 - 0.29 * (m - 1)
        for y in (0.95, 0.5):
            tube(k, [(e, 1.3, g0 + y + 0.1), (c - 1.1, 1.3, 0.74 + y), (c + 1.45, 1.3, 0.74 + y), (c + 1.45, 0.05, 0.74 + y)], 0.02, iron, 5); tube(k, [(e, 0.12, g0 + y + 0.1), (c - 1.9, 0.12, 0.74 + y - 0.45)], 0.02, iron, 5)
        for s, r, y in ((e, 1.3, g0), (c - 1.1, 1.3, 0.74), (c + 0.2, 1.3, 0.74), (c + 1.45, 1.3, 0.74), (e, 0.12, g0)): post(k, 'trim', s, r, y - 0.05, y + 0.97, 0.035, iron)
    for s0, s1 in ((9.3, 14.0),): [tube(k, [(s0, 1.1, y), (s1, 1.1, y)], 0.02, 0x4a464c, 5) for y in (0.42, 0.85)]; [post(k, 'trim', s0 + (s1 - s0) * i / 4, 1.1, -0.4, 0.87, 0.035, 0x4a464c) for i in range(5)]


# ------------------------------------------------------------------ Valga mnt 3: the pale green house with its gable to the road, the dark green one behind its shoulder
VA = At(G, (-8409.32, 14348.85), (-0.1072, -0.9942), 30.07)
PALEG, PALEGO, DARKG, DARKGO, SHEET, SHEETO, WH = 0xa2cfac, 0x83a78d, 0x86a37e, 0x6f8a69, 0xb8525c, 0x9c454f, 0xefedea
WS, WN = 10.16, 23.45


def ac(k, f, s, y, w=0.85, h=0.62):
    """A cooler hung on a wall."""
    f.block(k, 'wall', s - w / 2, s + w / 2, 0.12, 0.42, y, y + h, 0xe3e2de, 0.02); n = 12; c = s - w * 0.12
    f.quad(k, 'trim', [(c + 0.23 * math.cos(2 * math.pi * i / n), 0.425, y + h / 2 + 0.23 * math.sin(2 * math.pi * i / n)) for i in range(n)], 0x8f9298)
    for i in range(4): T.bar_on(k, f, c - 0.22, c + 0.22, y + h / 2 - 0.17 + 0.1 * i, y + h / 2 - 0.155 + 0.1 * i, 0.425, 0.435, 0xd0d0ce, 'trim')
    for x in (-0.3, 0.3): f.block(k, 'trim', s + x - 0.02, s + x + 0.02, 0, 0.42, y - 0.05, y, 0xb0b0ae, 0.0)
    f.block(k, 'trim', s + w / 2 - 0.04, s + w / 2 - 0.01, 0.02, 0.05, y + h, y + h + 0.5, 0xdcdad5, 0.0)


def green(k):
    pale, dark = lap(PALEG, PALEGO, 'gp', 0.15, 0.16, amt=1.0), lap(DARKG, DARKGO, 'gd', 0.17, 0.08); lo, eS, rg, yr = 0.55, 6.95, 5.2, 9.0; H = lambda s: yr - 0.394 * abs(s - rg)
    front = Face((0, 0), (WS, 0)); south = Face((0, -13.8), (0, 0)); inner = Face((WS, 0), (WS, -2.3)); nf = Face((WS, -2.3), (WN, -2.3)); ne = Face((WN, -2.3), (WN, -10.96)); nb = Face((WN, -10.96), (5.0, -10.96)); bn, bw = Face((5.0, -10.96), (5.0, -13.8)), Face((5.0, -13.8), (0, -13.8))
    A = [(1.1, 2.6, 4.45, 5.9), (4.45, 5.85, 4.45, 5.85), (7.6, 8.95, 4.4, 5.75), (1.1, 2.6, 1.5, 2.95), (4.45, 5.85, 1.5, 2.95), (7.15, 8.05, 0.5, 2.6), (8.2, 9.1, 0.5, 2.6), (4.8, 5.45, 7.75, 8.15)]
    wall(k, front, 0, WS, [(lo, 3.4, pale), (3.4, yr, pale)], A, top(lambda s: H(s) - 0.12, rg))
    for i, h in enumerate(A[:5]): win(k, front, h, WH, WH if i != 2 else 0x4c4a50, 0.08, 0.06, (0.34,), seed=('g', i), sill=0xe0dedb)
    for i, h in enumerate(A[5:7]): door(k, front, h, 0x7a6058, 0x5f4d48, 0.06, 0.08, ('gd', i), style='plain', glass=(0.42, 0.52, 0.35, 0.85), handle=1)
    front.rect(k, 'wood', *A[7], -0.05, 0x5a4338); [front.block(k, 'wood', 4.8, 5.45, -0.05, 0.02, 7.78 + 0.09 * i, 7.82 + 0.09 * i, 0x7d5f4e, 0.0) for i in range(4)]; casing(k, front, A[7], 0.06, 0, 0.02, PALEGO)
    B = [(13.8 - b, 13.8 - a, y0, y1) for a, b, y0, y1 in ((4.6, 6.25, 4.45, 5.9), (8.1, 9.75, 4.45, 5.9), (11.1, 11.75, 4.9, 5.75), (4.7, 6.3, 1.5, 2.95), (8.2, 9.85, 1.5, 2.95))]
    wall(k, south, 0, 13.8, [(lo, 3.4, pale), (3.4, 6.8, pale)], B); [win(k, south, h, WH, WH if i < 3 else PALEGO, 0.08, 0.06, (0.38,) if i != 2 else 1, seed=('gs', i), sill=0xe0dedb) for i, h in enumerate(B)]
    ac(k, south, 13.8 - 7.2, 4.85); ac(k, south, 13.8 - 4.1, 2.55)
    dd = lambda f, a, b, bands, h=[], lo_=None: wall(k, f, a, b, bands, h, lo_)
    dd(inner, 0, 2.3, [(lo, 6.9, pale)]); dd(bw, 0, 5.0, [(lo, 7.9, pale)], [(1.6, 3.0, 1.6, 3.0), (1.6, 3.0, 4.4, 5.8)], top(lambda s: 7.85 - 0.394 * abs(s - 2.5), 2.5)); dd(bn, 0, 2.84, [(lo, 6.75, pale)]); [win(k, bw, (1.6, 3.0, y, y + 1.4), WH, WH, 0.08, 0.06, 2, seed=('gb', y)) for y in (1.6, 4.4)]
    # the dark house: wide lights upstairs, a blue black door with a strip of glass
    C = [(a - WS, b - WS, y0, y1) for a, b, y0, y1 in ((10.75, 12.85, 3.85, 5.9), (13.85, 16.25, 3.85, 5.9), (17.75, 20.15, 3.85, 5.9), (20.55, 22.95, 3.85, 5.9), (10.75, 12.2, 1.35, 2.75), (14.15, 15.75, 1.35, 2.75), (18.1, 19.7, 1.35, 2.75), (21.0, 22.6, 0.5, 2.7))]
    wall(k, nf, 0, WN - WS, [(0.42, 3.2, dark), (3.2, 6.6, dark)], C)
    for i, h in enumerate(C[:4]): win(k, nf, h, WH, WH, 0.12, 0.06, (0.17, 0.83), (0.5,), seed=('gn', i), pane=lambda a, b, i=i: ('glass', *((shade(0xb7c3cf, 0.92 + 0.1 * rnd(i, a, b)), 0xd7d6d8) if a == 1 else (0x8f9fae, 0xb4b7c0))))
    for i, h in enumerate(C[:4]): nf.rect(k, 'glass', h[0] + (h[1] - h[0]) * 0.17 + 0.03, h[0] + (h[1] - h[0]) * 0.83 - 0.03, h[2] + 0.07, h[3] - 0.07, 0.0, 0xc3ccd6)                  # (the wide pane in one, before its middle bar)
    for i, h in enumerate(C[4:7]): win(k, nf, h, WH, WH, 0.12, 0.06, (0.36,), seed=('gl', i))
    door(k, nf, C[7], 0x3a3840, WH, 0.13, 0.08, 'gdoor', style='plain', glass=(0.36, 0.5, 0.18, 0.88), frame=0x33313a); nf.block(k, 'wall', C[7][0] - 0.3, C[7][1] + 0.3, 0, 1.0, 0.2, 0.48, 0xa9a4a6, 0.02)
    e = top(lambda s: 8.85 - 0.5 * abs(s - 4.3), 4.3); wall(k, ne, 0, 8.66, [(0.42, 3.2, dark), (3.2, 8.9, dark)], [], e); ac(k, ne, 1.6, 4.6)
    D = [(2.0 + 3.6 * i, 3.4 + 3.6 * i, y, y + 1.4) for i in range(4) for y in (1.5, 4.3)]; wall(k, nb, 0, WN - 5.0, [(lo - 0.2, 6.6, dark)], D); [win(k, nb, h, WH, WH, 0.09, 0.06, 2, seed=('gk', i)) for i, h in enumerate(D)]
    # its foot: pale slabs along the south side, plaster elsewhere
    slabs(0xc3bdb7, 1.45, 0.7, 'gf', 0.06, 0.02)(k, south, 0, 13.8, -0.3, lo, [], None, 0.05); south.quad(k, 'wall', [(0, 0, lo), (13.8, 0, lo), (13.8, 0.05, lo), (0, 0.05, lo)], 0xb0aaa6, (0, 0, 1))
    for f, y in ((front, lo), (inner, lo), (nf, 0.44), (ne, 0.44), (nb, lo), (bn, lo), (bw, lo)): T.plain(k, f, 0, f.len, -0.4, y, 0.02, 0xb4adab, [], 'wall', 0.06, 'gft', 3.0)
    for f, s, w, col, y in ((front, 0, 0.13, PALEGO, 6.8), (front, WS - 0.13, 0.13, PALEGO, 6.8), (south, 13.67, 0.13, PALEGO, 6.8), (south, 0, 0.13, PALEGO, 6.8), (nf, WN - WS - 0.15, 0.15, WH, 6.55), (ne, 0, 0.15, WH, 6.55)): f.block(k, 'wood', s, s + w, 0, 0.035, 0.42 if col == WH else lo, y, col, 0.005)
    # the roofs, one sheet folded over the lot: the gable's south side runs on to the back, the long house's yard side turns into it on a hip
    ye, sh = 9.0 - 0.394 * (rg + 0.38), dict(col=SHEET, old=SHEETO, row=9.0, wide=1.3, step=0.0, tone=0.05, amt=0.5, waves=0.3, wave=0.03, flat=0.05); r0 = 0.42; J = (rg, -6.62, 9.0); K = (2.5, -8.75, 7.935); eN, eB, sN = -1.92, -11.35, WN + 0.35; zN = 9.0 - 0.5 * (J[1] - eN) * -1; zB = 9.0 - 0.49 * (J[1] - eB)
    roof(k, [(-0.38, r0, ye), (-0.38, K[1], ye), K, J, (rg, r0, 9.0)], seed='r1', **sh); roof(k, [(-0.38, K[1], ye), (-0.38, -14.15, ye), (2.5, -14.15, 7.935), K], seed='r2', **sh)
    gE = WS + 0.38; vy = 9.0 - 0.394 * (gE - rg); vr = J[1] + (9.0 - vy) / 0.5; roof(k, [(gE, r0, vy), (rg, r0, 9.0), J, (gE, vr, vy)], seed='r3', **sh)
    roof(k, [(gE, vr, vy), (gE + 0.0, eN, zN), (sN, eN, zN), (sN, J[1], 9.0), J], seed='r4', **sh); q = lerp(K, (5.4, 0, 0), 0); yb = 7.935 - 0.394 * (5.35 - 2.5); rb = J[1] - (9.0 - yb) / 0.49
    roof(k, [(sN, J[1], 9.0), (sN, eB, zB), (5.35, eB, zB), (5.35, rb, yb), K, J], seed='r5', **sh); roof(k, [K, (2.5, -14.15, 7.935), (5.35, -14.15, yb), (5.35, rb, yb)], seed='r6', **sh)
    for a, b, c in (((rg, r0, 9.0), J, 0), ((sN, J[1], 9.0), J, 0), (J, K, 0), (K, (2.5, -14.15, 7.935), 0)): tube(k, [(a[0], a[1], a[2] + 0.01), (b[0], b[1], b[2] + 0.01)], 0.07, SHEET, 6)
    for a, b, o_, col in (((-0.38, r0, ye), (rg, r0, 9.0), (0, 1, 0), PALEG), ((gE, r0, vy), (rg, r0, 9.0), (0, 1, 0), PALEG), ((sN, eN, zN), (sN, J[1], 9.0), (1, 0, 0), WH), ((sN, eB, zB), (sN, J[1], 9.0), (1, 0, 0), WH), ((-0.38, -14.15, ye), (2.5, -14.15, 7.935), (0, -1, 0), PALEG), ((5.35, -14.15, yb), (2.5, -14.15, 7.935), (0, -1, 0), PALEG)):
        quad(k, 'wall', [(*a[:2], a[2] - 0.2), (*b[:2], b[2] - 0.2), (*b[:2], b[2] + 0.02), (*a[:2], a[2] + 0.02)], col, o_); i = [x - y * 0.4 for x, y in zip(a[:2], o_)], [x - y * 0.4 for x, y in zip(b[:2], o_)]; quad(k, 'wall', [(*a[:2], a[2] - 0.12), (*b[:2], b[2] - 0.12), (*i[1], b[2] - 0.12), (*i[0], a[2] - 0.12)], shade(col, 0.75), (0, 0, -1))
    for a, b, col, g in (((-0.38, r0, ye), (-0.38, -14.15, ye), 0x6d6a70, (-1, 0)), ((gE, r0, vy), (gE, vr, vy), 0x4b484e, (1, 0)), ((gE, eN, zN), (sN, eN, zN), WH, (0, 1)), ((5.35, eB, zB), (sN, eB, zB), 0x6d6a70, (0, -1))):
        quad(k, 'wall', [(*a[:2], a[2] - 0.17), (*b[:2], b[2] - 0.17), b, a], PALEG if col != WH else WH, (*g, 0)); i = [a[j] - g[j] * 0.4 for j in (0, 1)], [b[j] - g[j] * 0.4 for j in (0, 1)]; quad(k, 'wall', [(*a[:2], a[2] - 0.15), (*b[:2], b[2] - 0.15), (*i[1], b[2] - 0.15), (*i[0], a[2] - 0.15)], shade(PALEG if col != WH else WH, 0.75), (0, 0, -1)); trough(k, (a[0] + g[0] * 0.065, a[1] + g[1] * 0.065, a[2] - 0.03), (b[0] + g[0] * 0.065, b[1] + g[1] * 0.065, b[2] - 0.03), col)
    spout(k, gE + 0.05, 0.12, vy - 0.03, 0.4, 0x4b484e, (WS + 0.07, 0.1), (0, 1)); spout(k, WN + 0.12, eN + 0.06, zN - 0.03, 0.4, WH, (WN - 0.08, -2.22), (0, 1)); spout(k, -0.44, -12.9, ye - 0.03, 0.1, 0x8a8d92, (-0.07, -12.9), (-1, 0))
    for s, r, w, y in ((2.6, -9.0, 0.95, 10.35), (7.3, -7.6, 0.75, 10.0), (12.9, -7.6, 0.75, 10.0), (17.0, -7.2, 0.95, 10.2)):                       # (chimneys cased in dark sheet)
        k.box('wall', s - w / 2, s + w / 2, r - w * 0.4, r + w * 0.4, 7.4, y, 0x59565e); k.box('wall', s - w / 2 - 0.04, s + w / 2 + 0.04, r - w * 0.4 - 0.04, r + w * 0.4 + 0.04, y, y + 0.05, 0x6f6c74); [k.box('trim', s - w / 2 - 0.012, s + w / 2 + 0.012, r - w * 0.4 - 0.012, r + w * 0.4 + 0.012, y - z, y - z + 0.03, 0x4a474f) for z in (0.5, 1.0, 1.5)]
    # the hood over the two doors, their steps with troughs of flowers beside them
    n = 6
    for i in range(n):
        a, b = i / n, (i + 1) / n; Z = lambda t: 2.98 + 0.2 * math.sin(math.pi * (0.15 + 0.7 * t)); quad(k, 'wall', [(6.95 + 2.35 * a, 0, Z(a) + 0.14), (6.95 + 2.35 * b, 0, Z(b) + 0.14), (6.95 + 2.35 * b, 0.95, Z(b)), (6.95 + 2.35 * a, 0.95, Z(a))], 0x4d4a50, (0, 0.2, 1)); quad(k, 'wall', [(6.95 + 2.35 * a, 0.95, Z(a) - 0.05), (6.95 + 2.35 * b, 0.95, Z(b) - 0.05), (6.95 + 2.35 * b, 0.95, Z(b)), (6.95 + 2.35 * a, 0.95, Z(a))], 0x39373d, (0, 1, 0)); quad(k, 'wall', [(6.95 + 2.35 * a, 0, Z(a) + 0.09), (6.95 + 2.35 * b, 0, Z(b) + 0.09), (6.95 + 2.35 * b, 0.95, Z(b) - 0.05), (6.95 + 2.35 * a, 0.95, Z(a) - 0.05)], 0x5d5458, (0, 0, -1))
    for s in (7.0, 9.25): tube(k, [(s, 0.03, 2.45), (s, 0.5, 2.72), (s, 0.9, 3.0)], 0.018, 0x39373d, 5); tube(k, [(s, 0.03, 2.45), (s, 0.03, 3.0)], 0.018, 0x39373d, 5)
    k.box('wall', 6.9, 9.35, 0, 1.15, -0.2, 0.46, 0xa39d9b); k.box('wall', 6.9, 9.35, 1.15, 1.5, -0.2, 0.28, 0xaca6a4); k.box('wood', 6.35, 6.85, 0.1, 1.2, 0.1, 0.66, 0x8d7a68)


PILLI = [*split('wing_s', SA, wing_s, (-2.0, 14.0, 28.0, 46.0), (-17.5, 6.5), 4.0), *split('middle', MA, middle, (-2.0, 13.0, 30.0, 46.0), (-16.5, 3.0), 5.0), *split('wing_n', NA, wing_n, (-2.0, 17.0, 33.0, 52.0), (-17.5, 8.0), 4.0, low=-3.0),
         unit('green', VA, green, (11.7, -5.5, 4.5), (-2, 26, -16, 3))]

FILES = {'pilli': PILLI}

if __name__ == '__main__':
    for name, units in FILES.items(): S.main(units, f'lm-{name}')
