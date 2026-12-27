"""The Latvian National Opera (Ludwig Bohnstedt, 1863; the new wing by the canal, 2001) and the bed of box
and perennials before its portico (the garden itself, with the Nymph's fountain: bastejkalns.py). Its measures are the city's own 3D model's (GEO RIGA LOD2, CC BY 4.0) and those read off street photographs straightened on it.

The frame t: u along the front (to the right as one stands before it, south-west), v out from the front to the garden (north-north-west)."""
import math

import numpy as np

from riga import *
import parts
from fronts import arc
from shapely.geometry import box as sbox
from statue import Field, joined

O = (945.0, 232.0); G = 5.6; S = Site('opera', O, G); k = Kit(S.y0, fine={'ashlar': 2.0}); f = Kit(S.y0, fine={'ashlar': 2.0}); t = S.turn(k, O, 151.9, f); q = t.small(); M_ = 11.15
WALL, TRIM, FOOT, LOW = 0xf0eadc, 0xfaf5ea, 0xd6d2c8, 0xe3e2da; ROOF, ROOF2, BRONZE = 0x9db3a8, 0x8f8c8c, 0xb9b3a8; FRAME, DOOR = 0x5a4c42, 0x7a5238; NEW, VIOLET = 0xf1ede5, 0xd0c8c8; STEEL = 0x6b7177
W = lambda u, v: (O[0] + t.P(u, v)[0], O[1] + t.P(u, v)[1]); gy = lambda u, v: M.ground(*W(u, v))


def wall(a, b, y0, y1, col=WALL, kk=None, part='plaster', **o):
    """A wall from a to b (a on the left of who stands before it), exactly on that line."""
    return (kk or t).front(a, b, y1, y0, col, part=part, proud=0.0, **o)


def sides(u0, u1, v0, v1): return [((u0, v1), (u1, v1)), ((u1, v1), (u1, v0)), ((u1, v0), (u0, v0)), ((u0, v0), (u0, v1))]


def ring(u0, u1, v0, v1): return [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]


def flat(part, u0, u1, v0, v1, y, col): t.face(part, [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], col, (0, 0, 1))


def hip(u0, u1, v0, v1, y0, y1, r0, r1, col, along='v', kk=None):
    """A hipped roof: its eaves' rectangle at y0, its ridge at y1 from r0 to r1 along v (or u) in the middle."""
    kk = kk or t
    if along == 'v': m = (u0 + u1) / 2; A, B = (m, r0, y1), (m, r1, y1); L = [((u0, v0), (u0, v1), B, A, (-1, 0)), ((u1, v1), (u1, v0), A, B, (1, 0)), ((u1, v0), (u0, v0), A, None, (0, -1)), ((u0, v1), (u1, v1), B, None, (0, 1))]
    else: m = (v0 + v1) / 2; A, B = (r0, m, y1), (r1, m, y1); L = [((u1, v0), (u0, v0), A, B, (0, -1)), ((u0, v1), (u1, v1), B, A, (0, 1)), ((u0, v0), (u0, v1), A, None, (-1, 0)), ((u1, v1), (u1, v0), B, None, (1, 0))]
    for a, b, c, d, n in L: P = [(*a, y0), (*b, y0), c] + ([d] if d else []); kk.face('metal', P, col, (n[0] * 0.5, n[1] * 0.5, 1))


def rosette(F, s, y, r, col=TRIM):
    """The diamond of leaves on the hall's walls."""
    for i in range(4):
        a = math.pi / 2 * i; c, d = math.cos(a), math.sin(a); w = r * 0.34; z = (s, 0.09, y); p = [(s + c * r * 0.5 - d * w, 0.03, y + d * r * 0.5 + c * w), (s + c * r, 0.02, y + d * r), (s + c * r * 0.5 + d * w, 0.03, y + d * r * 0.5 - c * w)]
        F.quad('plaster', [z, p[2], p[1], p[0]], col if i % 2 else dim(col, 0.93), F.dirs()[0])
        e = a + math.pi / 4; c, d = math.cos(e), math.sin(e); w = r * 0.13; F.quad('plaster', [(s, 0.1, y), (s + c * r * 0.42 + d * w, 0.03, y + d * r * 0.42 - c * w), (s + c * r * 0.72, 0.02, y + d * r * 0.72), (s + c * r * 0.42 - d * w, 0.03, y + d * r * 0.42 + c * w)], dim(col, 0.88), F.dirs()[0])


def panel(F, s0, s1, y0, y1, col=TRIM, w=0.14, p=0.05):
    """A flat frame on a wall."""
    F.box('plaster', s0, s1, 0, p, y0, y0 + w, col, ''); F.box('plaster', s0, s1, 0, p, y1 - w, y1, col, ''); F.box('plaster', s0, s0 + w, 0, p, y0 + w, y1 - w, col, 'bt'); F.box('plaster', s1 - w, s1, 0, p, y0 + w, y1 - w, col, 'bt')


def cross_window(F, s, y0=12.62, y1=16.2, w=1.75, hood='tri', case=0.2):
    """The first floor's window: a stone cross in it, a frame round it, a small gable over it."""
    F.win(s, w, y0, y1, panes=(4, 4), frame=FRAME, mull=0.0, depth=0.3, case=case, cc=TRIM, cp=0.07, sill=None, curtain=False, bar=0.03); yb = y0 + (y1 - y0) * 0.6
    F.box('plaster', s - 0.11, s + 0.11, -0.3, -0.06, y0, y1, TRIM, 'bt'); F.box('plaster', s - w / 2, s + w / 2, -0.3, -0.06, yb - 0.1, yb + 0.1, TRIM, 'lr'); F.box('plaster', s - w / 2 - 0.36, s + w / 2 + 0.36, 0, 0.16, y0 - 0.2, y0, TRIM, '')
    if hood:
        F.hood(s - w / 2 - 0.62, s + w / 2 + 0.62, y1 + 0.42, hood, TRIM, 0.28)
        for g in (-1, 1): F.box('plaster', s + g * (w / 2 + 0.42) - 0.09, s + g * (w / 2 + 0.42) + 0.09, 0, 0.2, y1 - 0.1, y1 + 0.42, TRIM, '')


def three(F, s, y0=18.5, y1=20.6, gap=0.95, w=0.56):
    for i in (-1, 0, 1): F.win(s + i * gap, w, y0, y1, panes=(1, 2), frame=FRAME, depth=0.28, case=0.1, cc=TRIM, cp=0.05, sill=None, curtain=False, bar=0.03)


def eyes(F, s0, s1, y, step=1.35, r=0.2):
    """The round holes in the frieze."""
    n = max(1, round((s1 - s0) / step)); Fk, F.k = F.k, f
    for i in range(n):
        s = s0 + (s1 - s0) * (i + 0.5) / n; P = [(s + r * math.cos(math.pi * j / 5), y + r * math.sin(math.pi * j / 5)) for j in range(10)]; O_ = [(s + (r + 0.07) * math.cos(math.pi * j / 5), y + (r + 0.07) * math.sin(math.pi * j / 5)) for j in range(10)]
        for j in range(1, 9): F.quad('paint', [(P[0][0], 0.012, P[0][1]), (P[j][0], 0.012, P[j][1]), (P[j + 1][0], 0.012, P[j + 1][1])], 0x4c4a50, F.dirs()[0])
        for j in range(10): e = (j + 1) % 10; F.quad('plaster', [(P[j][0], 0.014, P[j][1]), (O_[j][0], 0.03, O_[j][1]), (O_[e][0], 0.03, O_[e][1]), (P[e][0], 0.014, P[e][1])], TRIM, F.dirs()[0])
    F.k = Fk


def key(F, s0, s1, y, h=0.36, col=0xc9c0ae):
    """The Greek key along the street side: its dark line, near by only."""
    Fk, F.k = F.k, f; n = round((s1 - s0) / (h * 2)); w = (s1 - s0) / n; e = h * 0.15
    for i in range(n):
        s = s0 + w * i; L = [(0, 0, 1, 0), (1, 0, 1, 1), (0.42, 1, 1, 1), (0.42, 0.45, 0.42, 1), (0.42, 0.45, 0.7, 0.45), (0, 0, 0, 0)]
        for a, b, c, d in L[:5]: F.quad('paint', [(s + a * w - (0 if a != c else e / 2), 0.05, y + b * (h - e)), (s + c * w + (0 if a != c else e / 2), 0.05, y + b * (h - e)), (s + c * w + (0 if a != c else e / 2), 0.05, y + d * (h - e) + e), (s + a * w - (0 if a != c else e / 2), 0.05, y + d * (h - e) + e)], col, F.dirs()[0])
    F.k = Fk


def bays(L, n, m=0.0): return [m + (L - 2 * m) * (i + 0.5) / n for i in range(n)]


def baluster_row(path, y, h, col=TRIM, every=0.32, closed=False, kk=None):
    """A stone balustrade: rail and foot from afar, its balusters near by."""
    n = len(path)
    for i in range(n if closed else n - 1):
        a, b = path[i], path[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for y0, y1, w in ((y, y + 0.14, 0.13), (y + h - 0.16, y + h, 0.16)): t.bar('plaster', (*a, (y0 + y1) / 2), (*b, (y0 + y1) / 2), 2 * w, y1 - y0, col)
        c = max(2, round(L / every))
        for j in range(c): s = L * (j + 0.5) / c; q.lathe('plaster', a[0] + d[0] * s, a[1] + d[1] * s, [(0.05, y + 0.14), (0.085, y + 0.14 + (h - 0.3) * 0.32), (0.045, y + 0.14 + (h - 0.3) * 0.8), (0.07, y + h - 0.16)], col, 5, False)


# ================================================================ the hall over the wings and the stage tower behind it
def crown(P, y, d=0.75, h=1.55, para=1.2, corners=3.3, open_=True):
    """The great cornice on its row of blocks, and the parapet: solid at the corners, balusters between."""
    t.mould(P, [(0.0, y - h), (0.09, y - h + 0.03), (0.09, y - h + 0.2), (0.0, y - h + 0.26)], TRIM)
    t.mould(P, [(0.0, y - 0.9), (0.12, y - 0.82), (0.16, y - 0.7), (0.16, y - 0.42), (d * 0.86, y - 0.4), (d * 0.86, y - 0.16), (d, y - 0.05), (d, y), (-0.2, y + 0.08)], TRIM); t.blocks(P, y - 0.72, 0.32, 0.26, 0.42, d * 0.74, TRIM)


# the hall
U0, U1, V0, V1 = -2.4, 24.7, -29.3, 7.6; HY = 30.45
for (a, b), kind in zip(sides(U0, U1, V0, V1), 'frbl'):
    if kind == 'b': continue
    F = wall(a, b, 22.4, HY, WALL, yg=lambda s: 5.0)
    if kind == 'f':
        panel(F, 4.4, F.L - 4.4, 25.2, 28.55, TRIM, 0.16)
        for s in bays(F.L, 9, 4.7): F.win(s, 1.0, 26.95, 28.1, panes=(2, 1), frame=FRAME, depth=0.3, sill=None, curtain=False)
        for s in [4.7 + (F.L - 9.4) * i / 9 for i in range(10)]: F.box('plaster', s - 0.22, s + 0.22, 0, 0.08, 26.7, 28.4, TRIM, '')
        for s in (2.2, F.L - 2.2): rosette(F, s, 27.0, 0.85)
    else:
        for i in range(6):
            s = F.L * (i + 0.5) / 6; panel(F, s - 2.3, s + 2.3, 24.6, 28.5, TRIM, 0.13)
            rosette(F, s, 26.6, 0.8)
    F.done(ends='', cap=False)
P = ring(U0, U1, V0, V1); crown(P[3:] + P[:3], HY)
yp = HY + 0.05                                                                      # (its parapet: the front with balusters, plain down the sides)
for a, b in ((U0 - 0.12, U0 + 3.5), (U1 - 3.5, U1 + 0.12)): t.box('plaster', a, b, V1 - 0.55, V1 + 0.1, yp, yp + 1.15, WALL); t.box('plaster', a - 0.06, b + 0.06, V1 - 0.6, V1 + 0.16, yp + 1.15, yp + 1.3, TRIM, '')
for a, b in ((U0 + 3.5, M_ - 2.0), (M_ + 2.0, U1 - 3.5)): baluster_row([(a, V1 - 0.2), (b, V1 - 0.2)], yp + 0.08, 1.06); t.box('plaster', a, b, V1 - 0.6, V1 - 0.45, yp, yp + 1.1, dim(WALL, 0.86))
for u in (U0, U1): s = 1 if u > 0 else -1; t.box('plaster', *sorted((u - s * 0.4, u + s * 0.1)), V0, V1 - 0.5, yp, yp + 1.0, WALL); t.box('plaster', *sorted((u - s * 0.46, u + s * 0.16)), V0, V1 - 0.5, yp + 1.0, yp + 1.12, TRIM, '')
hip(U0 + 0.4, U1 - 0.4, V0 - 0.2, V1 - 0.6, yp + 0.5, 34.6, V0 - 0.2, -2.4, ROOF)
for u in np.linspace(U0 + 1.4, U1 - 1.4, 22):                                        # (the seams of its copper)
    m = 1 - abs(u - M_) / ((U1 - U0) / 2 - 0.4); y = yp + 0.5 + (34.6 - yp - 0.5) * m; q.bar('metal', (u, V0, y + 0.03), (u, V1 - 0.6 - (V1 + 1.8) * m, y + 0.03), 0.05, 0.06, dim(ROOF, 0.93), 'be')
t.box('metal', 3.4, 7.0, -11.4, -8.0, 32.2, 34.7, dim(ROOF, 0.94)); hip(3.2, 7.2, -11.6, -7.8, 34.7, 35.5, -10.0, -9.4, ROOF)

# the stage tower
A0, A1, B0, B1 = -2.4, 24.8, -56.4, -29.3; TY = 36.3
for (a, b), kind in zip(sides(A0, A1, B0, B1), 'frbl'):
    F = wall(a, b, 30.4 if kind == 'f' else 22.4, TY, WALL, yg=lambda s: 5.0); n = 5
    for i in range(n + 1): s = max(0.45, min(F.L - 0.45, F.L * i / n)); F.pilaster(s - 0.45, s + 0.45, 30.6 if kind == 'f' else 24.6, 34.45, TRIM, 0.12)
    if kind != 'f':
        F.string(0, F.L, 30.2, TRIM, 0.3, 0.16)
        for s in bays(F.L, n): panel(F, s - 1.7, s + 1.7, 25.4, 29.4, TRIM, 0.13); F.win(s, 1.5, 31.6, 33.6, panes=(2, 2), frame=FRAME, depth=0.3, case=0.14, cc=TRIM, cp=0.06, sill=None, curtain=False)
    F.done(ends='', cap=False)
crown(ring(A0, A1, B0, B1), TY, 0.8, 1.8); y = TY + 0.05
for (a, b), kind in zip(sides(A0, A1, B0, B1), 'frbl'): F = wall(a, b, y, y + 0.95, WALL); F.done(ends='', cap=False)
t.mould(ring(A0, A1, B0, B1), [(0.0, y + 0.8), (0.1, y + 0.86), (0.1, y + 1.0), (-0.5, y + 1.0), (-0.5, y + 0.6)], TRIM)
hip(A0 + 0.5, A1 - 0.5, B0 + 0.5, B1 - 0.5, y + 0.6, 40.3, B0 + 6.5, B1 - 6.0, ROOF); t.box('metal', 6.9, 15.4, -47.6, -36.4, 38.8, 40.7, dim(ROOF, 0.94)); hip(6.6, 15.7, -47.9, -36.1, 40.7, 41.4, -44, -40, ROOF)
for v in np.linspace(B0 + 2, B1 - 2, 16):
    for s in (-1, 1): e = min(1, (min(v - B0, B1 - v) - 0.5) / 6.0); q.bar('metal', (M_ + s * 13.0, v, y + 0.65), (M_ + s * 13.1 * (1 - e), v, y + 0.65 + (40.3 - y - 0.6) * e), 0.05, 0.06, dim(ROOF, 0.93), 'be')

# ================================================================ the portico: five deep openings, a balcony, six Ionic columns, the gable
P0, P1, PV = 1.9, 20.5, 12.7; FL = 10.9; X = [M_ + 0.05 + 3.35 * (i - 2.5) for i in range(6)]
F = wall((P0, PV), (P1, PV), 5.0, FL, LOW, yg=lambda s: gy(P0 + s, PV + 0.6))
DW, DG = 2.6, -46.1                                                                # (open for a car, operain.py: the middle door, 2.6 m where the real one is 1.9, and a gate of the scene dock on the side street)
for i in range(5):
    if i == 2: F.cut(X[i] + 1.675 - P0, DW, 5.0, 10.0, depth=1.8, floor=False)
    else: F.win(X[i] + 1.675 - P0, 1.9, 6.12, 9.7, panes=(2, 3), frame=DOOR, fw=0.12, depth=1.7, sill=None, curtain=False, lit=True, tone=0xffe2b4)
F.zone(5.0, 6.75, FOOT, 'stone'); F.string(0, F.L, 6.72, TRIM, 0.12, 0.05); F.done(ends='', cap=False)
for side, a, b in ((1, (P1, PV), (P1, V1)), (-1, (P0, V1), (P0, PV))):
    F = wall(a, b, 5.0, FL, LOW, yg=lambda s: 5.7); F.win(F.L / 2, 2.2, 6.4, 9.7, panes=(2, 3), frame=DOOR, fw=0.1, depth=0.5, sill=None, curtain=False, lit=True, tone=0xffe2b4); F.zone(5.0, 6.75, FOOT, 'stone'); F.string(0, F.L, 6.72, TRIM, 0.12, 0.05); F.done(ends='', cap=False)
path = [(P0, V1), (P0, PV), (P1, PV), (P1, V1)]
t.mould(path, [(0.0, 9.95), (0.06, 9.98), (0.06, 10.2), (0.1, 10.24), (0.1, 10.44), (0.34, 10.62), (0.42, 10.7), (0.42, FL), (0.0, FL)], TRIM, False); t.blocks(path, 10.32, 0.14, 0.14, 0.16, 0.24, TRIM, False)
flat('slabs', P0, P1, 8.9, PV + 0.4, FL, 0xe6e0d4)
CV = 11.75
for x in X: t.column(x, CV, FL, 20.0, 0.56, TRIM, 'ionic', 16)
for a, b in zip(X, X[1:]):                                                           # (the white blocks of the balcony's parapet between the columns' feet)
    t.box('plaster', a + 0.82, b - 0.82, CV + 0.25, CV + 0.55, FL + 0.08, FL + 0.66, TRIM); t.box('plaster', a + 0.74, b - 0.74, CV + 0.2, CV + 0.62, FL + 0.66, FL + 0.76, TRIM, ''); q.box('plaster', a + 1.02, b - 1.02, CV + 0.55, CV + 0.58, FL + 0.2, FL + 0.54, dim(TRIM, 0.93), '')
for g, u in ((-1, X[0]), (1, X[-1])): t.box('plaster', u - 0.15, u + 0.15, 9.1, CV - 0.8, FL + 0.08, FL + 0.7, TRIM); t.box('plaster', *sorted((u + g * 0.55, u - g * 0.45)), V1, 9.0, FL, 20.0, TRIM, 'bt'); t.box('plaster', *sorted((u + g * 0.65, u - g * 0.55)), V1, 9.1, 19.4, 20.0, TRIM, '')
F = wall((P0 + 0.6, 9.0), (P1 - 0.6, 9.0), FL, 20.0, WALL)                           # (the loggia's own wall)
for i in range(5):
    s = X[i] + 1.675 - P0 - 0.6; F.win(s, 1.9, 11.1, 15.0, panes=(4, 4), frame=FRAME, depth=0.3, case=0.18, cc=TRIM, cp=0.07, sill=None, curtain=False, lit=i % 2 == 0, tone=0xffdcae); F.box('plaster', s - 0.1, s + 0.1, -0.3, -0.05, 11.1, 15.0, TRIM, 'bt'); F.box('plaster', s - 0.95, s + 0.95, -0.3, -0.05, 13.1, 13.3, TRIM, 'lr')
    F.hood(s - 1.3, s + 1.3, 15.25, 'flat', TRIM, 0.22); F.win(s, 1.9, 17.0, 19.2, panes=(3, 2), frame=FRAME, depth=0.3, case=0.12, cc=TRIM, cp=0.05, sill=None, curtain=False); panel(F, s - 1.0, s + 1.0, 15.85, 16.6, TRIM, 0.09, 0.04)
for x in X[1:-1]: F.pilaster(x - P0 - 1.05, x - P0 - 0.15, FL, 19.7, TRIM, 0.14)
F.done(ends='', cap=False)
t.face('plaster', [(P0, V1, 20.0), (P1, V1, 20.0), (P1, PV, 20.0), (P0, PV, 20.0)], dim(TRIM, 0.86), (0, 0, -1))
for x in X: t.box('plaster', x - 0.4, x + 0.4, 9.0, PV - 0.6, 19.6, 20.0, TRIM, 't')
for i in range(5):
    for j in range(2): q.box('plaster', X[i] + 0.62, X[i + 1] - 0.62, 9.3 + 1.3 * j, 10.3 + 1.3 * j, 19.9, 19.97, WALL, 't')
t.entablature(path, 20.0, 22.9, TRIM, 0.72, False)
F = q.front((P0, PV), (P1, PV), 22.0, 20.0, TRIM, proud=0.0); F.sign(F.L / 2, 21.03, 'NACIONĀLĀ OPERA', 0.62, 0xcfc4ad, 0.05, part='plaster', space=1.32)
t.gable(P0, P1, PV, 22.9, 24.75, TRIM, p=0.72, t=0.5, back=0.4, field=0xe6e3da, roof=ROOF)
t.face('plaster', [(P0, PV + 0.7, 22.93), (P1, PV + 0.7, 22.93), (P1, PV - 0.1, 23.0), (P0, PV - 0.1, 23.0)], TRIM, (0, 0, 1))
for g in (-1, 1): t.face('metal', [(M_, V1, 25.26), (M_, PV + 0.1, 25.26), (M_ + g * 10.0, PV + 0.1, 23.32), (M_ + g * 10.0, V1, 23.32)], ROOF, (g * 0.2, 0, 1)); t.face('plaster', [(M_ + g * 9.3, V1, 22.85), (M_ + g * 9.3, PV, 22.85), (M_ + g * 9.3, PV, 23.5), (M_ + g * 9.3, V1, 23.5)], TRIM, (g, 0, 0))
for g in (-1, 1):                                                                    # (palmettes on the gable's two corners)
    u = M_ + g * 9.7
    for i in range(5): a = math.radians(-50 + 25 * i); r = 1.05 - 0.13 * abs(i - 2); w = 0.13; c, s = math.sin(a), math.cos(a); t.face('sheet', [(u, PV + 0.35, 23.3), (u + c * r * 0.6 + s * w, PV + 0.4, 23.3 + s * r * 0.6 - c * w), (u + c * r, PV + 0.35, 23.3 + s * r), (u + c * r * 0.6 - s * w, PV + 0.4, 23.3 + s * r * 0.6 + c * w)], TRIM, (0, 1, 0.1))
    t.box('plaster', u - 0.35, u + 0.35, PV, PV + 0.6, 23.05, 23.35, TRIM)

# ---------------------------------------------------------------- the sculpture: Apollo and his company in the gable, the Muse on its top, the three over the hall
R = Field((P0 + 1.6, PV - 0.12, 22.9), (P1 - 1.6, PV + 0.62, 24.75), 0.04); look = 90
def stand(u, h, look=90, **o): R.person((u, PV + 0.13), 22.93, h, look, k=0.03, folds=6, **o)
stand(M_, 1.72, 90, robe=0.17, hair=True, arms=(((0.17, 0.03, 0.62), (0.2, 0.1, 0.82)), ((0.17, 0.02, 0.62), (0.24, 0.08, 0.56))))
R.egg((M_ + 0.42, PV + 0.2, 24.0), (0.14, 0.07, 0.22), 0.02)                          # (his lyre)
for g in (-1, 1):
    for du, h, lk in ((0.95, 1.5, 90 + g * 25), (1.75, 1.36, 90 + g * 40), (2.6, 1.2, 90 - g * 20), (3.4, 1.05, 90 + g * 35), (4.2, 0.92, 90 + g * 45)): stand(M_ + g * du, h, lk, robe=0.16 if int(du * 10) % 2 else 0.0, hair=du > 2, arms=(((0.17, 0.04, 0.62), (0.15, 0.13, 0.7)), ((0.18, 0.0, 0.62), (0.2, 0.08, 0.5))))
    a = M_ + g * 5.1; R.limb([(a, PV + 0.12, 23.2), (a + g * 0.75, PV + 0.12, 23.1), (a + g * 1.5, PV + 0.1, 23.0)], [0.17, 0.13, 0.07], 0.06); R.head((a - g * 0.12, PV + 0.18, 23.5), 0.24, 90, 0.0)      # (one lying at each end)
    R.limb([(a + g * 1.6, PV + 0.1, 23.03), (a + g * 2.2, PV + 0.08, 22.98)], [0.09, 0.05], 0.05)
print('gable', R.cast(t, 'plaster', TRIM, 2900, 1, 0.4, lambda M, n: M[:, 1] > PV + 0.01))


def muse(at, y, h, look, tris, col=TRIM, extra=None, **o):
    R = Field((at[0] - h * 0.46, at[1] - h * 0.4, y - 0.02), (at[0] + h * 0.46, at[1] + h * 0.4, y + h * 1.22), h * 0.021); R.person(at, y, h, look, **o)
    if extra: extra(R)
    return R.cast(t, 'plaster', col, tris, 1, 0.4)


t.box('plaster', M_ - 0.55, M_ + 0.55, PV - 0.6, PV + 0.4, 25.1, 25.65, TRIM)
muse((M_, PV - 0.1), 25.6, 2.15, 90, 900, robe=0.17, hair=True, arms=(((0.2, 0.04, 0.82), (0.16, 0.06, 1.02)), ((0.19, 0.03, 0.62), (0.22, 0.1, 0.52))), extra=lambda R: [R.limb([(M_ + g * 0.2, PV - 0.12, 27.25), (M_ + g * 0.62, PV - 0.3, 27.75), (M_ + g * 0.78, PV - 0.36, 26.9)], [0.07, 0.1, 0.04], 0.05) for g in (-1, 1)])
t.box('plaster', M_ - 2.0, M_ + 2.0, V1 - 1.3, V1 + 0.35, HY + 0.02, HY + 1.5, WALL); t.mould(ring(M_ - 2.0, M_ + 2.0, V1 - 1.3, V1 + 0.35), [(0.0, HY + 1.35), (0.12, HY + 1.45), (0.12, HY + 1.62), (-0.2, HY + 1.66)], TRIM); flat('plaster', M_ - 2, M_ + 2, V1 - 1.3, V1 + 0.35, HY + 1.65, TRIM)
y = HY + 1.64
muse((M_, V1 - 0.45), y, 2.3, 90, 900, robe=0.17, hair=True, arms=(((0.17, 0.05, 0.62), (0.08, 0.13, 0.66)), ((0.19, 0.03, 0.84), (0.2, 0.08, 1.04))), extra=lambda R: R.egg((M_ + 0.05, V1 - 0.1, y + 1.35), (0.24, 0.08, 0.34), 0.02))
for g in (-1, 1):
    def rest(R, g=g): R.limb([(M_ + g * 1.15, V1 - 0.5, y + 0.45), (M_ + g * 1.75, V1 - 0.35, y + 0.4), (M_ + g * 1.85, V1 - 0.2, y + 0.06)], [0.2, 0.15, 0.09], 0.08); R.block((M_ + g * 1.2, V1 - 0.6, y + 0.25), (0.4, 0.35, 0.25), 0, 0.05)
    muse((M_ + g * 1.2, V1 - 0.5), y, 2.0, 90 - g * 35, 850, robe=0.16, hair=g < 0, extra=rest, lean=0.05, arms=(((0.18, 0.06, 0.6), (0.2, 0.16, 0.52)), ((0.18, 0.06, 0.6), (0.12, 0.17, 0.62))))

# ================================================================ beside it: the hall's own front down to the ground, a long banner on each side, the low round walls
for a, b, col in ((U0, P0, 0xd6616b), (P1, U1, 0x8d5f86)):
    F = wall((a, V1), (b, V1), 5.0, 22.8, WALL, yg=lambda s, a=a: gy(a + s, V1 + 0.6)); L = F.L; F.zone(5.0, 11.45, LOW); F.zone(5.0, 6.75, FOOT, 'stone'); F.string(0, L, 6.72, TRIM, 0.12, 0.05)
    F.mould(0, L, 11.45, [(0.0, 0), (0.06, 0.02), (0.1, 0.3), (0.22, 0.42), (0.22, 0.6), (0.0, 0.7)], TRIM); F.string(0, L, 11.0, TRIM, 0.14, 0.05)
    F.mould(0, L, 22.5, [(0.0, 0), (0.08, 0.04), (0.1, 0.24), (0.3, 0.36), (0.3, 0.56), (0.0, 0.66)], TRIM); panel(F, 0.45, L - 0.45, 12.5, 22.1, TRIM, 0.12, 0.05); s0, s1 = 0.75, L - 0.75
    parts.hold(0.5); F.box('paint', s0, s1, 0.02, 0.07, 12.9, 21.8, col, 'b'); F.box('metal', s0 - 0.1, s1 + 0.1, 0.03, 0.14, 21.78, 21.88, 0xc9b06a, ''); F.box('metal', s0 - 0.1, s1 + 0.1, 0.03, 0.12, 12.84, 12.92, 0xc9b06a, ''); Fk, F.k = F.k, f; m = L / 2; y = 18.6                                       # (a gold lyre on each)
    for e in (-1, 1):
        p = [(m + e * 0.12, y - 0.75), (m + e * 0.5, y - 0.45), (m + e * 0.52, y), (m + e * 0.3, y + 0.45), (m + e * 0.42, y + 0.8)]
        for (x0, y0), (x1, y1) in zip(p, p[1:]): d = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d * 0.05, (x1 - x0) / d * 0.05; F.quad('paint', [(x0 - nx, 0.08, y0 - ny), (x1 - nx, 0.08, y1 - ny), (x1 + nx, 0.08, y1 + ny), (x0 + nx, 0.08, y0 + ny)], 0xf3d98a, F.dirs()[0])
    F.box('paint', m - 0.42, m + 0.42, 0.06, 0.08, y + 0.52, y + 0.6, 0xf3d98a, ''); F.box('paint', m - 0.2, m + 0.2, 0.06, 0.08, y - 0.9, y - 0.76, 0xf3d98a, '')
    for x in (-0.16, 0, 0.16): F.box('paint', m + x - 0.012, m + x + 0.012, 0.06, 0.08, y - 0.72, y + 0.5, 0xf3d98a, '')
    parts.hold(1.0); F.k = Fk; F.done(ends='', cap=False)
for g in (-1, 1):                                                                    # (a low granite wall in a quarter round on each side of the portico, a ramp behind it)
    c = (M_ + g * 9.4, PV - 4.2); p = [(c[0] + g * 5.2 * math.sin(math.radians(a)), c[1] + 5.4 * math.cos(math.radians(a))) for a in range(0, 91, 15)]; q_ = [W(*a) for a in p]
    granite_wall(S, k, q_[::-1] if g < 0 else q_, 6.72, 0xd9d4cc, foot=lambda x, z: M.ground(x, z), t=0.4, coping=0.16, over=0.05, inner=6.0, low=5.0)
    I = [(c[0] + g * 4.8 * math.sin(math.radians(a)), c[1] + 5.0 * math.cos(math.radians(a))) for a in range(0, 91, 15)] + [(c[0], c[1])]
    for a, b in zip(I, I[1:-1]): t.face('slabs', [(*I[-1], 6.05), (*a, 6.05), (*b, 6.05)], 0xd8cfc4, (0, 0, 1))
n = 3
for i in range(n):                                                                   # (three wide steps along the portico)
    y = 6.12 - 0.17 * i; e = 0.36 * (i + 1); t.box('stone', P0 + 0.1, P1 - 0.1, PV, PV + e, y - 0.6, y, 0xdcd6cd, 'b')
S.slab([W(P0, PV - 0.1), W(P1, PV - 0.1), W(P1, PV + 1.3), W(P0, PV + 1.3)], [(*W(P0, PV + 0.36), 6.05), (*W(P1, PV + 0.36), 6.05), (*W(M_, PV + 1.25), 5.62)], 6.05)

# ================================================================ the two old wings and the long side to the street
def street_wing(F, L, xs, near, doors=(), lows=(), blind=False):
    """The wings' storeys: a pale foot, the band with its key, the cross windows, the frieze with its round holes, the thin cornice."""
    F.zone(5.0, 11.0, LOW); F.zone(5.0, 6.9, FOOT, 'stone'); F.string(0, L, 6.86, TRIM, 0.12, 0.05)
    F.mould(0, L, 11.0, [(0.0, 0), (0.05, 0.02), (0.05, 0.6), (0.1, 0.66), (0.26, 0.86), (0.26, 1.02), (0.0, 1.16)], TRIM)
    F.string(0, L, 21.15, TRIM, 0.4, 0.09); F.mould(0, L, 22.62, [(0.0, 0), (0.08, 0.04), (0.12, 0.22), (0.62, 0.62), (0.66, 0.72), (0.78, 0.84), (0.78, 1.04), (-0.1, 1.12)], TRIM); eyes(F, 0.5, L - 0.5, 22.08)
    for i, s in enumerate(xs):
        if near(i): cross_window(F, s); three(F, s)
        else:
            cross_window(F, s, hood=None, case=0.14); F.win(s, 1.75, 17.3, 19.4, panes=(4, 2), frame=FRAME, depth=0.3, case=0.14, cc=TRIM, cp=0.07, sill=None, curtain=False, bar=0.03); F.box('plaster', s - 0.11, s + 0.11, -0.3, -0.06, 17.3, 19.4, TRIM, 'bt'); panel(F, s - 1.45, s + 1.45, 12.3, 20.2, TRIM, 0.13, 0.05)


# the right wing: its front, the street side, its back
F = wall((U1, 4.2), (31.2, 4.2), 5.0, 23.6, WALL, yg=lambda s: gy(U1 + s, 5.0)); L = F.L; street_wing(F, L, [L / 2], lambda i: True)
F.door(L / 2, 1.7, 6.9, 9.95, col=DOOR, light=0.22, depth=0.4, case=0.16, cc=TRIM, cp=0.06, kind='panel', steps=0); F.win(L / 2 + 2.1, 0.75, 7.85, 9.1, panes=(1, 1), frame=FRAME, depth=0.2, sill=None, curtain=False); F.win(L / 2 - 2.1, 0.75, 7.85, 9.1, panes=(1, 1), frame=FRAME, depth=0.2, sill=None, curtain=False); F.done(ends='', cap=False)
t.box('stone', U1 + 2.0, 29.5, 4.2, 5.3, 5.2, 6.9, 0xdcd6cd, 'b')
for i in range(5): t.box('stone', U1 + 2.0 - 0.0, 29.5, 5.3 + 0.3 * i, 5.6 + 0.3 * i, 5.2, 6.7 - 0.2 * i, 0xdcd6cd, 'b')
S.slab([W(26.7, 4.2), W(29.5, 4.2), W(29.5, 7.0), W(26.7, 7.0)], [(*W(26.7, 5.3), 6.85), (*W(29.5, 5.3), 6.85), (*W(28, 6.8), 5.75)], 6.85)
F = wall((31.2, 4.2), (31.2, -53.0), 5.0, 23.6, WALL, yg=lambda s: gy(32.0, 4.2 - s)); L = F.L; xs = bays(L, 13, 0.4); street_wing(F, L, xs, lambda i: i in (0, 1, 11, 12))
key(F, 0.3, L - 0.3, 11.12)
D = {0: 6.0, 1: 6.0, 9: 7.55}
for i, s in enumerate(xs):
    if i in D: F.door(s, 1.6, D[i] - 0.02, D[i] + 3.2, col=DOOR, light=0.2, depth=0.35, case=0.18, cc=TRIM, cp=0.07, kind='panel')
    elif i == 11: F.cut(4.2 - DG, 3.4, 5.0, 9.2, depth=0.7, floor=False)
    else: F.win(s, 1.05, 7.5, 9.6, panes=(2, 3), frame=FRAME, depth=0.32, case=0.0, sill=0xd8d2c6, curtain=False, bar=0.03)
F.done(ends='', cap=False); F.k = f
for i in (0, 1, 9):
    for g in (-1, 1): F.lantern(xs[i] + g * 1.5, D[i] + 2.1)
F.pipe(0.35, 5.9, 22.4, 0xb9b2a6); F.pipe(L - 0.3, 5.8, 22.4, 0xb9b2a6); F.pipe(xs[6] + 2.15, 5.8, 22.4, 0xb9b2a6)
v9 = 4.2 - xs[9]                                                                    # (the side stair: a landing at the door, its steps going down along the wall, a solid stone cheek)
t.box('stone', 31.2, 33.0, v9 - 1.0, v9 + 1.5, 5.3, 7.55, 0xd2cec6, 'b'); m = 11
for i in range(m): t.box('stone', 31.2, 32.7, v9 - 1.0 - 0.33 * (i + 1), v9 - 1.0 - 0.33 * i, 5.3, 7.55 - 0.17 * (i + 1) + 0.05, 0xdcd6cd, 'b')
for a, b, ya, yb in ((v9 + 1.5, v9 - 1.0, 8.45, 8.45), (v9 - 1.0, v9 - 5.0, 8.45, 6.35)):
    for u, s in ((33.0, 1), (32.7, -1)): t.face('concrete', [(u, a, 5.2), (u, b, 5.2), (u, b, yb), (u, a, ya)], 0xcfccc5, (s, 0, 0))
    t.face('stone', [(32.66, a, ya), (33.04, a, ya), (33.04, b, yb), (32.66, b, yb)], 0xe0dcd4, (0, 0, 1))
t.face('concrete', [(32.7, v9 - 5, 5.2), (33.0, v9 - 5, 5.2), (33.0, v9 - 5, 6.35), (32.7, v9 - 5, 6.35)], 0xcfccc5, (0, -1, 0)); t.box('concrete', 31.2, 33.0, v9 + 1.5, v9 + 1.75, 5.2, 8.45, 0xcfccc5, 'b')
F = wall((31.2, -53.0), (U1, -53.0), 5.0, 23.6, WALL, yg=lambda s: 5.5); street_wing(F, F.L, [F.L / 2], lambda i: False); F.done(ends='', cap=False)
t.box('plaster', U1, 31.0, -52.8, 4.0, 23.6, 24.35, WALL, 'b' + 't'); t.mould(ring(U1, 31.0, -52.8, 4.0)[0:3], [(0.0, 24.15), (0.08, 24.2), (0.08, 24.38), (-0.4, 24.4), (-0.4, 24.2)], TRIM, False); t.face('metal', [(U1, -52.6, 25.1), (30.7, -52.6, 24.2), (30.7, 3.7, 24.2), (U1, 3.7, 25.1)], ROOF, (0.15, 0, 1))
# the hall's side between the wing and the front, and the left wing's
for a, b in (((U1, V1), (U1, 4.2)), ((U0, 4.2), (U0, V1))):
    F = wall(a, b, 5.0, 22.6, WALL, yg=lambda s: 5.8); L = F.L; F.zone(5.0, 11.45, LOW); F.zone(5.0, 6.75, FOOT, 'stone'); F.mould(0, L, 11.45, [(0.0, 0), (0.06, 0.02), (0.1, 0.3), (0.22, 0.42), (0.22, 0.6), (0.0, 0.7)], TRIM); F.mould(0, L, 22.5, [(0.0, 0), (0.08, 0.04), (0.1, 0.24), (0.3, 0.36), (0.3, 0.56), (0.0, 0.66)], TRIM); F.done(ends='', cap=False)
# the left wing
F = wall((-8.8, 4.2), (U0, 4.2), 5.0, 23.6, WALL, yg=lambda s: gy(-8.8 + s, 5.0)); L = F.L; street_wing(F, L, [L / 2], lambda i: True); F.door(L / 2 + 0.2, 1.7, 6.6, 9.4, col=DOOR, light=0.22, depth=0.4, case=0.16, cc=TRIM, cp=0.06, kind='panel'); F.done(ends='', cap=False)
F = wall((-8.8, -12.9), (-8.8, 4.2), 5.0, 23.6, WALL, yg=lambda s: 5.9); L = F.L; street_wing(F, L, [2.2, 6.4, 10.6, 14.7], lambda i: i == 3); F.done(ends='', cap=False)
t.box('plaster', -8.6, U0, -12.7, 4.0, 23.6, 24.35, WALL, 'bt'); t.mould([(U0, -12.7), (-8.6, -12.7), (-8.6, 4.0), (U0, 4.0)], [(0.0, 24.15), (0.08, 24.2), (0.08, 24.38), (-0.4, 24.4), (-0.4, 24.2)], TRIM, False); t.face('metal', [(U0, -12.7, 25.0), (-8.3, -12.7, 24.2), (-8.3, 3.7, 24.2), (U0, 3.7, 25.0)], ROOF, (-0.15, 0, 1))
for u, v in ((30.2, 3.3), (-7.8, 3.3)): t.lathe('metal', u, v, [(0.3, 24.3), (0.12, 24.42), (0.08, 24.85), (0.14, 24.92), (0.5, 25.08), (0.68, 25.36), (0.66, 25.4), (0.48, 25.2), (0.0, 25.14)], BRONZE, 14)


# ================================================================ the new wing by the canal: a canopy, a wall of glass, the round porch, the fly block in stone bands, the chimney
def new_wall(a, b, y0, y1, yg, col=NEW, grooves=0.0, base=None):
    F = wall(a, b, y0, y1, col, yg=yg)
    if grooves:
        y = (base or y0) + grooves
        Fk, F.k = F.k, f
        while y < y1 - 0.3: F.box('paint', 0, F.L, 0, 0.006, y, y + 0.045, dim(col, 0.6), 'blr'); y += grooves
        F.k = Fk
    return F


GD = 0x4f4a48                                                                        # (the dark bronze of its frames and eaves)
# the canopy and the glass behind it
t.box('plaster', -20.5, -8.85, -2.0, 3.7, 9.35, 10.45, NEW, ''); t.box('metal', -20.6, -8.85, -2.0, 3.8, 10.45, 10.55, GD, ''); flat('paint', -20.2, -9.0, -1.8, 3.4, 9.34, 0xf3e9dc)
for u in (-19.6, -15.7, -11.9): t.lathe('plaster', u, 3.0, [(0.26, 5.4), (0.22, 5.6), (0.22, 9.35)], TRIM, 12, False); S.post(*W(u, 3.0), 0.3, 9.0)
F = wall((-20.5, -2.0), (-8.85, -2.0), 5.0, 9.4, GD, part='metal', yg=lambda s: 5.9); F.win(3.3, 5.6, 6.0, 9.1, panes=(5, 2), frame=GD, depth=0.12, sill=None, curtain=False, lit=True); F.win(8.9, 4.6, 6.0, 9.1, panes=(4, 2), frame=GD, depth=0.12, sill=None, curtain=False, lit=True); F.done(ends='', cap=False)
F = wall((-21.7, -3.7), (-8.85, -3.7), 10.4, 20.4, NEW, yg=lambda s: 5.0); F.win(F.L / 2, F.L - 0.8, 10.9, 16.6, panes=(9, 3), frame=GD, fw=0.12, depth=0.2, sill=None, curtain=False, lit=False, bar=0.07, tone=0x9fb4bb); F.mould(0, F.L, 16.6, [(0.0, 0), (0.1, 0.05), (0.14, 0.3), (0.45, 0.5), (0.45, 0.7), (0.0, 0.78)], TRIM)
for s in bays(F.L, 9): F.win(s, 0.95, 17.9, 19.3, panes=(2, 2), frame=GD, depth=0.2, sill=None, curtain=False)
F.done(ends='', cap=False)
for a, b in (((-21.7, -31.7), (-21.7, -3.7)),):
    F = wall(a, b, 17.6, 20.4, NEW, yg=lambda s: 5.0)
    for s in bays(F.L, 9): F.win(s, 1.7, 18.3, 19.7, panes=(3, 1), frame=GD, depth=0.18, sill=None, curtain=False)
    F.done(ends='', cap=False)
t.box('metal', -22.6, U0 - 0.1, -31.7, -2.9, 20.4, 20.62, GD, ''); t.face('metal', [(-22.5, -31.7, 20.62), (-15.0, -31.7, 21.9), (-15.0, -3.0, 21.9), (-22.5, -3.0, 20.62)], ROOF2, (-0.17, 0, 1)); t.face('metal', [(-15.0, -31.7, 21.9), (U0, -31.7, 21.5), (U0, -3.0, 21.5), (-15.0, -3.0, 21.9)], ROOF2, (0.05, 0, 1)); t.face('plaster', [(-22.5, -2.95, 20.6), (U0, -2.95, 20.6), (U0, -2.95, 21.5), (-15, -2.95, 21.9)], NEW, (0, 1, 0))
t.box('plaster', -8.9, U0, -19.8, -13.0, 20.0, 26.5, WALL, 'b'); hip(-9.2, U0, -20.1, -12.7, 26.5, 27.6, -8.4, U0, ROOF, 'u')      # (the stair's head behind the left wing)
# the canal side: pairs of windows between flat pillars, small ones low down, balusters on the parapet
F = new_wall((-31.2, -20.8), (-31.2, -1.1), 2.6, 17.0, lambda s: gy(-32.4, -20.8 + s)); L = F.L; n = 6
for i, s in enumerate(bays(L, n, 0.3)):
    for g in (-1, 1): F.win(s + g * 0.62, 0.86, 11.6, 14.3, panes=(2, 3), frame=GD, depth=0.24, sill=None, curtain=False, bar=0.03); F.box('plaster', s + g * 1.2 - 0.12, s + g * 1.2 + 0.12, 0, 0.09, 11.4, 14.5, TRIM, '')
    F.box('plaster', s - 0.12, s + 0.12, 0, 0.09, 11.4, 14.5, TRIM, ''); F.box('plaster', s - 1.4, s + 1.4, 0, 0.14, 11.22, 11.42, TRIM, ''); F.box('plaster', s - 1.4, s + 1.4, 0, 0.16, 14.45, 14.78, TRIM, '')
    if i == 4: F.door(s, 1.1, gy(-32.4, -20.8 + s) + 0.05, gy(-32.4, -20.8 + s) + 2.5, col=GD, leaves=1, depth=0.25, kind='glass')
    else: F.win(s, 0.8, 5.7, 6.9, panes=(1, 1), frame=GD, depth=0.24, sill=None, curtain=False)
for i in range(n + 1): s = 0.3 + (L - 0.6) * i / n; F.pilaster(s - 0.28, s + 0.28, 9.4, 15.6, TRIM, 0.1)
F.string(0, L, 9.2, TRIM, 0.2, 0.08); F.mould(0, L, 15.6, [(0.0, 0), (0.08, 0.02), (0.08, 0.4), (0.12, 0.6), (0.42, 0.86), (0.42, 1.1), (0.0, 1.2)], TRIM); F.done(ends='', cap=False)
baluster_row([(-31.0, -20.8), (-31.0, -1.3), (-22.4, -1.3)], 16.95, 1.0); flat('metal', -31.2, -21.7, -31.7, -1.1, 16.9, dim(ROOF2, 0.95))
for v in (-6.5, -12.5, -18.5): t.box('metal', -24.6, -23.0, v - 0.8, v + 0.8, 16.9, 17.7, 0xc8d0d2, 'b')
F = new_wall((-31.2, -1.1), (-21.7, -1.1), 9.8, 17.0, lambda s: 4.0)
for s in bays(F.L, 3): F.win(s, 1.5, 11.6, 14.3, panes=(3, 3), frame=GD, depth=0.24, case=0.14, cc=TRIM, cp=0.06, sill=None, curtain=False)
F.mould(0, F.L, 15.6, [(0.0, 0), (0.08, 0.02), (0.08, 0.4), (0.12, 0.6), (0.42, 0.86), (0.42, 1.1), (0.0, 1.2)], TRIM); F.done(ends='', cap=False)
# the low front house in broad white boards, and its round porch
for a, b in (((-33.8, 19.2), (-20.5, 19.2)), ((-33.8, -1.1), (-33.8, 19.2)), ((-20.5, 19.2), (-20.5, -3.7))): F = new_wall(a, b, 2.4, 10.3, lambda s, a=a, b=b: 4.4, NEW, 0.86, 5.4); F.box('metal', -0.1, F.L + 0.1, -0.3, 0.14, 10.3, 10.48, GD, ''); F.done(ends='', cap=False)
F = q.front((-33.8, -1.1), (-33.8, 19.2), 10.0, 5.0, NEW, proud=0.0)
for s in (4.0, 8.0, 12.0, 16.0): F.box('metal', s - 0.8, s + 0.8, 0, 0.03, 7.2, 8.6, GD, ''); F.box('glass', s - 0.72, s + 0.72, 0.02, 0.04, 7.28, 8.52, 0x7f9299, 'btlr')
flat('metal', -33.8, -20.5, -1.1, 19.2, 10.4, 0xa9adab); t.box('metal', -31, -24, 2.5, 12, 10.4, 10.9, 0xb9bdbb)
pc = (-24.7, 20.3); g0 = 5.15; t.lathe('stone', *pc, [(3.15, g0 - 0.5), (3.15, g0 + 0.22), (3.0, g0 + 0.26), (0, g0 + 0.26)], 0xc9c6be, 24)
t.lathe('glass', *pc, [(2.08, g0 + 0.7), (2.08, 8.5)], 0x8ba0a6, 20, False); t.lathe('plaster', *pc, [(2.14, g0 + 0.24), (2.14, g0 + 0.72), (2.0, g0 + 0.72)], TRIM, 20, False)
for i in range(20): a = 2 * math.pi * i / 20; q.bar('metal', (pc[0] + 2.1 * math.cos(a), pc[1] + 2.1 * math.sin(a), g0 + 0.7), (pc[0] + 2.1 * math.cos(a), pc[1] + 2.1 * math.sin(a), 8.5), 0.07, 0.07, GD, 'be')
for y in (6.8, 7.7): q.lathe('metal', *pc, [(2.09, y - 0.03), (2.12, y - 0.03), (2.12, y + 0.03), (2.09, y + 0.03)], GD, 20, False)
for i in range(7): a = math.radians(-30 + 40 * i); t.lathe('plaster', pc[0] + 2.75 * math.cos(a), pc[1] + 2.75 * math.sin(a), [(0.22, g0 + 0.24), (0.17, g0 + 0.36), (0.17, 8.5)], TRIM, 10, False)
t.lathe('plaster', *pc, [(1.9, 8.5), (2.95, 8.5), (2.95, 9.0), (3.03, 9.06), (3.03, 9.4), (3.16, 9.5), (3.16, 9.95), (3.0, 9.95)], TRIM, 28, False); t.lathe('metal', *pc, [(3.0, 9.95), (3.3, 9.95), (3.3, 10.12), (2.7, 10.2), (2.7, 10.55), (2.85, 10.55), (2.85, 10.7), (2.1, 10.85), (2.1, 11.15), (2.2, 11.2), (1.2, 11.75), (0, 11.95)], GD, 28)
# the fly block: a white foot, bands of grey-violet stone, its windows, the strip of glass at the canal, the glazed top under a hipped roof
for (a, b), kind in ((((-31.2, -59.7), (-31.2, -31.7)), 'c'), (((-21.0, -59.7), (-31.2, -59.7)), 'r')):
    top = 21.0; F = new_wall(a, b, 2.6, top, lambda s, kind=kind: 4.0, VIOLET, 0.62, 9.2); F.zone(2.6, 9.2, NEW); F.box('stone', 0, F.L, 0, 0.05, 9.15, 9.3, dim(VIOLET, 0.92), '')
    if kind == 'c':
        for s in (2.6, 6.4):
            for y in (10.4, 13.7, 17.0): F.win(s, 1.05, y, y + 1.7, panes=(2, 2), frame=GD, depth=0.25, sill=None, curtain=False)
        F.win(11.6, 3.4, 9.7, 19.8, panes=(4, 9), frame=GD, fw=0.1, depth=0.2, sill=None, curtain=False, lit=False, bar=0.06, tone=0x9fb4bb); F.door(6.0, 1.5, 4.2, 6.8, col=GD, depth=0.3, kind='glass'); F.box('metal', 4.7, 7.3, 0, 1.3, 7.1, 7.18, GD, '')
        for s in (17.0, 20.5, 24.0): F.win(s, 1.05, 17.0, 18.7, panes=(2, 2), frame=GD, depth=0.25, sill=None, curtain=False); F.win(s, 1.05, 13.4, 15.1, panes=(2, 2), frame=GD, depth=0.25, sill=None, curtain=False)
    else:
        for y, h in ((9.9, 2.9), (14.0, 2.3), (17.5, 2.3)): F.win(5.6, 1.7, y, y + h, panes=(2, 3), frame=GD, depth=0.25, sill=None, curtain=False)
        for y in (6.9, 10.9, 13.4, 16.6): F.win(1.5, 0.85, y, y + 0.85, panes=(1, 1), frame=GD, depth=0.22, sill=None, curtain=False)
    F.mould(0, F.L, top - 0.45, [(0.0, 0), (0.1, 0.05), (0.16, 0.25), (0.55, 0.35), (0.55, 0.55), (0.0, 0.6)], GD, 'metal'); F.done(ends='', cap=False)
flat('metal', -31.2, -21.0, -59.7, -53.0, 21.0, 0xa9adab)
for u, v in ((-29.2, -57.6), (-26.0, -57.6), (-22.9, -57.6), (-29.2, -55.0), (-26.0, -55.0)): q.box('metal', u - 1.1, u + 1.1, v - 0.9, v + 0.9, 21.2, 22.6, 0xd4d8d8); q.lathe('metal', u, v, [(0.7, 22.6), (0.7, 22.75), (0.6, 22.75), (0.0, 22.62)], 0x6d7274, 10)
F = new_wall((U0, -53.0), (-31.2, -53.0), 4.0, 23.4, lambda s: 4.4, VIOLET, 0.62, 9.2); F.zone(4.0, 9.2, NEW)
for s in (3.0, 6.6, 13.4, 17.0):
    for y in (10.4, 14.0, 17.6): F.win(s, 1.5, y, y + 2.2, panes=(2, 3), frame=GD, depth=0.25, sill=None, curtain=False)
F.done(ends='', cap=False); F = new_wall((-31.2, -53.0), (-31.2, -31.7), 20.5, 23.4, lambda s: 4.0, VIOLET, 0.62); F.done(ends='', cap=False); F = wall((-31.2, -31.7), (-21.7, -31.7), 16.8, 23.4, VIOLET); F.done(ends='', cap=False)
t.box('metal', -32.0, U0, -53.8, -31.0, 23.4, 23.68, GD, ''); flat('metal', -31.8, U0, -53.6, -31.2, 23.7, ROOF2)
for (a, b), n in zip(sides(-28.2, -14.0, -48.4, -34.6), (5, 5, 5, 5)): F = wall(a, b, 23.7, 25.6, GD, part='metal'); [F.win(s, F.L / n - 0.3, 24.0, 25.4, panes=(2, 1), frame=GD, depth=0.1, sill=None, curtain=False) for s in bays(F.L, n)]; F.done(ends='', cap=False)
hip(-28.9, -13.3, -49.1, -33.9, 25.6, 29.7, -21.9, -20.3, ROOF2, 'u'); t.box('metal', -29.0, -13.2, -49.2, -33.8, 25.45, 25.62, GD, '')
# the low house and the box at the canal, and the tall chimney on it
F = wall((-31.2, -44.7), (-37.4, -44.7), 2.4, 12.0, NEW, yg=lambda s: 3.3); [(F.win(3.1 + g * 1.35, 0.95, 8.4, 10.1, panes=(2, 2), frame=GD, depth=0.24, sill=None, curtain=False), F.box('plaster', 3.1 + g * 1.35 - 0.68 - 0.1, 3.1 + g * 1.35 - 0.68 + 0.1, 0, 0.08, 8.1, 10.4, TRIM, '')) for g in (-1, 0, 1)]; F.box('plaster', 0.7, 5.5, 0, 0.14, 7.9, 8.12, TRIM, ''); F.box('plaster', 0.7, 5.5, 0, 0.16, 10.35, 10.7, TRIM, ''); F.string(0, F.L, 6.2, TRIM, 0.2, 0.08); F.mould(0, F.L, 11.3, [(0.0, 0), (0.1, 0.05), (0.4, 0.45), (0.4, 0.68), (0.0, 0.76)], TRIM); F.done(ends='', cap=False)
F = wall((-37.4, -44.7), (-37.4, -28.0), 1.6, 12.0, NEW, yg=lambda s: 3.0); [F.win(s, 1.1, 8.2, 9.9, panes=(2, 2), frame=GD, depth=0.24, sill=None, curtain=False) for s in bays(F.L, 5)]; F.string(0, F.L, 6.2, TRIM, 0.2, 0.08); F.mould(0, F.L, 11.3, [(0.0, 0), (0.1, 0.05), (0.4, 0.45), (0.4, 0.68), (0.0, 0.76)], TRIM); F.done(ends='', cap=False)
flat('metal', -37.4, -31.2, -44.7, -28, 12.0, 0xa9adab); baluster_row([(-31.4, -44.5), (-37.2, -44.5), (-37.2, -28.0)], 12.06, 0.95)
for a, b in sides(-38.0, -31.2, -28.0, -20.8): F = wall(a, b, 1.8, 16.4, NEW, yg=lambda s: 3.2); F.string(0, F.L, 9.2, TRIM, 0.2, 0.08); F.mould(0, F.L, 15.4, [(0.0, 0), (0.08, 0.02), (0.08, 0.4), (0.12, 0.5), (0.42, 0.76), (0.42, 1.0), (0.0, 1.1)], TRIM); F.done(ends='', cap=False)
flat('metal', -38, -31.2, -28, -20.8, 16.4, 0xa9adab); baluster_row(ring(-37.8, -31.4, -27.8, -21.0), 16.5, 0.95, closed=True)
ch = (-34.6, -24.4); t.lathe('plaster', *ch, [(1.55, 16.4), (1.55, 18.6), (1.75, 18.8), (1.75, 19.1), (1.42, 19.3), (1.36, 22.0), (1.44, 22.05), (1.44, 22.25), (1.34, 22.3), (1.28, 25.4), (1.36, 25.45), (1.36, 25.65), (1.26, 25.7), (1.2, 28.8), (1.28, 28.85), (1.28, 29.05), (1.18, 29.1), (1.12, 33.2), (1.4, 33.5), (1.46, 34.0), (1.3, 34.1), (1.3, 35.1), (1.42, 35.2), (1.42, 35.5), (0.85, 35.5), (0.85, 34.6), (0, 34.6)], WALL, 8); t.box('plaster', ch[0] - 1.9, ch[0] + 1.9, ch[1] - 1.9, ch[1] + 1.9, 16.4, 17.0, TRIM)
# ================================================================ behind: the scene house, its round end, a low white house with a wall of dots
for a, b, n in (((2.0, -72.7), (2.0, -56.4), 4), ((20.5, -56.4), (20.5, -72.7), 4), ((U1 + 0.1, -56.4), (20.5, -56.4), 1), ((2.0, -56.4), (A0, -56.4), 1)):
    F = wall(a, b, 4.2, 23.4, WALL, yg=lambda s: 5.5); F.zone(4.2, 9.6, LOW); F.string(0, F.L, 9.6, TRIM, 0.3, 0.12); F.mould(0, F.L, 22.4, [(0.0, 0), (0.1, 0.05), (0.14, 0.3), (0.5, 0.62), (0.5, 0.9), (0.0, 1.0)], TRIM)
    for s in bays(F.L, n):
        for y, h in ((6.6, 1.6), (10.9, 2.8), (15.2, 2.8), (19.4, 1.7)): F.win(s, 1.35, y, y + h, panes=(2, 3 if h > 2 else 2), frame=FRAME, depth=0.26, case=0.0, sill=0xd8d2c6 if h > 2 else None, curtain=False)
    F.done(ends='', cap=False)
c = (11.25, -72.7); R_ = 9.2; n = 9; p = [(c[0] - R_ * math.cos(math.pi * i / n), c[1] - 6.6 * math.sin(math.pi * i / n)) for i in range(n + 1)]
for i, (a, b) in enumerate(zip(p, p[1:])):
    F = wall(b, a, 4.2, 23.4, WALL, yg=lambda s: 5.9); F.zone(4.2, 9.6, LOW); F.string(0, F.L, 9.6, TRIM, 0.3, 0.12); F.mould(0, F.L, 22.4, [(0.0, 0), (0.1, 0.05), (0.14, 0.3), (0.5, 0.62), (0.5, 0.9), (0.0, 1.0)], TRIM)
    for y, h in ((6.6, 1.6), (10.9, 2.8), (15.2, 2.8), (19.4, 1.7)): F.win(F.L / 2, 1.2, y, y + h, panes=(2, 3 if h > 2 else 2), frame=FRAME, depth=0.26, case=0.0, sill=None, curtain=False)
    F.done(ends='', cap=False); t.face('metal', [(*b, 23.4), (*a, 23.4), (c[0], -72.7, 28.4)], ROOF, (a[0] + b[0] - 2 * c[0], a[1] + b[1] - 2 * c[1], 9))
for g in (-1, 1): t.face('metal', [(c[0] + g * 9.6, -56.4, 23.35), (c[0] + g * 9.6, -72.7, 23.35), (c[0], -72.7, 28.4), (c[0], -56.4, 28.4)], ROOF, (g * 0.5, 0, 1))
LB = 0xf2f1ee
for (a, b), kind in zip(sides(-26.3, -2.0, -100.0, -62.9), 'frbl'):
    F = wall(a, b, 3.4, 11.4, LB, yg=lambda s: 4.3); n = round(F.L / 3.0); Fk, F.k = F.k, f
    for i in range(1, n): F.box('paint', F.L * i / n - 0.015, F.L * i / n + 0.015, 0, 0.005, 4.4, 11.3, 0xb9b9b6, 'bt')
    F.box('paint', 0, F.L, 0, 0.005, 8.0, 8.03, 0xb9b9b6, 'lr')
    if kind in 'fl':                                                                 # (a leaning pattern of small holes)
        for i in range(18):
            for j in range(7):
                s = (F.L * 0.3 if kind == 'f' else F.L * 0.8) + (j - 3) * 0.44 * (0.25 + 0.75 * (1 - i / 18)); y = 4.9 + i * 0.33; r = 0.12 * (1 - 0.55 * i / 18) * (1 - abs(j - 3) / 6)
                F.quad('paint', [(s - r, 0.008, y), (s, 0.008, y - r), (s + r, 0.008, y), (s, 0.008, y + r)], 0x5d6166, F.dirs()[0])
    F.k = Fk
    if kind in 'rbl': [F.win(s, 1.5, 7.2, 9.0, panes=(2, 1), frame=GD, depth=0.15, sill=None, curtain=False) for i, s in enumerate(bays(F.L, max(2, round(F.L / 5.5)))) if kind != 'l' or s < F.L * 0.66]
    F.done(ends='', cap=False)
hip(-26.6, -1.7, -100.3, -62.6, 11.4, 13.2, -92, -71, ROOF2)

# ================================================================ the bed before the portico: a stone border, perennials, balls of clipped box (the garden behind it: bastejkalns.py)
from greenkit import Green, LEAF

g_ = Green(S, k, f, t, O); rrect = lambda u0, u1, v0, v1, r: sbox(u0 + r, v0 + r, u1 - r, v1 - r).buffer(r, 3); noise = g_.noise
I_ = rrect(-2.2, 24.6, 27.6, 39.4, 1.4); Q_ = rrect(-3.7, 26.1, 26.5, 41.0, 1.6); g_.carpet(Q_.difference(I_), 0xd9d6d2, 0.13, 'slabs'); g_.edge(Q_, 0.13, 0xcbc7c2); g_.edge(I_, 0.13, 0xcbc7c2, -1)
bed = lambda u, v: 0.1 + 0.42 * min(1.0, max(0.0, min(u + 2.2, 24.6 - u, v - 27.6, 39.4 - v)) / 1.6) ** 0.6 * (0.55 + 0.75 * noise(u, v)); PAL = (0x9d8fd0, 0xf5f2f7, 0xe79ab4, 0xc9b4e6, 0xf2d58a, 0x7f9fd6)
tint = lambda u, v: mixed(mixed(0x7fa06e, 0x5e8a54, noise(v, u)), PAL[int(u * 0.35 + 3 * noise(u, v)) % 6], 0.1 + 1.1 * max(0, noise(u * 2.3 + 3, v * 2.6) - 0.42)); g_.mound(-2.1, 24.5, 27.7, 39.3, bed, tint, 24, 11, 'grit')
drift = lambda u, v: (0x8f7fce, 0xf5f2f7, 0xe58aab, 0xb9a0e0)[int((noise(u * 0.6, v * 0.8) + 0.12 * noise(v * 3 + 3, u * 2.7)) * 6) % 4]; g_.bloom(I_.buffer(-0.12), drift, 0.03, 0.5, bed, 0.16, 0x557f4c, 3, 0.4)
balls = [(-0.6, 29.6, 0.8), (3.4, 30.2, 0.95), (8.2, 29.2, 0.7), (13.0, 30.4, 1.0), (17.6, 29.4, 0.75), (22.8, 30.0, 0.9), (1.2, 37.6, 0.85), (6.4, 36.8, 0.7), (11.0, 37.8, 0.95), (15.8, 37.0, 0.75), (20.4, 37.8, 0.9), (23.4, 35.4, 0.65)]
for u, v, r in balls: g_.ball(u, v, r, n=46, y=gy(u, v) + 0.12)
for i in range(300):
    u, v = g_.r.uniform(-1.9, 24.3), g_.r.uniform(27.9, 39.1)
    if any(math.hypot(u - a, v - b) < r for a, b, r in balls): continue
    h = g_.r.uniform(0.26, 0.62); g_.plant(u, v, gy(u, v) + bed(u, v) - 0.08, h, 0.08 + h * 0.2, mixed(0x5e8a54, 0x74996a, g_.r.rand()), drift(u, v) if i % 4 else None, 3, 0.055)

# ================================================================ what a car meets, what the map leaves out
OUT = [(P0, PV), (P1, PV), (P1, V1), (U1, V1), (U1, 4.2), (31.2, 4.2), (31.2, -53.0), (24.8, -53.0), (24.8, -56.4), (20.5, -56.4), (20.5, -72.7)] + p[::-1] + [(2.0, -72.7), (2.0, -59.1), (-21.0, -59.7), (-31.2, -59.7), (-31.2, -44.7), (-37.4, -44.7), (-37.4, -28.0), (-38.0, -28.0), (-38.0, -20.8), (-31.2, -20.8), (-31.2, -1.1), (-33.8, -1.1), (-33.8, 19.2), (-27.4, 19.2)] + [(pc[0] + 3.1 * math.cos(math.radians(a)), pc[1] + 3.1 * math.sin(math.radians(a))) for a in (150, 120, 90, 60, 30, 0)] + [(-20.5, 19.2), (-20.5, -2.0), (-8.8, -2.0), (-8.8, 4.2), (U0, 4.2), (U0, V1), (P0, V1), (P0, PV)]
MD = X[2] + 1.675; OPEN = [((P0, PV), (MD - DW / 2, PV)), ((MD + DW / 2, PV), (P1, PV)), ((31.2, 4.2), (31.2, DG + 1.7)), ((31.2, DG - 1.7), (31.2, -53.0))]
for a, b in [e for e in zip(OUT, OUT[1:]) if e not in (((P0, PV), (P1, PV)), ((31.2, 4.2), (31.2, -53.0)))] + OPEN:
    if math.hypot(a[0] - b[0], a[1] - b[1]) > 0.3: S.wall(W(*a), W(*b), top=16.0, half=0.15)
q_ = [(-26.3, -62.9), (-2.0, -62.9), (-2.0, -100.0), (-26.3, -100.0), (-26.3, -62.9)]
for a, b in zip(q_, q_[1:]): S.wall(W(*a), W(*b), top=11.0, half=0.15)
S.clear(*[W(*a) for a in ((-2.6, 27), (25, 27), (25, 40), (-2.6, 40))])
from flatwork import gone
gone(S, M, [W(*a) for a in ((-44, -102), (36, -102), (36, 31), (-44, 31))])
for h in S.houses: h['reach'] += 9                                                 # (the thin things the scan gave the same foot a little further out go with the house)
# (the map's ground plan has the yard behind the stage, the court under the canopy and strips along the canal as house: free, or a car would stop at nothing there)
for u0, u1, v0, v1 in ((-6, 34, -93.5, -58), (-35, -21, -64, -59.9), (-35.5, -31.4, -60, -44.9), (-42.5, -38.2, -37, -2), (-39, -37.6, -37, -28.2), (-38.2, -31.4, -20.6, -1.3), (-36.5, -34, -4, 31), (-36, -27.6, 19.4, 31), (-20.3, -9, -1.8, 12.5), (-7, 1.8, 10.5, 15.5), (20.7, 29, 10.5, 15.5), (31.4, 35, -54, 6), (24.9, 28, -57, -53.2)): S.free(*W((u0 + u1) / 2, (v0 + v1) / 2), 151.9, (u1 - u0) / 2, (v1 - v0) / 2)
# (the scan had a mound of a metre under the canopy: the court lies level)
S.plan['level'] = [[5.75, *[round(c, 2) for a in ((-24.5, -7), (-6.5, -7), (-6.5, 9.5), (-24.5, 9.5)) for c in W(*a)]]]
k.shade(1.6, 20, 0.6, ground=G); f.shade(0.5, 8, 0.35, others=[k]); joined(k)
S.save(dict(main=k, fine=f))
