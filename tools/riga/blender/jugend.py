"""Riga's Art Nouveau (Jugendstil) ornament, small and light, for any front of the kit (tools/tln/blender/fronts.py: s metres along it, o metres out of its face, y the
map's height). Everything takes a Front F first; what is thin goes to the kit drawn from near alone if F has one (`F.kf`, as Turn.front gives it).

    F = front(S, T, a, b, 23.4, 0xdfd9c6)                          # a wall of the map from a to b (x, z), a on the left from the street, its own ground under it
    face(F, 11.3, 14.0, 1.1, 'helmet', C); finial(F, 4, -.2, 24, 1.1, C)   # heads: 'woman', 'medusa', 'scream', 'helmet', 'lion', 'horned' (some 200 triangles each)
    sphinx(F, 6.7, 0.9, 3.4, 1.5, C); lion(F, 2.4, 0.4, 22.6, 1.9, C); lion_walks(...); woman(F, 7.6, 0.25, 9.4, 2.4, C, arm=1)
    garland(F, 4, 6, 12.0, 0.4, C); drop(F, 4.75, 15.0, 13.0, 0.3, C); medallion(F, 5, 18.4, 0.5, C); rings(...); urn(F, 9.7, 0.6, 9.4, 1.4, C)
    pilaster(F, 4.75, 0.7, 9.4, 20.0, C, head='woman')            # a flat pillar with grooves, a head on its capital and a drop under it
    balcony(F, 7.4, 15.7, 12.9, 0.9, C, brackets=(7.4, 9.8), bow=0.3, rail='iron')
    O = oriel(F, 6.6, 4.6, 9.5, 18.2, 1.0, C, kind='poly')         # its faces are Fronts themselves: O.f[1].win(...); O.done() makes its walls, its foot and its roof
    O = tower(S, T, (x, z), r, a0, a1, n, y0, y1, C)               # a round corner, its faces Fronts too; O.balcony(y, 1.0, C), O.turned(profile, C)
    eave(F, s0, s1, y, C, p=1.0, h=1.3, every=1.5)                 # a deep cornice on scrolled brackets
    odd(F, disc(8.5, 18.7, .75), bars=...)                         # a window of any outline (keyhole, ellipse, T, parabola: flatwork.py's polygons)
    backing(F, 21.0); body(S, T, poly, fronts, ...)                # the back of what stands up over the roof; the house's own body and roofs behind its fronts
    courses(F, 3.2, 9.4, 0.7, C)                                   # grooved stone rows between the openings that are cut by then

A front's top line may be any list of (s, y): `arch(s0, s1, y, rise)` gives a bow of one, and an opening cut through a top that stands over the roof shows the sky.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fronts                                                     # noqa: E402
import shapely                                                    # noqa: E402
from figurines import ball, capsule, cast, man, melt, stand       # noqa: E402
from flatwork import arched, disc, fill, geoms, join, line, mirror, plate, rect, rim, shift, smooth, strip, twin  # noqa: E402,F401
from hel import M                                                 # noqa: E402
from parts import dim, mixed, soft                                      # noqa: E402,F401
from shapely.geometry import Point, Polygon                       # noqa: E402

fronts.N_ARC = 5                                                  # (an arched head in six pieces: Riga's streets have hundreds)
IRON = 0x3a3d45


def near(F):
    """The same front writing into the kit that is drawn from near only."""
    if not getattr(F, 'kf', None): return F
    if getattr(F, '_near', None) is None: F._near = twin(F, F.kf)
    return F._near


def front(S, T, a, b, top, col, **o):
    A, B = S.uv(a), S.uv(b); L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    yg = lambda s: float(M.ground(a[0] + d[0] * s - d[1] * 0.8, a[1] + d[1] * s + d[0] * 0.8)); lo = min(yg(L * i / 6) for i in range(7)); o.setdefault('proud', 0.2)
    F = T.front(A, B, top, lo - 0.4, col, yg=yg, **o); F.wa, F.wb = a, b; return F


def arch(s0, s1, y, rise, n=8):
    """A bow of a top line from (s0, y) to (s1, y)."""
    m, h = (s0 + s1) / 2, (s1 - s0) / 2; R = (h * h + rise * rise) / (2 * rise) if rise else 0; return [(m - h * math.cos(math.pi * i / n) if rise >= h * 0.95 else s0 + (s1 - s0) * i / n, y + (rise * math.sin(math.pi * i / n) if rise >= h * 0.95 else math.sqrt(max(0, R * R - (s0 + (s1 - s0) * i / n - m) ** 2)) - (R - rise))) for i in range(n + 1)]


# ---------------------------------------------------------------- heads and beasts: a field of distances, thinned once, laid as often as wanted
_made = {}


def made(name, make):
    if name not in _made: _made[name] = make()
    return _made[name]


def lay(F, Q, s, o, y, h, col, tall=1.0, part='plaster', turn=0.0, flip=False):
    """A cast body on a front, looking straight out of it (turn: degrees to the right as one sees it)."""
    a = math.radians(turn); fu, fv = F.n[0] * math.cos(a) + F.d[0] * math.sin(a), F.n[1] * math.cos(a) + F.d[1] * math.sin(a); V, T = Q
    if flip: V = V * np.array([-1, 1, 1], V.dtype); T = T[:, ::-1]
    stand(F.k, part, (V, T), *F.P(s, o, 0)[:2], y, h, (fu, fv), col, tall)


def finial(F, s, o, y, h, col, kind='helmet'):
    """A head that stands free over a roof, seen all round: the relief before, the round of its helmet or hair behind."""
    face(F, s, y, h, kind, col, o, main=True); round_(F, s, o, [(h * r, y + h * t) for r, t in ((.22, -.1), (.3, .1), (.4, .42), (.45, .74), (.38, .96), (.2, 1.12), (0, 1.16))], col, 180, 360, 7)


def _mask(kind, small=False):
    """A human face as a carver's relief on the wall (woman, medusa, scream, helmet): its lines run through eyes, nose and mouth, its hair stands round it. Chin at 0, crown at 1.1."""
    tiny = small == 2; H = [0, 21, 58] if tiny else [0, 20, 40, 62] if small else [0, 8, 19, 30, 45, 64]; Z = [-.09, .08, .2, .27, .345, .46, .55, .64, .84, 1.1] if tiny else [-.09, .05, .14, .19, .214, .245, .335, .46, .545, .618, .74, .9, 1.1] if small else [-.09, .04, .1, .19, .214, .24, .305, .345, .46, .545, .58, .618, .72, .82, .98, 1.1]
    g = lambda x, m, w: math.exp(-((x - m) / w) ** 2); V, C = [], []; roar = kind == 'scream'; hat = kind == 'helmet'
    for z in Z:
        R = .31 * math.sqrt(max(.02, 1 - ((z - .53) / .64) ** 2)); row = [(R * math.sin(math.radians(a)), .1 + .25 * math.cos(math.radians(a)) * min(1, R / .24), 0) for a in H]; w = .5 + .5 * math.sin(z * 23 + .6 if not small else z * 40); row += [(R + .07 + .02 * w, .2 + .05 * w, 1), (R + .15 + .03 * w, 0.0, 2)]
        L = []
        for x, y, hair in row:
            q = x / 1.22; c = 1.0
            if z in (Z[0], Z[-1]): y = 0.0; c = .8
            elif hair: c = (.74 + .3 * w) if hair == 1 else .66
            elif z > .75: y = .1 + .29 * math.sqrt(max(0, 1 - (x / .36) ** 2 - ((z - .78) / .36) ** 2)) + (.02 * math.sin(z * 40 + x * 14) if not hat else (.07 if x < .01 else .02)); c = (.66 if x < .01 else .88 + .14 * math.sin(z * 40 + x * 14)) if not hat else 1.0
            else:
                y += (.025 + .1 * (.612 - z) / .27) * g(q, 0, .026 + .024 * (.612 - z) / .27) if .33 < z < .6 else 0
                y += .032 * g(z, .618, .035) * g(q, .08, .1) - .062 * g(z, .54, .045) * g(q, .09, .055) + .036 * g(z, .545, .02) * g(q, .09, .03) + .02 * g(z, .42, .08) * g(q, .12, .05) + .036 * g(z, .09, .05) * g(q, 0, .07)
                if roar: o_ = g(z, .195, .055) * g(q, 0, .075); y += -.2 * o_ + .05 * g(z, .275, .03) * g(q, 0, .1) + .03 * g(z, .66, .03) * g(q, .04, .04); c = 1 - .8 * o_
                else: y += .042 * g(z, .243, .02) * g(q, 0, .06) + .04 * g(z, .188, .024) * g(q, 0, .052) - .03 * g(z, .214, .008) * g(q, 0, .07); c = 1 - .5 * g(z, .214, .012) * g(q, 0, .07)
                c -= (.85 if roar else .7) * g(z, .555, .035) * g(q, .09, .05) + .45 * g(z, .305, .025) * g(q, 0, .06) + .12 * g(z, .15, .03) * g(q, 0, .06); c = max(c, .8) if not (roar or small) and z == .545 and .07 < q < .1 else c
                if x > R * .85: c *= .7; y *= .82                      # (the crease where the hair begins)
                if z > .7: y += .06 if hat else -.02; c = 1.0 if hat else .74
            L.append((x, y, max(.2, min(1.05, c))))
        for x, y, c in [(-x, y, c) for x, y, c in L[:0:-1]] + L: V.append((x, y, z)); C.append(c)
    n = 2 * len(H) + 3; T = []
    for j in range(len(Z) - 1):
        for i in range(n - 1): q = [j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i]; T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if i < n / 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    if kind in ('medusa', 'scream'):
        for i in range(9):
            a = math.pi * (i / 8 * 1.3 - .15); r0, r1, w = .36, .68 if i % 2 else .57, .1; o = len(V); ca, sa = math.cos(a), math.sin(a); V.extend([(ca * r0 - sa * w, .0, .54 + sa * r0 * 1.15 + ca * w), (ca * r0 + sa * w, .0, .54 + sa * r0 * 1.15 - ca * w), (ca * r0 * 1.05, .19, .54 + sa * r0 * 1.2), (ca * r1, .02, .54 + sa * r1 * 1.15)]); C.extend([.8, .8, 1.02, 1.0]); T.extend([(o, o + 2, o + 3), (o + 2, o + 1, o + 3)])
    return np.array(V, float), np.array(T), np.array(C)


def _relief(kind, small=False):
    """A face as a carver's relief on the wall: a net of points whose lines run through its eyes, nose and mouth, dark where they lie deep. Chin at 0, crown at 1."""
    if kind in ('woman', 'medusa', 'scream', 'helmet'): return _mask(kind, small)
    X = [0, .07, .16, .27, .47] if small else [0, .07, .16, .27, .39, .47]; X = [-x for x in X[:0:-1]] + X; Z = [-.08, .12, .2, .27, .46, .55, .63, .85, 1.12] if small else [-.08, .02, .12, .2, .27, .35, .46, .55, .63, .75, .9, 1.04, 1.12]; V, C = [], []; roar = kind in ('scream', 'horned', 'lion'); wide = dict(lion=1.18, scream=1.0).get(kind, 1.0)
    for j, z in enumerate(Z):
        for i, x in enumerate(X):
            a = abs(x); e = 1 - (a / .33) ** 2 - ((z - .5) / .56) ** 2; y = .36 * math.sqrt(max(0, e)); c = 1.0; hair = a > .3 or z > .8 or (a > .2 and (z > .7 or z < .05))
            if a < .01: y += {.12: .05, .2: -.01, .27: .035, .35: .01, .46: .085 if small else .15, .55: .05 if small else .09, .63: .05}.get(z, 0)
            elif a < .1: y += {.12: .03, .2: -.01, .27: .02, .46: .045, .55: -.02, .63: .05}.get(z, 0)
            elif a < .2: y += {.46: .035, .55: -.055, .63: .055, .27: -.01}.get(z, 0)
            if z == .55 and .05 < a < .2: c = .36 if a > .1 else .66
            if z == .75 and a < .3 and kind in ('woman', 'medusa'): c = .76; y -= .03     # (where the hair begins)
            if z == .27 and a < .1: c = .62
            if z == .2 and a < .1: c = .85
            if roar and z in (.2, .27) and a < .1: y -= .2; c = .22
            if roar and z == .12 and a < .1: y += .05
            if kind == 'scream' and z == .63 and .1 < a < .2: y += .03
            if hair:
                w = math.sin(z * 17 + a * 9 + (1.4 if kind == 'lion' else 0)); y = .15 + .05 * w; c = .92 + .1 * w
                if a < .3 and z > .8: y = .27 - .5 * abs(z - .84); c = .8 if a < .01 and kind == 'woman' else c
            elif a > .2: y *= .72; c = .74                                       # (the crease where the hair begins)
            if kind == 'lion' and a < .1 and z in (.27, .35, .46): y += .14 if z != .27 else .1; c = min(c, .5) if z == .46 and a < .01 else c
            if kind == 'helmet':
                if z >= .75: y = .43 * math.sqrt(max(0, 1 - (a / .45) ** 2 - ((z - .74) / .42) ** 2)); c = 1.04
                if z == .63: y = max(y, .36 - a * .4); c = .66 if a > .05 else .9
                if a > .3 and z < .75: y = .2 if .1 < z else .0; c = .95
                if a < .01 and z > .7: y += .09
            if i in (0, len(X) - 1) or j in (0, len(Z) - 1): y = 0.0; c = .82
            V.append((x * wide * .92 * (.5 + .5 * math.sqrt(max(0, 1 - ((z - .52) / .62) ** 2))), y, z)); C.append(c)
    n = len(X); T = []
    for j in range(len(Z) - 1):
        for i in range(n - 1):
            q = [j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i]
            if max(V[a][1] for a in q) < .01: continue
            T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (i + j) % 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    def ray(a, r0, r1, w, up=.02):
        o = len(V); ca, sa = math.cos(a), math.sin(a); V.extend([(ca * r0 - sa * w, .0, .54 + sa * r0 * 1.15 + ca * w), (ca * r0 + sa * w, .0, .54 + sa * r0 * 1.15 - ca * w), (ca * r0 * 1.05, .17, .54 + sa * r0 * 1.2), (ca * r1, up, .54 + sa * r1 * 1.15)]); C.extend([.8, .8, 1.02, 1.0]); T.extend([(o, o + 2, o + 3), (o + 2, o + 1, o + 3)])
    if kind in ('medusa', 'scream'):
        for i in range(9): ray(math.pi * (i / 8 * 1.3 - .15), .36, .66 if i % 2 else .56, .1)
    if kind == 'lion':
        for i in range(11): ray(math.pi * (i / 10 * 1.8 - .4), .44, .62, .11)
    if kind == 'horned':
        for s in (-1, 1): ray(math.pi / 2 - s * .75, .4, .72, .09, .12)
        ray(-math.pi / 2, .4, .72, .16, .05)
    return np.array(V, float), np.array(T), np.array(C)


def face(F, s, y, h, kind, col, o=0.0, turn=0.0, main=None):
    """A head on a wall, y its chin's height, h its size; a small one (under 1.4 m) is drawn from near alone unless main says otherwise."""
    F = F if (h >= 1.4 if main is None else main) else near(F); s_ = 2 if h < .88 else h < 1.18; V, T, C = made(f'{int(s_)}_{kind}', lambda: _relief(kind, s_)); t = math.radians(turn); u, w = math.cos(t), math.sin(t); k = F.k; c = soft(col)
    W = np.array([F.P(s + (-x * u + q * w) * h, o + (q * u + x * w) * h, y + z * h) for x, q, z in V], float); fn = np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]]); mid = np.array([*F.n, .0])
    fn[(fn @ mid) < 0] *= -1; vn = np.zeros_like(W); [np.add.at(vn, T[:, i], fn) for i in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
    first = len(k.f)
    for q in T: k._smooth('plaster', [tuple(W[i]) for i in q], [tuple(vn[i]) for i in q], [tuple(min(1, g * C[i]) for g in c) for i in q])
    for f in k.f[first:]: f.uv = [((p[0] + p[2]) * .7, p[1]) for p in f.p]; f.lift = .1 * h


def _colossus():
    """A long, still woman's face the whole way round, chin at 0, the band over her brow at 0.7: (points, triangles, shades); it looks along +y."""
    A = [-180, -140, -108, -84, -68, -54, -43, -34, -26, -18, -10, -4, 0]; A = [math.radians(a) for a in A + [-a for a in A[-2:0:-1]]]; Z = [-.16, -.05, .02, .08, .14, .19, .213, .236, .275, .31, .345, .4, .46, .505, .54, .572, .605, .655, .73]; V, C = [], []; g = lambda x, m, w: math.exp(-((x - m) / w) ** 2)
    for z in Z:
        R = (.245 * math.sqrt(max(.05, 1 - ((z - .52) / .66) ** 2)) - .02) if z > 0 else .125 - z * .1
        for a in A:
            x = R * math.sin(a); q = abs(x); y = R * math.cos(a) * 1.12; c = 1.0
            if math.cos(a) > .2 and z > -.04:
                y += (.02 + .085 * (.605 - z) / .26) * g(x, 0, .024 + .02 * (.605 - z) / .26) if .33 < z < .61 else .02 * g(x, 0, .05) if z == .31 else 0            # nose
                y += .026 * g(z, .605, .03) * g(q, .07, .09) - .05 * g(z, .54, .042) * g(q, .09, .05) + .032 * g(z, .54, .022) * g(q, .09, .034) + .02 * g(z, .42, .07) * g(q, .115, .05)
                y += .036 * g(z, .238, .02) * g(x, 0, .055) + .036 * g(z, .188, .022) * g(x, 0, .048) - .03 * g(z, .213, .008) * g(x, 0, .07) + .032 * g(z, .08, .045) * g(x, 0, .06)
                c = 1 - .5 * g(z, .555, .03) * g(q, .09, .045) - .45 * g(z, .213, .01) * g(x, 0, .06) - .4 * g(z, .31, .012) * g(x, 0, .05) - .12 * g(z, .14, .02) * g(x, 0, .05); c = min(1.0, c + .3 * g(z, .54, .008) * g(q, .09, .03))
            elif math.cos(a) <= .2: w = .5 + .5 * math.sin(z * 34); x, y = x * (1.1 + .05 * w), y * (1.1 + .05 * w); c = .84 + .14 * w      # her hair
            V.append((x, y, z)); C.append(c)
    n = len(A); T = []
    for j in range(len(Z) - 1):
        for i in range(n): p = [j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i]; T += [(p[0], p[1], p[2]), (p[0], p[2], p[3])] if i < n / 2 else [(p[0], p[1], p[3]), (p[1], p[2], p[3])]
    return np.array(V, float), np.array(T), np.array(C)


def colossus(F, s, o, y, h, col, turn=0.0, steps=3):
    """A giant head standing free, seen all round, under a tall stepped headdress (Elizabetes 10b's two): y its chin's height, h from there to the top of the headdress, turn: degrees to the right."""
    V, T, C = made('colossus', _colossus); t = math.radians(turn); u, w = math.cos(t), math.sin(t); k = F.k; c = soft(col); at = lambda x, q, z: F.P(s + (-x * u + q * w) * h, o + (q * u + x * w) * h, y + z * h)
    W = np.array([at(*v) for v in V], float); m = np.array([F.P(s, o, 0)[0], F.P(s, o, 0)[1], 0]); fn = np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]]); mid = W[T].mean(1) - m; mid[:, 2] = 0; fn[(fn * mid).sum(1) < 0] *= -1
    vn = np.zeros_like(W); [np.add.at(vn, T[:, i], fn) for i in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
    for q in T: k._smooth('plaster', [tuple(W[i]) for i in q], [tuple(vn[i]) for i in q], [tuple(min(1, g * C[i]) for g in c) for i in q])
    ring_ = lambda r, d: [(r * math.sin(a) * min(1, .82 + .18 * abs(math.sin(2 * a))) * 1.08, d * math.cos(a) * 1.08) for a in (2 * math.pi * i / 16 for i in range(16))]
    def band(r0, z0, r1, z1, tone):
        P, Q = ring_(r0, r0 * 1.12), ring_(r1, r1 * 1.12)
        for i in range(16): j = (i + 1) % 16; e = ((P[i][0] + P[j][0]) / 2, (P[i][1] + P[j][1]) / 2); q0, q1 = at(0, 0, 0), at(*e, 0); k.face('plaster', [at(*P[i], z0), at(*P[j], z0), at(*Q[j], z1), at(*Q[i], z1)], dim(col, tone), (q1[0] - q0[0], q1[1] - q0[1], (r0 - r1) * h * 3))
    band(.222, .64, .262, .655, .8); band(.262, .655, .262, .7, 1.0); band(.262, .7, .235, .712, .9); z = .712
    for i in range(steps): e = (.97 - z) / (steps - i); r = .235 + .009 * i; band(r, z, r + .006, z + e * .72, .97); band(r + .006, z + e * .72, r + .026, z + e * .8, .8); band(r + .026, z + e * .8, r + .026, z + e, 1.0); z += e
    band(.28, .97, .0, 1.0, 1.0)
    for i in range(7): a = math.radians(-96 + 32 * i); x, q = .235 * math.sin(a), .25 * math.cos(a); G = near(F); b0, b1 = at(x - .04 * math.cos(a), q + .04 * math.sin(a), .975), at(x + .04 * math.cos(a), q - .04 * math.sin(a), .975); p0, p1, p2 = at(x * 1.12, q * 1.12, 1.09), at(x * 1.22, q * 1.22, .975), at(x * .75, q * .75, .975); [G.k.face('plaster', [i_, j_, p0], col, tuple((i_[g] + j_[g]) / 2 - (b0[g] + b1[g] + p2[g]) / 3 for g in range(3))) for i_, j_ in ((b0, p1), (p1, b1), (b1, p2), (p2, b0))]


def sphinx(F, s, o, y, h, col, look=0.0, turn=0.0):
    """A winged sphinx lying with her paws out before her, her head up: h her height; she looks out of the front."""
    def make():
        def field(P):
            f = ball(P, (0, -.35, .26), (.2, .5, .2)); f = melt(f, ball(P, (0, .12, .42), (.19, .2, .3)), .12); f = melt(f, ball(P, (0, .14, .62), (.2, .13, .1)), .06)
            for s in (-1, 1):
                f = melt(f, capsule(P, (s * .15, .1, .3), (s * .16, .62, .06), .085, .065), .04); f = melt(f, ball(P, (s * .16, .7, .06), (.085, .12, .06)), .02); f = melt(f, ball(P, (s * .19, -.55, .2), (.13, .26, .2)), .05); f = melt(f, ball(P, (s * .09, .29, .5), (.075, .07, .075)), .03)
                f = melt(f, capsule(P, (s * .2, -.02, .5), (s * .27, -.48, .86), .1, .05, (.55, 1, 1)), .03); f = melt(f, capsule(P, (s * .22, -.12, .44), (s * .27, -.7, .62), .09, .045, (.55, 1, 1)), .03)
            f = melt(f, capsule(P, (0, .12, .6), (0, .16, .78), .07), .04); f = melt(f, ball(P, (0, .18, .88), (.105, .125, .14)), .02); f = melt(f, ball(P, (0, .3, .85), (.022, .035, .04)), .015)
            f = np.minimum(f, np.maximum(ball(P, (0, .12, .9), (.17, .14, .18)), P[..., 1] - .24)); f = melt(f, ball(P, (.0, .12, .74), (.18, .08, .14)), .03); return f
        return cast(field, ((-.42, -.95, -.02), (.42, .9, 1.14)), 720, .034)
    lay(F, made('sphinx', make), s, o, y, h, col, 1.07, turn=turn); q = h / 1.07; t = math.radians(turn); face(F, s + math.sin(t) * .2 * q, y + .7 * q, .36 * q, 'woman', col, o + math.cos(t) * .2 * q, turn)


def lion(F, s, o, y, h, col, turn=0.0, part='plaster'):
    """A lion that sits upright and roars."""
    def make():
        def field(P):
            f = ball(P, (0, -.2, .3), (.25, .32, .29)); f = melt(f, ball(P, (0, .0, .66), (.21, .2, .36)), .1); f = melt(f, ball(P, (0, .05, 1.04), (.25, .22, .29)), .06); f = melt(f, ball(P, (0, .2, 1.13), (.14, .2, .14)), .02); f = melt(f, ball(P, (0, .37, 1.12), (.095, .12, .065)), .02); f = melt(f, ball(P, (0, .3, .96), (.075, .12, .04)), .02)
            for i in range(9): a = math.pi * (i / 8 * 1.6 - .3); f = melt(f, ball(P, (.23 * math.cos(a), .05, 1.08 + .23 * math.sin(a)), (.09, .11, .09)), .012)
            for s in (-1, 1): f = np.maximum(f, -ball(P, (s * .08, .37, 1.18), (.035, .06, .025))); f = melt(f, capsule(P, (s * .16, .1, .74), (s * .17, .3, .1), .08, .055), .04); f = melt(f, ball(P, (s * .19, .36, .05), (.075, .11, .05)), .02); f = melt(f, ball(P, (s * .27, -.02, .18), (.1, .26, .17)), .04)
            return melt(f, capsule(P, (.22, -.42, .1), (.32, .0, .06), .04), .03)
        return cast(field, ((-.5, -.6, -.02), (.5, .56, 1.42)), 620, .032)
    lay(F, made('lion_', make), s, o, y, h, col, 1.36, part, turn)


def lion_walks(F, s, o, y, h, col, turn=0.0, part='plaster'):
    """A lion on his four legs, his head up and his tail out behind him (h to his mane's top)."""
    def make():
        def field(P):
            f = capsule(P, (0, -.5, .62), (0, .3, .68), .19, .23); f = melt(f, ball(P, (0, .5, .98), (.24, .22, .3)), .08); f = melt(f, ball(P, (0, .66, 1.04), (.14, .18, .13)), .02); f = melt(f, ball(P, (0, .8, 1.0), (.09, .1, .08)), .02)
            for i in range(9): a = math.pi * (i / 8 * 1.6 - .3); f = melt(f, ball(P, (.22 * math.cos(a), .5, 1.0 + .24 * math.sin(a)), (.09, .12, .09)), .012)
            for s, y0, y1 in ((-1, .36, .52), (1, .3, .2), (-1, -.52, -.62), (1, -.5, -.36)): f = melt(f, capsule(P, (s * .13, y0, .62), (s * .13, y1, .07), .12, .06), .05); f = melt(f, ball(P, (s * .13, y1 + .06, .05), (.075, .12, .05)), .02)
            f = melt(f, capsule(P, (0, -.62, .72), (0, -1.0, .74), .045), .03); f = melt(f, capsule(P, (0, -1.0, .74), (0, -1.36, .98), .04), .02); return melt(f, ball(P, (0, -1.4, 1.02), (.06, .1, .07)), .02)
        return cast(field, ((-.4, -1.56, -.02), (.4, 1.0, 1.36)), 620, .034)
    lay(F, made('lion_walks', make), s, o, y, h, col, 1.3, part, turn)


def woman(F, s, o, y, h, col, arm=1, turn=0.0, garb='robe'):
    """A robed woman, one arm raised with a wreath (arm: 1 her right, -1 her left), 0 both down as a caryatid holding her cloth."""
    up, low = ((.34, .05, 1.6), (.33, .16, 1.98)), ((.27, .02, 1.16), (.12, .2, .98))
    make = lambda: man(garb, arms=((((-up[0][0], *up[0][1:]), (-up[1][0], *up[1][1:])), low) if arm else (((-.27, .02, 1.16), (-.12, .2, 1.0)), low)), head='curls', n=430, step=.034, seed=1.0)
    lay(F, made(f'woman{abs(arm)}{garb}', make), s, o, y, h, col, 1.8 if not arm else 2.02, turn=turn, flip=arm > 0)


def half_man(F, s, o, y, h, col):
    """An atlas to his hips: his arms up behind his head, what hangs from his belt tapering into the wall."""
    make = lambda: cast(lambda P: _atlas(P), ((-.5, -.3, .5), (.5, .42, 2.0)), 330, .034); lay(F, made('atlas', make), s, o, y - h * 0.36, h * 1.36, col, 1.95)


def _atlas(P):
    f = ball(P, (0, .02, 1.24), (.2, .14, .24)); f = melt(f, capsule(P, (-.16, 0, 1.43), (.16, 0, 1.43), .09), .06); f = melt(f, ball(P, (0, .0, 1.0), (.17, .13, .13)), .06); f = melt(f, capsule(P, (0, .02, 1.0), (0, .0, .52), .19, .05), .05)
    f = melt(f, capsule(P, (0, 0, 1.45), (0, .05, 1.6), .06), .03); f = melt(f, ball(P, (0, .08, 1.68), (.09, .11, .13)), .02); f = melt(f, ball(P, (0, .15, 1.57), (.07, .06, .09)), .02); f = melt(f, ball(P, (0, .03, 1.74), (.115, .12, .09)), .02)
    for s in (-1, 1): f = melt(f, capsule(P, (s * .2, .0, 1.44), (s * .4, .04, 1.62), .075, .06), .03); f = melt(f, capsule(P, (s * .4, .04, 1.62), (s * .17, .0, 1.86), .055, .045), .02)
    return f


# ---------------------------------------------------------------- round things lying on the wall, hanging things
def rosette(F, s, y, prof, col, n=12, part='plaster', o=0.0, a0=0.0, a1=2 * math.pi, sy=1.0):
    """A shape turned about an axis straight out of the wall: prof [(radius, out)...] from its rim in; a0, a1: a part of the way round (0 to the right, pi / 2 up)."""
    k, d, N = F.k, F.d, F.n; full = a1 - a0 > 6.28; c = [None]
    for (r0, o0), (r1, o1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, o1 - o0) or 1; nr, no = (o1 - o0) / l, (r0 - r1) / l
        for i in range(n):
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; m = (a + b) / 2
            q = [(s + r0 * math.cos(a), o + o0, y + r0 * math.sin(a) * sy), (s + r0 * math.cos(b), o + o0, y + r0 * math.sin(b) * sy), (s + r1 * math.cos(b), o + o1, y + r1 * math.sin(b) * sy), (s + r1 * math.cos(a), o + o1, y + r1 * math.sin(a) * sy)]
            if r1 < 1e-4: q = q[:3]
            F.quad(part, q, col, (nr * math.cos(m) * d[0] + no * N[0], nr * math.cos(m) * d[1] + no * N[1], nr * math.sin(m)))


def medallion(F, s, y, r, col, field=None, n=12, p=0.09, sy=1.0): rosette(F, s, y, [(r, 0), (r, p), (r * 0.76, p), (r * 0.7, p * 0.45)], col, n, sy=sy); rosette(F, s, y, [(r * 0.71, p * 0.45), (0, p * 0.55)], field or dim(col, 0.96), n, sy=sy)
def ring(F, s, y, r, w, col, p=0.07, n=12, sy=1.0, a0=0.0, a1=2 * math.pi): rosette(F, s, y, [(r, 0), (r - w * 0.2, p), (r - w * 0.8, p), (r - w, 0)], col, n, sy=sy, a0=a0, a1=a1)


def rings(F, s, y, r, col, tails=1.0):
    """The three rings with ribbons hanging from them, Eisenstein's mark on a pilaster."""
    G = near(F); ring(G, s, y, r, r * 0.5, col, 0.08, 9)
    for e in (-1, 0, 1): x = s + e * r * 0.75; G.quad('plaster', [(x - r * 0.2, 0.05, y - r * 0.7), (x + r * 0.2, 0.05, y - r * 0.7), (x + r * 0.2, 0.05, y - r - tails * (1 - 0.25 * abs(e))), (x - r * 0.2, 0.05, y - r - tails * (1 - 0.25 * abs(e)))], col, G.dirs()[0])


def gem(F, s, y, w, h, col, p=0.07, part='plaster', o=0.0):
    """A pointed stone: four faces rising to its middle."""
    N, E, W = F.dirs(); A = [(s - w / 2, o, y), (s, o, y - h / 2), (s + w / 2, o, y), (s, o, y + h / 2)]
    for a, b in zip(A, A[1:] + A[:1]): m = ((a[0] + b[0]) / 2 - s, (a[2] + b[2]) / 2 - y); F.quad(part, [a, b, (s, o + p, y)], col, (N[0] + F.d[0] * m[0] * 3, N[1] + F.d[1] * m[0] * 3, m[1] * 3))


def drop(F, s, y1, y0, w, col, n=None):
    """What hangs down a pilaster: a knot and stones growing smaller."""
    G = near(F); y = y1; h = min(0.62, (y1 - y0) / 3); k = 1.0
    while y > y0 + 0.12: gem(G, s, y - h * k / 2, w * k, h * k, col, 0.09 * (0.5 + k / 2)); y -= h * k * 0.94; k *= 0.84


def garland(F, s0, s1, y, sag, col, r=0.075, n=6, o=0.07):
    """A swag of leaves between two knots."""
    G = near(F); P = [(s0 + (s1 - s0) * i / n, o, y - sag * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]; k = G.k
    for i, (a, b) in enumerate(zip(P, P[1:])): q = r * (0.75 + 0.75 * math.sin(math.pi * (i + 0.5) / n)); k.bar('plaster', G.P(*a), G.P(*b), q * 1.7, q * 1.7, dim(col, 0.97 + 0.04 * (i % 2)), 'az')
    for e, _, _ in (P[0], P[-1]): gem(G, e, y, r * 4, r * 4, col, 0.12); G.quad('plaster', [(e - r * 0.7, 0.04, y), (e + r * 0.7, 0.04, y), (e + r * 0.5, 0.04, y - sag * 1.5), (e - r * 0.5, 0.04, y - sag * 1.5)], col, G.dirs()[0])


def curl(F, pts, col, r=0.045, m=3, o=0.03, both=None):
    """A whiplash line of plaster, thin, seen from near; both: mirrored over that s too."""
    G = near(F)
    for q in ([pts] if both is None else [pts, [(2 * both - s, y) for s, y in pts]]): line(G, 'plaster', q, r, o, col, 3, m)


def leaves(F, s, y, w, h, col, seed=0):
    """A flat field of relief: a stem in the middle, its curls to both sides, a flower on top."""
    a, b = w / 2, h / 2; curl(F, [(s, y - b), (s + a * .1, y - b * .3), (s + a * .75, y - b * .15), (s + a * .85, y + b * .45), (s + a * .45, y + b * .6), (s + a * .35, y + b * .25)], col, min(0.05, h * 0.045), 2, both=s)
    curl(F, [(s + a * .1, y - b * .35), (s + a * .55, y - b * .8), (s + a * .9, y - b * .55)], col, min(0.045, h * 0.04), 2, both=s); gem(near(F), s, y + b * .45, min(w, h) * .42, h * .5, col, 0.1)


def panel(F, s0, s1, y0, y1, col, field=None, p=0.05, rim_=0.07, kind=None, seed=0):
    """A sunk panel's frame with what stands in it: 'leaves', 'waves', 'rays', a head's name, or None."""
    G = near(F); m, w, h = (s0 + s1) / 2, s1 - s0, y1 - y0
    if field is not None: F.quad(F.part, [(s0, 0.012, y0), (s1, 0.012, y0), (s1, 0.012, y1), (s0, 0.012, y1)], field, F.dirs()[0])
    for a, b, c, d in ((s0, s1, y0, y0 + rim_), (s0, s1, y1 - rim_, y1), (s0, s0 + rim_, y0 + rim_, y1 - rim_), (s1 - rim_, s1, y0 + rim_, y1 - rim_)): G.box('plaster', a, b, 0, p, c, d, col, '')
    if kind == 'leaves': leaves(F, m, (y0 + y1) / 2, w * .86, h * .8, col, seed)
    elif kind == 'waves':
        for i in range(3): x0 = s0 + w * .1; curl(F, [(x0 + w * .8 * t / 6, y0 + h * (.25 + .25 * i) + h * .07 * (-1) ** t) for t in range(7)], col, 0.03, 1)
    elif kind == 'rays':
        for i in range(7): a = math.pi * (i + .5) / 7; F2 = G; F2.quad('plaster', [(m, .02, y0 + .1), (m + w * .44 * math.cos(a - .1), .07, y0 + .1 + h * .8 * math.sin(a - .1)), (m + w * .44 * math.cos(a + .1), .07, y0 + .1 + h * .8 * math.sin(a + .1))], col, F.dirs()[0])
    elif kind: face(F, m, y0 + h * .08, h * .84, kind, col); garland(F, s0 + w * .08, m - h * .32, y0 + h * .72, h * .28, col, .05, 4); garland(F, m + h * .32, s1 - w * .08, y0 + h * .72, h * .28, col, .05, 4)


def urn(F, s, o, y, h, col, n=8, part='plaster'): p = F.P(s, o, 0); F.k.lathe(part, p[0], p[1], [(h * a, y + h * b) for a, b in ((.17, 0), (.17, .1), (.07, .17), (.09, .28), (.2, .45), (.23, .62), (.17, .72), (.21, .78), (.09, .9), (.0, 1.0))], col, n, cap=False)
def knob(F, s, o, y, h, col, n=7): p = F.P(s, o, 0); F.k.lathe('plaster', p[0], p[1], [(h * .2, y), (h * .12, y + h * .25), (h * .3, y + h * .55), (h * .22, y + h * .8), (0, y + h)], col, n, cap=False)


# ---------------------------------------------------------------- pilasters, brackets, eaves, courses
def prism(F, s0, s1, prof, col, part='plaster', ends=True):
    """A piece s0 to s1 wide whose side is an outline prof [(out, y)...] from the wall down low, round its nose, back to the wall."""
    N, E, W = F.dirs()
    for (o0, y0), (o1, y1) in zip(prof, prof[1:]): F.quad(part, [(s0, o0, y0), (s1, o0, y0), (s1, o1, y1), (s0, o1, y1)], col if y1 >= y0 else dim(col, 1.0), (N[0] * (y1 - y0), N[1] * (y1 - y0), o0 - o1))
    if ends:
        G = Polygon(prof)
        for t in shapely.constrained_delaunay_triangles(G if G.is_valid else G.buffer(0)).geoms:
            q = list(t.exterior.coords)[:-1]
            for s, w in ((s0, W), (s1, E)): F.quad(part, [(s, o, y) for o, y in q], col, w)


def console(F, s, y1, h, p, col, w=0.24, part='plaster', head=None):
    """A scrolled bracket under something: its top at y1, h high, standing p out."""
    prism(F, s - w / 2, s + w / 2, [(0, y1 - h), (p * .22, y1 - h), (p * .3, y1 - h * .72), (p * .42, y1 - h * .5), (p * .86, y1 - h * .4), (p, y1 - h * .2), (p, y1), (0, y1)], col, part)
    if head: face(F, s, y1 - h * .78, h * .6, head, col, p * .3)


def eave(F, s0, s1, y, col, p=0.9, h=1.2, every=1.4, under=None, brackets=True, bw=0.22, bh=None, ends=True, at=None):
    """A deep cornice from y up to y + h standing p out, on brackets (every so many metres, or at these places) that hang down from its soffit."""
    y1 = y + h; F.mould(s0, s1, y, [(0, 0), (.06, 0), (.08, h * .12), (.08, h * .5), (p * .3, h * .56), (p * .9, h * .58), (p * .9, h * .78), (p, h * .84), (p, h * .96), (0, h * 1.06)], col, ends=ends)
    if not brackets: return
    n = max(1, round((s1 - s0) / every)); bh = bh or h * .56; X = at or [s0 + (s1 - s0) * (i + .5) / n for i in range(n)]
    for x in X: prism(F, x - bw / 2, x + bw / 2, [(.02, y + h * .57 - bh), (p * .2, y + h * .57 - bh * .9), (p * .32, y + h * .57 - bh * .5), (p * .8, y + h * .57 - bh * .34), (p * .84, y + h * .57), (.02, y + h * .57)], col)


def free(F, y0, y1, s0=0.0, s1=None, gap=0.06):
    """The stretches of a front between y0 and y1 no opening stands in."""
    s1 = F.L if s1 is None else s1; H = sorted((max(s0, o['s0'] - gap), min(s1, o['s1'] + gap)) for o in F.o if o['y0'] < y1 - .02 and o['y1'] > y0 + .02 and o['s1'] + gap > s0 and o['s0'] - gap < s1); out, a = [], s0
    for p, q in [*H, (s1, s1)]:
        if p - a > .12: out.append((a, p))
        a = max(a, q)
    return out


def courses(F, y0, y1, h, col=None, s0=0.0, s1=None, p=0.045, joint=0.07, gap=0.06, long=0.0, part=None, dark=.72, groove=None):
    """Rows of smooth stones, a groove between each, over what the openings leave; long: their length (0: whole rows); groove: the colour between them."""
    G = near(F); n = max(1, round((y1 - y0) / h)); h = (y1 - y0) / n; c = col if col is not None else F.col; F.zone(y0, y1, dim(c, dark) if groove is None else groove, part, s0, s1)
    for j in range(n):
        a, b = y0 + h * j + joint / 2, y0 + h * (j + 1) - joint / 2
        for q0, q1 in free(F, a, b, s0, s1, gap):
            m = max(1, round((q1 - q0) / long)) if long else 1
            for i in range(m): G.box(part or F.part, q0 + (q1 - q0) * i / m + (.02 if i else 0), q0 + (q1 - q0) * (i + 1) / m, 0, p, a, b, dim(c, .985 + .03 * ((i * 5 + j * 3) % 4) / 3), '')


def pilaster(F, s, w, y0, y1, col, p=0.12, grooves=2, head=None, hh=0.8, drops=1.6, cap=0.45, top=None):
    """A flat pillar with grooves up it, its capital, a head on that and what hangs under it."""
    F.box('plaster', s - w / 2, s + w / 2, 0, p, y0, y1, col, ''); G = near(F)
    for i in range(grooves): x = s + w * ((i + 1) / (grooves + 1) - .5); G.quad('plaster', [(x - w * .06, p + .004, y0 + .25), (x + w * .06, p + .004, y0 + .25), (x + w * .06, p + .004, y1 - cap - .1), (x - w * .06, p + .004, y1 - cap - .1)], dim(col, .84), F.dirs()[0])
    if cap: F.box('plaster', s - w * .62, s + w * .62, 0, p + .1, y1 - cap * .4, y1, col, ''); F.box('plaster', s - w * .55, s + w * .55, 0, p + .05, y1 - cap, y1 - cap * .4, col, '')
    if head: face(F, s, y1 - cap - hh * .55, hh, head, col, p * .6)
    if drops: drop(outer(F, p), s, y1 - cap - (hh * .55 if head else 0), y1 - cap - (hh * .55 if head else 0) - drops, w * .5, col)


def outer(F, p):
    """The same front with its face p further out (what stands on a pilaster)."""
    Q = twin(F, F.k); Q.kf = getattr(F, 'kf', None); Q._near = None; Q.proud = F.proud + p; return Q


def pylon(F, s, w0, w1, y0, y1, col, o=0.0, t=0.5, head=None, hh=1.1, lines=2):
    """A splayed pillar over the eaves, narrow below (w0) and wide on top (w1), seen all round, a head on it."""
    q = [(s - w0 / 2, y0), (s + w0 / 2, y0), (s + w1 / 2, y1), (s - w1 / 2, y1)]; N, E, W = F.dirs(); B = (-N[0], -N[1], 0)
    F.quad('plaster', [(a, o, y) for a, y in q], col, N); F.quad('plaster', [(a, o - t, y) for a, y in q], col, B)
    for (a, b), n in (((q[0], q[3]), W), ((q[1], q[2]), E)): F.quad('plaster', [(a[0], o, a[1]), (b[0], o, b[1]), (b[0], o - t, b[1]), (a[0], o - t, a[1])], col, n)
    F.box('plaster', s - w1 * .56, s + w1 * .56, o - t - .06, o + .08, y1, y1 + .14, col, '')
    G = near(F)
    for i in range(lines): f = (i + 1) / (lines + 1) - .5; G.quad('plaster', [(s + w0 * f - .03, o + .006, y0 + .1), (s + w0 * f + .03, o + .006, y0 + .1), (s + w1 * f + .03, o + .006, y1 - .1), (s + w1 * f - .03, o + .006, y1 - .1)], dim(col, .82), N)
    if head: finial(F, s, o - t * .5, y1 + .2, hh, col, head)


# ---------------------------------------------------------------- balconies and bays
def path(s0, s1, out, bow=0, n=6):
    """The outline of a balcony or a bay seen from above, (s, o) from its left end at the wall to its right one."""
    if bow == 'half': m, h = (s0 + s1) / 2, (s1 - s0) / 2; return [(m - h * math.cos(math.pi * i / n), out * math.sin(math.pi * i / n)) for i in range(n + 1)]
    if bow == 'poly': w = s1 - s0; return [(s0, 0), (s0 + w * .2, out), (s1 - w * .2, out), (s1, 0)]
    if not bow: return [(s0, 0), (s0, out), (s1, out), (s1, 0)]
    m, h = (s0 + s1) / 2, (s1 - s0) / 2; return [(s0, 0), *[(m - h * math.cos(math.pi * i / n), out - bow + bow * math.sin(math.pi * i / n)) for i in range(n + 1)], (s1, 0)]


def _norm(F, a, b): dx, do = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, do) or 1; return (F.n[0] * dx / l - F.d[0] * do / l, F.n[1] * dx / l - F.d[1] * do / l, 0)


def slab(F, P, y0, y1, col, part='plaster', under=True, m=None):
    """A flat stone over an outline P (path()), from y0 to y1 (m: the point its faces fan out from)."""
    for a, b in zip(P, P[1:]):
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) > 1e-4: F.quad(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], col, _norm(F, a, b))
    m = m or ((P[0][0] + P[-1][0]) / 2, 0)
    for a, b in zip(P, P[1:]):
        F.quad(part, [(*a, y1), (*b, y1), (*m, y1)], col, (0, 0, 1))
        if under: F.quad(part, [(*a, y0), (*b, y0), (*m, y0)], dim(col, .9), (0, 0, -1))


def grown(P, g):
    m = (P[0][0] + P[-1][0]) / 2; h = (P[-1][0] - P[0][0]) / 2 or 1; O = max(o for _, o in P) or 1; return [(m + (s - m) * (h + g) / h, o * (O + g) / O) for s, o in P]


def balcony(F, s0, s1, y, out, col, rail='iron', brackets=(), bow=0.0, h=0.95, bh=0.75, t=0.16, iron=IRON, head=None, gap=0.21, bw=0.22):
    """A balcony: its floor's top at y, standing `out`, from s0 to s1; brackets: where the consoles under it are; bow: how much its front swells ('half': a half round one);
    rail: 'iron' (bars, a band of curls), 'belly' (bars that swell out low down), 'stone' (pierced panels)."""
    P = path(s0, s1, out, bow); slab(F, grown(P, .07), y - t * .45, y, col); slab(F, P, y - t, y - t * .45, col)
    for s in brackets: console(F, s, y - t, bh, out * .82, col, bw, head=head)
    railing(F, [((s - (s0 + s1) / 2) * .97 + (s0 + s1) / 2, max(0, o - .06)) for s, o in P], y, h, col, rail, iron, gap)


def railing(F, Q, y, h, col, rail='iron', iron=IRON, gap=0.21):
    """What stands round a balcony's edge, along points (s, o)."""
    G = near(F)
    if rail == 'stone':
        for a, b in zip(Q, Q[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            if l < .02: continue
            n_ = _norm(F, a, b)
            for y0_, y1_ in ((y, y + .16), (y + h - .16, y + h)): _bar(F, a, b, y0_, y1_, .14, col, n_)
            m = max(1, round(l / .42))
            for i in range(m): f0, f1 = (i + .2) / m, (i + .8) / m; p, q = [tuple(a[e] + (b[e] - a[e]) * f for e in (0, 1)) for f in (f0, f1)]; _bar(G, p, q, y + .16, y + h - .16, .1, col, n_)
        return
    top, low = y + h, y + .1; belly = rail == 'belly'
    for a, b in zip(Q, Q[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l < .02: continue
        n_ = _norm(F, a, b); _bar(G, a, b, top - .045, top, .05, iron, n_, 'paint'); _bar(G, a, b, low, low + .03, .03, iron, n_, 'paint'); _bar(G, a, b, y + h * .62, y + h * .62 + .025, .025, iron, n_, 'paint', thin=True)
        m = max(1, round(l / gap)); e = (n_[0] * F.n[0] + n_[1] * F.n[1], n_[0] * F.d[0] + n_[1] * F.d[1])
        for i in range(m + 1):
            f = i / m; s, o = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; ds, do = (b[0] - a[0]) / l * .011, (b[1] - a[1]) / l * .011
            L = [(0, low), (.17, y + .3), (.1, y + .52), (0, y + h * .7), (0, top)] if belly else [(0, low), (0, top)]
            for (p0, y0_), (p1, y1_) in zip(L, L[1:]):
                q = lambda p, yy, g: (s + ds * g + e[1] * p, o + do * g + e[0] * p, yy)
                for sg in (1, -1): G.quad('paint', [q(p0, y0_, -1), q(p0, y0_, 1), q(p1, y1_, 1), q(p1, y1_, -1)], iron, (n_[0] * sg, n_[1] * sg, .02 * sg))
        if l > .7 and not belly:                                                  # (its curls: a circle in every third field)
            for i in range(max(1, round(l / .85))):
                f = (i + .5) / max(1, round(l / .85)); s, o = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); r = .17; R = [(s + u[0] * r * math.cos(t_), o + u[1] * r * math.cos(t_), y + h * .36 + r * 1.2 * math.sin(t_)) for t_ in (2 * math.pi * j / 8 for j in range(9))]
                G.k.tube('paint', [G.P(*q) for q in R], .017, iron, 3)


def _bar(F, a, b, y0, y1, t, col, n_, part='plaster', thin=False):
    """An upright board over the ground line a to b (s, o), t thick towards the wall."""
    e = (-(n_[0] * F.d[0] + n_[1] * F.d[1]) * t, -(n_[0] * F.n[0] + n_[1] * F.n[1]) * t); c, d = (a[0] + e[0], a[1] + e[1]), (b[0] + e[0], b[1] + e[1])
    F.quad(part, [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], col, n_); F.quad(part, [(*c, y0), (*d, y0), (*d, y1), (*c, y1)], col, (-n_[0], -n_[1], 0))
    if not thin: F.quad(part, [(*a, y1), (*b, y1), (*d, y1), (*c, y1)], col, (0, 0, 1))


class oriel:
    """A bay hung on a front between y0 and y1, `out` deep: `f` are its faces as Fronts from left to right (kind 'poly': three, 'half': n round it, 'box': three square ones),
    cut their windows, then done(): walls, the corbel it stands on (foot metres high) and its floor on top."""
    def __init__(self, F, s, w, y0, y1, out, col, kind='poly', n=6, **o):
        self.F, self.s, self.w, self.y0, self.y1, self.out, self.col, self.kind = F, s, w, y0, y1, out, col, kind
        self.P = path(s - w / 2, s + w / 2, out, dict(poly='poly', half='half', box=0)[kind], n); self.f = []
        from hel import Leaf
        for i, (a, b) in enumerate(zip(self.P, self.P[1:])):
            if math.hypot(b[0] - a[0], b[1] - a[1]) < .02: continue
            L = Leaf(F.k, F.P(*a, 0)[:2], F.P(*b, 0)[:2], y1, y0, col, part=o.get('part', F.part), proud=0.0, foot=1.0, seed=int(s * 10) + i); L.kf = getattr(F, 'kf', None); self.f.append(L)
        self.mid = max(self.f, key=lambda q: q.L)

    def ring(self, y, h, p, col=None):
        """A moulding all round it."""
        c = col or self.col
        for i, (g, y0, y1) in enumerate(((p * .5, y, y + h * .4), (p, y + h * .4, y + h))): slab(self.F, grown(self.P, g), y0, y1, c, under=i == 1 or True)

    def done(self, foot=1.2, top=0.18, corbel=(1.0, .82, .55, .22), cp=0.1):
        F = self.F
        for L in self.f: L.done(cap=False)
        G = [grown(self.P, 0)] + [[((s - self.s) * k + self.s, o * k) for s, o in self.P] for k in corbel[1:]]; Y = [self.y0 - foot * i / (len(corbel) - 1) for i in range(len(corbel))]
        if foot:
            for (P0, y0), (P1, y1) in zip(zip(G, Y), zip(G[1:], Y[1:])):
                for a, b, c, d in zip(P0, P0[1:], P1[1:], P1): n = _norm(F, a, b); F.quad('plaster', [(*a, y0), (*b, y0), (*c, y1), (*d, y1)], self.col, (n[0], n[1], -.6))
            slab(F, G[-1], Y[-1] - .12, Y[-1], self.col)
            slab(F, grown(self.P, .07), self.y0 - .1, self.y0 + .08, self.col)
        if top: slab(F, grown(self.P, cp), self.y1, self.y1 + top, self.col)
        return self


def gate(F, s, w, y0, y1, d, col):
    """Iron leaves standing d back in a way through."""
    G = near(F); n = int(w / .16)
    for i in range(n + 1): x = s - w / 2 + w * i / n; G.box('paint', x - .012, x + .012, -d, -d + .03, y0, y1, col, 'tb')
    for y in (y0 + .1, y0 + 1.0, y1 - .5, y1 - .06): F.box('paint', s - w / 2, s + w / 2, -d, -d + .05, y, y + .05, col, 'lr')


def gableroof(F, s0, s1, y0, m, y1, back, col=0x8f979b, over=.55, part='metal'):
    """The two slopes behind a gable in a front: from s0, s1 at y0 up to m at y1, `back` metres deep."""
    for a, b, g in ((s0, m, -1), (s1, m, 1)): F.quad(part, [(a, over, y0), (b, over, y1), (b, -back, y1), (a, -back, y0)], col, (F.d[0] * g, F.d[1] * g, abs(m - a) / (y1 - y0)))


class tower:
    """A round corner or tower round c (x, z), from the angle a0 to a1 (degrees, x to z; the way that goes left to right as one sees it: a1 under a0): `f` are its flat faces as Fronts.
    ring() lays a moulding round it, balcony() a balcony, turned() a turned shape (a dome, a corbel), done() its walls."""
    def __init__(self, S, T, c, r, a0, a1, n, y0, y1, col, part='plaster', seed=1):
        from hel import Leaf
        self.r, self.n, self.y1, self.col = r, n, y1, col; C = S.uv(c); at = lambda i: math.radians(a0 + (a1 - a0) * i / n); self.f = []
        for i in range(n):
            a, b = [T.P(C[0] + r * math.cos(at(e)), C[1] + r * math.sin(at(e))) for e in (i, i + 1)]; L = Leaf(T.k, a, b, y1, y0, col, part=part, proud=0.0, foot=1.0, seed=seed + i); L.kf = T.fine if T.fine is not T.k else None; self.f.append(L)
        F = self.F = self.f[n // 2]; q = T.P(*C); self.s = (q[0] - F.a[0]) * F.d[0] + (q[1] - F.a[1]) * F.d[1]; self.o = (q[0] - F.a[0]) * F.n[0] + (q[1] - F.a[1]) * F.n[1]; m = math.atan2(F.n[1], F.n[0]); self.A = [math.degrees(math.remainder(math.radians(a) - m, 2 * math.pi)) for a in (a0, a1)]

    def path(self, R, more=0.0, n=None): n = n or self.n * 2; a, b = self.A[0] + more, self.A[1] - more; return [(self.s - R * math.sin(math.radians(a + (b - a) * i / n)), self.o + R * math.cos(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    def ring(self, y, h, p, col=None, more=0.0): c = col or self.col; [slab(self.F, self.path(self.r + g, more), a, b, c, m=(self.s, self.o)) for g, a, b in ((p * .5, y, y + h * .4), (p, y + h * .4, y + h))]
    def balcony(self, y, out, col, h=0.95, more=0.0, **o): self.ring(y - .18, .18, out, col, more); railing(self.F, self.path(self.r + out - .06, more), y, h, col, **o)
    def turned(self, prof, col, part='plaster', full=False, n=None): round_(self.F, self.s, self.o, prof, col, *((0, 360) if full else (90 - max(self.A), 90 - min(self.A))), n or (self.n * 3 if full else self.n * 2), part)

    def done(self):
        for q in self.f: q.done(cap=False)


def flag(F, s, y, cols, o=0.1, l=1.7, w=0.95, up=0.9):
    """A flag on a slanting staff at a wall: its stripes from the top down, as it hangs."""
    G = near(F); a, b = (s, o, y), (s, o + l * .75, y + l * up); G.k.bar('paint', G.P(*a), G.P(*b), .035, .035, 0xe8e4da); n = len(cols); N, E, W = F.dirs()
    for i, c in enumerate(cols):                                    # (it hangs along its staff: a slanted cloth, each stripe a quad, seen from both sides)
        t0, t1 = .98 - .55 * i / n, .98 - .55 * (i + 1) / n; P = [(a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t) for t in (t0, t1)]; q = [(s, P[0][0], P[0][1]), (s, P[1][0], P[1][1]), (s + .12, P[1][0] - .1, P[1][1] - w), (s - .1, P[0][0] - .12, P[0][1] - w)]
        for d in (E, W): G.quad('sheet', q, c, d)


def flagpole(S, T, x, z, h, cols, col=0xe9ecee, l=2.4, w=1.5, deg=0.0):
    """A white pole on the ground with a flag flying from it, its stripes from the top down; a car meets the pole."""
    y = float(M.ground(x, z)); u, v = S.uv((x, z)); T.lathe('paint', u, v, [(.09, y), (.05, y + h)], col, 6); T.lathe('paint', u, v, [(.0, y + h), (.09, y + h + .08), (0, y + h + .18)], 0xe9bd55, 6); S.post(x, z, .12, y + h); n = len(cols); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); Q = T.small()
    for i, g in enumerate(cols):
        for j in range(4):
            p = lambda e, yy: (u + c * l * e / 4 - s * .12 * math.sin(e * 1.7), v + s * l * e / 4 + c * .12 * math.sin(e * 1.7), y + h - .1 - .1 * e * .6 - w * yy / n); q = [p(j, i), p(j + 1, i), p(j + 1, i + 1), p(j, i + 1)]
            for e in (1, -1): Q.face('sheet', q, g, (-s * e, c * e, 0))


def round_(F, s, o, prof, col, a0=0.0, a1=180.0, n=8, part='plaster', smooth=True):
    """A round body before the wall, turned about an upright at (s, o): prof [(r, y)...] from its foot up; a0, a1 degrees round it (0 to the right, 90 out)."""
    k = F.k; c = F.P(s, o, 0)
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        l = math.hypot(r1 - r0, y1 - y0) or 1; nr, ny = (y1 - y0) / l, (r0 - r1) / l
        for i in range(n):
            t = [math.radians(a0 + (a1 - a0) * (i + e) / n) for e in (0, 1)]; D = [(F.d[0] * math.cos(q) + F.n[0] * math.sin(q), F.d[1] * math.cos(q) + F.n[1] * math.sin(q)) for q in t]
            p = [(c[0] + D[0][0] * r0, c[1] + D[0][1] * r0, y0), (c[0] + D[1][0] * r0, c[1] + D[1][1] * r0, y0), (c[0] + D[1][0] * r1, c[1] + D[1][1] * r1, y1), (c[0] + D[0][0] * r1, c[1] + D[0][1] * r1, y1)]; m = [(D[e][0] * nr, D[e][1] * nr, ny) for e in (0, 1, 1, 0)]
            if r1 < 1e-3: p, m = p[:3], m[:3]
            elif r0 < 1e-3: p, m = [p[0], p[2], p[3]], [m[0], m[2], m[3]]
            if smooth: k._smooth(part, p, m, [__import__('parts').soft(col)] * len(p))
            else: k.face(part, p, col, tuple(sum(q[j] for q in m) for j in range(3)))


# ---------------------------------------------------------------- windows of any outline
def odd(F, G, depth=0.18, bars=(), frame=0xf1eee6, tone=None, reveal=None, fw=0.07, cell=0.0):
    """A window of any outline G (a polygon in (s, y)): its hole in the wall, its glass, a frame round it and glazing bars [(s0, y0, s1, y1)...]."""
    x0, y0, x1, y1 = G.bounds; pad = .02; o = dict(s0=x0 - pad, s1=x1 + pad, s=(x0 + x1) / 2, w=x1 - x0 + 2 * pad, y0=y0 - pad, y1=y1 + pad, sp=y1 + pad, arc=None, depth=depth); F.o.append(o)
    fill(F, F.part, rect(o['s0'], o['y0'], o['s1'], o['y1']).difference(G), 0.0, F.col); rim(F, F.part, G, -depth, 0.0, reveal if reveal is not None else dim(F.col, .97), inward=True)
    c = tone or F.rnd.choice(fronts.GLASS); fill(F, 'glass', G, -depth, lambda u, v, y: dim(c, .72) if y < y0 + (y1 - y0) * .3 else dim(c, 1.15)); I = G.buffer(-fw)
    fill(F, 'metal', G.difference(I), -depth + .05, frame); H = near(F)
    for a, b, c_, d in bars:
        for q in geoms(shapely.LineString([(a, b), (c_, d)]).buffer(.028, cap_style='flat').intersection(I)): fill(H, 'metal', q, -depth + .045, frame)
    return o


def keyhole(s, y, r, w, y0): return disc(s, y, r, 16).union(rect(s - w / 2, y0, s + w / 2, y))
def ellipse(s, y, a, b, n=18): return Polygon([(s + a * math.cos(2 * math.pi * i / n), y + b * math.sin(2 * math.pi * i / n)) for i in range(n)])


# ---------------------------------------------------------------- behind the fronts
def backing(F, y0, t=0.3, col=None, cap=True, part='plaster'):
    """The back of what stands up over the roof from y0 on, t thick, and the thickness of the openings there: seen from the air and through them."""
    G = Polygon([(0, y0 - 9), *F.top, (F.L, y0 - 9)]).buffer(0).intersection(rect(-1, y0, F.L + 1, 99)); c = col or F.col
    for o in F.o:
        if o['y1'] > y0: G = G.difference(Polygon([(o['s0'], o['y0']), *(o['arc'] or [(o['s0'], o['y1']), (o['s1'], o['y1'])]), (o['s1'], o['y0'])]).buffer(0))
    n = F.dirs()[0]; fill(F, part, G, -t, dim(c, .97), 0.0, (-n[0], -n[1], 0))
    if cap: F.copings(c, .1, .06, -t - .04)


def windows(F, y0, y1, S, w=1.0, h=1.7, col=0x4b5a6c):
    """The rows of windows on a back wall nobody comes near: a pane and its frame, flat."""
    for y in S:
        n = max(1, round(F.L / 3.1))
        for i in range(n): s = F.L * (i + .5) / n; N = F.dirs()[0]; F.quad('metal', [(s - w / 2 - .09, .02, y - .09), (s + w / 2 + .09, .02, y - .09), (s + w / 2 + .09, .02, y + h + .09), (s - w / 2 - .09, .02, y + h + .09)], 0xeeeae0, N); F.quad('glass', [(s - w / 2, .035, y), (s + w / 2, .035, y), (s + w / 2, .035, y + h), (s - w / 2, .035, y + h)], col, N)


def under(fronts_, y, k=.7):
    """For body's `down`: a roof that stands y high at these fronts and may rise k metres a metre behind them."""
    L = [(a, *((lambda l: ((b[0] - a[0]) / l, (b[1] - a[1]) / l, l))(math.hypot(b[0] - a[0], b[1] - a[1])))) for a, b in fronts_]
    def f(x, z):
        def far(a, u, w, l): t = min(l, max(0, (x - a[0]) * u + (z - a[1]) * w)); return math.hypot(x - a[0] - u * t, z - a[1] - w * t)
        return y + k * min(far(*q) for q in L)
    return f


def body(S, T, inside, fronts_, wall, roof=0x8b8f94, keep=None, near_=1.6, flat='concrete', down=None, close=True):
    """The rest of a house, from the city's 3D model: its roofs, and its walls but those the fronts [(a, b)...] (x, z) stand on. inside: the house's outline (x, z), as flatwork.gone
    takes it; keep(c, n): whether a face with that middle and that way out stays; down: no roof of it stands higher than this (a false storey hides it), a figure or under(...); close: a strip of wall behind both ends of each front."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    G = Polygon(inside).buffer(1.2); x0, z0, x1, z1 = G.bounds; done = []
    for sx in {int((x - M.G) // M.S) for x in (x0, x1)}:
        for sz in {int((z - M.G) // M.S) for z in (z0, z1)}:
            s = M.square(sx, sz); m = s['X'].mean(1); near_by = np.flatnonzero((m[:, 0] > x0 - 60) & (m[:, 0] < x1 + 60) & (m[:, 2] > z0 - 60) & (m[:, 2] < z1 + 60))
            for b in np.unique(s['B'][near_by]):
                J = near_by[s['B'][near_by] == b]; P = np.round(s['X'][J].reshape(-1, 3)[:, [0, 2]] * 4).astype(int); u, inv = np.unique(P, axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
                n, lab = connected_components(coo_matrix((np.ones(2 * len(J)), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), (len(u), len(u))), False); C = lab[inv[:, 0]]
                for c in range(n):
                    hull = shapely.MultiPoint(s['X'][J[C == c]].reshape(-1, 3)[:, [0, 2]]).convex_hull
                    if hull.area >= 4 and hull.intersection(G).area >= .6 * hull.area: done += [(s['X'][i], s['N'][i], int(s['K'][i])) for i in J[C == c]]
    top = down if callable(down) else (lambda x, z: down)
    L = []
    for a, b in fronts_: l = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); L.append((a, d, (-d[1], d[0]), l))
    n_ = 0
    for (a, d, o, l), (_, b) in zip(L, fronts_) if close else ():                    # what closes the gap between a front and the city's side walls
        for q, g in ((a, -1), (b, 1)):
            i, j = [(q[0] - d[0] * .03 * g - o[0] * e, q[1] - d[1] * .03 * g - o[1] * e) for e in (-.1, 1.3)]; y = (top(*q) or 0) + .2; y0 = float(M.ground(*q)) - .5
            if y > y0 + 3: T.k.face('plaster', [(*S.uv(i), y0), (*S.uv(j), y0), (*S.uv(j), y), (*S.uv(i), y)], wall, (d[0] * g, d[1] * g, 0))
    for X, N, K in done:
        X = np.array(X, float)
        if down is not None: X[:, 1] = [min(q[1], top(q[0], q[2])) for q in X]
        c = X.mean(0); n = np.cross(X[1] - X[0], X[2] - X[0]); l = float(np.linalg.norm(n))
        if l < 1e-4: continue
        n = n / l
        if n @ N[0 if N.ndim > 1 else slice(None)] < 0: n = -n
        if keep and not keep(c, n): continue
        up = abs(n[1]) > .25
        if not up:
            skip = False
            for a, d, o, l in L:
                w = [((q[0] - a[0]) * o[0] + (q[2] - a[1]) * o[1], (q[0] - a[0]) * d[0] + (q[2] - a[1]) * d[1]) for q in X]
                if n[0] * o[0] + n[2] * o[1] > .5 and all(abs(p[0]) < near_ for p in w) and all(-3.6 < p[1] < l + 3.6 for p in w) and max(p[1] for p in w) > .3 and min(p[1] for p in w) < l - .3: skip = True
            if skip: continue
        elif n[1] < 0: continue
        for a, d, o, l in L:                                        # (what reaches out over a front, a roof or the edge of a wall across, ends behind it)
            for q in X:
                p, t = (q[0] - a[0]) * o[0] + (q[2] - a[1]) * o[1], (q[0] - a[0]) * d[0] + (q[2] - a[1]) * d[1]
                if -.3 < p < near_ and (-1 < t < l + 1 if up else .4 < t < l - .4): q[0] -= o[0] * (p + .3); q[2] -= o[1] * (p + .3)
        T.k.face(('metal' if n[1] < .97 else flat) if up else 'plaster', [(*S.uv((float(q[0]), float(q[2]))), float(q[1])) for q in X], roof if up else wall, (float(n[0]), float(n[2]), float(n[1]))); n_ += 1
    return n_


def shaded(k, f, rays=14):
    """The shade where shapes meet, for both kits, last before lighter(...) and save. A wall's own pieces (their lift says so) and other big flat ones take only a fifth of it: a figure a corner,
    drawn out over a metre and more, came out as smudges under every sill, and Riga's plaster is clean."""
    was = [[q.c for q in K.f] for K in (k, f)]
    k.shade(1.5, rays, .55, others=[f]); f.shade(.6, 8, .45, others=[k])
    for K, C in zip((k, f), was):
        for q, c in zip(K.f, C):
            n = len(q.p); e = [math.dist(q.p[i], q.p[(i + 1) % n]) for i in range(n)]
            if q.lift > .05 or abs(q.n[1]) < .3 and min(e) > .22 and max(e) > .5: q.c = [tuple(a + (b - a) * .2 for a, b in zip(x, y)) for x, y in zip(c, q.c)]
