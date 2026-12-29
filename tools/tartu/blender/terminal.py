"""The Terminal service station in Kärkna, on road 41 (Martin, 29 Dec 2026, with two pictures, the game's and the real one: "terminal in kärkna"): the round tower of near black glass with
its low glass porch, the canopy with its rounded teal band and the rings that stand out of it, the long house behind under a teal cloth with a yellow end, the terrace with its slatted
fence, the flags and the price sign.

Its plan is the Land Board's air photo, the houses' heights its laser flight, the tower's and the canopy's (younger than that flight) were worked out of Martin's street picture, whose
camera is fitted to the corners the map has. Local frame: u along the long house's front (0 its left end from the road, 36.15 its right), v towards the road.
The map's red block and its canopy give way; the ground's pit of the building years is filled by tools/tartu/terminal_ground.py.

    /tmp/bv/bin/python tools/tartu/blender/terminal.py
"""
import math
import random

from tartu import Kit, M, Site, dim
import parts
import fk
import meetkit
import squarekit

parts.hold(0.45)
O = (-3007.5, -5957.4); S = Site('terminal', O, 6.5); k, f = Kit(S.y0), Kit(S.y0); t = S.turn(k, O, 34.75, f); q = t.small()
C, SN = math.cos(math.radians(34.75)), math.sin(math.radians(34.75))
W = lambda u, v: (O[0] + u * C - v * SN, O[1] + u * SN + v * C)
G = lambda u, v: float(M.ground(*W(u, v)))
TEAL, DEEP, PALE, YEL, WHITE, SOFF, GREY, DARK, IRON, ROOF = 0x4fa9b0, 0x2f8c9a, 0x86c2c2, 0xf0c43c, 0xf4f3ef, 0xe6e4df, 0xb9bab8, 0x3b3f47, 0x4c5058, 0x6b6a72
WRAP, WRAPW, BOLD, SEMI = 0x7dbba6, 0x68a48f, '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
R = random.Random(41)


# ---------------------------------------------------------------- the ring with its wing, painted or standing out
def ribbon(to, pts, wide, P, n, part, col, o0, o1, closed=False):
    """A band along pts (s, y), wide(i) across, laid on the wall P(s, y, out) from o0 to o1 out: its face and its edges."""
    m = len(pts); L, Q = [], []
    for i in range(m):
        a, b = (pts[(i - 1) % m], pts[(i + 1) % m]) if closed else (pts[max(0, i - 1)], pts[min(m - 1, i + 1)]); l = math.dist(a, b) or 1; d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); w = wide(i / (m - 1)) / 2
        L.append((pts[i][0] - d[1] * w, pts[i][1] + d[0] * w)); Q.append((pts[i][0] + d[1] * w, pts[i][1] - d[0] * w))
    for i in range(m if closed else m - 1):
        j = (i + 1) % m; N = n((pts[i][0] + pts[j][0]) / 2); F = [P(*L[i], o1), P(*Q[i], o1), P(*Q[j], o1), P(*L[j], o1)]; to.face(part, F, col, N)
        if o1 - o0 > 0.03:
            for a, b, s in ((L[i], L[j], 1), (Q[j], Q[i], -1)):
                e = (-(b[1] - a[1]), b[0] - a[0]); l = math.hypot(*e) or 1; A, B = P(*a, o0), P(a[0] + e[0] / l, a[1] + e[1] / l, o0); to.face(part, [P(*a, o0), P(*b, o0), P(*b, o1), P(*a, o1)], dim(col, 0.8), tuple(B[c] - A[c] for c in range(3)))


def ring(to, s, y, h, P, n, col, part='paint', o0=0.0, o1=0.0, fat=1.0):
    """The firm's mark, h high over all, its middle at s, y: a leaning ring and a wing that rises through it to the right."""
    r = h * 0.40; E = []
    for i in range(22): a = 2 * math.pi * i / 22; x, z = 0.74 * r * math.cos(a), r * math.sin(a); E.append((s - 0.10 * h + x + 0.24 * z, y - 0.06 * h + z))
    ribbon(to, E, lambda e: 0.115 * h * fat, P, n, part, col, o0, o1, True)
    A = [(-0.22, -0.50), (-0.10, -0.20), (-0.02, 0.08), (0.10, 0.28), (0.30, 0.40), (0.60, 0.50)]; Z = []
    for i in range(len(A) - 1):
        for j in range(3):
            e = j / 3; p0, p1, p2, p3 = A[max(0, i - 1)], A[i], A[i + 1], A[min(len(A) - 1, i + 2)]
            Z.append(tuple((lambda c: s * (c == 0) + y * (c == 1))(c) + h * 0.5 * (2 * p1[c] + (p2[c] - p0[c]) * e + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * e * e + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * e ** 3) for c in (0, 1)))
    Z.append((s + h * A[-1][0], y + h * A[-1][1])); ribbon(to, Z, lambda e: h * fat * (0.03 + 0.15 * math.sin(math.pi * min(1, 0.12 + 0.88 * e)) ** 0.8), P, n, part, col, o0, o1 + 0.004)


def wall(v=None, u=None, out=1):
    """P, n of an upright wall: along u at v (looking to out * v), or along v at u."""
    if u is None: return lambda s, y, o=0.0: (s * out, v + o * out, y), lambda s: (0, out, 0)
    return lambda s, y, o=0.0: (u + o * out, -s * out, y), lambda s: (out, 0, 0)


def words(to, text, s, y, h, col, P, n, o=0.03, part='paint', font=BOLD, wide=None): fk.letters(to, text, s, y, h, col, lambda a, b: P(a, b, o), n(s), 0.0, part, wide, font)


# ---------------------------------------------------------------- the glass tower
CU, CV, RT, NP, FLOOR, TOP = -8.6, -2.4, 7.3, 28, 2.55, 19.45
Y0T = 6.35; ys = [Y0T + 0.25 + FLOOR * i for i in range(5)] + [TOP - 0.12]
def drum(cu, cv, r, n, rows, a0=0.0, a1=2 * math.pi, kind='terminal', col=0x737b88):
    m = round(n * (a1 - a0) / (2 * math.pi))
    for i in range(m):
        a, b = a0 + (a1 - a0) * i / m, a0 + (a1 - a0) * (i + 1) / m; A, B = (cu + r * math.cos(a), cv + r * math.sin(a)), (cu + r * math.cos(b), cv + r * math.sin(b)); mid = (a + b) / 2
        for j, (y0, y1) in enumerate(zip(rows, rows[1:])): t.face('curtain ' + kind, [(*B, y0), (*A, y0), (*A, y1), (*B, y1)], dim(col, 0.94 + 0.1 * R.random()), (math.cos(mid), math.sin(mid), 0), uv=[(m - i - 1, j), (m - i, j), (m - i, j + 1), (m - i - 1, j + 1)])
def hoop(cu, cv, r0, r1, y0, y1, col, n, part='metal', to=t, a0=0.0, a1=2 * math.pi):
    """A flat ring: its outer face, its top, its underside."""
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); p = lambda r, c, s, y: (cu + r * c, cv + r * s, y); m = (math.cos((a + b) / 2), math.sin((a + b) / 2), 0)
        to.face(part, [p(r1, ca, sa, y0), p(r1, cb, sb, y0), p(r1, cb, sb, y1), p(r1, ca, sa, y1)], col, m)
        to.face(part, [p(r0, ca, sa, y1), p(r1, ca, sa, y1), p(r1, cb, sb, y1), p(r0, cb, sb, y1)], col, (0, 0, 1)); to.face(part, [p(r0, ca, sa, y0), p(r1, ca, sa, y0), p(r1, cb, sb, y0), p(r0, cb, sb, y0)], col, (0, 0, -1))


def disc(cu, cv, r, y, col, n, part='concrete'):
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; t.face(part, [(cu, cv, y), (cu + r * math.cos(a), cv + r * math.sin(a), y), (cu + r * math.cos(b), cv + r * math.sin(b), y)], col, (0, 0, 1))


drum(CU, CV, RT, NP, ys); hoop(CU, CV, RT - 0.1, RT + 0.05, 5.4, ys[0], 0x4a4d55, NP, 'concrete')
hoop(CU, CV, RT - 0.35, RT + 0.06, TOP - 0.12, TOP + 0.08, 0x3c4048, NP); disc(CU, CV, RT - 0.3, TOP - 0.25, ROOF, NP)
for i in range(NP):                                                             # (the upright bars, that near the car stand out of the glass)
    a = 2 * math.pi * i / NP; e = lambda r, d=0.0: (CU + r * math.cos(a + d), CV + r * math.sin(a + d)); q.bar('metal', (*e(RT + 0.03), ys[0]), (*e(RT + 0.03), TOP - 0.1), 0.05, 0.05, 0x343841, 'az')
t.box('metal', CU - 0.5, CU + 0.5, CV - 0.8, CV + 0.8, TOP - 0.25, TOP + 0.75, WHITE); t.tube('metal', [(CU + 3.6, CV - 4.3, TOP - 0.1), (CU + 5.4, CV - 5.6, 18.0), (CU + 5.4, CV - 5.6, 14.6)], 0.2, 0xe4e6e6, 8)
for a in (118, 62, 24, 165): a = math.radians(a); q.box('metal', CU + 7.2 * math.cos(a) - 0.1, CU + 7.2 * math.cos(a) + 0.1, CV + 7.2 * math.sin(a) - 0.12, CV + 7.2 * math.sin(a) + 0.12, TOP + 0.05, TOP + 0.38, DARK, '')


def round_(deg, r=RT):
    """The tower's face as a wall: s metres to the right of the way `deg`, seen from outside."""
    a = lambda s: math.radians(deg) - s / r; return lambda s, y, o=0.0: (CU + (r + o) * math.cos(a(s)), CV + (r + o) * math.sin(a(s)), y), lambda s: (math.cos(a(s)), math.sin(a(s)), 0)


for deg in (150, 8):                                                             # (to who comes from Kärevere and to who comes from Kärkna: two layers, as the letters stand off the glass)
    P, n = round_(deg)
    for o, c, to in ((0.07, 0x1e4c56, t), (0.2, 0x58c3cc, t)):
        fk.letters(to, 'Terminal', 0.75, 17.2, 1.08, c, lambda a, b: P(a, b, o), n(0.75), 0.0, 'paint', 5.0, BOLD)
    ring(t, -2.95, 17.75, 2.0, P, n, 0x58c3cc, 'paint', 0.05, 0.22)

# the porch: a lower round of the same glass, before the tower and the house
PU, PV, PR = -4.3, 1.75, 2.75; ph = [6.45, 8.45, 10.35]
drum(PU, PV, PR, 12, ph, math.radians(-75), math.radians(165), col=0x7d8894); hoop(PU, PV, PR - 0.3, PR + 0.12, 10.3, 10.75, 0x3c4048, 16, to=t, a0=math.radians(-80), a1=math.radians(170)); disc(PU, PV, PR - 0.1, 10.6, 0x6d6456, 16)
hoop(PU, PV, PR - 0.1, PR + 0.05, 5.4, 6.45, 0x4a4d55, 12, 'concrete')
a = math.radians(62); d = (-math.sin(a), math.cos(a)); D0 = (PU + (PR + 0.07) * math.cos(a), PV + (PR + 0.07) * math.sin(a))          # (its sliding doors, light within)
dr = lambda s, y, o=0.0: (D0[0] - d[0] * s + math.cos(a) * o, D0[1] - d[1] * s + math.sin(a) * o, y); dn = (math.cos(a), math.sin(a), 0)
def slab_(to, part, s0, s1, y0, y1, o, col): to.face(part, [dr(s0, y0, o), dr(s1, y0, o), dr(s1, y1, o), dr(s0, y1, o)], col, dn)
slab_(t, 'glass', -1.1, 1.1, 6.42, 8.75, 0.0, 0x59636e); slab_(t, 'lamp', -1.0, 1.0, 8.5, 8.72, 0.02, 0xdccfa8)
for s in (-1.1, -0.02, 1.06): slab_(t, 'metal', s, s + 0.05, 6.42, 8.8, 0.04, 0xa9adb2)
slab_(t, 'metal', -1.15, 1.15, 8.75, 8.95, 0.06, 0x6a6f78); slab_(q, 'paint', 0.15, 0.55, 7.4, 7.7, 0.03, 0xc9565a)

# ---------------------------------------------------------------- the long house
L, D, YB, YR = 36.15, 13.6, 6.2, 14.0; EDGE = lambda y: 27.6 + (y - 7.0) * 0.68    # (where the cloth goes over to yellow, leaning to the right)
def cells(a, b, y0, y1, st=3.0): n = max(1, math.ceil((b - a) / st)); return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, y0, y1) for i in range(n)]
T0 = [YB, 8.4, 10.9, 13.72]
for y0, y1 in zip(T0, T0[1:]):                                                   # the cloth, in sheets: each a shade of its own, darker at the foot
    e0, e1 = EDGE(y0), EDGE(y1)
    for i, (a, b, _, _) in enumerate(cells(-1.2, 27.0, y0, y1)):
        c = dim(WRAP, (0.93 if y0 < 7 else 1.0) * (0.98 + 0.04 * R.random())); r0, r1 = (e0, e1) if b > 26.9 else (b, b); t.face('plaster', [(a, 0, y0), (r0, 0, y0), (r1, 0, y1), (a, 0, y1)], c, (0, 1, 0))
    t.face('plaster', [(e0, 0, y0), (L, 0, y0), (L, 0, y1), (e1, 0, y1)], dim(YEL, 0.93 if y0 < 7 else 1.0), (0, 1, 0))
for s in [i * 3.0 for i in range(1, 9)]: q.box('paint', s - 0.012, s + 0.012, 0, 0.012, 7.0, 13.7, dim(WRAP, 0.88), 'bnt')
for i in range(11):                                                              # (the windows behind it: they show through as darker fields)
    a = 0.7 + 3.27 * i
    for y0, y1 in ((8.15, 10.0), (11.1, 13.0)):
        if y0 < 9 and 3.0 < a + 1 < 17.5: continue
        if a + 1.0 > EDGE((y0 + y1) / 2) - 1.4: continue
        t.face('paint', [(a, 0.012, y0), (a + 1.95, 0.012, y0), (a + 1.95, 0.012, y1), (a, 0.012, y1)], WRAPW, (0, 1, 0)); q.box('paint', a + 0.94, a + 1.0, 0.012, 0.022, y0, y1, dim(WRAP, 0.95), 'bnt')
        q.box('paint', a, a + 1.95, 0.012, 0.022, y0 + 1.25, y0 + 1.3, dim(WRAP, 0.95), 'bn')
P, n = wall(v=0.0)
ring(t, 4.75, 10.4, 4.1, P, n, 0xe9f1ef, 'paint', 0.02, 0.03, 0.85); words(t, 'Terminal', 11.75, 9.55, 2.05, 0xeaf2f0, P, n, wide=8.7); words(t, 'Eesti kütusepank', 13.1, 8.55, 0.62, 0xeaf2f0, P, n, font=SEMI, wide=6.0)
def round_badge(s, y, r, to=t):
    for r0, r1, c, o in ((0, r, 0xe4ecea, 0.03), (r * 0.86, r * 0.91, 0x8fbcbc, 0.042)):
        for i in range(24):
            a, b = 2 * math.pi * i / 24, 2 * math.pi * (i + 1) / 24; g = [(s + e * math.cos(x), y + e * math.sin(x), o) for e, x in ((r0, a), (r1, a), (r1, b), (r0, b))]; to.face('paint', [P(*p) for p in (g if r0 else g[1:3] + [(s, y, o)])], c, (0, 1, 0))
    words(to, '1968', s, y - 0.27, 0.72, 0x5b9da3, P, n, 0.045); words(q, 'KÄRKNA', s, y + 0.62, 0.2, 0x5b9da3, P, n, 0.045, font=SEMI)
round_badge(18.95, 9.75, 1.5)
t.box('metal', 29.9, 31.0, 0, 0.05, 6.6, 8.75, 0x55606c); t.box('glass', 30.0, 30.9, 0.05, 0.06, 7.0, 8.65, 0x4a5563, 'b'); t.box('metal', 29.6, 31.3, 0, 0.9, 8.95, 9.05, IRON, '')
# its yellow end, the mark on it, a door; its back: white, two rows of windows
for y0, y1 in zip(T0, T0[1:]):
    for a, b, _, _ in cells(-D, 0, y0, y1, 3.5): t.face('plaster', [(L, b, y0), (L, a, y0), (L, a, y1), (L, b, y1)], dim(YEL, (0.93 if y0 < 7 else 1.0) * (0.98 + 0.04 * R.random())), (1, 0, 0))
P, n = wall(u=L); ring(t, 2.7, 11.2, 2.9, P, n, DEEP, 'paint', 0.02, 0.03, 0.85); words(t, 'Terminal', 7.9, 10.6, 1.45, DEEP, P, n, wide=6.4)
t.box('metal', L, L + 0.05, -10.6, -9.6, 6.7, 8.8, 0x55606c); t.box('metal', L, L + 0.9, -10.9, -9.3, 9.0, 9.1, IRON, '')
F = t.front((L, -D), (0, -D), 13.72, YB, 0xe6e4e0, part='plaster', proud=0.0, yg=lambda s: 6.9)
for i in range(9):
    for y0, y1 in ((7.9, 9.7), (11.1, 12.9)): F.win(2.6 + 3.7 * i, 1.7, y0, y1, (2, 1), frame=0xf2f1ee, sill=0xb9b8b6)
F.done(ends='')
def coping(path, y, h=0.42, closed=True): t.mould(path, [(0.0, y - 0.26), (0.1, y - 0.24), (0.1, y + h - 0.26), (-0.28, y + h - 0.26), (-0.28, y - 0.2)], 0x4d5058, closed, 'metal')
coping([(-1.2, 0), (L, 0), (L, -D), (-1.2, -D)], 13.98); t.face('concrete', [(-1.2, 0, 14.0), (L, 0, 14.0), (L, -D, 14.0), (-1.2, -D, 14.0)], ROOF, (0, 0, 1)); t.box('metal', L - 5.5, L + 0.08, -0.35, 0.12, 14.1, 14.5, 0x4d5058)
t.box('plaster', 4.4, 31.6, -6.9, -6.5, 14.0, 14.7, 0x5a5a62)
for u, v, a, b, h in ((4.5, -5.3, 1.0, 0.5, 0.9), (6.2, -5.3, 0.9, 0.5, 0.9), (11.0, -5.0, 1.0, 0.6, 1.0), (13.6, -5.1, 1.2, 0.6, 0.9), (22.8, -5.4, 1.3, 0.6, 1.0), (25.0, -5.0, 1.3, 0.6, 1.0), (26.8, -5.0, 0.9, 0.5, 0.8), (29.4, -5.4, 1.1, 0.6, 1.0), (11.8, -9.8, 0.7, 0.7, 0.8), (14.8, -9.2, 1.4, 0.8, 1.1), (19.6, -9.6, 0.6, 0.6, 0.7), (0.4, -4.4, 0.6, 0.8, 0.8), (0.6, -2.2, 0.6, 0.6, 0.7)):
    t.box('metal', u - a / 2, u + a / 2, v - b / 2, v + b / 2, 14.05, 14.05 + h, 0xdadcdc)
for u in (11.2, 23.2, 29.0): t.tube('metal', [(u, -5.0, 14.12), (u, -0.3, 14.12)], 0.05, 0xd2d5d6, 5)

# ---------------------------------------------------------------- the wing behind, its lean-to, the link to the tower
UA, UB, VA, VB = -6.8, 0.0, -30.7, -7.5
for u, s, v1 in ((UB, 1, -D), (UA, -1, -8.0)):
    for y0, y1 in ((6.2, 10.0), (10.0, 13.55)):
        for a, b, _, _ in cells(VA, v1, y0, y1, 3.4): t.face('plaster', [(u, a, y0), (u, b, y0), (u, b, y1), (u, a, y1)], dim(WRAP, 0.97 + 0.05 * R.random()), (s, 0, 0))
    for v in [VA + 2.4 + 3.4 * i for i in range(5)]:
        for y0 in (7.9, 11.0):
            if s < 0 and y0 < 9: continue
            t.box('glass', *sorted((u, u + s * 0.03)), v - 0.8, v + 0.8, y0, y0 + 1.7, 0x4f6672, 'b'); t.box('paint', *sorted((u + s * 0.015, u + s * 0.05)), v - 0.04, v + 0.04, y0 + 0.02, y0 + 1.68, 0xe8eeed)
t.face('plaster', [(UA, VA, 6.2), (UB, VA, 6.2), (UB, VA, 13.55), (UA, VA, 13.55)], 0xdfe0dc, (0, -1, 0)); coping([(UA, VB), (UB, VB), (UB, VA), (UA, VA)], 13.8); t.face('concrete', [(UA, VA, 13.8), (UB, VA, 13.8), (UB, VB, 13.8), (UA, VB, 13.8)], ROOF, (0, 0, 1))
for u, v, a in ((-2.6, -23.0, 0.9), (-2.6, -20.0, 1.0), (-4.4, -18.8, 0.5), (-5.2, -17.3, 0.5), (-2.6, -17.0, 0.7), (-1.2, -27.6, 0.4)): t.box('metal', u - a, u + a, v - a * 0.8, v + a * 0.8, 13.8, 14.5, 0xdadcdc)
t.box('plaster', -10.6, UA, -26.0, -7.5, 6.2, 10.0, WRAP); t.box('metal', -10.75, UA, -26.15, -7.4, 10.0, 10.2, 0x4d5058, '')
for v in (-22.5, -17.5, -12.5): t.box('metal', -10.65, -10.6, v - 1.3, v + 1.3, 6.5, 9.2, 0xb9c4c4)

# ---------------------------------------------------------------- the canopy
A0, A1, B0, B1, YU, YT = -13.5, -2.4, 8.5, 23.4, 11.25, 12.42; box4 = [(A0, B1), (A1, B1), (A1, B0), (A0, B0)]
t.mould(box4, [(0.0, YU), (0.06, YU), (0.06, YU + 0.26), (0.0, YU + 0.28)], WHITE, True, 'metal'); t.mould(box4, [(0.0, YT - 0.28), (0.07, YT - 0.26), (0.07, YT), (-0.25, YT), (-0.25, YT - 0.2)], WHITE, True, 'metal')
t.face('metal', [(A0, B0, YU), (A1, B0, YU), (A1, B1, YU), (A0, B1, YU)], SOFF, (0, 0, -1)); t.face('concrete', [(A0, B0, YT - 0.15), (A1, B0, YT - 0.15), (A1, B1, YT - 0.15), (A0, B1, YT - 0.15)], ROOF, (0, 0, 1))
BAND = [(0.02, YU + 0.27), (0.15, YU + 0.33), (0.21, YU + 0.45), (0.23, YU + 0.59), (0.21, YU + 0.73), (0.15, YU + 0.84), (0.02, YT - 0.27)]; SH = [0.86, 0.93, 0.99, 1.04, 1.1, 1.13]
nor = [(0, 1), (1, 0), (0, -1), (-1, 0)]
for i in range(4):
    a, b, N = box4[i], box4[(i + 1) % 4], nor[i]; l = math.dist(a, b); w = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    at = lambda s, o: (a[0] + w[0] * s + N[0] * o, a[1] + w[1] * s + N[1] * o); gap = 1.35
    def sweep(s0, s1, m0, m1, col, out=0.0):
        for (o0, y0), (o1, y1), c in zip(BAND, BAND[1:], SH):
            Q = [(*at(s0 - m0 * o0, o0 + out), y0), (*at(s1 + m1 * o0, o0 + out), y0), (*at(s1 + m1 * o1, o1 + out), y1), (*at(s0 - m0 * o1, o1 + out), y1)]; t.face('paint', Q, dim(col, c), (N[0] * (y1 - y0), N[1] * (y1 - y0), o0 - o1))
    h = l / 2; n0 = 5
    for s0, s1, m0, m1 in ((0, h - gap, 1, 0), (h + gap, l, 0, 1)):
        for j in range(n0): e0, e1 = s0 + (s1 - s0) * j / n0, s0 + (s1 - s0) * (j + 1) / n0; sweep(e0, e1, m0 * (j == 0), m1 * (j == n0 - 1), TEAL)
    sweep(h - gap, h - gap + 0.16, 0, 0, YEL); sweep(h + gap - 0.16, h + gap, 0, 0, YEL); t.face('metal', [(*at(h - gap, 0.01), YU + 0.2), (*at(h + gap, 0.01), YU + 0.2), (*at(h + gap, 0.01), YT - 0.2), (*at(h - gap, 0.01), YT - 0.2)], WHITE, (*N, 0))
    P = lambda s, y, o=0.0: (*at(h + s, o), y); ring(t, -0.05, YU + 0.62, 1.75, P, lambda s: (*N, 0), TEAL, 'paint', 0.1, 0.36, 1.1)
for u in range(1, 6): x = A0 + (A1 - A0) * u / 6; q.box('metal', x - 0.015, x + 0.015, B0 + 0.1, B1 - 0.1, YU - 0.012, YU, 0xc4c3bf, 'tns')
for u in (-10.6, -8.0, -5.4):
    for v in (11.0, 14.2, 17.6, 20.9): t.box('lamp', u - 0.28, u + 0.28, v - 0.28, v + 0.28, YU - 0.03, YU, 0xefe6cf, 't')
POSTS = [(u, v) for u in (-11.5, -4.6) for v in (11.8, 19.9)]
for u, v in POSTS: g = G(u, v); t.lathe('metal', u, v, [(0.3, g - 0.3), (0.3, g + 0.25), (0.24, g + 0.27), (0.24, YU)], WHITE, 12, False); S.post(*W(u, v), 0.3, YU)


def pump(u, v, g, num):
    """A pump: a white cabinet with a teal foot, its screen in a dark hood, the hoses on both long sides."""
    t.box('metal', u - 0.42, u + 0.42, v - 0.75, v + 0.75, g + 0.16, g + 1.25, WHITE); t.box('metal', u - 0.36, u + 0.36, v - 0.72, v + 0.72, g + 1.25, g + 2.2, 0xe9eae8); t.box('metal', u - 0.44, u + 0.44, v - 0.78, v + 0.78, g + 2.2, g + 2.36, TEAL)
    for s in (1, -1):
        X = lambda o: u + s * o; bx = lambda to, part, o0, o1, v0, v1, y0, y1, c: to.box(part, *sorted((X(o0), X(o1))), v0, v1, y0, y1, c)
        bx(t, 'paint', 0.36, 0.39, -0.62 + v, 0.1 + v, g + 1.55, g + 2.05, 0x2f3440); bx(q, 'lamp', 0.39, 0.395, v - 0.55, v + 0.03, g + 1.68, g + 1.92, 0xb9d3c0); bx(t, 'paint', 0.42, 0.43, v - 0.7, v - 0.1, g + 0.3, g + 0.95, TEAL)
        for j, c in enumerate((0x3f9a78, 0x3b3f47, 0xd9a93e)):
            w = v + 0.2 + 0.2 * j; bx(q, 'paint', 0.36, 0.5, w - 0.05, w + 0.05, g + 1.3, g + 1.62, c); q.tube('paint', [(X(0.48), w, g + 1.32), (X(0.62), w, g + 0.85), (X(0.6), w + 0.03, g + 0.5), (X(0.46), w + 0.05, g + 0.75), (X(0.42), w + 0.05, g + 1.2)], 0.022, 0x2b2d33, 4)
        PP = lambda a, y, o=0.0: (X(0.435 + o), v - s * a, y); ring(q, s * 0.4, g + 0.62, 0.42, PP, lambda a: (s, 0, 0), WHITE, 'paint', 0.0, 0.006); words(q, str(num + (s < 0)), -s * 0.55, g + 1.32, 0.17, DARK, lambda a, y, o=0.0: (X(0.365 + o), v - s * a, y), lambda a: (s, 0, 0), 0.004)


num = 1
for u in (-11.5, -4.6):                                                         # the two islands: a kerbed slab, two pumps back to back, bins, yellow hoops at the ends
    g = min(G(u, v) for v in (11, 15, 20)); e = max(G(u, v) for v in (11, 15, 20)) + 0.14; t.box('concrete', u - 0.62, u + 0.62, 10.7, 21.0, g - 0.2, e, 0xc6c3bf); q.box('paint', u - 0.63, u + 0.63, 10.69, 21.01, e - 0.09, e - 0.03, 0xe6cf72, 'bt')
    for v in (14.3, 17.4): pump(u, v, e - 0.14, num); num += 2; S.solid(*W(u, v), 34.75, 0.45, 0.8, e + 2.2)
    for v, s in ((10.95, -1), (20.75, 1)): t.tube('metal', [(u - 0.45, v + s * 0.45, e - 0.35), (u - 0.45, v + s * 0.45, e + 0.5), (u - 0.32, v + s * 0.45, e + 0.62), (u + 0.32, v + s * 0.45, e + 0.62), (u + 0.45, v + s * 0.45, e + 0.5), (u + 0.45, v + s * 0.45, e - 0.35)], 0.055, YEL, 7); S.solid(*W(u, v + s * 0.45), 34.75, 0.5, 0.08, e + 0.6)
    t.box('metal', u - 0.28, u + 0.28, 12.55, 13.0, e, e + 1.15, 0x3b3f47); t.box('metal', u - 0.3, u + 0.3, 12.53, 13.02, e + 1.15, e + 1.4, YEL); q.box('paint', u - 0.285, u + 0.285, 12.6, 12.95, e + 0.35, e + 0.95, 0x5fa9b0, 'bt')

# ---------------------------------------------------------------- what stands before it
def flat(part, poly, col, up=0.03, st=1.6):
    """A quad painted on the ground, in small fields that follow it."""
    a, b, c, d = poly; n, m = max(1, math.ceil(math.dist(a, b) / st)), max(1, math.ceil(math.dist(a, d) / st)); mix = lambda e, g: tuple((a[i] * (1 - e) + b[i] * e) * (1 - g) + (d[i] * (1 - e) + c[i] * e) * g for i in (0, 1))
    for i in range(n):
        for j in range(m): Q = [mix(i / n, j / m), mix((i + 1) / n, j / m), mix((i + 1) / n, (j + 1) / m), mix(i / n, (j + 1) / m)]; t.face(part, [(*p, G(*p) + up) for p in Q], dim(col, 0.97 + 0.05 * R.random()) if part == 'floor' else col, (0, 0, 1))
rect = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
MINT, SKY, CHALK = 0x86bda6, 0x8fb0cf, 0xeceae6
for i in range(4):                                                               # four bays to charge a car, two for whoever needs the room, the rest in white lines
    a = -41.4 + 3.25 * i; flat('floor', rect(a, a + 3.25, 1.0, 6.0), MINT, 0.02); b = a + 1.62; flat('line', rect(b - 0.75, b + 0.75, 2.6, 3.35), CHALK, 0.045, 0.5); flat('line', [(b - 0.45, 2.15), (b + 0.45, 2.15), (b + 0.7, 2.6), (b - 0.7, 2.6)], CHALK, 0.045, 0.5)
    for e in (b - 0.5, b + 0.5): flat('line', rect(e - 0.16, e + 0.16, 3.35, 3.55), CHALK, 0.045, 0.5)
for i in range(5): a = -41.4 + 3.25 * i; flat('line', rect(a - 0.05, a + 0.05, 1.0, 6.0), CHALK, 0.032)
for i in range(2):
    a = 1.0 + 3.5 * i; flat('floor', rect(a, a + 3.5, 3.1, 8.0), SKY, 0.02); b = a + 1.75
    for u0, u1, v0, v1 in ((b - 0.12, b + 0.12, 4.3, 4.55), (b - 0.09, b + 0.09, 4.62, 5.4), (b - 0.09, b + 0.5, 5.25, 5.42), (b + 0.34, b + 0.5, 5.4, 6.1), (b - 0.6, b - 0.46, 5.0, 6.1), (b - 0.6, b + 0.2, 6.1, 6.25)): flat('line', rect(u0, u1, v0, v1), CHALK, 0.045, 0.5)
for i in range(9): a = 1.0 + (3.5 * i if i < 3 else 8.0 + 2.72 * (i - 2)); flat('line', rect(a - 0.05, a + 0.05, 3.1, 8.0), CHALK, 0.032)
for v in (9.4, 10.2, 11.0): flat('line', rect(-1.9, -1.2, v, v + 0.45), CHALK, 0.032)
S.ground('tarmac', *[W(*p) for p in [(-46, 6.0), (-46, 27.4), (8.5, 27.6), (13.5, 26.2), (17, 24.0), (24, 18), (27, 16.7), (35, 16.7), (38.5, 18.2), (40.6, 21.5), (41.2, 25), (46, 27), (46, 1), (41.6, 1.0), (30, -3), (-1, -3), (-16, 0)]])
S.ground('tarmac', *[W(*p) for p in [(-25.2, -33.5), (30, -33.5), (35.5, -18.5), (40.5, -9.5), (L + 0.5, -9.5), (30, -3), (-16, -3), (-25.0, -8.2)]])
S.ground('pavers', *[W(*p) for p in [(-43.5, -3.4), (-25.0, -3.4), (-24.6, -8.0), (-15.0, -8.0), (-12, -1), (-2, 0.9), (30.0, 1.1), (30.0, 3.0), (-1.5, 3.0), (-1.5, 6.6), (-15.2, 5.9), (-28.4, 5.9), (-28.4, 1.0), (-43.5, 1.0)]])
isl = [(29.6, 1.2), (41.0, 1.2), (41.3, 3.0), (41.0, 5.6), (39.6, 7.6), (37.5, 8.4), (32.0, 8.4), (30.4, 7.8), (29.4, 6.4), (29.2, 3.0)]; S.ground('pavers', *[W(*p) for p in isl]); S.ground('pavers', *[W(*p) for p in rect(-13.9, -2.1, 8.2, 23.7)])
S.ground('grass', *[W(*p) for p in rect(1.0, 29.6, 0.0, 1.0)]); S.ground('grass', *[W(*p) for p in [(L + 0.8, -15), (41, -7), (42.2, 0.9), (31.5, 0.9), (31.5, 0.1), (L + 0.8, 0.1)]])


def tree(u, v, h, r, seed, cols=(0x5f8a5c, 0x6d9a63, 0x527c55, 0x7aa56c)):
    """A slim evergreen: three rough bodies one over another, its sprays round them near the car."""
    g = G(u, v); p = t.P(u, v); k.lathe('wood', *p, [(0.06, g - 0.1), (0.05, g + 0.4)], 0x7a6a58, 5, False)
    for j, (y, a, b) in enumerate(((0.3, 1.0, 0.30), (0.56, 0.82, 0.30), (0.8, 0.5, 0.24))): c = (*p, g + 0.12 + h * y); s = (r * a, r * a, h * b); squarekit.clump(k, c, tuple(0.92 * e for e in s), [dim(o, 0.86) for o in cols], seed + j, 9, 6, rough=0.4); meetkit.sprigs(f, c, s, 120, cols, 0.17, seed + 7 * j, hollow=0.8, wide=0.4)
def bush(u, v, h, r, seed, cols=squarekit.LEAVES):
    g = G(u, v); c = (*t.P(u, v), g + h * 0.42); squarekit.clump(k, c, (r * 0.86, r * 0.86, h * 0.52), [dim(o, 0.84) for o in cols], seed, 7, 4, rough=0.6); meetkit.sprigs(f, c, (r, r, h * 0.62), 46, cols, 0.22, seed + 3, hollow=0.7, wide=0.5)
JUN = (0x6f9a62, 0x5d8a5c, 0x83ab6c, 0x527c58)
for i, (u, h) in enumerate(((6.0, 4.6), (8.2, 5.2), (10.3, 4.7))): tree(u, 0.75, h, 0.72, 11 + 5 * i)
for i in range(9): tree(33.2 + 0.98 * i, -0.1 + 0.25 * (i % 2), 2.9 + 0.5 * R.random(), 0.6, 60 + 5 * i)
for i, u in enumerate((3.4, 12.4, 13.8, 16.0, 18.4, 19.6, 21.6, 23.0, 25.0, 26.6, 28.4)): bush(u + 0.3 * R.random(), 0.75, 0.9 + 0.7 * R.random(), 0.75 + 0.25 * R.random(), 200 + i, JUN if i % 3 else squarekit.LEAVES)
for a, b, v, h in ((-40.6, -37.2, 0.1, 0.7), (-37.0, -33.2, 0.1, 0.7), (-24.6, -17.4, 5.1, 0.75)):
    m = round((b - a) / 0.62)
    for i in range(m + 1): bush(a + (b - a) * i / m, v, h, 0.45, 300 + i + round(-a), JUN)
def rock(u, v, r, seed):
    z = random.Random(seed); c = z.choice((0x9a918c, 0x8d8683, 0xa79a90)); squarekit.clump(k, (*t.P(u, v), G(u, v) + 0.32 * r), (r * (0.85 + 0.3 * z.random()), r * (0.8 + 0.3 * z.random()), r * (0.62 + 0.25 * z.random())), [c, dim(c, 0.86), dim(c, 1.1)], seed, 8, 6, part='stone', rough=0.34)
for i, (u, v, r) in enumerate(((-18.6, 29.8, 0.85), (-37.0, -15.8, 0.75), (-43.8, -9.1, 0.8), (-42.0, -9.0, 0.45), (-38.2, -10.0, 0.7), (-32.8, -10.5, 0.6), (-35.2, -6.1, 0.8), (-45.2, -2.8, 0.7), (4.6, 0.6, 0.35), (15.0, 0.7, 0.3), (20.6, 0.6, 0.4))):
    rock(u, v, r, i + 1); r > 0.55 and S.post(*W(u, v), r * 0.85, G(u, v) + r)


def fence(a, b, h=2.2, solid=True):
    """Dark boards with a gap between, on posts."""
    l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); m = max(1, round(l / 2.2)); X = lambda s: (a[0] + d[0] * s, a[1] + d[1] * s)
    for i in range(m + 1): p = X(l * i / m); g = G(*p); t.bar('wood', (*p, g - 0.2), (*p, g + h), 0.1, 0.1, 0x4a3d3a, 'a')
    for i in range(m):
        p, r = X(l * i / m), X(l * (i + 1) / m)
        for j in range(11): y = 0.12 + 0.19 * j; t.bar('wood', (*p, G(*p) + y + 0.07), (*r, G(*r) + y + 0.07), 0.035, 0.145, dim(0x6b5550, 0.94 + 0.1 * R.random()), '')
    if solid: S.wall(W(*a), W(*b), top=max(G(*a), G(*b)) + h, both=True)
fence((-24.8, -8.1), (-15.2, -8.1)); fence((-34.6, -14.4), (-25.5, -14.4))
def table(u, v, sun=True, seed=0):
    g = G(u, v); T = t.turn((u, v), 12 * seed)
    for a, b in ((-1.7, -1.1), (1.6, -1.2), (-1.5, 1.2), (1.7, 1.2)):
        T.lathe('metal', a, b, [(0.24, g), (0.05, g + 0.05), (0.04, g + 0.7), (0.42, g + 0.71), (0.42, g + 0.75), (0, g + 0.76)], 0x54565d, 10, False)
        for i in range(4):
            c = math.pi / 2 * i + 0.4; x, y = a + 0.72 * math.cos(c), b + 0.72 * math.sin(c); Q = T.turn((x, y), math.degrees(c)); z = Q.small()
            z.box('metal', -0.2, 0.2, -0.2, 0.2, g + 0.43, g + 0.46, 0x45474e, ''); z.box('metal', 0.18, 0.21, -0.2, 0.2, g + 0.5, g + 0.86, 0x4d4f57, '')
            for e, h in ((-0.18, 0.43), (0.18, 0.5)): [z.box('metal', e - 0.012, e + 0.012, w - 0.012, w + 0.012, g, g + h, 0x3f4148, 'bt') for w in (-0.18, 0.18)]
    # (the sunshade closed: a teal cloth in folds round its pole)
    T.box('metal', -0.45, 0.45, -0.07, 0.07, g, g + 0.08, WHITE); T.box('metal', -0.07, 0.07, -0.45, 0.45, g, g + 0.08, WHITE); T.lathe('metal', 0, 0, [(0.035, g), (0.035, g + 3.1), (0, g + 3.14)], WHITE, 6, False)
    n = 12; L_ = [(1.05, 0.13), (1.25, 0.24), (1.9, 0.19), (2.0, 0.13), (2.1, 0.2), (2.75, 0.14), (3.05, 0.04)]
    for (y0, r0), (y1, r1) in zip(L_, L_[1:]):
        for i in range(n): p = lambda j, r: (r * (1.12 if j % 2 else 0.78) * math.cos(2 * math.pi * j / n), r * (1.12 if j % 2 else 0.78) * math.sin(2 * math.pi * j / n)); c = 2 * math.pi * (i + 0.5) / n; T.face('paint', [(*p(i, r0), g + y0), (*p(i + 1, r0), g + y0), (*p(i + 1, r1), g + y1), (*p(i, r1), g + y1)], dim(0x57b0c0, 1.06 if i % 2 else 0.86), (math.cos(c), math.sin(c), 0.1))
    S.post(*W(u, v), 0.25, g + 3)
table(-20.6, -4.3, seed=1); table(-20.3, 0.4, seed=2)
def sheet_board(u, v, deg, w, h, col, head=None, low=0.25):
    T = t.turn((u, v), deg); g = G(u, v); T.box('paint', -w / 2, w / 2, -0.05, 0.05, g + low, g + low + h, col, ''); [T.box('metal', s * w * 0.42 - 0.03, s * w * 0.42 + 0.03, -0.04, 0.04, g - 0.1, g + low, IRON, 'bt') for s in (-1, 1)]
    if head: T.box('paint', -w / 2 - 0.01, w / 2 + 0.01, -0.06, 0.06, g + low + h * 0.76, g + low + h + 0.01, head, '')
    return T, g + low
for i, (deg, c) in enumerate(((102, 0x3a4650), (92, 0x3f8791), (86, 0x3a4650))):   # (adverts at the tower's foot)
    a = math.radians(deg); T, y = sheet_board(CU + 8.0 * math.cos(a), CV + 8.0 * math.sin(a), deg - 90, 0.95, 1.7, c, YEL if i != 1 else None, 0.12); z = T.small()
    for e, w_, col in ((0.95, 0.55, 0xe7b27a), (0.55, 0.4, 0xc98a5a), (0.3, 0.6, 0xe9e4da)): z.box('paint', -w_ / 2, w_ / 2, 0.05, 0.062, y + e - 0.14, y + e + 0.1, col)
t.box('metal', -27.9, -27.2, 3.4, 5.6, 6.1, 8.0, WHITE); [S.solid(*W(-27.55, 4.5), 34.75, 0.4, 1.1, 8.0)]
for i in (0, 2): u = -38.15 + 3.25 * i * 1.0; g = G(u, 0.65); t.box('metal', u - 0.35, u + 0.35, 0.35, 0.85, g, g + 1.95, WHITE); t.box('paint', u - 0.25, u + 0.25, 0.85, 0.86, g + 1.1, g + 1.65, 0x2f3440, 'b'); t.box('metal', u - 0.36, u + 0.36, 0.34, 0.86, g + 1.75, g + 1.96, 0x8cc5a6); S.solid(*W(u, 0.6), 34.75, 0.4, 0.3, g + 1.9)
u, v = -16.2, -1.0; g = G(u, v); t.lathe('metal', u, v, [(0.2, g), (0.2, g + 1.0), (0.21, g + 1.0), (0.21, g + 1.12), (0, g + 1.14)], 0x4b86b8, 10, False)

# the flags, white and teal in turn, in the evening's wind
def flag(u, v, y0, h, col, col2):
    t.lathe('metal', u, v, [(0.09, y0 - 0.2), (0.07, y0 + 3), (0.04, y0 + h), (0.07, y0 + h + 0.02), (0, y0 + h + 0.12)], WHITE, 7, False); n = 7; w, l = 1.05, 2.3; top = y0 + h - 0.15
    p = lambda i, y: (u + 0.05 + w * (i / n) * 0.9, v + 0.22 * math.sin(i * 1.15 + y * 0.9) * i / n, y - 0.42 * (i / n) ** 1.4)
    for i in range(n):
        for j in range(4): y1 = top - l * j / 4; y2 = top - l * (j + 1) / 4; t.face('sheet', [p(i, y2), p(i + 1, y2), p(i + 1, y1), p(i, y1)], col if j < 3 else col2, (0, 1, 0))
    F2 = lambda s, y, o=0.0: (lambda e: (e[0], e[1] + o, e[2]))(p((s + 0.5) * n / w, y)); [ring(t, 0.0, top - 0.95, 0.85, lambda s, y, o=0.0, sg=sg: F2(s * 1.0, y, sg * 0.03), lambda s, sg=sg: (0, sg, 0), DEEP if col == WHITE else WHITE, 'paint') for sg in (1, -1)]; S.post(*W(u, v), 0.12, y0 + h)
for u, v, c, c2 in ((17.4, 24.6, WHITE, TEAL), (19.3, 23.0, TEAL, WHITE), (21.1, 21.2, WHITE, TEAL)): flag(u, v, G(u, v), 9.0, c, c2)

# the price sign: a yellow head, a teal body, both sides alike
U0, V0 = 32.3, 22.6; T = t.turn((U0, V0), 78.0); g = G(U0, V0); H = 8.3
T.box('metal', -1.12, 1.12, -0.24, 0.24, g - 0.2, g + 0.55, YEL); T.box('paint', -1.12, 1.12, -0.24, 0.24, g + 0.55, g + H - 2.4, DEEP); T.box('paint', -1.16, 1.16, -0.28, 0.28, g + H - 2.4, g + H, YEL); S.solid(*W(U0, V0), 34.75 + 78, 1.15, 0.28, g + H)
for s in (1, -1):
    P = lambda a, y, o=0.0: (a * s, s * (0.245 + o), y); P2 = lambda a, y, o=0.0: (a * s, s * (0.285 + o), y); n = lambda a: (0, s, 0); y = g + H
    ring(T, 0.0, y - 0.95, 1.35, P2, n, DEEP, 'paint', 0.0, 0.05); words(T, 'Terminal', 0, y - 2.12, 0.36, DEEP, P2, n, 0.012, wide=1.9)
    for i, (a, b) in enumerate((('95', '1.699'), ('98', '1.699'), ('D', '1.604'))):
        z = y - 3.2 - 0.72 * i; T.box('paint', *sorted((-0.12 * s, 0.98 * s)), *sorted((s * 0.24, s * 0.262)), z - 0.1, z + 0.46, 0x24343a); words(T, a, -0.62, z, 0.3, WHITE, P, n, 0.012); words(T, b, 0.43, z + 0.01, 0.34, 0x9ff0a2, P, n, 0.022, part='lamp', wide=0.98)
    words(T, 'COFFEE', 0, y - 5.45, 0.24, WHITE, P, n, 0.012); words(T, 'TERMINAL', 0, y - 5.8, 0.24, WHITE, P, n, 0.012); words(T, 'Kärkna', 0, y - 6.75, 0.32, WHITE, P, n, 0.012, font=SEMI)
    T.box('paint', -0.9, 0.9, *sorted((s * 0.24, s * 0.25)), y - 5.02, y - 4.98, 0xbfdedd); T.box('paint', -0.9, 0.9, *sorted((s * 0.24, s * 0.25)), y - 6.12, y - 6.08, 0xbfdedd)
# a banner on the grass beside it, the post box by the way in
T, y = sheet_board(35.6, 20.0, 60, 2.4, 1.5, 0x8cc6d4, None, 0.35); [words(T, 'KOHVIK', 0, y + 0.55, 0.42, WHITE, lambda a, b, o=0.0, s=s: (a * s, s * (0.05 + o), b), lambda a, s=s: (0, s, 0), 0.012) for s in (1, -1)]
u, v = -25.2, 27.6; g = G(u, v); t.box('concrete', u - 0.3, u + 0.3, v - 0.3, v + 0.3, g - 0.1, g + 0.12, 0xb9b5b0); t.box('metal', u - 0.12, u + 0.12, v - 0.08, v + 0.08, g, g + 1.0, 0xa7a9ac); t.box('paint', u - 0.36, u + 0.36, v - 0.24, v + 0.24, g + 1.0, g + 1.5, 0xe39a88); t.box('paint', u - 0.39, u + 0.39, v - 0.27, v + 0.27, g + 1.5, g + 1.56, 0xc97f70, ''); q.box('paint', u - 0.2, u + 0.2, v + 0.24, v + 0.25, g + 1.15, g + 1.32, WHITE); S.post(*W(u, v), 0.3, g + 1.5)
def lamp(u, v, deg, h=9.0):
    g = G(u, v); T = t.turn((u, v), deg); T.lathe('metal', 0, 0, [(0.12, g - 0.2), (0.1, g + 1), (0.06, g + h)], 0xa7aaad, 8, False); T.bar('metal', (0, 0, g + h - 0.05), (0, 0.9, g + h + 0.12), 0.07, 0.07, 0xa7aaad); T.box('metal', -0.17, 0.17, 0.6, 1.35, g + h + 0.06, g + h + 0.2, 0x6f7378, ''); T.box('lamp', -0.12, 0.12, 0.7, 1.28, g + h + 0.045, g + h + 0.06, 0xf6e6c0, 't'); S.post(*W(u, v), 0.14, g + h)
lamp(14.0, 27.0, 180); lamp(-36.2, 26.6, 180); lamp(33.6, 11.6 - 2.8, 0)
# the playground on the lawn: a tower with a yellow slide
u, v = -30.4, -9.6; g = G(u, v)
for a in (-0.7, 0.7):
    for b in (-0.7, 0.7): t.box('wood', u + a - 0.06, u + a + 0.06, v + b - 0.06, v + b + 0.06, g - 0.1, g + 2.6, 0xc19a72)
t.box('wood', u - 0.8, u + 0.8, v - 0.8, v + 0.8, g + 1.2, g + 1.3, 0xb08a64, ''); t.bar('paint', (u + 0.8, v, g + 1.3), (u + 3.0, v, g + 0.25), 0.55, 0.06, YEL); [t.bar('paint', (u + 0.8, v + s * 0.28, g + 1.45), (u + 3.0, v + s * 0.28, g + 0.4), 0.05, 0.22, YEL) for s in (-1, 1)]
for s in (-1, 1): t.face('sheet', [(u, v - 1, g + 3.3), (u, v + 1, g + 3.3), (u + s * 1.0, v + 1, g + 2.5), (u + s * 1.0, v - 1, g + 2.5)], 0x5fb0b6, (s, 0, 1))
S.solid(*W(u, v), 34.75, 0.85, 0.85, g + 2.6)

# ---------------------------------------------------------------- what the map had there, what a car meets
S.house(662, -2989, -5953, hide=True); S.house(1207, -3023, -5949, hide=True); S.houses[-1]['carport'] = 1
S.free(*W(18, -6.8), 34.75, 19.5, 8.2); S.free(*W(-8, 16), 34.75, 8, 9.5)
S.drop(662, -3010, -5971, -2967, -5934); S.drop(1207, -3034, -5960, -3012, -5937)
S.bare(-2995, -5950, -2980, -5937); S.clear(*[W(*p) for p in rect(-12, 38, -32, 3)]); S.clear(*[W(*p) for p in rect(-34, 1, -12, 26)]); S.clear(*[W(*p) for p in rect(-44, 30, 1, 12)])
S.wall(*[(lambda a: W(CU + RT * math.cos(a), CV + RT * math.sin(a)))(-2 * math.pi * i / 20) for i in range(21)], top=TOP); S.wall(*[(lambda a: W(PU + PR * math.cos(a), PV + PR * math.sin(a)))(math.radians(165 - 24 * i)) for i in range(11)], top=10.6)
S.wall(W(-1.2, 0), W(L, 0), W(L, -D), W(UB, -D), W(UB, VA), W(-10.6, VA), W(-10.6, -8.5), top=14.0)
S.slab([W(-1.2, 0), W(L, 0), W(L, -D), W(-1.2, -D)], 14.0); S.slab([W(UA, VB), W(UB, VB), W(UB, VA), W(UA, VA)], 13.8); S.slab([W(A0, B1), W(A1, B1), W(A1, B0), W(A0, B0)], YT - 0.15); S.slab([W(CU + 7.2 * math.cos(math.pi * i / 8), CV + 7.2 * math.sin(math.pi * i / 8)) for i in range(16)], TOP - 0.25)

k.shade(1.4, 18, 0.62, others=[f]); f.shade(0.6, 9, 0.55, others=[k])
S.save(dict(main=k, fine=f))
