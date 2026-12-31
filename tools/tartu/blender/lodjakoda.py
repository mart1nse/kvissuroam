"""Lodjakoda, the barge yard on the Emajõgi (Ujula 98, Salto 2020; tools/tartu/README.md): three black timber tents of slats between the river and the park: the hall where the
barges are built, which a car drives through from the folding gate on the yard to the back gate; the open summer hall beside it, driven through too; the sauna; the yard, its slip,
piers and boats.

Measured on the 2024 laser flight (every corner, both ridges, the roofs' planes) and the air photos; the inside (block walls, end grain floor, balcony, crane, stepped seats) after the
published photographs, its lengths by eye. The roofs reach down to the ground at two corners, as they do there, so a car can climb them. No boat has its real name but the barge Jõmmu."""
import math
from contextlib import contextmanager

import numpy as np

from tartu import Kit, M, Site, dim, mixed
import boats
import parts

parts.hold(0.7)
SLAT, BACK, FASC, ROOF, SEAM, STEEL = 0x6a5d54, 0x35323a, 0x47444b, 0x4c505c, 0x5d6170, 0x34343b
BLOCK, GRAIN, OAK, CONC, YELLOW = 0xe6e0d6, 0xa07c5c, 0xc79a68, 0xc9c5bd, 0xe0ac3a
S = Site('lodjakoda', (862.0, 1640.0), 0.0)
k, f = Kit(S.y0), Kit(S.y0); G = lambda x, z: float(M.ground(x, z)); WATER = -2.5
ang = lambda a, b: math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); dist = lambda a, b: math.hypot(b[0] - a[0], b[1] - a[1])
on = lambda a, b, e: (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e)


@contextmanager
def lifted(dy):
    """What is made in it stands dy higher (a boat's own 0 is the water)."""
    k.y0 -= dy; f.y0 -= dy
    try: yield
    finally: k.y0 += dy; f.y0 += dy


def plane(p, q, r):
    (x0, z0, a), (x1, z1, b), (x2, z2, c) = p, q, r; d = (x1 - x0) * (z2 - z0) - (x2 - x0) * (z1 - z0)
    gx = ((b - a) * (z2 - z0) - (c - a) * (z1 - z0)) / d; gz = ((c - a) * (x1 - x0) - (b - a) * (x2 - x0)) / d
    return lambda x, z: a + gx * (x - x0) + gz * (z - z0)


def wide(P, d):
    """An outline (clockwise seen from above with z down: its outside to the left ... of each side) pushed out by d."""
    n = len(P); c = (sum(p[0] for p in P) / n, sum(p[1] for p in P) / n); O = []
    def line(a, b):
        l = dist(a, b); m = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); s = 1 if m[0] * (a[0] - c[0]) + m[1] * (a[1] - c[1]) > 0 else -1; return (a[0] + m[0] * s * d, a[1] + m[1] * s * d), (b[0] - a[0], b[1] - a[1])
    for i in range(n):
        (p, u), (q, v) = line(P[i - 1], P[i]), line(P[i], P[(i + 1) % n]); w = u[0] * v[1] - u[1] * v[0]
        if abs(w) < 1e-3 * dist((0, 0), u) * dist((0, 0), v): O.append(q); continue
        e = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / w; O.append((p[0] + u[0] * e, p[1] + u[1] * e))
    return O


def slats(a, b, ya, yb, holes=(), step=0.25, h=0.13, back=True, both=False, col=SLAT, foot=None, room=0.42):
    """A wall of level slats from a to b (the game's x, z; its outside to the right of the way), under a roof that runs from ya to yb; holes: (s0, s1, y0, y1)."""
    T = S.turn(k, a, ang(a, b), f); q = T.small(); L = dist(a, b); top = lambda s: ya + (yb - ya) * s / L - room; g = min(G(*a), G(*b)) - 0.25 if foot is None else foot
    y, i = g + 0.3, 0
    while y + h < max(ya, yb) - room:
        s0, s1 = 0.0, L; e = (y + h + room - ya) / (yb - ya) * L if yb != ya else 0
        if top(0) < y + h: s0 = e
        if top(L) < y + h: s1 = e
        cut = [(s0, s1)]
        for h0, h1, y0, y1 in holes:
            if y + h > y0 and y < y1: cut = [r for c0, c1 in cut for r in ((c0, min(c1, h0)), (max(c0, h1), c1)) if r[1] - r[0] > 0.08]
        c = dim(col, 0.93 + 0.12 * ((i * 5) % 7) / 6)
        for c0, c1 in cut:
            n = max(1, round((c1 - c0) / 7))
            for j in range(n):
                u0, u1 = c0 + (c1 - c0) * j / n, c0 + (c1 - c0) * (j + 1) / n; cc = dim(c, 0.96 + 0.07 * ((i * 3 + j * 5) % 4) / 3)
                T.face('wood', [(u0, 0.1, y), (u1, 0.1, y), (u1, 0.1, y + h), (u0, 0.1, y + h)], cc, (0, 1, 0)); T.face('wood', [(u0, 0, y + h), (u1, 0, y + h), (u1, 0.1, y + h), (u0, 0.1, y + h)], cc, (0, 0, 1))
                q.face('wood', [(u0, 0, y), (u1, 0, y), (u1, 0.1, y), (u0, 0.1, y)], dim(cc, 0.8), (0, 0, -1))
                if both: T.face('wood', [(u0, 0.0, y), (u1, 0.0, y), (u1, 0.0, y + h), (u0, 0.0, y + h)], cc, (0, -1, 0))
        y += step; i += 1
    E = sorted({0.0, L, *[x for o in holes for x in o[:2] if 0 < x < L]})
    if back:
        for s0, s1 in zip(E, E[1:]):
            m = (s0 + s1) / 2; low = g
            for h0, h1, y0, y1 in sorted([o for o in holes if o[0] - 0.01 <= m <= o[1] + 0.01], key=lambda o: o[2]):
                if y0 > low + 0.05: T.face('metal', [(s0, -0.12, low), (s1, -0.12, low), (s1, -0.12, y0), (s0, -0.12, y0)], BACK, (0, 1, 0))
                low = y1
            if top(m) > low: T.face('metal', [(s0, -0.12, low), (s1, -0.12, low), (s1, -0.12, max(low, top(s1) + 0.1)), (s0, -0.12, max(low, top(s0) + 0.1))], BACK, (0, 1, 0))
    n = max(1, round(L / 2.4))
    for j in range(n + 1):                                                          # (the uprights the slats are nailed to)
        s = L * j / n; g0 = [o for o in holes if o[0] - 0.02 < s < o[1] + 0.02]; y0 = max([g, *[o[3] for o in g0]])
        if top(s) - y0 > 0.4: q.box('wood', s - 0.05, s + 0.05, -0.1, 0.0, y0, top(s), dim(BACK, 1.1))
    return T


def roof(tris, edges, under=0.42, seam=0.62, sols=True):
    """A roof of planes: tris [((x, z, y) x 3, (i, j) its upper edge)...], edges [(a, b)...] of its rim with a black board under them."""
    for P, (i, j) in tris:
        n = 5; o = [q for q in range(3) if q not in (i, j)][0]; A, B, C = P[i], P[j], P[o]; pl = plane(*P); L = dist(A, B)
        k.face('metal', [_uv(p) for p in P], ROOF, (0, 0, 1)); k.face('metal', [_uv((*p[:2], p[2] - under)) for p in P], dim(BACK, 0.9), (0, 0, -1))
        d = ((B[0] - A[0]) / L, (B[1] - A[1]) / L); m = int(L / seam)                   # (its standing seams, down from the upper edge)
        w = (-d[1], d[0]); sg = 1 if (C[0] - A[0]) * w[0] + (C[1] - A[1]) * w[1] > 0 else -1; w = (w[0] * sg, w[1] * sg); far = (C[0] - A[0]) * w[0] + (C[1] - A[1]) * w[1]; c = ((C[0] - A[0]) * d[0] + (C[1] - A[1]) * d[1])
        for e in range(1, m + 1):
            s = e * L / (m + 1); r = far * (s / c if s < c else (L - s) / (L - c)) if 0 < c < L else far * ((s - c) / (L - c) if c <= 0 and False else (L - s) / (L - c) if c <= 0 else s / c)
            r = max(0, min(far, r)); a = (A[0] + d[0] * s, A[1] + d[1] * s); b = (a[0] + w[0] * r, a[1] + w[1] * r)
            f.bar('metal', _uv((*a, pl(*a) + 0.02)), _uv((*b, pl(*b) + 0.02)), 0.04, 0.07, SEAM, 'be')
    for a, b in edges:
        c = (sum(p[0] for t, _ in tris for p in t) / (3 * len(tris)), sum(p[1] for t, _ in tris for p in t) / (3 * len(tris))); o = (-(b[1] - a[1]), b[0] - a[0]); s = 1 if o[0] * (a[0] - c[0]) + o[1] * (a[1] - c[1]) > 0 else -1
        out = _dir((o[0] * s, o[1] * s)); k.face('metal', [_uv((*a[:2], a[2] - under)), _uv((*b[:2], b[2] - under)), _uv((*b[:2], b[2] + 0.05)), _uv((*a[:2], a[2] + 0.05))], FASC, (*out, 0))


_uv = lambda p: (*S.uv((p[0], p[1])), p[2]); _o = S.uv((0, 0)); _dir = lambda d: tuple(q - w for q, w in zip(S.uv(d), _o))


def skylight(pl, x, z, deg, w=0.62):
    t = S.turn(k, (x, z), deg, f); y = pl(x, z); t.box('plaster', -w, w, -w, w, y - 0.3, y + 0.32, 0xdcdad5, 'bt'); t.face('milk', [(-w, -w, y + 0.32), (w, -w, y + 0.32), (w, w, y + 0.32), (-w, w, y + 0.32)], 0xe9eef2, (0, 0, 1))


# ================================================================ the barge hall
W, E, N, R = (861.0, 1629.1), (910.1, 1646.8), (896.8, 1609.1), (886.3, 1638.2); H = 10.5
pw, pe = plane((*W, 0.31), (*R, H), (*N, H)), plane((*E, 1.29), (*R, H), (*N, H))
t = S.turn(k, R, ang(R, N), f); q = t.small(); L = dist(R, N)                              # (u along the ridge from the yard, v to the east)
X = lambda u, v: (R[0] + (N[0] - R[0]) / L * u - (N[1] - R[1]) / L * v, R[1] + (N[1] - R[1]) / L * u + (N[0] - R[0]) / L * v)
vw, ve = -dist(W, R), dist(R, E); yy = lambda v: H - (0.379 if v < 0 else 0.364) * abs(v)
O = wide([W, E, N], 0.5); Rr = X(-0.5, 0); hy = lambda p, pl: (*p, pl(*p))
roof([((hy(O[0], pw), (*Rr, H), (*O[2], H)), (1, 2)), ((hy(O[1], pe), (*Rr, H), (*O[2], H)), (1, 2))], [(hy(O[0], pw), (*Rr, H)), ((*Rr, H), hy(O[1], pe)), (hy(O[1], pe), (*O[2], H)), ((*O[2], H), hy(O[0], pw))])
k.bar('metal', _uv((*Rr, H + 0.03)), _uv((*O[2], H + 0.03)), 0.5, 0.08, SEAM, 'be')
# its three walls: the gate, the café's glass, the doors; the back gate near the far corner
GATE, TALL = 5.0, 6.5; gl0, gl1 = -19.2, -9.2
slats(X(0, vw), X(0, 0), yy(vw), H, [(gl0 - vw, gl1 - vw, -0.3, 3.25), (-GATE - vw, -vw, -0.3, TALL)])
slats(X(0, 0), X(0, ve), H, yy(ve), [(0, GATE, -0.3, TALL), (12.2, 15.6, -0.3, 3.0)])
bw = lambda u: vw * (1 - u / L); be = lambda u: ve * (1 - u / L)                                       # (where the slanting walls stand)
b0, b1 = X(25.2, be(25.2)), X(28.9, be(28.9)); BG = 4.3; Ln = dist(E, N)
slats(E, N, yy(ve), H, [(dist(E, b0), dist(E, b1), -0.6, BG)]); slats(N, W, H, yy(vw))
F = t.turn((0, 0), 90); fq = F.small()                                                   # (the front's own frame: along it to the east, out to the yard)
boats_letters = lambda T, text, s, y, h, o=0.13: T.front((s - 40, 0), (s + 40, 0), y + h, y, 0xf4f1ea, part='paint', proud=0.0, yg=lambda _: y).sign(40, y, text, h, 0xf4f1ea, 0.03, o=o, font='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', space=1.25, part='paint')
boats_letters(F, 'LODJAKODA', -20.6, 1.62, 0.3)
NW = S.turn(k, N, ang(N, W), f); boats_letters(NW, 'LODJAKODA', 3.2, 7.3, 0.62)
# the gate: its leaves folded at both sides, black, with a row of narrow panes; the rail over it and the slatted leaf on it with its cross
for s in (-1, 1):
    for j in range(3): F.box('metal', s * (GATE - 0.1 - 0.22 * j), s * (GATE - 0.24 - 0.22 * j), 0.05, 1.5, 0.06, TALL - 0.1, dim(FASC, 1.05 - 0.06 * j))
    for j in range(2): fq.box('glass', s * (GATE - 0.66), s * (GATE - 0.7), 0.35 + 0.55 * j, 0.6 + 0.55 * j, 1.4, 3.0, 0x8fa3b4)
F.box('metal', -11.0, 11.4, 0.12, 0.3, TALL + 0.02, TALL + 0.22, 0xb9bcc0, ''); F.box('metal', -GATE, GATE, -0.3, 0.02, TALL - 0.12, TALL + 0.02, FASC, '')
for j in range(24): F.box('wood', 5.6, 11.0, 0.22, 0.3, 0.25 + 0.25 * j, 0.38 + 0.25 * j, dim(0x7a6c61, 0.94 + 0.12 * (j % 3) / 2), 'bns' if False else 'b')
for a, b in (((5.6, 0.34, 0.3), (11.0, 0.34, 6.2)), ((5.6, 0.34, 6.2), (11.0, 0.34, 0.3)), ((5.6, 0.34, 0.25), (5.6, 0.34, 6.4)), ((11.0, 0.34, 0.25), (11.0, 0.34, 6.4))): F.bar('metal', a, b, 0.07, 0.09, STEEL)
for s0, s1 in ((12.4, 13.9), (14.0, 15.4)): F.box('metal', s0, s1, -0.2, -0.02, 0.0, 2.95, STEEL); F.face('clear' if False else 'glass', [(s0 + 0.12, 0.0, 0.3), (s1 - 0.12, 0.0, 0.3), (s1 - 0.12, 0.0, 2.8), (s0 + 0.12, 0.0, 2.8)], 0x9a8f7c, (0, 1, 0))
for j in range(5): s = -26 + 1.45 * j - 0.3; fq.tube('metal', [(s, 2.1, -0.3), (s, 2.1, 0.75), (s + 0.12, 2.1, 0.86), (s + 0.78, 2.1, 0.86), (s + 0.9, 2.1, 0.75), (s + 0.9, 2.1, -0.3)], 0.032, STEEL, 6)


def slip(P, part, col, dy=0.05, cell=2.2, skirt=0.0):
    """A flat thing laid on the ground over a quad of points."""
    a, b, c, d = P; n, m = max(1, round(dist(a, b) / cell)), max(1, round(dist(b, c) / cell)); p = lambda i, j: on(on(a, b, i / n), on(d, c, i / n), j / m); y = lambda r: max(G(*r), WATER - 1.2) + dy
    for i in range(n):
        for j in range(m): r = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)]; k.face(part, [_uv((*w, y(w))) for w in r], dim(col, 0.97 + 0.05 * ((i * 3 + j * 5) % 4) / 3), (0, 0, 1))


slip([X(-0.2, -GATE - 0.2), X(-0.2, GATE + 0.2), X(-2.6, GATE + 0.2), X(-2.6, -GATE - 0.2)], 'concrete', 0xd6d1c7, 0.05)

# ---------------------------------------------------------------- inside: the ship hall
FL, HW, U1 = 0.15, 5.4, 24.3; cy = lambda v: yy(v) - 0.55
def lay(kit_, part, u0, u1, v0, v1, y, col, cell=2.0, up=1, tone=lambda u, v: 1.0):
    n, m = max(1, round((u1 - u0) / cell)), max(1, round((v1 - v0) / cell))
    for i in range(n):
        for j in range(m):
            P = [(u0 + (u1 - u0) * (i + a) / n, v0 + (v1 - v0) * (j + b) / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]; yk = y if callable(y) else (lambda u, v: y); w = 0.96 + 0.07 * ((i * 7 + j * 5) % 5) / 4
            t.face(part, [(*p, yk(*p)) for p in P], (lambda c: lambda a, b, c_: c)(dim(col, w * sum(tone(*p) for p in P) / 4)), (0, 0, up))
sunny = lambda u, v: 1.12 - 0.3 * min(1, u / 14)                                          # (daylight comes in at the gate)
lay(k, 'lit pavers', 0.0, U1, -HW, HW, FL, GRAIN, 1.35, tone=sunny); lay(k, 'lit metal', 0.2, U1, -HW, 0, lambda u, v: cy(v), 0x5a5a63, 2.7, -1, sunny); lay(k, 'lit metal', 0.2, U1, 0, HW, lambda u, v: cy(v), 0x5a5a63, 2.7, -1, sunny)
for s in (-1, 1):
    n = 12
    for i in range(n):
        u0, u1 = U1 * i / n, U1 * (i + 1) / n
        for y0, y1, c, p in ((FL, 3.1, 0xf0ece4, 'lit render'), (3.1, 5.8, BLOCK, 'lit brick'), (5.8, cy(HW), BLOCK, 'lit brick')):
            g = lambda u, y: 1.02 * sunny(u, 0) * (0.86 if y < 0.5 else 1.0 if y < 6 else 0.88)
            t.face(p, [(u0, s * HW, y0), (u1, s * HW, y0), (u1, s * HW, y1), (u0, s * HW, y1)], (lambda c, a, b: lambda *_: c)(dim(c, (g(u0, y0) + g(u1, y1)) / 2), 0, 0), (0, -s, 0))
    for i in range(6): u = 0.5 + 4.7 * i; t.box('lit metal', u - 0.13, u + 0.13, s * HW, s * (HW - 0.22), FL, cy(HW), STEEL, 'bt')
    t.box('lit metal', 0.3, U1, s * (HW - 0.02), s * (HW - 0.3), 6.15, 6.4, 0x3d3d45, '')                        # (the crane's rail)
    for i in range(4): t.box('lamp', 2.5 + 5.6 * i, 5.0 + 5.6 * i, s * 2.6 - 0.09, s * 2.6 + 0.09, 7.7, 7.78, 0xfff1dc, '', True)
for i in range(1, 6):                                                                      # (steel trusses under the roof)
    u = 0.5 + 4.7 * i; y0 = 7.55
    if u > U1: continue
    for a, b in [((-HW, y0), (HW, y0)), ((-HW, cy(HW) - 0.1), (0, cy(0) - 0.15)), ((HW, cy(HW) - 0.1), (0, cy(0) - 0.15)), ((0, y0), (0, cy(0) - 0.1)), *[((s * 2.7, y0), (s * 2.7, cy(2.7) - 0.1)) for s in (-1, 1)], *[((s * 2.7, y0), (0, cy(0) - 0.2)) for s in (-1, 1)], *[((s * HW, y0), (s * 2.7, cy(2.7) - 0.2)) for s in (-1, 1)]]:
        t.bar('lit metal', (u, *a), (u, *b), 0.1, 0.13, STEEL, 'be')
t.bar('lit paint', (8.4, -HW + 0.2, 6.62), (8.4, HW - 0.2, 6.62), 0.3, 0.42, YELLOW)                             # (the yellow crane and its hook)
for s in (-1, 1): t.box('lit paint', 7.5, 9.3, s * (HW - 0.12), s * (HW - 0.42), 6.42, 6.78, 0x4e6fa8, '')
t.box('lit paint', 8.05, 8.75, 1.0, 1.8, 6.2, 6.9, 0x4e6fa8, ''); t.tube('lit metal', [(8.4, 1.4, 6.3), (8.4, 1.4, 4.3)], 0.03, STEEL, 5); t.box('lit paint', 8.28, 8.52, 1.28, 1.52, 4.0, 4.35, YELLOW, '')
t.box('lit metal', 1.5, 20.5, -HW, -HW + 1.25, 3.0, 3.16, 0x44444c, ''); t.box('lit metal', 1.5, 20.5, -HW + 1.21, -HW + 1.25, 3.16, 4.2, 0x3a3a42, '')          # (the balcony and the stair down from it)
for i in range(9): t.box('lit metal', 20.5 + 0.28 * i, 20.8 + 0.28 * i, -HW, -HW + 1.1, 2.8 - 0.31 * i, 2.86 - 0.31 * i, 0x4a4a52, '')
t.bar('lit metal', (20.5, -HW + 1.15, 4.1), (23.1, -HW + 1.15, 1.3), 0.06, 0.06, STEEL)
for u, s, w in ((5.5, 1, 1.6), (15.0, 1, 1.0), (12.0, -1, 0.9), (17.5, -1, 0.9)): t.box('lit metal', u - w / 2, u + w / 2, s * HW, s * (HW - 0.07), FL, 2.4, 0x3d4a58 if w > 1.2 else 0x4a4a52, 'b')
# the narrow black end with the back gate
c0, c1 = (U1, bw(U1) + 0.45), (U1, be(U1) - 0.45); tip = (L - 0.75, 0.0); g0, g1 = (25.2, be(25.2) - 0.3), (28.9, be(28.9) - 0.3)
t.face('lit pavers', [(U1, c0[1], FL), (U1, c1[1], FL), (*g0, FL), (*tip, FL)], dim(GRAIN, 0.82), (0, 0, 1)); t.face('lit pavers', [(*g0, FL), (*g1, FL), (*tip, FL)], dim(GRAIN, 0.88), (0, 0, 1))
t.face('lit pavers', [(*g0, FL), (*g1, FL), (28.9, be(28.9), FL), (25.2, be(25.2), FL)], dim(GRAIN, 0.95), (0, 0, 1))
def dark(a, b, y0, y1, out, c=0x4b4a52): t.face('lit boards', [(*a, y0), (*b, y0), (*b, y1), (*a, y1)], c, out)
dark(c0, tip, FL, 9.4, (-0.6, 0.7, 0)); dark(c1, g0, FL, 8.4, (-0.6, -0.7, 0)); dark(g1, tip, FL, 9.6, (-0.6, -0.7, 0)); dark(g0, g1, BG, 9.4, (-0.6, -0.7, 0))
for s, c in ((-1, c0), (1, c1)): dark((U1, s * HW), c, FL, 8.0, (1, 0, 0))
t.face('lit metal', [(U1, c0[1], 8.9), (U1, c1[1], 8.9), (*tip, 9.4)], 0x47474f, (0, 0, -1)); t.box('lamp', 26.4, 26.6, -1.6, 0.9, 7.8, 7.88, 0xfff1dc, '', True)
for a, b in ((g0, (25.2, be(25.2))), (g1, (28.9, be(28.9)))): dark(a, b, FL, BG, (0.6 if a is g0 else -0.6, -0.6 if a is g0 else 0.6, 0), 0x3f3f47)
Q = S.turn(k, b0, ang(b0, b1), f)                                                            # (its leaves, slats on a frame, open against the wall outside)
for s0, s1 in ((-2.3, -0.1), (4.75, 6.6)):
    for j in range(15): Q.box('wood', s0, s1, 0.18, 0.26, 0.3 + 0.27 * j, 0.44 + 0.27 * j, dim(0x7a6c61, 0.95 + 0.1 * (j % 2)), 'b')
    Q.bar('metal', (s0, 0.29, 0.25), (s1, 0.29, 4.2), 0.06, 0.07, STEEL)

# what stands in it: a barge's timbers on their blocks along one wall, benches, a rowing boat being built
for i in range(5): t.box('lit wood', 9.5 + 0.1 * i, 17.5 + 0.35 * i, HW - 0.55 - 0.32 * (i % 3), HW - 0.27 - 0.32 * (i % 3), 0.45 + 0.24 * (i // 3), 0.67 + 0.24 * (i // 3), dim(OAK, 0.9 + 0.06 * i), '')
for u in (10.5, 16.0): t.box('lit wood', u - 0.12, u + 0.12, HW - 1.3, HW - 0.2, FL, 0.45, dim(OAK, 0.7), '')
b = t.turn((5.8, -HW + 2.0), 4)
with lifted(FL + 0.55): boats.hull(b, 6.2, 1.7, 0.72, 0xd0a878, bow=0.42, sheer=0.35, deck=0xa9805a, flare=0.62, stern=0.55, part='lit wood', under=0.0)
for u in (4.2, 7.4): t.box('lit wood', u - 0.1, u + 0.1, -HW + 1.3, -HW + 2.7, FL, FL + 0.6, dim(OAK, 0.72), '')
# the café behind the glass: a pale floor, a bar, the stepped seats of end grain
D = 9.0; lay(k, 'lit slabs', 0.1, D, gl0, -HW - 0.2, FL, 0xd9d4ca, 1.8, tone=lambda u, v: 1.08 - 0.02 * u); lay(k, 'lit metal', 0.2, D, gl0, -HW - 0.2, lambda u, v: cy(v), 0x4e4e57, 2.4, -1)
t.face('lit render', [(D, gl0, FL), (D, -HW - 0.2, FL), (D, -HW - 0.2, cy(HW + 0.2)), (D, gl0, cy(gl0))], 0xe6e0d6, (-1, 0, 0)); t.face('lit brick', [(0.1, -HW - 0.2, FL), (D, -HW - 0.2, FL), (D, -HW - 0.2, 7.6), (0.1, -HW - 0.2, 7.6)], BLOCK, (0, -1, 0))
t.face('lit boards', [(0.1, gl0, FL), (D, gl0, FL), (D, gl0, cy(gl0)), (0.1, gl0, cy(gl0))], 0x4b4a52, (0, 1, 0)); t.face('lit render', [(0.05, gl0, 3.2), (0.05, -HW - 0.2, 3.2), (0.05, -HW - 0.2, 7.6), (0.05, gl0, cy(gl0))], 0x55555e, (1, 0, 0))
for i in range(5): t.box('lit boards', 4.4 + 0.9 * i, D, -13.2, -7.0, FL, FL + 0.42 * (i + 1), dim(OAK, 0.96 + 0.05 * (i % 2)))
t.box('lit boards', 2.6, 7.6, -17.6, -16.8, FL, 1.2, dim(OAK, 0.85)); t.box('lit wood', 2.5, 7.7, -17.7, -16.6, 1.2, 1.28, OAK, ''); t.box('lit boards', 2.6, 7.6, gl0 + 0.05, gl0 + 0.4, 1.0, 2.4, dim(OAK, 0.7))
for i in range(4): t.box('lamp', 1.6 + 1.7 * i, 2.9 + 1.7 * i, -12.2, -12.05, 5.0, 5.06, 0xffe9c8, '', True); t.box('lamp', 3.0 + 1.3 * i, 3.14 + 1.3 * i, -17.2, -17.05, 2.3, 2.42, 0xffd9a0, '', True)
for u, v in ((1.8, -11.5), (2.2, -8.4), (1.9, -14.6)): t.lathe('lit wood', u, v, [(0.24, FL), (0.03, FL + 0.05), (0.03, 0.86), (0.42, 0.87), (0.42, 0.91)], OAK, 10)
F.face('clear', [(gl0, 0.0, FL), (gl1, 0.0, FL), (gl1, 0.0, 3.2), (gl0, 0.0, 3.2)], 0x9fb4c4, (0, 1, 0)); n = 8
for i in range(n + 1): s = gl0 + (gl1 - gl0) * i / n; F.box('metal', s - 0.04, s + 0.04, -0.06, 0.08, 0.0, 3.25, STEEL)
F.box('metal', gl0, gl1, -0.06, 0.08, 3.15, 3.27, STEEL, ''); F.box('metal', gl0, gl1, -0.06, 0.08, 0.0, 0.16, STEEL)

# on the roof: its windows, the black panels, pipes and vents of the east side
for x, z in ((874.6, 1625.3), (883.4, 1620.0), (890.5, 1619.4), (879.7, 1630.4), (887.2, 1627.8)): skylight(pw, x, z, ang(R, N))
for x, z in ((896.0, 1618.4), (891.4, 1631.6), (898.4, 1631.8), (896.6, 1636.5), (903.8, 1636.4)): skylight(pe, x, z, ang(R, N))
for u0, u1, v0, v1 in ((1.0, 9.6, 1.6, 3.2), (1.0, 9.6, 4.6, 6.2), (14.2, 21.0, 1.2, 2.8), (13.0, 19.6, 4.2, 5.8), (12.4, 17.6, 7.0, 8.6), (2.0, 9.4, 11.6, 13.2), (2.0, 8.8, 14.6, 16.2)):
    m = round((u1 - u0) / 1.05)
    for i in range(m): a, b_ = u0 + (u1 - u0) * i / m + 0.03, u0 + (u1 - u0) * (i + 1) / m - 0.03; t.face('metal', [(a, v0, yy(v0) + 0.1), (b_, v0, yy(v0) + 0.1), (b_, v1, yy(v1) + 0.1), (a, v1, yy(v1) + 0.1)], 0x323a55, (0, 0.3, 1))
for u, v, h_ in ((12.2, 8.6, 1.3), (11.0, 11.4, 1.0), (13.4, 11.8, 0.9), (15.6, 6.4, 1.1), (10.6, 15.6, 2.4)): t.lathe('metal', u, v, [(0.14, yy(v) - 0.2), (0.14, yy(v) + h_), (0.22, yy(v) + h_ + 0.02), (0.22, yy(v) + h_ + 0.16)], 0x3b3c44, 8)

# ================================================================ the summer hall: open slats on a steel frame
A, C, B, Dm = (824.0, 1632.5), (857.0, 1630.0), (838.2, 1611.0), (840.2, 1631.6); HK = 6.85
pa, pc = plane((*A, 0.83), (*Dm, HK), (*B, HK)), plane((*C, 0.67), (*Dm, HK), (*B, HK)); OK_ = wide([A, C, B], 0.45); dv = (Dm[0] - B[0], Dm[1] - B[1]); D2 = (Dm[0] + dv[0] / dist(Dm, B) * 0.45, Dm[1] + dv[1] / dist(Dm, B) * 0.45)
roof([((hy(OK_[0], pa), (*D2, HK), (*OK_[2], HK)), (1, 2)), ((hy(OK_[1], pc), (*D2, HK), (*OK_[2], HK)), (1, 2))], [(hy(OK_[0], pa), (*D2, HK)), ((*D2, HK), hy(OK_[1], pc)), (hy(OK_[1], pc), (*OK_[2], HK)), ((*OK_[2], HK), hy(OK_[0], pa))], under=0.36)
k.bar('metal', _uv((*D2, HK + 0.03)), _uv((*OK_[2], HK + 0.03)), 0.45, 0.08, SEAM, 'be')
la, lc, lb = dist(A, Dm), dist(Dm, C), dist(C, B); KG = 3.4; o_ = dict(back=False, both=True, step=0.36, h=0.15, room=0.36)
slats(A, Dm, 0.83, HK, [(la - KG, la, -1, 4.3)], **o_); slats(Dm, C, HK, 0.67, [(0, KG, -1, 4.3)], **o_)
b2 = (lb - 6.6, lb - 1.4); slats(C, B, 0.67, HK, [(*b2, -1, 4.2)], **o_); slats(B, A, HK, 0.83, **o_)
for P0, P1, y0, y1, holes in ((A, Dm, 0.83, HK, (la - KG, la)), (Dm, C, HK, 0.67, (0, KG)), (C, B, 0.67, HK, b2), (B, A, HK, 0.83, (99, 99))):    # (its frame: posts and crossing bars)
    T = S.turn(k, P0, ang(P0, P1), f); ll = dist(P0, P1); m = round(ll / 3.2); tp = lambda s: y0 + (y1 - y0) * s / ll - 0.4; P_ = [ll * i / m for i in range(m + 1)]
    for s in P_:
        if tp(s) > 0.5 and not holes[0] < s < holes[1]: T.box('metal', s - 0.07, s + 0.07, -0.3, -0.14, -0.4, tp(s), STEEL)
    for a, b_ in zip(P_, P_[1:]):
        if min(tp(a), tp(b_)) > 1.4 and not (a < holes[1] and b_ > holes[0]): T.bar('metal', (a, -0.22, 0.1), (b_, -0.22, tp(b_)), 0.07, 0.07, STEEL); T.bar('metal', (a, -0.22, tp(a)), (b_, -0.22, 0.1), 0.07, 0.07, STEEL)
KU = S.turn(k, Dm, ang(Dm, B), f); lk = dist(Dm, B); ky = lambda v: HK - 0.4 - (0.375 if v < 0 else 0.365) * abs(v)
for i in range(1, 6):
    u = lk * i / 6.4; half = 15.5 * (1 - u / lk)
    KU.bar('metal', (u, -half, ky(half) - 0.1), (u, 0, ky(0) - 0.1), 0.1, 0.2, STEEL); KU.bar('metal', (u, half, ky(half) - 0.1), (u, 0, ky(0) - 0.1), 0.1, 0.2, STEEL)
    if half > 5: KU.bar('metal', (u, -4.6, ky(4.6) - 0.15), (u, 4.6, ky(4.6) - 0.15), 0.07, 0.1, STEEL)
    for s in (-1, 1):
        if half > 4: KU.small().box('lamp', u - 0.6, u + 0.6, s * 2.9 - 0.06, s * 2.9 + 0.06, ky(2.9) - 0.32, ky(2.9) - 0.26, 0xfff0d8, '', True)
for u, v in ((8.0, -7.4), (10.6, -6.0), (4.0, -8.4), (4.0, 8.6), (7.4, 7.2)):                                     # (long tables with their benches, out of the way through)
    q0 = KU.turn((u, v), 90)
    q0.box('wood', -1.1, 1.1, -0.38, 0.38, 0.72, 0.78, OAK, ''); [q0.box('wood', -1.1, 1.1, s * 0.62, s * 0.92, 0.42, 0.47, OAK, '') for s in (-1, 1)]; [q0.box('wood', s * 0.8 - 0.05, s * 0.8 + 0.05, -0.85, 0.85, -0.2, 0.42, dim(OAK, 0.8)) for s in (-1, 1)]; [q0.box('wood', s * 0.8 - 0.05, s * 0.8 + 0.05, -0.1, 0.1, 0.4, 0.72, dim(OAK, 0.8)) for s in (-1, 1)]

# ================================================================ the sauna
P1, P2, P3 = (806.5, 1630.0), (821.0, 1635.7), (808.5, 1643.5); ps = plane((*P1, 7.26), (*P2, 1.18), (*P3, 7.0)); OS = wide([P1, P2, P3], 0.4)
roof([((hy(OS[0], ps), hy(OS[1], ps), hy(OS[2], ps)), (0, 2))], [(hy(OS[0], ps), hy(OS[1], ps)), (hy(OS[1], ps), hy(OS[2], ps)), (hy(OS[2], ps), hy(OS[0], ps))], under=0.36)
slats(P2, P1, 1.18, 7.26); T = slats(P3, P2, 7.0, 1.18, [(5.4, 7.0, -1, 2.3)]); T.box('wood', 5.4, 7.0, -0.1, 0.0, -0.4, 2.3, 0xb98a5c)
ls = dist(P1, P3); T = slats(P1, P3, 7.26, 7.0, [(3.0, 10.6, -1.2, 2.9)])
T.face('glass', [(3.0, -0.05, 0.1), (10.6, -0.05, 0.1), (10.6, -0.05, 2.9), (3.0, -0.05, 2.9)], 0xb89a78, (0, 1, 0)); [T.box('metal', 3.0 + 1.52 * i - 0.04, 3.0 + 1.52 * i + 0.04, -0.06, 0.06, -0.6, 2.95, STEEL) for i in range(6)]
T.box('boards', 2.0, 11.6, 0.1, 3.4, -0.1, 0.06, 0xa98b6c, ''); [T.box('wood', s - 0.08, s + 0.08, 3.1, 3.3, -2.4, -0.1, 0x7d6a58) for s in (2.4, 5.4, 8.4, 11.2)]
for d in (3.4,): T.k.lathe('metal', *T.P(8.6, -5.2), [(0.16, 4.2), (0.16, 7.0), (0.24, 7.02), (0.24, 7.2)], 0x3b3c44, 8)

# ================================================================ the yard: its slip into the water, the piers, flags, boats and timber
slip([(869.2, 1659.5), (880.0, 1653.4), (882.4, 1665.6), (875.6, 1669.6)], 'concrete', CONC, 0.06)


def pier(a, b, w, y, posts=True, col=0x9b8a78):
    T = S.turn(k, a, ang(a, b), f); L_ = dist(a, b); n = round(L_ / 0.9)
    for i in range(n): T.box('boards', L_ * i / n, L_ * (i + 1) / n - 0.03, -w / 2, w / 2, y - 0.07, y, dim(col, 0.93 + 0.12 * ((i * 5) % 7) / 6))
    for s in (-1, 1):
        T.box('wood', 0, L_, s * (w / 2 - 0.12), s * w / 2, y - 0.3, y - 0.07, dim(col, 0.7), '')
        if posts: [T.lathe('wood', L_ * (i + 0.5) / max(1, round(L_ / 4)), s * (w / 2 + 0.1), [(0.12, WATER - 1.5), (0.12, y + 0.7), (0.0, y + 0.72)], dim(col, 0.62), 7) for i in range(max(1, round(L_ / 4)))]
    return T


pier((879.4, 1667.6), (868.6, 1686.5), 2.6, WATER + 0.75); pier((840.6, 1656.4), (842.4, 1668.2), 2.9, WATER + 0.45, False, 0xb3aca0)
pier((806.6, 1654.0), (811.6, 1660.4), 2.2, WATER + 0.75); pier((818.6, 1665.4), (815.4, 1667.4), 1.4, WATER + 0.6)


def jommu(at, deg, Z=5.0):
    """The barge Jõmmu, black tarred planks, a full bow, a low cabin, the mast laid down over it: 12 m long in life, Z times that here (Martin, 31 Dec 2026: "could you
    make jõmmu around 5x bigger?"), so it lies out in the river. Its shapes are the small one's times Z; planks, window bars and boards are as fine as a big hull wants."""
    T = S.turn(k, at, deg, f); s = T.small(); L_, W_, H_, BOW = 12.0 * Z, 4.3 * Z, 1.35 * Z, 0.36; h = W_ / 2; TAR = 0x3b3638; y0 = WATER - 0.05
    e_ = lambda u: max(0.0, (u - L_ / 2 + BOW * L_) / (BOW * L_)); deck = lambda u: H_ + 0.85 * Z * e_(u) ** 2; half = lambda u: h * (min(1.0, 0.5 + (u + L_ / 2) / (0.12 * L_) * 0.5) if e_(u) == 0 else 1 - e_(u) ** 2.2)
    with lifted(y0):
        n = 13; boats.hull(T, L_, W_, H_, TAR, [((i + 1) / n, dim(0x453a34 if i < 4 else 0x3f3a3b if i < 8 else TAR, 0.93 + 0.17 * ((i * 5) % 7) / 6)) for i in range(n - 1)], bow=BOW, rake=0.7 * Z, sheer=0.85 * Z, deck=None, flare=0.7, stern=0.5, part='boards', n=12, plates=5)
        for h_ in (0.52, 0.8, 1.08): g_ = lambda e: h * (0.7 + 0.3 * (h_ / 1.35) ** 0.6) * e + 0.05; [T.tube('wood', [(-L_ * 0.46, g * g_(0.66), h_ * Z), (-L_ * 0.38, g * g_(1), h_ * Z), (L_ * 0.14, g * g_(1), h_ * Z), *[(u, g * g_(half(u) / h), h_ * Z + 0.85 * Z * e_(u) ** 2 * h_ / 1.35) for u in (L_ * 0.22, L_ * 0.28)]], 0.16, 0x544a45, 6) for g in (-1, 1)]
        m = 40; U = [-L_ / 2 + L_ * i / m for i in range(m + 1)]                            # (the deck in boards from side to side, and the rail along its edge)
        for i, (a, b) in enumerate(zip(U, U[1:])):
            T.face('boards', [(a, -half(a), deck(a) - 0.3), (b, -half(b), deck(b) - 0.3), (b, half(b), deck(b) - 0.3), (a, half(a), deck(a) - 0.3)], dim(0x8a7a68, 0.92 + 0.14 * ((i * 5) % 7) / 6), (0, 0, 1))
            for g in (-1, 1): T.face('wood', [(a, g * half(a), deck(a)), (b, g * half(b), deck(b)), (b, g * max(0, half(b) - 0.5), deck(b)), (a, g * max(0, half(a) - 0.5), deck(a))], 0x5a4c42, (0, 0, 1)); T.face('wood', [(a, g * max(0, half(a) - 0.5), deck(a) - 0.3), (b, g * max(0, half(b) - 0.5), deck(b) - 0.3), (b, g * max(0, half(b) - 0.5), deck(b)), (a, g * max(0, half(a) - 0.5), deck(a))], 0x4c4038, (0, -g, 0))
        c0, c1, cw, cy0, cy1 = -L_ * 0.3, L_ * 0.16, W_ * 0.62, 1.2 * Z, 2.15 * Z; boats.house(T, c0, c1, cw, cy0, cy1, 0x57483c, roof=0x6b6560, win=(1.5 * Z, 1.95 * Z), gap=1.5 * Z, w=0.6 * Z, part='boards', over=0.12 * Z)
        r = 14
        for i in range(r): a, b = -cw / 2 - 0.55 + (cw + 1.1) * i / r, -cw / 2 - 0.55 + (cw + 1.1) * (i + 1) / r - 0.06; T.box('boards', c0 - 0.55, c1 + 0.55, a, b, cy1 + 0.12, cy1 + 0.2, dim(0x6b6560, 0.9 + 0.17 * ((i * 5) % 7) / 6), 'b')
        nw = int((c1 - c0 - 0.5) / (1.5 * Z))                                               # (a frame and a cross in each of the windows at its sides)
        for g in (-1, 1):
            for j in range(nw):
                c = (c0 + c1) / 2 + (j - (nw - 1) / 2) * 1.5 * Z; w = 0.3 * Z; v0, v1 = g * cw / 2, g * (cw / 2 + 0.14)
                for a, b, lo, hi in ((c - w - 0.2, c - w, 1.5 * Z - 0.2, 1.95 * Z + 0.2), (c + w, c + w + 0.2, 1.5 * Z - 0.2, 1.95 * Z + 0.2), (c - w, c + w, 1.5 * Z - 0.2, 1.5 * Z), (c - w, c + w, 1.95 * Z, 1.95 * Z + 0.2), (c - 0.06, c + 0.06, 1.5 * Z, 1.95 * Z), (c - w, c + w, 1.72 * Z - 0.06, 1.72 * Z + 0.06)): T.box('wood', a, b, v0, v1, lo, hi, 0xb7a184, '')
        T.tube('wood', [(-L_ * 0.52, 0.15 * Z, 2.75 * Z), (L_ * 0.4, 0.15 * Z, 3.0 * Z)], 0.11 * Z, 0xb98d5c, 12); T.tube('wood', [(-L_ * 0.46, -0.2 * Z, 2.62 * Z), (L_ * 0.2, -0.2 * Z, 2.72 * Z)], 0.08 * Z, 0xc79a68, 10)
        T.lathe('wood', L_ * 0.24, 0, [(0.14 * Z, 1.2 * Z), (0.12 * Z, 2.95 * Z)], 0x8a6a48, 12); T.lathe('wood', -L_ * 0.4, 0, [(0.1 * Z, 1.2 * Z), (0.1 * Z, 2.7 * Z)], 0x8a6a48, 12)
        for g in (-1, 1):                                                                    # (posts with a rope along the deck)
            P = [-L_ * 0.38 + 0.75 * Z * i for i in range(11)]; [T.lathe('wood', u, g * W_ * 0.44, [(0.045 * Z, 1.2 * Z), (0.045 * Z, 1.95 * Z)], 0x6b5a4a, 8) for u in P]; T.tube('wood', [(u + 0.375 * Z * i, g * W_ * 0.44, (1.9 - 0.1 * i) * Z) for u in P for i in (0, 1)][:-1], 0.02 * Z, 0xb7a184, 6)
            T.box('boards', L_ * 0.125 - 4.6, L_ * 0.125 + 4.6, g * (h - 0.9), g * (h + 0.06), 0.96 * Z, 1.38 * Z, 0x2f2b2d, '')
        boats.letters(T, 'JÕMMU', L_ * 0.125, 1.02 * Z, h, 0.29 * Z, 0xf0ece4, 0.1)
        s.tube('metal', [(L_ * 0.47, 0.6, 1.5 * Z), (L_ * 0.5, 1.4, 0.7 * Z), (L_ * 0.52, 2.0, -1.0)], 0.12, 0x4a4444, 6)       # (its anchor's chain)
    # what a car meets of it: the hull, the deck to come down on, the cabin
    c_, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); Q = lambda u, v: (at[0] + u * c_ - v * s_, at[1] + u * s_ + v * c_)
    for a, b in ((-L_ / 2, -L_ * 0.38), (-L_ * 0.38, L_ * 0.2), (L_ * 0.2, L_ * 0.34), (L_ * 0.34, L_ * 0.45)): S.solid(*Q((a + b) / 2, 0), deg, (b - a) / 2, min(half(a + 0.01), half(b)) - 0.2, y0 + H_ - 0.7)
    E = [-L_ / 2, L_ * 0.14, L_ * 0.28, L_ * 0.39, L_ * 0.49]
    for a, b in zip(E, E[1:]):
        us = [a, *([-L_ * 0.38] if a < -L_ * 0.4 else [(a + b) / 2]), b]; y = lambda u: y0 + deck(u) - 0.3
        S.slab([Q(u, -half(u)) for u in us] + [Q(u, half(u)) for u in us[::-1]], y0 + H_ - 0.3 if a < 0 else [(*Q(a, -half(a)), y(a)), (*Q(a, half(a)), y(a)), (*Q(b, 0), y(b))])
    S.solid(*Q((c0 + c1) / 2, 0), deg, (c1 - c0) / 2, cw / 2, y0 + cy1 + 0.2, low=y0 + H_ - 0.6)


def dinghy(at, deg, L_, W_, col, deckcol=0xe9e6df, y=WATER - 0.05, cover=None):
    T = S.turn(k, at, deg, f)
    with lifted(y): boats.hull(T, L_, W_, 0.8, col, bow=0.4, sheer=0.3, deck=cover or deckcol, flare=0.75, stern=0.7)
    if not cover:
        with lifted(y): boats.house(T, -L_ * 0.08, L_ * 0.2, W_ * 0.55, 0.78, 1.5, 0xf1eee8, front=0.4, win=(1.0, 1.38), w=None, gap=0.9, over=0.04)


def flat(T, h_, n=1): return T


ship = lambda at, deg, L_, W_, **o: boats.cruiser(S.turn(k, at, deg, f), L_, W_, **o)
with lifted(WATER): ship((790.0, 1646.6), ang((797.5, 1660.0), (782.0, 1632.5)), 31.0, 5.6, stripe=0x3c5f86); ship((812.4, 1665.6), ang((821.0, 1677.0), (803.6, 1654.2)), 28.0, 4.6, stripe=0xb5524a, seats=0x8b6f58)
jommu((852.0, 1725.0), 37.7)                                                                # (out past the spit's end, along the river, its side to the yard: too big for the basin)
dinghy((816.8, 1676.2), 48, 7.0, 2.4, 0xf0eeea); dinghy((834.8, 1676.4), 28, 7.2, 2.5, 0x7f9fc0); dinghy((827.6, 1667.8), -28, 4.6, 1.8, 0xe8e4dc); dinghy((846.0, 1661.0), 82, 5.4, 1.9, 0xb98a5c)
for i in range(4):                                                                          # (four flags at the spit's end)
    x, z = 834.0 + 1.5 * i, 1684.5 + 1.7 * i; g = G(x, z); T = S.turn(k, (x, z), 20, f); T.lathe('metal', 0, 0, [(0.06, g - 0.3), (0.045, g + 7.5), (0.08, g + 7.52), (0.0, g + 7.66)], 0xe8e6e1, 8)
    for y0, c in (((6.8, 0x5a86b8), (6.35, 0x34353c), (5.9, 0xf1eee8)) if i % 3 == 0 else ((6.35, 0xf1eee8), (5.9, 0x5f9a78)) if i == 1 else ((6.35, 0xb5524a), (5.9, 0xf1eee8))):
        [T.face('sheet', [(0.06 + 0.5 * j, 0, g + y0), (0.56 + 0.5 * j, 0, g + y0), (0.56 + 0.5 * j, 0, g + y0 + 0.45), (0.06 + 0.5 * j, 0, g + y0 + 0.45)], c, (0, 1, 0)) for j in range(4)]
with lifted(G(904.0, 1655.5) + 0.75):                                                         # (an old barge being mended on its trailer, by the east corner)
    T = S.turn(k, (904.0, 1656.0), 200, f); boats.hull(T, 9.0, 3.2, 1.5, 0x4a413c, [(0.4, 0x5b4a40)], bow=0.36, rake=0.6, sheer=0.7, deck=0x8f7d69, flare=0.62, stern=0.5, part='wood', n=7); boats.house(T, -2.6, 1.0, 1.9, 1.4, 2.2, 0x6b5748, roof=0x7a6f66, win=(1.65, 2.0), gap=1.3, w=0.5, part='wood', over=0.1)
    T.box('metal', -3.6, 3.4, -0.7, 0.7, -0.22, -0.08, 0x5a4d47, ''); [T.lathe('metal', 0, 0, [(0.01, 0), (0.02, 0)], 0x3a3a40, 5)]
    for u in (-1.6, -0.6):
        for g in (-1, 1): c = T.P(u, g * 0.9); T.tube('metal', [(u, g * 0.78, -0.38), (u, g * 1.02, -0.38)], 0.36, 0x37363b, 12); T.face('metal', [(u + 0.36 * math.cos(a), g * 1.02, -0.38 + 0.36 * math.sin(a)) for a in (math.pi / 2 * j for j in range(4))], 0x5d5b60, (0, g, 0))
S.solid(904.0, 1656.0, 200, 4.4, 1.6, G(904, 1656) + 2.6)


def tarp(at, deg, L_, col, w=1.45, h_=1.9):
    """A boat laid up under its cover."""
    g = G(*at); T = S.turn(k, at, deg, f); n = 6; R_ = []
    for i in range(n + 1): e = i / n; m = 0.35 + 0.65 * math.sin(math.pi * min(1, 0.12 + e * 0.8)); R_.append([(L_ * (e - 0.5), v * w * m, g - 0.1 + y * h_ * (0.75 + 0.25 * m)) for v, y in ((-1, 0), (-1.02, 0.45), (-0.55, 0.82), (0, 1), (0.55, 0.82), (1.02, 0.45), (1, 0))])
    for i, (a, b_) in enumerate(zip(R_, R_[1:])):
        for j in range(6): T.face('metal', [a[j], b_[j], b_[j + 1], a[j + 1]], dim(col, 0.94 + 0.1 * ((i * 5 + j * 3) % 5) / 4), (0, (j - 2.5), 1.5 if 0 < j < 5 else 0.2))
    for r, s in ((R_[0], -1), (R_[-1], 1)): [T.face('metal', [r[0], r[i], r[i + 1]], dim(col, 0.9), (s, 0, 0)) for i in range(1, 6)]
    S.solid(*at, deg, L_ / 2 - 0.3, w, g + h_)


for at, d, l, c in (((901.0, 1586.0), 84, 6.4, 0x55719a), ((902.4, 1594.8), 82, 6.6, 0x7d98a8), ((904.0, 1602.2), 78, 6.8, 0x86a096)): tarp(at, d, l, c)
for i, (a, d, l) in enumerate((((910.4, 1626.0), 74, 7.0), ((912.8, 1634.4), 76, 7.6), ((914.6, 1642.0), 80, 6.0))):          # (seasoning timber)
    g = G(*a); T = S.turn(k, a, d, f)
    for y in range(4):
        for j in range(4): e = ((i * 7 + y * 3 + j * 5) % 5) * 0.12; T.box('wood', -l / 2 + e, l / 2 - e * 0.6, -0.8 + 0.42 * j, -0.44 + 0.42 * j, g + 0.12 + 0.34 * y, g + 0.38 + 0.34 * y, dim(0xb0906c, 0.86 + 0.16 * ((y * 5 + j * 3 + i) % 6) / 5), 'b')
        for s in (-0.3, 0.3): f.f and T.small().box('wood', l * s - 0.05, l * s + 0.05, -0.85, 0.85, g + 0.04 + 0.34 * y, g + 0.12 + 0.34 * y, 0x8a705a, '')
    S.solid(*a, d, l / 2, 0.9, g + 1.6)
for i in range(3): T = S.turn(k, (856.0 + 5.4 * i, 1650.4 + 2.1 * i), 21, f); g = G(856.0 + 5.4 * i, 1650.4 + 2.1 * i); T.box('wood', -2.2, 2.2, -0.2, 0.2, g + 0.36, g + 0.46, OAK, ''); [T.box('wood', u - 0.12, u + 0.12, -0.18, 0.18, g - 0.2, g + 0.36, dim(OAK, 0.7)) for u in (-1.6, 1.6)]; S.solid(856.0 + 5.4 * i, 1650.4 + 2.1 * i, 21, 2.2, 0.22, g + 0.46)

# ================================================================ what a car meets
S.house(-31, 886, 1628, hide=True); S.house(-28, 840, 1622, hide=True); S.house(-88, 814, 1637, hide=True)
S.free(888, 1629, ang(R, N), 19, 27); S.free(841, 1623, 0, 18, 13); S.free(812, 1637, 0, 10, 9)
S.slab([X(-0.1, -GATE), X(-0.1, GATE), X(0.4, HW), X(U1, HW), X(U1, be(U1) - 0.3), X(25.2, be(25.2) + 0.2), X(28.9, be(28.9) + 0.2), X(*tip), X(U1, bw(U1) + 0.3), X(U1, -HW), X(0.4, -HW)], FL)
wl = lambda a, b, top, **o: S.wall(a, b, top=top, both=True, **o)
wl(X(0.2, -HW), X(U1, -HW), 8.0); wl(X(0.2, HW), X(U1, HW), 8.0); wl(X(*c0), X(*tip), 9.2); wl(X(U1, HW), X(25.2, be(25.2) - 0.2), 8.0); wl(X(28.9, be(28.9) - 0.2), X(*tip), 9.3)
def under_roof(a, b, ya, yb, room=0.5, holes=()):
    """The wall from a to b in pieces, each as high as the roof over its lower end."""
    n = max(1, round(dist(a, b) / 3))
    for i in range(n):
        e0, e1 = i / n, (i + 1) / n; top = min(ya + (yb - ya) * e0, ya + (yb - ya) * e1) - room; s = (e0 + e1) / 2 * dist(a, b)
        if top > 0.75 and not any(h0 < s < h1 for h0, h1 in holes): S.wall(on(a, b, e0), on(a, b, e1), top=top, both=True)
under_roof(X(0, vw), X(0, -GATE), yy(vw), yy(-GATE)); under_roof(X(0, GATE), X(0, ve), yy(GATE), yy(ve)); under_roof(E, b0, yy(ve), pe(*b0)); under_roof(b1, N, pe(*b1), H); under_roof(N, W, H, yy(vw))
under_roof(A, on(A, Dm, 1 - KG / la), 0.83, 0.83 + (HK - 0.83) * (1 - KG / la)); under_roof(on(Dm, C, KG / lc), C, HK + (0.67 - HK) * KG / lc, 0.67); under_roof(C, on(C, B, b2[0] / lb), 0.67, 0.67 + (HK - 0.67) * b2[0] / lb); under_roof(on(C, B, b2[1] / lb), B, HK - 0.4, HK); under_roof(B, A, HK, 0.83)
under_roof(P2, P1, 1.18, 7.26); under_roof(P3, P2, 7.0, 1.18); under_roof(P1, P3, 7.2, 7.0)
for P_, pl in (((O[0], Rr, O[2]), pw), ((O[1], Rr, O[2]), pe), ((OK_[0], D2, OK_[2]), pa), ((OK_[1], D2, OK_[2]), pc), (OS, ps)): S.slab(list(P_), [hy(p, pl) for p in P_])
S.solid(*X(5.8, -HW + 2.0), ang(R, N), 3.1, 0.9, 1.7); S.solid(*X(13.4, HW - 0.7), ang(R, N), 4.2, 0.6, 1.0); S.solid(*X(21.8, -HW + 0.55), ang(R, N), 1.4, 0.6, 2.8)
for u, v in ((8.0, -7.4), (10.6, -6.0), (4.0, -8.4), (4.0, 8.6), (7.4, 7.2)): e = (Dm[0] + (B[0] - Dm[0]) / lk * u - (B[1] - Dm[1]) / lk * v, Dm[1] + (B[1] - Dm[1]) / lk * u + (B[0] - Dm[0]) / lk * v); S.solid(*e, ang(Dm, B), 0.9, 1.1, 0.8)
for a, b_, w in (((879.4, 1667.6), (868.6, 1686.5), 2.6),):
    n_ = (-(b_[1] - a[1]) / dist(a, b_) * w / 2, (b_[0] - a[0]) / dist(a, b_) * w / 2); S.slab([(a[0] + n_[0], a[1] + n_[1]), (b_[0] + n_[0], b_[1] + n_[1]), (b_[0] - n_[0], b_[1] - n_[1]), (a[0] - n_[0], a[1] - n_[1])], WATER + 0.75)
for i in range(4): S.post(834.0 + 1.5 * i, 1684.5 + 1.7 * i, 0.1, 6)
YARD = [(821, 1634.4), (838, 1632), (859, 1629.6), (886, 1639), (912, 1648.4), (905, 1662), (884, 1660), (870, 1659.4), (858, 1653.6), (822, 1640)]
S.ground('gravel', *YARD); S.ground('gravel', (880, 1566), (884.5, 1566), (897, 1592), (900.5, 1605), (907, 1612), (908.5, 1622), (904, 1623), (898.4, 1611), (893.4, 1600)); S.ground('gravel', (824, 1632), (838.2, 1611.5), (856, 1629.5), (840, 1631.8))
S.clear(*YARD); S.clear((860, 1628), (896, 1606), (900, 1600), (910, 1604), (917, 1648), (912, 1650)); S.clear((822, 1634), (838, 1608), (859, 1630)); S.clear((804, 1628), (823, 1636), (807, 1646)); S.clear((880, 1566), (886, 1566), (899, 1583), (908, 1604), (894, 1602))

if __name__ == '__main__':
    k.shade(1.6, 16, 0.5, others=[f]); f.shade(0.5, 8, 0.4, others=[k])
    S.save(dict(main=k, fine=f))
