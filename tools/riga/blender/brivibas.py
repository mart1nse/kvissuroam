"""The Freedom Monument (Brivibas piemineklis, Ernests Stalbe and Karlis Zale, 1935): 42 m, red granite below, travertine and grey granite over it, the copper Liberty
lifting three gilded stars. Its measures and the mass of its sculptures are the city's own 3D model's (GEO RIGA LOD2, CC BY 4.0; brivibas.npz: its triangles in the
frame below); statue.py rounds that mass and the heads, arms, helmets and folds are put on it here, after street photographs looked at beside it.

The frame t: u to the south-east, v to the south-west (the inscription's side), its middle under the shaft. The round terrace has its own middle K, 9.3 m behind."""
import math

import numpy as np

from riga import *
import os
import parts
from statue import Field, joined

C = (890.278, 11.331); G = 5.25; S = Site('brivibas', C, G); k = Kit(S.y0, fine={'ashlar': 2.0}); f = Kit(S.y0, fine={'ashlar': 2.0}); t = S.turn(k, C, 40.2, f); q = t.small()
RED, TRAV, GREY, COP, GILD = 0xdcbfb2, 0xfcf1da, 0xdcd8ce, 0x8accb6, 0xffd84e; K = (0.0, -9.3); TER, PLAT = 5.6, 7.02
T = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'brivibas.npz'))['t'] / 200.0
W = lambda u, v: (C[0] + t.P(u, v)[0] - t.o[0], C[1] + t.P(u, v)[1] - t.o[1])                       # (a point of the frame on the map)
at = lambda r, a: (K[0] + r * math.sin(math.radians(a)), K[1] - r * math.cos(math.radians(a)))        # (round K: degrees from the stairs' side, the north-east, towards u)


def ring(part, r0, r1, a0, a1, y0, y1, col, n, tone=0.0, k_=t):
    """A flat or sloping strip round K between two radii, a slab a piece."""
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; m = math.radians((a + b) / 2); d = r1 - r0; c = dim(col, 1 + tone * (((i * 7 + int(r0 * 10) * 5) % 9) / 4 - 1))
        k_.face(part, [(*at(r0, a), y0), (*at(r0, b), y0), (*at(r1, b), y1), (*at(r1, a), y1)], c, (math.sin(m) * (y0 - y1), -math.cos(m) * (y0 - y1), abs(d)))


def round_way(q_, out):
    """Straight away from K at a corner of the kit (x, y, z), so a drum is lit as one round wall."""
    c = t.P(*K); x, z = q_[0] - c[0], q_[2] - c[1]; l = math.hypot(x, z) * out; return (x / l, 0.0, z / l)


def drum(part, r, a0, a1, y0, y1, col, n, out=1, k_=t):
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; m = math.radians((a + b) / 2)
        L_ = len(k_.k.f); k_.face(part, [(*at(r, a), y0), (*at(r, b), y0), (*at(r, b), y1), (*at(r, a), y1)], col, (math.sin(m) * out, -math.cos(m) * out, 0))
        for g in k_.k.f[L_:]: g.smooth = [round_way(q_, out) for q_ in g.p]


def laid(P, rows, wide, col, out, tone=0.03, part='stone', joint=0.0, k_=t):
    """A wall in courses: P its four corners (foot, foot, top, top); blocks some `wide` metres long, each a shade of its own; joint: how wide a dark line shows between them near by."""
    a, b, c, d = (np.array(p, float) for p in P); at_ = lambda x, y: (a + (b - a) * x) * (1 - y) + (d + (c - d) * x) * y; L = np.linalg.norm(b - a); n = max(1, round(L / wide)); o = np.array(out, float); o /= np.linalg.norm(o)
    for j in range(rows):
        y0, y1 = j / rows, (j + 1) / rows; X = [0.0, *[(i + (0.5 if j % 2 else 0)) / n for i in range(0 if j % 2 else 1, n)], 1.0]
        for i, (x0, x1) in enumerate(zip(X, X[1:])):
            q_ = dim(col, 1 + tone * (((i * 7 + j * 5 + int(L * 10)) % 9) / 4 - 1)); k_.face(part, [tuple(at_(x0, y0)), tuple(at_(x1, y0)), tuple(at_(x1, y1)), tuple(at_(x0, y1))], q_, out)
            if joint and i: e = joint / 2 / L; q.face('paint', [tuple(at_(x, y) + o * 0.008) for x, y in ((x0 - e, y0), (x0 + e, y0), (x0 + e, y1), (x0 - e, y1))], dim(col, 0.66), out)
        if joint and j: e = joint / 2 / np.linalg.norm(d - a); q.face('paint', [tuple(at_(x, y) + o * 0.008) for x, y in ((0, y0 - e), (1, y0 - e), (1, y0 + e), (0, y0 + e))], dim(col, 0.66), out)


# ---- the ground: a pale border, two low steps, the terrace of red granite slabs; before the block it runs out to a square step
def terrace(r, u1, v1, y0, y1, col, top):
    """The step's edge: round K and round the square before the monument, and its top as far in as `top`."""
    c = 180 - math.degrees(math.asin(u1 / r)); n = 64; vj = at(r, c)[1]; drum('stone', r, -c, c, y0, y1, dim(col, 0.9), n)
    path = [(u1, vj), (u1, v1), (-u1, v1), (-u1, vj)]
    for a, b, o in ((path[0], path[1], (1, 0, 0)), (path[1], path[2], (0, 1, 0)), (path[2], path[3], (-1, 0, 0))):
        t.face('stone', [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], dim(col, 0.9), o)
    return c


c0 = terrace(14.35, 7.95, 10.95, G - 0.5, G + 0.03, 0xcfc6bb, 0); c1 = terrace(13.85, 7.55, 10.55, G - 0.2, 5.42, RED, 0); c2 = terrace(13.45, 7.2, 10.2, 5.3, TER, RED, 0)
ring('stone', 13.85, 14.35, -c0, c0, G + 0.03, G + 0.03, 0xd8cfc4, 64); ring('stone', 13.45, 13.85, -c1 - 1.5, c1 + 1.5, 5.42, 5.42, dim(RED, 1.08), 64, 0.03)
for s in (-1, 1):
    t.face('stone', [(s * 7.55, 3.0, G + 0.03), (s * 7.95, 3.0, G + 0.03), (s * 7.95, 10.95, G + 0.03), (s * 7.55, 10.55, G + 0.03)], 0xd8cfc4, (0, 0, 1)); t.face('stone', [(s * 7.2, 2.4, 5.42), (s * 7.55, 2.4, 5.42), (s * 7.55, 10.55, 5.42), (s * 7.2, 10.2, 5.42)], dim(RED, 1.08), (0, 0, 1))
t.face('stone', [(-7.55, 10.55, G + 0.03), (7.55, 10.55, G + 0.03), (7.95, 10.95, G + 0.03), (-7.95, 10.95, G + 0.03)], 0xd8cfc4, (0, 0, 1)); t.face('stone', [(-7.2, 10.2, 5.42), (7.2, 10.2, 5.42), (7.55, 10.55, 5.42), (-7.55, 10.55, 5.42)], dim(RED, 1.08), (0, 0, 1))
PAVE = dim(RED, 1.12)
ring('stone', 12.25, 13.45, -c2, c2, TER, TER, PAVE, 56, 0.035); ring('stone', 11.0, 12.25, -c2 - 4, c2 + 4, TER, TER, PAVE, 48, 0.035)
for i in range(8):                                                            # (the square before the inscription, slabs of 1.8 by 1.3 m)
    for j in range(4):
        u0, u1 = -7.2 + 1.8 * i, -5.4 + 1.8 * i; v0, v1 = 5.0 + 1.3 * j, 6.3 + 1.3 * j; t.face('stone', [(u0, v0, TER), (u1, v0, TER), (u1, v1, TER), (u0, v1, TER)], dim(PAVE, 1 + 0.035 * (((i * 7 + j * 5) % 9) / 4 - 1)), (0, 0, 1))
for s in (-1, 1):
    for j in range(3): v0, v1 = 0.2 + 1.6 * j, 1.8 + 1.6 * j; t.face('stone', [(s * 4.6, v0, TER), (s * 7.2, v0, TER), (s * 7.2, v1, TER), (s * 4.6, v1, TER)], dim(PAVE, 0.98 + 0.03 * (j % 2)), (0, 0, 1))
for s in (-1, 1): t.box('metal', s * 3.1 - 0.5, s * 3.1 + 0.5, 7.75, 8.45, TER, TER + 0.03, 0x8d7a5e, 'b'); q.box('metal', s * 3.1 - 0.44, s * 3.1 + 0.44, 7.81, 8.39, TER + 0.03, TER + 0.045, 0xa8946f, 'b')      # (two bronze plates in the pavement)
# the flights: between the great walls to the north-east, and at both sides past their other ends; the platform's slabs in rings
N = 8; R0, R1 = 8.75, 11.05; H = (PLAT - TER) / N
for a0, a1, n in ((-29.5, 29.5, 10), (119, 158, 6), (-158, -119, 6)):
    for i in range(N):
        r0, r1 = R0 + (R1 - R0) * i / N, R0 + (R1 - R0) * (i + 1) / N; y = PLAT - H * i; m = len(k.f); ring('stone', r0, r1 + 0.03, a0, a1, y, y, dim(RED, 1.1), n, 0.03); drum('stone', r1, a0, a1, y - H, y, dim(RED, 0.92), n)
        for g in k.f[m:]: g.lift = 0.2
for r0, r1, n in ((0.0, 1.2, 8), (1.2, 2.7, 14), (2.7, 4.2, 20), (4.2, 5.7, 26), (5.7, 7.2, 32), (7.2, 8.78, 38)): ring('stone', r0, r1, 0, 360, PLAT, PLAT, PAVE, n, 0.035)
for r in (1.2, 2.7, 4.2, 5.7, 7.2):                                                                     # (their joints)
    ring('line', r - 0.012, r + 0.012, 0, 360, PLAT + 0.01, PLAT + 0.01, dim(RED, 0.62), 40, 0, q)
ring('line', 12.24, 12.265, -c2, c2, TER + 0.01, TER + 0.01, dim(RED, 0.62), 56, 0, q)
for r0, r1, n, a0, a1, y in ((11.05, 12.25, 48, -c2 - 4, c2 + 4, TER), (12.25, 13.45, 56, -c2, c2, TER), (2.7, 4.2, 20, 0, 360, PLAT), (4.2, 5.7, 26, 0, 360, PLAT), (5.7, 7.2, 32, 0, 360, PLAT), (7.2, 8.7, 38, 0, 360, PLAT)):
    for i in range(n): a = a0 + (a1 - a0) * i / n; w = math.degrees(0.012 / r1); q.face('line', [(*at(r0, a - w), y + 0.01), (*at(r0, a + w), y + 0.01), (*at(r1, a + w), y + 0.01), (*at(r1, a - w), y + 0.01)], dim(RED, 0.62), (0, 0, 1))

# ---- the two great walls round the platform: courses of red granite, a broad flat top, a roll along its inner edge, and a carved panel of travertine by the stairs
WT = 7.62
for s in (-1, 1):
    A = lambda a: s * a; a0, a1, ap = 29.5, 119.5, 54.0; n = 26; ends = lambda r: (A(a0), A(a1))
    for i in range(12):
        a, b = A(ap + (a1 - ap) * i / 12), A(ap + (a1 - ap) * (i + 1) / 12); m = math.radians((a + b) / 2); laid([(*at(11.05, a), TER), (*at(11.05, b), TER), (*at(11.05, b), WT - 0.3), (*at(11.05, a), WT - 0.3)], 3, 1.1, RED, (math.sin(m), -math.cos(m), 0), 0.035, joint=0.014)
    ring('stone', 11.05, 11.09, A(a0), A(a1), WT - 0.3, WT - 0.3, RED, n); drum('stone', 11.09, A(a0), A(a1), WT - 0.3, WT, dim(RED, 1.05), n)
    ring('stone', 8.95, 11.09, A(a0), A(a1), WT, WT, dim(RED, 1.1), n, 0.02)
    P = [(8.95, WT), (8.93, WT + 0.16), (8.82, WT + 0.29), (8.62, WT + 0.35), (8.42, WT + 0.29), (8.31, WT + 0.16), (8.29, WT - 0.02), (8.29, PLAT)]
    for i in range(n):
        a, b = A(a0 + (a1 - a0) * i / n), A(a0 + (a1 - a0) * (i + 1) / n)
        for (r0, y0), (r1, y1) in zip(P, P[1:]):
            nr = lambda e, r, y: (math.sin(math.radians(e)) * (r - 8.62), -math.cos(math.radians(e)) * (r - 8.62), max(0.0, y - WT)) if y >= WT else (-math.sin(math.radians(e)) * 0.33, math.cos(math.radians(e)) * 0.33, 0)
            p = [(a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1)]; k._smooth('stone', [(*t.P(*at(r, e)), y) for e, r, y in p], [t.D(nr(e, r, y)) for e, r, y in p], [parts.soft(dim(RED, 1.03))] * 4)
    for a, e in ((a0, -1), (a1, 1)):                                                          # (its two ends)
        d = math.radians(A(a)); out = (math.cos(d) * s * e, math.sin(d) * s * e, 0); L = [(*at(r, A(a)), y) for r, y in [(8.29, TER - 0.05), *reversed(P[:-1]), (11.09, WT), (11.05, WT - 0.3), (11.05, TER - 0.05)]]
        for i in range(1, len(L) - 1): t.face('stone', [L[0], L[i], L[i + 1]], dim(RED, 0.98), out)
    S.wall(*[W(*at(9.7, A(a0 + 1 + (a1 - a0 - 2) * i / 8))) for i in range(9)], top=WT, half=1.35, both=True)

# the panels: people walking, soldiers riding; low relief in travertine, 4.7 m long, bent round the wall
def panel(s):
    L, D = 4.72, 0.1; F = Field((-0.05, -0.05, TER - 0.02), (L + 0.05, 0.3, WT - 0.28), 0.03); P = F.P; F.F[:] = P[..., 1] - 0.02; y0 = TER + 0.12; rnd = np.random.RandomState(5 + s)
    for i in range(17):
        x = 0.25 + i * (L - 0.5) / 16 + rnd.uniform(-0.05, 0.05); back = i % 2; h = rnd.uniform(1.42, 1.54) if i % 6 != 3 else 1.1; g = 1 if i % 4 < 2 else -1; w = dict(cap='helmet') if s > 0 and i % 5 < 3 else dict(cap='hood') if i % 9 == 4 else dict(hair=i % 3 == 0, beard=i % 7 == 2)
        F.person((x, 0.0 if back else 0.035), y0 - 0.02, h, 90 - s * rnd.uniform(50, 78), (((0.15, 0.08, 0.64), (0.08, 0.19, rnd.uniform(0.5, 0.68))), ((0.15, 0.08, 0.64), (0.08, 0.19, rnd.uniform(0.48, 0.66)))), robe=0.12 if i % 3 else 0.0, feet=((0.05, 0.12 * g), (0.05, -0.12 * g)), knees=((0.02, 0.0), (0.02, 0.0)), lean=0.05, broad=1.25, **w)
        if i % 4 == 0: F.limb([(x + 0.2 * s, 0.1, y0 + 0.5), (x - 0.12 * s, 0.1, y0 + 1.62)], 0.018, 0.0)
    F.F = np.maximum(F.F, P[..., 1] - 0.02 - D)
    F.F = np.minimum(F.F, np.maximum(P[..., 1] - 0.15, np.minimum(P[..., 2] - TER - 0.1, 9)) + 0.0)
    e0 = 29.7; bend = lambda V: np.c_[K[0] + (11.0 + V[:, 1]) * np.sin(s * (np.radians(e0) + V[:, 0] / 11.05)), K[1] - (11.0 + V[:, 1]) * np.cos(np.radians(e0) + V[:, 0] / 11.05), V[:, 2]]
    print('panel', F.cast(t, 'plaster', TRAV, 3000, 1, 0.5, lambda M, n: np.ones(len(M), bool), bend))


for s in (-1, 1):
    panel(s); a1 = s * (29.7 + math.degrees(4.72 / 11.05)); drum('plaster', 11.05, a1, s * 54.2, TER - 0.1, WT - 0.3, TRAV, 1)

# ---- the block: red granite, two courses of it over each other, the door in its back
def skirt(part, u1, v0, v1, y0, y1, col, top=None):
    for a, b, o in (((-u1, v1), (u1, v1), (0, 1, 0)), ((u1, v1), (u1, v0), (1, 0, 0)), ((u1, v0), (-u1, v0), (0, -1, 0)), ((-u1, v0), (-u1, v1), (-1, 0, 0))):
        laid([(*a, y0), (*b, y0), (*b, y1), (*a, y1)], 3 if y1 - y0 > 2 else 1, 1.55, col, o, 0.035, joint=0.014)
    if top: (U, V0, V1) = top; q0, q1 = [(-u1, v0), (u1, v0), (u1, v1), (-u1, v1)], [(-U, V0), (U, V0), (U, V1), (-U, V1)]; [t.face(part if part == 'stone' else 'stone', [(*q0[i], y1), (*q0[(i + 1) % 4], y1), (*q1[(i + 1) % 4], y1), (*q1[i], y1)], dim(col, 1.08), (0, 0, 1)) for i in range(4)]


skirt('stone', 4.68, -5.6, 5.48, TER - 0.1, 8.68, RED, (4.42, -5.32, 5.26)); skirt('stone', 4.42, -5.32, 5.26, 8.68, 9.2, dim(RED, 1.06), (2.0, -3.0, 3.0))
for a, b in ((-1.95, -0.62), (0.62, 1.95)): t.box('stone', a, b, -6.0, -5.2, PLAT, 9.72, dim(RED, 1.04), 'bs')                                       # (the door's surround, standing out before the block)
t.box('stone', -0.62, 0.62, -6.0, -5.2, 9.18, 9.72, dim(RED, 1.04), 's'); t.box('stone', -2.05, 2.05, -6.08, -5.1, 9.72, 9.95, dim(RED, 1.1), 's')
t.box('paint', -0.62, 0.62, -5.62, -5.5, PLAT, 9.18, 0x9c7f66, 'bs')
for s in (-1, 1):
    for i in range(3): t.box('paint', s * 0.31 - 0.2, s * 0.31 + 0.2, -5.655, -5.6, PLAT + 0.16 + 0.66 * i, PLAT + 0.7 + 0.66 * i, 0xb3947a, 'bs')
q.box('paint', -0.012, 0.012, -5.66, -5.6, PLAT, 9.18, 0x5c493c, 'bs'); q.tube('paint', [(0.09, -5.68, PLAT + 0.95), (0.09, -5.72, PLAT + 1.0), (0.09, -5.72, PLAT + 1.3), (0.09, -5.68, PLAT + 1.35)], 0.014, 0xd9b26a, 5)
S.wall(*[W(u, v) for u, v in ((-4.68, 5.48), (4.68, 5.48), (4.68, -5.9), (-4.68, -5.9), (-4.68, 5.48))], top=12.0)

# ---- travertine: the four panels, the inscription, the stepped top over them
Y0, Y1 = 9.2, 12.27
laid([(-2.3, 5.03, Y0), (2.3, 5.03, Y0), (2.3, 5.03, Y1), (-2.3, 5.03, Y1)], 5, 1.5, TRAV, (0, 1, 0), 0.02, 'plaster', 0.007); laid([(-2.3, -5.13, Y0), (2.3, -5.13, Y0), (2.3, -5.13, Y1), (-2.3, -5.13, Y1)], 5, 1.5, TRAV, (0, -1, 0), 0.02, 'plaster', 0.007)
for s in (-1, 1):
    for v0, v1 in ((-3.17, -1.82), (1.82, 3.17)): laid([(s * 4.24, v0, Y0), (s * 4.24, v1, Y0), (s * 4.24, v1, Y1), (s * 4.24, v0, Y1)], 5, 1.4, TRAV, (s, 0, 0), 0.02, 'plaster', 0.007)
    for a, b in ((5.03, 1), (-5.13, -1)): t.face('stone', [(s * 2.3, a, Y0), (s * 2.3, b * 3.4, Y0), (s * 2.3, b * 3.4, Y1), (s * 2.3, a, Y1)], dim(RED, 1.02), (s, 0, 0))
    for b in (-1, 1): t.face('stone', [(s * 4.24, b * 3.17, Y0), (s * 2.6, b * 3.17, Y0), (s * 2.6, b * 3.17, Y1), (s * 4.24, b * 3.17, Y1)], dim(RED, 1.02), (0, b, 0)); t.face('plaster', [(s * 4.24, b * 1.82, Y0), (s * 3.75, b * 1.82, Y0), (s * 3.75, b * 1.82, Y1), (s * 4.24, b * 1.82, Y1)], TRAV, (0, -b, 0))
OUT = [(-2.27, 5.02), (2.27, 5.02), (2.97, 4.07), (3.8, 3.56), (4.22, 3.15), (4.22, -3.15), (3.8, -3.56), (2.97, -4.17), (2.27, -5.12), (-2.27, -5.12), (-2.97, -4.17), (-3.8, -3.56), (-4.22, -3.15), (-4.22, 3.15), (-3.8, 3.56), (-2.97, 4.07)]
t.mould(OUT, [(-0.6, Y1 - 0.001), (0.02, Y1), (0.02, Y1 + 0.03), (-0.3, 12.5), (-0.33, 12.56), (-0.62, 12.7), (-0.64, 12.88), (-0.95, 12.9)], TRAV, part='plaster')
PL = [(-1.52, 3.86), (1.52, 3.86), (2.14, 3.0), (3.03, 2.4), (3.03, -2.34), (2.2, -2.9), (1.52, -3.86), (-1.52, -3.86), (-2.2, -2.9), (-3.03, -2.34), (-3.03, 2.4), (-2.14, 3.0)]
t.mould(PL, [(0.06, 12.88), (0.06, 13.12), (0.0, 13.2), (-1.2, 13.2)], dim(GREY, 0.98), part='stone')
L = t.front((-2.3, 5.03), (2.3, 5.03), Y1, Y0, TRAV)
for w, y, h in (('TĒVZEMEI', 11.16, 0.4), ('UN', 10.72, 0.24), ('BRĪVĪBAI', 10.12, 0.4)): L.sign(2.3, y, w, h * 0.9, 0x9a7f60, 0.02, 'paint', space=1.2)

# ---- the shaft: courses of travertine drawing in towards the top, a dark line of glass up its front and back
wu = lambda y: 1.24 - (y - 22) * 0.01417; wv = lambda y: 1.43 - (y - 22) * 0.01167; TOP = 35.36; LV = [18.1, 22.0, 26.5, 31.0, TOP]
for y0, y1 in zip(LV, LV[1:]):
    n = round((y1 - y0) / 0.95)
    for s in (-1, 1):
        laid([(s * wu(y0), -wv(y0), y0), (s * wu(y0), wv(y0), y0), (s * wu(y1), wv(y1), y1), (s * wu(y1), -wv(y1), y1)], n, 1.4, TRAV, (s, 0, 0.01), 0.022, 'plaster', 0.007)
        for e in (-1, 1): laid([(e * 0.085, s * wv(y0), y0), (e * wu(y0), s * wv(y0), y0), (e * wu(y1), s * wv(y1), y1), (e * 0.085, s * wv(y1), y1)], n, 1.2, TRAV, (0, s, 0.01), 0.022, 'plaster', 0.007); t.face('stone', [(e * 0.085, s * wv(y0), y0), (e * 0.085, s * (wv(y0) - 0.14), y0), (e * 0.085, s * (wv(y1) - 0.14), y1), (e * 0.085, s * wv(y1), y1)], dim(TRAV, 0.8), (-e, 0, 0))
        t.face('glass', [(-0.085, s * (wv(y0) - 0.12), y0), (0.085, s * (wv(y0) - 0.12), y0), (0.085, s * (wv(y1) - 0.12), y1), (-0.085, s * (wv(y1) - 0.12), y1)], 0x4a5a6e, (0, s, 0))

# ---- grey granite: Latvia behind her shield between two of her men; the wise old man and a youth at his feet; the bear slayer; the breakers of chains
folded = ((0.165, 0.05, 0.645), (-0.02, 0.135, 0.665)), ((0.165, 0.05, 0.635), (0.0, 0.15, 0.635))
def shield(F, v, r, w, y0, y1, thick):
    """A tall bent shield before somebody who looks along v."""
    def f(P):
        R = np.hypot(P[..., 0], P[..., 1] - (v - r)); x = np.abs(P[..., 0]) - w * (0.9 + 0.1 * np.clip((P[..., 2] - y0) / (y1 - y0), 0, 1)); d = np.stack([np.abs(R - r + thick) - thick, x, np.abs(P[..., 2] - (y0 + y1) / 2) - (y1 - y0) / 2 + 0.25 * np.maximum(0, np.abs(P[..., 0]) / w) ** 2 * 0.5], -1)
        return np.where(P[..., 1] < v - r, 9.0, np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0))
    F.near((-w - 0.2, v - r * 0.5, y0 - 0.2), (w + 0.2, v + 0.2, y1 + 0.3), f, 0.01)


F = Field((-3.3, -4.15, 13.17), (3.3, 4.05, 20.72), 0.044); F.solid(T, 0.9, -0.13); Y = 13.24
F.person((0.0, 2.86), Y, 5.3, 90, folded, robe=0.14, cape=0.06, broad=1.1, cap='round', nod=-0.03)
F.limb([(0.36 * math.sin(a), 2.95 + 0.4 * math.cos(a), 18.42) for a in (i * math.pi / 6 for i in range(13))], 0.05, 0.02)                 # (her crown, a plain ring)
shield(F, 3.7, 1.1, 0.62, 13.2, 15.85, 0.06); F.limb([(0, 3.72, 15.85), (0, 3.68, 16.4)], 0.055, 0.01); F.limb([(-0.28, 3.7, 15.98), (0.28, 3.7, 15.98)], 0.05, 0.01)                                                # (the sword's hilt over it)
F.person((1.22, 2.05), Y, 4.45, 62, (((0.17, 0.03, 0.63), (0.12, 0.11, 0.5)), ((0.16, 0.0, 0.62), (0.15, 0.1, 0.47))), robe=0.1, folds=7, hair=True, nod=-0.1); F.person((-1.22, 2.05), Y, 4.45, 118, (((0.16, 0.0, 0.62), (0.15, 0.1, 0.47)), ((0.17, 0.05, 0.63), (0.05, 0.13, 0.55))), robe=0.1, folds=7, hair=True, nod=-0.1)
F.limb([(-1.05, 2.95, 13.3), (-1.0, 2.85, 17.9)], 0.05, 0.01); F.limb([(1.5, 2.75, 13.3), (1.46, 2.68, 17.2)], 0.045, 0.01)                                              # (a spear, a sword)
F.person((2.02, -0.42), Y, 4.45, 8, (((0.17, 0.03, 0.62), (0.05, 0.14, 0.5)), ((0.16, 0.06, 0.62), (-0.02, 0.15, 0.6))), robe=0.18, cape=0.13, beard=True, cap='hood', nod=0.3, turn=18)
F.person((2.12, 0.72), Y, 3.7, 25, (((0.17, 0.02, 0.62), (0.2, 0.1, 0.44)), ((0.16, 0.08, 0.62), (0.05, 0.2, 0.52))), drop=0.37, lean=0.07, nod=0.35, legs=(((0.02, 0.2, 0.18), (0.24, 0.24, 0.03)), ((0.12, 0.16, 0.24), (0.1, 0.17, 0.02))), broad=1.12)
F.limb([(2.6, -0.95, 13.62), (2.62, 0.1, 13.9)], [0.2, 0.09], 0.02)                                                                            # (the kokle)
F.person((-1.95, -0.42), Y + 0.12, 4.5, 168, (((0.17, 0.08, 0.7), (0.0, 0.17, 0.6)), ((0.19, 0.05, 0.68), (0.16, 0.19, 0.55))), lean=0.05, legs=(((0.12, 0.03, 0.27), (0.13, -0.02, 0.02)), ((0.15, 0.13, 0.3), (0.16, 0.1, 0.06))), broad=1.12, cap='round', nod=0.1, turn=-25, cape=0.08)
F.limb([(-2.35, -0.1, 13.75), (-2.5, 0.75, 13.95), (-2.6, 1.25, 14.7)], [0.42, 0.46, 0.33], 0.08); F.egg((-2.72, 1.0, 15.45), (0.3, 0.36, 0.34), 0.08); F.limb([(-2.75, 0.8, 15.5), (-2.86, 0.42, 15.62)], [0.2, 0.11], 0.04)                      # (the bear he throws)
for e in (0.95, 1.27): F.egg((-2.6, e, 15.8), (0.07, 0.09, 0.11), 0.02)
F.limb([(-2.5, 1.5, 14.6), (-2.85, 1.35, 14.1)], [0.18, 0.12], 0.05); F.limb([(-2.7, 0.35, 14.0), (-2.95, 0.1, 13.4)], [0.2, 0.14], 0.05)
F.block((0, -2.75, 13.45), (1.75, 0.95, 0.35), 0, 0.12, 0.2)                                                    # (the rock they stand on)
F.person((0.0, -3.0), 13.85, 4.7, -90, (((0.18, 0.06, 0.68), (0.12, 0.17, 0.58)), ((0.18, 0.06, 0.68), (0.12, 0.17, 0.58))), feet=((0.07, 0.05), (0.05, 0.0)), hair=True, broad=1.08, nod=0.0)
F.person((1.22, -2.72), 13.5, 4.15, -65, (((0.18, 0.08, 0.66), (0.04, 0.18, 0.55)), ((0.2, 0.02, 0.64), (0.2, 0.12, 0.52))), feet=((0.06, 0.03), (0.09, -0.05)), broad=1.05, nod=0.4, lean=0.05, turn=-20); F.person((-1.22, -2.72), 13.5, 4.15, -115, (((0.2, 0.02, 0.64), (0.2, 0.12, 0.52)), ((0.18, 0.08, 0.66), (0.04, 0.18, 0.55))), feet=((0.09, -0.05), (0.06, 0.03)), broad=1.05, nod=0.4, lean=0.05, turn=20)
for s_ in (-1, 1):
    for i in range(7): e = i / 6; F.egg((s_ * (0.56 + 0.6 * e), -3.74 + 0.22 * e, 16.5 - 0.35 * math.sin(math.pi * e) - 0.55 * e), (0.09, 0.06, 0.075), 0.03)      # (the chain between their hands)
inshaft = lambda M: (M[:, 2] > 18.2) & (abs(M[:, 0]) < 1.26) & (abs(M[:, 1]) < 1.45)
print('grey', F.cast(t, 'plaster', GREY, 17000, 1, 0.45, lambda M, n: ~inshaft(M) & (M[:, 2] > 13.21)))

# ---- red granite: a group of three in each corner
def corner(a, b, stand, kneel, heads, more=lambda F, p: 0, cape=0.1):
    """a, b: which corner; stand, kneel: (outwards, to the right as one looks at them, height) of the heads; heads: how each is turned and what it wears."""
    r = 2 ** -0.5; d = (a * r, b * r); p = lambda o, s, y: (d[0] * o + d[1] * s, d[1] * o - d[0] * s, y); lk = lambda deg: math.degrees(math.atan2(d[1], d[0])) + deg
    lo, hi = sorted((a * 2.28, a * 4.85)), sorted((b * 3.1, b * 5.85)); F = Field((lo[0], hi[0], 9.14), (lo[1], hi[1], 12.72), 0.034); F.solid(T, 0.9, -0.1)
    h = (stand[2] - 9.24) / 0.925; F.person(p(stand[0] - 0.1, stand[1], 0)[:2], 9.24, h, lk(-heads[0][0]), folded, robe=0.13, cape=cape, nod=0.03, **heads[0][1])
    for i, (q_, g) in enumerate(zip(kneel, heads[1:])):
        z = 2.95; m = 1 if i else -1; F.person(p(q_[0] - 0.14, q_[1], 0)[:2], 9.24, z, lk(-g[0]), (((0.17, 0.05, 0.62), (0.1, 0.17, 0.52)), ((0.17, 0.05, 0.62), (0.1, 0.17, 0.52))), drop=0.925 - (q_[2] - 9.24) / z, lean=0.05, nod=0.12, legs=(((0.09, 0.17, 0.27), (0.09, 0.15, 0.02)), ((0.1, 0.13, 0.05), (0.12, -0.08, 0.04)))[::m], broad=1.08, **g[1])
    more(F, p); o_ = lambda M: abs(M[:, 0]) * r + abs(M[:, 1]) * r
    keep = lambda M, n: (abs(M[:, 0]) > 2.31) & (abs(M[:, 1]) > 3.18) & ((M[:, 2] < Y1 - 0.02) | (o_(M) > 5.32)) & (M[:, 2] > 9.21) & (abs(M[:, 0]) < 4.83) & (abs(M[:, 1]) < 5.83)
    print('corner', a, b, F.cast(t, 'plaster', RED, 3300, 1, 0.45, keep))


def sword(F, p, o, s, y0, y1): F.limb([p(o, s, y0), p(o, s, y1)], 0.04, 0.0); F.limb([p(o, s - 0.17, y1 - 0.2), p(o, s + 0.17, y1 - 0.2)], 0.035, 0.0)
def garland(F, p):
    for i in range(10): e = i / 9; F.egg(p(6.12 - 0.12 * abs(e - 0.5), 0.2 + 0.78 * e, 11.1 - 0.16 * math.sin(math.pi * e)), (0.1, 0.1, 0.085), 0.012)
    for i in range(12): F.egg(p(6.14, 1.0, 10.95 - 0.135 * i), (0.09, 0.09, 0.08), 0.012)


corner(-1, 1, (5.56, 0.6, 12.2), ((5.42, -0.14, 10.98), (5.47, 1.27, 11.0)), ((-10, dict(beard=True, cap='round')), (25, dict(cap='helmet')), (-20, dict(cap='helmet'))), lambda F, p: sword(F, p, 6.05, 0.6, 9.5, 11.3))
corner(1, 1, (5.66, -0.62, 12.2), ((5.45, -1.33, 10.98), (5.42, 0.1, 10.98)), ((20, dict(cap='round')), (15, dict(cap='helmet')), (-25, dict(cap='helmet'))), lambda F, p: F.limb([p(6.12, -0.9, 9.4), p(6.05, -0.72, 11.75)], 0.04, 0.0))
corner(1, -1, (5.86, 0.57, 12.28), ((5.45, -0.13, 10.98), (5.47, 1.38, 11.0)), ((-15, dict(hair=True)), (20, {}), (-25, {})), garland, 0.0)
corner(-1, -1, (5.68, -0.46, 12.12), ((5.42, -1.33, 11.0), (5.4, 0.05, 11.0)), ((15, dict(cap='hood', beard=True)), (20, dict(hair=True)), (-20, {})), lambda F, p: F.block(p(6.12, -0.46, 11.1), (0.12, 0.13, 0.17), 45, 0.02))

# ---- travertine: the two reliefs, men of 1919 marching and the crowd of 1905
for s in (-1, 1): t.face('plaster', [(s * 3.69, -1.84, Y0), (s * 3.69, 1.84, Y0), (s * 3.69, 1.84, 12.3), (s * 3.69, -1.84, 12.3)], dim(TRAV, 0.86), (s, 0, 0))                # (behind the carving, or its ragged rim would let the sky through)


def relief(s, men, more):
    """men: (v, height of the head, h, look: 90 the way they all go, what is worn, how far they lean)."""
    F = Field((min(s * 3.62, s * 4.62), -1.86, 9.17), (max(s * 3.62, s * 4.62), 1.86, 12.3), 0.032); F.solid(T, 0.8, -0.12)
    for i, (v, y, h, look, o, lean, back) in enumerate(men):
        g = 1 if i % 2 else -1; w = s * 90; a = math.radians(look); F.person((s * (3.98 - back) - s * 0.0, v - lean * h * math.sin(a)), y - 0.925 * h, h, look if s > 0 else 180 - look, (((0.15, 0.1, 0.66), (0.08, 0.2, 0.62)), ((0.15, 0.1, 0.64), (0.08, 0.21, 0.56))), feet=((0.05, 0.2 * g), (0.05, -0.2 * g)), knees=((0.03, 0.02), (0.03, 0.02)), lean=lean, nod=0.12, broad=1.1, **o)
    more(F); F.F = np.maximum(F.F, F.P[..., 0] * s - 4.4); print('relief', F.cast(t, 'plaster', TRAV, 4600, 1, 0.45, lambda M, n: (abs(M[:, 1]) < 1.83) & (M[:, 2] < 12.26) & (M[:, 2] > 9.2) & (n[:, 0] * s > -0.35) & (abs(M[:, 0]) > 3.66)))


hel = dict(cap='helmet')
relief(1, ((0.85, 11.55, 2.3, 70, hel, 0.1, 0.12), (-0.52, 11.58, 2.3, 70, hel, 0.1, 0.12), (1.38, 11.36, 2.5, 68, hel, 0.13, 0.0), (0.3, 11.44, 2.7, 72, hel, 0.14, -0.04), (-1.02, 11.5, 2.6, 66, hel, 0.12, 0.0), (-1.38, 12.0, 2.4, 50, dict(hair=True), 0.0, 0.16)),
       lambda F: (F.limb([(4.06, 1.2, 11.86), (4.1, 0.7, 11.98), (4.1, 0.2, 11.95), (4.1, -0.3, 12.04), (4.1, -0.75, 11.92)], [0.05, 0.035, 0.05, 0.04, 0.02], 0.02), F.limb([(4.1, 1.32, 11.96), (4.1, 1.05, 11.8)], [0.06, 0.03], 0.02)))
relief(-1, ((-0.8, 12.02, 2.6, 30, dict(hair=True), 0.0, 0.14), (0.02, 11.75, 2.4, 60, dict(hair=True), 0.05, 0.12), (-1.28, 11.62, 2.6, 60, {}, 0.05, 0.0), (0.42, 11.68, 2.6, 80, {}, 0.12, 0.0), (0.92, 11.45, 2.5, 72, dict(beard=True), 0.1, 0.02), (1.42, 11.6, 2.5, 70, {}, 0.1, 0.04), (-0.86, 10.86, 1.75, 40, {}, 0.05, -0.08)),
       lambda F: F.limb([(-4.08, -0.85, 12.0), (-4.1, -0.3, 11.97), (-4.08, 0.7, 12.06)], 0.035, 0.02))

# ---- copper: the cap with its leaves, Liberty; the three stars in gold
F = Field((-1.2, -1.42, 35.33), (1.2, 1.42, 45.0), 0.034); F.solid(T, 0.7)
F.head((0.0, 0.24, 42.95), 0.8, 90, -0.22, hair=True)
for x in (-0.42, -0.24, -0.05, 0.14, 0.34): F.limb([(x, 0.62, 41.0), (x * 1.05, 0.55, 39.4), (x * 1.15, 0.36, 37.7)], [0.02, 0.05, 0.05], 0.04, True)
for x in (-0.38, -0.12, 0.14, 0.4): F.limb([(x, -0.52, 41.6), (x * 1.1, -0.57, 38.0)], 0.045, 0.04, True)
F.limb([(-0.48, 0.32, 41.32), (0.0, 0.55, 41.36), (0.48, 0.32, 41.32)], 0.05, 0.03)                                       # (her belt)
print('liberty', F.cast(t, 'paint', lambda u, v, y: mixed(COP, 0xa6dcc8, max(0, min(1, (y - 36) / 8)) * 0.6), 5200, 1, 0.4, lambda M, n: (M[:, 2] < 44.74) & (M[:, 2] > 35.36)))
def star(u, v, y, r, tilt=0.0, d=0.12):
    P = [(u + (r if i % 2 == 0 else r * 0.42) * math.sin(math.pi * i / 5 + tilt), y + (r if i % 2 == 0 else r * 0.42) * math.cos(math.pi * i / 5 + tilt)) for i in range(10)]
    for i in range(10):
        (a, b), (c, e) = P[i], P[(i + 1) % 10]; m = ((a + c) / 2 - u, (b + e) / 2 - y)
        for s in (-1, 1): t.face('paint', [(a, v, b), (c, v, e), (u, v + s * d, y)], GILD, (m[0], s * r, m[1]), True)


parts.hold(0.25); star(0.0, 0.45, 45.74, 0.46, 0, 0.16); star(-0.45, 0.45, 44.99, 0.46, 0.05, 0.16); star(0.45, 0.45, 44.99, 0.46, -0.05, 0.16); parts.hold(1.0)      # (gold stays gold)

# ---- tubs of flowers round the square, stone rings a hand high
rnd = np.random.RandomState(3)
for x, z in ((903, -25), (918, -10), (923, -8), (906, -21), (878, 38), (862, 26)):
    c = (x - C[0], z - C[1]); y = G - 0.12; k.lathe('stone', *c, [(0.98, y), (1.02, y + 0.5), (0.96, y + 0.56), (0.84, y + 0.56), (0.82, y + 0.46)], 0xd9d0c6, 14); k.lathe('paint', *c, [(0.84, y + 0.46), (0.7, y + 0.6), (0.35, y + 0.72), (0, y + 0.74)], 0x7fa873, 10); S.post(x, z, 1.0, G + 0.5)
    for i in range(34):
        a, r = rnd.uniform(0, 6.283), 0.82 * rnd.uniform(0, 1) ** 0.5; u, v, h = c[0] + r * math.cos(a), c[1] + r * math.sin(a), y + 0.75 - 0.24 * (r / 0.82) ** 2; w = 0.075; col = (0xe86f7d, 0xf6d1d6, 0xffffff, 0xd4557a)[i % 4]
        for e in (0, 1.05, 2.1): f.face('sheet', [(u - w * math.cos(e), v - w * math.sin(e), h - 0.05), (u + w * math.cos(e), v + w * math.sin(e), h - 0.05), (u + w * math.cos(e), v + w * math.sin(e), h + 0.1), (u - w * math.cos(e), v - w * math.sin(e), h + 0.1)], col, (math.sin(e), -math.cos(e), 0.6))

# ---- what a car meets: the steps and the terrace, the flights up to the platform
def slope(a0, a1, r0, r1, y0, y1, inner):
    """From y0 at r0 (outer) up to y1 at r1, level on to `inner`."""
    a = (a0 + a1) / 2; S.slab([W(*at(inner, a0)), W(*at(inner, a1)), W(*at(r0 + 0.1, a1)), W(*at(r0 + 0.1, a0))], [(*W(*at(r1, a0)), y1), (*W(*at(r1, a1)), y1), (*W(*at(r0, a)), y0)], y1)


M_ = 16
for i in range(M_): slope(-c1 + 2 * c1 * i / M_, -c1 + 2 * c1 * (i + 1) / M_, 14.6, 13.5, G, TER, 10.4)
for a, b, d in (((-7.2, 10.2), (7.2, 10.2), (0, 1)), ((7.2, 10.2), (7.2, 0.0), (1, 0)), ((-7.2, 0.0), (-7.2, 10.2), (-1, 0))):
    o = lambda p, e: W(p[0] + d[0] * e, p[1] + d[1] * e); S.slab([o(a, -2.6), o(b, -2.6), o(b, 1.2), o(a, 1.2)], [(*o(a, 0), TER), (*o(b, 0), TER), (*o(a, 1.1), G)], TER)
S.slab([W(*p) for p in ((-7.3, 4.6), (7.3, 4.6), (7.3, 10.3), (-7.3, 10.3))], TER)
for a0, a1, n in ((-29, 29, 3), (120, 154, 2), (-154, -120, 2)):
    for i in range(n): slope(a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n, 11.1, 8.75, TER, PLAT, 6.5)
S.slab([W(*at(8.8, 15 * i)) for i in range(24)], PLAT)
S.plan['level'] = [[5.2, *R2([c for p in [at(14.9, -c0 + 4 + (2 * c0 - 8) * i / 20) for i in range(21)] + [(8.6, 2.0), (8.6, 11.6), (-8.6, 11.6), (-8.6, 2.0)] for c in W(*p)])]]
S.clear(*[W(*at(16.5, 20 * i)) for i in range(18)]); S.clear(*[W(*p) for p in ((-9.5, -2), (9.5, -2), (9.5, 12.5), (-9.5, 12.5))])
from flatwork import gone                                                              # (the map's own block for the monument: not drawn, and nothing of it to be met on the steps)
gone(S, M, [W(*at(15, 20 * i)) for i in range(18)]); S.free(*W(0, -5), 40.2, 18.0, 22.0)
for h in S.houses: h['reach'] += 9                                                 # (the thin things the scan gave the same foot a little further out go with the house)
k.shade(1.5, 24, 0.6, ground=G); f.shade(0.5, 8, 0.4, others=[k]); joined(k)
S.save(dict(main=k, fine=f))
