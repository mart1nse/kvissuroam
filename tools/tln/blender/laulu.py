"""The song festival grounds in Blender: the arch, the singers' stand under it, the glazed hall behind, the wings, the fire
tower and the control tower (Martin, 22 Dec 2026: "go over all the POI points and all what has been created by hand
previously").

Measured in the arch's own frame from the Land Board's low laser flights of 2022 and 2023 (120 points a square metre on the
shell: its surface below is a polynomial fitted to them, 6 cm off on average; every row of the stand, each parapet and floor is
read from them), the fronts from its slanted air photos of May 2024 and street photos (Mapillary, May 2020). None of those are
in the repo. The frame: d along the arch's mouth (south, to the control tower), w away from the field, y the map's height;
O, D and W below are the map's places of it. The arch is the same on both sides of d = 0 to a few centimetres.

  <python with bpy> tools/tln/blender/laulu.py              # public/data/tln/bake/laulu.bin, src/world/tln/lauluplan.json

The plan holds what the game needs beside the shapes (src/world/tln/laulublend.js): the shell's surface, the stand's rows and
the ways cut through them, and the boxes a car stops at."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fronts import Front
from parts import Kit, ROOT, dim, mixed, write

O, D, W = (-2245.04838, 2076.14099), (-0.38454735, 0.92315188), (-0.92315188, -0.38454735)
WHITE, WHITE2, SOFFIT, STONE, WOOD, ROOF, ROOF2 = 0xf0efea, 0xe2e1dc, 0xd3d1cb, 0xb8ad9b, 0x9c6d47, 0x9db2c4, 0x86b2d2
TREAD, RISER, IRON, FRAME, CREAM, GLASS, DARK, SLATE, SIGN = 0xe3e6e6, 0xc3c8ca, 0x4a5b70, 0xdfe4e6, 0xd9ceae, 0x43525f, 0x2e333a, 0x5b6066, 0x3f7fb5
Y0 = 10.0

# ---------------------------------------------------------------- the shell, as measured
AD = [0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 38]
LIPW, LIPY = [-14.99, -14.7, -14.2, -13.4, -12.3, -10.8, -9.25, -7.2, -4.95, -3.4, -2.4], [44.7, 44.45, 43.6, 42.4, 40.6, 38.1, 35.6, 32.2, 28.75, 24.6, 22.6]
BACKW, BACKY = [21.27, 21.2, 20.7, 19.8, 18.5, 16.85, 14.7, 11.8, 8.5, 4.3, 2.1], [29.25, 29.17, 29.0, 28.75, 28.35, 27.8, 27.1, 26.15, 25.0, 23.4, 22.3]
CO = [33.767, -10.9526, 6.0341, 0.5696, -1.2094, -16.391, 2.9784, 7.3056, 0.2957, -0.1225, 11.2279, -2.1612, 5.3905, -5.457, -7.8856,
      -26.1288, 0.8874, 24.9881, -0.6378, -1.371, 21.8143, 4.3701, 21.2038, 0.8467, 0.3759]


def curve(T):
    """A table over |d| as a smooth line, the same on both sides."""
    X = [-AD[1]] + AD + [2 * AD[-1] - AD[-2]]; Y = [T[1]] + T + [2 * T[-1] - T[-2]]
    def f(d):
        d = min(abs(d), 38.0)
        i = next(i for i in range(1, len(AD) + 1) if d <= X[i + 1] + 1e-9 or i == len(AD) - 1)
        x0, x1, x2, x3 = X[i - 1:i + 3]; y0, y1, y2, y3 = Y[i - 1:i + 3]; h = x2 - x1; t = (d - x1) / h
        m1, m2 = (y2 - y0) / (x2 - x0) * h, (y3 - y1) / (x3 - x1) * h
        return (2 * t ** 3 - 3 * t * t + 1) * y1 + (t ** 3 - 2 * t * t + t) * m1 + (3 * t * t - 2 * t ** 3) * y2 + (t ** 3 - t * t) * m2
    return f


lipw, lipy, backw, backy = (curve(T) for T in (LIPW, LIPY, BACKW, BACKY))
def skin(d, w):
    a, b = d / 40, w / 20
    return sum(CO[i * 5 + j] * a ** (2 * i) * b ** j for i in range(5) for j in range(5))
def square(f, d, s):
    """The way square to an outline in plan at d, to its s side of w."""
    t = (f(d + 0.05) - f(d - 0.05)) / 0.1 if abs(d) < 37.9 else (f(37.9) - f(37.8)) / 0.1 * (1 if d > 0 else -1)
    l = math.hypot(1, t); return (-t / l * s, 1 / l * s)
def lip(d, o): n = square(lipw, d, 1); return d + n[0] * o, lipw(d) + n[1] * o
def back(d, o): n = square(backw, d, -1); return d + n[0] * o, backw(d) + n[1] * o
THICK = 0.6

# ---------------------------------------------------------------- the stand: rows round a middle far out on the field
RC, R0, STEP, ROWS = -115.0, 99.0, 0.845, 40
ROWY = [12.51, 12.755, 13.01, 13.265, 13.51, 13.775] + [14.055 + 0.3315 * i for i in range(ROWS - 6)]
WAYS = [(-0.2830, 7), (-0.0927, 6), (0.0890, 6), (0.2808, 7)]                      # (the ways in through it: which way from the middle, how many rows they cut)
WAYW, WAYY, DEEP = 1.05, 12.02, 11.03                                             # (half their width; their floor, and after six steps down)
# the wings' middle lines, from the arch to the towers, and half their width
WN, WS, HALF = ((-38.73, -2.12), (-55.39, -39.55)), ((38.12, -2.37), (53.21, -36.62)), 0.85
def off(L, p, s):
    (a, b), (c, e) = L; dx, dy = c - a, e - b; l = math.hypot(dx, dy)
    return ((p[0] - a) * -dy + (p[1] - b) * dx) / l * s
inner = lambda p: min(off(WN, p, 1), off(WS, p, -1))
WALL = 4.4                                                                         # (the wall behind the last row, in from the shell's back edge)
def seat(r, th): return r * math.sin(th), RC + r * math.cos(th)
def stands(k, th):
    for r in (R0 + STEP * k, R0 + STEP * (k + 1)):
        d, w = seat(r, th)
        if inner((d, w)) < HALF - 0.05: return False
        if abs(d) < 37.5 and w > backw(d) - WALL * 1.03 - 0.1: return False
        if abs(d) >= 37.5 and w > -3: return False
        if abs(d) < 38 and w > lipw(d) + 0.5 and ROWY[k] > skin(d, w) - THICK - 2.0: return False
    return True
ENDS = []
for k in range(ROWS):
    e = []
    for s in (-1, 1):
        t = 0.0
        while t < 0.6 and stands(k, s * (t + 0.001)): t += 0.001
        e.append(s * t)
    if e[1] - e[0] < 0.05: break
    ENDS.append(e)
NR = len(ENDS)


K = {}
def kit(name): return K.setdefault(name, Kit(Y0, 41 + len(K)))
def strip(k, part, a, b, col, uv=None, smooth=None, out=None):
    """Faces between two lines of points (d, w, y) of the same length; out: the way they look (or a function of the middle)."""
    for i in range(len(a) - 1):
        q = [a[i], a[i + 1], b[i + 1], b[i]]
        m = [sum(p[j] for p in q) / 4 for j in range(3)]; o = out(m) if callable(out) else out
        k.face(part, q, col, o, uv=[uv[0][i], uv[0][i + 1], uv[1][i + 1], uv[1][i]] if uv else None)
def soften(faces, limit=0.8):
    """Smooth light over faces that lie beside one another (corners at one place, their ways within `limit`)."""
    at = {}
    for f in faces:
        for p in f.p: at.setdefault(tuple(round(q, 3) for q in p), []).append(f.n)
    for f in faces:
        s = []
        for p in f.p:
            n = [sum(m[i] for m in at[tuple(round(q, 3) for q in p)] if sum(x * y for x, y in zip(m, f.n)) > limit) for i in range(3)]
            l = math.sqrt(sum(q * q for q in n)) or 1; s.append(tuple(q / l for q in n))
        f.smooth = s


def shell():
    k, f = kit('shell'), kit('shell_fine')
    ds = [-37.5 + 75 * i / 60 for i in range(61)]
    def line(d, j, n): a, b = lip(d, 2.1), back(d, 3.1); t = j / n; return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    n = 14; grid = [[(*line(d, j, n),) for j in range(n + 1)] for d in ds]
    top = [[(p[0], p[1], skin(*p)) for p in row] for row in grid]
    run = [[0.0] for _ in ds]                                                    # (metres along the shell, for its boards)
    for r, row in zip(run, top):
        for p, q in zip(row, row[1:]): r.append(r[-1] + math.dist(p, q))
    first = len(k.f)
    def roofcol(i, j):
        d = (ds[i] + ds[i + 1]) / 2; w = grid[i][j][1]; r = math.sin(i * 12.9898) * 43758.5453 % 1
        c = mixed(ROOF, 0xb9c4cc, r * 0.35)
        return mixed(c, ROOF2, 0.75) if abs(d) < 14 and j in (6, 9) else mixed(c, 0x8b9aa4, 0.3) if j < 3 else c
    for i in range(60):
        for j in range(n):
            k.face('metal', [top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]], roofcol(i, j), (0, 0, 1))
    soften(k.f[first:], 0.9)
    # its seams, from the lip down to the back edge
    for i in range(1, 60):
        for a, b in zip(top[i], top[i][1:]):
            for s in (-1, 1): f.face('metal', [(a[0] + s * 0.05, a[1], a[2] + 0.005), (b[0] + s * 0.05, b[1], b[2] + 0.005), (b[0], b[1], b[2] + 0.06), (a[0], a[1], a[2] + 0.06)], ROOF, (s, 0, 0.6))
    # the wood under it: boards along the mouth, darker the deeper in
    first = len(k.f); under = [[(p[0], p[1], p[2] - THICK) for p in row] for row in top]
    for i in range(60):
        for j in range(n):
            t = 1 - 0.5 * (j / n) ** 0.8
            q = [under[i][j], under[i + 1][j], under[i + 1][j + 1], under[i][j + 1]]
            k.face('boards', q, dim(mixed(WOOD, 0xb88a5e, math.sin(i * 7.7 + j * 3.1) * 0.12 + 0.12), t), (0, -0.5, -1),
                   uv=[(ds[i], run[i][j]), (ds[i + 1], run[i + 1][j]), (ds[i + 1], run[i + 1][j + 1]), (ds[i], run[i][j + 1])])
    soften(k.f[first:], 0.9)
    # the rim over the mouth, and the eave behind: their sections, carried along
    def carry(at, y, sec, cols, dd, out):
        first = len(k.f); L = [[(*at(d, o), y(d) + h if h is not None else skin(*at(d, o)) + (e or 0)) for o, h, e in sec] for d in dd]
        for a, b in zip(L, L[1:]):
            for j in range(len(sec) - 1):
                mid = [(a[j][q] + a[j + 1][q] + b[j][q] + b[j + 1][q]) / 4 for q in range(3)]; c = [(a[len(a) // 2][q] + b[len(b) // 2][q]) / 2 for q in range(3)]
                k.face('plaster', [a[j], b[j], b[j + 1], a[j + 1]], cols[j], out(j, a, b))
        soften(k.f[first:], 0.75)
        return L
    dd = [-37.6 + 75.2 * i / 76 for i in range(77)]
    RIM = [(2.35, None, -THICK - 0.05), (1.5, -2.35, 0), (0.25, -2.15, 0), (0.0, -0.95, 0), (0.0, -0.32, 0), (0.35, -0.08, 0), (0.75, 0, 0), (1.25, 0, 0), (1.6, -0.17, 0), (1.95, -0.45, 0), (2.1, None, -0.02)]
    def rimout(j, a, b): n = square(lipw, (a[0][0] + b[0][0]) / 2, 1); s = (0, 0, -1) if j < 2 else (-n[0], -n[1], -0.2) if j < 4 else (-n[0] * 0.4, -n[1] * 0.4, 1) if j < 6 else (n[0] * 0.3, n[1] * 0.3, 1) if j < 9 else (n[0], n[1], 0.1); return s
    carry(lip, lipy, RIM, [SOFFIT, SOFFIT, WHITE, WHITE, WHITE, WHITE, WHITE, WHITE2, WHITE2, WHITE2], dd, rimout)
    EAVE = [(3.1, None, -0.02), (2.6, -0.62, 0), (0.5, 0.06, 0), (0.35, 0.0, 0), (0.35, -0.95, 0), (0.02, -1.0, 0), (0.0, -1.42, 0), (0.35, -1.5, 0), (1.55, -1.5, 0), (1.55, -3.2, 0), (1.8, -3.2, 0)]
    def eaveout(j, a, b): n = square(backw, (a[0][0] + b[0][0]) / 2, -1); return (0, 0, 1) if j < 3 else (-n[0], -n[1], 0) if j in (3, 5, 8) else (0, 0, 1) if j == 4 else (0, 0, -1)
    carry(back, backy, EAVE, [WHITE2, ROOF, WHITE, WHITE, WHITE2, WHITE, SOFFIT, SOFFIT, WHITE2, SOFFIT], dd, eaveout)
    # little blocks under the eave (its lamps), boxes and the rail on the rim
    L = arcline(lambda d: back(d, 0.95), 36.4, 52)
    for p, e in L: turned(f, 'metal', p, e, 0.35, 0.3, backy(p[2]) - 1.66, backy(p[2]) - 1.5, WHITE2)
    L = arcline(lambda d: lip(d, 1.5), 35.5, 44, lipy); prev = None
    for i, (p, e) in enumerate(L):
        y = lipy(p[2]) - 0.1; f.bar('metal', (p[0], p[1], y), (p[0], p[1], y + 1.1), 0.05, 0.05, IRON)
        if prev:
            for h in (0.55, 1.07): f.bar('metal', (prev[0], prev[1], prev[2] + h), (p[0], p[1], y + h), 0.045, 0.045, IRON, 'az')
        prev = (p[0], p[1], y)
        if i % 3 == 1: q = lip(p[2], 0.45); turned(f, 'metal', (*q, p[2]), e, 0.5, 0.36, y + 0.02, y + 0.42, 0xc9ccce)


def arcline(at, dmax, n, y=None):
    """n + 1 points evenly along a line of the plan, d from -dmax to dmax: [((d, w, its own d), the way along it)...]"""
    m = 800; P = [(*at(-dmax + 2 * dmax * i / m), -dmax + 2 * dmax * i / m) for i in range(m + 1)]
    S = [0.0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + math.dist((a[0], a[1], y(a[2]) if y else 0), (b[0], b[1], y(b[2]) if y else 0)))
    out, i = [], 0
    for q in range(n + 1):
        s = S[-1] * q / n
        while i < m - 1 and S[i + 1] < s: i += 1
        t = (s - S[i]) / (S[i + 1] - S[i]); a, b = P[i], P[i + 1]; l = math.hypot(b[0] - a[0], b[1] - a[1])
        out.append((tuple(a[j] + (b[j] - a[j]) * t for j in range(3)), ((b[0] - a[0]) / l, (b[1] - a[1]) / l)))
    return out


def turned(k, part, p, e, along, deep, y0, y1, col, skip='', lit=False):
    """A box round p, `along` long on the way e, `deep` across it."""
    n = (-e[1], e[0]); C = lambda s, t, y: (p[0] + e[0] * along / 2 * s + n[0] * deep / 2 * t, p[1] + e[1] * along / 2 * s + n[1] * deep / 2 * t, y)
    for s in (-1, 1):
        k.face(part, [C(s, -1, y0), C(s, 1, y0), C(s, 1, y1), C(s, -1, y1)], col, (e[0] * s, e[1] * s, 0), lit)
        k.face(part, [C(-1, s, y0), C(1, s, y0), C(1, s, y1), C(-1, s, y1)], col, (n[0] * s, n[1] * s, 0), lit)
    if 't' not in skip: k.face(part, [C(-1, -1, y1), C(1, -1, y1), C(1, 1, y1), C(-1, 1, y1)], col, (0, 0, 1), lit)
    if 'b' not in skip: k.face(part, [C(-1, -1, y0), C(1, -1, y0), C(1, 1, y0), C(-1, 1, y0)], col, (0, 0, -1), lit)


def legs():
    """The two splayed feet: a broad plate off the shell's corner that narrows as it goes down, and the hall's end wall in it."""
    k = kit('shell')
    TOP = [(36.2, 24.05, -3.3, 4.1), (37.0, 23.35, -2.8, 3.1), (38.0, 22.15, -2.1, 2.0), (39.5, 20.15, -1.45, 1.45), (41.2, 17.9, -1.2, 1.2), (43.5, 14.85, -1.12, 1.12), (46.9, 10.3, -1.1, 1.1)]
    LOW = [(36.2, 21.4), (36.7, 21.0), (37.5, 20.0), (38.5, 18.7), (39.7, 17.0), (41.4, 14.3), (43.7, 10.3)]
    for s in (-1, 1):
        first = len(k.f)
        for (a, b), (c, e) in zip(zip(TOP, LOW), zip(TOP[1:], LOW[1:])):
            P = lambda t, w: (s * t[0], w, t[1])
            k.face('plaster', [P(a, a[2]), P(a, a[3]), P(c, c[3]), P(c, c[2])], WHITE, (s, 0, 0.8))
            k.face('plaster', [P(b, a[2]), P(b, a[3]), P(e, c[3]), P(e, c[2])], WHITE2, (-s, 0, -0.8))
            for q, o in ((2, -1), (3, 1)): k.face('plaster', [P(a, a[q]), P(b, a[q]), P(e, c[q]), P(c, c[q])], WHITE, (0, o, 0))
        soften(k.f[first:], 0.82)
        # the end of the hall behind the stand: a white wall down to the terrace, stone under it
        k.box('plaster', s * 35.0, s * 37.6, -1.5, 3.4, 14.1, 20.55, WHITE2, '')
        k.box('rubble', s * 34.6, s * 37.9, -1.6, 3.3, 10.4, 14.1, STONE, 'bt')


def hall():
    """The glazed hall behind the stand: thirteen bays between white columns, the terrace before it, stone piers and doors under it."""
    k, f = kit('hall'), kit('hall_fine'); import random; rnd = random.Random(5)
    n = 13; L = arcline(lambda d: back(d, 1.8), 35.6, n); N = [(e[1], -e[0]) if e[1] * p[0] - e[0] * p[1] > 0 else (-e[1], e[0]) for p, e in L]
    outw = lambda p, m: (p[0] + m[0], p[1] + m[1])
    ys = lambda d: backy(d) - 1.5
    for i, ((p, e), m) in enumerate(zip(L, N)):                                 # the columns, proud of the glass, up to the eave
        c = (p[0] + m[0] * 0.42, p[1] + m[1] * 0.42)
        turned(k, 'plaster', c, e, 0.58, 0.85, 14.4, ys(p[2]), WHITE, 'tb')
        c = (p[0] + m[0] * 0.35, p[1] + m[1] * 0.35); turned(k, 'rubble', c, e, 2.3, 0.95, 10.4, 14.1, STONE, 'tb')
    for i in range(n):
        (a, ea), (b, eb) = L[i], L[i + 1]; l = math.dist(a[:2], b[:2]); e = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); m = (e[1], -e[0])
        if m[0] * (N[i][0]) + m[1] * N[i][1] < 0: m = (-m[0], -m[1])
        P = lambda s, o, y: (a[0] + e[0] * s + m[0] * o, a[1] + e[1] * s + m[1] * o, y)
        O3 = (m[0], m[1], 0); s0, s1 = 0.29, l - 0.29; y0 = 14.42; h0, h1 = backy(a[2]) - 3.2, backy(b[2]) - 3.2; top = min(h0, h1)
        k.face('plaster', [P(0, 0.02, top - 0.05), P(l, 0.02, top - 0.05), P(l, 0.02, h1 + 0.4), P(0, 0.02, h0 + 0.4)], WHITE2, O3)
        # the panes: seven across, about a metre high, each its own shade; steel bars before them
        nx = 7 if l > 6 else 6; ny = max(6, round((top - y0) / 1.06)); door = i in (3, 9); t = rnd.choice((0, 0.12, 0.25))
        for x in range(nx):
            for y in range(ny):
                q0, q1, r0, r1 = s0 + (s1 - s0) * x / nx, s0 + (s1 - s0) * (x + 1) / nx, y0 + (top - y0) * y / ny, y0 + (top - y0) * (y + 1) / ny
                c = dim(mixed(GLASS, 0x6d7f8c, t + 0.25 * rnd.random() + 0.3 * y / ny), 0.95)
                k.face('glass', [P(q0, 0, r0), P(q1, 0, r0), P(q1, 0, r1), P(q0, 0, r1)], c, O3)
        for x in range(nx + 1): s = s0 + (s1 - s0) * x / nx; w = 0.1 if x in (0, nx) else 0.075; k.bar('metal', P(s, 0.05, y0), P(s, 0.05, top), w, 0.1, FRAME, 'az')
        for y in range(ny + 1): r = y0 + (top - y0) * y / ny; k.bar('metal', P(s0, 0.045, r), P(s1, 0.045, r), 0.09, 0.075 if 0 < y < ny else 0.14, FRAME, 'az')
        if door:
            for q in (2, 3, 4): x = s0 + (s1 - s0) * q / nx + 0.05; f.bar('metal', P(x, 0.1, y0), P(x, 0.1, y0 + 2.2), 0.13, 0.12, WHITE, 'az')
            f.bar('metal', P(s0 + (s1 - s0) * 2 / nx, 0.1, y0 + 2.2), P(s0 + (s1 - s0) * 4 / nx + 0.1, 0.1, y0 + 2.2), 0.13, 0.14, WHITE, 'az')
        # under the terrace: a dark lintel, four glazed door leaves between the piers, a stone step
        d0, d1 = 1.15, l - 1.15; k.face('plaster', [P(d0, -0.25, 13.55), P(d1, -0.25, 13.55), P(d1, -0.25, 14.12), P(d0, -0.25, 14.12)], SLATE, O3)
        for s, o in ((d0, 1), (d1, -1)): k.face('rubble', [P(s, -0.4, 10.4), P(s, 0.1, 10.4), P(s, 0.1, 14.1), P(s, -0.4, 14.1)], STONE, (e[0] * o, e[1] * o, 0))
        for x in range(4):
            q0, q1 = d0 + (d1 - d0) * x / 4, d0 + (d1 - d0) * (x + 1) / 4
            k.face('glass', [P(q0, -0.35, 11.6), P(q1, -0.35, 11.6), P(q1, -0.35, 13.55), P(q0, -0.35, 13.55)], dim(GLASS, 0.75 + 0.3 * rnd.random()), O3)
            k.face('wood', [P(q0, -0.34, 10.4), P(q1, -0.34, 10.4), P(q1, -0.34, 11.62), P(q0, -0.34, 11.62)], dim(CREAM, 0.8), O3)
            for s, w in ((q0 + 0.05, 0.1), ((q0 + q1) / 2, 0.05), (q1 - 0.05, 0.1)): f.bar('wood', P(s, -0.3, 11.0), P(s, -0.3, 13.55), w, 0.08, CREAM, 'az')
            for y, h in ((11.62, 0.12), (12.6, 0.05), (13.5, 0.1)): f.bar('wood', P(q0, -0.3, y), P(q1, -0.3, y), 0.08, h, CREAM, 'az')
    # the terrace: its slab round the whole back, its white edge, its rail
    T = arcline(lambda d: back(d, 0), 36.2, 60)
    a = [(*back(p[2], -0.05), 0) for p, _ in T]; b = [(*back(p[2], 2.3), 0) for p, _ in T]; lv = lambda q, y: [(x[0], x[1], y) for x in q]; nn = lambda m: (0, 0, 1)
    strip(k, 'concrete', lv(a, 14.4), lv(b, 14.4), 0xb9b6ae, out=(0, 0, 1)); strip(k, 'concrete', lv(a, 14.1), lv(b, 14.1), 0x8d8a84, out=(0, 0, -1))
    strip(k, 'plaster', lv(a, 14.1), lv(a, 14.4), WHITE, out=lambda m: (m[0], m[1] + 14, 0))
    R = [(*back(p[2], 0.05), p[2]) for p, _ in T]
    for i, p in enumerate(R):
        f.bar('metal', (p[0], p[1], 14.4), (p[0], p[1], 15.42), 0.05, 0.05, WHITE)
        if i:
            for h in (0.35, 0.68, 1.0): f.bar('metal', (R[i - 1][0], R[i - 1][1], 14.4 + h), (p[0], p[1], 14.4 + h), 0.04, 0.05 if h == 1.0 else 0.03, WHITE, 'az')


def stand():
    """The singers' stand: its rows, the four ways in through it with their rails, the wall behind the last row."""
    k, f = kit('stand'), kit('stand_fine')
    yk = lambda r: ROWY[max(0, min(ROWS - 1, int((r - R0) / STEP + 1e-6)))]
    for i, (e0, e1) in enumerate(ENDS):
        r0, r1 = R0 + STEP * i, R0 + STEP * (i + 1); y, yb = ROWY[i], (ROWY[i - 1] if i else 11.6)
        cuts = sorted([(t - WAYW / r0, t + WAYW / r0) for t, n in WAYS if i < n]); spans, a = [], e0
        for c0, c1 in cuts: spans.append((a, c0)); a = c1
        spans.append((a, e1))
        for a, b in spans:
            if b - a < 0.002: continue
            n = max(1, round((b - a) * r0 / 3.4))
            for j in range(n):
                t0, t1 = a + (b - a) * j / n, a + (b - a) * (j + 1) / n; m = (t0 + t1) / 2; g = math.sin(i * 91.7 + j * 37.3 + a * 50) * 0.5 + 0.5
                p, q, u, v = seat(r0, t0), seat(r0, t1), seat(r1, t1), seat(r1, t0)
                k.face('wood', [(*p, y), (*q, y), (*u, y), (*v, y)], mixed(TREAD, 0xc9ced2, g * 0.55), (0, 0, 1), uv=[(t0 * r0, 0), (t1 * r0, 0), (t1 * r0, STEP), (t0 * r0, STEP)])
                k.face('wood', [(*p, yb), (*q, yb), (*q, y), (*p, y)], dim(RISER, 0.94 + 0.06 * g), (-math.sin(m), -math.cos(m), 0))
    # the ways in: side walls with a rail on them, a floor that goes six steps down, a dark mouth at the end
    for t, n in WAYS:
        c, s = math.cos(t), math.sin(t); P = lambda lat, r, y: (r * s + lat * c, RC + r * c - lat * s, y); rn = R0 + STEP * n
        out = (c, -s, 0); inn = (s, c, 0)
        for sg in (-1, 1):
            A, B = sg * WAYW, sg * (WAYW + 0.2); H = [(R0 - 0.35, 12.0 + 1.0)] + [(R0 + STEP * (i + 0.5), ROWY[i] + 0.55) for i in range(n)] + [(rn + 0.15, ROWY[n - 1] + 0.75)]
            for (r0, h0), (r1, h1) in zip(H, H[1:]):
                k.face('plaster', [P(A, r0, 10.9), P(A, r1, 10.9), P(A, r1, h1), P(A, r0, h0)], WHITE, tuple(-sg * q for q in out))
                k.face('plaster', [P(B, r0, 11.8), P(B, r1, 11.8), P(B, r1, h1), P(B, r0, h0)], WHITE, tuple(sg * q for q in out))
                k.face('plaster', [P(A, r0, h0), P(A, r1, h1), P(B, r1, h1), P(B, r0, h0)], 0x7f98ab, (0, 0, 1))
                m = sg * (WAYW + 0.1); f.bar('metal', P(m, r0, h0 + 0.5), P(m, r1, h1 + 0.5), 0.05, 0.05, WHITE, 'az'); f.bar('metal', P(m, r0, h0), P(m, r0, h0 + 0.5), 0.05, 0.05, WHITE)
            k.face('plaster', [P(A, H[0][0], 10.9), P(B, H[0][0], 10.9), P(B, H[0][0], 13.0), P(A, H[0][0], 13.0)], WHITE, tuple(-q for q in inn))
        F = [(R0 - 0.35, WAYY), (101.45, WAYY)] + [(101.45 + 0.2 * j, WAYY - 0.165 * j) for j in range(1, 7)] + [(rn, DEEP)]
        k.face('concrete', [P(-WAYW, F[0][0], WAYY), P(WAYW, F[0][0], WAYY), P(WAYW, 101.45, WAYY), P(-WAYW, 101.45, WAYY)], 0xbab7b0, (0, 0, 1))
        for j in range(6):
            r0, r1, y = 101.45 + 0.2 * j, 101.45 + 0.2 * (j + 1) if j < 5 else rn, WAYY - 0.165 * (j + 1)
            k.face('concrete', [P(-WAYW, r0, y), P(WAYW, r0, y), P(WAYW, r1, y), P(-WAYW, r1, y)], 0xb0ada6, (0, 0, 1))
        k.face('concrete', [P(-WAYW, rn - 0.02, DEEP), P(WAYW, rn - 0.02, DEEP), P(WAYW, rn - 0.02, 13.2), P(-WAYW, rn - 0.02, 13.2)], 0x1c1f24, tuple(-q for q in inn))
        hd = ROWY[n - 1] + 0.75
        k.face('plaster', [P(-WAYW, rn - 0.03, 13.2), P(WAYW, rn - 0.03, 13.2), P(WAYW, rn - 0.03, hd), P(-WAYW, rn - 0.03, hd)], WHITE, tuple(-q for q in inn))
        k.face('plaster', [P(-WAYW - 0.2, rn + 0.15, ROWY[n] - 0.05), P(WAYW + 0.2, rn + 0.15, ROWY[n] - 0.05), P(WAYW + 0.2, rn + 0.15, hd), P(-WAYW - 0.2, rn + 0.15, hd)], WHITE, inn)
        k.face('plaster', [P(-WAYW - 0.2, rn - 0.03, hd), P(WAYW + 0.2, rn - 0.03, hd), P(WAYW + 0.2, rn + 0.15, hd), P(-WAYW - 0.2, rn + 0.15, hd)], WHITE2, (0, 0, 1))
        f.face('metal', [P(-0.35, rn - 0.05, hd - 0.62), P(0.35, rn - 0.05, hd - 0.62), P(0.35, rn - 0.05, hd - 0.12), P(-0.35, rn - 0.05, hd - 0.12)], SIGN, tuple(-q for q in inn))
    # the wall behind the last row, up to the boards: panels, a band of glass between white posts
    L = arcline(lambda d: back(d, WALL), 37.8, 28)
    def foot(p): return max(12.4, yk(math.hypot(p[0], p[1] - RC)) - 0.4)
    for i in range(28):
        (a, _), (b, _) = L[i], L[i + 1]; l = math.dist(a[:2], b[:2]); e = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); m = (e[1], -e[0])
        if m[1] > 0 and abs(a[2]) < 34: m = (-m[0], -m[1])
        if m[0] * a[0] + m[1] * (a[1] + 20) > 0: m = (-m[0], -m[1])
        P = lambda s, o, y: (a[0] + e[0] * s + m[0] * o, a[1] + e[1] * s + m[1] * o, y); O3 = (m[0], m[1], 0)
        ya, yb = foot(a), foot(b); ta, tb = skin(a[0], a[1]) - THICK + 0.03, skin(b[0], b[1]) - THICK + 0.03
        lo = max(ya, yb) + 1.35; hi = min(ta, tb) - 0.35
        if hi - lo > 0.6:
            k.face('plaster', [P(0, 0, ya), P(l, 0, yb), P(l, 0, lo), P(0, 0, lo)], WHITE2, O3); k.face('plaster', [P(0, 0, hi), P(l, 0, hi), P(l, 0, tb), P(0, 0, ta)], WHITE2, O3)
            for x in range(3): q0, q1 = l * x / 3, l * (x + 1) / 3; k.face('glass', [P(q0, -0.12, lo), P(q1, -0.12, lo), P(q1, -0.12, hi), P(q0, -0.12, hi)], dim(GLASS, 0.8 + 0.15 * ((x + i) % 3)), O3); k.bar('metal', P(q0, -0.05, lo), P(q0, -0.05, hi), 0.08, 0.1, FRAME, 'az')
            for y, o in ((lo, 1), (hi, -1)): k.face('plaster', [P(0, 0, y), P(l, 0, y), P(l, -0.12, y), P(0, -0.12, y)], WHITE2, (0, 0, o))
        else: k.face('plaster', [P(0, 0, ya), P(l, 0, yb), P(l, 0, tb), P(0, 0, ta)], WHITE2, O3)
        turned(k, 'plaster', (a[0] + m[0] * 0.1, a[1] + m[1] * 0.1), e, 0.3, 0.3, ya, ta, WHITE, 'tb')
    # the conductors' and sound men's box in the middle of the last rows
    y = yk(13.2 - RC); k.box('plaster', -3.8, 3.8, 13.2, 16.4, y - 0.6, y + 2.5, WHITE, 'b'); k.box('plaster', -4.0, 4.0, 13.0, 16.4, y + 2.5, y + 2.72, WHITE2, '')
    for i in range(6): d0, d1 = -3.4 + i * 6.8 / 6, -3.4 + (i + 1) * 6.8 / 6; k.box('glass', d0 + 0.05, d1 - 0.05, 13.14, 13.2, y + 1.0, y + 2.1, dim(GLASS, 0.9), 's')


def wings():
    """The two wings: a white beam with a gutter of lamps along its top, on a wall of limestone, open at the tower's end."""
    k, f = kit('wings'), kit('wings_fine')
    for side, L, (a0, a1), hi in (('n', WN, (30.0, 37.0), 21.05), ('s', WS, (30.3, 99.0), 21.17)):
        (d0, w0), (d1, w1) = L; l = math.hypot(d1 - d0, w1 - w0); e = ((d1 - d0) / l, (w1 - w0) / l)
        n = (-e[1], e[0]) if side == 'n' else (e[1], -e[0])                       # (to the stand's side)
        P = lambda s, o, y: (d0 + e[0] * s + n[0] * o, w0 + e[1] * s + n[1] * o, y); N3 = lambda q: (n[0] * q, n[1] * q, 0); E3 = lambda q: (e[0] * q, e[1] * q, 0)
        B, G, T, T2, H = 18.45, 19.68, 20.33, 20.37, HALF; cut = 10.5
        def quad(part, pts, col, out): k.face(part, [P(*p) for p in pts], col, out)
        # the beam, in lengths (its outer side of upright ribs), its gutter, its parapets' tops
        m = 14
        for i in range(m):
            s0, s1 = -0.6 + (l + 0.6) * i / m, -0.6 + (l + 0.6) * (i + 1) / m
            quad('plaster', [(s0, -H, B), (s1, -H, B), (s1, -H, T), (s0, -H, T)], WHITE, N3(-1)); quad('plaster', [(s0, H, B), (s1, H, B), (s1, H, T2), (s0, H, T2)], WHITE, N3(1))
            quad('plaster', [(s0, -H, B), (s1, -H, B), (s1, H, B), (s0, H, B)], SOFFIT, (0, 0, -1))
            quad('plaster', [(s0, -H, T), (s1, -H, T), (s1, -0.15, T), (s0, -0.15, T)], WHITE, (0, 0, 1)); quad('plaster', [(s0, 0.25, T2), (s1, 0.25, T2), (s1, H, T2), (s0, H, T2)], WHITE, (0, 0, 1))
            quad('concrete', [(s0, -0.15, G), (s1, -0.15, G), (s1, 0.25, G), (s0, 0.25, G)], SLATE, (0, 0, 1))
            quad('plaster', [(s0, -0.15, G), (s1, -0.15, G), (s1, -0.15, T), (s0, -0.15, T)], WHITE2, N3(1)); quad('plaster', [(s0, 0.25, G), (s1, 0.25, G), (s1, 0.25, T2), (s0, 0.25, T2)], WHITE2, N3(-1))
        for i in range(int(l / 0.7)): s = 0.3 + i * 0.7; f.bar('plaster', P(s, -H - 0.03, B + 0.05), P(s, -H - 0.03, T - 0.05), 0.16, 0.06, WHITE, 'az')
        quad('plaster', [(-0.6, 0.25, T2), (cut, 0.25, T2), (cut, 0.25, hi), (-0.6, 0.25, hi)], WHITE, N3(-1)); quad('plaster', [(-0.6, H, T2), (cut, H, T2), (cut, H, hi), (-0.6, H, hi)], WHITE, N3(1))
        quad('plaster', [(-0.6, 0.25, hi), (cut, 0.25, hi), (cut, H, hi), (-0.6, H, hi)], WHITE, (0, 0, 1)); quad('plaster', [(cut, 0.25, T2), (cut, H, T2), (cut, H, hi), (cut, 0.25, hi)], WHITE, E3(1))
        # the limestone under it, up to the way through; at the north end more of it by the tower
        for s0, s1 in ((0.2, a0), *(((a1, l + 0.3),) if a1 < l else ())):
            m2 = max(1, round((s1 - s0) / 5)); h = H - 0.1
            for i in range(m2):
                p, q = s0 + (s1 - s0) * i / m2, s0 + (s1 - s0) * (i + 1) / m2; foot = lambda u, v, y: STONE if y > 12 else dim(STONE, 0.8)
                for o in (-1, 1):
                    for y0, y1 in ((10.4, 12.2), (12.2, B)): quad('rubble', [(p, o * h, y0), (q, o * h, y0), (q, o * h, y1), (p, o * h, y1)], foot, N3(o))
            for s, o in ((s0, -1), (s1, 1)): quad('rubble', [(s, -h, 10.4), (s, h, 10.4), (s, h, B), (s, -h, B)], STONE, E3(o))
        # the lamps in the gutter
        for i in range(8): s = l * 0.52 + i * 2.2; f.bar('metal', P(s, 0.05, G), P(s, 0.05, G + 0.85), 0.07, 0.07, DARK); f.bar('metal', P(s, 0.0, G + 0.8), P(s, 0.55, G + 0.95), 0.3, 0.2, DARK)
        def plate(part, s0, s1, y0, y1, o, col, o2=None): f.face(part, [P(s0, o, y0), P(s1, o, y0), P(s1, o, y1), P(s0, o, y1)], col, N3(-1))
        def opening(s0, s1, y0, y1, nx, ny, col, glass=True):                      # (in the wall's outer side)
            o = -H + 0.1
            plate('glass' if glass else 'wood', s0, s1, y0, y1, o - 0.02, GLASS if glass else col)
            for x in range(nx + 1): s = s0 + (s1 - s0) * x / nx; f.bar('wood', P(s, o - 0.05, y0), P(s, o - 0.05, y1), 0.1, 0.09, col, 'az')
            for y in range(ny + 1): r = y0 + (y1 - y0) * y / ny; f.bar('wood', P(s0, o - 0.05, r), P(s1, o - 0.05, r), 0.09, 0.09, col, 'az')
        if side == 's':
            opening(3.4, 7.8, 11.2, 13.5, 4, 2, CREAM); f.face('metal', [P(3.2, -H - 0.12, 13.75), P(8.0, -H - 0.12, 13.75), P(8.0, -H - 0.12, 15.15), P(3.2, -H - 0.12, 15.15)], SIGN, N3(-1))
            f.face('metal', [P(3.2, -H - 0.12, 15.15), P(8.0, -H - 0.12, 15.15), P(8.0, -H + 0.1, 15.15), P(3.2, -H + 0.1, 15.15)], dim(SIGN, 0.8), (0, 0, 1))
            f.face('metal', [P(27.2, -H + 0.02, 14.0), P(29.2, -H + 0.02, 14.0), P(29.2, -H + 0.02, 16.6), P(27.2, -H + 0.02, 16.6)], 0x59a9c9, N3(-1))
        else:
            opening(3.0, 6.4, 11.1, 13.6, 4, 2, CREAM); opening(3.0, 6.4, 15.0, 16.6, 4, 1, WHITE); opening(20.5, 21.6, 11.2, 13.3, 1, 1, WHITE, False)


def fire():
    """The fire tower: a shaft of limestone, a column of loggias up its arena side, glass at its top, the bowl on its deck."""
    k, f = kit('fire'), kit('fire_fine'); C, S, E = (-57.39, -42.06), (0.910, -0.415), (0.415, 0.910)       # (S to the arena, E to the wing's outer side)
    P = lambda s, e, y: (C[0] + S[0] * s + E[0] * e, C[1] + S[1] * s + E[1] * e, y); S3 = lambda q: (S[0] * q, S[1] * q, 0); E3 = lambda q: (E[0] * q, E[1] * q, 0)
    hs, he, top = 2.78, 1.9, 48.85
    for sg in (-1, 1):
        for i in range(8):
            y0, y1 = 10.4 + (top - 10.4) * i / 8, 10.4 + (top - 10.4) * (i + 1) / 8
            k.face('rubble', [P(-hs, sg * he, y0), P(hs, sg * he, y0), P(hs, sg * he, y1), P(-hs, sg * he, y1)], STONE, E3(sg))
            if sg < 0: k.face('rubble', [P(-hs, -he, y0), P(-hs, he, y0), P(-hs, he, y1), P(-hs, -he, y1)], STONE, S3(-1))
    # the arena side, seen with its left end at e = +he
    fr = Front(k, P(hs, he, 0)[:2], P(hs, -he, 0)[:2], top=top, y0=10.4, col=STONE, part='rubble', proud=0.0, foot=0.9, seed=3, lit=0.0)
    m = fr.L / 2; o = fr.cut(m, 2.2, 12.62, 15.0, depth=0.3, reveal=WHITE2); fr.glaze(o, 0.3, 0x39454f, False, False); fr.bars(o, 0.3, 0.2, 0x6f7a82, [(m, 0.1)], [(14.2, 0.08)], 0.12)
    for i in range(8):
        y = 15.55 + 3.0 * i; o = fr.cut(m, 2.2, y + 0.95, y + 2.62, depth=0.75, reveal=WHITE2, floor=False); fr.glaze(o, 0.75, 0x2f3a44, False, False); fr.bars(o, 0.75, 0.68, 0x8d989f, [(m, 0.08)], [], 0.08)
        fr.box('plaster', m - 1.2, m + 1.2, 0, 0.32, y, y + 1.05, WHITE, ''); fr.box('plaster', m - 1.12, m + 1.12, -0.75, -0.02, y, y + 0.94, SOFFIT, 'bwlr')
        f.bar('metal', fr.P(m - 1.1, 0.2, y + 1.3), fr.P(m + 1.1, 0.2, y + 1.3), 0.05, 0.05, WHITE, 'az')
    o = fr.cut(m, 2.3, 39.75, 48.5, depth=0.12, reveal=WHITE); fr.glaze(o, 0.12, 0x46586a, False, False); fr.bars(o, 0.12, 0.02, 0xa9c4d6, [(m - 0.38, 0.09), (m + 0.38, 0.09)], [(39.75 + 8.75 * j / 8, 0.09) for j in range(1, 8)], 0.12)
    for j in range(7): fr.box('metal', m - 1.05, m + 1.05, 0.0, 0.08, 43.2 + j * 0.17, 43.3 + j * 0.17, WHITE)
    fr.box('plaster', m - 1.35, m - 1.15, 0, 0.12, 39.6, 48.85, WHITE, 'b'); fr.box('plaster', m + 1.15, m + 1.35, 0, 0.12, 39.6, 48.85, WHITE, 'b')
    fr.done()
    # its deck and rail, a hatch, the bowl on three legs
    def slab(kk, part, s0, s1, e0, e1, y0, y1, col, skip=''):
        c = P((s0 + s1) / 2, (e0 + e1) / 2, 0); turned(kk, part, c[:2], S, s1 - s0, e1 - e0, y0, y1, col, skip)
    slab(k, 'plaster', -3.18, 3.18, -2.28, 2.28, 48.85, 49.7, WHITE); slab(k, 'concrete', -2.9, 2.9, -2.0, 2.0, 49.7, 49.73, SLATE, 'b')
    R = [(-3.0, -2.06), (3.0, -2.06), (3.0, 2.06), (-3.0, 2.06)]
    for (s0, e0), (s1, e1) in zip(R, R[1:] + R[:1]):
        n = round(math.dist((s0, e0), (s1, e1)) / 0.24)
        for h in (0.15, 1.08): f.bar('metal', P(s0, e0, 49.7 + h), P(s1, e1, 49.7 + h), 0.06, 0.06, WHITE, 'az')
        for i in range(n): t = i / n; f.bar('metal', P(s0 + (s1 - s0) * t, e0 + (e1 - e0) * t, 49.7), P(s0 + (s1 - s0) * t, e0 + (e1 - e0) * t, 50.78), 0.09 if i == 0 else 0.05, 0.05, WHITE, 'az')
    slab(k, 'plaster', 0.9, 2.4, -1.7, -0.3, 49.7, 50.5, WHITE2, 'b')
    c = P(-0.9, 0.15, 0)
    for i in range(3): a = 0.5 + i * 2.0944; k.bar('metal', (c[0] + 1.1 * math.cos(a), c[1] + 1.1 * math.sin(a), 49.7), (c[0] + 0.45 * math.cos(a), c[1] + 0.45 * math.sin(a), 51.9), 0.2, 0.2, WHITE2, 'az')
    k.lathe('metal', c[0], c[1], [(0.12, 49.9), (0.16, 51.5), (0.5, 51.75), (1.0, 52.2), (1.36, 52.95), (1.42, 53.02), (1.36, 53.05), (1.15, 52.75), (0.4, 52.45), (0.0001, 52.4)], 0x6b4a3a, 18, False)
    # the landing at its foot, its steps and rail
    slab(k, 'plaster', hs, hs + 2.3, -2.4, 3.6, 10.4, 12.6, WHITE2, 'b'); slab(k, 'concrete', hs, hs + 2.36, -2.46, 3.66, 12.6, 12.68, 0xb7b4ac, 'b')
    for i in range(4): slab(k, 'concrete', hs + 0.2, hs + 2.0, 3.6 + 0.32 * i, 3.92 + 0.32 * i, 10.4, 12.35 - 0.27 * i, 0xb7b4ac, 'b')
    for a, b in (((hs + 2.2, -2.3), (hs + 2.2, 3.5)), ((hs + 2.2, -2.3), (hs, -2.3))):
        for h in (0.5, 1.0): f.bar('metal', P(*a, 12.68 + h), P(*b, 12.68 + h), 0.05, 0.05, SLATE, 'az')
        for i in range(5): t = i / 4; f.bar('metal', P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 12.68), P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 13.68), 0.05, 0.05, SLATE)


CTRL = dict(a=(51.0, -38.4), e=(0.399, -0.917), n=(0.917, 0.399), len=11.5, dep=5.95, top=22.4)
def control():
    """The control tower: limestone with small windows to the road, glass to the arena, four terraces at its far end, masts on top."""
    k, f = kit('ctrl'), kit('ctrl_fine'); A, E, N = CTRL['a'], CTRL['e'], CTRL['n']; LEN, DEP, TOP = CTRL['len'], CTRL['dep'], CTRL['top']
    P = lambda e, n, y: (A[0] + E[0] * e + N[0] * n, A[1] + E[1] * e + N[1] * n, y); FL = [11.35, 13.8, 16.25, 18.7]
    def slab(kk, part, e0, e1, n0, n1, y0, y1, col, skip=''): c = P((e0 + e1) / 2, (n0 + n1) / 2, 0); turned(kk, part, c[:2], E, e1 - e0, n1 - n0, y0, y1, col, skip)
    # to the road: three columns of windows by the wing's end (left end as seen from there: the far end's corner is on the right)
    order = lambda a, b, out: (a, b) if (lambda d: (-d[1] * out[0] + d[0] * out[1]) > 0)((b[0] - a[0], b[1] - a[1])) else (b, a)
    def front(a, b, out, **o): p, q = order(a, b, out); fr = Front(k, p, q, top=TOP, y0=10.8, proud=0.0, foot=0.86, lit=0.18, **o); return fr, (lambda t: t if p == a else fr.L - t)
    fr, at = front(P(0, DEP, 0)[:2], P(LEN, DEP, 0)[:2], N, col=STONE, part='rubble', seed=8)
    for e in (1.5, 3.3, 5.1):
        for y in FL: fr.win(at(e), 1.25, y + 1.55, y + 3.0 if y + 3.0 < 22 else 21.9, panes=(2, 1), frame=0xe8ebec, depth=0.18, sill=WHITE2, curtain=False)
    fr.box('concrete', 0, fr.L, 0, 0.1, 10.8, 11.9, 0x8a857c, 'b'); fr.done()
    fr, at = front(P(0, 0, 0)[:2], P(0, DEP, 0)[:2], (-E[0], -E[1]), col=STONE, part='rubble', seed=9)
    fr.win(at(4.6), 0.7, 14.6, 15.4, panes=(1, 1), depth=0.15, curtain=False); fr.box('concrete', 0, fr.L, 0, 0.1, 10.8, 11.9, 0x8a857c, 'b'); fr.done()
    # to the arena: a dark stone foot, then three floors of glass, light blue under each
    fr, at = front(P(0, 0, 0)[:2], P(LEN, 0, 0)[:2], (-N[0], -N[1]), col=WHITE, seed=10)
    fr.box('rubble', 0, fr.L, 0, 0.12, 10.8, 13.7, dim(STONE, 0.72), 'b')
    for y in FL[1:]:
        o = fr.cut(fr.L / 2, fr.L - 0.5, y + 0.25, y + 2.3 if y + 2.3 < 21.9 else 21.85, depth=0.16)
        fr.pane(o, o['s0'], o['s1'], y + 0.25, y + 0.95, 0.1, 0x9fbfd2, 'plaster'); fr.pane(o, o['s0'], o['s1'], y + 0.95, o['y1'], 0.16, GLASS)
        fr.bars(o, 0.16, 0.05, FRAME, [(o['s0'] + o['w'] * j / 7, 0.09) for j in range(1, 7)], [(y + 0.95, 0.1)], 0.1)
        fr.box('plaster', 0, fr.L, 0, 0.3, y - 0.12, y + 0.12, WHITE2, '')
    fr.done()
    fr, at = front(P(LEN, 0, 0)[:2], P(LEN, DEP, 0)[:2], E, col=WHITE2, seed=11)
    for y in FL: o = fr.cut(fr.L / 2 + 0.2, 3.6, y + 0.02 if y > 11.5 else 12.0, y + 2.1, depth=0.14); fr.glaze(o, 0.14, None, None, False); fr.bars(o, 0.14, 0.06, FRAME, [(o['s0'] + 1.2, 0.09), (o['s0'] + 2.4, 0.09)], [], 0.09)
    fr.done()
    # the terraces round its far end: floor, white parapets
    for y in (13.8, 16.2, 18.65, 21.1):
        slab(k, 'plaster', LEN, 13.25, 0.9, 7.5, y - 0.2, y, SOFFIT); slab(k, 'plaster', 10.8, LEN, DEP, 7.5, y - 0.2, y, SOFFIT, '')
        for a, b, c, d in ((13.1, 13.25, 0.9, 7.5), (LEN, 13.1, 0.9, 1.05), (10.8, 13.1, 7.35, 7.5), (10.8, 10.95, DEP, 7.35)): slab(k, 'plaster', a, b, c, d, y - 0.2, y + 0.95, WHITE)
    # the roof, its cap; the white block over it, its rail, aerials, three flags
    slab(k, 'concrete', 0.1, LEN - 0.1, 0.1, DEP - 0.1, TOP - 0.05, TOP, SLATE, 'b')
    for a, b, c, d in ((-0.08, LEN + 0.08, -0.08, 0.2), (-0.08, LEN + 0.08, DEP - 0.2, DEP + 0.08), (-0.08, 0.2, 0.2, DEP - 0.2), (LEN - 0.2, LEN + 0.08, 0.2, DEP - 0.2)): slab(k, 'metal', a, b, c, d, TOP - 0.1, TOP + 0.35, 0x7c8186)
    slab(k, 'plaster', 1.0, 10.0, 2.1, 5.5, TOP, 24.55, WHITE, 'b'); slab(k, 'concrete', 1.1, 9.9, 2.2, 5.4, 24.55, 24.6, SLATE, 'b'); slab(k, 'metal', 10.3, 11.3, 2.4, 4.0, TOP, 23.5, 0xb4bcc0, 'b')
    R = [(1.05, 2.15), (9.95, 2.15), (9.95, 5.45), (1.05, 5.45)]; import random; rnd = random.Random(2)
    for (a, b), (c, d) in zip(R, R[1:] + R[:1]):
        n = round(math.dist((a, b), (c, d)) / 1.5)
        for h in (0.5, 1.02): f.bar('metal', P(a, b, 24.55 + h), P(c, d, 24.55 + h), 0.05, 0.05, 0xb4bcc0, 'az')
        for i in range(n):
            t = i / n; e, m = a + (c - a) * t, b + (d - b) * t; f.bar('metal', P(e, m, 24.55), P(e, m, 25.6), 0.05, 0.05, 0xb4bcc0)
            if i % 2: h = 24.9 + rnd.random() * 0.5; q = P(e, m, 0); turned(f, 'metal', q[:2], E, 0.3, 0.16, h, h + 1.5 + rnd.random() * 0.7, WHITE)
    for i, e in enumerate((1.6, 5.2, 8.8)):
        q = P(e, 2.35, 0); k.lathe('metal', q[0], q[1], [(0.07, 24.5), (0.045, 31.8), (0.07, 31.85), (0.0001, 31.95)], WHITE, 6)
        W2 = [(0.0, 0.0), (0.35, 0.1), (0.75, -0.05), (1.15, 0.13), (1.6, 0.02)]                    # (blue, black, white, blown a little out of flat)
        for j, c in enumerate((0x4a8fd0, 0x23252b, 0xf2f2ee)):
            for (u0, v0), (u1, v1) in zip(W2, W2[1:]):
                hh = 31.6 - 0.34 * j; F = lambda u, v, y: (q[0] + E[0] * v - N[0] * (u + 0.05), q[1] + E[1] * v - N[1] * (u + 0.05), y - u * 0.09)
                f.face('sheet', [F(u0, v0, hh - 0.34), F(u1, v1, hh - 0.34), F(u1, v1, hh), F(u0, v0, hh)], c, (E[0], E[1], 0))


def plan():
    """What the game asks of it: the arch's surface and outline, the rows, the ways through them, the walls a car stops at."""
    rnd = lambda x, n=3: round(x, n)
    boxes = []                                       # [d, w, half along, half across, the way it runs, its top's height, 1: stops only what comes from its w- side]
    def wall(a, b, half, top, one=0): l = math.dist(a, b); boxes.append([rnd((a[0] + b[0]) / 2), rnd((a[1] + b[1]) / 2), rnd(l / 2), half, rnd(math.atan2(b[1] - a[1], b[0] - a[0]), 4), rnd(top, 2), one])
    # (the glass behind and the wall under the shell have the shell over them, which is a roof to stand on: they stop what comes
    # from their own side and stands below their top, the one from the road, the other from the stand)
    L = arcline(lambda d: back(d, 1.8), 37.0, 20)
    for (a, _), (b, _) in zip(L, L[1:]): wall(b[:2], a[:2], 0.6, backy((a[2] + b[2]) / 2) - 1.4, 1)
    L = arcline(lambda d: back(d, WALL), 37.8, 18)
    for (a, _), (b, _) in zip(L, L[1:]): wall(a[:2], b[:2], 0.3, backy((a[2] + b[2]) / 2) - 1.4, 1)
    for s in (-1, 1): wall((s * 42.0, 0), (s * 46.3, 0), 1.15, 14.5); wall((s * 34.6, 0.85), (s * 37.8, 0.85), 2.45, 20.5)
    for L, spans in ((WN, ((-0.4, 30.0), (37.0, 41.0))), (WS, ((-0.4, 30.3),))):
        (a, b), (c, d) = L; l = math.hypot(c - a, d - b); e = ((c - a) / l, (d - b) / l); at = lambda s: (a + e[0] * s, b + e[1] * s)
        for s0, s1 in spans:
            n = max(1, round((s1 - s0) / 8))
            for i in range(n): wall(at(s0 + (s1 - s0) * i / n), at(s0 + (s1 - s0) * (i + 1) / n), HALF, 20.4)
    C, S, E = (-57.39, -42.06), (0.910, -0.415), (0.415, 0.910); q = lambda s, e: (C[0] + S[0] * s + E[0] * e, C[1] + S[1] * s + E[1] * e)
    wall(q(-2.85, 0), q(2.85, 0), 1.95, 49.7); wall(q(3.95, -2.4), q(3.95, 4.9), 1.2, 12.7)
    A, E, N = CTRL['a'], CTRL['e'], CTRL['n']; q = lambda e, n: (A[0] + E[0] * e + N[0] * n, A[1] + E[1] * e + N[1] * n)
    wall(q(0, CTRL['dep'] / 2), q(CTRL['len'], CTRL['dep'] / 2), rnd(CTRL['dep'] / 2 + 0.05), CTRL['top']); wall(q(12.4, 0.9), q(12.4, 7.5), 0.85, 22.0)
    ways = []
    for t, n in WAYS:                                                              # (their side walls and the dark mouth)
        c, s = math.cos(t), math.sin(t); p = lambda lat, r: (r * s + lat * c, RC + r * c - lat * s); rn = R0 + STEP * n; h = ROWY[n - 1] + 0.75
        for sg in (-1, 1): wall(p(sg * (WAYW + 0.1), R0 - 0.35), p(sg * (WAYW + 0.1), rn + 0.1), 0.1, h)
        wall(p(-WAYW, rn + 0.08), p(WAYW, rn + 0.08), 0.1, h); ways.append([rnd(t, 4), rnd(rn, 2)])
    wall((-3.8, 14.8), (3.8, 14.8), 1.65, 27.0)
    out = dict(o=O, d=D, w=W, ad=AD, lip=LIPW, back=BACKW, co=CO, rc=RC, r0=R0, step=STEP, rowy=[rnd(y) for y in ROWY[:NR]], ends=[[rnd(a, 4), rnd(b, 4)] for a, b in ENDS],
               ways=ways, way=[WAYW, WAYY, DEEP], wings=[WN, WS], half=HALF, wall=WALL, boxes=boxes)
    with open(os.path.join(ROOT, 'src', 'world', 'tln', 'lauluplan.json'), 'w') as fh: fh.write(json.dumps(out, separators=(',', ':')) + '\n')
    return out


def main():
    for f in (shell, legs, hall, stand, wings, fire, control): f()
    main_ = [k for n, k in K.items() if not n.endswith('_fine')]
    for n, k in K.items():
        if n.endswith('_fine'): continue
        k.shade(reach=2.6, rays=22, strength=0.72, ground=11.1, others=[o for o in main_ if o is not k and {n, next(m for m, q in K.items() if q is o)} & {'shell', 'hall', 'stand'}])
    write('laulu', K); p = plan(); print(NR, 'rows', len(p['boxes']), 'walls')


if __name__ == '__main__': main()
