"""The Finnish National Theatre on Rautatientori's north side (Onni Törnqvist-Tarjanne, 1902): the front of rough grey granite with its two towers under tall red
tiled roofs, the loggia of five arches over three round doors, the steep gable; the plastered house behind with its green copper roofs, the stage's tower, the Small
Stage in dark glazed tiles at the park. Outline off the map, heights off the laser scan (balustrade 20.8 m, gable 26.2, towers 31), the rest off street photographs.
    <Blender python> tools/hel/blender/teatteri.py"""
import math
import os
import random
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import IRON, Kit, M, Site, dim, steps  # noqa: E402
from parts import hold  # noqa: E402
from shapes import curve, reveal, ring, skin  # noqa: E402
from street import near as twin, sign  # noqa: E402

O = (-77.4, 9640.0); S = Site('teatteri', O, 2.5); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small()      # (u east, v south to the square)
GRAN, SMOOTH, FOOT, TILE, BAND, GREEN, DARK, OCHRE, PLA, WOOD, FR = 0xada69a, 0xb9b3a8, 0xa8968c, 0x9c4233, 0xb08a66, 0x9cc4b0, 0x5f8a80, 0xc9a562, 0xc4b6a0, 0x8a4f30, 0x4d4540
G = lambda u, v: M.ground(O[0] + u, O[1] + v); W = lambda u, v: (O[0] + u, O[1] + v); R = random.Random(11)
S.house(180, -78, 9605, hide=True, r=90, reach=60); S.bare(-100, 9554, -57, 9657)
STR, BAL = 10.0, 20.8                                                               # (the string course over the ground floor, the balustrade's top)


def rocks(Q, s0, s1, y0, y1, share=0.42, h=0.42):
    """Rough blocks standing a hand out of a granite wall, in courses, none over an opening or past the wall's top (near only)."""
    q = twin(F, Q); n = max(1, round((y1 - y0) / h)); h = (y1 - y0) / n
    for i in range(n):
        y = y0 + h * i; s = s0 + R.uniform(0, 0.4)
        while s < s1 - 0.35:
            w = min(R.uniform(0.5, 1.15), s1 - s)
            if R.random() < share and w > 0.3 and y + h < min(Q.topat(s), Q.topat(s + w)) - 0.1 and not any(s < o['s1'] + 0.55 and s + w > o['s0'] - 0.55 and y < o['y1'] + 0.6 and y + h > o['y0'] - 0.25 for o in Q.o):
                p = R.uniform(0.025, 0.065); a, b, c, d = s + 0.02, s + w - 0.02, y + 0.02, y + h - 0.02; m = 0.05; N, E, V = Q.dirs(); col = dim(GRAN, R.uniform(0.94, 1.07))
                q.quad('ashlar', [(a + m, p, c + m), (b - m, p, c + m), (b - m, p, d - m), (a + m, p, d - m)], col, N)
                for P_, o_ in (([(a, 0, d), (b, 0, d), (b - m, p, d - m), (a + m, p, d - m)], (0, 0, 1)), ([(a, 0, c), (b, 0, c), (b - m, p, c + m), (a + m, p, c + m)], (0, 0, -1)), ([(a, 0, c), (a, 0, d), (a + m, p, d - m), (a + m, p, c + m)], V), ([(b, 0, c), (b, 0, d), (b - m, p, d - m), (b - m, p, c + m)], E)): q.quad('ashlar', P_, dim(col, 0.96), tuple(x + y_ * 0.5 for x, y_ in zip(o_, N)))
            s += w


def wall(a, b, top, foot=None, seed=1, col=GRAN, part='ashlar', base=None):
    """One granite front, its foot of smoother red stone."""
    yg = lambda s: G(a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L); L = math.hypot(b[0] - a[0], b[1] - a[1]); lo = min(yg(0), yg(L)) - 0.8 if base is None else base
    return T.front(a, b, top, lo, col, part=part, proud=0.0, yg=yg, foot=0.86 if base is None else 1.0, seed=seed, lit=0.1)


def arch(Q, s, w, y0, spring, rise, voussoir=0.6, depth=0.5, stones=2, col=SMOOTH, p=0.12, floor=True, inner=None):
    """A round opening with a ring of cut stones round it; returns the opening."""
    o = Q.cut(s, w, y0, spring + rise, head='round', rise=rise, depth=depth, reveal=inner or dim(GRAN, 0.92), floor=floor); n = 14
    A, B = curve(s, w / 2, spring, spring, spring + rise, n)[1:-1], curve(s, w / 2 + voussoir, spring, spring, spring + rise + voussoir * 1.08, n)[1:-1]; q = twin(F, Q)
    ring(Q, 'stone', A, B, p, col, stones, int(s * 7)); reveal(q, 'stone', B, 0, p, dim(col, 0.9), False); reveal(q, 'stone', A, 0, p, dim(col, 0.8))
    return o


def slits(Q, s, n, w, gap, y0, y1, depth=0.4, tall=0.0, head='round'):
    """Narrow openings side by side, the middle ones taller."""
    for i in range(n):
        e = i - (n - 1) / 2; Q.win(s + e * (w + gap), w, y0, y1 + tall * (1 - abs(e) / max(1, (n - 1) / 2)), panes=(1, 2), head=head, rise=w / 2 if head else 0, frame=FR, depth=depth, case=0.0, sill=None, curtain=False, lit=False)


def merlons(Q, s0, s1, y, col=SMOOTH, h=0.42, w=0.34, p=0.16):
    """The small blocks a cornice rests on."""
    q = twin(F, Q); n = max(2, round((s1 - s0) / 0.85)); d = (s1 - s0) / n
    for i in range(n): q.box('stone', s0 + d * (i + 0.5) - w / 2, s0 + d * (i + 0.5) + w / 2, 0, p + 0.12, y - h, y, col, 't')


# ---------------------------------------------------------------- the two towers
def tower(u0, u1, v0, v1, g, seed):
    """g: -1 the west one, 1 the east one."""
    top = 25.1; inner = 18.5; m = (u0 + u1) / 2; w = u1 - u0
    Q = wall((u0, v1), (u1, v1), top, seed=seed); L = Q.L
    Q.zone(0, 4.75, FOOT, 'stone')
    arch(Q, L / 2, 1.9, 6.45, 6.75, 0.95, 0.75); o = Q.o[-1]; Q.glaze(o, 0.5, curtain=False, lit=False); Q.bars(o, 0.5, 0.44, FR, [(L / 2 - 0.4, 0.07), (L / 2 + 0.4, 0.07)], [], 0.08)
    for e in (-0.55, 0.55): Q.win(L / 2 + e, 0.55, 3.0, 4.2, panes=(1, 1), frame=FR, depth=0.25, sill=None, curtain=False, lit=False)
    slits(Q, L / 2, 3, 0.72, 0.24, 14.25, 16.35, 0.45, 0.0); slits(Q, L / 2, 3, 0.72, 0.24, 10.75, 13.8, 0.45, 0.0, None)
    o = arch(Q, L / 2, 2.5, 21.15, 21.35, 1.25, 0.62); Q.glaze(o, 0.5, curtain=False, lit=False); Q.bars(o, 0.5, 0.42, SMOOTH, [(L / 2 + e, 0.09) for e in (-0.62, 0, 0.62)], [], 0.08); rocks(Q, 0.1, L - 0.1, 4.9, 24.0); Q.done(cap=False)
    q = twin(F, Q); Q.box('stone', L / 2 - 1.62, L / 2 + 1.62, 0, 0.1, 17.55, 18.65, dim(SMOOTH, 0.95), 'b')
    for i in range(7): q.box('stone', L / 2 - 1.5 + 0.44 * i, L / 2 - 1.18 + 0.44 * i, 0.1, 0.17, 17.7 + 0.12 * (i % 2), 18.45 - 0.1 * (i % 3), dim(SMOOTH, 0.86 + 0.09 * (i % 3)), 'b')
    for e in (-1.6, -0.55, 0.55, 1.6): q.box('stone', L / 2 + e - 0.14, L / 2 + e + 0.14, 0, 0.3, 17.0, 17.55, SMOOTH, 't')
    side = wall((u1, v1), (u1, v0), top, seed=seed + 1, base=None if g > 0 else inner); other = wall((u0, v0), (u0, v1), top, seed=seed + 2, base=None if g < 0 else inner); back = wall((u1, v0), (u0, v0), top, seed=seed + 3, base=17.0)
    for X, outer in ((side, g > 0), (other, g < 0), (back, False)):
        x = X.L / 2 if X is back else (1.6 if X is side else X.L - 1.6); mid = X.L / 2
        o = arch(X, mid, 2.2, 21.15, 21.4, 1.1, 0.55); X.glaze(o, 0.5, curtain=False, lit=False); X.bars(o, 0.5, 0.42, SMOOTH, [(mid - 0.4, 0.09), (mid + 0.4, 0.09)], [], 0.08)
        if outer:
            c = X.L * 0.31 if X is side else X.L * 0.69; X.zone(0, 4.75, FOOT, 'stone'); slits(X, c, 3, 0.5, 0.2, 14.25, 16.2, 0.4); slits(X, c, 3, 0.5, 0.2, 10.75, 13.8, 0.4, 0, None); slits(X, c, 3, 0.4, 0.3, 6.9, 7.9, 0.3, 0, None); X.door(c, 1.2, G(u1 if g > 0 else u0, v1 - 1.8) + 0.15, G(u1 if g > 0 else u0, v1 - 1.8) + 2.6, col=WOOD, leaves=1, depth=0.4); rocks(X, 0.1, X.L - 0.1, 4.9, 24.0)
        else: rocks(X, 0.1, X.L - 0.1, inner + 2.5, 24.0, 0.3)
        X.done(cap=False)
    sq = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)][::-1]                                     # (clockwise from above: the mouldings' outside)
    low = [(u0, v0 + (0 if g < 0 else 5.0)), (u0, v1), (u1, v1), (u1, v0 + (0 if g > 0 else 5.0))]
    for y, c, p, prt in ((STR, SMOOTH, 0.26, 'stone'), (4.7, dim(FOOT, 1.06), 0.2, 'stone')): T.mould(low, [(0, y - 0.3), (p * 0.5, y - 0.26), (p, y - 0.1), (p, y + 0.08), (0, y + 0.3)], c, False, prt)
    T.mould(sq[::-1], [(0, 24.05), (0.12, 24.15), (0.12, 24.5), (0.34, 24.75), (0.42, 25.0), (0.42, 25.25), (0, 25.4)], SMOOTH, True, 'stone')
    for u, v in ((u0, v1), (u1, v1), (u1, v0), (u0, v0)): c = (u + (0.12 if u == u0 else -0.12), v + (0.12 if v == v0 else -0.12)); T.lathe('stone', *c, [(0.1, 19.9), (0.42, 20.7), (0.5, 20.8), (0.5, 21.2), (0.42, 21.3), (0.42, 23.1), (0.52, 23.2), (0.52, 23.5), (0.34, 23.8), (0.1, 24.15), (0, 24.2)], SMOOTH, 9)
    # the roof: four sides that bend in to a copper tip, a band of paler tiles at their foot
    h = w / 2 + 0.36; vm = (v0 + v1) / 2; hv = (v1 - v0) / 2 + 0.36; P = [(1.0, 25.35), (0.95, 26.0), (0.895, 26.8), (0.82, 27.7), (0.735, 28.6), (0.62, 29.5), (0.49, 30.35), (0.33, 31.2), (0.16, 31.95)]
    for (r0, a), (r1, b) in zip(P, P[1:]):
        c = BAND if a in (26.0,) else TILE
        for du, dv in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            q_ = lambda r, e: (m + (du * h + dv * e * h) * r, vm + (dv * hv + du * e * hv) * r); T.face('pantiles', [(*q_(r0, -1), a), (*q_(r0, 1), a), (*q_(r1, 1), b), (*q_(r1, -1), b)], c, (du * (b - a), dv * (b - a), h * (r0 - r1)))
    T.lathe('metal', m, vm, [(0.72, 31.7), (0.6, 31.85), (0.2, 32.45), (0.1, 32.75), (0.22, 32.9), (0.22, 33.1), (0, 33.25)], GREEN, 10); T.mould([(m - h, vm + hv), (m + h, vm + hv), (m + h, vm - hv), (m - h, vm - hv)], [(0, 25.25), (0.1, 25.28), (0.1, 25.42), (0, 25.46)], GREEN, True, 'metal')


tower(-15.5, -9.6, 9.0, 15.05, -1, 3); tower(9.7, 15.7, 8.7, 14.55, 1, 13)


# ---------------------------------------------------------------- the middle: the gable's front, its three doors, the loggia, and the two flanks with the cloths
HALF, FV = 5.85, 14.35; V0 = 14.0; g0 = min(G(-6, 16), G(6, 16)); FLOOR = 3.42
Q = wall((-HALF, FV), (HALF, FV), [(0, 20.35), (HALF, 26.2), (HALF * 2, 20.35)], seed=21); q = twin(F, Q); L = Q.L; X = L / 2; N, E, V = Q.dirs(); P3 = 4.32; B5 = 2.16
Q.zone(0, FLOOR + 1.1, FOOT, 'stone')
for i in (-1, 0, 1):
    s = X + P3 * i; o = arch(Q, s, 1.9, FLOOR, 6.7, 0.95, 0.72, 0.85, 1); Q.quad('wood', [(s - 0.95, -0.85, FLOOR), (s + 0.95, -0.85, FLOOR), (s + 0.95, -0.85, 6.1), (s - 0.95, -0.85, 6.1)], WOOD, N); Q.glaze(o, 0.85, curtain=False, lit=True, y0=6.1); Q.bars(o, 0.85, 0.78, WOOD, [(s, 0.09)], [(6.1, 0.14)], 0.1)
    for e in (-1, 1):
        Q.quad('glass', [(s + e * 0.46 - 0.24, -0.82, 4.6), (s + e * 0.46 + 0.24, -0.82, 4.6), (s + e * 0.46 + 0.24, -0.82, 5.8), (s + e * 0.46 - 0.24, -0.82, 5.8)], 0x5a5046, N); q.box('wood', s + e * 0.46 - 0.3, s + e * 0.46 + 0.3, -0.84, -0.79, 3.65, 4.4, dim(WOOD, 1.2), 'b')
        u = -HALF + s + e * 1.22; T.lathe('stone', u, FV + 0.02, [(0.26, FLOOR), (0.26, FLOOR + 0.9), (0.18, FLOOR + 1.0), (0.17, 6.2), (0.3, 6.45), (0.3, 6.72), (0, 6.75)], SMOOTH, 9)
for e in (-1, 1): Q.win(X + e * 5.2, 0.5, 5.6, 7.2, panes=(1, 2), head='round', rise=0.25, frame=FR, depth=0.3, sill=None, curtain=False, lit=False)
# the loggia: five arches on short columns, a wall of ochre with its windows behind
L0, L1, LB = X - 2.5 * B5, X + 2.5 * B5, 1.9
for i in range(5): arch(Q, L0 + B5 * (i + 0.5), 1.56, 10.55, 14.0, 0.78, 0.28, 0.5, 2, p=0.08, floor=False)
Q.done(ends='lr', cap=False)
for i in range(6):
    s = L0 + B5 * i
    if 0 < i < 5: T.lathe('stone', -HALF + s, FV - 0.22, [(0.42, 10.55), (0.42, 10.8), (0.34, 10.9), (0.31, 13.2), (0.36, 13.25), (0.46, 13.6), (0.46, 13.98), (0, 14.0)], SMOOTH, 12)
b0, b1, bv = -HALF + L0, -HALF + L1, FV - 0.5 - LB
Z = T.front((b0, bv), (b1, bv), 15.3, 10.4, OCHRE, part='plaster', proud=0.0, seed=5, lit=0.0)
for i in range(5): Z.win(B5 * (i + 0.5), 1.25, 10.6, 13.7, panes=(2, 3), frame=FR, depth=0.18, sill=None, curtain=False, lit=i % 2 == 0)
Z.done(cap=False); T.face('stone', [(b0, bv, 10.55), (b1, bv, 10.55), (b1, FV, 10.55), (b0, FV, 10.55)], SMOOTH, (0, 0, 1)); T.face('plaster', [(b0, bv, 15.25), (b1, bv, 15.25), (b1, FV - 0.4, 15.25), (b0, FV - 0.4, 15.25)], dim(OCHRE, 0.9), (0, 0, -1))
for u, e in ((b0, 1), (b1, -1)): T.face('plaster', [(u, bv, 10.5), (u, FV - 0.4, 10.5), (u, FV - 0.4, 15.3), (u, bv, 15.3)], dim(OCHRE, 0.92), (e, 0, 0))
for i in range(5):                                                                  # (a round balcony before the first, third and fifth, a rail of stone in the others)
    s = L0 + B5 * (i + 0.5); u = -HALF + s
    if i % 2:
        Q.box('stone', s - 0.8, s + 0.8, -0.3, -0.1, 11.3, 11.45, SMOOTH, ''); [q.box('stone', s - 0.6 + 0.4 * j - 0.07, s - 0.6 + 0.4 * j + 0.07, -0.27, -0.13, 10.55, 11.3, SMOOTH, 'bt') for j in range(4)]; continue
    n = 9; A = [math.pi * j / n for j in range(n + 1)]; at = lambda r, a, y: (u - r * 1.06 * math.cos(a), FV + r * 0.98 * math.sin(a), y)
    for r0, y0, r1, y1, c in ((0.35, 9.0, 0.95, 9.75, 0.9), (0.95, 9.75, 1.28, 10.05, 0.95), (1.28, 10.05, 1.28, 10.3, 1.06), (1.2, 10.3, 1.2, 11.2, 0.98), (1.3, 11.2, 1.3, 11.42, 1.08)): skin(T, 'stone', [[at(r0, a, y0), at(r1, a, y1)] for a in A], dim(SMOOTH, c), lambda i_, j_: (-math.cos(A[i_] + 0.17), math.sin(A[i_] + 0.17), -0.3 if y1 - y0 < 0.8 and r1 > r0 else 0))
    for y, r, c in ((11.42, 1.3, 1.08), (10.55, 1.2, 0.9)): [T.face('stone', [(u, FV, y), at(r, a, y), at(r, b, y)], dim(SMOOTH, c), (0, 0, 1)) for a, b in zip(A, A[1:])]
    for j in range(n): a = (A[j] + A[j + 1]) / 2; F.face('stone', [at(1.215, a - 0.09, 10.5), at(1.215, a + 0.09, 10.5), at(1.215, a + 0.09, 11.05), at(1.215, a - 0.09, 11.05)], dim(SMOOTH, 0.62), (-math.cos(a), math.sin(a), 0))
# the strip of lit letters under the round windows, the triple window, the five slits and the relief up in the gable
Q = T.front((-HALF, FV), (HALF, FV), 26.2, 15.0, GRAN, part='ashlar', proud=0.0, seed=22); q = twin(F, Q)
Q.box('paint', X - 5.45, X + 5.45, 0.02, 0.5, 15.55, 16.4, 0x23211f, ''); hold(0.6); sign(q, X, 15.8, 'KANSALLISTEATTERI', 0.36, 0xe9d9f2, 0.02, part='lamp', o=0.52, lit=True); hold(1.0)
def hole(s, w, y0, y1, r=None):                                                    # (a dark pane with its stone frame, laid on the wall)
    if r: K = 18; C = lambda a, d, o: (s + d * math.cos(a), o, (y0 + y1) / 2 + d * math.sin(a)); [(Q.quad('glass', [C(0, 0, 0.02), C(2 * math.pi * j / K, r, 0.02), C(2 * math.pi * (j + 1) / K, r, 0.02)], 0x3f4a5a, N), Q.quad('stone', [C(2 * math.pi * j / K, r, 0.09), C(2 * math.pi * j / K, r + 0.2, 0.07), C(2 * math.pi * (j + 1) / K, r + 0.2, 0.07), C(2 * math.pi * (j + 1) / K, r, 0.09)], dim(SMOOTH, 0.96 + 0.06 * (j % 2)), N)) for j in range(K)]; return
for e in (-1, 1):
    for s in (3.55,):
        hole(X + e * s, 0, 17.35, 18.45, 0.5); [q.box('metal', X + e * s + a - 0.025, X + e * s + a + 0.025, 0.02, 0.06, 17.45, 18.35, FR, 'bt') for a in (-0.16, 0.16)]
        for d in (-1.15, 1.15):                                                     # (carved stones beside them)
            c = X + e * s + d; Q.box('stone', c - 0.38, c + 0.38, 0, 0.07, 17.45, 18.35, dim(SMOOTH, 0.94), 'b')
            for j in range(4): q.box('stone', c - 0.26 + 0.17 * j - 0.055, c - 0.26 + 0.17 * j + 0.055, 0.07, 0.13, 17.55 + 0.1 * (j % 2), 18.25 - 0.12 * ((j + 1) % 3), dim(SMOOTH, 1.04), 'b')
Q.box('stone', X - 1.62, X + 1.62, 0, 0.1, 16.5, 19.0, SMOOTH, 'b'); Q.box('stone', X - 0.72, X + 0.72, 0, 0.1, 19.0, 19.75, SMOOTH, 'b'); ring(Q, 'stone', curve(X, 0.4, 19.75, 19.75, 19.95, 10), curve(X, 0.98, 19.75, 19.75, 20.6, 10), 0.13, SMOOTH, 1, 2)
for e, y1 in ((-1.02, 18.75), (0, 19.85), (1.02, 18.75)): Q.quad('glass', [(X + e - 0.32, 0.105, 16.75), (X + e + 0.32, 0.105, 16.75), (X + e + 0.32, 0.105, y1 - 0.2), (X + e + 0.2, 0.105, y1), (X + e - 0.2, 0.105, y1), (X + e - 0.32, 0.105, y1 - 0.2)], 0x46566a, N); Q.box('stone', X + e - 0.42, X + e + 0.42, 0.1, 0.2, 16.6, 16.75, SMOOTH, ''); q.box('metal', X + e - 0.32, X + e + 0.32, 0.105, 0.14, 17.6, 17.66, FR, '')
for i in range(5): e = (i - 2) * 0.66; h = 1.15 + (0.12 if i % 2 else 0.0); Q.quad('glass', [(X + e - 0.17, 0.012, 21.75), (X + e + 0.17, 0.012, 21.75), (X + e + 0.17, 0.012, 21.75 + h), (X + e - 0.17, 0.012, 21.75 + h)], 0x39404c, N); Q.box('stone', X + e - 0.27, X + e + 0.27, 0, 0.1, 21.55, 21.72, SMOOTH, ''); Q.box('stone', X + e - 0.25, X + e + 0.25, 0, 0.1, 21.78 + h, 21.98 + h, SMOOTH, '')
Q.box('stone', X - 0.75, X + 0.75, 0, 0.12, 23.35, 24.4, dim(SMOOTH, 0.96), 'b'); [q.quad('stone', [(X, 0.13, 23.45), (X + 0.62 * math.cos(a - 0.09), 0.19, 23.45 + 0.85 * math.sin(a - 0.09)), (X + 0.62 * math.cos(a + 0.09), 0.19, 23.45 + 0.85 * math.sin(a + 0.09))], dim(SMOOTH, 1.08), N) for a in (0.35 + 0.41 * j for j in range(7))]
gb = T.front((-HALF, FV), (HALF, FV), [(0, 20.35), (HALF, 26.2), (HALF * 2, 20.35)], 20.0, GRAN, part='ashlar', proud=0.0, seed=23)
gb.o = [dict(s0=X - 5.4, s1=X + 5.4, y0=3, y1=16.9), dict(s0=X - 4.6, s1=X + 4.6, y0=17.0, y1=18.9), dict(s0=X - 1.2, s1=X + 1.2, y0=18.0, y1=20.4), dict(s0=X - 1.2, s1=X + 1.2, y0=21.6, y1=24.2)]; rocks(gb, 0.05, L - 0.05, 16.6, 25.6, 0.4)
gb.copings(SMOOTH, t=0.42, p=0.3, back=-0.5, part='stone')
T.box('stone', -0.62, 0.62, FV - 0.5, FV + 0.34, 25.3, 26.9, SMOOTH, 'b'); T.box('stone', -0.72, 0.72, FV - 0.6, FV + 0.44, 26.85, 27.1, SMOOTH, ''); T.figure(0, FV - 0.05, 27.1, 1.5, dim(SMOOTH, 0.96), turn=0, seed=3); [T.box('stone', e * 0.5 - 0.13, e * 0.5 + 0.13, FV - 0.3, FV + 0.2, 27.1, 27.95, SMOOTH, 'b') for e in (-1, 1)]
low = wall((-HALF, FV), (HALF, FV), 15.4, seed=24, base=9.9); low.o = [dict(s0=L0 - 0.1, s1=L1 + 0.1, y0=9.9, y1=15.2)]
under = wall((-HALF, FV), (HALF, FV), 9.8, seed=25); under.o = [dict(s0=X + P3 * i - 1.1, s1=X + P3 * i + 1.1, y0=0, y1=8.2) for i in (-1, 0, 1)] + [dict(s0=X + e * 5.2 - 0.1, s1=X + e * 5.2 + 0.1, y0=5.4, y1=7.3) for e in (-1, 1)]; rocks(under, 0.05, L - 0.05, 4.75, 9.6, 0.5)


def flank(u0, u1, g, seed):
    """Between the gable and a tower: a cloth with the season's play on it, a round window, corbels and a balustrade."""
    global Q, N
    keep = Q, N; Q = wall((u0, V0), (u1, V0), 19.75, seed=seed); L = Q.L; q = twin(F, Q); N = Q.dirs()[0]; s = L / 2; Q.zone(0, 4.75, FOOT, 'stone'); Q.o = []
    rocks_ = [dict(s0=s - 1.35, s1=s + 1.35, y0=10.4, y1=16.2), dict(s0=s - 1.2, s1=s + 1.2, y0=17.2, y1=18.5)]
    Q.win(s + g * 0.4, 0.5, 5.6, 7.2, panes=(1, 2), head='round', rise=0.25, frame=FR, depth=0.3, sill=None, curtain=False, lit=False); hold_ = list(Q.o); Q.o = hold_ + rocks_; rocks(Q, 0.05, L - 0.05, 4.9, 19.0, 0.42); Q.o = hold_; Q.done(cap=False)
    hole(s, 0, 17.35, 18.45, 0.5); [q.box('metal', s + a - 0.025, s + a + 0.025, 0.02, 0.06, 17.45, 18.35, FR, 'bt') for a in (-0.16, 0.16)]
    for d in (-1.25, 1.25): Q.box('stone', s + d - 0.36, s + d + 0.36, 0, 0.07, 17.45, 18.35, dim(SMOOTH, 0.94), 'b'); [q.box('stone', s + d - 0.24 + 0.16 * j - 0.05, s + d - 0.24 + 0.16 * j + 0.05, 0.07, 0.12, 17.55 + 0.1 * (j % 2), 18.25 - 0.1 * (j % 3), dim(SMOOTH, 1.04), 'b') for j in range(4)]
    merlons(Q, 0, L, 19.55); Q.box('stone', 0, L, -0.3, 0.42, 19.55, 19.8, SMOOTH, ''); Q.box('stone', 0, L, -0.1, 0.34, BAL - 0.22, BAL, SMOOTH, '')
    n = 8
    for i in range(n): c = L * (i + 0.5) / n; Q.box('stone', c - 0.1, c + 0.1, 0.02, 0.22, 19.8, BAL - 0.22, SMOOTH, 'bt')
    for c in (0.15, L * 0.5, L - 0.15): u, v = u0 + c, V0 + 0.12; T.box('stone', u - 0.2, u + 0.2, v - 0.2, v + 0.2, BAL, BAL + 0.45, SMOOTH, 'b'); T.lathe('stone', u, v, [(0.3, BAL + 0.45), (0.3, BAL + 0.6), (0.12, BAL + 0.75), (0.2, BAL + 0.95), (0, BAL + 1.2)], SMOOTH, 8)
    T.mould([(u0, V0), (u1, V0)], [(0, STR - 0.3), (0.12, STR - 0.26), (0.24, STR - 0.1), (0.24, STR + 0.08), (0, STR + 0.3)], SMOOTH, False, 'stone')
    hold(0.55); a, b, y0, y1 = s - 1.3, s + 1.3, 10.6, 16.0; tone, ink, text = ((0x4a5878, 0xf2ead8, ['SEITSEMÄN', 'VELJESTÄ']) if g < 0 else (0xe9e4d8, 0x5b4a58, ['TUNTEMATON', 'TALVI'])); Q.box('paint', a, b, 0.2, 0.24, y0, y1, tone, '')
    r = random.Random(seed)
    if g < 0:
        for i in range(7): c = a + 0.25 + 0.34 * i; h = 1.2 + r.uniform(0, 0.8); Q.quad('paint', [(c - 0.2, 0.244 + 0.002 * i, y0 + 1.7), (c + 0.24, 0.244 + 0.002 * i, y0 + 1.7), (c + 0.02, 0.244 + 0.002 * i, y0 + 1.7 + h * 1.4)], (0x2c3b52, 0x6f7f96, 0x3d5068)[i % 3], N)
        Q.quad('paint', [(b - 0.95, 0.243, y1 - 1.1), (b - 0.35, 0.243, y1 - 1.1), (b - 0.35, 0.243, y1 - 0.5), (b - 0.95, 0.243, y1 - 0.5)], 0xf0cf96, N)
    else:
        for i in range(26): x, y, d = a + r.uniform(0.2, 2.4), y0 + r.uniform(1.7, 4.6), r.uniform(0.05, 0.2); Q.quad('paint', [(x - d, 0.244 + 0.0008 * i, y), (x, 0.244 + 0.0008 * i, y - d), (x + d, 0.244 + 0.0008 * i, y), (x, 0.244 + 0.0008 * i, y + d)], (0x8f93a8, 0xb9a7b4, 0x6c728a)[i % 3], N)
    for i, t in enumerate(text): sign(q, s, y0 + 1.0 - 0.42 * i, t, 0.26, ink, 0.012, part='paint', o=0.245)
    hold(1.0); Q, N = keep


flank(-9.65, -HALF, -1, 31); flank(HALF, 9.75, 1, 33)
T.mould([(-HALF, V0 - 0.2), (-HALF, FV), (HALF, FV), (HALF, V0 - 0.2)], [(0, STR - 0.3), (0.12, STR - 0.26), (0.24, STR - 0.1), (0.24, STR + 0.08), (0, STR + 0.3)], SMOOTH, False, 'stone')
for u, s_ in ((-HALF, -1), (HALF, 1)): T.box('stone', u - 0.32, u + 0.32, FV - 0.4, FV + 0.2, 19.2, 20.9, SMOOTH, 'b'); T.lathe('stone', u, FV - 0.1, [(0.36, 20.9), (0.36, 21.1), (0.14, 21.3), (0.24, 21.6), (0, 21.95)], SMOOTH, 8)
T.mould([(-9.65, V0), (9.75, V0)], [(0, 4.45), (0.1, 4.48), (0.2, 4.62), (0.2, 4.76), (0, 4.95)], dim(FOOT, 1.05), False, 'stone')
for u in (-4.3 - 1.9 - 1.2, 4.3 + 1.9 + 1.2):                                      # (the cases with the week's bills beside the doors)
    g = G(u, FV + 0.3); T.box('paint', u - 0.95, u + 0.95, V0 + 0.02, V0 + 0.24, 3.75, 5.35, 0x2a2826, ''); [T.box('lamp' if j == 1 else 'paint', u - 0.86 + 0.6 * j, u - 0.34 + 0.6 * j, V0 + 0.24, V0 + 0.26, 3.9, 5.2, (0xd8cdb8, 0xb9c4d8, 0xcfa79a)[j], '', j == 1) for j in range(3)]


# ---------------------------------------------------------------- the sides of the front: open corners in three storeys, a steep gable to each side street
def bay(u0, u1, v, g, seed):
    """The narrow piece beside a tower, seen from the square."""
    Q = wall((u0, v), (u1, v), 17.75, seed=seed); L = Q.L; s = L / 2; gy = G((u0 + u1) / 2, v); Q.zone(0, 4.75, FOOT, 'stone')
    arch(Q, s, 2.3, gy + 0.5, 6.7, 1.15, 0.6, 0.5, 1); o1 = arch(Q, s, 2.0, 10.4, 12.0, 0.95, 0.4, 0.5, 2)
    for e in (-0.52, 0.52): arch(Q, s + e, 0.82, 14.05, 15.6, 0.41, 0.16, 0.5, 2, p=0.06)
    rocks(Q, 0.1, L - 0.1, 4.9, 17.2, 0.4); Q.done(cap=False); return Q


def side(a, b, g, seed):
    """The front to a side street, its gable over it; the porch's corner is at the square's end."""
    Q = wall(a, b, [(0, 17.75), (6.2, 24.4), (12.4, 17.75)], seed=seed); L = Q.L; gy = G(*a); c = (lambda s: s) if g > 0 else (lambda s: L - s); Q.zone(0, 4.75, FOOT, 'stone')      # (s from the corner at the square)
    arch(Q, c(2.0), 2.2, G(*(a if g > 0 else b)) + 0.5, 6.7, 1.1, 0.6, 0.5, 1); arch(Q, c(2.0), 1.9, 10.4, 12.0, 0.95, 0.4, 0.5, 2)
    for i in range(4): Q.win(c(6.2 + 0.95 * i), 0.5, 7.0, 8.0, panes=(1, 1), frame=FR, depth=0.3, sill=None, curtain=False, lit=False)
    Q.win(c(7.6), 1.2, 3.0, 4.2, panes=(3, 1), frame=FR, depth=0.3, sill=None, curtain=False, lit=False)
    for s in (6.4, 9.6): slits(Q, c(s), 3, 0.58, 0.22, 10.7, 13.3, 0.4, 0.0, None)
    for s in (1.5, 2.5): arch(Q, c(s), 0.7, 14.05, 15.6, 0.35, 0.14, 0.5, 2, p=0.06)
    for s in (5.0, 6.6, 8.2, 9.8): slits(Q, c(s), 2, 0.42, 0.2, 14.4, 15.9, 0.35)
    slits(Q, 6.2, 3, 0.42, 0.42, 19.0, 20.4, 0.35, 0.7); rocks(Q, 0.1, L - 0.1, 4.9, 23.0, 0.36); Q.done(cap=False); Q.copings(SMOOTH, t=0.36, p=0.26, back=-0.45, part='stone'); q = twin(F, Q)
    Q.string(0, L, 17.4, SMOOTH, 0.32, 0.2, 'stone'); Q.string(0, L, 13.75, SMOOTH, 0.2, 0.12, 'stone'); Q.box('stone', 5.85, 6.55, -0.4, 0.3, 23.9, 25.0, SMOOTH, 'b'); u, v = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; T.lathe('stone', u, v, [(0.42, 25.0), (0.42, 25.2), (0.16, 25.4), (0.26, 25.8), (0, 26.4)], GREEN, 8)
    return Q


def porch(u0, u1, v0, v1, g):
    """What is behind the open arches: floors, a vault of shade, a door, rails of wood."""
    gy = G((u0 + u1) / 2, v1) + 0.5; cu = u1 if g < 0 else u0
    for y0, y1 in ((gy, 8.3), (10.4, 13.6), (14.05, 16.6)):
        T.face('stone', [(u0, v0, y0), (u1, v0, y0), (u1, v1, y0), (u0, v1, y0)], SMOOTH, (0, 0, 1)); T.face('plaster', [(u0, v0, y1), (u1, v0, y1), (u1, v1, y1), (u0, v1, y1)], dim(OCHRE, 0.8), (0, 0, -1)); T.face('plaster', [(u0, v0, y0), (u1, v0, y0), (u1, v0, y1), (u0, v0, y1)], dim(OCHRE, 0.85), (0, 1, 0)); T.face('plaster', [(cu, v0, y0), (cu, v1, y0), (cu, v1, y1), (cu, v0, y1)], dim(OCHRE, 0.85), (g, 0, 0))
    m = (u0 + u1) / 2; T.box('wood', m - 0.7, m + 0.7, v0, v0 + 0.08, gy, gy + 2.7, WOOD, 'b'); T.box('wood', m - 0.55, m + 0.55, v0, v0 + 0.06, 10.4, 12.7, 0x4a4038, 'b')
    for y in (11.35, 10.95): T.box('wood', u0, u1, v1 - 0.12, v1 - 0.02, y, y + 0.12, 0x7a5638, ''); x = u0 + 0.05 if g < 0 else u1 - 0.05; T.box('wood', x - 0.05, x + 0.05, v0, v1, y, y + 0.12, 0x7a5638, '')


VW, VE = 9.95, 9.15; bay(-19.1, -15.5, VW, -1, 41); bay(15.7, 19.0, VE, 1, 43); side((-19.1, VW - 12.4), (-19.1, VW), -1, 45); side((19.0, VE), (19.0, VE - 12.4), 1, 47); porch(-18.6, -15.6, VW - 3.6, VW - 0.5, -1); porch(15.8, 18.5, VE - 3.6, VE - 0.5, 1)
for path in ([(-19.1, VW - 12.4), (-19.1, VW), (-15.5, VW)], [(15.7, VE), (19.0, VE), (19.0, VE - 12.4)]):
    for y, c, p in ((STR, SMOOTH, 0.24), (4.7, dim(FOOT, 1.05), 0.18)): T.mould(path, [(0, y - 0.3), (p * 0.5, y - 0.26), (p, y - 0.1), (p, y + 0.08), (0, y + 0.3)], c, False, 'stone')
for u0, u1, v in ((-19.1, -15.5, VW), (15.7, 19.0, VE)): T.mould([(u0, v), (u1, v)], [(0, 17.3), (0.16, 17.4), (0.3, 17.7), (0.3, 17.95), (-0.3, 18.05)], SMOOTH, False, 'stone')
for u, v in ((-19.1, VW), (19.0, VE)): T.lathe('stone', u + (0.15 if u < 0 else -0.15), v - 0.15, [(0.12, 13.6), (0.45, 14.1), (0.45, 17.6), (0.5, 17.9), (0.3, 18.4), (0, 18.9)], SMOOTH, 9)
for u, v in ((-19.1, VW), (19.0, VE)): S.post(*W(u + (0.25 if u < 0 else -0.25), v - 0.25), 0.5, 8)


# ---------------------------------------------------------------- the roofs over the front: red tiles to the square, green copper behind
def slope(pts, col, part='pantiles', cell=3.4):
    """A plane of a roof: its eave a, b and its ridge c, d (over b, over a), in strips."""
    a, b, c, d = pts; n = max(1, round(math.dist(a, b) / cell)); mix = lambda p, q, t: tuple(x + (y - x) * t for x, y in zip(p, q)); nx = ((b[1] - a[1]) * (d[2] - a[2]) - (b[2] - a[2]) * (d[1] - a[1]), (b[2] - a[2]) * (d[0] - a[0]) - (b[0] - a[0]) * (d[2] - a[2]), (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]))
    if nx[2] < 0: nx = tuple(-x for x in nx)
    for i in range(n):
        for j in range(2):
            p = lambda s, t: mix(mix(a, b, s), mix(d, c, s), t); Q_ = [p(i / n, j / 2), p((i + 1) / n, j / 2), p((i + 1) / n, (j + 1) / 2), p(i / n, (j + 1) / 2)]; Q_ = [x for e, x in enumerate(Q_) if math.dist(x, Q_[e - 1]) > 0.02]
            if len(Q_) > 2: T.face(part, Q_, dim(col, 0.95 + 0.1 * ((i * 3 + j * 5) % 4) / 3), nx)


RV, RY = 7.6, 27.8                                                                  # (the big hipped roof's ridge)
slope([(-9.9, V0 - 0.2, 19.8), (9.9, V0 - 0.2, 19.8), (3.8, RV, RY), (-3.8, RV, RY)], TILE); slope([(-9.9, 1.4, 19.8), (9.9, 1.4, 19.8), (3.8, RV, RY), (-3.8, RV, RY)], DARK, 'plaster')
slope([(-9.9, 1.4, 19.8), (-9.9, V0 - 0.2, 19.8), (-3.8, RV, RY), (-3.8, RV, RY)], TILE); slope([(9.9, V0 - 0.2, 19.8), (9.9, 1.4, 19.8), (3.8, RV, RY), (3.8, RV, RY)], TILE)
for e in (-1, 1): slope([(e * (HALF + 0.1), FV - 0.3, 20.35), (e * (HALF + 0.1), 8.0, 20.35), (0, 8.0, 26.3), (0, FV - 0.3, 26.3)], TILE)
T.box('metal', -3.9, 3.9, RV - 0.14, RV + 0.14, RY - 0.06, RY + 0.12, GREEN, ''); T.box('metal', -0.12, 0.12, 8.5, FV - 0.4, 26.25, 26.45, GREEN, '')
for g, u0, u1, v in ((-1, -18.8, -8.5, VW), (1, 18.7, 8.5, VE)):
    r = v - 6.2; slope([(u0, v - 0.1, 17.9), (u1, v - 0.1, 17.9), (u1, r, 24.3), (u0, r, 24.3)], TILE); slope([(u0, v - 12.3, 17.9), (u1, v - 12.3, 17.9), (u1, r, 24.3), (u0, r, 24.3)], DARK, 'plaster'); T.box('metal', min(u0, u1), max(u0, u1), r - 0.12, r + 0.12, 24.25, 24.45, GREEN, '')
T.tube('metal', [(-6.2, 5.6, 25.4), (-6.2, 5.6, 33.0)], 0.07, 0xe9e7e0, 6); hold(0.6); fl = [(-6.1 + 2.5 * i / 6, 5.6 + 0.12 * math.sin(i * 1.3)) for i in range(7)]
for (u, v), (u2, v2), i in zip(fl, fl[1:], range(6)):                                # (the flag: white, its cross blue)
    for y0, y1, c in ((31.4, 31.85, 0), (31.85, 32.2, 1), (32.2, 32.7, 0)): [T.face('sheet', [(u, v + o, y0), (u2, v2 + o, y0), (u2, v2 + o, y1), (u, v + o, y1)], 0x2b4f94 if c or i == 2 else 0xf4f4f4, (0, 1 if o > 0 else -1, 0)) for o in (-0.01, 0.01)]
hold(1.0)


# ---------------------------------------------------------------- behind: the house in grey plaster, the stage and its tower under green copper
def rear(a, b, top, seed, rows, every=3.3, y0=None, crown=True, col=PLA, skip=()):
    """A plastered wall over a rough granite foot; rows of (kind, sill, head, width)."""
    Q = wall(a, b, top, seed=seed, col=col, part='plaster', base=y0); L = Q.L; n = max(1, round(L / every)); tp = min(p[1] for p in Q.top); q = twin(F, Q)
    if y0 is None: Q.zone(0, 3.9, dim(GRAN, 0.86), 'ashlar')
    for r, (kind, sill, head, w) in enumerate(rows):
        for i in range(n):
            s = L * (i + 0.5) / n
            if (r, i) in skip: continue
            if kind == 'arch':
                Q.win(s, w, sill, head, panes=(2, 3), head='round', rise=w / 2, frame=FR, depth=0.28, case=0.0, sill=dim(col, 1.08)); A, B = curve(s, w * 0.86, head - w / 2, head - w / 2, head + w * 0.4, 12)[1:-1], curve(s, w * 1.02, head - w / 2, head - w / 2, head + w * 0.56, 12)[1:-1]; ring(q, 'plaster', A, B, 0.12, dim(col, 1.1)); reveal(q, 'plaster', B, 0, 0.12, dim(col, 1.0), False); reveal(q, 'plaster', A, 0, 0.12, dim(col, 0.8))
            elif kind == 'pair': [Q.win(s + e * (w / 2 + 0.2), w, sill, head, panes=(1, 3), frame=FR, depth=0.24, case=0.0, sill=dim(col, 1.08)) for e in (-1, 1)]
            else: [Q.win(s + e * (w + 0.55), w, sill, head, panes=(1, 2), head='round', rise=w / 2, frame=FR, depth=0.24, sill=None, curtain=False) for e in (-1, 0, 1)]
    Q.done(cap=False)
    for r, (kind, sill, head, w) in enumerate(rows[1:]): Q.string(0, L, sill - 0.85, dim(col, 1.08), 0.24, 0.14)
    if crown:
        Q.mould(0, L, tp - 0.75, [(0, 0), (0.1, 0.05), (0.14, 0.3), (0.34, 0.42), (0.34, 0.62), (0.0, 0.7)], dim(col, 1.06)); m = max(2, round(L / 0.62))
        for i in range(m): q.box('plaster', L * (i + 0.5) / m - 0.12, L * (i + 0.5) / m + 0.12, 0, 0.18, tp - 1.15, tp - 0.74, dim(col, 1.03), 't')
        m = max(1, round(L / 4.6))
        for i in range(m + 1): u, v, _ = Q.P(min(L - 0.3, max(0.3, L * i / m)), -0.2, 0); T.box('plaster', u - 0.22, u + 0.22, v - 0.22, v + 0.22, tp - 0.1, tp + 0.55, dim(col, 1.06), 'b'); T.lathe('plaster', u, v, [(0.3, tp + 0.55), (0.3, tp + 0.68), (0.12, tp + 0.85), (0.18, tp + 1.0), (0, tp + 1.25)], dim(col, 1.06), 7)
    return Q


ROWS = [('arch', 6.0, 8.2, 1.25), ('pair', 10.4, 12.6, 0.85), ('row', 14.3, 15.7, 0.55)]; B0, B1 = -16.3, 15.7
rear((B0, -22.0), (B0, -2.0), 17.6, 51, ROWS, 3.9); rear((B1, -2.6), (B1, -22.0), 17.6, 53, ROWS, 3.9)
slope([(B0, -22, 17.9), (B0, 1.8, 17.9), (-0.3, 1.8, 24.0), (-0.3, -22, 24.0)], GREEN, 'plaster'); slope([(B1, -22, 17.9), (B1, 1.8, 17.9), (-0.3, 1.8, 24.0), (-0.3, -22, 24.0)], GREEN, 'plaster')
for v, u, y in ((-4, -4, 22.2), (-6, 3, 22.8), (-12, -1.5, 23.4), (-9, 9, 19.8), (-16, 8.5, 20.0)): T.box('metal', u - 0.8, u + 0.8, v - 0.7, v + 0.7, y - 1.2, y + 1.0, 0x8f9490, 'b')
ST = [('arch', 6.0, 8.1, 1.2), ('pair', 10.2, 12.3, 0.8), ('pair', 13.8, 15.8, 0.7)]; U0, U1 = -20.0, 18.1
for a, b, s in (((U0, -52), (U0, -39.4), 61), ((U1, -39.4), (U1, -52), 62)): rear(a, b, 17.6, s, ST, 3.15)
for a, b, s in (((U0, -39.4), (U0, -22), 63), ((U1, -22), (U1, -39.4), 64)):
    Q = rear(a, b, [(0, 17.6), (4.4, 17.6), (8.7, 23.4), (13.0, 17.6), (17.4, 17.6)], s, ST, 3.5, crown=False); Q.copings(dim(PLA, 1.08), t=0.3, p=0.2, back=-0.4); q = twin(F, Q); [q.quad('glass', [(8.7 + e * 0.75 - 0.24, 0.02, 18.2), (8.7 + e * 0.75 + 0.24, 0.02, 18.2), (8.7 + e * 0.75 + 0.24, 0.02, 19.7 + (0.7 if e == 0 else 0)), (8.7 + e * 0.75 - 0.24, 0.02, 19.7 + (0.7 if e == 0 else 0))], 0x424c5a, Q.dirs()[0]) for e in (-1, 0, 1)]
    u, v = a[0], -30.7; T.lathe('metal', u, v, [(0.34, 23.4), (0.34, 23.7), (0.12, 24.2), (0.2, 24.6), (0, 25.6)], GREEN, 8)
    u1 = -13.3 if u < 0 else 12.3
    for g in (-1, 1): slope([(u, v + g * 4.3, 17.6), (u1, v + g * 4.3, 17.6), (u1, v, 23.4), (u, v, 23.4)], DARK, 'plaster')
rear((U0, -22), (B0, -22), 17.6, 65, ST[1:2], 3.7); rear((B1, -22), (U1, -22), 17.6, 66, ST[1:2], 2.4); rear((B1, -52), (U0 + 6, -52), 17.6, 67, ST[1:], 4.0)
for u0, u1 in ((U0, -13.3), (12.3, U1)): T.face('plaster', [(u0, -52, 17.55), (u1, -52, 17.55), (u1, -22, 17.55), (u0, -22, 17.55)], GREEN, (0, 0, 1))
T.face('metal', [(-13.3, -52, 21.5), (12.3, -52, 21.5), (12.3, -39, 21.5), (-13.3, -39, 21.5)], 0x7b7d7c, (0, 0, 1)); T.box('plaster', -13.3, 12.3, -52, -39, 17.0, 21.5, dim(PLA, 0.98), 'bt')
C0, C1, D0, D1 = -13.3, 12.3, -39.4, -22.2                                            # (the stage's tower, a turret at each corner)
for a, b, s in (((C0, D1), (C1, D1), 71), ((C1, D1), (C1, D0), 72), ((C1, D0), (C0, D0), 73), ((C0, D0), (C0, D1), 74)): rear(a, b, 29.0, s, [('row', 25.4, 27.0, 0.6)], 5.0, y0=17.0)
for u, v in ((C0, D0), (C1, D0), (C0, D1), (C1, D1)): T.lathe('plaster', u, v, [(0.5, 23.5), (1.25, 25.2), (1.25, 29.6), (1.45, 29.8), (1.45, 30.3), (1.05, 30.35), (1.05, 32.0), (1.2, 32.1), (1.2, 32.4), (0.2, 32.45)], dim(PLA, 1.03), 8, cap=False); [T.box('plaster', u + 1.05 * math.cos(a) - 0.13, u + 1.05 * math.cos(a) + 0.13, v + 1.05 * math.sin(a) - 0.13, v + 1.05 * math.sin(a) + 0.13, 32.3, 32.9, dim(PLA, 1.06), 'b') for a in (math.pi * (2 * j + 1) / 8 for j in range(8))]
um, vm = (C0 + C1) / 2, (D0 + D1) / 2; hu, hv = (C1 - C0) / 2 - 0.4, (D1 - D0) / 2 - 0.4; P = [(0.0, 28.9), (0.6, 30.6), (1.7, 32.9), (3.0, 34.8), (4.5, 36.2), (5.9, 37.0)]
for (i0, a), (i1, b) in zip(P, P[1:]):
    for du, dv in ((0, 1), (1, 0), (0, -1), (-1, 0)): q_ = lambda i, e: (um + du * (hu - i) + dv * e * (hu - i), vm + dv * (hv - i) + du * e * (hv - i)); T.face('plaster', [(*q_(i0, -1), a), (*q_(i0, 1), a), (*q_(i1, 1), b), (*q_(i1, -1), b)], dim(GREEN, 0.94 + 0.03 * (int(a) % 3)), (du * (b - a), dv * (b - a), i1 - i0))
T.box('plaster', um - hu + 5.9, um + hu - 5.9, vm - hv + 5.9, vm + hv - 5.9, 36.9, 38.6, dim(GREEN, 0.9), 'b'); T.box('metal', um - hu + 5.7, um + hu - 5.7, vm - hv + 5.7, vm + hv - 5.7, 38.6, 38.9, dim(GREEN, 1.05), '')
T.lathe('brick', 13.6, -23.2, [(0.7, 17.5), (0.62, 27.8), (0.8, 28.0), (0.8, 28.5), (0, 28.6)], 0xa5614c, 12)      # (the old boiler's chimney)


# ---------------------------------------------------------------- the Small Stage at the park (1954): a dark tiled box over a glass ground floor, white bars before its windows
H0, H1, K0, K1 = -21.0, 17.2, -84.1, -65.2; GLZ, WH = 0x4b4c55, 0xe6e4de; ZT = 22.0; gy = min(G(H0, K0), G(H1, K0), G(H0, K1), G(H1, K1))
def dark(a, b, seed, glass=()):
    Q = wall(a, b, ZT, seed=seed, col=GLZ, part='brick', base=gy + 3.4); q = twin(F, Q); L = Q.L
    for s0, s1, y0, y1 in glass:
        o = Q.cut((s0 + s1) / 2, s1 - s0, y0, y1, depth=0.35, reveal=WH); Q.glaze(o, 0.35, tone=0x5f7284, curtain=False, lit=False); n = round((s1 - s0) / 1.05); m = max(2, round((y1 - y0) / 1.6))
        for i in range(n + 1): s = s0 + (s1 - s0) * i / n; Q.box('paint', max(s0, s - 0.06), min(s1, s + 0.06), -0.35, 0.06, y0, y1, WH, 'bt')
        for j in range(m + 1): y = y0 + (y1 - y0) * j / m; q.box('paint', s0, s1, -0.33, -0.05, y - 0.04, y + 0.04, WH, 'lr')
    Q.done(cap=False); Q.box('paint', 0, L, -0.3, 0.12, ZT - 0.15, ZT + 0.1, 0xb9b8b4, ''); return Q
dark((H1, K0), (H0, K0), 81, [(0.3, 24.5, 15.6, 21.4), (0.3, 6.5, 6.2, 15.6)]); dark((H0, K0), (H0, K1), 82); dark((H1, K1), (H1, K0), 83, [(10.2, 18.6, 6.2, 21.4)]); dark((H0, K1), (H1, K1), 84)
for a, b in (((H1 - 1.2, K0 + 1.4), (H0 + 1.2, K0 + 1.4)), ((H0 + 1.2, K0 + 1.4), (H0 + 1.2, K1)), ((H1 - 1.2, K1), (H1 - 1.2, K0 + 1.4))):
    Q = T.front(a, b, gy + 3.5, gy - 0.6, 0xb7b2a8, part='plaster', proud=0.0, seed=85); n = max(1, round(Q.L / 5)); [Q.shop(Q.L * (i + 0.5) / n, Q.L / n - 0.5, gy + 0.05, gy + 3.2, nx=4, frame=0x5a5a5c, riser=0.2, lit=i % 3 != 1) for i in range(n)]; Q.done(cap=False)
T.face('plaster', [(H0, K0, gy + 3.42), (H1, K0, gy + 3.42), (H1, K1, gy + 3.42), (H0, K1, gy + 3.42)], 0xc9c5bc, (0, 0, -1)); n = 9
for i in range(n + 1): u = H0 + 0.4 + (H1 - H0 - 0.8) * i / n; T.lathe('plaster', u, K0 + 0.4, [(0.2, gy - 0.5), (0.2, gy + 3.45)], 0xd5d1c8, 8, cap=False)
T.face('metal', [(H0, K0, ZT - 0.1), (H1, K0, ZT - 0.1), (H1, K1, ZT - 0.1), (H0, K1, ZT - 0.1)], 0x7d7f80, (0, 0, 1)); T.box('plaster', H0 + 8, H1 - 6, K0 + 12, K1, ZT - 0.2, ZT + 1.9, 0x9a9a98, 'b')
T.box('plaster', -14.0, 11.6, -65.4, -52, 2.0, 21.0, dim(PLA, 0.94), 'b')                 # (what joins the two)

# ---------------------------------------------------------------- its forecourt: three broad steps, granite walls with lamps on their ends, the national writer in bronze
yT = FLOOR; Fv = 18.4
for u0, u1 in ((-7.4, 7.4),): steps(S, k, W(u1, Fv), W(u0, Fv), 2.4, min(G(-4, Fv + 2.6), G(4, Fv + 2.6)), yT, 0xada39a, crest=1.0)
fl = [W(-9.6, FV - 0.3), W(9.7, FV - 0.3), W(9.7, Fv), W(-9.6, Fv)]; S.slab(fl, yT); T.face('slabs', [(-9.6, V0, yT), (9.7, V0, yT), (9.7, Fv, yT), (-9.6, Fv, yT)], 0xb0a69c, (0, 0, 1))
for e in (-1, 1):
    a, b = sorted((e * 7.4, e * 9.65)); lo = G((a + b) / 2, Fv + 1) - 0.5; T.box('ashlar', a, b, Fv - 0.5, Fv, lo, yT + 0.75, 0xa39a92, 'b'); T.box('stone', a - 0.08, b + 0.08, Fv - 0.6, Fv + 0.08, yT + 0.75, yT + 0.98, 0xb8afa6, ''); S.wall(W(a, Fv), W(b, Fv), top=yT + 0.98)
    c = e * 7.95; T.box('ashlar', c - 0.75, c + 0.75, Fv - 0.75, Fv + 2.5, lo, yT + 0.2, 0xa39a92, 'b'); T.box('stone', c - 0.85, c + 0.85, Fv - 0.85, Fv + 2.6, yT + 0.2, yT + 0.42, 0xb8afa6, ''); S.wall(W(c - 0.8, Fv + 2.55), W(c + 0.8, Fv + 2.55), top=yT + 0.42); [S.wall(*p, top=yT + 0.42, both=True) for p in ((W(c - 0.8, Fv), W(c - 0.8, Fv + 2.5)), (W(c + 0.8, Fv), W(c + 0.8, Fv + 2.5)))]
    v = Fv + 1.6; T.lathe('metal', c, v, [(0.42, yT + 0.42), (0.42, yT + 0.6), (0.2, yT + 0.8), (0.14, yT + 1.9), (0.1, yT + 3.2), (0.26, yT + 3.35), (0, yT + 3.4)], 0x3a3d3b, 10); T.box('lamp', c - 0.24, c + 0.24, v - 0.24, v + 0.24, yT + 3.45, yT + 4.05, 0xffdcae, 'bt', True)
    [T.bar('metal', (c + a_ * 0.26, v + b_ * 0.26, yT + 3.4), (c + a_ * 0.26, v + b_ * 0.26, yT + 4.1), 0.05, 0.05, 0x3a3d3b) for a_ in (-1, 1) for b_ in (-1, 1)]; T.lathe('metal', c, v, [(0.42, yT + 4.08), (0.34, yT + 4.2), (0.1, yT + 4.5), (0, yT + 4.75)], 0x3a3d3b, 8)
BR = 0x5a6a5c; c = (0.0, 24.2); gs = G(*c); T.box('stone', -1.9, 1.9, c[1] - 1.7, c[1] + 1.7, gs - 0.3, gs + 0.3, 0x9d8f88, 'b'); T.box('stone', -1.25, 1.25, c[1] - 1.15, c[1] + 1.15, gs + 0.3, gs + 2.3, 0x8f7f78, 'b'); T.box('stone', -1.35, 1.35, c[1] - 1.25, c[1] + 1.25, gs + 2.3, gs + 2.5, 0x9d8f88, ''); y = gs + 2.5; hold(1.0)
T.box('metal', -0.85, 0.85, c[1] - 1.0, c[1] + 0.05, y, y + 1.05, BR, 'b'); T.box('metal', -0.85, 0.85, c[1] - 1.05, c[1] - 0.75, y, y + 2.2, BR, 'b')            # (Aleksis Kivi seated, head bent, hands on his knees)
sec = lambda pts, r, n=10: [T.lathe('metal', *p[:2], [(0.001, p[2])], BR, 3) for p in ()] or T.tube('metal', pts, r, BR, n)
for e in (-1, 1): sec([(e * 0.32, c[1] - 0.4, y + 1.25), (e * 0.4, c[1] + 0.62, y + 1.3)], 0.27); sec([(e * 0.4, c[1] + 0.6, y + 1.3), (e * 0.42, c[1] + 0.72, y + 0.1)], 0.2); sec([(e * 0.56, c[1] - 0.4, y + 2.35), (e * 0.7, c[1] + 0.05, y + 1.75), (e * 0.42, c[1] + 0.5, y + 1.62)], 0.15)
T.lathe('metal', 0, c[1] - 0.35, [(0.5, y + 1.0), (0.52, y + 1.6), (0.6, y + 2.2), (0.45, y + 2.5), (0.17, y + 2.62), (0.15, y + 2.72)], BR, 12); T.lathe('metal', 0, c[1] - 0.18, [(0.1, y + 2.62), (0.24, y + 2.76), (0.29, y + 3.0), (0.25, y + 3.22), (0.1, y + 3.34), (0, y + 3.36)], dim(BR, 0.95), 12)
S.post(*W(*c), 1.75, gs + 4.5)
k.shade(2.2, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
