"""The National Museum of Finland (Gesellius, Lindgren and Saarinen, 1910): grey granite and pale plaster under slate, green copper dormers and turrets, the tower with its
belfry of red brick. Its wings, roofs and the tower's height off the laser scan, the outline off the map, the fronts off street photographs.
    <Blender python> tools/hel/blender/museo.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import curve, ring  # noqa: E402

O = (-737.0, 9302.0); S = Site('museo', O, 11.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 61.5, f); F = T.small(); FRONT = T.front           # (u down the street to the south, v away from it)
S.house(1016, -748, 9305, hide=True, r=90, reach=60)
GRAN, PLA, SLATE, GREEN, BRICK, TRIM, FR = 0x98928b, 0xd8c6a4, 0x6d6974, 0x8fbfa8, 0xa8503c, 0xbab3a8, 0x5b4a40
W = lambda u, v: (O[0] + T.P(u, v)[0], O[1] + T.P(u, v)[1]); G = lambda u, v: M.ground(*W(u, v))
T.front = lambda a, b, *q, **w: FRONT(b, a, *q, **w)                                                      # (the walls below are written with their outside on the left)


def wall(a, b, top, seed, up=None, col=PLA, every=3.6, rows=(), stone=None, y0=None, skip=(), big=None):
    """A wall from a to b: rough granite up to `up`, plaster above, windows in rows (sill, head, width, kind) every so many metres."""
    lo = min(G(*a), G(*b)) if y0 is None else y0; L = math.hypot(b[0] - a[0], b[1] - a[1]); Q = T.front(a, b, top, lo - 0.8, col if stone is None else GRAN, part='plaster' if stone is None else 'rubble', proud=0.0, yg=lambda s: lo, foot=0.88, seed=seed); n = max(1, round(L / every))
    if up is not None and stone is None:
        m = max(1, round(L / 5)); o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); P = lambda s, w: (a[0] + (b[0] - a[0]) * s / L + o[0] * w, a[1] + (b[1] - a[1]) * s / L + o[1] * w)
        T.mould([b, a], [(0.0, up), (0.28, up - 0.18), (0.28, up - 0.45), (0.16, up - 0.5)], TRIM, False, 'stone')
    for r, (y, h, w, kind) in enumerate(rows):
        for i in range(n):
            if (r, i) in skip: continue
            s = L * (i + 0.5) / n
            if kind == 'pair': [Q.win(s + e * (w / 2 + 0.16), w, y, h, panes=(1, 3), depth=0.3, frame=FR, sill=TRIM, lit=False) for e in (-1, 1)]
            else: Q.win(s, w, y, h, panes=(3, 4) if w > 1.4 else (2, 3), head='round' if kind == 'arch' else None, rise=w / 2 if kind == 'arch' else 0, depth=0.35, frame=FR, sill=TRIM, case=0.16 if kind == 'arch' else 0.0, cc=TRIM, lit=False)
    if big:
        s, w, y, h = big; Q.win(s, w, y, h, panes=(5, 6), head='round', rise=w / 2, depth=0.6, frame=FR, sill=TRIM, lit=False); ring(Q, 'stone', curve(s, w / 2, h - w / 2, h - w / 2, h, 14), curve(s, w / 2 + 0.55, h - w / 2, h - w / 2, h + 0.55, 14), 0.1, TRIM, 1, seed)
    return Q


def slope(a, b, r0, r1, y0, y1, col=SLATE, n=0):
    """One side of a roof: eave a to b at y0, ridge r0 to r1 at y1, in strips."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = n or max(1, round(L / 5)); mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); m = ((a[0] + b[0] - r0[0] - r1[0]) / 2, (a[1] + b[1] - r0[1] - r1[1]) / 2)
    for i in range(n):
        s, t = i / n, (i + 1) / n
        for e in range(2):
            p = lambda q, w: (*mix(mix(a, b, q), mix(r0, r1, q), w), y0 + (y1 - y0) * w); Q = [p(s, e / 2), p(t, e / 2), p(t, e / 2 + 0.5), p(s, e / 2 + 0.5)]; Q = [x for i_, x in enumerate(Q) if math.dist(x, Q[i_ - 1]) > 0.02]
            if len(Q) > 2: T.face('plaster', Q, dim(col, 0.95 + 0.08 * ((i * 3 + e * 5) % 4) / 3), (m[0] * (y1 - y0), m[1] * (y1 - y0), m[0] ** 2 + m[1] ** 2))


def wing(u0, u1, v0, v1, eave, ridge, along='u', ends=('hip', 'hip'), col=SLATE, over=0.5, ridgecol=GREEN):
    """The roof over a wing, its ridge along u or v; each end a hip, a gable or open."""
    P = (lambda x, y: (x, y)) if along == 'u' else (lambda x, y: (y, x)); a0, a1, b0, b1 = (u0, u1, v0, v1) if along == 'u' else (v0, v1, u0, u1); m = (b0 + b1) / 2; h = (b1 - b0) / 2; e0, e1 = (0.0 if e == 'gable' else over if e == 'hip' else 0.0 for e in ends)
    r0, r1 = a0 + (h * 0.75 if ends[0] == 'hip' else 0), a1 - (h * 0.75 if ends[1] == 'hip' else 0)
    for g in (-1, 1): slope(P(a0 - e0, m + g * (h + over)), P(a1 + e1, m + g * (h + over)), P(r0, m), P(r1, m), eave, ridge, col)
    if ends[0] == 'hip': slope(P(a0 - e0, b0 - over), P(a0 - e0, b1 + over), P(r0, m), P(r0, m), eave, ridge, col)
    if ends[1] == 'hip': slope(P(a1 + e1, b0 - over), P(a1 + e1, b1 + over), P(r1, m), P(r1, m), eave, ridge, col)
    p, q = P(r0, m), P(r1, m); T.bar('plaster', (*p, ridge + 0.05), (*q, ridge + 0.05), 0.36, 0.28, ridgecol)
    for g in (-1, 1): p, q = P(a0, m + g * (h + over)), P(a1, m + g * (h + over)); T.bar('paint', (*p, eave - 0.05), (*q, eave - 0.05), 0.2, 0.22, GREEN)


def dormers(us, v, y, g, w=1.5, h=1.9, along='u'):
    """A row of pointed copper dormers that look to g along v."""
    for u in us:
        P = (lambda a, b, z: (u + a, v + g * b, z)) if along == 'u' else (lambda a, b, z: (v + g * b, u + a, z)); D = lambda x, y_, z: (x, g * y_, z) if along == 'u' else (g * y_, x, z)
        T.face('plaster', [P(-w / 2, 0, y), P(w / 2, 0, y), P(0, 0, y + h)], dim(GREEN, 0.95), D(0, 1, 0)); T.face('glass', [P(-w * 0.2, 0.03, y + 0.2), P(w * 0.2, 0.03, y + 0.2), P(w * 0.2, 0.03, y + h * 0.5), P(-w * 0.2, 0.03, y + h * 0.5)], 0x3f4a52, D(0, 1, 0))
        for e in (-1, 1): T.face('plaster', [P(e * w / 2 * 1.12, 0.2, y - 0.1), P(0, 0.2, y + h * 1.06), P(0, -h * 1.25, y + h * 1.06), P(e * w / 2 * 1.12, -0.2, y - 0.1)], GREEN, D(e * h, 0, w / 2))
        a = P(0, 0.2, y + h * 1.05); T.lathe('paint', a[0], a[1], [(0.07, a[2]), (0.0, a[2] + 0.55)], GREEN, 5)


def turret(u, v, r, y0, y1, tip, n=12, windows=6, col=GRAN, low=None, belly=True):
    """A round or many-sided turret: from the ground (low) or hung on a corner, small windows round it, a copper cap drawn up to a point."""
    if low is not None: T.lathe('rubble', u, v, [(r, low), (r, y0)], col, n, False)
    elif belly: T.lathe('stone', u, v, [(0.15, y0 - r * 1.5), (r * 0.55, y0 - r * 0.9), (r, y0)], TRIM, n, False)
    T.lathe('rubble', u, v, [(r, y0), (r, y1)], col, n, False); T.lathe('stone', u, v, [(r, y1 - 0.3), (r + 0.25, y1 - 0.1), (r + 0.25, y1 + 0.15), (r, y1 + 0.2)], TRIM, n, False); h = tip - y1
    T.lathe('plaster', u, v, [(r + 0.3, y1 + 0.15), (r * 0.86, y1 + h * 0.16), (r * 0.42, y1 + h * 0.5), (0.12, y1 + h * 0.86), (0.03, tip)], GREEN, n, False)
    for i in range(windows):
        a = 2 * math.pi * (i + 0.5) / windows; c, s = math.cos(a), math.sin(a); q = lambda x, o, y: (u + c * (r + o) - s * x, v + s * (r + o) + c * x, y); T.face('glass', [q(-0.28, 0.03, y1 - 1.9), q(0.28, 0.03, y1 - 1.9), q(0.28, 0.03, y1 - 0.6), q(-0.28, 0.03, y1 - 0.6)], 0x3f4a52, (c, s, 0))
        for x in (-0.33, 0.33): F.bar('stone', q(x, 0.05, y1 - 2.0), q(x, 0.05, y1 - 0.5), 0.12, 0.14, TRIM, 'az')


# ---- the long wing on the street: granite below, plaster with tall arches and pairs of small windows above, copper dormers
A0, A1, AV, AW = -44.0, 1.0, -15.4, -1.6; EA = 24.4; low = (13.2, 15.0, 1.1, '')
Q = wall((A0, AV), (A1, AV), EA, 2, 16.0, every=4.1, rows=[(17.0, 20.6, 1.7, 'arch'), (21.6, 23.4, 0.72, 'pair')]); Q.done()
Q = T.front((A0, AV - 0.32), (A1, AV - 0.32), 15.9, G(-20, -17) - 1.2, GRAN, part='rubble', proud=0.0, yg=lambda s: G(-20, -17), foot=0.86, seed=3); [Q.win(Q.L * (i + 0.5) / 11, 1.1, 13.0, 14.8, panes=(2, 2), head='seg', rise=0.2, depth=0.35, frame=FR, sill=None, lit=False) for i in range(11)]; Q.box('stone', 0, Q.L, -0.3, 0.12, 15.75, 16.0, TRIM, ''); Q.done()
Q = wall((A1, AW), (A0 + 11, AW), EA, 4, 15.0, every=4.4, rows=[(17.0, 20.4, 1.5, 'arch')]); Q.done(ends='')
wing(A0, A1 + 8, AV, AW, EA, 31.4, ends=('hip', 'open')); dormers([A0 + 7 + 4.6 * i for i in range(8)], AV + 1.3, EA + 1.5, -1); dormers([A0 + 13 + 5.6 * i for i in range(6)], AW - 1.3, EA + 1.5, 1, 1.3, 1.6)
# its north end across the yard, the low copper roofs behind
Q = wall((A0, 18.4), (A0, AV), 23.4, 5, 15.6, every=4.4, rows=[(12.9, 14.6, 1.0, ''), (17.0, 20.2, 1.5, 'arch')]); Q.done(); Q = wall((A0 + 11, 18.4), (A0, 18.4), 22.6, 6, 15.6, every=3.7, rows=[(17.0, 19.6, 1.2, '')]); Q.done(); wing(A0, A0 + 11, -1.6, 18.4, 22.7, 25.4, 'v', ('open', 'hip'), GREEN); Q = wall((A0 + 11, AW), (A0 + 11, 9.6), 22.6, 7, 15.0, every=3.8, rows=[(17.0, 19.6, 1.2, '')]); Q.done(ends='')
Q = wall((-4.0, 18.4), (A0 + 11, 18.4), 22.9, 8, 15.6, every=3.9, rows=[(12.9, 14.6, 1.0, ''), (17.2, 19.8, 1.4, 'arch')]); Q.done(); Q = wall((A0 + 11, 9.6), (-4.0, 9.6), 22.9, 9, None, every=3.9, rows=[(17.2, 19.8, 1.4, 'arch')]); Q.done(ends=''); wing(A0 + 11, -4.0, 9.6, 18.4, 22.9, 24.6, ends=('open', 'open'), col=GREEN)
T.face('glass', [(A0 + 11, AW, 18.6), (-4.0, AW, 18.6), (-4.0, 9.6, 18.6), (A0 + 11, 9.6, 18.6)], 0x7d8c92, (0, 0, 1))
# the great hall across, its gable to the street all of granite, the way in under an arch
B0, B1, BV0, BV1 = -3.6, 11.8, -19.4, 49.4; EB = 24.6; RB = 32.4; m = (B0 + B1) / 2; g = G(m, BV0 - 1); L = B1 - B0
Q = T.front((B0, BV0), (B1, BV0), [(0, EB - 0.6), (0.7, EB - 0.6), (0.72, EB + 0.9), (L / 2, 34.2), (L - 0.72, EB + 0.9), (L - 0.7, EB - 0.6), (L, EB - 0.6)], g - 0.8, GRAN, part='rubble', proud=0.0, yg=lambda s: g, foot=0.88, seed=11)
Q.win(L / 2, 4.6, 20.4, 26.6, panes=(5, 6), head='round', rise=2.3, depth=0.6, frame=FR, sill=TRIM, lit=False); ring(Q, 'stone', curve(L / 2, 2.3, 24.3, 24.3, 26.6, 14), curve(L / 2, 2.9, 24.3, 24.3, 27.2, 14), 0.1, TRIM, 1, 2); [Q.win(L / 2 + e, 0.62, 28.2, 30.4, panes=(1, 3), depth=0.35, frame=FR, sill=TRIM, lit=False) for e in (-1.0, 0, 1.0)]
for e in (-5.2, 5.2): Q.win(L / 2 + e, 1.1, 20.6, 23.4, panes=(2, 4), depth=0.4, frame=FR, sill=TRIM, lit=False); Q.win(L / 2 + e, 1.2, 14.4, 16.8, panes=(2, 3), depth=0.4, frame=FR, sill=TRIM, lit=False)
# (the way in stands open: in_museo.py is behind it. The two oak leaves are folded back in there)
o = Q.cut(L / 2, 3.9, g + 0.93, g + 5.75, 'round', 1.95, 0.95, None, floor=False); C = curve(L / 2, 1.95, g + 3.8, g + 3.8, g + 5.75, 12); ring(Q, 'stone', C, curve(L / 2, 2.85, g + 3.8, g + 3.8, g + 6.65, 12), 0.22, TRIM, 1, 5)
Q.box('stone', 0, L, 0, 0.2, 18.7, 19.2, TRIM, ''); Q.done()
for e in range(5): [T.box('stone', m + w * 2.02, m + w * (4.2 + e * 0.4), BV0 - 1.0 - 0.7 * (e + 1), BV0, g - 0.6, g + 0.9 - 0.17 * e, dim(TRIM, 0.95 + 0.02 * e), 'b') for w in (-1, 1)]          # (steps at both sides of the ramp a car takes)
Q = wall((B0, AV), (B0, BV0), EB, 12, None, rows=(), stone=1); Q.done(); Q = wall((B1, BV0), (B1, -7.0), EB, 13, None, every=4.0, rows=[(14.4, 16.8, 1.1, ''), (20.6, 23.2, 1.0, '')], stone=1); Q.done()
Q = wall((B1, 1.4), (B1, BV1), EB, 14, 16.4, every=4.7, rows=[(13.6, 15.4, 1.1, ''), (17.6, 21.6, 1.9, 'arch')]); Q.done(); Q = wall((B0, BV1), (B0, 18.4), EB, 15, 16.4, every=4.3, rows=[(13.6, 15.4, 1.1, ''), (17.6, 21.6, 1.9, 'arch')], skip=((0, 5), (0, 6))); o = Q.cut(45.0 - 18.4, 3.7, 11.95, 15.0, 'seg', 0.5, 0.8); Q.casing(o, 0.3, TRIM); Q.done(); Q = wall((B0, 9.6), (B0, AW), EB, 16, None, rows=()); Q.done(ends='')
g2 = G(m, BV1 + 1); Q = T.front((B1, BV1), (B0, BV1), EB, g2 - 0.8, PLA, proud=0.0, yg=lambda s: g2, foot=0.88, seed=17); Q.win(L / 2, 3.6, 17.6, 23.4, panes=(5, 6), head='round', rise=1.8, depth=0.5, frame=FR, sill=TRIM, case=0.3, cc=TRIM, lit=False); [Q.win(L / 2 + e, 1.1, 13.6, 15.6, depth=0.3, frame=FR, sill=TRIM, lit=False) for e in (-4.5, 4.5)]; Q.done()
BM = 39.5; wing(B0, B1, BV0 + 0.8, BM, EB, RB, 'v', ('gable', 'gable')); wing(B0, B1, BM, BV1, EB, RB - 0.3, 'v', ('open', 'hip')); dormers([6 + 5.6 * i for i in range(6)], B0 + 1.4, EB + 1.6, -1, along='v'); dormers([6 + 5.6 * i for i in range(6)], B1 - 1.4, EB + 1.6, 1, along='v')
for g_ in (-1, 1): T.bar('stone', (m, BM, RB + 0.35), (m + g_ * (L / 2 + 0.5), BM, EB + 0.35), 0.7, 0.5, GREEN)                  # (its last ten metres are a block under a hip of its own, behind a copper coping)
for g_ in (-1, 1): T.bar('stone', (m, BV0 + 0.3, 34.3), (m + g_ * (L / 2 - 0.6), BV0 + 0.3, EB + 1.0), 0.9, 0.35, TRIM)
turret(m, BV0 + 0.5, 0.35, 34.2, 34.6, 36.6, 6, 0, belly=False)
# the south wing down from it, the low one round the yard, the round tower at the end
D0, D1, DV0, DV1 = B1, 38.6, 0.6, 12.8; Q = wall((D0, DV0), (D1, DV0), 22.0, 21, 15.6, every=4.4, rows=[(12.9, 14.6, 1.0, ''), (17.0, 20.2, 1.5, 'arch')]); Q.done(); gd = G(D1 + 1, 6)
Q = T.front((D1, DV0), (D1, DV1), [(0, 22.0), (6.1, 28.9), (12.2, 22.0)], gd - 0.8, PLA, proud=0.0, yg=lambda s: gd, foot=0.88, seed=22); Q.win(6.1, 3.0, 16.8, 21.4, panes=(4, 5), head='round', rise=1.5, depth=0.45, frame=FR, sill=TRIM, case=0.25, cc=TRIM, lit=False); [Q.win(6.1 + e, 1.0, 13.0, 14.8, depth=0.3, frame=FR, sill=TRIM, lit=False) for e in (-3.6, 0, 3.6)]; Q.win(6.1, 0.9, 23.4, 25.4, depth=0.3, frame=FR, sill=TRIM, lit=False); Q.done()
Q = wall((D1, DV1), (32.6, DV1), 22.0, 23, 15.6, rows=[(17.0, 19.6, 1.2, '')]); Q.done(); wing(D0, D1, DV0, DV1, 22.0, 28.4, ends=('open', 'gable')); dormers([D0 + 4.5 + 5.2 * i for i in range(4)], DV0 + 1.2, 23.3, -1); dormers([D0 + 4.5 + 5.2 * i for i in range(4)], DV1 - 1.2, 23.3, 1)
Q = wall((32.6, DV1), (32.6, 34.0), 21.2, 24, 15.2, every=4.2, rows=[(16.6, 19.2, 1.3, '')]); Q.done(); Q = wall((23.4, 34.0), (23.4, DV1), 21.2, 25, 15.2, every=4.2, rows=[(16.6, 19.2, 1.3, '')]); Q.done(); wing(23.4, 32.6, DV1, 36.0, 21.2, 23.0, 'v', ('open', 'open'), GREEN)
turret(28.0, 37.5, 4.7, 20.2, 22.6, 30.2, 16, 9, GRAN, G(28, 42) - 0.8); T.lathe('paint', 28.0, 37.5, [(1.0, 27.0), (1.0, 28.6), (1.35, 28.7), (0.5, 30.2), (0.04, 32.0)], GREEN, 8)
turret(-1.2, -15.2, 2.3, 19.8, 25.4, 31.6, 10, 7); turret(A0 + 0.4, AV + 0.4, 2.0, 20.0, 25.0, 30.0, 10, 7); turret(B1 + 0.2, BV0 + 0.4, 1.5, 20.6, 25.2, 29.6, 8, 5); turret(D1, DV0, 1.6, 19.6, 23.4, 27.6, 8, 5)
# ---- the tower: rough granite, an arcade, the belfry of brick, a steep cap of copper with a spire
c = (15.6, -3.2); r = 3.7; g = G(c[0] + 5, c[1] - 5)
for i, (p, q) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):
    P = lambda s, w: (c[0] + s[0] * w, c[1] + s[1] * w); Q = T.front(P(p, r), P(q, r), 45.0, g - 0.8, GRAN, part='rubble', proud=0.0, yg=lambda s: g, foot=0.86, seed=30 + i); L = 2 * r
    for y in (19.0, 26.0, 33.0): Q.win(L / 2, 0.7, y, y + 2.2, panes=(1, 3), depth=0.45, frame=FR, sill=TRIM, lit=False)
    for e in (-1.7, 0, 1.7): Q.win(L / 2 + e, 0.95, 39.6, 43.4, panes=(1, 5), head='round', rise=0.47, depth=0.6, frame=FR, sill=TRIM, lit=False)
    Q.box('stone', -0.2, L + 0.2, -0.3, 0.35, 44.6, 45.3, TRIM, ''); Q.done()
    Q = T.front(P(p, r - 0.35), P(q, r - 0.35), 52.4, 45.0, BRICK, part='brick', proud=0.0, yg=lambda s: 45, foot=0.95, seed=40 + i); L = 2 * r - 0.7
    for e in (-1.55, 1.55): Q.win(L / 2 + e, 1.5, 46.4, 51.0, panes=(2, 5), head='round', rise=0.75, depth=0.5, frame=0x4b3a34, sill=TRIM, lit=False)
    Q.box('stone', -0.1, L + 0.1, 0, 0.3, 52.0, 52.6, TRIM, ''); Q.done()
    a, b = P(p, r + 0.25), P(q, r + 0.25); a1, b1 = P(p, r * 0.62), P(q, r * 0.62); o = (p[0] + q[0], p[1] + q[1]); T.face('plaster', [(*a, 52.5), (*b, 52.5), (*b1, 56.4), (*a1, 56.4)], SLATE, (*o, 1.0)); T.face('brick', [(*a1, 56.3), (*b1, 56.3), (*b1, 59.0), (*a1, 59.0)], BRICK, (*o, 0)); a2, b2 = P(p, r * 0.76), P(q, r * 0.76); T.face('plaster', [(*a2, 58.9), (*b2, 58.9), (*c, 65.2)], GREEN, (*o, 1.0)); T.face('paint', [(*a2, 58.9), (*b2, 58.9), (*b1, 58.9), (*a1, 58.9)], GREEN, (0, 0, -1))
    w = (c[0] + o[0] / 2 * (r * 0.62 + 0.03), c[1] + o[1] / 2 * (r * 0.62 + 0.03)); t = (q[0] - p[0], q[1] - p[1]); T.face('glass', [(w[0] - t[0] * 0.4, w[1] - t[1] * 0.4, 56.7), (w[0] + t[0] * 0.4, w[1] + t[1] * 0.4, 56.7), (w[0] + t[0] * 0.4, w[1] + t[1] * 0.4, 58.6), (w[0] - t[0] * 0.4, w[1] - t[1] * 0.4, 58.6)], 0x3f3a3a, (*o, 0))
T.lathe('paint', *c, [(0.24, 64.6), (0.12, 66.4), (0.4, 66.6), (0.1, 67.0), (0.02, 69.2)], GREEN, 6)
turret(c[0] + r - 0.3, c[1] - r + 0.3, 1.3, 16.0, 30.6, 34.6, 8, 5, GRAN, g - 0.8)
# (a wall for whoever drives against it)
ringl = [(B1, -7), (B1 + 7.6, -7), (B1 + 7.6, DV0), (D1, DV0), (D1, DV1), (32.6, DV1), (33.0, 37), (28, 42.4), (23, 37), (23.4, DV1), (B1, DV1)]
S.wall(*[W(*p) for p in ringl], top=24.0, both=True); S.free(*W(m, (BV0 + BV1) / 2), 61.5, L / 2 + 0.6, (BV1 - BV0) / 2 + 0.6); S.free(*W((A0 + B0) / 2, (AV + 18.4) / 2), 61.5, (B0 - A0) / 2 + 0.6, (18.4 - AV) / 2 + 0.6)          # (what a car meets of the street wings and the great hall is in_museo.py's)
S.clear(*[W(*p) for p in ((A0 - 1, AV - 1), (B0, BV0 - 3), (B1 + 1, BV0 - 3), (D1 + 1, -8), (D1 + 1, 14), (34, 43), (B0 - 1, BV1 + 1), (B0 - 1, 19.4), (A0 - 1, 19.4))])
k.shade(2.0, 24, 0.7, others=[f]); f.shade(0.6, 10, 0.5, others=[k])
S.save({'main': k, 'fine': f})
