"""Kiasma, the museum of contemporary art (Steven Holl, 1998): a long shell of zinc that bends as it goes north and comes down to the ground there, a lower straight
house against its side along Mannerheimintie, white panels and milky glass. The shell's sections off the laser scan, the outline off the map.
    <Blender python> tools/hel/blender/kiasma.py"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hel import Kit, M, Site, dim  # noqa: E402
from shapes import skin  # noqa: E402

O = (-478.0, 9642.0); S = Site('kiasma', O, 7.0); k, f = Kit(S.y0), Kit(S.y0); T = S.turn(k, O, 0.0, f); F = T.small(); G = lambda u, v: M.ground(O[0] + u, O[1] + v)
S.house(326, -471, 9652, hide=True, r=110, reach=75)
ZINC, WHITE, MILK, GLASS, FRAME = 0xa9b3b2, 0xe9e8e3, 0xd5dedd, 0x596b74, 0x8b9092
# stations from the south end to the north: the foot to the east, the crest to the west (x, z), the crest's height
ST = [((-455.2, 9694.5), (-460.6, 9695.2), 26.6), ((-456.0, 9680), (-462.6, 9680), 27.0), ((-457.2, 9666), (-465.8, 9666), 27.2), ((-458.4, 9652), (-470.5, 9653), 27.5), ((-460.4, 9638.5), (-474.8, 9643), 27.9), ((-465.5, 9625.5), (-481, 9632), 28.2),
      ((-471.5, 9612.5), (-489.5, 9622), 28.7), ((-478, 9601), (-498, 9612.3), 29.1), ((-484.5, 9590.5), (-504.4, 9605.9), 29.2), ((-491.4, 9579.1), (-509.8, 9601.2), 29.3)]
N = 45; last = len(ST) - 1


def spline(q, get):
    """A smooth value at station q (0 to 9) through the list's."""
    i = min(last - 1, int(q)); t = q - i; a, b, c, d = (get(ST[max(0, min(last, j))]) for j in (i - 1, i, i + 1, i + 2)); return b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))


foot = lambda q: (spline(q, lambda s: s[0][0]) - O[0], spline(q, lambda s: s[0][1]) - O[1]); crest = lambda q: (spline(q, lambda s: s[1][0]) - O[0], spline(q, lambda s: s[1][1]) - O[1]); high = lambda q: spline(q, lambda s: s[2])
SOUTH = [(0, 0), (0, 0.3), (0, 0.55), (0, 0.72), (0.03, 0.80), (0.1, 0.87), (0.25, 0.925), (0.5, 0.965), (0.75, 0.988), (1, 1)]; NORTH = [(0, 0), (0, 0.18), (0.0, 0.36), (0.015, 0.5), (0.05, 0.62), (0.13, 0.73), (0.28, 0.835), (0.5, 0.915), (0.75, 0.967), (1, 1)]
R_ = len(SOUTH) - 1; soft = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t)))
base = [min(G(*foot(last * i / N)), G(foot(last * i / N)[0] + 3, foot(last * i / N)[1])) for i in range(N + 1)]


def at(i, r):
    """The shell's point at station i, r of its R_ rows up (a fraction may be asked for)."""
    q = last * i / N; w = soft((q - 2.6) / 3.4); j = min(R_ - 1, int(r)); t = r - j; g = 6.5 if q < 4 else 6.5 - 3.4 * soft((q - 4) / 4)
    d, h = (((a[0] + (b[0] - a[0]) * t) * m + (c[0] + (e[0] - c[0]) * t) * w, (a[1] + (b[1] - a[1]) * t) * m + (c[1] + (e[1] - c[1]) * t) * w) for m, a, b, c, e in [(1 - w, SOUTH[j], SOUTH[j + 1], NORTH[j], NORTH[j + 1])]).__next__()
    a, b = foot(q), crest(q); return a[0] + (b[0] - a[0]) * d, a[1] + (b[1] - a[1]) * d, g + (high(q) - g) * h


arc = lambda i: 5.6 * soft((21.5 - i) / 7.0) if i < 21.5 else 0.0                              # (how many rows up the zinc begins: from the ground north of the arch, under the roof's edge south of it)
east = lambda i, j: (1.0, -0.25 if i > 20 else 0.0, 0.3)
rows = 9; skin(T, 'plaster', [[at(i, arc(i) + (R_ - arc(i)) * j / rows) for j in range(rows + 1)] for i in range(N + 1)], lambda i, j: dim(ZINC, 0.97 + 0.05 * ((i * 3 + j * 5) % 4) / 3), east)
for i in range(22):                                                                           # (the wall of panels under the arch, its joints)
    a0, a1 = arc(i), arc(min(21.5, i + 1) if i == 21 else i + 1)
    for j in range(4):
        q = [at(i, a0 * j / 4), at(i + 1, a1 * j / 4), at(i + 1, a1 * (j + 1) / 4), at(i, a0 * (j + 1) / 4)]
        if math.dist(q[1], q[2]) < 0.02: q = [q[0], q[1], q[3]]
        T.face('plaster', q, dim(WHITE, 0.97 + 0.04 * ((i * 5 + j * 3) % 4) / 3), (1, -0.1, 0))
    p, q = at(i, a0), at(i + 1, a1); T.bar('paint', (p[0] + 0.12, p[1], p[2]), (q[0] + 0.12, q[1], q[2]), 0.5, 0.34, dim(ZINC, 0.86))
for i in range(1, N):                                                                         # (the standing seams of the zinc)
    if i % 1 == 0: F.tube('plaster', [(p[0] + 0.03, p[1], p[2] + 0.03) for p in (at(i, arc(i) + (R_ - arc(i)) * j / 6) for j in range(7))], 0.035, dim(ZINC, 0.8), 3)


def pane(i0, i1, y0, y1, bars=1, col=GLASS):
    """A window on the wall of panels, between two stations."""
    a, b = at(i0, 0), at(i1, 0); n = max(1, round(i1 - i0)); L = math.hypot(b[0] - a[0], b[1] - a[1]); o = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); o = o if o[0] > 0 else (-o[0], -o[1])
    for e in range(n):
        p, q = at(i0 + (i1 - i0) * e / n, 0), at(i0 + (i1 - i0) * (e + 1) / n, 0); P = lambda r, w: (r[0] + o[0] * w, r[1] + o[1] * w)
        T.face('glass', [(*P(p, 0.05), y0), (*P(q, 0.05), y0), (*P(q, 0.05), y1), (*P(p, 0.05), y1)], dim(col, 0.95 + 0.1 * (e % 2)), (*o, 0))
        for y in (y0, y1): F.bar('paint', (*P(p, 0.07), y), (*P(q, 0.07), y), 0.1, 0.14, FRAME)
        for m in range(3): r = (p[0] + (q[0] - p[0]) * m / 3, p[1] + (q[1] - p[1]) * m / 3); F.bar('paint', (*P(r, 0.07), y0), (*P(r, 0.07), y1), 0.07, 0.07, FRAME, 'az')
        for b_ in range(1, bars): y = y0 + (y1 - y0) * b_ / bars; F.bar('paint', (*P(p, 0.07), y), (*P(q, 0.07), y), 0.06, 0.06, FRAME)


pane(1.0, 15.0, 9.0, 10.4); pane(1.0, 13.0, 11.6, 13.0); pane(1.4, 6.6, 14.6, 19.6, 5, 0x8b979b); pane(8.0, 9.4, 14.6, 21.0, 4); pane(12.6, 13.8, 11.8, 19.6, 6)
# the west side: a strip of milky glass between the crest and the lower house's roof, and the wall the shell stands on north of it
LOW = 22.2; i0 = round(6.55 * N / last); WE = [(-481.9, 9700.0), (-483.8, 9676.3), (-488.2, 9623.0), (-489.4, 9621.5), (-492.6, 9618.3), (-498.1, 9612.2)]; we = [(x - O[0], z - O[1]) for x, z in WE]
for i in range(N):
    a, b = at(i, R_), at(i + 1, R_); d = math.hypot(b[0] - a[0], b[1] - a[1]); o = (-(b[1] - a[1]) / d, (b[0] - a[0]) / d, 0); o = o if o[0] < 0 else (-o[0], -o[1], 0); lo = LOW - 0.1 if i < i0 else None
    if lo: T.face('glass', [(a[0], a[1], lo), (b[0], b[1], lo), b, a], dim(MILK, 0.97 + 0.04 * (i % 2)), o)
    else:
        for y0, y1, part, c in ((2.2, 8.0, 'plaster', WHITE), (8.0, 20.0, 'glass', MILK), (20.0, None, 'plaster', WHITE)): T.face(part, [(a[0], a[1], y0), (b[0], b[1], y0), (b[0], b[1], y1 or b[2]), (a[0], a[1], y1 or a[2])], dim(c, 0.97 + 0.04 * (i % 2)), o)
        for y in (8.0, 11.0, 14.0, 17.0, 20.0): F.bar('paint', (a[0] + o[0] * 0.05, a[1] + o[1] * 0.05, y), (b[0] + o[0] * 0.05, b[1] + o[1] * 0.05, y), 0.08, 0.1, FRAME)
    T.bar('paint', (a[0] + o[0] * 0.1, a[1] + o[1] * 0.1, a[2] + 0.05), (b[0] + o[0] * 0.1, b[1] + o[1] * 0.1, b[2] + 0.05), 0.5, 0.3, dim(ZINC, 0.86))
# the lower house along the street
for (a, b) in zip(we, we[1:]):
    d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(d / 5.5)); o = (-(b[1] - a[1]) / d, (b[0] - a[0]) / d, 0); o = o if o[0] < 0 else (-o[0], -o[1], 0); at_ = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for e in range(n):
        p, q = at_(e / n), at_((e + 1) / n); g = min(G(p[0] - 1, p[1]), G(q[0] - 1, q[1])) - 0.5; P = lambda r, w: (r[0] + o[0] * w, r[1] + o[1] * w)
        for y0, y1 in ((g, 12.0), (12.0, 17.0), (17.0, LOW + 0.5)): T.face('plaster', [(*p, y0), (*q, y0), (*q, y1), (*p, y1)], dim(WHITE, 0.97 + 0.04 * ((e * 3 + int(y0)) % 3) / 2), o)
        if d > 20 and e % 9 not in (4,):                                                      # (a long low band of glass, milky windows over it here and there)
            T.face('glass', [(*P(p, 0.05), 8.6), (*P(q, 0.05), 8.6), (*P(q, 0.05), 11.2), (*P(p, 0.05), 11.2)], dim(GLASS, 0.95 + 0.1 * (e % 2)), o)
            for m in range(3): r = (p[0] + (q[0] - p[0]) * m / 3, p[1] + (q[1] - p[1]) * m / 3); F.bar('paint', (*P(r, 0.07), 8.6), (*P(r, 0.07), 11.2), 0.08, 0.08, FRAME, 'az')
            if e % 3 == 1: T.face('glass', [(*P(p, 0.05), 13.6), (*P(q, 0.05), 13.6), (*P(q, 0.05), 19.6), (*P(p, 0.05), 19.6)], dim(MILK, 0.98), o); [F.bar('paint', (*P(p, 0.07), y), (*P(q, 0.07), y), 0.08, 0.1, FRAME) for y in (13.6, 15.6, 17.6, 19.6)]
    T.bar('paint', (*a, LOW + 0.5), (*b, LOW + 0.5), 0.4, 0.2, dim(ZINC, 0.86))
cr = [at(i, R_)[:2] for i in range(i0 + 1)]; ws = []                                            # (its flat roof, from the street's wall to the shell, in strips)
for i in range(i0 + 1):
    z = cr[i][1]; x = None
    for a, b in zip(we, we[1:]):
        if min(a[1], b[1]) - 1e-6 <= z <= max(a[1], b[1]) + 1e-6: x = a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])
    ws.append((min(cr[i][0] - 0.05, x if x is not None else we[0][0]), z))
for i in range(i0):
    for e in range(2): L = lambda j, t: (ws[j][0] + (cr[j][0] - ws[j][0]) * t, ws[j][1] + (cr[j][1] - ws[j][1]) * t, LOW); T.face('plaster', [L(i, e / 2), L(i + 1, e / 2), L(i + 1, e / 2 + 0.5), L(i, e / 2 + 0.5)], dim(0x9da0a0, 0.97 + 0.05 * ((i + e) % 3) / 2), (0, 0, 1))
T.face('plaster', [(*ws[0], LOW), (*cr[0], LOW), (-470.6 - O[0], 9699.0 - O[1], LOW), (*we[0], LOW)], 0x9da0a0, (0, 0, 1))
for i in (4, 9, 14, 19): u = (ws[i][0] + cr[i][0]) / 2; v = ws[i][1]; T.box('plaster', u - 1.6, u + 1.6, v - 2.4, v + 2.4, LOW, LOW + 0.7, WHITE); T.box('glass', u - 1.4, u + 1.4, v - 2.2, v + 2.2, LOW + 0.7, LOW + 0.74, 0x8b9aa2, 'bnsew')
# the south front: glass between white frames, the way in under a flat roof on two posts
sf = [(-481.9, 9700.0, LOW + 0.5), (-470.6, 9699.0, LOW + 0.5), (-464.3, 9695.4, 26.4), (-455.2, 9694.5, 21.0)]; g = G(-470 - O[0], 9702 - O[1]) - 0.4
for (x0, z0, h0), (x1, z1, h1) in zip(sf, sf[1:]):
    a, b = (x0 - O[0], z0 - O[1]), (x1 - O[0], z1 - O[1]); d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, round(d / 2.6)); o = (-(b[1] - a[1]) / d, (b[0] - a[0]) / d, 0); o = o if o[1] > 0 else (-o[0], -o[1], 0); top = (lambda t: LOW + 0.5) if h1 < 23 and h0 < 23 else ((lambda t: 26.5) if x0 < -465 else (lambda t: 26.5 if t < 0.55 else 26.5 - 6.5 * ((t - 0.55) / 0.45) ** 2.2))
    for e in range(n):
        t0, t1 = e / n, (e + 1) / n; p, q = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1); gl = x0 > -471 or e in (n - 1, n - 2); P = lambda r, w: (r[0] + o[0] * w, r[1] + o[1] * w)
        T.face('plaster', [(*p, g), (*q, g), (*q, top(t1)), (*p, top(t0))], dim(WHITE, 0.98 + 0.03 * (e % 2)), o)
        if gl: T.face('glass', [(*P(p, 0.05), g + 0.5), (*P(q, 0.05), g + 0.5), (*P(q, 0.05), top(t1) - 1.2), (*P(p, 0.05), top(t0) - 1.2)], dim(GLASS if e % 3 else MILK, 0.96 + 0.06 * (e % 2)), o); F.bar('paint', (*P(p, 0.08), g + 0.5), (*P(p, 0.08), top(t0) - 1.2), 0.12, 0.12, FRAME, 'az'); [F.bar('paint', (*P(p, 0.08), y), (*P(q, 0.08), y), 0.08, 0.08, FRAME) for y in (11.2, 14.4, 17.6)]
T.face('plaster', [(-470.6 - O[0], 9699 - O[1], 11.4), (-464.3 - O[0], 9695.6 - O[1], 11.4), (-463.6 - O[0], 9708.1 - O[1], 11.4), (-470.0 - O[0], 9709 - O[1], 11.4)], 0xd9d9d5, (0, 0, 1)); T.box('paint', -470.4 - O[0], -463.8 - O[0], 9697.5 - O[1], 9708.6 - O[1], 10.9, 11.38, ZINC, '')
for x in (-470.0, -464.4): T.lathe('paint', x - O[0], 9708.0 - O[1], [(0.14, g), (0.14, 10.9)], FRAME, 8)
for i, ch in enumerate('KIASMA'):                                                             # (its name on the roof over the door, letters of board)
    GL = {'K': [(0, 0, 0, 1), (0, .45, .8, 1), (.2, .6, .8, 0)], 'I': [(.4, 0, .4, 1)], 'A': [(0, 0, .4, 1), (.4, 1, .8, 0), (.15, .38, .65, .38)], 'S': [(.8, 1, 0, .9), (0, .9, 0, .55), (0, .55, .8, .45), (.8, .45, .8, .08), (.8, .08, 0, 0)], 'M': [(0, 0, 0, 1), (0, 1, .4, .4), (.4, .4, .8, 1), (.8, 1, .8, 0)]}
    for x0, y0, x1, y1 in GL[ch]: u = -469.9 - O[0] + i * 1.0; v = 9708.65 - O[1]; T.bar('paint', (u + x0 * 0.9, v, 11.45 + y0 * 0.95), (u + x1 * 0.9, v, 11.45 + y1 * 0.95), 0.08, 0.16, 0x3a3c40)
# the north end: glass across the shell's whole section
sec = [at(N, R_ * j / 12) for j in range(13)]; A = at(N, 0)[:2]; B = at(N, R_)[:2]; d = math.hypot(B[0] - A[0], B[1] - A[1]); o = (-(B[1] - A[1]) / d, (B[0] - A[0]) / d, 0); o = o if o[1] < 0 else (-o[0], -o[1], 0); g = min(G(A[0], A[1] - 2), G(B[0], B[1] - 2)) - 0.5


def over(t):
    """The section's height t of the way from its foot to its crest."""
    P = [(math.hypot(p[0] - A[0], p[1] - A[1]) / d, p[2]) for p in sec]
    for (a, y), (b, z) in zip(P, P[1:]):
        if a <= t <= b and b > a: return y + (z - y) * (t - a) / (b - a)
    return P[-1][1] if t > 0.5 else max(y for a, y in P if a < 0.01)


TS = [0, 0.004, 0.012, 0.03, 0.06, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
for e, (t0, t1) in enumerate(zip(TS, TS[1:])):
    L = lambda t, w=0.0: (A[0] + (B[0] - A[0]) * t + o[0] * w, A[1] + (B[1] - A[1]) * t + o[1] * w)
    T.face('plaster', [(*L(t0), g), (*L(t1), g), (*L(t1), over(t1)), (*L(t0), over(t0))], dim(WHITE, 0.97 + 0.04 * (e % 2)), o)
    if 0.09 < t0 < 0.89:
        T.face('glass', [(*L(t0, 0.05), g + 1.0), (*L(t1, 0.05), g + 1.0), (*L(t1, 0.05), over(t1) - 1.0), (*L(t0, 0.05), over(t0) - 1.0)], dim(GLASS, 0.95 + 0.1 * (e % 2)), o); F.bar('paint', (*L(t0, 0.09), g + 1.0), (*L(t0, 0.09), over(t0) - 1.0), 0.14, 0.14, FRAME, 'az')
        for y in (8.0, 12.0, 16.0): F.bar('paint', (*L(t0, 0.09), y), (*L(t1, 0.09), y), 0.08, 0.1, FRAME)
w = lambda p: (O[0] + p[0], O[1] + p[1]); ring = [*[w(foot(last * i / 12)) for i in range(13)], (-509.8, 9601.2), *reversed(WE), (-470.6, 9699.0), (-464.3, 9695.4)]
S.wall(*ring, ring[0], top=20.0, both=True); [S.post(x, 9708.0, 0.2, 10.8) for x in (-470.0, -464.4)]
S.clear(*[(x + (x + 480) * 0.03, z + (z - 9642) * 0.03) for x, z in ring])
k.shade(3.0, 24, 0.7); f.shade(0.5, 8, 0.4)
S.save({'main': k, 'fine': f})
